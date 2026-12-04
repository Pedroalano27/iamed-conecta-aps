import io
from datetime import datetime
from urllib.error import HTTPError

import pytest
from fastapi.testclient import TestClient

from app import audit, main, saude, sessao
from app.llm import LLMIndisponivel

DETALHE = "/api/saude/detalhe"


@pytest.fixture
def api(monkeypatch, tmp_path):
    monkeypatch.setattr(audit, "LOG", tmp_path / "audit.jsonl")
    monkeypatch.setattr(saude, "_ultimo_erro_ia", None)
    monkeypatch.setattr(main, "FILA", {})
    monkeypatch.setattr(main, "EPISODIOS", {})
    monkeypatch.setattr(main.RASC, "db", {})
    monkeypatch.setattr(sessao, "SESSOES", {})
    monkeypatch.setenv("ACOLHE_DEMO_PIN", "2026")
    with TestClient(main.app) as client:
        yield client


def _equipe(api, perfil="enfermeiro"):
    login = api.post("/api/login", json={"perfil": perfil, "pin": "2026"})
    return {"Authorization": f"Bearer {login.json()['token']}"}


def test_saude_publica_simples_e_detalhe_so_equipe(api, monkeypatch):
    def nao_sondar(*_):
        pytest.fail("A requisição pública não pode acionar sondas.")

    monkeypatch.setattr(saude, "build_opener", nao_sondar)
    assert api.get("/api/saude").json() == {"ok": True}
    assert api.get(DETALHE).status_code == 401
    assert api.get(DETALHE, headers={"X-Episodio": "link-sintetico"}).status_code == 401


def test_saude_detecta_servicos_fora_e_auditoria_invalida(api, monkeypatch):
    headers = _equipe(api, "acs")
    monkeypatch.setenv("PII_NER_URL", "http://ner.test/entidades")
    monkeypatch.setenv("ASR_URL", "http://asr.test/")
    monkeypatch.setenv("ACOLHE_VERSAO", "teste-35")
    monkeypatch.setenv("LLM_PROVIDER", "maritaca")
    monkeypatch.setenv("MARITACA_MODEL", "modelo-de-teste")
    audit.LOG.write_text("linha inválida", encoding="utf-8")
    chamadas = []

    class ForaDoAr:
        def open(self, req, *, timeout):
            chamadas.append((req.full_url, req.get_method(), req.data, timeout))
            raise TimeoutError("erro interno sintético")

    monkeypatch.setattr(saude, "build_opener", lambda *_: ForaDoAr())
    resposta = api.get(DETALHE, headers=headers)
    assert resposta.status_code == 200
    dados = resposta.json()
    assert dados["banco"] == {"ok": True}
    assert dados["auditoria"] == {"integra": False}
    assert dados["ner"] == dados["asr"] == {"estado": "indisponivel"}
    assert dados["ia"] == {"provedor": "maritaca", "modelo": "modelo-de-teste", "ultimo_erro": None}
    assert dados["versao"] == "teste-35" and dados["uptime_segundos"] >= 0
    assert chamadas == [(f"http://{nome}.test/saude", "GET", None, 0.5) for nome in ("ner", "asr")]
    assert "erro interno sintético" not in resposta.text


def test_saude_servicos_disponiveis_com_ner_antigo(api, monkeypatch):
    headers = _equipe(api)
    monkeypatch.setenv("PII_NER_URL", "http://ner.test/local/entidades")
    monkeypatch.setenv("ASR_URL", "http://asr.test")
    respostas = {"http://ner.test/local/entidades": b'{"entidades": []}', "http://asr.test/saude": b'{"ok": true}'}

    class Disponivel:
        def open(self, req, *, timeout):
            if req.full_url == "http://ner.test/local/saude":
                raise HTTPError(req.full_url, 501, "GET indisponível nesta versão", {}, None)
            if req.full_url in respostas and "ner.test" in req.full_url:
                assert req.get_method() == "POST" and req.data == b'{"texto":""}'
            return io.BytesIO(respostas[req.full_url])

    monkeypatch.setattr(saude, "build_opener", lambda *_: Disponivel())
    dados = api.get(DETALHE, headers=headers).json()
    assert dados["auditoria"] == {"integra": True}
    assert dados["ner"] == dados["asr"] == {"estado": "ok"}


def test_saude_ultimo_erro_so_com_codigo_e_horario(api, monkeypatch):
    headers = _equipe(api, "medico")
    monkeypatch.setenv("ASR_URL", "")
    monkeypatch.delenv("ACOLHE_VERSAO", raising=False)
    texto = "Informação sintética que não pode aparecer no diagnóstico"

    def falhar(*_):
        raise LLMIndisponivel(texto)

    monkeypatch.setattr(main, "extrair", falhar)
    resp = api.post("/api/acolhe/entrada", json={"consentimento": True, "relato": "Relato fictício"})
    assert resp.status_code == 200 and resp.json()["erro_ia"]
    resposta = api.get(DETALHE, headers=headers)
    dados = resposta.json()
    assert texto not in resposta.text and resp.json()["id"] not in resposta.text
    assert dados["versao"] is None
    assert dados["asr"] == dados["ner"] == {"estado": "nao_configurado"}
    erro = dados["ia"]["ultimo_erro"]
    assert erro["codigo"] == "ia_indisponivel" and datetime.fromisoformat(erro["quando"]).utcoffset().total_seconds() == 0
    with main.Banco(":memory:") as banco, monkeypatch.context() as contexto:
        banco.con.execute("DROP TABLE registros")
        contexto.setattr(main, "_BANCO", banco)
        assert api.get(DETALHE, headers=headers).json()["banco"] == {"ok": False}
