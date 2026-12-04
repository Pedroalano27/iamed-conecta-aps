"""Testes da auditoria contínua de LGPD e decisões da IA (branch auditoria/lgpd-ia-eduardo).

Todos os dados usados aqui são 100% sintéticos. Nenhuma chamada real de LLM é feita.
"""
from __future__ import annotations

from fastapi.testclient import TestClient

from app import main, orientacoes


def _headers_medico(client: TestClient) -> dict[str, str]:
    r = client.post("/api/login", json={"perfil": "medico", "pin": "2026", "ubs": "UBS Demo Centro"})
    assert r.status_code == 200
    return {"Authorization": f"Bearer {r.json()['token']}"}


def test_orientacoes_oculta_identificacao_declarada_antes_do_llm(monkeypatch):
    """Achado 1.1 (Classe A): POST /api/acolhe/{id}/orientacoes deve apagar nome, celular e e-mail
    declarados na identificação antes de enviar transcrição/notas ao LLM, mesmo com NER desligado."""
    client = TestClient(main.app)
    h = _headers_medico(client)

    entrada = client.post("/api/acolhe/entrada", json={
        "consentimento": True,
        "ubs": "UBS Demo Centro",
        "alarmes": {"dor_peito": "nao", "falta_ar": "nao", "deficit_neurologico": "nao",
                    "alteracao_visual": "nao", "desmaio_confusao": "nao"},
        "pa_referida": "130x80",
        "dias_desde_presencial": 30,
        "relato": "Quero renovar receita.",
        "identificacao": {
            "nome": "Zuleide Quaresma Sintetica",
            "nascimento": "1958-03-15",
            "sexo": "feminino",
            "celular": "(62) 99123-4567",
            "email": "zuleide.sintetica@exemplo.invalid",
            "canal": "whatsapp",
            "quem_preenche": "paciente",
        },
    })
    assert entrada.status_code == 200
    item_id = entrada.json()["id"]

    enviados: list[str] = []

    def fake_complete(system: str, user: str, schema: dict, gravar: bool = True):
        enviados.append(f"{system}\n{user}")
        return {"itens": [], "pendencias": []}, "mock"

    monkeypatch.setattr(orientacoes, "complete_json", fake_complete)

    resp = client.post(
        f"/api/acolhe/{item_id}/orientacoes",
        headers=h,
        json={
            "participantes_concordam": True,
            "segmentos": [
                {
                    "id": "s1",
                    "falante": "medico",
                    "texto": "Dona Zuleide Quaresma Sintetica, pode manter losartana 50 mg. Se precisar ligue ou avise.",
                }
            ],
            "notas_medico": "Paciente Zuleide Quaresma Sintetica, contato (62) 99123-4567, email zuleide.sintetica@exemplo.invalid.",
        },
    )
    assert resp.status_code == 200
    assert enviados, "complete_json deveria ter sido chamado"
    prompt = enviados[0]
    assert "Zuleide" not in prompt
    assert "Quaresma" not in prompt
    assert "Sintetica" not in prompt
    assert "99123" not in prompt
    assert "zuleide.sintetica@exemplo.invalid" not in prompt
