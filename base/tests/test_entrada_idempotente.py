"""Reenvios do mesmo acolhimento preservam o caso e o link."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from threading import Barrier

from fastapi.testclient import TestClient

from app import audit, main, sessao
from test_multi_ubs import api, equipe


ROTA = "/api/acolhe/entrada"
ENVIO = {"consentimento": True, "relato": "Quero renovar a receita.", "chave_idempotencia": "a4" * 32}


def test_reenvio_com_mesma_chave_devolve_mesmo_caso_e_link(api, monkeypatch):
    chamada = []

    def extrair(_task, texto, _contexto):
        chamada.append(texto)
        return {"texto": texto, "campos": []}

    monkeypatch.setattr(main, "extrair", extrair)
    primeiro = api.post(ROTA, json=ENVIO)
    segundo = api.post(ROTA, json=ENVIO)
    assert primeiro.status_code == segundo.status_code == 200
    assert primeiro.json() == segundo.json()
    caso = primeiro.json()
    assert len(chamada) == 1
    assert len(main.FILA) == len(main.EPISODIOS) == 1
    paciente = api.get("/api/paciente/episodio", headers={"X-Episodio": caso["token_paciente"]})
    assert paciente.status_code == 200
    medico, _ = equipe(api)
    detalhe = api.get(f"/api/acolhe/{caso['id']}", headers=medico).text
    assert ENVIO["chave_idempotencia"] not in detalhe and caso["token_paciente"] not in detalhe
    assert sum(r["evento"] == "acolhimento" for r in audit.listar()) == 1
    assert audit.verificar_integridade()


def test_envios_independentes_e_mudanca_de_respostas(api, monkeypatch):
    primeiro = api.post(ROTA, json=ENVIO).json()

    def sem_ia(*_):
        raise AssertionError("A chave já está vinculada a outro envio")

    with monkeypatch.context() as m:
        m.setattr(main, "extrair", sem_ia)
        conflito = api.post(ROTA, json={**ENVIO, "ubs": "UBS Demo Norte", "alarmes": {"dor_peito": "sim"}})
    assert conflito.status_code == 409
    assert "192" in conflito.json()["detail"]
    assert primeiro["token_paciente"] not in conflito.text
    outro = api.post(ROTA, json={**ENVIO, "chave_idempotencia": "b5" * 32}).json()
    assert primeiro["id"] != outro["id"]
    assert primeiro["token_paciente"] != outro["token_paciente"]
    assert len(main.FILA) == 2


def test_envios_em_paralelo_registram_um_caso(api, monkeypatch):
    leitura = Barrier(2, timeout=5)

    def extrair(_task, texto, _contexto):
        leitura.wait()
        return {"texto": texto, "campos": []}

    monkeypatch.setattr(main, "extrair", extrair)
    with ThreadPoolExecutor(max_workers=2) as pool:
        a, b = pool.map(lambda _: api.post(ROTA, json=ENVIO), range(2))
    assert a.status_code == b.status_code == 200
    assert a.json() == b.json()
    assert len(main.FILA) == len(main.EPISODIOS) == 1
    assert sum(r["evento"] == "acolhimento" for r in audit.listar()) == 1


def test_reenvio_sobrevive_ao_reinicio_e_respeita_validade(monkeypatch, tmp_path):
    db = tmp_path / "entrada.db"
    log = tmp_path / "audit.jsonl"
    monkeypatch.setenv("ACOLHE_DB", str(db))
    monkeypatch.setattr(audit, "LOG", log)
    monkeypatch.setattr(main, "FILA", {})
    monkeypatch.setattr(main, "EPISODIOS", {})
    monkeypatch.setattr(main.RASC, "db", {})
    monkeypatch.setattr(sessao, "SESSOES", {})
    urgente = {**ENVIO, "alarmes": {"dor_peito": "sim"}}

    with TestClient(main.app) as cliente:
        primeiro = cliente.post(ROTA, json=urgente)
        assert primeiro.status_code == 200
        caso = primeiro.json()
        assert caso["ligar_192"] is True

    for arquivo in (db, log):
        conteudo = arquivo.read_bytes()
        assert ENVIO["chave_idempotencia"].encode() not in conteudo
        assert caso["token_paciente"].encode() not in conteudo

    with TestClient(main.app) as cliente:
        assert cliente.post(ROTA, json=urgente).json() == caso
        main.EPISODIOS[main._hash_token(caso["token_paciente"])]["expira"] = datetime.now(timezone.utc) - timedelta(seconds=1)
        vencido = cliente.post(ROTA, json=urgente)
        assert vencido.status_code == 410
        assert "192" in vencido.json()["detail"]
        assert caso["token_paciente"] not in vencido.text
        assert len(main.FILA) == 1

    assert sum(r["evento"] == "acolhimento_relato_lido" for r in audit.listar()) == 1
