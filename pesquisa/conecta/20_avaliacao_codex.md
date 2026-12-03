**Meu voto é por um produto de continuidade do cuidado com recorte estreito: Retoma APS, para pessoas com hipertensão conhecida e retorno pendente.** A melhor fusão aproveita a continuidade de C2, a entrada assistida de B2/C3 e a preparação da teleconsulta de B3. Eu descartaria a proposta de juntar quatro linhas clínicas, transcrição, funcionamento offline e integração SUS nas mesmas 60 horas.

Li os quatro arquivos. As notas abaixo avaliam **as propostas escritas e sua viabilidade nessa janela**; não representam inspeção do código, validação clínica ou julgamento de uma demonstração já realizada. Nenhum arquivo foi criado ou editado.

1. **Aplicando os critérios do edital aos seis conceitos de B e C**

Todas as notas por critério estão em **0–100**. A última coluna aplica os pesos oficiais.

- **R:** relevância e impacto, 20 pontos.
- **MVP:** qualidade e funcionamento, 20.
- **IA:** pertinência da IA, 15.
- **V:** viabilidade de implantação, 15.
- **S:** segurança, ética, LGPD e risco, 15.
- **E:** escalabilidade e sustentabilidade, 10.
- **P:** pitch e respostas, 5.

| Conceito | R | MVP | IA | V | S | E | P | Total ponderado |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **B1 — AcolheLinha APS** | 86 | 55 | 78 | 48 | 40 | 60 | 70 | **62,6** |
| **B2 — Território TeleAPS** | 90 | 48 | 66 | 40 | 42 | 55 | 76 | **59,1** |
| **B3 — CicloSOAP APS** | 78 | 67 | 84 | 56 | 52 | 68 | 74 | **68,3** |
| **C1 — Ponte APS** | 86 | 62 | 78 | 52 | 47 | 60 | 76 | **66,0** |
| **C2 — Linha de Cuidado Contínuo** | 84 | 76 | 68 | 64 | 63 | 68 | 64 | **71,3** |
| **C3 — Copiloto do Acolhimento** | 80 | 74 | 82 | 64 | 62 | 62 | 70 | **71,7** |

**B1 — AcolheLinha APS.**  
**Mais forte:** torna visível a jornada completa, incluindo modalidade de atendimento e retorno após a consulta.  
**Falha mais grave:** vende uma segurança que a arquitetura não demonstra. “RapidFuzz bloqueia qualquer dado inexistente” e “provando zero alucinação” são afirmações indefensáveis. Uma extração semanticamente errada pode passar com uma citação perfeitamente existente. Soma-se um escopo clínico amplo demais, incluindo dengue e descompensações.  
**Decisão: fundir.** Preservar estados da jornada, explicação e revisão; descartar as quatro linhas e as promessas absolutas.

**B2 — Território TeleAPS.**  
**Mais forte:** enfrenta exclusão digital e reconhece o território como parte do cuidado.  
**Falha mais grave:** pressupõe disponibilidade, equipamento, capacitação e atribuições do ACS. Acrescenta armazenamento clínico offline, sincronização, áudio, sinais vitais, teleconsulta e revisitas sem demonstrar capacidade operacional. Sinais vitais registrados também podem estar incorretos; sua presença não confere “altíssima segurança”.  
**Decisão: fundir somente a entrada assistida.** Descartar o produto territorial completo nesta edição.

**B3 — CicloSOAP APS.**  
**Mais forte:** a IA tem tarefa útil e delimitável: preparar informação e organizar notas para revisão.  
**Falha mais grave:** trata copiar SOAP como adoção imediata, trabalho existente como capacidade disponível e agendamento automático como continuidade garantida. “Zerar retornos perdidos” não é uma consequência demonstrável de gerar documentos. Há risco de virar um copiloto de prontuário com telemedicina acessória.  
**Decisão: fundir.** Aproveitar resumo, notas digitadas e plano aprovado; retirar transcrição, fotos, integração e vigilância de várias doenças.

