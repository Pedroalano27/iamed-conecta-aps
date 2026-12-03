#!/usr/bin/env bash
# Revisão cruzada: Codex (gpt-6.1-sol) e Antigravity (Gemini 4 Neon XHigh) em paralelo, só leitura.
# Uso (na raiz "IA MED", Git Bash):  bash trabalho/revisao_cruzada/rodar_revisao.sh
set -u
cd "$(dirname "$0")/../.."
git pull -q --ff-only || { echo "git pull falhou: resolva antes de revisar"; exit 1; }
ts=$(date +%Y%m%d_%H%M)
out=trabalho/revisao_cruzada/saida; mkdir -p "$out"
prompt=trabalho/revisao_cruzada/PROMPT_REVISAO.md
antes=$(git status --porcelain | grep -v "revisao_cruzada/saida")
echo "Commit revisado: $(git log -1 --format='%h %an %s')" | tee "$out/commit_$ts.txt"

codex exec -m "${CODEX_MODEL:-gpt-6.1-sol}" -c model_reasoning_effort=xhigh --skip-git-repo-check -s read-only -C . - < "$prompt" \
  > "$out/codex_$ts.md" 2> "$out/codex_$ts.log" &
pc=$!
agy -p "$(cat "$prompt")" --model gemini-4-neon-xhigh --print-timeout 1500s \
  > "$out/neon_$ts.md" 2> "$out/neon_$ts.log" &
pa=$!

wait $pc; ec=$?; wait $pa; ea=$?
echo "codex exit=$ec ($(wc -c < "$out/codex_$ts.md") bytes) · neon exit=$ea ($(wc -c < "$out/neon_$ts.md") bytes)"
depois=$(git status --porcelain | grep -v "revisao_cruzada/saida")
[ "$antes" = "$depois" ] && echo "Nenhum arquivo do projeto foi alterado pelos revisores." || { echo "ATENÇÃO: algum revisor alterou arquivos:"; diff <(echo "$antes") <(echo "$depois"); }
