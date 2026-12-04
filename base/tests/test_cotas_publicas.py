import pytest
from fastapi.testclient import TestClient

from app import conversa, entrada_publica, main


ENTRADA = "/api/acolhe/entrada"
TURNO = "/api/conversa/acolhimento"
AJUDA = "/api/conversa/pergunta"
FORMULARIO = {"consentimento": True, "relato": "Quero renovar a receita"}


@pytest.fixture
def posto(monkeypatch):
    tempo = [100.0]
    chamadas = []
    monkeypatch.setattr(entrada_publica, "monotonic", lambda: tempo[0])
    for nome in ("_COTA_ENTRADA", "_COTA_CONVERSA"):
        monkeypatch.setattr(entrada_publica, nome, entrada_publica._CotaPorIP(2))
    monkeypatch.setattr(main, "FILA", {})
    monkeypatch.setattr(main, "EPISODIOS", {})
    monkeypatch.setattr(main.audit, "registrar", lambda *args: None)

    def extrair(_task, relato, _contexto):
        chamadas.append("extração")
        return {"campos": [], "texto": relato, "origem_llm": "teste"}

    def completar(_sistema, _texto, esquema, **_):
        chamadas.append("conversa")
        if "explicacao" in esquema["properties"]:
            return {"explicacao": "Leia a pergunta devagar."}, "teste"
        return {"resposta": "Desde quando?"}, "teste"

    monkeypatch.setattr(main, "extrair", extrair)
    monkeypatch.setattr(conversa, "complete_json", completar)
    cliente = TestClient(main.app, client=("192.0.2.10", 10000))
    return cliente, tempo, chamadas


def test_cota_por_ip_reabre_apos_a_janela_e_independe_da_conversa(posto):
    cliente, tempo, chamadas = posto
    assert cliente.post(ENTRADA, json=FORMULARIO).status_code == 200
    assert cliente.post(ENTRADA, json=FORMULARIO).status_code == 200

    mesma_rede = TestClient(main.app, client=("192.0.2.10", 10001))
    tempo[0] += 55.5
    resp = mesma_rede.post(ENTRADA, json=FORMULARIO, headers={"X-Forwarded-For": "192.0.2.11"})
    assert resp.status_code == 429
    assert resp.headers["Retry-After"] == "5"
    assert resp.headers["Cache-Control"] == "no-store"
    assert "tente enviar novamente" in resp.json()["detail"]
    assert chamadas == ["extração", "extração"]
    assert len(main.FILA) == 2

    outra_rede = TestClient(main.app, client=("192.0.2.11", 10000))
    assert outra_rede.post(ENTRADA, json=FORMULARIO).status_code == 200
    assert cliente.post(AJUDA, json={"pergunta_id": "dor_peito"}).status_code == 200
    tempo[0] += 4.5
    assert mesma_rede.post(ENTRADA, json=FORMULARIO).status_code == 200


def test_cota_esgotada_preserva_192_sem_ia_e_sem_abrir_caso(posto):
    cliente, _, chamadas = posto
    for _ in range(2):
        assert cliente.post(ENTRADA, json=FORMULARIO).status_code == 200

    resp = cliente.post(ENTRADA, json={**FORMULARIO, "alarmes": {"dor_peito": "sim"}})

    assert resp.status_code == 429
    assert resp.json()["ligar_192"] is True
    assert main._regras_has()["mensagens"]["imediato"] in resp.json()["detail"]
    assert chamadas == ["extração", "extração"]
    assert len(main.FILA) == len(main.EPISODIOS) == 2


def test_cota_conversa_e_compartilhada_e_preserva_pergunta_fixa_e_192(posto, monkeypatch):
    cliente, _, chamadas = posto
    ajuda = {"pergunta_id": "dor_peito"}
    turno = {"consentimento": True, "historico": [{"papel": "pessoa", "texto": "Quero renovar a receita"}]}
    assert cliente.post(AJUDA, json=ajuda).status_code == 200
    assert cliente.post(TURNO, json=turno).status_code == 200

    def nao_mascarar(_texto):
        pytest.fail("Conversa acima da cota chegou ao NER.")

    monkeypatch.setattr(conversa, "_mascarar", nao_mascarar)
    for rota, corpo in ((AJUDA, {**ajuda, "duvida": "Pode explicar?"}), (TURNO, turno)):
        resp = cliente.post(rota, json=corpo)
        assert resp.status_code == 429
        assert resp.headers["Retry-After"] == "60"
        assert "tente novamente" in resp.json()["detail"]

    texto = "Estou com aperto no peito agora."
    turno["historico"][0]["texto"] = texto
    resp = cliente.post(TURNO, json=turno)
    assert resp.status_code == 200
    assert resp.json()["confirmar"]["id"] == "dor_peito"
    assert resp.json()["origem"] == "regra"
    resp = cliente.post(AJUDA, json={**ajuda, "duvida": texto})
    assert resp.status_code == 200
    assert "ligue 192" in resp.json()["explicacao"]
    assert chamadas == ["conversa", "conversa"]


def test_cota_limita_memoria_sem_liberar_ip_que_ja_atingiu_o_limite(posto):
    _, tempo, _ = posto
    cota = entrada_publica._CotaPorIP(1, max_ips=1)
    assert cota.espera("192.0.2.10") is None
    assert cota.espera("192.0.2.11") == 60
    assert cota.espera("192.0.2.10") == 60
    tempo[0] += 60
    assert cota.espera("192.0.2.11") is None


@pytest.mark.parametrize("rota,status,cache", [
    ("/static/acolhe/cuidado.html", 200, "no-cache"),
    ("/api/acolhe/perguntas", 200, "no-store"),
    ("/api/paciente/episodio", 401, "no-store"),
])
def test_cabecalhos_basicos_em_telas_api_e_erros(posto, rota, status, cache):
    cliente, _, _ = posto
    resp = cliente.get(rota)

    assert resp.status_code == status
    assert resp.headers.get("X-Content-Type-Options") == "nosniff"
    assert resp.headers.get("X-Frame-Options") == "SAMEORIGIN"
    assert resp.headers.get("Referrer-Policy") == "no-referrer"
    assert resp.headers.get("Cache-Control") == cache
