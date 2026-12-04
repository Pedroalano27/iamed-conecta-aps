import json
from decimal import Decimal

import httpx
import pytest

from app import pii
from app.llm import MARITACA_URL_PADRAO
from eval import portao
from eval import uso_maritaca


def test_portao_mock_roda_dev_e_holdout_e_reprova_subtriagem(monkeypatch, capsys):
    monkeypatch.setenv("LLM_PROVIDER", "mock")

    def sem_rede(*args, **kwargs):
        pytest.fail("O mock abriu uma conexão HTTP")

    monkeypatch.setattr(httpx, "post", sem_rede)
    assert portao.main(["--gasto-max", "0"]) == 1
    resultado = json.loads(capsys.readouterr().out)
    assert resultado["aprovado"] is False
    assert resultado["conjuntos"]["dev"]["n_casos"] == 60
    assert resultado["conjuntos"]["holdout"]["n_casos"] == 40
    assert resultado["conjuntos"]["holdout"]["imediatos_perdidos"] > 0
    assert resultado["uso"]["chamadas_http"] == 0


@pytest.mark.parametrize(("erros", "subtriagem", "imediatos", "aprovado"), [
    (2, 0, 0, True),
    (3, 0, 0, False),
    (1, 1, 0, False),
    (1, 1, 1, False),
])
def test_portao_aplica_todas_as_travas(erros, subtriagem, imediatos, aprovado):
    linhas = [{"prio_ok": i >= erros, "sub": i < subtriagem, "imediato_perdido": i < imediatos}
              for i in range(100)]
    assert portao.pontuar(linhas, Decimal(100))["aprovado"] is aprovado


def test_portao_interrompe_antes_do_http_sem_verba_para_a_proxima_chamada(monkeypatch, capsys):
    monkeypatch.setenv("LLM_PROVIDER", "maritaca")
    monkeypatch.setenv("MARITACA_MODEL", "S5-nano")
    monkeypatch.setenv("MARITACA_API_KEY", "credencial-ficticia")
    monkeypatch.setattr(pii, "_ner", lambda _: ([], "ativo"))

    def sem_saldo(*args, **kwargs):
        pytest.fail("O portão abriu uma conexão HTTP sem saldo")

    monkeypatch.setattr(httpx, "post", sem_saldo)
    assert portao.main(["--gasto-anterior", "29.50", "--gasto-max", "5"]) == 1
    resultado = json.loads(capsys.readouterr().out)
    assert resultado["modelo"] == "S5-nano"
    assert resultado["limite_acumulado_reais"] == "30"
    assert resultado["uso"]["chamadas_http"] == 0
    assert "Saldo insuficiente" in resultado["interrupcao"]


def test_portao_aprova_com_modelo_configurado_e_contabiliza_tarifa(monkeypatch, capsys):
    referencia, casos = portao.carregar_conjuntos()["dev"]
    conjuntos = {"dev": (referencia, casos[:1]), "holdout": (referencia, casos[:1])}
    monkeypatch.setattr(portao, "carregar_conjuntos", lambda: conjuntos)
    monkeypatch.setenv("LLM_PROVIDER", "maritaca")
    monkeypatch.setenv("MARITACA_MODEL", "S5-nano")
    monkeypatch.setenv("MARITACA_API_KEY", "credencial-ficticia")
    monkeypatch.setattr(pii, "_ner", lambda _: ([], "ativo"))
    monkeypatch.setattr(uso_maritaca, "sleep", lambda _: None)
    task = portao.load_task("configs/acolhe_has.yaml")
    resposta = {c.id: {"valor": "nao_informado" if c.tipo == "estado" else None,
                       "evidencia": None, "status": "ausente"} for c in task.campos}

    def post(url, **kwargs):
        assert url == f"{MARITACA_URL_PADRAO}/chat/completions"
        assert kwargs["json"]["model"] == "S5-nano"
        return httpx.Response(200, json={"choices": [{"message": {"content": json.dumps(resposta)}}],
                                         "usage": {"prompt_tokens": 100, "completion_tokens": 20}})

    monkeypatch.setattr(httpx, "post", post)
    assert portao.main(["--gasto-anterior", "0", "--gasto-max", "1"]) == 0
    resultado = json.loads(capsys.readouterr().out)
    assert resultado["aprovado"] is True
    assert resultado["uso"]["chamadas_http"] == 2
    assert Decimal(resultado["uso"]["custo_estimado_reais"]) == Decimal("0.000044")