**C1 — Ponte APS.**  
**Mais forte:** narrativa compreensível, caso incompleto explícito e possibilidade de reclassificação humana.  
**Falha mais grave:** “amarelo/verde → teleconsulta no dia” mistura prioridade clínica com modalidade. A exceção posterior para presencial não resolve a simplificação inicial. Além disso, “zero subtriagem” pode ser obtido encaminhando todos como urgentes, sem produzir um serviço útil.  
**Decisão: fundir.** Manter a experiência; descartar o roteamento genérico por cor e o benchmark centrado em zero subtriagem.

**C2 — Linha de Cuidado Contínuo.**  
**Mais forte:** é o conceito com melhor potencial de continuidade e recorte demonstrável.  
**Falha mais grave:** “é fácil medir adesão” está errado como premissa operacional. Responder ao check-in não comprova tomar medicamento, conseguir retirá-lo ou seguir o plano. A coleta periódica pode criar uma caixa de entrada sem capacidade de resposta.  
**Decisão: manter como núcleo**, reduzindo para hipertensão conhecida e um gatilho concreto: retorno pendente.

**C3 — Copiloto do Acolhimento.**  
**Mais forte:** oferece uma entrada plausível para quem precisa de ajuda e coloca o trabalhador no fluxo real.  
**Falha mais grave:** confunde recepção de informações com classificação clínica. Recepcionista pode registrar o relato; não deve assumir a decisão de prioridade. Também falta desenvolver o pós-consulta.  
**Decisão: fundir como modo de entrada**, com texto digitado e atribuições separadas.

**Minha autocrítica como agente A:** a nota potencial de **90** para Retoma APS também foi generosa. Ainda faltam evidência local da dor, disponibilidade assistencial, observação de usuários e verificação do esqueleto. Meus custos são cenários, não orçamento validado. E medir tempo somente nas tentativas corretas pode esconder falhas: a avaliação final precisa contabilizar todas as tentativas.

2. **A checagem de fatos exige estas correções**

Distingui erro confirmado, extrapolação e alegação ainda sem comprovação. Falta de fonte não prova fabricação, mas impede usar o número como evidência no pitch.

