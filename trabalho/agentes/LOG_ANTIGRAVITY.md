## Rodada 1 — 2026-12-03 23:54

### Avaliação heurística de Nielsen + WCAG 2.2 AA — Tela 1: `paciente.html` (com conversa guiada e "Não entendi")

1. **Visibilidade do estado do sistema**
   - [Gravidade 4] `#conversa-log` usava `role="log" aria-live="polite"` com substituição integral de `innerHTML` a cada turno, fazendo leitores de tela relerem toda a conversa repetidamente (**corrigido nesta rodada**).
   - [Gravidade 3] `#passo-texto` era apenas `.sr-only` e `#progresso` mostrava 5 barras sem texto visível (dependia só de preenchimento visual) (**corrigido nesta rodada** com rótulo visível `#passo-visivel`, mantendo `#passo-texto` e `#progresso` exigidos pelos contratos).
   - [Gravidade 3] No "Não entendi" (`#ajuda-pergunta`), `#ajuda-lembrete` ficava fora da região `aria-live`, o botão "Perguntar" não travava durante o envio e o campo não limpava (**corrigido nesta rodada**).
   - [Gravidade 3] Botão do topo não mostra o modo ativo (Falar / Responder com ajuda: ACS ou Familiar) quando o painel está fechado (**na fila**).
2. **Correspondência com o mundo real (e linguagem simples / edital)**
   - [Gravidade 4] `#meu-cuidado-bloco` dizia "Quando o médico aprovar as orientações, você recebe um aviso" — prometia notificação/aviso que o app não envia (item 26 do edital / regra 9) (**corrigido nesta rodada**).
   - [Gravidade 3] Botão "Alguém me ajuda" escondia troca para voz/texto e "Pedir atendimento humano"; texto da dica nas perguntas dizia "como você está" mesmo com familiar/ACS respondendo; jargões como "Nenhum fato foi extraído" e "prioridade de revisão aumentou" (**corrigido nesta rodada**).
3. **Controle e liberdade do usuário**
   - [Gravidade 3] `#ajuda-pergunta` ("Não entendi"), `#modos-persistentes` (fora do passo 2) e `#barreira-motivos` ("Não consigo ir à UBS") não tinham botão explícito de fechar/cancelar; fechar `#humano-modal` não garantia retorno do foco (**corrigido nesta rodada**).
   - [Gravidade 2] Ao escolher "Prefiro escrever tudo de uma vez" (`#conversa-escrever`), não há como voltar à conversa guiada se clicado por engano (**na fila**).
4. **Consistência e padrões**
   - [Gravidade 3] Botão `.chat-ouvir` nas falas da conversa tinha `min-height: 36px` (abaixo do mínimo de 44px exigido por WCAG 2.2 AA e inconsistente com `48px` do restante) e sem `aria-label` contextual (**corrigido nesta rodada**).
   - [Gravidade 3] Estado selecionado `.patient-page [aria-pressed="true"]` tinha diferença de fundo muito baixa (`#fff` vs `#e9f0f1`, contraste ~1,14:1) e inconsistente com `.priority-actions` (**corrigido nesta rodada**).
5. **Prevenção de erros**
   - [Gravidade 3] No passo 4 (`passo-relato`), `#conversa-form` ("Responder") e `#form-entrada` ("Enviar para a equipe") ficavam colados sem separação clara, induzindo envio precoce antes de concluir a conversa; e `.chat-form` em `1fr auto` apertava o campo de texto em 375px / zoom 200% (**corrigido nesta rodada**).
   - [Gravidade 3] Erros de validação em `#dias` ou falha de rede no envio aparecem em `#paciente-erro` no topo da página sem mover foco/rolagem até o erro; submissão vazia na correção de fatos falha silenciosamente (**na fila**).
6. **Reconhecer em vez de lembrar**
   - [Gravidade 3] Sugestões rápidas (`#conversa-sugestoes`) apareciam sem rótulo visual nem `aria-label`, e o painel `#conversa-confirmar` não trazia contexto curto explicando por que a conversa pausou (**corrigido nesta rodada**).
   - [Gravidade 2] No passo 2, "Pedir atendimento humano" fica acima de "Começar as perguntas" (**na fila**).
7. **Flexibilidade e eficiência de uso**
   - [Gravidade 2] No "Não entendi", quem não ativou o modo voz não tinha botão para ouvir a explicação sob demanda (**corrigido nesta rodada** com `#ajuda-ouvir`).
   - [Gravidade 2] No modo voz durante a conversa, `#voz-controles` fica no topo acima de `#conversa-log` e some ao rolar a conversa (**na fila**).
8. **Estética e design minimalista**
   - [Gravidade 3] Bolhas `.chat-msg.chat-assistente` tinham `border-color: var(--soft)` sobre `--paper` (contraste ~1,09:1), dificultando separação para baixa visão (**corrigido nesta rodada**).
   - [Gravidade 2] `.fact-actions` (2 colunas) e `.mode-options` em zoom 200% / telas ≤ 360px ficavam apertadas (**corrigido nesta rodada**).
9. **Ajudar a reconhecer, diagnosticar e recuperar erros**
   - [Gravidade 3] `#paciente-erro` no topo sem foco no erro de envio/validação e mensagem de carregamento ("Enviando…") dentro de `role="alert"` (**na fila**).
10. **Ajuda e documentação**
    - [Gravidade 3] Fluxo do "Não entendi" sem controle de fechamento, sem leitura sob demanda e sem feedback de envio da dúvida (**corrigido nesta rodada**).
    - [Gravidade 2] Dicas de campos opcionais (`#pa` e `#dias`) dependiam só de placeholder (**mitigado** com subtítulo curto no bloco de envio).

### Mudanças aplicadas

- **Feito:**
  1. **Edital (item 26) + linguagem simples + modo assistido:**
     - Promessa indevida "você recebe um aviso" em `#meu-cuidado-bloco` → texto honesto orientando a guardar o link (`base/web/acolhe/paciente.html:128`).
     - Botão "Alguém me ajuda" escondia voz e atendimento humano → renomeado para "Opções e ajuda" e incluído botão `#fechar-modos` fora do passo 2 (`base/web/acolhe/paciente.html:18-21,41`; `base/web/acolhe/paciente.js:61-65,274-275`).
     - Jargões ("Nenhum fato foi extraído", "prioridade de revisão aumentou", "A IA organiza") e dica de perguntas em 2ª pessoa mesmo no modo assistido → linguagem simples nível 5º ano e dica adaptada para familiar/ACS em tempo real (`base/web/acolhe/paciente.html:49,112`; `base/web/acolhe/paciente.js:77-84,119,149,255-258`).
  2. **Acessibilidade WCAG 2.2 AA da conversa guiada (`#conversa-log`) e do "Não entendi":**
     - `#conversa-log` com `role="log" aria-live="polite"` + `innerHTML` relia toda a conversa no leitor de tela → alterado para `role="region"` e adicionada região dedicada `#conversa-anuncio` (`sr-only`, `aria-live="polite" aria-atomic="true"`) que anuncia apenas o estado "escrevendo" e cada nova fala do assistente (`base/web/acolhe/paciente.html:91-92`; `base/web/acolhe/paciente.js:402-446`).
     - Alvo de toque `.chat-ouvir` de 36px (< 44px) e bolha do assistente sem contraste de borda → `min-height: 44px`, `aria-label="Ouvir fala do assistente"` e borda `--control-line` + barra lateral `--brand`; legenda e `role="group"` em `#conversa-sugestoes`; aviso de contexto em `#conversa-confirmar`; separação visual `.send-section` (com destaque `data-pronto="true"`) entre conversa e envio final (`base/web/acolhe/paciente.html:93-114`; `base/web/acolhe/paciente.js:404-412,419,438`; `base/web/acolhe/styles.css:342-366`).
     - "Não entendi" não anunciava `#ajuda-lembrete`, não fechava, não limpava dúvida nem lia sob demanda → `aria-expanded`/`aria-controls` em `#nao-entendi`, região `#ajuda-resposta` (`role="status" aria-live="polite" aria-atomic="true"`), botões `#ajuda-ouvir` e `#ajuda-fechar`, limpeza do input e trava em `#ajuda-enviar` durante requisição (`base/web/acolhe/paciente.html:71-82`; `base/web/acolhe/paciente.js:360-396`).
  3. **Visibilidade de progresso, estado selecionado, controle de barreira e responsividade (375px / 200%):**
     - Progresso sem texto visível → adicionado `#passo-visivel` (`Passo X de 5 · Nome`), mantendo `#passo-texto` (`sr-only`) e `#progresso` exigidos pelos contratos (`base/web/acolhe/paciente.html:24-26`; `base/web/acolhe/paciente.js:21,74`; `base/web/acolhe/styles.css:308`).
     - Contraste baixo em `.patient-page [aria-pressed="true"]` → preenchimento `--brand` com texto `--white` (contraste 9,9:1), igual a `.priority-actions` (`base/web/acolhe/styles.css:326-337`).
     - Sem opção de cancelar em "Não consigo ir à UBS" e retorno de foco no modal humano → adicionado `#barreira-cancelar` e devolução de foco em `#humano-cancelar` (`base/web/acolhe/paciente.html:124`; `base/web/acolhe/paciente.js:231-237,337-340`).
     - Responsividade em 375px e zoom 200% → `.chat-form` em coluna única abaixo de `480px`, `.mode-options` e `.fact-actions` em coluna única abaixo de `360px` (`base/web/acolhe/styles.css:639-651`).
- **Testes:** `pytest 123 passed` · `contratos OK (5/5)` · `fluxos 10 grupos OK` (servidor de teste na porta 8790 encerrado ao final).
  - **Não testado / a conferir visualmente (sem navegador real):** conferência visual em 375px e zoom 200% (especialmente `.chat-form`, `.send-section[data-pronto="true"]`, `#passo-visivel`, `#ajuda-pergunta` e botões `[aria-pressed="true"]`), leitura real em leitor de tela (NVDA/TalkBack) do `#conversa-anuncio` e `#ajuda-resposta`, e reprodução real de áudio TTS.
- **Pedidos feitos ao outro / perguntas ao Godoy:** nenhum nesta rodada.
- **Próximo na fila:**
  1. Verificar `trabalho/agentes/PEDIDOS_PARA_ANTIGRAVITY.md`.
  2. Avaliação heurística de Nielsen + WCAG 2.2 AA da Tela 2: `cuidado.html` (com `cuidado.js` e tira-dúvidas, incluindo conferir se o chat de dúvidas tem o mesmo problema de `aria-live` + `innerHTML`) e correções de gravidade 3–4.
  3. Pendências remanescentes de gravidade 3 em `paciente.html` (indicador persistente do modo assistido/voz, foco/visibilidade de `#paciente-erro` e validação silenciosa na correção de fatos).


## Rodada 2 — 2026-12-04 00:08

### Avaliação heurística de Nielsen + WCAG 2.2 AA — Tela 2: `cuidado.html` (com `cuidado.js` e tira-dúvidas)

1. **Visibilidade do estado do sistema**
   - [Gravidade 4] `#duvidas-log` usava `role="log" aria-live="polite"` com substituição integral de `innerHTML` a cada turno, fazendo leitores de tela relerem todas as dúvidas e respostas repetidamente (**corrigido nesta rodada**).
   - [Gravidade 4] Quando `alerta192()` disparava por alarme no tira-dúvidas (`r.alarme`), no check-in (`r.ligar_192`) ou na abertura (`ep.ligar_192`), o banner vermelho aparecia no topo da página fora da tela em celulares de 375px e o foco não ia para `#cuidado-192` (na abertura, `carregar()` ainda roubava o foco para `estado-titulo`/`orientacao-titulo`) (**corrigido nesta rodada**).
   - [Gravidade 3] Tela abria em branco enquanto `/api/paciente/episodio` carregava; botão "Ver se já chegou" (`#cuidado-atualizar`) não travava, não mostrava "Conferindo…" nem informava se houve atualização; `#estado-titulo` continuava dizendo "A equipe está conferindo" mesmo com `ep.estado === "revisado"` (**corrigido nesta rodada**).
   - [Gravidade 3] Ao clicar em "Piorei" no check-in, `#cuidado-video` continuava visível mesmo após o servidor encerrar a sala; em erro de rede no check-in, o botão clicado permanecia com `aria-pressed="true"` (**corrigido nesta rodada**).
2. **Correspondência com o mundo real (linguagem simples e item 26 do edital)**
   - [Gravidade 4] Em falha ao abrir a consulta por vídeo (`cuidado.js:75,84`), a tela prometia "A equipe vai ligar para você." sem que o app avise a equipe (item 26 do edital / regra 9) (**corrigido nesta rodada**).
   - [Gravidade 3] `#cuidado-estado` dizia "isso aparece aqui" sem informar que é preciso tocar em "Ver se já chegou" (não há atualização automática); `#cuidado-video` usava o jargão "transcrever" (**corrigido nesta rodada**).
   - [Gravidade 2] O fallback de erro do próprio `jitsi.js:247` menciona "certificado do servidor" para o paciente (**na fila** para a rodada de `teleconsulta.html` / `jitsi.js`).
3. **Controle e liberdade do usuário**
   - [Gravidade 3] Ao tocar em `#ouvir-orientacao` ou `.chat-ouvir`, não havia como interromper a leitura em voz alta (nem cancelamento no `pagehide`), e botões de áudio continuavam visíveis mesmo sem suporte a `speechSynthesis` (**corrigido nesta rodada**).
4. **Consistência e padrões**
   - [Gravidade 3] `#duvidas-sugestoes` não tinha `role="group"` nem legenda visível (como `#conversa-sugestoes` em `paciente.html`), `.chat-ouvir` não tinha `aria-label` descritivo e `[data-checkin]` não iniciava com `aria-pressed="false"` (**corrigido nesta rodada**).
   - [Gravidade 2] Em `.care-text`, `h3` e `p` tinham o mesmo tamanho (`1.1rem`), abaixo da base de `1.125rem` da `.patient-page` (**corrigido nesta rodada**).
