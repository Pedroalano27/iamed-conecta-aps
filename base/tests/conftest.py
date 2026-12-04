import os

# Testes determinísticos, sem ler a configuração da demo nem usar seus serviços ou banco.
os.environ["PYTHON_DOTENV_DISABLED"] = "1"
os.environ["ACOLHE_DB"] = ":memory:"
os.environ["PII_NER_URL"] = ""
os.environ["PII_EXIGIR_NER"] = "0"
os.environ["LLM_PROVIDER"] = "mock"
