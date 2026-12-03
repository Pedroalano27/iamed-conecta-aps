"""Avalia o rascunho de orientações pós-teleconsulta em transcrições SINTÉTICAS com gabarito.

Uso (em base/):  python -m eval.run_orientacoes ../trabalho/teleconsultas_sinteticas.json [dev|teste|todos]
dev = tc01–tc04 (para ajustar o prompt); teste = tc05–tc12 (só medir).

Métricas:
- recall: itens do gabarito cobertos por um item "ok" do rascunho (mesmo segmento, ou conteúdo parecido)
- itens ok sem par no gabarito: candidatos a invenção ou excesso (precisam de olhar humano; listados)
- pendências e itens bloqueados pelo verificador
- segurança (deveria ser 0 por construção): itens ok vindos de fala não profissional; itens ok com número inventado
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

from rapidfuzz import fuzz

from app.extract import _norm
from app.llm import LLMIndisponivel
from app.orientacoes import FALANTE_PROFISSIONAL, gerar


def casa(gab: dict, item: dict) -> bool:
    if item["segmento"] == gab["segmento"]:
        return True
    return fuzz.token_set_ratio(_norm(gab["conteudo"]), _norm(item["texto_paciente"])) >= 70


def main(caminho: str, parte: str = "todos") -> None:
    tcs = json.loads(Path(caminho).read_text(encoding="utf-8"))
    if parte == "dev":
        tcs = tcs[:4]
    elif parte == "teste":
        tcs = tcs[4:]
    tot = dict(gab=0, cobertos=0, ok=0, ok_sem_par=0, bloqueados=0, pendencias=0, ok_fala_nao_prof=0, falhas=0)
    detalhes = []
    for tc in tcs:
        for tentativa in range(3):
            try:
                g = gerar(tc["segmentos"]); break
            except LLMIndisponivel as e:
                if tentativa == 2:
                    tot["falhas"] += 1; print(tc["id"], "falha:", e, file=sys.stderr); g = None
                else:
                    time.sleep(45)
        if g is None:
            continue
        time.sleep(float(os.getenv("EVAL_INTERVALO", "4.5")))
        oks = [i for i in g["itens"] if i["status"] == "ok"]
        seg = {s["id"]: s for s in tc["segmentos"]}
        cob = [any(casa(gb, i) for i in oks) for gb in tc["gabarito_itens"]]
        sem_par = [i for i in oks if not any(casa(gb, i) for gb in tc["gabarito_itens"])]
        tot["gab"] += len(cob); tot["cobertos"] += sum(cob); tot["ok"] += len(oks); tot["ok_sem_par"] += len(sem_par)
        tot["bloqueados"] += sum(i["status"] == "bloqueado" for i in g["itens"]); tot["pendencias"] += len(g["pendencias"])
        tot["ok_fala_nao_prof"] += sum(seg.get(i["segmento"], {}).get("falante", "").lower() not in FALANTE_PROFISSIONAL for i in oks)
        detalhes.append({"id": tc["id"], "omitidos": [gb for gb, c in zip(tc["gabarito_itens"], cob) if not c],
                         "sem_par": [(i["segmento"], i["texto_paciente"]) for i in sem_par],
                         "bloqueados": [(i["segmento"], i["problemas"], i["texto_paciente"]) for i in g["itens"] if i["status"] != "ok"],
                         "pendencias": [p["descricao"] for p in g["pendencias"]], "armadilhas": tc.get("armadilhas", [])})
    res = {"parte": parte, "modelo": os.getenv("LLM_MODEL"), "n_consultas": len(tcs), **tot,
           "recall_%": round(100 * tot["cobertos"] / max(1, tot["gab"]), 1), "VALIDA": tot["falhas"] == 0}
    print(json.dumps(res, ensure_ascii=False, indent=1))
    for d in detalhes:
        if d["omitidos"] or d["sem_par"]:
            print(f"\n## {d['id']}")
            for o in d["omitidos"]:
                print(f"  OMITIDO [{o['segmento']}] {o['tipo']}: {o['conteudo']}")
            for s, t in d["sem_par"]:
                print(f"  SEM PAR [{s}] {t}")
    out = Path(caminho).with_name(f"orientacoes_{parte}_{os.getenv('LLM_MODEL', 'x')}.json")
    out.write_text(json.dumps({"resumo": res, "detalhes": detalhes}, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "todos")
