"""API FastAPI. Rode com:  uvicorn app.main:app --reload  (dentro da pasta base/)"""
from __future__ import annotations

from contextlib import asynccontextmanager, contextmanager
from copy import deepcopy
from functools import partial, wraps
import hmac
import json
import re
from threading import RLock

from fastapi import BackgroundTasks, Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, FiniteFloat, TypeAdapter, ValidationError, field_validator

from . import audit, diagnostico_territorio, email_retorno, fhir, fora_da_linha, painel, pec, saude as diagnostico, sessao
from . import identificacao as _ident
from .identificacao import Identificacao
from .config import ROOT, env, load_task
from .entrada_publica import MAX_RELATO, rotas_publicas, verificar_cota_conversa
from .extract import extrair
from .linhas import LINHA_PADRAO, LinhaDeCuidado, carregar_linha_ativa, obter_linha
from .orientacoes import remedios_citados
from .persistencia import BANCO_PADRAO, Banco, BancoIndisponivel
from .pii import NerIndisponivel, mascarar, mascarar_com_status
from .llm import LLMIndisponivel

_BANCO: Banco | None = None
_TRAVA_ESTADO = RLock()
_EMAILS_EM_ENVIO: set[tuple[str, str, int]] = set()


def _colecoes():
    return {
        "fila": FILA,
        "episodios": EPISODIOS,
        "rascunhos": RASC.db,
        "sessoes": sessao.SESSOES,
        "diagnosticos_territorio": DIAGNOSTICOS.db,
    }


def _restaurar_estado(registros):
    colecoes = _colecoes()
    for colecao in colecoes.values():
        colecao.clear()
    for (colecao, chave), valor in registros.items():
        colecoes[colecao][chave] = valor


@contextmanager
def _alterar_estado():
    # A confirmação vai ao SQLite antes da resposta, sem segurar a trava durante IA, NER ou ASR.
    with _TRAVA_ESTADO:
        if _BANCO is None:  # chamadas diretas e TestClient sem lifespan
            yield
            return
        antes = deepcopy({(c, k): v for c, itens in _colecoes().items() for k, v in itens.items()})
        erro_api = None
        try:
            try:
                yield
            except HTTPException as erro:
                # Uma aprovação recusada pode ter editado o rascunho e invalidado a aprovação anterior.
                erro_api = erro
            atual = {(c, k): v for c, itens in _colecoes().items() for k, v in itens.items()}
            removidos = antes.keys() - atual.keys()
            alterados = {chave: valor for chave, valor in atual.items() if valor != antes.get(chave)}
            if removidos or alterados:
                for chave, valor in alterados.items():
                    if chave[0] == "episodios":
                        alterados[chave] = {**valor, "expira": valor["expira"].isoformat()}
                _BANCO.salvar(alterados, removidos)
        except Exception:
            _restaurar_estado(antes)
            raise
        if erro_api is not None:
            raise erro_api


def _gravavel(funcao):
    @wraps(funcao)
    def executar(*args, **kwargs):
        with _alterar_estado():
            return deepcopy(funcao(*args, **kwargs))

    return executar


@asynccontextmanager
async def _ciclo_de_vida(_app):
    global _BANCO
    # Rotas síncronas rodam em threads e a chamada à IA espera a rede por segundos. Com o padrão do AnyIO
    # (40 threads), ~40 pessoas conversando ao mesmo tempo enfileiram tudo: fila, painel e /api/saude passam
    # de 5 s. Thread parada esperando rede custa pouco; 200 sustenta 60+ pacientes simultâneos num worker.
    import anyio.to_thread
    anyio.to_thread.current_default_thread_limiter().total_tokens = max(40, int(env("ACOLHE_THREADS", "") or 200))
    LINHA_ATIVA.carregar_regras()
    load_task(LINHA_ATIVA.caminho_extracao)
    caminho = env("ACOLHE_DB", "") or ROOT / BANCO_PADRAO
    with Banco(caminho) as banco:
        registros = banco.carregar()
        for (colecao, _), valor in registros.items():
            if colecao == "episodios":
                valor["expira"] = datetime.fromisoformat(valor["expira"])
            elif colecao in ("fila", "sessoes"):
                valor.setdefault("ubs", sessao.UBS_PADRAO)
        _restaurar_estado(registros)
        _BANCO = banco
        try:
            _recuperar_leituras_interrompidas()
            yield
        finally:
            _BANCO = None


app = FastAPI(title="IA Med — base", lifespan=_ciclo_de_vida)
app.mount("/static", StaticFiles(directory=ROOT / "web"), name="static")


@app.exception_handler(BancoIndisponivel)
async def _banco_indisponivel(request, _erro):
    path = request.url.path if request else ""
    eh_paciente = path.startswith(("/api/paciente", "/api/conversa", "/api/acolhe/entrada"))
    msg = ("Não foi possível salvar agora. Tente novamente ou procure a equipe da UBS."
           if eh_paciente else "Não foi possível salvar agora. Tente novamente em instantes.")
    return JSONResponse({"detail": msg}, 503)


@app.middleware("http")
async def _cabecalhos_resposta(request, call_next):
    path = request.url.path
    if path.startswith("/static/acolhe/tests/") or path in ("/static/acolhe/tests", "/static/acolhe/jitsi-teste.html"):
        return JSONResponse({"detail": "Recurso não encontrado."}, 404)
    resp = await call_next(request)
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "SAMEORIGIN"
    resp.headers["Referrer-Policy"] = "no-referrer"
    if request.url.path.startswith("/static/"):
        resp.headers["Cache-Control"] = "no-cache"
    elif request.url.path.startswith("/api/"):
        resp.headers["Cache-Control"] = "no-store"
    return resp


@app.get("/")
def home():
    return RedirectResponse("/static/acolhe/index.html")


class Login(BaseModel):
    perfil: str
    pin: str
    ubs: str = sessao.UBS_PADRAO


@app.post("/api/login")
@_gravavel
def login(l: Login, request: Request):
    ip = request.client.host if request.client else ""
    r = sessao.entrar(l.perfil, l.pin, l.ubs, ip=ip)
    audit.registrar("login", r["usuario"], {"perfil": r["perfil"], "ubs": r["ubs"]})
    return r


@app.post("/api/logout")
@_gravavel
def logout(authorization: str | None = Header(None)):
    sessao.sair((authorization or "").removeprefix("Bearer ").strip())
    return {"ok": True}


# ---------------- AcolheAPS ----------------
import hashlib  # noqa: E402
import secrets  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402
from uuid import uuid4  # noqa: E402

from . import conversa, triagem  # noqa: E402

LINHA_ATIVA = carregar_linha_ativa()
ACOLHE_TASK = LINHA_ATIVA.caminho_extracao
FILA: dict[str, dict] = {}
# Link do paciente (sem conta): token aleatório por atendimento. Guardamos só o hash, FORA do caso,
# para que ele nunca apareça nas telas da equipe nem na auditoria.
EPISODIOS: dict[str, dict] = {}  # sha256(token) -> {"id", "expira"}
VALIDADE_LINK = timedelta(days=7)


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def _emitir_link(item_id: str) -> str:
    """Novo link pessoal do mesmo atendimento (e-mail ou link da consulta). O token só existe na resposta."""
    token = secrets.token_urlsafe(32)
    EPISODIOS[_hash_token(token)] = {"id": item_id, "expira": datetime.now(timezone.utc) + VALIDADE_LINK}
    return token


def episodio(x_episodio: str | None = Header(None)) -> dict:
    """Dependência das rotas do paciente: o token do link (cabeçalho X-Episodio) dá acesso só ao próprio atendimento."""
    with _TRAVA_ESTADO:
        ep = EPISODIOS.get(_hash_token((x_episodio or "").strip())) if x_episodio else None
        if not ep or ep["expira"] < datetime.now(timezone.utc) or ep["id"] not in FILA:
            raise HTTPException(401, "Link inválido ou vencido. Procure a sua UBS ou o seu ACS. Em caso de urgência ligue 192.")
        return FILA[ep["id"]]


def _paciente_ou_equipe(item_id: str, x_episodio: str | None, authorization: str | None) -> dict:
    """Rotas do paciente sobre um caso (/fatos, /barreira): o token DAQUELE atendimento ou uma sessão da equipe.
    O id do caso (8 hex, aparece na tela) não serve de senha."""
    if x_episodio:
        ep = EPISODIOS.get(_hash_token(x_episodio.strip()))
        if ep and ep["id"] == item_id and ep["expira"] >= datetime.now(timezone.utc) and item_id in FILA:
            return FILA[item_id]
    if authorization:
        return _caso_da_ubs(item_id, sessao.equipe(authorization))
    if item_id not in FILA:
        raise HTTPException(404, "não encontrado")
    raise HTTPException(401, "Link inválido ou vencido. Procure a sua UBS ou o seu ACS. Em caso de urgência ligue 192.")


def _caso_da_ubs(item_id: str, s: dict) -> dict:
    with _TRAVA_ESTADO:
        item = FILA.get(item_id)
        if item is None or item.get("ubs", sessao.UBS_PADRAO) != s.get("ubs", sessao.UBS_PADRAO):
            raise HTTPException(404, "Caso não encontrado.")
        return item


class Acolhimento(BaseModel):
    consentimento: bool
    ubs: sessao.UnidadeDemo = sessao.UBS_PADRAO
    quem_preenche: str = "paciente"  # paciente | familiar | acs
    alarmes: dict[str, str] = {}     # id -> sim | nao | nao_sei
    relato: str = Field("", max_length=MAX_RELATO)
    pa_referida: str | None = None
    dias_desde_presencial: int | None = Field(None, ge=0)
    gestante: bool | None = None
    pedido_humano: bool = False
    conversa: list[dict] = Field(default_factory=list, max_length=60)  # acolhimento guiado: falas, em ordem
    # Identificação do episódio (sem conta). Fica com a equipe; nada dela vai para a IA (ver app/identificacao.py).
    identificacao: Identificacao | None = None
    chave_idempotencia: str | None = Field(None, min_length=64, max_length=64, pattern=r"^[0-9a-f]{64}$",
                                         exclude=True, repr=False)

    @field_validator("quem_preenche")
    @classmethod
    def _quem_preenche(cls, v: str) -> str:
        # O campo também identifica o autor na auditoria e pode vir de clientes antigos.
        return v if v in _ident.QUEM else "paciente"

    @field_validator("conversa")
    @classmethod
    def _conversa(cls, v: list[dict]) -> list[dict]:
        return [{"papel": "pessoa" if m.get("papel") == "pessoa" else "assistente", "texto": str(m.get("texto") or "")[:600]}
                for m in v if isinstance(m, dict)]

    @field_validator("alarmes")
    @classmethod
    def _norm_alarmes(cls, v: dict[str, str]) -> dict[str, str]:
        out = {k: (r or "").strip().lower().replace("não", "nao").replace(" ", "_") for k, r in v.items()}
        ruins = {k: r for k, r in out.items() if r not in ("sim", "nao", "nao_sei", "")}
        if ruins:
            raise ValueError(f"resposta inválida: {ruins} (use sim, nao ou nao_sei)")
        return out


