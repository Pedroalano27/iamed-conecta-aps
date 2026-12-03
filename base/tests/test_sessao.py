"""Login de demonstração: papel e usuário vêm da sessão; telas da equipe fechadas; telas do paciente abertas."""
import pytest
from fastapi.testclient import TestClient

from app import main, sessao

ALARMES = list(main._regras_has()["alarmes"])


@pytest.fixture(autouse=True)
def isolar(monkeypatch):
    monkeypatch.setattr(main.audit, "registrar", lambda *a, **k: {"hash": "0" * 16})
    monkeypatch.setattr(main, "extrair", lambda *a: {"campos": [], "texto": "", "origem_llm": "teste", "bloqueados": 0})
    main.FILA.clear()
    sessao.SESSOES.clear()


def cliente(perfil=None):
    c = TestClient(main.app)
    if perfil:
        tok = c.post("/api/login", json={"perfil": perfil, "pin": sessao._pin()}).json()["token"]
        c.headers.update({"Authorization": f"Bearer {tok}"})
    return c


def caso_192(c):
    return c.post("/api/acolhe/entrada", json={"consentimento": True, "alarmes": {**{a: "nao" for a in ALARMES}, "dor_peito": "sim"},
                                              "dias_desde_presencial": 30}).json()


def test_paciente_usa_sem_login_e_equipe_exige_sessao():
    anon = cliente()
    assert anon.get("/api/acolhe/perguntas").status_code == 200
    r = caso_192(anon)
    assert r["ligar_192"]
    # O paciente segue sem conta, mas age sobre o próprio caso pelo token do link; o id do caso não basta.
    assert anon.post(f"/api/acolhe/{r['id']}/barreira", json={"motivo": "trabalho"}).status_code == 401
    assert anon.post(f"/api/acolhe/{r['id']}/barreira", json={"motivo": "trabalho"},
                     headers={"X-Episodio": r["token_paciente"]}).status_code == 200
    outro = caso_192(anon)
    assert anon.post(f"/api/acolhe/{r['id']}/fatos", json={"campo": "dor_peito", "acao": "confirmar"},
                     headers={"X-Episodio": outro["token_paciente"]}).status_code == 401
    for metodo, url, corpo in [("get", "/api/acolhe/fila", None), ("get", f"/api/acolhe/{r['id']}", None),
                               ("post", f"/api/acolhe/{r['id']}/reclassificar", {"nova_prioridade": "programado", "papel": "medico",
                                                                                "justificativa": "rebaixamento sem login"}),
                               ("post", f"/api/acolhe/{r['id']}/checkin", {"resposta": "melhorou"}),
                               ("get", "/api/auditoria", None)]:
        resp = anon.get(url) if metodo == "get" else anon.post(url, json=corpo)
        assert resp.status_code == 401, url
    assert cliente("enfermeiro").get(f"/api/acolhe/{r['id']}").json()["decisao"]["prioridade"] == "imediato"


def test_pin_errado_e_perfil_invalido():
    c = cliente()
    assert c.post("/api/login", json={"perfil": "medico", "pin": "errado"}).status_code == 401
    assert c.post("/api/login", json={"perfil": "admin", "pin": sessao._pin()}).status_code == 400


def test_acs_nao_rebaixa_mesmo_dizendo_que_e_medico():
    acs = cliente("acs")
    r = caso_192(acs)
    resp = acs.post(f"/api/acolhe/{r['id']}/reclassificar",
                    json={"nova_prioridade": "programado", "papel": "medico", "usuario": "dra-falsa", "justificativa": "Tentando baixar como médico"})
    assert resp.status_code == 400 and "enfermeiro" in resp.json()["detail"].lower()
    assert acs.get(f"/api/acolhe/{r['id']}").json()["decisao"]["prioridade"] == "imediato"


def test_auditoria_registra_o_usuario_da_sessao(monkeypatch):
    eventos = []
    monkeypatch.setattr(main.audit, "registrar", lambda ev, u, d: (eventos.append((ev, u)), {"hash": "0" * 16})[1])
    enf = cliente("enfermeiro")
    r = caso_192(enf)
    enf.post(f"/api/acolhe/{r['id']}/reclassificar",
             json={"nova_prioridade": "programado", "usuario": "outra-pessoa", "justificativa": "Clique acidental confirmado por telefone"})
    assert ("reclassificacao", "enfermeiro-demo") in eventos


def test_orientacoes_so_medico_e_acs_fora_da_auditoria():
    r = caso_192(cliente())
    corpo = {"participantes_concordam": True, "segmentos": [{"id": "s1", "falante": "medico", "texto": "Mantenha a losartana."}]}
    assert cliente("enfermeiro").post(f"/api/acolhe/{r['id']}/orientacoes", json=corpo).status_code == 403
    assert cliente("acs").get("/api/auditoria").status_code == 403
    assert cliente("enfermeiro").get("/api/auditoria").status_code == 200


def test_sair_invalida_a_sessao_e_raiz_abre_o_acolheaps():
    c = cliente("medico")
    assert c.get("/api/acolhe/fila").status_code == 200
    c.post("/api/logout")
    assert c.get("/api/acolhe/fila").status_code == 401
    raiz = c.get("/", follow_redirects=False)
    assert raiz.status_code in (302, 307) and raiz.headers["location"].endswith("/static/acolhe/index.html")
