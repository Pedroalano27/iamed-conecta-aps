"""Rascunho pós-teleconsulta: ancoragem, números inventados, fala do paciente, aprovação por versão, envio idempotente."""
import pytest

import app.orientacoes as o

SEGS = [
    {"id": "s1", "falante": "medico", "texto": "Vamos manter a losartana, tá? E volta aqui em trinta dias pra gente ver."},
    {"id": "s2", "falante": "paciente", "texto": "Então vou tomar dois comprimidos de manhã."},
    {"id": "s3", "falante": "medico", "texto": "Se tiver dor no peito ou falta de ar, liga 192 na hora."},
    {"id": "s4", "falante": "medico", "texto": "E o anlodipino [inaudível] à noite."},
]


def fake(system, user, schema, **_):
    return {"itens": [
        {"tipo": "decisao", "texto_paciente": "Continue tomando a losartana.", "segmento": "s1", "evidencia": "Vamos manter a losartana"},
        {"tipo": "retorno", "texto_paciente": "Volte à UBS em 30 dias.", "segmento": "s1", "evidencia": "volta aqui em trinta dias"},
        {"tipo": "orientacao", "texto_paciente": "Tome 2 comprimidos de manhã.", "segmento": "s2", "evidencia": "vou tomar dois comprimidos de manhã"},
        {"tipo": "orientacao", "texto_paciente": "Tome anlodipino 5 mg à noite.", "segmento": "s4", "evidencia": "o anlodipino [inaudível] à noite"},
        {"tipo": "sinal_alerta", "texto_paciente": "Dor no peito ou falta de ar.", "segmento": "s3", "evidencia": "dor no peito ou falta de ar, liga 192 na hora"},
        {"tipo": "orientacao", "texto_paciente": "Faça caminhada.", "segmento": "s3", "evidencia": "faça caminhada todo dia"},
    ], "pendencias": [{"descricao": "Trecho inaudível sobre o anlodipino", "segmento": "s4"}]}, "teste"


@pytest.fixture
def R(monkeypatch):
    monkeypatch.setattr(o, "complete_json", fake)
    eventos = []
    r = o.Rascunhos(lambda ev, u, d: eventos.append(ev))
    r.eventos = eventos
    return r


def test_verificacoes(R):
    r = R.criar("ep1", SEGS)
    st = {i["texto_paciente"]: i for i in r["itens"]}
    assert st["Continue tomando a losartana."]["status"] == "ok"
    assert st["Volte à UBS em 30 dias."]["status"] == "ok"            # "trinta" == 30
    assert "paciente" in " ".join(st["Tome 2 comprimidos de manhã."]["problemas"])  # fala do paciente
    assert any("5" in p for p in st["Tome anlodipino 5 mg à noite."]["problemas"])  # dose inventada
    assert st["Faça caminhada."]["status"] == "bloqueado"            # sem âncora
    assert "[PENDENTE" in r["texto_gerado"] and "2 comprimidos" not in r["texto_gerado"].split("[PENDENTE")[0]
    assert "descarte_transcricao" in R.eventos and "transcricao" not in str(r.get("segmentos", ""))


def test_aprovacao_e_envio(R):
    r = R.criar("ep1", SEGS)
    with pytest.raises(ValueError):  # pendência no texto bloqueia
        R.aprovar(r["id"], r["texto_gerado"], "dra", True)
    limpo = r["texto_gerado"].split("\n\n[PENDENTE")[0]
    r["hash_gerado"] = o.hash_texto(limpo)  # simula rascunho sem pendências
    r["texto_atual"] = limpo
    with pytest.raises(PermissionError):    # sem alteração → exige confirmação reforçada
        R.aprovar(r["id"], limpo + "  \n", "dra", True)
    ap = R.aprovar(r["id"], limpo, "dra", True, confirmacao_reforcada=True)
    assert ap["aprovacao"]["tipo"] == "reforcada_sem_alteracao"
    R.salvar(r["id"], limpo + "\nObs.: trazer a caderneta.", "dra")   # editar depois invalida
    with pytest.raises(PermissionError):
        R.enviar(r["id"], "k1", "dra")
    ap = R.aprovar(r["id"], limpo + "\nObs.: trazer a caderneta.", "dra", True)
    assert ap["aprovacao"]["tipo"] == "normal_com_edicao"
    assert R.enviar(r["id"], "k2", "dra", simular_falha=True)["estado"] == "falha_envio"
    e1 = R.enviar(r["id"], "k3", "dra"); e2 = R.enviar(r["id"], "k3", "dra")
    assert e2.get("repetido") and {k: v for k, v in e2.items() if k != "repetido"} == e1 and e1["estado"] == "enviado"
    assert "aprovacao_invalidada" in R.eventos


