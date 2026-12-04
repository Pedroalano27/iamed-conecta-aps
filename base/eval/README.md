# Portão de troca de modelo da triagem

Execute a partir de `base`, com apenas dados sintéticos. O comando entrega as
métricas em JSON e sai com código 1 se houver subtriagem, emergência perdida,
queda de acerto superior a 2 pontos percentuais em qualquer conjunto ou uma
avaliação interrompida. Erros de configuração saem com código 2.

```powershell
$env:LLM_PROVIDER = 'mock'
& '.venv/Scripts/python.exe' -B -m eval.portao --gasto-max 0
```

O mock roda a triagem com os dados do formulário. No conjunto completo, é
esperado que reprove. Execute a avaliação real com a credencial já presente no
ambiente do processo e o NER local ativo na porta 8766.

```powershell
$env:LLM_PROVIDER = 'maritaca'
$env:MARITACA_MODEL = 'S5-br-sp'
& '.venv/Scripts/python.exe' -B -m eval.portao --gasto-max 5 --gasto-anterior 0.74672385
```

Use o acumulado com reserva mais recente de `PROMPTS_RESULTADOS.md` em
`--gasto-anterior` e registre o novo acumulado do JSON ao final. O avaliador
reserva verba antes de cada chamada, incluindo novas tentativas, e aplica o
teto acumulado de R$ 30 da F5. As tarifas padrão são as da família S5, sem
descontos. [Preços da Maritaca](https://docs.maritaca.ai/en/precos)

`linha_de_base.json` vincula cada meta ao relatório histórico e ao hash do
conjunto. O dev usa 60 casos e a referência Gemini de 100%. O holdout usa 40
casos e a referência Maritaca de 97,5%. As metas são avaliadas por conjunto e
usam as regras de triagem em vigor. O resultado mede concordância com os
gabaritos sintéticos.
