#!/usr/bin/env bash
# Implanta o AcolheAPS numa VM Ubuntu 24.04 (Google Cloud ou Oracle) a partir do Windows (Git Bash).
# Uso, na raiz "IA MED":  bash base/infra/online/implantar_vm.sh usuario@IP [commit=HEAD]
# - Usa a chave ~/.ssh/acolhe_vm (a pública vai na criação da VM).
# - Envia o código do commit (git archive) e o modelo NER (ml/runs/bertimbau/modelo).
# - Na primeira vez cria o .env NA VM com PIN e senha TURN aleatórios e LLM_PROVIDER=replay.
#   Nenhuma chave de API passa por aqui: a da Maritaca o Pedro coloca depois (ver ativar_maritaca no fim).
# - O PIN volta para trabalho/entregas/online/ACESSO_VM.local.txt (gitignored).
set -euo pipefail
DESTINO=${1:?informe usuario@IP}
COMMIT=${2:-HEAD}
IP=${DESTINO#*@}
CHAVE=~/.ssh/acolhe_vm
SSH="ssh -i $CHAVE -o StrictHostKeyChecking=accept-new -o ServerAliveInterval=30"
SCP="scp -i $CHAVE -o StrictHostKeyChecking=accept-new"
cd "$(dirname "$0")/../../.."
TMP=$(mktemp -d)
VERSAO=$(git rev-parse --short "$COMMIT")

echo "==> Empacotando o commit $VERSAO e o modelo NER"
git archive --format=tar.gz -o "$TMP/codigo.tgz" "$COMMIT" base ml/ner_pii/servico.py ml/asr/servico.py
tar -czf "$TMP/modelo.tgz" -C ml/runs/bertimbau modelo

echo "==> Enviando para $DESTINO"
$SCP "$TMP/codigo.tgz" "$TMP/modelo.tgz" "$DESTINO":/tmp/

echo "==> Preparando a VM"
$SSH "$DESTINO" "IP=$IP VERSAO=$VERSAO bash -s" <<'REMOTO'
set -euo pipefail
if ! command -v docker >/dev/null || ! docker compose version >/dev/null 2>&1; then
  sudo apt-get update -qq
  # Ubuntu chama o Compose v2 de docker-compose-v2; no Debian 13 ele é o pacote docker-compose (2.x).
  COMPOSE=docker-compose-v2; apt-cache show docker-compose-v2 >/dev/null 2>&1 || COMPOSE=docker-compose
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq docker.io "$COMPOSE" openssl iptables
  sudo systemctl enable --now docker
fi
# Imagens Oracle vêm com iptables restritivo; no Google não muda nada.
sudo iptables -C INPUT -p tcp -m multiport --dports 80,443,3478 -j ACCEPT 2>/dev/null || \
  sudo iptables -I INPUT -p tcp -m multiport --dports 80,443,3478 -j ACCEPT
sudo iptables -C INPUT -p udp -m multiport --dports 3478,49160:49200 -j ACCEPT 2>/dev/null || \
  sudo iptables -I INPUT -p udp -m multiport --dports 3478,49160:49200 -j ACCEPT
command -v netfilter-persistent >/dev/null && sudo netfilter-persistent save >/dev/null 2>&1 || true

R=$HOME/acolhe
mkdir -p "$R/ml/runs/bertimbau"
tar -xzf /tmp/codigo.tgz -C "$R"
sudo rm -rf "$R/ml/runs/bertimbau/modelo"; tar -xzf /tmp/modelo.tgz -C "$R/ml/runs/bertimbau"
sudo chown -R 10001:10001 "$R/ml/runs/bertimbau/modelo"; sudo chmod -R a+rX "$R/ml/runs/bertimbau/modelo"
rm -f /tmp/codigo.tgz /tmp/modelo.tgz

cd "$R/base/infra/online"
if [ ! -f .env ]; then
  umask 077
  cat > .env <<EOF
ACOLHE_PUBLIC_URL=https://$IP.sslip.io
ACOLHE_HTTP_BIND=0.0.0.0
ACOLHE_HTTP_PORT=80
ACOLHE_HTTPS_PORT=443
CADDY_TLS=
ACOLHE_DEMO_PIN=$(( (RANDOM % 900000) + 100000 ))
ACOLHE_VERSAO=$VERSAO
ACOLHE_STATE_VOLUME=acolhe-online_estado
LLM_PROVIDER=replay
MARITACA_API_KEY=
MARITACA_MODEL=S5-br-sp
ACOLHE_TETO_IA_MES=30
ACOLHE_LEMBRETES_AUTO=0
ASR_MODELO=small
TURN_URL=turn:$IP:3478
TURN_PUBLIC_IP=$IP
TURN_BIND_IP=0.0.0.0
TURN_USER=acolhe
TURN_PASS=$(openssl rand -hex 16)
EOF
fi
sed -i "s/^ACOLHE_VERSAO=.*/ACOLHE_VERSAO=$VERSAO/" .env
sudo docker compose -p acolhe-online --env-file .env config --quiet
sudo docker compose -p acolhe-online --env-file .env up -d --build --wait --wait-timeout 1500
sudo docker compose -p acolhe-online --env-file .env exec -T app python - < monitorar.py || true
grep '^ACOLHE_DEMO_PIN=' .env | cut -d= -f2 > /tmp/pin_acolhe && chmod 600 /tmp/pin_acolhe
REMOTO

mkdir -p trabalho/entregas/online
{ echo "AcolheAPS na VM (independente do PC)"
  echo "Endereço: https://$IP.sslip.io"
  echo "Versão: $VERSAO"
  echo -n "PIN da equipe: "; $SSH "$DESTINO" "cat /tmp/pin_acolhe; rm -f /tmp/pin_acolhe"
} > trabalho/entregas/online/ACESSO_VM.local.txt
rm -rf "$TMP"
echo "==> Pronto: https://$IP.sslip.io  (PIN em trabalho/entregas/online/ACESSO_VM.local.txt)"
echo "Para ligar a Maritaca (o Pedro digita a chave; ela não aparece na tela):"
echo "  ssh -i $CHAVE -t $DESTINO 'cd ~/acolhe/base/infra/online && read -rsp \"Chave Maritaca: \" K && echo && sed -i \"s/^MARITACA_API_KEY=.*/MARITACA_API_KEY=\$K/; s/^LLM_PROVIDER=.*/LLM_PROVIDER=maritaca/\" .env && sudo docker compose -p acolhe-online --env-file .env up -d --wait'"
