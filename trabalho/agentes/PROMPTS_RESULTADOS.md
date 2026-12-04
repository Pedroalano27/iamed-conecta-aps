# Avaliação dos prompts com Maritaca

| Prompt | Versão | O que mudou | Dev | Teste | Latência | Tokens de entrada / saída | Custo estimado |
|---|---|---|---|---|---|---|---|
| `SISTEMA_ACOLHIMENTO` | v1 (atual) | Linha de base com S5-br-sp, medida pelo Claude em 04/12 às 03h | **8/8 corretos, 0 subtriagens, 0 imediatos perdidos**. Só formulário: 3/8 e 3 imediatos perdidos. Primeira fala: 7/8 e 1 imediato perdido. Na conversa, 3 alertas 192 e 1 resposta bloqueada. | Pendente · 30 personas reservadas | Turno: mediana 5,04 s, p90 7,87 s | 74.439 / 30.258 (inclui o simulador) | R$ 0,14672385 |
| `SISTEMA_ACOLHIMENTO` | v2 (candidata no avaliador) | Pergunta primeiro o valor da pressão. Pede quando ou onde mediu em outro turno, uma informação por vez, se ajudar. | Pendente | Pendente · 30 personas reservadas | — | — | R$ 0,00 na Rodada 18 |
| `SISTEMA` de orientações | v1 (atual) | Avaliador registra cobertura lexical por tipo, origem profissional, números, latência e uso. | Pendente · tc01–tc04 | Pendente · tc05–tc12 | — | — | — |

**Acumulado para a próxima avaliação** · R$ 0,74672385 com reserva. O relatório do dev v1 registra 48 chamadas, 74.439 tokens de entrada e 30.258 de saída, com custo estimado de R$ 0,14672385 e R$ 0,60 trazidos de antes. O artefato não detalha a composição dos R$ 0,60. A Rodada 17 conferiu os hashes do prompt e do dev e acrescentou R$ 0,00. [Medição do dev v1](../entregas/medicoes/conversa_maritaca_dev_v1.json)

A Rodada 18 preparou a v2 a partir de duas respostas sintéticas da v1 no dev. Em `dev05`, o assistente perguntou quando a pessoa mediu a pressão e quanto deu no mesmo turno. Em `dev07`, pediu quando, quanto e onde de uma vez. Os exemplos da v2 aguardam a medição com a credencial no ambiente do processo.

