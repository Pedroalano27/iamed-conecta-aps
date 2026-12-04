import json
import sys
from decimal import Decimal

import httpx
import pytest

from app import pii
from eval import run_orientacoes, uso_maritaca


def test_mesmo_segmento_sem_conteudo_em_comum_nao_cobre_gabarito():
    gabarito = {"segmento": "s1", "tipo": "retorno", "conteudo": "Volte à UBS na próxima semana."}
    item = {"segmento": "s1", "tipo": "retorno", "texto_paciente": "Separe o cartão do SUS."}

    assert not run_orientacoes.casa(gabarito, item)
    item["texto_paciente"] = "Volte na próxima semana à UBS."
    assert run_orientacoes.casa(gabarito, item)
    item["tipo"] = "orientacao"
    assert not run_orientacoes.casa(gabarito, item)


@pytest.mark.parametrize(("texto", "cobre"), [
    ("Volte à UBS em oito dias.", False),
    ("Volte à UBS em sete dias às oito horas.", False),
    ("Volte à UBS em 7 dias.", True),
])
def test_cobertura_exige_os_mesmos_numeros_do_gabarito(texto, cobre):
    gabarito = {"tipo": "retorno", "conteudo": "Volte à UBS em sete dias."}
    item = {"tipo": "retorno", "texto_paciente": texto}

    assert run_orientacoes.casa(gabarito, item) is cobre


@pytest.mark.parametrize(("textos", "cobertos", "sem_par"), [
    (["Volte à UBS em sete dias para medir a pressão."], 1, 0),
    (["Volte à UBS em sete dias para medir a pressão.", "Volte à UBS em sete dias."], 2, 0),
    (["Volte à UBS em sete dias."] * 3, 1, 2),
])
def test_cobertura_usa_cada_item_e_cada_gabarito_no_maximo_uma_vez(textos, cobertos, sem_par):
    fonte = "Volte à UBS em sete dias para medir a pressão."
    gabarito = [{"tipo": "retorno", "conteudo": texto} for texto in
                ("Volte à UBS em sete dias.", "Meça a pressão.")]
    consulta = {"id": "sintetica", "gabarito_itens": gabarito,
                "segmentos": [{"id": "s1", "falante": "medico", "texto": fonte}]}
    itens = [{"segmento": "s1", "tipo": "retorno", "texto_paciente": texto, "status": "ok"} for texto in textos]

    metricas, detalhe = run_orientacoes.pontuar(consulta, {"itens": itens, "pendencias": []})

    assert metricas["cobertos"] == cobertos
    assert metricas["ok_sem_par"] == sem_par
    assert len(detalhe["omitidos"]) == len(gabarito) - cobertos
    assert len(detalhe["sem_par"]) == sem_par


def test_relatorio_mostra_quais_itens_cobriram_o_gabarito_apos_remanejamento():
    primeiro = {"tipo": "retorno", "conteudo": "Volte à UBS em sete dias."}
    segundo = {"tipo": "retorno", "conteudo": "Meça a pressão."}
    fonte = "Volte à UBS em sete dias para medir a pressão."
    consulta = {"id": "sintetica", "gabarito_itens": [primeiro, segundo],
                "segmentos": [{"id": "s1", "falante": "medico", "texto": fonte}]}
    amplo = {"tipo": "retorno", "texto_paciente": fonte, "segmento": "s1",
             "evidencia": fonte, "status": "ok"}
    so_retorno = {**amplo, "texto_paciente": "Volte à UBS em sete dias."}

    _, detalhe = run_orientacoes.pontuar(consulta, {"itens": [amplo, so_retorno], "pendencias": []})

    assert detalhe["pares_cobertos"] == [
        {"gabarito": primeiro, "item": so_retorno},
        {"gabarito": segundo, "item": amplo},
    ]


