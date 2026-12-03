"""Rascunho pós-teleconsulta: ancoragem, números inventados, fala do paciente, aprovação por versão, envio idempotente."""
import pytest

import app.orientacoes as o

SEGS = [
    {"id": "s1", "falante": "medico", "texto": "Vamos manter a losartana, tá? E volta aqui em trinta dias pra gente ver."},
    {"id": "s2", "falante": "paciente", "texto": "Então vou tomar dois comprimidos de manhã."},
    {"id": "s3", "falante": "medico", "texto": "Se tiver dor no peito ou falta de ar, liga 192 na hora."},
    {"id": "s4", "falante": "medico", "texto": "E o anlodipino [inaudível] à noite."},
]


def fake(system, user, schema):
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
    assert e1 is e2 and e1["estado"] == "enviado"
    assert "aprovacao_invalidada" in R.eventos
