"""Painel da UBS: só números agregados, só para enfermagem/médico, e contagens que batem com o que aconteceu."""
from datetime import datetime, timedelta, timezone
import json
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from app import audit, main, painel, sessao, uso_ia


def _cliente(monkeypatch, tmp_path):
    monkeypatch.setattr(audit, "LOG", tmp_path / "audit.jsonl")
    monkeypatch.setattr(main, "FILA", {})
    monkeypatch.setattr(main, "EPISODIOS", {})
    monkeypatch.setattr(sessao, "SESSOES", {})
    return TestClient(main.app)


def _login(c, perfil, **campos):
    r = c.post("/api/login", json={"perfil": perfil, "pin": sessao._pin(), **campos})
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


def test_painel_le_a_cadeia_uma_vez_e_detecta_alteracao_em_outra_ubs(monkeypatch, tmp_path):
    cliente = _cliente(monkeypatch, tmp_path)
    centro = _login(cliente, "enfermeiro")
    _login(cliente, "enfermeiro", ubs="UBS Demo Norte")
    registros = audit.listar()
    registros[-1]["dados"]["perfil"] = "acs"
    audit.LOG.write_text("".join(json.dumps(registro) + "\n" for registro in registros), encoding="utf-8")

    leituras = []
    listar = audit.listar

    def contar_leitura(n):
        leituras.append(n)
        return listar(n)

    monkeypatch.setattr(audit, "listar", contar_leitura)
    painel_ubs = cliente.get("/api/painel", headers=centro).json()
    assert painel_ubs["seguranca"]["auditoria_integra"] is False
    assert len(leituras) == 1

    resultado = cliente.get("/api/auditoria", headers=centro).json()
    assert resultado == {"integro": False, "registros": registros[:1]}
    assert len(leituras) == 2


def test_facilidade_paciente_por_momento_e_ubs(monkeypatch, tmp_path):
    c = _cliente(monkeypatch, tmp_path)
    rota = "/api/paciente/avaliacao"
    acolhimento = {"facilidade": "facil", "momento": "acolhimento"}
    orientacao = {"facilidade": "medio", "momento": "orientacao"}
    centro = _login(c, "medico")
    norte = _login(c, "enfermeiro", ubs="UBS Demo Norte")

    def acolher(**campos):
        entrada = {"consentimento": True, "alarmes": dict.fromkeys(main._regras_has()["alarmes"], "nao"),
                   "dias_desde_presencial": 30}
        retorno = c.post("/api/acolhe/entrada", json={**entrada, **campos}).json()
        return retorno["id"], {"X-Episodio": retorno["token_paciente"]}

    cid, link = acolher()
    _, outro_centro = acolher()
    _, link_norte = acolher(ubs="UBS Demo Norte")
    acolher()  # Caso sem resposta fica fora do denominador.

    for headers in ({}, centro, {"X-Episodio": cid}):
        assert c.post(rota, json=acolhimento, headers=headers).status_code == 401
    for invalido in ({**acolhimento, "texto": "comentário sintético"},
                     {**acolhimento, "facilidade": "ótimo"}, {**acolhimento, "momento": "outro"}):
        assert c.post(rota, json=invalido, headers=link).status_code == 422
    assert c.post(rota, json=orientacao, headers=link).status_code == 409
    assert c.get("/api/paciente/episodio", headers=link).json()["avaliacoes_respondidas"] == []
    assert c.post(rota, json=acolhimento, headers=link).json() == {"ok": True}
    assert c.post(rota, json={**acolhimento, "facilidade": "dificil"}, headers=link).json() == {"ok": True}
    assert c.post(rota, json={**acolhimento, "facilidade": "dificil"}, headers=outro_centro).status_code == 200
    assert c.post(rota, json=acolhimento, headers=link_norte).status_code == 200

    rasc = c.post(f"/api/acolhe/{cid}/orientacoes", headers=centro,
                  json={"participantes_concordam": False, "notas_medico": "Retorne à unidade."}).json()
    url_rasc = f"/api/orientacoes/{rasc['id']}"
    assert c.post(f"{url_rasc}/aprovar", headers=centro, json={
        "texto": "Retorne à unidade. Se tiver dor no peito, ligue 192.", "declaracao": True}).status_code == 200
    assert c.post(rota, json=orientacao, headers=link).status_code == 409
    assert c.post(f"{url_rasc}/enviar", headers=centro, json={"chave_idempotencia": "avaliacao"}).status_code == 200
    assert c.post(rota, json=orientacao, headers=outro_centro).status_code == 409
    assert c.post(rota, json=orientacao, headers=link).status_code == 200
    assert c.get("/api/paciente/episodio", headers=link).json()["avaliacoes_respondidas"] == ["acolhimento", "orientacao"]
    assert "_avaliacoes_paciente" not in c.get(f"/api/acolhe/{cid}", headers=centro).json()

    assert c.get("/api/painel", headers=centro).json()["adesao"]["facilidade_paciente"] == {
        "acolhimento": {"respostas": 2, "pct_facil": 50.0},
        "orientacao": {"respostas": 1, "pct_facil": 0.0},
    }
    assert c.get("/api/painel", headers=norte).json()["adesao"]["facilidade_paciente"] == {
        "acolhimento": {"respostas": 1, "pct_facil": 100.0},
        "orientacao": {"respostas": 0, "pct_facil": None},
    }
    avaliacoes = [r["dados"] for r in audit.listar(100) if r["evento"] == "avaliacao_paciente_recebida"]
    assert avaliacoes == [{"ubs": sessao.UBS_PADRAO}, {"ubs": sessao.UBS_PADRAO},
                          {"ubs": "UBS Demo Norte"}, {"ubs": sessao.UBS_PADRAO}]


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
        "facilidade_paciente": {
            "acolhimento": {"respostas": 0, "pct_facil": None},
            "orientacao": {"respostas": 0, "pct_facil": None},
        },
    }


