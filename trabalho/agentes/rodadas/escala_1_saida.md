**Rodada 1 concluída.** O backend seleciona uma linha de cuidado por processo via `ACOLHE_LINHA`. HAS é o padrão e a única linha ativa no MVP. `GET /api/linhas` informa a seleção, e cada episódio usa a linha em que foi criado. A linha fictícia com duas perguntas e uma regra foi exercitada pela API nos testes. [Documentação](<C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA MED/base/docs/LINHAS_DE_CUIDADO.md>)

**Verificação:** 243 testes pytest, 5 contratos e 11 grupos de fluxos passaram. Os resultados em modo regex foram idênticos byte a byte nos 80 casos sintéticos avaliados antes e depois. O servidor de teste da porta 8800 foi encerrado.

O pytest passou com um diretório temporário isolado. O Windows impediu a remoção do diretório criado na primeira tentativa. A ocorrência ficou registrada no [log da rodada](<C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA MED/trabalho/agentes/LOG_ESCALA.md:1>).
