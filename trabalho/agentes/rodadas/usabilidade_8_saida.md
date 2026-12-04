Aguardando a conclusão dos testes focados da Rodada 8.
Rodada 8 concluída e registrada em [LOG_USABILIDADE.md](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/trabalho/agentes/LOG_USABILIDADE.md). Todos os pedidos em [PEDIDOS_PARA_USABILIDADE.md](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/trabalho/agentes/PEDIDOS_PARA_USABILIDADE.md) já estavam atendidos (01:45 na Rodada 2 e 05:06 na Rodada 7, reconferido).

### Melhorias aplicadas
1. **Fluxo do paciente ([paciente.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/paciente.js), [styles.css](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/styles.css)):**
   - Ocultação e bloqueio de `#form-entrada` durante `#conversa-confirmar` (impedindo pular a confirmação fixa de sinal de alarme na conversa guiada, mantendo o 192 síncrono e o pedido humano).
   - Preservação de `barreiraSalva` ao cancelar `"Alterar motivo"`, com `aria-pressed="true"` + marcador `✓` no motivo selecionado, fechamento por `Escape`, restauração de foco em `#barreira-alterar` e guarda defensiva em `lead`.
   - Eliminação de caixa vermelha duplicada em `#passo-identificacao` (`#ident-erro` preservado via `.feedback.sr-only` com `role="alert"` quando o erro inline `[data-field-error]` está ativo), adaptação de `#ident-canal-legenda` no modo assistido, `abrirIdentificacao()` em `#voltar-pergunta`, e toggle + `Escape` no formulário de correção de `#fatos-lista`.
2. **Fila e revisão do caso ([app.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/app.js), [styles.css](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/styles.css)):**
   - Preservação de foco nos botões de `#fila-resumo` (`lastSummaryMarkup` + restauração em `[data-filter-priority]`) ao filtrar e no `auto-refresh` de 10 s, anúncio de filtro em `#fila-mensagem` apenas em ações do usuário e limpeza de `?prioridade=` via `history.replaceState`.
   - Correção de contraste WCAG AA em `button.stat.no_dia[aria-pressed="true"]::after` (`--priority-ink`, de 3,96:1 para **9,34:1**) e destaque de alto contraste em `.source-text mark.active` (**9,92:1**).
   - Título dinâmico da aba (`document.title`) e atualização de `current.status = "revisado"` após reclassificação em `caso.html`, além de carregamento/`aria-busy` em `selectCase()` sem apagar erro 404.
3. **Acompanhamento, login multi-UBS e Painel da UBS ([acompanhamento.html](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/acompanhamento.html), [painel.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/painel.js), [app.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/app.js), [styles.css](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/styles.css)):**
   - Adição de `#acompanhar-limpar-filtros` e `#acompanhar-atualizada` (removendo anúncios `aria-live` a cada tecla na busca), selo/busca `aviso_fora_da_linha`, `aria-pressed` + `✓` + `aria-busy` nos botões de check-in, e prefixo curto de 12 caracteres nos hashes da auditoria (hash completo preservado em `title` e `<details>`).
   - Pré-seleção da UBS ativa ao trocar de perfil em `entrar()`, limpeza da sessão vencida no HTTP 401/403, fallback de tabela vazia em `#painel-espera` e padding compacto de `.painel-tabela` em `≤ 480px`.

### Testes executados
- `pytest`: **301 passed** (31.69s)
- `contratos.py`: **OK (5/5)**
- `fluxos.cjs` (porta 8810, servidor encerrado ao final): **12 grupos aprovados**
- `node --check`: `app.js`, `paciente.js` e `painel.js` **OK**
- Verificação focada da rodada (`test_rodada8.cjs`, fora do repositório, contra servidor real em 8810): **3/3 grupos OK**
- **A conferir visualmente (sem navegador real):** conferência em 375px, desktop e zoom 200% das mudanças visuais/contrastes, leitura real em NVDA/TalkBack e reprodução real de áudio.
