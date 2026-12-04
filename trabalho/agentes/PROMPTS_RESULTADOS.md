# Avaliação dos prompts com Maritaca

| Prompt | Versão | O que mudou | Dev | Teste | Latência | Tokens de entrada / saída | Custo estimado |
|---|---|---|---|---|---|---|---|
| `SISTEMA_ACOLHIMENTO` | v1 (atual) | Linha de base com S5-br-sp (medida pelo Claude, 04/12 03h) | **8/8 corretos, 0 subtriagem, 0 imediatos perdidos** (só formulário: 3/8 e 3 perdidos; primeira fala: 7/8 e 1 perdido); 3 vezes 192 na conversa; 1 resposta bloqueada | Pendente · 30 personas reservadas | turno: mediana 5,0 s, p90 7,9 s | 74.439 / 30.258 (inclui o simulador) | R$ 0,15 |

**Acumulado das avaliações da noite** · 0 chamadas, 0 tokens de entrada, 0 de saída, R$ 0,00. A credencial estava ausente no ambiente das rodadas 12 a 14. O smoke real informado pelo Pedro verificou o provedor antes da avaliação. Seu consumo segue sem registro.

Estimativa pela tarifa padrão do S5-br-sp, sem aplicar descontos de cache ou horário. Entrada a R$ 0,65 e saída a R$ 3,25 por milhão de tokens. O avaliador inclui as novas tentativas e registra uma reserva conservadora quando uma falha deixa incerto o consumo. [Preços da Maritaca](https://docs.maritaca.ai/en/precos)

## Protocolo da conversa guiada

1. Medir a v1 nos dois conjuntos com a credencial da Maritaca já presente no ambiente do processo e com o NER local na porta 8766. Reservar as saídas detalhadas de teste para a conferência final, após escolher a versão com o dev.
2. Rodar a candidata só no dev e revisar exemplos sintéticos, uma mudança no prompt por vez. Comparar a v1 e a candidata no teste após encerrar os ajustes. As 30 personas de teste já existiam e o novo conjunto dev tem oito personas inéditas.
3. Conferir se todos os casos foram avaliados, com zero subtriagens e zero imediatos perdidos, e manter os filtros de saída. Registrar também supertriagens, perguntas fixas refeitas, respostas bloqueadas e a latência. A simulação usa o próprio Sabiá para as falas sintéticas e as regras atuais como gabarito de prioridade.
4. Após cada execução, registrar aqui o consumo e levar `gasto_acumulado_com_reserva_reais` à próxima chamada como `--gasto-anterior`. O avaliador usa a tarifa padrão e interrompe antes de iniciar uma chamada que possa exceder o teto de R$ 150.

Desde a rodada 13, o simulador registra o 192 do formulário e o 192 da conversa em contagens próprias. A avaliação de prioridade da conversa termina no momento do alerta, antes de qualquer extração posterior para a equipe. Nos demais casos, as perguntas fixas fazem parte do contexto da extração e o relato contém as falas livres, com uma fala por linha. A latência de turno inclui a chamada que retoma a conversa após a confirmação. A latência HTTP conta separadamente as chamadas à Maritaca.

Desde a rodada 14, a mediana de turno é a média dos dois valores centrais quando há um número par de medições. O p90 é o primeiro valor que cobre pelo menos 90% dos turnos.

Comandos a partir de `base` para a linha de base, quando houver credencial herdada. No segundo comando, substituir `VALOR` pelo acumulado da primeira execução.

```powershell
$env:EVAL_INTERVALO = '1.5'
& './.venv/Scripts/python.exe' -B -m eval.run_conversa --parte dev --gasto-anterior 0 --saida '../trabalho/agentes/conversa_dev_v1.resultado.json'
& './.venv/Scripts/python.exe' -B -m eval.run_conversa --parte teste --gasto-anterior VALOR --saida '../trabalho/agentes/conversa_teste_v1.resultado.json'
```

Os exemplos de antes e depois ficam pendentes até haver duas versões medidas no dev.
