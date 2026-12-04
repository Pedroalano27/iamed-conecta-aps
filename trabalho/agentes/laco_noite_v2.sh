#!/usr/bin/env bash
# Versão da noite (04/12): commita sozinho cada rodada verde; .env mudado (Pedro colando chave) só gera aviso.
# Laço contínuo de um agente (codex | antigravity) trabalhando no AcolheAPS.
# Uso (na raiz "IA MED", Git Bash):  bash trabalho/agentes/laco.sh codex   |   bash trabalho/agentes/laco.sh antigravity
# Para parar: crie trabalho/agentes/PARAR (os dois) ou trabalho/agentes/PARAR_codex / PARAR_antigravity.
# Termina sozinho no prazo (sábado 05/12, 7h: duas horas antes do congelamento, para o Pedro consolidar).
set -u
cd "$(dirname "$0")/../.."
AG="$1"
DIR=trabalho/agentes
PRAZO=$(date -d "2026-12-05 07:00" +%s)
mkdir -p "$DIR/rodadas"
case "$AG" in
  codex)       LOG=$DIR/LOG_CODEX.md;       BRIEF=$DIR/BRIEF_CODEX.md;       PORTA_CHECK=8782 ;;
  antigravity) LOG=$DIR/LOG_ANTIGRAVITY.md; BRIEF=$DIR/BRIEF_ANTIGRAVITY.md; PORTA_CHECK=8792 ;;
  escala)      LOG=$DIR/LOG_ESCALA.md;      BRIEF=$DIR/BRIEF_ESCALA.md;      PORTA_CHECK=8802 ;;
  usabilidade) LOG=$DIR/LOG_USABILIDADE.md; BRIEF=$DIR/BRIEF_USABILIDADE.md; PORTA_CHECK=8812 ;;
  online)      LOG=$DIR/LOG_ONLINE.md;      BRIEF=$DIR/BRIEF_ONLINE.md;      PORTA_CHECK=8822 ;;
  e2e)         LOG=$DIR/LOG_E2E.md;         BRIEF=$DIR/BRIEF_E2E.md;         PORTA_CHECK=8832 ;;
  pesquisa)    LOG=$DIR/LOG_PESQUISA.md;    BRIEF=$DIR/BRIEF_PESQUISA.md;    PORTA_CHECK=8842 ;;
  *) echo "agente inválido: $AG"; exit 1 ;;
esac
PEDIDOS="PEDIDOS_PARA_$(echo "$AG" | tr a-z A-Z).md"
touch "$LOG" "$DIR/$PEDIDOS" "$DIR/PEDIDOS_PARA_CODEX.md" "$DIR/PEDIDOS_PARA_ANTIGRAVITY.md" "$DIR/PERGUNTAS_GODOY.md"

# Arquivos que nenhum agente pode mudar: só comparamos a data de modificação (o conteúdo do .env nunca é lido).
PROTEGIDOS="base/configs/triagem_has.yaml base/configs/acolhe_has.yaml"
marca_env() { [ -e base/.env ] && stat -c "%Y %s" base/.env; }
marca() { for f in $PROTEGIDOS; do [ -e "$f" ] && stat -c "%n %Y %s" "$f"; done; }

