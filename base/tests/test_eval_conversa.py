import hashlib
import json
import sys
from decimal import Decimal

import httpx
import pytest

from app import llm
from eval import run_conversa, run_orientacoes, uso_maritaca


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


@pytest.mark.parametrize("status", [429, 503])
def test_medicao_conta_usage_em_resposta_de_erro_antes_de_repetir(monkeypatch, status):
    chamadas = []

    def post(url):
        chamadas.append(url)
        return httpx.Response(status, json={"usage": {"prompt_tokens": 100, "completion_tokens": 20}})

    monkeypatch.setattr(uso_maritaca, "sleep", lambda _: None)
    uso = uso_maritaca.UsoMaritaca(post, Decimal("149.09999"), intervalo=0.5)

    if status == 429:
        with pytest.raises(uso_maritaca.MedicaoInterrompida, match="Saldo insuficiente"):
            uso.post("https://provedor.example")
    else:
        assert uso.post("https://provedor.example").status_code == status

    registro = uso.resumo()
    assert len(chamadas) == 1
    assert (registro["tokens_entrada"], registro["tokens_saida"]) == (100, 20)
    assert Decimal(registro["custo_estimado_reais"]) == Decimal("0.00013")
    assert Decimal(registro["reserva_sem_usage_reais"]) == 0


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


def test_cli_exclui_fala_vazia_do_simulador_sem_descartar_um_nao_sei(tmp_path, monkeypatch):
    persona = {"persona": "Quer renovar a receita.", "verdade": {"sinais": []}}
    fonte = tmp_path / run_conversa.CONJUNTOS["dev"]
    fonte.write_text(json.dumps([{**persona, "id": nome} for nome in ("vazia", "nao_sei")]), encoding="utf-8")
    saida = tmp_path / "saida.json"
    monkeypatch.setattr(sys, "argv", ["run_conversa", "--parte", "dev", "--gasto-anterior", "0", "--saida", str(saida)])
    monkeypatch.setattr(run_conversa, "AQUI", tmp_path)
    monkeypatch.setenv("MARITACA_API_KEY", "chave-ficticia")
    monkeypatch.setattr(run_conversa.conversa, "_mascarar", lambda texto: texto)
    falas = iter([" \t\n ", "Não sei."])
    monkeypatch.setattr(run_conversa, "complete_json", lambda *_, **__: ({"fala": next(falas)}, "simulado"))
    monkeypatch.setattr(run_conversa.conversa, "turno_acolhimento",
                        lambda _, historico, *__: {"resposta": "Tudo bem.", "pronto": bool(historico)})
    extracoes = []

    def extrair(_task, relato, _contexto):
        extracoes.append(relato)
        return {"campos": []}

    monkeypatch.setattr(run_conversa, "extrair", extrair)

    assert run_conversa.main() == 1
    resultado = json.loads(saida.read_text(encoding="utf-8"))
    assert resultado["previstos"] == 2
    assert not resultado["completa"]
    assert not resultado["travas_de_triagem_ok"]
    assert resultado["falhas"] == [{"id": "vazia", "erro": "O paciente simulado retornou uma fala vazia."}]
    assert [caso["id"] for caso in resultado["casos"]] == ["nao_sei"]
    assert extracoes == ["Não sei.", "Não sei."]


