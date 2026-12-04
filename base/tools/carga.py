"""Mede acolhimentos ou leituras de fila e painel em uma API local isolada."""
from __future__ import annotations

import argparse
import asyncio
from collections import Counter
from contextlib import ExitStack, contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field
from datetime import datetime
from functools import wraps
import json
from math import ceil
import os
from pathlib import Path
import socket
import sys
from tempfile import gettempdir
from threading import Thread
from time import perf_counter, sleep
from unittest.mock import patch
from uuid import uuid4

import httpx
import uvicorn


BASE = Path(__file__).resolve().parents[1]
ENDERECO = "127.0.0.1"
PORTA = 8800
PIN_DE_TESTE = "2026"
CABECALHO_MEDICAO = b"x-acolhe-medir-painel"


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


@contextmanager
def medir_etapas_painel(modulo):
    """Cronometra funções reais apenas nas requisições marcadas pelo ensaio local."""
    etapas = {
        "verificacao_checkins": (modulo, "_verificar_silencio"),
        "copia_casos": (modulo, "_copiar_fila"),
        "leitura_auditoria": (modulo.audit, "ler_cadeia"),
        "filtro_auditoria": (modulo, "_registros_da_ubs"),
        "verificacao_auditoria": (modulo.audit, "verificar_integridade"),
    }
    medidas = {nome: Medidas() for nome in (*etapas, "total_servidor")}
    tempos = ContextVar("tempos_painel", default=None)

    def cronometrar(funcao, nome):
        @wraps(funcao)
        def chamada(*args, **kwargs):
            amostra = tempos.get()
            if amostra is None:
                return funcao(*args, **kwargs)
            inicio = perf_counter()
            resultado = funcao(*args, **kwargs)
            amostra[nome] = (perf_counter() - inicio) * 1000
            return resultado

        return chamada

    async def aplicacao(scope, receive, send):
        if (scope["type"] != "http" or scope["path"] != "/api/painel"
                or (CABECALHO_MEDICAO, b"1") not in scope["headers"]):
            return await modulo.app(scope, receive, send)
        amostra = {}
        token = tempos.set(amostra)
        inicio = perf_counter()
        try:
            await modulo.app(scope, receive, send)
        finally:
            tempos.reset(token)
        if amostra.keys() == etapas.keys():
            amostra["total_servidor"] = (perf_counter() - inicio) * 1000
            for nome, duracao in amostra.items():
                medidas[nome].latencias_ms.append(duracao)

    with ExitStack() as pilha:
        for nome, (objeto, atributo) in etapas.items():
            pilha.enter_context(patch.object(objeto, atributo, cronometrar(getattr(objeto, atributo), nome)))
        yield aplicacao, medidas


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


def validar_painel(resposta, minimo, maximo):
    total = resposta["acesso"]["acolhimentos"]
    if type(total) is not int or not minimo <= total <= maximo or resposta["seguranca"]["auditoria_integra"] is not True:
        raise ValueError("Contagem do painel ou integridade da auditoria inválida")
    return total


async def sessao_equipe(cliente, ubs):
    sessao = await cliente.post("/api/login", json={"perfil": "enfermeiro", "pin": PIN_DE_TESTE, "ubs": ubs})
    return {"Authorization": f"Bearer {sessao.raise_for_status().json()['token']}"}


