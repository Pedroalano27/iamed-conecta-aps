"""Validação na fronteira das rotas públicas, com dados sintéticos."""
import pytest
from fastapi.testclient import TestClient

from app import main


ENTRADA = "/api/acolhe/entrada"
TURNO = "/api/conversa/acolhimento"
AJUDA = "/api/conversa/pergunta"
ROTAS = (ENTRADA, TURNO, AJUDA)
HEADERS_JSON = {"Content-Type": "application/json"}


@pytest.fixture
def cliente(monkeypatch):
    def inesperado(*args, **kwargs):
        pytest.fail("A requisição inválida chegou à IA ou à auditoria.")

    monkeypatch.setattr(main, "FILA", {})
    monkeypatch.setattr(main, "EPISODIOS", {})
    monkeypatch.setattr(main, "extrair", inesperado)
    monkeypatch.setattr(main.conversa, "complete_json", inesperado)
    monkeypatch.setattr(main.audit, "registrar", inesperado)
    return TestClient(main.app, raise_server_exceptions=False)


@pytest.mark.parametrize("rota", ROTAS)
def test_json_invalido_tem_mensagem_em_portugues(cliente, rota):
    resp = cliente.post(rota, content=b'{"consentimento":', headers=HEADERS_JSON)

    assert resp.status_code == 422
    assert "Confira" in resp.json()["mensagem"]
    assert resp.json()["detail"][0]["type"] == "json_invalid"


def test_erro_de_campo_nao_devolve_dados_digitados(cliente):
    marcador = "texto-sintetico@example.invalid"
    resp = cliente.post(ENTRADA, json={"consentimento": True, "alarmes": {marcador: marcador}})

    assert resp.status_code == 422
    assert marcador not in resp.text
    assert resp.json()["detail"][0]["loc"] == ["body", "alarmes"]
    assert not main.FILA and not main.EPISODIOS


@pytest.mark.parametrize("rota", ROTAS)
def test_corpo_grande_e_recusado_com_ou_sem_content_length(cliente, rota):
    corpo = b'{"extra":"' + b"a" * (256 * 1024) + b'"}'
    for dados in (corpo, iter((corpo[:131072], corpo[131072:]))):
        resp = cliente.post(rota, content=dados, headers=HEADERS_JSON)

        assert resp.status_code == 413
        assert "muito longo" in resp.json()["detail"]
    assert not main.FILA and not main.EPISODIOS


def test_relato_grande_e_recusado_mesmo_com_corpo_abaixo_do_limite(cliente):
    resp = cliente.post(ENTRADA, json={"consentimento": True, "relato": "a" * 12001})

    assert resp.status_code == 422
    assert "12.000 caracteres" in resp.json()["mensagem"]
    assert resp.json()["detail"][0]["loc"] == ["body", "relato"]
    assert not main.FILA and not main.EPISODIOS


@pytest.mark.parametrize("rota,corpo", [
    (ENTRADA, b'{"consentimento":true,"conversa":[{"texto":"\\ud800"}]}'),
    (TURNO, b'{"consentimento":true,"historico":[{"papel":"pessoa","texto":"\\ud800"}]}'),
    (AJUDA, b'{"pergunta_id":"dor_peito","duvida":"\xff"}'),
])
def test_unicode_invalido_e_recusado_com_mensagem(cliente, rota, corpo):
    resp = cliente.post(rota, content=corpo, headers=HEADERS_JSON)

    assert resp.status_code == 400
    assert "caractere inválido" in resp.json()["detail"]
    assert not main.FILA and not main.EPISODIOS


def test_texto_valido_com_acentos_e_emoji_chega_inteiro(monkeypatch):
    texto = "Medi a pressão às 8h 🙂"
    monkeypatch.setattr(main, "FILA", {})
    monkeypatch.setattr(main, "EPISODIOS", {})
    monkeypatch.setattr(main.audit, "registrar", lambda *args: None)
    campos = {"campos": [], "texto": texto, "origem_llm": "teste"}
    recebidos = []

    def extrair(_task, relato, _contexto):
        recebidos.append(relato)
        return campos

    monkeypatch.setattr(main, "extrair", extrair)
    resp = TestClient(main.app).post(ENTRADA, json={"consentimento": True, "relato": texto})

    assert resp.status_code == 200
    assert recebidos == [texto]
    assert main.FILA[resp.json()["id"]]["relato_mascarado"] == texto
