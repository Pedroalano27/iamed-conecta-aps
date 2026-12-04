"""Transcrição local da teleconsulta: só médico, só com concordância, áudio não fica guardado, falante por trilha."""
import pytest
from fastapi.testclient import TestClient

from app import main, sessao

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
    main.FILA.clear(); sessao.SESSOES.clear()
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


def test_servico_de_voz_desligado_vira_aviso_claro(monkeypatch):
    monkeypatch.setattr(main, "_asr", ASR_REAL)
    monkeypatch.setenv("ASR_URL", "http://127.0.0.1:9")  # porta fechada: serviço de voz desligado
    r = caso()
    resp = equipe("medico").post(f"/api/acolhe/{r['id']}/transcrever?falante=medico&concordam=true", content=b"x")
    assert resp.status_code == 503 and "notas manuais" in resp.json()["detail"]
