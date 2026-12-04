"""Identificação mínima do paciente: a equipe vê nome, idade, sexo e contato; a IA e a auditoria não veem nada disso."""
import json
from datetime import date

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app import conversa, extract, identificacao as ident, main, pii, sessao

REGRAS = main._regras_has()
ALARMES = {a: "nao" for a in REGRAS["alarmes"]}
ID = {"nome": "Maria das Dores Pereira", "nascimento": "1958-03-10", "sexo": "feminino",
      "celular": "(62) 99876-5432", "email": "maria.p@exemplo.com", "canal": "whatsapp", "quem_preenche": "familiar"}


@pytest.fixture
def isolar(monkeypatch):
    eventos, textos_ia = [], []
    monkeypatch.setattr(main.audit, "registrar", lambda ev, u, d: eventos.append((ev, u, d)) or {"hash": "0" * 16})

    def extrair_falso(task, texto, ctx=""):
        textos_ia.append(texto + "\n" + ctx)
        return {"campos": [], "texto": texto, "origem_llm": "teste"}
    monkeypatch.setattr(main, "extrair", extrair_falso)
    main.FILA.clear(); main.EPISODIOS.clear(); sessao.SESSOES.clear()
    return eventos, textos_ia


def _login(c, perfil="enfermeiro"):
    return {"Authorization": f"Bearer {c.post('/api/login', json={'perfil': perfil, 'pin': sessao._pin()}).json()['token']}"}


def test_duvida_do_paciente_mascara_identificacao_ja_cadastrada(isolar, monkeypatch):
    eventos, _ = isolar
    api = TestClient(main.app)
    entrada = api.post("/api/acolhe/entrada", json={"consentimento": True, "alarmes": ALARMES, "identificacao": ID}).json()
    headers = {"X-Episodio": entrada["token_paciente"]}
    retorno = "Passe na unidade em sete dias."
    publicado = {"texto": f"Para {ID['nome']}: {retorno}", "versao": 1}
    main.FILA[entrada["id"]]["orientacao_enviada"] = publicado
    pedidos = []

    def responder(_sistema, texto, _esquema, **_):
        pedidos.append(texto)
        return {"resposta": retorno, "trecho_usado": retorno, "fora_do_texto": False}, "teste"

    monkeypatch.setattr(conversa, "complete_json", responder)
    resp = api.post("/api/paciente/duvida", headers=headers, json={
        "pergunta": f"Sou {ID['nome']}. Quando volto?",
        "historico": [{"papel": "pessoa", "texto": f"Pode falar com {ID['nome']} pelo {ID['email']}?"}],
    })
    assert resp.status_code == 200 and resp.json()["trecho"] == retorno
    assert len(pedidos) == 1 and pedidos[0].count("[NOME]") == 3 and "[EMAIL]" in pedidos[0]
    assert ID["nome"] not in pedidos[0] and ID["email"] not in pedidos[0]
    assert main.FILA[entrada["id"]]["orientacao_enviada"]["texto"] == f"Para {ID['nome']}: {retorno}"

    alarme = api.post("/api/paciente/duvida", headers=headers,
                      json={"pergunta": f"Sou {ID['nome']}. Estou com falta de ar agora."})
    assert alarme.status_code == 200 and alarme.json()["alarme"] and "ligue 192" in alarme.json()["resposta"]
    assert len(pedidos) == 1 and ID["nome"] not in str(eventos) and ID["email"] not in str(eventos)


# --- validação -------------------------------------------------------------------------------------------------

def test_valida_coleta_minima():
    i = ident.Identificacao(**ID)
    assert i.celular == "62998765432" and i.email == "maria.p@exemplo.com" and i.nascimento == date(1958, 3, 10)
    assert ident.Identificacao(**{**ID, "celular": "+55 62 99876-5432"}).celular == "62998765432"
    for erro in ({"celular": None, "email": None}, {"canal": "email", "email": None}, {"canal": "whatsapp", "celular": None},
                 {"celular": "1234"}, {"email": "maria@"}, {"nascimento": "2999-01-01"}, {"nascimento": "1850-01-01"},
                 {"nome": " 1 "}, {"sexo": "x"}):
        with pytest.raises(ValidationError):
            ident.Identificacao(**{**ID, **erro})
    assert "cpf" not in ident.Identificacao.model_fields and "cns" not in ident.Identificacao.model_fields


