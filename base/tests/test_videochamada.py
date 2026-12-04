"""Videochamada WebRTC 1:1 (C1 + C2): ICE, sinalização em memória, concordância dupla e recusas."""
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from app import audit, main, sessao, videochamada

CENTRO = "UBS Demo Centro"
NORTE = "UBS Demo Norte"
ALARMES = list(main._regras_has()["alarmes"])


@pytest.fixture
def api(monkeypatch, tmp_path):
    monkeypatch.setattr(audit, "LOG", tmp_path / "audit.jsonl")
    monkeypatch.setattr(main, "FILA", {})
    monkeypatch.setattr(main, "EPISODIOS", {})
    monkeypatch.setattr(main.RASC, "db", {})
    monkeypatch.setattr(sessao, "SESSOES", {})
    monkeypatch.setattr(main, "extrair", lambda *a: {"campos": [], "texto": "", "origem_llm": "teste"})
    videochamada.limpar_memoria()
    yield TestClient(main.app)
    videochamada.limpar_memoria()


def entrar_equipe(api: TestClient, perfil: str = "medico", ubs: str = CENTRO) -> dict[str, str]:
    resp = api.post("/api/login", json={"perfil": perfil, "pin": sessao._pin(), "ubs": ubs})
    assert resp.status_code == 200
    return {"Authorization": f"Bearer {resp.json()['token']}"}


def criar_caso_elegivel(api: TestClient, ubs: str = CENTRO) -> dict:
    resp = api.post("/api/acolhe/entrada", json={
        "consentimento": True,
        "ubs": ubs,
        "alarmes": {a: "nao" for a in ALARMES},
        "pa_referida": "130x80",
        "dias_desde_presencial": 30,
        "relato": "Quero renovar receita de losartana.",
    })
    assert resp.status_code == 200
    return resp.json()



def admitir(cli, cid, med, pac):
    """Sala de espera: o paciente entra e o médico admite antes de trocar sinais de vídeo."""
    assert cli.post("/api/paciente/consulta/entrar", headers=pac).json()["sala_espera"] == "na_espera"
    assert cli.post(f"/api/acolhe/{cid}/consulta/admitir", headers=med).json()["sala_espera"] == "admitido"

def test_config_ice_stun_padrao_e_turn_opcional(api, monkeypatch):
    monkeypatch.delenv("STUN_URL", raising=False)
    monkeypatch.delenv("TURN_URL", raising=False)
    monkeypatch.delenv("TURN_USER", raising=False)
    monkeypatch.delenv("TURN_PASS", raising=False)

    caso = criar_caso_elegivel(api)
    med = entrar_equipe(api, "medico")
    enf = entrar_equipe(api, "enfermeiro")
    acs = entrar_equipe(api, "acs")
    pac = {"X-Episodio": caso["token_paciente"]}

    assert api.get("/api/video/config").status_code == 401
    assert api.get("/api/video/config", headers={"X-Episodio": "invalido"}).status_code == 401
    assert api.get("/api/video/config", headers=enf).status_code == 403
    assert api.get("/api/video/config", headers=acs).status_code == 403

    r_med = api.get("/api/video/config", headers=med)
    assert r_med.status_code == 200
    assert r_med.headers.get("cache-control") == "no-store"
    assert r_med.json() == {"ice_servers": [{"urls": ["stun:stun.l.google.com:19302"]}]}

    r_pac = api.get("/api/video/config", headers=pac)
    assert r_pac.status_code == 200
    assert r_pac.json() == r_med.json()

    # TURN incompleto não entra na lista.
    monkeypatch.setenv("TURN_URL", "turn:turn.example:3478")
    monkeypatch.setenv("TURN_USER", "usuario-demo")
    assert len(api.get("/api/video/config", headers=med).json()["ice_servers"]) == 1

    # TURN completo entra com credenciais e suporta múltiplas URLs.
    monkeypatch.setenv("TURN_URL", "turn:turn.example:3478, turns:turn.example:5349")
    monkeypatch.setenv("TURN_PASS", "senha-demo")
    ice = api.get("/api/video/config", headers=pac).json()["ice_servers"]
    assert len(ice) == 2
    assert ice[1] == {
        "urls": ["turn:turn.example:3478", "turns:turn.example:5349"],
        "username": "usuario-demo",
        "credential": "senha-demo",
    }


