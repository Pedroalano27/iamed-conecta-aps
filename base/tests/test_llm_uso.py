import json
from datetime import date, datetime, timezone
from io import BytesIO
from types import SimpleNamespace
from urllib import request

import httpx
import pytest

from app import llm, orientacoes, saude


@pytest.mark.parametrize(("mensagem", "codigo"), [
    ("Resposta inválida com conteúdo sintético", "ia_indisponivel"),
    ("Teto mensal de IA atingido", "teto_mensal"),
])
def test_falha_do_provedor_chega_ao_diagnostico_sem_expor_conteudo(monkeypatch, mensagem, codigo):
    monkeypatch.setenv("LLM_PROVIDER", "maritaca")
    monkeypatch.setattr(saude, "_ultimo_erro_ia", None)
    falha = llm.LLMIndisponivel(mensagem)

    def indisponivel(*args):
        raise falha

    monkeypatch.setitem(llm.PROVEDORES, "maritaca", indisponivel)
    with pytest.raises(llm.LLMIndisponivel) as erro:
        orientacoes.gerar([{"id": "s1", "falante": "medico", "texto": "Fala sintética"}])
    assert erro.value is falha
    registro = saude._ultimo_erro_ia
    assert set(registro) == {"codigo", "quando"}
    assert registro["codigo"] == codigo
    assert datetime.fromisoformat(registro["quando"]).tzinfo == timezone.utc


def test_medicao_por_etapa_privacidade_e_retentativa(monkeypatch, tmp_path):
    caminho = tmp_path / "uso.jsonl"
    monkeypatch.setenv("ACOLHE_USO_IA", str(caminho))
    monkeypatch.setenv("ACOLHE_TETO_IA_MES", "")
    monkeypatch.setenv("LLM_PROVIDER", "maritaca")
    monkeypatch.setenv("MARITACA_API_KEY", "credencial-ficticia")
    monkeypatch.setenv("MARITACA_MODEL", "S5-br-sp")
    respostas = iter(("resposta-invalida-sintetica", '{"itens": [], "pendencias": []}'))

    def post(*a, **kw):
        return httpx.Response(200, json={
            "choices": [{"message": {"content": next(respostas)}}],
            "usage": {"prompt_tokens": 100, "completion_tokens": 20},
        })

    monkeypatch.setattr(httpx, "post", post)
    rascunho = orientacoes.gerar([{"id": "s1", "falante": "medico", "texto": "Fala sintética"}])
    assert rascunho["itens"] == []
    linhas = caminho.read_text(encoding="utf-8").splitlines()
    assert len(linhas) == 2
    for linha in linhas:
        reg = json.loads(linha)
        assert set(reg) == {"quando", "etapa", "provedor", "modelo", "tokens_entrada",
                            "tokens_saida", "custo_estimado_reais", "sem_medicao"}
        assert (reg["etapa"], reg["provedor"], reg["modelo"]) == ("orientacoes", "maritaca", "S5-br-sp")
        assert reg["tokens_entrada"] == 100 and reg["tokens_saida"] == 20
        assert all(t not in linha for t in ("Fala sintética", "s1", "credencial-ficticia", "resposta-invalida"))


def test_teto_interrompe_retentativa_e_preserva_mock_e_replay(monkeypatch, tmp_path):
    monkeypatch.setenv("ACOLHE_USO_IA", str(tmp_path / "uso.jsonl"))
    monkeypatch.setenv("ACOLHE_TETO_IA_MES", "0.001")
    monkeypatch.setenv("IA_PRECO_ENTRADA_MTOK", "1")
    monkeypatch.setenv("IA_PRECO_SAIDA_MTOK", "0")
    monkeypatch.setenv("LLM_PROVIDER", "maritaca")
    monkeypatch.setenv("MARITACA_API_KEY", "credencial-ficticia")
    chamadas = []

    def post(*a, **kw):
        chamadas.append(1)
        return httpx.Response(200, json={
            "choices": [{"message": {"content": "inválido"}}],
            "usage": {"prompt_tokens": 1000, "completion_tokens": 0},
        })

    monkeypatch.setattr(httpx, "post", post)
    esquema = {"type": "object"}
    with pytest.raises(llm.LLMIndisponivel, match="Teto mensal de IA atingido"):
        llm.complete_json("Instrução", "Fala sintética", esquema)
    monkeypatch.setenv("LLM_PROVIDER", "mock")
    assert llm.complete_json("Instrução", "Fala sintética", esquema) == ({}, "mock")
    monkeypatch.setenv("LLM_PROVIDER", "replay")
    monkeypatch.setattr(llm, "_cache_get", lambda _: {"ok": True})
    assert llm.complete_json("Instrução", "Fala sintética", esquema) == ({"ok": True}, "replay")
    assert chamadas == [1]
    assert len((tmp_path / "uso.jsonl").read_text(encoding="utf-8").splitlines()) == 1


