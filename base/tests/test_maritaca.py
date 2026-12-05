import json
import runpy
import traceback

import httpx
import pytest

from app import llm


CHAVE_FICTICIA = "chave-ficticia-apenas-para-testes"
ESQUEMA = {
    "type": "object",
    "properties": {"respostas": {"type": "array", "items": {
        "type": "object",
        "properties": {"texto": {"type": ["string", "null"]}, "estado": {"enum": ["ok"]}},
        "required": ["texto", "estado"],
        "additionalProperties": False,
    }}},
    "required": ["respostas"],
    "additionalProperties": False,
}
DADOS = {"respostas": [{"texto": None, "estado": "ok"}, {"texto": "ação", "estado": "ok"}]}


def resposta_json(texto):
    return httpx.Response(200, json={"choices": [{"message": {"content": texto}, "finish_reason": "stop"}]})


@pytest.fixture
def simular_maritaca(monkeypatch, tmp_path):
    monkeypatch.setenv("LLM_PROVIDER", "maritaca")
    monkeypatch.setenv("MARITACA_API_KEY", CHAVE_FICTICIA)
    monkeypatch.delenv("MARITACA_MODEL", raising=False)
    monkeypatch.delenv("MARITACA_BASE_URL", raising=False)
    monkeypatch.setenv("LLM_RECORD", "0")
    monkeypatch.setenv("ACOLHE_USO_IA", str(tmp_path / "uso.jsonl"))
    monkeypatch.setenv("ACOLHE_TETO_IA_MES", "")

    monkeypatch.setattr(llm, "_ESPERAS_MARITACA", (0, 0))

    def configurar(*respostas):
        chamadas = []
        fila = iter(respostas)

        def post(url, **kwargs):
            chamadas.append((url, kwargs))
            resposta = next(fila, respostas[-1])  # falha passageira se repete nas novas tentativas
            if isinstance(resposta, Exception):
                raise resposta
            return resposta

        monkeypatch.setattr(httpx, "post", post)
        return chamadas

    return configurar


def test_maritaca_registra_e_reproduz_resposta(monkeypatch, simular_maritaca, tmp_path):
    chamadas = simular_maritaca(resposta_json(json.dumps(DADOS)))
    monkeypatch.setattr(llm, "CACHE", tmp_path)
    monkeypatch.setenv("LLM_RECORD", "1")
    assert llm.complete_json("Instrução", "Entrada sintética", ESQUEMA) == (DADOS, "ao_vivo")
    url, pedido = chamadas[0]
    assert url == "https://chat.maritaca.ai/api/chat/completions"
    assert pedido["timeout"] == 60
    assert pedido["headers"]["Authorization"] == f"Bearer {CHAVE_FICTICIA}"
    assert pedido["json"]["model"] == "S5-br-sp"
    assert pedido["json"]["response_format"] == {"type": "json_object"}
    assert pedido["json"]["messages"][-1] == {"role": "user", "content": "Entrada sintética"}
    monkeypatch.setenv("LLM_PROVIDER", "replay")
    assert llm.complete_json("Instrução", "Entrada sintética", ESQUEMA) == (DADOS, "replay")
    assert len(chamadas) == 1


@pytest.mark.parametrize("conteudo", [
    "JSON inválido",
    '[{"respostas": []}]',
    '{"respostas": [{"texto": true, "estado": "ok"}]}',
    '{"respostas": [{"texto": null, "estado": "invalido"}]}',
    '{"respostas": [{"texto": null}]}',
    '{"respostas": [{"texto": null, "estado": "ok", "extra": true}]}',
])
def test_maritaca_repete_resposta_invalida(conteudo, simular_maritaca):
    chamadas = simular_maritaca(resposta_json(conteudo), resposta_json(json.dumps(DADOS)))
    assert llm.complete_json("Instrução", "Sintético", ESQUEMA) == (DADOS, "ao_vivo")
    assert len(chamadas) == 2


