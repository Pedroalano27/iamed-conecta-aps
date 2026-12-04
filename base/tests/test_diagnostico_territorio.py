"""Testes do diagnóstico situacional do território no Painel da UBS.

Cobre todos os requisitos mínimos da tarefa:
1. JSON de agregados sem nenhum campo de pessoa, supressão "<5" para células abaixo de 5, e prompt do LLM só com agregados.
2. Número inventado na resposta bloqueia a aprovação e a publicação.
3. Ação sem âncora (indicador_origem ausente ou inválido) é marcada para revisão.
4. Isolamento por UBS: sessão do Norte não vê agregados, rascunho, publicado nem auditoria do Centro.
5. Teto de gasto de IA atingido: o painel devolve apenas números e gráficos, sem texto da IA.
6. Aprovação humana obrigatória antes de publicar, proibição de dose/medicamento individual, controle de perfil,
   integridade da auditoria, contrato de IDs em painel.html e parâmetros Ollama num_ctx/think.
"""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace
from urllib import request as urllib_request

import pytest
from fastapi.testclient import TestClient

from app import audit, diagnostico_territorio as dt, llm, main, painel, sessao, uso_ia

CENTRO = "UBS Demo Centro"
NORTE = "UBS Demo Norte"

CAMPOS_PESSOA_PROIBIDOS = {
    "nome", "nome_social", "cpf", "cns", "nascimento", "idade", "sexo",
    "telefone", "celular", "email", "endereco", "relato", "relato_mascarado",
    "identificacao", "token_paciente", "conversa",
}


@pytest.fixture
def api(monkeypatch, tmp_path):
    monkeypatch.setattr(audit, "LOG", tmp_path / "audit.jsonl")
    monkeypatch.setattr(main, "FILA", {})
    monkeypatch.setattr(main, "EPISODIOS", {})
    monkeypatch.setattr(main.RASC, "db", {})
    monkeypatch.setattr(main.DIAGNOSTICOS, "db", {})
    monkeypatch.setattr(sessao, "SESSOES", {})
    monkeypatch.setenv("LLM_PROVIDER", "mock")
    monkeypatch.setenv("ACOLHE_USO_IA", str(tmp_path / "uso_ia.jsonl"))
    monkeypatch.setenv("ACOLHE_TETO_IA_MES", "")
    return TestClient(main.app)


def _login(cliente: TestClient, perfil: str = "enfermeiro", ubs: str = CENTRO) -> dict:
    r = cliente.post("/api/login", json={"perfil": perfil, "pin": sessao._pin(), "ubs": ubs})
    assert r.status_code == 200
    return {"Authorization": f"Bearer {r.json()['token']}"}


def _acolher(cliente: TestClient, *, ubs: str = CENTRO, nome: str = "Maria Sintética", relato: str = "", **extra) -> dict:
    alarmes = dict.fromkeys(main._regras_has()["alarmes"], "nao")
    corpo = {
        "consentimento": True,
        "ubs": ubs,
        "alarmes": alarmes,
        "relato": relato,
        "dias_desde_presencial": 30,
        "identificacao": {
            "quem_preenche": "paciente",
            "nome": nome,
            "nascimento": "1962-05-10",
            "sexo": "feminino",
            "celular": "62999990001",
            "email": "maria.sintetica@exemplo.invalid",
            "canal": "whatsapp",
        },
        **extra,
    }
    r = cliente.post("/api/acolhe/entrada", json=corpo)
    assert r.status_code == 200, r.text
    return r.json()


def _chaves_recursivas(obj) -> set[str]:
    chaves: set[str] = set()
    if isinstance(obj, dict):
        for k, v in obj.items():
            chaves.add(str(k))
            chaves.update(_chaves_recursivas(v))
    elif isinstance(obj, list):
        for item in obj:
            chaves.update(_chaves_recursivas(item))
    return chaves