async def medir_consultas(ids_esperados, repeticoes, ubs, outra_ubs=None, porta=PORTA):
    fila, painel = Medidas(), Medidas()

    def validar_fila(resposta):
        ids = ids_fila(resposta)
        if len(ids) != len(ids_esperados) or set(ids) != ids_esperados or any(item["ubs"] != ubs for item in resposta):
            raise ValueError("Fila não confere com a carga sintética")

    total = len(ids_esperados)
    params = {"ubs": outra_ubs} if outra_ubs else None
    async with httpx.AsyncClient(base_url=f"http://{ENDERECO}:{porta}", timeout=10, trust_env=False) as cliente:
        equipe = await sessao_equipe(cliente, ubs)
        for _ in range(repeticoes):
            await fila.requisitar(cliente, "GET", "/api/acolhe/fila", validar_fila, headers=equipe, params=params)
            await painel.requisitar(cliente, "GET", "/api/painel",
                                    lambda resposta: validar_painel(resposta, total, total), headers=equipe, params=params)

    return {
        "quando": datetime.now().astimezone().isoformat(timespec="seconds"),
        "casos_na_ubs": len(ids_esperados),
        "leituras_por_rota": repeticoes,
        "fila": fila.resumo(),
        "painel": painel.resumo(),
    }


async def medir_duas_ubs(centro, norte, ids_por_ubs, porta=PORTA):
    resultados = await asyncio.gather(
        medir_consultas(ids_por_ubs[centro], 30, centro, outra_ubs=norte, porta=porta),
        medir_consultas(ids_por_ubs[norte], 30, norte, outra_ubs=centro, porta=porta),
    )
    return dict(zip((centro, norte), resultados))


