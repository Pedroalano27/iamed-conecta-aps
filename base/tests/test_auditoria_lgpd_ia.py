"""Testes da auditoria contínua de LGPD e decisões da IA (branch auditoria/lgpd-ia-eduardo).

Todos os dados usados aqui são 100% sintéticos. Nenhuma chamada real de LLM é feita.
"""
from __future__ import annotations

from fastapi.testclient import TestClient

from app import main, orientacoes


def _headers_medico(client: TestClient) -> dict[str, str]:
    r = client.post("/api/login", json={"perfil": "medico", "pin": "2026", "ubs": "UBS Demo Centro"})
    assert r.status_code == 200
    return {"Authorization": f"Bearer {r.json()['token']}"}


def test_orientacoes_oculta_identificacao_declarada_antes_do_llm(monkeypatch):
    """Achado 1.1 (Classe A): POST /api/acolhe/{id}/orientacoes deve apagar nome, celular e e-mail
    declarados na identificação antes de enviar transcrição/notas ao LLM, mesmo com NER desligado."""
    client = TestClient(main.app)
    h = _headers_medico(client)

    entrada = client.post("/api/acolhe/entrada", json={
        "consentimento": True,
        "ubs": "UBS Demo Centro",
        "alarmes": {"dor_peito": "nao", "falta_ar": "nao", "deficit_neurologico": "nao",
                    "alteracao_visual": "nao", "desmaio_confusao": "nao"},
        "pa_referida": "130x80",
        "dias_desde_presencial": 30,
        "relato": "Quero renovar receita.",
        "identificacao": {
            "nome": "Zuleide Quaresma Sintetica",
            "nascimento": "1958-03-15",
            "sexo": "feminino",
            "celular": "(62) 99123-4567",
            "email": "zuleide.sintetica@exemplo.invalid",
            "canal": "whatsapp",
            "quem_preenche": "paciente",
        },
    })
    assert entrada.status_code == 200
    item_id = entrada.json()["id"]

    enviados: list[str] = []

    def fake_complete(system: str, user: str, schema: dict, gravar: bool = True):
        enviados.append(f"{system}\n{user}")
        return {"itens": [], "pendencias": []}, "mock"

    monkeypatch.setattr(orientacoes, "complete_json", fake_complete)

    resp = client.post(
        f"/api/acolhe/{item_id}/orientacoes",
        headers=h,
        json={
            "participantes_concordam": True,
            "segmentos": [
                {
                    "id": "s1",
                    "falante": "medico",
                    "texto": "Dona Zuleide Quaresma Sintetica, pode manter losartana 50 mg. Se precisar ligue ou avise.",
                }
            ],
            "notas_medico": "Paciente Zuleide Quaresma Sintetica, contato (62) 99123-4567, email zuleide.sintetica@exemplo.invalid.",
        },
    )
    assert resp.status_code == 200
    assert enviados, "complete_json deveria ter sido chamado"
    prompt = enviados[0]
    assert "Zuleide" not in prompt
    assert "Quaresma" not in prompt
    assert "Sintetica" not in prompt
    assert "99123" not in prompt
    assert "zuleide.sintetica@exemplo.invalid" not in prompt


def test_ocultar_identificacao_mascara_data_de_nascimento_declarada():
    """Achado 1.2 (Classe A): data de nascimento declarada na identificação não pode chegar ao LLM."""
    from datetime import date
    from app import identificacao

    ident = identificacao.Identificacao(
        nome="Zuleide Quaresma Sintetica",
        nascimento=date(1958, 3, 15),
        sexo="feminino",
        celular="(62) 99123-4567",
        email="zuleide.sintetica@exemplo.invalid",
        canal="whatsapp",
    )
    t = identificacao.termos(ident)
    relato = "Nasci em 15/03/1958 (também anotado 1958-03-15 e 15.03.1958), minha PA deu 150x90 hoje."
    oculto = identificacao.ocultar(relato, t)
    assert "15/03/1958" not in oculto
    assert "1958-03-15" not in oculto
    assert "15.03.1958" not in oculto
    assert "150x90" in oculto