def test_sinalizacao_bidirecional_com_desde_e_auditoria_sem_conteudo(api):
    caso = criar_caso_elegivel(api)
    cid = caso["id"]
    med = entrar_equipe(api, "medico")
    pac = {"X-Episodio": caso["token_paciente"]}
    assert api.post(f"/api/acolhe/{cid}/sala", headers=med).status_code == 200
    admitir(api, cid, med, pac)

    sdp_secreto_oferta = "v=0\r\no=- 123456 2 IN IP4 127.0.0.1\r\na=fingerprint:sha-256 OFERTA_SECRETA"
    sdp_secreto_resposta = "v=0\r\no=- 654321 2 IN IP4 127.0.0.1\r\na=fingerprint:sha-256 RESPOSTA_SECRETA"
    cand_secreto = "candidate:1 1 UDP 2122252543 192.0.2.10 54321 typ host ICE_SECRETO"

    r1 = api.post(f"/api/acolhe/{cid}/sinal", headers=med, json={"tipo": "offer", "dados": {"sdp": sdp_secreto_oferta}})
    r2 = api.post(f"/api/acolhe/{cid}/sinal", headers=med, json={"tipo": "ice", "dados": {"candidate": cand_secreto}})
    assert r1.status_code == 200 and r1.json() == {"n": 1}
    assert r2.status_code == 200 and r2.json() == {"n": 2}

    # Médico não recebe os próprios sinais.
    assert api.get(f"/api/acolhe/{cid}/sinal?desde=0", headers=med).json() == {"sinais": [], "ultimo": 0}

    # Paciente recebe offer e ice do médico em ordem e avança cursor.
    lido_pac = api.get("/api/paciente/sinal?desde=0", headers=pac).json()
    assert lido_pac["ultimo"] == 2
    assert [s["n"] for s in lido_pac["sinais"]] == [1, 2]
    assert all(s["de"] == "medico" for s in lido_pac["sinais"])
    assert lido_pac["sinais"][0]["tipo"] == "offer"
    assert lido_pac["sinais"][0]["dados"]["sdp"] == sdp_secreto_oferta
    assert api.get("/api/paciente/sinal?desde=2", headers=pac).json() == {"sinais": [], "ultimo": 2}

    # Paciente responde com answer e ice; médico lê apenas o lado do paciente.
    r3 = api.post("/api/paciente/sinal", headers=pac, json={"tipo": "answer", "dados": {"sdp": sdp_secreto_resposta}})
    r4 = api.post("/api/paciente/sinal", headers=pac, json={"tipo": "ice", "dados": {"candidate": cand_secreto}})
    assert r3.status_code == 200 and r3.json() == {"n": 3}
    assert r4.status_code == 200 and r4.json() == {"n": 4}

    lido_med = api.get(f"/api/acolhe/{cid}/sinal?desde=0", headers=med).json()
    assert lido_med["ultimo"] == 4
    assert [(s["n"], s["de"], s["tipo"]) for s in lido_med["sinais"]] == [(3, "paciente", "answer"), (4, "paciente", "ice")]
    assert api.get(f"/api/acolhe/{cid}/sinal?desde=3", headers=med).json()["sinais"] == [lido_med["sinais"][1]]

    # Médico envia bye; paciente recebe a partir do último cursor.
    r5 = api.post(f"/api/acolhe/{cid}/sinal", headers=med, json={"tipo": "bye", "dados": {}})
    assert r5.status_code == 200 and r5.json() == {"n": 5}
    lido_bye = api.get("/api/paciente/sinal?desde=2", headers=pac).json()
    assert lido_bye == {"sinais": [{"n": 5, "de": "medico", "tipo": "bye", "dados": {}}], "ultimo": 5}

    # Auditoria registra eventos de ciclo de vida sem conteúdo (sem SDP nem ICE).
    eventos = [e for e in audit.listar(100) if e["evento"] == "video_sinal"]
    assert [(e["dados"]["de"], e["dados"]["tipo"]) for e in eventos] == [
        ("medico", "offer"), ("paciente", "answer"), ("medico", "bye"),
    ]
    assert audit.verificar_integridade() is True
    bruto_audit = audit.LOG.read_text(encoding="utf-8")
    assert "OFERTA_SECRETA" not in bruto_audit
    assert "RESPOSTA_SECRETA" not in bruto_audit
    assert "ICE_SECRETO" not in bruto_audit
    assert "OFERTA_SECRETA" not in api.get(f"/api/acolhe/{cid}", headers=med).text
    assert "OFERTA_SECRETA" not in api.get("/api/paciente/episodio", headers=pac).text