async def medir(total, concorrencia, unidades, ids_iniciais=None, etapas_painel=None, duracao_alvo=None, porta=PORTA):
    entradas = Medidas()
    filas = {ubs: Medidas() for ubs in unidades}
    paineis = {ubs: Medidas() for ubs in unidades} if ids_iniciais else {}
    base_por_ubs = ids_iniciais or {ubs: set() for ubs in unidades}
    ids_lidos = {ubs: set() for ubs in unidades}
    totais_painel = {ubs: len(ids) for ubs, ids in base_por_ubs.items()}
    terminou = asyncio.Event()
    limite = asyncio.Semaphore(concorrencia)

    def validar_fila(resposta, ubs):
        ids = ids_fila(resposta)
        unicos = set(ids)
        if len(unicos) != len(ids) or any(item["ubs"] != ubs for item in resposta) or not base_por_ubs[ubs] <= unicos:
            raise ValueError("Fila perdeu casos iniciais, contém duplicata ou caso de outra UBS")
        return unicos

    async with httpx.AsyncClient(base_url=f"http://{ENDERECO}:{porta}", timeout=10, trust_env=False) as cliente:
        equipes = {ubs: await sessao_equipe(cliente, ubs) for ubs in unidades}
        parametros = {ubs: {"ubs": outra} for ubs, outra in zip(unidades, reversed(unidades)) if ubs != outra}
        formulario = (await cliente.get("/api/acolhe/perguntas")).raise_for_status().json()
        perguntas = formulario["perguntas"]
        num_inicial = sum(map(len, base_por_ubs.values()))
        casos = [entrada_sintetica(num_inicial + n + 1, perguntas) | {"ubs": unidades[n % len(unidades)]}
                 for n in range(total)]
        previstos = Counter(caso["ubs"] for caso in casos)

        async def acolher(caso, numero):
            if duracao_alvo is not None:
                agendado = inicio + numero * duracao_alvo / total
                await asyncio.sleep(max(0, agendado - perf_counter()))
            async with limite:
                return await entradas.requisitar(cliente, "POST", "/api/acolhe/entrada", id_acolhimento, json=caso)

        async def ler_fila(ubs):
            while not terminou.is_set():
                ids = await filas[ubs].requisitar(
                    cliente, "GET", "/api/acolhe/fila", lambda resposta: validar_fila(resposta, ubs),
                    headers=equipes[ubs], params=parametros.get(ubs),
                )
                if ids is not None:
                    ids_lidos[ubs].update(ids)

        async def ler_painel(ubs):
            maximo = len(base_por_ubs[ubs]) + previstos[ubs]
            headers = equipes[ubs]
            if etapas_painel is not None:
                headers = {**headers, CABECALHO_MEDICAO.decode("ascii"): "1"}
            while not terminou.is_set():
                contagem = await paineis[ubs].requisitar(
                    cliente, "GET", "/api/painel",
                    lambda resposta: validar_painel(resposta, totais_painel[ubs], maximo),
                    headers=headers, params=parametros[ubs],
                )
                if contagem is not None:
                    totais_painel[ubs] = contagem

        inicio = perf_counter()
        leituras = [asyncio.create_task(ler_fila(ubs)) for ubs in unidades]
        leituras.extend(asyncio.create_task(ler_painel(ubs)) for ubs in paineis)
        try:
            criados = await asyncio.gather(*(acolher(caso, n) for n, caso in enumerate(casos)))
            if duracao_alvo is not None:
                await asyncio.sleep(max(0, inicio + duracao_alvo - perf_counter()))
            duracao = perf_counter() - inicio
        finally:
            terminou.set()
            await asyncio.gather(*leituras)

        # As sondas de cota e a conferência final ficam fora das medidas de latência e vazão.
        cotas = {}
        if duracao_alvo is None and len(unidades) == 2 and total == 60:
            for n, ubs in enumerate(unidades, start=total + 1):
                caso = entrada_sintetica(n, perguntas) | {"ubs": ubs}
                resposta = await cliente.post("/api/acolhe/entrada", json=caso)
                espera = resposta.headers.get("Retry-After", "")
                cotas[ubs] = {
                    "status": resposta.status_code,
                    "retry_after_s": int(espera) if espera.isascii() and espera.isdecimal() else None,
                }

        ids_por_ubs = {ubs: [] for ubs in unidades}
        for caso, id_criado in zip(casos, criados):
            if id_criado is not None:
                ids_por_ubs[caso["ubs"]].append(id_criado)
        por_ubs = {}
        for ubs, ids in ids_por_ubs.items():
            filtros = {"headers": equipes[ubs], "params": parametros.get(ubs)}
            final = await cliente.get("/api/acolhe/fila", **filtros)
            esperados = base_por_ubs[ubs] | set(ids)
            por_ubs[ubs] = {
                "acolhimentos_criados": len(ids),
                "fila": filas[ubs].resumo(),
                "fila_conferida": (len(esperados) == len(base_por_ubs[ubs]) + len(ids)
                                   and validar_fila(final.raise_for_status().json(), ubs) == esperados
                                   and ids_lidos[ubs] <= esperados),
            }
            if ubs in paineis:
                final = await cliente.get("/api/painel", **filtros)
                total_esperado = len(esperados)
                total_final = validar_painel(final.raise_for_status().json(), total_esperado, total_esperado)
                por_ubs[ubs].update(
                    casos_iniciais=len(base_por_ubs[ubs]), painel=paineis[ubs].resumo(),
                    maior_total_lido_em_concorrencia=totais_painel[ubs], total_painel_final_conferido=total_final,
                )

    resultado = {
        "quando": datetime.now().astimezone().isoformat(timespec="seconds"),
        "acolhimentos": total,
        "envios_simultaneos": concorrencia,
        "duracao_s": round(duracao, 3),
        "acolhimentos_por_minuto": round(len(entradas.latencias_ms) * 60 / duracao, 1),
        "entrada": entradas.resumo(),
        "fila_final_conferida": all(ubs["fila_conferida"] for ubs in por_ubs.values()),
    }
    if etapas_painel is not None:
        resultado["etapas_painel"] = {nome: medida.resumo() for nome, medida in etapas_painel.items()}
    if len(unidades) == 1:
        return {**resultado, "fila": filas[unidades[0]].resumo()}
    return {
        **resultado,
        "por_ubs": por_ubs,
        "sondas_cota": cotas,
    }


