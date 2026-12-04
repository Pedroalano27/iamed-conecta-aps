"""Contabilidade de chamadas ao provedor.

ACOLHE_USO_IA aponta para o JSONL local de uso. As tarifas em R$/Mtoks
(IA_PRECO_ENTRADA_MTOK, IA_PRECO_SAIDA_MTOK) são aplicadas no registro.
O teto mensal usa as tarifas registradas no mês civil do servidor.
"""
from __future__ import annotations

import json
from contextlib import contextmanager
from contextvars import ContextVar
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from threading import Lock

from .config import ROOT, env

_ETAPA = ContextVar("etapa_ia", default="outra")
_TRAVA = Lock()
_ZERO = Decimal(0)


@contextmanager
def etapa(nome: str):
    token = _ETAPA.set(nome)
    try:
        yield
    finally:
        _ETAPA.reset(token)


def etapa_atual() -> str:
    return _ETAPA.get()


def _agora() -> datetime:
    return datetime.now().astimezone()


def _arquivo() -> Path:
    return Path(env("ACOLHE_USO_IA") or ROOT / "data" / "uso_ia.jsonl")


def _valor(nome: str, texto: str) -> Decimal:
    try:
        valor = Decimal(texto)
    except InvalidOperation:
        raise ValueError(f"{nome} precisa ser um valor não negativo em reais.") from None
    if not valor.is_finite() or valor < 0:
        raise ValueError(f"{nome} precisa ser um valor não negativo em reais.")
    return valor


def teto_mensal() -> Decimal | None:
    texto = env("ACOLHE_TETO_IA_MES").strip()
    return _valor("ACOLHE_TETO_IA_MES", texto) if texto else None


def registrar(etapa, provedor, modelo, tokens_entrada, tokens_saida) -> None:
    """Registra uma tentativa. Com contagem ausente, marca a estimativa como parcial."""
    if provedor in {"mock", "replay"}:
        return
    entrada = tokens_entrada if type(tokens_entrada) is int and tokens_entrada >= 0 else None
    saida = tokens_saida if type(tokens_saida) is int and tokens_saida >= 0 else None
    preco_entrada = _valor("IA_PRECO_ENTRADA_MTOK", env("IA_PRECO_ENTRADA_MTOK") or "0.65")
    preco_saida = _valor("IA_PRECO_SAIDA_MTOK", env("IA_PRECO_SAIDA_MTOK") or "3.25")
    custo = ((entrada or 0) * preco_entrada + (saida or 0) * preco_saida) / 1_000_000
    reg = {"quando": _agora().isoformat(), "etapa": etapa, "provedor": provedor, "modelo": modelo,
           "tokens_entrada": entrada or 0, "tokens_saida": saida or 0,
           "custo_estimado_reais": str(custo), "sem_medicao": entrada is None or saida is None}
    arquivo = _arquivo()
    with _TRAVA:
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        with arquivo.open("a", encoding="utf-8") as f:
            f.write(json.dumps(reg, ensure_ascii=False) + "\n")


def _registros():
    with _TRAVA:
        try:
            f = _arquivo().open(encoding="utf-8")
        except FileNotFoundError:
            return
        with f:
            for linha in f:
                yield json.loads(linha)


def custo_do_mes() -> Decimal:
    referencia = _agora().date().isoformat()[:7]
    return sum((Decimal(r["custo_estimado_reais"]) for r in _registros()
                if r["quando"][:7] == referencia), _ZERO)


def _totais() -> dict:
    return {"chamadas": 0, "tokens_entrada": 0, "tokens_saida": 0,
            "custo_estimado_reais": _ZERO, "sem_medicao": 0}


def _somar(total: dict, r: dict) -> None:
    total["chamadas"] += 1
    total["tokens_entrada"] += r["tokens_entrada"]
    total["tokens_saida"] += r["tokens_saida"]
    total["custo_estimado_reais"] += Decimal(r["custo_estimado_reais"])
    total["sem_medicao"] += r["sem_medicao"]


def resumo(desde: date | str | None = None) -> dict:
    """Totais desde a data indicada, inclusive, e totais independentes do mês local."""
    referencia = _agora().date().isoformat()[:7]
    if isinstance(desde, str):
        desde = date.fromisoformat(desde)
    if isinstance(desde, datetime):
        desde = desde.date()
    inicio = desde.isoformat() if desde is not None else ""
    total, mes = _totais(), _totais()
    por_etapa, mes_por_etapa = {}, {}
    for r in _registros():
        dia = r["quando"][:10]
        if dia >= inicio:
            _somar(total, r)
            _somar(por_etapa.setdefault(r["etapa"], _totais()), r)
        if dia[:7] == referencia:
            _somar(mes, r)
            _somar(mes_por_etapa.setdefault(r["etapa"], _totais()), r)
    for grupo in (total, mes, *por_etapa.values(), *mes_por_etapa.values()):
        grupo["custo_estimado_reais"] = str(grupo["custo_estimado_reais"])
    teto = teto_mensal()
    return {"total": total, "por_etapa": por_etapa, "teto_reais": str(teto) if teto is not None else None,
            "mes": {"referencia": referencia, **mes, "por_etapa": mes_por_etapa}}
