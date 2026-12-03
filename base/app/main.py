"""API FastAPI. Rode com:  uvicorn app.main:app --reload  (dentro da pasta base/)"""
from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from . import audit, rules
from .config import ROOT, env, load_task
from .extract import extrair
from .llm import LLMIndisponivel
from .rag import indice

app = FastAPI(title="IA Med — base")
app.mount("/static", StaticFiles(directory=ROOT / "web"), name="static")


class EntradaTexto(BaseModel):
    texto: str


class Aprovacao(BaseModel):
    usuario: str = "profissional-demo"
    texto: str
    campos: list[dict]
    justificativa: str | None = None


@app.get("/")
def home():
    return FileResponse(ROOT / "web" / "index.html")


@app.get("/api/tarefa")
def tarefa():
    t = load_task()
    return {"nome": t.nome, "descricao": t.descricao, "usuario": t.usuario, "aviso": t.aviso,
            "campos": [c.model_dump() for c in t.campos], "provider": env("LLM_PROVIDER", "anthropic"),
            "exemplos": t.extras.get("exemplos", [])}


@app.post("/api/extrair")
def api_extrair(e: EntradaTexto):
    t = load_task()
    try:
        res = extrair(t, e.texto)
    except LLMIndisponivel as err:
        raise HTTPException(503, f"IA indisponível: {err}. O formulário manual continua funcionando.")
    res["alertas"] = rules.avaliar(rules.carregar(t.path(t.regras)), res["texto"], res["campos"])
    if t.corpus_dir:
        idx = indice(str(t.path(t.corpus_dir)))
        for c in res["campos"]:
            q = f"{c['rotulo']} {c['valor'] or ''}"
            c["referencias"] = idx.buscar(q, k=2)
    audit.registrar("extracao", "sistema", {"origem": res["origem_llm"], "bloqueados": res["bloqueados"],
                                            "pendencias": res["pendencias_obrigatorias"]})
    return res


@app.get("/api/buscar")
def api_buscar(q: str, k: int = 4):
    t = load_task()
    if not t.corpus_dir:
        return []
    return indice(str(t.path(t.corpus_dir))).buscar(q, k)


@app.post("/api/aprovar")
def api_aprovar(a: Aprovacao):
    reg = audit.registrar("aprovacao", a.usuario, {"campos": a.campos, "justificativa": a.justificativa})
    return {"ok": True, "registro": reg["hash"][:12]}


# ---------------- AcolheAPS (hipertensão) ----------------
from datetime import datetime, timezone  # noqa: E402
from uuid import uuid4  # noqa: E402

from . import triagem  # noqa: E402

ACOLHE_TASK = "configs/acolhe_has.yaml"
FILA: dict[str, dict] = {}  # protótipo: memória do processo (dados sintéticos)


class Acolhimento(BaseModel):
    consentimento: bool
    quem_preenche: str = "paciente"  # paciente | familiar | acs
    alarmes: dict[str, str] = {}     # id -> sim | nao | nao_sei
    relato: str = ""
    pa_referida: str | None = None
    dias_desde_presencial: int | None = None
    gestante: bool | None = None


class Reclassificacao(BaseModel):
    nova_prioridade: str
    justificativa: str | None = None
    papel: str = "enfermeiro"
    usuario: str = "enfermeiro-demo"


class CheckIn(BaseModel):
    resposta: str  # melhorou | igual | piorou | barreira | sem_resposta
    detalhe: str | None = None


def _regras_has():
    return triagem.carregar_regras(ROOT / "configs/triagem_has.yaml")


@app.get("/api/acolhe/perguntas")
def acolhe_perguntas():
    r = _regras_has()
    return {"alarmes": r["alarmes"], "mensagem_alarme": r["mensagens"]["imediato"]}


