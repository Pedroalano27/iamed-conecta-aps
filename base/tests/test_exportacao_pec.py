"""Exportação manual para o PEC com casos sintéticos e auditoria isolada."""
import pytest

from app import audit, main
from test_multi_ubs import NORTE, api, entrada, equipe


def rota(caso):
    return f"/api/acolhe/fila/{caso['id']}/exportar"


def test_exportacao_clinica_da_ubs_e_auditoria_sem_conteudo(api):
    enfermeiro, sessao = equipe(api, perfil="enfermeiro", ubs=NORTE)
    acs, _ = equipe(api, perfil="acs", ubs=NORTE)
    outra_ubs, _ = equipe(api)
    caso = entrada(api, ubs=NORTE, relato="Uso Losartana. Telefone (99) 99999-9999.",
                   pa_referida="160x100", alarmes={"dor_peito": "nao_sei"})

    for headers, codigo in (
        ({}, 401), ({"X-Episodio": caso["token_paciente"]}, 401),
        (acs, 403), (outra_ubs, 404),
    ):
        assert api.get(rota(caso), headers=headers).status_code == codigo
    assert not any(r["evento"] == "exportacao_pec" for r in audit.listar())

    resposta = api.get(rota(caso), headers=enfermeiro)
    assert resposta.status_code == 200
    assert resposta.headers["cache-control"] == "no-store"
    exportacao = resposta.json()
    soap, dados = exportacao["soap"], exportacao["dados"]
    assert "Losartana" in dados["subjetivo"]["relato_mascarado"]
    assert "99999-9999" not in resposta.text
    assert caso["token_paciente"] not in resposta.text
    assert dados["objetivo"]["pa_referida"] == "160x100"
    assert any(s["id"] == "dor_peito" and s["resposta"] == "nao_sei" for s in dados["objetivo"]["sinais"])
    assert dados["avaliacao"]["prioridade"] == caso["prioridade"]
    assert "160x100" in soap and "Não sabe" in soap and "Losartana" in soap
    assert any(m["detalhe"] in soap for m in dados["avaliacao"]["motivos"])
    ciap = dados["avaliacao"]["ciap2"]
    assert ciap["codigo"] == "K86" and ciap["sugestao"] is True
    assert "Sugestão" in soap and "se a equipe confirmar hipertensão sem complicações" in soap
    assert dados["plano"]["orientacao_aprovada"] is None
    registro, = [r for r in audit.listar() if r["evento"] == "exportacao_pec"]
    assert registro["usuario"] == sessao["usuario"]
    assert registro["dados"] == {"id": caso["id"]}
    assert audit.verificar_integridade()


def test_exportacao_identifica_caso_sem_incluir_contato_ou_auditar_identidade(api):
    enfermeiro, _ = equipe(api, perfil="enfermeiro")
    identificacao = {"nome": "Pessoa Sintética de Teste", "nascimento": "1970-06-24", "sexo": "feminino",
                     "celular": "99999999999", "email": "paciente@example.test", "canal": "email"}
    caso = entrada(api, identificacao=identificacao)
    exportacao = api.get(rota(caso), headers=enfermeiro)
    assert exportacao.status_code == 200
    resultado = exportacao.json()
    cabecalho = resultado["soap"].split("S — Subjetivo")[0]
    assert "Pessoa Sintética de Teste" in cabecalho and "24/06/1970" in cabecalho and "Feminino" in cabecalho
    assert resultado["dados"]["identificacao"] == {"nome": identificacao["nome"], "nascimento": "1970-06-24",
                                                  "sexo": "feminino", "sexo_rotulo": "Feminino"}
    for campo in ("celular", "email"):
        assert identificacao[campo] not in exportacao.text
    registro, = [r for r in audit.listar() if r["evento"] == "exportacao_pec"]
    assert registro["dados"] == {"id": caso["id"]}


def test_exportacao_preserva_queixa_sinais_e_prioridade_revisada(api, monkeypatch):
    medico, _ = equipe(api)

    def extrair(_tarefa, texto, _contexto):
        return {"texto": texto, "campos": [
            {"id": "motivo", "rotulo": "Motivo", "status": "encontrado", "valor": "Renovar a receita",
             "evidencia": "Renovar a receita"},
            {"id": "falta_ar", "rotulo": "Falta de ar", "status": "encontrado", "valor": "negado",
             "evidencia": "Não tenho falta de ar"},
        ]}

    monkeypatch.setattr(main, "extrair", extrair)
    caso = entrada(api, relato="Renovar a receita. Não tenho falta de ar.")
    justificativa = "Revisão presencial concluída pela equipe."
    revisao = api.post(f"/api/acolhe/{caso['id']}/reclassificar", headers=medico,
                      json={"nova_prioridade": "no_dia", "justificativa": justificativa})
    assert revisao.status_code == 200
    resposta = api.get(rota(caso), headers=medico)
    assert resposta.status_code == 200
    exportacao = resposta.json()
    dados = exportacao["dados"]
    assert dados["subjetivo"]["queixa"] == "Renovar a receita"
    falta_ar, = [s for s in dados["objetivo"]["sinais"] if s["id"] == "falta_ar"]
    assert falta_ar["trecho_relato"] == "Não tenho falta de ar"
    assert dados["avaliacao"]["prioridade"] == "no_dia"
    assert dados["avaliacao"]["ultima_reclassificacao"]["justificativa"] == justificativa
    assert "Prioridade atual — No dia" in exportacao["soap"] and justificativa in exportacao["soap"]