Estimativa pela tarifa padrão do S5-br-sp, sem aplicar descontos de cache ou horário. Entrada a R$ 0,65 e saída a R$ 3,25 por milhão de tokens. O avaliador inclui as novas tentativas e registra uma reserva conservadora quando uma falha deixa incerto o consumo. [Preços da Maritaca](https://docs.maritaca.ai/en/precos)

## Protocolo da conversa guiada

1. Medir a v1 nos dois conjuntos com a credencial da Maritaca já presente no ambiente do processo e com o NER local na porta 8766. Reservar as saídas detalhadas de teste para a conferência final, após escolher a versão com o dev.
2. Rodar a candidata só no dev e revisar exemplos sintéticos, uma mudança no prompt por vez. Comparar a v1 e a candidata no teste após encerrar os ajustes. As 30 personas de teste já existiam e o novo conjunto dev tem oito personas inéditas.
3. Conferir se todos os casos foram avaliados, com zero subtriagens e zero imediatos perdidos, e manter os filtros de saída. Registrar também supertriagens, perguntas fixas refeitas, respostas bloqueadas e a latência. A simulação usa o próprio Sabiá para as falas sintéticas e as regras atuais como gabarito de prioridade.
4. Após cada execução, registrar aqui o consumo e levar `gasto_acumulado_com_reserva_reais` à próxima execução como `--gasto-anterior`. Conversa, orientações e portão de modelo reservam verba antes de cada chamada, inclusive nas novas tentativas, dentro do teto acumulado de R$ 30 da F5.

Desde a rodada 13, o simulador registra o 192 do formulário e o 192 da conversa em contagens próprias. A avaliação de prioridade da conversa termina no momento do alerta, antes de qualquer extração posterior para a equipe. Nos demais casos, as perguntas fixas fazem parte do contexto da extração e o relato contém as falas livres, com uma fala por linha. A latência de turno inclui a chamada que retoma a conversa após a confirmação. A latência HTTP conta separadamente as chamadas à Maritaca.

Desde a Rodada 62, o relatório também conta em `192_no_envio` os casos em que o 192 seria exibido só após o envio, pela decisão final de prioridade imediata. O campo `192_total` soma os três momentos e conta cada persona uma vez no percurso completo.

Desde a Rodada 63, `uso.por_grupo.acolhimento_guiado` mede as chamadas do assistente e da extração prevista no percurso completo. As falas do paciente simulado e a extração do cenário com apenas a primeira fala têm contagens próprias. Para medir a meta C4, compare chamadas e tokens do acolhimento guiado por persona em execuções completas do mesmo conjunto, com contagem de tokens disponível. O orçamento da F5 continua usando o total das três partes. O relatório histórico do dev v1 só tem o total combinado.

Desde a Rodada 64, uma fala vazia do paciente simulado registra uma falha para a persona e torna a avaliação incompleta. Uma resposta explícita como «Não sei.» continua válida. O consumo da chamada permanece no relatório.

Desde a rodada 14, a mediana de turno é a média dos dois valores centrais quando há um número par de medições. O p90 é o primeiro valor que cobre pelo menos 90% dos turnos.

Comandos na ordem da fila, a partir de `base`, com a credencial já presente no ambiente. Em cada execução, usar como `VALOR` o `gasto_acumulado_com_reserva_reais` mais recente. O dev v1 da conversa já foi medido.

```powershell
$env:EVAL_INTERVALO = '1.5'
& './.venv/Scripts/python.exe' -B -m eval.run_conversa --parte teste --versao v1 --gasto-anterior VALOR --saida '../trabalho/entregas/medicoes/conversa_maritaca_reservadas_v1.json'
& './.venv/Scripts/python.exe' -B -m eval.run_orientacoes '../trabalho/teleconsultas_sinteticas.json' dev --gasto-anterior VALOR --saida '../trabalho/entregas/medicoes/orientacoes_maritaca_dev_v1.json'
& './.venv/Scripts/python.exe' -B -m eval.run_orientacoes '../trabalho/teleconsultas_sinteticas.json' teste --gasto-anterior VALOR --saida '../trabalho/entregas/medicoes/orientacoes_maritaca_teste_v1.json'
& './.venv/Scripts/python.exe' -B -m eval.run_conversa --parte dev --versao v2 --gasto-anterior VALOR --saida '../trabalho/entregas/medicoes/conversa_maritaca_dev_v2.json'
```

O novo cálculo de cobertura das orientações exige o mesmo tipo e similaridade lexical. A conferência humana dos itens continua necessária para avaliar fidelidade de sentido, negação e conteúdo completo. Os resultados históricos calculados com a regra anterior usam outro critério de cobertura. Os exemplos de antes e depois ficam pendentes até haver duas versões medidas no dev. A avaliação ao vivo das orientações e o teste da conversa aguardam credencial no ambiente do processo.

Desde a Rodada 66, o avaliador de orientações verifica se há pelo menos um item de gabarito na parte selecionada antes de abrir o relatório ou chamar o modelo. Consultas sem itens esperados continuam válidas dentro de um conjunto que tenha itens de referência. Os conjuntos oficiais têm 20 itens no dev e 38 no teste. Gasto da rodada de R$ 0,00.

Desde a Rodada 22, o relatório de orientações conta números ausentes da fala citada e itens sem fonte profissional em todas as propostas do modelo, inclusive as bloqueadas. Os campos `ok_*` registram os erros nos itens que passaram pelo verificador e continuam sendo usados nas travas da avaliação.

Desde a Rodada 23, o medidor inclui os tokens informados em respostas HTTP de erro. Ele soma esse consumo antes de decidir se cabe uma nova tentativa após um 429. Uma resposta 5xx sem contagem utilizável continua usando a reserva conservadora. A rodada usou respostas HTTP simuladas e acrescentou R$ 0,00 ao acumulado.

Desde a Rodada 24, a cobertura lexical das orientações usa o maior número de pares individuais entre itens aceitos e entradas do gabarito. Cada item pode cobrir uma única entrada, e repetições que sobrarem aparecem como itens sem par. Uma orientação que concentre vários pontos na mesma frase ainda precisa de conferência humana para avaliar a cobertura de conteúdo.

Desde a Rodada 25, quando o gabarito informa uma quantidade, a orientação precisa conter os mesmos números reconhecidos. A regra aceita formas equivalentes como «sete dias» e «7 dias». Unidades, negações e o sentido das instruções continuam sujeitos à conferência humana.

Desde a Rodada 26, cada consulta no relatório inclui `pares_cobertos`. O campo mostra qual orientação passou pelo verificador e cobriu cada entrada do gabarito, com o segmento e a evidência citados. Isso permite conferir manualmente os pares que compõem a contagem de cobertura.

Na Rodada 49, o teste da conversa v1 nas 30 personas reservadas e o dev das orientações encerraram antes de abrir os relatórios. A credencial da Maritaca estava ausente do ambiente do processo. Gasto adicional de R$ 0,00, com R$ 0,74672385 acumulados com reserva. Os dois avaliadores continuam usando a medição própria, com intervalo e reserva por chamada, separada do contador de uso da aplicação.

## Números para o slide

| Data | Fluxo e conjunto sintético | Resultado | Custo estimado | Arquivo |
|---|---|---|---|---|
| 04/12/2026 | Conversa guiada v1 no dev, 8 personas | 8/8 prioridades corretas, 0 subtriagens e 0 imediatos perdidos. Só formulário: 3/8 e 3 imediatos perdidos. | R$ 0,14672385, incluindo o simulador | [Conversa v1 no dev](../entregas/medicoes/conversa_maritaca_dev_v1.json) |
| 04/12/2026 | Extração com S5-br-sp e regras de triagem no holdout2, 40 casos | 39/40 prioridades corretas, 0 subtriagens e 0 imediatos perdidos. | Sem medição no relatório | [Triagem no holdout2](../casos_holdout2_gemini.triagem_maritaca.json) |
| 04/12/2026 | Extração com S5-br-sp e regras de triagem no dev, 60 casos (portão das correções de LGPD, 3 rodadas) | 59/60 com 1 subtriagem na 1ª rodada; 60/60 com 0 subtriagens nas 2 seguintes (código com e sem as correções). 0 imediatos perdidos nas 3. A subtriagem isolada foi variação do modelo. | R$ 0,98 nas 3 rodadas + holdout | Saídas locais do portão (não versionadas) |

Na Rodada 50, os avaliadores da conversa reservada e das orientações no dev
encerraram por ausência da credencial no processo. O portão de troca de modelo
foi exercitado com mock e HTTP simulado. Gasto real de R$ 0,00 na rodada,
com R$ 0,74672385 acumulados com reserva.

Em 04/12, à tarde, o portão de troca de modelo validou as correções de LGPD (PR #21) com a Maritaca S5-br-sp:
- **Rodada completa:** holdout com 39/40, 0 subtriagens e aprovado; dev com 59/60 e 1 subtriagem.
- **Comparação, para separar efeito de código de variação do modelo:** o dev rodou de novo com o código antes e depois das correções e deu 60/60 nos dois, com 0 subtriagens e 0 imediatos perdidos.

Nenhuma resposta de JSON inválido nessas rodadas. Gasto de R$ 1,55731485 (R$ 0,62504585 + R$ 0,20745855 de rodadas interrompidas pelo limite local + R$ 0,72481045). Acumulado com reserva: **R$ 2,49762495**.
