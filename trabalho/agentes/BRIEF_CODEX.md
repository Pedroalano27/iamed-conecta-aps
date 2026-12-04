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

# PRIORIDADE DA NOITE (04/12, a partir de 01:40): substitui a fila anterior
Leia `trabalho/agentes/TELECONSULTA_E2E.md` (o contrato da API e a sua parte: C0–C6). Antes, faça o C0.

## C0. Provedor Maritaca AI (Sabiá) em `base/app/llm.py`
O Pedro tem crédito na Maritaca e vai passar a usar esse provedor. Ele cola a chave em `base/.env` como `MARITACA_API_KEY` (a linha já existe, vazia). **Vocês nunca leem o `.env` nem imprimem a chave.**
- `LLM_PROVIDER=maritaca` → `_maritaca_json(system, user, schema)`, no mesmo formato dos outros provedores (devolve um `dict` que respeita o schema; erro de rede, 401, 429 ou 5xx → `LLMIndisponivel` com mensagem curta e sem a chave).
- A API é compatível com OpenAI (`POST {MARITACA_BASE_URL}/chat/completions`, `Authorization: Bearer`). Variáveis:
  - `MARITACA_BASE_URL`: padrão `https://chat.maritaca.ai/api`;
  - `MARITACA_MODEL`: padrão o modelo Sabiá mais capaz disponível. **Confiram na documentação oficial** (docs.maritaca.ai), com a rede.
- JSON: usem a saída estruturada se a API aceitar (`response_format` com `json_schema` ou `json_object`, conforme a documentação). Senão, instrução + extração do JSON + validação contra o schema, com **1 nova tentativa**. Timeout de cerca de 60 s.
- Opcional e útil: `LLM_FALLBACK=gemini`. Se o provedor principal falhar, tenta o reserva uma vez e registra a `origem` certa.
- O cache e a gravação (`LLM_RECORD`) funcionam igual aos outros provedores.
- Testes com `httpx` falso (monkeypatch): sucesso, JSON inválido → nova tentativa, 429 → `LLMIndisponivel`, e a chave nunca aparece em mensagem ou log.
- `base/tools/smoke_maritaca.py`: uma chamada mínima que imprime só `ok`, o modelo e a latência (ou o erro sem a chave). **Exceção à regra 5:** podem rodar este smoke **no máximo 3 vezes por rodada**, e só depois que a chave existir (se der "sem chave", sigam em frente). Não rodem avaliações grandes com IA real; isso fica para o Pedro.
- Documentem no `ESTADO_MVP` (variáveis, como trocar o provedor). **Não mudem o `LLM_PROVIDER` do `.env`**: quem troca é o Pedro.
- Argumento para a banca (anotem no log): é um provedor brasileiro, o que ajuda a LGPD (dados tratados no país) e o português.

## MUDANÇA DE FOCO (pedido do Pedro, 04/12 01:35): depois do C0, o Codex cuida dos PROMPTS
O C0 está quase pronto: o smoke já passou com `S5-br-sp` e o `.env` do Pedro já usa `LLM_PROVIDER=maritaca`. Feche o C0 com os testes e **não faça o C1–C6 da teleconsulta**: o Antigravity assumiu essa parte, inclusive o back-end (ver `TELECONSULTA_E2E.md`).

A sua missão a noite toda é **melhorar as respostas do modelo (Sabiá/Maritaca) mexendo nos prompts**, medindo antes e depois.

**Prompts, na ordem de impacto para a banca:**
1. `SISTEMA_ACOLHIMENTO` (`app/conversa.py`): a conversa guiada com o paciente. Perguntas curtas, uma por vez, linguagem de quem lê pouco, sem jargão, empática; encontrar o que o formulário não pegou; nunca diagnosticar, nem dar dose, nem tranquilizar diante de sinal de alarme.
2. `SISTEMA` de `app/orientacoes.py`: as orientações pós-teleconsulta. Linguagem simples, fiel ao que o médico disse, sem inventar.
3. `SISTEMA_PERGUNTA` e `SISTEMA_DUVIDA` (`app/conversa.py`): explicar uma pergunta do formulário e tirar dúvidas sobre a orientação aprovada.
4. A extração (`instrucoes` em `configs/acolhe_has.yaml`) é **protegida**. Não editem. Proponham em `base/configs/propostas/acolhe_has_v5.yaml` (pasta nova), meçam lado a lado com `eval/run_eval.py` / `eval/run_triagem.py` e deixem o resultado para o Pedro decidir.
5. O prompt do **resumo da consulta para o médico** (`app/resumo_consulta.py`) é do Antigravity até ele registrar no log que terminou o C4. Depois, vocês podem melhorá-lo.

**Método (obrigatório):**
- **Linha de base primeiro:** meçam o prompt atual com a Maritaca antes de mudar.
- Ajustem só no conjunto **dev** e confirmem no **teste**: `run_orientacoes` já separa dev (tc01–tc04) e teste. Para a conversa, criem personas **novas** de dev em `eval/conversa_personas_dev.json` e usem as 30 atuais só como teste. Nunca ajustem olhando o teste.
- **Travas de segurança.** Nenhuma versão nova pode piorar:
  - subtriagem 0 e imediatos perdidos 0 na conversa;
  - itens com número inventado 0 e itens de fala não profissional 0 nas orientações;
  - os filtros da conversa (`_filtro`/bloqueios), que continuam iguais ou mais fortes.
  
  Se uma versão piora qualquer uma dessas, ela não entra.
- Uma mudança de prompt por vez. Registrem em `trabalho/agentes/PROMPTS_RESULTADOS.md` uma tabela com: prompt, versão, o que mudou, métricas dev/teste, latência, tokens e custo estimado. Guardem também 2–3 exemplos de resposta antes/depois (dados sintéticos).
- Mantenham os testes automáticos (mock) verdes. Se um teste fixa um texto exato do prompt, ajustem o teste com cuidado, sem tirar a verificação de segurança.

**IA real liberada só para a Maritaca e só para avaliação** (exceção à regra 5):
- `LLM_PROVIDER=maritaca` no ambiente do processo da avaliação; o `.env` já está assim. Nada de Gemini nem de outro provedor.
- Orçamento da noite: **até R$ 150** no total. Somem os tokens de `usage` de cada resposta, com o preço da documentação, num contador em `PROMPTS_RESULTADOS.md`. Ao chegar a R$ 150, parem as chamadas reais e sigam só com testes.
- `EVAL_INTERVALO` de pelo menos 0,5 s. Se receberem 429, esperem e continuem.
- Não usem o app da porta 8765 (é a demo pública). Chamem as funções direto, como os `eval/run_*.py` fazem.

**Sobra de tempo:** latência (prompt menor, `max_tokens`), robustez do JSON com o Sabiá e as mensagens de erro em português.

Não precisam mandar nada para o Claude: o laço testa e **commita sozinho** cada rodada verde.

## ATUALIZAÇÃO 04/12 02:00: agora são quatro agentes
Veja a nova "Divisão de arquivos" em `REGRAS_COMUNS.md`. Você ficou com os arquivos de prompt (`conversa.py`, `orientacoes.py`, `llm.py`, `extract.py`), `eval/**`, `configs/propostas/**` e os testes deles. `main.py` e os outros testes passaram para o agente **Escala**. Se precisar mudar algo neles, faça um pedido em `PEDIDOS_PARA_ESCALA.md`.