# ---------- Travas da revisão clínica (Godoy 03/12) ----------
def test_remedio_nao_citado_pelo_medico_bloqueia(monkeypatch):
    def f(system, user, schema, **_):
        return {"itens": [
            {"tipo": "decisao", "texto_paciente": "Troque a losartana por enalapril.", "segmento": "s1", "evidencia": "Vamos manter a losartana"},
            {"tipo": "sinal_alerta", "texto_paciente": "Dor no peito ou falta de ar.", "segmento": "s3", "evidencia": "dor no peito ou falta de ar, liga 192 na hora"},
        ], "pendencias": []}, "teste"
    monkeypatch.setattr(o, "complete_json", f)
    r = o.gerar(SEGS)
    item = r["itens"][0]
    assert item["status"] == "bloqueado" and any("enalapril" in p for p in item["problemas"])


def test_sem_sinais_de_alerta_vira_pendencia(monkeypatch):
    def f(system, user, schema, **_):
        return {"itens": [{"tipo": "decisao", "texto_paciente": "Continue tomando a losartana.", "segmento": "s1",
                           "evidencia": "Vamos manter a losartana"}], "pendencias": []}, "teste"
    monkeypatch.setattr(o, "complete_json", f)
    r = o.gerar(SEGS)
    assert any("192" in p["descricao"] for p in r["pendencias"])


def test_aprovar_sem_192_e_recusado(R):
    r = R.criar("ep1", SEGS)
    with pytest.raises(ValueError, match="192"):
        R.aprovar(r["id"], "O que foi decidido:\n- Continue tomando a losartana.", "dra", True)


# ---------- revisão cruzada 03/12: verificador, mascaramento e cache ----------
def _um_item(texto, seg, evid, extra=()):
    def f(system, user, schema, **_):
        f.user = user
        return {"itens": [{"tipo": "orientacao", "texto_paciente": texto, "segmento": seg, "evidencia": evid},
                          *extra], "pendencias": []}, "teste"
    return f


def test_evidencia_vazia_nao_ancora(monkeypatch):
    monkeypatch.setattr(o, "complete_json", _um_item("Continue a losartana.", "s1", ""))
    assert o.gerar(SEGS)["itens"][0]["status"] == "bloqueado"


def test_numero_de_outra_fala_nao_sustenta_dose(monkeypatch):
    segs = [{"id": "s1", "falante": "medico", "texto": "Sua pressão está 160 por 100."},
            {"id": "s2", "falante": "medico", "texto": "Continue a losartana do mesmo jeito."}]
    monkeypatch.setattr(o, "complete_json", _um_item("Tome losartana 100 mg.", "s2", "Continue a losartana"))
    item = o.gerar(segs)["itens"][0]
    assert item["status"] == "bloqueado" and any("100" in p for p in item["problemas"])


def test_um_comprimido_quando_o_medico_disse_meio(monkeypatch):
    segs = [{"id": "s1", "falante": "medico", "texto": "Tome meio comprimido de losartana de manhã."}]
    monkeypatch.setattr(o, "complete_json", _um_item("Tome um comprimido de losartana de manhã.", "s1", "comprimido de losartana de manhã"))
    assert o.gerar(segs)["itens"][0]["status"] == "bloqueado"


