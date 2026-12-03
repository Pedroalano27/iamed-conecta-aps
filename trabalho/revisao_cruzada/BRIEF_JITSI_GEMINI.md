# Tarefa: preparar o Jitsi hospedado localmente para a teleconsulta do AcolheAPS

Projeto: AcolheAPS (1º IA Med Challenge 2026), app em `base/` (FastAPI + HTML/CSS/JS puro em `base/web/acolhe/`, servido em `http://127.0.0.1:8000/static/acolhe/`). A tela `teleconsulta.html` hoje tem só um espaço reservado para o vídeo. Queremos uma sala Jitsi **hospedada por nós** (docker-jitsi-meet) embutida nessa tela. Motivo: o servidor público meet.jit.si não permite mais ser embutido; hospedado por nós, os dados da chamada ficam com o município. Só dados sintéticos. O MVP congela sábado 05/12 às 9h.

## Você só cria ARQUIVOS NOVOS. Não execute comandos, não baixe nada, não edite nenhum arquivo existente.

Outra pessoa está redesenhando `teleconsulta.html`, `teleconsulta.js`, `styles.css` e as demais telas agora. A integração na tela será feita depois por outra pessoa, usando o que você entregar.

## Entregáveis

1. **`base/infra/jitsi/`**
   - `README.md` (português): o que é, pré-requisitos (Docker Desktop), passo a passo para subir e derrubar, URL da sala, limitações conhecidas.
   - `subir_jitsi.ps1` (PowerShell 5.1, Windows): baixa a release estável oficial do `jitsi/docker-jitsi-meet` do GitHub para `base/infra/jitsi/docker-jitsi-meet/` (se ainda não existir), copia `env.example` para `.env`, gera as senhas internas (equivalente ao `gen-passwords.sh`, implementado em PowerShell, com `RandomNumberGenerator`), aplica as configurações abaixo, cria os diretórios de config e roda `docker compose up -d`. Idempotente: rodar de novo não apaga a config. Sem `Read-Host`. Mensagens claras de erro (Docker parado, porta ocupada).
   - `derrubar_jitsi.ps1`: `docker compose down` na pasta certa.
   - `custom-config.js` (a ser copiado pelo script para a config do container web): `disableDeepLinking = true` (paciente entra pelo navegador do celular sem instalar app), pré-entrada simplificada, idioma `ptBR`, sem gravação, sem transmissão, sem convite por telefone, sem integrações de terceiros (sem Gravatar, sem analytics, sem calendário).
   - Configurações do `.env`: `PUBLIC_URL=https://localhost:8443`, `HTTP_PORT=8001`, `HTTPS_PORT=8443`, fuso `America/Sao_Paulo`, sem Let's Encrypt (certificado autoassinado), autenticação desligada **só porque roda em localhost para demonstração** (deixe isso explícito no README como algo a ligar em produção, com JWT), `JVB_ADVERTISE_IPS` com instrução de como pôr o IP da rede local se um celular for entrar.
   - Garanta que a página do Jitsi possa ser embutida em iframe a partir de `http://127.0.0.1:8000` e `http://localhost:8000` (verifique o que o container web faz com `X-Frame-Options`/`Content-Security-Policy frame-ancestors` e documente/ajuste se necessário).
   - `.gitignore` local: ignorar `docker-jitsi-meet/`, `.env` e diretórios de config com segredos.

2. **`base/web/acolhe/jitsi.js`** (módulo isolado, sem dependências)
   - Expõe `window.AcolheJitsi = { disponivel(), abrir(container, opcoes), fechar() }`.
   - Carrega `external_api.js` do próprio servidor Jitsi (`JITSI_URL`, padrão `https://localhost:8443`, configurável por `window.ACOLHE_JITSI_URL`) com tempo-limite; se falhar, renderiza no `container` uma mensagem curta e útil ("Sala de vídeo indisponível. Faça o contato por telefone.") e um link para abrir a sala em outra aba.
   - Nome da sala: `acolheaps-` + id do caso + sufixo aleatório (`crypto.getRandomValues`); **nunca** nome do paciente ou outro dado pessoal. Nome de exibição vem das opções ("Médico(a)", "Paciente").
   - Embute com `JitsiMeetExternalAPI`: pt-BR, sem pré-entrada demorada, botões mínimos (microfone, câmera, desligar, tela cheia), `allow="camera; microphone; display-capture; autoplay"`.
   - Emite eventos simples (`entrou`, `saiu`, `erro`) via callback em `opcoes`.
   - Acessível: título no iframe, foco gerenciado, mensagens com `role="status"`.
   - Comentários curtos em português.

3. **`base/web/acolhe/jitsi-teste.html`**: página mínima, independente das telas atuais, para testar o `jitsi.js` (um botão "Entrar na sala de teste" e um contêiner). Inclua o aviso "Protótipo – dados sintéticos".

4. **`trabalho/revisao_cruzada/saida/jitsi_gemini_RELATORIO.md`**: o que foi feito, como testar, o que precisa ser conferido ao subir (portas, certificado autoassinado no navegador, iframe), e um parágrafo de como isso evolui em produção (Jitsi no servidor do município, JWT, TURN, e transcrição por participante com `opus-transcriber-proxy` apontando para reconhecimento de voz **local**, sem mandar áudio a provedor externo).

## Restrições

- Nada de chave de API, senha fixa ou segredo nos arquivos.
- Nada de serviço de terceiros (meet.jit.si, 8x8/JaaS, CDN).
- Não edite arquivos existentes; não rode comandos; não baixe nada.
