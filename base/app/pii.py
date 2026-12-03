"""Filtro de dados pessoais antes de qualquer envio ao LLM (duas camadas).

1. NER (opcional, PII_NER_URL): BERTimbau fine-tuned no AnonyMED-BR, que acha NOMES, endereços, contatos e IDs.
   Roda localmente (ml/ner_pii/servico.py), então o texto não sai da máquina para ser mascarado.
2. Regex (sempre): CPF, CNS, telefone, e-mail, CEP e RG. É a rede de segurança se o NER falhar ou estiver desligado.
Não é anonimização perfeita: usar só dados sintéticos no protótipo; em produção, avaliar com dados reais sob CEP.
"""
from __future__ import annotations

import json
import os
import re
import urllib.request

PADROES: list[tuple[str, re.Pattern]] = [
    ("CPF", re.compile(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b")),
    ("CNS", re.compile(r"\b[1-2789]\d{2}\s?\d{4}\s?\d{4}\s?\d{4}\b")),
    ("EMAIL", re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b")),
    ("TELEFONE", re.compile(r"(?:\(?\b\d{2}\)?\s?)?\b9?\d{4}-?\d{4}\b")),
    ("CEP", re.compile(r"\b\d{5}-\d{3}\b")),
    ("RG", re.compile(r"\bRG[:\s]*[\d.\-xX]{5,}\b", re.IGNORECASE)),
]


# Número DITADO (voz → STT): "62 000 00136", "60-200-00-00-107", "6200000000107", "60 e 2 00 00 00 12 0".
# Mascara uma sequência de grupos de dígitos com ≥8 dígitos no total se houver palavra de contato logo antes
# ou algum grupo com ≥4 dígitos. Assim leituras de PA ("150 90 140 90") não são mascaradas.
CONTATO = re.compile(r"(telefone|celular|cel|zap|whats\w*|contato|n[uú]mero|fone|cpf|cns|cart[aã]o|rg)\W{0,3}(?:\w+\W+){0,3}$", re.I)
SEQ_DIG = re.compile(r"\b\d+(?:(?:[\s.\-/]+|\s+e\s+)\d+)*\b")


def _numero_ditado(texto: str, achados: list[dict]) -> str:
    def _sub(m: re.Match) -> str:
        grupos = re.findall(r"\d+", m.group())
        if sum(map(len, grupos)) < 8:
            return m.group()
        contexto = bool(CONTATO.search(texto[max(0, m.start() - 40):m.start()]))
        longo = any(len(g) >= 4 and not re.fullmatch(r"(19|20)\d\d", g) for g in grupos)  # ano não conta
        if not (contexto or longo):
            return m.group()
        achados.append({"tipo": "NUMERO_DITADO", "inicio": m.start(), "trecho_len": len(m.group()), "camada": "regex"})
        return "[NUMERO]"
    return SEQ_DIG.sub(_sub, texto)


def _ner(texto: str) -> list[dict]:
    url = os.getenv("PII_NER_URL", "")
    if not url:
        return []
    try:
        req = urllib.request.Request(url, data=json.dumps({"texto": texto}).encode(), headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=10) as r:
            return json.loads(r.read())["entidades"]
    except Exception:
        return []  # NER fora do ar: segue só com regex (fica registrado em 'camadas')


def mascarar(texto: str) -> tuple[str, list[dict]]:
    """Substitui dados pessoais por marcadores [TIPO]. Retorna texto e lista do que foi mascarado (sem o conteúdo)."""
    achados: list[dict] = []
    ents = sorted(_ner(texto), key=lambda e: e["inicio"], reverse=True)
    for e in ents:  # de trás para frente, para não deslocar os índices
        achados.append({"tipo": e["tipo"], "inicio": e["inicio"], "trecho_len": e["fim"] - e["inicio"], "camada": "ner"})
        texto = texto[:e["inicio"]] + f"[{e['tipo']}]" + texto[e["fim"]:]
    for tipo, rx in PADROES:
        def _sub(m: re.Match, tipo=tipo) -> str:
            achados.append({"tipo": tipo, "inicio": m.start(), "trecho_len": len(m.group()), "camada": "regex"})
            return f"[{tipo}]"
        texto = rx.sub(_sub, texto)
    texto = _numero_ditado(texto, achados)
    return texto, achados