def test_sinalizacao_limites_tamanho_quantidade_e_validacao(api, monkeypatch):
    caso = criar_caso_elegivel(api)
    cid = caso["id"]
    med = entrar_equipe(api, "medico")
    pac = {"X-Episodio": caso["token_paciente"]}
    assert api.post(f"/api/acolhe/{cid}/sala", headers=med).status_code == 200
    admitir(api, cid, med, pac)

    # Exatamente 32 KB em `dados` ({"sdp":"..."} = 10 bytes + 32758 = 32768) é aceito.
    assert api.post(f"/api/acolhe/{cid}/sinal", headers=med,
                    json={"tipo": "offer", "dados": {"sdp": "a" * (32 * 1024 - 10)}}).status_code == 200
    # 1 byte acima de 32 KB em `dados` retorna 413 (tanto médico quanto paciente).
    assert api.post(f"/api/acolhe/{cid}/sinal", headers=med,
                    json={"tipo": "offer", "dados": {"sdp": "a" * (32 * 1024 - 9)}}).status_code == 413
    assert api.post("/api/paciente/sinal", headers=pac,
                    json={"tipo": "answer", "dados": {"sdp": "á" * (17 * 1024)}}).status_code == 413
    # Corpo gigante também é barrado com 413.
    assert api.post(f"/api/acolhe/{cid}/sinal", headers={**med, "Content-Type": "application/json"},
                    content=b'{"tipo":"offer","dados":{"sdp":"' + b"x" * 70000 + b'"}}').status_code == 413

    # Validação de schema e query.
    assert api.post(f"/api/acolhe/{cid}/sinal", headers=med, json={"tipo": "invalido", "dados": {}}).status_code == 422
    assert api.post(f"/api/acolhe/{cid}/sinal", headers=med, json={"tipo": "ice", "dados": "texto"}).status_code == 422
    assert api.post(f"/api/acolhe/{cid}/sinal", headers={**med, "Content-Type": "application/json"},
                    content=b"{json quebrado").status_code == 422
    assert api.get(f"/api/acolhe/{cid}/sinal?desde=-1", headers=med).status_code == 422
    assert api.get("/api/paciente/sinal?desde=-1", headers=pac).status_code == 422

    # Limite de quantidade de sinais por sala retorna 429.
    videochamada.limpar_sinais(cid)
    monkeypatch.setattr(videochamada, "MAX_SINAIS_SALA", 3)
    for i in range(3):
        assert api.post(f"/api/acolhe/{cid}/sinal", headers=med, json={"tipo": "ice", "dados": {"i": i}}).status_code == 200
    assert api.post("/api/paciente/sinal", headers=pac, json={"tipo": "ice", "dados": {"i": 4}}).status_code == 429


