"""Testes dos 4 ajustes pós-consulta, SOAP clínico e regra CFM nº 2.314/2022 (180 dias)."""
from __future__ import annotations

from fastapi.testclient import TestClient

from app import main, orientacoes


def _headers(client: TestClient, perfil: str = "medico", ubs: str = "UBS Demo Centro") -> dict[str, str]:
    r = client.post("/api/login", json={"perfil": perfil, "pin": "2026", "ubs": ubs})
    assert r.status_code == 200
    return {"Authorization": f"Bearer {r.json()['token']}"}


def _alarmes_nao() -> dict[str, str]:
    return {k: "nao" for k in main.LINHA_ATIVA.carregar_regras()["alarmes"]}


def test_caso_concluido_sai_da_fila_de_todos_perfis_e_mantem_dados_da_consulta(monkeypatch):
    """Itens 1 e 2: após enviar orientações, caso sai da fila ativa (médico, enfermeiro e ACS),
    segue em ?incluir_concluidos=true, preserva resumo/orientações e bloqueia nova sala (409)."""
    client = TestClient(main.app)
    h_med = _headers(client, "medico")
    h_enf = _headers(client, "enfermeiro")
    h_acs = _headers(client, "acs")

    entrada = client.post("/api/acolhe/entrada", json={
        "consentimento": True,
        "ubs": "UBS Demo Centro",
        "alarmes": _alarmes_nao(),
        "pa_referida": "130x80",
        "dias_desde_presencial": 30,
        "gestante": False,
        "relato": "Quero renovar receita de losartana.",
    })
    assert entrada.status_code == 200
    item_id = entrada.json()["id"]

    monkeypatch.setattr(
        orientacoes,
        "complete_json",
        lambda *a, **k: ({"itens": [
            {"tipo": "orientacao", "texto_paciente": "Manter losartana 50 mg ao dia.",
             "segmento": "s1", "evidencia": "manter losartana 50 mg"},
            {"tipo": "sinal_alerta", "texto_paciente": "Ligue 192 se dor no peito.",
             "segmento": "s1", "evidencia": "ligue 192 se dor no peito"},
        ], "pendencias": []}, "mock"),
    )
    r_or = client.post(f"/api/acolhe/{item_id}/orientacoes", headers=h_med, json={
        "participantes_concordam": True,
        "segmentos": [{"id": "s1", "falante": "medico", "texto": "Vamos manter losartana 50 mg e ligue 192 se dor no peito."}],
    })
    rid = r_or.json()["id"]
    texto = r_or.json()["texto_atual"]
    assert client.post(f"/api/orientacoes/{rid}/aprovar", headers=h_med, json={
        "texto": texto, "declaracao": True, "confirmacao_reforcada": True,
    }).status_code == 200
    assert client.post(f"/api/orientacoes/{rid}/enviar", headers=h_med, json={
        "chave_idempotencia": "envio-conclusao-1",
    }).status_code == 200

    # Sai da fila ativa para TODOS os perfis
    for h in (h_med, h_enf, h_acs):
        fila = client.get("/api/acolhe/fila", headers=h).json()
        assert all(c["id"] != item_id for c in fila)

    # Continua visível no Acompanhamento (?incluir_concluidos=true)
    acomp = client.get("/api/acolhe/fila?incluir_concluidos=true", headers=h_enf).json()
    assert any(c["id"] == item_id and c["status"] == "concluido" for c in acomp)

    # Ao reabrir o caso, os dados da consulta/orientações estão preservados e nova sala é bloqueada (409)
    caso = client.get(f"/api/acolhe/{item_id}", headers=h_med).json()
    assert caso["status"] == "concluido"
    assert caso["orientacao_enviada"]["texto"] == texto
    assert client.post(f"/api/acolhe/{item_id}/sala", headers=h_med).status_code == 409