@app.post("/api/acolhe/entrada")
def acolhe_entrada(a: Acolhimento):
    if not a.consentimento:
        raise HTTPException(400, "Sem consentimento não registramos o relato. Em caso de urgência ligue 192.")
    regras = _regras_has()
    # 1) Alarme no formulário decide ANTES da IA: resposta imediata, sem esperar o LLM.
    pre = triagem.decidir(regras, a.alarmes, [], a.pa_referida, a.dias_desde_presencial, a.gestante)
    extr, erro_ia = None, None
    if a.relato.strip():
        try:
            extr = extrair(load_task(ACOLHE_TASK), a.relato, f"quem preenche: {a.quem_preenche}")
        except LLMIndisponivel as err:
            erro_ia = f"IA indisponível ({err}); decisão só com o formulário e revisão humana."
    dec = triagem.decidir(regras, a.alarmes, (extr or {}).get("campos"), a.pa_referida, a.dias_desde_presencial, a.gestante)
    item = {
        "id": uuid4().hex[:8], "criado": datetime.now(timezone.utc).isoformat(), "quem_preenche": a.quem_preenche,
        "entrada": a.model_dump(exclude={"relato"}), "relato_mascarado": (extr or {}).get("texto"),
        "extracao": extr, "decisao": dec, "decisao_so_formulario": pre["prioridade"],
        "status": "aguardando_revisao", "historico": [], "erro_ia": erro_ia,
    }
    FILA[item["id"]] = item
    audit.registrar("acolhimento", a.quem_preenche, {"id": item["id"], "prioridade": dec["prioridade"],
                                                     "local": dec["local"], "regras": [m["regra"] for m in dec["motivos"]],
                                                     "origem_llm": (extr or {}).get("origem_llm")})
    # Síntese para o paciente confirmar/corrigir FATOS ("Foi isso que você quis dizer?"), sem expor a lógica de risco.
    fatos = [{"campo": c["id"], "rotulo": c["rotulo"], "valor": c["valor"], "status": c["status"]}
             for c in (extr or {}).get("campos", []) if c["status"] in ("encontrado", "incerto") and c["valor"]
             and c["valor"] != "nao_informado"]
    return {"id": item["id"], "mensagem_paciente": dec["mensagem_paciente"], "ligar_192": dec["ligar_192"],
            "avisos": dec["avisos"], "prioridade": dec["prioridade"], "local": dec["local"], "erro_ia": erro_ia,
            "fatos_para_confirmar": fatos, "lacunas": [l["texto"] for l in dec["lacunas"]]}


@app.get("/api/acolhe/fila")
def acolhe_fila():
    ordem = {p: i for i, p in enumerate(triagem.ORDEM)}
    itens = sorted(FILA.values(), key=lambda x: (ordem[x["decisao"]["prioridade"]], x["criado"]))
    return [{"id": x["id"], "criado": x["criado"], "prioridade": x["decisao"]["prioridade"], "local": x["decisao"]["local"],
             "status": x["status"], "motivos": x["decisao"]["motivos"][:3], "quem_preenche": x["quem_preenche"],
             "barreira": (x.get("barreira") or {}).get("rotulo")} for x in itens]


@app.get("/api/acolhe/{item_id}")
def acolhe_item(item_id: str):
    if item_id not in FILA:
        raise HTTPException(404, "não encontrado")
    return FILA[item_id]


@app.post("/api/acolhe/{item_id}/reclassificar")
def acolhe_reclassificar(item_id: str, r: Reclassificacao):
    item = FILA.get(item_id) or {}
    if not item:
        raise HTTPException(404, "não encontrado")
    try:
        mud = triagem.reclassificar(item["decisao"]["prioridade"], r.nova_prioridade, r.justificativa, r.papel)
    except (ValueError, PermissionError) as e:
        raise HTTPException(400, str(e))
    item["decisao"]["prioridade"] = r.nova_prioridade
    item["historico"].append(mud)
    item["status"] = "revisado"
    reg = audit.registrar("reclassificacao", r.usuario, {"id": item_id, **mud})
    return {"ok": True, "registro": reg["hash"][:12], **mud}


