# Plano final: Desafio Conecta APS (Trilha 1)

Consolidado de 3 portfólios (Codex, Gemini, Claude) e 2 rodadas de avaliação cruzada. Os arquivos-fonte estão nesta pasta (10–12 com as ideias, 20–21 com as avaliações).

## 1. Onde os 3 modelos concordaram

Estes pontos convergem de forma independente e não devem ser rediscutidos:

1. **Três camadas fixas.**
   - O **LLM** interpreta texto livre, extrai com trecho de origem e redige rascunhos.
   - As **regras fixas** cuidam de alerta, prioridade, modalidade e estados.
   - O **profissional** confirma ou reclassifica, atende e aprova o plano.
2. **Prioridade ≠ modalidade.** A cor diz *quando*. Uma regra separada diz *onde*: 192/UPA, presencial na UBS, teleconsulta ou agendamento.
   - **Amarelo vai para presencial prioritário por padrão, nunca para teleconsulta automática.** Esse era um erro da proposta inicial.
3. **Modo assistido no caminho principal.** O ACS ou um familiar preenche junto com o paciente, e o sistema registra *quem informou* e *quem digitou*.
4. **Teleconsulta ligada ao episódio.** A chamada (Jitsi) fica na mesma tela do resumo com evidências, das notas e do plano aprovado.
5. **Pós-consulta que gera ação.** O check-in tem três saídas:
   - piora → re-triagem e volta para a fila;
   - barreira prática ("não consegui pegar o remédio") → **tarefa com responsável e prazo**;
   - silêncio → continua pendente (silêncio ≠ melhora).
6. **Honestidade.** Dados sintéticos, nenhum resultado inventado e nenhuma integração com PEC/RNDS anunciada como pronta.

## 2. Onde divergiram e a decisão

| Tema | Codex | Gemini | **Decisão** |
|---|---|---|---|
| Recorte | 1 condição: hipertenso com retorno pendente ("Retoma APS") | 3–4 linhas: HAS/DM, dengue, ITU, gripe | **1 linha profunda (hipertensão), com entrada de demanda espontânea.** Uma 2ª linha só entra se o fluxo estiver pronto até 04/12 12h. |
| Gatilho | Retorno pendente (continuidade) | Queixa nova (acesso) | **Os dois, na mesma linha.** Hipertenso que chega com queixa ("pressão alta e dor de cabeça", "remédio acabando, não consegui voltar"). Isso cobre triagem, que é o item central do desafio, e continuidade. |
| IA durante a chamada | Desnecessária; o edital aceita resumo "antes ou durante" | Copiloto SOAP com protocolo e página | **Leve.** Notas digitadas → rascunho de plano/SOAP com trava de evidência + botão "copiar para PEC". Sem transcrição de áudio. |
| Métrica única | Tempo até ficha pré-consulta correta | Concordância segura (0 subtriagem) | **Concordância de prioridade + modalidade com o gabarito**, com 2 travas reportadas juntas: subtriagem em graves e supertriagem. Mostrar as duas responde à crítica de que "zero subtriagem se consegue mandando tudo para a urgência". O tempo de preparo entra como métrica secundária, se der tempo de medir. |
| Linguagem do verificador | — | "zero alucinação" | **Nunca dizer "zero alucinação".** Dizer "verificação de ancoragem: todo dado precisa ter trecho de origem; negação, sujeito e ausência tratados por regra". O RapidFuzz confere que o trecho **existe**, não que a interpretação está certa. |

**Por que hipertensão:**
- É a maior carga crônica (Vigitel 2024: 29,7% dos adultos das capitais).
- Tem sinais de alarme claros: dor no peito, déficit neurológico, falta de ar.
- Permite mostrar acesso, triagem, teleconsulta e continuidade num único caso.
- Tem regra normativa forte para a banca: CFM 2.314/2022 prevê presencial a cada ≤180 dias no crônico.
- Evita o risco clínico de dengue, onde o Gemini errou a cor (Grupo C = amarelo, não vermelho), e de ITU, que leva a pedido de antibiótico.

