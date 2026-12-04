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
    assert "texto" not in env and "aviso_simulado" not in env  # nada de prévia de mensagem externa
    ep = p.get("/api/paciente/episodio").json()
    assert ep["estado"] == "orientacao_disponivel" and ep["orientacao"]["texto"] == texto
    # Editar depois do envio não muda o que o paciente recebeu.
    med.post(f"/api/orientacoes/{rasc['id']}/salvar", json={"texto": texto + "\nRascunho novo"})
    assert p.get("/api/paciente/episodio").json()["orientacao"]["texto"] == texto
    # Repetir o envio com a mesma chave (clique duplo, rede instável) não publica o rascunho novo, que não foi aprovado.
    rep = med.post(f"/api/orientacoes/{rasc['id']}/enviar", json={"chave_idempotencia": "k1"})
    assert rep.status_code == 200 and rep.json() == env
    assert p.get("/api/paciente/episodio").json()["orientacao"]["texto"] == texto
    # E um envio novo, sem aprovar o rascunho editado, é recusado.
    assert med.post(f"/api/orientacoes/{rasc['id']}/enviar", json={"chave_idempotencia": "k2"}).status_code >= 400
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


def test_publicacao_conclui_atendimento_e_email_entrega_link_da_versao(monkeypatch):
    """Porta do PR #6 (Eduardo): publicar conclui o atendimento; o e-mail leva só um link pessoal novo."""
    from urllib.parse import urlsplit

    from app import email_retorno

    monkeypatch.setenv("ACOLHE_PUBLIC_URL", "https://ubs.example")
    entregas = []
    monkeypatch.setattr(email_retorno, "enviar_orientacoes", lambda *args: entregas.append(args))
    caso = acolher(identificacao={"nome": "Pessoa Fictícia", "nascimento": "1978-08-10", "sexo": "nao_informado",
                                  "email": "temporario@contato.test", "canal": "email"})
    medico = equipe()
    rasc = medico.post(f"/api/acolhe/{caso['id']}/orientacoes", json={"participantes_concordam": False,
                       "notas_medico": "Retorno à unidade."}).json()
    rota = f"/api/orientacoes/{rasc['id']}"
    texto = "Retorne à UBS. Se tiver dor no peito, ligue 192."
    aprovado = medico.post(f"{rota}/aprovar", json={"texto": texto, "declaracao": True}).json()
    pedido = {"versao": aprovado["versao"]}
    assert medico.post(f"{rota}/email", json=pedido).status_code == 409  # antes de publicar, não envia
    assert medico.post(f"{rota}/enviar", json={"chave_idempotencia": "publicacao"}).json()["estado"] == "enviado"
    assert not medico.get("/api/acolhe/fila").json()
    acompanhamento = medico.get("/api/acolhe/fila?incluir_concluidos=true").json()
    assert acompanhamento[0]["status"] == "concluido"
    assert medico.post(f"{rota}/email", json=pedido).status_code == 200
    assert medico.post(f"{rota}/email", json=pedido).json()["repetido"] is True
    [(destino, link)] = entregas
    assert destino == "temporario@contato.test"
    url = urlsplit(link)
    assert url.netloc == "ubs.example" and url.path.endswith("/cuidado.html")
    assert url.fragment not in medico.get(f"/api/acolhe/{caso['id']}").text
    novo_link = paciente(url.fragment)
    assert novo_link.get("/api/paciente/episodio").json()["orientacao"]["texto"] == texto
    assert novo_link.post("/api/paciente/checkin", json={"resposta": "piorou"}).status_code == 200
    assert medico.get("/api/acolhe/fila").json()[0]["id"] == caso["id"]  # "Piorei" reabre na fila do médico


def test_email_sem_configuracao_smtp_responde_503_sem_vazar_dados(monkeypatch):
    for nome in ("ACOLHE_PUBLIC_URL", "ACOLHE_SMTP_HOST", "ACOLHE_SMTP_FROM"):
        monkeypatch.delenv(nome, raising=False)
    caso = acolher(identificacao={"nome": "Pessoa Fictícia", "nascimento": "1978-08-10", "sexo": "nao_informado",
                                  "email": "temporario@contato.test", "canal": "email"})
    medico = equipe()
    rasc = medico.post(f"/api/acolhe/{caso['id']}/orientacoes", json={"participantes_concordam": False,
                       "notas_medico": "Retorno à unidade."}).json()
    rota = f"/api/orientacoes/{rasc['id']}"
    v = medico.post(f"{rota}/aprovar", json={"texto": "Retorne à UBS. Se tiver dor no peito, ligue 192.", "declaracao": True}).json()["versao"]
    medico.post(f"{rota}/enviar", json={"chave_idempotencia": "pub"})
    r = medico.post(f"{rota}/email", json={"versao": v})
    assert r.status_code == 503 and "temporario@" not in r.text


