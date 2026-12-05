"""Lembretes do check-in no celular do paciente (Web Push), sem dado pessoal saindo da UBS.

Como funciona:
- O paciente, no link do atendimento, toca em "Receber aviso neste celular". O navegador cria uma inscrição
  no serviço de push do próprio aparelho (Google, Mozilla, Apple ou Microsoft) e a página a manda para a UBS.
- No dia combinado (com antecedência configurável), ou quando a equipe toca em "Enviar lembrete agora",
  o servidor manda ao serviço de push um "toque" SEM CONTEÚDO, assinado com a chave VAPID da UBS.
- O próprio celular mostra um texto fixo ("A equipe da sua UBS quer saber como você está"). Nenhum nome,
  sintoma ou resultado passa pelo Google/Apple: não há payload para criptografar e nada para vazar.

Sem dependência nova: a assinatura ES256 do VAPID usa a biblioteca `cryptography` (já instalada).
A chave privada fica em base/data/vapid.pem (fora do git) e é criada sozinha na primeira vez.
"""
from __future__ import annotations

import asyncio
import base64
import json
import os
import time
import urllib.error
import urllib.request
from contextlib import asynccontextmanager, nullcontext
from datetime import datetime, timedelta, timezone
from typing import Callable
from urllib.parse import urlsplit

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from . import audit, sessao
from .config import ROOT

CHAVE_PADRAO = ROOT / "data" / "vapid.pem"
# Contato exigido pelos serviços de push (RFC 8292). Domínio reservado: não é de ninguém.
CONTATO = "mailto:lembretes@acolheaps.example"
MAX_INSCRICOES = 3  # celular, tablet, celular do familiar
# Só serviços de push conhecidos: impede usar o servidor da UBS para "chamar" endereços internos (SSRF).
HOSTS_PUSH = ("fcm.googleapis.com", "android.googleapis.com", "updates.push.services.mozilla.com",
              "push.apple.com", "notify.windows.com")


def _b64(dados: bytes) -> str:
    return base64.urlsafe_b64encode(dados).rstrip(b"=").decode()


def _caminho_chave():
    return os.getenv("ACOLHE_VAPID_PEM") or CHAVE_PADRAO


def chave_privada() -> ec.EllipticCurvePrivateKey:
    caminho = _caminho_chave()
    try:
        with open(caminho, "rb") as f:
            return serialization.load_pem_private_key(f.read(), password=None)
    except FileNotFoundError:
        chave = ec.generate_private_key(ec.SECP256R1())
        os.makedirs(os.path.dirname(os.fspath(caminho)), exist_ok=True)
        with open(caminho, "wb") as f:
            f.write(chave.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                        serialization.NoEncryption()))
        return chave


def chave_publica(chave: ec.EllipticCurvePrivateKey | None = None) -> str:
    """applicationServerKey do navegador: ponto não comprimido P-256 (65 bytes) em base64url."""
    chave = chave or chave_privada()
    return _b64(chave.public_key().public_bytes(serialization.Encoding.X962,
                                                serialization.PublicFormat.UncompressedPoint))


def jwt_vapid(endpoint: str, chave: ec.EllipticCurvePrivateKey | None = None, agora: float | None = None) -> str:
    """JWT ES256 do VAPID: audiência = origem do serviço de push, validade de 12 h."""
    chave = chave or chave_privada()
    u = urlsplit(endpoint)
    cab = _b64(json.dumps({"typ": "JWT", "alg": "ES256"}, separators=(",", ":")).encode())
    corpo = _b64(json.dumps({"aud": f"{u.scheme}://{u.netloc}", "exp": int((agora or time.time()) + 12 * 3600),
                             "sub": CONTATO}, separators=(",", ":")).encode())
    r, s = decode_dss_signature(chave.sign(f"{cab}.{corpo}".encode(), ec.ECDSA(hashes.SHA256())))
    return f"{cab}.{corpo}.{_b64(r.to_bytes(32, 'big') + s.to_bytes(32, 'big'))}"


def endpoint_valido(endpoint: str) -> bool:
    u = urlsplit(endpoint)
    host = (u.hostname or "").lower()
    return u.scheme == "https" and any(host == h or host.endswith("." + h) for h in HOSTS_PUSH)