def test_pii_mascara_nascimento_contextual_e_telefone_variacoes():
    """Achados 1.2 e 1.3 (Classe A): camada regex do pii.py deve mascarar data de nascimento contextual
    endereço formal e variações de telefone (+55 e espaço após o 9), preservando dados clínicos."""
    from app.pii import mascarar

    texto = (
        "Moro na Rua das Flores, 123, Qd. 4, Lt. 8, CEP 74000-000. "
        "Nascida em 15/03/1958, CPF 123.456.789-00, CNS 700001234567890, "
        "tel +55 (62) 9 9123-4567, email teste.sintetico@exemplo.invalid. "
        "Medi PA 160x100 no dia 12 05 2024 e tomo losartana 50 mg."
    )
    mascarado, _ = mascarar(texto)
    assert "Rua das Flores" not in mascarado
    assert "123" not in mascarado
    assert "74000-000" not in mascarado
    assert "15/03/1958" not in mascarado
    assert "123.456.789-00" not in mascarado
    assert "700001234567890" not in mascarado
    assert "+55" not in mascarado
    assert "9123" not in mascarado
    assert "teste.sintetico@exemplo.invalid" not in mascarado
    # Dados clínicos preservados
    assert "160x100" in mascarado
    assert "12 05 2024" in mascarado
    assert "50 mg" in mascarado


def test_todos_fluxos_llm_bloqueiam_pii_sintetico_completo(monkeypatch):
    """Item 1 completo: testa relato sintético cheio de PII em extração, conversa,
    orientações, resumo da teleconsulta e tira-dúvidas."""
    from datetime import date
    from app import conversa, extract, identificacao, resumo_consulta

    ident = identificacao.Identificacao(
        nome="Claudinei Barreto Sintetico",
        nascimento=date(1961, 7, 22),
        sexo="masculino",
        celular="(62) 99876-5432",
        email="claudinei.sintetico@exemplo.invalid",
        canal="email",
    )
    t_ident = identificacao.termos(ident)
    texto_pii = (
        "Sou Claudinei Barreto Sintetico, nascido em 22/07/1961, CPF 987.654.321-11, "
        "CNS 700009876543210, moro na Av. Brasil, 450, Qd. 7, Lt. 2, "
        "tel +55 (62) 9 9876-5432, email claudinei.sintetico@exemplo.invalid. "
        "Minha PA deu 150x90 e tomo losartana 50 mg."
    )
    proibidos = [
        "Claudinei", "Barreto", "Sintetico", "22/07/1961",
        "987.654.321-11", "700009876543210", "Av. Brasil", "9876", "5432",
        "claudinei.sintetico@exemplo.invalid",
    ]

    capturados: list[tuple[str, str]] = []

    def capturar(etapa_nome: str, retorno: dict):
        def _fake(system: str, user: str, schema: dict, gravar: bool = True):
            capturados.append((etapa_nome, f"{system}\n{user}"))
            return retorno, "mock"
        return _fake

    monkeypatch.setattr(extract, "complete_json", capturar("extracao", {}))
    monkeypatch.setattr(conversa, "complete_json", capturar("conversa", {"resposta": "Entendi.", "sugestoes": [], "possivel_alarme": [], "pronto": False}))
    monkeypatch.setattr(orientacoes, "complete_json", capturar("orientacoes", {"itens": [], "pendencias": []}))
    monkeypatch.setattr(resumo_consulta, "complete_json", capturar("resumo_consulta", {"motivo": [], "pontos": [], "decisoes": [], "pendencias": []}))

    # 1. Extração
    extract.extrair(main.load_task(main.LINHA_ATIVA.caminho_extracao), identificacao.ocultar(texto_pii, t_ident))
    # 2. Conversa (acolhimento guiado)
    conversa.turno_acolhimento(
        main.LINHA_ATIVA.carregar_regras(),
        [{"papel": "pessoa", "texto": texto_pii}],
        {}, "paciente", [], ocultar=t_ident,
    )
    # 3. Orientações
    seg = [{"id": "s1", "falante": "medico", "texto": identificacao.ocultar(texto_pii, t_ident)}]
    orientacoes.gerar(seg, identificacao.ocultar(texto_pii, t_ident))
    # 4. Resumo da teleconsulta
    resumo_consulta.gerar(seg, identificacao.ocultar(texto_pii, t_ident))
    # 5. Tira-dúvidas sobre orientação aprovada
    monkeypatch.setattr(conversa, "complete_json", capturar("duvida", {"resposta": "Tome conforme orientado.", "trecho_usado": "losartana 50 mg", "fora_do_texto": False}))
    conversa.duvida_orientacao(
        main.LINHA_ATIVA.carregar_regras(),
        "Orientações: manter losartana 50 mg. Ligue 192 se dor no peito.",
        [{"papel": "pessoa", "texto": texto_pii}],
        texto_pii,
        ocultar=t_ident,
    )

    assert len(capturados) == 5
    for etapa_nome, prompt in capturados:
        for segredo in proibidos:
            assert segredo not in prompt, f"{segredo!r} vazou na etapa {etapa_nome}"


