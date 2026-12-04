**Rodada 7 (Usabilidade)** concluída e registrada em [LOG_USABILIDADE.md](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/trabalho/agentes/LOG_USABILIDADE.md). Nenhum pedido novo pendente em [PEDIDOS_PARA_USABILIDADE.md](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/trabalho/agentes/PEDIDOS_PARA_USABILIDADE.md).

### 3 melhorias feitas
1. **Integração de novos avisos, auditoria completa e filtros rápidos da equipe** ([fila.html](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/fila.html#L14), [app.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/app.js#L49-L54), [styles.css](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/styles.css#L562)):
   - Exibição e busca do novo `aviso_fora_da_linha` na fila (`queueRow`/`matchesSearch`), tag no resumo pré-consulta (`renderPreConsulta`) e título específico em `warningsHTML`.
   - Rótulos humanos em `auditLabels` para `exportacao_fhir`, `sala_espera_entrou` e `paciente_admitido`.
   - Botão `#fila-limpar-filtros` na barra da fila quando há filtro ativo (mesmo com resultados), estado vazio padronizado com `.button.secondary`, hierarquia `<h5>` dentro dos grupos `<h4>` em `#campos-extraidos` e limpeza automática de erro antigo em `#reclassificar-mensagem` ao editar/trocar seleção.
2. **Foco estável pós-ação (WCAG 2.4.3 / 2.4.7) nas telas da equipe e início** ([index.html](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/index.html#L36-L41), [painel.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/painel.js#L118-L165), [app.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/app.js#L873-L931), [styles.css](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/styles.css#L687)):
   - Restauração de foco após ações assíncronas com desabilitação temporária (`#caso-copiar-pec`, `#reclassificar-mensagem`, `#atualizar-auditoria`, `#atualizar-acompanhamento`, `[data-send-reminder]`, `[data-checkin]` sem recarga, `#painel-atualizar` e `#demo-ir-fila`/`#demo-mensagem`), sem roubar foco em atualizações automáticas.
   - Nota `#demo-ubs-nota` em `index.html` quando há sessão de equipe ativa e `min-width: 0` em `.data-list dt, .data-list dd`.
3. **Acessibilidade WCAG 2.2 AA e celular 375px no fluxo do paciente** ([paciente.html](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/paciente.html#L112), [paciente.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/paciente.js#L40-L80), [styles.css](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/styles.css#L414-L487)):
   - Sincronização de `aria-pressed`, `aria-label` e `title` ao alternar leitura/pausa em `#ouvir-pergunta` e `.chat-ouvir` (WCAG 2.5.3 / 4.1.2).
   - `turno()` só foca `#conversa-texto` se o usuário não tiver movido o foco para fora da conversa (ex.: `#pa`, `#dias`, `#modos-persistentes`); `Escape` fecha `#modos-persistentes` (fora do passo 2) e `#ajuda-pergunta`; `aria-expanded` e restauração de foco em `#fatos-lista`; `aria-busy` e texto `"Carregando perguntas…"` em `#iniciar-perguntas`.
   - Formatação suave `formatarCelular()` no `blur` de `#ident-celular`, `flex: 1 1 12rem` em `.question-heading h2` e marcadores `✓` / `(marcada)` independentes de cor nos botões pressionados.

### Testes
- `pytest`: **295 passed** (29.99s)
- `contratos.py`: **5/5 OK**
- `fluxos.cjs` (porta 8810, servidor encerrado no fim): **12 grupos de testes aprovados**
- `node --check`: `app.js`, `paciente.js` e `painel.js` OK
- Verificação adicional da Rodada 7 (`test_rodada7.cjs`, fora do repositório, na porta 8810): **3/3 grupos aprovados**
- Conferência visual real em 375px / zoom 200%, leitor de tela (NVDA/TalkBack) e áudio real continuam manuais (registrado no log). O bloco `/* === teleconsulta e videochamada === */` em [styles.css](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/styles.css#L1029) não foi tocado.
