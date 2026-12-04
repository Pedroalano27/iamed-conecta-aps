Rodada 16 da F10 concluída e registrada no [LOG_ONLINE.md](<C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA MED/trabalho/agentes/LOG_ONLINE.md:39>).

- O roteiro de manutenção agora exige que a API, o NER e o ASR passem nas sondas antes de reabrir o Caddy após backup, restauração, atualização ou reversão. [Guia da pilha](<C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA MED/base/infra/online/README.md:80>)
- A sonda do NER passou com o serviço local e rejeitou uma resposta simulada que cobria só parte do nome sintético. [Sonda](<C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA MED/base/infra/online/monitorar.py:13>)

Passaram **343 testes pytest, 5 contratos e 12 grupos de fluxos**. O pytest passou na repetição com um diretório temporário isolado, após um erro de permissão do Windows. O `docker compose config --quiet` passou nos modos local, VM e túnel. O Docker Engine negou acesso, então o ensaio de manutenção em contêineres segue pendente. A porta 8820 foi liberada.
