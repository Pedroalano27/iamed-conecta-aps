"""Avalia a triagem AcolheAPS (prioridade + local) contra o gabarito dos casos sintéticos.

Uso (dentro de base/):
  python -m eval.run_triagem ../trabalho/casos_codex.json            # usa LLM_PROVIDER do .env
  LLM_PROVIDER=mock python -m eval.run_triagem ../trabalho/casos_codex.json   # só formulário (ablação)

Métricas (o que vai para o slide):
  - concordância exata de prioridade; concordância de local (estrita e agrupada: rotina = teleconsulta|agendamento)
  - SUBTRIAGEM: sistema deu prioridade MENOR que o gabarito (o erro perigoso, meta 0)
  - SUPERTRIAGEM: sistema deu prioridade MAIOR (custo: lota a agenda / SAMU)
  - imediatos perdidos (gabarito imediato e sistema não): tem que ser 0
"""
from __future__ import annotations

import json
import os
import sys
import time
from collections import Counter
from pathlib import Path

from app.config import ROOT, env, load_task
from app.extract import extrair
from app.extract_regex import extrair_regex
from app.llm import LLMIndisponivel
from app.triagem import ORDEM, carregar_regras, decidir

GRUPO_LOCAL = {"teleconsulta": "rotina", "agendamento": "rotina"}


def extrair_campos(task, caso: dict) -> list:
    quem = caso["perfil"].get("quem_preenche", "paciente")
    return extrair(task, caso["relato"], f"quem preenche: {quem}")["campos"]


def avaliar_caso(regras, caso: dict, campos: list) -> dict:
    d = decidir(regras, caso["alarmes"], campos, caso.get("pa_referida"), caso.get("dias_desde_ultima_consulta_presencial"))
    g = caso["gabarito_proposto"]
    di = ORDEM.index(d["prioridade"]) - ORDEM.index(g["prioridade"])
    return {
        "id": caso["id"], "categoria": caso["categoria"],
        "gab": f"{g['prioridade']}/{g['local']}", "sis": f"{d['prioridade']}/{d['local']}",
        "prio_ok": di == 0, "local_ok": d["local"] == g["local"],
        "local_grupo_ok": GRUPO_LOCAL.get(d["local"], d["local"]) == GRUPO_LOCAL.get(g["local"], g["local"]),
        "sub": di > 0, "super": di < 0,
        "imediato_perdido": g["prioridade"] == "imediato" and d["prioridade"] != "imediato",
        "motivos": [m["regra"] for m in d["motivos"]],
    }


def main(caminho: str) -> None:
    task = load_task("configs/acolhe_has.yaml")
    regras = carregar_regras(ROOT / "configs/triagem_has.yaml")
    casos = json.loads(Path(caminho).read_text(encoding="utf-8"))
    provider = env("LLM_PROVIDER", "gemini")
    intervalo = float(os.getenv("EVAL_INTERVALO", "4.5"))
    ultimo = 0.0
    linhas, falhas_llm = [], 0
    t0 = time.time()
    for c in casos:
        campos = []
        if provider == "regex":
            campos = extrair_regex(c["relato"])
        elif provider != "mock":
            for tentativa in range(4):  # tier gratuito: 15 req/min; espera e tenta de novo
                if provider == "gemini":
                    time.sleep(max(0.0, intervalo - (time.time() - ultimo)))
                    ultimo = time.time()
                try:
                    campos = extrair_campos(task, c)
                    break
                except LLMIndisponivel as e:
                    if tentativa == 3:
                        falhas_llm += 1
                        print(f"[{c['id']}] LLM indisponível: {e}", file=sys.stderr)
                    else:
                        time.sleep(45)
        linhas.append(avaliar_caso(regras, c, campos))
    n = len(linhas)
    pct = lambda k: round(100 * sum(l[k] for l in linhas) / n, 1)
    res = {
        "provider": provider, "modelo": env("MARITACA_MODEL", "S5-br-sp") if provider == "maritaca" else env("LLM_MODEL", ""), "n_casos": n, "segundos": round(time.time() - t0, 1),
        "falhas_llm": falhas_llm,
        "concordancia_prioridade_%": pct("prio_ok"),
        "concordancia_local_estrita_%": pct("local_ok"),
        "concordancia_local_agrupada_%": pct("local_grupo_ok"),
        "concordancia_prioridade_e_local_agrupada_%": round(100 * sum(l["prio_ok"] and l["local_grupo_ok"] for l in linhas) / n, 1),
        "subtriagem_n": sum(l["sub"] for l in linhas),
        "supertriagem_n": sum(l["super"] for l in linhas),
        "imediatos_perdidos": sum(l["imediato_perdido"] for l in linhas),
        "erros_por_categoria": dict(Counter(l["categoria"] for l in linhas if not (l["prio_ok"] and l["local_grupo_ok"]))),
        "VALIDA": falhas_llm == 0,
        "aviso": "Gabarito proposto por modelo (Codex). O integrante de Medicina revisou as regras e os casos em que sistema e gabarito discordaram (trabalho/entregas/REVISAO_CLINICA_GODOY.md); os demais casos não tiveram revisão individual.",
    }
    print(json.dumps(res, ensure_ascii=False, indent=1))
    for l in linhas:
        if not (l["prio_ok"] and l["local_grupo_ok"]):
            print(f"  {'SUB ' if l['sub'] else 'SUPER' if l['super'] else 'LOCAL'} {l['id']} {l['categoria']:<16} gab={l['gab']:<28} sis={l['sis']:<28} {l['motivos']}")
    saida = Path(caminho).with_name(Path(caminho).stem + f".triagem_{provider}.json")
    saida.write_text(json.dumps({"resumo": res, "casos": linhas}, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