class Reclassificacao(BaseModel):
    nova_prioridade: str
    justificativa: str | None = None
    papel: str = "enfermeiro"        # IGNORADO: o papel vem da sessão (app/sessao.py)
    usuario: str = "enfermeiro-demo"  # IGNORADO: o usuário vem da sessão


class CheckIn(BaseModel):
    resposta: Literal["melhorou", "igual", "piorou", "barreira", "sem_resposta"]
    detalhe: str | None = None


def _regras_has():
    return obter_linha(LINHA_PADRAO).carregar_regras()


def _linha_do_caso(item: dict) -> LinhaDeCuidado:
    return obter_linha(item.get("linha", LINHA_PADRAO))


def _decidir_item(regras: dict, item: dict, alarmes: dict | None = None, pa_extra: list[str] | None = None,
                  campos_extra: dict | None = None) -> dict:
    """Recalcula a decisão com TUDO o que se sabe do caso (formulário, relato, fatos corrigidos)."""
    e = item["entrada"]
    corrigidos = {**item.get("campos_corrigidos", {}), **(campos_extra or {})}
    campos = [c for c in ((item.get("extracao") or {}).get("campos") or []) if c["id"] not in corrigidos] + list(corrigidos.values())
    return _linha_do_caso(item).modulo.decidir(
        regras, e.get("alarmes", {}) if alarmes is None else alarmes,
        campos, e.get("pa_referida"), e.get("dias_desde_presencial"),
        e.get("gestante"), item.get("pa_corrigida", []) if pa_extra is None else pa_extra,
        cobrar_alarmes=True, relato_nao_lido=bool(item.get("erro_ia")),
    )


def _ajustar_destino(regras: dict, item: dict) -> None:
    """Depois de mudar a prioridade: local, 192, teleconsulta, CFM 180d e mensagem acompanham (nunca ficam incoerentes)."""
    dec, e = item["decisao"], item["entrada"]
    p = dec["prioridade"]
    gest = bool(dec.get("gestante") or e.get("gestante"))
    modulo = _linha_do_caso(item).modulo
    dec["local"], dec["elegivel_teleconsulta"], motivo_local = modulo.destino(regras, p, e.get("dias_desde_presencial"), gest)
    dec["ligar_192"] = p == "imediato"
    dec["orientar_presencial_pos_tele"] = bool(p != "imediato" and motivo_local)
    avisos = [a for a in dec.get("avisos", []) if a.get("tipo") != "acompanhamento_presencial_cfm"]
    if dec["elegivel_teleconsulta"] and dec["orientar_presencial_pos_tele"]:
        avisos.append({
            "tipo": "acompanhamento_presencial_cfm",
            "mensagem": "Teleconsulta permitida, mas sem consulta presencial registrada nos últimos 180 dias: "
                        "orientar acompanhamento presencial posterior na UBS (Resolução CFM nº 2.314/2022).",
        })
    dec["avisos"] = avisos
    dec["mensagem_paciente"] = regras["mensagens"][p]
    if item.get("barreira") and p != "imediato":  # a barreira continua valendo: muda COMO o cuidado chega
        r = modulo.barreira_acesso(regras, dec, item["barreira"]["motivo"], e.get("dias_desde_presencial"), gest)
        dec["local"], dec["elegivel_teleconsulta"] = r["local"], r["local"] == "teleconsulta"


def _subir(regras: dict, item: dict, nova: dict) -> bool:
    """Aplica uma decisão recalculada só se ela for MAIS urgente; preserva barreira, tarefas e histórico."""
    atual = item["decisao"]
    if triagem.ORDEM.index(nova["prioridade"]) >= triagem.ORDEM.index(atual["prioridade"]):
        atual["lacunas"] = nova["lacunas"]  # PA válida informada tira a lacuna; "não sei" mantém
        atual["pa_lida"] = nova["pa_lida"] or atual.get("pa_lida")
        return False
    tarefas_antigas = [t for t in atual.get("tarefas", []) if t not in nova["tarefas"]]
    nova["tarefas"] = nova["tarefas"] + tarefas_antigas
    nova["motivos"] += [m for m in atual["motivos"] if m.get("regra", "").startswith("barreira")]
    item["decisao"] = nova
    item["status"] = "aguardando_revisao"
    item["reaberto_em"] = datetime.now(timezone.utc).isoformat()
    _ajustar_destino(regras, item)
    return True


@app.get("/api/acolhe/ubs")
def acolhe_ubs():
    return {"ubs": sessao.UNIDADES, "padrao": sessao.UBS_PADRAO, "pin_livre": sessao.pin_livre(),
            "unidades": [{"nome": nome, **sessao.UNIDADES_INFO[nome]} for nome in sessao.UNIDADES]}


@app.get("/api/linhas")
def linhas_ativas():
    return {"ativas": [LINHA_ATIVA.id]}


@app.get("/api/saude")
def saude():
    return {"ok": True}


@app.get("/api/saude/detalhe", dependencies=[Depends(sessao.equipe)])
def saude_detalhe():
    with _TRAVA_ESTADO:
        banco_ok = _BANCO is not None and _BANCO.verificar_leitura()
    return diagnostico.detalhe(banco_ok, env("ASR_URL", ASR_URL_PADRAO))


@app.get("/api/acolhe/perguntas")
def acolhe_perguntas():
    r = LINHA_ATIVA.carregar_regras()
    # Ordem do formulário: alarmes (192 na hora) → perguntas de prioridade → histórico. Nível decide o que o "sim" faz.
    perguntas = [{"id": k, "texto": v, "nivel": "imediato"} for k, v in r["alarmes"].items()]
    perguntas += [{"id": k, "texto": v, "nivel": "prioritario"} for k, v in (r.get("perguntas_prioridade") or {}).items()]
    perguntas += [{"id": k, "texto": v, "nivel": "historico"} for k, v in (r.get("perguntas_historico") or {}).items()]
    return {"alarmes": r["alarmes"], "perguntas": perguntas, "mensagem_alarme": r["mensagens"]["imediato"]}


def _ler_relato(a: Acolhimento, linha: LinhaDeCuidado, regras: dict) -> tuple[dict | None, str | None, str | None, dict]:
    """IA extrai fatos do relato → decisão completa. Falha da IA nunca perde o relato."""
    extr, erro_ia, relato_mascarado = None, None, None
    ner_contexto = None
    sem_id = partial(_ident.ocultar, t=_ident.termos(a.identificacao))  # nome/contato declarados nunca vão à IA
    if a.relato.strip() and a.pedido_humano:
        # "Prefiro que a equipe me ligue": o relato nunca vai à IA, mas fica mascarado localmente para a equipe.
        relato_mascarado = mascarar(sem_id(a.relato), uso_local=True)[0]
    elif a.relato.strip():
        try:
            ctx = f"quem preenche: {a.quem_preenche}"
            contexto_guiado = conversa.contexto_conversa(a.conversa)
            if contexto_guiado:  # o navegador envia as perguntas; são texto livre e também precisam do filtro
                contexto_seguro, _, ner_contexto = mascarar_com_status(sem_id(contexto_guiado))
                ctx += "; " + contexto_seguro
            extr = extrair(load_task(linha.caminho_extracao), sem_id(a.relato), ctx)
            relato_mascarado = extr.get("texto")
        except (LLMIndisponivel, NerIndisponivel) as err:
            diagnostico.registrar_falha_ia(err)
            erro_ia = f"IA indisponível ({err}): o relato NÃO foi lido pela IA. Leia o relato abaixo hoje."
            relato_mascarado = mascarar(sem_id(a.relato), uso_local=True)[0]  # o relato nunca se perde: fica mascarado para o profissional ler
    dec = linha.modulo.decidir(
        regras, a.alarmes, (extr or {}).get("campos"), a.pa_referida, a.dias_desde_presencial, a.gestante,
        cobrar_alarmes=True, relato_nao_lido=bool(erro_ia) or bool(a.pedido_humano and a.relato.strip()),
    )
    if (extr or {}).get("ner") == "falhou" or (extr is not None and ner_contexto == "falhou"):
        # NER fora do ar: o relato foi à IA só com a regex (nomes podem ter passado). Não é silencioso.
        dec["avisos"].append({"tipo": "ner_indisponivel", "mensagem": "O filtro de nomes (NER) estava fora do ar: o relato "
                              "foi mascarado só por regex. Confira se há nome ou endereço no texto."})
        audit.registrar("ner_indisponivel", "sistema", {"etapa": "acolhimento"})
    if erro_ia:
        _pedir_leitura_manual(dec, erro_ia)
    _tarefa_humano(a, dec)
    return extr, erro_ia, relato_mascarado, dec


def _pedir_leitura_manual(dec: dict, erro_ia: str) -> None:
    dec["avisos"].append({"tipo": "ia_indisponivel", "mensagem": erro_ia})
    dec["tarefas"].append({"para": "Enfermagem", "tarefa": "Ler o relato hoje (a IA não leu)",
                           "detalhe": "Procure sinais de alarme no texto e reclassifique se preciso."})


@_gravavel
def _recuperar_leituras_interrompidas() -> None:
    for item in FILA.values():
        consulta = item.get("consulta")
        if isinstance(consulta, dict) and consulta.get("estado") in {"gravando", "transcrevendo", "gerando"}:
            # O áudio fica só em memória: depois de reiniciar, não há o que transcrever. O médico segue pelas notas.
            item.pop("sala_video", None)
            consulta.update(estado="erro", erro="A consulta foi interrompida pelo reinício do servidor. Use suas notas para continuar.")
            audit.registrar("consulta_interrompida", "sistema", {"id": item["id"]})
        if item.get("ia_em_andamento"):
            erro = "A leitura pela IA foi interrompida quando o servidor reiniciou. Leia o relato hoje."
            item.update(ia_em_andamento=False, erro_ia=erro)
            _pedir_leitura_manual(item["decisao"], erro)
            audit.registrar("acolhimento_relato_interrompido", "sistema", {"id": item["id"]})


def _tarefa_humano(a: Acolhimento, dec: dict) -> None:
    if a.pedido_humano:
        dec["tarefas"].append({"para": "Enfermagem", "tarefa": "Pediu atendimento humano: ligar e fazer o acolhimento",
                               "detalhe": "Perguntar os sinais de alarme que ficaram sem resposta. Se escreveu um relato, a IA não o leu: leia hoje."})


def _completar_relato(item_id: str, a: Acolhimento) -> None:
    """Depois do 192 já respondido: lê o relato em segundo plano e completa o caso para a equipe."""
    item = FILA.get(item_id)
    if item is None:
        return
    linha = _linha_do_caso(item)
    regras = linha.carregar_regras()
    extr, erro_ia, relato_mascarado, dec = _ler_relato(a, linha, regras)
    _registrar_leitura(item_id, regras, extr, erro_ia, relato_mascarado, dec)