parar_porta() {
  powershell -NoProfile -Command "Get-NetTCPConnection -LocalPort $1 -State Listen -ErrorAction SilentlyContinue | ForEach-Object { Stop-Process -Id \$_.OwningProcess -Force -Confirm:\$false }" >/dev/null 2>&1
}
testar() {  # verificação independente do orquestrador (não confia no que o agente diz)
  ( cd base
    py=.venv/Scripts/python.exe
    r1=$($py -m pytest -q -p no:cacheprovider 2>&1 | tail -1)
    r2=$($py -B web/acolhe/tests/contratos.py 2>&1 | tail -1)
    $py -B web/acolhe/tests/servidor.py "$PORTA_CHECK" >/dev/null 2>&1 &
    sleep 7
    r3=$(ACOLHE_TEST_SERVER=http://127.0.0.1:$PORTA_CHECK node web/acolhe/tests/fluxos.cjs 2>&1 | grep -E "grupos de testes|Error|AssertionError" | head -3 | tr '\n' ' ')
    parar_porta "$PORTA_CHECK"
    echo "pytest: $r1 | contratos: $r2 | fluxos: ${r3:-sem saída}" )
}

N=$(( $(ls "$DIR/rodadas" 2>/dev/null | grep -c "^${AG}_.*_saida") + 1 ))
ULTIMO="(primeira rodada: rode os testes antes de começar, para conhecer a linha de base)"
while :; do
  [ -e "$DIR/PARAR" ] || [ -e "$DIR/PARAR_$AG" ] && { echo "$(date '+%F %T') parado por arquivo PARAR"; break; }
  [ "$(date +%s)" -ge "$PRAZO" ] && { echo "$(date '+%F %T') prazo atingido"; break; }
  TS=$(date +%Y%m%d_%H%M)
  git diff > "$DIR/rodadas/${AG}_${N}_antes.patch" 2>/dev/null
  ANTES=$(marca); ENV_ANTES=$(marca_env)
  PROMPT="$(cat $DIR/REGRAS_COMUNS.md)

$(cat "$BRIEF")

# Esta rodada
Você é o agente **$AG**. Rodada $N, $(date '+%d/%m %H:%M'). Prazo final das rodadas: sábado 05/12, 7h.
Verificação independente feita pelo orquestrador ao fim da sua rodada anterior: $ULTIMO

Fim do seu log até agora (continue a sua fila daqui):
$(tail -c 3500 "$LOG" | iconv -f UTF-8 -t UTF-8 -c 2>/dev/null)

Pedidos para você: veja trabalho/agentes/$PEDIDOS.
Faça de 1 a 3 melhorias, rode os testes, acrescente a entrada 'Rodada $N' no seu log e termine."
  echo "$(date '+%F %T') rodada $N começou"
  if [ "$AG" = codex ] || [ "$AG" = escala ] || [ "$AG" = online ] || [ "$AG" = e2e ] || [ "$AG" = pesquisa ]; then
    printf '%s' "$PROMPT" | timeout 5400 codex exec -m "${CODEX_MODEL:-gpt-6.2-sol}" -c model_reasoning_effort=high \
      -s workspace-write -c sandbox_workspace_write.network_access=true --skip-git-repo-check -C . - > "$DIR/rodadas/${AG}_${N}_saida.md" 2> "$DIR/rodadas/${AG}_${N}_erro.log"
  else
    timeout 5400 agy -p "$PROMPT" --model gemini-4-neon-xhigh --mode auto --print-timeout 5000s \
      > "$DIR/rodadas/${AG}_${N}_saida.md" 2> "$DIR/rodadas/${AG}_${N}_erro.log"
  fi
  EC=$?
  DEPOIS=$(marca)
  if [ "$ANTES" != "$DEPOIS" ]; then
    echo "$(date '+%F %T') ALERTA: $AG mexeu em arquivo protegido. Laço parado." | tee -a "$DIR/ALERTAS.md"
    diff <(echo "$ANTES") <(echo "$DEPOIS") | sed 's/ [0-9]*$//' >> "$DIR/ALERTAS.md"
    touch "$DIR/PARAR_$AG"; break
  fi
  [ "$ENV_ANTES" != "$(marca_env)" ] && echo "$(date '+%F %T') aviso: base/.env mudou durante a rodada $N do $AG (o Pedro colando chave?). Laço segue." >> "$DIR/ALERTAS.md"
  ULTIMO="$(testar)"
  echo "$(date '+%F %T') rodada $N terminou (saída $EC) · $ULTIMO" | tee -a "$DIR/rodadas/RESUMO_$AG.txt"
  # Commit automático só com as três suítes verdes; trava simples para os dois laços não commitarem juntos.
  if echo "$ULTIMO" | grep -q "passed" && ! echo "$ULTIMO" | grep -qE "[0-9]+ (failed|error)"      && echo "$ULTIMO" | grep -q "contratos: OK" && echo "$ULTIMO" | grep -q "grupos de testes"; then
    until mkdir "$DIR/.trava_commit" 2>/dev/null; do sleep 5; done
    bash "$DIR/commitar_rodada.sh" "$AG" "$N" >> "$DIR/rodadas/COMMITS_$AG.txt" 2>&1       && echo "$(date '+%F %T') rodada $N commitada" >> "$DIR/rodadas/RESUMO_$AG.txt"
    rmdir "$DIR/.trava_commit"
  else
    echo "$(date '+%F %T') rodada $N NÃO commitada (testes não verdes)" >> "$DIR/rodadas/RESUMO_$AG.txt"
  fi
  N=$((N + 1))
  # Saída com erro logo de cara (cota, login, CLI): espera mais antes de tentar de novo.
  [ "$EC" -ne 0 ] && sleep 600 || sleep 90
done
