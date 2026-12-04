"""Teleconsulta ponta a ponta (C3 + C4 + C5): áudio em memória, encerramento, ASR, dois rascunhos, aprovação e recusas."""
from datetime import datetime, timedelta, timezone
from io import BytesIO
import json
from urllib.request import OpenerDirector

import pytest
from fastapi.testclient import TestClient

from app import audit, llm, main, orientacoes, resumo_consulta, sessao, videochamada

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


def criar_caso_elegivel(api: TestClient, ubs: str = CENTRO, *, com_identificacao: bool = False) -> dict:
    corpo = {
        "consentimento": True,
        "ubs": ubs,
        "alarmes": {a: "nao" for a in ALARMES},
        "pa_referida": "130x80",
        "dias_desde_presencial": 30,
        "relato": "Quero renovar receita de losartana.",
    }
    if com_identificacao:
        corpo["identificacao"] = {
            "nome": "Antônio Ferreira",
            "nascimento": "1968-05-14",
            "sexo": "masculino",
            "celular": "(62) 99123-4567",
            "email": "antonio.ferreira@exemplo.com",
            "canal": "whatsapp",
            "quem_preenche": "paciente",
        }
    resp = api.post("/api/acolhe/entrada", json=corpo)
    assert resp.status_code == 200
    return resp.json()



def admitir(cli, cid, med, pac):
    """Sala de espera: o paciente entra e o médico admite antes de trocar sinais de vídeo."""
    assert cli.post("/api/paciente/consulta/entrar", headers=pac).json()["sala_espera"] == "na_espera"
    assert cli.post(f"/api/acolhe/{cid}/consulta/admitir", headers=med).json()["sala_espera"] == "admitido"

