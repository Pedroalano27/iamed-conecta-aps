## Rodada 1 — 2026-12-03 23:55

- Feito:
  - A entrada guardava uma segunda cópia da conversa com texto bruto → as duas representações reutilizam a conversa mascarada, com os mesmos campos da API → `base/app/main.py:266`, `base/tests/test_conversa.py:104`.
  - A justificativa da reclassificação chegava com dados pessoais à resposta, ao histórico e à auditoria → o servidor mascara o texto antes de gravá-lo e devolvê-lo. O teste cobre entrada, fila, subida, recusa de rebaixamento, rebaixamento autorizado e integridade da cadeia de auditoria em arquivo temporário → `base/app/main.py:354`, `base/tests/test_fluxo_equipe.py:8`.
  - O replay tinha verificação parcial dos resultados → o teste agora confirma prioridade, destino, alerta 192 e elegibilidade nos quatro casos, além da recusa de sala para Maria e da abertura para Antônio → `base/tests/test_demo_replay.py:25`.
- Testes: linha de base com 121 passed. As duas regressões falharam antes das correções. Resultado final com pytest 123 passed · contratos 5/5 OK · fluxos 10 grupos OK. Replay sem NER, com os dados sintéticos da demo. Servidor de teste da porta 8780 encerrado. Vídeo Jitsi, áudio real e conferência visual ficaram fora da rodada.
- Ambiente de teste: o Windows negou acesso às pastas temporárias criadas pelo pytest com permissão restritiva. As execuções concluídas usaram uma pasta exclusiva com as permissões herdadas do workspace. O diretório vazio criado na tentativa anterior, `base/.codex-pytest-r1-e6965bdbc34e48f3b22f3fbd82349f24`, ficou no workspace após o Windows negar a remoção.
- Pedidos feitos ao outro / perguntas ao Godoy: nenhum. O arquivo de pedidos para o Codex estava vazio.
- Próximo na fila: cobrir o percurso integrado do médico até o link do paciente, com ASR falso. Depois, verificar o tratamento de requisições malformadas nas rotas públicas.

## Rodada 2 — 2026-12-03 23:57

- Feito:
  - Serviço de voz com JSON inválido, segmento incompleto ou tempo de início inválido → o servidor valida a resposta antes de usá-la e devolve HTTP 503 em português com a opção de seguir com notas manuais → `base/app/main.py:556`, `base/tests/test_transcricao.py:83`.
  - Faltava um caso que ligasse as etapas da teleconsulta ao retorno à fila → o teste abre a sala, transcreve as duas trilhas com ASR falso, gera o rascunho, exige confirmação reforçada, invalida a aprovação ao editar e confere a publicação idempotente da versão aprovada por hash. Pelo link, confirma o trecho usado no tira-dúvidas e verifica que o check-in «Piorei» retira a sala do link e devolve o caso como prioritário à fila → `base/tests/test_transcricao.py:97`.
- Testes: as três regressões do ASR falharam antes da correção e passaram depois. Total de pytest 127 passed · contratos 5/5 OK · fluxos 10 grupos OK. Testes com dados sintéticos, IA e ASR simulados e carregamento de `.env` desabilitado. Auditoria de teste isolada e pasta temporária do pytest removida. Servidor de teste da porta 8780 encerrado. Áudio real, vídeo Jitsi e conferência visual ficaram fora da rodada.
- Pedidos feitos ao outro / perguntas ao Godoy: nenhum. O arquivo de pedidos para o Codex estava vazio.
- Próximo na fila: verificar requisições malformadas nas rotas públicas, começando por JSON inválido, campos grandes e Unicode.

## Rodada 3 — 2026-12-04 00:04

- Feito:
  - JSON malformado e erros de campo devolviam mensagens técnicas e podiam repetir dados digitados → as três rotas públicas mantêm o HTTP 422 com `detail` em lista e passam a incluir `mensagem` em português, omitindo valores, chaves arbitrárias e contexto do erro → `base/app/entrada_publica.py:44`, `base/tests/test_entrada_publica.py:29`.
  - Corpos e relatos muito longos chegavam ao processamento → a API conta os bytes durante a leitura, devolve HTTP 413 acima de 256 KiB e limita o relato da entrada a 12.000 caracteres com instrução de correção no 422 → `base/app/entrada_publica.py:33`, `base/app/main.py:107`, `base/tests/test_entrada_publica.py:48`.
  - Unicode inválido podia virar HTTP 500 → a validação devolve HTTP 400 em português antes da triagem e da IA. O teste confirma que acentos e emoji válidos chegam intactos à extração → `base/app/entrada_publica.py:14`, `base/tests/test_entrada_publica.py:72`.