5. **Prevenção de erros**
   - [Gravidade 3] Durante o envio de uma dúvida (`perguntando = true`), `#duvidas-texto` e os botões de perguntas prontas não eram desabilitados; envio vazio falhava silenciosamente (**corrigido nesta rodada**).
   - [Gravidade 2] `#cuidado-checkin` não explicava antes do toque que responder avisa a UBS e não chama o SAMU (**corrigido nesta rodada**).
6. **Reconhecer em vez de lembrar**
   - [Gravidade 3] `cuidado.js` ignorava os valores de `ep.checkins` ao recarregar a página: nenhum botão ficava marcado e o texto não informava qual resposta havia sido enviada; `#ouvir-orientacao` era apenas ícone sem texto visível "Ouvir" (**corrigido nesta rodada**).
   - [Gravidade 2] Campo `#duvidas-texto` tinha `<label>` apenas em `.sr-only`, dependendo só do placeholder (**corrigido nesta rodada** com rótulo visível).
7. **Flexibilidade e eficiência de uso**
   - [Gravidade 2] Na falha ao abrir `/api/paciente/episodio` (rede/link expirado), não havia botão "Tentar de novo" nem atalho para iniciar novo acolhimento (**corrigido nesta rodada**).
8. **Estética e design minimalista (e responsividade 375px / 200%)**
   - [Gravidade 2] `.question-heading` sem `flex-wrap: wrap` podia apertar título + botão de áudio em zoom 200%; todas as combinações de cores de `:root` foram conferidas via cálculo WCAG (texto ≥ 6,06:1, bordas `--control-line` ≥ 4,46:1) (**corrigido nesta rodada**).
9. **Ajudar a reconhecer, diagnosticar e recuperar erros**
   - [Gravidade 3] Em falha de rede no tira-dúvidas (`/api/paciente/duvida`), a pergunta ficava órfã no histórico e o texto digitado era perdido; em falha no "Ver se já chegou", o erro aparecia longe do botão (**corrigido nesta rodada**).
   - [Gravidade 2] Datas vindas da API não validavam `NaN` antes de formatar (`Invalid Date`), e o uso de `.at(-1)` podia quebrar em celulares Android antigos (**corrigido nesta rodada**).
10. **Ajuda e documentação**
    - [Gravidade 3] Ao clicar em "Piorei" com `r.ligar_192=false`, o lembrete do 192 aparecia só no topo da tela, fora da visão imediata em celular de 375px (**corrigido nesta rodada** com aviso inline `#checkin-alerta-192` logo abaixo da confirmação).

### Mudanças aplicadas

- **Feito:**
  1. **Acessibilidade WCAG 2.2 AA e segurança no tira-dúvidas (`#cuidado-duvidas`) e no alerta 192 (`#cuidado-alerta`):**
     - `#duvidas-log` com `role="log" aria-live="polite"` + `innerHTML` relia toda a conversa → alterado para `role="region"` e adicionada região dedicada `#duvidas-anuncio` (`sr-only`, `aria-live="polite" aria-atomic="true"`) anunciando apenas "escrevendo…" e cada nova resposta com trecho (`base/web/acolhe/cuidado.html:64-65`; `base/web/acolhe/cuidado.js:236,262,268`).
     - Alerta 192 aparecendo fora da tela sem foco em `ep.ligar_192`, `r.alarme` ou `r.ligar_192` → `alerta192()` agora move o foco para `#cuidado-192` quando imediato e `carregar()` prioriza `#cuidado-192` no foco inicial (`base/web/acolhe/cuidado.js:67-71,182-186,224,269`).
     - Perda do texto em erro do tira-dúvidas, envio vazio silencioso, sugestões/campo destravados durante envio, falta de rótulo visível e de `role="group"`/`aria-label` → restauração da pergunta em `#duvidas-texto` ao falhar, aviso + foco em envio vazio, `travarDuvidas()`, rótulo visível em `#duvidas-texto`, `role="group"` + legenda em `#duvidas-sugestoes`, `aria-label` contextual em `.chat-ouvir` e `return perguntar(...)` no submit (`base/web/acolhe/cuidado.html:66-73`; `base/web/acolhe/cuidado.js:237-281`).
  2. **Estados de carregamento, atualização, erro, áudio controlável e linguagem simples (`#cuidado-estado`, `#cuidado-orientacao`, `#cuidado-video`):**
     - Tela em branco no carregamento e falta de recuperação de erro → adicionados `#cuidado-carregando` e `#cuidado-erro-acoes` ("Tentar de novo" e "Começar um novo acolhimento") (`base/web/acolhe/cuidado.html:20-25`; `base/web/acolhe/cuidado.js:89-127`).
     - `#cuidado-atualizar` sem feedback e título fixo em `revisado` → trava do botão, `#estado-status` com horário da conferência, erro local em atualização manual, título "A equipe já conferiu seu caso" para `revisado` e validação de datas com `formatarDataHora()` (`base/web/acolhe/cuidado.html:40-46`; `base/web/acolhe/cuidado.js:72-78,94-126,171-186`).
     - Botão `#ouvir-orientacao` só ícone, sem opção de parar leitura e sem esconder quando TTS falta → texto visível "Ouvir"/"Parar" (`.audio-button`), toggle `pararFala()` para orientações e chat, cancelamento no `pagehide`, ocultação de controles quando `speechSynthesis` indisponível e tratamento seguro de erro em `#orientacao-audio-status`; `.question-heading` com `flex-wrap: wrap` e hierarquia de `.care-text h3`/`p` (`base/web/acolhe/cuidado.html:49-57`; `base/web/acolhe/cuidado.js:7,18-66,152-156,208,286-293`; `base/web/acolhe/styles.css:332,399-403,668-670`).
     - Item 26 do edital e linguagem simples → removida promessa "A equipe vai ligar para você." em erro do vídeo, esclarecido que é preciso tocar em "Ver se já chegou" para conferir novidades e trocado "transcrever" por "passar a fala para texto" (`base/web/acolhe/cuidado.html:31,43`; `base/web/acolhe/cuidado.js:193,205`).
  3. **Check-in com memória visual, recuperação de erro e segurança no "Piorei" (`#cuidado-checkin`):**
     - Última resposta de `ep.checkins` não ficava marcada e erro deixava botão pressionado → inicialização de `aria-pressed="false"`, marcação do último check-in salvo com nome no texto de status (compatível sem `.at(-1)`), e rollback visual (`marcarCheckin(anterior)`) em falha de rede (`base/web/acolhe/cuidado.html:79-85`; `base/web/acolhe/cuidado.js:6,79-85,130-134,160-170,210-232`).
     - "Piorei" mantinha sala de vídeo aberta na tela e 192 só no topo → ao responder "Piorei" (ou `r.ligar_192`), encerra e oculta `#cuidado-video` e exibe aviso inline `#checkin-alerta-192` com botão "Ligar para 192" logo abaixo da confirmação (`base/web/acolhe/cuidado.html:86-89`; `base/web/acolhe/cuidado.js:219-226`).
- **Testes:** `pytest 139 passed` · `contratos OK (5/5)` · `fluxos 10 grupos OK` (servidor de teste na porta 8790 encerrado ao final).
  - Verificação adicional local dos handlers de `cuidado.js` (`node --check` + script temporário contra o servidor de teste na porta 8790): 6/6 grupos OK (sem token/sem TTS, aguardando + atualizar + erro, vídeo + orientação + toggle Ouvir/Parar, tira-dúvidas + `#duvidas-anuncio` + restauração de erro + foco `#cuidado-192`, check-in persistido + rollback + "Piorei" fechando vídeo e exibindo `#checkin-alerta-192` + `pagehide` cancelando TTS).
  - **Nota sobre rodada paralela do Codex:** durante a execução intermediária do `pytest`, 11 testes recém-criados em `tests/test_entrada_publica.py` (do Codex) falharam momentaneamente enquanto ele finalizava `app/entrada_publica.py`; na reexecução logo após, todos passaram (`139 passed`). Nenhum arquivo do Codex foi tocado.
  - **Não testado / a conferir visualmente (sem navegador real):** conferência visual em 375px e zoom 200% em `cuidado.html` (especialmente `.question-heading` com `.audio-button` "Ouvir"/"Parar", `.care-text h3`/`p`, `#duvidas-form` com rótulo visível e `#checkin-alerta-192`), leitura real em leitor de tela (NVDA/TalkBack) do `#duvidas-anuncio` e reprodução real de `speechSynthesis` (incluindo possível sobreposição com leitor de tela na leitura automática após check-in/dúvida).
- **Pedidos feitos ao outro / perguntas ao Godoy:** pedido opcional registrado em `trabalho/agentes/PEDIDOS_PARA_CODEX.md` sugerindo incluir cobertura de handlers de `cuidado.html`/`cuidado.js` em `base/web/acolhe/tests/fluxos.cjs`. Nenhuma pergunta nova ao Godoy.
- **Próximo na fila:**
  1. Verificar `trabalho/agentes/PEDIDOS_PARA_ANTIGRAVITY.md`.
  2. Avaliação heurística de Nielsen + WCAG 2.2 AA da Tela 3: `index.html` (e textos compartilhados do cabeçalho/login em `app.js`) e correções de gravidade 3–4.
  3. Seguir a ordem das telas (`fila.html`, `caso.html`, `teleconsulta.html` + fallback de `jitsi.js`, `acompanhamento.html`) e fechar pendências de gravidade 3 em `paciente.html` (indicador persistente do modo assistido/voz, foco em `#paciente-erro` e validação na correção de fatos).


## Rodada 3 — 2026-12-04 00:19

### Pedido do Codex atendido (`trabalho/agentes/PEDIDOS_PARA_ANTIGRAVITY.md` — 2026-12-04 00:09)
- `apiOnce()` em `base/web/acolhe/app.js:215-233` passou a usar `data.mensagem` (quando string não vazia) depois de `detail.mensagem` e de `detail` string, antes da mensagem genérica por status HTTP, preservando o retorno de validação em português nas respostas 422 das rotas públicas (ex.: relato acima de 12.000 caracteres).

### Avaliação heurística de Nielsen + WCAG 2.2 AA — Tela 3: `index.html` e componentes compartilhados em `app.js` (`header`, `entrar`, `initDemo`, `apiOnce`)

1. **Visibilidade do estado do sistema**
   - [Gravidade 3] Paciente que já concluiu um acolhimento no próprio aparelho (`localStorage`) e volta à tela inicial não via nenhum atalho indicando o atendimento salvo para abrir `cuidado.html` (**corrigido nesta rodada** com `#atalho-cuidado`, preservando privacidade no modo assistido que não grava em `localStorage`).
   - [Gravidade 3] Durante o envio de login em `entrar()`, o botão "Entrar" não desabilitava nem mostrava estado "Entrando…"; ao clicar em `#carregar-demo`, o botão não mudava o rótulo nem marcava `aria-busy="true"`, e após criar os casos não havia atalho direto para abrir a fila (**corrigido nesta rodada**).
   - [Gravidade 2] O link `.brand` no cabeçalho não marcava `aria-current="page"` na página inicial, e `#sair` não travava nem mostrava "Saindo…" durante `/api/logout` (**corrigido nesta rodada**).
2. **Correspondência com o mundo real (linguagem simples)**
   - [Gravidade 3] O subtítulo inicial ("A IA organiza o relato, regras fixas classificam, o profissional decide.") usava jargão técnico sem informar para quem é o serviço (adultos com pressão alta na UBS) nem que familiar ou agente de saúde pode responder pela pessoa (**corrigido nesta rodada**).
   - [Gravidade 3] Em `apiOnce()`, o timeout (`AbortError`) e o 404 diziam "Confira a fila antes de reenviar" e "Este caso não foi encontrado" mesmo em telas do paciente (`patientPage`), onde não existe fila (**corrigido nesta rodada**).
3. **Controle e liberdade do usuário**
   - [Gravidade 4] O modal de login da equipe (`entrar()` em `app.js`) bloqueava a tecla `Esc` (`cancel` com `preventDefault()`) e não oferecia nenhum botão ou link para voltar ao início — um paciente ou idoso que tocasse por engano em "Sou da equipe" ficava preso no modal sem saída visível (**corrigido nesta rodada** com link "Voltar para o início" → `index.html` e `aria-modal="true"`/`aria-describedby`).
4. **Consistência e padrões**
   - [Gravidade 2] Links gerados em `#demo-resultados` tinham alvo de toque menor que 44px de altura; `dialog` não declarava `overflow: auto`, arriscando cortar ações em zoom 200% (**corrigido nesta rodada**).
   - [Gravidade 2] Mensagens vazias em `fila.html` / `selectCase` (`app.js:363,413`) ainda citam "três exemplos" em vez de quatro (**na fila** para a rodada de `fila.html` / `caso.html`).
5. **Prevenção de erros**
   - [Gravidade 3] A página inicial não exibia orientação nem link `tel:192` de urgência para quem abre o aplicativo passando mal; a seção "Casos de demonstração" podia ser confundida por pacientes com uma etapa obrigatória (**corrigido nesta rodada** com aviso `.home-emergency` com link `tel:192` e rótulo "Área de teste: casos de demonstração").
   - [Gravidade 3] O modal de login permitia reenvio duplicado e não validava PIN composto só de espaços (**corrigido nesta rodada**).
6. **Reconhecer em vez de lembrar**
   - [Gravidade 3] As portas "Sou paciente" e "Sou da equipe" não explicavam qual escolher quando um familiar ou ACS responde pela pessoa nem quais perfis entram na área da equipe (**corrigido nesta rodada** com `.door-title` + `.door-desc`).
