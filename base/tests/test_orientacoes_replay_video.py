from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient

from app import audit, llm, main, sessao
from app.orientacoes import Rascunhos
from tools.gravar_demo import CASOS, TELE, corpo


def test_pos_consulta_da_demo_publica_replay_e_volta_a_fila(tmp_path, monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "replay")
    monkeypatch.setenv("LLM_RECORD", "0")
    monkeypatch.setenv("LLM_RECORD_ORIENTACOES", "0")
    monkeypatch.setenv("ACOLHE_LEMBRETES_AUTO", "0")
    monkeypatch.setattr(llm, "CACHE", tmp_path / "cache-vazio")
    monkeypatch.setattr(audit, "LOG", tmp_path / "auditoria.jsonl")
    monkeypatch.setattr(main, "FILA", {})
    monkeypatch.setattr(main, "EPISODIOS", {})
    monkeypatch.setattr(main, "RASC", Rascunhos(audit.registrar))
    monkeypatch.setattr(sessao, "SESSOES", {})

    with TestClient(main.app) as app:
        medico = app.post("/api/login", json={"perfil": "medico", "pin": sessao._pin()}).raise_for_status().json()
        equipe = {"Authorization": f"Bearer {medico['token']}"}
        perguntas = app.get("/api/acolhe/perguntas").raise_for_status().json()
        entrada = app.post("/api/acolhe/entrada", json=corpo(CASOS[0], list(perguntas["alarmes"]))).raise_for_status().json()
        assert not entrada["erro_ia"]
        caso = f"/api/acolhe/{entrada['id']}"
        paciente = {"X-Episodio": entrada["token_paciente"]}
        assert app.get(caso, headers=equipe).raise_for_status().json()["extracao"]["origem_llm"] == "replay"

        rascunho = app.post(f"{caso}/orientacoes", headers=equipe, json={
            "participantes_concordam": True, "segmentos": TELE,
        }).raise_for_status().json()
        assert rascunho["origem_llm"] == "replay"
        assert any(p["segmento"] == "s10" for p in rascunho["pendencias"])
        assert app.get("/api/paciente/episodio", headers=paciente).raise_for_status().json()["orientacao"] is None

        orientacoes = f"/api/orientacoes/{rascunho['id']}"
        assert app.post(f"{orientacoes}/aprovar", headers=equipe, json={
            "texto": rascunho["texto_atual"], "declaracao": True,
        }).status_code == 400
        itens_revisados = {i["tipo"]: i["texto_paciente"] for i in rascunho["itens"] if i["status"] == "ok"}
        texto = f"Retorno:\n{itens_revisados['retorno']}\n\nSinais de alerta:\n{itens_revisados['sinal_alerta']}"
        app.post(f"{orientacoes}/aprovar", headers=equipe, json={
            "texto": texto, "declaracao": True,
        }).raise_for_status()
        app.post(f"{caso}/checkin/agendar", headers=equipe, json={
            "quando": (datetime.now(timezone.utc) + timedelta(days=3)).isoformat(),
        }).raise_for_status()
        envio = {"chave_idempotencia": "replay-video"}
        publicado = app.post(f"{orientacoes}/enviar", headers=equipe, json=envio).raise_for_status().json()
        assert publicado["estado"] == "enviado"
        assert app.post(f"{orientacoes}/enviar", headers=equipe, json=envio).raise_for_status().json() == publicado
        episodio = app.get("/api/paciente/episodio", headers=paciente).raise_for_status().json()
        assert episodio["orientacao"]["texto"] == texto
        assert episodio["proximo_checkin"]

        fila = "/api/acolhe/fila"
        assert all(i["id"] != entrada["id"] for i in app.get(fila, headers=equipe).raise_for_status().json())
        app.post("/api/paciente/checkin", headers=paciente, json={"resposta": "piorou"}).raise_for_status()
        reaberto = next(i for i in app.get(fila, headers=equipe).raise_for_status().json() if i["id"] == entrada["id"])
        assert reaberto["prioridade"] == "prioritario"
        assert reaberto["status"] == "aguardando_revisao"
        assert reaberto["ultimo_checkin"]["resposta"] == "piorou"
        assert audit.verificar_integridade()
