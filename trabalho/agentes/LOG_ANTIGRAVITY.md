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