def test_para_equipe_calcula_idade_e_rotulos():
    e = ident.para_equipe(ID)
    assert e["idade"] == ident.idade(date(1958, 3, 10)) and e["sexo_rotulo"] == "Feminino"
    assert e["celular_formatado"] == "(62) 99876-5432" and e["canal_rotulo"] == "WhatsApp" and e["menor_de_idade"] is False
    assert ident.idade(date(2000, 12, 5), hoje=date(2026, 12, 4)) == 25


@pytest.mark.parametrize("texto,esperado", [
    ("Sou Maria das Dores Pereira, estou com dores no peito", "Sou [NOME], estou com dores no peito"),
    ("A MARIA DAS DORES PEREIRA está tonta", "A [NOME] está tonta"),
    ("Pereira disse que a dor voltou", "[NOME] disse que a dor voltou"),
    ("meu zap 62 99876 5432 ou 998765432, maria.p@exemplo.com", "meu zap [TELEFONE] ou [TELEFONE], [EMAIL]"),
    ("tenho dores nas costas e falta de ar", "tenho dores nas costas e falta de ar"),  # parte clínica do nome fica
    ("Oi\u034f, sou Maria das Dores Pereira. Estou tonta.", "Oi\u034f, sou [NOME]. Estou tonta."),
    ("ܐ\u0730, Pereira disse que a dor voltou", "ܐ\u0730, [NOME] disse que a dor voltou"),
    ("Fale com Maria\u034f das Dores Pereira\u034f, sinto tontura.", "Fale com [NOME], sinto tontura."),
])
def test_ocultar(texto, esperado):
    assert ident.ocultar(texto, ident.termos(ID)) == esperado


# --- separação: equipe vê, IA e auditoria não ----------------------------------------------------------------

def test_entrada_guarda_para_equipe_e_nao_envia_a_ia(isolar):
    eventos, textos_ia = isolar
    c = TestClient(main.app)
    relato = "Aqui é a filha. A Maria das Dores Pereira está sem o remédio faz 3 dias. Liga no 62 99876-5432."
    r = c.post("/api/acolhe/entrada", json={"consentimento": True, "alarmes": ALARMES, "relato": relato,
                                            "conversa": [{"papel": "pessoa", "texto": "Sou Pereira, maria.p@exemplo.com"}],
                                            "identificacao": ID})
    assert r.status_code == 200, r.text
    enviado = "\n".join(textos_ia)
    for dado in ("Maria", "Pereira", "99876", "5432", "maria.p@", "1958"):
        assert dado not in enviado, dado
    assert "[NOME]" in enviado and "[TELEFONE]" in enviado and "remédio" in enviado

    auditado = json.dumps([d for _, _, d in eventos], ensure_ascii=False)
    for dado in ("Maria", "Pereira", "99876", "maria.p@", "1958"):
        assert dado not in auditado, dado

    cid = r.json()["id"]
    assert main.FILA[cid]["quem_preenche"] == "familiar"
    assert "identificacao" not in main.FILA[cid]["entrada"]
    assert "Pereira" not in json.dumps(main.FILA[cid]["entrada"], ensure_ascii=False)  # conversa mascarada também

    assert c.get(f"/api/acolhe/{cid}").status_code == 401  # só a equipe autenticada
    item = c.get(f"/api/acolhe/{cid}", headers=_login(c)).json()
    assert item["identificacao"]["nome"] == "Maria das Dores Pereira" and item["identificacao"]["celular"] == "62998765432"
    linha = next(x for x in c.get("/api/acolhe/fila", headers=_login(c)).json() if x["id"] == cid)
    assert linha["paciente"]["nome"] == "Maria das Dores Pereira" and "celular" not in linha["paciente"]


def test_sem_identificacao_continua_funcionando(isolar):
    c = TestClient(main.app)
    r = c.post("/api/acolhe/entrada", json={"consentimento": True, "alarmes": ALARMES, "relato": "acabou o remédio"})
    assert r.status_code == 200
    assert c.get(f"/api/acolhe/{r.json()['id']}", headers=_login(c)).json()["identificacao"] is None