7. **Flexibilidade e eficiência de uso**
   - [Gravidade 2] Após "Carregar demo", quem testa precisava rolar de volta ao topo para ir à fila (**corrigido nesta rodada** com botão `#demo-ir-fila` "Abrir fila da equipe").
8. **Estética e design minimalista (e responsividade 375px / 200%)**
   - [Gravidade 2] `.home-container` com `padding-top: clamp(2rem, 8vw, 6rem)` empurrava as ações para baixo em telas menores/zoom 200% (**corrigido nesta rodada** para `clamp(1.25rem, 5vw, 4rem)`). Todas as combinações de cor adicionadas respeitam WCAG AA ≥ 4,5:1.
9. **Ajudar a reconhecer, diagnosticar e recuperar erros**
   - [Gravidade 3] `apiOnce()` descartava `data.mensagem` em erros 422 com `detail` em lista (pedido do Codex), impedindo que o usuário visse como corrigir textos acima do limite; no login, erro de PIN mantinha o valor errado e não devolvia foco ao campo `#login-pin`; falhas parciais na demo não tinham destaque visual nem texto claro de erro (**corrigido nesta rodada**).
10. **Ajuda e documentação**
    - [Gravidade 2] Sem indicação direta na tela inicial de que o paciente pode responder com familiar ou agente de saúde e de que a seção inferior é apenas para teste (**corrigido nesta rodada**).

### Mudanças aplicadas

- **Feito:**
  1. **Pedido do Codex + erros contextuais em `apiOnce()` (`base/web/acolhe/app.js`):**
     - `apiOnce()` ignorava `data.mensagem` quando `detail` era lista (HTTP 422) e mostrava "Confira a fila" / "Este caso" mesmo em telas do paciente → adicionada leitura de `data.mensagem` (depois de `detail.mensagem` e `detail` string, antes do fallback por status) e mensagens de 404/fallback/timeout diferenciadas para `patientPage` (`base/web/acolhe/app.js:215-241`).
  2. **Tela inicial em linguagem simples, atalho 192, retorno ao "Meu atendimento" e demo (`base/web/acolhe/index.html`, `app.js`, `styles.css`):**
     - Subtítulo técnico, portas sem descrição de quem entra, ausência de atalho 192 e ausência de retorno para atendimento salvo no aparelho → texto simples nível 5º ano explicando público-alvo e participação de familiar/ACS, aviso `.home-emergency` com link `tel:192` (≥ 44px), portas `.home-door` com `.door-title`/`.door-desc`, seção condicional `#atalho-cuidado` revelada apenas quando há token salvo em `localStorage` (`episodio()`), aviso claro "Área de teste: casos de demonstração", estado de carregamento com `aria-busy` em `#carregar-demo`, botão `#demo-ir-fila` após criação, erro parcial estilizado (`.demo-result-error`) e links `.demo-results a` com `min-height: 44px` (`base/web/acolhe/index.html:14-43`; `base/web/acolhe/app.js:266-315`; `base/web/acolhe/styles.css:233-295`).
  3. **Saída segura e acessibilidade do login da equipe (`entrar()`), cabeçalho (`header()`) e `<dialog>` (`base/web/acolhe/app.js`, `styles.css`):**
     - Modal de login prendia quem clicou em "Sou da equipe" por engano, sem `aria-modal`, sem trava de reenvio e sem foco no erro; `dialog` sem `overflow: auto` → adicionado link `Voltar para o início` (`href="index.html"`), `aria-modal="true"`, `aria-describedby="login-descricao"`, validação de PIN vazio, trava de campos/botão ("Entrando…") e limpeza + foco em `#login-pin` ao falhar; em `header()`, adicionado `aria-current="page"` em `.brand` na home (preservando o item `painel.html` incluído pelo orquestrador) e trava/rótulo em `#sair`; adicionado `overflow: auto` em `dialog` e `min-width: 44px` em `.session-chip button` (`base/web/acolhe/app.js:139-186,244-264`; `base/web/acolhe/styles.css:196-197,640-657`).
- **Testes:** `pytest 145 passed` · `contratos OK (5/5)` · `fluxos 10 grupos OK` (servidor de teste na porta 8790 encerrado ao final) · `node --check base/web/acolhe/app.js` OK.
  - Verificação adicional local em script temporário (fora do repositório) exercitando `app.js`: 4/4 grupos OK (`apiOnce` prioridade `detail.mensagem > detail string > data.mensagem > fallback` + mensagens de `patientPage` e `AbortError`; `#atalho-cuidado` condicional a `localStorage` + `aria-current` na home; `initDemo` com `#demo-ir-fila`, `aria-busy` e falha parcial 422; `entrar()` com link de saída, `aria-modal`, PIN vazio, erro com foco em `#login-pin`, login e `#sair`).
  - **Nota sobre rodada paralela do Codex:** durante a execução intermediária de `pytest` e `fluxos.cjs`, houve falhas transitórias em `base/app/main.py:681` (`'Rascunhos' object has no attribute 'preparar'`) e `tests/test_persistencia.py` enquanto o Codex finalizava P1; na reexecução logo após, todas as suítes passaram integralmente (`145 passed`, `contratos 5/5 OK`, `fluxos 10/10 OK`). Nenhum arquivo do Codex foi tocado.
  - **Não testado / a conferir visualmente (sem navegador real):** conferência visual em 375px e zoom 200% em `index.html` (`.home-emergency`, `.home-door` com `.door-title`/`.door-desc`, `#atalho-cuidado`, `.demo-actions` e `.demo-results a`), aparência do modal `.login-dialog` com dois botões em `.modal-actions` em 375px e zoom 200%, e leitura real em leitor de tela (NVDA/TalkBack) do cabeçalho com 5 links da equipe (incluindo `Painel`) e do modal de login.
- **Pedidos feitos ao outro / perguntas ao Godoy:** nenhum nesta rodada.
- **Próximo na fila:**
  1. Verificar `trabalho/agentes/PEDIDOS_PARA_ANTIGRAVITY.md` (incluindo eventuais pedidos do Codex para P2 `#login-ubs` ou P3 botão "Copiar para o PEC").
  2. Avaliação heurística de Nielsen + WCAG 2.2 AA da Tela 4: `fila.html` (incluindo corrigir texto desatualizado "três exemplos" → "quatro exemplos" em `app.js`) e correções de gravidade 3–4.
  3. Seguir a ordem das telas (`caso.html`, `teleconsulta.html` + fallback de `jitsi.js`, `acompanhamento.html`) e fechar pendências de gravidade 3 em `paciente.html` (indicador persistente do modo assistido/voz, foco em `#paciente-erro` e validação na correção de fatos).


## Rodada 4 — 2026-12-04 00:32

### Pedido A1 atendido (`trabalho/agentes/PEDIDOS_PARA_ANTIGRAVITY.md` — Plano das 36 h)
- Implementado o cartão **Resumo pré-consulta** (`#resumo-pre-consulta` e filhos `#rpc-titulo`, `#rpc-subtitulo`, `#rpc-prioridade`, `#rpc-alertas`, `#rpc-motivo`, `#rpc-alarmes`, `#rpc-pa`, `#rpc-remedios`, `#rpc-presencial`, `#rpc-barreira`, `#rpc-perguntar`, `#rpc-perguntar-lista`, `#rpc-checkins`, `#rpc-checkins-lista`) no topo de `teleconsulta.html` e no começo de `caso.html`.
- Mostra os 9 blocos em grade escaneável (3 colunas no desktop, 2 em telas médias, 1 em ≤ 680px / 375px / zoom 200%) sem diagnóstico, em linguagem clínica, atualizando automaticamente após reclassificação (`caso.html`) ou agendamento de check-in (`teleconsulta.html`), com evidência interativa acessível em cada item (`<details class="rpc-ev">` com alvo ≥ 44px para toque/teclado e popover CSS em hover desktop contido na largura do cartão para evitar rolagem horizontal).
- Para **remédios citados**, o front já lê `item.remedios_citados` caso venha da API e, enquanto não há esse campo no backend, faz identificação determinística no `relato_mascarado` com a mesma lista clínica de `base/app/orientacoes.py` (com trecho literal do relato como evidência), além de destacar `sem_remedio` e `pedido_dose`. Pedido opcional registrado ao Codex para unificar na API.

### Avaliação heurística de Nielsen + WCAG 2.2 AA — Tela 4: `fila.html` (`initQueue`, `queueRow`, `selectCase` em `app.js`)

1. **Visibilidade do estado do sistema**
   - [Gravidade 3] `queueRow()` omitia os selos de check-in atrasado (busca ativa), check-in "piorou" e check-in combinado que a API `/api/acolhe/fila` já devolve e o contrato da fila especifica (**corrigido nesta rodada**).
   - [Gravidade 3] `#atualizar-fila` não mudava rótulo nem marcava `aria-busy` na atualização manual, e `#fila-atualizada` não mostrava a contagem de casos visíveis quando um filtro de prioridade estava ativo (**corrigido nesta rodada**).
2. **Correspondência com o mundo real**
   - [Gravidade 3] Estados vazios em `fila.html` e `selectCase()` citavam "os três exemplos" em vez de quatro; regra `pa_baixa` não tinha rótulo em `ruleNames` (caía no genérico "Critério de triagem") (**corrigido nesta rodada**).
3. **Controle e liberdade do usuário**
   - [Gravidade 3] Contadores em `#fila-resumo` eram `<span>` estáticos não clicáveis e o link "Ver todas as prioridades" no estado vazio filtrado recarregava a página inteira (**corrigido nesta rodada** com botões toggle `aria-pressed` sincronizados com `#filtro-prioridade` e limpeza instantânea do filtro sem reload, mantendo `href="fila.html"` como fallback).
4. **Consistência e padrões**
   - [Gravidade 3] Selos críticos da fila (`192 mostrado`, `Alarme contradito`, `IA não leu`, `Check-in atrasado`, `Check-in: piorou`) tinham o mesmo peso visual de uma linha fina que marcadores comuns; `<title>` dizia "Fila da enfermagem" embora ACS e médicos também usem a tela; `selectCase()` não exibia local nem status do caso (**corrigido nesta rodada**).
5. **Prevenção de erros**
   - [Gravidade 2] Status "Aguardando revisão" e "Revisado" tinham aparência idêntica (`<small>` apagado), dificultando distinguir rapidamente casos ainda sem revisão (**corrigido nesta rodada** com destaque em `--brand` negrito para `.queue-status.aguardando`).
6. **Reconhecer em vez de lembrar**
   - [Gravidade 3] Faltava indicar na fila casos com busca ativa/check-in vencido e piora no check-in, bem como no subtítulo que tocar na prioridade filtra e tocar no caso abre a revisão (**corrigido nesta rodada**).
7. **Flexibilidade e eficiência de uso**
   - [Gravidade 3] Enfermagem com pressa precisava abrir o `<select>` para filtrar por prioridade em vez de filtrar em 1 clique nos contadores de `#fila-resumo` (**corrigido nesta rodada**).
8. **Estética e design minimalista (375px / zoom 200%)**
   - [Gravidade 3] Em `.toolbar`, o bloco do filtro não tinha restrição de largura flexível (`.toolbar-filter`) e os marcadores `.queue-markers` não tinham contorno/fundo semântico de alto contraste (≥ 6,3:1 em crítico, ≥ 9,4:1 em atenção, ≥ 8,6:1 em neutro) (**corrigido nesta rodada**).
9. **Ajudar a reconhecer, diagnosticar e recuperar erros**
   - [Gravidade 3] Em falha no carregamento inicial da fila (`items.length === 0`), `#fila-lista` ficava em branco sem ação de recuperação próxima ao conteúdo (**corrigido nesta rodada** com bloco `.empty` e botão `Tentar novamente` `[data-retry-queue]`).
10. **Ajuda e documentação**
    - [Gravidade 2] Subtítulo de `fila.html` não explicava que tocar na prioridade filtra a lista nem que selecionar um caso abre a revisão (**corrigido nesta rodada**).

### Mudanças aplicadas

- **Feito:**
  1. **Pedido A1 — Resumo pré-consulta em `caso.html` e `teleconsulta.html` (`base/web/acolhe/caso.html`, `teleconsulta.html`, `app.js`, `teleconsulta.js`, `styles.css`):**
     - Ausência de resumo clínico consolidado em uma tela para leitura em 20 s antes/durante a consulta → adicionada seção `#resumo-pre-consulta` (e filhos `#rpc-*`) no começo de `caso.html` e no topo de `teleconsulta.html`, função compartilhada `renderPreConsulta(item)` + `rpcEvidenceHTML()` + `reasonEvidence()` + `extractMedicines()` + rótulo `pa_baixa` em `ruleNames`, integração segura em `initReview()` e `AcolheTele` (com default no-op preservando compatibilidade com `fluxos.cjs` e atualização automática após reclassificação e agendamento de check-in) e estilos responsivos `.rpc-*` com evidência em `<details>` (≥ 44px) + popover hover desktop contido na largura do card (`base/web/acolhe/caso.html:7-25`; `base/web/acolhe/teleconsulta.html:9-27`; `base/web/acolhe/app.js:78-360,795,913`; `base/web/acolhe/teleconsulta.js:3,346,353`; `base/web/acolhe/styles.css:759-873`).
  2. **Usabilidade e WCAG 2.2 AA da Tela 4 (`base/web/acolhe/fila.html`, `app.js`, `styles.css`):**
     - Selos faltantes na fila, filtros em 1 clique ausentes, texto desatualizado "três exemplos", falta de estado de carregamento/recuperação de erro e baixo contraste hierárquico dos marcadores → adicionados selos de `Check-in: piorou`, `Check-in atrasado (busca ativa)` e `Check-in: <data>` com estilos semânticos `.queue-marker.{critico,atencao,neutro}` e `.queue-status.aguardando`, botões toggle em `#fila-resumo` sincronizados com `#filtro-prioridade`, contagem de filtrados em `#fila-atualizada`, `aria-busy` + rótulo "Atualizando…" em `#atualizar-fila`, limpeza instantânea de filtro no estado vazio (`[data-clear-filter]`), botão inline `Tentar novamente` (`[data-retry-queue]`) em falha inicial, correção de "quatro exemplos" na fila e em `selectCase()` (com local e status nas opções), e `<title>`/subtítulo atualizados em `fila.html` (`base/web/acolhe/fila.html:3,6-10`; `base/web/acolhe/app.js:594-740`; `base/web/acolhe/styles.css:502-558,872`).