def test_sala_fechada_recusa_sinais_e_apaga_fila_ao_encerrar_ou_piorar(api):
    caso = criar_caso_elegivel(api)
    cid = caso["id"]
    med = entrar_equipe(api, "medico")
    pac = {"X-Episodio": caso["token_paciente"]}

    # Antes de abrir a sala, tudo recusa com 409.
    assert api.post(f"/api/acolhe/{cid}/sinal", headers=med, json={"tipo": "offer", "dados": {}}).status_code == 409
    assert api.get(f"/api/acolhe/{cid}/sinal", headers=med).status_code == 409
    assert api.post("/api/paciente/sinal", headers=pac, json={"tipo": "answer", "dados": {}}).status_code == 409
    assert api.get("/api/paciente/sinal", headers=pac).status_code == 409

    # Abre sala, envia sinal e encerra.
    assert api.post(f"/api/acolhe/{cid}/sala", headers=med).status_code == 200
    admitir(api, cid, med, pac)
    assert api.post(f"/api/acolhe/{cid}/sinal", headers=med, json={"tipo": "offer", "dados": {"sdp": "sala-1"}}).status_code == 200
    assert api.post(f"/api/acolhe/{cid}/sala/encerrar", headers=med).status_code == 200

    # Após encerrar, sinais são recusados e a fila anterior é apagada.
    assert api.get("/api/paciente/sinal", headers=pac).status_code == 409
    assert api.post(f"/api/acolhe/{cid}/sinal", headers=med, json={"tipo": "ice", "dados": {}}).status_code == 409
    assert cid not in videochamada._SINAIS

    # Nova sala começa limpa (nenhum sinal antigo da sala-1 vaza).
    assert api.post(f"/api/acolhe/{cid}/sala", headers=med).status_code == 200
    admitir(api, cid, med, pac)
    assert api.get("/api/paciente/sinal?desde=0", headers=pac).json() == {"sinais": [], "ultimo": 0}
    assert api.post(f"/api/acolhe/{cid}/sinal", headers=med, json={"tipo": "offer", "dados": {"sdp": "sala-2"}}).json() == {"n": 1}

    # Piora do paciente fecha a sala automaticamente e bloqueia sinais.
    assert api.post("/api/paciente/checkin", headers=pac, json={"resposta": "piorou"}).status_code == 200
    assert api.post("/api/paciente/sinal", headers=pac, json={"tipo": "answer", "dados": {}}).status_code == 409
    assert api.get(f"/api/acolhe/{cid}/sinal", headers=med).status_code == 409