@_gravavel
def _registrar_leitura(item_id: str, regras: dict, extr, erro_ia, relato_mascarado, dec: dict) -> None:
    item = FILA.get(item_id)
    if not item:
        return
    item.update(extracao=extr, erro_ia=erro_ia, relato_mascarado=relato_mascarado, ia_em_andamento=False)
    if item["status"] == "aguardando_revisao":  # não desfaz o que o profissional já decidiu (revisado ou concluído)
        # Enquanto a IA lia, o paciente pode ter registrado barreira, fatos ou check-in: nada disso se perde,
        # e a prioridade nunca desce (alarme SIM do formulário continua imediato).
        atual = item["decisao"]
        dec["tarefas"] = dec.get("tarefas", []) + [t for t in atual.get("tarefas", []) if t not in dec.get("tarefas", [])]
        dec["motivos"] += [m for m in atual.get("motivos", []) if m not in dec["motivos"]]
        if triagem.ORDEM.index(atual["prioridade"]) < triagem.ORDEM.index(dec["prioridade"]):
            dec["prioridade"] = atual["prioridade"]
        item["decisao"] = dec
        _ajustar_destino(regras, item)
    audit.registrar("acolhimento_relato_lido", "sistema", {"id": item_id, "prioridade": item["decisao"]["prioridade"],
                                                           "origem_llm": (extr or {}).get("origem_llm")})


@rotas_publicas.post("/api/acolhe/entrada")
def acolhe_entrada(a: Acolhimento, tarefas: BackgroundTasks, request: Request = None):
    if not a.consentimento:
        raise HTTPException(400, "Sem consentimento não registramos o relato. Em caso de urgência ligue 192.")
    linha = LINHA_ATIVA
    regras = linha.carregar_regras()
    # 1) Alarme no formulário decide ANTES da IA: resposta imediata, sem esperar o LLM.
    pre = linha.modulo.decidir(
        regras, a.alarmes, [], a.pa_referida, a.dias_desde_presencial, a.gestante, cobrar_alarmes=True,
    )
    espera = request.state.espera_publica if request is not None else None
    if espera is not None:
        mensagem = (pre["mensagem_paciente"] if pre["ligar_192"] else
                    "Muitos envios pela mesma conexão. Aguarde um pouco e tente enviar novamente.")
        return JSONResponse({"detail": mensagem, "ligar_192": pre["ligar_192"]}, status_code=429,
                            headers={"Retry-After": str(espera)})
    if a.identificacao:  # quem preenche vem da identificação (a mesma escolha da tela)
        a.quem_preenche = a.identificacao.quem_preenche
    assinatura = None
    if a.chave_idempotencia is not None:
        chave = bytes.fromhex(a.chave_idempotencia)
        # Os 32 bytes aleatórios do cliente permitem recuperar o token sem gravá-lo em claro.
        token = hmac.digest(chave, b"acolheaps:token-paciente:v1", "sha256").hex()
        corpo = json.dumps(a.model_dump(mode="json"), sort_keys=True, separators=(",", ":")).encode("utf-8")
        assinatura = hmac.digest(chave, corpo, "sha256").hex()
        with _TRAVA_ESTADO:
            repetida = _entrada_repetida(token, assinatura, pre)
            if repetida is not None:
                return repetida
    else:
        token = secrets.token_urlsafe(32)
    sem_id = partial(_ident.ocultar, t=_ident.termos(a.identificacao))
    agora_192 = pre["ligar_192"] and a.relato.strip() and not a.pedido_humano
    if agora_192:
        # "Ligue 192" volta na hora; a IA lê o relato depois, só para a equipe (o paciente já está na tela de emergência).
        extr, erro_ia, relato_mascarado, dec = None, None, mascarar(sem_id(a.relato), uso_local=True)[0], pre
        _tarefa_humano(a, dec)
    else:
        extr, erro_ia, relato_mascarado, dec = _ler_relato(a, linha, regras)
    conversa_mascarada = [{**m, "texto": mascarar(sem_id(m["texto"]), uso_local=True)[0]} for m in a.conversa]
    if a.identificacao and _ident.idade(a.identificacao.nascimento) < 18:
        dec.setdefault("avisos", []).append({"tipo": "menor_de_idade", "mensagem": "Pessoa com menos de 18 anos: avaliar por "
                                             "teleconsulta (investigar causa secundária); presencial só se o profissional indicar. "
                                             "O AcolheAPS foi pensado para adultos."})
    item = {
        "id": uuid4().hex[:8], "criado": datetime.now(timezone.utc).isoformat(), "quem_preenche": a.quem_preenche,
        "ubs": a.ubs, "linha": linha.id,
        "entrada": {**a.model_dump(exclude={"relato", "conversa", "ubs", "identificacao"}), "conversa": conversa_mascarada},
        "identificacao": a.identificacao.model_dump(mode="json") if a.identificacao else None,
        "relato_mascarado": relato_mascarado,
        "extracao": extr, "decisao": dec, "decisao_so_formulario": pre["prioridade"],
        "status": "aguardando_revisao", "historico": [], "erro_ia": erro_ia, "ia_em_andamento": bool(agora_192),
        "conversa": conversa_mascarada,
    }
    try:
        resposta, criado = _registrar_entrada(item, token, assinatura, pre)
    except BancoIndisponivel:
        if dec["ligar_192"]:
            raise HTTPException(503, dec["mensagem_paciente"])
        raise
    if criado and agora_192:
        tarefas.add_task(_completar_relato, item["id"], a)
    return resposta


def _entrada_repetida(token: str, assinatura: str, pre: dict) -> dict | None:
    ep = EPISODIOS.get(_hash_token(token))
    if ep is None:
        return None
    if not hmac.compare_digest(ep.get("assinatura_entrada", ""), assinatura):
        raise HTTPException(409, pre["mensagem_paciente"] if pre["ligar_192"] else
                            "Este envio já foi usado com outras respostas. Confira os dados antes de enviar novamente.")
    if ep["expira"] < datetime.now(timezone.utc):
        raise HTTPException(410, pre["mensagem_paciente"] if pre["ligar_192"] else
                            "O link deste acolhimento venceu. Procure a sua UBS ou o seu ACS.")
    return {**ep["recibo_entrada"], "token_paciente": token}


@_gravavel
def _registrar_entrada(item: dict, token: str, assinatura: str | None, pre: dict) -> tuple[dict, bool]:
    # Dois envios podem chegar à leitura juntos. Somente um registra o caso e agenda a leitura posterior.
    if assinatura is not None:
        repetida = _entrada_repetida(token, assinatura, pre)
        if repetida is not None:
            return repetida, False
    dec, extr = item["decisao"], item["extracao"]
    # Síntese para o paciente confirmar/corrigir FATOS ("Foi isso que você quis dizer?"), sem expor a lógica de risco.
    fatos = [{"campo": c["id"], "rotulo": c["rotulo"], "valor": c["valor"], "status": c["status"]}
             for c in (extr or {}).get("campos", []) if c["status"] in ("encontrado", "incerto") and c["valor"]
             and c["valor"] != "nao_informado"]
    resposta = {"id": item["id"], "ubs": item["ubs"], "mensagem_paciente": dec["mensagem_paciente"], "ligar_192": dec["ligar_192"],
                "avisos": dec["avisos"], "prioridade": dec["prioridade"], "local": dec["local"], "erro_ia": item["erro_ia"],
                "fatos_para_confirmar": fatos, "lacunas": [l["texto"] for l in dec["lacunas"]],
                "validade_link_dias": VALIDADE_LINK.days}
    ep = {"id": item["id"], "expira": datetime.now(timezone.utc) + VALIDADE_LINK}
    if assinatura is not None:
        ep.update(assinatura_entrada=assinatura, recibo_entrada=deepcopy(resposta))
    FILA[item["id"]] = item
    audit.registrar("acolhimento", item["quem_preenche"], {"id": item["id"], "ubs": item["ubs"], "prioridade": dec["prioridade"],
                                                         "local": dec["local"], "regras": [m["regra"] for m in dec["motivos"]],
                                                         "origem_llm": (extr or {}).get("origem_llm")})
    EPISODIOS[_hash_token(token)] = ep
    return {**resposta, "token_paciente": token}, True


class AgendaCheckin(BaseModel):
    quando: datetime
    nota: str = Field("", max_length=200)


def _agenda_publica(item: dict) -> dict | None:
    a = item.get("checkin_agendado")
    return {"quando": a["quando"], "nota": a.get("nota", ""), "respondido": bool(a.get("respondido_em")),
            "sem_resposta": bool(a.get("sem_resposta_em")) and not bool(a.get("respondido_em"))} if a else None


def _verificar_silencio() -> None:
    """Silêncio não é melhora: passou a data do check-in sem resposta → pendência de busca ativa (uma vez)."""
    with _TRAVA_ESTADO:
        agora = datetime.now(timezone.utc)
        vencidos = []
        for item in FILA.values():
            agenda = item.get("checkin_agendado")
            if (agenda and not agenda.get("respondido_em") and not agenda.get("sem_resposta_em")
                    and datetime.fromisoformat(agenda["quando"]) <= agora):
                vencidos.append((item, agenda))
        if vencidos:
            with _alterar_estado():
                for item, agenda in vencidos:
                    agenda["sem_resposta_em"] = agora.isoformat()
                    _aplicar_checkin(item, CheckIn(resposta="sem_resposta", detalhe="não respondeu até a data combinada"), "sistema")


@app.post("/api/acolhe/{item_id}/checkin/agendar")
def checkin_agendar(item_id: str, a: AgendaCheckin, s: dict = Depends(sessao.equipe)):
    item = _caso_da_ubs(item_id, s)
    quando = a.quando if a.quando.tzinfo else a.quando.replace(tzinfo=timezone.utc)
    if quando <= datetime.now(timezone.utc):
        raise HTTPException(400, "Escolha data e horário futuros.")
    nota_limpa = _ident.ocultar(a.nota.strip(), _ident.termos(item.get("identificacao"))) if a.nota.strip() else ""
    nota, _ = mascarar(nota_limpa, uso_local=True) if nota_limpa else ("", [])  # fica no servidor da UBS
    return _registrar_agenda(item_id, quando, nota, s)


@_gravavel
def _registrar_agenda(item_id: str, quando: datetime, nota: str, s: dict):
    item = _caso_da_ubs(item_id, s)
    item["checkin_agendado"] = {"quando": quando.isoformat(), "nota": nota, "por": s["usuario"]}
    audit.registrar("checkin_agendado", s["usuario"], {"id": item_id, "quando": quando.isoformat()})
    return {"ok": True, "checkin_agendado": _agenda_publica(item)}


def _copiar_fila(ubs: str) -> dict:
    with _TRAVA_ESTADO:
        return deepcopy({cid: item for cid, item in FILA.items() if item.get("ubs", sessao.UBS_PADRAO) == ubs})


def _marcar_revisado(item: dict) -> None:
    """Toda ação clínica (teleconsulta ou orientações) implica que o caso já foi revisado."""
    if item.get("status") == "aguardando_revisao":
        item["status"] = "revisado"
        item.pop("reaberto_em", None)