def test_fluxo_teleconsulta_e2e_audio_encerrar_dois_rascunhos_e_publicacao(api, monkeypatch):
    caso = criar_caso_elegivel(api, com_identificacao=True)
    cid = caso["id"]
    med = entrar_equipe(api, "medico")
    pac = {"X-Episodio": caso["token_paciente"]}

    # 1) Abre sala e registra concordância dos dois lados.
    assert api.post(f"/api/acolhe/{cid}/sala", headers=med).status_code == 200
    admitir(api, cid, med, pac)
    assert api.post(f"/api/acolhe/{cid}/sinal", headers=med, json={"tipo": "offer", "dados": {"sdp": "SDP_PRIVADO"}}).status_code == 200
    assert api.post(f"/api/acolhe/{cid}/consulta/concordancia", headers=med, json={"concorda": True}).status_code == 200
    assert api.post("/api/paciente/consulta/concordancia", headers=pac, json={"concorda": True}).status_code == 200
    assert api.get("/api/paciente/episodio", headers=pac).json()["consulta"]["transcricao_ligada"] is True

    # 2) Envia pedaços de áudio das duas trilhas (inclusive fora de ordem para provar concatenação por seq).
    r_m1 = api.post(
        f"/api/acolhe/{cid}/consulta/audio?falante=medico&seq=1",
        headers={**med, "Content-Type": "audio/webm;codecs=opus"},
        content=b"-M1",
    )
    r_m0 = api.post(
        f"/api/acolhe/{cid}/consulta/audio?falante=medico&seq=0",
        headers={**med, "Content-Type": "audio/webm;codecs=opus"},
        content=b"M0",
    )
    r_p0 = api.post(
        f"/api/acolhe/{cid}/consulta/audio?falante=paciente&seq=0&offset_s=1.0",
        headers={**med, "Content-Type": "audio/webm"},
        content=b"P0",
    )
    assert r_m1.status_code == 200 and r_m1.json()["estado"] == "gravando"
    assert r_m0.status_code == 200 and r_p0.status_code == 200
    assert api.get(f"/api/acolhe/{cid}/consulta", headers=med).json()["estado"] == "gravando"

    # Áudio fica só em memória (_AUDIOS) e não aparece em /api/acolhe/{id} nem no link do paciente.
    assert cid in videochamada._AUDIOS
    assert "M0-M1" not in api.get(f"/api/acolhe/{cid}", headers=med).text
    assert "M0-M1" not in api.get("/api/paciente/episodio", headers=pac).text

    estados_observados = []
    audios_recebidos = []
    prompts_llm = []

    def asr_falso(audio: bytes, tipo: str):
        estados_observados.append(("asr", main.FILA[cid]["consulta"]["estado"]))
        audios_recebidos.append((audio, tipo))
        if audio == b"M0-M1":
            return {
                "segmentos": [
                    {"inicio": 0.2, "fim": 2.0,
                     "texto": "Bom dia Antônio Ferreira, vamos manter a losartana, um comprimido por dia."},
                    {"inicio": 5.0, "fim": 7.5,
                     "texto": "Retorne à UBS em trinta dias. Se tiver dor no peito ou falta de ar, ligue 192."},
                ],
                "duracao": 8.0,
                "segundos": 0.3,
            }
        assert audio == b"P0"
        return {
            "segmentos": [
                {"inicio": 2.0, "fim": 3.5,
                 "texto": "Doutor, meu telefone 62 99123-4567 mudou, mas estou tomando certinho e minha PA deu 130 por 80."},
            ],
            "duracao": 4.0,
            "segundos": 0.2,
        }

    def resumo_llm_falso(_sistema, user, _esquema, **kw):
        estados_observados.append(("resumo_llm", main.FILA[cid]["consulta"]["estado"]))
        prompts_llm.append(("resumo", user))
        assert kw.get("gravar") is False
        # Dados declarados de identificação e telefone NÃO chegam ao LLM.
        assert "Antônio Ferreira" not in user
        assert "99123-4567" not in user
        return {
            "motivo": [
                {"texto": "Acompanhamento de hipertensão e continuidade da losartana.", "segmento": "s1",
                 "evidencia": "vamos manter a losartana"},
            ],
            "pontos": [
                {"texto": "Paciente refere boa adesão e PA 130/80.", "segmento": "s2",
                 "evidencia": "tomando certinho e minha PA deu 130 por 80"},
            ],
            "decisoes": [
                {"texto": "Manter losartana 1 comprimido ao dia.", "segmento": "s1",
                 "evidencia": "vamos manter a losartana, um comprimido por dia"},
                {"texto": "Retorno à UBS em 30 dias.", "segmento": "s3",
                 "evidencia": "Retorne à UBS em trinta dias"},
            ],
            "pendencias": [],
        }, "teste"

    def orient_llm_falso(_sistema, user, _esquema, **_):
        estados_observados.append(("orient_llm", main.FILA[cid]["consulta"]["estado"]))
        prompts_llm.append(("orient", user))
        assert "Antônio Ferreira" not in user
        assert "99123-4567" not in user
        return {
            "itens": [
                {"tipo": "decisao", "texto_paciente": "Continue tomando a losartana, 1 comprimido por dia.",
                 "segmento": "s1", "evidencia": "vamos manter a losartana, um comprimido por dia"},
                {"tipo": "retorno", "texto_paciente": "Volte à UBS em 30 dias.",
                 "segmento": "s3", "evidencia": "Retorne à UBS em trinta dias"},
                {"tipo": "sinal_alerta", "texto_paciente": "Se tiver dor no peito ou falta de ar, ligue 192.",
                 "segmento": "s3", "evidencia": "Se tiver dor no peito ou falta de ar, ligue 192"},
            ],
            "pendencias": [],
        }, "teste"

    monkeypatch.setattr(videochamada, "transcrever_audio", asr_falso)
    monkeypatch.setattr(resumo_consulta, "complete_json", resumo_llm_falso)
    monkeypatch.setattr(orientacoes, "complete_json", orient_llm_falso)

    # 3) Encerra a consulta: devolve 202 {"estado": "transcrevendo"}, manda bye, fecha sala e roda pipeline.
    enc = api.post(f"/api/acolhe/{cid}/consulta/encerrar", headers=med)
    assert enc.status_code == 202
    assert enc.json() == {"estado": "transcrevendo"}

    # Confirma ordem de execução e concatenação correta de seq=0 + seq=1.
    assert audios_recebidos == [(b"M0-M1", "audio/webm;codecs=opus"), (b"P0", "audio/webm")]
    assert [etapa for etapa, _ in estados_observados] == ["asr", "asr", "resumo_llm", "orient_llm"]
    assert estados_observados[0][1] == "transcrevendo"
    assert estados_observados[2][1] == "gerando"
    assert len(prompts_llm) == 2

    # Áudio e sinais foram descartados; sala foi fechada.
    assert cid not in videochamada._AUDIOS
    assert cid not in videochamada._SINAIS
    assert cid not in videochamada._PROCESSANDO
    assert api.get(f"/api/acolhe/{cid}/sinal", headers=med).status_code == 409

    # 4) Consulta pronta com segmentos ordenados por tempo (incluindo offset_s=1.0 do paciente) e dois rascunhos.
    consulta = api.get(f"/api/acolhe/{cid}/consulta", headers=med).json()
    assert consulta["estado"] == "pronto"
    assert consulta["erro"] is None
    assert [(s["id"], s["falante"], s["inicio"]) for s in consulta["segmentos"]] == [
        ("s1", "medico", 0.2),
        ("s2", "paciente", 3.0),
        ("s3", "medico", 5.0),
    ]
    assert consulta["resumo_medico"] is not None
    assert consulta["orientacoes_id"] is not None
    rid = consulta["orientacoes_id"]

    # 5) Médico lê e edita o resumo da consulta.
    resumo = api.get(f"/api/acolhe/{cid}/resumo-consulta", headers=med).json()
    assert resumo["versao"] == 1
    assert len(resumo["motivo"]) == 1 and resumo["motivo"][0]["status"] == "ok"
    assert len(resumo["pontos"]) == 1 and resumo["pontos"][0]["status"] == "ok"
    assert len(resumo["decisoes"]) == 2 and all(d["status"] == "ok" for d in resumo["decisoes"])
    texto_resumo_editado = resumo["texto_final"] + "\n\nNota clínica: paciente orientado a trazer caderneta."
    resumo_salvo = api.post(
        f"/api/acolhe/{cid}/resumo-consulta/salvar",
        headers=med,
        json={"texto_final": texto_resumo_editado},
    )
    assert resumo_salvo.status_code == 200
    assert resumo_salvo.json()["versao"] == 2
    assert resumo_salvo.json()["editado"] is True
    assert "trazer caderneta" in api.get(f"/api/acolhe/{cid}/resumo-consulta", headers=med).json()["texto_final"]

    # 6) Antes da aprovação e envio, o paciente NÃO vê o rascunho nem o resumo médico nem a transcrição.
    ep_antes = api.get("/api/paciente/episodio", headers=pac)
    assert ep_antes.status_code == 200
    dados_ep_antes = ep_antes.json()
    assert dados_ep_antes["orientacao"] is None
    assert dados_ep_antes["sala_video"] is None
    assert dados_ep_antes["consulta"] == {"concordancia_paciente": True, "transcricao_ligada": False, "sala_espera": "vazia"}
    for segredo in ("trazer caderneta", "tomando certinho", "Volte à UBS em 30 dias", rid):
        assert segredo not in ep_antes.text

    # 7) Médico abre, edita, aprova e publica as orientações no mesmo link do paciente.
    rasc = api.get(f"/api/orientacoes/{rid}", headers=med).json()
    texto_orient_final = rasc["texto_atual"].replace("30 dias", "21 dias")
    ap = api.post(f"/api/orientacoes/{rid}/aprovar", headers=med, json={"texto": texto_orient_final, "declaracao": True})
    assert ap.status_code == 200
    assert api.get("/api/paciente/episodio", headers=pac).json()["orientacao"] is None  # só após enviar

    env = api.post(f"/api/orientacoes/{rid}/enviar", headers=med, json={"chave_idempotencia": "tele-e2e-v1"})
    assert env.status_code == 200 and env.json()["estado"] == "enviado"

    # 8) Agora o paciente vê a versão aprovada no MESMO link, ainda sem resumo médico nem transcrição.
    ep_depois = api.get("/api/paciente/episodio", headers=pac)
    assert ep_depois.status_code == 200
    assert ep_depois.json()["orientacao"]["texto"] == texto_orient_final
    assert "trazer caderneta" not in ep_depois.text
    assert "tomando certinho" not in ep_depois.text

    # 9) Auditoria íntegra e completamente sem conteúdo clínico, SDP ou dados pessoais.
    assert audit.verificar_integridade() is True
    bruto_audit = audit.LOG.read_text(encoding="utf-8")
    for sensivel in ("losartana", "trazer caderneta", "tomando certinho", "Antônio", "99123-4567", "SDP_PRIVADO", "M0-M1"):
        assert sensivel not in bruto_audit
    eventos = [e["evento"] for e in audit.listar(100)]
    for esperado in (
        "consulta_gravacao_iniciada",
        "video_sinal",
        "sala_video_encerrada",
        "consulta_encerrada",
        "transcricao_local",
        "resumo_consulta_gerado",
        "consulta_processada",
        "resumo_consulta_salvo",
        "orientacao_publicada",
    ):
        assert esperado in eventos


