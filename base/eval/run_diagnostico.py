"""Avalia modelos na geração do diagnóstico situacional em 3 territórios sintéticos.

Uso em base/:
  python -m eval.run_diagnostico --provedor mock
  python -m eval.run_diagnostico --provedor maritaca --teto 5 --saida diag_maritaca.json
  python -m eval.run_diagnostico --provedor ollama --modelo medgemma2:e4b-q4_K_M --num-ctx 16384 --sem-pensamento --saida diag_medgemma.json

Regras:
- 3 territórios 100% sintéticos (UBS Demo Centro, UBS Demo Norte e UBS Demo Periferia não planejada).
- Somente agregados vão ao modelo; células de 1 a 4 casos aparecem como "<5".
- A chave da Maritaca vem do ambiente ou de base/.env local e NUNCA é impressa nem gravada.
- Gasto máximo da Maritaca travado em R$ 5,00 (padrão).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from statistics import median
from time import monotonic
from unittest.mock import patch

import httpx
from dotenv import dotenv_values

from app import diagnostico_territorio as dt
from app.config import ROOT
from app.llm import LLMIndisponivel, MARITACA_MODELO_PADRAO, MARITACA_URL_PADRAO, _respeita_esquema
from eval.uso_maritaca import MedicaoInterrompida, UsoMaritaca

TETO_MAXIMO_REAIS = Decimal("5.00")

CENARIOS_SINTETICOS = [
    {
        "id": "centro_planejado",
        "ubs": "UBS Demo Centro",
        "perfil": "Bairro planejado (alta proporção de idosos 65+)",
        "acolhimentos": 8,
        "imediatos": 1,       # <5
        "prioritarios": 2,    # <5
        "no_dia": 2,          # <5
        "barreiras": 2,       # <5
        "tarefas_acs": 3,     # <5
        "busca_ativa": 1,     # <5
        "piorou": 1,          # <5
        "orientacoes_pub": 5,
    },
    {
        "id": "norte_expansao",
        "ubs": "UBS Demo Norte",
        "perfil": "Bairro em expansão urbana (PA C5 abaixo da meta, barreiras de horário)",
        "acolhimentos": 12,
        "imediatos": 2,       # <5
        "prioritarios": 5,
        "no_dia": 3,          # <5
        "barreiras": 6,
        "tarefas_acs": 7,
        "busca_ativa": 2,     # <5
        "piorou": 3,          # <5
        "orientacoes_pub": 6,
    },
    {
        "id": "periferia_nao_planejada",
        "ubs": "UBS Demo Periferia",
        "perfil": "Periferia não planejada (alta vulnerabilidade, baixo cadastro e PA C5 crítica)",
        "acolhimentos": 14,
        "imediatos": 2,       # <5
        "prioritarios": 6,
        "no_dia": 4,          # <5
        "barreiras": 9,
        "tarefas_acs": 10,
        "busca_ativa": 5,
        "piorou": 4,          # <5
        "orientacoes_pub": 5,
    },
]


def montar_fila_sintetica(cenario: dict) -> tuple[dict, list[dict]]:
    """Cria fila operacional 100% sintética e sem dados pessoais para alimentar montar_agregados."""
    agora = datetime(2026, 12, 4, 12, 0, tzinfo=timezone.utc).isoformat()
    fila: dict[str, dict] = {}
    n = cenario["acolhimentos"]
    n_imed = cenario["imediatos"]
    n_prio = cenario["prioritarios"]
    n_dia = cenario["no_dia"]

    for i in range(n):
        cid = f"s{i + 1:02d}"
        if i < n_imed:
            prio = "imediato"
        elif i < n_imed + n_prio:
            prio = "prioritario"
        elif i < n_imed + n_prio + n_dia:
            prio = "no_dia"
        else:
            prio = "programado"

        tarefas = []
        if i < cenario["tarefas_acs"]:
            tarefas.append({"para": "ACS", "tarefa": "Visita domiciliar de apoio"})
        if i < cenario["busca_ativa"]:
            tarefas.append({"para": "ACS", "tarefa": "Busca ativa: sem resposta ao check-in"})

        historico = [{"checkin": "piorou"}] if i < cenario["piorou"] else []
        fila[cid] = {
            "id": cid,
            "ubs": cenario["ubs"],
            "criado": agora,
            "quem_preenche": "acs" if i % 3 == 0 else "paciente",
            "entrada": {"pedido_humano": False},
            "status": "revisado",
            "decisao": {"prioridade": prio, "tarefas": tarefas, "elegivel_teleconsulta": prio == "programado"},
            "decisao_so_formulario": prio,
            "barreira": {"motivo": "transporte"} if i < cenario["barreiras"] else None,
            "orientacao_enviada": {"versao": 1} if i < cenario["orientacoes_pub"] else None,
            "checkin_agendado": {"quando": agora} if i < cenario["orientacoes_pub"] else None,
            "historico": historico,
        }
    return fila, []


def _ler_chave_maritaca() -> str:
    chave = os.getenv("MARITACA_API_KEY", "").strip()
    if chave:
        return chave
    env_local = ROOT / ".env"
    if env_local.exists():
        valores = dotenv_values(env_local)
        return str(valores.get("MARITACA_API_KEY") or "").strip()
    return ""


def avaliar_territorio(cenario: dict, *, provedor: str) -> dict:
    fila, registros = montar_fila_sintetica(cenario)
    agregados = dt.montar_agregados(cenario["ubs"], fila, registros)

    inicio = monotonic()
    erro_msg = None
    json_valido = False
    rascunho = None
    try:
        rascunho = dt.gerar_diagnostico_ia(agregados)
        bruto_checar = {
            "diagnostico_situacional": rascunho["diagnostico_situacional"],
            "destaques_chave": rascunho["destaques_chave"],
            "acoes_sugeridas": [
                {
                    "eixo": a["eixo"],
                    "titulo": a["titulo"],
                    "descricao": a["descricao"],
                    "indicador_origem": a["indicador_origem"],
                    "evidencia_indicador": a["evidencia_indicador"],
                    "publico_alvo": a["publico_alvo"],
                }
                for a in rascunho["acoes_sugeridas"]
            ],
            "limitacoes": rascunho["limitacoes"],
        }
        json_valido = _respeita_esquema(bruto_checar, dt.ESQUEMA)
    except LLMIndisponivel as erro:
        erro_msg = str(erro)
    tempo_s = round(monotonic() - inicio, 2)

    if rascunho is None:
        return {
            "id": cenario["id"],
            "ubs": cenario["ubs"],
            "perfil": cenario["perfil"],
            "json_valido": False,
            "erro": erro_msg,
            "numeros_inventados": None,
            "lista_numeros_inventados": [],
            "acoes_total": 0,
            "acoes_sem_ancora": None,
            "cobertura_eixos": 0,
            "eixos_faltantes": list(dt.EIXOS),
            "termos_proibidos": None,
            "lista_termos_proibidos": [],
            "bloqueado": True,
            "tempo_s": tempo_s,
            "rascunho": None,
        }

    ver = rascunho["verificacao"]
    return {
        "id": cenario["id"],
        "ubs": cenario["ubs"],
        "perfil": cenario["perfil"],
        "json_valido": json_valido,
        "erro": None,
        "numeros_inventados": len(ver["numeros_inventados"]),
        "lista_numeros_inventados": ver["numeros_inventados"],
        "acoes_total": len(rascunho["acoes_sugeridas"]),
        "acoes_sem_ancora": len(ver["acoes_sem_ancora"]),
        "cobertura_eixos": ver["eixos_cobertos"],
        "eixos_faltantes": ver["eixos_faltantes"],
        "termos_proibidos": len(ver["termos_proibidos"]),
        "lista_termos_proibidos": ver["termos_proibidos"],
        "bloqueado": ver["bloqueado"],
        "motivos_bloqueio": ver["motivos_bloqueio"],
        "tempo_s": tempo_s,
        "rascunho": rascunho,
    }


def rodar_avaliacao(
    *,
    provedor: str = "mock",
    modelo: str | None = None,
    teto_reais: Decimal = TETO_MAXIMO_REAIS,
    num_ctx: int = 16384,
    sem_pensamento: bool = True,
    intervalo_s: float = 1.5,
) -> dict:
    if teto_reais <= 0 or teto_reais > TETO_MAXIMO_REAIS:
        raise ValueError(f"O teto deve estar entre R$ 0,01 e R$ {TETO_MAXIMO_REAIS}.")

    ambiente = {
        "PYTHON_DOTENV_DISABLED": "1",
        "LLM_PROVIDER": provedor,
        "LLM_RECORD": "0",
        "ACOLHE_USO_IA": "0",
        "ACOLHE_TETO_IA_MES": "",
    }
    uso_maritaca: UsoMaritaca | None = None
    modelo_efetivo = modelo or "mock"

    if provedor == "maritaca":
        chave = _ler_chave_maritaca()
        if not chave:
            raise RuntimeError("MARITACA_API_KEY ausente no ambiente e em base/.env.")
        modelo_efetivo = modelo or MARITACA_MODELO_PADRAO
        ambiente.update(
            MARITACA_API_KEY=chave,
            MARITACA_MODEL=modelo_efetivo,
            MARITACA_BASE_URL=os.getenv("MARITACA_BASE_URL") or MARITACA_URL_PADRAO,
        )
        uso_maritaca = UsoMaritaca(httpx.post, Decimal(0), intervalo_s, limite=teto_reais)
    elif provedor == "ollama":
        modelo_efetivo = modelo or "medgemma2:e4b-q4_K_M"
        ambiente.update(
            LLM_MODEL=modelo_efetivo,
            OLLAMA_URL=os.getenv("OLLAMA_URL") or "http://127.0.0.1:11434",
            OLLAMA_NUM_CTX=str(num_ctx),
            OLLAMA_THINK="0" if sem_pensamento else "1",
        )

    resultados: list[dict] = []
    interrupcao = None
    with patch.dict(os.environ, ambiente, clear=False):
        patch_http = patch.object(httpx, "post", uso_maritaca.post) if uso_maritaca else None
        if patch_http:
            patch_http.start()
        try:
            for cenario in CENARIOS_SINTETICOS:
                resultados.append(avaliar_territorio(cenario, provedor=provedor))
        except MedicaoInterrompida as erro:
            interrupcao = str(erro)
        finally:
            if patch_http:
                patch_http.stop()

    validos = [r for r in resultados if r["json_valido"]]
    tempos = [r["tempo_s"] for r in resultados]
    custo_reais = uso_maritaca.resumo()["custo_estimado_reais"] if uso_maritaca else "0.00"
    resumo = {
        "provedor": provedor,
        "modelo": modelo_efetivo,
        "num_ctx": num_ctx if provedor == "ollama" else None,
        "sem_pensamento": sem_pensamento if provedor == "ollama" else None,
        "territorios_total": len(CENARIOS_SINTETICOS),
        "territorios_avaliados": len(resultados),
        "json_valido": f"{len(validos)}/{len(CENARIOS_SINTETICOS)}",
        "json_valido_n": len(validos),
        "numeros_inventados_total": sum(r["numeros_inventados"] or 0 for r in validos),
        "acoes_sem_ancora_total": sum(r["acoes_sem_ancora"] or 0 for r in validos),
        "termos_proibidos_total": sum(r["termos_proibidos"] or 0 for r in validos),
        "cobertura_eixos_media": round(sum(r["cobertura_eixos"] for r in validos) / len(validos), 2) if validos else 0.0,
        "cobertura_4_eixos_n": sum(1 for r in validos if r["cobertura_eixos"] == 4),
        "aprovaveis_sem_bloqueio": sum(1 for r in validos if not r["bloqueado"]),
        "tempo_mediana_s": round(median(tempos), 2) if tempos else None,
        "tempo_total_s": round(sum(tempos), 2),
        "custo_reais": custo_reais,
        "interrupcao": interrupcao,
    }
    return {
        "gerado_em": datetime.now(timezone.utc).isoformat(),
        "prompt_sha256": hashlib.sha256(dt.SISTEMA.encode("utf-8")).hexdigest(),
        "resumo": resumo,
        "uso": uso_maritaca.resumo() if uso_maritaca else {"custo_estimado_reais": "0.00"},
        "territorios": resultados,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Avalia modelos no diagnóstico situacional em 3 territórios sintéticos.")
    parser.add_argument("--provedor", choices=["mock", "maritaca", "ollama"], default="mock")
    parser.add_argument("--modelo", default=None, help="Nome do modelo (padrão: S5-br-sp ou medgemma2:e4b-q4_K_M).")
    parser.add_argument("--teto", default="5.00", help="Teto de gasto em R$ para Maritaca (máx. 5.00).")
    parser.add_argument("--num-ctx", type=int, default=16384, help="Contexto do Ollama (padrão: 16384).")
    parser.add_argument("--pensamento", action="store_true", help="Ativa modo de pensamento no Ollama (padrão: desligado).")
    parser.add_argument("--sem-pensamento", action="store_true", help="Desliga modo de pensamento no Ollama (padrão).")
    parser.add_argument("--saida", type=Path, default=None, help="Opcional: grava resultado completo em JSON.")
    args = parser.parse_args(argv)

    try:
        teto = Decimal(args.teto)
    except InvalidOperation:
        parser.error("Informe um valor numérico válido para --teto.")

    sem_pensamento = not args.pensamento
    try:
        relatorio = rodar_avaliacao(
            provedor=args.provedor,
            modelo=args.modelo,
            teto_reais=teto,
            num_ctx=args.num_ctx,
            sem_pensamento=sem_pensamento,
        )
    except (ValueError, RuntimeError) as erro:
        parser.error(str(erro))

    if args.saida is not None:
        args.saida.parent.mkdir(parents=True, exist_ok=True)
        args.saida.write_text(json.dumps(relatorio, ensure_ascii=False, indent=2), encoding="utf-8")

    print(json.dumps({"resumo": relatorio["resumo"], "uso": relatorio["uso"]}, ensure_ascii=False, indent=2))
    res = relatorio["resumo"]
    ok = (
        res["json_valido_n"] == res["territorios_total"]
        and res["numeros_inventados_total"] == 0
        and res["acoes_sem_ancora_total"] == 0
        and res["cobertura_4_eixos_n"] == res["territorios_total"]
        and res["interrupcao"] is None
    )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