@app.post("/api/acolhe/{item_id}/checkin")
def acolhe_checkin(item_id: str, c: CheckIn):
    item = FILA.get(item_id)
    if not item:
        raise HTTPException(404, "não encontrado")
    acao = {"piorou": "volta_para_fila_prioritario", "barreira": "tarefa_ACS", "sem_resposta": "pendencia_busca_ativa"}.get(
        c.resposta, "segue_acompanhamento")
    if acao == "volta_para_fila_prioritario" and triagem.ORDEM.index(item["decisao"]["prioridade"]) > 1:
        item["decisao"]["prioridade"] = "prioritario"
        item["status"] = "aguardando_revisao"
    if acao == "tarefa_ACS":
        item["decisao"]["tarefas"].append({"para": "ACS", "tarefa": "Check-in relatou barreira", "detalhe": c.detalhe})
    item["historico"].append({"checkin": c.resposta, "acao": acao})
    audit.registrar("checkin", "paciente", {"id": item_id, "resposta": c.resposta, "acao": acao})
    return {"ok": True, "acao": acao}


class Barreira(BaseModel):
    motivo: str  # trabalho | transporte | mobilidade | cuidador | outro
    quem: str = "paciente"


@app.get("/api/acolhe/barreira/motivos")
def acolhe_barreira_motivos():
    return _regras_has()["barreira"]["motivos"]


@app.post("/api/acolhe/{item_id}/barreira")
def acolhe_barreira(item_id: str, b: Barreira):
    """Paciente não consegue ir à UBS: muda COMO o cuidado chega; a prioridade só sobe."""
    item = FILA.get(item_id)
    if not item:
        raise HTTPException(404, "não encontrado")
    dec = item["decisao"]
    try:
        r = triagem.barreira_acesso(_regras_has(), dec, b.motivo, item["entrada"].get("dias_desde_presencial"),
                                    item["entrada"].get("gestante"))
    except ValueError as e:
        raise HTTPException(400, str(e))
    if triagem.ORDEM.index(r["prioridade"]) < triagem.ORDEM.index(dec["prioridade"]):
        dec["prioridade"] = r["prioridade"]
        item["status"] = "aguardando_revisao"
    dec["local"] = r["local"]
    dec["elegivel_teleconsulta"] = r["local"] == "teleconsulta"
    dec["motivos"].extend(r["motivos"])
    dec.setdefault("tarefas", []).extend(r["tarefas"])
    item["barreira"] = {"motivo": b.motivo, "rotulo": _regras_has()["barreira"]["motivos"][b.motivo],
                        "caso": r["caso"], "quem": b.quem, "quando": datetime.now(timezone.utc).isoformat()}
    item["historico"].append({"barreira": b.motivo, "caso": r["caso"]})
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
def acolhe_fato(item_id: str, f: Fato):
    item = FILA.get(item_id)
    if not item:
        raise HTTPException(404, "não encontrado")
    rotulo = {"paciente": "confirmado pelo paciente", "acompanhante": "informado pelo acompanhante",
              "acs": "confirmado com apoio do ACS", "medico": "confirmado pelo profissional"}.get(f.quem, f.quem)
    reg = {"campo": f.campo, "acao": f.acao, "valor": f.valor, "rotulo": rotulo,
           "quando": datetime.now(timezone.utc).isoformat()}
    item.setdefault("fatos", []).append(reg)
    subiu = False
    regras = _regras_has()
    if f.campo in regras["alarmes"] and f.valor in ("sim", "nao_sei"):
        # Correção de um alarme só pode SUBIR a prioridade (nunca baixa sozinha).
        alarmes = {**item["entrada"].get("alarmes", {}), f.campo: f.valor}
        nova = triagem.decidir(regras, alarmes, (item.get("extracao") or {}).get("campos"),
                               item["entrada"].get("pa_referida"), item["entrada"].get("dias_desde_presencial"))
        if triagem.ORDEM.index(nova["prioridade"]) < triagem.ORDEM.index(item["decisao"]["prioridade"]):
            item["decisao"] = nova
            item["entrada"]["alarmes"] = alarmes
            subiu = True
    if f.campo == "pa" and f.valor:
        item["decisao"]["lacunas"] = [l for l in item["decisao"].get("lacunas", []) if l["campo"] != "pa"]
    audit.registrar("fato_" + f.acao, f.quem, {"id": item_id, "campo": f.campo, "subiu_prioridade": subiu})
    return {"ok": True, "registro": reg, "prioridade": item["decisao"]["prioridade"], "subiu_prioridade": subiu,
            "aviso": "Confirmação de fato não valida diagnóstico, classificação de risco nem teleconsulta."}