def test_recusas_audio_encerrar_e_resumo_sem_concordancia_sala_fechada_perfil_ubs_token_e_limites(api, monkeypatch):
    caso = criar_caso_elegivel(api, ubs=CENTRO)
    cid = caso["id"]
    med_centro = entrar_equipe(api, "medico", ubs=CENTRO)
    med_norte = entrar_equipe(api, "medico", ubs=NORTE)
    enf = entrar_equipe(api, "enfermeiro", ubs=CENTRO)
    acs = entrar_equipe(api, "acs", ubs=CENTRO)
    pac = {"X-Episodio": caso["token_paciente"]}

    # Sala fechada: áudio e encerramento recusados (409); resumo ainda inexistente (404).
    assert api.post(f"/api/acolhe/{cid}/consulta/audio?falante=medico&seq=0", headers=med_centro, content=b"webm").status_code == 409
    assert api.post(f"/api/acolhe/{cid}/consulta/encerrar", headers=med_centro).status_code == 409
    assert api.get(f"/api/acolhe/{cid}/resumo-consulta", headers=med_centro).status_code == 404

    # Abre sala, mas sem concordância dos dois -> áudio recusado (409).
    assert api.post(f"/api/acolhe/{cid}/sala", headers=med_centro).status_code == 200
    admitir(api, cid, med_centro, pac)
    assert api.post(f"/api/acolhe/{cid}/consulta/audio?falante=medico&seq=0", headers=med_centro, content=b"webm").status_code == 409
    assert api.post(f"/api/acolhe/{cid}/consulta/concordancia", headers=med_centro, json={"concorda": True}).status_code == 200
    # Só o médico concordou -> ainda 409.
    assert api.post(f"/api/acolhe/{cid}/consulta/audio?falante=medico&seq=0", headers=med_centro, content=b"webm").status_code == 409
    # Paciente recusa -> ainda 409.
    assert api.post("/api/paciente/consulta/concordancia", headers=pac, json={"concorda": False}).status_code == 200
    assert api.post(f"/api/acolhe/{cid}/consulta/audio?falante=medico&seq=0", headers=med_centro, content=b"webm").status_code == 409

    # Encerrar sem concordância dupla fecha a sala, não chama ASR/LLM e orienta notas manuais.
    chamou = []
    monkeypatch.setattr(videochamada, "transcrever_audio", lambda *a, **k: chamou.append("asr"))
    monkeypatch.setattr(resumo_consulta, "complete_json", lambda *a, **k: chamou.append("llm"))
    enc_sem = api.post(f"/api/acolhe/{cid}/consulta/encerrar", headers=med_centro)
    assert enc_sem.status_code == 202
    assert enc_sem.json()["estado"] == "erro"
    assert "concordância" in enc_sem.json()["erro"]
    assert chamou == []
    assert api.get("/api/paciente/episodio", headers=pac).json()["sala_video"] is None

    # Reabre sala e registra dupla concordância para testar limites e autorizações.
    assert api.post(f"/api/acolhe/{cid}/sala", headers=med_centro).status_code == 200
    admitir(api, cid, med_centro, pac)
    assert api.post(f"/api/acolhe/{cid}/consulta/concordancia", headers=med_centro, json={"concorda": True}).status_code == 200
    assert api.post("/api/paciente/consulta/concordancia", headers=pac, json={"concorda": True}).status_code == 200

    # Validação de corpo, Content-Type e query.
    assert api.post(f"/api/acolhe/{cid}/consulta/audio?falante=medico&seq=0", headers=med_centro, content=b"").status_code == 400
    assert api.post(
        f"/api/acolhe/{cid}/consulta/audio?falante=medico&seq=0",
        headers={**med_centro, "Content-Type": "application/json"},
        content=b"{}",
    ).status_code == 415
    assert api.post(f"/api/acolhe/{cid}/consulta/audio?falante=medico&seq=-1", headers=med_centro, content=b"x").status_code == 422
    assert api.post(f"/api/acolhe/{cid}/consulta/audio?falante=outro&seq=0", headers=med_centro, content=b"x").status_code == 422

    # Limite por pedaço (413), limite total por consulta (413) e limite de quantidade de pedaços (429).
    monkeypatch.setattr(videochamada, "MAX_PEDACO_AUDIO_BYTES", 8)
    monkeypatch.setattr(videochamada, "MAX_AUDIO_CONSULTA_BYTES", 12)
    monkeypatch.setattr(videochamada, "MAX_PEDACOS_TRILHA", 2)
    assert api.post(f"/api/acolhe/{cid}/consulta/audio?falante=medico&seq=0", headers=med_centro, content=b"123456789").status_code == 413
    assert api.post(f"/api/acolhe/{cid}/consulta/audio?falante=medico&seq=0", headers=med_centro, content=b"123456").status_code == 200
    assert api.post(f"/api/acolhe/{cid}/consulta/audio?falante=medico&seq=1", headers=med_centro, content=b"1234567").status_code == 413
    assert api.post(f"/api/acolhe/{cid}/consulta/audio?falante=medico&seq=1", headers=med_centro, content=b"12345").status_code == 200
    assert api.post(f"/api/acolhe/{cid}/consulta/audio?falante=medico&seq=2", headers=med_centro, content=b"1").status_code == 429

    # Sem autenticação ou token do paciente nas rotas médicas -> 401.
    for hdr in ({}, pac, {"X-Episodio": "errado"}):
        assert api.post(f"/api/acolhe/{cid}/consulta/audio?falante=medico&seq=0", headers=hdr, content=b"1").status_code == 401
        assert api.post(f"/api/acolhe/{cid}/consulta/encerrar", headers=hdr).status_code == 401
        assert api.get(f"/api/acolhe/{cid}/resumo-consulta", headers=hdr).status_code == 401
        assert api.post(f"/api/acolhe/{cid}/resumo-consulta/salvar", headers=hdr, json={"texto_final": "ok"}).status_code == 401

    # Outro perfil da equipe (enfermeiro, ACS) -> 403.
    for hdr in (enf, acs):
        assert api.post(f"/api/acolhe/{cid}/consulta/audio?falante=medico&seq=0", headers=hdr, content=b"1").status_code == 403
        assert api.post(f"/api/acolhe/{cid}/consulta/encerrar", headers=hdr).status_code == 403
        assert api.get(f"/api/acolhe/{cid}/resumo-consulta", headers=hdr).status_code == 403
        assert api.post(f"/api/acolhe/{cid}/resumo-consulta/salvar", headers=hdr, json={"texto_final": "ok"}).status_code == 403

    # Outra UBS e caso inexistente -> 404.
    for alvo, hdr in ((cid, med_norte), ("inexist1", med_centro)):
        assert api.post(f"/api/acolhe/{alvo}/consulta/audio?falante=medico&seq=0", headers=hdr, content=b"1").status_code == 404
        assert api.post(f"/api/acolhe/{alvo}/consulta/encerrar", headers=hdr).status_code == 404
        assert api.get(f"/api/acolhe/{alvo}/resumo-consulta", headers=hdr).status_code == 404
        assert api.post(f"/api/acolhe/{alvo}/resumo-consulta/salvar", headers=hdr, json={"texto_final": "ok"}).status_code == 404

    # Token do paciente vencido -> 401.
    main.EPISODIOS[main._hash_token(caso["token_paciente"])]["expira"] = datetime.now(timezone.utc) - timedelta(seconds=1)
    assert api.get("/api/paciente/episodio", headers=pac).status_code == 401