def test_1_agregados_sem_dado_pessoal_suprime_menor_que_5_e_prompt_so_agregados(api, monkeypatch):
    # Cria 2 casos no Centro (ambos abaixo de 5 -> devem virar "<5"), com dados pessoais completos.
    c1 = _acolher(api, nome="Joana Fictícia Oliveira", relato="Minha pressão subiu ontem na Rua das Flores 99.")
    c2 = _acolher(api, nome="Carlos Fictício Souza", alarmes={**dict.fromkeys(main._regras_has()["alarmes"], "nao"), "dor_peito": "sim"})
    assert api.post(f"/api/acolhe/{c1['id']}/barreira", headers={"X-Episodio": c1["token_paciente"]},
                    json={"motivo": "transporte"}).status_code == 200
    assert api.post("/api/paciente/avaliacao", headers={"X-Episodio": c1["token_paciente"]},
                    json={"facilidade": "facil", "momento": "acolhimento"}).status_code == 200

    enf = _login(api, "enfermeiro", CENTRO)
    resp = api.get("/api/painel/diagnostico", headers=enf)
    assert resp.status_code == 200
    dados = resp.json()
    ag = dados["agregados"]

    # 1) Nenhum campo de pessoa e nenhum conteúdo pessoal no JSON.
    chaves = _chaves_recursivas(ag)
    assert not (chaves & CAMPOS_PESSOA_PROIBIDOS)
    texto_resp = resp.text
    for termo in ("Joana", "Carlos", "Oliveira", "Souza", "Rua das Flores", "62999990001", "maria.sintetica", c1["id"], c2["id"]):
        assert termo not in texto_resp

    # 2) Células de 1 a 4 aparecem como "<5" (e zero continua 0).
    ac = ag["acolheaps_ubs"]
    assert ac["acolhimentos_total"] == "<5"
    assert ac["orientados_192"] == "<5"
    assert ac["barreiras_acesso"] == "<5"
    assert ac["respostas_facilidade_acolhimento"] == "<5"
    assert ac["facilidade_acolhimento_pct"] == "<5"
    assert ac["orientacoes_publicadas"] == 0

    # 3) Com 5 ou mais casos, mostra a contagem real (>= 5).
    for i in range(4):
        _acolher(api, nome=f"Paciente Sintético {i}")
    ag6 = api.get("/api/painel/diagnostico", headers=enf).json()["agregados"]
    assert ag6["acolheaps_ubs"]["acolhimentos_total"] == 6
    assert ag6["acolheaps_ubs"]["orientados_192"] == "<5"  # ainda só 1 caso 192 -> segue "<5"

    # 4) Captura o prompt enviado ao LLM (mock): apenas agregados, nenhum dado individual.
    capturado = {}

    def capturar_llm(system, user, schema, gravar=False):
        capturado["system"] = system
        capturado["user"] = user
        return {}, "mock"

    monkeypatch.setattr(dt, "complete_json", capturar_llm)
    gerado = api.post("/api/painel/diagnostico/gerar", headers=enf)
    assert gerado.status_code == 200
    assert "user" in capturado
    for termo in ("Joana", "Carlos", "Oliveira", "Souza", "Rua das Flores", "62999990001", c1["id"], c2["id"]):
        assert termo not in capturado["user"]
    assert '"acolhimentos_total": 6' in capturado["user"]
    assert '"orientados_192": "<5"' in capturado["user"]


