# Pitch (8 min) e vídeo (≤2 min): rascunho

Segue a estrutura do Guia das Equipes (ebook) e os critérios do edital. Número final, com o modelo da demo (Maritaca S5): 97,5% no holdout2 e 92,5% no holdout 1 (40 casos nunca vistos cada), com 0 emergências perdidas e 0 subtriagem. O Gemini fez 95% e 90% nos mesmos conjuntos.

> Regra do ebook: diferenciar **evidência** (o que medimos em casos sintéticos) de **hipótese** (o que esperamos no piloto). Não inventar resultados.

## Pitch: 8 slides em 8 minutos

| # | Tempo | Slide | Fala (resumo) | Critério |
|---|---|---|---|---|
| 1 | 0:00–0:30 | **Abertura** | "Dona Lúcia, 67 anos, hipertensa. A pressão deu 18 por 11 e ela não sabe se vai à UPA, à UBS ou espera. Hoje essa dúvida é resolvida no telefone, na fila ou não é resolvida." | Impacto |
| 2 | 0:30–1:20 | **Problema** | 24% dos adultos de Goiânia têm hipertensão (Vigitel 2023). Em 2025, 4.969 internações cardiovasculares **evitáveis pela APS**, R$18,2 mi e 426 óbitos (SIH/SUS). A equipe recebe relatos soltos e decide sem PA, sem os sinais de alarme e sem saber quando foi a última consulta. | Impacto (20) |
| 3 | 1:20–2:10 | **Solução** | "Para a pessoa com hipertensão e a equipe da UBS, o AcolheAPS faz o acolhimento digital: pergunta os alarmes, organiza o relato com evidência, classifica por regra do Ministério e leva à teleconsulta só quando é seguro, **diferente** de um chatbot que dá conselho ou de um formulário que perde o que a pessoa conta." | Impacto |
| 4 | 2:10–3:10 | **Como a IA funciona** | Diagrama em 4 caixas: **Alarme → 192** (sem IA) · **LLM extrai** fatos com trecho literal · **regras fixas** (CAB 28/37, CFM 2.314) decidem prioridade e local · **humano** revisa. Mais o NER próprio (BERTimbau) que mascara os dados antes do LLM e o rascunho pós-consulta ancorado na fala do médico. | IA (15) |
| 5 | 3:10–5:10 | **Demo ao vivo** (2 min) | Três casos, como pede o ebook: típico, incompleto e de alerta. Veja o roteiro abaixo. | MVP (20) |
| 6 | 5:10–6:10 | **Impacto e testes** | Tabela de 3 colunas no holdout de 40 casos nunca vistos: formulário 62,5% e 7 emergências perdidas; palavras-chave 62,5% e 6; **AcolheAPS 97,5% e 0** (holdout 1: 92,5% e 0). Dois modelos diferentes (Maritaca e Gemini) dão resultado parecido, porque quem decide é a regra e não o LLM. **Conversa guiada** (8 pacientes simulados, Maritaca): o formulário sozinho perdeu as 3 emergências; a conversa achou as 3 e mandou ligar 192. NER: 98% dos nomes contra 0% da regex. Rascunho: 94,7% dos itens, 0 doses inventadas aprovadas. **Mostrar os erros que restam** (divergências de regra com a Medicina). | IA + Impacto |
| 7 | 6:10–7:10 | **Viabilidade e segurança** | Custo **medido**: R$0,017 por acolhimento, R$0,013 por teleconsulta, cerca de R$32/mês por UBS. Uma internação evitada paga 9 anos. Ajuda no indicador **C5** do cofinanciamento (consulta remota conta). Exporta SOAP para o PEC. Roda no servidor do município; LLM local como plano B. LGPD: sala de espera, concordância dos dois, ASR local, áudio descartado, mascaramento antes do LLM, auditoria com hash sem conteúdo, RIPD pronto. A IA só **sobe** a prioridade. Protótipo **não validado**. | Viabilidade (15) + Segurança (15) |
| 8 | 7:10–8:00 | **Fechamento** | Escala: a linha de cuidado é um arquivo YAML (diabetes e gestação vêm a seguir), funciona em qualquer município com e-SUS. Pedido: piloto em 1–2 UBS com o CEIA Saúde, medindo o tempo até o primeiro contato. Apresentar a equipe: 3 pesquisadores de IA do CEIA e 1 de Medicina. | Escala (10) + Pitch |

### Roteiro da demo (2 min, com plano B em vídeo e `LLM_PROVIDER=replay`)
1. **Caso de alerta (20 s):** no celular, a paciente toca "Sim" em "dor no peito" e aparece **"Ligue 192 agora"** na hora, antes de qualquer IA.
2. **Caso típico (40 s):** Dona Lúcia fala por voz: "deu 18 por 11, tô com dor de cabeça leve, não tenho falta de ar".
   - A tela mostra os fatos para ela confirmar: PA 180x110, dor de cabeça leve, nega falta de ar.
   - Na fila da enfermagem aparece **prioritário**, local UBS presencial, com as evidências grifadas.
