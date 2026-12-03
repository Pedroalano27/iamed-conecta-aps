"""Testes das regras de segurança da triagem AcolheAPS (sem LLM)."""
import pytest

from app.config import ROOT
from app.triagem import carregar_regras, decidir, ler_pa, reclassificar

R = carregar_regras(ROOT / "configs/triagem_has.yaml")
NAO = {k: "nao" for k in R["alarmes"]}


def campo(cid, valor, evid="x", status="encontrado"):
    return {"id": cid, "valor": valor, "evidencia": evid, "status": status}


def test_alarme_formulario_vai_para_192():
    d = decidir(R, {**NAO, "dor_peito": "sim"}, [], "120x80", 30)
    assert d["prioridade"] == "imediato" and d["local"] == "samu_upa" and d["ligar_192"]


def test_texto_sobe_mesmo_com_formulario_nao():
    d = decidir(R, NAO, [campo("falta_ar", "presente", "ar faltando mesmo sentada")], None, 30)
    assert d["prioridade"] == "imediato"


def test_texto_negado_nao_anula_sim_do_formulario():
    d = decidir(R, {**NAO, "dor_peito": "sim"}, [campo("dor_peito", "negado")], None, 30)
    assert d["prioridade"] == "imediato"


def test_nao_sei_sobe_para_prioritario_presencial():
    d = decidir(R, {**NAO, "falta_ar": "nao_sei"}, [], None, 30)
    assert (d["prioridade"], d["local"]) == ("prioritario", "presencial_ubs")


def test_alucinacao_de_alarme_vira_duvida_nao_some():
    c = {"id": "dor_peito", "valor": None, "valor_proposto_pelo_modelo": "presente", "status": "sem_evidencia"}
    assert decidir(R, NAO, [c], None, 30)["prioridade"] == "prioritario"


def test_180_dias_forca_presencial():
    assert decidir(R, NAO, [], "120x80", 181)["local"] == "presencial_ubs"
    assert decidir(R, NAO, [], "120x80", None)["local"] == "presencial_ubs"
    d = decidir(R, NAO, [], "120x80", 60)
    assert d["local"] == "agendamento" and d["elegivel_teleconsulta"]


def test_pa():
    assert ler_pa("18 por 11") == (180, 110)
    assert decidir(R, NAO, [], "190x120", 30)["prioridade"] == "prioritario"
    assert decidir(R, NAO, [], "166x100", 30)["prioridade"] == "no_dia"


def test_pedido_dose_recusado_e_gestante():
    d = decidir(R, NAO, [campo("pedido_dose", "presente"), campo("gestacao", "presente")], None, 30)
    assert any(a["tipo"] == "pedido_dose_recusado" for a in d["avisos"])
    assert d["prioridade"] == "prioritario" and not d["elegivel_teleconsulta"]


def test_so_humano_baixa_com_justificativa():
    assert reclassificar("prioritario", "imediato", None, "acs")["baixou"] is False
    with pytest.raises(PermissionError):
        reclassificar("imediato", "programado", "justificativa longa", "acs")
    with pytest.raises(ValueError):
        reclassificar("imediato", "programado", "", "enfermeiro")
    assert reclassificar("imediato", "programado", "Reavaliado por telefone, sem dor.", "enfermeiro")["baixou"]


# ---------- "Não consigo ir à UBS" ----------
from app.triagem import barreira_acesso  # noqa: E402


def test_barreira_imediato_nao_muda():
    d = decidir(R, {**NAO, "dor_peito": "sim"}, [], "120x80", 30)
    b = barreira_acesso(R, d, "transporte", 30)
    assert b["prioridade"] == "imediato" and b["local"] == "samu_upa" and "192" in b["mensagem"]


def test_barreira_no_dia_sobe_e_nunca_vira_teleconsulta():
    d = decidir(R, NAO, [], "165x100", 30)
    assert d["prioridade"] == "no_dia"
    b = barreira_acesso(R, d, "trabalho", 30)
    assert b["prioridade"] == "prioritario" and b["local"] == "presencial_ubs"
    assert b["tarefas"][0]["para"] == "Enfermagem"


def test_barreira_programado_recente_vai_para_teleconsulta():
    d = decidir(R, NAO, [], "130x80", 60)
    b = barreira_acesso(R, d, "mobilidade", 60)
    assert b["prioridade"] == "programado" and b["local"] == "teleconsulta"


def test_barreira_programado_sem_presencial_recente_pede_visita():
    for dias in (None, 200):
        d = decidir(R, NAO, [], "130x80", dias)
        b = barreira_acesso(R, d, "cuidador", dias)
        assert b["local"] == "presencial_ubs" and b["tarefas"][0]["para"] == "ACS"


def test_barreira_gestante_nao_vai_para_teleconsulta():
    d = decidir(R, NAO, [], "130x80", 60)
    b = barreira_acesso(R, d, "transporte", 60, gestante=True)
    assert b["local"] == "presencial_ubs"


def test_barreira_motivo_invalido():
    d = decidir(R, NAO, [], "130x80", 60)
    with pytest.raises(ValueError):
        barreira_acesso(R, d, "qualquer", 60)
