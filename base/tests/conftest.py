import os

# Testes determinísticos: sem serviço de NER e sem LLM real (load_dotenv não sobrescreve o que já está no ambiente).
os.environ["PII_NER_URL"] = ""
os.environ["PII_EXIGIR_NER"] = "0"  # o .env da demo exige NER; os testes que precisam ligam por monkeypatch
os.environ["LLM_PROVIDER"] = "mock"
