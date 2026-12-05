"""Videochamada WebRTC 1:1 (sinalização HTTP, ICE, concordância, áudio em memória e encerramento).

Princípios de segurança e privacidade:
- Sinalização WebRTC (offer, answer, ice, bye) e pedaços de áudio ficam APENAS em memória, por sala aberta,
  com limites de tamanho e de quantidade, e são apagados ao encerrar ou revogar concordância.
- Sala fechada recusa sinais, áudio e encerramento (HTTP 409).
- Áudio só é aceito com concordância explícita dos dois participantes (HTTP 409 caso contrário)
  e é descartado logo após a transcrição local em `ASR_URL` (127.0.0.1:8767).
- Rotas `/api/acolhe/{id}/...` exigem sessão do perfil médico na mesma UBS do caso.
- Rotas `/api/paciente/...` exigem o token do episódio (`X-Episodio`) e nunca expõem
  transcrição, resumo médico, notas, rascunhos não aprovados nem erros internos.
- Auditoria registra apenas metadados, SEM SDP, SEM candidatos ICE, SEM áudio e SEM texto.
"""
from __future__ import annotations

from contextlib import nullcontext
from copy import deepcopy
import json
from threading import RLock
from typing import Any, Callable, Literal
import urllib.error
import urllib.request

from fastapi import APIRouter, BackgroundTasks, Depends, Header, HTTPException, Query, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, FiniteFloat, StrictBool, ValidationError
from pydantic_core import from_json

from . import audit, resumo_consulta, sessao
from . import identificacao as _ident
from .config import env
from .llm import LLMIndisponivel
from .orientacoes import Rascunhos

STUN_PADRAO = "stun:stun.l.google.com:19302"
ASR_URL_PADRAO = "http://127.0.0.1:8767"
MAX_SINAL_BYTES = 32 * 1024
MAX_CORPO_SINAL_BYTES = 64 * 1024
MAX_SINAIS_SALA = 200
MAX_PEDACO_AUDIO_BYTES = 2 * 1024 * 1024
MAX_AUDIO_CONSULTA_BYTES = 60 * 1024 * 1024
MAX_PEDACOS_TRILHA = 1200
MAX_NOTAS_ENCERRAR = 10_000
MAX_RESUMO_TEXTO = 20_000
TIPOS_SINAL_AUDITADOS = frozenset({"offer", "answer", "bye"})

_TRAVA = RLock()
_SINAIS: dict[str, dict[str, Any]] = {}  # item_id -> {"sala": str, "seq": int, "sinais": list[dict]}
_AUDIOS: dict[str, dict[str, Any]] = {}  # item_id -> {"sala": str, "trilhas": {...}, "total_bytes": int}
_REINICIAR_TRILHAS: dict[str, tuple[str, set[str]]] = {}  # item_id -> (sala, trilhas que exigem seq=0 após revogação)
_PROCESSANDO: set[str] = set()  # item_id com pipeline de encerramento em execução


class ErroASR(RuntimeError):
    """Falha ao transcrever uma trilha no serviço local de ASR."""


class Sinal(BaseModel):
    tipo: Literal["offer", "answer", "ice", "bye"]
    dados: dict[str, Any] = Field(default_factory=dict)


class Concordancia(BaseModel):
    concorda: StrictBool


class SegmentoASR(BaseModel):
    inicio: FiniteFloat
    fim: FiniteFloat
    texto: str


class RespostaASR(BaseModel):
    segmentos: list[SegmentoASR]
    duracao: FiniteFloat | None = None
    segundos: FiniteFloat | None = None


class EncerrarConsulta(BaseModel):
    notas_medico: str = Field("", max_length=MAX_NOTAS_ENCERRAR)


class SalvarResumoConsulta(BaseModel):
    texto_final: str = Field(..., max_length=MAX_RESUMO_TEXTO)


def config_ice() -> dict[str, list[dict[str, Any]]]:
    """Devolve servidores STUN padrão e inclui TURN opcional via variáveis de ambiente."""
    stun_raw = env("STUN_URL", STUN_PADRAO)
    stun_urls = [u.strip() for u in stun_raw.split(",") if u.strip()] or [STUN_PADRAO]
    servidores: list[dict[str, Any]] = [{"urls": stun_urls}]
    turn_url = env("TURN_URL", "").strip()
    turn_user = env("TURN_USER", "").strip()
    turn_pass = env("TURN_PASS", "").strip()
    if turn_url and turn_user and turn_pass:
        turn_urls = [u.strip() for u in turn_url.split(",") if u.strip()]
        if turn_urls:
            servidores.append({"urls": turn_urls, "username": turn_user, "credential": turn_pass})
    return {"ice_servers": servidores}


def transcrever_audio(audio: bytes, tipo: str = "audio/webm") -> dict[str, Any]:
    """Envia uma trilha de áudio em memória ao ASR local (faster-whisper em `ASR_URL`)."""
    url = env("ASR_URL", ASR_URL_PADRAO).rstrip("/") + "/transcrever"
    req = urllib.request.Request(
        url,
        data=audio,
        headers={"Content-Type": tipo or "audio/webm"},
        method="POST",
    )
    try:
        # Serviço local na máquina da UBS: ignora proxy do sistema.
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req, timeout=600) as resp:
            return RespostaASR.model_validate_json(resp.read(), strict=True).model_dump()
    except ValidationError as erro:
        raise ErroASR("O serviço de voz retornou uma resposta inválida. Siga com notas manuais.") from erro
    except urllib.error.HTTPError as erro:
        if erro.code in (400, 413, 422):
            raise ErroASR("Não foi possível ler o áudio gravado. Siga com notas manuais.") from erro
        raise ErroASR("Transcrição local indisponível (serviço de voz com erro). Siga com notas manuais.") from erro
    except OSError as erro:
        raise ErroASR("Transcrição local indisponível (serviço de voz desligado). Siga com notas manuais.") from erro