def test_concordancia_dupla_revogacao_e_nova_sala(api):
    caso = criar_caso_elegivel(api)
    cid = caso["id"]
    med = entrar_equipe(api, "medico")
    pac = {"X-Episodio": caso["token_paciente"]}

    # Estado inicial antes de abrir sala.
    est_ini = api.get(f"/api/acolhe/{cid}/consulta", headers=med).json()
    assert est_ini == {
        "concordancia": {"medico": None, "paciente": None},
        "estado": "aguardando",
        "segmentos": [],
        "resumo_medico": None,
        "orientacoes_id": None,
        "erro": None,
        "sala_espera": "vazia",
    }
    ep_ini = api.get("/api/paciente/episodio", headers=pac).json()
    assert ep_ini["consulta"] == {"concordancia_paciente": None, "transcricao_ligada": False, "sala_espera": "vazia"}

    # Abre sala e médico concorda sozinho: transcrição ainda desligada.
    assert api.post(f"/api/acolhe/{cid}/sala", headers=med).status_code == 200
    admitir(api, cid, med, pac)
    r_med = api.post(f"/api/acolhe/{cid}/consulta/concordancia", headers=med, json={"concorda": True})
    assert r_med.status_code == 200
    assert r_med.json()["concordancia"] == {"medico": True, "paciente": None}
    assert api.get("/api/paciente/episodio", headers=pac).json()["consulta"] == {
        "concordancia_paciente": None, "transcricao_ligada": False, "sala_espera": "admitido",
    }

    # Paciente concorda: transcrição fica ligada para os dois.
    r_pac = api.post("/api/paciente/consulta/concordancia", headers=pac, json={"concorda": True})
    assert r_pac.status_code == 200
    assert r_pac.json() == {"concordancia_paciente": True, "transcricao_ligada": True, "sala_espera": "admitido"}
    assert api.get("/api/paciente/episodio", headers=pac).json()["consulta"] == {
        "concordancia_paciente": True, "transcricao_ligada": True, "sala_espera": "admitido",
    }
    assert api.get(f"/api/acolhe/{cid}/consulta", headers=med).json()["concordancia"] == {
        "medico": True, "paciente": True,
    }

    # Simula gravação em andamento com áudio em memória e revogação pelo paciente:
    # áudio é descartado, estado volta a aguardando, transcrição desliga, mas chamada continua funcionando.
    videochamada._AUDIOS[cid] = {"medico": [b"audio-teste"]}
    main.FILA[cid]["consulta"]["estado"] = "gravando"
    r_rev = api.post("/api/paciente/consulta/concordancia", headers=pac, json={"concorda": False})
    assert r_rev.status_code == 200
    assert r_rev.json() == {"concordancia_paciente": False, "transcricao_ligada": False, "sala_espera": "admitido"}
    assert cid not in videochamada._AUDIOS
    assert api.get(f"/api/acolhe/{cid}/consulta", headers=med).json()["estado"] == "aguardando"
    assert api.post(f"/api/acolhe/{cid}/sinal", headers=med, json={"tipo": "offer", "dados": {"sdp": "sem-gravacao"}}).status_code == 200

    # StrictBool: valores não booleanos são rejeitados com 422.
    assert api.post("/api/paciente/consulta/concordancia", headers=pac, json={"concorda": "sim"}).status_code == 422
    assert api.post(f"/api/acolhe/{cid}/consulta/concordancia", headers=med, json={"concorda": 1}).status_code == 422

    # Encerrar a sala desliga transcrição; abrir nova sala não herda concordância da anterior.
    api.post("/api/paciente/consulta/concordancia", headers=pac, json={"concorda": True})
    assert api.get("/api/paciente/episodio", headers=pac).json()["consulta"]["transcricao_ligada"] is True
    assert api.post(f"/api/acolhe/{cid}/sala/encerrar", headers=med).status_code == 200
    assert api.get("/api/paciente/episodio", headers=pac).json()["consulta"]["transcricao_ligada"] is False
    assert api.post(f"/api/acolhe/{cid}/sala", headers=med).status_code == 200
    admitir(api, cid, med, pac)
    assert api.get("/api/paciente/episodio", headers=pac).json()["consulta"] == {
        "concordancia_paciente": None, "transcricao_ligada": False, "sala_espera": "admitido",
    }
    assert api.get(f"/api/acolhe/{cid}/consulta", headers=med).json()["concordancia"] == {
        "medico": None, "paciente": None,
    }

    # Auditoria das concordâncias sem conteúdo e íntegra.
    evs = [e for e in audit.listar(100) if e["evento"] == "consulta_concordancia"]
    assert [(e["dados"]["parte"], e["dados"]["concorda"]) for e in evs] == [
        ("medico", True), ("paciente", True), ("paciente", False), ("paciente", True),
    ]
    assert audit.verificar_integridade() is True


