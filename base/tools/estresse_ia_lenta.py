"""Pacientes simultâneos com IA lenta: mede se a espera pela IA atrasa fila, painel e /api/saude.

Réplica local da VM: 1 worker uvicorn, NER real com falha fechada (precisa do serviço em 127.0.0.1:8766)
e a Maritaca trocada por uma função que dorme <atraso> segundos e devolve JSON no formato pedido.
As cotas por IP ficam altas para simular pessoas em redes diferentes. Banco temporário, PIN só local.

Uso: python tools/estresse_ia_lenta.py . 8851 5 60   (pasta base, porta, atraso da IA em s, pacientes)
"""
import asyncio, os, socket, sys, time, statistics, tempfile, uuid
from pathlib import Path
from threading import Thread

BASE = Path(sys.argv[1]).resolve(); PORTA = int(sys.argv[2]); ATRASO = float(sys.argv[3]); N = int(sys.argv[4])
pasta = Path(tempfile.mkdtemp(prefix="acolhe-estresse-"))
os.environ.update(PYTHON_DOTENV_DISABLED="1", ACOLHE_LINHA="has", ACOLHE_DB=str(pasta / "e.db"),
                  ACOLHE_AUDIT=str(pasta / "a.jsonl"), ACOLHE_DEMO_PIN="2026", LLM_PROVIDER="maritaca",
                  MARITACA_API_KEY="ficticia", LLM_RECORD="0", PII_NER_URL="http://127.0.0.1:8766/entidades",
                  PII_EXIGIR_NER="1", ACOLHE_LEMBRETES_AUTO="0", ACOLHE_USO_IA="0")
sys.path.insert(0, str(BASE))
import httpx, uvicorn
from app import main, llm, entrada_publica
from app.sessao import UBS_PADRAO

def instancia(esq):
    t = esq.get("type")
    if "enum" in esq: return esq["enum"][0]
    if t == "object" or "properties" in esq:
        return {k: instancia(v) for k, v in esq.get("properties", {}).items()}
    if t == "array": return [instancia(esq.get("items", {}))] * max(1, esq.get("minItems", 0))
    if t in ("number", "integer"): return esq.get("minimum", 0)
    if t == "boolean": return False
    return "Resposta sintética de teste."

CHAMADAS_IA = []
def ia_lenta(system, user, schema):
    CHAMADAS_IA.append(1); time.sleep(ATRASO); return instancia(schema)
llm.PROVEDORES["maritaca"] = ia_lenta
entrada_publica._COTA_ENTRADA._limite = entrada_publica._COTA_CONVERSA._limite = 10**6

srv = uvicorn.Server(uvicorn.Config(main.app, host="127.0.0.1", port=PORTA, log_level="error", access_log=False))
Thread(target=srv.run, daemon=True).start()
while not srv.started: time.sleep(0.05)

def pct(v, p): return round(sorted(v)[min(len(v) - 1, int(len(v) * p))], 0) if v else None

async def main_async():
    lat = {"saude": [], "fila": [], "painel": [], "conversa": [], "entrada": []}; erros = {}
    async with httpx.AsyncClient(base_url=f"http://127.0.0.1:{PORTA}", timeout=120) as c:
        perguntas = (await c.get("/api/acolhe/perguntas")).json()["perguntas"]
        alarmes = {p["id"]: "nao" for p in perguntas}
        equipe = []
        for i in range(3):
            r = await c.post("/api/login", json={"perfil": "enfermeiro", "pin": "2026", "ubs": UBS_PADRAO})
            equipe.append({"Authorization": "Bearer " + r.json()["token"]})
        fim = time.perf_counter() + 1e9

        async def medir(nome, coro):
            t = time.perf_counter()
            try:
                r = await coro
                if r.status_code >= 400: erros[f"{nome} {r.status_code}"] = erros.get(f"{nome} {r.status_code}", 0) + 1; return None
                lat[nome].append((time.perf_counter() - t) * 1000); return r
            except Exception as e:
                erros[f"{nome} {type(e).__name__}"] = erros.get(f"{nome} {type(e).__name__}", 0) + 1

        async def paciente(i):
            hist = [{"papel": "pessoa", "texto": f"Oi, minha pressão anda 150 por 95 e quero renovar a receita da losartana. ({i})"}]
            for _ in range(2):
                r = await medir("conversa", c.post("/api/conversa/acolhimento", json={"consentimento": True, "alarmes": alarmes, "historico": hist}))
                if r is None: break
                hist += [{"papel": "assistente", "texto": "Entendi. Mais alguma coisa?"}, {"papel": "pessoa", "texto": "Só isso, obrigado."}]
            await medir("entrada", c.post("/api/acolhe/entrada", json={
                "consentimento": True, "alarmes": alarmes, "pa_referida": "150x95", "dias_desde_presencial": 60,
                "relato": "Pressão 150 por 95, quero renovar a receita.", "chave_idempotencia": uuid.uuid4().hex * 2, "ubs": UBS_PADRAO,
                "identificacao": {"nome": f"Pessoa Sintética {i}", "nascimento": "1962-03-12", "sexo": "nao_informado",
                                  "email": f"p{i}@example.invalid", "canal": "email"}}))

        parar = asyncio.Event()
        async def equipe_lendo(cookies):
            while not parar.is_set():
                await medir("fila", c.get("/api/acolhe/fila", headers=cookies))
                await medir("painel", c.get("/api/painel", headers=cookies))
                await asyncio.sleep(0.5)
        async def saude():
            while not parar.is_set():
                await medir("saude", c.get("/api/saude")); await asyncio.sleep(0.5)

        leitores = [asyncio.create_task(equipe_lendo(k)) for k in equipe] + [asyncio.create_task(saude())]
        t0 = time.perf_counter()
        await asyncio.gather(*(paciente(i) for i in range(N)))
        dur = time.perf_counter() - t0
        await asyncio.sleep(ATRASO + 2); parar.set(); await asyncio.gather(*leitores)
    print(f"pacientes={N} atraso_ia={ATRASO}s duração={dur:.1f}s chamadas_ia={len(CHAMADAS_IA)}")
    for k, v in lat.items():
        print(f"  {k:9s} n={len(v):4d} p50={pct(v,.5)} p95={pct(v,.95)} max={round(max(v)) if v else None} ms")
    print("  erros:", erros or "nenhum")

asyncio.run(main_async()); srv.should_exit = True
