"""Revisão da v0.1: piora depois da aprovação não pode tirar o caso da fila ao publicar (dados sintéticos)."""
from fastapi.testclient import TestClient

from app import audit, main, orientacoes
from tests.test_longitudinal import _alarmes_nao, _headers


def _caso_com_rascunho_aprovado(client, h_med, monkeypatch):
    r = client.post("/api/acolhe/entrada", json={
        "consentimento": True, "ubs": "UBS Demo Centro", "alarmes": _alarmes_nao(), "pa_referida": "130x80",
        "dias_desde_presencial": 30, "gestante": False, "relato": "Quero renovar receita de losartana.",
        "identificacao": {"nome": "Benedita Sintetica Teste", "nascimento": "1960-03-11", "sexo": "feminino",
                          "celular": "(62) 99111-2222", "canal": "whatsapp", "quem_preenche": "paciente"},
    })
    item_id = r.json()["id"]
    monkeypatch.setattr(orientacoes, "complete_json", lambda *a, **k: ({"itens": [
        {"tipo": "orientacao", "texto_paciente": "Manter losartana 50 mg pela manhã.",
         "segmento": "s1", "evidencia": "manter losartana 50 mg"},
        {"tipo": "sinal_alerta", "texto_paciente": "Ligue 192 se dor no peito.",
         "segmento": "s1", "evidencia": "ligue 192 se dor no peito"}], "pendencias": []}, "mock"))
    r_or = client.post(f"/api/acolhe/{item_id}/orientacoes", headers=h_med, json={
        "participantes_concordam": True,
        "segmentos": [{"id": "s1", "falante": "medico", "texto": "Manter losartana 50 mg pela manhã e ligue 192 se dor no peito."}]})
    rid = r_or.json()["id"]
    assert client.post(f"/api/orientacoes/{rid}/aprovar", headers=h_med, json={
        "texto": r_or.json()["texto_atual"], "declaracao": True, "confirmacao_reforcada": True}).status_code == 200
    return item_id, rid


def test_piora_depois_da_aprovacao_mantem_caso_na_fila_ao_publicar(monkeypatch, tmp_path):
    monkeypatch.setattr(audit, "LOG", tmp_path / "audit.jsonl")
    client = TestClient(main.app)
    h_med = _headers(client, "medico")
    item_id, rid = _caso_com_rascunho_aprovado(client, h_med, monkeypatch)
    assert client.post(f"/api/acolhe/{item_id}/checkin", headers=h_med,
                       json={"resposta": "piorou", "detalhe": "dor de cabeça forte"}).status_code == 200
    assert client.post(f"/api/orientacoes/{rid}/enviar", headers=h_med,
                       json={"chave_idempotencia": f"env-{item_id}"}).status_code == 200
    caso = client.get(f"/api/acolhe/{item_id}", headers=h_med).json()
    assert caso["status"] == "aguardando_revisao"
    assert caso["orientacao_enviada"]["versao"] >= 1  # o texto aprovado foi publicado
    assert item_id in [x["id"] for x in client.get("/api/acolhe/fila", headers=h_med).json()]


def test_sem_piora_publicar_conclui_como_antes(monkeypatch, tmp_path):
    monkeypatch.setattr(audit, "LOG", tmp_path / "audit.jsonl")
    client = TestClient(main.app)
    h_med = _headers(client, "medico")
    item_id, rid = _caso_com_rascunho_aprovado(client, h_med, monkeypatch)
    assert client.post(f"/api/orientacoes/{rid}/enviar", headers=h_med,
                       json={"chave_idempotencia": f"env-{item_id}"}).status_code == 200
    assert client.get(f"/api/acolhe/{item_id}", headers=h_med).json()["status"] == "concluido"