def _status_efetivo(item: dict) -> str:
    """Garante que casos com teleconsulta/orientação em curso não exibam 'aguardando_revisao' (sem anular reaberturas)."""
    status = item.get("status") or "aguardando_revisao"
    if status != "aguardando_revisao":
        return status
    # Se houve reabertura explícita (piora, PA crítica, fato subindo prioridade) ou orientação publicada, preservar aguardando_revisao.
    if item.get("reaberto_em") or item.get("orientacao_enviada"):
        return status
    ultimo = next((h["checkin"] for h in reversed(item.get("historico") or []) if "checkin" in h), None)
    if ultimo == "piorou":
        return status
    consulta = item.get("consulta") or {}
    teve_atendimento = bool(
        item.get("sala_video")
        or item.get("rascunhos")
        or consulta.get("resumo_medico")
        or consulta.get("estado") in ("gravando", "transcrevendo", "gerando", "pronto", "erro")
    )
    return "revisado" if teve_atendimento else status


def _serializar_fila_item(x: dict, ubs: str) -> dict:
    ordem_niv = {p: i for i, p in enumerate(triagem.ORDEM)}
    motivos_ord = sorted(x["decisao"].get("motivos") or [], key=lambda m: ordem_niv.get(m.get("nivel"), 99))
    atendido_em = x.get("atendido_em") or (x.get("orientacao_enviada") or {}).get("quando")
    return {
        "id": x["id"], "ubs": ubs, "criado": x["criado"], "prioridade": x["decisao"]["prioridade"],
        "local": x["decisao"]["local"], "status": _status_efetivo(x), "motivos": motivos_ord[:3],
        "atendido_em": atendido_em if x.get("status") == "concluido" else None,
        "alarme_mostrado": bool(x["decisao"].get("ligar_192") or x.get("decisao_so_formulario") == "imediato"),
        "quem_preenche": x["quem_preenche"],
        "paciente": ({k: v for k, v in _ident.para_equipe(x["identificacao"]).items() if k in ("nome", "idade", "sexo_rotulo")}
                     if x.get("identificacao") else None),
        "barreira": (x.get("barreira") or {}).get("rotulo"), "risco_alto": x["decisao"].get("risco_alto", False),
        "alarme_contradito": any(a.get("tipo") == "alarme_contradito" for a in x["decisao"].get("avisos", [])),
        **({"aviso_fora_da_linha": aviso} if (aviso := fora_da_linha.aviso_equipe(x)) else {}),
        "ia_indisponivel": bool(x.get("erro_ia")), "ia_em_andamento": bool(x.get("ia_em_andamento")),
        "pedido_humano": bool(x["entrada"].get("pedido_humano")),
        "checkin_agendado": _agenda_publica(x),
        "lembrete_ativo": bool((x.get("lembrete") or {}).get("inscricoes")),
        "lembrete_enviado_em": (x.get("lembrete") or {}).get("enviado_em"),
        "ultimo_checkin": next(({"resposta": h["checkin"], "quem": h.get("quem", "equipe"), "quando": h.get("quando")}
                                for h in reversed(x["historico"]) if "checkin" in h), None),
        "tarefas": x["decisao"].get("tarefas", [])[-3:],
    }


@app.get("/api/acolhe/fila")
def acolhe_fila(s: dict = Depends(sessao.equipe), incluir_concluidos: bool = False):
    _verificar_silencio()
    ubs = s.get("ubs", sessao.UBS_PADRAO)
    ordem = {p: i for i, p in enumerate(triagem.ORDEM)}
    itens = sorted((x for x in _copiar_fila(ubs).values() if incluir_concluidos or x["status"] != "concluido"),
                   key=lambda x: (ordem[x["decisao"]["prioridade"]], x["criado"]))
    return [_serializar_fila_item(x, ubs) for x in itens]


@app.get("/api/acolhe/atendidos")
def acolhe_atendidos(s: dict = Depends(sessao.equipe)):
    """Casos concluídos/atendidos da UBS para a classificação 'Atendido' na fila."""
    _verificar_silencio()
    ubs = s.get("ubs", sessao.UBS_PADRAO)
    itens = sorted(
        (x for x in _copiar_fila(ubs).values() if x["status"] == "concluido"),
        key=lambda x: x.get("atendido_em") or (x.get("orientacao_enviada") or {}).get("quando") or x["criado"],
        reverse=True,
    )
    return [_serializar_fila_item(x, ubs) for x in itens]


@app.post("/api/acolhe/{item_id}/concluir")
@_gravavel
def acolhe_concluir(item_id: str, s: dict = Depends(sessao.clinico)):
    """Marca o caso como atendido (concluído), mantendo o histórico clínico e o acompanhamento."""
    item = _caso_da_ubs(item_id, s)
    agora = datetime.now(timezone.utc).isoformat()
    item["status"] = "concluido"
    item["atendido_em"] = agora
    item.pop("reaberto_em", None)
    if item.pop("sala_video", None):
        _videochamada.limpar_memoria(item["id"])
        audit.registrar("sala_video_encerrada", s["usuario"], {"id": item["id"], "motivo": "atendimento_concluido"})
    item.setdefault("historico", []).append({"concluido": True, "quem": s["perfil"], "quando": agora})
    audit.registrar("atendimento_concluido", s["usuario"], {"id": item["id"], "perfil": s["perfil"]})
    return {"id": item["id"], "status": "concluido", "atendido_em": agora}


@app.get("/api/acolhe/{item_id}")
def acolhe_item(item_id: str, s: dict = Depends(sessao.equipe)):
    with _TRAVA_ESTADO:
        item = deepcopy(_caso_da_ubs(item_id, s))
    item["status"] = _status_efetivo(item)
    if aviso := fora_da_linha.aviso_equipe(item):
        item["decisao"].setdefault("avisos", []).append({"tipo": "fora_da_linha", "mensagem": aviso})
    item["remedios_citados"] = remedios_citados(item.get("relato_mascarado") or "")
    item["identificacao"] = _ident.para_equipe(item.get("identificacao"))  # com idade calculada hoje
    item.pop("_avaliacoes_paciente", None)
    if item.get("consulta") and s.get("perfil") != "medico":
        item.pop("consulta")  # transcrição e resumo da teleconsulta são do médico
    return item


@app.get("/api/acolhe/fila/{item_id}/exportar")
def acolhe_exportar_pec(item_id: str, s: dict = Depends(sessao.clinico)):
    with _TRAVA_ESTADO:
        item = _caso_da_ubs(item_id, s)
        # Resumo clínico da teleconsulta e rascunhos não publicados são restritos ao perfil médico.
        if s.get("perfil") == "medico":
            item_exp, rasc_exp = item, RASC.db
        else:
            item_exp = deepcopy(item)
            item_exp.pop("consulta", None)
            rasc_exp = {}
        conteudo = deepcopy(pec.exportar(item_exp, _linha_do_caso(item).carregar_regras(), rasc_exp))
    try:
        audit.registrar("exportacao_pec", s["usuario"], {"id": item_id})
    except (OSError, ValueError, KeyError) as erro:
        raise HTTPException(503, "Não foi possível registrar a exportação para o PEC. Tente novamente.") from erro
    return JSONResponse(conteudo, headers={"Cache-Control": "no-store"})


@app.get("/api/acolhe/fila/{item_id}/fhir")
def acolhe_exportar_fhir(item_id: str, s: dict = Depends(sessao.clinico)):
    with _TRAVA_ESTADO:
        item = _caso_da_ubs(item_id, s)
        conteudo = fhir.exportar(item, item.get("linha") or LINHA_PADRAO)
    try:
        audit.registrar("exportacao_fhir", s["usuario"], {"id": item_id})
    except (OSError, ValueError, KeyError) as erro:
        raise HTTPException(503, "Não foi possível registrar a exportação FHIR. Tente novamente.") from erro
    return JSONResponse(conteudo, media_type="application/fhir+json")


@app.post("/api/acolhe/{item_id}/reclassificar")
def acolhe_reclassificar(item_id: str, r: Reclassificacao, s: dict = Depends(sessao.equipe)):
    item = _caso_da_ubs(item_id, s)
    if r.justificativa:
        just_sem_id = _ident.ocultar(r.justificativa, _ident.termos(item.get("identificacao")))
        justificativa = mascarar(just_sem_id, uso_local=True)[0]
    else:
        justificativa = r.justificativa
    return _registrar_reclassificacao(item_id, r, s, justificativa)


@_gravavel
def _registrar_reclassificacao(item_id: str, r: Reclassificacao, s: dict, justificativa: str | None):
    item = _caso_da_ubs(item_id, s)
    if item.get("status") == "concluido":
        raise HTTPException(409, "Atendimento já concluído não pode ser reclassificado.")
    try:
        # papel e usuário vêm da SESSÃO; o que vier no JSON é ignorado
        mud = triagem.reclassificar(item["decisao"]["prioridade"], r.nova_prioridade, r.justificativa, s["perfil"])
    except (ValueError, PermissionError) as e:
        raise HTTPException(400, str(e))
    mud["justificativa"] = justificativa
    mud["quando"] = datetime.now(timezone.utc).isoformat()
    regras = _linha_do_caso(item).carregar_regras()
    item["decisao"]["prioridade"] = r.nova_prioridade
    _ajustar_destino(regras, item)  # local, 192, teleconsulta e CFM 180d acompanham a nova prioridade
    item["historico"].append(mud)
    item["status"] = "revisado"
    item.pop("reaberto_em", None)
    _revisar_sala(item, s["usuario"])
    dec = item["decisao"]
    reg = audit.registrar("reclassificacao", s["usuario"], {"id": item_id, **mud, "local": dec["local"]})
    return {"ok": True, "registro": reg["hash"][:12], **mud, "local": dec["local"], "ligar_192": dec["ligar_192"],
            "elegivel_teleconsulta": dec["elegivel_teleconsulta"],
            "orientar_presencial_pos_tele": dec.get("orientar_presencial_pos_tele", False)}


@app.post("/api/acolhe/{item_id}/checkin")
@_gravavel
def acolhe_checkin(item_id: str, c: CheckIn, s: dict = Depends(sessao.equipe)):
    item = _caso_da_ubs(item_id, s)
    return _aplicar_checkin(item, c, s["usuario"])


