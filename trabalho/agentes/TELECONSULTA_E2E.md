# Teleconsulta de ponta a ponta — prioridade da noite de 04/12 (Codex + Antigravity)

Requisito do Pedro (vale como contrato). Tudo o que for mostrado como MVP **funciona de ponta a ponta no build entregue**, com dados fictícios. Mock só nos testes automatizados. Na demonstração, o fluxo é real: chamada de verdade, falas sintéticas inéditas, transcrição feita na hora e IA ao vivo.

## Critérios de aceite (o que a banca vai conferir)
1. Médico e paciente entram na **mesma sala por dispositivos diferentes**: o médico no computador, o paciente no celular pelo link *Meu atendimento* (`cuidado.html`), e fazem uma consulta fictícia inédita.
2. A captura de áudio **só começa depois da concordância dos dois** e inclui as falas dos dois.
3. Ao **encerrar a chamada**, a plataforma transcreve o áudio daquela consulta e vincula o resultado ao atendimento **sozinha**: o médico não baixa, não importa e não cola arquivo nem texto.
4. A IA gera **dois rascunhos** a partir da transcrição dessa chamada:
   - **Resumo da consulta para o médico:** motivo, pontos discutidos, decisões e pendências.
   - **Orientações para o paciente:** linguagem simples, o que o médico orientou, os próximos passos e o retorno combinado.
   O médico consegue conferir, trecho a trecho, que os textos refletem o que foi falado.
5. O médico edita os dois rascunhos e aprova as orientações.
6. Antes da aprovação, o paciente **não** vê o rascunho. Depois da publicação, abre a versão aprovada **no mesmo link** *Meu atendimento*.
7. O fluxo completo passa numa chamada real.

## Decisão técnica: sala de vídeo própria (WebRTC 1:1); o Jitsi vira alternativa
**Por quê:**
- O Jitsi roda em `localhost:8001`. O celular do paciente não alcança esse endereço pelo túnel HTTPS, porque a mídia do Jitsi é UDP.
- O Jitsi fica num iframe de outra origem, então o navegador do médico não consegue gravar separadamente o áudio do paciente. Hoje isso exige compartilhar a aba, o que é manual e frágil.

**Como fica:** uma chamada WebRTC direta (P2P), com sinalização por HTTP pela própria API. Ela passa pelo túnel e funciona no celular, que precisa de HTTPS, e o túnel já dá HTTPS.
- No navegador do médico, a trilha local é o **médico** e a trilha remota é o **paciente**. Os falantes ficam separados pelo canal, sem diarização e sem compartilhar a tela.
- STUN público por padrão. TURN é opcional por variável de ambiente.
- O Jitsi continua como alternativa ("Usar Jitsi"). Não removam.

## Contrato da API (os dois implementam ao mesmo tempo contra isto)
Todas as rotas `/api/acolhe/{id}/...` são **só para o perfil médico** e para a UBS da sessão. As rotas `/api/paciente/...` usam o cabeçalho `X-Episodio` (o token do link), como hoje. Tudo é auditado **sem conteúdo**: sem SDP, sem áudio, sem texto da transcrição.

