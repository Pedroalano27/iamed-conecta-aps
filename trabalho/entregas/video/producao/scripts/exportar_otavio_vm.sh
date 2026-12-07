#!/usr/bin/env bash
# Exporta, SOMENTE LEITURA, os registros do caso do Otávio do banco da VM.
# Não altera nada na VM (sqlite aberto com mode=ro) e não reinicia containers.
# Uso (Git Bash, raiz "IA MED"):
#   bash trabalho/entregas/video/producao/scripts/exportar_otavio_vm.sh
# Saída: trabalho/entregas/video/producao/dados/otavio_vm_export.json  (fica só local)
set -euo pipefail
cd "$(dirname "$0")/.."
SAIDA=dados/otavio_vm_export.json
ssh -i ~/.ssh/acolhe_vm acolheaps-vm@35.247.246.81 \
  "sudo docker exec -i acolhe-online-app-1 python -" > "$SAIDA" <<'PY'
import json, sqlite3
c = sqlite3.connect("file:/state/acolhe.db?mode=ro", uri=True)
linhas = c.execute("SELECT colecao, chave, json FROM registros WHERE colecao <> 'sessoes'").fetchall()
alvo = {(col, k) for col, k, j in linhas if "Otávio" in j or "Otavio" in j or "OTÁVIO" in j}
# Fecha sobre registros que citam as chaves encontradas (rascunhos, episódios, transcrição).
for _ in range(3):
    chaves = {k for _, k in alvo}
    for col, k, j in linhas:
        if (col, k) not in alvo and any(ch in j or ch == k for ch in chaves if len(ch) >= 6):
            alvo.add((col, k))
# Diagnósticos territoriais já gerados (só dados agregados), para não chamar a IA de novo.
alvo |= {(col, k) for col, k, j in linhas if col == "diagnosticos_territorio"}
print(json.dumps([{"colecao": col, "chave": k, "json": json.loads(j)}
                  for col, k, j in linhas if (col, k) in alvo], ensure_ascii=False))
PY
[ -s "$SAIDA" ] || { echo "Exportação vazia: confira o acesso SSH acima."; exit 1; }
python - "$SAIDA" <<'PY'
import json, sys, collections
d = json.load(open(sys.argv[1], encoding="utf-8"))
print("registros exportados:", len(d), dict(collections.Counter(r["colecao"] for r in d)))
PY
