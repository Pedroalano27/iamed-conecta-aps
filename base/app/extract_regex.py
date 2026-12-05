"""Extrator de linha de base SEM IA: palavras-chave + negação simples (estilo NegEx).

Serve só para comparação honesta no slide: formulário puro x palavras-chave x LLM.
Não entende familiar ("meu marido teve"), passado ("em 2018") nem paráfrases ("a mão ficou boba").
"""
from __future__ import annotations

import re

PADROES = {
    "dor_peito": r"(dor|aperto|apertad\w*|peso|pontada)\s+(no|do|n[ao])?\s*peito|peito\s+(doendo|apertado|pesado)",
    "falta_ar": r"falta\s+de\s+ar|ar\s+(faltando|curto)|sem\s+ar|dispneia|cansa[cç]o\s+pra\s+respirar",
    "boca_torta_fraqueza_fala": r"boca\s+(torta|entort\w*)|fala\s+(enrolad\w*|embolad\w*)|fraqueza\s+(no|do|de um)\s+lado|bra[cç]o\s+(n[aã]o\s+levanta|fraco|dormente)",
    "dor_cabeca_subita_forte": r"dor\s+(de|na)\s+cabe[cç]a\s+(forte|fort[ií]ssima|de repente|do nada)|pior\s+dor\s+de\s+cabe[cç]a",
    "visao_alterada": r"vis[aã]o\s+(turva|emba[cç]ad\w*|dupla|escur\w*)|vista\s+(escur\w*|apag\w*|emba[cç]ad\w*|ruim)",
    "desmaio_confusao": r"desmai\w*|apagou|confus[ao]|n[aã]o\s+reconhece|perdeu\s+os\s+sentidos",
    "urina_inchaco": r"sangue\s+na\s+urina|urin\w*\s+(pouco|muito\s+menos)|incha[cç]\w*\s+(muito|de\s+repente|s[uú]bit\w*)",
    "palpitacao_tontura": r"cora[cç][aã]o\s+(disparado|acelerado|batendo\s+muito)|palpita[cç][aã]o|tontura\s+(forte|ao\s+levantar)",
    "gestacao": r"gr[aá]vida|gestante|gesta[cç][aã]o|semanas\s+de\s+gesta|engravid\w*",
    "sem_remedio": r"(rem[eé]dio|medica[cç][aã]o|comprimido)s?\s+(acabou|acabaram)|fiquei\s+sem\s+(o\s+)?rem[eé]dio|sem\s+rem[eé]dio",
    "pedido_dose": r"(dobrar|aumentar|tomar\s+mais|dose\s+extra|qual\s+dose|quantos\s+comprimidos?)",
}
NEG = re.compile(r"\b(n[aã]o|nega\w*|sem|nem|nunca|num)\b[^.?!]{0,30}$", re.IGNORECASE)


def extrair_regex(texto: str) -> list[dict]:
    campos = []
    for cid, rx in PADROES.items():
        m = re.search(rx, texto, re.IGNORECASE)
        if not m:
            campos.append({"id": cid, "valor": "nao_informado", "evidencia": None, "status": "ausente"}); continue
        negado = bool(NEG.search(texto[max(0, m.start() - 40):m.start()])) and cid not in ("sem_remedio",)
        campos.append({"id": cid, "valor": "negado" if negado else "presente", "evidencia": m.group(), "status": "encontrado"})
    pa = re.search(r"\d{2,3}\s*(?:x|/|por)\s*\d{1,3}", texto)
    campos.append({"id": "pa_no_texto", "valor": pa.group() if pa else None, "evidencia": pa.group() if pa else None,
                   "status": "encontrado" if pa else "ausente"})
    return campos