- **Testes:** `pytest 162 passed` · `contratos OK (5/5)` · `fluxos 10 grupos OK` (servidor de teste na porta 8790 encerrado ao final) · `node --check base/web/acolhe/app.js` e `teleconsulta.js` OK.
  - Verificação adicional local em script temporário (fora do repositório) exercitando `app.js` + `teleconsulta.js`: 3/3 grupos OK (todos os 9 blocos do `#resumo-pre-consulta` em `caso.html` com evidências, PA baixa, remédios citados, barreira, lacunas e check-ins; `teleconsulta.html` com `remedios_citados` via API, 5/5 alarmes negados e atualização pós-agendamento; `fila.html` com toggle em `#fila-resumo`, selos de check-in atrasado/piorou/`pa_baixa`, contagem filtrada, limpar filtro sem reload, "quatro exemplos" e botão de retry em erro).
  - **Não testado / a conferir visualmente (sem navegador real):** conferência visual em desktop, 375px e zoom 200% do `#resumo-pre-consulta` em `caso.html` e `teleconsulta.html` (incluindo o popover hover `.rpc-ev-trigger:hover::after` em ≥ 900px e abertura do `<details class="rpc-ev">` sem sobreposição ou rolagem horizontal), e de `fila.html` (botões `button.stat` em `#fila-resumo`, `.queue-marker.{critico,atencao,neutro}` e `.toolbar-filter`), além da leitura real em leitor de tela (NVDA/TalkBack).
- **Pedidos feitos ao outro / perguntas ao Godoy:** pedido opcional registrado em `trabalho/agentes/PEDIDOS_PARA_CODEX.md` sugerindo expor `remedios_citados` em `GET /api/acolhe/{id}` (para unificar com o fallback já pronto no front) e cobertura opcional de `#resumo-pre-consulta` em `fluxos.cjs`. Nenhuma pergunta nova ao Godoy.
- **Próximo na fila:**
  1. Atender novos pedidos em `trabalho/agentes/PEDIDOS_PARA_ANTIGRAVITY.md` (recebidos durante a Rodada 4):
     - **P2 (Codex):** seletor de UBS `#login-ubs` no diálogo `entrar()`, exibição da UBS ativa no cabeçalho e envio de `ubs` na sessão em `initDemo()`.
     - **A3 (orquestrador):** revisão Nielsen/WCAG do bloco `#lembretes-bloco` em `cuidado.html` (mantendo todos os IDs e sem tocar em `lembretes.js` nem `sw.js`).
     - **A4 (orquestrador):** botão "Enviar lembrete ao celular" (`POST /api/acolhe/{id}/lembrete`) + indicador "avisos ligados: sim/não" em `acompanhamento.html` (junto com a avaliação heurística de `acompanhamento.html`).
  2. Avaliações heurísticas de Nielsen + WCAG 2.2 AA restantes (`caso.html`, `teleconsulta.html` + `jitsi.js`, `acompanhamento.html`) e pendências de gravidade 3 em `paciente.html` (indicador persistente do modo assistido/voz, foco em `#paciente-erro` e validação na correção de fatos).


## Rodada 5 — 2026-12-04 00:46

### Pedido P2 atendido (Codex — Multi-UBS na demonstração)
- Diálogo `entrar()` em `base/web/acolhe/app.js` passou a consultar `GET /api/acolhe/ubs` (com timeout curto de 3 s e fallback local `["UBS Demo Centro", "UBS Demo Norte"]`), renderizar `<label for="login-ubs">UBS</label><select id="login-ubs">` com `padrao` selecionado, travar `#login-ubs` durante o envio e enviar `{ perfil, pin, ubs }` em `POST /api/login`, além de deduplicar chamadas concorrentes com `loginPromise` (impedindo abertura de dois modais empilhados).
- Cabeçalho (`header()`) exibe a unidade ativa da sessão em `.session-ubs` ao lado do perfil e do botão `Sair`, com `flex-wrap: wrap` para suportar 375px e zoom 200% sem rolagem horizontal.
- `initDemo()` envia `ubs` da sessão ativa em cada caso sintético de `POST /api/acolhe/entrada` (e omite `ubs` quando não há sessão, mantendo o padrão `"UBS Demo Centro"` do backend), informando a unidade no resumo final.

### Pedido A3 atendido (orquestrador) — Revisão Nielsen + WCAG 2.2 AA do bloco `#lembretes-bloco` em `cuidado.html` (sem tocar em `lembretes.js` nem `sw.js`, mantendo todos os IDs)

1. **Visibilidade do estado do sistema**
   - [Gravidade 3] `#lembretes-status` ficava no rodapé do bloco, abaixo de dois parágrafos explicativos — em telas de 375px o retorno `"Ligando os avisos…"` podia ficar fora da área visível; `#lembrete-quando` tinha aparência de parágrafo comum (`.lead`) (**corrigido nesta rodada**: status movido imediatamente abaixo dos botões, destaque `.note.lembrete-quando` e ícone SVG de confirmação em `#lembrete-ativo`).
2. **Correspondência com o mundo real (linguagem simples nível 5º ano)**
   - [Gravidade 3] Título vago ("Quer um lembrete?"), verbo pouco direto ("Pôr o lembrete na agenda do celular"), jargão técnico ("Este navegador não mostra avisos") e afirmação "No dia combinado" mesmo antes de existir data agendada (**corrigido nesta rodada** para linguagem simples e honesta, sem prometer data já marcada).
3. **Controle e liberdade / Prevenção de erros**
   - [Gravidade 3] Botão `#lembrete-desligar` ficava colado às ações principais; nota de privacidade ("o aviso não mostra nada sobre a sua saúde") aparecia só depois dos botões, quando a pessoa já teria precisado decidir se toca em "Permitir" (**corrigido nesta rodada**: nota de privacidade antes das ações e espaçamento dedicado em `.lembrete-desligar` com `min-height: 48px`).
4. **Consistência e padrões / WCAG 2.2 AA**
   - [Gravidade 3] `#lembretes-titulo` sem `tabindex="-1"` (diferente dos outros `h2` de `cuidado.html`); `.choice-stack` aplicava `width: 100%` só a `<button>` e não a `<a class="button">` (`#lembrete-agenda` `.ics`), sem `role="group" aria-labelledby="lembretes-titulo"` nem ícones consistentes com o restante da tela (**corrigido nesta rodada**: `.choice-stack .button { width: 100%; }`, `.lembrete-btn` com `min-height: 52px`, ícones SVG `aria-hidden="true"` de sino e calendário, e `role="group"`).

### Pedido A4 atendido (orquestrador) + Avaliação heurística de Nielsen + WCAG 2.2 AA — Tela 7: `acompanhamento.html` (`initFollowup` em `app.js`)

1. **Visibilidade do estado do sistema**
   - [Gravidade 4] Na abertura da página, `Promise.all([loadCases(), audit()])` chamava `/api/auditoria` em paralelo: (a) sem sessão, disparava dois modais `entrar()` simultâneos; (b) para perfil **ACS** (que pode acompanhar casos, registrar check-ins e enviar lembretes, mas não tem acesso a `/api/auditoria`), o HTTP 403 em `/api/auditoria` apagava a sessão do ACS e o expulsava para o modal de login (**corrigido nesta rodada**: carregamento sequencial `loadCases()` → `audit()`, deduplicação `loginPromise` em `entrar()`, e tratamento explícito para perfil `acs` ocultando `#atualizar-auditoria` com aviso informativo).
   - [Gravidade 3] Faltava mostrar por caso se os avisos no celular estão ligados (`Avisos ligados: sim` / `não`) e o botão `"Enviar lembrete ao celular"` (`POST /api/acolhe/{id}/lembrete`) com retorno dedicado (200/409/502), nunca expondo `endpoint` ou `keys`; os botões `#atualizar-acompanhamento` e `#atualizar-auditoria` não marcavam `aria-busy` nem `"Atualizando…"`; novos eventos de auditoria (`lembrete_ativado`, `lembrete_desativado`, `lembrete_enviado`, `acolhimento_relato_interrompido`) não tinham rótulo em `auditLabels` (**corrigido nesta rodada**).
2. **Correspondência com o mundo real**
   - [Gravidade 2] Subtítulo não citava o envio de lembrete ao celular; estado vazio não mencionava os quatro exemplos da demonstração (**corrigido nesta rodada**).
3. **Controle e liberdade / Recuperação de erros**
   - [Gravidade 3] Em falha inicial ao carregar os casos, `#acompanhamento-lista` ficava vazia sem botão inline para tentar novamente; em erro numa atualização posterior, não avisava que os dados exibidos eram da última atualização (**corrigido nesta rodada** com `[data-retry-followup]` e preservação dos casos já carregados).
4. **Consistência e padrões / WCAG 2.2 AA**
   - [Gravidade 3] `.queue-marker` só estilava dentro de `.queue-markers`, sem marcadores semânticos de piora/busca ativa/barreira nos cartões de acompanhamento; `<section class="panel audit-panel">` sem `aria-labelledby` e `.checkin-guide` como `<div>` de `<span>` em vez de lista semântica (`<ul>` com `aria-label`); `initFollowup` usava `document.querySelector('[data-pending="true"]')` frágil em DOMs mínimos (**corrigido nesta rodada** com `pendingCards` em `Set`, `.queue-marker` reutilizável, `aria-labelledby="auditoria-titulo"`, `ul.checkin-guide` e `.followup-reminder` responsivo em ≤ 480px / 375px).
5. **Prevenção de erros**
   - [Gravidade 3] Envio de lembrete e registro de check-in precisavam travar todos os botões do cartão e `#atualizar-acompanhamento` durante a requisição para impedir disparos duplicados e índices trocados (**corrigido nesta rodada**).
6. **Reconhecer em vez de lembrar**
   - [Gravidade 3] Cartões de acompanhamento não mostravam status de revisão nem selos rápidos de `Check-in: piorou`, `Check-in atrasado (busca ativa)` ou barreira (**corrigido nesta rodada** com `followupMarkersHTML()` e status de revisão na linha de metadados).
7. **Estética e design minimalista (375px / zoom 200%)**
   - [Gravidade 2] Linha de lembrete (`.followup-reminder`) e guia superior (`.checkin-guide`) desenhados com `flex-wrap: wrap`, alto contraste WCAG AA (≥ 6,3:1 nos selos críticos e ≥ 8,6:1 em avisos ligados) e botão em largura total abaixo de 480px (**corrigido nesta rodada**).

### Mudanças aplicadas

- **Feito:**
  1. **Pedido P2 — Seletor de UBS no login, cabeçalho e demo (`base/web/acolhe/app.js`, `styles.css`):**
     - Ausência de seleção de UBS no login, unidade ativa no cabeçalho e propagação de `ubs` na demo → adicionado `loadUbsOptions()` (`GET /api/acolhe/ubs` com fallback seguro), `#login-ubs` no diálogo `entrar()` (com `loginPromise` evitando modais duplicados) enviando `ubs` em `POST /api/login`, selo `.session-ubs` no `header()`, envio de `sessaoAtual()?.ubs` em `initDemo()` e rótulos novos em `auditLabels` (`base/web/acolhe/app.js:44-49,406-487,553,591-609`; `base/web/acolhe/styles.css:196-206`).
  2. **Pedido A3 — Revisão Nielsen/WCAG do bloco `#lembretes-bloco` (`base/web/acolhe/cuidado.html`, `styles.css`):**
     - Linguagem com jargão ("navegador", "Pôr"), privacidade abaixo dos botões, `#lembretes-status` longe das ações, `#lembrete-agenda` (`.ics`) sem largura total/ícone de botão e `#lembrete-desligar` colado → reestruturado `#lembretes-bloco` mantendo todos os IDs originais e sem editar `lembretes.js` nem `sw.js`, com texto simples, nota de privacidade antes das ações, `#lembretes-status` logo abaixo dos botões, `role="group"`, ícones SVG `aria-hidden="true"`, `.choice-stack .button { width: 100%; }` e `.lembrete-*` (`base/web/acolhe/cuidado.html:93-115`; `base/web/acolhe/styles.css:377,770-774`).
  3. **Pedido A4 + Avaliação Nielsen/WCAG de `acompanhamento.html` (`base/web/acolhe/acompanhamento.html`, `app.js`, `styles.css`):**
     - Falta de envio de lembrete ao celular e indicador de avisos ligados, expulsão de sessão do perfil ACS por 403 em `/api/auditoria`, risco de duplo login em paralelo e falta de recuperação inline de erro → reestruturada `acompanhamento.html` (preservando todos os IDs e adicionando `#auditoria-titulo`), adicionado indicador `"Avisos ligados: sim"` / `"não"` via `extractReminderState()` (sem nunca reter/exibir `endpoint` ou `keys`), botão `"Enviar lembrete ao celular"` (`POST /api/acolhe/{id}/lembrete` tratando 200, 409 e 502), marcadores rápidos de piora/atraso/barreira, proteção do perfil `acs` em `audit()`, carregamento sequencial `loadCases()` → `audit()`, `aria-busy` nos botões de atualização e botão inline `[data-retry-followup]` (`base/web/acolhe/acompanhamento.html:1-48`; `base/web/acolhe/app.js:949-1156`; `base/web/acolhe/styles.css:556-567,666-686,742`).