def limpar_sinais(item_id: str | None = None) -> None:
    """Descarta sinais em memória de um caso ou de todas as salas."""
    with _TRAVA:
        if item_id is None:
            _SINAIS.clear()
        else:
            _SINAIS.pop(item_id, None)


def limpar_audios(item_id: str | None = None) -> None:
    """Descarta áudio temporário em memória de um caso ou de todas as consultas."""
    with _TRAVA:
        if item_id is None:
            _AUDIOS.clear()
        else:
            _AUDIOS.pop(item_id, None)


def limpar_memoria(item_id: str | None = None) -> None:
    """Descarta todo o estado efêmero em memória (sinais, áudio e tarefas ativas)."""
    with _TRAVA:
        if item_id is None:
            _SINAIS.clear()
            _AUDIOS.clear()
            _REINICIAR_TRILHAS.clear()
            _PROCESSANDO.clear()
        else:
            _SINAIS.pop(item_id, None)
            _AUDIOS.pop(item_id, None)
            _REINICIAR_TRILHAS.pop(item_id, None)
            _PROCESSANDO.discard(item_id)


def _nome_sala(item: dict) -> str | None:
    sala = item.get("sala_video")
    if isinstance(sala, dict):
        nome = sala.get("nome")
        if isinstance(nome, str) and nome:
            return nome
    return None


def _consulta_padrao(sala: str | None = None) -> dict[str, Any]:
    return {
        "sala": sala,
        "concordancia": {"medico": None, "paciente": None},
        "estado": "aguardando",
        "segmentos": [],
        "resumo_medico": None,
        "orientacoes_id": None,
        "erro": None,
        "espera": "vazia",
    }


def _consulta_efetiva(item: dict) -> dict[str, Any]:
    """Lê a consulta vigente sem mutar `item`. Uma nova sala não herda concordância de outra encerrada."""
    sala_atual = _nome_sala(item)
    atual = item.get("consulta")
    if not isinstance(atual, dict):
        return _consulta_padrao(sala_atual)
    if sala_atual is not None and atual.get("sala") is not None and atual.get("sala") != sala_atual:
        return _consulta_padrao(sala_atual)
    conc = atual.get("concordancia") if isinstance(atual.get("concordancia"), dict) else {}
    estado = atual.get("estado") or "aguardando"
    if not sala_atual and estado == "gravando":
        estado = "aguardando"
    return {
        "sala": atual.get("sala") or sala_atual,
        "concordancia": {
            "medico": conc.get("medico") if isinstance(conc.get("medico"), bool) else None,
            "paciente": conc.get("paciente") if isinstance(conc.get("paciente"), bool) else None,
        },
        "estado": estado,
        "segmentos": list(atual.get("segmentos") or []),
        "resumo_medico": atual.get("resumo_medico"),
        "orientacoes_id": atual.get("orientacoes_id"),
        "erro": atual.get("erro"),
        "espera": (atual.get("espera") or "vazia") if sala_atual else "vazia",
    }


def _garantir_consulta(item: dict) -> dict[str, Any]:
    """Inicializa ou reinicia `item['consulta']` quando uma sala diferente foi aberta (dentro de `alterar()`)."""
    sala_atual = _nome_sala(item)
    atual = item.get("consulta")
    if not isinstance(atual, dict) or (
        sala_atual is not None and atual.get("sala") is not None and atual.get("sala") != sala_atual
    ):
        limpar_audios(item["id"])
        with _TRAVA:
            _REINICIAR_TRILHAS.pop(item["id"], None)
        item["consulta"] = _consulta_padrao(sala_atual)
        return item["consulta"]
    if sala_atual is not None and atual.get("sala") is None:
        atual["sala"] = sala_atual
    atual.setdefault("concordancia", {"medico": None, "paciente": None})
    atual.setdefault("estado", "aguardando")
    atual.setdefault("segmentos", [])
    atual.setdefault("resumo_medico", None)
    atual.setdefault("orientacoes_id", None)
    atual.setdefault("erro", None)
    atual.setdefault("espera", "vazia")
    return atual


def _transcricao_ligada(item: dict, consulta: dict[str, Any] | None = None) -> bool:
    """Só é verdadeira com sala aberta, concordância explícita dos dois e chamada ainda ativa."""
    if not _nome_sala(item):
        return False
    c = consulta if consulta is not None else _consulta_efetiva(item)
    conc = c["concordancia"]
    return (
        conc.get("medico") is True
        and conc.get("paciente") is True
        and c.get("estado") in ("aguardando", "gravando")
    )


def estado_paciente(item: dict) -> dict[str, Any]:
    """Projeção segura para o link do paciente: nunca inclui transcrição, resumo nem erro interno."""
    c = _consulta_efetiva(item)
    return {
        "concordancia_paciente": c["concordancia"]["paciente"],
        "transcricao_ligada": _transcricao_ligada(item, c),
        "sala_espera": c["espera"],
    }


def _exigir_admissao(item: dict) -> None:
    """Sala de espera: o paciente só troca sinais de vídeo depois que o médico o admite."""
    if _nome_sala(item) and _consulta_efetiva(item)["espera"] != "admitido":
        raise HTTPException(409, "Aguardando o médico admitir você na consulta.")