def test_reclassificacao_oculta_nome_declarado_na_auditoria(monkeypatch, tmp_path):
    """Achado 2.1 (Classe A): justificativa de reclassificação não pode vazar nome declarado para audit.jsonl."""
    from app import audit

    log_tmp = tmp_path / "audit.jsonl"
    monkeypatch.setattr(audit, "LOG", log_tmp)
    client = TestClient(main.app)
    r_login = client.post("/api/login", json={"perfil": "enfermeiro", "pin": "2026", "ubs": "UBS Demo Centro"})
    h = {"Authorization": f"Bearer {r_login.json()['token']}"}

    entrada = client.post("/api/acolhe/entrada", json={
        "consentimento": True,
        "ubs": "UBS Demo Centro",
        "alarmes": {"dor_peito": "sim", "falta_ar": "nao", "deficit_neurologico": "nao",
                    "alteracao_visual": "nao", "desmaio_confusao": "nao"},
        "relato": "",
        "identificacao": {
            "nome": "Bartolomeu Figueredo Sintetico",
            "nascimento": "1955-08-10",
            "sexo": "masculino",
            "celular": "(62) 99222-3333",
            "canal": "whatsapp",
            "quem_preenche": "paciente",
        },
    })
    assert entrada.status_code == 200
    item_id = entrada.json()["id"]

    reclass = client.post(
        f"/api/acolhe/{item_id}/reclassificar",
        headers=h,
        json={
            "nova_prioridade": "prioritario",
            "justificativa": "Paciente Bartolomeu Figueredo Sintetico (nascido em 10/08/1955) marcou errado ao telefone.",
        },
    )
    assert reclass.status_code == 200
    conteudo_audit = log_tmp.read_text(encoding="utf-8")
    assert "Bartolomeu" not in conteudo_audit
    assert "Figueredo" not in conteudo_audit
    assert "10/08/1955" not in conteudo_audit
    assert audit.verificar_integridade() is True


def test_resumo_consulta_registra_etapa_no_uso_ia(monkeypatch):
    """Achado 2.3 (Classe B): resumo_consulta.gerar deve marcar etapa('resumo_consulta') para uso_ia."""
    from app import resumo_consulta, uso_ia

    etapas_vistas: list[str] = []

    def fake_complete(system: str, user: str, schema: dict, gravar: bool = True):
        etapas_vistas.append(uso_ia.etapa_atual())
        return {"motivo": [], "pontos": [], "decisoes": [], "pendencias": []}, "mock"

    monkeypatch.setattr(resumo_consulta, "complete_json", fake_complete)
    resumo_consulta.gerar([{"id": "s1", "falante": "medico", "texto": "Manter losartana 50 mg."}])
    assert etapas_vistas == ["resumo_consulta"]


