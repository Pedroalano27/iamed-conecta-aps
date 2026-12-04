"""Entrada do paciente, fila e revisão pela equipe com a trilha real de auditoria."""

from fastapi.testclient import TestClient

from app import audit, main, sessao


def test_revisao_preserva_justificativa_mascarada_na_auditoria(monkeypatch, tmp_path):
    monkeypatch.setattr(audit, "LOG", tmp_path / "audit.jsonl")
    monkeypatch.setattr(main, "FILA", {})
    monkeypatch.setattr(main, "EPISODIOS", {})
    monkeypatch.setattr(sessao, "SESSOES", {})
    c = TestClient(main.app)

    def equipe(perfil):
        login = c.post("/api/login", json={"perfil": perfil, "pin": sessao._pin()})
        assert login.status_code == 200
        return {"Authorization": f"Bearer {login.json()['token']}"}

    enf, acs = equipe("enfermeiro"), equipe("acs")
    entrada = c.post("/api/acolhe/entrada", json={
        "consentimento": True, "alarmes": {a: "nao" for a in main._regras_has()["alarmes"]},
        "pa_referida": "130x80", "dias_desde_presencial": 30,
    })
    assert entrada.status_code == 200 and entrada.json()["prioridade"] == "programado"
    item_id = entrada.json()["id"]
    caso_url = f"/api/acolhe/{item_id}"
    revisar_url = caso_url + "/reclassificar"

    subir = c.post(revisar_url, json={"nova_prioridade": "prioritario"}, headers=enf)
    assert subir.status_code == 200 and subir.json()["local"] == "presencial_ubs"
    fila = c.get("/api/acolhe/fila", headers=enf).json()
    assert fila[0]["id"] == item_id and fila[0]["prioridade"] == "prioritario"

    email = "paciente@example.invalid"
    justificativa = f"Após reavaliação pela equipe, pode manter o agendamento. Contato ({email})."
    baixar = {"nova_prioridade": "programado", "justificativa": justificativa}
    assert c.post(revisar_url, json=baixar, headers=acs).status_code == 400
    assert c.post(revisar_url, json={**baixar, "justificativa": "Curta"}, headers=enf).status_code == 400
    rebaixamento = c.post(revisar_url, json=baixar, headers=enf)
    assert rebaixamento.status_code == 200 and rebaixamento.json()["baixou"] is True
    assert rebaixamento.json()["local"] == "agendamento"

    caso = c.get(caso_url, headers=enf).json()
    assert caso["status"] == "revisado" and caso["decisao"]["prioridade"] == "programado"
    trilha = c.get("/api/auditoria", headers=enf).json()
    assert trilha["integro"] is True
    mudancas = [r for r in trilha["registros"] if r["evento"] == "reclassificacao"]
    assert [(r["dados"]["de"], r["dados"]["para"]) for r in mudancas] == [
        ("programado", "prioritario"), ("prioritario", "programado"),
    ]
    assert mudancas[-1]["usuario"] == "enfermeiro-demo"
    assert rebaixamento.json()["registro"] == mudancas[-1]["hash"][:12]
    esperado = justificativa.replace(email, "[EMAIL]")
    assert mudancas[-1]["dados"]["justificativa"] == esperado
    assert caso["historico"][-1]["justificativa"] == esperado
    assert rebaixamento.json()["justificativa"] == esperado
    assert email not in audit.LOG.read_text(encoding="utf-8")
