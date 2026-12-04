Rodada 3 concluída com todas as suítes verdes e registrada em [LOG_ANTIGRAVITY.md](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/trabalho/agentes/LOG_ANTIGRAVITY.md).

### Melhorias aplicadas
1. **Pedido do Codex atendido + mensagens de erro contextuais em `apiOnce()` ([app.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/app.js#L215-L241)):**
   - Passou a usar `data.mensagem` (quando string não vazia) depois de `detail.mensagem` e `detail` string, antes da mensagem genérica por status, preservando mensagens de validação 422 em português (como o limite de 12.000 caracteres do relato).
   - Diferenciou mensagens de 404, fallback e timeout (`AbortError`) nas telas do paciente (`patientPage`), removendo referências à fila da equipe.
2. **Avaliação heurística de Nielsen + WCAG 2.2 AA da Tela 3 ([index.html](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/index.html#L14-L43), [app.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/app.js#L266-L315), [styles.css](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/styles.css#L233-L295)):**
   - Reescrito subtítulo em linguagem simples (nível 5º ano) indicando público-alvo e possibilidade de resposta com familiar/agente de saúde, adicionado aviso com link direto `tel:192` (`.home-emergency`, alvo ≥ 44px) e descrições claras nas portas "Sou paciente" e "Sou da equipe".
   - Adicionado atalho condicional `#atalho-cuidado` para abrir `cuidado.html` quando já há atendimento salvo em `localStorage` (sem expor nada no modo assistido).
   - Rotulada a seção inferior como "Área de teste: casos de demonstração", adicionado estado de carregamento (`aria-busy` + rótulo) em `#carregar-demo`, botão direto `#demo-ir-fila` após criação, destaque de erro parcial e links `.demo-results a` com `min-height: 44px`.
3. **Saída segura no login da equipe (`entrar()`), cabeçalho (`header()`) e `<dialog>` ([app.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/app.js#L139-L186), [app.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/app.js#L244-L264), [styles.css](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/styles.css#L640-L657)):**
   - Adicionado link **"Voltar para o início"** (`href="index.html"`) no modal de login (que bloqueia `Esc` e antes prendia quem clicava em "Sou da equipe" por engano), `aria-modal="true"`, `aria-describedby`, validação de PIN vazio, trava de envio ("Entrando…") e limpeza + retorno de foco ao `#login-pin` em erro.
   - Adicionado `aria-current="page"` no link da marca na tela inicial (preservando o link `Painel` incluído pelo orquestrador), trava em `#sair` durante logout e `overflow: auto` em `dialog` para zoom 200%.

### Testes executados
- `pytest`: **145 passed** (14.73s)
- `contratos.py`: **5/5 OK**
- `fluxos.cjs` (porta 8790, servidor encerrado ao final): **10 grupos de testes de handlers aprovados**
- `node --check base/web/acolhe/app.js`: **OK**
- Verificação unitária local (fora do repositório) para `apiOnce`, `#atalho-cuidado`, `initDemo` e `entrar()`: **4/4 OK**
- **A conferir visualmente (sem navegador real):** layout em 375px e zoom 200% em `index.html` e no modal `.login-dialog`, e leitura em leitor de tela real (NVDA/TalkBack).