def test_um_por_dia_dito_pelo_medico_sustenta_um_comprimido(monkeypatch):
    segs = [{"id": "s1", "falante": "medico", "texto": "Volta a tomar normal, um por dia como antes."}]
    monkeypatch.setattr(o, "complete_json", _um_item("Tome um comprimido por dia.", "s1", "um por dia como antes"))
    assert o.gerar(segs)["itens"][0]["status"] == "ok"


def test_transcricao_e_notas_vao_mascaradas_ao_llm(monkeypatch):
    segs = [{"id": "s1", "falante": "medico", "texto": "Anotei o CPF 123.456.789-09, vamos manter a losartana."}]
    f = _um_item("Continue a losartana.", "s1", "vamos manter a losartana")
    monkeypatch.setattr(o, "complete_json", f)
    o.gerar(segs, notas_medico="Contato 123.456.789-09")
    assert "123.456.789-09" not in f.user and "[CPF]" in f.user


def test_cache_so_com_gravacao_explicita_e_descarte_apaga(monkeypatch, tmp_path):
    import app.llm as llm
    monkeypatch.setattr(llm, "CACHE", tmp_path)
    monkeypatch.setattr(llm, "PROVEDORES", {"gemini": lambda s, u, sc: {"itens": [], "pendencias": []}})
    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    monkeypatch.delenv("LLM_RECORD", raising=False)
    monkeypatch.delenv("LLM_RECORD_ORIENTACOES", raising=False)
    R = o.Rascunhos(lambda *a: None)
    R.criar("ep", SEGS)
    assert not list(tmp_path.glob("*.json"))  # padrão: nada de saúde em disco
    monkeypatch.setenv("LLM_RECORD", "1")
    monkeypatch.setenv("LLM_RECORD_ORIENTACOES", "1")
    r = R.criar("ep", SEGS)
    assert len(list(tmp_path.glob("*.json"))) == 1
    R.descartar_trechos(r["id"], "medico")
    assert not list(tmp_path.glob("*.json"))


# ---------- revisão cruzada final 03/12 (Antigravity) ----------
def test_artigo_uma_na_fala_nao_libera_dose_1_inventada(monkeypatch):
    segs = [{"id": "s1", "falante": "medico", "texto": "Tome meio comprimido de losartana e traga uma caderneta."}]
    monkeypatch.setattr(o, "complete_json", _um_item("Tome 1 comprimido de losartana.", "s1", "comprimido de losartana"))
    item = o.gerar(segs)["itens"][0]
    assert item["status"] == "bloqueado" and any("1" in p for p in item["problemas"])


def test_remedio_de_fala_distante_nao_sustenta_e_vizinha_sustenta(monkeypatch):
    segs = [{"id": "s1", "falante": "medico", "texto": "Vamos suspender o atenolol."}] + [
        {"id": f"s{i}", "falante": "paciente", "texto": "Certo."} for i in range(2, 7)] + [
        {"id": "s7", "falante": "medico", "texto": "Tome de manhã."}]
    monkeypatch.setattr(o, "complete_json", _um_item("Tome atenolol de manhã.", "s7", "Tome de manhã"))
    assert o.gerar(segs)["itens"][0]["status"] == "bloqueado"
    segs = [{"id": "s1", "falante": "medico", "texto": "Vou renovar a losartana do mesmo jeito."},
            {"id": "s2", "falante": "paciente", "texto": "E se eu tomar dois?"},
            {"id": "s3", "falante": "medico", "texto": "Não precisa compensar. Volta a tomar normal, um por dia."}]
    monkeypatch.setattr(o, "complete_json", _um_item("Tome a losartana, um comprimido por dia.", "s3", "um por dia"))
    assert o.gerar(segs)["itens"][0]["status"] == "ok"


def test_pa_192_no_texto_nao_vale_como_orientacao_de_ligar_192(R):
    r = R.criar("ep1", SEGS)
    with pytest.raises(ValueError):
        R.aprovar(r["id"], "Sua PA estava 192x100. Continue a losartana.", "dra", True)
