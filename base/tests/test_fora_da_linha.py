import pytest
from fastapi.testclient import TestClient

from app import fora_da_linha, main
from app.llm import LLMIndisponivel


@pytest.fixture
def api(monkeypatch):
    monkeypatch.delenv("ACOLHE_FORA_DA_LINHA", raising=False)
    monkeypatch.setattr(main, "FILA", {})
    monkeypatch.setattr(main, "EPISODIOS", {})
    monkeypatch.setattr(main.sessao, "SESSOES", {})
    monkeypatch.setattr(main.sessao, "_pin", lambda: "357246")
    monkeypatch.setattr(main.audit, "registrar", lambda *args: None)
    monkeypatch.setattr(main, "extrair", lambda _task, relato, _ctx: {"campos": [], "texto": relato})
    return TestClient(main.app)


def equipe(api, ubs="UBS Demo Centro"):
    resposta = api.post("/api/login", json={"perfil": "enfermeiro", "pin": "357246", "ubs": ubs})
    assert resposta.status_code == 200
    return {"Authorization": f"Bearer {resposta.json()['token']}"}


def enviar(api, alarme="nao"):
    alarmes = dict.fromkeys(main._regras_has()["alarmes"], "nao")
    alarmes["dor_peito"] = alarme
    resposta = api.post("/api/acolhe/entrada", json={
        "consentimento": True, "alarmes": alarmes, "relato": "Estou com diarreia.",
        "dias_desde_presencial": 30,
    })
    assert resposta.status_code == 200
    return resposta.json()


def test_aviso_e_so_para_equipe_da_ubs_e_independe_da_extracao(api, monkeypatch):
    entrada = enviar(api)
    url = f"/api/acolhe/{entrada['id']}"
    headers = equipe(api)
    fila = "/api/acolhe/fila"
    original = api.get(url, headers=headers).json()
    fila_original, = api.get(fila, headers=headers).json()
    assert "aviso_fora_da_linha" not in fila_original

    monkeypatch.setenv("ACOLHE_FORA_DA_LINHA", "1")
    aviso = {"tipo": "fora_da_linha", "mensagem": "Fora da linha de cuidado: equipe avalia"}
    caso = api.get(url, headers=headers).json()
    assert caso["decisao"]["avisos"].pop() == aviso
    assert caso == original
    item, = api.get(fila, headers=headers).json()
    assert item == {**fila_original, "aviso_fora_da_linha": aviso["mensagem"]}
    assert api.get(url, headers=equipe(api, "UBS Demo Norte")).status_code == 404

    nova_entrada = enviar(api)
    assert nova_entrada["avisos"] == entrada["avisos"]
    paciente = api.get("/api/paciente/episodio", headers={"X-Episodio": nova_entrada["token_paciente"]})
    assert paciente.status_code == 200
    assert aviso["mensagem"] not in paciente.text


def test_alarme_e_falha_da_ia_preservam_o_192_e_o_aviso_e_de_revisao(api, monkeypatch):
    monkeypatch.setenv("ACOLHE_FORA_DA_LINHA", "1")

    def falhar(*_args):
        raise LLMIndisponivel("falha sintética")

    monkeypatch.setattr(main, "extrair", falhar)
    entrada = enviar(api, alarme="sim")
    assert entrada["ligar_192"] and entrada["prioridade"] == "imediato"
    caso = api.get(f"/api/acolhe/{entrada['id']}", headers=equipe(api)).json()["decisao"]
    assert caso["ligar_192"] and caso["prioridade"] == "imediato"
    assert {a["tipo"] for a in caso["avisos"]} >= {"ia_indisponivel", "fora_da_linha"}


@pytest.mark.parametrize("linha,relato", [
    ("has", ""),
    ("has", "Queria conversar com a equipe."),
    ("has", "Não estou com gripe."),
    ("has", "Gripe e dor no peito."),
    ("has", "Ansiedade e medi 130×80."),
    ("has", "Dor nas costas e acabou a losartana."),
    ("exemplo", "Estou com diarreia."),
])
def test_relato_misto_ausente_negado_ou_de_outra_linha_fica_sem_aviso(monkeypatch, linha, relato):
    monkeypatch.setenv("ACOLHE_FORA_DA_LINHA", "1")
    assert fora_da_linha.aviso_equipe({"linha": linha, "relato_mascarado": relato}) is None
