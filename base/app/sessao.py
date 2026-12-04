"""Login mínimo de DEMONSTRAÇÃO para as telas da equipe (revisão cruzada 03/12).

O papel (enfermeiro, médico, ACS) e o usuário vêm da SESSÃO no servidor, nunca do JSON enviado pelo navegador.
Assim, ninguém "se declara médico" para baixar uma prioridade ou aprovar orientações.

Limites assumidos: PIN único de demonstração (ACOLHE_DEMO_PIN no .env). Num piloto, o login seria
o do município (SSO/gov.br ou e-SUS), com usuário nominal e perfil vindo do CNES.
"""
from __future__ import annotations

import hashlib
import hmac
import os
import secrets
import time
from typing import Literal, get_args

from fastapi import Header, HTTPException

PERFIS = {"enfermeiro": "Enfermagem (demo)", "medico": "Médico(a) (demo)", "acs": "ACS (demo)"}
UnidadeDemo = Literal["UBS Demo Centro", "UBS Demo Norte"]
UNIDADES = get_args(UnidadeDemo)
UBS_PADRAO = UNIDADES[0]
DURACAO_S = 8 * 3600  # um turno
SESSOES: dict[str, dict] = {}


def _pin() -> str:
    return os.getenv("ACOLHE_DEMO_PIN", "2026")  # PIN só de demonstração; troque no .env


def _chave(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def entrar(perfil: str, pin: str, ubs: str = UBS_PADRAO) -> dict:
    if perfil not in PERFIS:
        raise HTTPException(400, "Perfil inválido.")
    if not hmac.compare_digest((pin or "").encode(), _pin().encode()):
        raise HTTPException(401, "PIN incorreto.")
    if ubs not in UNIDADES:
        raise HTTPException(400, "Escolha uma UBS da demonstração.")
    token = secrets.token_urlsafe(24)
    agora = time.time()
    for chave in [chave for chave, sessao in SESSOES.items() if sessao["expira"] < agora]:
        del SESSOES[chave]
    s = {"perfil": perfil, "usuario": f"{perfil}-demo", "nome": PERFIS[perfil], "expira": agora + DURACAO_S,
         "ubs": ubs}
    SESSOES[_chave(token)] = s
    return {"token": token, "perfil": perfil, "nome": s["nome"], "usuario": s["usuario"], "ubs": ubs}


def sair(token: str) -> None:
    SESSOES.pop(_chave(token), None)


def _sessao(authorization: str | None) -> dict:
    token = (authorization or "").removeprefix("Bearer ").strip()
    s = SESSOES.get(_chave(token))
    if not s or s["expira"] < time.time():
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