# ---------- Rascunho de orientações pós-teleconsulta (doc v2 §5.4, §9.7) ----------
from .orientacoes import Rascunhos  # noqa: E402

RASC = Rascunhos(lambda ev, u, d: audit.registrar(ev, u, d))


class Transcricao(BaseModel):
    participantes_concordam: bool
    segmentos: list[dict] = []  # [{id, falante, texto}] — SINTÉTICOS no MVP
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
def orient_gerar(item_id: str, t: Transcricao):
    if item_id not in FILA:
        raise HTTPException(404, "não encontrado")
    audit.registrar("transcricao_" + ("consentida" if t.participantes_concordam else "recusada"), t.medico, {"id": item_id})
    if not t.participantes_concordam and t.segmentos:
        raise HTTPException(400, "Sem concordância dos participantes a transcrição não é usada; siga com notas manuais.")
    segs = t.segmentos or ([{"id": "n1", "falante": "medico", "texto": t.notas_medico}] if t.notas_medico else [])
    if not segs:
        raise HTTPException(400, "Nada para organizar: envie a transcrição autorizada ou notas do profissional.")
    try:
        r = RASC.criar(item_id, segs, t.notas_medico if t.segmentos else "", t.medico)
    except LLMIndisponivel as e:
        raise HTTPException(503, f"IA indisponível ({e}). Escreva as orientações manualmente.")
    FILA[item_id].setdefault("rascunhos", []).append(r["id"])
    return r


@app.get("/api/orientacoes/{rid}")
def orient_ver(rid: str, usuario: str = "medico-demo"):
    if rid not in RASC.db:
        raise HTTPException(404, "não encontrado")
    return RASC.abrir(rid, usuario)


@app.post("/api/orientacoes/{rid}/aprovar")
def orient_aprovar(rid: str, a: Aprovacao2):
    if rid not in RASC.db:
        raise HTTPException(404, "não encontrado")
    try:
        return RASC.aprovar(rid, a.texto, a.medico, a.declaracao, a.confirmacao_reforcada)
    except PermissionError as e:
        raise HTTPException(409, {"requer_confirmacao_reforcada": True, "mensagem":
            "Você está enviando um rascunho gerado por IA sem alterações. Ele pode conter erros ou omissões e exige "
            "revisão humana integral. Confirme que leu e revisou todas as orientações e que elas correspondem à sua "
            "decisão clínica."} if "REFORCADA" in str(e) else str(e))
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.post("/api/orientacoes/{rid}/salvar")
def orient_salvar(rid: str, a: Aprovacao2):
    if rid not in RASC.db:
        raise HTTPException(404, "não encontrado")
    return RASC.salvar(rid, a.texto, a.medico)


@app.post("/api/orientacoes/{rid}/enviar")
def orient_enviar(rid: str, e: Envio):
    if rid not in RASC.db:
        raise HTTPException(404, "não encontrado")
    try:
        return RASC.enviar(rid, e.chave_idempotencia, e.usuario, e.simular_falha)
    except PermissionError as err:
        raise HTTPException(409, str(err))


@app.post("/api/orientacoes/{rid}/descartar-trechos")
def orient_descartar(rid: str, usuario: str = "medico-demo"):
    if rid not in RASC.db:
        raise HTTPException(404, "não encontrado")
    return RASC.descartar_trechos(rid, usuario)


@app.get("/api/auditoria")
def api_auditoria():
    return {"integro": audit.verificar_integridade(), "registros": audit.listar(30)}