def test_recusas_perfil_ubs_token_errado_e_isolamento_do_paciente(api):
    caso = criar_caso_elegivel(api, ubs=CENTRO)
    outro = criar_caso_elegivel(api, ubs=CENTRO)
    cid = caso["id"]
    med_centro = entrar_equipe(api, "medico", ubs=CENTRO)
    med_norte = entrar_equipe(api, "medico", ubs=NORTE)
    enf = entrar_equipe(api, "enfermeiro", ubs=CENTRO)
    acs = entrar_equipe(api, "acs", ubs=CENTRO)
    pac = {"X-Episodio": caso["token_paciente"]}
    pac_outro = {"X-Episodio": outro["token_paciente"]}

    assert api.post(f"/api/acolhe/{cid}/sala", headers=med_centro).status_code == 200

    admitir(api, cid, med_centro, pac)
    assert api.post(f"/api/acolhe/{cid}/sinal", headers=med_centro, json={"tipo": "offer", "dados": {"sdp": "privado"}}).status_code == 200

    # Sem autenticação -> 401.
    for metodo, rota, corpo in (
        ("GET", f"/api/acolhe/{cid}/sinal", None),
        ("POST", f"/api/acolhe/{cid}/sinal", {"tipo": "ice", "dados": {}}),
        ("POST", f"/api/acolhe/{cid}/consulta/concordancia", {"concorda": True}),
        ("GET", f"/api/acolhe/{cid}/consulta", None),
        ("GET", "/api/paciente/sinal", None),
        ("POST", "/api/paciente/sinal", {"tipo": "ice", "dados": {}}),
        ("POST", "/api/paciente/consulta/concordancia", {"concorda": True}),
    ):
        resp = api.request(metodo, rota, json=corpo)
        assert resp.status_code == 401, (metodo, rota, resp.status_code)

    # Outro perfil da equipe (enfermeiro / ACS) -> 403.
    for headers in (enf, acs):
        assert api.get(f"/api/acolhe/{cid}/sinal", headers=headers).status_code == 403
        assert api.post(f"/api/acolhe/{cid}/sinal", headers=headers, json={"tipo": "ice", "dados": {}}).status_code == 403
        assert api.post(f"/api/acolhe/{cid}/consulta/concordancia", headers=headers, json={"concorda": True}).status_code == 403
        assert api.get(f"/api/acolhe/{cid}/consulta", headers=headers).status_code == 403

    # Outra UBS ou caso inexistente -> 404.
    for alvo in (cid, "inexist1"):
        hdr = med_norte if alvo == cid else med_centro
        assert api.get(f"/api/acolhe/{alvo}/sinal", headers=hdr).status_code == 404
        assert api.post(f"/api/acolhe/{alvo}/sinal", headers=hdr, json={"tipo": "ice", "dados": {}}).status_code == 404
        assert api.post(f"/api/acolhe/{alvo}/consulta/concordancia", headers=hdr, json={"concorda": True}).status_code == 404
        assert api.get(f"/api/acolhe/{alvo}/consulta", headers=hdr).status_code == 404

    # Paciente de outro caso não acessa sinais do caso 1 (sua própria sala está fechada -> 409).
    assert api.get("/api/paciente/sinal", headers=pac_outro).status_code == 409

    # Token do paciente inválido ou vencido -> 401.
    assert api.get("/api/paciente/sinal", headers={"X-Episodio": "errado"}).status_code == 401
    assert api.post("/api/paciente/consulta/concordancia", headers={"X-Episodio": "errado"}, json={"concorda": True}).status_code == 401
    main.EPISODIOS[main._hash_token(caso["token_paciente"])]["expira"] = datetime.now(timezone.utc) - timedelta(seconds=1)
    assert api.get("/api/paciente/sinal", headers=pac).status_code == 401
    assert api.post("/api/paciente/consulta/concordancia", headers=pac, json={"concorda": True}).status_code == 401

    # Paciente nunca vê transcrição, resumo médico nem erro interno em /api/paciente/episodio.
    main.EPISODIOS[main._hash_token(caso["token_paciente"])]["expira"] = datetime.now(timezone.utc) + timedelta(days=1)
    main.FILA[cid]["consulta"] = {
        "sala": main.FILA[cid]["sala_video"]["nome"],
        "concordancia": {"medico": True, "paciente": True},
        "estado": "pronto",
        "segmentos": [{"id": "s1", "falante": "medico", "inicio": 0.0, "fim": 2.0, "texto": "FALA_RESTRITA"}],
        "resumo_medico": {"texto_final": "RESUMO_RESTRITO"},
        "orientacoes_id": "rasc1234",
        "erro": "ERRO_INTERNO",
    }
    ep = api.get("/api/paciente/episodio", headers=pac)
    assert ep.status_code == 200
    assert ep.json()["consulta"] == {"concordancia_paciente": True, "transcricao_ligada": False, "sala_espera": "vazia"}
    assert "FALA_RESTRITA" not in ep.text
    assert "RESUMO_RESTRITO" not in ep.text
    assert "rasc1234" not in ep.text
    assert "ERRO_INTERNO" not in ep.text


