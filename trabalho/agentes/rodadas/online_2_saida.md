**Rodada 2 da F10 concluída.** A pilha online ganhou uma sonda para API, NER e ASR em CPU. O roteiro de backup agora valida o arquivo antes de disponibilizá-lo para restauração, e a medição de uso de IA passou para o volume persistente.

**Testes verdes.** 329 testes de Python, 5 contratos e 12 grupos de fluxos. O `docker compose config` passou nos modos local e VM. No ensaio nativo, o reinício preservou o caso, o link do paciente e a auditoria. A restauração recuperou SQLite, auditoria e medição sintética de IA.

O sandbox continua sem acesso ao Docker Engine. A troca de imagens e a restauração em volume Docker seguem pendentes, assim como a chamada de cinco minutos com TURN forçado entre 4G e Wi-Fi.

[Log da Rodada 2](<C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA MED/trabalho/agentes/LOG_ONLINE.md:11>) · [Checklist do deploy](<C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA MED/trabalho/entregas/DEPLOY_ONLINE.md:37>)