3. **Caso incompleto (30 s):** "acho que tô com a visão meio embaçada, não sei". O campo fica **contraditório**, a prioridade sobe e aparecem as **lacunas** com a pergunta sugerida. A enfermeira não consegue baixar a prioridade sem justificar.
4. **Teleconsulta (30 s; vídeo gravado antes, porque a chamada ao vivo depende de dois aparelhos):**
   - o paciente espera na sala de espera; o médico admite; aparece "Transcrição ligada" nas duas telas;
   - ao encerrar, a transcrição (médico e paciente separados), o **resumo para o médico** e as **orientações para o paciente** aparecem sozinhos em cerca de 30 s;
   - "Conferir trecho" leva à fala exata;
   - um item com "5 mg" que ninguém falou aparece **bloqueado**;
   - um trecho inaudível vira **[PENDENTE]** e trava a aprovação;
   - o médico edita e aprova; o modal de confirmação reforçada aparece se ele não editar nada;
   - publicado, a orientação aparece no celular do paciente, no mesmo link; o envio fica registrado na **auditoria**.

## ENSAIO: trabalhar muito a ESCALABILIDADE (pedido do Pedro, 04/12)
Pergunta provável da banca: "por que só hipertensão? Isso escala?". A resposta tem que sair firme e com números:
- **Foco é escolha, não limite:** HAS é a condição crônica mais comum na APS; começamos com profundidade e segurança validada (alarme → 192 sem IA, a prioridade só sobe, evidência literal, 0 subtriagem nos testes).
- **A maior parte da plataforma já é genérica:** identificação, fila, multi-UBS, teleconsulta com transcrição, orientações aprovadas, check-in, lembretes, painel e mascaramento de dados. O que é de HAS: o questionário, os campos extraídos e as regras, que ficam em configuração e num módulo próprio. A próxima linha (diabetes, par do HIPERDIA) entra trocando a configuração e as regras **validadas por médico**, sem reescrever o sistema.
- **Números para o slide** (o agente de escala produz em `trabalho/entregas/ESCALABILIDADE.md`): custo por acolhimento com a Maritaca, custo por UBS/mês, capacidade medida em teste de carga e o caminho de implantação (Docker, multi-UBS, PEC/e-SUS, FHIR/RNDS).
- **Queixa fora da linha de cuidado:** pendente de revisão do Godoy (ver `PERGUNTAS_GODOY.md`). Até lá, a resposta é "os alarmes universais valem para todos; o resto, a equipe avalia".
- Ensaiar esta resposta em voz alta até caber em 30 segundos.

## Perguntas difíceis (respostas curtas)
1. **Por que IA e não um formulário?**
   - O formulário sozinho acertou 62,5% no holdout2 e perdeu 7 emergências. O que a pessoa conta com as próprias palavras ("tô vendo embaçado") não cabe em checkbox.
   - A IA só lê. Quem decide é a regra e o humano.
2. **E se a IA errar?**
   - Alarme no formulário vai ao 192 sem IA.
   - A IA só sobe a prioridade.
   - Tudo o que ela extrai traz o trecho literal, e o que não está no texto é bloqueado.
   - Só a enfermagem baixa a prioridade, com justificativa.
3. **Quanto custa e quem paga?** Medido: R$0,017 por acolhimento e R$0,013 por teleconsulta; cerca de R$32/mês de IA por UBS. Paga o município (custeio da APS), e o app mira o indicador C5 do cofinanciamento federal. Com LLM local, o custo de token é zero.
4. **Funciona sem internet?**
   - O paciente precisa de internet para usar o app, mas o modo assistido (ACS ou UBS) cobre quem não tem.
   - O LLM pode rodar local no servidor do município.
5. **Integra com e-SUS/PEC?** No MVP, a equipe exporta um texto SOAP pronto para revisar e registrar no PEC (com a orientação aprovada e o resumo da teleconsulta). Envio automático pela integração oficial (LEDI) ou FHIR/RNDS fica para o piloto: quem registra é o profissional, depois de revisar.
6. **Quem validou clinicamente?**
   - Ninguém ainda: é protótipo. As regras vêm do CAB 28/37 com página citada, e o integrante de Medicina revisou.
   - O piloto prevê validação com enfermeiros e médicos da APS.
7. **Como protege os dados?**
   - NER próprio e regex antes do LLM.
   - Sala de espera e concordância do médico e do paciente antes de transcrever.
   - Transcrição por ASR local; o áudio é descartado e não sai do servidor.
   - Auditoria encadeada por hash.
   - Plano pago sem treino com os dados, ou modelo local.
   - RIPD preliminar.
8. **Por que vocês?** Somos pesquisadores de IA do CEIA-UFG com pesquisa em **detecção de alucinação de LLM**, que é exatamente o verificador de evidência do produto, e temos um integrante de Medicina.

## Vídeo (até 2:00), gravar com OBS em 1080p
| Tempo | Cena | Texto/narração |
|---|---|---|
| 0:00–0:12 | Tela preta com números | "Em Goiânia, 4.969 internações cardiovasculares evitáveis em 2025." |
| 0:12–0:30 | Celular: alarme → "Ligue 192" | "Sinal de alarme? 192 na hora, sem IA no meio." |
| 0:30–0:55 | Voz → fatos para confirmar → fila com evidência grifada | "A IA organiza o relato e mostra de onde tirou cada informação." |
| 0:55–1:15 | Caso incompleto: lacunas + reclassificação com justificativa | "Na dúvida, sobe a prioridade. Só o humano baixa." |
| 1:15–1:40 | Teleconsulta: sala de espera → encerrar → resumo do médico e orientações; item bloqueado, [PENDENTE], aprovação; o celular recebe | "A consulta vira resumo e orientação sozinha. Nada chega ao paciente sem a aprovação do médico." |
| 1:40–1:52 | 1 tela de métricas | holdout 97,5% e 0 emergências perdidas; NER 98%; R$0,017 por acolhimento |
| 1:52–2:00 | Nome + equipe + aviso | "AcolheAPS: protótipo não validado clinicamente, dados 100% sintéticos." |
