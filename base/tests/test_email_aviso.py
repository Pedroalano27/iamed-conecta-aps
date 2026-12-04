"""Testes do envio automático de e-mail (aviso de atendimento/teleconsulta e orientações) via SMTP.

Todos os dados são 100% sintéticos. Um servidor SMTP local mínimo em porta efêmera valida a entrega real.
"""
from __future__ import annotations

import email as email_lib
from email import policy as email_policy
import re
import socket
import threading
from contextlib import contextmanager

from fastapi.testclient import TestClient

from app import audit, main, orientacoes


@contextmanager
def _servidor_smtp_local():
    """Servidor SMTP mínimo em 127.0.0.1 (porta efêmera) para validar envio real sem rede externa."""
    mensagens: list[dict] = []
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", 0))
    srv.listen(5)
    srv.settimeout(0.2)
    porta = srv.getsockname()[1]
    parar = threading.Event()

    def atender(conn: socket.socket):
        with conn:
            f = conn.makefile("rwb", buffering=0)
            f.write(b"220 acolheaps-teste.local ESMTP\r\n")
            remetente, destinatarios, lendo_dados, linhas = "", [], False, []
            while True:
                raw = f.readline()
                if not raw:
                    break
                if lendo_dados:
                    if raw in (b".\r\n", b".\n"):
                        lendo_dados = False
                        mensagens.append({
                            "from": remetente,
                            "to": list(destinatarios),
                            "raw": b"".join(linhas).decode("utf-8", errors="replace"),
                        })
                        f.write(b"250 OK\r\n")
                    else:
                        linhas.append(raw[1:] if raw.startswith(b"..") else raw)
                    continue
                cmd = raw.decode("utf-8", errors="replace").strip()
                up = cmd.upper()
                if up.startswith(("EHLO", "HELO")):
                    f.write(b"250 acolheaps-teste.local\r\n")
                elif up.startswith("MAIL FROM:"):
                    remetente = cmd[10:].strip()
                    f.write(b"250 OK\r\n")
                elif up.startswith("RCPT TO:"):
                    destinatarios.append(cmd[8:].strip())
                    f.write(b"250 OK\r\n")
                elif up == "DATA":
                    lendo_dados = True
                    linhas = []
                    f.write(b"354 End data with <CR><LF>.<CR><LF>\r\n")
                elif up == "QUIT":
                    f.write(b"221 Bye\r\n")
                    break
                else:
                    f.write(b"250 OK\r\n")

    def loop():
        while not parar.is_set():
            try:
                conn, _ = srv.accept()
            except TimeoutError:
                continue
            except OSError:
                break
            threading.Thread(target=atender, args=(conn,), daemon=True).start()

    t = threading.Thread(target=loop, daemon=True)
    t.start()
    try:
        yield porta, mensagens
    finally:
        parar.set()
        srv.close()
        t.join(timeout=2)


def _headers(client: TestClient, perfil: str = "medico", ubs: str = "UBS Demo Centro") -> dict[str, str]:
    r = client.post("/api/login", json={"perfil": perfil, "pin": "2026", "ubs": ubs})
    assert r.status_code == 200
    return {"Authorization": f"Bearer {r.json()['token']}"}


def _criar_caso(client: TestClient, *, email_paciente: str | None = "paciente.sintetico@exemplo.invalid",
                ubs: str = "UBS Demo Centro") -> str:
    alarmes = {k: "nao" for k in main.LINHA_ATIVA.carregar_regras()["alarmes"]}
    corpo = {
        "consentimento": True,
        "ubs": ubs,
        "alarmes": alarmes,
        "pa_referida": "130x80",
        "dias_desde_presencial": 30,
        "gestante": False,
        "relato": "Quero renovar receita de losartana.",
    }
    if email_paciente:
        corpo["identificacao"] = {
            "nome": "Severina Quaresma Sintetica",
            "nascimento": "1960-04-12",
            "sexo": "feminino",
            "celular": "(62) 99111-2222",
            "email": email_paciente,
            "canal": "email",
            "quem_preenche": "paciente",
        }
    r = client.post("/api/acolhe/entrada", json=corpo)
    assert r.status_code == 200
    return r.json()["id"]