def test_soap_segue_modelo_clinico_sem_relatos_no_objetivo(monkeypatch):
    """Item 3: S tem queixa principal + HDA em texto corrido; O tem apenas dados objetivos
    (sem relatos subjetivos do paciente); A tem avaliação; P tem orientações em tópicos."""
    client = TestClient(main.app)
    h_med = _headers(client, "medico")
    entrada = client.post("/api/acolhe/entrada", json={
        "consentimento": True,
        "ubs": "UBS Demo Centro",
        "alarmes": _alarmes_nao(),
        "pa_referida": "140x90",
        "dias_desde_presencial": 40,
        "gestante": False,
        "relato": "Meu remedio de pressao acabou faz 4 dias e quero renovar a receita.",
    })
    item_id = entrada.json()["id"]
    exp = client.get(f"/api/acolhe/fila/{item_id}/exportar", headers=h_med)
    assert exp.status_code == 200
    soap = exp.json()["soap"]

    bloco_s = soap.split("S — Subjetivo")[1].split("O — Objetivo")[0]
    bloco_o = soap.split("O — Objetivo")[1].split("A — Avaliação")[0]
    bloco_a = soap.split("A — Avaliação")[1].split("P — Plano")[0]
    bloco_p = soap.split("P — Plano")[1]

    assert "Queixa principal:" in bloco_s
    assert "HDA:" in bloco_s
    assert "remedio de pressao" in bloco_s
    # O — Objetivo NÃO contém perguntas/relatos subjetivos do formulário
    assert "Está com dor" not in bloco_o
    assert "no formulário" not in bloco_o
    assert "140x90" in bloco_o
    # A — Avaliação e P — Plano estruturados
    assert "CIAP-2 K86" in bloco_a
    assert "-" in bloco_p


def test_cfm_180_dias_permite_teleconsulta_com_aviso_e_inclui_nas_orientacoes(monkeypatch):
    """Item 4: paciente sem data ou com ≥180 dias sem presencial pode fazer teleconsulta,
    recebe aviso CFM 2.314/2022 e o rascunho de orientações já inclui recomendação de retorno presencial."""
    client = TestClient(main.app)
    h_med = _headers(client, "medico")

    for dias in (None, 180, 240):
        entrada = client.post("/api/acolhe/entrada", json={
            "consentimento": True,
            "ubs": "UBS Demo Centro",
            "alarmes": _alarmes_nao(),
            "pa_referida": "130x80",
            "dias_desde_presencial": dias,
            "gestante": False,
            "relato": "Quero renovar receita.",
        })
        assert entrada.status_code == 200
        item_id = entrada.json()["id"]
        caso = client.get(f"/api/acolhe/{item_id}", headers=h_med).json()
        dec = caso["decisao"]
        assert dec["elegivel_teleconsulta"] is True
        assert dec["orientar_presencial_pos_tele"] is True
        assert any(a["tipo"] == "acompanhamento_presencial_cfm" for a in dec["avisos"])
        # Sala de vídeo permitida (200)
        assert client.post(f"/api/acolhe/{item_id}/sala", headers=h_med).status_code == 200

    # Orientações pós-teleconsulta incluem automaticamente orientação de consulta presencial (CFM 2.314/2022)
    monkeypatch.setattr(
        orientacoes,
        "complete_json",
        lambda *a, **k: ({"itens": [
            {"tipo": "sinal_alerta", "texto_paciente": "Ligue 192 se dor no peito.",
             "segmento": "s1", "evidencia": "ligue 192 se dor no peito"},
        ], "pendencias": []}, "mock"),
    )
    r_or = client.post(f"/api/acolhe/{item_id}/orientacoes", headers=h_med, json={
        "participantes_concordam": True,
        "segmentos": [{"id": "s1", "falante": "medico", "texto": "Ligue 192 se dor no peito."}],
    })
    assert r_or.status_code == 200
    texto_gerado = r_or.json()["texto_atual"]
    assert "consulta presencial" in texto_gerado.lower()
    assert "2.314/2022" in texto_gerado


