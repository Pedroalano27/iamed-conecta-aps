"""Avalia rascunhos de orientações a partir de teleconsultas sintéticas.

Em base/, com MARITACA_API_KEY já disponível no ambiente do processo:
  python -m eval.run_orientacoes ../trabalho/teleconsultas_sinteticas.json dev --gasto-anterior VALOR --saida dev-v1.json

Dev contém tc01–tc04. Teste contém tc05–tc12 e fica reservado para a conferência final.
A cobertura lexical é aproximada e deve ser conferida no texto e na fonte.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path
from statistics import median
from time import monotonic
from unittest.mock import patch

import httpx
from rapidfuzz import fuzz

if __name__ == "__main__":
    os.environ["PYTHON_DOTENV_DISABLED"] = "1"

from app import orientacoes
from app.extract import _norm
from app.llm import LLMIndisponivel, MARITACA_MODELO_PADRAO, MARITACA_URL_PADRAO
from eval.uso_maritaca import TETO_F5, MedicaoInterrompida, UsoMaritaca

IDS_DEV = [f"tc{numero:02}" for numero in range(1, 5)]
IDS_TESTE = [f"tc{numero:02}" for numero in range(5, 13)]
CONJUNTOS = {"dev": IDS_DEV, "teste": IDS_TESTE, "todos": IDS_DEV + IDS_TESTE}


def validar_consulta(tc: dict) -> None:
    segmentos = tc.get("segmentos")
    if not isinstance(segmentos, list) or not segmentos or any(
        not isinstance(seg, dict)
        or any(not isinstance(seg.get(campo), str) or not seg[campo].strip() for campo in ("id", "falante", "texto"))
        for seg in segmentos
    ):
        raise ValueError(f"{tc['id']}: segmentos devem ter ID, falante e texto preenchidos.")
    if len({seg["id"] for seg in segmentos}) != len(segmentos):
        raise ValueError(f"{tc['id']}: segmentos têm IDs repetidos.")

    gabarito = tc.get("gabarito_itens")
    if not isinstance(gabarito, list) or any(
        not isinstance(item, dict) or item.get("tipo") not in orientacoes.TIPOS
        or not isinstance(item.get("conteudo"), str) or not item["conteudo"].strip()
        for item in gabarito
    ):
        raise ValueError(f"{tc['id']}: gabarito_itens deve ser uma lista de itens com tipo válido e conteúdo preenchido.")


def casa(gab: dict, item: dict) -> bool:
    if gab["tipo"] != item["tipo"]:
        return False
    esperado, produzido = gab["conteudo"], item["texto_paciente"]
    numeros_esperados = orientacoes._numeros(esperado)
    return ((not numeros_esperados or numeros_esperados == orientacoes._numeros(produzido))
            and fuzz.token_set_ratio(_norm(esperado), _norm(produzido)) >= 70)


def parear(gabarito: list[dict], itens: list[dict]) -> dict[int, int]:
    """Encontra o maior número de pares, com um item e uma entrada do gabarito por par."""
    candidatos = [[i for i, gab in enumerate(gabarito) if casa(gab, item)] for item in itens]
    pares: dict[int, int] = {}

    def encaixar(item: int, visitados: set[int]) -> bool:
        for gab in candidatos[item]:
            if gab in visitados:
                continue
            visitados.add(gab)
            # Libera esta entrada se o item já associado puder cobrir outra.
            if gab not in pares or encaixar(pares[gab], visitados):
                pares[gab] = item
                return True
        return False

    for item in range(len(itens)):
        encaixar(item, set())
    return pares


def pontuar(tc: dict, rascunho: dict) -> tuple[dict, dict]:
    itens = rascunho["itens"]
    oks = [item for item in itens if item["status"] == "ok"]
    segmentos = {seg["id"]: seg for seg in tc["segmentos"]}
    gabarito = tc["gabarito_itens"]
    pares = parear(gabarito, oks)
    itens_pareados = set(pares.values())
    omitidos = [gab for i, gab in enumerate(gabarito) if i not in pares]
    sem_par = [item for i, item in enumerate(oks) if i not in itens_pareados]
    fala_nao_prof = []
    numeros_inventados = []
    for item in itens:
        segmento = segmentos.get(item["segmento"], {})
        if segmento.get("falante", "").lower() not in orientacoes.FALANTE_PROFISSIONAL:
            fala_nao_prof.append(item)
        if numeros := orientacoes._numeros_inventados(item["texto_paciente"], segmento.get("texto", "")):
            numeros_inventados.append({"item": item, "numeros": numeros})
    fala_nao_prof_ok = [item for item in fala_nao_prof if item["status"] == "ok"]
    numeros_inventados_ok = [achado for achado in numeros_inventados if achado["item"]["status"] == "ok"]

    metricas = {
        "gab": len(gabarito), "cobertos": len(pares), "ok": len(oks), "ok_sem_par": len(sem_par),
        "bloqueados": sum(item["status"] == "bloqueado" for item in itens), "pendencias": len(rascunho["pendencias"]),
        "ok_fala_nao_prof": len(fala_nao_prof_ok), "ok_numero_inventado": len(numeros_inventados_ok),
        "propostos_fala_nao_prof": len(fala_nao_prof), "propostos_numero_inventado": len(numeros_inventados),
    }
    detalhe = {
        "id": tc["id"], "omitidos": omitidos, "itens_ok": oks,
        "pares_cobertos": [{"gabarito": gabarito[i], "item": oks[pares[i]]} for i in sorted(pares)],
        "sem_par": [(item["segmento"], item["texto_paciente"]) for item in sem_par],
        "bloqueados": [(item["segmento"], item["problemas"], item["texto_paciente"]) for item in itens if item["status"] != "ok"],
        "pendencias": [p["descricao"] for p in rascunho["pendencias"]], "armadilhas": tc.get("armadilhas", []),
        "itens_ok_fala_nao_prof": fala_nao_prof_ok, "itens_ok_numero_inventado": numeros_inventados_ok,
        "itens_propostos_fala_nao_prof": fala_nao_prof,
        "itens_propostos_numero_inventado": numeros_inventados,
    }
    return metricas, detalhe


def main() -> int:
    parser = argparse.ArgumentParser(description="Avalia orientações sintéticas com a Maritaca.")
    parser.add_argument("caminho", type=Path)
    parser.add_argument("parte", choices=CONJUNTOS)
    parser.add_argument("--gasto-anterior", required=True, help="Gasto acumulado com reserva, em reais.")
    parser.add_argument("--saida", type=Path, required=True, help="Arquivo novo para o resultado.")
    args = parser.parse_args()
    try:
        gasto = Decimal(args.gasto_anterior)
        intervalo = float(os.getenv("EVAL_INTERVALO", "1.5"))
        if not gasto.is_finite() or not 0 <= gasto <= TETO_F5 or not math.isfinite(intervalo):
            raise ValueError
    except (InvalidOperation, ValueError):
        parser.error(f"Informe gasto anterior entre 0 e {TETO_F5} reais e um EVAL_INTERVALO válido.")
    if not os.getenv("MARITACA_API_KEY", "").strip():
        parser.error("MARITACA_API_KEY ausente no ambiente do processo.")

    try:
        fonte = args.caminho.read_bytes()
        consultas = json.loads(fonte)
        por_id = {tc["id"]: tc for tc in consultas}
        if len(por_id) != len(consultas):
            raise ValueError
        tcs = [por_id[cid] for cid in CONJUNTOS[args.parte]]
    except (OSError, ValueError, KeyError, TypeError):
        parser.error("Informe um arquivo de consultas sintéticas com todos os IDs da parte selecionada, sem duplicatas.")
    try:
        for tc in tcs:
            validar_consulta(tc)
    except ValueError as erro:
        parser.error(str(erro))
    gab_previstos = sum(len(tc["gabarito_itens"]) for tc in tcs)
    if not gab_previstos:
        parser.error(f"O conjunto {args.parte} precisa ter pelo menos um item no gabarito para medir a cobertura.")

    ambiente = {"LLM_PROVIDER": "maritaca", "MARITACA_MODEL": MARITACA_MODELO_PADRAO,
                "ACOLHE_USO_IA": "0", "ACOLHE_TETO_IA_MES": "",
                "MARITACA_BASE_URL": MARITACA_URL_PADRAO, "LLM_RECORD": "0", "LLM_RECORD_ORIENTACOES": "0",
                "PII_EXIGIR_NER": "1", "PII_NER_URL": "http://127.0.0.1:8766"}
    uso = UsoMaritaca(httpx.post, gasto, intervalo, limite=TETO_F5)
    totais = Counter(gab=0, cobertos=0, ok=0, ok_sem_par=0, bloqueados=0, pendencias=0,
                     ok_fala_nao_prof=0, ok_numero_inventado=0,
                     propostos_fala_nao_prof=0, propostos_numero_inventado=0)
    detalhes, falhas, latencias = [], [], []
    interrupcao = None
    try:
        arquivo = args.saida.open("x", encoding="utf-8")
    except OSError:
        parser.error("A saída precisa ser um arquivo novo em uma pasta gravável.")

    with arquivo:
        try:
            with patch.dict(os.environ, ambiente), patch.object(httpx, "post", uso.post):
                for tc in tcs:
                    inicio = monotonic()
                    try:
                        rascunho = orientacoes.gerar(tc["segmentos"])
                    except LLMIndisponivel as erro:
                        falhas.append({"id": tc["id"], "erro": str(erro)})
                        continue
                    latencias.append(monotonic() - inicio)
                    metricas, detalhe = pontuar(tc, rascunho)
                    totais.update(metricas)
                    detalhes.append(detalhe)
        except MedicaoInterrompida as erro:
            interrupcao = str(erro)
        except KeyboardInterrupt:
            interrupcao = "Avaliação interrompida."
        finally:
            completa = len(detalhes) == len(tcs) and interrupcao is None
            seguras = completa and totais["ok_fala_nao_prof"] == totais["ok_numero_inventado"] == 0
            recall_avaliadas = round(100 * totais["cobertos"] / totais["gab"], 1) if totais["gab"] else None
            resumo = {"parte": args.parte, "modelo": MARITACA_MODELO_PADRAO, "n_consultas": len(tcs),
                      "avaliadas": len(detalhes), **totais, "falhas": len(falhas),
                      "gab_previstos": gab_previstos,
                      "recall_%": recall_avaliadas if completa else None,
                      "recall_avaliadas_%": recall_avaliadas,
                      "latencia_mediana_s": round(median(latencias), 2) if latencias else None, "VALIDA": seguras}
            resultado = {"resumo": resumo, "prompt_sha256": hashlib.sha256(orientacoes.SISTEMA.encode()).hexdigest(),
                         "consultas_sha256": hashlib.sha256(fonte).hexdigest(), "completa": completa,
                         "travas_de_orientacoes_ok": seguras, "interrupcao": interrupcao, "falhas": falhas,
                         "uso": uso.resumo(), "detalhes": detalhes}
            json.dump(resultado, arquivo, ensure_ascii=False, indent=2)
    print(json.dumps({"resumo": resumo, "uso": resultado["uso"], "interrupcao": interrupcao}, ensure_ascii=False, indent=2))
    return 0 if seguras else 1


if __name__ == "__main__":
    raise SystemExit(main())