def enviar_toque(endpoint: str) -> int:
    """Manda o push vazio. Devolve o status HTTP (201 = aceito; 404/410 = inscrição não existe mais)."""
    chave = chave_privada()
    req = urllib.request.Request(endpoint, data=b"", method="POST", headers={
        "TTL": str(24 * 3600), "Urgency": "high", "Content-Length": "0",
        "Authorization": f"vapid t={jwt_vapid(endpoint, chave)}, k={chave_publica(chave)}"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except (urllib.error.URLError, TimeoutError, OSError):
        return 0  # sem internet: tenta de novo na próxima volta


class Inscricao(BaseModel):
    endpoint: str = Field(max_length=1000)
    keys: dict[str, str] = Field(default_factory=dict)  # p256dh/auth: guardadas, mas não usadas (sem payload)


def antecedencia() -> timedelta:
    return timedelta(minutes=int(os.getenv("ACOLHE_LEMBRETE_ANTECEDENCIA_MIN", "120")))


def _publico(item: dict) -> dict:
    lem = item.get("lembrete") or {}
    return {"ativo": bool(lem.get("inscricoes")), "enviado_em": lem.get("enviado_em"),
            "aparelhos": len(lem.get("inscricoes", []))}


def enviar_todos(inscricoes: list[dict], enviar: Callable[[str], int] | None = None) -> list[tuple[str, int]]:
    """Fase de rede (fora da trava do estado): manda o toque a cada aparelho."""
    enviar = enviar or enviar_toque
    return [(i["endpoint"], enviar(i["endpoint"])) for i in inscricoes]


def registrar_envio(item: dict, resultados: list[tuple[str, int]], quem: str, motivo: str) -> dict:
    """Fase de estado (dentro da trava): remove inscrições que o serviço diz não existirem mais e audita."""
    lem = item.setdefault("lembrete", {"inscricoes": []})
    mortos = {e for e, st in resultados if st in (404, 410)}
    ok = sum(1 for _, st in resultados if 200 <= st < 300)
    lem["inscricoes"] = [i for i in lem.get("inscricoes", []) if i["endpoint"] not in mortos]
    if ok:
        lem["enviado_em"] = datetime.now(timezone.utc).isoformat()
    elif motivo == "checkin_agendado" and lem.get("inscricoes") and any(st == 0 or st >= 500 for _, st in resultados):
        # Falha transitória de rede/servidor push: permite nova tentativa na próxima volta do agendador.
        lem.pop("checkin_lembrado", None)
    audit.registrar("lembrete_enviado", quem, {"id": item["id"], "motivo": motivo, "aparelhos": len(resultados),
                                               "aceitos": ok})
    return {"enviados": ok, "aparelhos": len(resultados)}


def vencidos(fila: dict, agora: datetime | None = None) -> list[str]:
    """Casos com check-in combinado chegando (dentro da antecedência), ainda sem resposta e sem lembrete enviado."""
    agora = agora or datetime.now(timezone.utc)
    ids = []
    for item in fila.values():
        a, lem = item.get("checkin_agendado"), item.get("lembrete") or {}
        if not (a and lem.get("inscricoes")) or a.get("respondido_em") or lem.get("checkin_lembrado") == a["quando"]:
            continue
        if datetime.fromisoformat(a["quando"]) - antecedencia() <= agora:
            ids.append(item["id"])
    return ids


def rotas(fila: Callable[[], dict], episodio, alterar: Callable = nullcontext) -> APIRouter:
    """`episodio`: dependência que devolve o caso do token do link; `alterar`: contexto que persiste mudanças."""

    async def _laco():
        while True:
            await asyncio.sleep(30)
            try:
                await asyncio.to_thread(rodar_agendados)
            except Exception as erro:  # noqa: BLE001 — o laço de lembretes nunca derruba o servidor
                print(f"[lembretes] falha na volta do agendador: {erro!r}")

    @asynccontextmanager
    async def _ciclo(_app):
        tarefa = asyncio.create_task(_laco()) if os.getenv("ACOLHE_LEMBRETES_AUTO", "1") != "0" else None
        try:
            yield
        finally:
            if tarefa:
                tarefa.cancel()

    def rodar_agendados() -> int:
        with alterar():
            alvo = vencidos(fila())
            for cid in alvo:  # marca antes de enviar: dois laços nunca mandam o mesmo lembrete
                item = fila()[cid]
                item["lembrete"]["checkin_lembrado"] = item["checkin_agendado"]["quando"]
        for cid in alvo:
            item = fila().get(cid)
            if not item:
                continue
            resultados = enviar_todos(list(item["lembrete"].get("inscricoes", [])))
            with alterar():
                if cid in fila():
                    registrar_envio(fila()[cid], resultados, "sistema", "checkin_agendado")
        return len(alvo)

    r = APIRouter(lifespan=_ciclo)
    r.rodar_agendados = rodar_agendados  # para testes e para um disparo manual

    @r.get("/api/lembretes/chave")
    def chave():
        return {"chave": chave_publica()}

    @r.get("/api/paciente/lembrete")
    def estado(item: dict = Depends(episodio)):
        return _publico(item)

    @r.post("/api/paciente/lembrete")
    def ativar(i: Inscricao, item: dict = Depends(episodio)):
        if not endpoint_valido(i.endpoint):
            raise HTTPException(400, "Este navegador não oferece avisos. Use o lembrete na agenda do celular.")
        with alterar():
            item = fila().get(item["id"], item)
            lem = item.setdefault("lembrete", {"inscricoes": []})
            lem["inscricoes"] = ([x for x in lem.get("inscricoes", []) if x["endpoint"] != i.endpoint]
                                 + [i.model_dump()])[-MAX_INSCRICOES:]
            audit.registrar("lembrete_ativado", "paciente", {"id": item["id"], "aparelhos": len(lem["inscricoes"])})
            return _publico(item)

    @r.post("/api/paciente/lembrete/desativar")
    def desativar(item: dict = Depends(episodio)):
        with alterar():
            item = fila().get(item["id"], item)
            item["lembrete"] = {"inscricoes": []}
            audit.registrar("lembrete_desativado", "paciente", {"id": item["id"]})
            return _publico(item)

    @r.post("/api/acolhe/{item_id}/lembrete")
    def enviar_agora(item_id: str, s: dict = Depends(sessao.equipe)):
        """A equipe manda o lembrete na hora (ex.: o paciente não respondeu). O texto no celular é sempre o fixo."""
        item = fila().get(item_id)
        if not item:
            raise HTTPException(404, "não encontrado")
        if not (item.get("lembrete") or {}).get("inscricoes"):
            raise HTTPException(409, "O paciente não ligou os avisos no celular. Use o telefone ou a visita do ACS.")
        resultados = enviar_todos(list(item["lembrete"]["inscricoes"]))
        with alterar():
            res = registrar_envio(fila()[item_id], resultados, s["usuario"], "equipe")
        if not res["enviados"]:
            raise HTTPException(502, "O serviço de avisos do celular não respondeu. Tente de novo ou ligue para o paciente.")
        return {**res, **_publico(fila()[item_id])}

    return r
