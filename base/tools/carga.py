"""Mede submissões de acolhimento e leituras de fila em uma API local isolada."""
from __future__ import annotations

import argparse
import asyncio
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime
import json
from math import ceil
import os
from pathlib import Path
import socket
import sys
from tempfile import gettempdir
from threading import Thread
from time import perf_counter, sleep
from uuid import uuid4

import httpx
import uvicorn


BASE = Path(__file__).resolve().parents[1]
ENDERECO = "127.0.0.1"
PORTA = 8800
PIN_DE_TESTE = "2026"


@dataclass
class Medidas:
    latencias_ms: list[float] = field(default_factory=list)
    erros: Counter = field(default_factory=Counter)

    async def requisitar(self, cliente, metodo, rota, validar, **kwargs):
        inicio = perf_counter()
        try:
            resposta = await cliente.request(metodo, rota, **kwargs)
            resposta.raise_for_status()
            resultado = validar(resposta.json())
        except httpx.HTTPStatusError as erro:
            self.erros[f"HTTP {erro.response.status_code}"] += 1
        except httpx.RequestError as erro:
            self.erros[type(erro).__name__] += 1
        except (KeyError, TypeError, ValueError):
            self.erros["resposta inválida"] += 1
        else:
            self.latencias_ms.append((perf_counter() - inicio) * 1000)
            return resultado

    def resumo(self):
        amostra = sorted(self.latencias_ms)
        return {
            "sucessos": len(amostra),
            "erros": dict(self.erros),
            "p50_ms": round(amostra[ceil(len(amostra) * 0.50) - 1], 2) if amostra else None,
            "p95_ms": round(amostra[ceil(len(amostra) * 0.95) - 1], 2) if amostra else None,
        }


def entrada_sintetica(numero, perguntas):
    return {
        "consentimento": True,
        "alarmes": {pergunta["id"]: "nao" for pergunta in perguntas},
        "pa_referida": "130x80",
        "dias_desde_presencial": 60,
        "relato": "Quero conversar com a equipe sobre a renovação da receita.",
        "chave_idempotencia": uuid4().hex + uuid4().hex,
        "identificacao": {
            "nome": f"Pessoa Sintética {numero}",
            "nascimento": "1962-03-12",
            "sexo": "nao_informado",
            "email": f"pessoa{numero}@example.invalid",
            "canal": "email",
        },
    }


def id_acolhimento(resposta):
    if resposta["erro_ia"] or not resposta["token_paciente"] or not resposta["id"]:
        raise ValueError("Acolhimento incompleto")
    return resposta["id"]


def ids_fila(resposta):
    if not isinstance(resposta, list):
        raise ValueError("Fila inválida")
    return [item["id"] for item in resposta]


async def medir(total, concorrencia):
    entradas, fila = Medidas(), Medidas()
    terminou = asyncio.Event()
    limite = asyncio.Semaphore(concorrencia)

    async with httpx.AsyncClient(base_url=f"http://{ENDERECO}:{PORTA}", timeout=10, trust_env=False) as cliente:
        sessao = (await cliente.post("/api/login", json={"perfil": "enfermeiro", "pin": PIN_DE_TESTE}))
        equipe = {"Authorization": f"Bearer {sessao.raise_for_status().json()['token']}"}
        formulario = (await cliente.get("/api/acolhe/perguntas")).raise_for_status().json()
        casos = [entrada_sintetica(n, formulario["perguntas"]) for n in range(1, total + 1)]

        async def acolher(caso):
            async with limite:
                return await entradas.requisitar(cliente, "POST", "/api/acolhe/entrada", id_acolhimento, json=caso)

        async def ler_fila():
            while not terminou.is_set():
                await fila.requisitar(cliente, "GET", "/api/acolhe/fila", ids_fila, headers=equipe)

        inicio = perf_counter()
        leitura = asyncio.create_task(ler_fila())
        try:
            criados = await asyncio.gather(*(acolher(caso) for caso in casos))
            duracao = perf_counter() - inicio
        finally:
            terminou.set()
            await leitura

        # A conferência final fica fora das medidas de latência e vazão.
        final = (await cliente.get("/api/acolhe/fila", headers=equipe)).raise_for_status()
        esperados = [caso for caso in criados if caso is not None]
        fila_conferida = sorted(ids_fila(final.json())) == sorted(esperados) and len(set(esperados)) == len(esperados)

    return {
        "quando": datetime.now().astimezone().isoformat(timespec="seconds"),
        "acolhimentos": total,
        "envios_simultaneos": concorrencia,
        "duracao_s": round(duracao, 3),
        "acolhimentos_por_minuto": round(len(esperados) * 60 / duracao, 1),
        "entrada": entradas.resumo(),
        "fila": fila.resumo(),
        "fila_final_conferida": fila_conferida,
    }


def executar(total, concorrencia):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        if sys.platform == "win32":
            listener.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        else:
            listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        listener.bind((ENDERECO, PORTA))
        listener.listen()
        pasta = Path(gettempdir()) / f"acolhe-carga-{uuid4().hex}"
        pasta.mkdir()
        banco, auditoria = pasta / "carga.db", pasta / "audit.jsonl"
        try:
            os.environ.update(
                PYTHON_DOTENV_DISABLED="1", ACOLHE_LINHA="has", ACOLHE_DB=str(banco),
                ACOLHE_AUDIT=str(auditoria), ACOLHE_DEMO_PIN=PIN_DE_TESTE, LLM_PROVIDER="mock",
                LLM_RECORD="0", PII_NER_URL="", PII_EXIGIR_NER="0", ACOLHE_LEMBRETES_AUTO="0",
            )
            sys.path.insert(0, str(BASE))
            from app.main import app

            servidor = uvicorn.Server(uvicorn.Config(app, log_level="error", access_log=False))
            thread = Thread(target=servidor.run, kwargs={"sockets": [listener]})
            thread.start()
            try:
                prazo = perf_counter() + 15
                while not servidor.started:
                    if not thread.is_alive() or perf_counter() >= prazo:
                        raise RuntimeError("O servidor de teste não iniciou.")
                    sleep(0.025)
                return asyncio.run(medir(total, concorrencia))
            finally:
                servidor.should_exit = True
                thread.join()
        finally:
            for arquivo in (banco, auditoria, pasta / "carga.db-journal"):
                arquivo.unlink(missing_ok=True)
            pasta.rmdir()


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--acolhimentos", type=int, default=50, help="Total por rodada, de 1 a 60 (cota por IP).")
    cli.add_argument("--concorrencia", type=int, default=8, help="Número máximo de POSTs simultâneos.")
    args = cli.parse_args()
    if not 1 <= args.concorrencia <= args.acolhimentos <= 60:
        cli.error("Use 1 <= concorrência <= acolhimentos <= 60.")
    try:
        resultado = executar(args.acolhimentos, args.concorrencia)
    except (OSError, RuntimeError, httpx.HTTPError) as erro:
        cli.exit(1, f"Ensaio interrompido ({type(erro).__name__}). Confira se a porta {PORTA} está livre.\n")
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
    return int(
        bool(resultado["entrada"]["erros"] or resultado["fila"]["erros"])
        or not resultado["fila"]["sucessos"]
        or not resultado["fila_final_conferida"]
    )


if __name__ == "__main__":
    sys.exit(main())
