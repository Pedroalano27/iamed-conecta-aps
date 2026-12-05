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
    ("TELEFONE", re.compile(r"(?:\+?55\s*)?(?:\(?\b\d{2}\)?\s*)?\b(?:9\s?)?\d{4}-?\d{4}\b")),
    ("CEP", re.compile(r"\b\d{5}-\d{3}\b")),
    ("RG", re.compile(r"\bRG[:\s]*[\d.\-xX]{5,}\b", re.IGNORECASE)),
    ("DATA_NASCIMENTO", re.compile(
        r"\b(?:nascid[oa]\s+em|data\s+de\s+nascimento|nascimento|nasc\.?|dn)\s*[:\-]?\s*\d{1,2}[/\-.]\d{1,2}[/\-.]\d{2,4}\b",
        re.IGNORECASE,
    )),
    # Endereço só no formato formal (tipo de via e nomes com maiúscula + número). Escrito solto ("caí na rua e bati
    # a cabeça") fica com o NER: um regex frouxo aqui engolia sintomas antes de a IA ler.
    ("ENDERECO", re.compile(
        r"\b(?:Rua|R\.|Avenida|Av\.|Travessa|Alameda|Rodovia|Estrada|Pra[çc]a)\s+"
        r"(?:[A-ZÀ-Ý0-9][\wÀ-ÿ'.\-]*|d[aeo]s?)(?:\s+(?:[A-ZÀ-Ý0-9][\wÀ-ÿ'.\-]*|d[aeo]s?)){0,5}"
        r",?\s*(?:n[º°o.]?\s*)?\d{1,5}\b"
        r"(?:,?\s*(?:Qd\.?|Quadra|Lt\.?|Lote|Bl\.?|Bloco|Ap\.?|Apto\.?|Casa)\s*[\w.\-]{1,6})*"
    )),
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


class NerIndisponivel(RuntimeError):
    """NER fora do ar ou sem PII_NER_URL, com PII_EXIGIR_NER=1: não enviar o texto a provedor externo."""


# O BERTimbau aceita até 512 tokens por chamada. Acima disso o serviço quebra e, com PII_EXIGIR_NER=1, a IA
# fica bloqueada (ex.: transcrição de teleconsulta longa). Por isso o texto vai ao NER em trechos de até
# NER_MAX_CARACTERES, cortados em fim de frase ou espaço, e as posições são somadas de volta.
NER_MAX_CARACTERES = 1200


def _trechos(texto: str, limite: int = NER_MAX_CARACTERES) -> list[tuple[int, str]]:
    """Divide o texto em (início, trecho) com até `limite` caracteres, sem cortar palavra."""
    partes: list[tuple[int, str]] = []
    i = 0
    while i < len(texto):
        fim = min(len(texto), i + limite)
        if fim < len(texto):
            janela = texto[i:fim]
            corte = max(janela.rfind(sep) for sep in ("\n", ". ", "? ", "! ", "; "))
            if corte < limite // 2:
                corte = janela.rfind(" ")
            if corte > 0:
                fim = i + corte + 1
        partes.append((i, texto[i:fim]))
        i = fim
    return partes


def _ner_trecho(url: str, texto: str) -> list[dict]:
    req = urllib.request.Request(url, data=json.dumps({"texto": texto}).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req, timeout=10) as r:  # local: sem proxy
        return json.loads(r.read())["entidades"]


def _ner(texto: str) -> tuple[list[dict], str]:
    """(entidades, estado) com estado ∈ {"ativo", "desligado", "falhou"}. Falha NÃO é silenciosa: quem chama decide."""
    url = os.getenv("PII_NER_URL", "")
    if not url:
        return [], "desligado"
    try:
        entidades: list[dict] = []
        for inicio, trecho in _trechos(texto):
            if not trecho.strip():
                continue
            for e in _ner_trecho(url, trecho):
                entidades.append({**e, "inicio": e["inicio"] + inicio, "fim": e["fim"] + inicio})
        return entidades, "ativo"
    except Exception:
        return [], "falhou"


def mascarar(texto: str, uso_local: bool = False) -> tuple[str, list[dict]]:
    """Substitui dados pessoais por marcadores [TIPO]. Retorna texto e lista do que foi mascarado (sem o conteúdo)."""
    t, achados, _ = mascarar_com_status(texto, uso_local)
    return t, achados


def mascarar_com_status(texto: str, uso_local: bool = False) -> tuple[str, list[dict], str]:
    """Como `mascarar`, mais o estado do NER ("ativo" | "desligado" | "falhou").

    Com PII_EXIGIR_NER=1 (recomendado fora da demo), NER configurado e fora do ar levanta NerIndisponivel:
    falha FECHADA, o texto não segue só com regex para um provedor externo. `uso_local=True` (texto que fica só no
    servidor da UBS, ex.: relato guardado para a enfermagem ler) dispensa a exigência.
    """
    achados: list[dict] = []
    entidades, estado = _ner(texto)
    if estado in ("falhou", "desligado") and not uso_local and os.getenv("PII_EXIGIR_NER", "0") == "1":
        raise NerIndisponivel("NER de dados pessoais fora do ar")
    ents = sorted(entidades, key=lambda e: e["inicio"], reverse=True)
    for e in ents:  # de trás para frente, para não deslocar os índices
        achados.append({"tipo": e["tipo"], "inicio": e["inicio"], "trecho_len": e["fim"] - e["inicio"], "camada": "ner"})
        texto = texto[:e["inicio"]] + f"[{e['tipo']}]" + texto[e["fim"]:]
    for tipo, rx in PADROES:
        def _sub(m: re.Match, tipo=tipo) -> str:
            achados.append({"tipo": tipo, "inicio": m.start(), "trecho_len": len(m.group()), "camada": "regex"})
            return f"[{tipo}]"
        texto = rx.sub(_sub, texto)
    texto = _numero_ditado(texto, achados)
    return texto, achados, estado
