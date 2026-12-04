"""Testes de CLI do script local de medição de carga (tools/carga.py)."""
from __future__ import annotations

import importlib.util
from pathlib import Path
import sys
from unittest.mock import patch

import pytest


def _carregar_carga():
    caminho = Path(__file__).resolve().parents[1] / "tools" / "carga.py"
    nome = "tools_carga_test"
    spec = importlib.util.spec_from_file_location(nome, caminho)
    modulo = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    sys.modules[nome] = modulo
    try:
        spec.loader.exec_module(modulo)
    finally:
        sys.modules.pop(nome, None)
    return modulo


def test_porta_personalizada_repassada_para_executar(monkeypatch, capsys):
    carga = _carregar_carga()
    fake = {
        "quando": "2026-12-04T20:00:00-03:00",
        "acolhimentos": 4,
        "envios_simultaneos": 2,
        "duracao_s": 0.1,
        "acolhimentos_por_minuto": 2400.0,
        "entrada": {"sucessos": 4, "erros": {}, "p50_ms": 10.0, "p95_ms": 15.0},
        "fila_final_conferida": True,
        "fila": {"sucessos": 2, "erros": {}, "p50_ms": 5.0, "p95_ms": 6.0},
    }
    monkeypatch.setattr("sys.argv", ["carga.py", "--acolhimentos", "4", "--concorrencia", "2", "--porta", "8854"])
    with patch.object(carga, "executar", return_value=fake) as mock_exec:
        codigo = carga.main()
    assert codigo == 0
    assert mock_exec.call_args.kwargs["porta"] == 8854
    assert '"acolhimentos": 4' in capsys.readouterr().out


def test_porta_fora_da_faixa_rejeitada(monkeypatch):
    carga = _carregar_carga()
    monkeypatch.setattr("sys.argv", ["carga.py", "--porta", "80"])
    with pytest.raises(SystemExit) as exc:
        carga.main()
    assert exc.value.code == 2