| Método e rota | Quem | Corpo / resposta |
|---|---|---|
| `GET /api/video/config` | médico ou paciente | `{"ice_servers":[{"urls":["stun:stun.l.google.com:19302"]}, ...]}`. Inclui TURN se `TURN_URL`/`TURN_USER`/`TURN_PASS` existirem |
| `POST /api/acolhe/{id}/sala` | médico | **Já existe** (409 se não elegível). Passa a devolver também `"modo":"webrtc"` |
| `POST /api/acolhe/{id}/sinal` | médico | `{"tipo":"offer"\|"answer"\|"ice"\|"bye","dados":{...}}` → `{"n":int}`. 409 se a sala estiver fechada; 413 se `dados` passar de 32 KB |
| `GET /api/acolhe/{id}/sinal?desde=N` | médico | `{"sinais":[{"n":int,"de":"paciente","tipo":str,"dados":{...}}],"ultimo":int}`. Só os sinais do **outro** lado |
| `POST /api/paciente/sinal` · `GET /api/paciente/sinal?desde=N` | paciente | Iguais aos do médico, com `de:"medico"` na leitura |
| `POST /api/acolhe/{id}/consulta/concordancia` | médico | `{"concorda":bool}` |
| `POST /api/paciente/consulta/concordancia` | paciente | `{"concorda":bool}` |
| `GET /api/acolhe/{id}/consulta` | médico | `{"concordancia":{"medico":bool\|null,"paciente":bool\|null},"estado":"aguardando"\|"gravando"\|"transcrevendo"\|"gerando"\|"pronto"\|"erro","segmentos":[{"id","falante","inicio","fim","texto"}],"resumo_medico":{...}\|null,"orientacoes_id":str\|null,"erro":str\|null}` |
| `POST /api/acolhe/{id}/consulta/audio?falante=medico\|paciente&seq=N` | médico | Corpo bruto `audio/webm` (um pedaço do MediaRecorder, com timeslice de cerca de 5 s). **409 se os dois não tiverem concordado.** Áudio só na memória. Limite por pedaço e por consulta |
| `POST /api/acolhe/{id}/consulta/encerrar` | médico | 202 `{"estado":"transcrevendo"}`. Manda `bye`, fecha a sala e dispara em segundo plano: ASR de cada trilha → junta pelos tempos → grava os segmentos no atendimento → gera **os dois rascunhos** → `estado:"pronto"`. O áudio é descartado depois do ASR |
| `GET /api/acolhe/{id}/resumo-consulta` · `POST .../resumo-consulta/salvar` | médico | Rascunho do resumo para o médico: `{"motivo","pontos","decisoes","pendencias"}` (listas de itens com `texto` e `evidencia`/`segmento`) e `texto_final` editável. **Nunca** aparece no link do paciente |
| `GET /api/paciente/episodio` | paciente | **Já existe.** Acrescenta `consulta: {"concordancia_paciente":bool\|null,"transcricao_ligada":bool}`. As orientações só aparecem depois de aprovadas (como hoje) |

As rotas atuais `/transcrever` e `/orientacoes` continuam funcionando. Não removam.

## Divisão
> **ATUALIZAÇÃO 04/12 01:35 (pedido do Pedro):** o Codex passou a cuidar só dos prompts. **O Antigravity faz C1–C6 e A1–A5**, ou seja, o back-end e as telas da teleconsulta. Para isso, ele é dono também de:
> - `base/app/videochamada.py` (router novo com sinalização, concordância, áudio, encerrar e status);
> - `base/app/resumo_consulta.py`;
> - `base/tests/test_videochamada*.py`, `base/tests/test_resumo_consulta*.py` e `base/tests/test_teleconsulta*.py`.
>
> Em `base/app/main.py` ele só pode acrescentar o `include_router` do router novo e o campo `consulta` em `GET /api/paciente/episodio`, no padrão de `lembretes.rotas(...)`. O Codex não mexe nessas linhas. As orientações do paciente reaproveitam `orientacoes.gerar` **sem mudar** `orientacoes.py`, que é do Codex (prompts); se precisar mudar algo lá, façam um pedido. Para o C6, os roteiros e o passo a passo ficam em `VALIDACAO_TELECONSULTA.md`.

### Codex (back-end, testes, ml)
- **C0. Maritaca AI** (primeiro; é pequeno): ver `BRIEF_CODEX.md`.
- **C1. Sinalização e configuração ICE:** fila de sinais em memória por sala; limites de tamanho e de quantidade; a sala fechada recusa sinais; sinais apagados ao encerrar.
- **C2. Concordância** dos dois lados, com auditoria sem conteúdo. A gravação só é aceita com as duas concordâncias em `true`.
- **C3. Pipeline do encerramento:**
  - pedaços de áudio por trilha → ASR (`ASR_URL`, porta 8767, que **podem chamar** e não podem reiniciar);
  - junta os segmentos por tempo, com o falante vindo da trilha;
  - grava no atendimento e gera os dois rascunhos;
  - em caso de erro, `estado:"erro"` com mensagem em português e o caminho manual (notas do médico) continuando a funcionar.
  
  Rodem em segundo plano (thread ou `BackgroundTasks`), sem travar o servidor.
