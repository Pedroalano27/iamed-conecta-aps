#!/usr/bin/env bash
# Servidor LOCAL para capturas do pitch: porta 8855, replay, banco em memória.
set -u
cd "${BASE_APP:-/c/Users/pedro/OneDrive/Documentos/pedalanocoding/IA MED/base}"
PY="${PY_APP:-$(pwd)/.venv/Scripts/python.exe}"
SAIDA="$1"
export PYTHON_DOTENV_DISABLED=1 LLM_PROVIDER=replay LLM_RECORD=0 LLM_RECORD_ORIENTACOES=0 PII_NER_URL= PII_EXIGIR_NER=0 \
  ACOLHE_DB=:memory: ACOLHE_AUDIT="$(cygpath -m "${TEMP:-/tmp}")/acolhe-pitch-$$.jsonl" ACOLHE_LEMBRETES_AUTO=0 \
  ACOLHE_USO_IA=0 ACOLHE_DEMO_PIN=2026 ACOLHE_PUBLIC_URL=
"$PY" -B -c "
from app import llm, main
import uvicorn
llm.CACHE = llm.DEMO_CACHE
uvicorn.run(main.app, host='127.0.0.1', port=8855, access_log=False)" &
SERV=$!
for i in $(seq 1 40); do curl -s -o /dev/null http://127.0.0.1:8855/api/saude && break; sleep 1; done
"$PY" -B - "$SAIDA" <<'PY'
import sys, json, httpx
from tools.gravar_demo import CASOS, corpo
B = "http://127.0.0.1:8855"
out = {}
with httpx.Client(base_url=B, trust_env=False, timeout=60) as c:
    alarmes = list(c.get("/api/acolhe/perguntas").raise_for_status().json()["alarmes"])
    for nome, i in [("antonio", 3), ("maria", 2), ("lucia", 0), ("jose", 1)]:
        caso = c.post("/api/acolhe/entrada", json=corpo(CASOS[i], alarmes)).raise_for_status().json()
        out[nome] = {"id": caso["id"], "token": caso["token_paciente"], "prioridade": caso["prioridade"], "erro_ia": caso.get("erro_ia")}
    tok = out["antonio"]["token"]
    for v in ["142x92", "138x88", "135x86", "131x84", "128x82", "126x80"]:
        r = c.post("/api/paciente/medicoes", json={"tipo": "pa", "valor": v}, headers={"X-Episodio": tok})
        out.setdefault("med", []).append(r.status_code)
json.dump(out, open(sys.argv[1], "w"), indent=1)
print(out)
PY
echo "PRONTO pid $SERV"
wait $SERV
