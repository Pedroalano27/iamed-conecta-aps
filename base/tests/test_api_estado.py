"""Estado do caso coerente depois de cada ação (revisão cruzada Codex/Neon, 03/12).

API real em memória, IA e auditoria simuladas: não chama provedor nem grava em disco.
"""
import pytest
from fastapi.testclient import TestClient

from app import main, triagem
from app.llm import LLMIndisponivel

client = TestClient(main.app)
ALARMES = list(main._regras_has()["alarmes"])


def _extrair(_task, texto, _ctx):
    if "FALHA_IA" in texto:
        raise LLMIndisponivel("falha sintética")
    campos = []
    if "190x120" in texto:
        campos.append({"id": "pa_no_texto", "rotulo": "PA no relato", "valor": "190x120", "status": "encontrado",
                       "evidencia": "190x120"})
    return {"campos": campos, "texto": texto, "origem_llm": "teste", "bloqueados": 0}


@pytest.fixture(autouse=True)
def isolar(monkeypatch):
    monkeypatch.setattr(main, "extrair", _extrair)
    monkeypatch.setattr(main, "mascarar", lambda t, **_: (t.replace("Maria", "[NOME]"), []))
    monkeypatch.setattr(main.audit, "registrar", lambda ev, u, d: {"hash": "0" * 16})
    main.FILA.clear()
    tok = client.post("/api/login", json={"perfil": "enfermeiro", "pin": main.sessao._pin()}).json()["token"]
    client.headers.update({"Authorization": f"Bearer {tok}"})


def entrada(**extra):
    data = {"consentimento": True, "alarmes": {a: "nao" for a in ALARMES}, "relato": "", **extra}
    r = client.post("/api/acolhe/entrada", json=data)
    assert r.status_code == 200, r.text
    return r.json()


def test_saude_publica_devolve_apenas_estado_da_api():
    r = TestClient(main.app).get("/api/saude")
    assert r.status_code == 200
    assert r.json() == {"ok": True}


# ---------- PA ----------
def test_ler_pa_pega_a_mais_grave_de_todas_as_fontes():
    assert triagem.ler_pa("120x80", "190x120") == (190, 120)
    assert triagem.ler_pa("minha normal é 120x80, hoje deu 190x110") == (190, 110)


def test_ler_pa_ignora_datas():
    assert triagem.ler_pa("consulta em 18/11") is None
    assert triagem.ler_pa("exame dia 12/08/2026") is None
    assert triagem.ler_pa("deu 18 por 11") == (180, 110)
    assert triagem.ler_pa("hoje 15/9") == (150, 90)


def test_pa_menor_no_formulario_nao_encobre_pa_maior_do_relato():
    r = entrada(pa_referida="120x80", relato="medi agora e deu 190x120", dias_desde_presencial=30)
    assert r["prioridade"] == "prioritario"


def test_corrigir_pa_recalcula_e_nao_sei_mantem_lacuna():
    r = entrada(pa_referida="120x80", dias_desde_presencial=30)
    assert r["prioridade"] == "programado"
    f = client.post(f"/api/acolhe/{r['id']}/fatos", json={"campo": "pa", "acao": "corrigir", "valor": "190x120"}).json()
    assert f["subiu_prioridade"] and f["prioridade"] == "prioritario"
    dec = client.get(f"/api/acolhe/{r['id']}").json()["decisao"]
    assert dec["local"] == "presencial_ubs" and not dec["elegivel_teleconsulta"]

    s = entrada(dias_desde_presencial=30)  # sem PA
    client.post(f"/api/acolhe/{s['id']}/fatos", json={"campo": "pa", "acao": "corrigir", "valor": "nao_sei"})
    lac = [l["campo"] for l in client.get(f"/api/acolhe/{s['id']}").json()["decisao"]["lacunas"]]
    assert "pa" in lac
    assert client.post(f"/api/acolhe/{s['id']}/fatos", json={"campo": "pa", "acao": "corrigir", "valor": "alta"}).status_code == 400


# ---------- alarmes sem resposta / atendimento humano ----------
def test_atendimento_humano_sem_alarmes_respondidos_nao_cai_em_programado():
    r = entrada(alarmes={}, pedido_humano=True)
    assert r["prioridade"] == "prioritario"
    fila = client.get("/api/acolhe/fila").json()[0]
    assert fila["pedido_humano"]
    tarefas = client.get(f"/api/acolhe/{r['id']}").json()["decisao"]["tarefas"]
    assert any("atendimento humano" in t["tarefa"] for t in tarefas)


def test_todos_os_alarmes_nao_continua_programado():
    assert entrada(pa_referida="130x80", dias_desde_presencial=30)["prioridade"] == "programado"


def test_resposta_de_alarme_invalida_e_dias_negativos_sao_recusados():
    ok = entrada(alarmes={**{a: "nao" for a in ALARMES}, "dor_peito": "Sim "})
    assert ok["prioridade"] == "imediato"
    bad = client.post("/api/acolhe/entrada", json={"consentimento": True, "alarmes": {"dor_peito": "talvez"}})
    assert bad.status_code == 422
    neg = client.post("/api/acolhe/entrada", json={"consentimento": True, "dias_desde_presencial": -3})
    assert neg.status_code == 422