def test_falha_asr_e_falha_ia_mantem_caminho_manual_e_falha_parcial_avisa(api, monkeypatch):
    # 1) ASR desligado (usa transcrever_audio real apontando para porta fechada): estado="erro", áudio descartado, manual funciona.
    caso1 = criar_caso_elegivel(api)
    cid1 = caso1["id"]
    med = entrar_equipe(api, "medico")
    pac1 = {"X-Episodio": caso1["token_paciente"]}
    assert api.post(f"/api/acolhe/{cid1}/sala", headers=med).status_code == 200
    assert api.post(f"/api/acolhe/{cid1}/consulta/concordancia", headers=med, json={"concorda": True}).status_code == 200
    assert api.post("/api/paciente/consulta/concordancia", headers=pac1, json={"concorda": True}).status_code == 200
    assert api.post(f"/api/acolhe/{cid1}/consulta/audio?falante=medico&seq=0", headers=med, content=b"audio-teste").status_code == 200

    monkeypatch.setenv("ASR_URL", "http://127.0.0.1:9")
    enc1 = api.post(f"/api/acolhe/{cid1}/consulta/encerrar", headers=med)
    assert enc1.status_code == 202
    est1 = api.get(f"/api/acolhe/{cid1}/consulta", headers=med).json()
    assert est1["estado"] == "erro"
    assert "notas manuais" in est1["erro"]
    assert cid1 not in videochamada._AUDIOS

    # Caminho manual continua funcionando: médico salva resumo manual e gera orientações por notas manuais.
    salvo_manual = api.post(
        f"/api/acolhe/{cid1}/resumo-consulta/salvar",
        headers=med,
        json={"texto_final": "Resumo manual: manter losartana e retorno em 30 dias."},
    )
    assert salvo_manual.status_code == 200
    assert salvo_manual.json()["origem_llm"] == "manual"
    assert api.post(f"/api/acolhe/{cid1}/resumo-consulta/salvar", headers=med, json={"texto_final": "   "}).status_code == 400

    # 2) ASR funciona, mas IA está indisponível -> segmentos preservados, estado="erro" em português.
    caso2 = criar_caso_elegivel(api)
    cid2 = caso2["id"]
    pac2 = {"X-Episodio": caso2["token_paciente"]}
    assert api.post(f"/api/acolhe/{cid2}/sala", headers=med).status_code == 200
    assert api.post(f"/api/acolhe/{cid2}/consulta/concordancia", headers=med, json={"concorda": True}).status_code == 200
    assert api.post("/api/paciente/consulta/concordancia", headers=pac2, json={"concorda": True}).status_code == 200
    assert api.post(f"/api/acolhe/{cid2}/consulta/audio?falante=medico&seq=0", headers=med, content=b"audio-m").status_code == 200

    monkeypatch.setattr(
        OpenerDirector,
        "open",
        lambda *a, **k: BytesIO(json.dumps({
            "segmentos": [{"inicio": 0.0, "fim": 2.0, "texto": "Manter losartana e voltar em 30 dias."}],
            "duracao": 2.0,
            "segundos": 0.1,
        }).encode("utf-8")),
    )
    def falhar_llm(*_a, **_k):
        raise llm.LLMIndisponivel("cota esgotada")

    monkeypatch.setattr(resumo_consulta, "complete_json", falhar_llm)
    monkeypatch.setattr(orientacoes, "complete_json", falhar_llm)
    assert api.post(f"/api/acolhe/{cid2}/consulta/encerrar", headers=med).status_code == 202
    est2 = api.get(f"/api/acolhe/{cid2}/consulta", headers=med).json()
    assert est2["estado"] == "erro"
    assert "notas manuais" in est2["erro"]
    assert len(est2["segmentos"]) == 1 and est2["segmentos"][0]["falante"] == "medico"

    # 3) Falha parcial do ASR (trilha do paciente falha, médico funciona): gera rascunhos com pendência avisando.
    caso3 = criar_caso_elegivel(api)
    cid3 = caso3["id"]
    pac3 = {"X-Episodio": caso3["token_paciente"]}
    assert api.post(f"/api/acolhe/{cid3}/sala", headers=med).status_code == 200
    assert api.post(f"/api/acolhe/{cid3}/consulta/concordancia", headers=med, json={"concorda": True}).status_code == 200
    assert api.post("/api/paciente/consulta/concordancia", headers=pac3, json={"concorda": True}).status_code == 200
    assert api.post(f"/api/acolhe/{cid3}/consulta/audio?falante=medico&seq=0", headers=med, content=b"ok-m").status_code == 200
    assert api.post(f"/api/acolhe/{cid3}/consulta/audio?falante=paciente&seq=0", headers=med, content=b"ruim-p").status_code == 200

    def asr_parcial(audio: bytes, _tipo: str):
        if audio == b"ruim-p":
            raise videochamada.ErroASR("Áudio do paciente corrompido.")
        return {
            "segmentos": [{"inicio": 0.0, "fim": 3.0, "texto": "Manter losartana. Se tiver dor no peito, ligue 192."}],
            "duracao": 3.0,
            "segundos": 0.1,
        }

    monkeypatch.setattr(videochamada, "transcrever_audio", asr_parcial)
    monkeypatch.setattr(resumo_consulta, "complete_json", lambda *a, **k: ({
        "motivo": [], "pontos": [],
        "decisoes": [{"texto": "Manter losartana.", "segmento": "s1", "evidencia": "Manter losartana"}],
        "pendencias": [],
    }, "teste"))
    monkeypatch.setattr(orientacoes, "complete_json", lambda *a, **k: ({
        "itens": [
            {"tipo": "decisao", "texto_paciente": "Continue a losartana.", "segmento": "s1", "evidencia": "Manter losartana"},
            {"tipo": "sinal_alerta", "texto_paciente": "Dor no peito: ligue 192.", "segmento": "s1", "evidencia": "dor no peito, ligue 192"},
        ],
        "pendencias": [],
    }, "teste"))
    assert api.post(f"/api/acolhe/{cid3}/consulta/encerrar", headers=med).status_code == 202
    est3 = api.get(f"/api/acolhe/{cid3}/consulta", headers=med).json()
    assert est3["estado"] == "pronto"
    assert any("paciente" in p["texto"] for p in est3["resumo_medico"]["pendencias"])


