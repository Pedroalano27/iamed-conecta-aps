import json
from decimal import Decimal

import httpx
import pytest

from app import llm
from eval import run_conversa, uso_maritaca


def test_conjunto_dev_tem_personas_proprias_e_varia_as_prioridades():
    conjuntos = {
        parte: json.loads((run_conversa.AQUI / arquivo).read_text(encoding="utf-8"))
        for parte, arquivo in run_conversa.CONJUNTOS.items()
    }
    dev, teste = conjuntos["dev"], conjuntos["teste"]
    assert len(teste) == 30
    assert len({p["id"] for p in dev + teste}) == len(dev + teste)
    regras = run_conversa.carregar_regras(llm.ROOT / "configs/triagem_has.yaml")
    assert {run_conversa.oraculo(regras, p) for p in dev} == set(run_conversa.ORDEM)


def test_medicao_conta_json_invalido_e_espera_limite_do_provedor(monkeypatch):
    agora = 0.0
    inicios = []

    def dormir(segundos):
        nonlocal agora
        agora += segundos

    def post(_url, **_kwargs):
        inicios.append(agora)
        return next(respostas)

    def resposta(conteudo):
        return httpx.Response(200, json={"choices": [{"message": {"content": conteudo}}],
                                         "usage": {"prompt_tokens": 100, "completion_tokens": 20}})

    respostas = iter([httpx.Response(429, headers={"Retry-After": "2"}),
                      resposta("JSON inválido"), resposta('{"ok": true}')])
    uso = uso_maritaca.UsoMaritaca(post, Decimal("3"), intervalo=0.1)
    monkeypatch.setattr(uso_maritaca, "monotonic", lambda: agora)
    monkeypatch.setattr(uso_maritaca, "sleep", dormir)
    monkeypatch.setattr(httpx, "post", uso.post)
    monkeypatch.setenv("MARITACA_API_KEY", "chave-ficticia")
    assert llm._maritaca_json("Teste", "Sintético", {"type": "object"}) == {"ok": True}
    assert inicios == [0, 2, 2.5]
    registro = uso.resumo()
    assert registro["respostas_429"] == 1
    assert registro["chamadas_http"] == 3
    assert (registro["tokens_entrada"], registro["tokens_saida"]) == (200, 40)
    assert Decimal(registro["custo_estimado_reais"]) == Decimal("0.00026")
    assert Decimal(registro["gasto_acumulado_com_reserva_reais"]) == Decimal("3.00026")


def test_medicao_reserva_custo_quando_usage_falta_e_respeita_o_teto():
    chamadas = []

    def post(url):
        chamadas.append(url)
        return httpx.Response(200, json={})

    uso = uso_maritaca.UsoMaritaca(post, Decimal("149"), intervalo=0.5)
    with pytest.raises(uso_maritaca.MedicaoInterrompida, match="contagem"):
        uso.post("https://provedor.example")
    with pytest.raises(uso_maritaca.MedicaoInterrompida, match="Saldo insuficiente"):
        uso.post("https://provedor.example")
    assert len(chamadas) == 1
    assert Decimal(uso.resumo()["gasto_acumulado_com_reserva_reais"]) == Decimal("149.90")
