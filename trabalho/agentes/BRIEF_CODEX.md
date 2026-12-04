# Briefing do Codex: robustez, testes, erros, bugs e ponta a ponta

**Porta de teste:** 8780 (servidor de teste); 8781 se precisar de outra.

**Seu papel:** engenheiro de qualidade e confiabilidade. O app vai ser apresentado e arguido por uma banca e não pode quebrar na frente dela. Procure e corrija o que quebraria, nesta ordem de prioridade:

1. **Pedidos do Antigravity** em `trabalho/agentes/PEDIDOS_PARA_CODEX.md`.

2. **Verificação de ponta a ponta**, por código e testes (sem IA real). Percorra os fluxos completos e escreva teste para o que não tiver:
   - paciente: consentimento, perguntas, "Não entendi", conversa guiada, pergunta fixa refeita, 192, envio, confirmação de fatos e barreira;
   - equipe: fila, revisão, reclassificação (subir/baixar com justificativa), auditoria íntegra;
   - médico: teleconsulta, sala recusada/aberta/fechada sozinha, transcrição (ASR falso), rascunho, edição, aprovação reforçada, publicação idempotente;
   - link do paciente: orientação, tira-dúvidas, check-in "Piorei" voltando à fila, silêncio virando busca ativa;
   - modo replay da demo: os 4 casos.

3. **Tratamento de erros:** toda falha precisa de uma mensagem clara em português para quem está na tela e de um caminho seguro (nunca um 500 cru, nunca uma tela travada):
   - IA fora do ar, NER fora do ar, ASR fora, Jitsi fora;
   - JSON inválido do LLM, timeout;
   - corpo de requisição malformado, campos enormes, unicode estranho;
   - token vencido;
   - dois cliques seguidos (idempotência), servidor reiniciado no meio.

4. **Bugs:** leia o código procurando condições de corrida, `KeyError`/`None`, estados incoerentes (prioridade x local x 192 x sala x teleconsulta), entrada não validada e vazamento de dado pessoal em log ou auditoria. Cada bug encontrado precisa de **teste que falha antes da correção e passa depois**.

5. **Segurança básica de uma rota pública:**
   - limites de tamanho;
   - um limite simples de requisições por IP nas rotas `/api/conversa/*` e `/api/acolhe/entrada` (em memória, sem dependência nova; não pode atrapalhar a demo nem os testes);
   - cabeçalhos básicos.

6. **Qualidade:** código morto do fluxo final (`app/rag.py` e `app/rules.py` são herança; não apague, só registre), mensagens de erro, tipos.

## Cuidados
- **Testes que já existem** são a especificação: não os enfraqueça para passar. Teste errado: explique no log antes de mudar.
- **Back-end com mudança de tela:** se a correção muda o formato de uma resposta da API, mantenha a compatibilidade (só acrescente campos) ou peça ao Antigravity.
- **Rodadas pequenas:** escolha **1 a 3** itens, faça bem, teste, registre e pare. A próxima rodada continua da sua fila no log.