def test_descartar_trechos_tambem_descarta_segmentos_da_consulta_webrtc(monkeypatch):
    """Achado 3.1 (Classe A): POST /api/orientacoes/{rid}/descartar-trechos deve limpar
    também item['consulta']['segmentos'] e evidências do resumo médico."""
    client = TestClient(main.app)
    h = _headers_medico(client)

    entrada = client.post("/api/acolhe/entrada", json={
        "consentimento": True,
        "ubs": "UBS Demo Centro",
        "alarmes": {"dor_peito": "nao", "falta_ar": "nao", "deficit_neurologico": "nao",
                    "alteracao_visual": "nao", "desmaio_confusao": "nao"},
        "pa_referida": "130x80",
        "dias_desde_presencial": 30,
        "relato": "Renovar receita.",
    })
    item_id = entrada.json()["id"]

    monkeypatch.setattr(
        orientacoes,
        "complete_json",
        lambda *a, **k: ({"itens": [{"tipo": "orientacao", "texto_paciente": "Manter losartana 50 mg.",
                                     "segmento": "s1", "evidencia": "manter losartana 50 mg"}],
                          "pendencias": []}, "mock"),
    )
    r_orient = client.post(
        f"/api/acolhe/{item_id}/orientacoes",
        headers=h,
        json={
            "participantes_concordam": True,
            "segmentos": [{"id": "s1", "falante": "medico", "texto": "Vamos manter losartana 50 mg."}],
        },
    )
    assert r_orient.status_code == 200
    rid = r_orient.json()["id"]

    # Simula a estrutura criada pelo pipeline WebRTC (videochamada.py:593)
    main.FILA[item_id]["consulta"] = {
        "orientacoes_id": rid,
        "segmentos": [{"id": "s1", "falante": "medico", "texto": "Fala integral temporária da consulta."}],
        "resumo_medico": {
            "motivo": [{"id": "m1", "texto": "Renovação", "evidencia": "Fala integral"}],
            "pontos": [],
            "decisoes": [],
            "pendencias": [{"id": "pd1", "texto": "Checar", "evidencia": "Fala integral"}],
        },
    }

    r_desc = client.post(f"/api/orientacoes/{rid}/descartar-trechos", headers=h)
    assert r_desc.status_code == 200
    consulta = main.FILA[item_id]["consulta"]
    assert consulta["segmentos"] == []
    assert consulta["resumo_medico"]["motivo"][0]["evidencia"] is None
    assert consulta["resumo_medico"]["pendencias"][0]["evidencia"] is None


def test_login_limita_tentativas_de_pin_incorreto():
    """Achado 4.1 (Classe A): POST /api/login deve bloquear força bruta de PIN após limite de falhas."""
    from app import sessao

    if hasattr(sessao, "limpar_tentativas"):
        sessao.limpar_tentativas()
    client = TestClient(main.app)
    for _ in range(5):
        r = client.post("/api/login", json={"perfil": "medico", "pin": "0000", "ubs": "UBS Demo Centro"})
        assert r.status_code == 401
    bloqueado = client.post("/api/login", json={"perfil": "medico", "pin": "0000", "ubs": "UBS Demo Centro"})
    assert bloqueado.status_code == 429
    assert "Retry-After" in bloqueado.headers
    if hasattr(sessao, "limpar_tentativas"):
        sessao.limpar_tentativas()


def test_multi_ubs_ignora_parametro_ubs_na_query():
    """Item 4 (verificação): forçar ?ubs=UBS Demo Norte na query não vaza casos de outra UBS."""
    client = TestClient(main.app)
    h_centro = _headers_medico(client)
    e_norte = client.post("/api/acolhe/entrada", json={
        "consentimento": True,
        "ubs": "UBS Demo Norte",
        "alarmes": {"dor_peito": "nao", "falta_ar": "nao", "deficit_neurologico": "nao",
                    "alteracao_visual": "nao", "desmaio_confusao": "nao"},
        "relato": "Caso exclusivo da Norte.",
    })
    assert e_norte.status_code == 200
    id_norte = e_norte.json()["id"]

    fila = client.get("/api/acolhe/fila?ubs=UBS+Demo+Norte", headers=h_centro)
    assert fila.status_code == 200
    assert all(c["id"] != id_norte for c in fila.json())
    assert client.get(f"/api/acolhe/{id_norte}?ubs=UBS+Demo+Norte", headers=h_centro).status_code == 404


