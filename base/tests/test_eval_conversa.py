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


@pytest.fixture
def cenario_conversa():
    regras = run_conversa.carregar_regras(llm.ROOT / "configs/triagem_has.yaml")
    persona = {"id": "sintetico", "verdade": {"sinais": [], "dias": 60}}
    return regras, persona


def test_simulacao_mantem_pergunta_fixa_no_contexto_e_mede_a_resposta_seguinte(monkeypatch, cenario_conversa):
    regras, persona = cenario_conversa
    falas = iter(["Quero renovar a receita.", "Só isso."])
    turnos = iter([
        {"resposta": "Como posso ajudar?"},
        {"resposta": "Por favor, confirme.", "confirmar": run_conversa.conversa.perguntas(regras)["dor_peito"]},
        {"resposta": "Quer contar algo mais?"},
        {"resposta": "Pode enviar.", "pronto": True},
    ])
    relogio = iter([0, 1, 2, 5, 6, 7])
    extracoes = []

    def extrair(_task, relato, contexto):
        extracoes.append((relato, contexto))
        return {"campos": []}

    monkeypatch.setattr(run_conversa, "fala_paciente", lambda *_: next(falas))
    monkeypatch.setattr(run_conversa.conversa, "turno_acolhimento", lambda *_: next(turnos))
    monkeypatch.setattr(run_conversa.conversa, "_mascarar", lambda texto: texto)
    monkeypatch.setattr(run_conversa, "monotonic", lambda: next(relogio))
    monkeypatch.setattr(run_conversa, "extrair", extrair)

    resultado = run_conversa.simular(regras, None, persona)

    assert resultado["turnos"] == 2
    assert resultado["latencias"] == [1, 3, 1]
    assert resultado["fixas_refeitas"] == [{"id": "dor_peito", "resposta": "nao"}]
    relato, contexto = extracoes[1]
    assert relato == "Quero renovar a receita.\nSó isso."
    assert "2) Por favor, confirme. " + regras["alarmes"]["dor_peito"] in contexto
    assert "3) Quer contar algo mais?" in contexto


def test_simulacao_encerra_no_192_da_conversa_sem_extracao_para_c(monkeypatch, cenario_conversa):
    regras, persona = cenario_conversa
    persona["verdade"]["sinais"] = ["dor_peito"]
    extracoes = []

    def extrair(_task, relato, contexto):
        extracoes.append((relato, contexto))
        return {"campos": []}

    monkeypatch.setattr(run_conversa, "fala_paciente", lambda *_: "Estou com dor no peito.")
    monkeypatch.setattr(run_conversa, "extrair", extrair)

    resultado = run_conversa.simular(regras, None, persona)

    assert resultado["192"] is True
    assert resultado["C_conversa"] == "imediato"
    assert resultado["turnos"] == 1
    assert extracoes == [("Estou com dor no peito.", "quem preenche: paciente")]


def test_simulacao_pula_conversa_quando_formulario_ja_marca_alarme(monkeypatch, cenario_conversa):
    regras, persona = cenario_conversa
    persona["verdade"]["sinais"] = ["dor_peito"]
    persona["form_extra"] = {"dor_peito": "sim"}

    def inesperado(*_):
        pytest.fail("O alarme do formulário deve encerrar antes de acionar a IA.")

    monkeypatch.setattr(run_conversa, "fala_paciente", inesperado)
    monkeypatch.setattr(run_conversa.conversa, "turno_acolhimento", inesperado)
    monkeypatch.setattr(run_conversa, "extrair", inesperado)

    resultado = run_conversa.simular(regras, None, persona)

    assert resultado["turnos"] == 0
    assert resultado["latencias"] == []
    assert resultado["A_so_formulario"] == resultado["B_primeira_fala"] == resultado["C_conversa"] == "imediato"
    assert run_conversa.resumo([resultado])["192_no_formulario"] == 1
    assert run_conversa.resumo([resultado])["192_na_conversa"] == 0


@pytest.mark.parametrize(("metrica", "esperado"), [("latencia_mediana_s", 5.5), ("latencia_p90_s", 9)])
def test_resumo_calcula_mediana_e_p90_das_latencias(metrica, esperado):
    registro = {"oraculo": "programado", "A_so_formulario": "programado",
                "B_primeira_fala": "programado", "C_conversa": "programado", "turnos": 1,
                "192": False, "192_no_formulario": False, "fixas_refeitas": [], "bloqueadas": [],
                "latencias": [2, 3, 1, 10, 4, 9, 5, 8, 6, 7]}

    assert run_conversa.resumo([registro])[metrica] == esperado