def test_cli_distingue_consumo_do_acolhimento_das_chamadas_de_avaliacao(tmp_path, monkeypatch):
    persona = {"id": "sintetico", "persona": "Quer renovar a receita.", "verdade": {"sinais": []}}
    fonte = tmp_path / run_conversa.CONJUNTOS["dev"]
    fonte.write_text(json.dumps([persona]), encoding="utf-8")
    saida = tmp_path / "saida.json"
    monkeypatch.setattr(sys, "argv", ["run_conversa", "--parte", "dev", "--gasto-anterior", "0", "--saida", str(saida)])
    monkeypatch.setattr(run_conversa, "AQUI", tmp_path)
    monkeypatch.setenv("MARITACA_API_KEY", "chave-ficticia")
    monkeypatch.setattr(run_conversa.conversa, "_mascarar", lambda texto: texto)
    monkeypatch.setattr(uso_maritaca, "sleep", lambda _: None)
    primeira_tentativa_b = True

    def post(_url, *, tokens):
        nonlocal primeira_tentativa_b
        if tokens == 400 and primeira_tentativa_b:
            primeira_tentativa_b = False
            return httpx.Response(429, json={"usage": {"prompt_tokens": 2, "completion_tokens": 0}})
        return httpx.Response(200, json={"usage": {"prompt_tokens": tokens, "completion_tokens": 5}})

    def simular_fala(*_, **__):
        httpx.post("https://provedor.example", tokens=100)
        return {"fala": "Quero renovar a receita."}, "simulado"

    def conduzir_turno(_regras, historico, *_):
        if historico:
            httpx.post("https://provedor.example", tokens=200)
        return {"resposta": "Pode enviar.", "pronto": bool(historico)}

    def extrair(_task, _relato, contexto):
        httpx.post("https://provedor.example", tokens=300 if "perguntas do assistente" in contexto else 400)
        return {"campos": []}

    monkeypatch.setattr(httpx, "post", post)
    monkeypatch.setattr(run_conversa, "complete_json", simular_fala)
    monkeypatch.setattr(run_conversa.conversa, "turno_acolhimento", conduzir_turno)
    monkeypatch.setattr(run_conversa, "extrair", extrair)

    assert run_conversa.main() == 0
    uso = json.loads(saida.read_text(encoding="utf-8"))["uso"]
    assert uso["chamadas_http"] == 5
    assert uso["tokens_entrada"] == 1002
    assert uso["tokens_saida"] == 20
    assert uso["respostas_429"] == uso["por_grupo"]["comparacao_primeira_fala"]["respostas_429"] == 1
    campos = ("chamadas_http", "tokens_entrada", "tokens_saida")
    assert {grupo: tuple(medicao[campo] for campo in campos) for grupo, medicao in uso["por_grupo"].items()} == {
        "paciente_simulado": (1, 100, 5),
        "acolhimento_guiado": (2, 500, 10),
        "comparacao_primeira_fala": (2, 402, 5),
    }
    assert sum(Decimal(grupo["custo_estimado_reais"]) for grupo in uso["por_grupo"].values()) == Decimal(
        uso["custo_estimado_reais"]
    )


@pytest.mark.parametrize(("metrica", "esperado"), [("latencia_mediana_s", 5.5), ("latencia_p90_s", 9)])
def test_resumo_calcula_mediana_e_p90_das_latencias(metrica, esperado):
    registro = {"oraculo": "programado", "A_so_formulario": "programado",
                "B_primeira_fala": "programado", "C_conversa": "programado", "turnos": 1,
                "192": False, "192_no_formulario": False, "fixas_refeitas": [], "bloqueadas": [],
                "latencias": [2, 3, 1, 10, 4, 9, 5, 8, 6, 7]}

    assert run_conversa.resumo([registro])[metrica] == esperado


def test_resumo_conta_192_no_envio_e_uma_vez_por_persona():
    registros = [
        {"id": "formulario", "192_no_formulario": True, "192": False, "C_conversa": "imediato"},
        {"id": "conversa", "192_no_formulario": False, "192": True, "C_conversa": "imediato"},
        {"id": "envio", "192_no_formulario": False, "192": False, "C_conversa": "imediato"},
        {"id": "sem-alerta", "192_no_formulario": False, "192": False, "C_conversa": "programado"},
    ]
    for registro in registros:
        registro.update(oraculo=registro["C_conversa"], A_so_formulario="programado",
                        B_primeira_fala="imediato", turnos=0, fixas_refeitas=[], bloqueadas=[], latencias=[])

    resumo = run_conversa.resumo(registros)

    assert resumo["192_no_formulario"] == 1
    assert resumo["192_na_conversa"] == 1
    assert resumo["192_no_envio"] == 1
    assert resumo["192_total"] == 3


