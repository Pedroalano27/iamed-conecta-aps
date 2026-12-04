from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app import linhas, main, triagem
from fixtures.linha_exemplo import regras


@pytest.fixture
def api(monkeypatch):
    monkeypatch.setattr(main, "FILA", {})
    monkeypatch.setattr(main, "EPISODIOS", {})
    monkeypatch.setattr(main.audit, "registrar", lambda *args: None)
    return TestClient(main.app)


def ativar_exemplo(monkeypatch):
    pasta = Path(__file__).parent / "fixtures" / "linha_exemplo"
    monkeypatch.setitem(linhas.REGISTRO, "exemplo", linhas.LinhaDeCuidado("exemplo", regras, pasta))
    monkeypatch.setenv("ACOLHE_LINHA", "exemplo")
    monkeypatch.setattr(main, "LINHA_ATIVA", linhas.carregar_linha_ativa())


def test_linha_padrao_e_selecao_invalida(api, monkeypatch):
    monkeypatch.delenv("ACOLHE_LINHA", raising=False)
    assert linhas.carregar_linha_ativa().modulo is triagem
    assert api.get("/api/linhas").json() == {"ativas": ["has"]}
    monkeypatch.setenv("ACOLHE_LINHA", "exemplo")
    with pytest.raises(ValueError, match="Linha de cuidado desconhecida"):
        linhas.carregar_linha_ativa()


def test_linha_ficticia_troca_perguntas_extracao_e_regra(api, monkeypatch):
    ativar_exemplo(monkeypatch)
    chamadas = []

    def extrair(task, texto, _contexto):
        chamadas.append([c.id for c in task.campos])
        campos = [{"id": "sinal_teste", "rotulo": "Luz roxa no simulador", "valor": "presente",
                   "status": "encontrado", "evidencia": texto}]
        return {"campos": campos, "texto": texto, "origem_llm": "teste"}

    monkeypatch.setattr(main, "extrair", extrair)
    assert api.get("/api/linhas").json() == {"ativas": ["exemplo"]}
    perguntas = api.get("/api/acolhe/perguntas").json()["perguntas"]
    assert [(p["id"], p["nivel"]) for p in perguntas] == [
        ("sinal_teste", "imediato"), ("material_teste", "historico"),
    ]

    rotina = api.post("/api/acolhe/entrada", json={"consentimento": True, "alarmes": {"sinal_teste": "nao"}})
    assert rotina.status_code == 200
    assert rotina.json()["prioridade"] == "programado"
    alarme = api.post("/api/acolhe/entrada", json={"consentimento": True, "alarmes": {"sinal_teste": "sim"}})
    assert alarme.status_code == 200 and alarme.json()["ligar_192"] is True
    assert chamadas == []

    resposta = api.post("/api/acolhe/entrada", json={
        "consentimento": True, "alarmes": {"sinal_teste": "nao"}, "relato": "A luz ficou roxa.",
    })
    assert resposta.status_code == 200 and resposta.json()["ligar_192"] is True
    assert chamadas == [["sinal_teste", "material_teste"]]
    assert main.FILA[resposta.json()["id"]]["linha"] == "exemplo"


def test_caso_antigo_continua_usando_has_com_outra_linha_ativa(api, monkeypatch):
    alarmes = dict.fromkeys(main._regras_has()["alarmes"], "nao")
    entrada = api.post("/api/acolhe/entrada", json={
        "consentimento": True, "alarmes": alarmes, "dias_desde_presencial": 20,
    })
    assert entrada.status_code == 200
    caso = entrada.json()
    del main.FILA[caso["id"]]["linha"]  # simula episódio gravado antes do registro de linhas
    ativar_exemplo(monkeypatch)

    resposta = api.post(
        f"/api/acolhe/{caso['id']}/fatos", headers={"X-Episodio": caso["token_paciente"]},
        json={"campo": "dor_peito", "acao": "corrigir", "valor": "sim"},
    )
    assert resposta.status_code == 200
    assert resposta.json()["prioridade"] == "imediato"
    assert resposta.json()["subiu_prioridade"] is True
