# MedGemma 2 no AcolheAPS: viabilidade (04/12, 10h)

## O que é
- Lançado pelo Google em **03–04/12/2026**, sobre o Gemma 4. São pesos abertos sob os termos **HAI-DEF**, com download liberado depois de aceitar os termos.
- **Tamanhos:**
  - **E4B:** compacto, cerca de 4,5B efetivos, feito para celular e notebook;
  - **26B-A4B:** MoE com cerca de 3,8B ativos, para servidor.
- **Contexto:** 128K validado.
- **Entrada:**
  - os dois tamanhos leem texto e imagem;
  - só o E4B lê áudio, em trechos de até 30 s, sem captura ao vivo.
- **Capacidades novas:** chamada de ferramentas, consultas FHIR e SQL, cálculo clínico em Python e citação de fontes fornecidas (por exemplo, protocolos).
- **No Ollama:**
  - `medgemma2:e4b-q4_K_M` = 6,6 GB;
  - `e4b-q8_0` = 9 GB;
  - `26b-q4_K_M` = 19 GB.
- **Ressalvas públicas:**
  - os benchmarks são do próprio Google;
  - a versão de celular não tem número de acurácia publicado;
  - as avaliações foram **principalmente em inglês**, sem lista de idiomas suportados;
  - o card diz que o modelo é "ponto de partida para desenvolvedores, não ferramenta clínica" e exclui saúde mental.

## Encaixe no nosso código
**Custo de integração: zero linhas.** Já temos o provedor `ollama` em `base/app/llm.py`, com saída JSON forçada por schema (`format: schema`). Basta:

```
LLM_PROVIDER=ollama  LLM_MODEL=medgemma2:e4b-q4_K_M
```

Pontos ainda abertos:
- `eval/portao.py` só aceita `mock` e `maritaca`; a medição seria com `eval/run_eval.py`, como foi feito com o Qwen;
- o pedido de ferramentas e FHIR **não** usamos: a nossa regra clínica é determinística, em YAML, e o LLM só extrai fatos.

## Hardware
| Onde | Cabe? |
|---|---|
| Notebook do Pedro: RTX 4050 com 6 GB (2,5 GB já ocupados por NER e ASR) e 16 GB de RAM | E4B q4 (6,6 GB) **não cabe inteiro na GPU**: parte roda na CPU e fica lento (o Qwen 7B já levava cerca de 31 s por caso). 26B: não. |
| Servidor municipal com GPU de 24 GB | E4B folgado; 26B q4 (19 GB) cabe |
| Celular | Existe uma versão LiteRT de 4 a 5 GB, mas sem acurácia publicada: fora de questão para triagem |

## Onde agregaria (nota da banca)
| Critério | Ganho possível | Condição |
|---|---|---|
| Viabilidade e escala | Plano B local mais forte: um modelo **médico** aberto em vez de um genérico (Qwen 7B), com dados que não saem da UBS e custo por token zero | Medir antes |
| Uso de IA | "Avaliamos o modelo médico aberto lançado nesta semana", com número próprio em português | Medir antes |
| Segurança e LGPD | Mesmo ganho do Qwen local; nada novo | — |

## Riscos
1. **Português não validado.** O nosso caso é relato coloquial em pt-BR. O Sabiá da Maritaca foi treinado para isso; o MedGemma, não.
2. **Faltam 23 h para o congelamento.** Trocar o provedor principal agora vai contra a regra "nada de mudança grande depois de sexta à noite". O vídeo e a demo seguem com Maritaca e replay.
3. **Termos HAI-DEF.** O Pedro precisa ler e aceitar os termos e a política de uso proibido antes do download. Responsabilidade clínica e regulatória é nossa, o que já vale para qualquer LLM.
4. **GPU do notebook dividida.** Rodar a avaliação na GPU compete com o NER e o ASR da demo. Tem de ser rodada com hora marcada, longe da gravação das 15h.

