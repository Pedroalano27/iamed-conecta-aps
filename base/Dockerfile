FROM python:3.11-slim-bookworm AS ner
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 HF_HUB_OFFLINE=1
RUN pip install --no-cache-dir torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu \
    && pip install --no-cache-dir transformers==5.25.1
COPY ml/ner_pii/servico.py /opt/ml/ner_pii/servico.py
USER 10001:10001
CMD ["python", "/opt/ml/ner_pii/servico.py", "--modelo", "/modelo"]

FROM python:3.11-slim-bookworm AS asr
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 HF_HOME=/modelos
RUN apt-get update \
    && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir faster-whisper==1.2.1 av==18.1.1 \
    && install -d -o 10001 -g 10001 /modelos
COPY ml/asr/servico.py /servico.py
USER 10001:10001
ENTRYPOINT ["python", "/servico.py"]
CMD ["--modelo", "small"]

FROM python:3.13-slim-bookworm AS app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHON_DOTENV_DISABLED=1 \
    LLM_PROVIDER=replay PII_EXIGIR_NER=1 ACOLHE_DB=/state/acolhe.db ACOLHE_AUDIT=/state/audit.jsonl
WORKDIR /acolhe
COPY base/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt 'cryptography>=44' \
    && install -d -o 10001 -g 10001 /state
COPY base/app ./app
COPY base/configs ./configs
COPY base/web ./web
COPY base/data/demo_cache ./data/demo_cache
USER 10001:10001
EXPOSE 8080
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080", "--workers", "1"]
