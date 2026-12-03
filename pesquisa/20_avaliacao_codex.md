**Meu voto pré-desafio seria: Encaminha Auditável na trilha 1 e Vínculo TB na trilha 2 — nas versões reduzidas descritas abaixo.** As versões originais de B e C acumulam funcionalidades que comprometem a entrega em 60h. O erro recorrente é atribuir segurança a uma combinação de NLI, regras e revisão humana sem demonstrar o desempenho dessas barreiras.

Também retiro o excesso de confiança das minhas notas no portfólio A: **93 pontos para propostas ainda sem MVP, teste de usabilidade ou validação de fluxo foi otimista demais.**

**1. Avaliação das ideias de B e C**

Pontuo **a proposta como foi escrita**, considerando a execução provável por essa equipe em 60h. As versões fundidas e reduzidas recebem notas próprias no ranking final.

As colunas seguem os pesos do edital. Pitch representa potencial da narrativa e capacidade de sustentá-la na arguição; nenhuma apresentação foi observada.

| Agente / ideia | Impacto /20 | MVP /20 | IA /15 | Implantação /15 | Segurança /15 | Escala /10 | Pitch /5 | **Total /100** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| B — RegulaAPS | 19 | 14 | 12 | 10 | 9 | 8 | 3 | **75** |
| B — FaltaZero APS | 18 | 12 | 10 | 9 | 8 | 8 | 3 | **68** |
| B — EscribaSUS Auditável | 17 | 15 | 13 | 11 | 9 | 7 | 3 | **75** |
| B — VínculoRua | 20 | 11 | 10 | 9 | 8 | 7 | 4 | **69** |
| B — AlyneIA | 20 | 10 | 8 | 7 | 5 | 7 | 3 | **60** |
| B — RadarTerritório | 19 | 10 | 11 | 9 | 8 | 7 | 3 | **67** |
| C — Registro Certo | 17 | 16 | 13 | 11 | 10 | 8 | 4 | **79** |
| C — Encaminha+ | 19 | 14 | 12 | 10 | 10 | 8 | 4 | **77** |
| C — ACS Voz | 18 | 15 | 13 | 10 | 10 | 8 | 4 | **78** |
| C — Rua Cuidada | 20 | 11 | 9 | 8 | 5 | 7 | 4 | **64** |
| C — Sentinela Arbo | 18 | 13 | 12 | 11 | 10 | 8 | 4 | **76** |
| C — Elo Gestante | 19 | 14 | 10 | 10 | 9 | 8 | 4 | **74** |

**B — RegulaAPS.**  
**Mais forte:** dor concreta e demonstração convincente da relação entre caso, informação ausente e protocolo. **Falha mais grave:** mistura qualificação documental com manejo clínico, prioridade, probabilidade calibrada e três especialidades. “Citação verificada” pode induzir confiança indevida: o trecho pode existir e estar aplicado incorretamente. **Decisão: fundir** com Encaminha Seguro/Encaminha+, retirando classificação clínica automática, manejo e previsão de falta.

**B — FaltaZero APS.**  
**Mais forte:** interpretar a barreira relatada pelo cidadão e permitir uma ação útil da equipe. **Falha mais grave:** encadeia previsão de falta, risco clínico, áudio, triagem de sintomas, encaixe e overbooking. Um modelo de comparecimento treinado em outro município não fundamenta essa cadeia de decisões. Uma falta prevista também não representa uma vaga efetivamente liberada. **Decisão: fundir** com Retoma APS/ACS Voz, mantendo barreiras e acompanhamento; retirar previsão e overbooking do MVP.

**B — EscribaSUS Auditável.**  
**Mais forte:** rastreabilidade entre fala e registro, especialmente para números, negações e medicamentos. **Falha mais grave:** promete que NLI garante ausência de invenção. O verificador pode falhar, e uma transcrição errada pode sustentar perfeitamente uma nota errada. SOAP, três terminologias, indicadores, cartão, PDF e áudio também excedem o recorte necessário. **Decisão: manter**, reduzido a documentação fiel de um tipo de atendimento.

**B — VínculoRua.**  
**Mais forte:** colocar a ferramenta na mão da equipe de campo, sem depender de smartphone do paciente. **Falha mais grave:** previsão de interrupção “nas próximas quatro semanas” sem demonstrar uma base longitudinal adequada a esse horizonte. Variáveis de acompanhamento podem introduzir informação posterior ao momento da previsão. Fairlearn não prova ausência de discriminação. **Decisão: fundir** com Vínculo TB/Rua Cuidada; retirar predição, roteirização e aconselhamento sobre efeitos adversos.

**B — AlyneIA.**  
**Mais forte:** relevância e possibilidade de organizar uma coorte com pendências objetivas. **Falha mais grave:** escore individual “calibrado” com estatísticas agregadas e trajetórias sintéticas, associado a promessas de sensibilidade próxima de 100% numa situação de emergência. O fluxo depende ainda de transcrição, compreensão, conexão, maternidade adequada e resposta humana tempestiva. **Decisão: descartar a versão proposta** e aproveitar o acompanhamento operacional no Elo Gestante.