def _aplicar_checkin(item: dict, c: CheckIn, usuario: str) -> dict:
    item_id = item["id"]
    acao = {"piorou": "volta_para_fila_prioritario", "barreira": "tarefa_ACS", "sem_resposta": "pendencia_busca_ativa"}.get(
        c.resposta, "segue_acompanhamento")
    dec = item["decisao"]
    if acao == "volta_para_fila_prioritario":
        # Piora sempre reabre a revisão (mesmo se já era prioritário/revisado) e tira da teleconsulta.
        if triagem.ORDEM.index(dec["prioridade"]) > 1:
            dec["prioridade"] = "prioritario"
        _ajustar_destino(_linha_do_caso(item).carregar_regras(), item)
        ja_aberta = item["status"] == "aguardando_revisao" and any(
            t.get("tarefa", "").startswith("Check-in: piorou") for t in dec.get("tarefas", []))
        item["status"] = "aguardando_revisao"
        if not ja_aberta:
            dec.setdefault("tarefas", []).append({"para": "Enfermagem", "tarefa": "Check-in: piorou. Ligar hoje e refazer as perguntas de alarme",
                                                  "detalhe": c.detalhe or "sem detalhe"})
    if acao == "tarefa_ACS":
        dec.setdefault("tarefas", []).append({"para": "ACS", "tarefa": "Check-in relatou barreira", "detalhe": c.detalhe})
    if acao == "pendencia_busca_ativa":
        dec.setdefault("tarefas", []).append({"para": "ACS", "tarefa": "Busca ativa: não respondeu ao check-in",
                                              "detalhe": c.detalhe or "tentar contato ou visita"})
    agora = datetime.now(timezone.utc).isoformat()
    item["historico"].append({"checkin": c.resposta, "acao": acao, "detalhe": c.detalhe, "quem": usuario, "quando": agora})
    agenda = item.get("checkin_agendado")
    if agenda and c.resposta != "sem_resposta" and not agenda.get("respondido_em"):
        agenda["respondido_em"] = agora
    _revisar_sala(item, usuario)
    audit.registrar("checkin", usuario, {"id": item_id, "resposta": c.resposta, "acao": acao})
    return {"ok": True, "acao": acao, "prioridade": dec["prioridade"], "local": dec["local"],
            "mensagem_paciente": dec["mensagem_paciente"] if acao == "volta_para_fila_prioritario" else None}


class Barreira(BaseModel):
    motivo: str  # trabalho | transporte | mobilidade | cuidador | outro
    quem: str = "paciente"


@app.get("/api/acolhe/barreira/motivos")
def acolhe_barreira_motivos():
    return LINHA_ATIVA.carregar_regras()["barreira"]["motivos"]


@app.post("/api/acolhe/{item_id}/barreira")
@_gravavel
def acolhe_barreira(item_id: str, b: Barreira, x_episodio: str | None = Header(None), authorization: str | None = Header(None)):
    """Paciente não consegue ir à UBS: muda COMO o cuidado chega; a prioridade só sobe."""
    item = _paciente_ou_equipe(item_id, x_episodio, authorization)
    dec = item["decisao"]
    linha = _linha_do_caso(item)
    regras = linha.carregar_regras()
    try:
        r = linha.modulo.barreira_acesso(regras, dec, b.motivo, item["entrada"].get("dias_desde_presencial"),
                                        bool(dec.get("gestante") or item["entrada"].get("gestante")))
    except ValueError as e:
        raise HTTPException(400, str(e))
    if triagem.ORDEM.index(r["prioridade"]) < triagem.ORDEM.index(dec["prioridade"]):
        dec["prioridade"] = r["prioridade"]
        item["status"] = "aguardando_revisao"
    dec["local"] = r["local"]
    dec["elegivel_teleconsulta"] = r["local"] == "teleconsulta"
    dec["motivos"].extend(r["motivos"])
    dec.setdefault("tarefas", []).extend(r["tarefas"])
    agora_bar = datetime.now(timezone.utc).isoformat()
    item["barreira"] = {"motivo": b.motivo, "rotulo": regras["barreira"]["motivos"][b.motivo],
                        "caso": r["caso"], "quem": b.quem, "quando": agora_bar}
    item["historico"].append({"barreira": b.motivo, "caso": r["caso"], "quem": b.quem, "quando": agora_bar})
    _revisar_sala(item, b.quem)
    audit.registrar("barreira_acesso", b.quem, {"id": item_id, "motivo": b.motivo, "caso": r["caso"],
                                                  "prioridade": dec["prioridade"], "local": dec["local"]})
    return {"ok": True, "mensagem_paciente": r["mensagem"], "prioridade": dec["prioridade"], "local": dec["local"],
            "ligar_192": dec["prioridade"] == "imediato", "caso": r["caso"]}


# ---------- Confirmação de FATOS (doc v2 §5.3): confirma fato relatado, nunca a triagem ----------
class Fato(BaseModel):
    campo: str
    acao: str  # confirmar | corrigir | nao_sei | pendente
    valor: str | None = None  # para alarmes: sim | nao | nao_sei
    quem: str = "paciente"    # paciente | acompanhante | acs | medico


@app.post("/api/acolhe/{item_id}/fatos")
@_gravavel
def acolhe_fato(item_id: str, f: Fato, x_episodio: str | None = Header(None), authorization: str | None = Header(None)):
    item = _paciente_ou_equipe(item_id, x_episodio, authorization)
    rotulo = {"paciente": "confirmado pelo paciente", "acompanhante": "informado pelo acompanhante",
              "acs": "confirmado com apoio do ACS", "medico": "confirmado pelo profissional"}.get(f.quem, f.quem)
    reg = {"campo": f.campo, "acao": f.acao, "valor": f.valor, "rotulo": rotulo,
           "quando": datetime.now(timezone.utc).isoformat()}
    item.setdefault("fatos", []).append(reg)
    subiu = False
    regras = _linha_do_caso(item).carregar_regras()
    antes = _decidir_item(regras, item)
    alarmes, pa_extra, campos_extra = None, None, None
    perguntas = {**regras["alarmes"], **(regras.get("perguntas_prioridade") or {}), **(regras.get("perguntas_historico") or {})}
    if f.campo in perguntas and f.valor in ("sim", "nao_sei"):
        alarmes = {**item["entrada"].get("alarmes", {}), f.campo: f.valor}
    if (f.campo in ("pa", "pa_no_texto", "pa_referida") and f.acao in ("corrigir", "confirmar") and f.valor
            and f.valor.strip().lower() not in ("nao_sei", "não sei", "nao sei")):  # "não sei" mantém a lacuna
        if triagem.ler_pa(f.valor):
            pa_extra = item.get("pa_corrigida", []) + [f.valor]
        elif f.acao == "corrigir":  # confirmar um texto ("alta") só registra; corrigir exige número
            raise HTTPException(400, "PA não reconhecida. Use o formato 150x90 ou 'nao_sei'.")
    if f.campo in ("sem_remedio", "gestacao") and f.acao in ("confirmar", "corrigir"):
        # Confirmar "presente" ou corrigir para "sim" vale; qualquer outra correção vira dúvida (nunca some em silêncio).
        v = (f.valor or "").strip().lower()
        valor = ("presente" if v in ("presente", "sim", "s") else "negado" if v in ("negado", "nao", "não", "n")
                 else "contraditorio")
        campos_extra = {f.campo: {"id": f.campo, "valor": valor, "evidencia": f"{rotulo}: {f.valor}", "status": "encontrado"}}
    if alarmes is not None or pa_extra is not None or campos_extra is not None:
        nova = _decidir_item(regras, item, alarmes, pa_extra, campos_extra)
        # Só sobe, e só se o FATO NOVO aumentou o risco. Reconfirmar o que o profissional já avaliou não desfaz o
        # rebaixamento; um alarme que muda de resposta (nao -> sim/nao_sei) é fato novo e sobe acima da decisão atual.
        alarme_novo = alarmes is not None and item["entrada"].get("alarmes", {}).get(f.campo) != f.valor
        if alarme_novo or triagem.ORDEM.index(nova["prioridade"]) < triagem.ORDEM.index(antes["prioridade"]):
            subiu = _subir(regras, item, nova)
        else:
            item["decisao"]["lacunas"] = nova["lacunas"]
            item["decisao"]["pa_lida"] = nova["pa_lida"] or item["decisao"].get("pa_lida")
        if alarmes is not None:
            item["entrada"]["alarmes"] = alarmes
        if pa_extra is not None:
            item["pa_corrigida"] = pa_extra
        if campos_extra is not None:
            item.setdefault("campos_corrigidos", {}).update(campos_extra)
    _revisar_sala(item, f.quem)
    audit.registrar("fato_" + f.acao, f.quem, {"id": item_id, "campo": f.campo, "subiu_prioridade": subiu})
    return {"ok": True, "registro": reg, "prioridade": item["decisao"]["prioridade"], "subiu_prioridade": subiu,
            "mensagem_paciente": item["decisao"]["mensagem_paciente"], "local": item["decisao"]["local"],
            "aviso": "Confirmação de fato não valida diagnóstico, classificação de risco nem teleconsulta."}


# ---------- Rascunho de orientações pós-teleconsulta (doc v2 §5.4, §9.7) ----------
from .orientacoes import Rascunhos  # noqa: E402

RASC = Rascunhos(lambda ev, u, d: audit.registrar(ev, u, d))


class SegmentoRascunho(BaseModel):
    id: str = Field(min_length=1)
    falante: str = "incerto"
    texto: str


_SEGMENTOS_RASCUNHO = TypeAdapter(list[SegmentoRascunho])


class Transcricao(BaseModel):
    participantes_concordam: bool
    segmentos: list[dict] = []  # Validamos as falas após a verificação de concordância.
    notas_medico: str = ""
    medico: str = "medico-demo"


class Aprovacao2(BaseModel):
    texto: str
    medico: str = "medico-demo"
    declaracao: bool = False
    confirmacao_reforcada: bool = False


class Envio(BaseModel):
    chave_idempotencia: str
    usuario: str = "medico-demo"
    simular_falha: bool = False


@app.post("/api/acolhe/{item_id}/orientacoes")
def orient_gerar(item_id: str, t: Transcricao, s: dict = Depends(sessao.medico)):
    item = _caso_da_ubs(item_id, s)
    audit.registrar("transcricao_" + ("consentida" if t.participantes_concordam else "recusada"), s["usuario"], {"id": item_id})
    if not t.participantes_concordam and t.segmentos:
        raise HTTPException(400, "Sem concordância dos participantes a transcrição não é usada; siga com notas manuais.")
    try:
        segmentos = _SEGMENTOS_RASCUNHO.validate_python(t.segmentos, strict=True)
    except ValidationError as e:
        raise HTTPException(422, "A transcrição veio incompleta ou inválida. Siga com notas manuais.") from e
    if len({seg.id for seg in segmentos}) != len(segmentos):
        raise HTTPException(422, "A transcrição tem trechos repetidos. Siga com notas manuais.")
    termos_ident = _ident.termos(item.get("identificacao"))
    segs = [{**seg.model_dump(), "texto": _ident.ocultar(seg.texto, termos_ident)} for seg in segmentos]
    notas_seguras = _ident.ocultar(t.notas_medico, termos_ident) if t.notas_medico else ""
    if not segs and notas_seguras:
        segs = [{"id": "n1", "falante": "medico", "texto": notas_seguras}]
    if not segs:
        raise HTTPException(400, "Nada para organizar: envie a transcrição autorizada ou notas do profissional.")
    orientar_presencial = bool(item["decisao"].get("orientar_presencial_pos_tele"))
    try:
        r = RASC.preparar(item_id, segs, notas_seguras if t.segmentos else "", orientar_presencial=orientar_presencial)
    except LLMIndisponivel as e:
        diagnostico.registrar_falha_ia(e)
        raise HTTPException(503, f"IA indisponível ({e}). Escreva as orientações manualmente.")
    return _registrar_rascunho(item_id, r, s)


@_gravavel
def _registrar_rascunho(item_id: str, r: dict, s: dict):
    item = _caso_da_ubs(item_id, s)
    _marcar_revisado(item)
    RASC.registrar(r, s["usuario"])
    item.setdefault("rascunhos", []).append(r["id"])
    return r


