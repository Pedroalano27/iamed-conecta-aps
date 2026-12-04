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
    esperados = [
        ("no_dia", "presencial_ubs", False, False),    # Lúcia
        ("prioritario", "presencial_ubs", False, False),  # José no replay sem NER
        ("imediato", "samu_upa", True, False),       # Maria
        ("programado", "agendamento", False, True),  # Antônio
    ]
    out = []
    for entrada, esperado in zip(CASOS, esperados, strict=True):
        resposta = replay_limpo.post("/api/acolhe/entrada", json=corpo(entrada, ids))
        assert resposta.status_code == 200
        r = resposta.json()
        caso = replay_limpo.get(f"/api/acolhe/{r['id']}").json()
        assert not r["erro_ia"] and not caso["erro_ia"]
        assert caso["extracao"]["origem_llm"] == "replay"
        assert (r["prioridade"], r["local"], r["ligar_192"], caso["decisao"]["elegivel_teleconsulta"]) == esperado
        out.append(r)

    assert replay_limpo.post(f"/api/acolhe/{out[2]['id']}/sala").status_code == 409
    assert replay_limpo.post(f"/api/acolhe/{out[3]['id']}/sala").status_code == 200
    t = replay_limpo.post(f"/api/acolhe/{out[0]['id']}/orientacoes",
                          json={"participantes_concordam": True, "segmentos": TELE, "medico": "medico-demo"})
    assert t.status_code == 200 and t.json()["origem_llm"] == "replay"


def test_casos_do_script_sao_os_mesmos_do_botao_carregar_demo():
    js = (ROOT / "web/acolhe/app.js").read_text(encoding="utf-8")
    relatos_js = set(re.findall(r'relato: "([^"]+)"', js[js.index("const samples"):js.index("const samples") + 2000]))
    assert relatos_js == {c["relato"] for c in CASOS}