def test_persistencia_sqlite_nao_grava_audio_e_preserva_resumo_e_orientacoes(monkeypatch, tmp_path):
    banco = tmp_path / "teleconsulta.db"
    monkeypatch.setenv("ACOLHE_DB", str(banco))
    monkeypatch.setattr(audit, "LOG", tmp_path / "audit.jsonl")
    monkeypatch.setattr(main, "FILA", {})
    monkeypatch.setattr(main, "EPISODIOS", {})
    monkeypatch.setattr(main.RASC, "db", {})
    monkeypatch.setattr(sessao, "SESSOES", {})
    monkeypatch.setattr(main, "extrair", lambda *a: {"campos": [], "texto": "", "origem_llm": "teste"})
    videochamada.limpar_memoria()

    marcador_audio = b"AUDIO_BRUTO_SO_EM_MEMORIA_999"
    monkeypatch.setattr(videochamada, "transcrever_audio", lambda audio, tipo: {
        "segmentos": [{"inicio": 0.0, "fim": 2.5, "texto": "Manter losartana. Em dor no peito ligue 192."}],
        "duracao": 2.5,
        "segundos": 0.1,
    })
    monkeypatch.setattr(resumo_consulta, "complete_json", lambda *a, **k: ({
        "motivo": [{"texto": "Renovação de losartana.", "segmento": "s1", "evidencia": "Manter losartana"}],
        "pontos": [],
        "decisoes": [{"texto": "Manter losartana.", "segmento": "s1", "evidencia": "Manter losartana"}],
        "pendencias": [],
    }, "teste"))
    monkeypatch.setattr(orientacoes, "complete_json", lambda *a, **k: ({
        "itens": [
            {"tipo": "decisao", "texto_paciente": "Continue a losartana.", "segmento": "s1", "evidencia": "Manter losartana"},
            {"tipo": "sinal_alerta", "texto_paciente": "Em dor no peito ligue 192.", "segmento": "s1", "evidencia": "Em dor no peito ligue 192"},
        ],
        "pendencias": [],
    }, "teste"))

    with TestClient(main.app) as c1:
        caso = criar_caso_elegivel(c1)
        cid = caso["id"]
        med = entrar_equipe(c1, "medico")
        pac = {"X-Episodio": caso["token_paciente"]}
        assert c1.post(f"/api/acolhe/{cid}/sala", headers=med).status_code == 200
        admitir(c1, cid, med, pac)
        assert c1.post(f"/api/acolhe/{cid}/consulta/concordancia", headers=med, json={"concorda": True}).status_code == 200
        assert c1.post("/api/paciente/consulta/concordancia", headers=pac, json={"concorda": True}).status_code == 200
        assert c1.post(f"/api/acolhe/{cid}/consulta/audio?falante=medico&seq=0", headers=med, content=marcador_audio).status_code == 200
        assert c1.post(f"/api/acolhe/{cid}/consulta/encerrar", headers=med).status_code == 202
        est = c1.get(f"/api/acolhe/{cid}/consulta", headers=med).json()
        assert est["estado"] == "pronto"
        rid = est["orientacoes_id"]
        assert c1.post(
            f"/api/acolhe/{cid}/resumo-consulta/salvar",
            headers=med,
            json={"texto_final": "Resumo revisado e salvo pelo médico."},
        ).status_code == 200

    # O áudio bruto nunca foi gravado no SQLite.
    assert marcador_audio not in banco.read_bytes()
    videochamada.limpar_memoria()

    with TestClient(main.app) as c2:
        est2 = c2.get(f"/api/acolhe/{cid}/consulta", headers=med).json()
        assert est2["estado"] == "pronto"
        assert est2["orientacoes_id"] == rid
        assert est2["resumo_medico"]["texto_final"] == "Resumo revisado e salvo pelo médico."
        assert c2.get(f"/api/orientacoes/{rid}", headers=med).status_code == 200
        assert c2.get("/api/paciente/episodio", headers=pac).json()["orientacao"] is None