def estado_medico(item: dict) -> dict[str, Any]:
    """Projeção completa da consulta para o médico."""
    c = _consulta_efetiva(item)
    return {
        "concordancia": deepcopy(c["concordancia"]),
        "estado": c["estado"],
        "segmentos": deepcopy(c["segmentos"]),
        "resumo_medico": deepcopy(c["resumo_medico"]),
        "orientacoes_id": c["orientacoes_id"],
        "erro": c["erro"],
        "sala_espera": c["espera"],
    }


def _revogar_gravacao(item_id: str, consulta: dict[str, Any]) -> None:
    """Ao retirar concordância, descarta áudio temporário, interrompe gravação e exige novo seq=0."""
    limpar_audios(item_id)
    sala_nome = consulta.get("sala")
    if isinstance(sala_nome, str) and sala_nome:
        with _TRAVA:
            _REINICIAR_TRILHAS[item_id] = (sala_nome, {"medico", "paciente"})
    if consulta.get("estado") == "gravando":
        consulta["estado"] = "aguardando"


def _purgar_salas_inativas(casos: dict[str, dict]) -> None:
    """Remove da memória sinais e áudios de salas já encerradas ou de casos removidos."""
    sinais_inativos = [
        cid for cid, fila_s in _SINAIS.items()
        if cid not in casos or _nome_sala(casos[cid]) != fila_s.get("sala")
    ]
    for cid in sinais_inativos:
        _SINAIS.pop(cid, None)

    audios_inativos = [
        cid for cid, pacote in _AUDIOS.items()
        if cid not in casos or _nome_sala(casos[cid]) != pacote.get("sala")
    ]
    for cid in audios_inativos:
        _AUDIOS.pop(cid, None)

    reinicios_inativos = [
        cid for cid, (sala_r, _) in _REINICIAR_TRILHAS.items()
        if cid not in casos or _nome_sala(casos[cid]) != sala_r
    ]
    for cid in reinicios_inativos:
        _REINICIAR_TRILHAS.pop(cid, None)


def _obter_fila_sinais(casos: dict[str, dict], item: dict) -> dict[str, Any]:
    """Devolve a fila de sinais da sala aberta; recusa com 409 se a sala estiver fechada."""
    item_id = item["id"]
    sala_nome = _nome_sala(item)
    with _TRAVA:
        if not sala_nome:
            _SINAIS.pop(item_id, None)
            _AUDIOS.pop(item_id, None)
            _REINICIAR_TRILHAS.pop(item_id, None)
            raise HTTPException(409, "A sala de vídeo está fechada.")
        atual = _SINAIS.get(item_id)
        if atual is None or atual.get("sala") != sala_nome:
            _purgar_salas_inativas(casos)
            atual = {"sala": sala_nome, "seq": 0, "sinais": []}
            _SINAIS[item_id] = atual
        return atual


def _obter_pacote_audio(casos: dict[str, dict], item: dict) -> dict[str, Any]:
    """Devolve o buffer de áudio em memória da sala aberta; limpa salas antigas."""
    item_id = item["id"]
    sala_nome = _nome_sala(item)
    if not sala_nome:
        _AUDIOS.pop(item_id, None)
        raise HTTPException(409, "A sala de vídeo está fechada.")
    atual = _AUDIOS.get(item_id)
    if not isinstance(atual, dict) or atual.get("sala") != sala_nome or "trilhas" not in atual:
        _purgar_salas_inativas(casos)
        atual = {
            "sala": sala_nome,
            "trilhas": {
                "medico": {"chunks": {}, "tipo": "audio/webm", "offset_s": None},
                "paciente": {"chunks": {}, "tipo": "audio/webm", "offset_s": None},
            },
            "total_bytes": 0,
        }
        _AUDIOS[item_id] = atual
    return atual