def test_2_numero_inventado_bloqueia_aprovacao_e_publicacao(api, monkeypatch):
    enf = _login(api, "enfermeiro", CENTRO)

    def mock_com_numero_inventado(system, user, schema, gravar=False):
        return {
            "diagnostico_situacional": "Na UBS Demo Centro, a prevalência estimada subiu para 87,4% com 999 casos críticos.",
            "destaques_chave": ["Meta sugerida de redução em 42%."],
            "acoes_sugeridas": [
                {
                    "eixo": "promocao",
                    "titulo": "Caminhada comunitária",
                    "descricao": "Criar grupos coletivos na área adscrita.",
                    "indicador_origem": "territorio_esus.faixa_etaria_adulta_pct.65_mais",
                    "evidencia_indicador": "Idosos 65+ somam 22,5%.",
                    "publico_alvo": "Idosos da área",
                },
                {
                    "eixo": "prevencao",
                    "titulo": "Busca ativa de PA",
                    "descricao": "Ampliar aferição semestral de PA (C5).",
                    "indicador_origem": "territorio_esus.pa_aferida_semestre_pct",
                    "evidencia_indicador": "PA aferida em 58,0% (meta 70,0%).",
                    "publico_alvo": "Hipertensos da área",
                },
                {
                    "eixo": "cura",
                    "titulo": "Agenda mista",
                    "descricao": "Organizar teleconsulta e presencial na UBS.",
                    "indicador_origem": "territorio_esus.consulta_semestral_has_pct",
                    "evidencia_indicador": "Consulta semestral em 61,5%.",
                    "publico_alvo": "Hipertensos em acompanhamento",
                },
                {
                    "eixo": "reabilitacao",
                    "titulo": "Seguimento pós-AVC",
                    "descricao": "Acompanhar egressos de internação por AVC.",
                    "indicador_origem": "vigilancia_municipio.icsap_has_grupos_2025.cerebrovascular_i63_i69_g45_g46",
                    "evidencia_indicador": "1.200 internações por AVC em 2025.",
                    "publico_alvo": "Egressos hospitalares",
                },
            ],
            "limitacoes": "Dados de território sintéticos para demonstração; vigilância de Goiânia.",
        }, "mock"

    monkeypatch.setattr(dt, "complete_json", mock_com_numero_inventado)
    r = api.post("/api/painel/diagnostico/gerar", headers=enf)
    assert r.status_code == 200
    rascunho = r.json()
    ver = rascunho["verificacao"]
    assert ver["bloqueado"] is True
    assert ver["bloqueado_por_numero"] is True
    assert set(ver["numeros_inventados"]) == {"42", "87.4", "999"}

    # Aprovação é bloqueada enquanto houver número inventado.
    payload = {
        "diagnostico_situacional": rascunho["diagnostico_situacional"],
        "destaques_chave": rascunho["destaques_chave"],
        "acoes_sugeridas": rascunho["acoes_sugeridas"],
        "limitacoes": rascunho["limitacoes"],
        "declaracao": True,
    }
    ap = api.post("/api/painel/diagnostico/aprovar", headers=enf, json=payload)
    assert ap.status_code == 400
    assert "87.4" in ap.text and "999" in ap.text

    # Publicação também é bloqueada.
    pub = api.post("/api/painel/diagnostico/publicar", headers=enf)
    assert pub.status_code == 409

    # Após o gestor corrigir removendo os números inventados, aprova e publica com sucesso.
    payload["diagnostico_situacional"] = "Na UBS Demo Centro, a PA aferida (C5) está em 58,0% contra meta de 70,0%."
    payload["destaques_chave"] = ["Diferença de 12,0 pontos percentuais até a meta de 70,0%."]
    ap_ok = api.post("/api/painel/diagnostico/aprovar", headers=enf, json=payload)
    assert ap_ok.status_code == 200
    assert ap_ok.json()["estado"] == "aprovado"
    pub_ok = api.post("/api/painel/diagnostico/publicar", headers=enf)
    assert pub_ok.status_code == 200
    assert pub_ok.json()["ubs"] == CENTRO


