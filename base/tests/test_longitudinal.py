"""Testes e métricas do acompanhamento longitudinal (medições, plano, resumo e exceções).

Todos os dados são 100% sintéticos. Nenhuma chamada real de LLM é feita (LLM_PROVIDER=mock).
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient

from app import audit, longitudinal, main, orientacoes


def _headers(client: TestClient, perfil: str = "medico", ubs: str = "UBS Demo Centro") -> dict[str, str]:
    r = client.post("/api/login", json={"perfil": perfil, "pin": "2026", "ubs": ubs})
    assert r.status_code == 200
    return {"Authorization": f"Bearer {r.json()['token']}"}


def _alarmes_nao() -> dict[str, str]:
    return {k: "nao" for k in main.LINHA_ATIVA.carregar_regras()["alarmes"]}


def _criar_caso_concluido(client: TestClient, h_med: dict[str, str], monkeypatch, *, ubs: str = "UBS Demo Centro") -> tuple[str, str]:
    r = client.post("/api/acolhe/entrada", json={
        "consentimento": True,
        "ubs": ubs,
        "alarmes": _alarmes_nao(),
        "pa_referida": "130x80",
        "dias_desde_presencial": 30,
        "gestante": False,
        "relato": "Quero renovar receita de losartana.",
        "identificacao": {
            "nome": "Joaquina Sintetica Teste",
            "nascimento": "1959-02-10",
            "sexo": "feminino",
            "celular": "(62) 99333-4444",
            "canal": "whatsapp",
            "quem_preenche": "paciente",
        },
    })
    assert r.status_code == 200
    item_id, token = r.json()["id"], r.json()["token_paciente"]

    monkeypatch.setattr(
        orientacoes,
        "complete_json",
        lambda *a, **k: ({"itens": [
            {"tipo": "orientacao", "texto_paciente": "Manter losartana 50 mg pela manhã.",
             "segmento": "s1", "evidencia": "manter losartana 50 mg"},
            {"tipo": "orientacao", "texto_paciente": "Medir a pressão arterial 2 vezes por semana.",
             "segmento": "s1", "evidencia": "medir a pressão arterial 2 vezes por semana"},
            {"tipo": "retorno", "texto_paciente": "Retornar na UBS em 30 dias.",
             "segmento": "s1", "evidencia": "retornar na ubs em 30 dias"},
            {"tipo": "sinal_alerta", "texto_paciente": "Ligue 192 se dor no peito.",
             "segmento": "s1", "evidencia": "ligue 192 se dor no peito"},
        ], "pendencias": []}, "mock"),
    )
    r_or = client.post(f"/api/acolhe/{item_id}/orientacoes", headers=h_med, json={
        "participantes_concordam": True,
        "segmentos": [{"id": "s1", "falante": "medico",
                       "texto": "Manter losartana 50 mg, medir a pressão arterial 2 vezes por semana, retornar na UBS em 30 dias e ligue 192 se dor no peito."}],
    })
    rid = r_or.json()["id"]
    texto = r_or.json()["texto_atual"]
    assert client.post(f"/api/orientacoes/{rid}/aprovar", headers=h_med, json={
        "texto": texto, "declaracao": True, "confirmacao_reforcada": True,
    }).status_code == 200
    assert client.post(f"/api/orientacoes/{rid}/enviar", headers=h_med, json={
        "chave_idempotencia": f"env-{item_id}",
    }).status_code == 200
    return item_id, token


def test_monitoramento_longitudinal_pa_estatisticas_e_alerta_protocolo(monkeypatch, tmp_path):
    """Registra série de PA, valida estatísticas determinísticas, escalonamento seguro (≥180/120)
    e ausência de PII na auditoria."""
    monkeypatch.setattr(audit, "LOG", tmp_path / "audit.jsonl")
    client = TestClient(main.app)
    h_med = _headers(client, "medico")
    item_id, token = _criar_caso_concluido(client, h_med, monkeypatch)
    hp = {"X-Episodio": token}

    for valor in ("130x80", "145x90", "165x100"):
        resp = client.post("/api/paciente/medicoes", headers=hp, json={"tipo": "pa", "valor": valor, "observacao": "Em casa com Joaquina Sintetica"})
        assert resp.status_code == 200

    # Leitura crítica (≥180/120 — protocolo aprovado): sobe para prioritário e reabre revisão
    crit = client.post("/api/paciente/medicoes", headers=hp, json={"tipo": "pa", "valor": "185x120"})
    assert crit.status_code == 200
    assert crit.json()["medicao"]["alerta"] == "prioritario"

    stats = client.get(f"/api/acolhe/{item_id}/medicoes", headers=h_med).json()["estatisticas_pa"]
    assert stats["total"] == 4
    assert stats["min_sistolica"] == 130 and stats["max_sistolica"] == 185
    assert stats["tendencia"] == "subindo"
    assert stats["fora_da_faixa"] == 2 and stats["criticas"] == 1

    caso = client.get(f"/api/acolhe/{item_id}", headers=h_med).json()
    assert caso["status"] == "aguardando_revisao"
    assert caso["decisao"]["prioridade"] == "prioritario"
    assert "Joaquina" not in (tmp_path / "audit.jsonl").read_text(encoding="utf-8")
    assert audit.verificar_integridade() is True


def test_plano_cuidado_exige_aprovacao_bloqueia_invencao_e_registra_dificuldade(monkeypatch):
    """Plano só aparece ao paciente após aprovação médica; número inventado por LLM é bloqueado;
    dificuldade do paciente cria tarefa de acompanhamento."""
    client = TestClient(main.app)
    h_med = _headers(client, "medico")
    item_id, token = _criar_caso_concluido(client, h_med, monkeypatch)
    hp = {"X-Episodio": token}

    # LLM tenta inventar dose de 100 mg que não está no texto aprovado -> bloqueado pelo verificador
    monkeypatch.setattr(
        longitudinal,
        "complete_json",
        lambda *a, **k: ({"tarefas": [
            {"categoria": "medicacao", "titulo": "Tomar losartana 100 mg", "evidencia_origem": "Manter losartana 50 mg"},
        ]}, "mock"),
    )
    r_gen = client.post(f"/api/acolhe/{item_id}/plano/gerar", headers=h_med, json={"usar_ia": True})
    assert r_gen.status_code == 200
    plano = r_gen.json()
    assert plano["estado"] == "rascunho"
    assert all("100 mg" not in t["titulo"] for t in plano["tarefas"])
    assert len(plano["tarefas"]) >= 3

    # Antes da aprovação médica, paciente NÃO vê o plano
    assert client.get("/api/paciente/episodio", headers=hp).json()["plano_cuidado"] is None

    # Médico aprova -> paciente vê e marca feito + dificuldade
    assert client.post(f"/api/acolhe/{item_id}/plano/aprovar", headers=h_med).status_code == 200
    ep = client.get("/api/paciente/episodio", headers=hp).json()
    assert ep["plano_cuidado"] is not None
    t1, t2 = ep["plano_cuidado"]["tarefas"][0]["id"], ep["plano_cuidado"]["tarefas"][1]["id"]

    assert client.post(f"/api/paciente/plano/{t1}", headers=hp, json={"status": "feito"}).status_code == 200
    assert client.post(f"/api/paciente/plano/{t2}", headers=hp, json={
        "status": "dificuldade", "dificuldade": "Não tenho aparelho de pressão em casa",
    }).status_code == 200

    resumo = client.get(f"/api/acolhe/{item_id}/resumo-longitudinal", headers=h_med).json()
    assert resumo["plano"]["feitos"] == 1
    assert resumo["plano"]["dificuldades"] == 1
    assert resumo["excecao"]["precisa_revisao"] is True
    assert any(m["codigo"] == "dificuldade_plano" for m in resumo["excecao"]["motivos"])


def test_acompanhamento_por_excecao_coorte_20_pacientes_metricas_carga_e_multi_ubs(monkeypatch):
    """Coorte sintética de 20 pacientes (16 estáveis + 4 exceções reais) + 1 paciente em outra UBS:
    comprova 100% de detecção das exceções, 80% de redução de revisão manual e isolamento multi-UBS."""
    main.FILA.clear()
    client = TestClient(main.app)
    h_centro = _headers(client, "medico", "UBS Demo Centro")
    h_norte = _headers(client, "medico", "UBS Demo Norte")

    casos_centro = []
    for _ in range(20):
        cid, tok = _criar_caso_concluido(client, h_centro, monkeypatch, ubs="UBS Demo Centro")
        casos_centro.append((cid, tok))

    # 1 paciente na UBS Demo Norte com piora (NUNCA pode aparecer na lista da UBS Demo Centro)
    cid_norte, tok_norte = _criar_caso_concluido(client, h_norte, monkeypatch, ubs="UBS Demo Norte")
    client.post("/api/paciente/checkin", headers={"X-Episodio": tok_norte}, json={"resposta": "piorou"})

    # 4 exceções reais na UBS Demo Centro:
    # (1) Piora no check-in
    client.post("/api/paciente/checkin", headers={"X-Episodio": casos_centro[0][1]}, json={"resposta": "piorou"})
    # (2) PA crítica ≥ 180/120
    client.post("/api/paciente/medicoes", headers={"X-Episodio": casos_centro[1][1]}, json={"tipo": "pa", "valor": "182x112"})
    # (3) Check-in atrasado sem resposta
    main.FILA[casos_centro[2][0]]["checkin_agendado"] = {
        "quando": (datetime.now(timezone.utc) - timedelta(hours=2)).isoformat(),
        "nota": "Retorno",
        "por": "medico-demo",
    }
    # (4) Dificuldade no plano de cuidado
    client.post(f"/api/acolhe/{casos_centro[3][0]}/plano/gerar", headers=h_centro)
    ap = client.post(f"/api/acolhe/{casos_centro[3][0]}/plano/aprovar", headers=h_centro).json()
    client.post(f"/api/paciente/plano/{ap['tarefas'][0]['id']}", headers={"X-Episodio": casos_centro[3][1]},
                json={"status": "dificuldade", "dificuldade": "Remédio acabou"})

    # Os outros 16 permanecem estáveis (medição normal + check-in melhorou)
    for cid, tok in casos_centro[4:]:
        client.post("/api/paciente/medicoes", headers={"X-Episodio": tok}, json={"tipo": "pa", "valor": "126x78"})
        client.post("/api/paciente/checkin", headers={"X-Episodio": tok}, json={"resposta": "melhorou"})

    exc = client.get("/api/longitudinal/excecoes", headers=h_centro).json()
    ids_exc = {c["id"] for c in exc["precisam_revisao"]}
    assert ids_exc == {casos_centro[0][0], casos_centro[1][0], casos_centro[2][0], casos_centro[3][0]}
    assert cid_norte not in ids_exc and all(c["id"] != cid_norte for c in exc["estaveis"])
    assert exc["metricas_carga"]["total_pacientes"] == 20
    assert exc["metricas_carga"]["precisam_revisao"] == 4
    assert exc["metricas_carga"]["estaveis"] == 16
    assert exc["metricas_carga"]["reducao_revisao_manual_pct"] == 80.0