def test_persistencia_sqlite_preserva_concordancia_e_nao_grava_sdp(monkeypatch, tmp_path):
    banco = tmp_path / "video.db"
    monkeypatch.setenv("ACOLHE_DB", str(banco))
    monkeypatch.setattr(audit, "LOG", tmp_path / "audit.jsonl")
    monkeypatch.setattr(main, "FILA", {})
    monkeypatch.setattr(main, "EPISODIOS", {})
    monkeypatch.setattr(main.RASC, "db", {})
    monkeypatch.setattr(sessao, "SESSOES", {})
    monkeypatch.setattr(main, "extrair", lambda *a: {"campos": [], "texto": "", "origem_llm": "teste"})
    videochamada.limpar_memoria()

    sdp_efemero = "v=0\r\na=efemero-so-em-memoria-999"
    with TestClient(main.app) as c1:
        caso = criar_caso_elegivel(c1)
        cid = caso["id"]
        med = entrar_equipe(c1, "medico")
        pac = {"X-Episodio": caso["token_paciente"]}
        assert c1.post(f"/api/acolhe/{cid}/sala", headers=med).status_code == 200
        admitir(c1, cid, med, pac)
        assert c1.post(f"/api/acolhe/{cid}/sinal", headers=med, json={"tipo": "offer", "dados": {"sdp": sdp_efemero}}).status_code == 200
        assert c1.post(f"/api/acolhe/{cid}/consulta/concordancia", headers=med, json={"concorda": True}).status_code == 200
        assert c1.post("/api/paciente/consulta/concordancia", headers=pac, json={"concorda": True}).status_code == 200
        link_antes = c1.get("/api/paciente/episodio", headers=pac).json()

    # Simula reinício do processo: sinais em memória somem, mas a concordância persiste no SQLite.
    videochamada.limpar_memoria()
    assert sdp_efemero.encode("utf-8") not in banco.read_bytes()

    with TestClient(main.app) as c2:
        assert c2.get("/api/paciente/episodio", headers=pac).json() == link_antes
        assert c2.get(f"/api/acolhe/{cid}/consulta", headers=med).json()["concordancia"] == {
            "medico": True, "paciente": True,
        }
        # Sinais não sobreviveram ao reinício (ficaram só em memória).
        assert c2.get("/api/paciente/sinal?desde=0", headers=pac).json() == {"sinais": [], "ultimo": 0}