def test_3_acao_sem_ancora_marcada_para_revisao(api, monkeypatch):
    enf = _login(api, "enfermeiro", CENTRO)

    def mock_sem_ancora(system, user, schema, gravar=False):
        return {
            "diagnostico_situacional": "UBS Demo Centro com 58,0% de PA aferida no semestre (meta 70,0%).",
            "destaques_chave": ["Cobertura de ACS em 82,0%."],
            "acoes_sugeridas": [
                {
                    "eixo": "promocao",
                    "titulo": "Ação sem indicador",
                    "descricao": "Ação genérica sem indicador de origem informado.",
                    "indicador_origem": "",
                    "evidencia_indicador": "Sem evidência.",
                    "publico_alvo": "População adulta",
                },
                {
                    "eixo": "prevencao",
                    "titulo": "Ação com indicador inexistente",
                    "descricao": "Ação apontando para chave inventada.",
                    "indicador_origem": "indicador_inventado.que_nao_existe",
                    "evidencia_indicador": "58,0%.",
                    "publico_alvo": "Hipertensos",
                },
                {
                    "eixo": "cura",
                    "titulo": "Ação ancorada",
                    "descricao": "Organizar agenda de hipertensão na UBS.",
                    "indicador_origem": "territorio_esus.consulta_semestral_has_pct",
                    "evidencia_indicador": "Consulta semestral em 61,5%.",
                    "publico_alvo": "Hipertensos cadastrados",
                },
            ],
            "limitacoes": "Dados sintéticos de território para demonstração.",
        }, "mock"

    monkeypatch.setattr(dt, "complete_json", mock_sem_ancora)
    rasc = api.post("/api/painel/diagnostico/gerar", headers=enf).json()
    acoes = rasc["acoes_sugeridas"]
    assert acoes[0]["status"] == "revisar"
    assert acoes[1]["status"] == "revisar"
    assert acoes[2]["status"] == "ok"
    assert rasc["verificacao"]["acoes_sem_ancora"] == ["a1", "a2"]
    assert rasc["verificacao"]["bloqueado"] is True

    # Não deixa aprovar enquanto houver ação sem âncora.
    resp = api.post("/api/painel/diagnostico/aprovar", headers=enf, json={
        "diagnostico_situacional": rasc["diagnostico_situacional"],
        "destaques_chave": rasc["destaques_chave"],
        "acoes_sugeridas": acoes,
        "limitacoes": rasc["limitacoes"],
        "declaracao": True,
    })
    assert resp.status_code == 400
    assert "indicador de origem" in resp.text


def test_4_isolamento_multi_ubs_norte_nao_ve_diagnostico_do_centro(api):
    centro = _login(api, "medico", CENTRO)
    norte = _login(api, "enfermeiro", NORTE)

    # Centro gera, aprova e publica seu diagnóstico.
    rasc_c = api.post("/api/painel/diagnostico/gerar", headers=centro).json()
    assert rasc_c["verificacao"]["bloqueado"] is False
    ap_c = api.post("/api/painel/diagnostico/aprovar", headers=centro, json={
        "diagnostico_situacional": rasc_c["diagnostico_situacional"],
        "destaques_chave": rasc_c["destaques_chave"],
        "acoes_sugeridas": rasc_c["acoes_sugeridas"],
        "limitacoes": rasc_c["limitacoes"],
        "declaracao": True,
    })
    assert ap_c.status_code == 200
    pub_c = api.post("/api/painel/diagnostico/publicar", headers=centro)
    assert pub_c.status_code == 200

    # Sessão do Norte NÃO vê rascunho, publicado nem território do Centro.
    resp_norte = api.get("/api/painel/diagnostico", headers=norte)
    assert resp_norte.status_code == 200
    dn = resp_norte.json()
    assert dn["ubs"] == NORTE
    assert dn["agregados"]["territorio_esus"]["ubs"] == NORTE
    assert dn["agregados"]["territorio_esus"]["pa_aferida_semestre_pct"] == 41.5
    assert dn["rascunho"] is None
    assert dn["publicado"] is None
    assert CENTRO not in resp_norte.text

    # Auditoria do Norte também não vê os eventos de diagnóstico do Centro.
    aud_norte = api.get("/api/auditoria", headers=norte).json()
    assert aud_norte["integro"] is True
    assert not any(r["evento"].startswith("diagnostico_territorio") for r in aud_norte["registros"])

    # Auditoria do Centro registra geração, aprovação e publicação, sem texto clínico.
    aud_centro = api.get("/api/auditoria", headers=centro).json()
    assert aud_centro["integro"] is True
    eventos_c = [r["evento"] for r in aud_centro["registros"]]
    assert "diagnostico_territorio_gerado" in eventos_c
    assert "diagnostico_territorio_aprovado" in eventos_c
    assert "diagnostico_territorio_publicado" in eventos_c
    assert "Grupos territoriais" not in json.dumps(aud_centro, ensure_ascii=False)


