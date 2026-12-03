"""A demo em replay funciona num clone limpo: sem chave, sem internet, sem cache local e sem NER."""
import re

import pytest
from fastapi.testclient import TestClient

from app import llm, main
from app.config import ROOT
from tools.gravar_demo import CASOS, TELE, corpo


@pytest.fixture
def replay_limpo(monkeypatch, tmp_path):
    monkeypatch.setenv("LLM_PROVIDER", "replay")
    monkeypatch.setenv("PII_NER_URL", "")
    monkeypatch.setattr(llm, "CACHE", tmp_path)  # cache local vazio: só o versionado
    monkeypatch.setattr(main.audit, "registrar", lambda *a, **k: {"hash": "0" * 16})
    main.FILA.clear()
    c = TestClient(main.app)
    tok = c.post("/api/login", json={"perfil": "medico", "pin": main.sessao._pin()}).json()["token"]
    c.headers.update({"Authorization": f"Bearer {tok}"})
    return c


def test_casos_da_demo_e_teleconsulta_rodam_em_replay(replay_limpo):
    ids = list(main._regras_has()["alarmes"])
    out = []
    for c in CASOS:
        r = replay_limpo.post("/api/acolhe/entrada", json=corpo(c, ids)).json()
        assert not r["erro_ia"], r["erro_ia"]
        out.append(r)
    assert out[2]["ligar_192"]
    t = replay_limpo.post(f"/api/acolhe/{out[0]['id']}/orientacoes",
                          json={"participantes_concordam": True, "segmentos": TELE, "medico": "medico-demo"})
    assert t.status_code == 200 and t.json()["origem_llm"] == "replay"


def test_casos_do_script_sao_os_mesmos_do_botao_carregar_demo():
    js = (ROOT / "web/acolhe/app.js").read_text(encoding="utf-8")
    relatos_js = set(re.findall(r'relato: "([^"]+)"', js[js.index("const samples"):js.index("const samples") + 2000]))
    assert relatos_js == {c["relato"] for c in CASOS}
