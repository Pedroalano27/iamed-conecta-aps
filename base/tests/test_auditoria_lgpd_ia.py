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


def test_pii_mascara_nascimento_contextual_endereco_e_telefone_variacoes():
    """Achados 1.2 e 1.3 (Classe A): camada regex do pii.py deve mascarar data de nascimento contextual,
    endereço residencial e variações de telefone (+55 e espaço após o 9), preservando dados clínicos."""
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