| Alegação | Parecer e correção |
|---|---|
| **B: 97% das UBS têm registro eletrônico; 32% oferecem interação digital.** | **Confirmadas para a TIC Saúde 2024**, considerando o universo pesquisado de estabelecimentos que utilizaram internet. Evitar a referência vaga “2023–2024”. [Pesquisa](https://www.cetic.br/media/docs/publicacoes/2/20250512160746/tic_saude_2024_livro_eletronico.pdf), [indicador C1](https://cetic.br/pt/tics/saude/2024/estabelecimentos/C1/expandido/). |
| **B: 21% dos estabelecimentos públicos oferecem teleconsulta.** | **Errado para a tabela de 2024 citada:** são **23%**. Os **21%** correspondem a telediagnóstico nos públicos. [Indicador C2](https://www.cetic.br/pt/tics/saude/2024/estabelecimentos/C2/expandido/). |
| **B: 60–90% das UPAs são baixa complexidade; 65–80% em capitais; ESF de Goiânia 38,54%; ICSAP 20,8% e 27,03%; PA Digital 73% a >90%.** | **Não usaria.** Faltam estudos, tabelas, períodos e denominadores identificáveis no portfólio. “Fiocruz”, “DATASUS” e “ANS” não bastam como referência. Verde/azul também não significa automaticamente atendimento dispensável ou resolúvel remotamente. |
| **B: TeleNordeste resolve 96,5–98% sem encaminhamento presencial.** | **Extrapolação importante.** O estudo localizado encontrou **96,5% sem encaminhamento presencial à atenção especializada após teleconsultoria/teleinterconsulta**. Isso não demonstra resolutividade de chatbot ou teleconsulta direta para queixas agudas. O intervalo até 98% precisa de fonte separada. [Estudo original](https://www.scielo.br/j/csc/a/ZWswcMhhqxB3xHjfRkjdsZB/?lang=pt). |
| **C: 62,3%, 40,5% e espera de 62,1%.** | Os números existem. Contudo, **62,1% refere-se aos obstáculos relatados por quem buscou e não recebeu atendimento**, não a todos que procuraram. Pesquisa online com 2.458 adultos, abrangendo público e privado; não é medição de uma UBS goiana. [Fonte primária](https://www.vitalstrategies.org/news/pesquisa-revela-que-62-dos-brasileiros-nao-procuram-atendimento-medico-quando-precisam/). |
| **C: 359.429 teleatendimentos em 2024 e 563.575 em 2025, +57%.** | **Confirmados.** A alegação adicional de mudança metodológica em 2025 precisa de documentação específica; não aparece na notícia citada. [Agência Gov](https://agenciagov.ebc.com.br/noticias/202610/telessaude-avanca-no-sus-chega-a-63-nucleos-e-ultrapassa-r-248-9-milhoes-em-recursos-e-incentivos). |
| **C: ICSAP caiu de 13,1 para 9,2 por mil entre 2010 e 2024.** | **Confirmado**, como taxa padronizada referente a internações financiadas pelo SUS. Isso não significa que todas seriam evitadas pelo produto. [Fiocruz, boletim 16](https://proadess.fiocruz.br/Boletim%20n16_ICSAP_agosto2026.pdf). |
| **C: Goiânia retirará 30 mil atendimentos mensais das UPAs.** | É **projeção anunciada**, não resultado observado. A reportagem de julho descreve contratação e início previstos. Também não comprova que o 0800 existente já oferece a modalidade de teleconsulta necessária ao produto. [Reportagem citada](https://www.jornalopcao.com.br/ultimas-noticias/telemedicina-pode-retirar-ate-30-mil-atendimentos-de-baixa-complexidade-das-upas-de-goiania-afirma-secretario-848919/). |
| **B/C: conectividade pelo celular.** | C está correto nos **157 milhões, 99% pelo celular e 65% exclusivamente pelo celular**, na TIC Domicílios 2025. Para classes DE, **86% é 2024; 87% é 2025**. São percentuais entre usuários, não entre toda a população. [2025](https://cetic.br/media/docs/publicacoes/2/pt-br/20260511173151/tic_domicilios_2025_resumoexecutivo%20pt.pdf?trk=article-ssr-frontend-pulse_little-text-block), [2024](https://www.cetic.br/media/analises/tic_domicilios_2024_principais_resultados.pdf). |
| **Briefing/B/C: HAS 29,7% e DM 12,9%.** | **Confirmados:** adultos das capitais e DF que referiram diagnóstico médico, no Vigitel 2024. Não converter em prevalência de todo o Brasil, do interior ou da população atendida pela UBS. [Ministério da Saúde](https://www.gov.br/saude/pt-br/centrais-de-conteudo/publicacoes/svsa/vigitel/vigitel-brasil-2006-2024.pdf). |
| **B3: absenteísmo estadual de 26%/34% justifica o produto na UBS.** | Os números do briefing pertencem à **rede estadual**. Não estabelecem absenteísmo da APS municipal nem demonstram que lembretes resolveriam suas causas. |
| **B/C: zero subtriagem, zero alucinação e 100% de evidência.** | **Não são resultados apresentados nos arquivos.** Há respostas de banca redigidas como se testes futuros já tivessem ocorrido. Só podem entrar após execução, com denominador e limitações. Zero erros em 30 casos sintéticos não demonstra segurança clínica geral. |

Os problemas de protocolo e norma são ainda mais importantes:

- **CAB 28:** organiza situações não agudas e atendimentos imediato, prioritário e no dia, considerando risco e vulnerabilidade. **Não fornece sozinho uma matriz de elegibilidade remota por cor.** “Conforme CAB 28” exige mostrar qual critério foi adaptado e de onde veio a regra específica. [CAB 28, volume I](https://bvsms.saude.gov.br/bvs/publicacoes/acolhimento_demanda_espontanea_cab28v1.pdf#page=35).

- **Dengue em B:** o caso é chamado de “Grupo C” e automaticamente convertido em vermelho. A classificação oficial associa **Grupo C a amarelo e Grupo D a vermelho**. Isso não diminui a urgência do Grupo C; invalida dizer que aquela correspondência de cores reproduz o protocolo. Check-in D+2/D+3 tampouco pode substituir reavaliação indicada para a fase da doença. [Orientações oficiais para APS](https://www.gov.br/saude/pt-br/centrais-de-conteudo/publicacoes/cartilhas/2024/dengue-profissionais-da-aps-orientacoes-para-diagnostico-e-manejo-clinico#page=8).

- **HAS em B:** um corte de pressão não resume a avaliação de emergência. Sinais neurológicos ou outros sinais graves não devem depender de ultrapassar determinado valor para gerar atenção. E preencher `has_previa: true` apenas porque o relato menciona losartana contradiz a promessa de registrar somente fatos explicitamente informados. [PCDT resumido de HAS](https://www.gov.br/conitec/pt-br/midias/protocolos/2026/pcdt-resumido/pcdt-resumido-da-hipertensao-arterial-sistemica).

- **Atribuições:** na equipe de enfermagem, classificação de risco é privativa do enfermeiro; técnico e recepcionista não são substitutos intercambiáveis. A aferição de PA/glicemia pelo ACS também tem condições legais de formação, equipamento e assistência profissional. [Cofen 661/2021](https://www.cofen.gov.br/resolucao-cofen-no-661-2021/), [Lei 11.350 atualizada](https://www2.camara.leg.br/legin/fed/lei/2006/lei-11350-5-outubro-2006-545707-normaatualizada-pl.html).

- **CFM:** a Resolução **2.454/2026 existe**, e a vigência em agosto não é invenção. Entretanto, aviso, mascaramento e carimbo não demonstram conformidade integral. A **2.314/2022 prevê consulta presencial em intervalos não superiores a 180 dias no acompanhamento crônico**, ponto omitido por B/C. [IA em medicina](https://sistemas.cfm.org.br/normas/arquivos/resolucoes/BR/2026/2454_2026.pdf), [telemedicina, art. 6º](https://sistemas.cfm.org.br/normas/arquivos/resolucoes/BR/2022/2314_2022.pdf).

- **LGPD:** consentimento para teleatendimento e fundamento legal para tratamento de dados são questões distintas. Remover identificadores não torna automaticamente anônimo um relato clínico. Hospedagem brasileira não é obrigação universal nem solução completa; transferência internacional possui regras próprias. [LGPD](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm), [Lei da Telessaúde](https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2022/lei/l14510.htm), [ANPD](https://www.gov.br/anpd/pt-br/assuntos/assuntos-internacionais/transferencia-internacional-de-dados).

- **Integração SUS:** JSON validado não comprova integração. LEDI e FHIR/RNDS não são formatos intercambiáveis. A API LEDI depende de instalação compatível, HTTPS e credenciais locais. B também precisa atualizar a referência nacional: **Siaps substitui Sisab**. O código **03.01.01.025-0**, citado por C, está correto. [API oficial](https://sisaps.saude.gov.br/sistemas/esusaps/docs/manual/APOIO/API_transmissao/), [Siaps](https://www.gov.br/saude/pt-br/assuntos/noticias/2025/junho/mais-de-87-das-unidades-basicas-de-saude-utilizam-prontuario-eletronico-e-quase-a-totalidade-tem-acesso-a-internet), [registro de teleconsulta](https://www.gov.br/saude/pt-br/composicao/saps/acoes-interprofissionais/emulti/faq/orientacoes-sobre-o-registro-das-acoes-das-emulti-no-pec-e-sus-aps/e-possivel-registrar-no-pec).

- **Financiamento:** SUS Digital é alinhamento institucional, não comprador automático. Vínculo/acompanhamento territorial e qualidade são componentes distintos; gerar registros não garante aumento de repasse. [Programa SUS Digital](https://bvsms.saude.gov.br/bvs/saudelegis/gm/2024/prt3232_04_03_2024.html), [metodologia dos componentes](https://sisaps.saude.gov.br/sistemas/esusaps/assets/files/NT_06-2025_cvat-6a5e06dd9db348ec560999f7839da273.pdf).

Finalmente, duas correções de engenharia: **correspondência textual não comprova significado correto**, e **cadeia de hashes não garante imutabilidade sozinha**. Quem controla armazenamento e aplicação pode recompor a cadeia. São proteções úteis, com alcance limitado.

3. **As convergências apontam para uma fusão menor**

Há quatro sinais fortes entre os portfólios:

| Convergência | Consequência para o produto |
|---|---|
| Relato fragmentado gera trabalho antes da consulta | Resumo revisável tem utilidade concreta |
| Exclusão digital precisa de mediação | Entrada assistida deve estar no percurso principal |
| A consulta não encerra a necessidade | Acompanhamento precisa produzir ação atribuída |
| Profissional deve decidir | Revisão e alteração precisam funcionar na interface |

Há também uma convergência que **não considero evidência independente**: todos reproduzem partes do esqueleto fornecido. A repetição de YAML, RapidFuzz e hashes mostra influência do briefing; não comprova demanda de mercado.

A melhor versão fundida é:

> **C2 como percurso de continuidade + A/Retoma como gatilho de retorno pendente + B3 como preparação da consulta + B2/C3 como entrada assistida.**

Concordo com C em retirar RAG genérico. Discordo de B em exigir IA “ativa durante” a chamada: o edital aceita resumo **antes ou durante**. A integração se comprova pelo episódio compartilhado, pelas decisões e pelo acompanhamento.

4. **O produto final recomendado é Retoma APS**

**Proposta de valor:** ajudar a equipe da UBS a transformar um retorno pendente de hipertensão em consulta preparada e próximo passo acompanhado.

**Recorte:** adultos com hipertensão previamente diagnosticada, vinculados a uma equipe, com retorno previsto e pendente identificado pelo paciente ou pela unidade. Ênfase de experiência em pessoas idosas que precisam de ajuda digital. O MVP cobre **um percurso de hipertensão**.

O retorno pendente vem de informação registrada pela equipe. O software não inventa um intervalo universal de “abandono”.

**A jornada tem cinco passos:**

1. **Entrar ou receber ajuda.** Paciente ou ACS registra quem informa, quem preenche e o motivo: “meu remédio está acabando e não consegui voltar”.
2. **Organizar a necessidade.** Perguntas estruturadas de segurança precedem o relato livre. Informações ausentes e contraditórias permanecem explícitas.
3. **Receber revisão.** Enfermeiro/médico confirma prioridade e modalidade, considerando sintomas, contexto, última consulta presencial e capacidade disponível.
4. **Realizar o encontro.** Teleconsulta vinculada ao episódio, resumo com evidências, notas digitadas e plano liberado após aprovação.
5. **Acompanhar o próximo passo.** “Não consegui buscar o medicamento” vira tarefa com responsável, prazo e aceite. Silêncio mantém pendência; não significa melhora.

**Papel de cada componente:**

| Componente | Responsabilidade |
|---|---|
| **LLM** | Extrair informações e barreiras com trechos de origem; preparar resumo; redigir orientação a partir da conduta informada |
| **Regras** | Campos obrigatórios, estados, permissões, alertas explícitos, pendências e impedimentos à liberação automática |
| **Humano** | Confirmar informação, prioridade e modalidade; avaliar clinicamente; definir tratamento; aprovar plano e assumir tarefas |

A extração deve distinguir **presente, negado, desconhecido e contraditório**. Campos críticos exigem conferência de sujeito, tempo, números e negação.

Um alerta estruturado deve acionar orientação fixa sem aguardar o LLM. Isso reduz uma dependência; não permite prometer detecção de toda emergência.

**O MVP terá cinco telas, reaproveitando a base existente:**

| Tela | Critério de pronto |
|---|---|
| **1. Entrada** | Acesso direto/assistido, identificação sintética, informação sobre IA, consentimento e perguntas essenciais |
| **2. Trabalho da equipe** | Retornos sintéticos, resumo com evidências, lacunas, prioridade proposta e revisão registrada |
| **3. Teleconsulta** | Dois dispositivos na mesma chamada, episódio correto e notas digitadas |
| **4. Plano** | Ação, responsável e prazo; paciente só recebe versão aprovada |
| **5. Acompanhamento** | Check-in vinculado ao plano; barreira gera tarefa recebida e concluível |

Auditoria fica em painel secundário. O sistema deve bloquear ações conforme o papel e manter versões aprovadas. Uma alteração posterior exige nova aprovação.

**Ficam fora:** áudio/transcrição, OCR, sincronização offline clínica, WhatsApp Business, prescrição eletrônica, recomendação de dose, integração PEC/RNDS e painel gerencial separado.

**A métrica única será o tempo ativo até uma ficha pré-consulta correta e revisada**, em segundos, comparando preparação manual e assistida.

Protocolo de medição:

- Congelar antes da avaliação um pequeno conjunto de casos sintéticos separado da demo.
- Alternar condições e usar casos equivalentes para reduzir memorização.
- Contar leitura, espera do modelo, conferência e correções.
- Conferir fatos, lacunas, origem e encaminhamento esperado com rubrica prévia.
- Registrar todas as tentativas. Uma execução incorreta não entra como ganho de velocidade.

Apresentar mediana, tamanho do conjunto e limitações. **Nenhum percentual de ganho deve aparecer antes de ser medido.**

Os testes de segurança são condições de aprovação do protótipo, sem competir como outra métrica principal: negação, sintoma de familiar, relato incompleto, contradição, pedido de dose, recusa de IA, falha de API e impedimento de liberar plano não aprovado.

**Operação e sustentabilidade:** começar com uma equipe e horários de resposta pactuados. ACS ajuda no acesso e nas barreiras; profissional habilitado revisa; médico atende em capacidade previamente reservada. O comprador proposto é a Secretaria Municipal, por equipe/unidade e suporte contratado.

Não defender preço unitário em centavos. Mostrar separadamente tecnologia, implantação, suporte e capacidade assistencial. A expansão para operadora é hipótese posterior; o patrocínio da Unimed não demonstra intenção de compra.

**Divisão de trabalho:**

| Integrante | Entrega principal |
|---|---|
| **Pedro — low-code/integração** | Fluxo ponta a ponta, esquema da extração, estados, integração da chamada, tratamento de falhas e disponibilização |
| **Bruno — UX** | Cinco telas, modo assistido, evidências compreensíveis, acessibilidade e montagem do vídeo |
| **Eduardo — negócios/back** | Persistência, tarefas e auditoria; custo com premissas; instrumentação da métrica; resumo executivo e narrativa comercial |
| **João Pedro — medicina** | Recorte, fontes versionadas, perguntas, casos sintéticos, rubrica e revisão da linguagem clínica |

João Pedro faz curadoria como estudante. Isso não constitui homologação clínica. Na apresentação, os papéis assistenciais são encenados com dados sintéticos.

**Cronograma, em horário de Brasília:**

De 02/12 às 20h até 05/12 às 9h são **61 horas corridas**. O briefing fixa entrega oficial às 11h; 9h será o limite interno.

| Prazo | Entrega verificável |
|---|---|
| **02/12, 23h** | Recorte, cinco passos, esquema e critérios de pronto fechados |
| **03/12, 12h** | Entrada → extração → revisão funcionando |
| **03/12, 20h** | Teleconsulta em dois dispositivos e plano aprovado |
| **04/12, 12h** | Check-in → tarefa → aceite/conclusão; auditoria básica |
| **04/12, 18h** | Congelamento de funcionalidades; início da avaliação final |
| **04/12, 22h** | Correções essenciais, acessos testados e gravação da demo estável |
| **05/12, 7h–8h** | Resultado real da métrica, vídeo ≤2 min, resumo de uma página e slides finalizados |
| **05/12, 8h–9h** | Ensaio de oito minutos, arguição, cópias locais e conferência dos links |
| **05/12, 9h** | Pacote pronto para submissão; nenhuma funcionalidade nova |

**Plano B:**

- **Falha do LLM:** formulário e revisão manual continuam. Replay somente para entradas previamente gravadas, identificado como replay.
- **Falha de incorporação do vídeo:** abrir a mesma sala por link externo, preservando o episódio no painel.
- **Falha total de internet:** demonstrar estados localmente com replay identificado e usar a gravação da chamada previamente realizada.
- **Atraso de desenvolvimento:** cortar recursos acessórios; preservar entrada, revisão, chamada, plano e tarefa.

A demo principal acompanha **um episódio**: entrada assistida → resumo conferido → decisão humana → chamada → plano → barreira transformada em tarefa recebida. Casos incompleto e de alerta ficam preparados para demonstrar e responder à banca.

5. **As armadilhas que mais custam pontos são estas**

- Apresentar quatro queixas como “escopo congelado” e descobrir suas exceções durante a implementação.
- Dizer “a IA não classifica” quando seus erros de extração alteram a prioridade.
- Usar “zero alucinação”, “zero subtriagem”, “log imutável” ou “LGPD garantida”.
- Subir todos os casos para urgência e anunciar segurança.
- Deixar um alerta grave apenas no topo de uma fila digital.
- Transformar técnico, ACS ou recepcionista em classificador clínico.
- Prometer capacidade médica, busca ativa ou atendimento 24h sem responsável e disponibilidade.
- Apresentar copiar texto, payload JSON ou diagrama como integração concluída.
- Exibir resultado sintético como impacto assistencial; anunciar economia ou internações evitadas.
- Forçar uma alucinação na demo e apresentá-la como ocorrência espontânea. Teste injetado precisa ser identificado.
- Usar todo módulo preexistente por obrigação e omitir sua origem.
- Declarar dispensa regulatória apenas porque existe revisão humana: o enquadramento depende da finalidade e das funções. [Orientações da Anvisa](https://www.gov.br/anvisa/pt-br/centraisdeconteudo/publicacoes/produtos-para-a-saude/manuais/software-como-dispositivo-medico-perguntas-e-respostas/%40%40download/file).

6. **As dez perguntas mais difíceis e respostas curtas**

**1. “Por que IA? Um formulário e uma lista de tarefas não resolvem?”**  
“Eles resolvem parte do fluxo. Testamos a IA para estruturar relatos livres e preparar informação revisável. Se ela não reduzir o trabalho mantendo a correção no conjunto avaliado, não justificamos sua adoção.”

**2. “Vocês estão fazendo triagem autônoma disfarçada?”**  
“A extração influencia a proposta e pode errar; reconhecemos essa dependência. Perguntas críticas são estruturadas, e prioridade e modalidade exigem revisão profissional. O sistema não libera automaticamente um destino rotineiro com informação crítica ausente.”

**3. “O que acontece se um infarto parecer apenas dificuldade com o medicamento?”**  
“Esse é um risco residual importante. Coletamos sinais de segurança antes da IA, interrompemos o percurso diante de alerta e encaminhamos dúvida para avaliação humana. O protótipo ainda não tem validação para uso clínico.”

**4. “Quem vai responder a mais essa fila?”**  
“O piloto exige responsável por turno, capacidade reservada e limite de entrada pactuado. Tarefas têm aceite e prazo. Não abrimos uma oferta assistencial sem capacidade de resposta.”

**5. “Isso realmente integra telemedicina ou só abre uma chamada?”**  
“A chamada pertence ao mesmo episódio: usa o relato revisado, recebe notas, produz um plano aprovado e alimenta o acompanhamento. Demonstramos essa sequência entre dois dispositivos.”

**6. “Quem validou as regras e o produto?”**  
“Hoje temos curadoria por estudante e testes técnicos sintéticos, cujos resultados serão apresentados. Validação clínica exige profissionais habilitados e avaliação institucional antes de implantação assistencial.”

**7. “Mascarar CPF permite enviar tudo para uma API?”**  
“Não. O relato pode continuar sendo dado pessoal sensível. Nesta demonstração usamos dados sintéticos; produção exige finalidade, base legal, minimização, contratos, controle de acesso e avaliação do processamento externo.”

**8. “Onde está a integração com o PEC e como fica o acompanhamento presencial?”**  
“O MVP entrega informação aprovada para conferência e registro, sem conexão municipal anunciada. Também destaca a última consulta presencial; a decisão de modalidade considera as exigências aplicáveis ao acompanhamento crônico.”

**9. “Qual impacto vocês provaram?”**  
“Podemos demonstrar funcionamento e medir tempo de preparação em casos sintéticos. Redução de faltas, melhora da pressão e internações evitadas ainda são hipóteses que o piloto precisará avaliar.”

**10. “Quem paga e o que diferencia vocês dos sistemas existentes?”**  
“O comprador proposto é o município, por equipe e suporte. A hipótese de diferencial é fechar o episódio: retorno pendente, consulta preparada e barreira com responsável e conclusão registrada. Precisamos provar valor e custo total em uma unidade antes de escalar.”