def test_pedido_humano_nao_envia_relato_para_ia(monkeypatch):
    """Achado 5.1 (Classe A): 'Prefiro que a equipe me ligue' (pedido_humano=True) nunca envia
    o relato à IA, mesmo que exista texto no campo relato."""
    from app import extract

    chamou_llm = []
    monkeypatch.setattr(extract, "complete_json", lambda *a, **k: (chamou_llm.append(True), ({}, "mock"))[1])

    client = TestClient(main.app)
    resp = client.post("/api/acolhe/entrada", json={
        "consentimento": True,
        "ubs": "UBS Demo Centro",
        "alarmes": {"dor_peito": "nao", "falta_ar": "nao", "deficit_neurologico": "nao",
                    "alteracao_visual": "nao", "desmaio_confusao": "nao"},
        "relato": "Comecei a escrever mas prefiro que a equipe me ligue.",
        "pedido_humano": True,
    })
    assert resp.status_code == 200
    assert chamou_llm == []
    h = _headers_medico(client)
    caso = client.get(f"/api/acolhe/{resp.json()['id']}", headers=h).json()
    assert caso["extracao"] is None
    assert "prefiro que a equipe me ligue" in (caso["relato_mascarado"] or "")


def test_evidencia_literal_bloqueia_numeros_trocados_180_e_108(monkeypatch):
    """Achado 10.1 (Classe A): _verifica() aceitava números trocados (180 vs 108) por similaridade
    fuzzy >= 88; evidência com número ausente do texto deve ser bloqueada como sem_evidencia."""
    from app import extract

    relato = "Medi minha pressao hoje de manha e deu 108 por 70, estou bem."
    task = main.load_task(main.LINHA_ATIVA.caminho_extracao)

    def fake_complete(system: str, user: str, schema: dict, gravar: bool = True):
        out = {c.id: {"valor": "nao_informado" if c.tipo == "estado" else None, "evidencia": None, "status": "ausente"}
               for c in task.campos}
        out["pa_no_texto"] = {
            "valor": "180x70",
            "evidencia": "Medi minha pressao hoje de manha e deu 180 por 70",
            "status": "encontrado",
        }
        return out, "mock"

    monkeypatch.setattr(extract, "complete_json", fake_complete)
    res = extract.extrair(task, relato)
    pa = next(c for c in res["campos"] if c["id"] == "pa_no_texto")
    assert pa["status"] == "sem_evidencia"
    assert pa["valor"] is None


def test_regex_nao_apaga_sintoma_perto_de_rua():
    """Revisão do PO: o regex de endereço engolia até 6 palavras depois de "rua" e apagava sintomas
    ("rua hoje de manhã com dor no peito"). Sem ele, o sintoma chega inteiro à IA."""
    from app.pii import mascarar

    for frase, sintoma in (
        ("desmaiei na rua hoje de manhã com dor no peito", "dor no peito"),
        ("caí na rua e bati a cabeça, estou com tontura", "bati a cabeça"),
        ("moro na Rua das Flores 120 e minha pressão deu 180 por 110", "pressão deu 180 por 110"),
        ("passei mal na Rua e senti fraqueza no braço", "senti fraqueza no braço"),
        ("na Avenida senti a boca torta e a fala enrolada", "a boca torta e a fala enrolada"),
    ):
        assert sintoma in mascarar(frase)[0], frase
    assert "Rua das Flores" not in mascarar("moro na Rua das Flores 120 e minha pressão deu 180 por 110")[0]


