import os

import pytest

# Testes determinísticos, sem ler a configuração da demo nem usar seus serviços ou banco.
os.environ["PYTHON_DOTENV_DISABLED"] = "1"
os.environ["ACOLHE_DB"] = ":memory:"
os.environ["PII_NER_URL"] = ""
os.environ["PII_EXIGIR_NER"] = "0"
os.environ["LLM_PROVIDER"] = "mock"
os.environ["ACOLHE_USO_IA"] = "0"


@pytest.fixture(autouse=True)
def cotas_publicas_isoladas(monkeypatch):
    from app import entrada_publica

    # O IP padrão do TestClient é o mesmo em testes independentes.
    monkeypatch.setattr(entrada_publica, "_COTA_ENTRADA", entrada_publica._CotaPorIP())
    monkeypatch.setattr(entrada_publica, "_COTA_CONVERSA", entrada_publica._CotaPorIP())