ASR_URL_PADRAO = "http://127.0.0.1:8767"
LIMITE_AUDIO = 60 * 1024 * 1024


class SegmentoASR(BaseModel):
    inicio: FiniteFloat
    fim: FiniteFloat
    texto: str


class RespostaASR(BaseModel):
    segmentos: list[SegmentoASR]
    duracao: FiniteFloat | None = None
    segundos: FiniteFloat | None = None


def _asr(audio: bytes, tipo: str) -> dict:
    """Envia o áudio ao serviço de transcrição LOCAL (faster-whisper na GPU da UBS). Nada sai do computador."""
    import urllib.error
    import urllib.request
    url = env("ASR_URL", ASR_URL_PADRAO).rstrip("/") + "/transcrever"
    req = urllib.request.Request(url, data=audio, headers={"Content-Type": tipo or "application/octet-stream"}, method="POST")
    try:
        # Serviço local: ignora proxy do sistema (proxy corporativo em 127.0.0.1 devolveria erro enganoso).
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req, timeout=600) as r:
            return RespostaASR.model_validate_json(r.read(), strict=True).model_dump()
    except ValidationError as e:
        raise HTTPException(503, "O serviço de voz retornou uma resposta inválida. Siga com notas manuais.") from e
    except urllib.error.HTTPError as e:
        if e.code in (400, 413, 422):  # o serviço leu e recusou ESTE áudio
            raise HTTPException(422, "Não foi possível ler o áudio gravado. Siga com notas manuais.") from e
        raise HTTPException(503, "Transcrição local indisponível (serviço de voz com erro). Siga com notas manuais.") from e
    except OSError as e:
        raise HTTPException(503, "Transcrição local indisponível (serviço de voz desligado). Siga com notas manuais.") from e


@app.post("/api/acolhe/{item_id}/transcrever")
async def transcrever(item_id: str, request: Request, falante: Literal["medico", "paciente"],
                      concordam: bool = False, s: dict = Depends(sessao.medico)):
    """Uma trilha de áudio da teleconsulta (microfone do médico OU áudio da chamada, com a fala do paciente).
    O áudio só existe em memória durante a transcrição e é descartado; a auditoria guarda duração, não conteúdo."""
    item = _caso_da_ubs(item_id, s)
    if item.get("sala_video") and not _videochamada._transcricao_ligada(item):
        raise HTTPException(409, "Aguarde a concordância do médico e do paciente para transcrever.")
    if not concordam:
        raise HTTPException(400, "Sem a concordância dos participantes a consulta não é transcrita.")
    audio = await request.body()
    if not audio:
        raise HTTPException(400, "Nenhum áudio foi gravado nesta trilha.")
    if len(audio) > LIMITE_AUDIO:
        raise HTTPException(413, "Gravação longa demais para esta demonstração.")
    from starlette.concurrency import run_in_threadpool
    r = await run_in_threadpool(_asr, audio, request.headers.get("content-type", ""))
    del audio
    segs = [{"falante": falante, "inicio": x["inicio"], "fim": x["fim"], "texto": x["texto"]} for x in r.get("segmentos", [])]
    audit.registrar("transcricao_local", s["usuario"], {"id": item_id, "falante": falante, "duracao_s": r.get("duracao"),
                                                       "segmentos": len(segs), "audio_descartado": True})
    return {"segmentos": segs, "duracao": r.get("duracao"), "segundos": r.get("segundos")}


def _caso_do_rascunho(rid: str, s: dict) -> dict:
    rascunho = RASC.db.get(rid)
    if rascunho is None:
        raise HTTPException(404, "Caso não encontrado.")
    return _caso_da_ubs(rascunho["episodio"], s)


@app.get("/api/orientacoes/{rid}")
@_gravavel
def orient_ver(rid: str, s: dict = Depends(sessao.medico)):
    _caso_do_rascunho(rid, s)
    return RASC.abrir(rid, s["usuario"])


@app.post("/api/orientacoes/{rid}/aprovar")
@_gravavel
def orient_aprovar(rid: str, a: Aprovacao2, s: dict = Depends(sessao.medico)):
    item = _caso_do_rascunho(rid, s)
    try:
        res = RASC.aprovar(rid, a.texto, s["usuario"], a.declaracao, a.confirmacao_reforcada)
        _marcar_revisado(item)
        return res
    except PermissionError as e:
        raise HTTPException(409, {"requer_confirmacao_reforcada": True, "mensagem":
            "Você está aprovando um rascunho gerado por IA sem alterações. Ele pode conter erros ou omissões e exige "
            "revisão humana integral. Confirme que leu e revisou todas as orientações e que elas correspondem à sua "
            "decisão clínica."} if "REFORCADA" in str(e) else str(e))
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.post("/api/orientacoes/{rid}/salvar")
@_gravavel
def orient_salvar(rid: str, a: Aprovacao2, s: dict = Depends(sessao.medico)):
    item = _caso_do_rascunho(rid, s)
    res = RASC.salvar(rid, a.texto, s["usuario"])
    _marcar_revisado(item)
    return res


@app.post("/api/orientacoes/{rid}/enviar")
@_gravavel
def orient_enviar(rid: str, e: Envio, s: dict = Depends(sessao.medico)):
    item = _caso_do_rascunho(rid, s)
    try:
        res = RASC.enviar(rid, e.chave_idempotencia, s["usuario"], e.simular_falha)
    except PermissionError as err:
        raise HTTPException(409, str(err))
    publicada = item.get("orientacao_enviada")
    if (res["estado"] == "enviado" and not res.get("repetido")
            and not (publicada and publicada["rascunho"] == rid and publicada["versao"] >= res["versao"])):
        # O paciente vê a CÓPIA imutável da versão aprovada e enviada; repetição de envio nunca republica.
        item["orientacao_enviada"] = {"texto": res["texto"], "versao": res["versao"], "hash": res["hash"],
                                     "quando": res["quando"], "rascunho": rid}
        ultimo_checkin = next((h["checkin"] for h in reversed(item.get("historico") or []) if "checkin" in h), None)
        reaberto = item.get("status") == "aguardando_revisao" and (item.get("reaberto_em") or ultimo_checkin == "piorou")
        if not reaberto:
            item["status"] = "concluido"  # sai da fila ativa do médico e segue no acompanhamento; "Piorei" reabre
            item["atendido_em"] = res["quando"]
            item.pop("reaberto_em", None)
        # Piora ou PA crítica DEPOIS da aprovação: publica o texto aprovado, mas o caso segue na fila até a equipe revisar.
        audit.registrar("orientacao_publicada", s["usuario"], {"id": item["id"], "rascunho": rid, "versao": res["versao"],
                                                               "hash": res["hash"][:16]})
    return {k: v for k, v in res.items() if k not in ("texto", "hash", "repetido")}  # repetir devolve a mesma resposta


class EmailOrientacoes(BaseModel):
    versao: int = Field(ge=1)


class EmailAviso(BaseModel):
    tipo: Literal["auto", "atendimento", "teleconsulta"] = "auto"


@app.post("/api/acolhe/{item_id}/email-aviso")
def acolhe_email_aviso(item_id: str, e: EmailAviso | None = None, s: dict = Depends(sessao.equipe)):
    """Envia por e-mail um aviso neutro de atendimento ou teleconsulta com link pessoal (7 dias), sem texto clínico."""
    pedido = e or EmailAviso()
    with _TRAVA_ESTADO:
        item = _caso_da_ubs(item_id, s)
        destino = (item.get("identificacao") or {}).get("email")
        if not destino:
            raise HTTPException(409, "Este atendimento ainda não tem e-mail cadastrado.")
        sala_ativa = bool(item.get("sala_video") and not _sala_bloqueada(item))
        if pedido.tipo == "teleconsulta":
            eh_tele = not _sala_bloqueada(item)
        elif pedido.tipo == "atendimento":
            eh_tele = False
        else:
            eh_tele = sala_ativa
        chave = ("aviso", item["id"])
        if chave in _EMAILS_EM_ENVIO:
            raise HTTPException(409, "O envio deste e-mail já está em andamento.")
        _EMAILS_EM_ENVIO.add(chave)
    try:
        origem = email_retorno.origem_publica()
        with _alterar_estado():
            token = _emitir_link(item["id"])
        email_retorno.enviar_aviso_atendimento(
            destino, f"{origem}/static/acolhe/cuidado.html#{token}", teleconsulta=eh_tele,
        )
        agora = datetime.now(timezone.utc).isoformat()
        tipo_enviado = "teleconsulta" if eh_tele else "atendimento"
        with _alterar_estado():
            if item["id"] in FILA:
                FILA[item["id"]]["aviso_email_enviado_em"] = agora
            audit.registrar("aviso_email_enviado", s["usuario"], {"id": item["id"], "tipo": tipo_enviado})
        return {"enviado_em": agora, "tipo": tipo_enviado}
    except email_retorno.EmailIndisponivel as erro:
        raise HTTPException(503, str(erro)) from erro
    finally:
        with _TRAVA_ESTADO:
            _EMAILS_EM_ENVIO.discard(chave)


@app.post("/api/orientacoes/{rid}/email")
def orient_email(rid: str, e: EmailOrientacoes, s: dict = Depends(sessao.medico)):
    """Envia por e-mail um link pessoal novo (7 dias) para a versão publicada. A mensagem não leva texto clínico."""
    with _TRAVA_ESTADO:
        item = _caso_do_rascunho(rid, s)
        publicada = item.get("orientacao_enviada") or {}
        if publicada.get("rascunho") != rid or publicada.get("versao") != e.versao:
            raise HTTPException(409, "Publique esta versão das orientações antes de enviar o e-mail.")
        if publicada.get("email_enviado_em"):
            return {"enviado_em": publicada["email_enviado_em"], "repetido": True}
        destino = (item.get("identificacao") or {}).get("email")
        if not destino:
            raise HTTPException(409, "Este atendimento ainda não tem e-mail cadastrado.")
        chave = (item["id"], rid, e.versao)
        if chave in _EMAILS_EM_ENVIO:
            raise HTTPException(409, "O envio deste e-mail já está em andamento.")
        _EMAILS_EM_ENVIO.add(chave)
    try:
        origem = email_retorno.origem_publica()
        with _alterar_estado():
            token = _emitir_link(item["id"])
        email_retorno.enviar_orientacoes(destino, f"{origem}/static/acolhe/cuidado.html#{token}")
        agora = datetime.now(timezone.utc).isoformat()
        with _alterar_estado():
            atual = FILA[item["id"]].get("orientacao_enviada") or {}
            if (atual.get("rascunho"), atual.get("versao")) == (rid, e.versao):
                atual["email_enviado_em"] = agora
            audit.registrar("orientacao_email_enviado", s["usuario"], {"id": item["id"], "rascunho": rid, "versao": e.versao})
        return {"enviado_em": agora, "repetido": False}
    except email_retorno.EmailIndisponivel as erro:
        raise HTTPException(503, str(erro)) from erro
    finally:
        with _TRAVA_ESTADO:
            _EMAILS_EM_ENVIO.discard(chave)


