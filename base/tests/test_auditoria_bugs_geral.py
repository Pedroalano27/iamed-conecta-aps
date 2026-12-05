"""Testes de regressão das 4 ondas de auditoria de bugs do AcolheAPS."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient

from app import audit, conversa, lembretes, main, orientacoes, painel, videochamada
from app.llm import LLMIndisponivel


def _headers(client: TestClient, perfil: str = "medico", ubs: str = "UBS Demo Centro") -> dict[str, str]:
    r = client.post("/api/login", json={"perfil": perfil, "pin": "2026", "ubs": ubs})
    assert r.status_code == 200
    return {"Authorization": f"Bearer {r.json()['token']}"}


def _alarmes_nao() -> dict[str, str]:
    return {k: "nao" for k in main.LINHA_ATIVA.carregar_regras()["alarmes"]}


def test_b01_reclassificar_caso_concluido_retorna_409():
    client = TestClient(main.app)
    h_med = _headers(client, "medico")
    h_acs = _headers(client, "acs")
    r = client.post("/api/acolhe/entrada", json={
        "consentimento": True, "alarmes": _alarmes_nao(),
        "relato": "Quero renovar receita.", "dias_desde_presencial": 30,
    })
    cid = r.json()["id"]
    assert client.post(f"/api/acolhe/{cid}/concluir", headers=h_med).status_code == 200

    for h in (h_med, h_acs):
        rec = client.post(f"/api/acolhe/{cid}/reclassificar", headers=h, json={
            "nova_prioridade": "imediato", "justificativa": "Tentativa de reabrir",
        })
        assert rec.status_code == 409
    assert client.get(f"/api/acolhe/{cid}", headers=h_med).json()["status"] == "concluido"


def test_b02_pa_critica_longitudinal_atualiza_destino_fecha_sala_e_mantem_aguardando():
    client = TestClient(main.app)
    h_med = _headers(client, "medico")
    r = client.post("/api/acolhe/entrada", json={
        "consentimento": True, "alarmes": _alarmes_nao(),
        "relato": "Pressão controlada.", "dias_desde_presencial": 20,
    })
    cid, tok = r.json()["id"], r.json()["token_paciente"]
    assert client.post(f"/api/acolhe/{cid}/sala", headers=h_med).status_code == 200
    assert main.FILA[cid].get("sala_video") is not None

    resp = client.post("/api/paciente/medicoes", headers={"X-Episodio": tok}, json={"tipo": "pa", "valor": "190x120"})
    assert resp.status_code == 200
    caso = client.get(f"/api/acolhe/{cid}", headers=h_med).json()
    assert caso["decisao"]["prioridade"] == "prioritario"
    assert caso["decisao"]["local"] == "presencial_ubs"
    assert caso["decisao"]["elegivel_teleconsulta"] is False
    assert caso["status"] == "aguardando_revisao"
    assert not caso.get("sala_video")


def test_b05_sinal_agora_detecta_emergencias_comuns_e_ignora_duvida_conceitual():
    ids = list(main.LINHA_ATIVA.carregar_regras()["alarmes"])
    assert "dor_peito" in conversa.sinal_agora("tenho dor no peito", ids)
    assert "desmaio_confusao" in conversa.sinal_agora("desmaiei", ids)
    assert "boca_torta_fraqueza_fala" in conversa.sinal_agora("acordei com boca torta", ids)
    assert "boca_torta_fraqueza_fala" in conversa.sinal_agora("braço não levanta", ids)
    assert conversa.sinal_agora("o que é fala enrolada?", ids) == []
    assert conversa.sinal_agora("se eu tiver dor no peito, ligo 192?", ids) == []


def test_b06_pec_oculta_resumo_medico_para_enfermeiro():
    client = TestClient(main.app)
    h_med = _headers(client, "medico")
    h_enf = _headers(client, "enfermeiro")
    r = client.post("/api/acolhe/entrada", json={
        "consentimento": True, "alarmes": _alarmes_nao(),
        "relato": "Consulta de rotina.", "dias_desde_presencial": 30,
    })
    cid = r.json()["id"]
    main.FILA[cid]["consulta"] = {
        "estado": "pronto",
        "resumo_medico": {"versao": 1, "texto_final": "SEGREDO_RESUMO_MEDICO_EXCLUSIVO"},
    }
    med_pec = client.get(f"/api/acolhe/fila/{cid}/exportar", headers=h_med).json()
    enf_pec = client.get(f"/api/acolhe/fila/{cid}/exportar", headers=h_enf).json()
    assert "SEGREDO_RESUMO_MEDICO_EXCLUSIVO" in med_pec["soap"]
    assert med_pec["dados"]["teleconsulta"]["resumo_medico"] == "SEGREDO_RESUMO_MEDICO_EXCLUSIVO"
    assert "SEGREDO_RESUMO_MEDICO_EXCLUSIVO" not in enf_pec["soap"]
    assert "teleconsulta" not in enf_pec["dados"]


def test_b07_reclassificar_imediato_para_programado_recalcula_cfm_180_dias():
    client = TestClient(main.app)
    h_med = _headers(client, "medico")
    alarmes = {**_alarmes_nao(), "dor_peito": "sim"}
    r = client.post("/api/acolhe/entrada", json={
        "consentimento": True, "alarmes": alarmes,
        "relato": "Marquei sem querer, sem dor.", "dias_desde_presencial": 250,
    })
    cid = r.json()["id"]
    assert main.FILA[cid]["decisao"]["orientar_presencial_pos_tele"] is False
    rec = client.post(f"/api/acolhe/{cid}/reclassificar", headers=h_med, json={
        "nova_prioridade": "programado",
        "justificativa": "Liguei para o paciente; marcou sim por engano e nega dor.",
    })
    assert rec.status_code == 200
    assert rec.json()["orientar_presencial_pos_tele"] is True
    assert main.FILA[cid]["decisao"]["orientar_presencial_pos_tele"] is True


def test_b10_checkin_atrasado_limpa_sem_resposta_apos_paciente_responder():
    client = TestClient(main.app)
    h_enf = _headers(client, "enfermeiro")
    r = client.post("/api/acolhe/entrada", json={
        "consentimento": True, "alarmes": _alarmes_nao(),
        "relato": "Rotina.", "dias_desde_presencial": 20,
    })
    cid, tok = r.json()["id"], r.json()["token_paciente"]
    passado = (datetime.now(timezone.utc) - timedelta(hours=2)).isoformat()
    main.FILA[cid]["checkin_agendado"] = {"quando": passado, "nota": "", "sem_resposta_em": passado}

    assert client.post("/api/paciente/checkin", headers={"X-Episodio": tok}, json={"resposta": "melhorou"}).status_code == 200
    fila = client.get("/api/acolhe/fila", headers=h_enf).json()
    item = next(x for x in fila if x["id"] == cid)
    assert item["checkin_agendado"]["respondido"] is True
    assert item["checkin_agendado"]["sem_resposta"] is False


def test_b12_motivos_fila_ordena_por_gravidade_e_envia_alarme_mostrado():
    client = TestClient(main.app)
    h_med = _headers(client, "medico")
    alarmes = {
        "dor_peito": "nao_sei",
        "falta_ar": "nao_sei",
        "boca_torta_fraqueza_fala": "nao_sei",
        "visao_alterada": "nao",
        "desmaio_confusao": "sim",
    }
    r = client.post("/api/acolhe/entrada", json={"consentimento": True, "alarmes": alarmes})
    cid = r.json()["id"]
    fila = client.get("/api/acolhe/fila", headers=h_med).json()
    item = next(x for x in fila if x["id"] == cid)
    assert item["prioridade"] == "imediato"
    assert item["alarme_mostrado"] is True
    assert item["motivos"][0]["nivel"] == "imediato"


def test_b13_conversa_503_nao_vaza_detalhe_interno(monkeypatch):
    client = TestClient(main.app)
    monkeypatch.setattr(conversa, "turno_acolhimento", lambda *a, **kw: (_ for _ in ()).throw(LLMIndisponivel("Modo replay: MARITACA_API_KEY ausente")))
    r = client.post("/api/conversa/acolhimento", json={"consentimento": True, "historico": [{"papel": "pessoa", "texto": "Oi"}]})
    assert r.status_code == 503
    detail = r.json()["detail"]
    assert "replay" not in detail.lower()
    assert "MARITACA_API_KEY" not in detail


def test_b14_paciente_episodio_estados_concluido_reaberto_e_checkins_filtrados():
    client = TestClient(main.app)
    h_med = _headers(client, "medico")
    r = client.post("/api/acolhe/entrada", json={
        "consentimento": True, "alarmes": _alarmes_nao(),
        "relato": "Rotina.", "dias_desde_presencial": 20,
    })
    cid, tok = r.json()["id"], r.json()["token_paciente"]
    main.FILA[cid]["historico"].append({"checkin": "sem_resposta", "quem": "sistema"})
    assert client.post(f"/api/acolhe/{cid}/concluir", headers=h_med).status_code == 200

    ep = client.get("/api/paciente/episodio", headers={"X-Episodio": tok}).json()
    assert ep["estado"] == "concluido"
    assert "sem_resposta" not in ep["checkins"]

    # Com orientação publicada e reabertura por piora: sinaliza em_revisao_urgente
    main.FILA[cid]["orientacao_enviada"] = {"texto": "Retorne em 30 dias.", "versao": 1, "quando": datetime.now(timezone.utc).isoformat()}
    assert client.post("/api/paciente/checkin", headers={"X-Episodio": tok}, json={"resposta": "piorou"}).status_code == 200
    ep2 = client.get("/api/paciente/episodio", headers={"X-Episodio": tok}).json()
    assert ep2["em_revisao_urgente"] is True
    assert ep2["checkins"] == ["piorou"]


def test_b16_b20_concordancia_exige_sala_e_seq0_limpa_chunks_antigos():
    client = TestClient(main.app)
    h_med = _headers(client, "medico")
    r = client.post("/api/acolhe/entrada", json={
        "consentimento": True, "alarmes": _alarmes_nao(),
        "relato": "Rotina.", "dias_desde_presencial": 20,
    })
    cid, tok = r.json()["id"], r.json()["token_paciente"]
    # Sem sala aberta → 409
    assert client.post(f"/api/acolhe/{cid}/consulta/concordancia", headers=h_med, json={"concorda": True}).status_code == 409
    assert client.post("/api/paciente/consulta/concordancia", headers={"X-Episodio": tok}, json={"concorda": True}).status_code == 409

    # Abre sala, ambos concordam, envia seq 0 e seq 1, depois novo seq 0 (reconexão F5) limpa seq 1 antigo
    assert client.post(f"/api/acolhe/{cid}/sala", headers=h_med).status_code == 200
    assert client.post(f"/api/acolhe/{cid}/consulta/concordancia", headers=h_med, json={"concorda": True}).status_code == 200
    assert client.post("/api/paciente/consulta/concordancia", headers={"X-Episodio": tok}, json={"concorda": True}).status_code == 200
    for seq, body in [(0, b"hdr1"), (1, b"tail1"), (0, b"hdr2")]:
        up = client.post(
            f"/api/acolhe/{cid}/consulta/audio?falante=medico&seq={seq}&offset_s=0",
            headers={**h_med, "Content-Type": "audio/webm"},
            content=body,
        )
        assert up.status_code == 200
    assert videochamada._AUDIOS[cid]["trilhas"]["medico"]["chunks"] == {0: b"hdr2"}


def test_b19_b20_orientacoes_notas_n1_e_meio_nao_vira_dose(monkeypatch):
    assert "0.5" not in orientacoes._numeros("acompanhe por meio do link")
    assert "0.5" in orientacoes._numeros("tome meio comprimido pela manhã")
    assert "0.5" in orientacoes._numeros("tome 1 e meio comprimido")

    monkeypatch.setattr(
        orientacoes, "complete_json",
        lambda *a, **kw: ({
            "itens": [
                {"tipo": "retorno", "texto_paciente": "Retorne na UBS em 15 dias.", "segmento": "n1", "evidencia": "retorne na UBS em 15 dias"},
                {"tipo": "sinal_alerta", "texto_paciente": "Se dor no peito, ligue 192.", "segmento": "s1", "evidencia": "se dor no peito ligue 192"},
            ],
            "pendencias": [],
        }, "mock"),
    )
    rasc = orientacoes.gerar(
        [{"id": "s1", "falante": "medico", "texto": "Se dor no peito ligue 192."}],
        notas_medico="Retorne na UBS em 15 dias.",
    )
    assert all(it["status"] == "ok" for it in rasc["itens"])


def test_b21_b23_b24_static_tests_bloqueado_audit_corrompido_e_lembrete_retry(tmp_path, monkeypatch):
    client = TestClient(main.app)
    assert client.get("/static/acolhe/tests/fluxos.cjs").status_code == 404
    assert client.get("/static/acolhe/jitsi-teste.html").status_code == 404

    # Audit corrompido retorna integro=False sem 500
    log_corrompido = tmp_path / "audit_corrompido.jsonl"
    log_corrompido.write_text('{"evento":"ok"}\n{linha_quebrada\n', encoding="utf-8")
    monkeypatch.setattr(audit, "LOG", log_corrompido)
    assert audit.verificar_integridade() is False

    # Lembrete agendado com erro transitório (st=0) limpa checkin_lembrado para retry
    monkeypatch.setattr(audit, "LOG", tmp_path / "audit_lem.jsonl")
    item = {
        "id": "abc12345",
        "checkin_agendado": {"quando": "2026-12-06T12:00:00+00:00"},
        "lembrete": {"inscricoes": [{"endpoint": "https://push.exemplo/1"}], "checkin_lembrado": "2026-12-06T12:00:00+00:00"},
    }
    lembretes.registrar_envio(item, [("https://push.exemplo/1", 0)], "sistema", "checkin_agendado")
    assert "checkin_lembrado" not in item["lembrete"]

    # Painel conta atendimento_concluido em ACOES_EQUIPE
    assert "atendimento_concluido" in painel.ACOES_EQUIPE
