#!/usr/bin/env bash
# Commita UMA rodada de um agente na branch agentes/rodadas, só com os arquivos dele (o orquestrador roda isto
# depois de conferir o diff e ver as três suítes verdes).
# Uso (na raiz "IA MED"):  bash trabalho/agentes/commitar_rodada.sh codex 3
set -eu
cd "$(dirname "$0")/../.."
AG="$1"; N="$2"; DIR=trabalho/agentes
[ "$(git branch --show-current)" = "agentes/rodadas" ] || { echo "não está na branch agentes/rodadas"; exit 1; }
case "$AG" in
  codex)       NOME=Codex;       LOG=$DIR/LOG_CODEX.md
               DONO="base/app base/tests base/web/acolhe/tests base/eval base/tools ml" ;;
  antigravity) NOME=Antigravity; LOG=$DIR/LOG_ANTIGRAVITY.md
               DONO=$(ls base/web/acolhe/*.html base/web/acolhe/*.js base/web/acolhe/styles.css base/app/videochamada.py base/app/resumo_consulta.py base/tests/test_videochamada*.py base/tests/test_resumo_consulta*.py base/tests/test_teleconsulta*.py 2>/dev/null || true) ;;
  escala)      NOME="Codex (escala)"; LOG=$DIR/LOG_ESCALA.md
               DONO="base/app base/tests base/web/acolhe/tests base/tools base/infra base/docs base/Dockerfile base/docker-compose.yml base/.env.example trabalho/entregas/ESCALABILIDADE.md" ;;
  usabilidade) NOME="Antigravity (usabilidade)"; LOG=$DIR/LOG_USABILIDADE.md
               DONO=$(ls base/web/acolhe/*.html base/web/acolhe/*.js base/web/acolhe/styles.css 2>/dev/null || true) ;;
  online)      NOME="Codex (online)"; LOG=$DIR/LOG_ONLINE.md
               DONO="base/Dockerfile base/Dockerfile.dockerignore base/infra trabalho/entregas/DEPLOY_ONLINE.md" ;;
  e2e)         NOME="Codex (e2e)"; LOG=$DIR/LOG_E2E.md
               DONO="base/web/acolhe/tests/e2e trabalho/E2E_RESULTADOS.md trabalho/E2E_ULTIMA_EXECUCAO.md" ;;
  pesquisa)    NOME="Codex (pesquisa)"; LOG=$DIR/LOG_PESQUISA.md
               DONO="trabalho/pesquisa_pitch trabalho/entregas/PESQUISA_PITCH.md" ;;
  *) echo "agente inválido"; exit 1 ;;
esac
DONO=$(for p in $DONO; do if [ -e "$p" ]; then echo "$p"; fi; done)  # pathspec inexistente derrubaria o git add
# Arquivos do agente que mudaram (protegidos nunca entram, mesmo se aparecerem).
git add -A -- $DONO
git reset -q -- base/configs base/.env 2>/dev/null || true
# Arquivos das frentes F10 (online) e F11 (e2e) só entram no commit do próprio agente.
[ "$AG" != online ] && git reset -q -- base/Dockerfile base/Dockerfile.dockerignore base/infra 2>/dev/null || true
[ "$AG" != e2e ] && git reset -q -- base/web/acolhe/tests/e2e 2>/dev/null || true
git add -- "$LOG" $DIR/PEDIDOS_PARA_*.md $DIR/PERGUNTAS_GODOY.md $DIR/ALERTAS.md $DIR/VALIDACAO_TELECONSULTA.md $DIR/PROMPTS_RESULTADOS.md trabalho/BUGS_04-12.md \
  "$DIR/rodadas/RESUMO_$AG.txt" "$DIR/rodadas/${AG}_${N}_saida.md" 2>/dev/null || true
git diff --cached --quiet && { echo "nada para commitar na rodada $N do $NOME"; exit 0; }
ENTRADA=$(awk -v n="$N" '$0 ~ "^## Rodada "n"([^0-9]|$)" {f=1} f && /^## Rodada / && $0 !~ "^## Rodada "n"([^0-9]|$)" {f=0} f' "$LOG")
TITULO=$(printf '%s\n' "$ENTRADA" | grep -m1 -E '^- Feito' | sed -E 's/^- Feito:? *//' | cut -c1-60)
VERIF=$(grep "rodada $N terminou" "$DIR/rodadas/RESUMO_$AG.txt" | tail -1 | sed 's/.*· //')
git commit -q -F - <<EOF
$NOME · rodada $N: ${TITULO:-melhorias}

${ENTRADA:-(o agente não registrou a rodada no log)}

Verificação independente do orquestrador: ${VERIF:-não registrada}

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
EOF
git log --oneline -1
git show --stat --format= HEAD | tail -15
# Publica na branch do PR (privado). Falha de rede não derruba o laço.
git push -q origin agentes/rodadas 2>&1 | tail -2 || true