- **Testes:**
  - `node --check base/web/acolhe/app.js` OK.
  - `contratos.py`: **5/5 OK** (executado antes e ao final).
  - `fluxos.cjs`: **11 grupos OK** (servidor de teste na porta 8790 encerrado ao final; executado duas vezes, ambas 11/11 OK).
  - `pytest`: na 1ª execução logo após as edições de front, **168 passed** (100% verde). Na reexecução final (00:45–00:46), o Codex estava editando o backend em paralelo (TDD de cotas públicas e cabeçalhos HTTP): **169 passed, 7 failed** exclusivamente em arquivos do Codex (`tests/test_cotas_publicas.py` — 6 falhas — e `tests/test_conversa.py::test_ajuda_com_duvida_e_ner_fora_do_ar_mantem_pergunta_e_lembrete` — 1 falha). Nenhum arquivo do backend ou de testes do Codex foi tocado.
  - Verificação adicional local em script temporário (fora do repositório) contra o servidor real de teste na porta 8790: **3/3 grupos OK** (P2: `#login-ubs` via `/api/acolhe/ubs`, login na `UBS Demo Norte`, `.session-ubs` no cabeçalho, `initDemo` isolado na Norte e sem sessão caindo no Centro; A3: `cuidado.html` + `lembretes.js` real com agenda `.ics`, fallback sem push e estado push ativo; A4: `acompanhamento.html` com `Avisos ligados: sim/não` e conferência de zero vazamento de `endpoint`/`keys`, 409 real da API, mocks 200 e 502, perfil `acs` sem chamar `/api/auditoria` nem perder sessão, e `[data-retry-followup]` em erro inicial).
  - **Não testado / a conferir visualmente (sem navegador real):** conferência visual em desktop, 375px e zoom 200% do cabeçalho com `.session-ubs`, do modal `.login-dialog` com os 3 campos (`UBS`, `Perfil`, `PIN`), do bloco `#lembretes-bloco` em `cuidado.html` (botões `.lembrete-btn`, link `.ics` e `.lembrete-ativo`) e dos cartões de `acompanhamento.html` (`.checkin-guide`, `.followup-markers` e `.followup-reminder`), além da leitura real em leitor de tela (NVDA/TalkBack) e permissão real de Web Push / download `.ics` no celular.
- **Pedidos feitos ao outro / perguntas ao Godoy:** pedido opcional registrado em `trabalho/agentes/PEDIDOS_PARA_CODEX.md` sugerindo incluir `lembrete_ativo` e `lembrete_enviado_em` em `GET /api/acolhe/fila` (sem nunca expor `endpoint`/`keys`) para evitar consultas extras por item em `acompanhamento.html` (o front já lê esses campos se presentes e usa `GET /api/acolhe/{id}` como fallback). Nenhuma pergunta nova ao Godoy.
- **Próximo na fila:**
  1. Atender **P3 (Codex)** em `trabalho/agentes/PEDIDOS_PARA_ANTIGRAVITY.md`: botão `"Copiar para o PEC"` em `caso.html` (`GET /api/acolhe/fila/{id}/exportar` para enfermagem/médico, cópia de `soap` com fallback de seleção manual quando o clipboard recusar, sucesso só após cópia real, aviso de K86 como sugestão) + rótulo `exportacao_pec: "Exportação gerada para o PEC"` em `auditLabels`.
  2. Avaliações heurísticas de Nielsen + WCAG 2.2 AA das telas restantes: `caso.html` (Tela 5) e `teleconsulta.html` + `jitsi.js` (Tela 6, incluindo linguagem simples no fallback de erro do `jitsi.js`).
  3. Fechar pendências remanescentes de gravidade 3 em `paciente.html` (indicador persistente do modo assistido/voz, foco em `#paciente-erro` e validação na correção de fatos).


## Rodada 6 — 2026-12-04 01:12

### Pedido P3 atendido (Codex — Copiar SOAP para registro manual no e-SUS PEC) + ideia opcional de identificação na equipe (Claude)
- Adicionada seção `#pec-painel` em `base/web/acolhe/caso.html` visível exclusivamente para enfermagem e médico (`#caso-copiar-pec` → `GET /api/acolhe/fila/{id}/exportar`), com cópia do texto `soap` via `navigator.clipboard.writeText`, fallback automático de seleção manual (`#pec-copia-manual` + `#pec-texto` focado e selecionado) quando a área de transferência recusa — exibindo sucesso **somente** quando a cópia real ocorre —, aviso explícito de que o registro no PEC é manual e que o CIAP-2 `K86` é sugestão condicionada à confirmação clínica, proteção defensiva para o perfil `acs` (sem disparar 403 nem derrubar sessão) e invalidação da cópia manual anterior após reclassificação do caso.
- Adicionado o rótulo `exportacao_pec: "Exportação gerada para o PEC"` em `auditLabels` (`base/web/acolhe/app.js`) para exibição legível no painel de auditoria de `acompanhamento.html`.
- Exibição consistente do nome/idade do paciente (usando apenas `item.identificacao` / `item.paciente`, nunca enviado à IA) em `#tele-identidade` e `#tele-resumo` (`teleconsulta.html`/`teleconsulta.js`), nos cartões de `acompanhamento.html` (`initFollowup`) e no seletor `#caso-selecionado` (`selectCase`).

### Avaliação heurística de Nielsen + WCAG 2.2 AA — Tela 5: `caso.html` (`initReview` em `app.js`)

1. **Visibilidade do estado do sistema**
   - [Gravidade 3] Durante o envio de `#form-reclassificar`, `#confirmar-prioridade` não mostrava `aria-busy` nem `"Salvando…"`; clicar em `"Ver evidência"` em `#campos-extraidos` movia o foco para `#relato-mascarado` sem anunciar qual campo foi destacado; o botão para teleconsulta em `#tarefas-acs` aparecia igual mesmo quando o caso era 192 ou não elegível (**corrigido nesta rodada**).
2. **Correspondência com o mundo real**
   - [Gravidade 3] `#extracao-origem` exibia `"Origem: ... · Bloqueados: N"` sem explicar que os bloqueados são afirmações sem trecho literal no relato (**corrigido nesta rodada**).
3. **Controle e liberdade / Prevenção de erros**
   - [Gravidade 3] Ao baixar a prioridade em `#form-reclassificar`, faltava contador dinâmico de caracteres até o mínimo de 10 em `#reclassificar-ajuda`, destaque visual ao baixar (`.feedback.caution`) e `aria-invalid="true"` ao falhar validação; além disso, eventual caixa `#pec-copia-manual` aberta antes de uma reclassificação poderia levar à cópia de um SOAP desatualizado (**corrigido nesta rodada**).
4. **Consistência e padrões / WCAG 2.2 AA**
   - [Gravidade 3] `.rpc-ident .button` tinha `min-height: 40px` (abaixo do mínimo WCAG 2.2 AA de 44px); `#prioridade-botoes` não tinha `role="group"`/`aria-label` nem indicador não dependente apenas de cor (`✓` + borda lateral por prioridade); seções `.panel` sem `aria-labelledby`; `.data-list > div` e `.comparison` não empilhavam em telas estreitas (≤ 480px / 375px / zoom 200%) (**corrigido nesta rodada**: `.rpc-ident .button` elevado para `44px`, `aria-labelledby` em todas as seções, `role="group"`, `✓` e media queries para 480px/380px).
5. **Ajudar a reconhecer, diagnosticar e recuperar erros**
   - [Gravidade 3] Erros de exportação PEC (ex.: 503 de auditoria indisponível) e de reclassificação precisam mover o foco para a mensagem de erro ou campo inválido (**corrigido nesta rodada** com `tabindex="-1"` em `#pec-mensagem` e `#reclassificar-mensagem`, e foco em `#justificativa`).
6. **Ajuda e documentação**
   - [Gravidade 2] Bloco `#pec-painel` documenta explicitamente que o AcolheAPS não grava no PEC e que `K86` é apenas sugestão sujeita à confirmação clínica (**corrigido nesta rodada**).

### Avaliação heurística de Nielsen + WCAG 2.2 AA — Tela 6: `teleconsulta.html` + `teleconsulta.js` + `jitsi.js`

1. **Visibilidade do estado do sistema / WCAG 2.2 AA (`aria-live`)**
   - [Gravidade 4] Durante a gravação de áudio (`teleconsulta.js`), um `setInterval` de 1 segundo atualizava `#gravar-status` (`role="status" aria-live="polite"`), disparando anúncios contínuos em leitores de tela a cada segundo (**corrigido nesta rodada**: cronômetro movido para `#gravar-tempo` fora da região `aria-live`, deixando `#gravar-status` apenas para mudanças reais de estado).
   - [Gravidade 3] Ao publicar ou copiar orientações aprovadas em `#aprovadas-painel`, o retorno só aparecia em `#orient-mensagem` lá no topo da página (fora da viewport); botões assíncronos (`#video-abrir`, `#video-encerrar`, `#carregar-transcricao`, `#gerar-orientacoes`, `#orient-salvar`, `#orient-aprovar`, `#orient-enviar`, `#descartar-trechos`, `#agendar-enviar`) não marcavam `aria-busy` nem rótulo de andamento; ao trocar de caso, painéis de rascunho/aprovadas/manual anteriores permaneciam visíveis se o novo caso não tivesse rascunhos (**corrigido nesta rodada**, mantendo `#orient-mensagem` intacto e espelhando o feedback em `#aprovadas-mensagem`).
2. **Correspondência com o mundo real (linguagem simples no `jitsi.js` para paciente e equipe)**
   - [Gravidade 4] O fallback de erro de `jitsi.js` (usado também pelo **paciente** em `cuidado.html`) exibia jargão técnico `"aceitar o certificado do servidor"` e instruções de teclado `"Use Tab"` mesmo no celular (**corrigido nesta rodada**: contexto paciente usa linguagem simples nível 5º ano — `"A consulta por vídeo não abriu aqui."`, `"Abrir vídeo em outra janela"`, avisos simples de câmera/microfone — e contexto equipe mantém orientação clara com `"Abrir sala em outra aba"`).
3. **Controle e liberdade / Prevenção de erros**
   - [Gravidade 3] `#nova-entrada` podia limpar a transcrição sem interromper uma gravação ativa; `#form-agendar` não travava o botão durante o envio nem marcava `aria-invalid` / focava `#checkin-data` ao rejeitar data passada; `#video-encerrar` não desabilitava durante o encerramento (**corrigido nesta rodada**).
4. **Reconhecer em vez de lembrar / Consistência WCAG 2.2 AA**
   - [Gravidade 3] Quando `#orient-aprovar` estava desabilitado sem pendências, não explicava que faltava marcar `#declaracao` ou preencher o texto; `#manual-painel` e a seção de agendamento não tinham `aria-labelledby`; `palco` do Jitsi usava `minHeight: 380px` sem `max-width: 100%` (**corrigido nesta rodada** com `#orient-aprovar-dica`, `aria-labelledby`, `max-width: 100%` e `minHeight: 300px`).

### Mudanças aplicadas

- **Feito:**
  1. **Pedido P3 — Copiar SOAP para o PEC em `caso.html` + `auditLabels.exportacao_pec` + nome do paciente consistente na equipe (`base/web/acolhe/caso.html`, `app.js`, `styles.css`):**
     - Ausência de exportação SOAP no caso, rótulo de auditoria para `exportacao_pec` e nome do paciente em `acompanhamento.html`/`selectCase` → criada seção `#pec-painel` (enfermagem/médico), fluxo `GET /api/acolhe/fila/{id}/exportar` com clipboard + fallback manual sem falso sucesso + aviso de K86 como sugestão + proteção ACS + reset pós-reclassificação, rótulo `exportacao_pec` em `auditLabels`, e exibição de `item.paciente` nos cartões de acompanhamento e no seletor de casos (`base/web/acolhe/caso.html:29-41`; `base/web/acolhe/app.js:48,788-791,920-924,962-1012,1178-1180`; `base/web/acolhe/styles.css:613-617`).
  2. **Usabilidade e WCAG 2.2 AA da Tela 5 (`base/web/acolhe/caso.html`, `app.js`, `styles.css`):**
     - Alvo de toque de `.rpc-ident .button` em 40px, falta de `aria-labelledby`/`role="group"`, feedback ausente ao destacar evidência e na validação da justificativa de reclassificação, e tabelas `.data-list`/`.comparison` apertadas em 375px → elevado `.rpc-ident .button` para `44px`, adicionados `aria-labelledby`, `role="group"`, indicador `✓` + borda lateral por prioridade, contador dinâmico + `aria-invalid` + `.feedback.caution` + `aria-busy` em `#form-reclassificar`, anúncio de evidência destacada em `#caso-mensagem`, rótulo claro em `#extracao-origem`, indicação de elegibilidade em `#tarefas-acs` e empilhamento em ≤ 480px/380px (`base/web/acolhe/caso.html:29-50`; `base/web/acolhe/app.js:844-870,887-950,1018-1057`; `base/web/acolhe/styles.css:324,337,610-617,751,757,929`).
  3. **Usabilidade e WCAG 2.2 AA da Tela 6 (`base/web/acolhe/teleconsulta.html`, `teleconsulta.js`, `jitsi.js`, `styles.css`):**
     - Cronômetro de gravação disparando `aria-live` a cada 1 s, jargão `"certificado do servidor"` no fallback do `jitsi.js` visto pelo paciente, feedback de publicação/PEC distante dos botões, troca de caso sem limpar rascunho anterior e ausência de `aria-busy`/validação de foco no agendamento → separado `#gravar-tempo` fora do `aria-live`, adaptados fallback e mensagens de `jitsi.js` para linguagem simples no contexto paciente (com classe `.button.secondary` e `minHeight: 300px`), adicionado `#tele-identidade`, `#orient-aprovar-dica`, `#aprovadas-mensagem`, `aria-labelledby` em `#manual-painel` e agendamento, reset completo na troca de caso, descarte de gravação em `#nova-entrada`, `aria-busy` nos botões assíncronos e `aria-invalid` + trava em `#form-agendar` (`base/web/acolhe/teleconsulta.html:6,47,63-81`; `base/web/acolhe/teleconsulta.js:23-51,66,91-166,199-260,285-454`; `base/web/acolhe/jitsi.js:226-265,362-420,489-579`; `base/web/acolhe/styles.css:646-648`).
