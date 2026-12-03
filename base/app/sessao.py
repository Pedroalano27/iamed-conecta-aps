"""Login mínimo de DEMONSTRAÇÃO para as telas da equipe (revisão cruzada 03/12).

O papel (enfermeiro, médico, ACS) e o usuário vêm da SESSÃO no servidor, nunca do JSON enviado pelo navegador.
Assim, ninguém "se declara médico" para baixar uma prioridade ou aprovar orientações.

Limites assumidos: PIN único de demonstração (ACOLHE_DEMO_PIN no .env) e sessões em memória. Num piloto, o login seria
o do município (SSO/gov.br ou e-SUS), com usuário nominal e perfil vindo do CNES.
"""
from __future__ import annotations

import hmac
import os
import secrets
import time

from fastapi import Header, HTTPException

PERFIS = {"enfermeiro": "Enfermagem (demo)", "medico": "Médico(a) (demo)", "acs": "ACS (demo)"}
DURACAO_S = 8 * 3600  # um turno
SESSOES: dict[str, dict] = {}


def _pin() -> str:
    return os.getenv("ACOLHE_DEMO_PIN", "2026")  # PIN só de demonstração; troque no .env


def entrar(perfil: str, pin: str) -> dict:
    if perfil not in PERFIS:
        raise HTTPException(400, "Perfil inválido.")
    if not hmac.compare_digest((pin or "").encode(), _pin().encode()):
        raise HTTPException(401, "PIN incorreto.")
    token = secrets.token_urlsafe(24)
    s = {"perfil": perfil, "usuario": f"{perfil}-demo", "nome": PERFIS[perfil], "expira": time.time() + DURACAO_S}
    SESSOES[token] = s
    return {"token": token, "perfil": perfil, "nome": s["nome"], "usuario": s["usuario"]}


def sair(token: str) -> None:
    SESSOES.pop(token, None)


def _sessao(authorization: str | None) -> dict:
    token = (authorization or "").removeprefix("Bearer ").strip()
    s = SESSOES.get(token)
    if not s or s["expira"] < time.time():
        SESSOES.pop(token, None)
        raise HTTPException(401, "Entre com o perfil da equipe para ver esta tela.")
    return s


def equipe(authorization: str | None = Header(None)) -> dict:
    """Qualquer perfil da equipe (enfermagem, médico, ACS)."""
    return _sessao(authorization)


def clinico(authorization: str | None = Header(None)) -> dict:
    """Só enfermagem ou médico(a)."""
    s = _sessao(authorization)
    if s["perfil"] not in ("enfermeiro", "medico"):
        raise HTTPException(403, "Só enfermagem ou médico(a).")
    return s


def medico(authorization: str | None = Header(None)) -> dict:
    """Só médico(a): orientações pós-teleconsulta."""
    s = _sessao(authorization)
    if s["perfil"] != "medico":
        raise HTTPException(403, "Só o(a) médico(a) gera e aprova orientações.")
    return s
