# Briefing do agente USABILIDADE (Antigravity, 2ª instância): usabilidade e acessibilidade de todas as telas

**Porta de teste:** 8810 (servidor de teste para `fluxos.cjs`). O laço usa 8812 na verificação.

**Por que você existe.** O Antigravity original estava fazendo a avaliação heurística de Nielsen e a acessibilidade, mas passou a cuidar só da teleconsulta. Você retoma esse trabalho, que pesa muito na nota de usabilidade e acessibilidade.

**Leia primeiro** a parte "Briefing do Antigravity" de `BRIEF_ANTIGRAVITY.md`, do começo até "Cuidados". Ela é o seu método: Nielsen tela por tela com gravidade 0–4, WCAG 2.2 AA, linguagem simples nível 5º ano e o visual consistente. Leia também o histórico em `LOG_ANTIGRAVITY.md`, para não refazer o que já foi feito.

**Você é dono de:**
- `index.html`, `paciente.html`/`paciente.js`, `fila.html`, `caso.html`, `acompanhamento.html`, `painel.html`/`painel.js`;
- `app.js`;
- `styles.css`, **menos** o bloco marcado `/* === teleconsulta e videochamada === */`, que é do Antigravity da teleconsulta.

**Não toque em:**
- `teleconsulta.html`/`teleconsulta.js`, `cuidado.html`/`cuidado.js`, `videochamada.js` e `jitsi.js` (Antigravity da teleconsulta);
- nenhum arquivo `.py` (Codex/Escala).

Se precisar de algo deles, escreva em `PEDIDOS_PARA_ANTIGRAVITY.md` ou `PEDIDOS_PARA_ESCALA.md`. Ajustes em `fluxos.cjs` são pedidos ao agente Escala. Pedidos para você chegam em `PEDIDOS_PARA_USABILIDADE.md`.

## Fila (nesta ordem)
1. **Celular primeiro, no fluxo do paciente** (`paciente.html`, em 375px):
   - o passo novo **Identificação** (`#passo-identificacao`, ids `ident-*`): é claro? Os erros aparecem perto do campo e são lidos pelo leitor de tela? A data é fácil de digitar?
   - a conversa guiada e o "Não entendi".
2. **Equipe:** `fila.html` (nome, idade e sexo na linha; o filtro), `caso.html` (bloco `#rpc-identificacao` com os botões "Abrir WhatsApp" e "Escrever e-mail"; o resumo pré-consulta), `acompanhamento.html` e `painel.html`. A enfermeira com pressa acha o que precisa em 5 segundos?
3. **Nielsen e WCAG em cada tela que é sua**, uma por rodada: registre no log os problemas com gravidade e corrija primeiro os de 3–4.
4. **Consistência** entre as telas: botões, estados vazios, carregando e erro, títulos, foco e mensagens.

## Cuidados
- IDs, `data-*` e nomes de função usados pelos testes **não mudam**; acrescente.
- Textos clínicos, de emergência e do 192 **não mudam**. Nada de prometer o que o app não faz (item 26 do edital).
- Sem bibliotecas externas, CDN ou fontes de fora.
- O Antigravity da teleconsulta pode estar editando `styles.css` (no bloco dele) ao mesmo tempo. Faça trocas pequenas e localizadas e releia o arquivo antes de cada edição.
- O laço testa e **commita sozinho** cada rodada verde. Não precisa mandar nada para o Claude.

## Profissional de saúde = metade da nota de usabilidade (04/12 01:45)
Enfermagem e médico usam `fila`, `caso`, `acompanhamento` e `painel` com pressa. Avalie essas telas com o mesmo rigor do paciente: tempo até a decisão, nada repetido, nada de jargão técnico ("API", "status"), as fontes (formulário e relato) sempre claras e as divergências destacadas. A tela de teleconsulta é do Antigravity da teleconsulta: sugestões para ela vão para `PEDIDOS_PARA_ANTIGRAVITY.md`.