@pytest.mark.parametrize("alarmes", [ALARMES, {**ALARMES, "dor_peito": "sim"}])
def test_autor_fora_do_catalogo_nao_vai_a_ia_nem_a_auditoria(isolar, alarmes):
    eventos, textos_ia = isolar
    r = TestClient(main.app).post("/api/acolhe/entrada", json={
        "consentimento": True, "alarmes": alarmes, "relato": "Estou tonta.",
        "quem_preenche": "Pessoa Inventada, autora.sintetica@example.com",
    })
    assert r.status_code == 200
    assert r.json()["ligar_192"] == (alarmes["dor_peito"] == "sim")
    caso = main.FILA[r.json()["id"]]
    assert caso["quem_preenche"] == caso["entrada"]["quem_preenche"] == "paciente"
    assert textos_ia and "quem preenche: paciente" in textos_ia[0]
    assert next(usuario for evento, usuario, _ in eventos if evento == "acolhimento") == "paciente"


@pytest.mark.parametrize("exigir_ner", [False, True])
def test_extracao_mascara_contexto_da_conversa(isolar, monkeypatch, exigir_ner):
    chamadas = []
    monkeypatch.setattr(main, "extrair", extract.extrair)
    monkeypatch.setattr(extract, "complete_json", lambda _prompt, texto, _schema: chamadas.append(texto) or ({}, "teste"))
    monkeypatch.setenv("PII_EXIGIR_NER", str(int(exigir_ner)))

    def ner(texto):
        nome = "Pessoa Sintética"
        if nome not in texto:
            return [], "ativo"
        if exigir_ner:
            return [], "falhou"
        inicio = texto.index(nome)
        return [{"inicio": inicio, "fim": inicio + len(nome), "tipo": "NOME"}], "ativo"

    monkeypatch.setattr(pii, "_ner", ner)
    r = TestClient(main.app).post("/api/acolhe/entrada", json={
        "consentimento": True, "alarmes": ALARMES, "relato": "Desde ontem.",
        "conversa": [{"papel": "assistente", "texto": "Desde quando, Pessoa Sintética (teste@example.com)?"}],
    })
    assert r.status_code == 200
    if exigir_ner:
        assert not chamadas
        assert r.json()["erro_ia"]
        assert main.FILA[r.json()["id"]]["relato_mascarado"] == "Desde ontem."
    else:
        assert chamadas and "Desde quando, [NOME] ([EMAIL])?" in chamadas[0]
        assert "Pessoa Sintética" not in chamadas[0] and "teste@example.com" not in chamadas[0]


def test_menor_de_idade_gera_aviso_para_equipe(isolar):
    hoje = date.today()
    menor = {**ID, "nascimento": date(hoje.year - 16, 1, 1).isoformat()}
    r = TestClient(main.app).post("/api/acolhe/entrada", json={"consentimento": True, "alarmes": ALARMES, "identificacao": menor})
    assert r.status_code == 200
    assert any(a.get("tipo") == "menor_de_idade" for a in main.FILA[r.json()["id"]]["decisao"].get("avisos", []))


def test_identificacao_invalida_e_recusada(isolar):
    r = TestClient(main.app).post("/api/acolhe/entrada", json={"consentimento": True, "alarmes": ALARMES,
                                                               "identificacao": {**ID, "celular": None, "email": None}})
    assert r.status_code == 422


def test_conversa_apaga_nome_e_contato_antes_da_ia(isolar, monkeypatch):
    chamadas = []

    def llm(system, user, schema, gravar=True):
        chamadas.append(user)
        return {"resposta": "Entendi. Desde quando?", "sugestoes": [], "possivel_alarme": [], "pronto": False}, "teste"
    monkeypatch.setattr(conversa, "complete_json", llm)
    hist = [{"papel": "assistente", "texto": conversa.ABERTURA},
            {"papel": "pessoa", "texto": "Aqui é a Maria das Dores Pereira, meu zap 62998765432. Estou com dor de cabeça leve."}]
    r = TestClient(main.app).post("/api/conversa/acolhimento", json={
        "consentimento": True, "quem_preenche": "paciente", "alarmes": ALARMES, "historico": hist,
        "ocultar": [ID["nome"], ID["celular"], ID["email"]]})
    assert r.status_code == 200, r.text
    assert chamadas and "Maria" not in chamadas[0] and "Pereira" not in chamadas[0] and "99876" not in chamadas[0]
    assert "dor de cabeça" in chamadas[0]