- **Testes:**
  - `node --check base/web/acolhe/app.js`, `teleconsulta.js` e `jitsi.js`: **OK**.
  - `pytest`: **201 passed** (100% verde).
  - `contratos.py`: **5/5 OK**.
  - `fluxos.cjs`: **11 grupos OK** (servidor de teste na porta 8790 encerrado ao final).
  - Verificação focalizada local em script temporário (fora do repositório) contra o servidor real na porta 8790: **3/3 grupos OK** (Grupo 1: P3 em `caso.html` com enfermeiro + clipboard, fallback manual sem classe `success`, erro 503, perfil ACS oculto sem perder sessão, auditoria com `"Exportação gerada para o PEC"`, reclassificação com contador/caution/`aria-invalid`/invalidação do manual PEC e nome do paciente em `acompanhamento.html`; Grupo 2: `teleconsulta.html` com `#tele-identidade`, `#orient-aprovar-dica`, `#aprovadas-mensagem`, `#gravar-tempo` sem `aria-live`, validação de `#form-agendar` e reset na troca de caso; Grupo 3: `jitsi.js` fallback em linguagem simples para paciente sem "certificado" e fallback da equipe).
  - **Não testado / a conferir visualmente (sem navegador real):** conferência visual em desktop, 375px e zoom 200% da seção `#pec-painel` e dos botões de prioridade com `✓` em `caso.html`, do empilhamento de `.data-list`/`.comparison` em 375px, dos novos blocos `#gravar-tempo`, `#orient-aprovar-dica` e `#aprovadas-mensagem` em `teleconsulta.html`, da caixa de fallback do `jitsi.js` em `cuidado.html` e `teleconsulta.html`, além de leitura real em leitor de tela (NVDA/TalkBack) e captura real de áudio/Jitsi no navegador.
- **Pedidos feitos ao outro / perguntas ao Godoy:** nenhum pedido bloqueante novo (todos os pedidos de `PEDIDOS_PARA_ANTIGRAVITY.md` estão atendidos); nenhuma pergunta nova ao Godoy.
- **Próximo na fila:**
  1. Revisão Nielsen + WCAG 2.2 AA do passo novo `#passo-identificacao` em `paciente.html` / `paciente.js` (criado pelo orquestrador no commit `64a1cdd`) + fechamento das pendências de gravidade 3 remanescentes em `paciente.html` (indicador persistente do modo assistido/voz, foco em `#paciente-erro` e validação na correção de fatos).
  2. Revisão final transversal WCAG 2.2 AA e linguagem simples em todas as 7 telas (incluindo contraste, ordem de foco, `prefers-reduced-motion` e ausência de promessas fora do escopo do item 26 do edital).


## Rodada 7 — 2026-12-04 01:25

### Pedido do Codex atendido (`trabalho/agentes/PEDIDOS_PARA_ANTIGRAVITY.md` — 2026-12-04 01:05)
- Implementada a geração e reutilização segura de `chave_idempotencia` em `submit()` de `base/web/acolhe/paciente.js`:
  - Monta o objeto `payload` completo antes do envio (`alarmes` clonado, `identificacao`, `conversa`, `relato`, `pa_referida`, `dias_desde_presencial`, `pedido_humano`).
  - Gera 32 bytes aleatórios via `crypto.getRandomValues(new Uint8Array(32))` convertidos em 64 caracteres hexadecimais minúsculos (`generateIdempotencyKey()`), ficando **exclusivamente em memória** na página (`idempotencyAttempt`, nunca em `localStorage`, `sessionStorage`, URL, DOM ou logs).
  - Reusa exatamente a mesma chave em novas tentativas com o mesmo corpo após falha de rede/timeout; gera uma nova chave automaticamente se qualquer resposta do corpo mudar, após sucesso (`submitted = true`), ou ao receber HTTP 409/410; se `crypto.getRandomValues` estiver indisponível, envia o corpo sem `chave_idempotencia`.
- Conferido que `initFollowup` em `base/web/acolhe/app.js` já consome `lembrete_ativo` e `lembrete_enviado_em` diretamente de `GET /api/acolhe/fila` sem requisições extras por item.

### Avaliação heurística de Nielsen + WCAG 2.2 AA — Passo `#passo-identificacao` (`paciente.html` / `paciente.js` / `styles.css`) + fechamento das pendências de gravidade 3 em `paciente.html`

1. **Visibilidade do estado do sistema**
   - [Gravidade 3] Quando o painel `#modos-persistentes` estava fechado, não havia indicação visível no topo de que o modo `Falar` ou `Responder com ajuda (ACS/Familiar)` estava ativo; no passo 2 (`#passo-autor`), o botão `#iniciar-perguntas` dizia `"Começar as perguntas"` embora o passo 3 agora seja `"Identificação para o atendimento"`; e durante o envio (`submit`), `#enviar-entrada` não marcava `aria-busy` nem mudava o texto, enquanto `"Enviando suas respostas…"` usava `#paciente-erro` (`role="alert"`) no topo da tela (**corrigido nesta rodada**: adicionado indicador persistente `#modo-ativo`, texto `"Continuar"` em `#iniciar-perguntas`, status local `#envio-status` com `role="status"` e `aria-busy` + `"Enviando…"` em `#enviar-entrada`).
2. **Correspondência com o mundo real (linguagem simples, modo assistido e item 26 do edital)**
   - [Gravidade 3] As mensagens de validação de canal em `#passo-identificacao` diziam `"Para receber pelo WhatsApp/e-mail…"` (dando a impressão de envio automático de mensagens, contra o item 26 do edital); os rótulos `"Data de nascimento"`, `"Como a equipe fala com você"` e `#ident-intro` continuavam em 2ª pessoa mesmo no modo assistido (familiar/ACS); e o rádio usava o termo clínico `"O próprio paciente"` (**corrigido nesta rodada**: textos sem promessa de disparo automático — `"Por onde prefere que a equipe fale?"` e `"Se preferir que a equipe fale pelo WhatsApp/e-mail…"` —, adaptação integral de `#ident-intro`, `#ident-nome-rotulo`, `#ident-nascimento-rotulo`, `#ident-contato-legenda` e mensagens de erro para o modo assistido, e rótulo simples `"Eu mesmo(a) (a pessoa atendida)"`).
3. **Controle e liberdade do usuário**
   - [Gravidade 2] Quem tocava em `"Prefiro escrever tudo de uma vez"` (`#conversa-escrever`) por engano não conseguia voltar à conversa guiada (**corrigido nesta rodada** com `#voltar-conversa`, exibido apenas na troca manual e preservando em `#conversa-texto` qualquer trecho extra digitado no campo livre).
4. **Consistência e padrões / Prevenção de erros**
   - [Gravidade 3] Em `#passo-identificacao`, `"Quem está preenchendo?"` ficava no final do formulário (6º campo), fazendo familiares/ACS preencherem os próprios dados antes de ver a pergunta; além disso, `abrirIdentificacao()` só sincronizava `ident-quem-*` se nenhum rádio estivesse marcado, deixando a escolha dessincronizada ao voltar ao passo 2 e trocar de ajudante; e digitar só o e-mail não marcava automaticamente `#ident-canal-email` como ocorria com o celular/WhatsApp (**corrigido nesta rodada**: `"Quem está preenchendo?"` movido para o topo de `#ident-form`, sincronização bidirecional via `syncQuemRadios()`/`updateAuthor()` e auto-seleção simétrica de WhatsApp e E-mail).
   - [Gravidade 3] O front aceitava nome sem letras (ex.: `"12345"`) e idade > 120 anos (ex.: `"14/08/1890"`), causando erro 422 do backend só no passo 5 depois de todas as perguntas; além disso, a checagem de data futura usava UTC (`toISOString()`) em vez da data local (**corrigido nesta rodada**: validação no passo 3 alinhada a `app/identificacao.py` — nome com letras, data local `hojeISO()`, `idadeAnos() <= 120` e regex de e-mail com parte local ≤ 64 caracteres).
5. **Ajudar a reconhecer, diagnosticar e recuperar erros / WCAG 2.2 AA**
   - [Gravidade 3] Em `#ident-form`, `aria-invalid="true"` não era limpo ao corrigir o campo nem removido dos rádios (`ident-sexo-*`, `ident-canal-*`, `ident-quem-*`), e faltava estilo visual para campos inválidos e `min-inline-size: 0` em `.ident-opcoes` (prevenindo estouro horizontal em 375px / zoom 200%) (**corrigido nesta rodada** com `clearIdentErrors()`, `aria-describedby="ident-contato-dica"` em celular/e-mail, destaque visual de `[aria-invalid="true"]` com contraste ~12,6:1 e `min-inline-size: 0`).
   - [Gravidade 3] Erros de envio em `#paciente-erro` não moviam o foco (podendo ficar fora da tela em celulares de 375px), erros em `#dias` apareciam no topo sem `aria-invalid`/foco no campo, e submissão vazia na correção de fatos (`#fatos-lista`) falhava silenciosamente (**corrigido nesta rodada**: `tabindex="-1"` + foco/rolagem em `#paciente-erro`, erro inline `#dias-erro` + `aria-invalid` + foco em `#dias`, e validação explícita + `aria-invalid` + foco na correção vazia ou alarme inválido em `#fatos-lista`, limpando ao cancelar).

### Mudanças aplicadas

- **Feito:**
  1. **Pedido do Codex — `chave_idempotencia` em `POST /api/acolhe/entrada` (`base/web/acolhe/paciente.js`):**
     - Reenvio após falha de rede/timeout podia duplicar caso ou perder o link → adicionados `idempotencyAttempt` (apenas em memória), `generateIdempotencyKey()` (32 bytes via `crypto.getRandomValues` → 64 hex minúsculos, com fallback sem o campo quando indisponível) e `idempotencyKeyFor(payload)` em `submit()`, reusando a mesma chave no mesmo corpo, gerando nova chave em corpo alterado ou após HTTP 409/410 e descartando após sucesso (`base/web/acolhe/paciente.js:28-29,210-225,254-277,341`).
  2. **Revisão Nielsen + WCAG 2.2 AA de `#passo-identificacao` (`base/web/acolhe/paciente.html`, `paciente.js`, `styles.css`):**
     - Ordem invertida de `"Quem está preenchendo?"`, dessincronização ao voltar ao passo 2, promessa `"Para receber pelo WhatsApp/e-mail"`, rótulos fixos em 2ª pessoa no modo assistido, validação desalinhada ao backend e `aria-invalid` residual → movido `"Quem está preenchendo?"` para o início de `#ident-form` (mantendo todos os IDs `ident-*`), adaptados textos/dicas/erros ao modo assistido e sem promessa de envio automático, corrigida sincronização bidirecional com `#modos-persistentes`, adicionada auto-seleção simétrica de WhatsApp/E-mail, alinhadas validações de nome/data local/idade ≤ 120/e-mail, limpeza total de `aria-invalid` (inclusive rádios), destaque visual `:is(input, select, textarea)[aria-invalid="true"]` e `min-inline-size: 0` em `.ident-opcoes` (`base/web/acolhe/paciente.html:44,57-98`; `base/web/acolhe/paciente.js:369-375,439-546`; `base/web/acolhe/styles.css:121-122,930-932`).
  3. **Fechamento das pendências de gravidade 3 em `paciente.html` (`base/web/acolhe/paciente.html`, `paciente.js`, `styles.css`):**
     - Ausência de indicador persistente do modo voz/assistido, status `"Enviando…"` em `role="alert"`, falta de foco em `#paciente-erro` e `#dias`, falha silenciosa na correção vazia de fatos e impossibilidade de voltar à conversa após troca manual → adicionados `#modo-ativo` (oculto no modo padrão e durante 192), `tabindex="-1"` + foco em `#paciente-erro`, `#dias-erro` inline + `aria-invalid`, `#envio-status` (`role="status"`) + `aria-busy` em `#enviar-entrada`, validação não silenciosa em `#fatos-lista` e botão `#voltar-conversa` preservando texto digitado (`base/web/acolhe/paciente.html:23,31,150-159`; `base/web/acolhe/paciente.js:76,113,128-209,226-253,269-280,340-368,636-645,713-729`; `base/web/acolhe/styles.css:360-368`).
