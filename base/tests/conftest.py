import os

# Testes determinísticos: sem serviço de NER e sem LLM real (load_dotenv não sobrescreve o que já está no ambiente).
os.environ["PII_NER_URL"] = ""
os.environ["LLM_PROVIDER"] = "mock"
