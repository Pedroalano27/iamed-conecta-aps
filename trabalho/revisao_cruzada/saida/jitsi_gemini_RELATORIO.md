# Relatório — Preparação do Jitsi Meet local para a teleconsulta do AcolheAPS

> **Escopo:** Protótipo com dados sintéticos (MVP AcolheAPS · 1º IA Med Challenge 2026). Nenhum arquivo existente foi editado, nenhum comando foi executado e nenhum arquivo externo foi baixado durante esta entrega.

## 1. O que foi feito

Foram criados apenas arquivos novos, organizados de forma isolada para não interferir no redesenho paralelo de `teleconsulta.html`, `teleconsulta.js` e `styles.css`:

### Infraestrutura local (`base/infra/jitsi/`)

- **`base/infra/jitsi/subir_jitsi.ps1`** (Windows PowerShell 5.1, sem `Read-Host`, idempotente):
  - Valida Docker Desktop em execução, `docker compose` v2 e conflito nas portas `8001/TCP`, `8443/TCP` e `10000/UDP` (sem bloquear reexecuções quando o próprio Jitsi já está ativo).
  - Baixa a última release estável oficial de `jitsi/docker-jitsi-meet` do GitHub para `base/infra/jitsi/docker-jitsi-meet/` somente se ainda não existir.
  - Copia `env.example` para `.env` na primeira execução (sem sobrescrever se já existir) e gera todas as senhas internas (`JICOFO_COMPONENT_SECRET`, `JICOFO_AUTH_PASSWORD`, `JVB_AUTH_PASSWORD`, `JIGASI_XMPP_PASSWORD`, `JIGASI_TRANSCRIBER_PASSWORD`, `JIBRI_RECORDER_PASSWORD`, `JIBRI_XMPP_PASSWORD` e eventuais chaves extras presentes no `gen-passwords.sh` da release) usando `System.Security.Cryptography.RandomNumberGenerator` (16 bytes / 32 hex), gravando em UTF-8 sem BOM com quebras LF.
  - Configura `CONFIG=../config` (evitando falhas no Windows com `~` e espaços no caminho), `PUBLIC_URL=https://localhost:8443`, `HTTP_PORT=8001`, `HTTPS_PORT=8443`, `TZ=America/Sao_Paulo`, `ENABLE_LETSENCRYPT=0`, `ENABLE_AUTH=0` (explicitamente restrito à demonstração em `localhost`), `DEFAULT_LANGUAGE=ptBR`, `DISABLE_DEEP_LINKING=1`, `ENABLE_RECORDING=0`, `ENABLE_LIVESTREAMING=0`, `ENABLE_TRANSCRIPTIONS=0` e `CSP_HEADER` liberando `frame-ancestors` para `http://127.0.0.1:8000`, `http://localhost:8000`, `http://127.0.0.1:8765` e `http://localhost:8765`.
  - Aceita o parâmetro opcional `-IpRede` para preencher `JVB_ADVERTISE_IPS` e inclui comentário de instrução no `.env` para entrada de celular na mesma rede Wi-Fi.
  - Cria a estrutura de diretórios persistentes em `base/infra/jitsi/config/` (compatível com releases estáveis recentes e anteriores), copia `custom-config.js` para `config/web/custom-config.js` e executa `docker compose up -d` (reiniciando apenas o serviço `web` caso `custom-config.js` tenha mudado com o stack já no ar).
- **`base/infra/jitsi/derrubar_jitsi.ps1`**: executa `docker compose down` dentro de `base/infra/jitsi/docker-jitsi-meet/`, preservando `.env` e `config/`.
- **`base/infra/jitsi/custom-config.js`**: anexado ao `config.js` do container `web` na inicialização; configura `disableDeepLinking = true`, idioma `ptBR`, pré-entrada simplificada (`hideExtraJoinButtons: ['no-audio', 'by-phone']`), barra enxuta (`microphone`, `camera`, `hangup`, `fullscreen`), e desliga gravação (servidor e local), transmissão ao vivo, convites/discagem telefônica, Gravatar, analytics, calendário, Giphy e STUN/P2P externo (`p2p.enabled = false`, `stunServers: []`).
- **`base/infra/jitsi/.gitignore`**: ignora `docker-jitsi-meet/`, `.env`, `config/` e demais diretórios/temporários com segredos locais.
- **`base/infra/jitsi/README.md`**: documentação completa em português com pré-requisitos, subida/descida, aceite do certificado autoassinado, explicação sobre `ENABLE_AUTH=0`, instrução de `JVB_ADVERTISE_IPS`, política de iframe e limitações conhecidas.