async def _ler_sinal(request: Request) -> Sinal:
    cl = request.headers.get("content-length")
    if cl and cl.isdigit() and int(cl) > MAX_CORPO_SINAL_BYTES:
        raise HTTPException(413, "Os dados do sinal passaram do limite de 32 KB.")
    bruto = await request.body()
    if len(bruto) > MAX_CORPO_SINAL_BYTES:
        raise HTTPException(413, "Os dados do sinal passaram do limite de 32 KB.")
    try:
        objeto = from_json(bruto, allow_inf_nan=False)
    except ValueError as erro:
        raise HTTPException(422, "Formato de sinal inválido.") from erro
    try:
        sinal = Sinal.model_validate(objeto)
    except ValidationError as erro:
        raise HTTPException(422, "Tipo ou dados do sinal inválidos.") from erro
    tamanho = len(json.dumps(sinal.dados, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
    if tamanho > MAX_SINAL_BYTES:
        raise HTTPException(413, "Os dados do sinal passaram do limite de 32 KB.")
    return sinal


async def _ler_encerrar_opcional(request: Request) -> EncerrarConsulta:
    bruto = await request.body()
    if not bruto or not bruto.strip():
        return EncerrarConsulta()
    if len(bruto) > MAX_CORPO_SINAL_BYTES:
        raise HTTPException(413, "As notas da consulta passaram do limite permitido.")
    try:
        objeto = from_json(bruto, allow_inf_nan=False)
    except ValueError as erro:
        raise HTTPException(422, "Formato inválido ao encerrar a consulta.") from erro
    try:
        return EncerrarConsulta.model_validate(objeto)
    except ValidationError as erro:
        raise HTTPException(422, "Dados inválidos ao encerrar a consulta.") from erro


def _tipo_audio_valido(content_type: str | None) -> str:
    bruto = (content_type or "").strip()
    if not bruto:
        return "audio/webm"
    base = bruto.split(";", 1)[0].strip().lower()
    if base.startswith("audio/") or base == "application/octet-stream":
        return bruto
    raise HTTPException(415, "Envie o áudio no formato audio/webm.")


def _extrair_trilhas_audio(pacote: dict[str, Any] | None, sala_nome: str) -> dict[str, dict[str, Any]]:
    """Concatena pedaços em ordem de `seq` por trilha e libera os buffers intermediários."""
    if not isinstance(pacote, dict) or pacote.get("sala") != sala_nome:
        return {}
    trilhas_orig = pacote.get("trilhas")
    if not isinstance(trilhas_orig, dict):
        return {}
    saida: dict[str, dict[str, Any]] = {}
    for falante in ("medico", "paciente"):
        trilha = trilhas_orig.get(falante)
        if not isinstance(trilha, dict):
            continue
        chunks = trilha.get("chunks")
        if not isinstance(chunks, dict) or not chunks:
            continue
        audio = b"".join(chunks[k] for k in sorted(chunks))
        chunks.clear()
        if audio:
            saida[falante] = {
                "bytes": audio,
                "tipo": trilha.get("tipo") or "audio/webm",
                "offset_s": float(trilha.get("offset_s") or 0.0),
            }
    return saida


def rotas(
    fila: Callable[[], dict],
    episodio,
    alterar: Callable = nullcontext,
    rascunhos: Callable[[], Rascunhos] | None = None,
) -> APIRouter:
    """Cria o router de videochamada (ICE, sinalização, concordância, áudio, encerramento e resumo)."""
    r = APIRouter()
    rascunhos_local = Rascunhos(lambda ev, u, d: audit.registrar(ev, u, d))

    def _rascunhos() -> Rascunhos:
        return rascunhos() if rascunhos is not None else rascunhos_local

    def _caso_medico(item_id: str, s: dict) -> dict:
        item = fila().get(item_id)
        if item is None or item.get("ubs", sessao.UBS_PADRAO) != s.get("ubs", sessao.UBS_PADRAO):
            raise HTTPException(404, "Caso não encontrado.")
        return item

    def _autorizar_config(
        x_episodio: str | None = Header(None),
        authorization: str | None = Header(None),
    ) -> str:
        if x_episodio:
            try:
                episodio(x_episodio)
                return "paciente"
            except HTTPException:
                if not authorization:
                    raise
        if authorization:
            sessao.medico(authorization)
            return "medico"
        raise HTTPException(401, "Entre como médico(a) ou abra o link do seu atendimento.")

    async def _publicar_sinal(
        item: dict,
        de: Literal["medico", "paciente"],
        usuario: str,
        request: Request,
    ) -> dict[str, int]:
        cl = request.headers.get("content-length")
        if cl and cl.isdigit() and int(cl) > MAX_CORPO_SINAL_BYTES:
            raise HTTPException(413, "Os dados do sinal passaram do limite de 32 KB.")
        casos = fila()
        # Confere se a sala está aberta antes de aceitar o corpo do sinal.
        _obter_fila_sinais(casos, item)
        sinal = await _ler_sinal(request)
        with _TRAVA:
            fila_s = _obter_fila_sinais(casos, item)
            if len(fila_s["sinais"]) >= MAX_SINAIS_SALA:
                raise HTTPException(429, "Limite de sinais atingido nesta sala. Encerre e abra uma nova sala.")
            fila_s["seq"] += 1
            n = fila_s["seq"]
            fila_s["sinais"].append({
                "n": n,
                "de": de,
                "tipo": sinal.tipo,
                "dados": deepcopy(sinal.dados),
            })
        if sinal.tipo in TIPOS_SINAL_AUDITADOS:
            audit.registrar("video_sinal", usuario, {"id": item["id"], "de": de, "tipo": sinal.tipo})
        return {"n": n}

    def _listar_sinais(item: dict, outro_lado: Literal["medico", "paciente"], desde: int) -> dict[str, Any]:
        casos = fila()
        with _TRAVA:
            fila_s = _obter_fila_sinais(casos, item)
            novos = [deepcopy(s) for s in fila_s["sinais"] if s["de"] == outro_lado and s["n"] > desde]
        ultimo = max((s["n"] for s in novos), default=desde)
        return {"sinais": novos, "ultimo": ultimo}

    def _marcar_erro_pipeline(
        item_id: str,
        sala_nome: str,
        usuario: str,
        etapa: str,
        mensagem: str,
        *,
        resumo: dict[str, Any] | None = None,
        rascunho_orient: dict[str, Any] | None = None,
    ) -> None:
        with alterar():
            item = fila().get(item_id)
            if item is None:
                return
            c = item.get("consulta")
            if not isinstance(c, dict) or c.get("sala") != sala_nome:
                return
            if rascunho_orient is not None:
                _rascunhos().registrar(rascunho_orient, usuario)
                item.setdefault("rascunhos", []).append(rascunho_orient["id"])
                c["orientacoes_id"] = rascunho_orient["id"]
            if resumo is not None:
                c["resumo_medico"] = resumo
            c["estado"] = "erro"
            c["erro"] = mensagem
            audit.registrar("consulta_pipeline_erro", usuario, {"id": item_id, "etapa": etapa})

    def _processar_encerramento(
        item_id: str,
        sala_nome: str,
        usuario: str,
        trilhas: dict[str, dict[str, Any]],
        notas_medico: str,
    ) -> None:
        """Pipeline em segundo plano: ASR por trilha → mescla por tempo → descarte do áudio → dois rascunhos."""
        try:
            segmentos_brutos: list[dict[str, Any]] = []
            erros_asr: list[tuple[str, str]] = []
            for falante in ("medico", "paciente"):
                trilha = trilhas.get(falante)
                if not trilha:
                    continue
                audio = trilha.pop("bytes", b"")
                tipo = trilha.get("tipo") or "audio/webm"
                offset_s = float(trilha.get("offset_s") or 0.0)
                if not audio:
                    continue
                try:
                    resp = transcrever_audio(audio, tipo)
                except ErroASR as erro:
                    erros_asr.append((falante, str(erro)))
                    audit.registrar("transcricao_local_falha", usuario, {
                        "id": item_id, "falante": falante, "audio_descartado": True,
                    })
                    continue
                finally:
                    # O áudio só vive na memória durante o ASR e é descartado imediatamente.
                    audio = b""
                    trilha.clear()
                segs_trilha = [
                    {
                        "falante": falante,
                        "inicio": round(float(s["inicio"]) + offset_s, 2),
                        "fim": round(float(s["fim"]) + offset_s, 2),
                        "texto": s["texto"].strip(),
                    }
                    for s in resp.get("segmentos", [])
                    if isinstance(s.get("texto"), str) and s["texto"].strip()
                ]
                segmentos_brutos.extend(segs_trilha)
                audit.registrar("transcricao_local", usuario, {
                    "id": item_id,
                    "falante": falante,
                    "duracao_s": resp.get("duracao"),
                    "segmentos": len(segs_trilha),
                    "audio_descartado": True,
                })
            trilhas.clear()

            if not segmentos_brutos:
                msg = (
                    erros_asr[0][1]
                    if erros_asr
                    else "Nenhuma fala foi reconhecida no áudio da consulta. Siga com notas manuais."
                )
                _marcar_erro_pipeline(item_id, sala_nome, usuario, "asr", msg)
                return

            segmentos_brutos.sort(key=lambda s: (s["inicio"], s["fim"], 0 if s["falante"] == "medico" else 1))
            segmentos = [{"id": f"s{i}", **s} for i, s in enumerate(segmentos_brutos, 1)]

            # Grava os segmentos no atendimento e muda para "gerando" sem segurar a trava durante a IA.
            with alterar():
                item = fila().get(item_id)
                if item is None:
                    return
                c = item.get("consulta")
                if not isinstance(c, dict) or c.get("sala") != sala_nome:
                    return
                c["segmentos"] = segmentos
                c["estado"] = "gerando"
                termos_ident = _ident.termos(item.get("identificacao"))
                orientar_presencial = bool((item.get("decisao") or {}).get("orientar_presencial_pos_tele"))

            # Nome/celular/e-mail declarados saem antes de qualquer envio ao LLM (além do NER/regex).
            segs_llm = [{**s, "texto": _ident.ocultar(s["texto"], termos_ident)} for s in segmentos]
            notas_llm = _ident.ocultar(notas_medico, termos_ident) if notas_medico else ""

            resumo: dict[str, Any] | None = None
            erro_resumo: str | None = None
            try:
                resumo = resumo_consulta.gerar(segs_llm, notas_llm)
            except LLMIndisponivel as erro:
                erro_resumo = str(erro)

            rascunho_orient: dict[str, Any] | None = None
            erro_orient: str | None = None
            try:
                rascunho_orient = _rascunhos().preparar(
                    item_id, segs_llm, notas_llm, orientar_presencial=orientar_presencial,
                )
            except LLMIndisponivel as erro:
                erro_orient = str(erro)

            # Se uma das duas trilhas falhou no ASR mas a outra transcreveu, registra pendência explícita no resumo.
            if resumo is not None and erros_asr:
                for falante_falho, _ in erros_asr:
                    rotulo = "do médico" if falante_falho == "medico" else "do paciente"
                    resumo["pendencias"].append({
                        "id": f"pd{len(resumo['pendencias']) + 1}",
                        "texto": f"A trilha de áudio {rotulo} não pôde ser transcrita; confira e complete manualmente.",
                        "segmento": None,
                        "evidencia": None,
                        "falante": None,
                        "inicio": None,
                        "fim": None,
                        "origem": "verificador",
                        "status": "pendente",
                        "problemas": ["trilha de áudio não transcrita"],
                    })
                texto_atualizado = resumo_consulta.renderizar(
                    resumo["motivo"], resumo["pontos"], resumo["decisoes"], resumo["pendencias"]
                )
                resumo["texto_gerado"] = texto_atualizado
                resumo["texto_final"] = texto_atualizado

            if erro_resumo or erro_orient:
                if erro_resumo and erro_orient:
                    msg = (
                        "IA indisponível para gerar o resumo e as orientações agora. "
                        "A transcrição foi preservada; siga com notas manuais."
                    )
                elif erro_resumo:
                    msg = (
                        "O rascunho de orientações foi gerado, mas a IA não conseguiu gerar o resumo médico. "
                        "Você pode escrever o resumo manualmente."
                    )
                else:
                    msg = (
                        "O resumo médico foi gerado, mas a IA não conseguiu gerar as orientações ao paciente. "
                        "Siga com notas manuais para as orientações."
                    )
                _marcar_erro_pipeline(
                    item_id,
                    sala_nome,
                    usuario,
                    "ia",
                    msg,
                    resumo=resumo,
                    rascunho_orient=rascunho_orient,
                )
                return

            with alterar():
                item = fila().get(item_id)
                if item is None:
                    return
                c = item.get("consulta")
                if not isinstance(c, dict) or c.get("sala") != sala_nome:
                    return
                assert rascunho_orient is not None and resumo is not None
                _rascunhos().registrar(rascunho_orient, usuario)
                item.setdefault("rascunhos", []).append(rascunho_orient["id"])
                c["orientacoes_id"] = rascunho_orient["id"]
                c["resumo_medico"] = resumo
                c["estado"] = "pronto"
                c["erro"] = None
                audit.registrar("resumo_consulta_gerado", usuario, {
                    "id": item_id,
                    "motivo": len(resumo["motivo"]),
                    "pontos": len(resumo["pontos"]),
                    "decisoes": len(resumo["decisoes"]),
                    "pendencias": len(resumo["pendencias"]),
                })
                audit.registrar("consulta_processada", usuario, {
                    "id": item_id,
                    "segmentos": len(segmentos),
                    "orientacoes_id": rascunho_orient["id"],
                })
        except Exception:
            _marcar_erro_pipeline(
                item_id,
                sala_nome,
                usuario,
                "inesperado",
                "Não foi possível concluir o processamento da consulta. Siga com notas manuais.",
            )
        finally:
            trilhas.clear()
            with _TRAVA:
                _PROCESSANDO.discard(item_id)

    @r.get("/api/video/config")
    def video_config(_quem: str = Depends(_autorizar_config)):
        return config_ice()

    @r.post("/api/acolhe/{item_id}/sinal")
    async def sinal_medico_enviar(item_id: str, request: Request, s: dict = Depends(sessao.medico)):
        item = _caso_medico(item_id, s)
        return await _publicar_sinal(item, "medico", s["usuario"], request)

    @r.get("/api/acolhe/{item_id}/sinal")
    def sinal_medico_ler(item_id: str, desde: int = Query(0, ge=0), s: dict = Depends(sessao.medico)):
        item = _caso_medico(item_id, s)
        return _listar_sinais(item, "paciente", desde)

    @r.post("/api/paciente/sinal")
    async def sinal_paciente_enviar(request: Request, item: dict = Depends(episodio)):
        atual = fila().get(item["id"])
        if atual is None:
            raise HTTPException(401, "Link inválido ou vencido. Procure a sua UBS ou o seu ACS. Em caso de urgência ligue 192.")
        _exigir_admissao(atual)
        return await _publicar_sinal(atual, "paciente", "paciente", request)

    @r.get("/api/paciente/sinal")
    def sinal_paciente_ler(desde: int = Query(0, ge=0), item: dict = Depends(episodio)):
        atual = fila().get(item["id"])
        if atual is None:
            raise HTTPException(401, "Link inválido ou vencido. Procure a sua UBS ou o seu ACS. Em caso de urgência ligue 192.")
        _exigir_admissao(atual)
        return _listar_sinais(atual, "medico", desde)

    @r.post("/api/paciente/consulta/entrar")
    def sala_espera_entrar(item: dict = Depends(episodio)):
        with alterar():
            atual = fila().get(item["id"])
            if atual is None:
                raise HTTPException(401, "Link inválido ou vencido. Procure a sua UBS ou o seu ACS. Em caso de urgência ligue 192.")
            if not _nome_sala(atual):
                raise HTTPException(409, "A consulta por vídeo ainda não foi aberta pela equipe.")
            c = _garantir_consulta(atual)
            if c["espera"] != "admitido":
                c["espera"] = "na_espera"
                audit.registrar("sala_espera_entrou", "paciente", {"id": atual["id"]})
            return estado_paciente(atual)

    @r.post("/api/acolhe/{item_id}/consulta/admitir")
    def sala_espera_admitir(item_id: str, s: dict = Depends(sessao.medico)):
        with alterar():
            item = _caso_medico(item_id, s)
            if not _nome_sala(item):
                raise HTTPException(409, "A sala de vídeo está fechada.")
            c = _garantir_consulta(item)
            if c["espera"] == "vazia":
                raise HTTPException(409, "O paciente ainda não entrou na sala de espera.")
            if c["espera"] != "admitido":
                c["espera"] = "admitido"
                if item.get("status") == "aguardando_revisao":
                    item["status"] = "revisado"
                audit.registrar("paciente_admitido", s["usuario"], {"id": item["id"]})
            return estado_medico(item)

    @r.post("/api/acolhe/{item_id}/consulta/concordancia")
    def concordancia_medico(item_id: str, body: Concordancia, s: dict = Depends(sessao.medico)):
        with alterar():
            item = _caso_medico(item_id, s)
            c = _garantir_consulta(item)
            if not _nome_sala(item):
                if c.get("estado") in ("transcrevendo", "gerando", "pronto", "erro"):
                    raise HTTPException(409, "A consulta já foi encerrada.")
                raise HTTPException(409, "A sala de vídeo está fechada.")
            c["concordancia"]["medico"] = body.concorda
            if not body.concorda:
                _revogar_gravacao(item["id"], c)
            audit.registrar("consulta_concordancia", s["usuario"], {
                "id": item["id"], "parte": "medico", "concorda": body.concorda,
            })
            return estado_medico(item)

    @r.post("/api/paciente/consulta/concordancia")
    def concordancia_paciente(body: Concordancia, item: dict = Depends(episodio)):
        with alterar():
            atual = fila().get(item["id"])
            if atual is None:
                raise HTTPException(401, "Link inválido ou vencido. Procure a sua UBS ou o seu ACS. Em caso de urgência ligue 192.")
            c = _garantir_consulta(atual)
            if not _nome_sala(atual):
                if c.get("estado") in ("transcrevendo", "gerando", "pronto", "erro"):
                    raise HTTPException(409, "A consulta já foi encerrada.")
                raise HTTPException(409, "A sala de vídeo está fechada.")
            c["concordancia"]["paciente"] = body.concorda
            if not body.concorda:
                _revogar_gravacao(atual["id"], c)
            audit.registrar("consulta_concordancia", "paciente", {
                "id": atual["id"], "parte": "paciente", "concorda": body.concorda,
            })
            return estado_paciente(atual)

    @r.get("/api/acolhe/{item_id}/consulta")
    def consulta_estado(item_id: str, s: dict = Depends(sessao.medico)):
        item = _caso_medico(item_id, s)
        if not _nome_sala(item):
            # Se a sala fechou fora de /consulta/encerrar (ex.: /sala/encerrar ou check-in "piorou"),
            # descarta imediatamente sinais e áudio efêmeros em memória.
            with _TRAVA:
                _SINAIS.pop(item_id, None)
                _AUDIOS.pop(item_id, None)
                _REINICIAR_TRILHAS.pop(item_id, None)
        return estado_medico(item)

    @r.post("/api/acolhe/{item_id}/consulta/audio")
    async def consulta_audio_receber(
        item_id: str,
        request: Request,
        falante: Literal["medico", "paciente"] = Query(...),
        seq: int = Query(..., ge=0, le=MAX_PEDACOS_TRILHA),
        offset_s: float = Query(0.0, ge=0.0, le=7200.0),
        s: dict = Depends(sessao.medico),
    ):
        item = _caso_medico(item_id, s)
        if not _nome_sala(item):
            raise HTTPException(409, "A sala de vídeo está fechada.")
        if not _transcricao_ligada(item):
            raise HTTPException(409, "A gravação só é aceita depois que o médico e o paciente concordarem.")
        tipo = _tipo_audio_valido(request.headers.get("content-type"))

        cl = request.headers.get("content-length")
        if cl and cl.isdigit() and int(cl) > MAX_PEDACO_AUDIO_BYTES:
            raise HTTPException(413, "O pedaço de áudio passou do limite permitido.")
        bruto = await request.body()
        if not bruto:
            raise HTTPException(400, "Pedaço de áudio vazio.")
        if len(bruto) > MAX_PEDACO_AUDIO_BYTES:
            raise HTTPException(413, "O pedaço de áudio passou do limite permitido.")

        casos = fila()
        entrar_em_gravacao = False
        with _TRAVA:
            atual = casos.get(item_id)
            if atual is None or atual.get("ubs", sessao.UBS_PADRAO) != s.get("ubs", sessao.UBS_PADRAO):
                raise HTTPException(404, "Caso não encontrado.")
            if not _nome_sala(atual):
                _AUDIOS.pop(item_id, None)
                _REINICIAR_TRILHAS.pop(item_id, None)
                raise HTTPException(409, "A sala de vídeo está fechada.")
            c_atual = _consulta_efetiva(atual)
            if not _transcricao_ligada(atual, c_atual):
                _AUDIOS.pop(item_id, None)
                raise HTTPException(409, "A gravação só é aceita depois que o médico e o paciente concordarem.")
            sala_atual = _nome_sala(atual)
            reinicio = _REINICIAR_TRILHAS.get(item_id)
            exigia_seq0 = False
            if reinicio is not None:
                sala_reinicio, pendentes = reinicio
                if sala_reinicio != sala_atual:
                    _REINICIAR_TRILHAS.pop(item_id, None)
                elif falante in pendentes:
                    if seq > 0:
                        raise HTTPException(
                            409,
                            "A gravação foi reiniciada após mudança na concordância. Aguarde o reinício automático.",
                        )
                    exigia_seq0 = True
            pacote = _obter_pacote_audio(casos, atual)
            trilha = pacote["trilhas"][falante]
            chunks = trilha["chunks"]
            # Novo MediaRecorder após F5/reconexão reenvia seq=0 (quando já existe chunk 0) com
            # novo cabeçalho EBML WebM: descarta pedaços antigos incompatíveis sem afetar entrega
            # fora de ordem (seq=1 chegando antes do primeiro seq=0 na mesma gravação).
            if seq == 0 and 0 in chunks:
                bytes_antigos = sum(len(b) for b in chunks.values())
                chunks.clear()
                pacote["total_bytes"] = max(0, int(pacote["total_bytes"]) - bytes_antigos)
            if seq not in chunks and len(chunks) >= MAX_PEDACOS_TRILHA:
                raise HTTPException(429, "Limite de pedaços de áudio atingido nesta consulta.")
            anterior = len(chunks.get(seq, b""))
            novo_total = int(pacote["total_bytes"]) - anterior + len(bruto)
            if novo_total > MAX_AUDIO_CONSULTA_BYTES:
                raise HTTPException(413, "O áudio da consulta passou do limite permitido.")
            chunks[seq] = bruto
            trilha["tipo"] = tipo
            if seq == 0 or trilha["offset_s"] is None:
                trilha["offset_s"] = offset_s
            pacote["total_bytes"] = novo_total
            # Reconfirma concordância sob a mesma trava caso uma revogação concorrente tenha ocorrido.
            if not _transcricao_ligada(atual):
                _AUDIOS.pop(item_id, None)
                raise HTTPException(409, "A gravação só é aceita depois que o médico e o paciente concordarem.")
            if exigia_seq0 and item_id in _REINICIAR_TRILHAS:
                _, pendentes = _REINICIAR_TRILHAS[item_id]
                pendentes.discard(falante)
                if not pendentes:
                    _REINICIAR_TRILHAS.pop(item_id, None)
            entrar_em_gravacao = c_atual["estado"] != "gravando"

        if entrar_em_gravacao:
            with alterar():
                atual = _caso_medico(item_id, s)
                c = _garantir_consulta(atual)
                if not _transcricao_ligada(atual, c):
                    limpar_audios(item_id)
                    raise HTTPException(409, "A gravação só é aceita depois que o médico e o paciente concordarem.")
                if c["estado"] == "aguardando":
                    c["estado"] = "gravando"
                    audit.registrar("consulta_gravacao_iniciada", s["usuario"], {"id": item_id})

        return {"ok": True, "falante": falante, "seq": seq, "bytes": len(bruto), "estado": "gravando"}

    @r.post("/api/acolhe/{item_id}/consulta/encerrar", status_code=202)
    async def consulta_encerrar(
        item_id: str,
        request: Request,
        tarefas: BackgroundTasks,
        s: dict = Depends(sessao.medico),
    ):
        dados = await _ler_encerrar_opcional(request)
        trilhas_prontas: dict[str, dict[str, Any]] = {}
        sala_nome: str | None = None

        with alterar():
            item = _caso_medico(item_id, s)
            c = _garantir_consulta(item)
            if c["estado"] in ("transcrevendo", "gerando"):
                return JSONResponse({"estado": c["estado"]}, status_code=202)

            sala_nome = _nome_sala(item)
            if not sala_nome:
                raise HTTPException(409, "A sala de vídeo está fechada.")

            with _TRAVA:
                # Fecha a sala e descarta sinais em memória; o paciente encerra ao receber 409 no polling.
                _SINAIS.pop(item_id, None)
                _REINICIAR_TRILHAS.pop(item_id, None)
                pacote_audio = _AUDIOS.pop(item_id, None)

            audit.registrar("video_sinal", s["usuario"], {"id": item_id, "de": "medico", "tipo": "bye"})
            item.pop("sala_video", None)
            if item.get("status") == "aguardando_revisao":
                item["status"] = "revisado"
            c["espera"] = "vazia"
            audit.registrar("sala_video_encerrada", s["usuario"], {"id": item_id, "motivo": "consulta_encerrada"})

            conc = c["concordancia"]
            if not (conc.get("medico") is True and conc.get("paciente") is True):
                pacote_audio = None
                c["estado"] = "erro"
                c["erro"] = (
                    "Sem concordância dos dois participantes, a consulta não foi transcrita. "
                    "Siga com notas manuais."
                )
                audit.registrar("consulta_encerrada", s["usuario"], {
                    "id": item_id, "transcrever": False, "motivo": "sem_concordancia",
                })
                return JSONResponse({"estado": "erro", "erro": c["erro"]}, status_code=202)

            trilhas_prontas = _extrair_trilhas_audio(pacote_audio, sala_nome)
            pacote_audio = None
            if not trilhas_prontas:
                c["estado"] = "erro"
                c["erro"] = "Nenhum áudio foi gravado durante a consulta. Siga com notas manuais."
                audit.registrar("consulta_encerrada", s["usuario"], {
                    "id": item_id, "transcrever": False, "motivo": "sem_audio",
                })
                return JSONResponse({"estado": "erro", "erro": c["erro"]}, status_code=202)

            c["sala"] = sala_nome
            c["estado"] = "transcrevendo"
            c["erro"] = None
            c["segmentos"] = []
            c["resumo_medico"] = None
            c["orientacoes_id"] = None
            with _TRAVA:
                _PROCESSANDO.add(item_id)
            audit.registrar("consulta_encerrada", s["usuario"], {
                "id": item_id, "transcrever": True, "trilhas": sorted(trilhas_prontas),
            })

        tarefas.add_task(
            _processar_encerramento,
            item_id,
            sala_nome,
            s["usuario"],
            trilhas_prontas,
            dados.notas_medico.strip(),
        )
        return JSONResponse({"estado": "transcrevendo"}, status_code=202)

    @r.get("/api/acolhe/{item_id}/resumo-consulta")
    def resumo_consulta_ver(item_id: str, s: dict = Depends(sessao.medico)):
        item = _caso_medico(item_id, s)
        c = _consulta_efetiva(item)
        if c["resumo_medico"] is None:
            raise HTTPException(404, "O resumo desta consulta ainda não está disponível.")
        return deepcopy(c["resumo_medico"])

    @r.post("/api/acolhe/{item_id}/resumo-consulta/salvar")
    def resumo_consulta_salvar(
        item_id: str,
        body: SalvarResumoConsulta,
        s: dict = Depends(sessao.medico),
    ):
        if not body.texto_final.strip():
            raise HTTPException(400, "Escreva o texto do resumo antes de salvar.")
        with alterar():
            item = _caso_medico(item_id, s)
            c = _garantir_consulta(item)
            if c.get("resumo_medico") is None and c.get("estado") in ("transcrevendo", "gerando"):
                raise HTTPException(409, "Aguarde a geração do resumo terminar para editar.")
            resumo = resumo_consulta.atualizar_texto(c.get("resumo_medico"), body.texto_final)
            c["resumo_medico"] = resumo
            if item.get("status") == "aguardando_revisao":
                item["status"] = "revisado"
            audit.registrar("resumo_consulta_salvo", s["usuario"], {
                "id": item_id, "versao": resumo["versao"],
            })
            return deepcopy(resumo)

    return r