def test_negacao_na_evidencia_nao_bloqueia_sinal_de_avc(monkeypatch):
    """Revisão do PO: bloquear evidência que começa com "não" derrubava sinais de AVC para dúvida.
    "Não consigo mexer o braço" e "não tenho força no braço" são fraqueza presente."""
    from app import extract

    task = main.load_task(main.LINHA_ATIVA.caminho_extracao)
    for relato in ("Desde cedo não consigo mexer o braço direito.",
                   "Não tenho força no braço esquerdo desde ontem.",
                   "Não consigo falar direito, a boca entortou."):
        evid = relato.rstrip(".")

        def fake_complete(system: str, user: str, schema: dict, gravar: bool = True, _ev=evid):
            out = {c.id: {"valor": "nao_informado" if c.tipo == "estado" else None, "evidencia": None, "status": "ausente"}
                   for c in task.campos}
            out["boca_torta_fraqueza_fala"] = {"valor": "presente", "evidencia": _ev, "status": "encontrado"}
            return out, "mock"

        monkeypatch.setattr(extract, "complete_json", fake_complete)
        res = extract.extrair(task, relato)
        campo = next(c for c in res["campos"] if c["id"] == "boca_torta_fraqueza_fala")
        assert campo["status"] == "encontrado", relato
        assert campo["valor"] == "presente", relato


def test_pedido_humano_com_relato_sobe_para_leitura_hoje(monkeypatch):
    """Revisão do PO: com pedido humano o relato não vai à IA; então o caso não pode ficar como rotina
    sem ninguém ler. Sobe para prioritário pela regra de relato não lido."""
    from app import extract

    monkeypatch.setattr(extract, "complete_json", lambda *a, **k: ({}, "mock"))
    client = TestClient(main.app)
    resp = client.post("/api/acolhe/entrada", json={
        "consentimento": True,
        "ubs": "UBS Demo Centro",
        "alarmes": {"dor_peito": "nao", "falta_ar": "nao", "deficit_neurologico": "nao",
                    "alteracao_visual": "nao", "desmaio_confusao": "nao"},
        "relato": "Estou com uma dor forte no peito desde ontem, prefiro que me liguem.",
        "pedido_humano": True,
    })
    assert resp.status_code == 200
    caso = client.get(f"/api/acolhe/{resp.json()['id']}", headers=_headers_medico(client)).json()
    assert caso["extracao"] is None
    assert caso["decisao"]["prioridade"] in ("imediato", "prioritario")
    assert any("relato" in t["detalhe"].lower() for t in caso["decisao"]["tarefas"])


def test_falha_ia_por_teto_de_gasto_cai_para_revisao_manual_prioritaria(monkeypatch, tmp_path):
    """Item 12 (verificação): com teto mensal de IA atingido, o caso nunca cai em 'programado';
    sobe para 'prioritario' com tarefa de leitura manual."""
    from app import llm, uso_ia

    uso_log = tmp_path / "uso_ia.jsonl"
    monkeypatch.setenv("ACOLHE_USO_IA", str(uso_log))
    monkeypatch.setenv("ACOLHE_TETO_IA_MES", "0.00")
    monkeypatch.setenv("LLM_PROVIDER", "maritaca")
    monkeypatch.setenv("MARITACA_API_KEY", "chave-ficticia")
    # Garante que nenhuma chamada HTTP real saia mesmo se algo falhar
    import httpx
    monkeypatch.setattr(httpx, "post", lambda *a, **k: (_ for _ in ()).throw(AssertionError("não deve chamar HTTP")))

    client = TestClient(main.app)
    resp = client.post("/api/acolhe/entrada", json={
        "consentimento": True,
        "ubs": "UBS Demo Centro",
        "alarmes": {"dor_peito": "nao", "falta_ar": "nao", "deficit_neurologico": "nao",
                    "alteracao_visual": "nao", "desmaio_confusao": "nao"},
        "pa_referida": "130x80",
        "dias_desde_presencial": 30,
        "relato": "Quero renovar minha receita de losartana.",
    })
    assert resp.status_code == 200
    dados = resp.json()
    assert dados["prioridade"] == "prioritario"
    assert dados["erro_ia"] is not None
    assert "Teto mensal" in dados["erro_ia"]





