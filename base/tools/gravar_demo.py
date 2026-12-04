"""Grava as respostas do LLM para os casos SINTÉTICOS da demo em data/demo_cache/ (versionado no Git).

Assim o modo replay (rodar_demo.ps1 -Replay) funciona em qualquer clone, sem chave e sem internet.
Grava duas variantes de cada caso: com o NER de dados pessoais ligado e só com regex, porque o texto mascarado
(e portanto a chave do cache) muda conforme o NER está no ar.

Uso (dentro de base/, com GEMINI_API_KEY no .env; para a variante com NER, suba antes ml/ner_pii/servico.py):
  .venv/Scripts/python tools/gravar_demo.py

Só grava os casos fixos abaixo (os mesmos de web/acolhe/app.js e demo_teleconsulta.json). Nunca use com dados reais.
"""
from __future__ import annotations

import json
import os
import sys
import urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))

from dotenv import load_dotenv  # noqa: E402

from fastapi.testclient import TestClient  # noqa: E402

from app import audit, llm, main  # noqa: E402

# Mesmos casos do botão "Carregar demo" (web/acolhe/app.js). O teste test_demo_replay confere que não divergem.
CASOS = [
    {"quem_preenche": "acs", "relato": "Tenho 67 anos. O remédio da pressão acabou faz 4 dias, não consegui voltar no posto.",
     "dias_desde_presencial": None, "alarmes": "nao"},
    {"quem_preenche": "familiar", "relato": "Meu pai José tem 62 anos, acordou meio estranho da cabeça, acho que a pressão subiu, ele pode dobrar o comprimido?",
     "alarmes": "nao_sei"},
    {"quem_preenche": "paciente", "relato": "Tenho 70 anos. Aperto no peito desde cedo, suando frio, não tenho falta de ar.",
     "alarmes": {"dor_peito": "sim"}},
    {"quem_preenche": "paciente", "relato": "Tenho 58 anos. Estou bem, a pressão está controlada, medi ontem no posto e deu 130 por 80. Preciso renovar a receita da losartana.",
     "alarmes": "nao", "pa_referida": "130x80", "dias_desde_presencial": 60},  # elegível: mostra a sala de vídeo
]
TELE = json.loads((BASE / "web/acolhe/demo_teleconsulta.json").read_text(encoding="utf-8"))["segmentos"]


def corpo(caso: dict, alarmes_ids: list[str]) -> dict:
    a = caso["alarmes"]
    alarmes = {k: "nao" for k in alarmes_ids} | (a if isinstance(a, dict) else {k: a for k in alarmes_ids})
    return {"consentimento": True, "quem_preenche": caso["quem_preenche"], "relato": caso["relato"], "alarmes": alarmes,
            "pa_referida": caso.get("pa_referida"), "dias_desde_presencial": caso.get("dias_desde_presencial")}


def ner_no_ar(NER_URL: str) -> bool:
    try:
        req = urllib.request.Request(NER_URL, data=b'{"texto": "teste"}', headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=5)
        return True
    except Exception:
        return False


def main_() -> None:
    load_dotenv(BASE / ".env")
    os.environ.update(LLM_RECORD="1", LLM_RECORD_ORIENTACOES="1")
    os.environ.setdefault("LLM_PROVIDER", "gemini")
    NER_URL = os.environ.get("PII_NER_URL") or "http://127.0.0.1:8766"
    llm.CACHE = llm.DEMO_CACHE  # grava direto na pasta versionada
    llm.DEMO_CACHE.mkdir(parents=True, exist_ok=True)
    gravadas: set[str] = set()
    put = llm._cache_put
    llm._cache_put = lambda k, d: (gravadas.add(f"{k}.json"), put(k, d))
    audit.registrar = lambda *a, **k: {"hash": "0" * 16}  # não suja a auditoria local
    cli = TestClient(main.app)
    tok = cli.post("/api/login", json={"perfil": "medico", "pin": main.sessao._pin()}).json()["token"]
    cli.headers.update({"Authorization": f"Bearer {tok}"})
    alarmes_ids = list(main._regras_has()["alarmes"])

    variantes = [("só regex", "")] + ([("com NER", NER_URL)] if ner_no_ar(NER_URL) else [])
    if len(variantes) == 1:
        print(f"AVISO: NER fora do ar em {NER_URL}; gravando só a variante sem NER.")
    for nome, url in variantes:
        os.environ["PII_NER_URL"] = url
        ids = []
        for c in CASOS:
            r = cli.post("/api/acolhe/entrada", json=corpo(c, alarmes_ids)).json()
            if r.get("erro_ia"):
                raise SystemExit(f"[{nome}] falha da IA ao gravar: {r['erro_ia']}")
            ids.append(r["id"]); print(f"[{nome}] acolhimento ok: {r['prioridade']} · {c['relato'][:40]}…")
        t = cli.post(f"/api/acolhe/{ids[0]}/orientacoes", json={"participantes_concordam": True, "segmentos": TELE, "medico": "medico-demo"})
        if t.status_code != 200:
            raise SystemExit(f"[{nome}] falha ao gravar orientações: {t.status_code} {t.text[:200]}")
        print(f"[{nome}] orientações ok: {len(t.json()['itens'])} itens, {len(t.json()['pendencias'])} pendências")

    velhas = [f for f in llm.DEMO_CACHE.glob("*.json") if f.name not in gravadas]
    for f in velhas:
        f.unlink()
    print(f"{len(gravadas)} respostas em data/demo_cache/ ({len(velhas)} antigas removidas). Variantes: {[v[0] for v in variantes]}")


if __name__ == "__main__":
    main_()