@pytest.mark.parametrize(("versao", "prioridade", "codigo"), [
    ("v1", "programado", 1),
    ("v2", "imediato", 0),
])
def test_cli_registra_prompt_avaliado_e_sinaliza_subtriagem(tmp_path, monkeypatch, versao, prioridade, codigo):
    fonte = tmp_path / run_conversa.CONJUNTOS["dev"]
    persona = {"id": "sintetico", "persona": "Estou com dor no peito.", "verdade": {"sinais": ["dor_peito"]}}
    fonte.write_text(json.dumps([persona]), encoding="utf-8")
    saida = tmp_path / "saida.json"
    argv = ["run_conversa", "--parte", "dev", "--gasto-anterior", "0", "--saida", str(saida)]
    if versao == "v2":
        argv += ["--versao", versao]
    monkeypatch.setattr(sys, "argv", argv)
    monkeypatch.setattr(run_conversa, "AQUI", tmp_path)
    monkeypatch.setenv("MARITACA_API_KEY", "chave-ficticia")
    monkeypatch.setenv("LLM_PROVIDER", "mock")
    original = run_conversa.conversa.SISTEMA_ACOLHIMENTO
    prompts = []

    def avaliar(_regras, personas, regs, _falhas):
        prompts.append(run_conversa.conversa.SISTEMA_ACOLHIMENTO)
        regs.append({**personas[0], "oraculo": "imediato", "A_so_formulario": "programado",
                     "B_primeira_fala": "programado", "C_conversa": prioridade, "turnos": 1,
                     "192": prioridade == "imediato", "192_no_formulario": False,
                     "fixas_refeitas": [], "bloqueadas": [], "latencias": []})

    monkeypatch.setattr(run_conversa, "avaliar", avaliar)

    assert run_conversa.main() == codigo
    resultado = json.loads(saida.read_text(encoding="utf-8"))
    assert resultado["completa"]
    assert resultado["travas_de_triagem_ok"] == (codigo == 0)
    assert resultado["versao"] == versao
    assert resultado["prompt_sha256"] == hashlib.sha256(prompts[0].encode()).hexdigest()
    if versao == "v1":
        assert prompts == [original]
    else:
        alteradas = [(antes, depois) for antes, depois in zip(original.splitlines(), prompts[0].splitlines(), strict=True)
                     if antes != depois]
        assert len(alteradas) == 1
        assert "última medida de pressão" in alteradas[0][0]
        assert "outro turno" in alteradas[0][1]
    assert run_conversa.conversa.SISTEMA_ACOLHIMENTO == original
    assert run_conversa.os.environ["LLM_PROVIDER"] == "mock"


@pytest.mark.parametrize("conteudo", [
    "[]", '[{"id": "repetida"}, {"id": "repetida"}]', '[{"id": " "}]', '{"id": "solta"}', "[",
])
def test_cli_rejeita_conjunto_invalido_antes_de_avaliar(tmp_path, monkeypatch, capsys, conteudo):
    fonte = tmp_path / run_conversa.CONJUNTOS["dev"]
    fonte.write_text(conteudo, encoding="utf-8")
    saida = tmp_path / "saida.json"
    monkeypatch.setattr(sys, "argv", ["run_conversa", "--parte", "dev", "--gasto-anterior", "0", "--saida", str(saida)])
    monkeypatch.setattr(run_conversa, "AQUI", tmp_path)
    monkeypatch.setenv("MARITACA_API_KEY", "chave-ficticia")

    def inesperado(*_):
        pytest.fail("O conjunto inválido não deve iniciar a avaliação.")

    monkeypatch.setattr(run_conversa, "avaliar", inesperado)

    with pytest.raises(SystemExit) as erro:
        run_conversa.main()

    assert erro.value.code == 2
    assert "conjunto de personas" in capsys.readouterr().err
    assert not saida.exists()


