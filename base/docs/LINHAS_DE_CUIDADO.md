# Linhas de cuidado no AcolheAPS

O backend usa uma linha por processo. `ACOLHE_LINHA` seleciona a linha na inicialização e o padrão é `has`, a única linha registrada no MVP. `GET /api/linhas` responde `{"ativas":["has"]}`. Um identificador desconhecido impede a inicialização.

Cada episódio novo guarda o identificador da linha usada na entrada. A leitura em segundo plano e a revisão usam a linha daquele episódio. Episódios gravados antes desse campo usam `has`.

## Como acrescentar uma linha

1. Adicione `configs/triagem_<linha>.yaml` com perguntas de alarme, prioridade e histórico, além das mensagens, opções de barreira e parâmetros do módulo. Adicione `configs/acolhe_<linha>.yaml` com instruções e campos para a extração. Use os mesmos IDs nas perguntas e nos campos do relato que representam o mesmo fato.
2. Implemente o módulo com `decidir`, `destino` e `barreira_acesso`, seguindo as assinaturas e os retornos de `app/triagem.py`. Use as prioridades e os destinos do contrato atual. A decisão recebe as respostas do formulário antes da extração e depois reúne as fontes. Cubra alarme sem IA, falta de resposta, falha de leitura e elegibilidade para vídeo. A reclassificação para uma prioridade menor segue pela revisão profissional, com justificativa.
3. Registre o módulo em `REGISTRO`, em [app/linhas.py](../app/linhas.py). Configure `ACOLHE_LINHA=<linha>` no processo de teste. Confira `/api/linhas`, `/api/acolhe/perguntas`, a entrada e a revisão. Mantenha o módulo registrado enquanto houver episódios que dependam dele.
4. Antes de disponibilizar a linha a pacientes, valide regras e mensagens com Medicina. Revise também a interface, o vocabulário da conversa, a correção de fatos, a exportação para o PEC e os exemplos da demo, que hoje têm elementos próprios de hipertensão.

O exemplo de [tests/fixtures/linha_exemplo](../tests/fixtures/linha_exemplo/) demonstra o contrato do backend com duas perguntas e uma regra sobre um simulador. O teste registra a linha temporariamente e verifica a troca do formulário, dos campos extraídos e da decisão pela API. A distribuição do MVP registra somente HAS.
