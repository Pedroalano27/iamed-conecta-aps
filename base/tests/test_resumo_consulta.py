"""Resumo clínico da teleconsulta para o médico (C4): evidência literal, verificadores importados e privacidade."""
import pytest

from app import llm, orientacoes, pii, resumo_consulta

SEGS = [
    {"id": "s1", "falante": "paciente", "inicio": 0.5, "fim": 3.0,
     "texto": "Vim renovar a receita da losartana, minha pressão deu 130 por 80 em casa."},
    {"id": "s2", "falante": "medico", "inicio": 3.2, "fim": 7.4,
     "texto": "Vamos manter a losartana, um comprimido por dia, e volta aqui em trinta dias."},
    {"id": "s3", "falante": "paciente", "inicio": 7.6, "fim": 10.0,
     "texto": "Então posso tomar dois comprimidos à noite se subir?"},
    {"id": "s4", "falante": "medico", "inicio": 10.2, "fim": 13.5,
     "texto": "Não, não dobre a dose. Se tiver dor no peito ou falta de ar, ligue 192 na hora."},
    {"id": "s5", "falante": "medico", "inicio": 13.8, "fim": 16.0,
     "texto": "E o anlodipino [inaudível] à noite."},
]


def test_reaproveita_verificadores_de_orientacoes_sem_copiar():
    assert resumo_consulta._ancora is orientacoes._ancora
    assert resumo_consulta._numeros_inventados is orientacoes._numeros_inventados
    assert resumo_consulta._remedios is orientacoes._remedios
    assert resumo_consulta.FALANTE_PROFISSIONAL is orientacoes.FALANTE_PROFISSIONAL


def test_geracao_verificacao_ancoragem_falante_numeros_e_remedios(monkeypatch):
    def fake(_system, _user, _schema, **_):
        return {
            "motivo": [
                {"texto": "Renovação da receita de losartana.", "segmento": "s1",
                 "evidencia": "renovar a receita da losartana"},
                {"texto": "Queixa de dor lombar.", "segmento": "s1",
                 "evidencia": "dor lombar há dois meses"},  # sem âncora
            ],
            "pontos": [
                {"texto": "PA referida em casa de 130/80.", "segmento": "s1",
                 "evidencia": "minha pressão deu 130 por 80 em casa"},
                {"texto": "Usando enalapril regularmente.", "segmento": "s1",
                 "evidencia": "renovar a receita da losartana"},  # remédio inventado
            ],
            "decisoes": [
                {"texto": "Manter losartana 1 comprimido ao dia e retorno em 30 dias.", "segmento": "s2",
                 "evidencia": "Vamos manter a losartana, um comprimido por dia, e volta aqui em trinta dias"},
                {"texto": "Tomar 2 comprimidos à noite se a pressão subir.", "segmento": "s3",
                 "evidencia": "tomar dois comprimidos à noite"},  # fala do paciente em decisoes
                {"texto": "Manter anlodipino 5 mg à noite.", "segmento": "s5",
                 "evidencia": "o anlodipino [inaudível] à noite"},  # dose 5 inventada
                {"texto": "Solicitar creatinina.", "segmento": "s99",
                 "evidencia": "solicitar creatinina"},  # segmento inexistente
            ],
            "pendencias": [
                {"texto": "Trecho inaudível sobre anlodipino à noite.", "segmento": "s5",
                 "evidencia": "anlodipino [inaudível] à noite"},
            ],
        }, "teste"

    monkeypatch.setattr(resumo_consulta, "complete_json", fake)
    r = resumo_consulta.gerar(SEGS)

    assert r["versao"] == 1
    assert r["editado"] is False
    assert r["origem_llm"] == "teste"

    motivos = {i["texto"]: i for i in r["motivo"]}
    assert motivos["Renovação da receita de losartana."]["status"] == "ok"
    assert motivos["Renovação da receita de losartana."]["falante"] == "paciente"
    assert motivos["Renovação da receita de losartana."]["inicio"] == 0.5
    assert motivos["Queixa de dor lombar."]["status"] == "bloqueado"
    assert any("não encontrado" in p for p in motivos["Queixa de dor lombar."]["problemas"])

    pontos = {i["texto"]: i for i in r["pontos"]}
    assert pontos["PA referida em casa de 130/80."]["status"] == "ok"
    assert pontos["Usando enalapril regularmente."]["status"] == "bloqueado"
    assert any("enalapril" in p for p in pontos["Usando enalapril regularmente."]["problemas"])

    decisoes = {i["texto"]: i for i in r["decisoes"]}
    assert decisoes["Manter losartana 1 comprimido ao dia e retorno em 30 dias."]["status"] == "ok"
    assert decisoes["Tomar 2 comprimidos à noite se a pressão subir."]["status"] == "bloqueado"
    assert any("paciente" in p for p in decisoes["Tomar 2 comprimidos à noite se a pressão subir."]["problemas"])
    assert decisoes["Manter anlodipino 5 mg à noite."]["status"] == "bloqueado"
    assert any("5" in p for p in decisoes["Manter anlodipino 5 mg à noite."]["problemas"])
    assert decisoes["Solicitar creatinina."]["status"] == "bloqueado"
    assert any("não existe" in p for p in decisoes["Solicitar creatinina."]["problemas"])

    # Itens bloqueados não entram nas seções limpas do texto_final, apenas como pendência.
    secao_limpa = r["texto_final"].split("Pendências para revisão:")[0]
    assert "Renovação da receita de losartana." in secao_limpa
    assert "PA referida em casa de 130/80." in secao_limpa
    assert "Manter losartana 1 comprimido ao dia e retorno em 30 dias." in secao_limpa
    assert "dor lombar" not in secao_limpa
    assert "enalapril" not in secao_limpa
    assert "2 comprimidos" not in secao_limpa
    assert "5 mg" not in secao_limpa
    assert "Pendências para revisão:" in r["texto_final"]
    assert len(r["pendencias"]) == 6  # 1 da IA + 5 itens bloqueados pelo verificador
    assert all({"texto", "segmento", "evidencia"}.issubset(p.keys()) for p in r["pendencias"])


