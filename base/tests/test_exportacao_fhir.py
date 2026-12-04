"""Contrato FHIR R4, autorização por UBS e minimização dos dados exportados."""
import pytest

from app import audit, fhir
from test_multi_ubs import NORTE, api, entrada, equipe


def rota(caso):
    return f"/api/acolhe/fila/{caso['id']}/fhir"


def test_fhir_exporta_dados_minimos_da_ubs_com_referencias_e_auditoria(api):
    enfermagem, sessao = equipe(api, perfil="enfermeiro", ubs=NORTE)
    acs, _ = equipe(api, perfil="acs", ubs=NORTE)
    outra_ubs, _ = equipe(api)
    caso = entrada(api, ubs=NORTE, pa_referida="160x100", relato="Tenho hipertensão. Texto livre sintético.",
                   identificacao={"nome": "Pessoa Fictícia", "nascimento": "1970-06-24", "sexo": "feminino",
                                  "celular": "99999999999", "email": "pessoa@example.invalid", "canal": "email"})

    for headers, status in (({}, 401), ({"X-Episodio": caso["token_paciente"]}, 401), (acs, 403), (outra_ubs, 404)):
        assert api.get(rota(caso), headers=headers).status_code == status
    assert not any(r["evento"] == "exportacao_fhir" for r in audit.listar())

    resposta = api.get(rota(caso), headers=enfermagem)
    assert resposta.status_code == 200
    assert resposta.headers["content-type"] == "application/fhir+json"
    assert resposta.headers["cache-control"] == "no-store"
    bundle = resposta.json()
    assert (bundle["resourceType"], bundle["type"]) == ("Bundle", "collection")
    referencias = {e["resource"]["resourceType"]: {"reference": e["fullUrl"]} for e in bundle["entry"]}
    recursos = {e["resource"]["resourceType"]: e["resource"] for e in bundle["entry"]}
    assert len(bundle["entry"]) == len(referencias) == 4
    for tipo, recurso in recursos.items():
        assert referencias[tipo] == {"reference": f"urn:uuid:{recurso['id']}"}

    paciente = recursos["Patient"]
    assert paciente["name"] == [{"text": "Pessoa Fictícia"}]
    assert (paciente["birthDate"], paciente["gender"]) == ("1970-06-24", "female")
    assert "telecom" not in paciente
    for dado in ("99999999999", "pessoa@example.invalid", "Texto livre sintético", caso["token_paciente"]):
        assert dado not in resposta.text
    assert recursos["Encounter"]["subject"] == referencias["Patient"]

    pa = recursos["Observation"]
    assert pa["code"]["coding"] == [{"system": "http://loinc.org", "code": "85354-9"}]
    assert pa["status"] == "preliminary" and pa["encounter"] == referencias["Encounter"]
    assert pa["subject"] == referencias["Patient"] and "effectiveDateTime" not in pa
    assert [(c["code"]["coding"][0]["code"], c["valueQuantity"]["value"], c["valueQuantity"]["code"])
            for c in pa["component"]] == [("8480-6", 160, "mm[Hg]"), ("8462-4", 100, "mm[Hg]")]

    condicao = recursos["Condition"]
    assert condicao["subject"] == condicao["asserter"] == referencias["Patient"]
    assert condicao["encounter"] == referencias["Encounter"]
    assert condicao["verificationStatus"]["coding"][0]["code"] == "unconfirmed"
    assert condicao["code"]["text"] == "Hipertensão referida pelo paciente, a confirmar"
    assert {c["code"] for c in condicao["code"]["coding"]} == {"K86", "I10"}
    evento, = [r for r in audit.listar() if r["evento"] == "exportacao_fhir"]
    assert evento["usuario"] == sessao["usuario"] and evento["dados"] == {"id": caso["id"]}
    assert audit.verificar_integridade()


def test_fhir_medico_exporta_caso_sem_identificacao_sem_pa_e_sem_atribuir_negacao(api):
    medico, _ = equipe(api)
    caso = entrada(api, relato="Não tenho hipertensão.")
    resposta = api.get(rota(caso), headers=medico)
    assert resposta.status_code == 200
    paciente, acolhimento, condicao = (e["resource"] for e in resposta.json()["entry"])
    assert set(paciente) == {"resourceType", "id"}
    assert acolhimento["resourceType"] == "Encounter"
    assert condicao["resourceType"] == "Condition"
    assert condicao["code"]["text"] == "Hipertensão a confirmar" and "asserter" not in condicao


def test_fhir_outra_linha_nao_recebe_codigo_de_hipertensao():
    item = {"id": "teste-fhir", "criado": "2026-12-04T03:00:00+00:00", "decisao": {}}
    bundle = fhir.exportar(item, "exemplo")
    assert {e["resource"]["resourceType"] for e in bundle["entry"]} == {"Patient", "Encounter"}


def test_fhir_falha_sem_expor_bundle_quando_auditoria_falha(api, monkeypatch):
    medico, _ = equipe(api)
    caso = entrada(api)

    def falha(*_):
        raise OSError("caminho da auditoria de teste")

    monkeypatch.setattr(audit, "registrar", falha)
    resposta = api.get(rota(caso), headers=medico)
    assert resposta.status_code == 503
    assert "resourceType" not in resposta.text and "caminho" not in resposta.text
