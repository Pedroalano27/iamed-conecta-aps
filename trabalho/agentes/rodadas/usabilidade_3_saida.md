**Rodada 3 concluída** e registrada em [LOG_USABILIDADE.md](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/trabalho/agentes/LOG_USABILIDADE.md#L74-L108) (nenhum pedido novo pendente em [PEDIDOS_PARA_USABILIDADE.md](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/trabalho/agentes/PEDIDOS_PARA_USABILIDADE.md)).

### Melhorias aplicadas
1. **Avaliação heurística de Nielsen (gravidade 0–4) + WCAG 2.2 AA do Painel da UBS** ([painel.html](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/painel.html), [painel.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/painel.js), [app.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/app.js#L1598), [styles.css](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/styles.css#L845-L877)):
   - **Proteção de perfil ACS (Gravidade 4):** verifica `sessaoAtual()?.perfil === "acs"` antes de chamar `/api/painel`, evitando HTTP 403 e perda de sessão; exibe aviso claro com **Voltar para a fila** e **Entrar como enfermagem ou médico(a)**.
   - **Estados de carregamento, vazio e erro (Gravidade 3):** oculta `#painel-conteudo` até a primeira carga, adiciona `#painel-estado` (estado vazio acionável com links para início/novo acolhimento, erro inicial com **Tentar novamente**), preserva os números anteriores em falha posterior com foco em `#painel-mensagem`, adiciona trava de concorrência + `aria-busy`, valida datas (sem `"Invalid Date"`) e exibe a UBS ativa.
   - **WCAG 2.2 AA e linguagem clínica (Gravidade 3):** tags textuais `.painel-tag` (`Alerta` / `Atenção`, contraste ≥ 7,0:1), lista acessível `.painel-breakdown` para check-ins (substituindo `"2 · 1 · 0"`), links diretos `fila.html?prioridade=<p>` na tabela `#painel-espera` (alvo ≥ 44px), `minmax(min(13rem, 100%), 1fr)` sem overflow em 375px/zoom 200%, `"✓ Íntegra"`/`"! Alterada"` e remoção de `"tocados"`/`"com hash"`.

2. **Eficiência em 5 segundos na Fila de acolhimento** ([fila.html](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/fila.html#L8-L19), [app.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/app.js#L888-L1055), [styles.css](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/styles.css#L551-L579)):
   - Busca rápida `#filtro-busca` (insensível a acentos/maiúsculas por nome, `#id`, motivo, local ou barreira), filtro `#filtro-aguardando` (**Só aguardando revisão**), leitura de `?prioridade=` na URL e botão **Limpar filtros** sem reload.
   - Separação visual do nome em `<strong>` e metadados em `.queue-person-meta` (idade · sexo · `#id`), selo **Menor de 18 anos** quando `idade < 18`, contagem de casos aguardando revisão em `#fila-atualizada` e indicador `✓` nos botões ativos de `#fila-resumo`.

3. **Consistência transversal da equipe e auditoria** ([app.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/app.js#L50-L58), [acompanhamento.html](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/acompanhamento.html#L20-L39)):
   - Adicionados em `auditLabels` os 9 eventos novos de videochamada/teleconsulta; padronizado o botão **Atualizar agora** em todas as telas da equipe; adicionados `tabindex="-1"` e foco em erros manuais; clarificado o rótulo de integridade da auditoria e do seletor de caso.

### Testes executados
- `pytest`: **254 passed** (`27.17s`)
- `contratos.py`: **5/5 OK**
- `fluxos.cjs` (porta `8810`, servidor encerrado): **11 grupos OK**
- `node --check`: `app.js` e `painel.js` **OK**
- Verificação focalizada contra o servidor real na porta `8810` (`test_rodada3.cjs` em scratch): **3/3 grupos OK** (Painel ACS/vazio/dados/erros+retry, Fila `?prioridade=`/busca/pendentes/menor 18/limpar, Acompanhamento/Auditoria).
- *Conferência visual em navegador real (desktop, 375px, zoom 200%) e leitura em NVDA/TalkBack permanecem pendentes de validação manual.*