# ---------- Sala de vídeo (Jitsi hospedado pela própria rede, sem conta para o paciente) ----------
def _sala_bloqueada(item: dict) -> str | None:
    """A regra decide se cabe vídeo; o servidor não abre sala fora dela (o botão escondido não basta)."""
    dec = item["decisao"]
    if dec.get("ligar_192"):
        return "Caso com sinal de alarme: oriente ligar 192 agora. Não abra teleconsulta."
    if not dec.get("elegivel_teleconsulta"):
        return "Teleconsulta não liberada pela regra atual. Encaminhe para atendimento presencial ou reclassifique com justificativa."
    return None


def _revisar_sala(item: dict, quem: str) -> None:
    """Se o caso piorou ou mudou de destino, a sala aberta fecha e some do link do paciente."""
    if item.get("sala_video") and _sala_bloqueada(item):
        item.pop("sala_video")
        _videochamada.limpar_memoria(item["id"])  # áudio e sinais da sala que fechou não ficam na memória
        audit.registrar("sala_video_encerrada", quem, {"id": item["id"], "motivo": "caso_deixou_de_ser_elegivel"})


@app.post("/api/acolhe/{item_id}/sala")
@_gravavel
def sala_abrir(item_id: str, s: dict = Depends(sessao.medico)):
    """O médico abre a sala. O nome é aleatório e não leva dado do paciente; o paciente entra pelo próprio link."""
    item = _caso_da_ubs(item_id, s)
    if motivo := _sala_bloqueada(item):
        raise HTTPException(409, motivo)
    if item["status"] == "concluido":
        raise HTTPException(409, "O atendimento já foi concluído. Consulte o acompanhamento.")
    if (item.get("consulta") or {}).get("estado") in {"transcrevendo", "gerando"}:
        raise HTTPException(409, "Aguarde o processamento da consulta antes de abrir outra sala.")
    if not item.get("sala_video"):
        item["sala_video"] = {"nome": f"acolheaps-{secrets.token_hex(8)}", "criada": datetime.now(timezone.utc).isoformat()}
        audit.registrar("sala_video_aberta", s["usuario"], {"id": item_id})
    _marcar_revisado(item)
    return {"sala": item["sala_video"]["nome"], "modo": "webrtc"}


@app.post("/api/acolhe/{item_id}/sala/link")
@_gravavel
def sala_link(item_id: str, s: dict = Depends(sessao.medico)):
    """Gera um link pessoal novo para o paciente entrar (quando ele perdeu o link do acolhimento)."""
    item = _caso_da_ubs(item_id, s)
    if not item.get("sala_video") or _sala_bloqueada(item):
        raise HTTPException(409, "Abra a sala de vídeo antes de compartilhar o link.")
    try:
        origem = email_retorno.origem_publica()
    except email_retorno.EmailIndisponivel:
        if env("ACOLHE_PUBLIC_URL").strip():
            raise HTTPException(503, "O endereço público do AcolheAPS está inválido.") from None
        origem = ""
    token = _emitir_link(item_id)
    audit.registrar("sala_link_gerado", s["usuario"], {"id": item_id})
    return {"paciente": f"{origem}/static/acolhe/cuidado.html#{token}",
            "medico": f"{origem}/static/acolhe/teleconsulta.html?id={item_id}"}


@app.post("/api/acolhe/{item_id}/sala/encerrar")
@_gravavel
def sala_encerrar(item_id: str, s: dict = Depends(sessao.medico)):
    item = _caso_da_ubs(item_id, s)
    if item.pop("sala_video", None):
        _videochamada.limpar_memoria(item_id)
        _marcar_revisado(item)
        audit.registrar("sala_video_encerrada", s["usuario"], {"id": item_id})
    return {"ok": True}


# ---------- Link do paciente: ver a orientação aprovada e responder o acompanhamento (sem conta) ----------
class CheckInPaciente(BaseModel):
    resposta: Literal["melhorou", "igual", "piorou"]


class AvaliacaoPaciente(BaseModel):
    model_config = ConfigDict(extra="forbid")

    facilidade: Literal["facil", "medio", "dificil"]
    momento: Literal["acolhimento", "orientacao"]


@app.get("/api/paciente/episodio")
@_gravavel
def paciente_episodio(item: dict = Depends(episodio)):
    """Só o que é do paciente: mensagem, estado e a orientação ENVIADA. Nunca relato, regras, notas ou rascunho."""
    item = FILA[item["id"]]
    dec, env_ = item["decisao"], item.get("orientacao_enviada")
    status_ef = _status_efetivo(item)
    estado = (
        "orientacao_disponivel" if env_
        else ("concluido" if status_ef == "concluido" else ("em_revisao" if status_ef == "aguardando_revisao" else "revisado"))
    )
    em_revisao_urgente = bool(env_ and status_ef == "aguardando_revisao")
    # Uma linha por mudança de estado/versão (não por recarga): "Ver se já chegou" não esconde eventos clínicos.
    visto = [estado, env_["versao"] if env_ else None]
    if item.get("_visto_paciente") != visto:
        item["_visto_paciente"] = visto
        audit.registrar("link_paciente_aberto", "paciente", {"id": item["id"], "estado": estado})
        if env_:
            audit.registrar("orientacao_vista", "paciente", {"id": item["id"], "versao": env_["versao"]})
    return {"estado": estado, "em_revisao_urgente": em_revisao_urgente,
            "mensagem_paciente": dec["mensagem_paciente"], "ligar_192": dec["ligar_192"],
            "local": dec["local"], "orientacao": ({"texto": env_["texto"], "quando": env_["quando"]} if env_ else None),
            "checkins": [h["checkin"] for h in item["historico"] if h.get("checkin") in ("melhorou", "igual", "piorou")],
            "avaliacoes_respondidas": list(item.get("_avaliacoes_paciente", {})),
            "sala_video": (item.get("sala_video") or {}).get("nome"),
            "consulta": _videochamada.estado_paciente(item),
            "medicoes": (item.get("medicoes") or [])[-10:],
            "plano_cuidado": _longitudinal.plano_para_paciente(item),
            "proximo_checkin": (a["quando"] if (a := item.get("checkin_agendado")) and not a.get("respondido_em") else None)}


@app.post("/api/paciente/avaliacao")
@_gravavel
def paciente_avaliacao(a: AvaliacaoPaciente, item: dict = Depends(episodio)):
    caso = FILA[item["id"]]
    if a.momento == "orientacao" and not caso.get("orientacao_enviada"):
        raise HTTPException(409, "As orientações da consulta ainda não chegaram.")
    avaliacoes = caso.setdefault("_avaliacoes_paciente", {})
    if a.momento not in avaliacoes:
        audit.registrar("avaliacao_paciente_recebida", "paciente", {"ubs": caso.get("ubs", sessao.UBS_PADRAO)})
        avaliacoes[a.momento] = a.facilidade
    return {"ok": True}


@app.post("/api/paciente/checkin")
@_gravavel
def paciente_checkin(c: CheckInPaciente, item: dict = Depends(episodio)):
    r = _aplicar_checkin(FILA[item["id"]], CheckIn(resposta=c.resposta, detalhe="respondido pelo paciente no link"), "paciente")
    msg = {"melhorou": "Que bom. Continue seguindo as orientações. A equipe segue acompanhando você.",
           "igual": "Obrigado por avisar. Continue seguindo as orientações. Se piorar, responda de novo ou procure a UBS.",
           "piorou": "Avisamos a equipe da UBS: seu caso voltou para a fila como prioridade."}[c.resposta]
    return {"ok": True, "mensagem": msg, "ligar_192": r["prioridade"] == "imediato",
            "alerta_192": "Se tiver dor no peito, falta de ar, boca torta, fraqueza de um lado ou desmaio, ligue 192 agora."}


@app.post("/api/orientacoes/{rid}/descartar-trechos")
@_gravavel
def orient_descartar(rid: str, s: dict = Depends(sessao.medico)):
    item = _caso_do_rascunho(rid, s)
    consulta = item.get("consulta")
    if isinstance(consulta, dict) and consulta.get("orientacoes_id") == rid:
        consulta["segmentos"] = []
        resumo = consulta.get("resumo_medico")
        if isinstance(resumo, dict):
            for secao in ("motivo", "pontos", "decisoes", "pendencias"):
                for entrada in resumo.get(secao) or []:
                    if isinstance(entrada, dict) and "evidencia" in entrada:
                        entrada["evidencia"] = None
    return RASC.descartar_trechos(rid, s["usuario"])


# ---------- Conversa com o paciente (IA generativa; segurança fora da IA, ver app/conversa.py) ----------
class Mensagem(BaseModel):
    papel: Literal["pessoa", "assistente"]
    texto: str = Field("", max_length=2000)


class TurnoAcolhimento(BaseModel):
    consentimento: bool
    quem_preenche: str = "paciente"
    alarmes: dict[str, str] = {}
    historico: list[Mensagem] = Field(default_factory=list, max_length=60)
    perguntados: list[str] = []  # perguntas fixas já refeitas nesta conversa (não repete)
    # Nome, nascimento, celular e e-mail da identificação: só para apagar do texto ANTES da IA. Não são guardados nem auditados.
    ocultar: list[str] = Field(default_factory=list, max_length=4)

    @field_validator("ocultar")
    @classmethod
    def _ocultar(cls, v: list[str]) -> list[str]:
        return [str(x)[:200] for x in v if x]


@rotas_publicas.post("/api/conversa/acolhimento")
def conversa_acolhimento(t: TurnoAcolhimento, request: Request):
    """Um turno do acolhimento guiado. Nada é guardado: o navegador manda o histórico e recebe a próxima fala."""
    if not t.consentimento:
        raise HTTPException(400, "Sem consentimento não registramos o relato. Em caso de urgência ligue 192.")
    espera = request.state.espera_publica
    try:
        nasc_ocultar = next((x for x in t.ocultar if re.fullmatch(r"\d{4}-\d{2}-\d{2}|\d{2}/\d{2}/\d{4}", x)), None)
        email_ocultar = next((x for x in t.ocultar if "@" in x), None)
        cel_ocultar = next((x for x in t.ocultar if x != nasc_ocultar and sum(c.isdigit() for c in x) >= 8), None)
        nome_ocultar = next((x for x in t.ocultar if x not in (nasc_ocultar, email_ocultar, cel_ocultar)), None)
        r = conversa.turno_acolhimento(LINHA_ATIVA.carregar_regras(), [m.model_dump() for m in t.historico], t.alarmes,
                                       t.quem_preenche, t.perguntados, antes_da_ia=partial(verificar_cota_conversa, espera),
                                       ocultar=_ident.termos(nome=nome_ocultar, nascimento=nasc_ocultar,
                                                             celular=cel_ocultar, email=email_ocultar))
    except LLMIndisponivel as e:
        diagnostico.registrar_falha_ia(e)
        raise HTTPException(503, "O assistente está indisponível agora. Escreva do seu jeito no campo de texto.")
    if espera is None and (r["confirmar"] or r["bloqueada"]):  # sem conteúdo: só o que aconteceu
        audit.registrar("conversa_" + ("pergunta_fixa_refeita" if r["confirmar"] else "resposta_bloqueada"), "paciente",
                        {"campo": (r["confirmar"] or {}).get("id"), "motivo": r["bloqueada"], "origem": r["origem"]})
    return r


