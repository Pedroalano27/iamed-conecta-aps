"""Lembretes no celular: VAPID correto, só serviços de push conhecidos, nada de dado pessoal, só a equipe dispara."""
import base64
import json
from datetime import datetime, timedelta, timezone

import pytest
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import encode_dss_signature
from fastapi.testclient import TestClient

from app import audit, lembretes, main, sessao

FCM = "https://fcm.googleapis.com/fcm/send/abc123"


def _b64d(t):
    return base64.urlsafe_b64decode(t + "=" * (-len(t) % 4))


@pytest.fixture
def chave(monkeypatch, tmp_path):
    monkeypatch.setenv("ACOLHE_VAPID_PEM", str(tmp_path / "vapid.pem"))
    return lembretes.chave_privada()


def test_jwt_vapid_assinado_e_com_a_origem_do_servico(chave):
    t = lembretes.jwt_vapid(FCM, agora=1_000_000)
    cab, corpo, assin = t.split(".")
    assert json.loads(_b64d(cab)) == {"typ": "JWT", "alg": "ES256"}
    c = json.loads(_b64d(corpo))
    assert c["aud"] == "https://fcm.googleapis.com" and c["exp"] == 1_000_000 + 12 * 3600 and c["sub"].startswith("mailto:")
    raw = _b64d(assin)
    assert len(raw) == 64
    der = encode_dss_signature(int.from_bytes(raw[:32], "big"), int.from_bytes(raw[32:], "big"))
    chave.public_key().verify(der, f"{cab}.{corpo}".encode(), ec.ECDSA(hashes.SHA256()))  # não levanta
    pub = _b64d(lembretes.chave_publica())
    assert len(pub) == 65 and pub[0] == 4
    assert lembretes.chave_publica() == lembretes.chave_publica(lembretes.chave_privada())  # chave reaproveitada


@pytest.mark.parametrize("url,ok", [
    (FCM, True), ("https://updates.push.services.mozilla.com/wpush/v2/x", True),
    ("https://web.push.apple.com/QGz", True), ("https://wns2-bl2p.notify.windows.com/w/?token=x", True),
    ("http://fcm.googleapis.com/x", False), ("https://127.0.0.1:8765/api/acolhe/fila", False),
    ("https://fcm.googleapis.com.evil.example/x", False), ("https://evilpush.apple.com.example/x", False),
])
def test_so_servicos_de_push_conhecidos(url, ok):
    assert lembretes.endpoint_valido(url) is ok


def test_fluxo_paciente_liga_e_equipe_dispara(monkeypatch, tmp_path, chave):
    monkeypatch.setattr(audit, "LOG", tmp_path / "audit.jsonl")
    monkeypatch.setattr(main, "FILA", {})
    monkeypatch.setattr(main, "EPISODIOS", {})
    monkeypatch.setattr(sessao, "SESSOES", {})
    enviados = []
    monkeypatch.setattr(lembretes, "enviar_toque", lambda e: enviados.append(e) or 201)
    c = TestClient(main.app)
    alarmes = {a: "nao" for a in main._regras_has()["alarmes"]}
    r = c.post("/api/acolhe/entrada", json={"consentimento": True, "alarmes": alarmes, "pa_referida": "130x80",
                                            "relato": "Sou Joana Pereira, quero renovar a receita.", "dias_desde_presencial": 30}).json()
    pac = {"X-Episodio": r["token_paciente"]}
    enf = {"Authorization": "Bearer " + c.post("/api/login", json={"perfil": "enfermeiro", "pin": sessao._pin()}).json()["token"]}

    assert c.get("/api/paciente/lembrete").status_code == 401
    assert c.get("/api/paciente/lembrete", headers=pac).json()["ativo"] is False
    assert c.post(f"/api/acolhe/{r['id']}/lembrete", headers=enf).status_code == 409  # sem aparelho
    assert c.post("/api/paciente/lembrete", headers=pac,
                  json={"endpoint": "https://127.0.0.1:8765/x", "keys": {}}).status_code == 400
    lig = c.post("/api/paciente/lembrete", headers=pac, json={"endpoint": FCM, "keys": {"p256dh": "x", "auth": "y"}})
    assert lig.status_code == 200 and lig.json() == {"ativo": True, "enviado_em": None, "aparelhos": 1}
    c.post("/api/paciente/lembrete", headers=pac, json={"endpoint": FCM, "keys": {}})  # mesmo aparelho não duplica
    assert c.get("/api/paciente/lembrete", headers=pac).json()["aparelhos"] == 1

    assert c.post(f"/api/acolhe/{r['id']}/lembrete").status_code == 401
    env = c.post(f"/api/acolhe/{r['id']}/lembrete", headers=enf)
    assert env.status_code == 200 and env.json()["enviados"] == 1 and enviados == [FCM]
    eventos = [x for x in audit.listar(100) if x["evento"].startswith("lembrete_")]
    assert [e["evento"] for e in eventos] == ["lembrete_ativado", "lembrete_ativado", "lembrete_enviado"]
    assert FCM not in audit.LOG.read_text(encoding="utf-8")  # o endereço do aparelho não vai para a auditoria

    # Serviço diz que o aparelho não existe mais: a inscrição sai e a equipe recebe 502.
    monkeypatch.setattr(lembretes, "enviar_toque", lambda e: 410)
    assert c.post(f"/api/acolhe/{r['id']}/lembrete", headers=enf).status_code == 502
    assert c.get("/api/paciente/lembrete", headers=pac).json()["ativo"] is False


def test_agendador_manda_uma_vez_perto_do_checkin(monkeypatch, tmp_path):
    monkeypatch.setattr(audit, "LOG", tmp_path / "audit.jsonl")
    agora = datetime.now(timezone.utc)
    fila = {
        "a": {"id": "a", "checkin_agendado": {"quando": (agora + timedelta(minutes=30)).isoformat()},
              "lembrete": {"inscricoes": [{"endpoint": FCM}]}},
        "b": {"id": "b", "checkin_agendado": {"quando": (agora + timedelta(days=3)).isoformat()},
              "lembrete": {"inscricoes": [{"endpoint": FCM}]}},
        "c": {"id": "c", "checkin_agendado": {"quando": agora.isoformat(), "respondido_em": agora.isoformat()},
              "lembrete": {"inscricoes": [{"endpoint": FCM}]}},
        "d": {"id": "d", "checkin_agendado": {"quando": agora.isoformat()}},  # sem aparelho
    }
    assert lembretes.vencidos(fila, agora) == ["a"]
    enviados = []
    monkeypatch.setattr(lembretes, "enviar_toque", lambda e: enviados.append(e) or 201)
    r = lembretes.rotas(lambda: fila, lambda: None)
    assert r.rodar_agendados() == 1 and enviados == [FCM]
    assert r.rodar_agendados() == 0 and enviados == [FCM]  # não repete o mesmo check-in
    assert fila["a"]["lembrete"]["enviado_em"]