def test_teleconsulta_marca_caso_como_revisado_e_piora_reabre():
    """Abrir teleconsulta marca o caso como 'revisado' (nunca mais 'aguardando_revisao'), mas check-in 'piorou' reabre."""
    client = TestClient(main.app)
    h_med = _headers(client, "medico")
    h_enf = _headers(client, "enfermeiro")

    r_ent = client.post("/api/acolhe/entrada", json={
        "consentimento": True, "alarmes": _alarmes_nao(),
        "relato": "Pressão controlada, quero conferir a receita.",
        "dias_desde_presencial": 30,
    })
    assert r_ent.status_code == 200
    item_id = r_ent.json()["id"]
    assert client.get(f"/api/acolhe/{item_id}", headers=h_med).json()["status"] == "aguardando_revisao"

    # Abrir sala de teleconsulta já promove o status para revisado
    assert client.post(f"/api/acolhe/{item_id}/sala", headers=h_med).status_code == 200
    assert client.get(f"/api/acolhe/{item_id}", headers=h_med).json()["status"] == "revisado"
    fila = client.get("/api/acolhe/fila", headers=h_enf).json()
    assert any(c["id"] == item_id and c["status"] == "revisado" for c in fila)

    # Caso legado em memória que já tem consulta mas ainda está com status antigo também sai como revisado
    main.FILA[item_id]["status"] = "aguardando_revisao"
    assert client.get(f"/api/acolhe/{item_id}", headers=h_med).json()["status"] == "revisado"

    # Piora no check-in continua reabrindo para aguardando_revisao por segurança clínica
    assert client.post(f"/api/acolhe/{item_id}/checkin", headers=h_enf, json={"resposta": "piorou"}).status_code == 200
    assert client.get(f"/api/acolhe/{item_id}", headers=h_med).json()["status"] == "aguardando_revisao"


def test_concluir_atendimento_move_para_atendidos_mesmo_com_retorno():
    """Concluir atendimento coloca o caso em /api/acolhe/atendidos, preserva prioridade histórica e mantém em Atendido com retorno agendado."""
    client = TestClient(main.app)
    h_med = _headers(client, "medico")
    h_enf = _headers(client, "enfermeiro")
    h_acs = _headers(client, "acs")

    r_ent = client.post("/api/acolhe/entrada", json={
        "consentimento": True, "alarmes": _alarmes_nao(),
        "relato": "Preciso renovar receita de losartana.",
        "dias_desde_presencial": 45,
    })
    assert r_ent.status_code == 200
    item_id = r_ent.json()["id"]
    prioridade_original = client.get(f"/api/acolhe/{item_id}", headers=h_med).json()["decisao"]["prioridade"]

    # ACS não pode concluir atendimento clínico (403)
    assert client.post(f"/api/acolhe/{item_id}/concluir", headers=h_acs).status_code == 403

    # Enfermeiro/médico conclui atendimento
    r_conc = client.post(f"/api/acolhe/{item_id}/concluir", headers=h_enf)
    assert r_conc.status_code == 200
    assert r_conc.json()["status"] == "concluido"

    # Sai da fila ativa (/api/acolhe/fila) e aparece em /api/acolhe/atendidos com prioridade clínica preservada
    ativos = client.get("/api/acolhe/fila", headers=h_med).json()
    assert not any(c["id"] == item_id for c in ativos)
    atendidos = client.get("/api/acolhe/atendidos", headers=h_med).json()
    match = next((c for c in atendidos if c["id"] == item_id), None)
    assert match is not None
    assert match["status"] == "concluido"
    assert match["prioridade"] == prioridade_original

    # Mesmo após agendar retorno/check-in futuro, segue classificado em /api/acolhe/atendidos
    from datetime import datetime, timedelta, timezone
    futuro = (datetime.now(timezone.utc) + timedelta(days=7)).isoformat()
    assert client.post(f"/api/acolhe/{item_id}/checkin/agendar", headers=h_enf, json={"quando": futuro}).status_code == 200
    atendidos2 = client.get("/api/acolhe/atendidos", headers=h_med).json()
    assert any(c["id"] == item_id and c["checkin_agendado"] is not None for c in atendidos2)
