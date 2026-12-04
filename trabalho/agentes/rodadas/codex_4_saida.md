**Rodada 4 concluída.** O AcolheAPS agora recupera a fila, os links dos pacientes, as salas, os rascunhos, as orientações publicadas e as sessões válidas após reiniciar. Se o reinício interromper a leitura de um relato, a enfermagem recebe uma tarefa de leitura manual e a decisão de ligar 192 é preservada.

**Verificação:** 146 testes Python passaram, 5/5 contratos e 10 grupos de fluxos. Confirmei também o reinício real do Uvicorn e a abertura de uma demo vazia com arquivos próprios. As portas 8780 e 8781 estão livres. Jitsi, áudio real e conferência visual ficaram para verificação manual.

A persistência usa um processo da API e mantém a auditoria em JSONL separado. Uma falha de gravação no SQLite pode deixar o evento da tentativa na auditoria. O Windows negou a remoção da pasta temporária `.codex-pytest-r4-red`.

Registrei os resultados e como iniciar a demo vazia no [LOG_CODEX.md](<C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA MED/trabalho/agentes/LOG_CODEX.md:31>). O próximo item é Multi-UBS.