def test_email_aviso_atendimento_e_teleconsulta_entrega_smtp_real_sem_dado_clinico(monkeypatch, tmp_path):
    """Envia aviso de atendimento e depois aviso de teleconsulta (com sala aberta) via SMTP local,
    verificando assunto/corpo sem texto clínico nem PII e validade do link pessoal #token."""
    monkeypatch.setattr(audit, "LOG", tmp_path / "audit.jsonl")
    with _servidor_smtp_local() as (porta, recebidos):
        monkeypatch.setenv("ACOLHE_PUBLIC_URL", "https://acolheaps.exemplo.invalid")
        monkeypatch.setenv("ACOLHE_SMTP_HOST", "127.0.0.1")
        monkeypatch.setenv("ACOLHE_SMTP_PORT", str(porta))
        monkeypatch.setenv("ACOLHE_SMTP_SECURITY", "local")
        monkeypatch.setenv("ACOLHE_SMTP_FROM", "nao-responder@acolheaps.exemplo.invalid")
        monkeypatch.delenv("ACOLHE_SMTP_USER", raising=False)
        monkeypatch.delenv("ACOLHE_SMTP_PASSWORD", raising=False)

        client = TestClient(main.app)
        h_enf = _headers(client, "enfermeiro")
        h_med = _headers(client, "medico")
        item_id = _criar_caso(client)

        # 1) Aviso pré-atendimento (sem sala aberta)
        r1 = client.post(f"/api/acolhe/{item_id}/email-aviso", headers=h_enf, json={"tipo": "auto"})
        assert r1.status_code == 200
        assert r1.json()["tipo"] == "atendimento"
        assert len(recebidos) == 1
        msg1 = email_lib.message_from_string(recebidos[0]["raw"], policy=email_policy.default)
        corpo1 = msg1.get_content()
        assert "aviso sobre seu atendimento" in msg1["Subject"].lower()
        assert "Severina" not in corpo1 and "losartana" not in corpo1 and "130x80" not in corpo1
        m1 = re.search(r"https://acolheaps\.exemplo\.invalid/static/acolhe/cuidado\.html#([A-Za-z0-9_\-]+)", corpo1)
        assert m1, "Link pessoal com #token ausente no e-mail"
        assert client.get("/api/paciente/episodio", headers={"X-Episodio": m1.group(1)}).status_code == 200

        # 2) Abre sala de vídeo -> aviso vira automaticamente aviso de teleconsulta
        assert client.post(f"/api/acolhe/{item_id}/sala", headers=h_med).status_code == 200
        r2 = client.post(f"/api/acolhe/{item_id}/email-aviso", headers=h_med, json={"tipo": "auto"})
        assert r2.status_code == 200
        assert r2.json()["tipo"] == "teleconsulta"
        assert len(recebidos) == 2
        msg2 = email_lib.message_from_string(recebidos[1]["raw"], policy=email_policy.default)
        corpo2 = msg2.get_content()
        assert "teleconsulta" in msg2["Subject"].lower()
        assert "Severina" not in corpo2 and "losartana" not in corpo2

        # Auditoria íntegra e sem PII
        conteudo_audit = (tmp_path / "audit.jsonl").read_text(encoding="utf-8")
        assert "aviso_email_enviado" in conteudo_audit
        assert "paciente.sintetico@exemplo.invalid" not in conteudo_audit
        assert "Severina" not in conteudo_audit
        assert audit.verificar_integridade() is True


