"""Motor de regras determinísticas (YAML). Coisas críticas NÃO ficam a cargo do LLM.

Formato do YAML:
regras:
  - id: exemplo
    nivel: alto            # alto | medio | info
    mensagem: "Texto mostrado ao profissional"
    se_contem: ["regex1", "regex2"]   # dispara se QUALQUER regex casar
    exceto_se: ["nega\\s+\\w*\\s*regex1"]  # opcional: não dispara se casar
    campo_vazio: campo_id  # opcional: dispara se o campo extraído estiver vazio
"""
from __future__ import annotations

import re
from pathlib import Path

import yaml


def carregar(caminho: Path | None) -> list[dict]:
    if not caminho or not caminho.exists():
        return []
    return (yaml.safe_load(caminho.read_text(encoding="utf-8")) or {}).get("regras", [])


def avaliar(regras: list[dict], texto: str, campos: list[dict] | None = None) -> list[dict]:
    por_id = {c["id"]: c for c in (campos or [])}
    alertas = []
    for r in regras:
        disparou, trecho = False, None
        for rx in r.get("se_contem", []):
            m = re.search(rx, texto, re.IGNORECASE)
            if m:
                disparou, trecho = True, m.group()
                break
        if disparou and any(re.search(rx, texto, re.IGNORECASE) for rx in r.get("exceto_se", [])):
            disparou = False
        cv = r.get("campo_vazio")
        if cv and cv in por_id and not por_id[cv].get("valor"):
            disparou, trecho = True, None
        if disparou:
            alertas.append({"id": r["id"], "nivel": r.get("nivel", "info"),
                            "mensagem": r["mensagem"], "trecho": trecho})
    ordem = {"alto": 0, "medio": 1, "info": 2}
    return sorted(alertas, key=lambda a: ordem.get(a["nivel"], 3))
