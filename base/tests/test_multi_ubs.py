"""Sessões, casos e registros da equipe de demonstração são separados por UBS."""
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from app import audit, main, sessao


CENTRO = "UBS Demo Centro"
NORTE = "UBS Demo Norte"


@pytest.fixture
def api(monkeypatch, tmp_path):
    monkeypatch.setattr(audit, "LOG", tmp_path / "audit.jsonl")
    monkeypatch.setattr(main, "FILA", {})
    monkeypatch.setattr(main, "EPISODIOS", {})
    monkeypatch.setattr(main.RASC, "db", {})
    monkeypatch.setattr(sessao, "SESSOES", {})
    with TestClient(main.app) as cliente:
        yield cliente


def equipe(api, **campos):
    login = api.post("/api/login", json={"perfil": "medico", "pin": sessao._pin(), **campos})
    assert login.status_code == 200
    return {"Authorization": f"Bearer {login.json()['token']}"}, login.json()


def entrada(api, **campos):
    alarmes = dict.fromkeys(main._regras_has()["alarmes"], "nao")
    resposta = api.post("/api/acolhe/entrada", json={"consentimento": True, "alarmes": alarmes,
                                                   "dias_desde_presencial": 20, **campos})
    assert resposta.status_code == 200
    return resposta.json()


def test_fila_inclui_so_estado_publico_do_lembrete_da_propria_ubs(api):
    centro, _ = equipe(api)
    sem_lembrete = entrada(api)
    com_lembrete = entrada(api)
    outra_ubs = entrada(api, ubs=NORTE)
    quando = "2026-12-04T10:00:00+00:00"
    endpoint = "https://fcm.googleapis.com/fcm/send/teste-fila"
    main.FILA[com_lembrete["id"]]["lembrete"] = {
        "enviado_em": quando, "inscricoes": [{"endpoint": endpoint, "keys": {"auth": "segredo-sintetico"}}],
    }
    resposta = api.get("/api/acolhe/fila", headers=centro)
    assert resposta.status_code == 200
    fila = {item["id"]: item for item in resposta.json()}
    assert fila[com_lembrete["id"]]["lembrete_ativo"] is True
    assert fila[com_lembrete["id"]]["lembrete_enviado_em"] == quando
    assert fila[sem_lembrete["id"]]["lembrete_ativo"] is False
    assert fila[sem_lembrete["id"]]["lembrete_enviado_em"] is None
    assert outra_ubs["id"] not in fila
    assert endpoint not in resposta.text and "segredo-sintetico" not in resposta.text


def test_ubs_da_sessao_filtra_casos_e_preserva_link(api):
    dados = api.get("/api/acolhe/ubs").json()
    assert dados["ubs"] == [CENTRO, NORTE] and dados["padrao"] == CENTRO
    assert [(u["nome"], u["slug"]) for u in dados["unidades"]] == [(CENTRO, "centro"), (NORTE, "norte")]
    assert all(u["endereco"] and u["telefone"] and u["bairros"] for u in dados["unidades"])
    centro, login_centro = equipe(api)
    norte, login_norte = equipe(api, ubs=NORTE)
    caso_centro = entrada(api)
    caso_norte = entrada(api, ubs=NORTE)
    for headers, login, unidade, caso, outro in (
        (centro, login_centro, CENTRO, caso_centro, caso_norte),
        (norte, login_norte, NORTE, caso_norte, caso_centro),
    ):
        assert login["ubs"] == caso["ubs"] == unidade
        assert sessao.equipe(headers["Authorization"])["ubs"] == unidade
        fila = api.get("/api/acolhe/fila", headers=headers, params={"ubs": outro["ubs"]})
        assert [(x["id"], x["ubs"]) for x in fila.json()] == [(caso["id"], unidade)]
        assert api.get(f"/api/acolhe/{caso['id']}", headers=headers).json()["ubs"] == unidade
        assert api.get(f"/api/acolhe/{outro['id']}", headers=headers).status_code == 404
        paciente = {"X-Episodio": outro["token_paciente"], **headers}
        assert api.get("/api/paciente/episodio", headers=paciente).status_code == 200
        assert api.post(f"/api/acolhe/{outro['id']}/barreira", headers=paciente,
                        json={"motivo": "trabalho"}).status_code == 200


def test_ubs_invalida_e_entrada_com_alarme_na_ubs_norte(api, monkeypatch):
    def sem_ia(*_):
        pytest.fail("A entrada sem relato e com alarme responde sem IA")

    monkeypatch.setattr(main, "extrair", sem_ia)
    assert api.post("/api/login", json={"perfil": "medico", "pin": sessao._pin(), "ubs": "Outra"}).status_code == 400
    invalida = api.post("/api/acolhe/entrada", json={"consentimento": True, "ubs": "Outra"})
    assert invalida.status_code == 422 and "mensagem" in invalida.json()
    caso = entrada(api, ubs=NORTE, alarmes={"dor_peito": "sim"})
    assert caso["ligar_192"] and caso["ubs"] == NORTE


