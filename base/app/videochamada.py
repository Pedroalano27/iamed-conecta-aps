"""Videochamada WebRTC 1:1 (sinalização HTTP, ICE e concordância de transcrição).

Princípios de segurança e privacidade:
- Sinalização WebRTC (offer, answer, ice, bye) fica APENAS em memória, por sala aberta,
  com limites de tamanho (32 KB por sinal) e de quantidade, e é apagada quando a sala fecha.
- Sala fechada recusa envio e leitura de sinais (HTTP 409).
- Rotas `/api/acolhe/{id}/...` exigem sessão do perfil médico na mesma UBS do caso.
- Rotas `/api/paciente/...` exigem o token do episódio (`X-Episodio`) e nunca expõem
  transcrição, resumo médico, notas nem rascunhos.
- Auditoria registra apenas metadados, SEM SDP, SEM candidatos ICE, SEM áudio e SEM texto.
"""
from __future__ import annotations

from contextlib import nullcontext
from copy import deepcopy
import json
from threading import RLock
from typing import Any, Callable, Literal

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Request
from pydantic import BaseModel, Field, StrictBool, ValidationError
from pydantic_core import from_json

from . import audit, sessao
from .config import env

STUN_PADRAO = "stun:stun.l.google.com:19302"
MAX_SINAL_BYTES = 32 * 1024
MAX_CORPO_SINAL_BYTES = 64 * 1024
MAX_SINAIS_SALA = 200
TIPOS_SINAL_AUDITADOS = frozenset({"offer", "answer", "bye"})

_TRAVA = RLock()
_SINAIS: dict[str, dict[str, Any]] = {}  # item_id -> {"sala": str, "seq": int, "sinais": list[dict]}
_AUDIOS: dict[str, dict[str, Any]] = {}  # reservado para áudio em memória (C3), descartado após ASR ou revogação


class Sinal(BaseModel):
    tipo: Literal["offer", "answer", "ice", "bye"]
    dados: dict[str, Any] = Field(default_factory=dict)


class Concordancia(BaseModel):
    concorda: StrictBool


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
    """Descarta todo o estado efêmero em memória (sinais e áudio)."""
    limpar_sinais(item_id)
    limpar_audios(item_id)


def guardar_audio(item_id: str, falante: str, tipo: str, audio: bytes) -> None:
    with _TRAVA:
        _AUDIOS.setdefault(item_id, {})[falante] = (tipo, audio)


def retirar_audios(item_id: str) -> dict:
    with _TRAVA:
        audios = _AUDIOS.get(item_id, {})
        if set(audios) != {"medico", "paciente"}:
            raise HTTPException(409, "Envie as duas trilhas da chamada antes de transcrever.")
        return _AUDIOS.pop(item_id)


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
    return {
        "sala": atual.get("sala") or sala_atual,
        "concordancia": {
            "medico": conc.get("medico") if isinstance(conc.get("medico"), bool) else None,
            "paciente": conc.get("paciente") if isinstance(conc.get("paciente"), bool) else None,
        },
        "estado": atual.get("estado") or "aguardando",
        "segmentos": list(atual.get("segmentos") or []),
        "resumo_medico": atual.get("resumo_medico"),
        "orientacoes_id": atual.get("orientacoes_id"),
        "erro": atual.get("erro"),
    }


def _garantir_consulta(item: dict) -> dict[str, Any]:
    """Inicializa ou reinicia `item['consulta']` quando uma sala diferente foi aberta (dentro de `alterar()`)."""
    sala_atual = _nome_sala(item)
    atual = item.get("consulta")
    if not isinstance(atual, dict) or (
        sala_atual is not None and atual.get("sala") is not None and atual.get("sala") != sala_atual
    ):
        limpar_audios(item["id"])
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
    }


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
    }


def _revogar_gravacao(item_id: str, consulta: dict[str, Any]) -> None:
    """Ao retirar concordância, descarta áudio temporário e interrompe o estado de gravação."""
    limpar_audios(item_id)
    consulta.pop("gravacao", None)
    if consulta.get("estado") == "gravando":
        consulta["estado"] = "aguardando"
    elif consulta.get("estado") in {"transcrevendo", "gerando"}:
        consulta.update(estado="erro", erro="A concordância foi retirada. Escreva a partir das notas, se precisar.")


def _purgar_salas_inativas(casos: dict[str, dict]) -> None:
    """Remove da memória sinais de salas já encerradas ou de casos removidos."""
    inativos = [
        cid for cid, fila_s in _SINAIS.items()
        if cid not in casos or _nome_sala(casos[cid]) != fila_s.get("sala")
    ]
    for cid in inativos:
        _SINAIS.pop(cid, None)


def _obter_fila_sinais(casos: dict[str, dict], item: dict) -> dict[str, Any]:
    """Devolve a fila de sinais da sala aberta; recusa com 409 se a sala estiver fechada."""
    item_id = item["id"]
    sala_nome = _nome_sala(item)
    with _TRAVA:
        if not sala_nome:
            _SINAIS.pop(item_id, None)
            raise HTTPException(409, "A sala de vídeo está fechada.")
        atual = _SINAIS.get(item_id)
        if atual is None or atual.get("sala") != sala_nome:
            _purgar_salas_inativas(casos)
            atual = {"sala": sala_nome, "seq": 0, "sinais": []}
            _SINAIS[item_id] = atual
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


def rotas(fila: Callable[[], dict], episodio, alterar: Callable = nullcontext) -> APIRouter:
    """Cria o router de videochamada (ICE, sinalização e concordância) no padrão de `app/lembretes.py`."""
    r = APIRouter()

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

    async def _publicar_sinal(item: dict, de: Literal["medico", "paciente"], usuario: str, request: Request) -> dict[str, int]:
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
        return await _publicar_sinal(atual, "paciente", "paciente", request)

    @r.get("/api/paciente/sinal")
    def sinal_paciente_ler(desde: int = Query(0, ge=0), item: dict = Depends(episodio)):
        atual = fila().get(item["id"])
        if atual is None:
            raise HTTPException(401, "Link inválido ou vencido. Procure a sua UBS ou o seu ACS. Em caso de urgência ligue 192.")
        return _listar_sinais(atual, "medico", desde)

    @r.post("/api/acolhe/{item_id}/consulta/concordancia")
    def concordancia_medico(item_id: str, body: Concordancia, s: dict = Depends(sessao.medico)):
        with alterar():
            item = _caso_medico(item_id, s)
            c = _garantir_consulta(item)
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
        return estado_medico(item)

    return r
