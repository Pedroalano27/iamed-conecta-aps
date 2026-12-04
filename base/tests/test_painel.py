"""Painel da UBS: só números agregados, só para enfermagem/médico, e contagens que batem com o que aconteceu."""
from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient

from app import audit, main, painel, sessao


def _cliente(monkeypatch, tmp_path):
    monkeypatch.setattr(audit, "LOG", tmp_path / "audit.jsonl")
    monkeypatch.setattr(main, "FILA", {})
    monkeypatch.setattr(main, "EPISODIOS", {})
    monkeypatch.setattr(sessao, "SESSOES", {})
    return TestClient(main.app)


def _login(c, perfil):
    r = c.post("/api/login", json={"perfil": perfil, "pin": sessao._pin()})
    return {"Authorization": f"Bearer {r.json()['token']}"}


def test_painel_conta_o_que_aconteceu_sem_dado_pessoal(monkeypatch, tmp_path):
    c = _cliente(monkeypatch, tmp_path)
    alarmes = {a: "nao" for a in main._regras_has()["alarmes"]}
    relato = "Meu nome é Joana Pereira da Silva e o remédio acabou faz 3 dias."
    r1 = c.post("/api/acolhe/entrada", json={"consentimento": True, "alarmes": {**alarmes, "dor_peito": "sim"}})
    r2 = c.post("/api/acolhe/entrada", json={"consentimento": True, "quem_preenche": "acs", "alarmes": alarmes,
                                             "relato": relato, "pa_referida": "130x80", "dias_desde_presencial": 30})
    assert r1.status_code == r2.status_code == 200 and r1.json()["ligar_192"] is True
    enf = _login(c, "enfermeiro")
    assert c.post(f"/api/acolhe/{r2.json()['id']}/reclassificar", json={"nova_prioridade": "prioritario"},
                  headers=enf).status_code == 200

    assert c.get("/api/painel").status_code == 401
    assert c.get("/api/painel", headers=_login(c, "acs")).status_code == 403
    resp = c.get("/api/painel", headers=enf)
    assert resp.status_code == 200
    d = resp.json()
    assert d["acesso"]["acolhimentos"] == 2 and d["acesso"]["com_ajuda"] == 1
    assert d["seguranca"]["orientados_192"] == 1 and d["seguranca"]["auditoria_integra"] is True
    assert d["ia"]["humano_subiu"] == 1 and d["ia"]["humano_baixou_com_justificativa"] == 0
    assert d["equipe"]["casos_com_acao_da_equipe"] == 1 and d["equipe"]["mediana_min_ate_primeira_acao"] is not None
    assert sum(v["casos"] for v in d["equipe"]["espera_por_prioridade"].values()) == d["equipe"]["aguardando_revisao"]
    assert "Joana" not in resp.text and "remédio" not in resp.text  # só contagens


def test_indicadores_ia_subiu_e_espera():
    agora = datetime(2026, 12, 4, 12, 0, tzinfo=timezone.utc)
    criado = (agora - timedelta(minutes=90)).isoformat()

    def caso(cid, prioridade, so_form, status="aguardando_revisao", **extra):
        return {"id": cid, "criado": criado, "quem_preenche": "paciente", "entrada": {}, "status": status,
                "decisao": {"prioridade": prioridade, "tarefas": []}, "decisao_so_formulario": so_form,
                "historico": [], **extra}

    fila = {"a": caso("a", "imediato", "programado"),       # IA achou urgência no relato
            "b": caso("b", "prioritario", "no_dia"),         # IA subiu um degrau
            "c": caso("c", "programado", "programado", status="revisado",
                      historico=[{"checkin": "piorou"}, {"checkin": "sem_resposta"}])}
    registros = [{"evento": "acolhimento", "quando": criado, "dados": {"id": k, "prioridade": v["decisao"]["prioridade"]}}
                 for k, v in fila.items()]
    registros.append({"evento": "conversa_pergunta_fixa_refeita", "quando": agora.isoformat(), "dados": {}})
    d = painel.indicadores(fila, registros, agora)
    assert d["ia"]["ia_subiu_prioridade"] == 2
    assert d["ia"]["imediatos_que_so_o_formulario_nao_veria"] == 1
    assert d["equipe"]["espera_por_prioridade"]["imediato"] == {"casos": 1, "mais_antigo_min": 90.0}
    assert d["continuidade"]["checkins"]["piorou"] == 1 and d["continuidade"]["checkins"]["sem_resposta"] == 1
    assert d["seguranca"]["pergunta_de_alarme_refeita_na_conversa"] == 1


def test_adesao_usa_primeira_aprovacao_e_so_resumos_gerados(monkeypatch):
    inicio = datetime(2026, 12, 4, 12, tzinfo=timezone.utc)
    monkeypatch.setattr(audit, "verificar_integridade", lambda: True)

    def caso(cid, perfil, resumo):
        return {"id": cid, "criado": inicio.isoformat(), "quem_preenche": perfil,
                "entrada": {}, "status": "revisado", "decisao": {"prioridade": "programado"},
                "consulta": {"resumo_medico": resumo} if resumo else None}

    def evento(nome, minuto, rid, **dados):
        return {"evento": nome, "quando": (inicio + timedelta(minutes=minuto)).isoformat(),
                "dados": {"rascunho": rid, **dados}}

    fila = {
        "a": caso("a", "acs", {"origem_llm": "mock", "editado": True}),
        "b": caso("b", "familiar", {"origem_llm": "mock", "editado": False}),
        "c": caso("c", "paciente", {"origem_llm": "manual", "editado": True}),
        "d": caso("d", "paciente", None),
    }
    registros = [
        evento("rascunho_gerado", 1, "r1", episodio="a"),
        evento("rascunho_gerado", 2, "r2", episodio="b", hash="texto-original"),
        evento("rascunho_gerado", 2, "pendente", episodio="c"),
        evento("rascunho_gerado", 2, "alheio", episodio="fora"),
        evento("aprovacao", 4, "alheio", tipo="normal_com_edicao"),
        evento("confirmacao_reforcada_cancelada", 5, "r1"),
        evento("aprovacao", 7, "r1", tipo="reforcada_sem_alteracao"),
        evento("aprovacao", 14, "r2", hash="texto-editado"),
        evento("aprovacao", 25, "r1", tipo="normal_com_edicao"),
    ]

    assert painel.indicadores(fila, registros, inicio + timedelta(minutes=30))["adesao"] == {
        "pct_rascunhos_aprovados_sem_edicao": 50.0,
        "mediana_min_ate_aprovacao": 9.0,
        "pct_resumos_editados": 50.0,
        "acolhimentos_por_perfil": {"paciente": 2, "familiar": 1, "acs": 1},
    }