def test_maritaca_recorre_a_instrucao_quando_formato_e_recusado(monkeypatch, simular_maritaca):
    monkeypatch.setenv("MARITACA_MODEL", "sabia-4-br-sp")
    monkeypatch.setenv("MARITACA_BASE_URL", "https://provedor.example/api/")
    chamadas = simular_maritaca(
        httpx.Response(400, json={"error": {"param": "response_format"}}),
        resposta_json(f"```json\n{json.dumps(DADOS)}\n```"),
    )
    assert llm.complete_json("Instrução", "Sintético", ESQUEMA) == (DADOS, "ao_vivo")
    assert len(chamadas) == 2
    url, pedido = chamadas[1]
    assert url == "https://provedor.example/api/chat/completions"
    assert pedido["json"]["model"] == "sabia-4-br-sp"
    assert "response_format" not in pedido["json"]
    assert "respostas" in pedido["json"]["messages"][0]["content"]


@pytest.mark.parametrize(("falha", "mensagem"), [
    (httpx.Response(401, text=CHAVE_FICTICIA), "autenticação"),
    (httpx.Response(429, text=CHAVE_FICTICIA), "limite"),
    (httpx.Response(503, text=CHAVE_FICTICIA), "503"),
    (httpx.ReadTimeout(CHAVE_FICTICIA), "tempo"),
    (httpx.ConnectError(CHAVE_FICTICIA), "conexão"),
])
def test_maritaca_falha_sem_expor_chave(falha, mensagem, simular_maritaca, caplog):
    chamadas = simular_maritaca(falha)
    with pytest.raises(llm.LLMIndisponivel, match=mensagem) as erro:
        llm.complete_json("Instrução", "Sintético", ESQUEMA)
    assert CHAVE_FICTICIA not in "".join(traceback.format_exception(erro.value))
    assert CHAVE_FICTICIA not in caplog.text
    passageira = mensagem in ("limite", "503", "conexão")  # rede, 429 e 5xx têm 2 novas tentativas
    assert len(chamadas) == (3 if passageira else 1)


def test_maritaca_duas_respostas_invalidas_nao_sao_gravadas(monkeypatch, simular_maritaca):
    chamadas = simular_maritaca(resposta_json(CHAVE_FICTICIA), resposta_json(CHAVE_FICTICIA))
    monkeypatch.setenv("LLM_RECORD", "1")
    monkeypatch.setattr(llm, "_cache_put", lambda *_: pytest.fail("resposta inválida gravada"))
    with pytest.raises(llm.LLMIndisponivel, match="JSON") as erro:
        llm.complete_json("Instrução", "Sintético", ESQUEMA)
    assert CHAVE_FICTICIA not in "".join(traceback.format_exception(erro.value))
    assert len(chamadas) == 2


def test_maritaca_repete_resposta_truncada_mesmo_com_json_valido(simular_maritaca):
    truncada = httpx.Response(200, json={"choices": [{"message": {"content": json.dumps(DADOS)},
                                                    "finish_reason": "length"}]})
    chamadas = simular_maritaca(truncada, resposta_json(json.dumps(DADOS)))
    assert llm.complete_json("Instrução", "Sintético", ESQUEMA) == (DADOS, "ao_vivo")
    assert len(chamadas) == 2


def test_maritaca_sem_chave_nao_chama_http(monkeypatch, simular_maritaca):
    chamadas = simular_maritaca()
    monkeypatch.delenv("MARITACA_API_KEY")
    with pytest.raises(llm.LLMIndisponivel, match="MARITACA_API_KEY"):
        llm.complete_json("Instrução", "Sintético", ESQUEMA)
    assert not chamadas


@pytest.mark.parametrize(("resposta", "codigo", "prefixo"), [
    (resposta_json('{"ok": true}'), 0, "ok S5-br-sp "),
    (resposta_json(CHAVE_FICTICIA), 1, "A Maritaca devolveu JSON inválido"),
])
def test_smoke_maritaca_faz_uma_chamada(resposta, codigo, prefixo, simular_maritaca, capsys):
    chamadas = simular_maritaca(resposta)
    smoke = runpy.run_path(str(llm.ROOT / "tools" / "smoke_maritaca.py"))
    assert smoke["main"]() == codigo
    saida = capsys.readouterr()
    assert saida.out.startswith(prefixo)
    assert CHAVE_FICTICIA not in saida.out + saida.err
    assert len(chamadas) == 1
