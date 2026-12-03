# Tarefa: nova direção visual do AcolheAPS (sem mexer na lógica)

App em `base/` (FastAPI + HTML/CSS/JS puro em `base/web/acolhe/`, sem dependências). O working tree já contém a rodada anterior de UX (relatório em `trabalho/revisao_cruzada/saida/ux_codex_RELATORIO.md`); parta dele. Contexto: 1º IA Med Challenge 2026, acolhimento digital de hipertensos na APS do SUS. O MVP congela sábado 05/12 às 9h. Só dados sintéticos.

## Problema

O visual atual funciona e passa no checklist de acessibilidade, mas parece "app de IA genérico": verde-sálvia com faixa bege, cartões iguais com cantos arredondados, fonte do sistema, página inicial em grade de cartões "Explore o protótipo", e paciente e equipe com o mesmo visual. Além disso, o fluxo do paciente depende de leitura, e o público inclui idosos com analfabetismo digital.

## Direção (siga os princípios da skill Frontend Design da Anthropic: uma direção estética clara e intencional, tipografia escolhida de propósito, nada de padrão automático de template)

**Conceito: "caderneta de saúde da UBS".** Sóbrio, institucional, humano. Papel claro levemente quente (não bege de template), tinta quase preta, UM acento institucional profundo (azul-petróleo escuro ou similar), linhas finas no lugar de cartões com sombra, dois raios de borda no máximo, sem gradientes, sem sombras (só no modal), sem sobrelinhas decorativas, sem setas decorativas, sem emoji. O único elemento ousado continua sendo o bloco "Ligue 192 agora".

**Tipografia:** `font-family: "Atkinson Hyperlegible Next", "Atkinson Hyperlegible", system-ui, sans-serif`. Declare `@font-face` apontando para `fonts/AtkinsonHyperlegibleNext-Regular.woff2` e `fonts/AtkinsonHyperlegibleNext-Bold.woff2` (relativo a `styles.css`), com `font-display: swap`. **Não baixe nada**: os arquivos serão adicionados depois por outra pessoa; até lá, o fallback precisa ficar bom. Números da equipe com `font-variant-numeric: tabular-nums`.

**Cores de prioridade** (sempre com a palavra junto; cor nunca é a única pista): imediato = vermelho; prioritário = laranja; no dia = amarelo/âmbar (texto escuro sobre ele); programado = azul. Contraste de texto ≥ 4,5:1 e de bordas/indicadores ≥ 3:1. Centralize em variáveis CSS.

### 1. Paciente (`paciente.html`, `paciente.js`) — feito para quem não lê bem

- Sem a barra de navegação da equipe nesta página (o paciente não vê "Fila", "Revisão" etc.). Mantenha o aviso "Protótipo – dados sintéticos…" com ≥ 16px e o link de urgência SAMU 192.
- **Uma figura por pergunta**: desenhe pictogramas SVG inline simples (traço único, mesma espessura, estilo de sinalização de saúde pública, sem rosto realista), um para cada id: `dor_peito`, `falta_ar`, `boca_torta_fraqueza_fala`, `visao_alterada`, `desmaio_confusao`, `dor_cabeca_subita_forte`, `gestacao`, `urina_inchaco`, `palpitacao_tontura`, `risco_alto`. Mapa id → SVG em `paciente.js`; `aria-hidden="true"` (o texto da pergunta continua sendo o rótulo). Figura grande acima da pergunta.
- **Respostas com ícone + palavra**: ✓ Sim, ✕ Não, ? Não sei (ícones em SVG inline, não caracteres). **Mesmo peso visual** nos três (não volte a destacar o Sim). As três continuam cabendo em 375×812 sem rolar, com a figura.
- **Botão grande de alto-falante** ao lado da pergunta (substitui o link "Ouvir de novo"; mesmo handler `ouvir-pergunta`). A pergunta já é falada ao aparecer; mantenha.
- **Progresso em bolinhas/segmentos** visuais, com o texto "Passo N de 5" só para leitor de tela.
- **"Alguém me ajuda"** sempre visível no topo do fluxo, com ícone de pessoas, abrindo a troca de modo para assistido.
- Textos curtos e diretos; nada de jargão ("modo", "autoria", "PA" para o paciente → "pressão").
- O bloco do 192, a confirmação da via humana, os fatos a confirmar e a tela final seguem a mesma linguagem visual.

