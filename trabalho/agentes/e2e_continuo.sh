#!/usr/bin/env bash
# E2E contínuo FORA do sandbox do Codex: roda a suíte Playwright a cada INTERVALO segundos contra um
# servidor de teste novo (porta 8838, IA falsa, R$ 0), sempre com o código atual do working tree.
# Escreve o resultado em trabalho/E2E_ULTIMA_EXECUCAO.md (o agente E2E lê e corrige testes/registra bugs)
# e acrescenta uma linha em trabalho/E2E_RESULTADOS.md. Sem IA, sem custo, não commita nada.
# Uso (raiz "IA MED", Git Bash): bash trabalho/agentes/e2e_continuo.sh [intervalo_s=900]
# Para parar: crie trabalho/agentes/PARAR_e2e_continuo. Termina sozinho em 05/12 07:00.
set -u
cd "$(dirname "$0")/../.."
RAIZ=$(pwd)
INTERVALO=${1:-900}
PORTA=8838
PRAZO=$(date -d "2026-12-05 07:00" +%s)
ULTIMA=trabalho/E2E_ULTIMA_EXECUCAO.md
HIST=trabalho/E2E_RESULTADOS.md
E2E=base/web/acolhe/tests/e2e

parar_porta() {
  powershell -NoProfile -Command "Get-NetTCPConnection -LocalPort $1 -State Listen -ErrorAction SilentlyContinue | ForEach-Object { Stop-Process -Id \$_.OwningProcess -Force -Confirm:\$false }" >/dev/null 2>&1
}

while [ "$(date +%s)" -lt "$PRAZO" ]; do
  [ -e trabalho/agentes/PARAR_e2e_continuo ] && { echo "$(date '+%F %T') parado por arquivo"; break; }
  INICIO=$(date +%s); HORA=$(date '+%d/%m %H:%M'); COMMIT=$(git rev-parse --short HEAD)
  PIN=$(( (RANDOM % 9000) + 1000 ))
  parar_porta $PORTA
  ( cd base && ACOLHE_DEMO_PIN=$PIN .venv/Scripts/python.exe -B web/acolhe/tests/e2e/servidor_e2e.py $PORTA >/dev/null 2>&1 & )
  for i in $(seq 1 30); do curl -s -o /dev/null http://127.0.0.1:$PORTA/api/saude && break; sleep 1; done
  SAIDA=$( cd "$E2E" && E2E_BASE_URL=http://127.0.0.1:$PORTA E2E_PIN=$PIN timeout 600 npx playwright test --reporter=line 2>&1 )
  parar_porta $PORTA
  DUR=$(( $(date +%s) - INICIO ))
  OK=$(echo "$SAIDA" | grep -oE "[0-9]+ passed" | tail -1 | grep -oE "[0-9]+"); OK=${OK:-0}
  FALHA=$(echo "$SAIDA" | grep -oE "[0-9]+ failed" | tail -1 | grep -oE "[0-9]+"); FALHA=${FALHA:-0}
  PULO=$(echo "$SAIDA" | grep -oE "[0-9]+ skipped" | tail -1 | grep -oE "[0-9]+"); PULO=${PULO:-0}
  FALHAS=$(echo "$SAIDA" | grep -E "^\s+[0-9]+\) " | sed 's/[─]*$//' | head -20)
  ERROS=$(echo "$SAIDA" | grep -E "Error:|Expected|Received|^\s+\+   \"" | head -40)
  {
    echo "# Última execução E2E (fora do sandbox): $HORA"
    echo
    echo "- Commit: \`$COMMIT\` · servidor de teste :$PORTA (IA falsa, R\$ 0) · duração ${DUR}s"
    echo "- **$OK ok · $FALHA falhas · $PULO pulados**"
    echo
    echo "## Falhas"
    echo '```'
    echo "${FALHAS:-nenhuma}"
    echo '```'
    echo
    echo "## Mensagens de erro (primeiras 40 linhas)"
    echo '```'
    echo "${ERROS:-nenhuma}"
    echo '```'
    echo
    echo "Screenshots e contexto de cada falha: \`base/web/acolhe/tests/e2e/test-results/\` (gitignored)."
  } > "$ULTIMA"
  echo "| $HORA | contínuo :$PORTA | $COMMIT | $OK ok, $FALHA falhas, $PULO pulados | ${DUR} s | R\$ 0 | ver E2E_ULTIMA_EXECUCAO.md |" >> "$HIST"
  echo "$(date '+%F %T') E2E: $OK ok, $FALHA falhas, $PULO pulados (${DUR}s)"
  sleep "$INTERVALO"
done
