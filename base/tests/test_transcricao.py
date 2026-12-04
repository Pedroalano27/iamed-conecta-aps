"""Transcrição local da teleconsulta: só médico, só com concordância, áudio não fica guardado, falante por trilha."""
import json
from datetime import datetime, timedelta, timezone
from io import BytesIO
from urllib.request import OpenerDirector

import pytest
from fastapi.testclient import TestClient

from app import conversa, main, orientacoes, sessao

ALARMES = list(main._regras_has()["alarmes"])
ASR_REAL = main._asr  # guardado antes da fixture trocar pelo falso


@pytest.fixture(autouse=True)
def isolar(monkeypatch):
    eventos = []
    monkeypatch.setattr(main.audit, "registrar", lambda ev, u, d: (eventos.append((ev, u, d)), {"hash": "0" * 16})[1])
    monkeypatch.setattr(main, "extrair", lambda *a: {"campos": [], "texto": "", "origem_llm": "teste"})
    recebidos = []

    def asr_falso(audio, tipo):
        recebidos.append((len(audio), tipo))
        return {"segmentos": [{"inicio": 1.0, "fim": 3.5, "texto": "Estou sem a losartana faz cinco dias."}],
                "duracao": 4.0, "segundos": 0.4}
    monkeypatch.setattr(main, "_asr", asr_falso)
    monkeypatch.setattr(main, "FILA", {})
    monkeypatch.setattr(main, "EPISODIOS", {})
    monkeypatch.setattr(sessao, "SESSOES", {})
    return {"eventos": eventos, "recebidos": recebidos}


def equipe(perfil):
    c = TestClient(main.app)
    tok = c.post("/api/login", json={"perfil": perfil, "pin": sessao._pin()}).json()["token"]
    c.headers.update({"Authorization": f"Bearer {tok}"})
    return c


def caso():
    return TestClient(main.app).post("/api/acolhe/entrada", json={"consentimento": True, "alarmes": {a: "nao" for a in ALARMES},
                                                                 "dias_desde_presencial": 30}).json()


def test_transcreve_trilha_com_falante_e_audita_sem_conteudo(isolar):
    r = caso()
    med = equipe("medico")
    resp = med.post(f"/api/acolhe/{r['id']}/transcrever?falante=paciente&concordam=true", content=b"\x1aE\xdf\xa3audio",
                    headers={"Content-Type": "audio/webm"})
    assert resp.status_code == 200
    seg = resp.json()["segmentos"][0]
    assert seg["falante"] == "paciente" and "losartana" in seg["texto"] and seg["inicio"] == 1.0
    assert isolar["recebidos"] == [(9, "audio/webm")]
    ev = [e for e in isolar["eventos"] if e[0] == "transcricao_local"][0]
    assert ev[1] == "medico-demo" and ev[2]["audio_descartado"] and "losartana" not in str(ev[2])  # auditoria sem a fala


def test_sem_concordancia_ou_sem_medico_nao_transcreve(isolar):
    r = caso()
    url = f"/api/acolhe/{r['id']}/transcrever?falante=medico"
    assert equipe("medico").post(url, content=b"x").status_code == 400  # sem concordam=true
    assert equipe("enfermeiro").post(url + "&concordam=true", content=b"x").status_code == 403
    assert TestClient(main.app).post(url + "&concordam=true", content=b"x").status_code == 401
    assert equipe("medico").post(url + "&concordam=true", content=b"").status_code == 400  # trilha vazia
    assert equipe("medico").post(f"/api/acolhe/{r['id']}/transcrever?falante=outro&concordam=true", content=b"x").status_code == 422
    assert isolar["recebidos"] == []  # nada chegou ao serviço de voz


@pytest.mark.parametrize("segmentos", [
    [{"falante": "medico", "texto": "Retorne à unidade."}],
    [{"id": "s1", "falante": "medico", "texto": None}],
    [{"id": "s1", "falante": None, "texto": "Retorne à unidade."}],
    [{"id": "s1", "falante": "paciente", "texto": "Posso voltar hoje?"},
     {"id": "s1", "falante": "medico", "texto": "Retorne à unidade."}],
])
def test_rascunho_recusa_segmentos_invalidos_e_aceita_notas_manuais(monkeypatch, segmentos):
    chamadas = []

    def completar(_sistema, texto, _esquema, **_):
        chamadas.append(texto)
        return {"itens": [], "pendencias": []}, "teste"

    monkeypatch.setattr(orientacoes, "complete_json", completar)
    monkeypatch.setattr(main.RASC, "db", {})
    med = equipe("medico")
    api = TestClient(main.app, headers=med.headers, raise_server_exceptions=False)
    url = f"/api/acolhe/{caso()['id']}/orientacoes"

    resp = api.post(url, json={"participantes_concordam": True, "segmentos": segmentos})
    assert resp.status_code == 422 and "notas manuais" in resp.json()["detail"]
    assert chamadas == [] and main.RASC.db == {}

    resp = api.post(url, json={"participantes_concordam": False, "notas_medico": "Retorne à unidade."})
    assert resp.status_code == 200 and len(chamadas) == 1 and "Retorne à unidade." in chamadas[0]