# ---------- falha da IA ----------
def test_falha_da_ia_preserva_relato_mascarado_e_sobe():
    r = entrada(relato="Maria: aperto no peito e suor frio FALHA_IA", dias_desde_presencial=30)
    assert r["erro_ia"] and r["prioridade"] == "prioritario"
    item = client.get(f"/api/acolhe/{r['id']}").json()
    assert item["relato_mascarado"] and "[NOME]" in item["relato_mascarado"] and "Maria" not in item["relato_mascarado"]
    assert any(a["tipo"] == "ia_indisponivel" for a in item["decisao"]["avisos"])
    assert client.get("/api/acolhe/fila").json()[0]["ia_indisponivel"]


# ---------- reclassificação e check-in ----------
def test_reclassificar_para_imediato_atualiza_local_e_192():
    r = entrada(pa_referida="130x80", dias_desde_presencial=30)
    client.post(f"/api/acolhe/{r['id']}/barreira", json={"motivo": "trabalho"})
    assert client.get(f"/api/acolhe/{r['id']}").json()["decisao"]["local"] == "teleconsulta"
    m = client.post(f"/api/acolhe/{r['id']}/reclassificar", json={"nova_prioridade": "imediato"}).json()
    assert m["local"] == "samu_upa" and m["ligar_192"] and not m["elegivel_teleconsulta"]
    dec = client.get(f"/api/acolhe/{r['id']}").json()["decisao"]
    assert dec["mensagem_paciente"] == main._regras_has()["mensagens"]["imediato"]


def test_rebaixar_volta_a_ter_local_coerente():
    r = entrada(alarmes={**{a: "nao" for a in ALARMES}, "dor_peito": "sim"}, dias_desde_presencial=30)
    m = client.post(f"/api/acolhe/{r['id']}/reclassificar",
                    json={"nova_prioridade": "programado", "justificativa": "Clique acidental confirmado por telefone"}).json()
    assert m["local"] == "agendamento" and not m["ligar_192"]


def test_fato_novo_nao_desfaz_rebaixamento_justificado():
    r = entrada(pa_referida="170x95", dias_desde_presencial=30)  # no_dia
    client.post(f"/api/acolhe/{r['id']}/reclassificar",
                json={"nova_prioridade": "programado", "justificativa": "PA repetida em casa 130x80, técnica correta"})
    f = client.post(f"/api/acolhe/{r['id']}/fatos", json={"campo": "pa", "acao": "confirmar", "valor": "170x95"}).json()
    assert not f["subiu_prioridade"] and f["prioridade"] == "programado"


def test_checkin_piorou_tira_da_teleconsulta_e_reabre_revisao():
    r = entrada(pa_referida="130x80", dias_desde_presencial=30)
    client.post(f"/api/acolhe/{r['id']}/barreira", json={"motivo": "trabalho"})
    c = client.post(f"/api/acolhe/{r['id']}/checkin", json={"resposta": "piorou", "detalhe": "dor no peito"}).json()
    item = client.get(f"/api/acolhe/{r['id']}").json()
    assert c["prioridade"] == "prioritario" and item["decisao"]["local"] == "presencial_ubs"
    assert item["status"] == "aguardando_revisao" and item["historico"][-1]["detalhe"] == "dor no peito"
    # já revisado como prioritário: piora reabre mesmo assim
    client.post(f"/api/acolhe/{r['id']}/reclassificar", json={"nova_prioridade": "prioritario"})
    client.post(f"/api/acolhe/{r['id']}/checkin", json={"resposta": "piorou"})
    assert client.get(f"/api/acolhe/{r['id']}").json()["status"] == "aguardando_revisao"


def test_checkin_sem_resposta_gera_busca_ativa_e_resposta_invalida_e_recusada():
    r = entrada(dias_desde_presencial=30)
    client.post(f"/api/acolhe/{r['id']}/checkin", json={"resposta": "sem_resposta"})
    tarefas = client.get(f"/api/acolhe/{r['id']}").json()["decisao"]["tarefas"]
    assert any("Busca ativa" in t["tarefa"] for t in tarefas)
    assert client.post(f"/api/acolhe/{r['id']}/checkin", json={"resposta": "piora"}).status_code == 422


def test_gestante_do_relato_bloqueia_teleconsulta_na_barreira():
    r = entrada(alarmes={**{a: "nao" for a in ALARMES}, "gestacao": "sim"}, dias_desde_presencial=30)
    client.post(f"/api/acolhe/{r['id']}/reclassificar",
                json={"nova_prioridade": "programado", "justificativa": "Teste: rebaixado para ver a barreira"})
    b = client.post(f"/api/acolhe/{r['id']}/barreira", json={"motivo": "trabalho"}).json()
    assert b["local"] != "teleconsulta"
