## Rodada 1 — 2026-12-03 23:55

- Feito:
  - A entrada guardava uma segunda cópia da conversa com texto bruto → as duas representações reutilizam a conversa mascarada, com os mesmos campos da API → `base/app/main.py:266`, `base/tests/test_conversa.py:104`.
  - A justificativa da reclassificação chegava com dados pessoais à resposta, ao histórico e à auditoria → o servidor mascara o texto antes de gravá-lo e devolvê-lo. O teste cobre entrada, fila, subida, recusa de rebaixamento, rebaixamento autorizado e integridade da cadeia de auditoria em arquivo temporário → `base/app/main.py:354`, `base/tests/test_fluxo_equipe.py:8`.
  - O replay tinha verificação parcial dos resultados → o teste agora confirma prioridade, destino, alerta 192 e elegibilidade nos quatro casos, além da recusa de sala para Maria e da abertura para Antônio → `base/tests/test_demo_replay.py:25`.
- Testes: linha de base com 121 passed. As duas regressões falharam antes das correções. Resultado final com pytest 123 passed · contratos 5/5 OK · fluxos 10 grupos OK. Replay sem NER, com os dados sintéticos da demo. Servidor de teste da porta 8780 encerrado. Vídeo Jitsi, áudio real e conferência visual ficaram fora da rodada.
- Ambiente de teste: o Windows negou acesso às pastas temporárias criadas pelo pytest com permissão restritiva. As execuções concluídas usaram uma pasta exclusiva com as permissões herdadas do workspace. O diretório vazio criado na tentativa anterior, `base/.codex-pytest-r1-e6965bdbc34e48f3b22f3fbd82349f24`, ficou no workspace após o Windows negar a remoção.
- Pedidos feitos ao outro / perguntas ao Godoy: nenhum. O arquivo de pedidos para o Codex estava vazio.
- Próximo na fila: cobrir o percurso integrado do médico até o link do paciente, com ASR falso. Depois, verificar o tratamento de requisições malformadas nas rotas públicas.
