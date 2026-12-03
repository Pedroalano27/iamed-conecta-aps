"""Link do paciente (sem conta): token por atendimento, só a orientação ENVIADA, check-in que volta à fila."""
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from app import main, orientacoes, sessao

ALARMES = list(main._regras_has()["alarmes"])


@pytest.fixture(autouse=True)
def isolar(monkeypatch):
    monkeypatch.setattr(main.audit, "registrar", lambda *a, **k: {"hash": "0" * 16})
    monkeypatch.setattr(main, "extrair", lambda *a: {"campos": [], "texto": "Relato SECRETO da paciente", "origem_llm": "teste"})
    main.FILA.clear()
    main.EPISODIOS.clear()
    sessao.SESSOES.clear()


def equipe(perfil="medico"):
    c = TestClient(main.app)
    tok = c.post("/api/login", json={"perfil": perfil, "pin": sessao._pin()}).json()["token"]
    c.headers.update({"Authorization": f"Bearer {tok}"})
    return c


def acolher(**extra):
    corpo = {"consentimento": True, "relato": "Acabou a losartana", "alarmes": {a: "nao" for a in ALARMES},
             "dias_desde_presencial": 30, **extra}
    return TestClient(main.app).post("/api/acolhe/entrada", json=corpo).json()


def paciente(token):
    c = TestClient(main.app)
    c.headers.update({"X-Episodio": token})
    return c


def test_token_forte_so_para_o_paciente_e_fora_do_caso():
    r = acolher()
    tok = r["token_paciente"]
    assert len(tok) >= 40 and r["validade_link_dias"] == 7
    caso = equipe().get(f"/api/acolhe/{r['id']}").json()
    assert tok not in str(caso) and main._hash_token(tok) not in str(caso)  # a equipe não vê o link


def test_link_invalido_vencido_ou_ausente_recusa():
    r = acolher()
    assert TestClient(main.app).get("/api/paciente/episodio").status_code == 401
    assert paciente("chute").get("/api/paciente/episodio").status_code == 401
    assert paciente(r["id"]).get("/api/paciente/episodio").status_code == 401  # o id do caso não serve de senha
    main.EPISODIOS[main._hash_token(r["token_paciente"])]["expira"] = datetime.now(timezone.utc) - timedelta(seconds=1)
    assert paciente(r["token_paciente"]).get("/api/paciente/episodio").status_code == 401


def test_paciente_ve_so_a_orientacao_enviada_nunca_o_relato(monkeypatch):
    monkeypatch.setattr(orientacoes, "gerar", lambda segs, notas="": {
        "itens": [{"id": "i1", "tipo": "medicacao", "texto_paciente": "Tome a losartana todo dia.", "segmento": "s1",
                   "evidencia": "losartana", "status": "ok"}], "pendencias": [], "origem_llm": "teste"})
    r = acolher()
    p = paciente(r["token_paciente"])
    ep = p.get("/api/paciente/episodio").json()
    assert ep["estado"] == "em_revisao" and ep["orientacao"] is None
    assert "SECRETO" not in str(ep) and "motivos" not in ep and "prioridade" not in ep

    med = equipe()
    rasc = med.post(f"/api/acolhe/{r['id']}/orientacoes", json={"participantes_concordam": True,
                    "segmentos": [{"id": "s1", "falante": "medico", "texto": "Tome a losartana."}]}).json()
    texto = "Tome a losartana todo dia.\nSe tiver dor no peito ligue 192."
    med.post(f"/api/orientacoes/{rasc['id']}/aprovar", json={"texto": texto, "declaracao": True})
    assert p.get("/api/paciente/episodio").json()["orientacao"] is None  # aprovado ainda não é enviado
    env = med.post(f"/api/orientacoes/{rasc['id']}/enviar", json={"chave_idempotencia": "k1"}).json()
    assert env["estado"] == "enviado"
    aviso = env["aviso_simulado"]["texto"]
    assert "losartana" not in aviso and "192" in aviso and r["token_paciente"] not in aviso  # aviso sem conteúdo clínico
    ep = p.get("/api/paciente/episodio").json()
    assert ep["estado"] == "orientacao_disponivel" and ep["orientacao"]["texto"] == texto
    # Editar depois do envio não muda o que o paciente recebeu.
    med.post(f"/api/orientacoes/{rasc['id']}/salvar", json={"texto": texto + "\nRascunho novo"})
    assert p.get("/api/paciente/episodio").json()["orientacao"]["texto"] == texto


def test_checkin_do_paciente_piorou_volta_a_fila_e_cria_tarefa():
    r = acolher()
    med = equipe()
    med.post(f"/api/acolhe/{r['id']}/reclassificar", json={"nova_prioridade": "programado",
                                                          "justificativa": "Avaliado por telefone, estável"})
    resp = paciente(r["token_paciente"]).post("/api/paciente/checkin", json={"resposta": "piorou"}).json()
    assert resp["ok"] and "192" in resp["alerta_192"]
    caso = med.get(f"/api/acolhe/{r['id']}").json()
    assert caso["status"] == "aguardando_revisao" and caso["decisao"]["prioridade"] == "prioritario"
    assert any("piorou" in t["tarefa"] for t in caso["decisao"]["tarefas"])
    assert paciente(r["token_paciente"]).get("/api/paciente/episodio").json()["checkins"] == ["piorou"]


def test_paciente_so_responde_melhorou_igual_ou_piorou():
    r = acolher()
    p = paciente(r["token_paciente"])
    assert p.post("/api/paciente/checkin", json={"resposta": "sem_resposta"}).status_code == 422
    assert p.post("/api/paciente/checkin", json={"resposta": "melhorou"}).json()["ok"]


def test_token_de_um_caso_nao_abre_outro():
    a, b = acolher(), acolher()
    assert a["token_paciente"] != b["token_paciente"]
    paciente(a["token_paciente"]).post("/api/paciente/checkin", json={"resposta": "piorou"})
    assert equipe().get(f"/api/acolhe/{b['id']}").json()["historico"] == []


def test_sala_de_video_so_o_medico_abre_e_o_paciente_ve_pelo_link():
    r = acolher()
    pac = paciente(r["token_paciente"])
    assert pac.get("/api/paciente/episodio").json()["sala_video"] is None
    assert equipe("enfermeiro").post(f"/api/acolhe/{r['id']}/sala").status_code == 403
    assert TestClient(main.app).post(f"/api/acolhe/{r['id']}/sala").status_code == 401
    med = equipe()
    sala = med.post(f"/api/acolhe/{r['id']}/sala").json()["sala"]
    assert sala.startswith("acolheaps-") and r["id"] not in sala  # nome aleatório, sem dado do caso
    assert med.post(f"/api/acolhe/{r['id']}/sala").json()["sala"] == sala  # reabrir mantém a mesma sala
    assert pac.get("/api/paciente/episodio").json()["sala_video"] == sala
    outro = acolher()
    assert paciente(outro["token_paciente"]).get("/api/paciente/episodio").json()["sala_video"] is None
    med.post(f"/api/acolhe/{r['id']}/sala/encerrar")
    assert pac.get("/api/paciente/episodio").json()["sala_video"] is None