def test_enfermagem_nao_ve_transcricao_nem_resumo_da_teleconsulta():
    caso = acolher()
    from app import main
    main.FILA[caso["id"]]["consulta"] = {"segmentos": [{"texto": "fala"}], "resumo_medico": {"texto_final": "x"}}
    assert "consulta" not in equipe("enfermeiro").get(f"/api/acolhe/{caso['id']}").json()
    assert "consulta" in equipe().get(f"/api/acolhe/{caso['id']}").json()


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


def test_checkin_agendado_no_servidor_aparece_no_link_e_silencio_vira_busca_ativa():
    r = acolher()
    pac, enf = paciente(r["token_paciente"]), equipe("enfermeiro")
    url = f"/api/acolhe/{r['id']}/checkin/agendar"
    assert TestClient(main.app).post(url, json={"quando": "2099-01-01T10:00:00Z"}).status_code == 401
    assert enf.post(url, json={"quando": "2000-01-01T10:00:00Z"}).status_code == 400  # passado
    futuro = (datetime.now(timezone.utc) + timedelta(days=3)).isoformat()
    assert enf.post(url, json={"quando": futuro, "nota": "ligar para a filha"}).status_code == 200
    assert pac.get("/api/paciente/episodio").json()["proximo_checkin"]
    fila = {x["id"]: x for x in enf.get("/api/acolhe/fila").json()}
    assert fila[r["id"]]["checkin_agendado"]["respondido"] is False
    # o paciente responde pelo link: o agendamento fica respondido e some do link
    pac.post("/api/paciente/checkin", json={"resposta": "melhorou"})
    assert pac.get("/api/paciente/episodio").json()["proximo_checkin"] is None
    item = {x["id"]: x for x in enf.get("/api/acolhe/fila").json()}[r["id"]]
    assert item["checkin_agendado"]["respondido"] and item["ultimo_checkin"]["resposta"] == "melhorou"
    assert item["ultimo_checkin"]["quem"] == "paciente"

    # outro caso: a data passa sem resposta → pendência de busca ativa criada pelo sistema, uma vez só
    r2 = acolher()
    enf.post(f"/api/acolhe/{r2['id']}/checkin/agendar", json={"quando": futuro})
    main.FILA[r2["id"]]["checkin_agendado"]["quando"] = (datetime.now(timezone.utc) - timedelta(minutes=1)).isoformat()
    enf.get("/api/acolhe/fila"); enf.get("/api/acolhe/fila")
    c = main.FILA[r2["id"]]
    buscas = [t for t in c["decisao"]["tarefas"] if "Busca ativa" in t["tarefa"]]
    assert len(buscas) == 1 and c["historico"][-1]["quem"] == "sistema"


def test_sala_de_video_recusada_para_caso_inelegivel_ou_com_alarme():
    med = equipe()
    sem_presencial = acolher(dias_desde_presencial=None)  # Res. CFM 2.314/2022: permite teleconsulta com aviso presencial
    assert med.post(f"/api/acolhe/{sem_presencial['id']}/sala").status_code == 200
    gestante = acolher(gestante=True)
    resp = med.post(f"/api/acolhe/{gestante['id']}/sala")
    assert resp.status_code == 409 and "presencial" in resp.json()["detail"]
    alarme = acolher(alarmes={**{a: "nao" for a in ALARMES}, ALARMES[0]: "sim"})
    resp = med.post(f"/api/acolhe/{alarme['id']}/sala")
    assert resp.status_code == 409 and "192" in resp.json()["detail"]
    assert paciente(alarme["token_paciente"]).get("/api/paciente/episodio").json()["sala_video"] is None


def test_sala_aberta_fecha_sozinha_quando_o_paciente_piora():
    r = acolher()
    med, pac = equipe(), paciente(r["token_paciente"])
    assert med.post(f"/api/acolhe/{r['id']}/sala").status_code == 200
    pac.post("/api/paciente/checkin", json={"resposta": "piorou"})
    assert pac.get("/api/paciente/episodio").json()["sala_video"] is None
    assert med.post(f"/api/acolhe/{r['id']}/sala").status_code == 409


