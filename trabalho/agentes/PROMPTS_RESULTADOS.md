# Avaliação dos prompts com Maritaca

| Prompt | Versão | O que mudou | Dev | Teste | Latência | Tokens de entrada / saída | Custo estimado |
|---|---|---|---|---|---|---|---|
| `SISTEMA_ACOLHIMENTO` | v1 (atual) | Linha de base preparada com S5-br-sp | Pendente · 8 personas novas | Pendente · 30 personas reservadas | Pendente | 0 / 0 medidos | R$ 0,00 em avaliações |

**Acumulado das avaliações da noite** · 0 chamadas, 0 tokens de entrada, 0 de saída, R$ 0,00. A credencial estava ausente no ambiente da rodada 12. O smoke real informado pelo Pedro foi uma verificação do provedor anterior à avaliação; o consumo dele não foi informado.

Estimativa pela tarifa padrão do S5-br-sp, sem aplicar descontos de cache ou horário. Entrada a R$ 0,65 e saída a R$ 3,25 por milhão de tokens. O avaliador inclui as novas tentativas e registra uma reserva conservadora quando uma falha deixa incerto o consumo. [Preços da Maritaca](https://docs.maritaca.ai/en/precos)

## Protocolo da conversa guiada

1. Medir a v1 nos dois conjuntos com a credencial da Maritaca já presente no ambiente do processo e com o NER local na porta 8766. Reservar as saídas detalhadas de teste para a conferência final, após escolher a versão com o dev.
2. Rodar a candidata só no dev e revisar exemplos sintéticos, uma mudança no prompt por vez. Comparar a v1 e a candidata no teste após encerrar os ajustes. As 30 personas de teste já existiam e o novo conjunto dev tem oito personas inéditas.
3. Conferir se todos os casos foram avaliados, com zero subtriagens e zero imediatos perdidos, e manter os filtros de saída. Registrar também supertriagens, perguntas fixas refeitas, respostas bloqueadas e a latência. A simulação usa o próprio Sabiá para as falas sintéticas e as regras atuais como gabarito de prioridade.
4. Após cada execução, registrar aqui o consumo e levar `gasto_acumulado_com_reserva_reais` à próxima chamada como `--gasto-anterior`. O avaliador usa a tarifa padrão e interrompe antes de iniciar uma chamada que possa exceder o teto de R$ 150.

Comandos a partir de `base` para a linha de base, quando houver credencial herdada. No segundo comando, substituir `VALOR` pelo acumulado da primeira execução.

```powershell
$env:EVAL_INTERVALO = '1.5'
& './.venv/Scripts/python.exe' -B -m eval.run_conversa --parte dev --gasto-anterior 0 --saida '../trabalho/agentes/conversa_dev_v1.resultado.json'
& './.venv/Scripts/python.exe' -B -m eval.run_conversa --parte teste --gasto-anterior VALOR --saida '../trabalho/agentes/conversa_teste_v1.resultado.json'
```

Os exemplos de antes e depois ficam pendentes até haver duas versões medidas no dev.