def test_5_teto_de_gasto_atingido_mostra_so_numeros_e_bloqueia_ia(api, monkeypatch, tmp_path):
    arquivo_uso = tmp_path / "uso_teto.jsonl"
    quando = datetime(2026, 12, 10, 12, tzinfo=timezone.utc)
    monkeypatch.setenv("ACOLHE_USO_IA", str(arquivo_uso))
    monkeypatch.setenv("IA_PRECO_ENTRADA_MTOK", "1")
    monkeypatch.setenv("IA_PRECO_SAIDA_MTOK", "1")
    monkeypatch.setattr(uso_ia, "_agora", lambda: quando)
    monkeypatch.setattr(painel, "date", SimpleNamespace(today=quando.date))

    uso_ia.registrar("acolhimento", "maritaca", "S5-br-sp", 5_000_000, 0)  # R$ 5,00
    monkeypatch.setenv("ACOLHE_TETO_IA_MES", "5.00")

    enf = _login(api, "enfermeiro", CENTRO)
    resp = api.get("/api/painel/diagnostico", headers=enf)
    assert resp.status_code == 200
    d = resp.json()
    assert d["custo_ia"]["teto_atingido"] is True
    assert d["modo_somente_numeros"] is True
    assert d["ia_disponivel"] is False
    assert d["rascunho"] is None
    assert d["publicado"] is None
    # Os números e gráficos continuam completos.
    assert d["agregados"]["territorio_esus"]["populacao_adscrita"] == 12400
    assert len(d["graficos"]["icsap_por_grupo_2025"]["itens"]) == 4
    assert len(d["graficos"]["icsap_por_ano"]["itens"]) == 4

    # Tentar gerar com teto atingido devolve 503 sem chamar o LLM.
    monkeypatch.setattr(dt, "complete_json", lambda *a, **kw: pytest.fail("LLM não pode ser chamado com teto atingido"))
    ger = api.post("/api/painel/diagnostico/gerar", headers=enf)
    assert ger.status_code == 503
    assert "Teto mensal de IA atingido" in ger.text


def test_dose_ou_remedio_individual_bloqueia_e_acesso_restrito_a_clinico(api):
    assert api.get("/api/painel/diagnostico").status_code == 401
    assert api.get("/api/painel/diagnostico", headers=_login(api, "acs")).status_code == 403
    assert api.post("/api/painel/diagnostico/gerar", headers=_login(api, "acs")).status_code == 403

    enf = _login(api, "enfermeiro", CENTRO)
    rasc = api.post("/api/painel/diagnostico/gerar", headers=enf).json()
    # Injetar medicamento individual / dose bloqueia aprovação.
    resp_dose = api.post("/api/painel/diagnostico/aprovar", headers=enf, json={
        "diagnostico_situacional": rasc["diagnostico_situacional"] + " Iniciar losartana 50 mg ao dia.",
        "destaques_chave": rasc["destaques_chave"],
        "acoes_sugeridas": rasc["acoes_sugeridas"],
        "limitacoes": rasc["limitacoes"],
        "declaracao": True,
    })
    assert resp_dose.status_code == 400
    assert "proibido" in resp_dose.text.lower() or "medicamento" in resp_dose.text.lower()

    # Sem declaração de revisão também bloqueia.
    resp_sem_decl = api.post("/api/painel/diagnostico/aprovar", headers=enf, json={
        "diagnostico_situacional": rasc["diagnostico_situacional"],
        "destaques_chave": rasc["destaques_chave"],
        "acoes_sugeridas": rasc["acoes_sugeridas"],
        "limitacoes": rasc["limitacoes"],
        "declaracao": False,
    })
    assert resp_sem_decl.status_code == 400

    # Edição após aprovação invalida a aprovação e bloqueia publicação.
    assert api.post("/api/painel/diagnostico/aprovar", headers=enf, json={
        "diagnostico_situacional": rasc["diagnostico_situacional"],
        "destaques_chave": rasc["destaques_chave"],
        "acoes_sugeridas": rasc["acoes_sugeridas"],
        "limitacoes": rasc["limitacoes"],
        "declaracao": True,
    }).status_code == 200
    salvo = api.post("/api/painel/diagnostico/salvar", headers=enf, json={
        "diagnostico_situacional": rasc["diagnostico_situacional"] + " Revisão do gestor.",
        "destaques_chave": rasc["destaques_chave"],
        "acoes_sugeridas": rasc["acoes_sugeridas"],
        "limitacoes": rasc["limitacoes"],
    }).json()
    assert salvo["aprovacao"] is None
    assert api.post("/api/painel/diagnostico/publicar", headers=enf).status_code == 409


