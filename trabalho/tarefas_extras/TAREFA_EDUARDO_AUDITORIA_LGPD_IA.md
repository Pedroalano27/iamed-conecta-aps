# Tarefa extra (Eduardo + Antigravity): auditoria contínua de LGPD e das decisões da IA

**Branch:** `auditoria/lgpd-ia-eduardo`. **PR:** rascunho para `dev`, atualizado a cada correção.

**Material canônico:** `trabalho/tarefas_extras/MATERIAL_CANONICO.md`, que vale acima de tudo.

## Por quê
- "Segurança, ética, LGPD e risco ao paciente" vale 15 pontos.
- A banca vai perguntar: onde vazam dados, e quando a IA decide algo que não devia.
- Queremos achar esses buracos antes dela e corrigir o que for seguro corrigir hoje.

## O que fazer, em laço, até as 22h
Cada volta do laço:
1. Escolha o próximo item do roteiro abaixo.
2. Procure o problema no código, nos testes e nas telas.
3. Classifique o achado:
   - **A:** expõe dado pessoal ou deixa a IA decidir algo clínico;
   - **B:** fere uma regra do material canônico, sem dano direto;
   - **C:** melhoria.
4. Se for A ou B e a correção for pequena e segura: corrija, escreva um teste que falharia sem a correção, rode a suíte inteira e faça o commit e o push. Atualize o PR.
5. Se for clínico, grande ou arriscado, não corrija: registre no relatório.
6. Registre a volta em `trabalho/tarefas_extras/AUDITORIA_LGPD_IA.md`, com a tabela: achado · classe · arquivo:linha · corrigido (commit) ou proposto.

## Roteiro de auditoria (nesta ordem)
**LGPD e dados**
1. **O que vai ao LLM.** Siga cada chamada a `complete_json` e aos provedores em `base/app/llm.py`. Confira que nome, celular, e-mail, data de nascimento, CPF, CNS e endereço **nunca** chegam ao prompt: conversa, extração, orientações, resumo da teleconsulta e tira-dúvidas. Teste com um relato sintético cheio de dados pessoais.
2. **Logs e auditoria.** `audit.jsonl`, `uso_ia.jsonl`, logs do uvicorn, `print` e `logging`: nenhum conteúdo clínico nem identificação. A cadeia de hash continua íntegra.
3. **Retenção e descarte:**
   - o áudio é descartado depois da transcrição;
   - a transcrição é descartada depois da aprovação, como diz `orientacoes.py`;
   - o link do paciente expira;
   - `POST /api/demo/zerar` só funciona para o perfil clínico.
4. **Acesso:**
   - toda rota de equipe exige sessão;
   - a sessão de uma UBS nunca lê caso de outra (tente forçar com o parâmetro `ubs`);
   - o token do paciente só abre o próprio atendimento;
   - limites de tentativa no login e no PIN.
5. **Consentimento:**
   - aviso de IA e consentimento antes do acolhimento;
   - os dois consentimentos antes da transcrição na teleconsulta;
   - recusa respeitada (sem transcrição);
   - "Prefiro que a equipe me ligue" não manda o relato à IA.
6. **Exportações** (SOAP, FHIR, e-mail, Web Push): só o necessário. O Web Push vai sem conteúdo clínico, e o e-mail sem dado sensível no assunto.
7. **Front-end:** dado pessoal em `localStorage`, na URL (query string) ou no console. Cabeçalhos de segurança e CORS.

**Decisões da IA**
8. **Nenhuma decisão clínica nasce da IA.** Prioridade e local vêm só das regras. Procure qualquer caminho em que a saída do LLM mude prioridade, local, dose ou o texto ao paciente sem passar pela regra ou pelo humano.
9. **A prioridade só sobe:**
   - "contraditório" e "não informado" nunca baixam;
   - a reclassificação para baixo exige justificativa e fica auditada;
   - o check-in "Piorei" volta à fila como prioritário.
10. **Evidência literal:** fato sem trecho é bloqueado. Teste trechos parecidos mas diferentes, números trocados (180 e 108) e negação ("não tenho dor no peito").
11. **Orientações:**
    - dose ou número sem fonte bloqueia;
    - [PENDENTE] trava a aprovação;
    - o paciente não vê nada antes da publicação;
    - a fala do paciente não vira orientação.
12. **Falha da IA:** com timeout, JSON quebrado ou teto de gasto atingido, o sistema cai para revisão manual e nunca para um padrão "não urgente".

## Limites da autonomia
- Você **pode** corrigir código de aplicação, telas e testes dentro dessas regras.
- **Não pode:**
  - editar `base/configs/*.yaml`, limiares, prioridades ou frases de emergência (vai para a seção "Para o Godoy");
  - ler `.env`;
  - chamar LLM real (use `LLM_PROVIDER=mock`);
  - mudar a API de um jeito que quebre as telas;
  - fazer merge, ou push fora da sua branch.
- Correção que mexe em mais de 3 arquivos ou muda comportamento visível: pare e descreva no PR antes de fazer.
- Cada commit deixa a suíte verde. Se não ficar, reverta o commit e registre.

## Pronto quando
- O PR tem as correções A/B com testes, a suíte está verde e `AUDITORIA_LGPD_IA.md` lista todos os achados com a classe.
- O relatório termina com "**5 respostas para a banca**": 5 perguntas de LGPD ou de IA que a banca pode fazer, cada uma com a resposta e o arquivo que a prova.