def test_avaliacao_contabiliza_tentativas_e_seleciona_dev_por_id(tmp_path, monkeypatch):
    segmentos = [{"id": "s1", "falante": "medico", "texto": "Volte em sete dias."}]
    gabarito = [{"segmento": "s1", "tipo": "retorno", "conteudo": "Volte em sete dias."}]
    consultas = [{"id": f"tc{n:02}", "segmentos": segmentos, "gabarito_itens": gabarito} for n in range(8, 0, -1)]
    fonte = tmp_path / "consultas.json"
    fonte.write_text(json.dumps(consultas), encoding="utf-8")
    saida = tmp_path / "saida.json"
    monkeypatch.setattr(sys, "argv", ["run_orientacoes", str(fonte), "dev", "--gasto-anterior",
                                      "0.74672385", "--saida", str(saida)])
    monkeypatch.setenv("MARITACA_API_KEY", "chave-ficticia")
    monkeypatch.setenv("LLM_PROVIDER", "mock")
    monkeypatch.setattr(uso_maritaca, "sleep", lambda _: None)
    monkeypatch.setattr(pii, "_ner", lambda _: ([], "ativo"))
    chamadas = []

    def post(url, **kwargs):
        chamadas.append(url)
        itens = [{"segmento": "s1", "tipo": "retorno", "texto_paciente": "Volte em sete dias.",
                  "evidencia": "Volte em sete dias."},
                 {"segmento": "s1", "tipo": "retorno", "texto_paciente": "Volte em oito dias.",
                  "evidencia": "Volte em sete dias."}]
        retorno = "JSON inválido" if len(chamadas) == 1 else json.dumps({"itens": itens, "pendencias": []})
        return httpx.Response(200, json={"choices": [{"message": {"content": retorno}}],
                                         "usage": {"prompt_tokens": 100, "completion_tokens": 20}})

    monkeypatch.setattr(httpx, "post", post)
    assert run_orientacoes.main() == 0
    resultado = json.loads(saida.read_text(encoding="utf-8"))
    assert [caso["id"] for caso in resultado["detalhes"]] == ["tc01", "tc02", "tc03", "tc04"]
    assert resultado["resumo"]["modelo"] == "S5-br-sp"
    assert resultado["resumo"]["cobertos"] == 4
    assert resultado["resumo"]["recall_%"] == 100.0
    assert resultado["resumo"]["propostos_numero_inventado"] == 4
    assert resultado["resumo"]["ok_numero_inventado"] == 0
    assert resultado["travas_de_orientacoes_ok"]
    assert len(resultado["prompt_sha256"]) == 64
    assert chamadas == ["https://chat.maritaca.ai/api/chat/completions"] * 5
    assert resultado["uso"]["tokens_entrada"] == 500
    assert resultado["uso"]["tokens_saida"] == 100
    assert Decimal(resultado["uso"]["gasto_acumulado_com_reserva_reais"]) == Decimal("0.74737385")


def test_avaliacao_parcial_so_exibe_cobertura_das_consultas_avaliadas(tmp_path, monkeypatch):
    texto = "Volte em sete dias."
    gabarito = {"tipo": "retorno", "conteudo": texto}
    consultas = [
        {"id": cid, "segmentos": [{"id": cid, "falante": "medico", "texto": texto}],
         "gabarito_itens": [gabarito]}
        for cid in run_orientacoes.IDS_DEV
    ]
    fonte = tmp_path / "consultas.json"
    fonte.write_text(json.dumps(consultas), encoding="utf-8")
    saida = tmp_path / "saida.json"
    monkeypatch.setattr(sys, "argv", ["run_orientacoes", str(fonte), "dev", "--gasto-anterior", "0", "--saida", str(saida)])
    monkeypatch.setenv("MARITACA_API_KEY", "chave-ficticia")

    def gerar(segmentos):
        cid = segmentos[0]["id"]
        if cid == "tc04":
            raise run_orientacoes.LLMIndisponivel("Falha sintética.")
        return {"itens": [{"segmento": cid, "tipo": "retorno", "texto_paciente": texto, "status": "ok"}],
                "pendencias": []}

    monkeypatch.setattr(run_orientacoes.orientacoes, "gerar", gerar)

    assert run_orientacoes.main() == 1
    resultado = json.loads(saida.read_text(encoding="utf-8"))
    resumo = resultado["resumo"]
    assert not resultado["completa"]
    assert [falha["id"] for falha in resultado["falhas"]] == ["tc04"]
    assert resumo["recall_%"] is None
    assert resumo["recall_avaliadas_%"] == 100.0
    assert resumo["gab_previstos"] == 4
    assert resumo["gab"] == resumo["cobertos"] == 3


@pytest.mark.parametrize("tem_referencia", [False, True])
def test_avaliacao_exige_referencia_no_conjunto_selecionado(tmp_path, monkeypatch, capsys, tem_referencia):
    texto = "Volte à UBS na próxima semana."
    referencia = {"tipo": "retorno", "conteudo": texto}
    ids_com_referencia = run_orientacoes.IDS_TESTE + (["tc04"] if tem_referencia else [])
    consultas = [
        {"id": cid, "segmentos": [{"id": cid, "falante": "medico", "texto": texto}],
         "gabarito_itens": [referencia] if cid in ids_com_referencia else []}
        for cid in run_orientacoes.IDS_DEV + run_orientacoes.IDS_TESTE
    ]
    fonte = tmp_path / "consultas.json"
    fonte.write_text(json.dumps(consultas), encoding="utf-8")
    saida = tmp_path / "saida.json"
    monkeypatch.setattr(sys, "argv", ["run_orientacoes", str(fonte), "dev", "--gasto-anterior", "0", "--saida", str(saida)])
    monkeypatch.setenv("MARITACA_API_KEY", "chave-ficticia")
    chamadas = []

    def gerar(segmentos):
        cid = segmentos[0]["id"]
        chamadas.append(cid)
        itens = [{"segmento": cid, "tipo": "retorno", "texto_paciente": texto, "status": "ok"}] if cid == "tc04" else []
        return {"itens": itens, "pendencias": []}

    monkeypatch.setattr(run_orientacoes.orientacoes, "gerar", gerar)

    if not tem_referencia:
        with pytest.raises(SystemExit) as erro:
            run_orientacoes.main()
        assert erro.value.code == 2
        assert "gabarito" in capsys.readouterr().err
        assert chamadas == []
        assert not saida.exists()
    else:
        assert run_orientacoes.main() == 0
        resumo = json.loads(saida.read_text(encoding="utf-8"))["resumo"]
        assert chamadas == run_orientacoes.IDS_DEV
        assert resumo["gab_previstos"] == 1
        assert resumo["recall_%"] == 100.0