def test_resumo_separa_mes_e_periodo_e_preserva_preco_historico(monkeypatch, tmp_path):
    from app import uso_ia

    monkeypatch.setenv("ACOLHE_USO_IA", str(tmp_path / "uso.jsonl"))
    agora = iter(datetime(2026, mes, 2, tzinfo=timezone.utc) for mes in (11, 12, 12, 12))
    monkeypatch.setattr(uso_ia, "_agora", lambda: next(agora))
    monkeypatch.setenv("IA_PRECO_ENTRADA_MTOK", "1")
    monkeypatch.setenv("IA_PRECO_SAIDA_MTOK", "2")
    uso_ia.registrar("acolhimento", "maritaca", "S5-br-sp", 1000, 1000)
    monkeypatch.setenv("IA_PRECO_ENTRADA_MTOK", "4")
    uso_ia.registrar("conversa", "maritaca", "S5-br-sp", 1000, 1000)
    geral = uso_ia.resumo()
    assert geral["total"] == {"chamadas": 2, "tokens_entrada": 2000, "tokens_saida": 2000,
                              "custo_estimado_reais": "0.009", "sem_medicao": 0}
    assert geral["mes"]["referencia"] == "2026-12"
    assert geral["mes"]["chamadas"] == 1 and geral["mes"]["custo_estimado_reais"] == "0.006"
    assert geral["mes"]["por_etapa"] == {"conversa": geral["por_etapa"]["conversa"]}
    assert uso_ia.resumo(desde=date(2026, 12, 1))["total"] == geral["por_etapa"]["conversa"]


def test_provedores_incluem_cache_do_anthropic_e_raciocinio_do_gemini(monkeypatch, tmp_path):
    from app import uso_ia

    monkeypatch.setenv("ACOLHE_USO_IA", str(tmp_path / "uso.jsonl"))
    monkeypatch.setenv("ACOLHE_TETO_IA_MES", "")
    monkeypatch.delenv("IA_PRECO_ENTRADA_MTOK", raising=False)
    monkeypatch.delenv("IA_PRECO_SAIDA_MTOK", raising=False)
    gemini = SimpleNamespace(usage_metadata=SimpleNamespace(
        prompt_token_count=20, candidates_token_count=10, thoughts_token_count=2,
    ))
    anthropic = SimpleNamespace(usage=SimpleNamespace(
        input_tokens=20, cache_creation_input_tokens=3, cache_read_input_tokens=7, output_tokens=10,
    ))
    llm._chamar_medido("gemini", "modelo-teste", llm._tokens_gemini, lambda: gemini)
    llm._chamar_medido("anthropic", "modelo-teste", llm._tokens_anthropic, lambda: anthropic)
    monkeypatch.setenv("LLM_PROVIDER", "ollama")
    monkeypatch.setattr(request, "urlopen", lambda *a, **kw: BytesIO(json.dumps({
        "message": {"content": "{}"}, "prompt_eval_count": 30, "eval_count": 9,
    }).encode()))
    assert llm.complete_json("Instrução", "Sintético", {}) == ({}, "ao_vivo")
    assert uso_ia.resumo()["total"] == {"chamadas": 3, "tokens_entrada": 80, "tokens_saida": 31,
                                       "custo_estimado_reais": "0.00015275", "sem_medicao": 0}


def test_maritaca_conta_erro_sem_tokens_como_medicao_incompleta(monkeypatch, tmp_path):
    from app import uso_ia

    monkeypatch.setenv("ACOLHE_USO_IA", str(tmp_path / "uso.jsonl"))
    monkeypatch.setenv("ACOLHE_TETO_IA_MES", "")
    monkeypatch.setenv("LLM_PROVIDER", "maritaca")
    monkeypatch.setenv("MARITACA_API_KEY", "credencial-ficticia")
    monkeypatch.setattr(httpx, "post", lambda *a, **kw: httpx.Response(429, text="Resposta sintética"))
    monkeypatch.setattr(llm, "_ESPERAS_MARITACA", (0, 0))
    with pytest.raises(llm.LLMIndisponivel, match="limite de requisições"):
        llm.complete_json("Instrução", "Sintético", {})
    total = uso_ia.resumo()["total"]
    assert total["chamadas"] == total["sem_medicao"] == 3  # 1 chamada + 2 novas tentativas
    assert total["tokens_entrada"] == total["tokens_saida"] == 0


def test_teto_preserva_192_e_envia_relato_para_revisao_manual(monkeypatch, tmp_path):
    from app import main

    monkeypatch.setenv("ACOLHE_USO_IA", str(tmp_path / "uso.jsonl"))
    monkeypatch.setenv("ACOLHE_TETO_IA_MES", "0")
    monkeypatch.setenv("LLM_PROVIDER", "maritaca")
    monkeypatch.setenv("MARITACA_API_KEY", "credencial-ficticia")
    monkeypatch.setattr(main.audit, "registrar", lambda *a, **kw: {"hash": "0" * 64})
    monkeypatch.setattr(httpx, "post", lambda *a, **kw: pytest.fail("provedor chamado com teto atingido"))

    alarmes = {pid: "nao" for pid in main._regras_has()["alarmes"]}
    for respostas in ({**alarmes, "dor_peito": "sim"}, {**alarmes, "dor_peito": "nao_sei"}):
        a = main.Acolhimento(consentimento=True, relato="Gostaria de conversar com a equipe.", alarmes=respostas)
        tarefas = main.BackgroundTasks()
        r = main.acolhe_entrada(a, tarefas)
        item = main.FILA[r["id"]]
        assert r["prioridade"] == item["decisao_so_formulario"]
        assert r["ligar_192"] is (respostas["dor_peito"] == "sim")
        if r["ligar_192"]:
            assert item["ia_em_andamento"] and item["erro_ia"] is None
            for t in tarefas.tasks:
                t.func(*t.args, **t.kwargs)
        assert item["decisao"]["prioridade"] == r["prioridade"]
        assert "Teto mensal de IA atingido" in item["erro_ia"]
        assert item["relato_mascarado"] == a.relato
        assert any("Ler o relato hoje" in t["tarefa"] for t in item["decisao"]["tarefas"])