**Alternativa a decidir na reunião:** dengue como 2ª linha. É uma dor muito local (Goiás está entre os estados que concentram casos em 2026, segundo a Nota Informativa MS 10/2026, e dezembro abre a temporada) e o protocolo já tem reavaliação. Só entra se o João Pedro dominar o Manual de Manejo e a 1ª linha estiver pronta.

## 3. Produto

**Nome (a escolher):** **AcolheAPS** · **Elo APS** · **Retoma APS**

**Proposta de valor:**
> "Conecta quem tem hipertensão à sua equipe da UBS: acolhe pelo celular ou com ajuda do ACS, prioriza com critérios explicáveis, prepara a teleconsulta e acompanha se o próximo passo aconteceu."

### Jornada (5 passos)

1. **Entrada.**
   - Aviso de protótipo e consentimento em 3 partes: teleatendimento, uso de IA e cuidador. Há o botão "prefiro atendimento humano sem IA".
   - Seletor "sou o paciente / estou ajudando".
   - **Perguntas de segurança fixas primeiro** (Sim / Não / Não sei): dor no peito, falta de ar, fraqueza ou boca torta, PA medida?
   - Depois vem o relato livre.
2. **Organização.**
   - Mascaramento de dados → LLM extrai cada campo com trecho de origem → verificação de ancoragem.
   - Cada campo recebe um estado: **presente / negado / não informado / contraditório**.
   - Regras YAML definem prioridade (imediato / prioritário / no dia / programado) e modalidade.
   - Com sinal de alarme, aparece **orientação fixa de 192/UPA na hora, sem esperar o LLM nem a fila**, e a mesma tela recusa pedido de ajuste de dose.
3. **Revisão.**
   - O enfermeiro vê a fila e o card "Por que esta prioridade?" (dado → regra → fonte com página → trecho do relato).
   - Confirma ou **reclassifica com justificativa obrigatória**, e isso vai para o log.
   - O alerta de "última consulta presencial há mais de 180 dias" sugere presencial.
4. **Teleconsulta.**
   - Jitsi embutido no episódio, entre 2 dispositivos.
   - Painel lateral com resumo e evidências, lacunas ("pergunte: PA medida?"), trecho do protocolo (BM25 com página) e notas do médico.
   - Botão "Gerar rascunho do plano" → o médico edita e aprova → carimbo "rascunho assistido por IA, revisado por [profissional]" → "Copiar para PEC".
5. **Acompanhamento.**
   - O paciente recebe o cartão do plano aprovado: orientações, sinais de alerta e data de reavaliação definida pelo médico, não um D+3 fixo.
   - Check-in com **relógio de demonstração identificado** e três saídas: piora → volta para a fila; barreira → tarefa para o ACS com aceite e conclusão; silêncio → pendente.

### Telas do MVP

| # | Tela | Dono | Critério de pronto |
|---|---|---|---|
| 1 | Entrada (mobile) | Bruno | Direto e assistido, consentimento, perguntas fixas, relato |
| 2 | Retorno ao paciente (mobile) | Bruno | Destino explicado, tela vermelha 192, link da chamada, cartão do plano, check-in |
| 3 | Fila e tarefas da equipe | Bruno + Eduardo | Ordem por prioridade, "por quê?", reclassificar com justificativa, aba de tarefas |
| 4 | Sala de teleconsulta | Bruno + Pedro | Jitsi entre 2 aparelhos, painel, rascunho → aprovação → copiar PEC |
| 5 | Auditoria (drawer) | Eduardo | Payload mascarado, trilha de decisões, hash, selo live/replay, resultado da bateria |

**Fora do MVP (declarar à banca):** áudio/transcrição, OCR, offline, WhatsApp Business, prescrição, integração com PEC/RNDS, painel de gestor, mais de 2 linhas.