def test_email_aviso_exige_sessao_multi_ubs_email_e_smtp(monkeypatch):
    """Valida segurança e erros: 401 sem sessão, 404 outra UBS, 409 sem e-mail e 503 sem SMTP."""
    client = TestClient(main.app)
    h_centro = _headers(client, "enfermeiro", "UBS Demo Centro")
    h_norte = _headers(client, "enfermeiro", "UBS Demo Norte")
    item_sem_email = _criar_caso(client, email_paciente=None)
    item_com_email = _criar_caso(client, email_paciente="teste.ubs@exemplo.invalid")

    assert client.post(f"/api/acolhe/{item_com_email}/email-aviso").status_code == 401
    assert client.post(f"/api/acolhe/{item_com_email}/email-aviso", headers=h_norte).status_code == 404
    assert client.post(f"/api/acolhe/{item_sem_email}/email-aviso", headers=h_centro).status_code == 409

    for var in ("ACOLHE_PUBLIC_URL", "ACOLHE_SMTP_HOST", "ACOLHE_SMTP_FROM"):
        monkeypatch.delenv(var, raising=False)
    r503 = client.post(f"/api/acolhe/{item_com_email}/email-aviso", headers=h_centro)
    assert r503.status_code == 503


def test_email_orientacoes_pos_consulta_entrega_smtp_real(monkeypatch, tmp_path):
    """Confirma que o envio pós-teleconsulta (/api/orientacoes/{rid}/email) também funciona no SMTP real."""
    monkeypatch.setattr(audit, "LOG", tmp_path / "audit.jsonl")
    monkeypatch.setattr(
        orientacoes,
        "complete_json",
        lambda *a, **k: ({"itens": [{"tipo": "orientacao", "texto_paciente": "Manter losartana 50 mg.",
                                     "segmento": "s1", "evidencia": "manter losartana 50 mg"},
                                    {"tipo": "sinal_alerta", "texto_paciente": "Ligue 192 se tiver dor no peito.",
                                     "segmento": "s1", "evidencia": "ligue 192 se dor no peito"}],
                          "pendencias": []}, "mock"),
    )
    with _servidor_smtp_local() as (porta, recebidos):
        monkeypatch.setenv("ACOLHE_PUBLIC_URL", "https://acolheaps.exemplo.invalid")
        monkeypatch.setenv("ACOLHE_SMTP_HOST", "127.0.0.1")
        monkeypatch.setenv("ACOLHE_SMTP_PORT", str(porta))
        monkeypatch.setenv("ACOLHE_SMTP_SECURITY", "local")
        monkeypatch.setenv("ACOLHE_SMTP_FROM", "nao-responder@acolheaps.exemplo.invalid")
        monkeypatch.delenv("ACOLHE_SMTP_USER", raising=False)
        monkeypatch.delenv("ACOLHE_SMTP_PASSWORD", raising=False)

        client = TestClient(main.app)
        h_med = _headers(client, "medico")
        item_id = _criar_caso(client)
        r_or = client.post(f"/api/acolhe/{item_id}/orientacoes", headers=h_med, json={
            "participantes_concordam": True,
            "segmentos": [{"id": "s1", "falante": "medico", "texto": "Manter losartana 50 mg e ligue 192 se dor no peito."}],
        })
        assert r_or.status_code == 200
        rid = r_or.json()["id"]
        texto = r_or.json()["texto_atual"]
        assert client.post(f"/api/orientacoes/{rid}/aprovar", headers=h_med, json={
            "texto": texto, "declaracao": True, "confirmacao_reforcada": True,
        }).status_code == 200
        assert client.post(f"/api/orientacoes/{rid}/enviar", headers=h_med, json={
            "chave_idempotencia": "chave-email-pos-1",
        }).status_code == 200
        r_mail = client.post(f"/api/orientacoes/{rid}/email", headers=h_med, json={"versao": 1})
        assert r_mail.status_code == 200
        assert len(recebidos) == 1
        msg = email_lib.message_from_string(recebidos[0]["raw"], policy=email_policy.default)
        corpo = msg.get_content()
        assert "orientações" in msg["Subject"].lower()
        assert "losartana" not in corpo
        assert "cuidado.html#" in corpo