def test_contrato_html_painel_preserva_ids_e_novos_comecam_com_diag():
    html = (Path(__file__).resolve().parents[1] / "web" / "acolhe" / "painel.html").read_text(encoding="utf-8")
    ids = re.findall(r'\bid="([^"]+)"', html)
    assert len(ids) == len(set(ids))
    originais = {
        "cabecalho", "conteudo", "painel-atualizar", "painel-mensagem", "painel-periodo",
        "painel-estado", "painel-conteudo", "painel-acesso-titulo", "painel-acesso",
        "painel-equipe-titulo", "painel-equipe", "painel-espera", "painel-seguranca-titulo",
        "painel-seguranca", "painel-ia-titulo", "painel-ia", "painel-tele-titulo",
        "painel-tele", "painel-continuidade-titulo", "painel-continuidade",
    }
    assert originais.issubset(set(ids))
    novos = set(ids) - originais
    assert novos and all(i.startswith("diag-") for i in novos)
    assert "dados de território sintéticos para demonstração" in html.lower()
    assert 'id="diag-declaracao" type="checkbox">' in html


def test_ollama_suporta_num_ctx_e_think_desligado(monkeypatch, tmp_path):
    monkeypatch.setenv("LLM_PROVIDER", "ollama")
    monkeypatch.setenv("LLM_MODEL", "medgemma2:e4b-q4_K_M")
    monkeypatch.setenv("OLLAMA_NUM_CTX", "16384")
    monkeypatch.setenv("OLLAMA_THINK", "0")
    monkeypatch.setenv("ACOLHE_USO_IA", str(tmp_path / "uso.jsonl"))
    monkeypatch.setenv("ACOLHE_TETO_IA_MES", "")

    enviado = {}

    def fake_urlopen(req, timeout=300):
        enviado["body"] = json.loads(req.data.decode("utf-8"))
        return BytesIO(json.dumps({
            "message": {"content": '{"ok": true}'},
            "prompt_eval_count": 100,
            "eval_count": 20,
        }).encode("utf-8"))

    monkeypatch.setattr(urllib_request, "urlopen", fake_urlopen)
    dados, origem = llm.complete_json("sistema", "usuario", {"type": "object"})
    assert dados == {"ok": True} and origem == "ao_vivo"
    assert enviado["body"]["options"]["num_ctx"] == 16384
    assert enviado["body"]["think"] is False