def test_servico_de_voz_desligado_vira_aviso_claro(monkeypatch):
    monkeypatch.setattr(main, "_asr", ASR_REAL)
    monkeypatch.setenv("ASR_URL", "http://127.0.0.1:9")  # porta fechada: serviço de voz desligado
    r = caso()
    resp = equipe("medico").post(f"/api/acolhe/{r['id']}/transcrever?falante=medico&concordam=true", content=b"x")
    assert resp.status_code == 503 and "notas manuais" in resp.json()["detail"]


@pytest.mark.parametrize("resposta", [
    b"resposta que nao e JSON",
    b'{"segmentos": [{"inicio": 1, "fim": 2}]}',
    b'{"segmentos": [{"inicio": "invalido", "fim": 2, "texto": "fala sintetica"}]}',
])
def test_resposta_invalida_do_asr_orienta_notas_manuais(monkeypatch, isolar, resposta):
    monkeypatch.setattr(main, "_asr", ASR_REAL)
    monkeypatch.setenv("ASR_URL", "http://127.0.0.1:9")
    monkeypatch.setattr(OpenerDirector, "open", lambda *a, **k: BytesIO(resposta))
    r = caso()
    c = TestClient(main.app, raise_server_exceptions=False)
    med = equipe("medico")
    url = f"/api/acolhe/{r['id']}/transcrever?falante=medico&concordam=true"
    resp = c.post(url, headers={"Authorization": med.headers["Authorization"]}, content=b"audio sintetico")
    assert resp.status_code == 503
    assert "notas manuais" in resp.json()["detail"]
    assert not any(ev == "transcricao_local" for ev, _, _ in isolar["eventos"])


