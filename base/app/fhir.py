"""Exporta dados mínimos do acolhimento em uma coleção HL7 FHIR R4."""
import re
from uuid import NAMESPACE_URL, uuid5

from .triagem import ler_pa


_SEXO = {"feminino": "female", "masculino": "male", "outro": "other", "nao_informado": "unknown"}
_HIPERTENSAO_REFERIDA = re.compile(
    r"(?:^|[.!?\n])\s*(?:eu\s+)?(?:tenho (?:diagnóstico de )?hipertensão|sou hipertens[oa])(?=\s*(?:[.!;\n]|$))",
    re.IGNORECASE,
)


def _codigo(sistema, codigo):
    return {"coding": [{"system": sistema, "code": codigo}]}


def _componente_pa(codigo, valor):
    return {
        "code": _codigo("http://loinc.org", codigo),
        "valueQuantity": {"value": valor, "unit": "mmHg", "system": "http://unitsofmeasure.org", "code": "mm[Hg]"},
    }


def exportar(item: dict, linha: str) -> dict:
    entradas = []

    def incluir(tipo, campos):
        id_recurso = str(uuid5(NAMESPACE_URL, f"urn:acolheaps:episodio:{item['id']}:{tipo}"))
        url = f"urn:uuid:{id_recurso}"
        entradas.append({"fullUrl": url, "resource": {"resourceType": tipo, "id": id_recurso, **campos}})
        return {"reference": url}

    paciente = incluir("Patient", {
        "name": [{"text": ident["nome"]}], "birthDate": ident["nascimento"], "gender": _SEXO[ident["sexo"]],
    } if (ident := item.get("identificacao")) else {})
    acolhimento = incluir("Encounter", {
        "status": "triaged",
        "class": {"system": "http://terminology.hl7.org/CodeSystem/v3-ActCode", "code": "VR"},
        "type": [{"text": "Acolhimento digital"}],
        "subject": paciente,
        "period": {"start": item["criado"]},
    })
    if pa := ler_pa(item["decisao"].get("pa_lida")):
        incluir("Observation", {
            "status": "preliminary",
            "category": [_codigo("http://terminology.hl7.org/CodeSystem/observation-category", "vital-signs")],
            "code": {**_codigo("http://loinc.org", "85354-9"), "text": "Pressão arterial referida"},
            "subject": paciente,
            "encounter": acolhimento,
            "_effectiveDateTime": {"extension": [{
                "url": "http://hl7.org/fhir/StructureDefinition/data-absent-reason", "valueCode": "unknown",
            }]},
            "note": [{"text": "PA referida no acolhimento. Data da aferição não informada."}],
            "component": [_componente_pa("8480-6", pa[0]), _componente_pa("8462-4", pa[1])],
        })

    if linha == "has":
        # Estar na linha de HAS não prova que a pessoa tenha declarado hipertensão.
        relato_proprio = item.get("quem_preenche") == "paciente" and _HIPERTENSAO_REFERIDA.search(
            item.get("relato_mascarado") or "",
        )
        incluir("Condition", {
            "verificationStatus": _codigo("http://terminology.hl7.org/CodeSystem/condition-ver-status", "unconfirmed"),
            "code": {"coding": [
                {"system": "https://terminologia.saude.gov.br/fhir/CodeSystem/BRCIAP2", "code": "K86"},
                {"system": "http://www.saude.gov.br/fhir/r4/CodeSystem/BRCID10", "code": "I10"},
            ], "text": "Hipertensão referida pelo paciente, a confirmar" if relato_proprio else "Hipertensão a confirmar"},
            "subject": paciente,
            "encounter": acolhimento,
            **({"asserter": paciente} if relato_proprio else {}),
        })
    return {"resourceType": "Bundle", "type": "collection", "entry": entradas}