### Front-end isolado (`base/web/acolhe/`)

- **`base/web/acolhe/jitsi.js`**: módulo sem dependências que expõe `window.AcolheJitsi = { disponivel, abrir, fechar }`:
  - Lê `window.ACOLHE_JITSI_URL` (padrão `https://localhost:8443`) e carrega `external_api.js` diretamente do servidor local com tempo-limite (`8000 ms` por padrão).
  - Em caso de falha ou timeout, renderiza no contêiner a mensagem `"Sala de vídeo indisponível. Faça o contato por telefone."` (`role="status"`, `aria-live="polite"`, foco gerenciado) acompanhada de link para abrir a sala em outra aba.
  - Gera nomes de sala no formato `acolheaps-<id-do-caso>-<12-hex-aleatorios>` via `crypto.getRandomValues`, sem nunca aceitar ou incluir nome do paciente ou outro dado pessoal; o nome de exibição (`"Médico(a)"`, `"Paciente"`) vem das opções.
  - Embute via `JitsiMeetExternalAPI` em `ptBR`, sem pré-entrada demorada (`prejoinConfig: { enabled: false }`), com botões mínimos (`microphone`, `camera`, `hangup`, `fullscreen`), atributo `allow="camera; microphone; display-capture; autoplay"`, `title` acessível no iframe, mensagens com `role="status"` e devolução de foco ao encerrar.
  - Emite eventos `entrou`, `saiu` e `erro` via `opcoes.onEvento(tipo, dados)` (e também suporta `onEntrou`/`onSaiu`/`onErro` ou `eventos`).
- **`base/web/acolhe/jitsi-teste.html`**: página mínima e independente (estilos autocontidos, sem `app.js`/`styles.css`), com aviso `"Protótipo – dados sintéticos"`, seletor de perfil (`Médico(a)` / `Paciente`), botão **"Entrar na sala de teste"**, contêiner de vídeo, log de eventos e link para simular a entrada do paciente em uma segunda aba na mesma sala sintética.

### Exemplo de integração futura na tela `teleconsulta.html` / `teleconsulta.js`

Quando a tela definitiva estiver pronta, basta incluir `<script defer src="jitsi.js"></script>` e chamar:

```js
const resultado = await window.AcolheJitsi.abrir(containerVideo, {
  casoId: current.id,
  nomeExibicao: "Médico(a)",
  onEvento: (tipo, dados) => {
    // tipo: "entrou" | "saiu" | "erro"
  }
});
```

## 2. Como testar

1. **Abrir o Docker Desktop** e aguardar o motor ficar ativo (`Engine running`).
2. **Subir o Jitsi local** a partir da raiz do repositório (`IA MED`):
   ```powershell
   powershell -ExecutionPolicy Bypass -File base\infra\jitsi\subir_jitsi.ps1
   ```
3. **Aceitar o certificado autoassinado no navegador**: abrir `https://localhost:8443` em uma aba e confirmar a exceção de segurança ("Avançado" -> "Ir para localhost").
4. **Subir o FastAPI do AcolheAPS**:
   - Padrão `uvicorn` na porta `8000`: abrir `http://127.0.0.1:8000/static/acolhe/jitsi-teste.html` (ou `http://localhost:8000/static/acolhe/jitsi-teste.html`).
   - Ou via `base\rodar_demo.ps1` (porta `8765`): abrir `http://localhost:8765/static/acolhe/jitsi-teste.html`.
5. **Validar a chamada**:
   - Conferir que a barra de status indica servidor disponível e clicar em **"Entrar na sala de teste"**.
   - Verificar idioma `pt-BR`, ausência de tela longa de pré-entrada, botões reduzidos (microfone, câmera, desligar, tela cheia) e ausência de nome de paciente na sala (`acolheaps-teste01-<hex>`).
   - Clicar em **"Simular Paciente em outra aba"** para validar áudio/vídeo entre dois participantes.
   - Testar encerramento pelo botão desligar do Jitsi e pelo botão **"Encerrar sala"**, conferindo os eventos `entrou`/`saiu` e o retorno do foco.
6. **Validar o fallback**: derrubar o Jitsi (`base\infra\jitsi\derrubar_jitsi.ps1`), recarregar `jitsi-teste.html` e clicar em **"Entrar na sala de teste"** — deve exibir `"Sala de vídeo indisponível. Faça o contato por telefone."` com o link para abrir em outra aba.
7. **Validar idempotência**: rodar `subir_jitsi.ps1` duas vezes seguidas e confirmar que `.env` e as senhas existentes são preservados sem erro de porta ocupada.

