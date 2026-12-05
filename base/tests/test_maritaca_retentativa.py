"""Falhas passageiras da Maritaca (rede, 429, 5xx) têm nova tentativa; timeout e 401 falham na hora."""
import json

import httpx
import pytest

from app import llm


def _ok(conteudo):
    return httpx.Response(200, json={"choices": [{"message": {"content": json.dumps(conteudo)}}],
                                     "usage": {"prompt_tokens": 10, "completion_tokens": 5}})


@pytest.fixture
def maritaca(monkeypatch, tmp_path):
    monkeypatch.setenv("ACOLHE_USO_IA", str(tmp_path / "uso.jsonl"))
    monkeypatch.setenv("ACOLHE_TETO_IA_MES", "")
    monkeypatch.setenv("MARITACA_API_KEY", "credencial-ficticia")
    esperas = []
    monkeypatch.setattr(llm.time, "sleep", esperas.append)

    def instalar(*respostas):
        fila = list(respostas)
        chamadas = []

        def post(*a, **kw):
            chamadas.append(1)
            r = fila.pop(0)
            if isinstance(r, Exception):
                raise r
            return r

        monkeypatch.setattr(httpx, "post", post)
        return chamadas, esperas

    return instalar


@pytest.mark.parametrize("falha", [httpx.Response(503), httpx.Response(429, headers={"Retry-After": "2"}),
                                   httpx.ConnectError("caiu"), httpx.RemoteProtocolError("fechou")])
def test_falha_passageira_tem_nova_tentativa(maritaca, falha):
    chamadas, esperas = maritaca(falha, _ok({"ok": True}))
    assert llm._maritaca_json("Teste", "Sintético", {"type": "object"}) == {"ok": True}
    assert len(chamadas) == 2 and len(esperas) == 1 and 1.0 <= esperas[0] <= 5.0


def test_desiste_depois_de_tres_tentativas(maritaca):
    chamadas, esperas = maritaca(httpx.Response(502), httpx.Response(502), httpx.Response(502))
    with pytest.raises(llm.LLMIndisponivel, match="502"):
        llm._maritaca_json("Teste", "Sintético", {"type": "object"})
    assert len(chamadas) == 3 and len(esperas) == 2


@pytest.mark.parametrize("falha,motivo", [(httpx.ReadTimeout("lento"), "tempo de resposta"),
                                          (httpx.Response(401), "autenticação")])
def test_timeout_e_chave_errada_nao_repetem(maritaca, falha, motivo):
    chamadas, esperas = maritaca(falha)
    with pytest.raises(llm.LLMIndisponivel, match=motivo):
        llm._maritaca_json("Teste", "Sintético", {"type": "object"})
    assert len(chamadas) == 1 and esperas == []