def test_regras_finas_numeros_e_remedios_em_vizinhas(monkeypatch):
    # Número de outra fala não sustenta dose; artigo "uma" não libera dose "1".
    segs = [
        {"id": "s1", "falante": "medico", "texto": "Sua pressão está 160 por 100."},
        {"id": "s2", "falante": "medico", "texto": "Tome meio comprimido de losartana e traga uma caderneta."},
    ]
    def fake_num(_s, _u, _sc, **_):
        return {
            "motivo": [],
            "pontos": [],
            "decisoes": [
                {"texto": "Losartana 100 mg.", "segmento": "s2", "evidencia": "comprimido de losartana"},
                {"texto": "Tomar 1 comprimido de losartana.", "segmento": "s2", "evidencia": "comprimido de losartana"},
            ],
            "pendencias": [],
        }, "teste"

    monkeypatch.setattr(resumo_consulta, "complete_json", fake_num)
    r = resumo_consulta.gerar(segs)
    assert all(i["status"] == "bloqueado" for i in r["decisoes"])

    # Remédio dito apenas pelo paciente não sustenta decisão do médico; fala vizinha do médico sustenta.
    segs2 = [
        {"id": "s1", "falante": "paciente", "texto": "Quero tomar atenolol de manhã."},
        {"id": "s2", "falante": "medico", "texto": "Vou renovar a losartana."},
        {"id": "s3", "falante": "medico", "texto": "Tome um comprimido de manhã."},
    ]
    def fake_med(_s, _u, _sc, **_):
        return {
            "motivo": [],
            "pontos": [],
            "decisoes": [
                {"texto": "Prescrever atenolol de manhã.", "segmento": "s3", "evidencia": "Tome um comprimido de manhã"},
                {"texto": "Manter losartana, 1 comprimido de manhã.", "segmento": "s3", "evidencia": "Tome um comprimido de manhã"},
            ],
            "pendencias": [],
        }, "teste"

    monkeypatch.setattr(resumo_consulta, "complete_json", fake_med)
    r2 = resumo_consulta.gerar(segs2)
    assert r2["decisoes"][0]["status"] == "bloqueado"
    assert any("atenolol" in p for p in r2["decisoes"][0]["problemas"])
    assert r2["decisoes"][1]["status"] == "ok"


def test_mascaramento_falha_fechada_e_nunca_grava_cache(monkeypatch, tmp_path):
    recebido = {}

    def fake(_s, user, _sc, **kw):
        recebido["user"] = user
        recebido["gravar"] = kw.get("gravar")
        return {"motivo": [], "pontos": [], "decisoes": [], "pendencias": []}, "teste"

    monkeypatch.setattr(resumo_consulta, "complete_json", fake)
    resumo_consulta.gerar(
        [{"id": "s1", "falante": "medico", "texto": "Anotei CPF 123.456.789-09, manter losartana."}],
        notas_medico="Contato 123.456.789-09",
    )
    assert "123.456.789-09" not in recebido["user"]
    assert "[CPF]" in recebido["user"]
    assert recebido["gravar"] is False

    # Mesmo com LLM_RECORD=1, nenhum dado clínico do resumo vai para disco.
    monkeypatch.setattr(llm, "CACHE", tmp_path)
    monkeypatch.setattr(llm, "PROVEDORES", {
        "gemini": lambda s, u, sc: {"motivo": [], "pontos": [], "decisoes": [], "pendencias": []}
    })
    monkeypatch.setattr(resumo_consulta, "complete_json", llm.complete_json)
    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    monkeypatch.setenv("LLM_RECORD", "1")
    resumo_consulta.gerar(SEGS)
    assert list(tmp_path.glob("*.json")) == []

    # Com PII_EXIGIR_NER=1 e NER indisponível, falha fechada sem chamar o LLM.
    chamadas = []
    monkeypatch.setattr(resumo_consulta, "complete_json", lambda *a, **k: chamadas.append(1))
    monkeypatch.setattr(
        resumo_consulta,
        "mascarar_com_status",
        lambda _t: (_ for _ in ()).throw(pii.NerIndisponivel("NER fora do ar")),
    )
    with pytest.raises(llm.LLMIndisponivel):
        resumo_consulta.gerar(SEGS)
    assert chamadas == []