## 3. O que precisa ser conferido ao subir

Como nenhum comando foi executado nesta etapa, valide estes pontos na primeira subida real:

- **Portas disponíveis:** confirmar que `8001/TCP`, `8443/TCP` e `10000/UDP` estão livres (e que o FastAPI está em `8000` ou `8765`, sem colidir com o Jitsi).
- **Certificado autoassinado:** se `https://localhost:8443` não tiver sido aceito antes no navegador, o carregamento de `external_api.js` falhará por erro TLS e cairá no fallback — comportamento esperado até o aceite manual. No teste com celular na mesma Wi-Fi, o aceite também precisa ser feito no navegador do celular.
- **Embutimento em iframe (`X-Frame-Options` e `CSP`):** no `web/rootfs/defaults/meet.conf` do `jitsi/docker-jitsi-meet`, `X-Frame-Options` não é enviado por padrão e `Content-Security-Policy` é controlado por `CSP_HEADER`. Ao subir, conferir os cabeçalhos reais na aba **Network** do DevTools (ou `curl.exe -kI https://localhost:8443/`) para garantir que não há `X-Frame-Options: DENY/SAMEORIGIN` e que `Content-Security-Policy: frame-ancestors ...` inclui a origem exata usada pelo FastAPI (`127.0.0.1:8000`, `localhost:8000`, `127.0.0.1:8765` ou `localhost:8765`). Caso a release baixada altere o nome da variável `CSP_HEADER` ou adicione `X-Frame-Options`, ajustar via `config/web/nginx-custom/*.conf` ou `config/web/nginx/custom-meet.conf`.
- **Aplicação do `custom-config.js`:** abrir `https://localhost:8443/config.js` no navegador (após aceitar o certificado) e conferir no final do arquivo se as diretivas do AcolheAPS (`disableDeepLinking`, `defaultLanguage`, `disableThirdPartyRequests`, `p2p.enabled = false`) foram anexadas pelo container `web`.
- **Permissões de mídia (câmera/microfone):** em `http://127.0.0.1` e `http://localhost` o navegador trata a página como contexto seguro e libera `allow="camera; microphone; display-capture; autoplay"`. Em testes via IP da rede local (`http://192.168.x.x:8000`), navegadores bloqueiam captura de mídia em iframe HTTP; para celular na LAN, abrir a sala diretamente em `https://<IP>:8443/<sala>` ou servir o AcolheAPS também em HTTPS.
- **Volume no OneDrive:** se o repositório estiver sob sincronização ativa do OneDrive e o Docker relatar erro de permissão/bloqueio em `base/infra/jitsi/config/`, mover `CONFIG` no `.env` para uma pasta fora do OneDrive (ex.: `CONFIG=C:/jitsi-acolhe-cfg`) e rodar `subir_jitsi.ps1` novamente.

## 4. Evolução para produção municipal

Em um piloto ou implantação municipal em produção, o mesmo stack do Jitsi Meet é movido para a infraestrutura própria do município (ou nuvem pública contratada sob jurisdição nacional com controle exclusivo de chaves), atrás de um domínio institucional com certificado TLS válido (ACME/Let's Encrypt ou autoridade certificadora municipal), eliminando o certificado autoassinado. A autenticação passa a ser obrigatória com **JWT** (`ENABLE_AUTH=1`, `AUTH_TYPE=jwt`), no qual o backend do AcolheAPS emite tokens assinados de curta duração vinculados ao identificador do episódio e ao papel da pessoa (moderador para o profissional autenticado na UBS, participante comum para o link do paciente), impedindo criação livre ou invasão de salas. Para garantir estabilidade de áudio e vídeo em redes móveis 4G com CGNAT e firewalls restritivos de unidades básicas de saúde, adiciona-se um servidor **TURN** próprio (como Coturn sobre TLS/443). Por fim, mantendo o tráfego de mídia roteado pelo Jitsi Videobridge (com P2P desabilitado, como já preparado no `custom-config.js`), ativa-se a transcrição em tempo real **por participante** via **`opus-transcriber-proxy`**, recebendo do JVB os fluxos Opus separados por falante e encaminhando-os exclusivamente para um motor de reconhecimento de voz **local** hospedado no próprio servidor do município (por exemplo, `faster-whisper` ou serviço Whisper compatível rodando em rede interna), sem nunca enviar áudio clínico para provedores externos — preservando o fluxo já implementado no AcolheAPS de consentimento explícito, identificação de falante, revisão médica integral e descarte da transcrição após gerar as orientações.
