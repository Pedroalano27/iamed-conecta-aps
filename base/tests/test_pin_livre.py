import pytest
from fastapi import HTTPException

from app import sessao


def test_pin_livre_aceita_qualquer_pin_nao_vazio(monkeypatch):
    monkeypatch.setenv("ACOLHE_PIN_LIVRE", "1")
    assert sessao.entrar("enfermeiro", "qualquer-coisa")["perfil"] == "enfermeiro"
    with pytest.raises(HTTPException):
        sessao.entrar("enfermeiro", "  ")


def test_sem_flag_o_pin_continua_obrigatorio(monkeypatch):
    monkeypatch.delenv("ACOLHE_PIN_LIVRE", raising=False)
    monkeypatch.setenv("ACOLHE_DEMO_PIN", "pin-de-ensaio-xyz")
    with pytest.raises(HTTPException):
        sessao.entrar("enfermeiro", "errado")
