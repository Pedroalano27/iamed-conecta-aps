Rodada 9 concluída com 3 grupos de melhorias de usabilidade e acessibilidade (WCAG 2.2 AA), todas as suítes verdes e log atualizado em [LOG_USABILIDADE.md](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/trabalho/agentes/LOG_USABILIDADE.md).

### Resumo das melhorias
1. **Fluxo do paciente ([paciente.html](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/paciente.html), [paciente.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/paciente.js), [styles.css](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/styles.css)):**
   - Separado visualmente o atalho opcional `"Pedir atendimento humano"` com `#humano-dica` (`.human-shortcut-note`) sincronizado com `#humano.hidden`, e adaptado `#autor-instrucao` no Passo 2 entre responder sozinho e responder com ajuda desde a inicialização.
   - Corrigido áudio "fantasma" na conversa guiada chamando `stopSpeech()` em `renderChat()` quando `.chat-ouvir` está ativo, indicado `"Você (ajudando)"` nas bolhas do modo assistido, inicializado `aria-pressed="false"` em `#ouvir-final` e aparado espaços em `formatarNascimento()`.
2. **Revisão do caso ([caso.html](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/caso.html), [app.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/app.js), [styles.css](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/styles.css)):**
   - Removido anúncio duplo em `aria-live` ao clicar em `[data-evidence-index]` (mantendo apenas `#relato-destaque-status`), adicionado estado `aria-pressed` com marcador `✓` nos botões de trecho e trocada a instrução dependente de layout (`"ao lado"`) para `"nos campos extraídos"` (WCAG 1.3.3).
   - Clarificado o cartão de reclassificação para o perfil **ACS**: em casos `Imediato`, desabilita `#justificativa` e explica que já está na prioridade máxima; nos demais casos, exibe `"(opcional ao elevar)"`.
   - Ancorado o popover de evidência em `.rpc-ev { position: relative; }` com `pointer-events: auto` (WCAG 1.4.13), mantendo o bloco `/* === teleconsulta e videochamada === */` em [styles.css](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/styles.css#L1046) intacto.
3. **Fila e Acompanhamento ([app.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/app.js)):**
   - Adicionado anúncio acessível debounced (500 ms + Enter/`search`, sem `"Atualizado às"`) na busca de `fila.html` e `acompanhamento.html`, e restauração de foco após retry (`[data-retry-queue]`).
   - Preservados os rascunhos digitados em `"Detalhe do retorno"` (`draftDetails` / `data-detail-case`) ao filtrar ou re-renderizar `acompanhamento.html`, com limpeza automática após salvar o check-in.

### Testes
- `pytest`: **307 passed** (31,50 s)
- `contratos.py`: **5/5 OK**
- `fluxos.cjs` (porta 8810, servidor encerrado): **12 grupos OK**
- Verificação dedicada da Rodada 9 (`test_rodada9.cjs` fora do repositório, porta 8810): **3/3 grupos OK**
- `node --check` em `paciente.js`, `app.js` e `painel.js`: **OK**
- *Manual / não testado (sem navegador real):* conferência visual em 375 px, desktop e zoom 200%, leitura em NVDA/TalkBack e reprodução de áudio real (registrado no log).