- Testes: 11 regressões falharam antes das correções. Resultado final com pytest 139 passed · contratos 5/5 OK · fluxos 10 grupos OK. Envio HTTP em partes na porta 8780 também retornou 413 em português. Dados sintéticos, IA simulada e carregamento de `.env` desabilitado. Auditoria isolada, pasta temporária da rodada removida e servidor de teste encerrado. Áudio real, vídeo Jitsi e conferência visual ficaram fora da rodada.
- Pedidos feitos ao outro / perguntas ao Godoy: pedi ao Antigravity para exibir a mensagem já disponível no campo `mensagem` do 422. Nenhuma pergunta ao Godoy.
- Próximo na fila: atender o pedido do Antigravity, recebido às 00:08 após o início da rodada, de cobrir os handlers do link do paciente em `fluxos.cjs`. Depois, verificar limite de requisições por IP e cabeçalhos básicos.

## Rodada 4 — 2026-12-04 00:21

- Feito:
  - Casos, links, salas, rascunhos e sessões sumiam no reinício → o FastAPI carrega a tabela `registros` na inicialização e transaciona os registros alterados antes de confirmar a operação. As gravações também cobrem a leitura em segundo plano e os `GET` que mudam estado. A trava de escrita fica fora das chamadas de IA, NER e ASR. O SQLite guarda hashes dos tokens de link e de equipe, com os prazos de validade → `base/app/persistencia.py:14`, `base/app/main.py:41`, `base/app/main.py:80`, `base/app/sessao.py:28`.
  - Uma leitura interrompida podia ficar marcada como em andamento → no reinício, o caso mantém a decisão e recebe a tarefa de leitura manual. Se o SQLite recusar a gravação de uma entrada imediata, a API devolve a mensagem existente de 192 e reverte caso e link em memória → `base/app/main.py:317`, `base/app/main.py:385`, `base/tests/test_persistencia.py:73`.
  - Para começar a gravação do vídeo com a demo vazia, iniciar a instância com `ACOLHE_DB` e `ACOLHE_AUDIT` apontando para dois caminhos novos em uma pasta existente, por exemplo `base/data/acolhe.db.video` e `base/data/acolhe.db.video.audit.jsonl` com caminhos absolutos. Isso preserva o histórico da instância anterior. O padrão é SQLite em `base/data/acolhe.db`, com o JSONL de auditoria em `base/data/audit.jsonl` → `base/app/main.py:82`, `base/app/audit.py:12`.
- Testes: a regressão principal perdeu a sessão após o reinício antes da correção e passou depois. Resultado final com pytest 146 passed · contratos 5/5 OK · fluxos 10 grupos OK. Também conferi em processos novos do Uvicorn, na porta 8781, a continuidade do caso, link e sessão, a integridade da auditoria e a inicialização de uma demo vazia. O teste automatizado cobre aprovação por versão/hash, reenvio idempotente, sessões vencidas/encerradas, leitura interrompida e falha de gravação. Dados sintéticos, IA simulada, `.env` desabilitado e bancos e auditorias de teste isolados. As portas 8780 e 8781 voltaram a ficar livres. Conferência visual, áudio e Jitsi reais ficam manuais.
- Ambiente de teste: o Windows negou a remoção da pasta `.codex-pytest-r4-red` criada na primeira tentativa do pytest. As execuções seguintes usaram permissões herdadas e tiveram os arquivos temporários removidos. A persistência foi desenhada para um processo da API. A auditoria segue no JSONL independente, portanto uma falha de gravação do SQLite pode deixar um evento da tentativa na cadeia.
- Pedidos feitos ao outro / perguntas ao Godoy: nenhum. O plano das 36 h colocou P1 à frente do teste de handlers solicitado pelo Antigravity.
- Próximo na fila: P2 (Multi-UBS e pedido do seletor ao Antigravity), depois P3 (exportação ao PEC), cobertura de `cuidado.js` pedida pelo Antigravity, limite por IP e cabeçalhos básicos.
