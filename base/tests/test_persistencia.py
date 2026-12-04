from contextlib import closing
from datetime import datetime, timedelta, timezone
import sqlite3

import pytest
from fastapi.testclient import TestClient

from app import audit, main, sessao


@pytest.fixture
def armazenamento(monkeypatch, tmp_path):
    banco = tmp_path / "acolhe.db"
    monkeypatch.setenv("ACOLHE_DB", str(banco))
    monkeypatch.setattr(audit, "LOG", tmp_path / "audit.jsonl")
    monkeypatch.setattr(main, "FILA", {})
    monkeypatch.setattr(main, "EPISODIOS", {})
    monkeypatch.setattr(main.RASC, "db", {})
    monkeypatch.setattr(sessao, "SESSOES", {})
    return banco


def apagar_memoria():
    for colecao in (main.FILA, main.EPISODIOS, main.RASC.db, sessao.SESSOES):
        colecao.clear()


def test_reinicio_preserva_atendimento_link_aprovacao_e_sessao(armazenamento):

    entrada = {"consentimento": True, "alarmes": dict.fromkeys(main._regras_has()["alarmes"], "nao"),
               "dias_desde_presencial": 20}
    texto = "Retorne à unidade. Se tiver dor no peito, ligue 192."
    envio = {"chave_idempotencia": "publicacao-sintetica"}
    with TestClient(main.app) as api:
        login = api.post("/api/login", json={"perfil": "medico", "pin": sessao._pin()}).json()
        equipe = {"Authorization": f"Bearer {login['token']}"}
        caso = api.post("/api/acolhe/entrada", json=entrada).json()
        link = {"X-Episodio": caso["token_paciente"]}
        url_caso = f"/api/acolhe/{caso['id']}"
        sala = api.post(f"{url_caso}/sala", headers=equipe).json()["sala"]
        rasc = api.post(f"{url_caso}/orientacoes", headers=equipe,
                        json={"participantes_concordam": False, "notas_medico": "Retorne à unidade."}).json()
        url_rasc = f"/api/orientacoes/{rasc['id']}"
        resp = api.post(f"{url_rasc}/aprovar", headers=equipe, json={"texto": texto, "declaracao": True})
        assert resp.status_code == 200
        aprovacao = resp.json()["aprovacao"]
        publicado = api.post(f"{url_rasc}/enviar", headers=equipe, json=envio)
        assert publicado.status_code == 200
        avaliacao = {"momento": "orientacao", "facilidade": "facil"}
        assert api.post("/api/paciente/avaliacao", headers=link, json=avaliacao).json() == {"ok": True}
        link_antes = api.get("/api/paciente/episodio", headers=link).json()
        assert link_antes["orientacao"]["texto"] == texto and link_antes["sala_video"] == sala
        assert link_antes["avaliacoes_respondidas"] == ["orientacao"]
        expiracao = datetime.now(timezone.utc) + timedelta(days=6)
        assert main.EPISODIOS[main._hash_token(caso["token_paciente"])]["expira"] > expiracao

    # A instância seguinte recebe apenas os arquivos e os tokens originais.
    apagar_memoria()
    eventos_antes = audit.listar(100)
    with TestClient(main.app) as api:
        assert api.get("/api/acolhe/fila", headers=equipe).json() == []  # publicado: sai da fila ativa do médico
        fila = api.get("/api/acolhe/fila?incluir_concluidos=true", headers=equipe)
        assert fila.status_code == 200
        assert fila.json()[0]["id"] == caso["id"]
        assert api.get("/api/paciente/episodio", headers=link).json() == link_antes
        repetida = api.post("/api/paciente/avaliacao", headers=link, json={**avaliacao, "facilidade": "dificil"})
        assert repetida.json() == {"ok": True}
        assert audit.listar(100) == eventos_antes  # recarregar o link não duplica a auditoria
        facilidade = api.get("/api/painel", headers=equipe).json()["adesao"]["facilidade_paciente"]
        assert facilidade["orientacao"] == {"respostas": 1, "pct_facil": 100.0}
        assert api.get(url_rasc, headers=equipe).json()["aprovacao"] == aprovacao
        assert api.post(f"{url_rasc}/enviar", headers=equipe, json=envio).json() == publicado.json()
        assert api.get("/api/auditoria", headers=equipe).json()["integro"]

    with closing(sqlite3.connect(armazenamento)) as con:
        registros = str(con.execute("SELECT chave, json FROM registros").fetchall())
    assert login["token"] not in registros and caso["token_paciente"] not in registros


