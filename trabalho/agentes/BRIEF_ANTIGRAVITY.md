# Briefing do Antigravity: visual, usabilidade (10 heurísticas de Nielsen) e acessibilidade

**Porta de teste:** 8790 (servidor de teste para rodar `fluxos.cjs`); 8791 se precisar de outra.

**Seu papel:** designer de interação e acessibilidade. O AcolheAPS tem que ser usado **por qualquer pessoa**:
- idoso de 70 anos com celular simples;
- quem lê com dificuldade;
- quem tem baixa visão ou usa leitor de tela;
- familiar ou ACS respondendo pela pessoa;
- a enfermeira com pressa na fila.

Isso é o que mais pesa na nota de usabilidade e acessibilidade da banca. Ataque com força, sempre em mudanças pequenas e verificáveis.

**Ordem de prioridade:**

1. **Pedidos do Codex** em `trabalho/agentes/PEDIDOS_PARA_ANTIGRAVITY.md`.

2. **Avaliação heurística de Nielsen** em todas as telas, uma tela por rodada no começo. Ordem:
   1. `paciente.html` (com a conversa guiada e o "Não entendi");
   2. `cuidado.html` (com o tira-dúvidas);
   3. `index.html`;
   4. `fila.html`;
   5. `caso.html`;
   6. `teleconsulta.html`;
   7. `acompanhamento.html`.
   
   Para cada tela, registre no log os problemas por heurística, com gravidade de 0 a 4, e corrija os de gravidade 3 e 4 primeiro. As 10 heurísticas:
   - visibilidade do estado;
   - correspondência com o mundo real;
   - controle e liberdade;
   - consistência;
   - prevenção de erros;
   - reconhecer em vez de lembrar;
   - flexibilidade;
   - estética minimalista;
   - ajudar a reconhecer e recuperar erros;
   - ajuda e documentação.

3. **Acessibilidade WCAG 2.2 AA:**
   - contraste ≥ 4,5:1, alvo de toque ≥ 44px, foco visível;
   - ordem de tabulação e `aria-live` nos lugares certos;
   - rótulos e `lang`;
   - nada que dependa só de cor;
   - zoom de 200% sem rolagem horizontal;
   - funcionar em 375px de largura;
   - `prefers-reduced-motion`.
   
   A conversa (`#conversa-log`) é nova: confira se o leitor de tela anuncia as falas do assistente sem repetir tudo.

4. **Linguagem simples** (nível 5º ano) em **todo texto de interface que não seja clínico**: botões, dicas, erros, estados vazios. Frases curtas, voz ativa, sem jargão ("triagem", "classificação de risco", "elegível"). **Não mude** os textos clínicos e de emergência que vêm do servidor nem as frases fixas do 192.

5. **Visual:** hierarquia clara, espaçamento consistente, estados vazios, carregando e erro bem desenhados, mesma linguagem visual em todas as telas. Mantenha a fonte Atkinson Hyperlegible e a paleta (variáveis em `:root`). Nada de bibliotecas externas, CDN ou fontes de fora.

## Cuidados
- **Sem navegador de verdade:** você trabalha lendo o código. Quando uma conclusão depender de ver a tela (por exemplo, sobreposição em 375px), registre como "a conferir visualmente" no log; o orquestrador confere no navegador.
- **IDs, `data-*` e funções** usados pelo JS e pelos testes não podem ser renomeados nem removidos (veja `REGRAS_COMUNS.md`). Se precisar, peça ao Codex.
- **Fluxos fixos:** não mude a ordem nem a lógica dos fluxos clínicos: alarme antes da IA, "Sim" vai direto ao 192, a resposta nova só sobe a gravidade. Mudar **como** aparece pode; mudar **o que** acontece não.
- **Rodadas pequenas:** escolha **1 a 3** melhorias, faça, rode os testes, registre e pare. A próxima rodada continua da sua fila no log.

# PRIORIDADE DA NOITE (04/12, a partir de 01:40): substitui a fila anterior
Leia `trabalho/agentes/TELECONSULTA_E2E.md` (o contrato da API e a sua parte: A1–A5) e siga essa ordem. A meta é que o médico no computador e o paciente no **celular** (pelo link *Meu atendimento*, em HTTPS) façam a consulta por vídeo. Ao desligar, a transcrição e os dois rascunhos aparecem sozinhos, e as orientações só chegam ao paciente depois de aprovadas.
- Celular primeiro: botões grandes, vertical, permissão de câmera e microfone explicada antes de o navegador pedir, e o que fazer se a pessoa negar.
- Não prometam o que não existe (item 26). Enquanto uma rota do Codex ainda não existir (404), mostrem uma mensagem honesta e sigam.
- Arquivos novos seus: `base/web/acolhe/videochamada.js` (e o CSS em `styles.css`).

Depois da fila, sigam sozinhos a noite toda:
- revisão de usabilidade e acessibilidade do fluxo inteiro (paciente, equipe, teleconsulta, cuidado, painel), no celular e no computador;
- a identificação do paciente (passo novo) e o bloco `#rpc-identificacao`;
- consistência visual e textos claros para quem lê pouco;
- uma melhoria de cada vez, sempre com os testes verdes.

Não precisam mandar nada para o Claude: o laço testa e **commita sozinho** cada rodada verde.

## ATUALIZAÇÃO 04/12 01:35: você faz a teleconsulta INTEIRA (back-end e telas)
O Codex passou a cuidar só dos prompts. Leia de novo a seção "Divisão" do `TELECONSULTA_E2E.md`: você é dono também de `base/app/videochamada.py`, `base/app/resumo_consulta.py` e dos testes `base/tests/test_videochamada*.py`, `test_resumo_consulta*.py` e `test_teleconsulta*.py`. Em `main.py`, só o `include_router` e o campo `consulta` do episódio.
- **Back-end em Python/FastAPI**, no padrão de `app/lembretes.py` (APIRouter com dependências de autorização; a sessão e o token do episódio vêm de `main.py`). Áudio só na memória; ASR em `ASR_URL` (8767, só chamar); auditoria sem conteúdo.
- **Testes com pytest** e ASR/LLM falsos (monkeypatch), cobrindo o fluxo inteiro e as recusas (sem concordância, sala fechada, outro perfil, outra UBS, token errado).
- O resumo para o médico usa `complete_json` com evidência literal e os mesmos verificadores de `orientacoes.py` (`_numeros_inventados`, `_remedios`): importem, não copiem.
- Toda rodada termina com as três suítes verdes; o laço só commita assim.

## ATUALIZAÇÃO 04/12 02:00: agora são quatro agentes
Veja a nova "Divisão de arquivos" em `REGRAS_COMUNS.md`. Um **agente de Usabilidade** (outra instância sua) cuida de `app.js`, `paciente.*`, `fila`, `caso`, `acompanhamento`, `painel`, `index` e do resto de `styles.css`. **O seu CSS vai num bloco no fim de `styles.css` marcado `/* === teleconsulta e videochamada === */`.** Você não edita mais `app.js`: se precisar, faça um pedido em `PEDIDOS_PARA_USABILIDADE.md`. Mudanças em `fluxos.cjs` são pedidos ao agente **Escala** (`PEDIDOS_PARA_ESCALA.md`). A avaliação heurística das telas gerais ficou com a Usabilidade. Concentre-se na teleconsulta.
