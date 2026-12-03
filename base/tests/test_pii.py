"""Número de telefone DITADO e transcrito por STT precisa ser mascarado; PA, dias e anos não."""
from app.pii import mascarar


def test_numero_ditado_mascarado():
    for t in ["telefone fictício 62-000-00-00-10-2.", "telefone 60 e 2 00 00 00 12 0.", "meu zap é 6200000000107",
              "liga no 62 000 00136"]:
        assert "[" in mascarar(t)[0], t


def test_nao_mascara_dado_clinico():
    for t in ["PA 150 90 140 90 hoje", "medi 170 por 110 há 3 dias, tomo 50 mg", "em 2024 e 2025 fiquei bem",
              "consulta há 365 dias", "dia 12 05 2024 medi 160 100"]:
        assert mascarar(t)[0] == t, t
