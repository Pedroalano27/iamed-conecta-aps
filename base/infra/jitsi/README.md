# Jitsi Meet local para a teleconsulta do AcolheAPS

> **Protótipo – dados sintéticos.** Esta configuração destina-se exclusivamente à demonstração local do MVP do AcolheAPS (1º IA Med Challenge 2026). Nunca utilize dados reais de pacientes.

## O que é

Esta pasta automatiza a subida de uma instância própria do **Jitsi Meet** usando a release estável oficial de [`jitsi/docker-jitsi-meet`](https://github.com/jitsi/docker-jitsi-meet), para ser embutida na tela de teleconsulta do AcolheAPS sem depender de servidores externos.

**Por que hospedamos localmente:**

- O servidor público `meet.jit.si` restringe o embutimento em iframe por terceiros.
- Com o servidor hospedado pela própria rede/município, o tráfego de vídeo e áudio não passa por provedores externos de videoconferência, preservando a governança local dos dados clínicos.
- O arquivo [custom-config.js](custom-config.js) desliga gravação, transmissão ao vivo, convites por telefone, Gravatar, analytics, integração de calendário, deep linking de aplicativo móvel e consultas STUN de terceiros.

## Pré-requisitos

- **Windows 10/11** com **Windows PowerShell 5.1** (nativo do Windows).
- **Docker Desktop** instalado, aberto e com o motor em execução (`Engine running`, backend WSL 2 recomendado).
- **Portas livres** na máquina local:
  - `8001/TCP` (`HTTP_PORT` — redireciona para HTTPS; evita conflito com o FastAPI na porta `8000`)
  - `8443/TCP` (`HTTPS_PORT` — acesso HTTPS do Jitsi e do `external_api.js`)
  - `10000/UDP` (`JVB_PORT` — fluxo de áudio/vídeo do Jitsi Videobridge)
- Acesso à internet **apenas na primeira execução** (para baixar a release oficial do `docker-jitsi-meet` e as imagens Docker).

## Como subir e derrubar

Execute a partir da raiz do repositório (`IA MED`):

### 1. Subir o Jitsi local

```powershell
powershell -ExecutionPolicy Bypass -File base\infra\jitsi\subir_jitsi.ps1
```

O script é **idempotente** e não faz perguntas interativas:

1. Baixa a última release estável do `jitsi/docker-jitsi-meet` para `base/infra/jitsi/docker-jitsi-meet/` (se ainda não existir).
2. Copia `env.example` para `.env` (apenas na primeira vez, sem sobrescrever configurações existentes) e gera todas as senhas internas com `System.Security.Cryptography.RandomNumberGenerator`.
3. Aplica as configurações locais (`PUBLIC_URL=https://localhost:8443`, `HTTP_PORT=8001`, `HTTPS_PORT=8443`, `TZ=America/Sao_Paulo`, sem Let's Encrypt, idioma `ptBR`, cabeçalho `CSP_HEADER` para iframe local).
4. Cria os diretórios de configuração em `base/infra/jitsi/config/` e copia [custom-config.js](custom-config.js) para `config/web/custom-config.js`.
5. Executa `docker compose up -d`.

Rodar o script novamente não apaga o `.env`, não regenera as senhas do Prosody/Jicofo/JVB e apenas garante que os containers e o `custom-config.js` estejam atualizados.

### 2. Endereço usado na demo: `http://localhost:8001` (sem certificado)

O AcolheAPS abre a sala em **`http://localhost:8001`**. Para o navegador, `http://localhost` já é contexto seguro, então câmera e microfone funcionam sem aceitar certificado autoassinado.

- A `JitsiMeetExternalAPI` sempre monta o iframe em `https://`. Por isso, em endereço `http:` o `jitsi.js` monta o iframe direto, com os mesmos parâmetros de configuração no fragmento da URL. Perde-se só o evento "entrou/saiu"; os botões da página abrem e encerram a sala.
- O `custom-config.js` faz o `bosh` e o `websocket` seguirem o endereço por onde a sala foi aberta, de modo que 8001 (http) e 8443 (https) funcionam sem mexer no `PUBLIC_URL`.
- Para usar HTTPS (rede local, celular), defina `window.ACOLHE_JITSI_URL = "https://<IP>:8443"` antes de carregar o `jitsi.js` e aceite o certificado uma vez em `https://<IP>:8443`.
- A configuração persistente fica em `%USERPROFILE%\.jitsi-acolhe-cfg`, fora do OneDrive, porque guarda chaves TLS e senhas internas.

### 3. Derrubar o Jitsi local

```powershell
powershell -ExecutionPolicy Bypass -File base\infra\jitsi\derrubar_jitsi.ps1
```

Os containers são encerrados com `docker compose down`, mantendo intactos o `.env` e os arquivos em `%USERPROFILE%\.jitsi-acolhe-cfg`.

## URLs da sala e teste isolado

- **Servidor Jitsi local:** `http://localhost:8001` (demo) ou `https://localhost:8443`
- **Formato de sala gerada pelo AcolheAPS:** `http://localhost:8001/acolheaps-<16 hex aleatórios>`, sorteado pelo backend (`POST /api/acolhe/{id}/sala`) (nunca inclui nome do paciente ou outro dado pessoal)
- **Script da External API:** `http://localhost:8001/external_api.js` (também serve para checar se o servidor está de pé)
- **Página de teste isolada** (com o FastAPI em execução):
  - `http://127.0.0.1:8000/static/acolhe/jitsi-teste.html` (via `uvicorn app.main:app --reload`)
  - `http://localhost:8765/static/acolhe/jitsi-teste.html` (via `base\rodar_demo.ps1`)

## Embutimento em iframe (`X-Frame-Options` e `CSP frame-ancestors`)

No container `web` oficial do `jitsi/docker-jitsi-meet`, o template Nginx `web/rootfs/defaults/meet.conf`:

- **Não** envia o cabeçalho `X-Frame-Options` por padrão (portanto não bloqueia o iframe por esse cabeçalho).
- Permite definir `Content-Security-Policy` pela variável de ambiente `CSP_HEADER` (mapeada no `docker-compose.yml`).

Por isso, o [subir_jitsi.ps1](subir_jitsi.ps1) grava no `.env`:

```env
CSP_HEADER=frame-ancestors 'self' http://127.0.0.1:8000 http://localhost:8000 http://127.0.0.1:8765 http://localhost:8765;
```

Isso autoriza o embutimento apenas nas origens locais do AcolheAPS e bloqueia embutimento por sites externos, sem restringir os recursos internos do próprio Jitsi Meet. Caso rode o FastAPI em outra porta ou IP da rede local, inclua essa origem no `CSP_HEADER` em `base/infra/jitsi/docker-jitsi-meet/.env` e reinicie o container `web` (`docker compose restart web`).

## Aviso importante sobre autenticação (`ENABLE_AUTH=0`)

Nesta configuração local, **`ENABLE_AUTH=0` está desligado somente porque o servidor roda em `localhost` para demonstração com dados sintéticos**.

Em ambiente de piloto ou produção municipal, a autenticação **deve ser ativada** (`ENABLE_AUTH=1`, `AUTH_TYPE=jwt`, além de HTTPS com certificado válido), para que apenas o backend do AcolheAPS emita tokens JWT de curta duração autorizando a criação e entrada em cada sala de teleconsulta.

## Como conectar um celular na mesma rede Wi-Fi (`JVB_ADVERTISE_IPS`)

Se quiser testar um paciente entrando pelo navegador do celular na mesma rede local:

1. Descubra o IP IPv4 local deste computador no PowerShell (`ipconfig`, por exemplo `192.168.1.50`).
2. Na primeira subida, você pode passar `-IpRede 192.168.1.50` ao `subir_jitsi.ps1`, ou editar manualmente `base/infra/jitsi/docker-jitsi-meet/.env`:
   ```env
   PUBLIC_URL=https://192.168.1.50:8443
   JVB_ADVERTISE_IPS=192.168.1.50
   ```
   Se também for embutir o iframe a partir do AcolheAPS acessado pelo IP da rede, inclua `http://192.168.1.50:8000` (ou `:8765`) na variável `CSP_HEADER`.
3. Libere as portas **`8443/TCP`** e **`10000/UDP`** no Firewall do Windows para perfil de rede Privada.
4. Reaplique os containers rodando novamente `subir_jitsi.ps1` (ou `docker compose up -d` dentro de `docker-jitsi-meet/`).
5. No celular, abra `https://192.168.1.50:8443/<nome-da-sala>` diretamente no navegador e aceite o certificado autoassinado. Com `disableDeepLinking = true`, o celular entra direto pelo navegador sem pedir instalação de aplicativo.

> **Observação sobre câmera/microfone em rede local:** navegadores modernos só liberam câmera e microfone em contexto seguro (`https://` ou `http://localhost` / `http://127.0.0.1`). No celular, abrir o link `https://<IP>:8443/<sala>` diretamente (em vez de um iframe numa página `http://<IP>:8000`) garante acesso à câmera e ao microfone.

## Limitações conhecidas

- **Certificado autoassinado:** exige aceite manual prévio no navegador (e em cada dispositivo da rede local).
- **Sem servidor TURN configurado:** funciona em `localhost` e na mesma rede Wi-Fi, mas conexões externas atrás de NAT simétrico ou firewalls que bloqueiem UDP `10000` exigem um servidor TURN próprio em produção.
- **Sem autenticação (`ENABLE_AUTH=0`):** aceitável apenas em `localhost` para a demonstração do MVP; obrigatório migrar para JWT antes de qualquer uso real.
- **Pasta sincronizada no OneDrive:** se o repositório estiver dentro do OneDrive e ocorrer erro de bloqueio de arquivo nos volumes, confira se `CONFIG` no `.env` aponta para fora do OneDrive (o script já usa `%USERPROFILE%\.jitsi-acolhe-cfg` ao criar o `.env`).
- **Alteração de senhas após o primeiro boot:** o Prosody grava seu estado inicial em `config/prosody/`. Se precisar regenerar senhas do `.env` depois do primeiro uso, derrube os containers, remova `base/infra/jitsi/config/` e rode `subir_jitsi.ps1` novamente.
- **Gravação, transmissão e integrações externas desligadas:** bloqueados propositalmente em [custom-config.js](custom-config.js).