def test_trilha_remota_silenciosa_e_falha_parcial_de_ia_preserva_rascunho_pronto(api, monkeypatch):
    med = entrar_equipe(api, "medico")

    # 1) Trilha do paciente só com silêncio (ASR devolve segmentos=[] sem erro) e trilha do médico com fala:
    # conclui em "pronto" sem pendência espúria de erro de ASR.
    caso1 = criar_caso_elegivel(api)
    cid1 = caso1["id"]
    pac1 = {"X-Episodio": caso1["token_paciente"]}
    assert api.post(f"/api/acolhe/{cid1}/sala", headers=med).status_code == 200
    admitir(api, cid1, med, pac1)
    assert api.post(f"/api/acolhe/{cid1}/consulta/concordancia", headers=med, json={"concorda": True}).status_code == 200
    assert api.post("/api/paciente/consulta/concordancia", headers=pac1, json={"concorda": True}).status_code == 200
    assert api.post(f"/api/acolhe/{cid1}/consulta/audio?falante=medico&seq=0", headers=med, content=b"fala-m").status_code == 200
    assert api.post(f"/api/acolhe/{cid1}/consulta/audio?falante=paciente&seq=0", headers=med, content=b"silencio-p").status_code == 200

    monkeypatch.setattr(videochamada, "transcrever_audio", lambda audio, _tipo: (
        {"segmentos": [], "duracao": 5.0, "segundos": 0.1}
        if audio == b"silencio-p"
        else {
            "segmentos": [{"inicio": 0.0, "fim": 3.0, "texto": "Manter losartana 50 mg. Se tiver dor no peito ligue 192."}],
            "duracao": 5.0,
            "segundos": 0.1,
        }
    ))
    monkeypatch.setattr(resumo_consulta, "complete_json", lambda *a, **k: ({
        "motivo": [],
        "pontos": [],
        "decisoes": [{"texto": "Manter losartana 50 mg.", "segmento": "s1", "evidencia": "Manter losartana 50 mg"}],
        "pendencias": [],
    }, "teste"))
    monkeypatch.setattr(orientacoes, "complete_json", lambda *a, **k: ({
        "itens": [
            {"tipo": "decisao", "texto_paciente": "Continue a losartana 50 mg.", "segmento": "s1", "evidencia": "Manter losartana 50 mg"},
            {"tipo": "sinal_alerta", "texto_paciente": "Dor no peito: ligue 192.", "segmento": "s1", "evidencia": "dor no peito ligue 192"},
        ],
        "pendencias": [],
    }, "teste"))

    assert api.post(f"/api/acolhe/{cid1}/consulta/encerrar", headers=med).status_code == 202
    est1 = api.get(f"/api/acolhe/{cid1}/consulta", headers=med).json()
    assert est1["estado"] == "pronto"
    assert len(est1["segmentos"]) == 1 and est1["segmentos"][0]["falante"] == "medico"
    assert est1["resumo_medico"]["pendencias"] == []

    # 2) Falha parcial de IA: resumo gera, orientações falha -> estado="erro", mas resumo fica salvo e disponível.
    caso2 = criar_caso_elegivel(api)
    cid2 = caso2["id"]
    pac2 = {"X-Episodio": caso2["token_paciente"]}
    assert api.post(f"/api/acolhe/{cid2}/sala", headers=med).status_code == 200
    admitir(api, cid2, med, pac2)
    assert api.post(f"/api/acolhe/{cid2}/consulta/concordancia", headers=med, json={"concorda": True}).status_code == 200
    assert api.post("/api/paciente/consulta/concordancia", headers=pac2, json={"concorda": True}).status_code == 200
    assert api.post(f"/api/acolhe/{cid2}/consulta/audio?falante=medico&seq=0", headers=med, content=b"fala-m").status_code == 200

    def falhar_orient(*_a, **_k):
        raise llm.LLMIndisponivel("orientacoes fora")

    monkeypatch.setattr(orientacoes, "complete_json", falhar_orient)
    assert api.post(f"/api/acolhe/{cid2}/consulta/encerrar", headers=med).status_code == 202
    est2 = api.get(f"/api/acolhe/{cid2}/consulta", headers=med).json()
    assert est2["estado"] == "erro"
    assert "orientações" in est2["erro"].lower()
    assert est2["resumo_medico"] is not None
    assert est2["orientacoes_id"] is None
    assert api.get(f"/api/acolhe/{cid2}/resumo-consulta", headers=med).status_code == 200
    # Paciente continua sem ver nada.
    assert api.get("/api/paciente/episodio", headers=pac2).json()["orientacao"] is None


