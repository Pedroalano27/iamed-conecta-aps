Rodada 11 concluída. Adicionei `--detalhar-painel` ao ensaio local. Com 1.000 casos sintéticos em duas UBS, o teste criou 60 acolhimentos e fez 30 leituras sem erros. Os totais finais conferiram e a auditoria permaneceu íntegra.

Nas 12 leituras do painel, o p95 foi de **2,26 s** para copiar os casos, **2,03 s** para ler e filtrar a auditoria e **151 ms** para reler e verificar os hashes. Com 12 amostras, o p95 corresponde ao maior tempo observado em cada etapa. A espera pelo bloqueio ainda não foi medida separadamente. [Medição e comando de reprodução](<C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA MED/trabalho/entregas/ESCALABILIDADE.md:53>).

**Testes verdes** · 306 pytest · 5 contratos · 12 grupos de fluxos. Porta 8800 liberada. Os ensaios usaram IA simulada. Capacidade sustentada, conferência visual e áudio real não foram testados. [Log da Rodada 11](<C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA MED/trabalho/agentes/LOG_ESCALA.md:58>).
