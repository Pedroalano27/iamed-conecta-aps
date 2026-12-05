"""Login mínimo de DEMONSTRAÇÃO para as telas da equipe (revisão cruzada 03/12).

O papel (enfermeiro, médico, ACS) e o usuário vêm da SESSÃO no servidor, nunca do JSON enviado pelo navegador.
Assim, ninguém "se declara médico" para baixar uma prioridade ou aprovar orientações.

Limites assumidos: PIN único de demonstração (ACOLHE_DEMO_PIN no .env). Num piloto, o login seria
o do município (SSO/gov.br ou e-SUS), com usuário nominal e perfil vindo do CNES.
"""
from __future__ import annotations

import hashlib
import hmac
import math
import os
import secrets
import threading
import time
from typing import Literal, get_args

from fastapi import Header, HTTPException

PERFIS = {"enfermeiro": "Enfermagem (demo)", "medico": "Médico(a) (demo)", "acs": "ACS (demo)"}
UnidadeDemo = Literal["UBS Demo Centro", "UBS Demo Norte"]
UNIDADES = get_args(UnidadeDemo)
UBS_PADRAO = UNIDADES[0]
# Dados FICTÍCIOS para o protótipo. No piloto, cada município troca por nome, endereço, telefone e área (CNES).
# O slug vira o link divulgado em cartaz, QR code ou pelo ACS: index.html?ubs=<slug>.
UNIDADES_INFO = {
    "UBS Demo Centro": {"slug": "centro", "endereco": "Rua Exemplo, 100 · Centro (endereço fictício)",
                        "telefone": "(62) 0000-0001", "bairros": ["Centro", "Setor Central", "Vila Exemplo"]},
    "UBS Demo Norte": {"slug": "norte", "endereco": "Avenida Modelo, 200 · Jardim Norte (endereço fictício)",
                       "telefone": "(62) 0000-0002", "bairros": ["Jardim Norte", "Vila Aurora", "Parque das Flores"]},
}
assert set(UNIDADES_INFO) == set(UNIDADES)
DURACAO_S = 8 * 3600  # um turno
SESSOES: dict[str, dict] = {}
MAX_TENTATIVAS_PIN = 5
JANELA_PIN_S = 300
MAX_IPS_PIN = 4096
_FALHAS_PIN: dict[str, list[float]] = {}
_TRAVA_PIN = threading.Lock()


def limpar_tentativas() -> None:
    """Limpa o histórico de tentativas de PIN em memória (uso em testes)."""
    with _TRAVA_PIN:
        _FALHAS_PIN.clear()


def _verificar_bloqueio_pin(ip: str | None) -> None:
    if not ip:
        return
    agora = time.monotonic()
    with _TRAVA_PIN:
        falhas = [t for t in _FALHAS_PIN.get(ip, ()) if agora - t < JANELA_PIN_S]
        if falhas:
            _FALHAS_PIN[ip] = falhas
        else:
            _FALHAS_PIN.pop(ip, None)
        if len(falhas) >= MAX_TENTATIVAS_PIN:
            espera = max(1, math.ceil(JANELA_PIN_S - (agora - falhas[0])))
            raise HTTPException(
                429,
                "Muitas tentativas de PIN incorreto. Aguarde alguns minutos e tente novamente.",
                headers={"Retry-After": str(espera)},
            )


def _registrar_falha_pin(ip: str | None) -> None:
    if not ip:
        return
    agora = time.monotonic()
    with _TRAVA_PIN:
        if ip not in _FALHAS_PIN and len(_FALHAS_PIN) >= MAX_IPS_PIN:
            # Remove entradas expiradas primeiro para evitar crescimento ilimitado em memória.
            for k in [k for k, ts in _FALHAS_PIN.items() if not any(agora - t < JANELA_PIN_S for t in ts)]:
                del _FALHAS_PIN[k]
        falhas = [t for t in _FALHAS_PIN.get(ip, ()) if agora - t < JANELA_PIN_S]
        falhas.append(agora)
        _FALHAS_PIN[ip] = falhas


def _pin() -> str:
    return os.getenv("ACOLHE_DEMO_PIN", "2026")  # PIN só de demonstração; troque no .env


def pin_livre() -> bool:
    """Piloto aberto a avaliadores (ACOLHE_PIN_LIVRE=1): qualquer PIN não vazio entra; a tela de login avisa."""
    return os.getenv("ACOLHE_PIN_LIVRE", "0") == "1"


def _chave(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def entrar(perfil: str, pin: str, ubs: str = UBS_PADRAO, *, ip: str | None = None) -> dict:
    if perfil not in PERFIS:
        raise HTTPException(400, "Perfil inválido.")
    _verificar_bloqueio_pin(ip)
    if pin_livre():
        if not (pin or "").strip():
            raise HTTPException(401, "Digite qualquer PIN para entrar.")
    elif not hmac.compare_digest((pin or "").encode(), _pin().encode()):
        _registrar_falha_pin(ip)
        raise HTTPException(401, "PIN incorreto.")
    if ubs not in UNIDADES:
        raise HTTPException(400, "Escolha uma UBS da demonstração.")
    if ip:
        with _TRAVA_PIN:
            _FALHAS_PIN.pop(ip, None)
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