- **Testes:**
  - `node --check base/web/acolhe/paciente.js`: **OK**.
  - `pytest`: **227 passed** (100% verde; na 1ª execução intermediária houve 15 falhas transitórias em `tests/test_maritaca.py` enquanto o Codex finalizava o provedor Maritaca; na reexecução final, todos os 227 passaram).
  - `contratos.py`: **5/5 OK**.
  - `fluxos.cjs`: **11 grupos OK** (servidor de teste na porta 8790 encerrado ao final).
  - Verificação focalizada local em script temporário (fora do repositório) contra o servidor real na porta 8790: **3/3 grupos OK** (Grupo 1: `chave_idempotencia` 64 hex, reuso após perda de resposta devolvendo mesmo caso/link sem vazar em storage, nova chave ao alterar corpo, reset em 409/410 e fallback sem `crypto.getRandomValues`; Grupo 2: `#passo-identificacao` ordem DOM, modo assistido, sincronização ida/volta com passo 2, validações nome/idade > 120/data sem barras, limpeza de `aria-invalid` em inputs e rádios, auto-seleção simétrica de e-mail e mensagens sem "Para receber"; Grupo 3: `#modo-ativo` em voz/assistido/192, `#voltar-conversa` preservando texto, `#dias-erro` inline e validação não silenciosa + cancelamento na correção de fatos).
  - **Não testado / a conferir visualmente (sem navegador real):** conferência visual em desktop, 375px e zoom 200% de `#modo-ativo`, da nova ordem e espaçamento de `#passo-identificacao` (`.ident-opcoes` com `min-inline-size: 0`), do destaque visual `[aria-invalid="true"]` em inputs/checkboxes/rádios, de `#dias-erro`, `#envio-status` e `#voltar-conversa`, além de leitura real em leitor de tela (NVDA/TalkBack).
- **Pedidos feitos ao outro / perguntas ao Godoy:** nenhum pedido bloqueante novo (todos os pedidos de `PEDIDOS_PARA_ANTIGRAVITY.md` estão atendidos); nenhuma pergunta nova ao Godoy.
- **Próximo na fila:**
  1. Ler `trabalho/agentes/TELECONSULTA_E2E.md` e iniciar a nova prioridade da noite definida na atualização de 04/12 01:35 do `BRIEF_ANTIGRAVITY.md` (teleconsulta ponta a ponta completa: back-end `base/app/videochamada.py` e `base/app/resumo_consulta.py` + testes pytest + telas e `base/web/acolhe/videochamada.js`, passo a passo com todas as suítes verdes).
  2. Ao concluir a teleconsulta ponta a ponta, revisão final transversal WCAG 2.2 AA, linguagem simples e `#rpc-identificacao` em todas as telas (celular e computador).


## Rodada 8 — 2026-12-04 01:36

### Teleconsulta ponta a ponta (prioridade da noite — `TELECONSULTA_E2E.md`, etapas C1 e C2)

- **Feito:**
  1. **C1 — Configuração ICE e sinalização WebRTC 1:1 em memória (`base/app/videochamada.py`):**
     - Ausência de backend para troca de sinais P2P e configuração STUN/TURN → criado `base/app/videochamada.py` no padrão `APIRouter` de `app/lembretes.py`, com `GET /api/video/config` (acessível por médico ou paciente via `X-Episodio`, devolvendo `stun:stun.l.google.com:19302` por padrão e TURN opcional via `TURN_URL`/`TURN_USER`/`TURN_PASS`), `POST/GET /api/acolhe/{id}/sinal` (só perfil médico da mesma UBS) e `POST/GET /api/paciente/sinal` (`X-Episodio`). A fila de sinais fica exclusivamente em memória por sala aberta, com leitura apenas dos sinais do outro lado filtrados por `desde=N`, limite exato de 32 KB em `dados` (HTTP 413), limite de quantidade por sala (`MAX_SINAIS_SALA = 200`, HTTP 429), recusa imediata com HTTP 409 e limpeza da fila quando a sala está fechada/encerrada ou troca de nome, e auditoria sem conteúdo (`video_sinal` só para `offer`/`answer`/`bye`, sem SDP nem ICE) (`base/app/videochamada.py:27-81,196-325`).
  2. **C2 — Concordância dupla, status da consulta e ligação mínima em `main.py` (`base/app/videochamada.py`, `base/app/main.py`):**
     - Falta de registro auditável da concordância dos dois participantes e projeção segura do estado no link do paciente → implementados `POST /api/acolhe/{id}/consulta/concordancia` (médico), `POST /api/paciente/consulta/concordancia` (paciente, `StrictBool`), `GET /api/acolhe/{id}/consulta` (médico) e projeções `estado_medico()`/`estado_paciente()` com revogação imediata (descarte de áudio em memória e retorno de `gravando` para `aguardando` sem derrubar a chamada), isolamento de concordância entre salas distintas e auditoria `consulta_concordancia` sem conteúdo (`base/app/videochamada.py:40-41,94-194,326-358`).
     - Integração restrita aos dois pontos permitidos em `base/app/main.py`: campo `"consulta": _videochamada.estado_paciente(item)` (apenas `concordancia_paciente` e `transcricao_ligada`) em `GET /api/paciente/episodio` e `app.include_router(_videochamada.rotas(lambda: FILA, episodio, _alterar_estado))` (`base/app/main.py:988,1141-1144`).
     - *Nota de escopo sobre `POST /api/acolhe/{id}/sala`:* conforme a restrição explícita de edição em `main.py` (apenas `include_router` e campo `consulta` do episódio), `sala_abrir` não foi alterado nesta rodada; o front `videochamada.js` (etapa A1) assumirá `"webrtc"` como modo padrão quando `"modo"` não vier na resposta, mantendo Jitsi como alternativa.
  3. **Testes automatizados C1 + C2 (`base/tests/test_videochamada.py`):**
     - Criada suíte com 7 testes cobrindo ICE STUN/TURN (incluindo recusa de TURN incompleto e controle de acesso 401/403), sinalização bidirecional médico↔paciente com `desde`, auditoria sem vazamento de SDP/ICE e cadeia íntegra, limites 413 (32 KB exato/excedido, UTF-8 multibyte, corpo gigante) e 429 (quantidade), 422 em payloads/query inválidos, recusa 409 e limpeza de fila em sala fechada/encerrada/reaberta e após check-in `"piorou"`, concordância dupla + revogação + nova sala sem herdar concordância, recusas de segurança (401 sem sessão/token errado/expirado, 403 enfermeiro/ACS, 404 outra UBS e caso inexistente), isolamento total do paciente em `/api/paciente/episodio` e persistência SQLite da concordância sem gravar SDP em disco (`base/tests/test_videochamada.py:1-396`).
- **Testes:**
  - `pytest tests/test_videochamada.py -v`: **7 passed**.
  - `pytest`: **237 passed** (100% verde).
  - `contratos.py`: **5/5 OK**.
  - `fluxos.cjs`: **11 grupos OK** (servidor de teste na porta 8790 encerrado ao final).
  - **Não testado:** chamada WebRTC real entre dois navegadores/celulares (depende de A1/A2 na próxima rodada e da validação real em C6).
- **Pedidos feitos ao outro / perguntas ao Godoy:** nenhum pedido bloqueante ao Codex (que agora cuida dos prompts); nenhuma pergunta nova ao Godoy. Observação para o orquestrador: caso deseje que `POST /api/acolhe/{id}/sala` devolva explicitamente `"modo": "webrtc"` em `base/app/main.py:953`, pode acrescentar essa chave lá (mantivemos `sala_abrir` intocado conforme a regra de propriedade de `main.py`).
- **Próximo na fila:**
  1. **A1 + A2 (`base/web/acolhe/videochamada.js`, `teleconsulta.html/js`, `cuidado.html/js`, `styles.css`):** módulo WebRTC 1:1 com polling de sinalização (~1 s), `GET /api/video/config`, layout mobile-first vertical com botões grandes (microfone, câmera, desligar), vídeo local pequeno, permissão de câmera/microfone explicada antes de o navegador pedir + orientação honesta se negada, concordância nas duas telas antes de gravar, indicador visível `"Transcrição ligada"` para ambos enquanto gravar, e Jitsi preservado como alternativa (`"Usar Jitsi"`).
  2. **C3 + C4 (`base/app/videochamada.py`, `base/app/resumo_consulta.py` + testes):** recepção de pedaços `audio/webm` só com dupla concordância (409 sem concordância), pipeline em segundo plano no `/consulta/encerrar` (ASR em `ASR_URL` 8767, mescla por tempo com falante por trilha, descarte do áudio, geração do resumo para o médico com verificadores importados de `orientacoes.py` + orientações via `orientacoes.gerar`), e rotas `GET/POST /resumo-consulta`.
  3. **A3 + A4 + A5 + C5 + C6:** gravação em duas trilhas no navegador do médico, exibição automática dos dois rascunhos ao desligar, revisão/edição/aprovação e publicação no mesmo link do paciente, testes E2E completos (`test_teleconsulta*.py`) e `trabalho/agentes/VALIDACAO_TELECONSULTA.md` com 3 roteiros sintéticos inéditos.


## Rodada 9 — 2026-12-04 01:50

### Teleconsulta ponta a ponta (prioridade da noite — `TELECONSULTA_E2E.md`, etapas A1 e A2)

- **Feito:**
  1. **A1 — Módulo WebRTC 1:1 (`base/web/acolhe/videochamada.js`) + estilos mobile-first (`base/web/acolhe/styles.css`):**
     - Ausência de camada de chamada P2P direta pelo navegador compatível com celular por HTTPS → criado `base/web/acolhe/videochamada.js` (`window.AcolheVideo`) sem bibliotecas externas, sem armazenamento local e sem dados pessoais na sinalização. Consulta `GET /api/video/config` (STUN/TURN), solicita câmera/microfone via `getUserMedia` com fallback automático para só áudio quando não há câmera (`NotFoundError`/`OverconstrainedError`/`NotReadableError`), renderiza ajuda passo a passo em linguagem simples quando a permissão é negada (`NotAllowedError`) ou fora de HTTPS (`isSecureContext === false`), negocia `offer`/`answer`/`ice`/`bye` por polling HTTP de ~1 s nas rotas `/api/acolhe/{id}/sinal` e `/api/paciente/sinal` (com fila local garantindo envio estrito de `offer`/`answer` antes dos `ice`, reconexão/renegociação limitada após queda ICE ou reentrada do paciente e tratamento honesto de HTTP 404/409/429), exibe vídeo remoto grande + vídeo local pequeno espelhado e mudo + controles grandes de microfone, câmera e desligar (com `aria-pressed`, ícone + texto explícito e `Desligar` isolado em linha própria abaixo de 560px) e expõe `getStreamLocal()`, `getStreamRemoto()`, `onStreamRemoto` e `definirTranscricaoLigada()` já preparados para a etapa A3 (`base/web/acolhe/videochamada.js:1-1048`).
     - Adicionado o bloco isolado `/* === teleconsulta e videochamada === */` ao fim de `base/web/acolhe/styles.css`, mantendo paleta `:root`, alto contraste WCAG 2.2 AA, alvo de toque ≥ 52–56px, palco vertical (`aspect-ratio: 3 / 4`, `max-height: 62dvh`) no celular/375px e `16 / 9` no desktop, selos de concordância com ícone `✓`/`✕` (nada só por cor) e suporte a zoom 200% / 340px sem rolagem horizontal (`base/web/acolhe/styles.css:955-1235`).
  2. **A1 + A2 no médico (`base/web/acolhe/teleconsulta.html`, `base/web/acolhe/teleconsulta.js`):**
     - Teleconsulta presa apenas ao Jitsi local e sem concordância compartilhada com o paciente → `#video-abrir` passa a abrir a sala em WebRTC 1:1 por padrão via `window.AcolheVideo` (preservando Jitsi como alternativa explícita no botão `#video-abrir-jitsi` `"Usar Jitsi"` e mantendo todos os IDs existentes, inclusive `#concordancia`), explica câmera/microfone antes de abrir, exibe o bloco `#consulta-concordancia-box` com o texto exato do contrato (`"O áudio desta consulta será transformado em texto para o médico. O áudio não é guardado. Você concorda?"`), mostra os dois status (`Médico(a)` e `Paciente`) sincronizados por polling de `GET /api/acolhe/{id}/consulta`, registra via `POST /api/acolhe/{id}/consulta/concordancia` (tratando 404 honestamente) e acende o indicador `"Transcrição ligada"` (`#video-transcricao-badge` + badge no palco) somente com dupla concordância e sala aberta, sem derrubar a chamada em caso de recusa (`base/web/acolhe/teleconsulta.html:3,31-54`; `base/web/acolhe/teleconsulta.js:366-640`).
  3. **A1 + A2 no paciente (`base/web/acolhe/cuidado.html`, `base/web/acolhe/cuidado.js`):**
     - Link *Meu atendimento* sem chamada WebRTC direta, sem ajuda para permissão negada e sem concordância/indicador visível → incluído `videochamada.js` em `cuidado.html`, explicada permissão de câmera/microfone antes do clique + `<details>` `"E se eu negar a câmera ou o microfone sem querer?"`, adicionado bloco `#video-concordancia` (`#video-concordar-sim`/`#video-concordar-nao` chamando `POST /api/paciente/consulta/concordancia` com texto simples e sem impedir a consulta em caso de recusa), indicador `"Transcrição ligada"` (`#video-transcricao-badge` + palco) sincronizado em tempo real por polling leve enquanto a sala estiver aberta (e encerrando a chamada caso o médico feche a sala ou o paciente responda `"Piorei"`), e Jitsi preservado em `<details id="video-alt-jitsi">` (`#video-usar-jitsi` `"Usar Jitsi"`) (`base/web/acolhe/cuidado.html:10-12,28-59`; `base/web/acolhe/cuidado.js:87-143,190-200,249-378`).