def test_verificador_numeros_pontuacao_milhar_extenso_e_cids():
    ag = dt.montar_agregados(CENTRO, {}, [])
    # Números legítimos (milhar BR, decimal BR, CIDs, C5, <5, ressalva 100%, código IBGE) não geram falso positivo.
    acoes_ok = [
        {
            "eixo": "promocao",
            "titulo": "Promoção para idosos 65+",
            "descricao": "Ações coletivas para faixa 65+ (22,5%) e redução de complicações I20, I50, I63 e J81.",
            "indicador_origem": "territorio_esus.faixa_etaria_adulta_pct.65_mais",
            "evidencia_indicador": "22,5% de idosos e 68,6% de HAS no Vigitel 2023.",
            "publico_alvo": "Idosos 65+ anos",
        }
    ]
    _, ver_ok = dt.verificar_diagnostico(
        ag,
        "Em 2025 foram 4.969 internações (R$ 18,2 milhões) e PA aferida C5 em 58,0% (meta 70,0%). Células de 1 a 4 aparecem como <5.",
        ["Angina I20 teve 2.641 internações em Goiânia (IBGE 520870)."],
        acoes_ok,
        "ICSAP não significa 100% evitável. Dados sintéticos de território e dados municipais de 2023 a 2026.",
    )
    assert ver_ok["numeros_inventados"] == []
    assert ver_ok["bloqueado"] is False

    # Números inventados com ponto final, milhar e por extenso quantificado são pegos (180 não existe no Centro).
    _, ver_inv = dt.verificar_diagnostico(
        ag,
        "A taxa chegou a 87. Foram 5.555 internações, retorno em 180 dias e trinta e sete casos extras.",
        [],
        acoes_ok,
        "Dados sintéticos.",
    )
    assert ver_inv["bloqueado_por_numero"] is True
    assert {"87", "5555", "180", "37"}.issubset(set(ver_inv["numeros_inventados"]))


def test_persistencia_sqlite_preserva_diagnostico_publicado_por_ubs(monkeypatch, tmp_path):
    monkeypatch.setenv("ACOLHE_DB", str(tmp_path / "diag.db"))
    monkeypatch.setenv("LLM_PROVIDER", "mock")
    monkeypatch.setenv("ACOLHE_USO_IA", str(tmp_path / "uso.jsonl"))
    monkeypatch.setenv("ACOLHE_TETO_IA_MES", "")
    monkeypatch.setattr(audit, "LOG", tmp_path / "audit.jsonl")
    monkeypatch.setattr(main, "FILA", {})
    monkeypatch.setattr(main, "EPISODIOS", {})
    monkeypatch.setattr(main.RASC, "db", {})
    monkeypatch.setattr(main.DIAGNOSTICOS, "db", {})
    monkeypatch.setattr(sessao, "SESSOES", {})

    with TestClient(main.app) as c1:
        centro = _login(c1, "enfermeiro", CENTRO)
        rasc = c1.post("/api/painel/diagnostico/gerar", headers=centro).json()
        assert c1.post("/api/painel/diagnostico/aprovar", headers=centro, json={
            "diagnostico_situacional": rasc["diagnostico_situacional"],
            "destaques_chave": rasc["destaques_chave"],
            "acoes_sugeridas": rasc["acoes_sugeridas"],
            "limitacoes": rasc["limitacoes"],
            "declaracao": True,
        }).status_code == 200
        pub = c1.post("/api/painel/diagnostico/publicar", headers=centro).json()

    with TestClient(main.app) as c2:
        norte = _login(c2, "enfermeiro", NORTE)
        estado_c = c2.get("/api/painel/diagnostico", headers=centro).json()
        estado_n = c2.get("/api/painel/diagnostico", headers=norte).json()
        assert estado_c["publicado"]["hash"] == pub["hash"]
        assert estado_n["publicado"] is None


def test_eval_run_diagnostico_mock_sem_custo_e_trava_teto(tmp_path):
    from eval import run_diagnostico

    saida = tmp_path / "diag_mock.json"
    codigo = run_diagnostico.main(["--provedor", "mock", "--saida", str(saida)])
    assert codigo == 0
    dados = json.loads(saida.read_text(encoding="utf-8"))
    res = dados["resumo"]
    assert res["json_valido"] == "3/3"
    assert res["numeros_inventados_total"] == 0
    assert res["acoes_sem_ancora_total"] == 0
    assert res["cobertura_4_eixos_n"] == 3
    assert res["custo_reais"] == "0.00"
    with pytest.raises(ValueError):
        run_diagnostico.rodar_avaliacao(provedor="mock", teto_reais=run_diagnostico.Decimal("5.01"))