@pytest.fixture
def uso_sintetico(monkeypatch, tmp_path):
    arquivo = tmp_path / "uso.jsonl"
    quando = datetime(2026, 12, 10, 12, tzinfo=timezone.utc)
    monkeypatch.setenv("ACOLHE_USO_IA", str(arquivo))
    monkeypatch.setenv("ACOLHE_TETO_IA_MES", "")
    monkeypatch.setenv("IA_PRECO_ENTRADA_MTOK", "1")
    monkeypatch.setenv("IA_PRECO_SAIDA_MTOK", "2")
    monkeypatch.setattr(uso_ia, "_agora", lambda: quando)
    monkeypatch.setattr(painel, "date", SimpleNamespace(today=quando.date))
    return arquivo, quando


def test_painel_custo_mensal_por_caminho_projecao_e_teto(monkeypatch, tmp_path, uso_sintetico):
    _, quando = uso_sintetico
    c = _cliente(monkeypatch, tmp_path)
    monkeypatch.setattr(uso_ia, "_agora", lambda: quando.replace(month=11))
    uso_ia.registrar("acolhimento", "provedor-sintetico", "modelo-sintetico", 1_000_000, 0)
    monkeypatch.setattr(uso_ia, "_agora", lambda: quando)
    for etapa in ("acolhimento", "conversa", "ajuda_pergunta"):
        uso_ia.registrar(etapa, "provedor-sintetico", "modelo-sintetico", 1_000_000, 0)
    for etapa in ("orientacoes", "resumo_consulta"):
        uso_ia.registrar(etapa, "provedor-sintetico", "modelo-sintetico", 0, 1_000_000)
    uso_ia.registrar("duvida_orientacao", "provedor-sintetico", "modelo-sintetico", 1_000_000, 1_000_000)
    monkeypatch.setenv("ACOLHE_TETO_IA_MES", "10.00")

    centro = _login(c, "enfermeiro")
    norte = _login(c, "medico", ubs="UBS Demo Norte")
    esperado = {
        "escopo": "instancia",
        "estado": "disponivel",
        "mes": {"referencia": "2026-12", "chamadas": 6, "tokens_entrada": 4_000_000,
                "tokens_saida": 3_000_000, "custo_estimado_reais": "10", "sem_medicao": 0},
        "acolhimento": {"chamadas": 3, "custo_estimado_reais": "3", "sem_medicao": 0},
        "teleconsulta": {"chamadas": 2, "custo_estimado_reais": "4", "sem_medicao": 0},
        "outras_etapas": {"chamadas": 1, "custo_estimado_reais": "3", "sem_medicao": 0},
        "projecao_mes_reais": "31.00",
        "teto_reais": "10.00",
        "teto_atingido": True,
    }
    for equipe in (centro, norte):
        resposta = c.get("/api/painel", headers=equipe)
        assert resposta.status_code == 200
        assert resposta.json()["custo_ia"] == esperado
        assert "provedor-sintetico" not in resposta.text and "modelo-sintetico" not in resposta.text


def test_painel_custo_distingue_mes_vazio_medicao_parcial_e_teto_zero(monkeypatch, tmp_path, uso_sintetico):
    c = _cliente(monkeypatch, tmp_path)
    equipe = _login(c, "enfermeiro")
    custo = c.get("/api/painel", headers=equipe).json()["custo_ia"]
    assert custo["mes"]["chamadas"] == 0
    assert custo["projecao_mes_reais"] is None
    assert custo["teto_reais"] is None and not custo["teto_atingido"]

    uso_ia.registrar("conversa", "provedor-sintetico", "modelo-sintetico", 500_000, None)
    monkeypatch.setenv("ACOLHE_TETO_IA_MES", "0")
    custo = c.get("/api/painel", headers=equipe).json()["custo_ia"]
    assert custo["mes"]["sem_medicao"] == 1
    assert custo["acolhimento"] == {"chamadas": 1, "custo_estimado_reais": "0.5", "sem_medicao": 1}
    assert custo["projecao_mes_reais"] is None
    assert custo["teto_reais"] == "0" and custo["teto_atingido"]


def test_painel_funciona_com_medicao_danificada_ou_desativada(monkeypatch, tmp_path, uso_sintetico):
    arquivo, _ = uso_sintetico
    arquivo.write_text("linha sintética inválida", encoding="utf-8")
    c = _cliente(monkeypatch, tmp_path)
    equipe = _login(c, "enfermeiro")
    resposta = c.get("/api/painel", headers=equipe)
    assert resposta.status_code == 200
    assert resposta.json()["acesso"]["acolhimentos"] == 0
    assert resposta.json()["custo_ia"] == {"escopo": "instancia", "estado": "indisponivel"}
    assert "linha sintética" not in resposta.text

    monkeypatch.setenv("ACOLHE_USO_IA", "0")
    resposta = c.get("/api/painel", headers=equipe)
    assert resposta.status_code == 200
    assert resposta.json()["custo_ia"] == {"escopo": "instancia", "estado": "desativado"}