def test_encerrar_sala_ou_piora_durante_gravacao_descarta_audio_e_limpa_estado_fantasma(api):
    med = entrar_equipe(api, "medico")

    # 1) Médico fecha a sala por /sala/encerrar no meio da gravação: limpa _AUDIOS/_SINAIS e não fica "gravando".
    caso1 = criar_caso_elegivel(api)
    cid1 = caso1["id"]
    pac1 = {"X-Episodio": caso1["token_paciente"]}
    assert api.post(f"/api/acolhe/{cid1}/sala", headers=med).status_code == 200
    admitir(api, cid1, med, pac1)
    assert api.post(f"/api/acolhe/{cid1}/sinal", headers=med, json={"tipo": "offer", "dados": {"sdp": "O1"}}).status_code == 200
    assert api.post(f"/api/acolhe/{cid1}/consulta/concordancia", headers=med, json={"concorda": True}).status_code == 200
    assert api.post("/api/paciente/consulta/concordancia", headers=pac1, json={"concorda": True}).status_code == 200
    assert api.post(f"/api/acolhe/{cid1}/consulta/audio?falante=medico&seq=0", headers=med, content=b"audio-efemero").status_code == 200
    assert cid1 in videochamada._AUDIOS and cid1 in videochamada._SINAIS
    assert api.get(f"/api/acolhe/{cid1}/consulta", headers=med).json()["estado"] == "gravando"

    assert api.post(f"/api/acolhe/{cid1}/sala/encerrar", headers=med).status_code == 200
    est1 = api.get(f"/api/acolhe/{cid1}/consulta", headers=med).json()
    assert est1["estado"] == "aguardando"
    assert est1["sala_espera"] == "vazia"
    assert cid1 not in videochamada._AUDIOS
    assert cid1 not in videochamada._SINAIS
    assert api.get("/api/paciente/episodio", headers=pac1).json()["consulta"]["transcricao_ligada"] is False

    # 2) Paciente relata "piorou" durante a gravação: sala fecha, estado não fica "gravando" e áudio é descartado.
    caso2 = criar_caso_elegivel(api)
    cid2 = caso2["id"]
    pac2 = {"X-Episodio": caso2["token_paciente"]}
    assert api.post(f"/api/acolhe/{cid2}/sala", headers=med).status_code == 200
    admitir(api, cid2, med, pac2)
    assert api.post(f"/api/acolhe/{cid2}/consulta/concordancia", headers=med, json={"concorda": True}).status_code == 200
    assert api.post("/api/paciente/consulta/concordancia", headers=pac2, json={"concorda": True}).status_code == 200
    assert api.post(f"/api/acolhe/{cid2}/consulta/audio?falante=medico&seq=0", headers=med, content=b"audio-piora").status_code == 200
    assert cid2 in videochamada._AUDIOS

    assert api.post("/api/paciente/checkin", headers=pac2, json={"resposta": "piorou"}).status_code == 200
    est2 = api.get(f"/api/acolhe/{cid2}/consulta", headers=med).json()
    assert est2["estado"] == "aguardando"
    assert est2["sala_espera"] == "vazia"
    assert cid2 not in videochamada._AUDIOS
    assert cid2 not in videochamada._SINAIS
    assert api.post(f"/api/acolhe/{cid2}/consulta/audio?falante=medico&seq=1", headers=med, content=b"mais").status_code == 409