### 2. Equipe (`fila.html`, `caso.html`, `teleconsulta.html`, `acompanhamento.html`, `app.js`) — ferramenta de trabalho densa

- **Fila em tabela/lista de linhas**, uma linha por caso (sem cartões altos): faixa de cor à esquerda + palavra da prioridade, nome/idade sintéticos se houver (senão o id curto), motivo principal em frase, marcadores (192 mostrado, pedido humano, IA não leu, IA lendo, alarme contradito), tempo de espera alinhado à direita. Os contadores por prioridade viram uma linha compacta. Navegação por teclado: ↑/↓ move entre casos, Enter abre. **Preserve** a restauração de foco após a atualização automática e o silêncio do "Atualizado às…" (achado A4).
- **Revisão do caso em duas colunas a partir de ~1100px**: à esquerda o relato mascarado com os grifos; à direita a decisão sugerida, o "Por que esta prioridade?", ações (reclassificar, tarefas). Abaixo disso, uma coluna. A decisão continua no topo da coluna da direita.
- **Teleconsulta**: mesma linguagem; o espaço do vídeo continua como espaço reservado (não implemente chamada).
- Barra superior da equipe enxuta: nome do produto, navegação (Fila, Revisão, Teleconsulta, Acompanhamento), perfil da sessão e "Sair".

### 3. Página inicial (`index.html`)

Deixe de ser catálogo de cartões. Duas portas grandes: **"Sou paciente"** (→ paciente.html) e **"Sou da equipe"** (→ fila.html), mais a frase do modelo ("A IA organiza o relato, regras fixas classificam, o profissional decide") e o bloco "Carregar demo" (mesmo id `carregar-demo` e lista `demo-resultados`).

## Restrições (não negociáveis)

- **Nada de lógica**: não altere regras, chamadas de API, payloads, autenticação, auditoria, o fluxo do alarme ou a via humana. Não toque em `base/app/`, `base/configs/`, `base/data/`, `base/.env`, nem nos áudios. Outra pessoa está editando `base/app/main.py` em paralelo: se algum teste de backend falhar por causa disso, registre e siga.
- **O alerta do 192** continua aparecendo na hora, grande, com `role="alert"`, foco no título, antes de qualquer requisição. Nada pode atrasá-lo ou escondê-lo.
- Mantenha os **IDs** usados pelo JS e pelos testes. Se precisar mudar estrutura, atualize `web/acolhe/tests/fluxos.cjs` e `contratos.py` sem enfraquecer o que verificam.
- Acessibilidade: nada abaixo de 16px no paciente; alvos ≥ 48px; foco visível; sem rolagem lateral em 320px; `prefers-reduced-motion` respeitado; nomes acessíveis em todos os botões (inclusive os só-ícone).
- Sem recursos externos (CDN, fontes remotas, imagens externas). Continua offline.
- Não faça commit, push nem branch.

## Testes (rodar ao final, a partir de `base/`)

```
.venv/Scripts/python.exe -m pytest -q
.venv/Scripts/python.exe -B web/acolhe/tests/contratos.py
.venv/Scripts/python.exe -B web/acolhe/tests/servidor.py 8771   # em segundo plano (a 8769 pode estar ocupada)
ACOLHE_TEST_SERVER=http://127.0.0.1:8771 node web/acolhe/tests/fluxos.cjs
node --check web/acolhe/app.js ; node --check web/acolhe/paciente.js ; node --check web/acolhe/teleconsulta.js
```

Pare o servidor de teste no fim.

## Entrega

`trabalho/revisao_cruzada/saida/design_codex_RELATORIO.md` em português: decisões de design (paleta com os hex e contrastes calculados, tipografia, escala), o que mudou em cada tela, arquivos alterados, resultado dos testes (números) e o que precisa de conferência visual.
