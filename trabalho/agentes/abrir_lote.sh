#!/usr/bin/env bash
# Abre (ou reaproveita) o PR de lote agentes/rodadas -> dev para o Claude revisar. Não faz merge.
# Uso (na raiz "IA MED"): bash trabalho/agentes/abrir_lote.sh
set -eu
cd "$(dirname "$0")/../.."
R=Pedroalano27/iamed-conecta-aps
git fetch -q origin
N=$(git rev-list --count origin/dev..origin/agentes/rodadas)
[ "$N" -eq 0 ] && { echo "nada novo para a dev"; exit 0; }
ABERTO=$(gh pr list --repo $R --base dev --head agentes/rodadas --state open --json number --jq '.[0].number // empty')
if [ -n "$ABERTO" ]; then echo "PR de lote já aberto: #$ABERTO ($N commits)"; exit 0; fi
LISTA=$(git log --reverse --format='- %s' origin/dev..origin/agentes/rodadas | grep -v "Registros das rodadas" | head -40)
gh pr create --repo $R --base dev --head agentes/rodadas \
  --title "Lote $(date '+%d/%m %Hh%M'): $N commits dos agentes" --body "$(printf 'Rodadas dos agentes desde o último lote (cada uma com as três suítes verdes no laço). Revisão do Claude antes do merge.\n\n%s\n\n🤖 Generated with [Claude Code](https://claude.com/claude-code)' "$LISTA")"
