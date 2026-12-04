#!/usr/bin/env bash
# Sobe a instância de GRAVAÇÃO do vídeo (porta 8781, IA em replay, banco em memória, R$ 0)
# e carrega os 3 casos fictícios. Os links saem em trabalho/entregas/video/LINKS_GRAVACAO.local.txt.
# Uso (Git Bash, raiz "IA MED"): bash trabalho/entregas/video/subir_gravacao.sh
# Para zerar e recomeçar: feche o processo (Ctrl+C) e rode de novo. Fila vazia a cada início.
set -u
cd "$(dirname "$0")/../../../base"
SAIDA=../trabalho/entregas/video/LINKS_GRAVACAO.local.txt
powershell -NoProfile -Command "Get-NetTCPConnection -LocalPort 8781 -State Listen -ErrorAction SilentlyContinue | ForEach-Object { Stop-Process -Id \$_.OwningProcess -Force -Confirm:\$false }" >/dev/null 2>&1
export PYTHON_DOTENV_DISABLED=1 LLM_PROVIDER=replay LLM_RECORD=0 LLM_RECORD_ORIENTACOES=0 PII_NER_URL= PII_EXIGIR_NER=0 \
  ACOLHE_DB=:memory: ACOLHE_AUDIT="$(cygpath -m "${TEMP:-/tmp}")/acolhe-video-$$.jsonl" ACOLHE_LEMBRETES_AUTO=0 \
  ACOLHE_USO_IA=0 ACOLHE_DEMO_PIN=2026 ACOLHE_PUBLIC_URL=
.venv/Scripts/python.exe -B -c "
from app import llm, main
import uvicorn
llm.CACHE = llm.DEMO_CACHE
uvicorn.run(main.app, host='127.0.0.1', port=8781, access_log=False)" &
SERV=$!
for i in $(seq 1 30); do curl -s -o /dev/null http://127.0.0.1:8781/api/saude && break; sleep 1; done
.venv/Scripts/python.exe -B - "$SAIDA" <<'EOF'
import sys, httpx
from tools.gravar_demo import CASOS, corpo
B = "http://127.0.0.1:8781"
linhas = [f"Equipe (login Médico, PIN 2026, UBS Demo Centro): {B}/static/acolhe/index.html",
          f"Paciente novo (cena do alarme ao vivo): {B}/static/acolhe/paciente.html", ""]
with httpx.Client(base_url=B, trust_env=False, timeout=60) as c:
    alarmes = list(c.get("/api/acolhe/perguntas").raise_for_status().json()["alarmes"])
    for nome, i, esperado in [("Antônio (renovação, 130x80)", 3, "programado"),
                              ("Maria (dor no peito)", 2, "imediato"),
                              ("Lúcia (pós-consulta, Piorei)", 0, "no_dia")]:
        caso = c.post("/api/acolhe/entrada", json=corpo(CASOS[i], alarmes)).raise_for_status().json()
        if caso["erro_ia"] or caso["prioridade"] != esperado:
            sys.exit(f"{nome}: veio {caso['prioridade']}, esperado {esperado}. Confira o replay.")
        linhas += [nome, f"  equipe:   {B}/static/acolhe/caso.html?id={caso['id']}",
                   f"  paciente: {B}/static/acolhe/cuidado.html#{caso['token_paciente']}", ""]
open(sys.argv[1], "w", encoding="utf-8").write("\n".join(linhas))
print("\n".join(linhas))
EOF
echo "Instância de gravação no ar (pid $SERV). Ctrl+C para encerrar."
wait $SERV
