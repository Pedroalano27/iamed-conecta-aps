Concluí a **Rodada 10** de usabilidade e acessibilidade (WCAG 2.2 AA / heurísticas de Nielsen) e registrei o detalhamento em [LOG_USABILIDADE.md](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/trabalho/agentes/LOG_USABILIDADE.md). Todos os pedidos em [PEDIDOS_PARA_USABILIDADE.md](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/trabalho/agentes/PEDIDOS_PARA_USABILIDADE.md) seguem atendidos e preservados.

### Resumo das 3 melhorias entregues

1. **Segurança e recuperação em HTTP 429, celular `0+DDD` e foco no fluxo do paciente** ([app.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/app.js#L840-L870), [paciente.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/paciente.js#L476-L565)):
   - `apiOnce()` passou a preservar `error.ligar_192` e o cabeçalho `Retry-After` (trocando `"aguarde um pouco"` pelo tempo concreto em segundos quando não for emergência). Em `submit()`, um HTTP 429 com `ligar_192: true` aciona `emergency(false)` (exibindo o cartão vermelho **Ligue 192 agora**, `tel:192` e foco em `#emergencia-titulo`); em `"Não entendi"` (`ajuda()`), o erro 429 informa o tempo de espera mantendo a orientação de tocar em **"Não sei"**.
   - Adicionada `normalizarDigitosCelular()` em `formatarCelular()` e `lerIdentificacao()` para aceitar celulares com `0` antes do DDD (`062 99876-5432` e `+55 062 99876-5432`), sincronia automática de `"Você"` ↔ `"Você (ajudando)"` em `#conversa-log` ao trocar modo, foco preservado em `#conversa-log` ao clicar em chips de resposta rápida, e `aria-busy` + restauração de foco em falhas de `#barreira`.

2. **Revisão do caso (`caso.html`): histórico completo, toggle de evidência e popover WCAG 1.4.13** ([app.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/app.js#L18-L29), [app.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/app.js#L1303-L1391), [styles.css](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/styles.css#L990-L1011)):
   - Adicionado `roleLabel()` (`Enfermagem`, `Médico(a)`, `ACS`, `Familiar/acompanhante`) no resumo pré-consulta e em `historyHTML()`, exibindo data/hora (`quando`), detalhe do check-in (`detalhe`) e autoria no histórico, além de trocar o fallback `"Critério de triagem"` por `"Critério de prioridade"`.
   - Clicar novamente num botão `[data-evidence-index]` ativo (`aria-pressed="true"`) limpa o destaque no relato mascarado; reset do `placeholder` de `#justificativa` após reclassificar; foco restaurado em `#caso-selecionado` ao recuperar lista via retry de `selectCase()`; e remoção do vão de `.1rem` em `.rpc-ev-trigger:hover::after` (`top: 100%`), sem tocar no bloco de teleconsulta.

3. **Fila, Acompanhamento e modal de login** ([acompanhamento.html](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/acompanhamento.html#L56-L58), [app.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/app.js#L1135-L1208), [app.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/app.js#L1731-L1785)):
   - Em `fila.html`, `load()` retorna sucesso/falha para que `[data-retry-queue]` só mova foco para a fila quando a tentativa funcionar, mantendo o foco em `#fila-mensagem` quando falhar novamente.
   - Em `acompanhamento.html`, o horário da auditoria foi separado em `#auditoria-atualizada` para que atualizações em segundo plano pós-check-in/lembrete não interrompam o `aria-live` de confirmação; no modal `entrar()`, trocar UBS ou perfil limpa o erro anterior de PIN.

### Testes
- `pytest`: **308 passed** (28.52s)
- `contratos.py`: **5/5 OK**
- `fluxos.cjs` (porta 8810, servidor encerrado): **12 grupos OK**
- `node --check`: `paciente.js`, `app.js` e `painel.js` **OK**
- Script temporário local (`test_rodada10.cjs`, fora do repositório, porta 8810): **3/3 grupos OK**
- *Não testado (sem navegador real):* conferência visual em 375px/desktop/zoom 200%, leitura real em NVDA/TalkBack e áudio real.