def test_exportacao_inclui_orientacao_aprovada_por_versao_e_hash(api):
    medico, _ = equipe(api)
    caso = entrada(api)
    preparo = api.post(f"/api/acolhe/{caso['id']}/orientacoes", headers=medico,
                       json={"participantes_concordam": False, "notas_medico": "Nota só para rascunho."})
    assert preparo.status_code == 200
    url = f"/api/orientacoes/{preparo.json()['id']}"

    def exportar():
        resposta = api.get(rota(caso), headers=medico)
        assert resposta.status_code == 200
        return resposta.json()

    assert exportar()["dados"]["plano"]["orientacao_aprovada"] is None
    texto = "Retorne à unidade em sete dias. Se piorar muito, ligue 192."
    aprovada = api.post(f"{url}/aprovar", headers=medico, json={"texto": texto, "declaracao": True})
    assert aprovada.status_code == 200
    resultado = exportar()
    orientacao = resultado["dados"]["plano"]["orientacao_aprovada"]
    assert orientacao == {"texto": texto, "versao": aprovada.json()["versao"], "origem": "aprovada"}
    assert texto in resultado["soap"]
    assert api.post(f"{url}/enviar", headers=medico, json={"chave_idempotencia": "pec"}).status_code == 200
    assert api.post(f"{url}/salvar", headers=medico, json={"texto": "Edição sem aprovação"}).status_code == 200
    resultado = exportar()
    assert "Edição sem aprovação" not in resultado["soap"]
    assert resultado["dados"]["plano"]["orientacao_aprovada"] == {**orientacao, "origem": "publicada"}
    main.FILA[caso["id"]]["orientacao_enviada"]["texto"] = "Conteúdo alterado fora da aprovação"
    assert exportar()["dados"]["plano"]["orientacao_aprovada"] is None


def test_exportacao_falha_com_mensagem_se_nao_conseguir_auditar(api, monkeypatch):
    medico, _ = equipe(api)
    caso = entrada(api)

    def sem_disco(*_):
        raise OSError("caminho de teste")

    monkeypatch.setattr(audit, "registrar", sem_disco)
    resposta = api.get(rota(caso), headers=medico)
    assert resposta.status_code == 503
    assert "Tente novamente" in resposta.json()["detail"]
    assert "caminho de teste" not in resposta.text


@pytest.mark.parametrize(("relato", "esperado"), [
    ("Losartana, LOSARTANA e Ácido acetilsalicílico. Superenalapril e (99) 99999-9999.", [
        {"nome": "losartana", "evidencia": "Losartana"},
        {"nome": "acido acetilsalicilico", "evidencia": "Ácido acetilsalicílico"},
    ]),
    ("", []),
])
def test_caso_mostra_remedios_com_evidencia_literal_do_relato_mascarado(api, relato, esperado):
    medico, _ = equipe(api)
    caso = entrada(api, relato=relato)
    resposta = api.get(f"/api/acolhe/{caso['id']}", headers=medico).json()
    assert resposta["remedios_citados"] == esperado
    assert all(m["evidencia"] in resposta["relato_mascarado"] for m in esperado)
    assert "remedios_citados" not in main.FILA[caso["id"]]


def test_exportacao_inclui_resumo_da_teleconsulta_com_estado_da_revisao():
    from app import pec
    from app.config import ROOT
    from app.triagem import carregar_regras
    regras = carregar_regras(ROOT / "configs/triagem_has.yaml")
    item = {"relato_mascarado": "", "entrada": {"alarmes": {}}, "historico": [],
            "decisao": {"prioridade": "programado", "motivos": []}}
    assert "teleconsulta" not in pec.exportar(item, regras, {})["dados"]
    item["consulta"] = {"resumo_medico": {"texto_final": "Motivo: PA alta sem remédio. Decisão: renovar receita.",
                                          "versao": 1, "editado": False}}
    gerado = pec.exportar(item, regras, {})
    assert gerado["dados"]["teleconsulta"]["editado_pelo_medico"] is False
    assert "texto gerado pela IA: conferir" in gerado["soap"] and "renovar receita" in gerado["soap"]
    item["consulta"]["resumo_medico"].update(versao=2, editado=True)
    assert "(versão 2, editado pelo médico)" in pec.exportar(item, regras, {})["soap"]