def test_alarme_novo_depois_de_rebaixamento_reabre_o_caso():
    r = acolher(alarmes={**{a: "nao" for a in ALARMES}, ALARMES[0]: "sim"})
    med = equipe()
    assert med.get(f"/api/acolhe/{r['id']}").json()["decisao"]["prioridade"] == "imediato"
    med.post(f"/api/acolhe/{r['id']}/reclassificar", json={"nova_prioridade": "programado",
             "justificativa": "Avaliado por telefone: dor era muscular, sem alarme"})
    # Reconfirmar o alarme que o profissional já avaliou não desfaz o rebaixamento...
    pac = paciente(r["token_paciente"])
    pac.post(f"/api/acolhe/{r['id']}/fatos", json={"campo": ALARMES[0], "acao": "confirmar", "valor": "sim"})
    assert med.get(f"/api/acolhe/{r['id']}").json()["decisao"]["prioridade"] == "programado"
    # ...mas um alarme NOVO reabre o caso na hora, com 192.
    resp = pac.post(f"/api/acolhe/{r['id']}/fatos", json={"campo": ALARMES[1], "acao": "confirmar", "valor": "sim"}).json()
    assert resp["subiu_prioridade"] and resp["prioridade"] == "imediato"
    assert pac.get("/api/paciente/episodio").json()["ligar_192"] is True


def test_piorei_repetido_nao_duplica_a_tarefa_aberta():
    r = acolher()
    pac = paciente(r["token_paciente"])
    for _ in range(3):
        msg = pac.post("/api/paciente/checkin", json={"resposta": "piorou"}).json()["mensagem"]
    assert "fila" in msg and "vai entrar em contato" not in msg
    tarefas = equipe().get(f"/api/acolhe/{r['id']}").json()["decisao"]["tarefas"]
    assert sum(t["tarefa"].startswith("Check-in: piorou") for t in tarefas) == 1


def test_fatos_confirmar_pa_por_extenso_e_corrigir_sem_remedio():
    r = acolher()
    pac, med = paciente(r["token_paciente"]), equipe()
    assert pac.post(f"/api/acolhe/{r['id']}/fatos", json={"campo": "pa_no_texto", "acao": "confirmar", "valor": "alta"}).status_code == 200
    assert pac.post(f"/api/acolhe/{r['id']}/fatos", json={"campo": "pa_no_texto", "acao": "corrigir", "valor": "alta"}).status_code == 400
    resp = pac.post(f"/api/acolhe/{r['id']}/fatos", json={"campo": "sem_remedio", "acao": "corrigir", "valor": "sim"}).json()
    assert resp["subiu_prioridade"] and resp["prioridade"] == "no_dia" and resp["mensagem_paciente"]
    assert med.get(f"/api/acolhe/{r['id']}").json()["decisao"]["prioridade"] == "no_dia"
    # risco alto confirmado depois entra no recálculo (cefaleia súbita + risco alto vira 192)
    pac.post(f"/api/acolhe/{r['id']}/fatos", json={"campo": "risco_alto", "acao": "confirmar", "valor": "sim"})
    resp = pac.post(f"/api/acolhe/{r['id']}/fatos", json={"campo": "dor_cabeca_subita_forte", "acao": "confirmar", "valor": "sim"}).json()
    assert resp["prioridade"] == "imediato"


def test_leitura_tardia_do_relato_nao_apaga_barreira_registrada_enquanto_isso():
    corpo = {"consentimento": True, "relato": "Aperto no peito", "alarmes": {**{a: "nao" for a in ALARMES}, ALARMES[0]: "sim"},
             "dias_desde_presencial": 30}
    r = acolher(**{k: v for k, v in corpo.items() if k != "consentimento"})
    pac = paciente(r["token_paciente"])
    pac.post(f"/api/acolhe/{r['id']}/fatos", json={"campo": "risco_alto", "acao": "confirmar", "valor": "sim"})
    main.FILA[r["id"]]["decisao"].setdefault("tarefas", []).append({"para": "ACS", "tarefa": "Tarefa registrada antes da IA"})
    main._completar_relato(r["id"], main.Acolhimento(**corpo))  # a IA termina DEPOIS
    dec = main.FILA[r["id"]]["decisao"]
    assert dec["prioridade"] == "imediato" and any(t["tarefa"] == "Tarefa registrada antes da IA" for t in dec["tarefas"])
