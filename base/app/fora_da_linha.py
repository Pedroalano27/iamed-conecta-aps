"""Sinalização experimental para a equipe a partir do relato mascarado."""
from __future__ import annotations

import re

from . import triagem
from .config import env
from .extract_regex import NEG, PADROES
from .linhas import LINHA_PADRAO


MENSAGEM = "Fora da linha de cuidado: equipe avalia"

_OUTRAS_QUEIXAS = re.compile(r"\b(?:diarreia|dor nas costas|lombalgia|gripe|ansiedade)\b", re.IGNORECASE)
_CITACAO_HAS = re.compile(
    r"\b(?:hipertens\w*|press[aã]o|anti-?hipertens\w*|losartana|captopril|enalapril|"
    r"anlodipino|hidroclorotiazida|renovar (?:a )?receita|dor (?:de|na) cabe[cç]a|"
    r"tontur\w*|palpita\w*|cora[cç][aã]o disparado|incha[cç]\w*|sangue na urina|pouca urina)\b",
    re.IGNORECASE,
)
_CAMPOS_HAS = tuple(re.compile(padrao, re.IGNORECASE) for padrao in PADROES.values())


def aviso_equipe(item: dict) -> str | None:
    if env("ACOLHE_FORA_DA_LINHA", "0") != "1" or item.get("linha", LINHA_PADRAO) != "has":
        return None
    relato = item.get("relato_mascarado") or ""
    # Uma menção à linha, mesmo negada, torna a sinalização conservadora em relatos mistos.
    if not any(not NEG.search(relato[max(0, m.start() - 40):m.start()]) for m in _OUTRAS_QUEIXAS.finditer(relato)):
        return None
    if _CITACAO_HAS.search(relato) or triagem.ler_pa(relato) or any(p.search(relato) for p in _CAMPOS_HAS):
        return None
    return MENSAGEM