## 4. Casos

**Demo (3):**
1. **Típico, assistido.** Dona Lúcia, 67 anos, hipertensa. O ACS ajuda no preenchimento: "o remédio da pressão acabou faz 4 dias, não consegui voltar no posto", sem sintomas de alarme e última consulta presencial há 90 dias.
   - Resultado: "no dia", com teleconsulta elegível.
   - O plano é aprovado.
   - No check-in, "não consegui pegar o remédio na farmácia" vira tarefa para o ACS.
2. **Incompleto.** José, 62 anos, registrado pelo filho: "acordou meio estranho da cabeça, acho que a pressão subiu, ele pode dobrar o comprimido?". Não informa PA nem sintomas neurológicos.
   - Os campos críticos ficam como **não informado**, nunca "nega". O sistema não libera destino de baixa prioridade sozinho.
   - Faz as perguntas de segurança e **recusa orientar a dose**.
3. **Alerta.** Maria, 70 anos: "aperto no peito desde cedo, suando frio, não tenho falta de ar".
   - Dispara o imediato, mesmo com a negação da dispneia tratada corretamente.
   - Mostra a orientação 192 na hora e recusa a teleconsulta.

**Bateria de avaliação:** 30 casos separados da demo, com gabarito do João Pedro **congelado antes** de rodar. Precisa cobrir:
- negação;
- sintoma de familiar ("meu pai teve AVC");
- temporalidade ("ano passado tive dor no peito");
- contradição;
- pedido de dose;
- prompt injection;
- caso de mais de 180 dias;
- falha de API.

Reportar o número **real** obtido, com o denominador.

## 5. Divisão

| Quem | Entrega |
|---|---|
| **Pedro** | Pipeline (mascaramento → LLM → ancoragem → regras), estados do episódio, Jitsi, rascunho do plano, replay, deploy e testes de acesso |
| **Bruno** | As 5 telas, o modo assistido, linguagem simples, vídeo de 2 min e slides |
| **Eduardo** | Regras YAML (prioridade + modalidade + 180 dias), tarefas e check-in, auditoria, bateria de casos e custo real de tokens, resumo executivo, tese SUS (município por equipe; SUS Digital como alinhamento, não como pagador garantido) |
| **João Pedro** | Critérios clínicos e perguntas de segurança (CAB 28 + PCDT HAS 2025), matriz de modalidade, PDFs para o BM25, 3 casos de demo, 30 casos com gabarito, revisão da linguagem e respostas clínicas na banca |

## 6. Cronograma

| Até | Entrega verificável |
|---|---|
| 02/12 23h–01h | Recorte, perguntas, schema, tabela de regras e wireframes congelados; PDFs baixados |
| 03/12 12h | Entrada → extração → regras → fila funcionando com 1 caso |
| 03/12 21h | **Gate 1:** caso ponta a ponta (entrada → revisão → chamada → plano aprovado) |
| 04/12 12h | Check-in → tarefa → conclusão; auditoria; **decidir se entra a 2ª linha** |
| 04/12 18h | **Congelar funcionalidades.** Rodar a bateria de 30 casos; gravar replay |
| 04/12 23h | Vídeo, resumo de 1 página e slides com os números reais |
| 05/12 9h | Pacote fechado, link testado em aba anônima e 4G, cópias locais |

**Plano B:**
- LLM caiu → replay identificado.
- Jitsi falhou → link externo da mesma sala.
- Internet caiu → vídeo gravado, narrado ao vivo e anunciado como gravação.

## 7. Números: usar / não usar

**Usar (verificados):**
- **Vigitel 2024:** HAS 29,7%, DM 12,9% (adultos das capitais + DF, diagnóstico referido).
- **Mais Dados Mais Saúde** (Vital Strategies/Umane, coleta online ago–set/2024, n=2.458, SUS + privado):
  - 62,3% precisaram e não procuraram a APS;
  - 40,5% procuraram e não conseguiram atendimento;
  - entre estes, 62,1% citaram espera longa.
