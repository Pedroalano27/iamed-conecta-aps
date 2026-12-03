"""Avalia a extração num conjunto de casos com gabarito e gera as métricas do slide.

Uso (dentro de base/):  python -m eval.run_eval eval/casos_exemplo.json

Formato do JSON:
[{"id": "c1", "texto": "...", "esperado": {"campo": "valor" | null, ...}}, ...]
Campo com null no gabarito = a informação NÃO está no texto (a IA deve deixar vazio).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from rapidfuzz import fuzz

from app.config import load_task
from app.extract import _norm, extrair

LIMIAR_VALOR = 75


def bate(previsto: str | None, esperado: str | None) -> bool:
    if not previsto or not esperado:
        return False
    return fuzz.token_set_ratio(_norm(previsto), _norm(esperado)) >= LIMIAR_VALOR


def main(caminho: str) -> None:
    task = load_task()
    casos = json.loads(Path(caminho).read_text(encoding="utf-8"))
    m = dict(acertos=0, erros_valor=0, omissoes=0, invencoes=0, vazios_corretos=0, bloqueados=0, total=0)
    detalhes = []
    for caso in casos:
        res = extrair(task, caso["texto"])
        for c in res["campos"]:
            if c["id"] not in caso["esperado"]:
                continue
            esp, prev = caso["esperado"][c["id"]], c["valor"]
            m["total"] += 1
            m["bloqueados"] += c["status"] == "sem_evidencia"
            if esp is None and not prev:
                m["vazios_corretos"] += 1; tipo = "vazio_ok"
            elif esp is None and prev:
                m["invencoes"] += 1; tipo = "INVENCAO"
            elif esp and not prev:
                m["omissoes"] += 1; tipo = "omissao"
            elif bate(prev, esp):
                m["acertos"] += 1; tipo = "ok"
            else:
                m["erros_valor"] += 1; tipo = "erro_valor"
            if tipo not in ("ok", "vazio_ok"):
                detalhes.append({"caso": caso["id"], "campo": c["id"], "tipo": tipo, "esperado": esp, "previsto": prev})

    t = max(m["total"], 1)
    print(json.dumps(m, ensure_ascii=False, indent=2))
    print(f"\nAcurácia por campo: {(m['acertos'] + m['vazios_corretos']) / t:.1%}")
    print(f"Taxa de invenção (preencheu o que não existia): {m['invencoes'] / t:.1%}")
    print(f"Campos bloqueados pelo verificador: {m['bloqueados']}")
    out = Path(caminho).with_suffix(".resultado.json")
    out.write_text(json.dumps({"metricas": m, "falhas": detalhes}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Falhas detalhadas em {out}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "eval/casos_exemplo.json")