def test_atualizar_texto_edicao_e_modo_manual():
    manual = resumo_consulta.atualizar_texto(None, "Motivo: renovação de receita.")
    assert manual["versao"] == 1
    assert manual["editado"] is True
    assert manual["origem_llm"] == "manual"
    assert manual["texto_final"] == "Motivo: renovação de receita."

    # Apenas espaços diferentes não incrementam a versão.
    mesmo = resumo_consulta.atualizar_texto(manual, "  Motivo:   renovação de receita.\n")
    assert mesmo["versao"] == 1

    # Edição real incrementa versão.
    editado = resumo_consulta.atualizar_texto(manual, "Motivo: renovação de losartana 50 mg.")
    assert editado["versao"] == 2
    assert editado["editado"] is True
    assert editado["texto_final"] == "Motivo: renovação de losartana 50 mg."


def test_resumo_tolera_falante_nulo_quebra_crlf_e_resposta_malformada_do_llm(monkeypatch):
    segs = [
        {"id": "s1", "falante": None, "texto": "Manter losartana\r\npor trinta dias."},
        {"id": "s2", "falante": "medico", "texto": "Retorno em trinta dias."},
    ]

    def fake(_s, _u, _sc, **_):
        return {
            "motivo": "campo-nao-lista",
            "pontos": None,
            "decisoes": [
                {"texto": "Manter losartana por 30 dias.", "segmento": "s1", "evidencia": "Manter losartana por trinta dias"},
                {"texto": "Retorno em 30 dias.", "segmento": "s2", "evidencia": "Retorno em trinta dias"},
            ],
            "pendencias": "nao-lista",
        }, "teste"

    monkeypatch.setattr(resumo_consulta, "complete_json", fake)
    r = resumo_consulta.gerar(segs)
    assert r["motivo"] == []
    assert r["pontos"] == []
    assert len(r["decisoes"]) == 2
    # Segmento com falante=None vira "incerto" e não sustenta decisão clínica.
    assert r["decisoes"][0]["falante"] == "incerto"
    assert r["decisoes"][0]["status"] == "bloqueado"
    assert any("incerto" in p for p in r["decisoes"][0]["problemas"])
    assert r["decisoes"][1]["status"] == "ok"


def test_resumo_normaliza_id_segmento_com_colchetes_e_limpa_pendencia_inexistente(monkeypatch):
    def fake(_s, _u, _sc, **_):
        return {
            "motivo": [
                {"texto": "Renovação de losartana.", "segmento": " [s1] ",
                 "evidencia": "renovar a receita da losartana"},
            ],
            "pontos": [],
            "decisoes": [
                {"texto": "Manter losartana 1 comprimido ao dia.", "segmento": "[s2]",
                 "evidencia": "Vamos manter a losartana, um comprimido por dia"},
                # Mesmo com colchetes normalizados, fala do paciente em decisoes continua bloqueada.
                {"texto": "Tomar 2 comprimidos à noite.", "segmento": "[s3]",
                 "evidencia": "tomar dois comprimidos à noite"},
                # Segmento inventado continua bloqueado e não deixa ID fantasma na pendência.
                {"texto": "Solicitar eletrocardiograma.", "segmento": "[s99]",
                 "evidencia": "solicitar eletrocardiograma"},
            ],
            "pendencias": [
                {"texto": "Confirmar dose do anlodipino.", "segmento": "[s5]",
                 "evidencia": "anlodipino [inaudível] à noite"},
            ],
        }, "teste"

    monkeypatch.setattr(resumo_consulta, "complete_json", fake)
    r = resumo_consulta.gerar(SEGS)

    assert r["motivo"][0]["status"] == "ok"
    assert r["motivo"][0]["segmento"] == "s1"
    assert r["decisoes"][0]["status"] == "ok"
    assert r["decisoes"][0]["segmento"] == "s2"
    assert r["decisoes"][1]["status"] == "bloqueado"
    assert r["decisoes"][1]["segmento"] == "s3"
    assert r["decisoes"][2]["status"] == "bloqueado"
    assert any("não existe" in p for p in r["decisoes"][2]["problemas"])

    # Pendência da IA com [s5] preserva o vínculo normalizado; pendência de [s99] inexistente fica com segmento=None.
    pend_ia = next(p for p in r["pendencias"] if p["origem"] == "ia")
    assert pend_ia["segmento"] == "s5"
    pend_inexist = next(p for p in r["pendencias"] if "eletrocardiograma" in p["texto"])
    assert pend_inexist["segmento"] is None
    assert pend_inexist["evidencia"] is None