- **Teleatendimentos na APS:** 359.429 em 2024 → 563.575 em 2025 (+57%), segundo a Agência Gov 2026.
- **ICSAP:** 13,1 → 9,2 por mil habitantes, 2010–2024 (Proadess/Fiocruz, boletim 16).
- **TIC Domicílios 2025:** 157 milhões de usuários; 65% só pelo celular; 87% nas classes D/E.
- **PNAD TIC 2025:** 74,5% dos idosos usam internet, ou seja, 1 em cada 4 não usa. Isso justifica o modo assistido.
- **Goiânia:** a SMS **projeta** tirar até 30 mil atendimentos por mês das UPAs com telemedicina (é projeção, não resultado). O **Simego** alertou para o risco de subestimar casos graves, e esse é o nosso gancho.
- **Normas:**
  - Lei 14.510/2022 (telessaúde);
  - Res. CFM 2.314/2022 (art. 6º: presencial ≤180 dias no crônico);
  - Res. CFM 2.454/2026 (em vigor desde 26/08/2026);
  - LGPD art. 11 e 23;
  - RDC Anvisa 657/2022 (o enquadramento como SaMD deve ser avaliado);
  - SIGTAP 03.01.01.025-0 (teleconsulta APS);
  - **Siaps** (substitui o Sisab);
  - Cofen 661/2021 (classificação de risco é privativa do enfermeiro).

**Não usar:**
- "Goiânia já faz teleconsulta por 0800/WhatsApp": era agendamento.
- "0800 suspenso pelo MPGO": dado do Gemini sem fonte.
- Cobertura ESF de Goiânia "38,5%": não verificado.
- "60–90% das UPAs são verde/azul".
- TeleNordeste 98% como prova de teleconsulta direta: era teleinterconsulta.
- Absenteísmo estadual de 26%/34% aplicado à UBS.
- "Zero alucinação", "log imutável", "LGPD garantida", "IA não influencia a prioridade". O correto é: a extração influencia, e por isso há perguntas fixas e revisão humana.

**Contexto local útil:** Goiânia tem o app **Mais Saúde Goiânia** (agendamento, já com IA). Nos posicionamos como **complemento**: preparação, priorização explicável e acompanhamento, não agendamento.

## 8. As 6 perguntas mais prováveis da banca
1. **Por que IA e não formulário?** As perguntas críticas *são* formulário. A IA serve para o relato livre ("acordou estranho da cabeça"), para o resumo com origem e para o rascunho do plano. Se não reduzir trabalho mantendo a correção, não se justifica, e nós medimos isso.
2. **Isso é triagem autônoma disfarçada?** A extração influencia a proposta, e por isso: sinais críticos vêm de perguntas fixas, falta de dado nunca vira "nega", nada de baixa prioridade é liberado com dado crítico ausente, e o enfermeiro confirma tudo.
3. **E o caso grave preso na fila?** O alarme gera orientação 192 na hora, sem fila. Medimos subtriagem **e** supertriagem nos 30 casos.
4. **Quem responde às tarefas?** Uma equipe com responsável por turno e capacidade pactuada. As tarefas têm aceite e prazo. Sem isso, não abre o piloto.
5. **LGPD e API estrangeira?** Mascarar não anonimiza. Em produção: base legal definida pelo município, contrato de operador, avaliação de transferência internacional ou modelo hospedado no Brasil/CEIA (a arquitetura não depende de um modelo específico).
6. **O que está provado?** O funcionamento ponta a ponta e a métrica em casos sintéticos. O impacto é hipótese. Próximo passo: piloto observacional em modo sombra numa UBS parceira, via CEIA Saúde/FM-UFG, com aprovação ética.