def test_outra_ubs_nao_pode_alterar_caso_ou_rascunho(api):
    centro, _ = equipe(api)
    norte, _ = equipe(api, ubs=NORTE)
    caso = entrada(api, ubs=NORTE)
    url = f"/api/acolhe/{caso['id']}"
    notas = {"participantes_concordam": False, "notas_medico": "Retorne à unidade."}
    rasc = api.post(f"{url}/orientacoes", headers=norte, json=notas)
    assert rasc.status_code == 200
    orient = f"/api/orientacoes/{rasc.json()['id']}"
    assert api.post(f"{url}/sala", headers=norte).status_code == 200
    assert api.get(orient, headers=centro).status_code == 404
    for rota, corpo in (
        (f"{url}/reclassificar", {"nova_prioridade": "prioritario"}),
        (f"{url}/checkin", {"resposta": "piorou"}),
        (f"{url}/checkin/agendar", {"quando": (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()}),
        (f"{url}/fatos", {"campo": "dor_peito", "acao": "confirmar"}),
        (f"{url}/barreira", {"motivo": "trabalho"}),
        (f"{url}/orientacoes", notas),
        (f"{url}/transcrever?falante=medico", None),
        (f"{url}/sala", None),
        (f"{url}/sala/encerrar", None),
        (f"{url}/lembrete", None),
        (f"{orient}/salvar", {"texto": "Texto sintético."}),
        (f"{orient}/aprovar", {"texto": "Texto sintético.", "declaracao": True}),
        (f"{orient}/enviar", {"chave_idempotencia": "outra-unidade"}),
        (f"{orient}/descartar-trechos", None),
    ):
        negada = api.post(rota, headers=centro, json=corpo)
        assert negada.status_code == 404, (rota, negada.status_code)
    atual = api.get(url, headers=norte).json()
    assert atual["sala_video"] and not atual["historico"]


def test_painel_e_auditoria_mostram_a_ubs_da_equipe(api):
    centro, _ = equipe(api)
    norte, _ = equipe(api, ubs=NORTE)
    caso_centro = entrada(api)
    caso_norte = entrada(api, ubs=NORTE, alarmes={"dor_peito": "sim"}, quem_preenche="familiar")
    rasc = api.post(f"/api/acolhe/{caso_norte['id']}/orientacoes", headers=norte,
                    json={"participantes_concordam": False, "notas_medico": "Notas sintéticas."}).json()
    aprovar = api.post(f"/api/orientacoes/{rasc['id']}/aprovar", headers=norte,
                       json={"texto": "Texto sintético editado. Se piorar, ligue 192.", "declaracao": True})
    assert aprovar.status_code == 200
    for headers, caso, outro, alarmes in ((centro, caso_centro, caso_norte, 0), (norte, caso_norte, caso_centro, 1)):
        painel = api.get("/api/painel", headers=headers).json()
        assert painel["acesso"]["acolhimentos"] == 1 and painel["seguranca"]["orientados_192"] == alarmes
        adesao = painel["adesao"]
        assert adesao["pct_rascunhos_aprovados_sem_edicao"] == (0.0 if alarmes else None)
        if alarmes:
            assert adesao["mediana_min_ate_aprovacao"] >= 0
        else:
            assert adesao["mediana_min_ate_aprovacao"] is None
        assert adesao["pct_resumos_editados"] is None
        assert adesao["acolhimentos_por_perfil"] == {"paciente": 1 - alarmes, "familiar": alarmes, "acs": 0}
        log = api.get("/api/auditoria", headers=headers)
        assert log.json()["integro"] and caso["id"] in log.text and outro["id"] not in log.text
        assert (rasc["id"] in log.text) == bool(alarmes)


def test_reinicio_preserva_ubs_e_coloca_registros_antigos_no_centro(monkeypatch, tmp_path):
    monkeypatch.setenv("ACOLHE_DB", str(tmp_path / "demo.db"))
    monkeypatch.setattr(audit, "LOG", tmp_path / "audit.jsonl")
    monkeypatch.setattr(main, "FILA", {})
    monkeypatch.setattr(main, "EPISODIOS", {})
    monkeypatch.setattr(main.RASC, "db", {})
    monkeypatch.setattr(sessao, "SESSOES", {})

    with TestClient(main.app) as cliente:
        centro, _ = equipe(cliente)
        norte, _ = equipe(cliente, ubs=NORTE)
        caso_antigo = entrada(cliente)
        caso_norte = entrada(cliente, ubs=NORTE)
        # Simula um banco anterior à rodada, salvo sem a chave ubs.
        sessao_antiga = sessao._chave(centro["Authorization"].removeprefix("Bearer "))
        legado = {("fila", caso_antigo["id"]): main.FILA[caso_antigo["id"]],
                  ("sessoes", sessao_antiga): sessao.SESSOES[sessao_antiga]}
        main._BANCO.salvar({chave: {k: v for k, v in registro.items() if k != "ubs"}
                            for chave, registro in legado.items()}, [])

    with TestClient(main.app) as cliente:
        for headers, caso, unidade in ((centro, caso_antigo, CENTRO), (norte, caso_norte, NORTE)):
            fila = cliente.get("/api/acolhe/fila", headers=headers)
            assert [(x["id"], x["ubs"]) for x in fila.json()] == [(caso["id"], unidade)]
            assert cliente.get(f"/api/acolhe/{caso['id']}", headers=headers).json()["ubs"] == unidade
