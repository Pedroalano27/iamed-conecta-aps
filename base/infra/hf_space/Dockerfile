# AcolheAPS num único contêiner para o Hugging Face Spaces (Docker, CPU grátis):
# app FastAPI (7860) + NER de dados pessoais (127.0.0.1:8766) + transcrição faster-whisper (127.0.0.1:8767).
# Segredos do Space: ACOLHE_DEMO_PIN (obrigatório), HF_TOKEN (leitura do modelo NER privado, usado só no build),
# MARITACA_API_KEY (opcional; sem ela o app roda em replay).
FROM python:3.12-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHON_DOTENV_DISABLED=1 HF_HOME=/opt/hf HF_HUB_DISABLE_TELEMETRY=1
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu
COPY base/requirements.txt /app/base/requirements.txt
RUN pip install --no-cache-dir -r /app/base/requirements.txt 'cryptography>=44' \
    transformers==5.25.1 faster-whisper==1.2.1 av==18.1.1 huggingface_hub
# Whisper "small" (público) baixado no build, para a 1ª transcrição não esperar download.
RUN python -c "from faster_whisper import WhisperModel; WhisperModel('small', device='cpu', compute_type='int8')" \
    && chmod -R a+rX /opt/hf
# Modelo NER da equipe, num repositório privado; o token só existe durante este passo.
RUN --mount=type=secret,id=HF_TOKEN,mode=0444,required=true \
    python -c "from huggingface_hub import snapshot_download; snapshot_download('Pedalano27/acolheaps-ner-pii', local_dir='/opt/modelo', token=open('/run/secrets/HF_TOKEN').read().strip())" \
    && rm -rf /opt/modelo/.cache && chmod -R a+rX /opt/modelo
COPY base /app/base
COPY ml /app/ml
COPY start.sh /app/start.sh
RUN chmod +x /app/start.sh && useradd -m -u 1000 acolhe
USER 1000
WORKDIR /app/base
EXPOSE 7860
CMD ["/app/start.sh"]