def test_revogacao_rapida_exige_novo_seq0_e_impede_audio_orfao_sem_cabecalho(api, monkeypatch):
    caso = criar_caso_elegivel(api)
    cid = caso["id"]
    med = entrar_equipe(api, "medico")
    pac = {"X-Episodio": caso["token_paciente"]}

    assert api.post(f"/api/acolhe/{cid}/sala", headers=med).status_code == 200
    admitir(api, cid, med, pac)
    assert api.post(f"/api/acolhe/{cid}/consulta/concordancia", headers=med, json={"concorda": True}).status_code == 200
    assert api.post("/api/paciente/consulta/concordancia", headers=pac, json={"concorda": True}).status_code == 200
    assert api.post(f"/api/acolhe/{cid}/consulta/audio?falante=medico&seq=0", headers=med, content=b"HEADER_ANTIGO").status_code == 200
    assert api.post(f"/api/acolhe/{cid}/consulta/audio?falante=medico&seq=1", headers=med, content=b"-PARTE1").status_code == 200

    # Paciente revoga e rapidamente volta a concordar antes do próximo poll do médico:
    # o áudio anterior é descartado e qualquer pedaço órfão (seq > 0) do MediaRecorder antigo é recusado com 409.
    assert api.post("/api/paciente/consulta/concordancia", headers=pac, json={"concorda": False}).status_code == 200
    assert cid not in videochamada._AUDIOS
    assert api.post("/api/paciente/consulta/concordancia", headers=pac, json={"concorda": True}).status_code == 200

    orfao_m = api.post(f"/api/acolhe/{cid}/consulta/audio?falante=medico&seq=2", headers=med, content=b"-ORFAO")
    assert orfao_m.status_code == 409 and "reiniciada" in orfao_m.json()["detail"]
    orfao_p = api.post(f"/api/acolhe/{cid}/consulta/audio?falante=paciente&seq=1", headers=med, content=b"-ORFAO-P")
    assert orfao_p.status_code == 409 and "reiniciada" in orfao_p.json()["detail"]
    assert cid not in videochamada._AUDIOS

    # Quando o MediaRecorder reinicia emitindo novo seq=0, os pedaços seguintes voltam a ser aceitos normalmente.
    assert api.post(f"/api/acolhe/{cid}/consulta/audio?falante=medico&seq=0", headers=med, content=b"NOVO_HDR").status_code == 200
    assert api.post(f"/api/acolhe/{cid}/consulta/audio?falante=medico&seq=1", headers=med, content=b"-OK").status_code == 200
    # A trilha do paciente ainda exige seu próprio seq=0 antes de aceitar seq > 0.
    assert api.post(f"/api/acolhe/{cid}/consulta/audio?falante=paciente&seq=1", headers=med, content=b"-SEM-HDR").status_code == 409
    assert api.post(f"/api/acolhe/{cid}/consulta/audio?falante=paciente&seq=0", headers=med, content=b"PAC_HDR").status_code == 200
    assert cid not in videochamada._REINICIAR_TRILHAS

    recebidos = []
    monkeypatch.setattr(videochamada, "transcrever_audio", lambda audio, _tipo: (
        recebidos.append(audio) or {
            "segmentos": [{"inicio": 0.0, "fim": 1.0, "texto": "Manter losartana. Se dor no peito ligue 192."}],
            "duracao": 1.0,
            "segundos": 0.1,
        }
    ))
    monkeypatch.setattr(resumo_consulta, "complete_json", lambda *a, **k: ({
        "motivo": [], "pontos": [],
        "decisoes": [{"texto": "Manter losartana.", "segmento": "s1", "evidencia": "Manter losartana"}],
        "pendencias": [],
    }, "teste"))
    monkeypatch.setattr(orientacoes, "complete_json", lambda *a, **k: ({
        "itens": [
            {"tipo": "decisao", "texto_paciente": "Continue a losartana.", "segmento": "s1", "evidencia": "Manter losartana"},
            {"tipo": "sinal_alerta", "texto_paciente": "Dor no peito: ligue 192.", "segmento": "s1", "evidencia": "dor no peito ligue 192"},
        ],
        "pendencias": [],
    }, "teste"))

    assert api.post(f"/api/acolhe/{cid}/consulta/encerrar", headers=med).status_code == 202
    assert recebidos == [b"NOVO_HDR-OK", b"PAC_HDR"]
    assert all(b"HEADER_ANTIGO" not in a and b"ORFAO" not in a for a in recebidos)
