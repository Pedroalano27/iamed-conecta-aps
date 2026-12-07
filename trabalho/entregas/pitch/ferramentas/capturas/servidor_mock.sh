cd "${BASE_APP:-/c/Users/pedro/OneDrive/Documentos/pedalanocoding/IA MED/base}"
PY="${PY_APP:-$(pwd)/.venv/Scripts/python.exe}"
export PYTHON_DOTENV_DISABLED=1 LLM_PROVIDER=mock LLM_RECORD=0 LLM_RECORD_ORIENTACOES=0 PII_NER_URL= PII_EXIGIR_NER=0 \
  ACOLHE_DB=:memory: ACOLHE_AUDIT="$(cygpath -m "${TEMP:-/tmp}")/acolhe-pitch-mock-$$.jsonl" ACOLHE_LEMBRETES_AUTO=0 \
  ACOLHE_USO_IA=0 ACOLHE_DEMO_PIN=2026 ACOLHE_PUBLIC_URL=
exec "$PY" -B -m uvicorn app.main:app --host 127.0.0.1 --port 8856 --no-access-log
