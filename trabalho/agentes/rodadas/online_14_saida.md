Rodada 14 concluída e registrada. Preparei o modo de túnel nomeado com origem restrita ao loopback e documentei os passos para o Pedro publicar a URL fixa, configurar o TURN externo e migrar para uma VM. [Roteiro de deploy](<C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA MED/trabalho/entregas/DEPLOY_ONLINE.md:23>) · [Log da rodada](<C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA MED/trabalho/agentes/LOG_ONLINE.md:25>)

**Testes:** 340 testes, 5 contratos e 12 grupos de fluxos passaram. O Compose validou os modos local, VM e túnel. O Caddy nativo passou no teste de encaminhamento de IP e de `noindex`.

O sandbox bloqueou o acesso ao Docker Engine. A publicação da URL fixa e a chamada com TURN forçado entre 4G e Wi-Fi seguem pendentes.