def test_sala_de_espera_paciente_so_entra_depois_de_admitido(api):
    caso = criar_caso_elegivel(api)
    cid = caso["id"]
    med = entrar_equipe(api, "medico")
    enf = entrar_equipe(api, "enfermeiro")
    pac = {"X-Episodio": caso["token_paciente"]}

    # Sem token de paciente, sala de espera recusa com 401.
    assert api.post("/api/paciente/consulta/entrar").status_code == 401
    # Sem sala aberta, não há sala de espera.
    assert api.post("/api/paciente/consulta/entrar", headers=pac).status_code == 409
    assert api.post(f"/api/acolhe/{cid}/sala", headers=med).status_code == 200
    # Médico não admite quem ainda não chegou; paciente não troca sinais antes de ser admitido.
    assert api.post(f"/api/acolhe/{cid}/consulta/admitir", headers=med).status_code == 409
    assert api.post("/api/paciente/consulta/entrar", headers=pac).json()["sala_espera"] == "na_espera"
    assert api.get(f"/api/acolhe/{cid}/consulta", headers=med).json()["sala_espera"] == "na_espera"
    assert api.get("/api/paciente/sinal", headers=pac).status_code == 409
    assert api.post("/api/paciente/sinal", headers=pac, json={"tipo": "answer", "dados": {}}).status_code == 409
    # Só o médico da mesma UBS admite.
    assert api.post(f"/api/acolhe/{cid}/consulta/admitir", headers=enf).status_code == 403
    assert api.post(f"/api/acolhe/{cid}/consulta/admitir", headers=entrar_equipe(api, "medico", NORTE)).status_code == 404
    assert api.post(f"/api/acolhe/{cid}/consulta/admitir", headers=med).json()["sala_espera"] == "admitido"
    assert api.get("/api/paciente/sinal", headers=pac).status_code == 200
    assert api.get("/api/paciente/episodio", headers=pac).json()["consulta"]["sala_espera"] == "admitido"
    # Entrar de novo não tira a admissão; auditoria sem conteúdo.
    assert api.post("/api/paciente/consulta/entrar", headers=pac).json()["sala_espera"] == "admitido"
    eventos = [e for e in audit.listar(500) if e["evento"] in ("sala_espera_entrou", "paciente_admitido")]
    assert [e["evento"] for e in eventos] == ["sala_espera_entrou", "paciente_admitido"]
    assert all(set(e["dados"]) == {"id"} for e in eventos)
    # Encerrar a consulta também limpa a espera no objeto salvo e na projeção.
    assert api.post(f"/api/acolhe/{cid}/consulta/encerrar", headers=med).status_code == 202
    assert main.FILA[cid]["consulta"]["espera"] == "vazia"
    assert api.get(f"/api/acolhe/{cid}/consulta", headers=med).json()["sala_espera"] == "vazia"
    assert api.get("/api/paciente/episodio", headers=pac).json()["consulta"]["sala_espera"] == "vazia"
    # Sala nova começa com a espera vazia.
    assert api.post(f"/api/acolhe/{cid}/sala", headers=med).status_code == 200
    assert api.get(f"/api/acolhe/{cid}/consulta", headers=med).json()["sala_espera"] == "vazia"
    assert api.get("/api/paciente/sinal", headers=pac).status_code == 409


def test_concordancia_recusada_apos_consulta_encerrada_e_encerramento_idempotente(api):
    caso = criar_caso_elegivel(api)
    cid = caso["id"]
    med = entrar_equipe(api, "medico")
    pac = {"X-Episodio": caso["token_paciente"]}
    assert api.post(f"/api/acolhe/{cid}/sala", headers=med).status_code == 200
    admitir(api, cid, med, pac)
    assert api.post(f"/api/acolhe/{cid}/consulta/concordancia", headers=med, json={"concorda": True}).status_code == 200
    assert api.post("/api/paciente/consulta/concordancia", headers=pac, json={"concorda": True}).status_code == 200

    # Simula consulta encerrada em andamento ("transcrevendo"): encerrar de novo é idempotente (202)
    # e cliques atrasados de concordância são recusados com 409 sem corromper o registro.
    main.FILA[cid].pop("sala_video", None)
    main.FILA[cid]["consulta"]["estado"] = "transcrevendo"
    r_idem = api.post(f"/api/acolhe/{cid}/consulta/encerrar", headers=med)
    assert r_idem.status_code == 202 and r_idem.json() == {"estado": "transcrevendo"}
    assert api.post(f"/api/acolhe/{cid}/consulta/concordancia", headers=med, json={"concorda": False}).status_code == 409
    assert api.post("/api/paciente/consulta/concordancia", headers=pac, json={"concorda": False}).status_code == 409
    assert api.get(f"/api/acolhe/{cid}/consulta", headers=med).json()["concordancia"] == {
        "medico": True, "paciente": True,
    }

    # Também recusa cliques atrasados de concordância quando a consulta já encerrou em estado "erro".
    main.FILA[cid]["consulta"]["estado"] = "erro"
    main.FILA[cid]["consulta"]["erro"] = "Sem áudio gravado."
    assert api.post(f"/api/acolhe/{cid}/consulta/concordancia", headers=med, json={"concorda": False}).status_code == 409
    assert api.post("/api/paciente/consulta/concordancia", headers=pac, json={"concorda": False}).status_code == 409
    assert api.get(f"/api/acolhe/{cid}/consulta", headers=med).json()["concordancia"] == {
        "medico": True, "paciente": True,
    }
