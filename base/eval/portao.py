"""Compara um modelo candidato com as linhas de base da triagem sintética."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from decimal import Decimal, InvalidOperation
from pathlib import Path
from unittest.mock import patch

import httpx

if __name__ == "__main__":
    os.environ["PYTHON_DOTENV_DISABLED"] = "1"

from app.config import ROOT, env, load_task
from app.llm import LLMIndisponivel, MARITACA_MODELO_PADRAO, MARITACA_URL_PADRAO
from app.triagem import carregar_regras
from eval.run_triagem import avaliar_caso, extrair_campos
from eval.uso_maritaca import MedicaoInterrompida, PRECO_ENTRADA, PRECO_SAIDA, UsoMaritaca

REFERENCIA = Path(__file__).with_name("linha_de_base.json")
TETO_F5 = Decimal(30)
PRECOS = {
    "s5-br-sp": (PRECO_ENTRADA, PRECO_SAIDA),
    "s5": (Decimal("0.00000050"), Decimal("0.00000250")),
    "s5-nano": (Decimal("0.00000010"), Decimal("0.00000060")),
}


def carregar_conjuntos() -> dict:
    base = json.loads(REFERENCIA.read_text(encoding="utf-8"), parse_float=Decimal)
    conjuntos = {}
    for nome in ("dev", "holdout"):
        referencia = base[nome]
        arquivo = ROOT.parent / "trabalho" / referencia["casos"]
        fonte = arquivo.read_text(encoding="utf-8")
        if hashlib.sha256(fonte.encode()).hexdigest() != referencia["sha256"]:
            raise ValueError(f"O conjunto {nome} mudou desde a linha de base.")
        casos = json.loads(fonte)
        if not casos or len(casos) != referencia["n"]:
            raise ValueError(f"Tamanho do conjunto {nome} incompatível com a linha de base.")
        conjuntos[nome] = referencia, casos
    return conjuntos


def pontuar(linhas: list[dict], referencia: Decimal) -> dict:
    n = len(linhas)
    acertos = sum(linha["prio_ok"] for linha in linhas)
    sub = sum(linha["sub"] for linha in linhas)
    imediatos = sum(linha["imediato_perdido"] for linha in linhas)
    return {
        "n_casos": n, "acertos": acertos,
        "acerto_prioridade_pct": round(100 * acertos / n, 2),
        "referencia_pct": float(referencia),
        "subtriagem": sub, "imediatos_perdidos": imediatos,
        "aprovado": sub == imediatos == 0 and 100 * acertos >= (referencia - 2) * n,
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gasto-max", default="5", help="Limite desta execução em reais.")
    parser.add_argument("--gasto-anterior", help="Total acumulado da F5, com reserva, em reais.")
    args = parser.parse_args(argv)
    provedor = env("LLM_PROVIDER", "mock")
    if provedor not in {"mock", "maritaca"}:
        parser.error("Use LLM_PROVIDER=mock ou maritaca.")
    modelo = None if provedor == "mock" else env("MARITACA_MODEL") or MARITACA_MODELO_PADRAO
    if provedor == "maritaca":
        if modelo.lower() not in PRECOS:
            parser.error("Use um modelo com tarifa cadastrada: S5, S5-br-sp ou S5-nano.")
        if not env("MARITACA_API_KEY").strip() or args.gasto_anterior is None:
            parser.error("A Maritaca exige credencial no ambiente e --gasto-anterior.")
    try:
        anterior, maximo = Decimal(args.gasto_anterior or "0"), Decimal(args.gasto_max)
        intervalo = float(env("EVAL_INTERVALO", "1.5"))
        if not math.isfinite(intervalo) or any(not v.is_finite() or not 0 <= v <= TETO_F5 for v in (anterior, maximo)):
            raise ValueError
    except (InvalidOperation, ValueError):
        parser.error("Informe gastos entre 0 e 30 reais e um EVAL_INTERVALO válido.")
    try:
        conjuntos = carregar_conjuntos()
    except (OSError, KeyError, ValueError) as erro:
        parser.error(f"Não foi possível validar a linha de base e seus conjuntos. {erro}")

    teto = min(anterior + maximo, TETO_F5)
    precos = PRECOS[modelo.lower()] if modelo else PRECOS["s5-br-sp"]
    uso = UsoMaritaca(httpx.post, anterior, intervalo, limite=teto, precos=precos)
    ambiente = {
        "LLM_RECORD": "0", "ACOLHE_USO_IA": "0", "ACOLHE_TETO_IA_MES": "",
        "MARITACA_BASE_URL": MARITACA_URL_PADRAO,
        "PII_EXIGIR_NER": "1", "PII_NER_URL": "http://127.0.0.1:8766",
    }
    regras = carregar_regras(ROOT / "configs/triagem_has.yaml")
    task = load_task("configs/acolhe_has.yaml")
    resultados, interrupcao = {}, None
    try:
        with patch.dict(os.environ, ambiente), patch.object(httpx, "post", uso.post):
            for nome, (referencia, casos) in conjuntos.items():
                linhas = []
                for caso in casos:
                    campos = [] if provedor == "mock" else extrair_campos(task, caso)
                    linhas.append(avaliar_caso(regras, caso, campos))
                resultados[nome] = pontuar(linhas, referencia["acerto_prioridade_pct"])
    except (LLMIndisponivel, MedicaoInterrompida) as erro:
        interrupcao = str(erro)
    except KeyboardInterrupt:
        interrupcao = "Avaliação interrompida."

    aprovado = len(resultados) == len(conjuntos) and all(r["aprovado"] for r in resultados.values())
    print(json.dumps({"provedor": provedor, "modelo": modelo, "conjuntos": resultados,
                      "aprovado": aprovado, "interrupcao": interrupcao,
                      "limite_acumulado_reais": str(teto), "uso": uso.resumo()}, ensure_ascii=False, indent=2))
    return 0 if aprovado else 1


if __name__ == "__main__":
    raise SystemExit(main())
