"""Testes do pipeline sem chamar LLM (simula a resposta do modelo)."""
import app.extract as ex
from app import audit, pii, rules
from app.config import load_task
from app.rag import indice

TEXTO = ("Paciente refere dor no joelho direito há 4 meses. Nega alergias. "
         "CPF 123.456.789-09, tel (62) 99999-1234. Combinado fisioterapia.")


def fake_llm(system, user, schema):
    return {
        "motivo": {"valor": "dor no joelho direito", "evidencia": "dor no joelho direito", "status": "encontrado"},
        "duracao": {"valor": "há 4 meses", "evidencia": "há 4 meses", "status": "encontrado"},
        "medicacoes": {"valor": None, "evidencia": None, "status": "ausente"},
        "alergias": {"valor": "nega alergias", "evidencia": "Nega alergias", "status": "encontrado"},
        # ALUCINAÇÃO: exame que não existe no texto
        "exames": {"valor": "ressonância magnética normal", "evidencia": "ressonância magnética sem alterações", "status": "encontrado"},
        "conduta": {"valor": "fisioterapia", "evidencia": "Combinado fisioterapia", "status": "encontrado"},
    }, "teste"


def test_extracao_bloqueia_alucinacao(monkeypatch):
    monkeypatch.setattr(ex, "complete_json", fake_llm)
    r = ex.extrair(load_task(), TEXTO)
    c = {x["id"]: x for x in r["campos"]}
    assert c["motivo"]["status"] == "encontrado" and c["motivo"]["posicao"]
    assert c["exames"]["status"] == "sem_evidencia" and c["exames"]["valor"] is None
    assert c["exames"]["valor_proposto_pelo_modelo"] == "ressonância magnética normal"
    assert r["bloqueados"] == 1
    assert "Exames já realizados" in r["pendencias_obrigatorias"]
    assert "123.456.789-09" not in r["texto"] and "[CPF]" in r["texto"]


def test_pii():
    t, achados = pii.mascarar(TEXTO)
    assert "[CPF]" in t and "[TELEFONE]" in t and len(achados) >= 2


def test_regras_negacao():
    rs = rules.carregar(load_task().path("configs/regras_exemplo.yaml"))
    assert any(a["id"] == "sinal_alarme_dor_toracica" for a in rules.avaliar(rs, "relata dor no peito ao esforço"))
    assert not any(a["id"] == "sinal_alarme_dor_toracica" for a in rules.avaliar(rs, "nega dor no peito"))


def test_rag_cita_pagina():
    res = indice(str(load_task().path("data/corpus"))).buscar("exames de imagem joelho fisioterapia")
    assert res and res[0]["arquivo"] == "LEIA-ME.md" and res[0]["pagina"] == 1


def test_auditoria(tmp_path, monkeypatch):
    monkeypatch.setattr(audit, "LOG", tmp_path / "a.jsonl")
    audit.registrar("x", "u", {"a": 1}); audit.registrar("y", "u", {"b": 2})
    assert audit.verificar_integridade()


def test_evidencia_com_elipse_e_fragmento_inventado():
    fonte = ex._norm("a mão direita ficou boba a xícara caiu no chão o braço dela arriou e a língua enrolou")
    assert ex._verifica("a mão direita ficou boba [...] a língua enrolou", fonte) == 100
    assert ex._verifica("a mão direita ficou boba ... ela desmaiou no banheiro", fonte) < ex.LIMIAR_EVIDENCIA


def test_status_ausente_com_valor_afirmado_nao_vira_negado(monkeypatch):
    from app import main
    task = load_task(main.ACOLHE_TASK)
    alarme = next(c for c in task.campos if c.tipo == "estado")
    monkeypatch.setattr(ex, "complete_json", lambda *a, **k: ({alarme.id: {"valor": "negado", "evidencia": None, "status": "ausente"}}, "teste"))
    c = {x["id"]: x for x in ex.extrair(task, "Estou com dor de cabeça.")["campos"]}
    assert c[alarme.id]["valor"] == "nao_informado"