**B — RadarTerritório.**  
**Mais forte:** relacionar situação epidemiológica, capacidade de resposta e equidade. **Falha mais grave:** junta previsão de dengue, nowcasting, alocação estadual e avaliação clínica de outra doença. São produtos, usuários e avaliações distintos. “Baixar é fácil” não resolve compatibilização temporal, revisões retrospectivas ou validação. **Decisão: fundir** com Radar Equidade/Sentinela Arbo, preservando somente vigilância e decisão operacional.

**C — Registro Certo.**  
**Mais forte:** proposta documental mais organizada e integração real fora do MVP. **Falha mais grave:** afirma “sem conduta”, mas inclui solicitação de exame e lembretes clínicos; além disso, se autodeclara de risco médio. A classificação depende da finalidade e do contexto. Copiar SOAP para o PEC também não preenche automaticamente os campos necessários aos indicadores. **Decisão: manter**, retirando solicitação clínica e promessa de receita municipal.

**C — Encaminha+.**  
**Mais forte:** oportunidade clara de reduzir retrabalho entre APS e regulação. **Falha mais grave:** dois produtos completos — qualificador e gestão de absenteísmo — com três especialidades. Um LLM julgando a completude de outro LLM é uma barreira fraca sem referência independente. “Integração por robô” não constitui plano satisfatório de implantação. **Decisão: fundir**, preservando o qualificador documental.

**C — ACS Voz.**  
**Mais forte:** IA aplicada a uma dificuldade plausível: transformar relato de visita em informação utilizável. **Falha mais grave:** o exemplo contém informações sobre três pessoas da família; atribuir um sintoma ao indivíduo errado pode causar dano. Também confunde registro disponível offline com ASR/LLM executados offline. **Decisão: fundir** com Retoma APS, com confirmação explícita de pessoa e evento.

**C — Rua Cuidada.**  
**Mais forte:** continuidade do cuidado sem exigir documento e acompanhamento do encaminhamento social. **Falha mais grave:** matching de identidade por apelido, idade, lugar e foto numa população vulnerabilizada. Um erro pode unir prontuários de pessoas diferentes. Embedding facial continua sendo informação biométrica; armazenamento local não resolve esse risco. O QR também pode ser perdido, compartilhado ou expor associação ao serviço. **Decisão: descartar essa versão** e fundir apenas linha do tempo, barreiras e retorno dos encaminhamentos.

**C — Sentinela Arbo.**  
**Mais forte:** distingue previsão de regras clínicas e prevê comparação com referência. **Falha mais grave:** chamar de “menor risco técnico” um conjunto com previsão municipal/bairro, plano gerado, classificação clínica e acompanhamento por WhatsApp. Dados municipais não sustentam previsão por bairro. A parte clínica muda substancialmente o perfil de risco. **Decisão: fundir**, cortando manejo individual e bot de retorno.

**C — Elo Gestante.**  
**Mais forte:** uma jornada operacional mais coerente: pendência → barreira → ação → retorno. **Falha mais grave:** escore de desfecho individual treinado em agregados/sintéticos e promessa de anonimato na comunicação ao parceiro. O conteúdo ou contexto pode permitir inferência da identidade e gerar conflito ou violência. **Decisão: manter**, com regras transparentes de pendência e comunicação mediada pela equipe.

As quatro reservas de C também merecem avaliação, embora estejam pouco especificadas:

| Reserva de C | Impacto /20 | MVP /20 | IA /15 | Implantação /15 | Segurança /15 | Escala /10 | Pitch /5 | **Total** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Mancha Alerta | 18 | 12 | 10 | 10 | 10 | 7 | 3 | **70** |
| Navegador Intercultural | 18 | 12 | 10 | 9 | 10 | 7 | 3 | **69** |
| Teleconsultoria assíncrona | 18 | 14 | 12 | 11 | 11 | 8 | 3 | **77** |
| Receita Segura | 17 | 11 | 9 | 8 | 6 | 7 | 3 | **61** |

- **Mancha Alerta:** manter como organização do exame de contatos. Falta demonstrar por que um questionário precisaria de IA.
- **Navegador Intercultural:** fundir com Ponte Rua. Linguagem simples ajuda, mas adequação intercultural exige participação da comunidade; não nasce da troca de prompt.
- **Teleconsultoria assíncrona:** fundir com Encaminha Auditável. Depende de haver especialista e fluxo institucional de resposta.
- **Receita Segura:** descartar como aposta pré-desafio. Só reconsiderar com escopo estritamente administrativo definido pelo kit; checagem de pendências não demonstra segurança de uma renovação.

**2. Verificação de fatos e alegações**

Diferencio **erro**, **número verdadeiro usado fora de contexto** e **afirmação ainda sem comprovação suficiente**. Divergência entre fontes não autoriza chamar um dado de inventado.

**Normas e interoperabilidade**

