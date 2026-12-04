#!/bin/sh
# Sobe NER e ASR só em 127.0.0.1 e o app na porta 7860 do Space.
set -e
if [ -z "${ACOLHE_DEMO_PIN:-}" ] || [ "$ACOLHE_DEMO_PIN" = 2026 ]; then
  echo "Defina o segredo ACOLHE_DEMO_PIN (diferente de 2026) nas configurações do Space." >&2; exit 1
fi
EST=/data; [ -d /data ] && [ -w /data ] || EST=/tmp/estado
mkdir -p "$EST"
export ACOLHE_DB="$EST/acolhe.db" ACOLHE_AUDIT="$EST/audit.jsonl" ACOLHE_USO_IA="$EST/uso_ia.jsonl"
export PII_EXIGIR_NER=1 PII_NER_URL=http://127.0.0.1:8766/entidades ASR_URL=http://127.0.0.1:8767
export ACOLHE_PUBLIC_URL="${ACOLHE_PUBLIC_URL:-https://${SPACE_HOST}}"
export ACOLHE_TETO_IA_MES="${ACOLHE_TETO_IA_MES:-30}" MARITACA_MODEL="${MARITACA_MODEL:-S5-br-sp}"
if [ -n "${MARITACA_API_KEY:-}" ]; then export LLM_PROVIDER="${LLM_PROVIDER:-maritaca}"; else export LLM_PROVIDER=replay; fi
echo "AcolheAPS: provedor=$LLM_PROVIDER estado=$EST url=$ACOLHE_PUBLIC_URL"
python /app/ml/ner_pii/servico.py --modelo /opt/modelo --porta 8766 &
python /app/ml/asr/servico.py --modelo small --porta 8767 &
i=0; until python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8767/saude')" 2>/dev/null; do
  i=$((i+1)); [ $i -gt 90 ] && break; sleep 2; done
exec python -m uvicorn app.main:app --host 0.0.0.0 --port 7860 --proxy-headers --forwarded-allow-ips '*' --no-access-log
