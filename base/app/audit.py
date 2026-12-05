"""Log de auditoria append-only com encadeamento de hash (adulteração detectável)."""
from __future__ import annotations

import hashlib
import json
import threading
from datetime import datetime, timezone
from pathlib import Path

from .config import ROOT, env

LOG = Path(env("ACOLHE_AUDIT", "") or ROOT / "data" / "audit.jsonl")
# Ler o último hash e anexar a linha são UMA operação: duas requisições ao mesmo tempo não podem ler o mesmo
# hash anterior (a cadeia quebraria). Um processo do protótipo; num piloto, banco com transação.
_TRAVA = threading.Lock()


def _ultimo_hash() -> str:
    registros = listar(1)
    return registros[0]["hash"] if registros else "0" * 64


def registrar(evento: str, usuario: str, dados: dict) -> dict:
    with _TRAVA:
        return _registrar(evento, usuario, dados)


def _registrar(evento: str, usuario: str, dados: dict) -> dict:
    LOG.parent.mkdir(parents=True, exist_ok=True)
    reg = {
        "quando": datetime.now(timezone.utc).isoformat(),
        "evento": evento,
        "usuario": usuario,
        "dados": dados,
        "hash_anterior": _ultimo_hash(),
    }
    reg["hash"] = hashlib.sha256(json.dumps(reg, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(reg, ensure_ascii=False) + "\n")
    return reg


def _ler_linhas(n: int = 50) -> tuple[list[dict], bool]:
    if not LOG.exists():
        return [], True
    texto = LOG.read_text(encoding="utf-8").strip()
    if not texto:
        return [], True
    registros, integro = [], True
    for linha in texto.split("\n")[-n:]:
        try:
            reg = json.loads(linha)
            if isinstance(reg, dict):
                registros.append(reg)
            else:
                integro = False
        except json.JSONDecodeError:
            integro = False
    return registros, integro


def listar(n: int = 50) -> list[dict]:
    return _ler_linhas(n)[0]


def ler_cadeia() -> list[dict]:
    with _TRAVA:
        return listar(10**9)


def verificar_integridade(registros: list[dict] | None = None) -> bool:
    if registros is None:
        with _TRAVA:
            registros, ok_json = _ler_linhas(10**9)
        if not ok_json:
            return False
    anterior = "0" * 64
    for reg in registros:
        if not isinstance(reg, dict) or "hash" not in reg or "hash_anterior" not in reg:
            return False
        conteudo = reg.copy()
        h = conteudo.pop("hash")
        if reg["hash_anterior"] != anterior:
            return False
        if hashlib.sha256(json.dumps(conteudo, ensure_ascii=False, sort_keys=True).encode()).hexdigest() != h:
            return False
        anterior = h
    return True
