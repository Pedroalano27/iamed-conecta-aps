"""Revisão cruzada 03/12, bugs médios: NER fora do ar, 192 sem esperar a IA, grifo com elipse, auditoria concorrente."""
import threading
import time

import pytest
from fastapi.testclient import TestClient

from app import audit, extract, main, orientacoes, pii, sessao
from app.config import load_task
from app.llm import LLMIndisponivel

ALARMES = list(main._regras_has()["alarmes"])


# ---------- NER fora do ar ----------
def test_ner_fora_do_ar_nao_e_silencioso(monkeypatch):
    monkeypatch.setenv("PII_NER_URL", "http://127.0.0.1:9")  # porta fechada
    monkeypatch.delenv("PII_EXIGIR_NER", raising=False)
    texto, _, estado = pii.mascarar_com_status("Falei com a Maria, CPF 123.456.789-09")
    assert estado == "falhou" and "[CPF]" in texto
    monkeypatch.setenv("PII_NER_URL", "")
    assert pii.mascarar_com_status("oi")[2] == "desligado"


def test_ner_exigido_falha_fechada_e_relato_fica_local(monkeypatch):
    monkeypatch.setenv("PII_NER_URL", "http://127.0.0.1:9")
    monkeypatch.setenv("PII_EXIGIR_NER", "1")
    chamou = []
    monkeypatch.setattr(extract, "complete_json", lambda *a, **k: chamou.append(1) or ({}, "teste"))
    with pytest.raises(LLMIndisponivel):
        extract.extrair(load_task(main.ACOLHE_TASK), "Sou a Maria e estou com dor de cabeça")
    assert not chamou  # nada foi ao provedor
    assert pii.mascarar("Sou a Maria", uso_local=True)[0]  # guardar localmente para a enfermagem continua possível
    monkeypatch.setattr(orientacoes, "complete_json", lambda *a, **k: chamou.append(1) or ({}, "teste"))
    with pytest.raises(LLMIndisponivel):
        orientacoes.gerar([{"id": "s1", "falante": "medico", "texto": "Mantenha a losartana."}])
    assert not chamou


def test_ner_exigido_e_desligado_tambem_falha_fechada(monkeypatch):
    monkeypatch.setenv("PII_NER_URL", "")  # NER nem configurado: exigir não pode virar "só regex" em silêncio
    monkeypatch.setenv("PII_EXIGIR_NER", "1")
    with pytest.raises(pii.NerIndisponivel):
        pii.mascarar_com_status("Sou a Maria")
    assert pii.mascarar("Sou a Maria", uso_local=True)[0]


def test_acolhimento_avisa_quando_ner_caiu(monkeypatch):
    monkeypatch.setattr(main.audit, "registrar", lambda *a, **k: {"hash": "0" * 16})
    monkeypatch.setattr(main, "extrair", lambda *a: {"campos": [], "texto": "relato", "origem_llm": "teste", "ner": "falhou"})
    r = TestClient(main.app).post("/api/acolhe/entrada", json={"consentimento": True, "relato": "dor de cabeça leve",
                                                                "alarmes": {a: "nao" for a in ALARMES}}).json()
    assert any(a["tipo"] == "ner_indisponivel" for a in r["avisos"])


# ---------- 192 não espera a IA ----------
def test_alarme_sim_responde_sem_esperar_a_ia_e_completa_depois(monkeypatch):
    monkeypatch.setattr(main.audit, "registrar", lambda *a, **k: {"hash": "0" * 16})
    ordem = []

    def extrair_lento(*a):
        ordem.append("ia")
        return {"campos": [], "texto": "Aperto no peito", "origem_llm": "teste"}
    monkeypatch.setattr(main, "extrair", extrair_lento)
    main.FILA.clear()
    c = TestClient(main.app)
    a = main.Acolhimento(consentimento=True, relato="Aperto no peito", alarmes={**{k: "nao" for k in ALARMES}, "dor_peito": "sim"})
    # Chamada direta (sem o TestClient, que roda as tarefas de fundo antes de devolver): a IA ainda não rodou.
    tarefas = main.BackgroundTasks()
    r = main.acolhe_entrada(a, tarefas)
    assert r["ligar_192"] and ordem == [] and main.FILA[r["id"]]["ia_em_andamento"]
    for t in tarefas.tasks:
        t.func(*t.args, **t.kwargs)
    item = main.FILA[r["id"]]
    assert ordem == ["ia"] and not item["ia_em_andamento"] and item["decisao"]["prioridade"] == "imediato"
    assert item["extracao"] is not None


# ---------- grifo com elipse ----------
def test_evidencia_com_elipse_tem_uma_posicao_por_trecho(monkeypatch):
    texto = "Aperto no peito desde cedo, suando frio, não tenho falta de ar."
    resp = {c.id: {"valor": None, "evidencia": None, "status": "ausente"} for c in load_task(main.ACOLHE_TASK).campos}
    resp["dor_peito"] = {"valor": "presente", "evidencia": "Aperto no peito [...] suando frio", "status": "encontrado"}
    monkeypatch.setenv("PII_NER_URL", "")
    monkeypatch.setattr(extract, "complete_json", lambda *a, **k: (resp, "teste"))
    campo = next(c for c in extract.extrair(load_task(main.ACOLHE_TASK), texto)["campos"] if c["id"] == "dor_peito")
    trechos = [texto[i:j] for i, j in campo["posicoes"]]
    assert trechos == ["Aperto no peito", "suando frio"]


# ---------- auditoria concorrente ----------
def test_auditoria_concorrente_mantem_a_cadeia(monkeypatch, tmp_path):
    monkeypatch.setattr(audit, "LOG", tmp_path / "audit.jsonl")
    original = audit._ultimo_hash

    def lento():
        h = original(); time.sleep(0.002); return h  # aumenta a janela da condição de corrida
    monkeypatch.setattr(audit, "_ultimo_hash", lento)
    ts = [threading.Thread(target=audit.registrar, args=("teste", "u", {"i": i})) for i in range(20)]
    [t.start() for t in ts]; [t.join() for t in ts]
    assert len(audit.listar(100)) == 20 and audit.verificar_integridade()


@pytest.mark.parametrize("separador", ["\u0085", "\u2028", "\u2029"])
def test_auditoria_le_separadores_unicode_dentro_do_texto(monkeypatch, tmp_path, separador):
    monkeypatch.setattr(audit, "LOG", tmp_path / "audit.jsonl")
    justificativa = f"Relato revisado.{separador}Conferência concluída."
    primeiro = audit.registrar("reclassificacao", "enfermeiro-demo", {"justificativa": justificativa})
    segundo = audit.registrar("checkin", "enfermeiro-demo", {"resposta": "igual"})
    assert audit.listar(2) == [primeiro, segundo]
    assert segundo["hash_anterior"] == primeiro["hash"] and audit.verificar_integridade()