- **C4. Resumo da consulta para o médico** (`app/resumo_consulta.py`):
  - cada item com evidência **literal** de um segmento;
  - os mesmos verificadores das orientações: número inventado e remédio que não está na fala bloqueiam o item;
  - LLM via `complete_json`, com mock nos testes.
  
  As orientações para o paciente reaproveitam `orientacoes.gerar` sobre os segmentos dessa chamada.
- **C5. Testes:**
  - o fluxo inteiro com ASR e LLM falsos: sala → concordâncias → áudio → encerrar → pronto → editar → aprovar → o paciente vê só depois;
  - os casos de recusa: sem concordância, sala fechada, outro perfil, outra UBS e token errado.
- **C6. Validação real:** escrevam `trabalho/agentes/VALIDACAO_TELECONSULTA.md` com:
  - o passo a passo para o Pedro, com o médico no computador e o paciente no celular pelo túnel HTTPS;
  - **3 roteiros sintéticos inéditos** de consulta (médico e paciente, 2–3 min cada, HAS, sem dado real) para lerem em voz alta;
  - o que conferir em cada critério de aceite.
- Pedidos ao Antigravity vão em `PEDIDOS_PARA_ANTIGRAVITY.md`.

### Antigravity (telas)
- **A1. Módulo `videochamada.js`**, usado por `teleconsulta.html` (médico) e `cuidado.html` (paciente):
  - `getUserMedia` e `RTCPeerConnection` com `GET /api/video/config`;
  - sinalização por polling de cerca de 1 s nas rotas acima; o médico cria a oferta e o paciente responde;
  - botões grandes de microfone, câmera e desligar; vídeo local pequeno; mensagens claras de "conectando", "a outra pessoa entrou" e "caiu, tentando de novo";
  - funciona em celular na vertical.
  
  O Jitsi fica como alternativa.
- **A2. Concordância nas duas telas** antes de gravar, com texto simples: "O áudio desta consulta será transformado em texto para o médico. O áudio não é guardado. Você concorda?". Um indicador "Transcrição ligada" fica visível para os dois enquanto grava. A recusa não impede a consulta; só não grava.
- **A3. Gravação no lado do médico:**
  - dois `MediaRecorder`: a trilha local é `falante=medico` e a trilha remota é `falante=paciente`;
  - pedaços de cerca de 5 s enviados para `/consulta/audio`, com o `seq` em ordem;
  - "Encerrar consulta" para tudo, chama `/consulta/encerrar` e mostra o progresso (transcrevendo → gerando rascunhos) por polling de `GET /consulta`;
  - quando estiver `pronto`, mostra a transcrição e **os dois rascunhos sozinha**: nada de importar nem colar.
- **A4. Tela dos dois rascunhos:**
  - "Resumo da consulta (só para você)", editável, cada item com "Conferir trecho";
  - "Orientações para o paciente", editável com o fluxo de aprovação que já existe, com o aviso claro "o paciente ainda não vê isto" até a aprovação.
- **A5. Lado do paciente:** entrar na consulta pelo `cuidado.html` (sem conta e sem app), concordância, chamada, e depois a orientação aprovada aparecendo no mesmo link.
- Pedidos ao Codex vão em `PEDIDOS_PARA_CODEX.md`. Os IDs e funções que os testes usam continuam valendo; acrescentem, não renomeiem.

## Ordem sugerida
Antigravity: C1 → C2 → A1 → A2 → C3 → A3 → C4 → A4 → A5 → C5 → C6 (back-end e tela de cada parte juntos). Codex: C0 e depois os prompts (ver `BRIEF_CODEX.md`).

Enquanto a rota do outro não existe, usem o contrato acima: o front pode tratar 404 com uma mensagem honesta, e o back tem os testes. Quando terminarem a fila, **sigam sozinhos a noite toda**: procurem defeitos e melhorias no fluxo inteiro (acesso, acessibilidade, robustez, segurança, clareza para a banca) e ataquem, uma de cada vez, com os testes verdes. Não precisam esperar ninguém.

> Se o Codex já tiver começado algo do C1 na rodada 11, que estava em andamento na troca, aproveite o que existir e continue daí.
