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


def test_180_dias_permite_teleconsulta_com_aviso_cfm():
    for dias in (180, 181, None):
        d = decidir(R, NAO, [], "120x80", dias)
        assert d["local"] == "agendamento" and d["elegivel_teleconsulta"]
        assert d["orientar_presencial_pos_tele"] is True
        assert any(a["tipo"] == "acompanhamento_presencial_cfm" for a in d["avisos"])
    d = decidir(R, NAO, [], "120x80", 60)
    assert d["local"] == "agendamento" and d["elegivel_teleconsulta"]
    assert d["orientar_presencial_pos_tele"] is False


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


def test_barreira_no_dia_nao_sobe_e_segue_regra_180d():
    d = decidir(R, NAO, [], "165x100", 30)
    assert d["prioridade"] == "no_dia"
    b = barreira_acesso(R, d, "trabalho", 30)
    assert b["prioridade"] == "no_dia" and b["local"] == "teleconsulta"
    b = barreira_acesso(R, decidir(R, NAO, [], "165x100", None), "trabalho", None)
    assert b["prioridade"] == "no_dia" and b["local"] == "teleconsulta"
    assert any(m["regra"] == "presencial_180d" for m in b["motivos"])


def test_barreira_prioritario_enfermagem_decide_mas_pa_muito_alta_e_presencial():
    d = decidir(R, {**NAO, "falta_ar": "nao_sei"}, [], "130x80", 30)
    b = barreira_acesso(R, d, "transporte", 30)
    assert b["prioridade"] == "prioritario" and "presencial ou teleconsulta" in b["tarefas"][0]["detalhe"]
    d = decidir(R, NAO, [], "185x100", 30)
    b = barreira_acesso(R, d, "transporte", 30)
    assert "presencial garantida" in b["tarefas"][0]["detalhe"]


def test_barreira_programado_recente_vai_para_teleconsulta():
    d = decidir(R, NAO, [], "130x80", 60)
    b = barreira_acesso(R, d, "mobilidade", 60)
    assert b["prioridade"] == "programado" and b["local"] == "teleconsulta"


def test_barreira_programado_sem_presencial_recente_orienta_presencial_cfm():
    for dias in (None, 200):
        d = decidir(R, NAO, [], "130x80", dias)
        b = barreira_acesso(R, d, "cuidador", dias)
        assert b["local"] == "teleconsulta"
        assert "2.314/2022" in b["tarefas"][0]["detalhe"]


def test_barreira_gestante_nao_vai_para_teleconsulta():
    d = decidir(R, NAO, [], "130x80", 60)
    b = barreira_acesso(R, d, "transporte", 60, gestante=True)
    assert b["local"] == "presencial_ubs"


def test_barreira_motivo_invalido():
    d = decidir(R, NAO, [], "130x80", 60)
    with pytest.raises(ValueError):
        barreira_acesso(R, d, "qualquer", 60)


# ---------- Revisão clínica do Godoy (03/12) ----------
def test_pa_180_120_sem_sintoma_e_prioritario_com_presencial_garantida():
    d = decidir(R, NAO, [], "182x100", 30)
    assert d["prioridade"] == "prioritario" and not d["ligar_192"]
    assert any("PRESENCIAL garantida" in t["tarefa"] for t in d["tarefas"])
    assert decidir(R, NAO, [], "175x115", 30)["prioridade"] == "no_dia"  # 180/110 deixou de ser o limiar


def test_cefaleia_subita_sozinha_e_prioritaria():
    d = decidir(R, {**NAO, "dor_cabeca_subita_forte": "sim"}, [], "130x80", 30)
    assert d["prioridade"] == "prioritario" and not d["ligar_192"]


def test_cefaleia_subita_com_pa_alta_ou_risco_alto_vai_para_192():
    assert decidir(R, {**NAO, "dor_cabeca_subita_forte": "sim"}, [], "165x100", 30)["prioridade"] == "imediato"
    d = decidir(R, {**NAO, "dor_cabeca_subita_forte": "sim", "risco_alto": "sim"}, [], None, 30)
    assert d["prioridade"] == "imediato" and d["risco_alto"]


def test_perguntas_novas_sobem_para_prioritario():
    for pid in ("urina_inchaco", "palpitacao_tontura"):
        assert decidir(R, {**NAO, pid: "sim"}, [], "130x80", 30)["prioridade"] == "prioritario"


def test_gravidez_no_formulario_e_prioritaria_sem_teleconsulta():
    d = decidir(R, {**NAO, "gestacao": "sim"}, [], "130x80", 30)
    assert d["prioridade"] == "prioritario" and not d["elegivel_teleconsulta"]


def test_risco_alto_sozinho_nao_sobe():
    d = decidir(R, {**NAO, "risco_alto": "sim"}, [], "130x80", 30)
    assert d["prioridade"] == "programado" and d["risco_alto"]


def test_sim_desmentido_pelo_relato_mantem_192_e_sinaliza():
    d = decidir(R, {**NAO, "visao_alterada": "sim"}, [campo("visao_alterada", "negado", "o óculos quebrou, não embaçou")], "130x80", 60)
    assert d["prioridade"] == "imediato" and d["ligar_192"]
    aviso = next(a for a in d["avisos"] if a["tipo"] == "alarme_contradito")
    assert aviso["campos"] == ["visao_alterada"] and aviso["prioridade_sugerida"] == "programado"


def test_pa_baixa_sobe_para_prioritario_mesmo_com_leitura_alta_junto():
    assert decidir(R, NAO, [], "80x50", 30)["prioridade"] == "prioritario"
    d = decidir(R, NAO, [campo("pa_no_texto", "ontem 140x90, hoje 85x55")], None, 30)
    assert d["prioridade"] == "prioritario" and any(m["regra"] == "pa_baixa" for m in d["motivos"])
    assert decidir(R, NAO, [], "120x80", 30)["prioridade"] == "programado"


def test_nao_sei_em_pergunta_de_prioridade_vira_lacuna():
    pid = next(iter(R["perguntas_prioridade"]))
    d = decidir(R, {**NAO, pid: "nao_sei"}, [], "130x80", 30)
    assert d["prioridade"] == "prioritario" and any(l["campo"] == pid for l in d["lacunas"])
