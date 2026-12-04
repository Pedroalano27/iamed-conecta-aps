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