def test_da_teleconsulta_publicada_ao_checkin_do_paciente(monkeypatch, isolar):
    retorno = "Passe na unidade em sete dias."
    retorno_revisado = "Passe na unidade em dez dias."
    alerta = "Se tiver dor no peito, ligue 192."

    def voz_falsa(_, req, *, timeout):
        assert req.get_header("Content-type") == "audio/webm"
        falas = {
            b"audio-paciente": [{"inicio": 0, "fim": 1, "texto": "Quando devo voltar?"}],
            b"audio-medico": [{"inicio": 1, "fim": 3, "texto": retorno},
                              {"inicio": 3, "fim": 5, "texto": alerta}],
        }
        return BytesIO(json.dumps({"segmentos": falas[req.data], "duracao": 5, "segundos": 0.4}).encode())

    def rascunho_falso(_sistema, entrada, _esquema, **_):
        assert "[s1] (paciente) Quando devo voltar?" in entrada
        assert f"[s2] (medico) {retorno}" in entrada
        assert f"[s3] (medico) {alerta}" in entrada
        return {"itens": [
            {"tipo": "retorno", "texto_paciente": retorno, "segmento": "s2", "evidencia": retorno},
            {"tipo": "sinal_alerta", "texto_paciente": alerta, "segmento": "s3", "evidencia": alerta},
        ], "pendencias": []}, "teste"

    def duvida_falsa(_sistema, entrada, _esquema, **_):
        assert retorno_revisado in entrada and retorno not in entrada
        return {"resposta": retorno_revisado, "trecho_usado": retorno_revisado, "fora_do_texto": False}, "teste"

    monkeypatch.setattr(main, "_asr", ASR_REAL)
    monkeypatch.setenv("ASR_URL", "http://127.0.0.1:9")
    monkeypatch.setattr(OpenerDirector, "open", voz_falsa)
    monkeypatch.setattr(main.RASC, "db", {})
    monkeypatch.setattr(orientacoes, "complete_json", rascunho_falso)
    monkeypatch.setattr(conversa, "complete_json", duvida_falsa)

    r = caso()
    med = equipe("medico")
    pac = TestClient(main.app, headers={"X-Episodio": r["token_paciente"]})
    url_caso = f"/api/acolhe/{r['id']}"
    url_link = "/api/paciente/episodio"
    sala = med.post(f"{url_caso}/sala")
    assert sala.status_code == 200
    assert pac.get(url_link).json()["sala_video"] == sala.json()["sala"]
    # Com a sala aberta, a transcrição só roda com a concordância dos dois (porta do PR #6).
    assert med.post(f"{url_caso}/transcrever", params={"falante": "medico", "concordam": True},
                    content=b"audio", headers={"Content-Type": "audio/webm"}).status_code == 409
    assert med.post(f"{url_caso}/consulta/concordancia", json={"concorda": True}).status_code == 200
    assert pac.post("/api/paciente/consulta/concordancia", json={"concorda": True}).status_code == 200

    segmentos = []
    for falante in ("medico", "paciente"):
        trilha = med.post(f"{url_caso}/transcrever", params={"falante": falante, "concordam": True},
                          content=f"audio-{falante}".encode(), headers={"Content-Type": "audio/webm"})
        assert trilha.status_code == 200
        segmentos.extend(trilha.json()["segmentos"])
    segmentos.sort(key=lambda s: s["inicio"])
    for i, segmento in enumerate(segmentos, 1):
        segmento["id"] = f"s{i}"

    resposta = med.post(f"{url_caso}/orientacoes", json={"participantes_concordam": True, "segmentos": segmentos})
    assert resposta.status_code == 200
    rascunho = resposta.json()
    assert rascunho["pendencias"] == [] and "segmentos" not in rascunho
    url_rascunho = f"/api/orientacoes/{rascunho['id']}"
    inicial = {"texto": rascunho["texto_atual"], "declaracao": True}
    resposta = med.post(f"{url_rascunho}/aprovar", json=inicial)
    assert resposta.status_code == 409 and resposta.json()["detail"]["requer_confirmacao_reforcada"]
    reforcada = med.post(f"{url_rascunho}/aprovar", json={**inicial, "confirmacao_reforcada": True})
    assert reforcada.status_code == 200
    assert reforcada.json()["aprovacao"]["tipo"] == "reforcada_sem_alteracao"

    texto = inicial["texto"].replace(retorno, retorno_revisado)
    editado = med.post(f"{url_rascunho}/salvar", json={"texto": texto}).json()
    assert editado["versao"] == 2 and editado["aprovacao"] is None
    envio = {"chave_idempotencia": "teste-versao-dois"}
    assert med.post(f"{url_rascunho}/enviar", json=envio).status_code == 409
    assert pac.get(url_link).json()["orientacao"] is None
    pergunta = {"pergunta": "Quando devo voltar?"}
    assert pac.post("/api/paciente/duvida", json=pergunta).status_code == 409

    aprovado = med.post(f"{url_rascunho}/aprovar", json={"texto": texto, "declaracao": True})
    assert aprovado.status_code == 200
    assert aprovado.json()["aprovacao"]["versao"] == 2
    assert aprovado.json()["aprovacao"]["hash"] == orientacoes.hash_texto(texto)
    enviado = med.post(f"{url_rascunho}/enviar", json=envio)
    assert enviado.status_code == 200 and enviado.json()["estado"] == "enviado"
    med.post(f"{url_rascunho}/salvar", json={"texto": texto + "\nAnotação ainda em revisão."})
    assert med.post(f"{url_rascunho}/enviar", json=envio).json() == enviado.json()
    assert pac.get(url_link).json()["orientacao"]["texto"] == texto
    assert sum(ev == "orientacao_publicada" for ev, _, _ in isolar["eventos"]) == 1

    duvida = pac.post("/api/paciente/duvida", json=pergunta)
    assert duvida.status_code == 200
    assert duvida.json()["trecho"] == retorno_revisado and not duvida.json()["fora_do_texto"]

    futuro = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()
    assert med.post(f"{url_caso}/checkin/agendar", json={"quando": futuro}).status_code == 200
    assert pac.get(url_link).json()["proximo_checkin"] == futuro
    piorou = pac.post("/api/paciente/checkin", json={"resposta": "piorou"})
    assert piorou.status_code == 200 and "voltou para a fila" in piorou.json()["mensagem"]
    link = pac.get(url_link).json()
    assert link["sala_video"] is None and link["proximo_checkin"] is None
    assert link["checkins"] == ["piorou"] and link["orientacao"]["texto"] == texto
    assert med.post(f"{url_caso}/sala").status_code == 409
    fila = med.get("/api/acolhe/fila").json()
    assert fila[0]["id"] == r["id"] and fila[0]["prioridade"] == "prioritario"
    assert fila[0]["status"] == "aguardando_revisao" and fila[0]["checkin_agendado"]["respondido"]