@pytest.mark.parametrize("interrompida", [False, True])
def test_reinicio_recupera_relato_de_caso_imediato(monkeypatch, armazenamento, interrompida):
    leitura = []

    def extrair(_config, relato, _contexto):
        leitura.append(relato)
        return {"campos": [], "texto": relato, "origem_llm": "teste"}

    monkeypatch.setattr(main, "extrair", extrair)
    if interrompida:
        monkeypatch.setattr(main, "_completar_relato", lambda *_: None)
    relato = "Hoje precisei de ajuda para preencher o acolhimento."
    with TestClient(main.app) as api:
        resposta = api.post("/api/acolhe/entrada", json={"consentimento": True, "alarmes": {"dor_peito": "sim"},
                                                        "relato": relato})
        caso = resposta.json()
        assert resposta.status_code == 200 and caso["ligar_192"]

    apagar_memoria()
    with TestClient(main.app) as api:
        item = main.FILA[caso["id"]]
        assert not item["ia_em_andamento"] and item["relato_mascarado"] == relato
        assert item["decisao"]["ligar_192"] and item["decisao"]["prioridade"] == "imediato"
        assert bool(item["erro_ia"]) == interrompida
        assert leitura == ([] if interrompida else [relato])
        if interrompida:
            assert any("Ler o relato hoje" in tarefa["tarefa"] for tarefa in item["decisao"]["tarefas"])
        link = api.get("/api/paciente/episodio", headers={"X-Episodio": caso["token_paciente"]})
        assert link.status_code == 200 and link.json()["ligar_192"]


def test_reinicio_mantem_sessao_encerrada_ou_vencida(monkeypatch, armazenamento):
    def entrar(api):
        login = api.post("/api/login", json={"perfil": "medico", "pin": sessao._pin()}).json()
        return {"Authorization": f"Bearer {login['token']}"}

    with TestClient(main.app) as api:
        encerrada = entrar(api)
        assert api.post("/api/logout", headers=encerrada).status_code == 200
        monkeypatch.setattr(sessao, "DURACAO_S", -1)
        vencida = entrar(api)

    apagar_memoria()
    with TestClient(main.app) as api:
        for headers in (encerrada, vencida):
            assert api.get("/api/acolhe/fila", headers=headers).status_code == 401


def test_falha_de_gravacao_preserva_aviso_192_e_reverte_caso_e_link(monkeypatch, armazenamento):
    def ia_proibida(*_):
        pytest.fail("O caso imediato deve responder 192 sem chamar a IA")

    monkeypatch.setattr(main, "extrair", ia_proibida)
    entrada = {"consentimento": True, "alarmes": {"dor_peito": "sim"}, "relato": "Relato sintético."}
    with TestClient(main.app) as api:
        main._BANCO.con.execute("PRAGMA query_only = ON")
        resposta = api.post("/api/acolhe/entrada", json=entrada)
        assert resposta.status_code == 503
        assert resposta.json()["detail"] == main._regras_has()["mensagens"]["imediato"]
        assert not main.FILA and not main.EPISODIOS
        with closing(sqlite3.connect(armazenamento)) as con:
            assert con.execute("SELECT COUNT(*) FROM registros").fetchone() == (0,)