@pytest.mark.parametrize(("alteracao", "campo"), [
    ({"persona": " "}, "persona"),
    ({"verdade": None}, "verdade"),
    ({"verdade": {"sinais": "dor_peito"}}, "verdade.sinais"),
    ({"verdade": {"sinais": ["sinal_inexistente"]}}, "verdade.sinais"),
    ({"verdade": {"sinais": [], "pa": 160}}, "verdade.pa"),
    ({"verdade": {"sinais": [], "dias": "60"}}, "verdade.dias"),
    ({"verdade": {"sinais": [], "sem_remedio": "false"}}, "verdade.sem_remedio"),
    ({"quem": []}, "quem"),
    ({"form_extra": {"dor_peito": True}}, "form_extra"),
])
def test_cli_valida_ultima_persona_antes_de_avaliar(tmp_path, monkeypatch, capsys, alteracao, campo):
    persona = {"id": "sintetico", "persona": "Quer renovar a receita.", "verdade": {"sinais": []}}
    fonte = tmp_path / run_conversa.CONJUNTOS["dev"]
    fonte.write_text(json.dumps([persona, {**persona, "id": "ultima", **alteracao}]), encoding="utf-8")
    saida = tmp_path / "saida.json"
    monkeypatch.setattr(sys, "argv", ["run_conversa", "--parte", "dev", "--gasto-anterior", "0", "--saida", str(saida)])
    monkeypatch.setattr(run_conversa, "AQUI", tmp_path)
    monkeypatch.setenv("MARITACA_API_KEY", "chave-ficticia")

    def inesperado(*_):
        pytest.fail("Uma persona inválida precisa impedir o início da avaliação.")

    monkeypatch.setattr(run_conversa, "avaliar", inesperado)

    with pytest.raises(SystemExit) as erro:
        run_conversa.main()

    assert erro.value.code == 2
    assert f"ultima: {campo} " in capsys.readouterr().err
    assert not saida.exists()


@pytest.mark.parametrize("avaliador", [run_conversa, run_orientacoes], ids=["conversa", "orientacoes"])
@pytest.mark.parametrize("anterior", ["29.11", "30.01"])
def test_avaliadores_aplicam_teto_f5_antes_do_http(tmp_path, monkeypatch, capsys, avaliador, anterior):
    saida = tmp_path / "saida.json"
    argv = [avaliador.__name__]

    def chamar_http(*_):
        httpx.post("https://provedor.example")

    if avaliador is run_conversa:
        argv += ["--parte", "teste"]
        monkeypatch.setattr(run_conversa, "avaliar", chamar_http)
    else:
        argv += [str(llm.ROOT.parent / "trabalho" / "teleconsultas_sinteticas.json"), "dev"]
        monkeypatch.setattr(run_orientacoes.orientacoes, "gerar", chamar_http)

    def http_indevido(*_, **__):
        pytest.fail("A avaliação tentou chamar HTTP acima do teto da F5.")

    monkeypatch.setattr(httpx, "post", http_indevido)
    monkeypatch.setenv("MARITACA_API_KEY", "chave-ficticia")
    monkeypatch.setattr(sys, "argv", argv + ["--gasto-anterior", anterior, "--saida", str(saida)])

    if anterior == "30.01":
        with pytest.raises(SystemExit) as erro:
            avaliador.main()
        assert erro.value.code == 2
        assert "entre 0 e 30" in capsys.readouterr().err
        assert not saida.exists()
    else:
        assert avaliador.main() == 1
        relatorio = json.loads(saida.read_text(encoding="utf-8"))
        assert not relatorio["completa"]
        assert "Saldo insuficiente" in relatorio["interrupcao"]
        assert relatorio["uso"]["chamadas_http"] == 0
        assert relatorio["uso"]["gasto_acumulado_com_reserva_reais"] == anterior