def executar(total, concorrencia, medir_fila_painel, medir_multi_ubs=False, entradas_multi_ubs=False,
             carga_mista=False, detalhar_painel=False, duracao_alvo=None, porta=PORTA):
    with ExitStack() as pilha, socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        if sys.platform == "win32":
            listener.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        else:
            listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        listener.bind((ENDERECO, porta))
        listener.listen()
        pasta = Path(gettempdir()) / f"acolhe-carga-{uuid4().hex}"
        pasta.mkdir()
        banco, auditoria = pasta / "carga.db", pasta / "audit.jsonl"
        try:
            os.environ.update(
                PYTHON_DOTENV_DISABLED="1", ACOLHE_LINHA="has", ACOLHE_DB=str(banco),
                ACOLHE_AUDIT=str(auditoria), ACOLHE_DEMO_PIN=PIN_DE_TESTE, LLM_PROVIDER="mock",
                LLM_RECORD="0", PII_NER_URL="", PII_EXIGIR_NER="0", ACOLHE_LEMBRETES_AUTO="0", ACOLHE_USO_IA="0",
            )
            sys.path.insert(0, str(BASE))
            from app import main as modulo_app
            from app.sessao import UBS_PADRAO, UNIDADES

            app, etapas_painel = modulo_app.app, None
            if detalhar_painel:
                app, etapas_painel = pilha.enter_context(medir_etapas_painel(modulo_app))
            servidor = uvicorn.Server(uvicorn.Config(app, log_level="error", access_log=False))
            thread = Thread(target=servidor.run, kwargs={"sockets": [listener]})
            thread.start()
            try:
                prazo = perf_counter() + 15
                while not servidor.started:
                    if not thread.is_alive() or perf_counter() >= prazo:
                        raise RuntimeError("O servidor de teste não iniciou.")
                    sleep(0.025)
                if medir_fila_painel or medir_multi_ubs or carga_mista:
                    from fastapi import BackgroundTasks
                    from app.main import Acolhimento, acolhe_entrada, acolhe_perguntas

                    # Popula o banco e a auditoria pelo fluxo da aplicação, fora da janela medida.
                    # A cota HTTP de entrada continua ativa para o ensaio de submissões.
                    perguntas = acolhe_perguntas()["perguntas"]
                    centro, norte = UNIDADES
                    ids_por_ubs: dict[str, set[str]] = {centro: set(), norte: set()}
                    for numero in range(1, 1001):
                        # Totais distintos detectam também uma troca de UBS no painel de contagens.
                        ubs = norte if (medir_multi_ubs or carga_mista) and numero % 5 in (0, 1) else centro
                        caso = Acolhimento(ubs=ubs, **entrada_sintetica(numero, perguntas))
                        ids_por_ubs[ubs].add(id_acolhimento(acolhe_entrada(caso, BackgroundTasks())))
                    if len(set.union(*ids_por_ubs.values())) != 1000:
                        raise RuntimeError("O banco de teste não recebeu 1.000 casos distintos.")
                    if carga_mista:
                        return asyncio.run(medir(total, concorrencia, UNIDADES, ids_iniciais=ids_por_ubs,
                                                 etapas_painel=etapas_painel, duracao_alvo=duracao_alvo, porta=porta))
                    if medir_multi_ubs:
                        return asyncio.run(medir_duas_ubs(centro, norte, ids_por_ubs, porta=porta))
                    return asyncio.run(medir_consultas(ids_por_ubs[centro], 30, centro, porta=porta))
                return asyncio.run(medir(total, concorrencia, UNIDADES if entradas_multi_ubs else (UBS_PADRAO,),
                                         porta=porta))
            finally:
                servidor.should_exit = True
                thread.join()
        finally:
            for arquivo in (banco, auditoria, pasta / "carga.db-journal"):
                arquivo.unlink(missing_ok=True)
            pasta.rmdir()


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--acolhimentos", type=int, default=50, help="Total por rodada. Sem duração, o limite é 60.")
    cli.add_argument("--concorrencia", type=int, default=8, help="Número máximo de POSTs simultâneos.")
    cli.add_argument("--porta", type=int, default=PORTA,
                     help=f"Porta local isolada para o servidor de teste (padrão: {PORTA}).")
    modos = cli.add_mutually_exclusive_group()
    modos.add_argument("--fila-painel", action="store_true",
                       help="Mede 30 leituras de cada rota com 1.000 casos sintéticos em uma UBS.")
    modos.add_argument("--multi-ubs", action="store_true",
                       help="Mede fila e painel simultaneamente em duas UBS, com 1.000 casos sintéticos ao todo.")
    modos.add_argument("--entradas-multi-ubs", action="store_true",
                       help="Alterna novos acolhimentos entre duas UBS e lê as duas filas. Com 60, verifica a cota comum.")
    modos.add_argument("--carga-mista", action="store_true",
                       help="Parte de 1.000 casos em duas UBS e mede novos acolhimentos, filas e painéis simultâneos.")
    cli.add_argument("--detalhar-painel", action="store_true",
                     help="Mede as etapas internas das leituras do painel em --carga-mista.")
    cli.add_argument("--duracao", type=int,
                     help="Duração em segundos em --carga-mista, com envios distribuídos ao longo da janela.")
    args = cli.parse_args()
    if not 1024 <= args.porta <= 65535:
        cli.error("Use 1024 <= porta <= 65535.")
    if args.detalhar_painel and not args.carga_mista:
        cli.error("--detalhar-painel exige --carga-mista.")
    if args.duracao is not None and (not args.carga_mista or args.duracao <= 0):
        cli.error("--duracao exige --carga-mista e um número positivo de segundos.")
    # Para mais de 60 envios, deixe margem abaixo da cota de 60/min do servidor.
    maximo = max(60, (args.duracao or 0) * 4 // 5)
    if not (args.fila_painel or args.multi_ubs) and not 1 <= args.concorrencia <= args.acolhimentos <= maximo:
        cli.error(f"Use 1 <= concorrência <= acolhimentos <= {maximo}.")
    if (args.entradas_multi_ubs or args.carga_mista) and args.concorrencia < 2:
        cli.error("O ensaio de entradas em duas UBS exige ao menos 2 envios simultâneos.")
    try:
        resultado = executar(args.acolhimentos, args.concorrencia, args.fila_painel, args.multi_ubs,
                             args.entradas_multi_ubs, carga_mista=args.carga_mista,
                             detalhar_painel=args.detalhar_painel, duracao_alvo=args.duracao, porta=args.porta)
    except (OSError, RuntimeError, ValueError, httpx.HTTPError) as erro:
        cli.exit(1, f"Ensaio interrompido ({type(erro).__name__}). Confira se a porta {args.porta} está livre.\n")
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
    if args.fila_painel or args.multi_ubs:
        consultas = resultado.values() if args.multi_ubs else (resultado,)
        return int(any(ubs[rota]["sucessos"] != ubs["leituras_por_rota"]
                       for ubs in consultas for rota in ("fila", "painel")))
    if args.carga_mista:
        leituras = [ubs[rota] for ubs in resultado["por_ubs"].values() for rota in ("fila", "painel")]
        if args.detalhar_painel:
            paineis_lidos = sum(ubs["painel"]["sucessos"] for ubs in resultado["por_ubs"].values())
            if any(etapa["sucessos"] != paineis_lidos for etapa in resultado["etapas_painel"].values()):
                return 1
    elif args.entradas_multi_ubs:
        leituras = [ubs["fila"] for ubs in resultado["por_ubs"].values()]
    else:
        leituras = [resultado["fila"]]
    sondas = resultado.get("sondas_cota", {}).values()
    return int(resultado["entrada"]["sucessos"] != args.acolhimentos or not resultado["fila_final_conferida"]
               or any(leitura["erros"] or not leitura["sucessos"] for leitura in leituras)
               or any(sonda["status"] != 429 or not 1 <= (sonda["retry_after_s"] or 0) <= 60 for sonda in sondas))


if __name__ == "__main__":
    sys.exit(main())
