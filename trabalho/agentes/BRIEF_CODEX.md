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

## Depois do C0
Sigam a ordem C1 → C6 do `TELECONSULTA_E2E.md`. Depois, sigam sozinhos a noite toda:
- robustez do fluxo inteiro: paciente → fila → caso → teleconsulta → orientações → check-in → lembretes → painel;
- segurança: limites, autorização, multi-UBS;
- testes que faltam e mensagens de erro em português;
- uma melhoria de cada vez, sempre com os testes verdes.

Não precisam mandar nada para o Claude: o laço testa e **commita sozinho** cada rodada verde.