| Alegação | Veredito e correção |
|---|---|
| **“CFM 2.454/2026”** | **Existe.** Foi publicada em fevereiro, retificada em março e prevê vigência após 180 dias. Sustenta supervisão, transparência e avaliação de risco. Não certifica o produto nem permite concluir que um escriba seja automaticamente de risco médio. A exigência de registro do art. 4º menciona IA como apoio à decisão médica; evitem extrapolar a redação. [Texto oficial do CFM](https://sistemas.cfm.org.br/normas/arquivos/resolucoes/BR/2026/2454_2026.pdf). |
| **“RDC 657/2022: precisa de registro” ou “está isento”** | A norma existe, mas **regularização não significa sempre registro**: há regime de notificação para classes I/II. A finalidade pretendida e as funções determinam o enquadramento. Um módulo epidemiológico não torna isento um módulo adicional de triagem individual. [RDC 657](https://anvisalegis.datalegis.net/action/ActionDatalegis.php?acao=abrirTextoAto&cod_menu=9431&cod_modulo=310&link=S&numeroAto=00000657&orgao=RDC%2FDC%2FANVISA%2FMS&seqAto=000&tipo=RDC&valorAno=2022), [orientações da Anvisa](https://www.gov.br/anvisa/pt-br/centraisdeconteudo/publicacoes/produtos-para-a-saude/manuais/software-como-dispositivo-medico-perguntas-e-respostas/%40%40download/file). |
| **“LGPD art. 11, II, f + pseudonimização”** | A hipótese de tutela da saúde existe, mas não é autorização genérica para treinamento, compartilhamento SUS–SUAS ou envio a qualquer fornecedor. Pseudonimizar não equivale a anonimizar. A ANPD também explica por que consentimento pode ser inadequado para atribuições obrigatórias do poder público. [LGPD](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm), [guia da ANPD](https://www.gov.br/anpd/pt-br/centrais-de-conteudo/materiais-educativos-e-publicacoes/guia_orientativo_tratamento_de_dados_pessoais_pelo_poder_publico). |
| **“Direito de ser esquecido” no Rua Cuidada** | Promessa excessiva. Os direitos do titular convivem com hipóteses legais de conservação. Não prometam apagar indiscriminadamente registro assistencial ou de notificação. [LGPD, arts. 16 e 18](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm). |
| **“Decreto 12.560/2025 → basta exportar FHIR”** | O decreto disciplina RNDS/SUS Digital. O padrão técnico FHIR R4 está nos guias de implementação; integração exige modelos específicos, credenciamento e homologação. Um `ServiceRequest` genérico não demonstra integração com PEC, SISREG ou RNDS. [Guia oficial RNDS](https://fhir.saude.gov.br/), [requisitos de integração](https://fhir.saude.gov.br/pt-BR/integracao.html). |
| **“JSON/ficha CDS/FHIR compatível com e-SUS”** | São mecanismos diferentes. Existe API de transmissão **LEDI** ao PEC, com requisitos de versão, HTTPS e credenciais. Isso não equivale a acesso geral ao prontuário nem comprova que um JSON arbitrário será aceito. [Manual oficial LEDI](https://sisaps.saude.gov.br/sistemas/esusaps/docs/manual/APOIO/API_transmissao/). |
| **PL 2.338/2023 apresentado como obrigação vigente** | Na ficha consultada, continua **aguardando parecer na comissão especial da Câmara**. Pode ser contexto legislativo; não deve ser vendido como lei vigente. [Tramitação oficial](https://www.camara.leg.br/proposicoesWeb/fichadetramitacao?idProposicao=2487262). |

**Números e conteúdo assistencial**

| Alegação | Veredito e correção |
|---|---|
| **97,6% das UBS com prontuário eletrônico** | **Corrigir.** O sumário oficial do Censo UBS informa **87,3%**; a notícia atualizada do MS informa aproximadamente 87%. C reconheceu a divergência, mas continuou apoiando a narrativa em 97%. [Censo UBS](https://www.gov.br/saude/pt-br/composicao/saps/censo-das-ubs/publicacoes/censo-nacional-ubs-2024.pdf), [MS](https://www.gov.br/saude/pt-br/assuntos/noticias/2025/junho/mais-de-87-das-unidades-basicas-de-saude-utilizam-prontuario-eletronico-e-quase-a-totalidade-tem-acesso-a-internet). |
| **94,6% com internet; 5,4% “inadequada”** | O primeiro está sustentado. O segundo está errado: o complemento representa ausência de acesso. Entre as UBS com internet, **65,2% relatam funcionamento adequado**. Já 77,8% se refere a todos os consultórios com computadores conectados, não simplesmente a “ter computador”. [Censo UBS, infraestrutura](https://www.gov.br/saude/pt-br/composicao/saps/censo-das-ubs/publicacoes/censo-nacional-ubs-2024.pdf). |
| **105,8 mil eSF cofinanciadas** | **Não sustentado como número de eSF.** O relatório integrado de 2025 apresenta **54.724 eSF**, além de outras modalidades. Provável confusão de categorias. Também é preciso distinguir ACS cadastrados, ativos e financiados antes de escolher um total nacional. [Relatório de Gestão 2025](https://www.gov.br/saude/pt-br/acesso-a-informacao/auditorias/2025/relatorio-de-gestao-integrado/%40%40download/file). |
| **“15 indicadores da APS”** | Confirmado, mas distribuídos entre **eSF/eAP, eMulti e eSB**. Não são quinze indicadores exclusivos da eSF. E melhorar o texto SOAP não garante melhorar seu cálculo. [MS — novos indicadores](https://www.gov.br/saude/pt-br/assuntos/noticias/2025/maio/ministerio-da-saude-apresenta-novos-indicadores-de-inducao-de-boas-praticas-para-a-atencao-primaria). |
| **HbA1c pendente após seis meses para o indicador** | C mistura acompanhamento clínico com janela de mensuração. O C4 considera solicitação ou avaliação de HbA1c nos **últimos 12 meses**. Isso não define a periodicidade clínica individual. [Ficha C4](https://www.gov.br/saude/pt-br/composicao/saps/publicacoes/fichas-tecnicas/equipe-de-atencao-primaria-e-saude-da-familia/cuidado-da-pessoa-com-diabetes), [nota informativa de 2026](https://sisaps.saude.gov.br/sistemas/materialtecnico/arquivos/Nota_Informativa_2.pdf). |
| **TeleNordeste reduziu encaminhamentos em 9,4%** | Há estudo primário. É **mudança relativa**, correspondente a −0,356 ponto percentual na especificação sem covariáveis. Não é efeito demonstrado de um qualificador por IA; modelos ajustados apresentados têm resultados diferentes e imprecisos. [Estudo original](https://www.frontiersin.org/journals/digital-health/articles/10.3389/fdgth.2026.1890968/abstract), [tabela de resultados](https://www.frontiersin.org/journals/digital-health/articles/10.3389/fdgth.2026.1890968/pdf). |
| **96,5%–98,7% de resolutividade; filas até 30% menores** | Não usaria sem artigo exato, denominador, especialidade e definição de resolutividade. Resultado de teleinterconsulta humana não pode ser transferido para o aplicativo. |
| **R$ 2,4 bilhões no PMAE em 2025** | Há documentação oficial da previsão. Não demonstra orçamento disponível para comprar o software, execução integral ou financiamento recorrente em 2026. [Balanço federal](https://www.gov.br/planalto/pt-br/balanco/250115_balancobienio_versaoweb.pdf). |
| **TB: 41,9% de interrupção e 28,5% de cura na PSR** | **Confirmados** no boletim nacional de 2026 para os desfechos de **2024**, com dados preliminares extraídos em fevereiro de 2026. B tem aqui uma fonte mais atual que a cura de 33% usada por C. [Boletim TB 2026](https://www.gov.br/saude/pt-br/centrais-de-conteudo/publicacoes/boletins/epidemiologicos/especiais/2026/boletim-epidemiologico-de-tuberculose-numero-especial-mar-2026.pdf). |
| **“Meta atual da OMS: cura ≥85%”** | Referência histórica inadequada como meta atual universal. A estratégia End TB apresenta meta de **sucesso terapêutico ≥90%**. Sucesso terapêutico e cura bacteriologicamente documentada também não são sinônimos. [OMS — metas End TB](https://www.who.int/teams/global-tuberculosis-programme/the-end-tb-strategy/tb---90-drop). |
| **TB em Goiás: 1.050 versus 1.053 em 2024** | **Ambos aparecem em fontes oficiais.** O boletim registra 1.050 casos novos; notícia estadual posterior informa 1.053 casos e 43 óbitos. Não chamaria de invenção: escolheria uma fonte, data de extração e definição. [Boletim estadual](https://goias.gov.br/escoladesaude/wp-content/uploads/sites/34/boletins/epidemiologicos/diversos/2025/Perfil%20epidemiol%C3%B3gico%20e%20sociodemogr%C3%A1fico%20dos%20casos%20de%20tuberculose%20notificados%20em%20Goi%C3%A1s%20no%20ano%20de%202024.pdf), [notícia oficial](https://agencia.go.gov.br/saude-alerta-para-o-diagnostico-precoce-da-tuberculose/). |
| **PSR: investigar TB só com tosse por três semanas** | Esse limiar não deve ser aplicado indiscriminadamente à PSR. O manual contempla busca de sintomáticos com **tosse de qualquer duração** nessa população. Um exemplo de três semanas não está errado; transformá-lo em requisito de entrada seria. [Manual de TB](https://www.gov.br/aids/pt-br/central-de-conteudo/publicacoes/2020/manual-de-recomendacoes-para-o-controle-da-tuberculose-no-brasil). |
| **514 casos e seis óbitos por sífilis congênita em GO, 2024** | Confirmados em notícia oficial de outubro de 2025. Os 469 casos/seis óbitos de 2025 eram **parciais naquela data**, não fechamento anual. [SES-GO](https://goias.gov.br/saude/hdt-reforca-no-outubro-verde-atencao-para-o-desafio-da-sifilis-na-saude-publica/). |
| **Parceiro não tratado = tratamento materno inadequado** | Não pode ser regra automática. A definição epidemiológica foi alterada em 2017, retirando esse requisito da adequação materna. Abordar parcerias continua relevante, mas são conceitos distintos. [Boletim do MS — definição de caso](https://www.gov.br/saude/pt-br/centrais-de-conteudo/publicacoes/boletins/epidemiologicos/especiais/2023/boletim-epidemiologico-de-sifilis-numero-especial-out.2023/%40%40download/file). |
| **Dengue: 414 óbitos em GO em 2024** | Número oficial, porém **preliminar**: o boletim de dezembro ainda mostrava 53 em investigação. As diferenças posteriores não são necessariamente contradições. Não apresentaria 414 como total anual consolidado. [Boletim estadual de dezembro de 2024](https://goias.gov.br/saude/wp-content/uploads/sites/34/boletins/epidemiologicos/arboviroses/2024/boletim%20arboviroses-volume3-numero10.pdf). |
| **“RX e seis semanas de tratamento” como requisito de encaminhamento** | Não é requisito universal. O protocolo goiano consultado contém, para determinados quadros ortopédicos, referência a **mais de 90 dias**, além de critérios específicos. Protocolo, indicação e jurisdição precisam estar explícitos. [Protocolo estadual de Goiás](https://goias.gov.br/saude/wp-content/uploads/sites/34/regulacao_estadual/protocolos-regulacao-acesso-ambulatorial-eletivo/PROTOCOLO%20ESTADUAL%20DE%20REGULA%C3%87%C3%83O%20DO%20ACESSO%20AMBULATORIAL_2024.pdf). |

**Alegações técnicas e comerciais que eu retiraria do pitch:**

- **“NLI garante fidelidade”, “red flags nunca falham”, “tolerância zero a falso negativo”.** São promessas não demonstradas. Regra correta também falha se receber entrada incorreta.
- **“Auditoria de fairness prova que não discrimina”.** É preciso definir dano, grupos, métricas, tamanhos amostrais e incerteza. Ausência de diferença detectada não prova equidade.
- **“SINAN prevê interrupção em quatro semanas”.** Exige definição temporal do alvo e das informações disponíveis na data da previsão. O registro de TDO realizado pode conter informação posterior. [Dicionário oficial SINAN-TB](https://portalsinan.saude.gov.br/images/documentos/Agravos/Tuberculose/DICI_DADOS_NET_Tuberculose_23_07_2020.pdf).
- **“InfoDengue é só retrovisor”.** Incorreto: o sistema já faz nowcasting e participa de iniciativas de previsão. Seus dados são revisados retrospectivamente, o que precisa ser considerado no backtest. [Metodologia InfoDengue](https://info.dengue.mat.br/informacoes/), [dicionário da API](https://s2.dengue.mat.br/services/api).
- **“Bases públicas permitem risco por bairro”.** A granularidade deve ser comprovada; não se obtém previsão intramunicipal verdadeira distribuindo uma contagem municipal.
- **“R$ 25–60/UBS/mês”, “custo quase zero”, “paga em semanas”.** São hipóteses sem volume, suporte, integração, manutenção e avaliação. Isso também vale para as estimativas do portfólio A.
- **“CRAS/abrigo/RX disponível hoje”.** Cadastro de equipamento não informa vaga, capacidade de acolhimento ou funcionamento atual.
- **“Offline-first resolve IA sem internet”.** Resolve captura e armazenamento se implementados; inferência local é uma entrega adicional.
- **“Dados reais são diferencial por si”.** Um modelo mal avaliado em dados reais pode ser menos convincente que extração bem testada em casos sintéticos.

Eu também retiraria dos slides, até confirmação primária específica: **28% de faltas na APS de Goiânia, média brasileira de 25%, ICSAP de 20,8% e 15% do gasto, 1.536 UBS goianas e 30%–34% de reclassificação de incapacidade na hanseníase**. Todos precisam de período, população e denominador. Contagens de eCR, dispositivos distribuídos e pessoas no CadÚnico também exigem competência e definição operacional.

**3. Convergências e melhor fusão**

A repetição entre agentes sinaliza problemas plausíveis. Como todos receberam o mesmo briefing, **não representa validação independente de mercado ou de impacto**.

| Conceito recorrente | Portfólios | Melhor versão fundida |
|---|---|---|
| Qualificar encaminhamentos | A Encaminha; B Regula; C Encaminha+ | **Encaminha Auditável:** extrair informação, mostrar ausência e evidência, produzir documento revisado. Uma especialidade; sem decidir prioridade ou necessidade do encaminhamento. |
| Busca ativa e barreiras | A Retoma; B FaltaZero; C ACS Voz | **Retoma Território:** relato → pessoa correta → barreira confirmada → tarefa com responsável → retorno. Sem previsão de falta. |
| Documentação por voz | B Escriba; C Registro Certo/ACS Voz | **Registro Fiel:** um atendimento, transcrição e campos com evidência, correção e aprovação. Sem promessa de ganho financeiro automático. |
| Continuidade em TB/PSR | A Vínculo TB; B VínculoRua; C Rua Cuidada | **Vínculo TB:** carteira de acompanhamento, registro de encontro, barreiras, tarefas e retorno. Sem biometria, matching automático ou predição de interrupção. |
| Navegação SUS–SUAS | A Ponte Rua; B VínculoRua; C Rua Cuidada | **Ponte de Serviços:** diretório pequeno, curado, com atualização e confirmação de recebimento. Pode integrar o Vínculo TB como módulo limitado. |
| Vigilância de dengue | A Radar; B RadarTerritório; C Sentinela Arbo | **Radar de Ação Equitativa:** sinal epidemiológico → capacidade disponível → cenários de alocação aprovados pelo gestor. Separar do manejo individual. |
| Continuidade do pré-natal | B AlyneIA; C Elo Gestante; núcleo de A Retoma | **Elo Gestante:** pendências documentadas, barreiras e navegação. Sem escore prognóstico treinado em sintéticos e sem bot de emergência. |

**4. Ranking final e MVPs de 60h**

Estas notas se referem **às versões reduzidas**, supondo aderência ao kit e execução demonstrada. Não são notas de produtos já testados.

| Trilha / posição | Versão final | Impacto /20 | MVP /20 | IA /15 | Implantação /15 | Segurança /15 | Escala /10 | Pitch /5 | **Total** |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| T1 — 1º | **Encaminha Auditável** | 19 | 18 | 14 | 12 | 13 | 9 | 4 | **89** |
| T1 — 2º | **Retoma Território** | 18 | 18 | 13 | 12 | 13 | 8 | 4 | **86** |
| T1 — 3º | **Registro Fiel** | 17 | 17 | 14 | 11 | 12 | 8 | 4 | **83** |
| T2 — 1º | **Vínculo TB** | 20 | 18 | 13 | 11 | 14 | 8 | 4 | **88** |
| T2 — 2º | **Elo Gestante** | 19 | 17 | 13 | 11 | 13 | 8 | 4 | **85** |
| T2 — 3º | **Radar de Ação Equitativa** | 19 | 16 | 13 | 10 | 12 | 8 | 4 | **82** |

**O kit pode inverter esse ranking.** Uma base epidemiológica pronta e uma decisão territorial bem definida podem colocar Radar em primeiro. Um desafio de longitudinalidade pode colocar Retoma à frente de Encaminha.

**TOP 1 da trilha 1 — Encaminha Auditável**

**Promessa:** “Transformamos a informação disponível em um encaminhamento verificável e mais fácil de revisar.”

**Recorte fechado:** ortopedia adulta, uma queixa de demonstração — dor crônica no joelho — e um protocolo principal explicitamente identificado. A versão pública de Goiás serve ao protótipo; sua adoção operacional dependerá de confirmação do fluxo local.

**Três telas:**

1. **Caso:** texto sintético, motivo do encaminhamento, protocolo/versão e aviso de escopo.
2. **Revisão:** oito grupos de informação — queixa/localização, duração, evolução, limitação funcional, exame físico registrado, exames realizados, tratamento prévio e pergunta ao especialista. Cada campo mostra trecho de origem; exigências documentais mostram a referência no protocolo.
3. **Documento aprovado:** comparação entre entrada e saída, campos corrigidos, pendências reconhecidas, exportação de texto/JSON interno e histórico de aprovação.

**IA demonstrada ao vivo:**

- Extrair os campos de um relato sintético novo dentro do recorte.
- Reconhecer uma negação ou contradição introduzida durante a demonstração.
- Manter sem preenchimento um exame não documentado.
- Recuperar o trecho pertinente do protocolo.
- Gerar um rascunho somente com campos aceitos pelo usuário.

A interface mostrará **“evidência encontrada”**, evitando selo de segurança clínica. O NLI pode ser uma checagem auxiliar se já estiver dominado e avaliado; não será dependência central.

**Dados e avaliação:**

- Trinta casos sintéticos: dez para desenvolvimento e vinte reservados para avaliação.
- Casos completos, ausentes, negados, contraditórios e fora do escopo.
- Critérios documentais curados, vinculados a página/seção.
- Comparação com formulário/checklist sem IA.
- Métricas: preenchimentos incorretos, omissões, referências corretas, tempo de revisão e custo por caso. Relatar números absolutos, inclusive falhas.

**Divisão entre quatro pessoas:**

| Pessoa | Entrega principal |
|---|---|
| Dev 1 | Extração estruturada, recuperação, validação de campos e avaliação |
| Dev 2 | Interface de evidência, edição e aprovação |
| Dev 3 | API, persistência, exportação, auditoria e deploy |
| Estudante de medicina | Recorte, leitura do protocolo, casos e referência esperada; narrativa assistencial |

A revisão do estudante será apresentada como **curadoria para o protótipo**. Avaliação clínica de implantação exigirá profissionais habilitados.

**Plano B:**

- Recuperação ruim: usar critérios previamente curados com referências fixas.
- NLI instável: removê-lo; preservar evidência visível e verificações determinísticas.
- API indisponível: modelo local previamente testado; se falhar, formulário funcional e reprodução identificada de processamento anterior.
- Internet indisponível: aplicação local e vídeo de contingência.

Replay será anunciado como replay. A banca deve saber quais operações aconteceram ao vivo.

**TOP 1 da trilha 2 — Vínculo TB**

**Promessa:** “Transformamos barreiras registradas em ações de acompanhamento, com responsável e retorno.”

**Recorte fechado:** uma equipe de acompanhamento, vinte pessoas fictícias em tratamento e cinco barreiras operacionais: transporte, dificuldade de contato, mudança de território, documentação e incompatibilidade de horário.

**Quatro telas:**

1. **Carteira:** acompanhamentos previstos, contatos pendentes e tarefas vencidas por regras explícitas.
2. **Registro de encontro:** pessoa selecionada manualmente, relato, data e captura offline.
3. **Revisão e plano:** eventos/barreiras extraídos com evidências; profissional confirma e atribui ação.
4. **Acompanhamento:** tarefas abertas, concluídas ou sem solução; retorno do serviço e estado de sincronização.

**IA demonstrada ao vivo:**

- Transformar um relato em evento, data aproximada e barreira.
- Diferenciar “não conseguimos contato” de “recusou tratamento”.
- Apontar versões conflitantes de um relato.
- Produzir resumo de passagem baseado nos registros confirmados.
- Sugerir ação operacional a partir de um catálogo limitado, sujeita a aprovação.

O relato completo continuará visível. A IA não será um filtro que pode impedir a equipe de ver informação relevante.

**Dados e avaliação:**

- Vinte trajetórias fictícias e quarenta relatos: dez para desenvolvimento e trinta reservados.
- Oito serviços ou recursos com fonte e data de conferência; disponibilidade simulada identificada.
- Dados epidemiológicos públicos somente para contextualização.
- Avaliar atribuição à pessoa, datas, negações, barreiras, fatos inventados e fidelidade do resumo.
- **“Disse que tomou” não poderá virar “dose diretamente observada”.**

**Divisão entre quatro pessoas:**

| Pessoa | Entrega principal |
|---|---|
| Dev 1 | Extração, resumo com evidências e avaliação |
| Dev 2 | Interface móvel, captura offline e revisão |
| Dev 3 | Sincronização, tarefas, perfis de acesso e deploy |
| Estudante de medicina | Fluxo TB, distinção entre relato e confirmação, casos e ações plausíveis |

**Plano B:**

- Áudio ruim: texto digitado; voz é extensão.
- Sem internet: captura e consulta local continuam; interpretação aguarda conexão.
- Sincronização incompleta: demonstrar armazenamento local e importação explícita, sem alegar sincronização automática.
- Diretório sem confirmação suficiente: limitar a encaminhamento interno para responsável conhecido.
- IA instável: formulário estruturado e tarefas permanecem funcionais.

O armazenamento offline do MVP conterá apenas dados sintéticos. Segurança para dados reais de campo será uma etapa própria de implantação.

**Cronograma comum, em horas corridas:**

| Janela | Resultado |
|---|---|
| H0–4 | Ler kit, escolher usuário/decisão e congelar recorte |
| H4–16 | Um caso completo funcionando |
| H16–30 | Revisão, persistência e tratamento de falhas |
| H30–42 | Avaliação reservada, comparação com referência e correções |
| H42–50 | Deploy, contingência e gravação |
| H50–60 | Pitch, vídeo ≤2 min, resumo de uma página e ensaio |

As horas restantes são margem de entrega. A divisão deve incluir descanso; não pressupõe sessenta horas de trabalho contínuo de cada integrante.

**5. Adaptação ao desafio revelado às 20h**

Reaproveitaria o núcleo **entrada → extração → evidência → revisão → ação → retorno**. A adaptação precisa mudar usuário, regras, dados e avaliação; trocar o nome da doença não basta.

| Tema revelado | Reaproveitamento de Encaminha Auditável | Reaproveitamento de Vínculo TB | Limite essencial |
|---|---|---|---|
| **Saúde mental** | Preparar informação para discussão/encaminhamento APS–RAPS | Continuidade e barreiras de acesso ao cuidado | Não criar triagem autônoma de suicídio ou decidir destino assistencial pelo LLM |
| **Idosos** | Síntese documental para referência e contrarreferência | Retornos, transporte, cuidador e comunicação | Confirmar quem relatou, sobre quem e em qual data |
| **Indígenas** | Apoio documental no fluxo indicado pelo kit | Navegação e continuidade com equipes e agentes locais | Não assumir idioma, organização territorial ou equivalência cultural |
| **Vacinação** | Reutilizar extração/revisão para transcrição, se o kit trouxer registros | Pendência registrada, barreira e busca ativa | Histórico ausente não significa pessoa não vacinada; calendário versionado |
| **Saúde bucal** | Preparar encaminhamento ao serviço especializado definido | Acompanhar acesso e conclusão do cuidado | Critérios devem ser curados com referência odontológica |
| **Materno-infantil** | Organizar informação para cuidado compartilhado | Converter em Elo Gestante: pendência, barreira, ação e retorno | Retirar bot de emergência e escore prognóstico em sintéticos |
| **Crônicos** | Qualificar documentação para cuidado especializado | Converter em Retoma Território | Periodicidade de indicador não substitui avaliação clínica individual |

**Nos primeiros 90 minutos:** identificar a decisão exigida pelo kit, conferir dados e restrições, escolher a versão compatível e congelar uma jornada. Se o kit exigir previsão territorial ou leitura de caderneta, a escolha correta pode ser migrar para Radar ou Vacina Legível.

**6. As dez perguntas mais difíceis para cada TOP 1**

**Trilha 1 — Encaminha Auditável**

1. **“Por que não usar um formulário com campos obrigatórios?”**  
   Porque a entrada já existe em narrativa. Vamos comparar extração e revisão com um checklist sem IA; o valor depende de economizar trabalho com fidelidade.

2. **“Vocês vão reduzir a fila?”**  
   Ainda não demonstramos isso. Medimos qualidade documental e retrabalho; espera também depende de oferta, regulação e outros fatores.

3. **“O verificador pode aprovar uma alucinação?”**  
   Pode. Por isso não recebe a função de certificar segurança: mostramos a evidência, verificamos campos por código e exigimos revisão.

4. **“O protocolo está desatualizado ou não vale no município?”**  
   A versão e jurisdição ficam visíveis. O protótipo usa um documento declarado; implantação depende de confirmação e atualização pelo responsável local.

5. **“Vocês vão atrasar quem não consegue fazer o exame solicitado?”**  
   A pendência permite justificativa e continuidade da decisão profissional. A ferramenta não bloqueia o encaminhamento.

6. **“Revisar tudo não toma mais tempo que escrever?”**  
   Essa é uma hipótese central do teste. Mediremos tempo e correções; se não houver ganho, precisaremos mudar o fluxo.

7. **“Isso já está integrado ao PEC ou SISREG?”**  
   Não. O MVP exporta conteúdo revisado. Integração exige mecanismo aceito, autorização e homologação específicos.

8. **“Quem validou clinicamente?”**  
   Ninguém ainda. Há curadoria do estudante e avaliação técnica em sintéticos; implantação requer avaliação clínica e regulatória.

9. **“Qual é o diferencial diante dos concorrentes?”**  
   A hipótese é revisão rápida com evidência por campo e adequação ao fluxo local. Isso precisa ser comparado com produtos e processos existentes.

10. **“Quem paga e quanto custa?”**  
    O comprador potencial é a rede de saúde. O MVP mede consumo por caso; preço depende de integração, suporte e manutenção. Não temos contrato nem ROI comprovado.

**Trilha 2 — Vínculo TB**

1. **“A IA resolve falta de transporte, alimentação ou equipe?”**  
   Não. Ela organiza a informação e o retorno das ações. Barreira sem recurso disponível permanece explicitamente sem solução.

2. **“Por que isso é melhor que uma planilha?”**  
   Pela interpretação de relatos, negações e passagem entre profissionais. Compararemos esse ganho com formulário e planilha.

3. **“Por que retiraram a previsão de interrupção?”**  
   Porque não demonstramos dados e validação temporal adequados. O acompanhamento pode gerar valor sem atribuir probabilidades frágeis às pessoas.

4. **“Como evitam transformar vulnerabilidade em rótulo?”**  
   Não produzimos escore pessoal de adesão. Registramos barreiras confirmadas e ações de apoio, com acesso restrito e possibilidade de correção.

5. **“Como identificam alguém sem documento?”**  
   A equipe seleciona o cadastro e confirma a identidade pelo fluxo assistencial. O MVP não une automaticamente registros nem usa biometria.

6. **“E se o aparelho for roubado?”**  
   Dados reais exigem projeto de segurança para dispositivo, acesso e armazenamento. A demonstração offline usa apenas sintéticos; não alegamos implantação pronta.

7. **“A pessoa disse que tomou o remédio. Vocês registram TDO?”**  
   Não automaticamente. Relato de tomada e dose observada são eventos distintos; a confirmação compete ao profissional no fluxo apropriado.

8. **“O sistema responde sobre náusea, icterícia ou outro sintoma?”**  
   Ele preserva o relato para avaliação da equipe. O MVP não interpreta gravidade nem recomenda alteração de tratamento.

9. **“Como sabem que o serviço social vai receber?”**  
   Só mostramos disponibilidade quando confirmada. Encaminhar e ser recebido são etapas distintas, e o retorno fica registrado.

10. **“Como vão provar impacto e sustentar a operação?”**  
    Primeiro, tempo de registro, fidelidade, contato restabelecido e ações concluídas. Cura e interrupção exigem seguimento real; sustentabilidade exige comprador, responsável operacional e custo completo definidos.