## Recomendação
**Não trocar o principal. Fazer um teste curto como candidato a plano B local.**
1. **Download:** `ollama pull medgemma2:e4b-q4_K_M` (6,6 GB), depois que o Pedro aceitar os termos HAI-DEF.
2. **Medição:** rodar `eval/run_eval.py` com `LLM_PROVIDER=ollama`, primeiro no dev (60 casos) e, se passar, no holdout2 (40), com custo de R$ 0. Comparar com o Qwen 7B:

   | Conjunto | Qwen 7B |
   |---|---|
   | dev | 95% de concordância, 0 subtriagens, 0 emergências perdidas |
   | holdout2 | 87,5%, 0 subtriagens, 0 emergências perdidas, cerca de 34 s por caso |

3. **Regra de adoção:** só substitui o Qwen no plano B se tiver **0 subtriagens e 0 emergências perdidas** nos dois conjuntos e concordância de pelo menos a do Qwen.
4. **Resultado:**
   - se passar, uma linha no pitch, no dossiê (§2) e na arguição ("plano B local com modelo médico aberto, medido em pt-BR");
   - se falhar, também é número: "testamos e o modelo médico em inglês perde para o genérico em português", o que reforça a escolha pela Maritaca.

Tempo estimado: download de 10 a 20 min e de 60 a 90 min de avaliação no notebook (100 casos × 35–50 s).

## Teste (04/12, 11h45–12h15): papel de "organizador clínico", não de conversa
Decisão do Pedro:
- a Maritaca continua guiando a conversa com o paciente;
- o MedGemma entra para **organizar e definir as decisões, as orientações e os alinhamentos médicos** depois da teleconsulta, ou seja, o rascunho de orientações (`app/orientacoes.py`).

**Como foi medido:**
- `medgemma2:e4b-q4_K_M` (6,6 GB) no Ollama local;
- as mesmas 12 teleconsultas sintéticas (`trabalho/teleconsultas_sinteticas.json`, 58 itens de gabarito), o mesmo prompt, as mesmas travas e a mesma pontuação de `eval/run_orientacoes.py`;
- custo de R$ 0.

**Hardware:** 39 de 43 camadas na GPU de 6 GB; cerca de 1,5 a 2 min por consulta.

**Referências:**

| Modelo | dev (tc01–04) | teste (tc05–12) | Travas |
|---|---|---|---|
| Gemini 3.1 flash-lite | 90% | 94,7% | 0 itens de fala do paciente e 0 números inventados aprovados |

**Resultado:** `trabalho/entregas/medgemma2_orientacoes_resultado.json`. O resumo vem abaixo, quando terminar.

### Resultado (12h15): não serve hoje como organizador de orientações
| | MedGemma 2 E4B q4 (local) | Gemini 3.1 flash-lite (referência) |
|---|---|---|
| Consultas com resposta válida | **4 de 12** (8 com JSON vazio ou quebrado) | 12 de 12 |
| Recall nas consultas válidas | **27,8%** (5 de 18 itens) | 90% no dev, 94,7% no teste |
| Itens "ok" fora do gabarito | 16 de 21 | 1 |
| Fala do paciente ou número inventado aprovados | 0 (as travas seguraram) | 0 |
| Tempo por consulta | cerca de 111 s (GPU de 6 GB) | cerca de 3 s |

**Leitura:**
- As travas funcionaram: nada perigoso passou.
- O modelo, porém, erra o formato na maioria das vezes e, quando acerta, cobre pouco do que o médico disse. Tende a escrever orientações genéricas, fora do que foi falado.

**Causa provável, ainda não confirmada:** o Ollama usa contexto padrão de 4.096 tokens, e as nossas transcrições, com o prompt, podem passar disso. Também pode haver interação do modo "thinking" do Gemma 4 com a saída por schema.

**Para tentar depois da entrega:** `options.num_ctx=16384`, sem thinking. Só um ajuste no `_ollama_json`, mexendo no código do F6.

**Decisão:**
- fica fora do produto e do pitch como componente;
- na arguição, vale como evidência: "testamos o modelo médico aberto lançado esta semana, localmente e com as mesmas travas. Ele não bateu o nosso pipeline em pt-BR. O desenho troca de modelo por variável e as travas valem para qualquer modelo".