class AjudaPergunta(BaseModel):
    pergunta_id: str
    duvida: str = Field("", max_length=2000)


@rotas_publicas.post("/api/conversa/pergunta")
def conversa_pergunta(a: AjudaPergunta, request: Request):
    """ "Não entendi": a IA explica a pergunta com outras palavras; o lembrete de qual botão tocar é fixo."""
    regras = LINHA_ATIVA.carregar_regras()
    if a.pergunta_id not in conversa.perguntas(regras):
        raise HTTPException(404, "Pergunta não encontrada.")
    resposta = conversa.ajuda_pergunta(regras, a.pergunta_id, a.duvida,
                                       antes_da_ia=partial(verificar_cota_conversa, request.state.espera_publica))
    if resposta["origem"] == "fixa":  # Explicação padrão após indisponibilidade da IA.
        diagnostico.registrar_falha_ia()
    return resposta


class DuvidaPaciente(BaseModel):
    pergunta: str = Field(..., min_length=1, max_length=2000)
    historico: list[Mensagem] = Field(default_factory=list, max_length=20)


@app.post("/api/paciente/duvida")
def paciente_duvida(d: DuvidaPaciente, item: dict = Depends(episodio)):
    """Tira dúvidas SÓ sobre a orientação aprovada e enviada. Fora do texto, manda perguntar à equipe."""
    with _TRAVA_ESTADO:
        caso = FILA[item["id"]]
        env_ = caso.get("orientacao_enviada")
        ident = caso.get("identificacao")
    if not env_:
        raise HTTPException(409, "As orientações da consulta ainda não chegaram. Quando chegarem, você pode tirar dúvidas aqui.")
    try:
        r = conversa.duvida_orientacao(_linha_do_caso(caso).carregar_regras(), env_["texto"], [m.model_dump() for m in d.historico], d.pergunta,
                                      ocultar=_ident.termos(ident))
    except LLMIndisponivel as e:
        diagnostico.registrar_falha_ia(e)
        raise HTTPException(503, "O assistente está indisponível agora. Leia as orientações acima ou pergunte à equipe da UBS.")
    audit.registrar("duvida_paciente", "paciente", {"id": item["id"], "versao": env_["versao"], "origem": r["origem"],
                                                    "alarme": r["alarme"], "fora_do_texto": r["fora_do_texto"],
                                                    "bloqueada": r["bloqueada"]})
    return r


def _registros_da_ubs(ubs: str, casos: dict, cadeia: list[dict]) -> list[dict]:
    with _TRAVA_ESTADO:
        rascunhos = {rid for rid, r in RASC.db.items() if r["episodio"] in casos}
    registros = []
    for registro in cadeia:
        dados = registro["dados"]
        cid = dados.get("id") or dados.get("episodio")
        if cid:
            pertence = cid in casos
        elif rid := dados.get("rascunho"):
            pertence = rid in rascunhos
        else:
            # Eventos sem caso das rotas públicas e do histórico pertencem à entrada padrão.
            pertence = dados.get("ubs", sessao.UBS_PADRAO) == ubs
        if pertence:
            registros.append(registro)
    return registros


@app.get("/api/auditoria")
def api_auditoria(s: dict = Depends(sessao.clinico)):
    ubs = s.get("ubs", sessao.UBS_PADRAO)
    casos = _copiar_fila(ubs)
    cadeia = audit.ler_cadeia()
    registros = _registros_da_ubs(ubs, casos, cadeia)
    return {"integro": audit.verificar_integridade(cadeia), "registros": registros[-30:]}


DIAGNOSTICOS = diagnostico_territorio.DiagnosticosTerritorio(lambda ev, u, d: audit.registrar(ev, u, d))


class AcaoDiagnosticoIn(BaseModel):
    id: str | None = None
    eixo: str
    titulo: str = Field("", max_length=200)
    descricao: str = Field("", max_length=1000)
    indicador_origem: str = Field("", max_length=160)
    evidencia_indicador: str = Field("", max_length=400)
    publico_alvo: str = Field("", max_length=300)


class DiagnosticoSalvarIn(BaseModel):
    diagnostico_situacional: str = Field("", max_length=4000)
    destaques_chave: list[str] = Field(default_factory=list, max_length=12)
    acoes_sugeridas: list[AcaoDiagnosticoIn] = Field(default_factory=list, max_length=16)
    limitacoes: str = Field("", max_length=1500)


class DiagnosticoAprovarIn(DiagnosticoSalvarIn):
    declaracao: bool = False


def _agregados_territorio_ubs(ubs: str) -> dict:
    _verificar_silencio()
    casos = _copiar_fila(ubs)
    return diagnostico_territorio.montar_agregados(ubs, casos, _registros_da_ubs(ubs, casos, audit.ler_cadeia()))


@app.get("/api/painel")
def painel_ubs(s: dict = Depends(sessao.clinico)):
    _verificar_silencio()
    ubs = s.get("ubs", sessao.UBS_PADRAO)
    casos = _copiar_fila(ubs)
    cadeia = audit.ler_cadeia()
    registros = _registros_da_ubs(ubs, casos, cadeia)
    indicadores = painel.indicadores(casos, registros, auditoria_integra=audit.verificar_integridade(cadeia))
    indicadores["custo_ia"] = painel.custos_ia()
    return indicadores


@app.get("/api/painel/diagnostico")
def painel_diagnostico_obter(s: dict = Depends(sessao.clinico)):
    ubs = s.get("ubs", sessao.UBS_PADRAO)
    agregados = _agregados_territorio_ubs(ubs)
    graficos = diagnostico_territorio.dados_graficos(agregados)
    teto_atingido, custo_ia = diagnostico_territorio.teto_ia_atingido()
    if teto_atingido:
        return {
            "ubs": ubs,
            "agregados": agregados,
            "graficos": graficos,
            "indicadores_rotulos": diagnostico_territorio.INDICADORES_ROTULOS,
            "eixos_rotulos": diagnostico_territorio.ROTULOS_EIXO,
            "custo_ia": custo_ia,
            "ia_disponivel": False,
            "modo_somente_numeros": True,
            "motivo_ia_indisponivel": "Teto mensal de IA atingido. O painel exibe apenas os números e gráficos.",
            "rascunho": None,
            "publicado": None,
        }
    with _TRAVA_ESTADO:
        estado = DIAGNOSTICOS.obter(ubs)
    return {
        "ubs": ubs,
        "agregados": agregados,
        "graficos": graficos,
        "indicadores_rotulos": diagnostico_territorio.INDICADORES_ROTULOS,
        "eixos_rotulos": diagnostico_territorio.ROTULOS_EIXO,
        "custo_ia": custo_ia,
        "ia_disponivel": True,
        "modo_somente_numeros": False,
        "motivo_ia_indisponivel": None,
        "rascunho": estado["rascunho"],
        "publicado": estado["publicado"],
    }


@app.post("/api/painel/diagnostico/gerar")
def painel_diagnostico_gerar(s: dict = Depends(sessao.clinico)):
    ubs = s.get("ubs", sessao.UBS_PADRAO)
    agregados = _agregados_territorio_ubs(ubs)
    try:
        rascunho = DIAGNOSTICOS.preparar(agregados)
    except LLMIndisponivel as erro:
        diagnostico.registrar_falha_ia(erro)
        raise HTTPException(
            503,
            f"IA indisponível ({erro}). O painel continua exibindo os números e gráficos do território.",
        ) from erro
    return _registrar_diagnostico_gerado(ubs, rascunho, s)


@_gravavel
def _registrar_diagnostico_gerado(ubs: str, rascunho: dict, s: dict):
    return DIAGNOSTICOS.registrar_rascunho(ubs, rascunho, s["usuario"])


@app.post("/api/painel/diagnostico/salvar")
@_gravavel
def painel_diagnostico_salvar(body: DiagnosticoSalvarIn, s: dict = Depends(sessao.clinico)):
    ubs = s.get("ubs", sessao.UBS_PADRAO)
    agregados = _agregados_territorio_ubs(ubs)
    return DIAGNOSTICOS.salvar(
        ubs,
        agregados,
        body.diagnostico_situacional,
        body.destaques_chave,
        [a.model_dump() for a in body.acoes_sugeridas],
        body.limitacoes,
        s["usuario"],
    )


@app.post("/api/painel/diagnostico/aprovar")
@_gravavel
def painel_diagnostico_aprovar(body: DiagnosticoAprovarIn, s: dict = Depends(sessao.clinico)):
    ubs = s.get("ubs", sessao.UBS_PADRAO)
    agregados = _agregados_territorio_ubs(ubs)
    try:
        return DIAGNOSTICOS.aprovar(
            ubs,
            agregados,
            body.diagnostico_situacional,
            body.destaques_chave,
            [a.model_dump() for a in body.acoes_sugeridas],
            body.limitacoes,
            body.declaracao,
            s["usuario"],
            s["perfil"],
        )
    except ValueError as erro:
        raise HTTPException(400, str(erro)) from erro


@app.post("/api/painel/diagnostico/publicar")
@_gravavel
def painel_diagnostico_publicar(s: dict = Depends(sessao.clinico)):
    ubs = s.get("ubs", sessao.UBS_PADRAO)
    agregados = _agregados_territorio_ubs(ubs)
    try:
        return DIAGNOSTICOS.publicar(ubs, agregados, s["usuario"], s["perfil"])
    except PermissionError as erro:
        raise HTTPException(409, str(erro)) from erro
    except ValueError as erro:
        raise HTTPException(400, str(erro)) from erro


app.include_router(rotas_publicas)

# Lembretes do check-in no celular (Web Push sem conteúdo; ver app/lembretes.py).
# Recebe o FILA real (grava a inscrição do aparelho); toda mudança passa por _alterar_estado.
from . import lembretes as _lembretes  # noqa: E402


def _autorizar_lembrete_equipe(request: Request):
    # Só a rota de envio pela equipe tem item_id. As do paciente usam o token do episódio.
    if item_id := request.path_params.get("item_id"):
        _caso_da_ubs(item_id, sessao.equipe(request.headers.get("Authorization")))


app.include_router(_lembretes.rotas(lambda: FILA, episodio, _alterar_estado),
                   dependencies=[Depends(_autorizar_lembrete_equipe)])

# Videochamada WebRTC 1:1 (ICE, sinalização, concordância, áudio e encerramento; ver app/videochamada.py).
from . import videochamada as _videochamada  # noqa: E402

app.include_router(_videochamada.rotas(lambda: FILA, episodio, _alterar_estado, lambda: RASC))

# Acompanhamento longitudinal (medições, plano acompanhável, resumo pré-consulta e exceções; ver app/longitudinal.py).
from . import longitudinal as _longitudinal  # noqa: E402

app.include_router(_longitudinal.rotas(
    lambda: FILA, episodio, _caso_da_ubs, _linha_do_caso, _alterar_estado,
    ajustar_destino=_ajustar_destino, revisar_sala=_revisar_sala,
))