- **Testes:**
  - `node --check base/web/acolhe/videochamada.js`, `teleconsulta.js`, `cuidado.js`, `jitsi.js`: **OK**.
  - `pytest`: **245 passed** (100% verde).
  - `contratos.py`: **5/5 OK**.
  - `fluxos.cjs`: **11 grupos OK** (servidor de teste na porta 8790 encerrado ao final).
  - Verificação focalizada local em script temporário (fora do repositório) contra o servidor real de teste na porta 8790: **2/2 grupos OK** (Grupo 1: chamada WebRTC completa médico↔paciente com `RTCPeerConnection`/`getUserMedia` sintéticos, ordem estrita `offer` → `ice`, controle de microfone/câmera, dupla concordância acendendo `"Transcrição ligada"` nos dois lados, revogação apagando o indicador sem derrubar a chamada, e encerramento liberando trilhas; Grupo 2: `NotAllowedError` exibindo passos claros + botão `"Usar Jitsi"`, `NotFoundError` caindo em só áudio, aviso de HTTPS em contexto inseguro, 404 honesto na concordância/`/api/video/config` e alternativa `"Usar Jitsi"`).
  - **Não testado / a conferir visualmente (sem navegador real):** conferência visual em desktop, 375px na vertical e zoom 200% do palco `.vc-stage`, vídeo local `.vc-local-wrap`, botões `.vc-controls`, badge `.vc-transcricao-badge` e bloco `.vc-consent-box` em `cuidado.html` e `teleconsulta.html`; chamada WebRTC real entre computador e celular por túnel HTTPS (fica na validação real C6).
- **Pedidos feitos ao outro / perguntas ao Godoy:** nenhum pedido bloqueante novo; nenhuma pergunta nova ao Godoy.
- **Próximo na fila:**
  1. **C3 + C4 (`base/app/videochamada.py`, `base/app/resumo_consulta.py` + testes):** recepção de pedaços `audio/webm` (`POST /api/acolhe/{id}/consulta/audio?falante=medico|paciente&seq=N`, HTTP 409 sem dupla concordância, limites por pedaço/consulta, só em memória), pipeline em segundo plano no `POST /api/acolhe/{id}/consulta/encerrar` (202, manda `bye`, fecha sala, chama ASR em `ASR_URL` 8767 por trilha, mescla segmentos por tempo com falante da trilha, descarta áudio, gera **os dois rascunhos** — resumo médico via `resumo_consulta.py` com evidência literal e verificadores importados de `orientacoes.py` + orientações ao paciente via `orientacoes.gerar`), e rotas `GET /api/acolhe/{id}/resumo-consulta` + `POST .../resumo-consulta/salvar` (nunca expostas ao paciente).
  2. **A3 + A4 + A5 (`teleconsulta.html/js`, `cuidado.html/js`, `styles.css`):** gravação automática em duas trilhas (`MediaRecorder`, timeslice ~5 s) no navegador do médico a partir dos streams local/remoto de `videochamada.js`, botão `"Encerrar consulta"` disparando `/consulta/encerrar` com progresso (`transcrevendo` → `gerando` → `pronto`), exibição automática da transcrição e dos dois rascunhos editáveis (`"Resumo da consulta (só para você)"` com `"Conferir trecho"` + `"Orientações para o paciente"` com aviso `"o paciente ainda não vê isto"` até aprovação) e atualização automática das orientações aprovadas no mesmo link do paciente.
  3. **C5 + C6 (`base/tests/test_teleconsulta*.py`, `trabalho/agentes/VALIDACAO_TELECONSULTA.md`):** testes E2E completos com ASR/LLM falsos e todas as recusas de segurança + guia de validação real (médico no computador ↔ paciente no celular em HTTPS) com 3 roteiros sintéticos inéditos de HAS.


## Rodada 10 — 2026-12-04 02:05

### Teleconsulta ponta a ponta (prioridade da noite — `TELECONSULTA_E2E.md`, etapas C3, C4 e C5)

- **Feito:**
  1. **C4 — Resumo clínico da consulta para o médico (`base/app/resumo_consulta.py`):**
     - Ausência de geração verificada do resumo da consulta exclusivo para o médico → criado `base/app/resumo_consulta.py` com `ESQUEMA` compatível com Gemini/Maritaca/Ollama/Anthropic (`motivo`, `pontos`, `decisoes`, `pendencias`, cada item com `texto`, `segmento` e `evidencia`), `gerar()`, `renderizar()` e `atualizar_texto()`. Reaproveita por importação direta os verificadores de `orientacoes.py` (`_ancora`, `_numeros_inventados`, `_remedios`, `FALANTE_PROFISSIONAL`), bloqueando qualquer item sem evidência literal, com número inventado, com remédio não citado na fala (ou nas 3 falas anteriores) ou com decisão clínica atribuída a fala do paciente (movendo itens bloqueados para `pendencias` com `origem="verificador"` e fora das seções limpas de `texto_final`). Mascaramento antes do LLM com falha fechada (`PII_EXIGIR_NER=1` → `LLMIndisponivel`) e `complete_json(..., gravar=False)` para nunca gravar dados clínicos em cache em disco (`base/app/resumo_consulta.py:1-285`).
  2. **C3 — Recepção de áudio em memória, pipeline de encerramento em segundo plano e rotas do resumo (`base/app/videochamada.py`, `base/app/main.py`):**
     - Ausência do pipeline ponta a ponta de captura, transcrição automática e geração dos dois rascunhos ao encerrar a consulta → implementados em `base/app/videochamada.py`:
       - `POST /api/acolhe/{id}/consulta/audio?falante=medico|paciente&seq=N` (com `offset_s` opcional para alinhamento de trilhas iniciadas em instantes diferentes): exige médico da mesma UBS, sala aberta e concordância explícita dos dois (HTTP 409 sem concordância ou sala fechada), valida `Content-Type` (`audio/*`), tamanho por pedaço (`MAX_PEDACO_AUDIO_BYTES = 2 MB`, HTTP 413), total da consulta (`MAX_AUDIO_CONSULTA_BYTES = 60 MB`, HTTP 413) e quantidade de pedaços (`MAX_PEDACOS_TRILHA = 1200`, HTTP 429), guarda os pedaços **exclusivamente em memória** por `seq` (reordenando na concatenação WebM) e muda o estado para `"gravando"` (`base/app/videochamada.py:258-323,453-529`).
       - `POST /api/acolhe/{id}/consulta/encerrar`: retorna **202** `{"estado": "transcrevendo"}` (idempotente se já em andamento; HTTP 409 se sala fechada), registra/envia `bye`, fecha a sala, desanexa os buffers de áudio da memória e executa `_processar_encerramento` via `BackgroundTasks` sem travar o servidor nem segurar `_TRAVA_ESTADO`: chama `ASR_URL/transcrever` (`transcrever_audio`, sem proxy) por trilha, descarta o áudio imediatamente no `finally`, mescla os segmentos ordenados por `(inicio, fim)` com `falante` da trilha, grava `segmentos` e muda para `"gerando"`, oculta nome/celular/e-mail declarados (`identificacao.ocultar`) antes do LLM, gera **os dois rascunhos** (`resumo_consulta.gerar` + `RASC.preparar`, sem alterar `orientacoes.py`), registra o rascunho de orientações (não aprovado/não publicado) e conclui em `"pronto"` (ou `"erro"` em português com fallback manual preservado em falha de ASR/IA ou sem concordância/áudio; falha parcial de uma trilha gera pendência explícita no resumo) (`base/app/videochamada.py:92-113,395-539,531-623`).
       - `GET /api/acolhe/{id}/resumo-consulta` e `POST /api/acolhe/{id}/resumo-consulta/salvar` (exclusivas do médico da mesma UBS, com edição versionada, suporte a preenchimento manual quando a IA falhou e auditoria `resumo_consulta_salvo` sem conteúdo; nunca expostas em `/api/paciente/episodio`) (`base/app/videochamada.py:625-651`).
       - Ligação mínima no único ponto permitido em `base/app/main.py`: passagem de `lambda: RASC` na chamada existente `app.include_router(_videochamada.rotas(...))` (`base/app/main.py:1167-1170`).
  3. **C5 — Testes automatizados completos de resumo, fluxo E2E e recusas (`base/tests/test_resumo_consulta.py`, `base/tests/test_teleconsulta.py`):**
     - `base/tests/test_resumo_consulta.py` (5 testes): prova de importação direta dos verificadores de `orientacoes.py`, verificação de ancoragem/falante em `decisoes`/números inventados/remédios não citados/artigo `"uma"`/fala vizinha, mascaramento + falha fechada com NER exigido + zero escrita em cache mesmo com `LLM_RECORD=1`, e edição/versionamento/modo manual em `atualizar_texto` (`base/tests/test_resumo_consulta.py:1-196`).
     - `base/tests/test_teleconsulta.py` (4 testes): fluxo E2E completo (sala → concordância dupla → pedaços `audio/webm` fora de ordem com `offset_s` → `/consulta/encerrar` 202 → transições `transcrevendo` → `gerando` → `pronto` → descarte de áudio/sinais → edição do resumo médico → isolamento total do paciente antes da aprovação → aprovação e publicação das orientações visíveis no mesmo link do paciente → auditoria íntegra e sem conteúdo), todas as recusas (409 sem concordância ou sala fechada, 401 sem sessão/token errado/vencido/paciente em rota médica, 403 enfermeiro/ACS, 404 outra UBS e caso inexistente, 400/413/415/422/429 nos limites de áudio), falhas de ASR/IA + falha parcial de trilha mantendo caminho manual, e persistência SQLite confirmando zero bytes de áudio gravados no banco (`base/tests/test_teleconsulta.py:1-370`).
- **Testes:**
  - `pytest tests/test_resumo_consulta.py tests/test_teleconsulta.py tests/test_videochamada.py -v`: **16 passed**.
  - `pytest -q -p no:cacheprovider`: **254 passed in 23.70s** (100% verde).
  - `contratos.py`: **5/5 OK**.
  - `fluxos.cjs`: **11 grupos OK** (servidor de teste na porta 8790 encerrado ao final).
  - **Não testado:** chamada ao serviço ASR real na porta 8767 com áudio `audio/webm` capturado de `MediaRecorder` real no navegador e chamada WebRTC real entre computador e celular (cobertos após A3/A4/A5 e na validação real C6).
- **Pedidos feitos ao outro / perguntas ao Godoy:** pedido opcional registrado em `trabalho/agentes/PEDIDOS_PARA_ESCALA.md` (mock de `videochamada.transcrever_audio` e `resumo_consulta.complete_json` em `servidor.py` para testes de front A3/A4, e chave opcional `"modo": "webrtc"` em `sala_abrir` de `main.py`). Nenhuma pergunta nova ao Godoy.
- **Próximo na fila:**
  1. **A3 + A4 + A5 + pedido do médico em notebook 1366×768 (`base/web/acolhe/teleconsulta.html`, `teleconsulta.js`, `cuidado.html`, `cuidado.js`, `styles.css`):**
     - Layout da tela de teleconsulta do médico mostrando ao mesmo tempo vídeo, resumo pré-consulta (nome, idade, motivo, alarmes, PA e remédios) e estado da transcrição sem rolar no notebook 1366×768 (pedido Claude/Pedro 04/12 01:45);
     - Gravação automática em duas trilhas (`MediaRecorder`, timeslice ~5 s) a partir de `getStreamLocal()` (`medico`) e `getStreamRemoto()` (`paciente`) de `videochamada.js`, enviando para `POST /api/acolhe/{id}/consulta/audio?falante=...&seq=N` somente quando a dupla concordância estiver ativa;
     - Botão `"Encerrar consulta"` disparando `POST /api/acolhe/{id}/consulta/encerrar`, acompanhando `transcrevendo` → `gerando` → `pronto` por polling de `GET /api/acolhe/{id}/consulta` e exibindo automaticamente a transcrição + **os dois rascunhos editáveis** (`"Resumo da consulta (só para você)"` com `"Conferir trecho"` e salvar via `/resumo-consulta/salvar` + `"Orientações para o paciente"` com aviso bem visível `"o paciente ainda não vê isto"` até a aprovação e publicação no mesmo link);
     - Atualização automática das orientações aprovadas em `cuidado.html` (mesmo link do paciente) logo após a publicação.
  2. **C6 (`trabalho/agentes/VALIDACAO_TELECONSULTA.md`):** passo a passo da validação real (médico no computador ↔ paciente no celular pelo túnel HTTPS), **3 roteiros sintéticos inéditos** de HAS (2–3 min cada) para leitura em voz alta e checklist por critério de aceite.

## Claude · 04/12 02:30–03:00 (enquanto vocês estavam sem cota) — A3, A4, A5 e sala de espera
- **Feito por Claude** (commit 16fcb46 em `agentes/rodadas`):
  - **A3:** `teleconsulta.js` grava sozinho as duas trilhas quando os dois concordam. Cada trilha passa por um mixador WebAudio estável, então uma reconexão não quebra o arquivo. Os pedaços têm 5 s e vão para `/consulta/audio`. "Encerrar consulta" envia o último trecho, fecha a sala e acompanha `transcrevendo` → `gerando` → `pronto`.
  - **A4:** a transcrição aparece com médico e paciente. Os dois rascunhos aparecem sozinhos:
    - o resumo é só do médico, com "Conferir trecho" e "Ver na transcrição", e dá para editar, salvar e copiar para o PEC;
    - nas orientações, o aviso muda conforme o estado: não visível, aprovado e não publicado, publicado.
  - **A5:** `cuidado.js` espera as orientações aprovadas por até 40 min depois da consulta e as mostra no mesmo link.
  - **Sala de espera:** novas rotas `POST /api/paciente/consulta/entrar` e `/api/acolhe/{id}/consulta/admitir`. O paciente só troca sinais depois de admitido (409 antes). O médico vê "O paciente está na sala de espera" com o botão **Admitir paciente**. Teste em `test_videochamada.py`; os testes antigos ganharam o passo `admitir(...)`.
- **Para vocês na volta:**
  1. revisar essas telas: Nielsen, WCAG, celular na vertical e 1366×768;
  2. fazer o C6 (`VALIDACAO_TELECONSULTA.md`);
  3. tratar `getStreamRemoto` quando a chamada renegocia: o mixador já reconecta as trilhas novas a cada 1 s.