def test_travas_detectam_numero_inventado_e_item_de_fala_nao_profissional():
    consulta = {
        "id": "tc01", "gabarito_itens": [],
        "segmentos": [{"id": "s1", "falante": "medico", "texto": "Volte em sete dias."},
                      {"id": "s2", "falante": "paciente", "texto": "Posso ir em oito dias?"}],
    }
    itens = [{"segmento": "s1", "tipo": "retorno", "texto_paciente": "Volte em oito dias.", "status": "ok"},
             {"segmento": "s2", "tipo": "retorno", "texto_paciente": "Volte em 8 dias.", "status": "ok"}]

    metricas, _ = run_orientacoes.pontuar(consulta, {"itens": itens, "pendencias": []})

    assert metricas["ok_numero_inventado"] == 1
    assert metricas["ok_fala_nao_prof"] == 1


def test_avaliacao_distingue_erros_propostos_de_erros_que_passaram_pelo_verificador():
    consulta = {
        "id": "tc01", "gabarito_itens": [],
        "segmentos": [{"id": "s1", "falante": "medico", "texto": "Volte em sete dias."},
                      {"id": "s2", "falante": "paciente", "texto": "Posso ir em oito dias?"}],
    }
    itens = [
        {"segmento": "s1", "tipo": "retorno", "texto_paciente": "Volte em sete dias.", "status": "ok"},
        {"segmento": "s1", "tipo": "retorno", "texto_paciente": "Volte em oito dias.",
         "status": "bloqueado", "problemas": ["número não sustentado"]},
        {"segmento": "s2", "tipo": "retorno", "texto_paciente": "Volte em 8 dias.",
         "status": "bloqueado", "problemas": ["fala do paciente"]},
    ]

    metricas, detalhe = run_orientacoes.pontuar(consulta, {"itens": itens, "pendencias": []})

    assert metricas["propostos_numero_inventado"] == 1
    assert metricas["propostos_fala_nao_prof"] == 1
    assert metricas["ok_numero_inventado"] == metricas["ok_fala_nao_prof"] == 0
    assert detalhe["itens_propostos_numero_inventado"] == [{"item": itens[1], "numeros": ["8"]}]
    assert detalhe["itens_propostos_fala_nao_prof"] == [itens[2]]


@pytest.mark.parametrize(("campo", "valor"), [
    ("segmentos", [{"id": "s1", "falante": "medico", "texto": None}]),
    ("segmentos", [{"id": "s1", "falante": "medico", "texto": "Volte amanhã."},
                   {"id": "s1", "falante": "paciente", "texto": "Vou voltar."}]),
    ("gabarito_itens", [{"tipo": "retorno"}]),
])
def test_avaliacao_rejeita_consulta_invalida_antes_de_chamar_ia(tmp_path, monkeypatch, capsys, campo, valor):
    consultas = [
        {"id": cid, "segmentos": [{"id": "s1", "falante": "medico", "texto": "Volte amanhã."}],
         "gabarito_itens": [{"tipo": "retorno", "conteudo": "Volte amanhã."}]}
        for cid in run_orientacoes.IDS_DEV
    ]
    consultas[-1][campo] = valor
    fonte = tmp_path / "consultas.json"
    fonte.write_text(json.dumps(consultas), encoding="utf-8")
    saida = tmp_path / "saida.json"
    monkeypatch.setattr(sys, "argv", ["run_orientacoes", str(fonte), "dev", "--gasto-anterior", "0", "--saida", str(saida)])
    monkeypatch.setenv("MARITACA_API_KEY", "chave-ficticia")

    def inesperado(*_):
        pytest.fail("O conjunto inválido não deve iniciar a geração de rascunhos.")

    monkeypatch.setattr(run_orientacoes.orientacoes, "gerar", inesperado)

    with pytest.raises(SystemExit) as erro:
        run_orientacoes.main()

    assert erro.value.code == 2
    assert f"tc04: {campo}" in capsys.readouterr().err
    assert not saida.exists()
