**Minhas apostas iniciais são Encaminha Seguro, na trilha 1, e Vínculo TB, na trilha 2.** Ambas permitem demonstrar impacto potencial, IA pertinente, revisão humana e tratamento de erros — aproveitando diretamente a experiência da equipe com RAG e detecção de alucinações.

A escolha definitiva deve acompanhar o problema revelado: **aderência ao kit vale mais que preservar a ideia favorita.** As seis propostas abaixo são recortes adaptáveis.

Três premissas para interpretar os planos:

- **Notas são estimativas estratégicas**, condicionadas a boa aderência ao desafio e execução completa. Não representam validação clínica.
- **Custos são faixas preliminares de infraestrutura e inferência**, com baixo volume e recursos compartilhados entre aproximadamente dez unidades/equipes. Excluem equipamentos, integração inicial, suporte, capacitação e validação.
- Os roteiros de **8 minutos incluem apresentação e demonstração**, conforme o briefing.

**Um cuidado importante com o SUS em 2026:** o Siaps substitui progressivamente o Sisab. Existe API oficial para transmitir registros LEDI ao PEC, com requisitos de versão, HTTPS e credenciais municipais; isso não equivale a uma API pública para consultar ou alterar livremente prontuários. No hackathon, eu demonstraria importação sintética e exportação revisada, deixando o conector real como etapa de implantação. [Calendário Siaps](https://sisaps.saude.gov.br/sistemas/siaps/docs/manual/calendario-siaps/), [API LEDI](https://sisaps.saude.gov.br/sistemas/esusaps/docs/manual/APOIO/API_transmissao/).

---

**1. TRILHA 1 — Atenção Primária e Saúde Digital**

**Ideia 1 — Retoma APS: transformar pendências de acompanhamento em ações da equipe**

**Problema e relevância.** Pessoas com condições crônicas podem perder o acompanhamento por dificuldades de transporte, trabalho, comunicação e organização do serviço. O Vigitel 2024 encontrou diagnóstico médico referido de **hipertensão em 29,7%** e de **diabetes em 12,9%** dos adultos das capitais e do Distrito Federal. Esses percentuais não devem ser extrapolados diretamente para toda a população brasileira. [Vigitel Brasil 2006–2024](https://www.gov.br/saude/pt-br/centrais-de-conteudo/publicacoes/svsa/vigitel/vigitel-brasil-2006-2024.pdf).

- **Usuário principal:** enfermeiro da ESF, com participação dos ACS. O produto organiza um ciclo: identificar pendência → entender barreira → atribuir ação → registrar resultado.
- **Demo de 8 min:** **0–1:** apresentar uma pessoa fictícia com diabetes que perdeu o retorno. **1–3:** importar uma carteira sintética e mostrar retornos previstos que venceram. **3–5:** processar um relato do ACS — “não foi porque o ônibus deixou de passar” — e sugerir uma tarefa administrativa pertinente. **5–6:** mostrar um relato ambíguo que exige confirmação. **6–8:** concluir a tarefa, atualizar o painel e apresentar métricas e implantação.
- **IA necessária:** LLM com extração estruturada para reconhecer barreiras, negações e referências temporais nos relatos. As regras de pendência usam datas e critérios definidos pela equipe. O ganho da IA deve ser comparado com busca por palavras-chave; ela não precisa calcular um “risco de abandono”.
- **Dados:** carteira e relatos inteiramente sintéticos; PCDT de Diabete Melito Tipo 2 como referência selecionada; CNES para contexto da rede; relatórios públicos Sisab/Siaps para caracterização agregada. Os relatórios públicos não fornecem uma carteira nominal longitudinal.
- **Implantação:** estimativa de **R$ 50–150/UBS/mês** em infraestrutura. Enfermeiro coordena; ACS atualiza barreiras durante sua rotina. Formulários funcionam sem conexão e sincronizam posteriormente; a interpretação por API aguarda conexão. O piloto começa com um extrato municipal autorizado e saída revisável, antes de qualquer integração de escrita no PEC.
- **Segurança/LGPD:** cada barreira extraída aparece junto ao trecho original. “Informação não encontrada” permanece diferente de “cuidado não realizado”. Profissional confirma tarefas e critérios de acompanhamento; mensagens ao cidadão usam linguagem neutra e canal acordado. Nenhuma mudança de medicamento é gerada.
- **Escala e sustentabilidade:** secretaria municipal ou consórcio paga implantação, manutenção e suporte por conjunto de equipes. Expansão posterior para outras linhas de cuidado, após pactuação das regras. Indicadores comerciais: tempo de organização da busca ativa e proporção de ações concluídas; efeitos sobre internações exigem avaliação posterior.
- **MVP em 60h:** uma condição, uma equipe, 100 pessoas fictícias, três tipos de pendência, cinco categorias de barreira, quadro de tarefas e exportação CSV. Avaliar extração em 30 relatos sintéticos, incluindo negação e informação ausente.
- **Principal risco:** criar uma segunda lista que exige alimentação manual. A prova de valor depende de encaixar o produto na reunião e na rotina já existentes da equipe.

**Ideia 2 — Encaminha Seguro: preparar encaminhamentos completos e verificáveis**

**Problema e relevância.** O profissional precisa transformar informações dispersas em uma solicitação que permita avaliação pela regulação. No Rio Grande do Sul, a fila de consultas especializadas tinha **403.942 pessoas em julho de 2025**; a parceria de qualificação da regulação com o TelessaúdeRS informou redução de **26,6 mil pessoas em seis meses**. É evidência da relevância de qualificar o processo, sem demonstrar que um aplicativo de IA reproduziria esse efeito. [SES-RS](https://saude.rs.gov.br/parceria-entre-secretaria-da-saude-e-telessauders-reduziu-em-26-6-mil-pacientes-a-fila-por-consultas-especializadas).

- **Usuário principal:** médico da APS; regulador como segundo usuário. A proposta melhora a informação encaminhada e preserva a decisão profissional.
- **Demo de 8 min:** **0–1:** mostrar o problema de uma solicitação incompleta. **1–3:** inserir um caso fictício e o motivo do encaminhamento. **3–5:** exibir campos encontrados, informações ausentes e referência exata ao protocolo; gerar rascunho com aprovação campo a campo. **5–6:** introduzir um exame inexistente e mostrar sua rejeição. **6–8:** apresentar comparação com preenchimento manual, limites e implantação.
- **IA necessária:** LLM para extrair informações do texto clínico e relacioná-las aos requisitos do protocolo; RAG restrito ao corpus aprovado; validação de campos e citações. O diferencial é mostrar **qual informação veio do caso e qual exigência veio do protocolo**.
- **Dados:** casos sintéticos; [Protocolo Estadual de Regulação do Acesso Ambulatorial de Goiás](https://goias.gov.br/saude/wp-content/uploads/sites/34/regulacao_estadual/protocolos-regulacao-acesso-ambulatorial-eletivo/PROTOCOLO%20ESTADUAL%20DE%20REGULA%C3%87%C3%83O%20DO%20ACESSO%20AMBULATORIAL_2024.pdf); protocolos públicos do Ministério da Saúde/TelessaúdeRS, com identificação de jurisdição e versão. Escolher um documento principal e verificar sua vigência para o piloto.
- **Implantação:** **R$ 80–200/UBS/mês** em infraestrutura. Uso no computador da consulta. Protocolo e formulário podem ficar disponíveis localmente; geração por API depende de conexão. Saída inicial: resumo revisado para o sistema de regulação adotado pelo município. PEC, SISREG e sistemas estaduais exigem conectores e autorizações próprios.
- **Segurança/LGPD:** cada afirmação clínica precisa de evidência na entrada; campo sem evidência fica vazio. Referência inexistente invalida a justificativa. Documento recuperado é tratado como dado, inclusive diante de instruções maliciosas. Médico revisa e assina. Pendência documental permite justificativa e decisão humana, evitando atrasar situações urgentes ou exigir exames indisponíveis.
- **Escala e sustentabilidade:** SMS, SES ou consórcio regional contrata por rede; fornecedores de prontuário são potenciais parceiros de distribuição. O contrato financia atualização de protocolos e avaliação. Métricas iniciais: completude, tempo de elaboração e devolução por insuficiência de informação; redução da espera é hipótese posterior.
- **MVP em 60h:** uma especialidade, dois ou três motivos frequentes, um protocolo principal, 30 casos sintéticos e tela de revisão. Comparar regras simples com extração por IA; medir campos incorretamente preenchidos, omissões e citações válidas.
- **Principal risco:** um texto convincente esconder informação inventada — ou o protocolo escolhido divergir do fluxo municipal. O produto precisa tornar a conferência rápida.

**Ideia 3 — Vacina Legível: conferir registros de cadernetas com ajuda de visão computacional**

**Problema e relevância.** Cadernetas físicas com datas, abreviações e registros pouco legíveis dificultam reconstruir o histórico. A cobertura brasileira de poliomielite em 2024 foi apresentada como **90,3%**, abaixo da **meta de 95%**, em documento do Ministério da Saúde com dados extraídos em setembro de 2025. Isso sustenta a importância da conferência e busca ativa, sem provar que ilegibilidade seja a causa da baixa cobertura. [Estratégia de multivacinação](https://www.gov.br/saude/pt-br/vacinacao/publicacoes/multivacinacao-2025-estrategia-para-atualizacao-da-caderneta.pdf), [Poliomielite — MS](https://www.gov.br/saude/pt-br/assuntos/saude-de-a-a-z/p/poliomielite/).

- **Usuário principal:** profissional da sala de vacinação; ACS pode apoiar a coleta, conforme fluxo local.
- **Demo de 8 min:** **0–1:** apresentar uma caderneta fictícia. **1–3:** fotografar e extrair vacina, dose e data. **3–5:** conferir os campos lado a lado com os recortes da imagem. **5–6:** mostrar uma data ilegível que fica pendente. **6–8:** apresentar histórico conferido, possíveis pendências e tempo de transcrição.
- **IA necessária:** OCR e modelo multimodal para reconhecer campos e normalizar abreviações. Regras versionadas comparam exclusivamente os registros confirmados com o calendário. A IA resolve a leitura; o profissional decide a conduta.
- **Dados:** imagens de cadernetas inteiramente sintéticas; dados agregados de cobertura do PNI; [Instrução Normativa do Calendário Nacional de Vacinação 2026](https://www.gov.br/saude/pt-br/vacinacao/publicacoes/instrucao-normativa-que-instrui-o-calendario-nacional-de-vacinacao-2026.pdf/view). O histórico individual da RNDS não é uma base pública disponível para importar.
- **Implantação:** **R$ 70–250/UBS/mês**, dependendo do volume de imagens. Celular institucional ou webcam; captura e preenchimento manual disponíveis sem conexão. A inferência pode ocorrer após sincronização. Produção começa com transcrição conferida e compatibilização com o sistema de vacinação utilizado.
- **Segurança/LGPD:** confirmação obrigatória de vacina, dose e data; imagem original visível; exclusão do arquivo após o prazo definido. Ausência de registro não significa ausência de vacinação. Saída pode ser “histórico insuficiente para concluir”. O sistema não autoriza aplicação automaticamente.
- **Escala e sustentabilidade:** contratação municipal vinculada à organização da vacinação, com expansão gradual de formatos e faixas etárias. A manutenção do calendário integra o contrato.
- **MVP em 60h:** um formato de caderneta, duas vacinas e uma faixa etária. Priorizar campos impressos e datas legíveis; incluir exemplos manuscritos como teste de abstenção. Avaliar precisão por campo e proporção de registros que exigem correção.
- **Principal risco:** funcionar apenas nas imagens preparadas para a apresentação. Mostrar variações de iluminação, rotação e legibilidade é essencial para uma demo honesta.

---

**2. TRILHA 2 — Saúde Pública e Populações em Situação de Vulnerabilidade**

**Ideia 1 — Vínculo TB: apoiar continuidade do cuidado diante de barreiras sociais**

**Problema e relevância.** Pessoas em tratamento podem perder contato com o serviço por mudança de território, transporte, trabalho, efeitos adversos e outras barreiras. Goiás notificou **1.050 casos novos de tuberculose em 2024**. O boletim estadual apresentou **17,3% de interrupção do tratamento**, excluindo transferências do cálculo do indicador de encerramento. [Boletim epidemiológico da SES-GO](https://goias.gov.br/escoladesaude/wp-content/uploads/sites/34/boletins/epidemiologicos/diversos/2025/Perfil%20epidemiol%C3%B3gico%20e%20sociodemogr%C3%A1fico%20dos%20casos%20de%20tuberculose%20notificados%20em%20Goi%C3%A1s%20no%20ano%20de%202024.pdf).

- **Usuário principal:** enfermeiro responsável pelo acompanhamento, articulado com ACS, Consultório na Rua e referência municipal de tuberculose. Público inicial: pessoas em tratamento com barreiras sociais documentadas.
- **Demo de 8 min:** **0–1:** apresentar uma trajetória fictícia de cuidado. **1–3:** reunir registros de encontros em uma linha do tempo. **3–5:** interpretar “mudou de local e não consegue chegar à unidade”, mostrando trecho de origem e tarefas possíveis. **5–6:** demonstrar uma contradição entre dois relatos que exige confirmação. **6–8:** registrar contato, atribuir responsável e mostrar o acompanhamento.
- **IA necessária:** extração de eventos, datas e barreiras em narrativas; resumo fiel para passagem entre profissionais; RAG para localizar orientação operacional. Alertas de atraso seguem regras explícitas. O MVP não precisa prever quem “vai abandonar”.
- **Dados:** atendimentos e trajetórias sintéticos; SINAN-Tuberculose em tabulações públicas; conjunto **Tuberculose — SES**, do Dados Abertos Goiás; Manual de Recomendações para o Controle da Tuberculose; guia estadual para ACS e guia de proteção social. Dados agregados contextualizam o problema; as trajetórias da demo são fictícias.
- **Implantação:** **R$ 50–150/equipe/mês** em infraestrutura; atendimento e registro de campo disponíveis sem conexão. Enfermeiro revisa a lista na rotina de acompanhamento. Piloto usa poucos campos de um extrato autorizado; registro assistencial permanece no sistema oficial. Notificação ao SINAN exige fluxo próprio.
- **Segurança/LGPD:** acesso restrito à equipe responsável; contato apenas por canal seguro acordado; notificações externas sem mencionar TB. Cada evento distingue relato, confirmação e inferência. Alterações de esquema, dose, diagnóstico e encerramento permanecem com os responsáveis assistenciais. Não usar raça, situação de rua ou uso de substâncias para produzir um rótulo punitivo de adesão.
- **Escala e sustentabilidade:** secretaria municipal/estadual contrata acompanhamento e suporte ao programa de TB. Expansão para outras condições depende de redesenho e avaliação. Indicadores: tempo até restabelecer contato, barreiras encaminhadas e tarefas concluídas; cura e interrupção exigem seguimento real.
- **MVP em 60h:** 30 trajetórias sintéticas, cinco barreiras, linha do tempo, tarefas, registro de tentativa de contato e resumo verificável. Avaliar fidelidade temporal e extração em relatos com negação, datas vagas e versões conflitantes.
- **Principal risco:** identificar uma barreira que o serviço não consegue resolver. A demo precisa ligar cada ação a um responsável e a um recurso plausível, com estado “ainda sem solução”.

**Ideia 2 — Radar Equidade: antecipar pressão por dengue e orientar ações territoriais**

**Problema e relevância.** Gestores precisam distribuir equipes e ações entre territórios com diferentes necessidades e capacidade de notificação. O painel da SES-GO apresentava **179.860 notificações de dengue entre as semanas epidemiológicas 1 e 46 de 2026**. É um recorte parcial, sujeito a atualização. [Painel de dengue da SES-GO](https://indicadores.saude.go.gov.br/pentaho/api/repos/%3Adengue%3Apaineis%3Aboletim_dengue.wcdf/generatedContent).

- **Usuário principal:** coordenação municipal/regional de vigilância, em articulação com APS e agentes de combate a endemias.
- **Demo de 8 min:** **0–1:** apresentar um cenário de recursos limitados. **1–3:** reproduzir uma semana histórica sem revelar os dados posteriores. **3–5:** mostrar previsão de uma semana e comparação com uma referência sazonal simples. **5–6:** simular a distribuição de capacidade entre territórios, explicitando critérios de equidade. **6–8:** revelar o observado, o erro e as limitações.
- **IA necessária:** modelo pequeno de previsão de contagens, por exemplo regressão regularizada ou boosting com defasagens temporais. A distribuição de recursos usa critérios e otimização explícitos; essa parte não precisa ser chamada de IA. O modelo deve justificar seu uso superando uma referência simples.
- **Dados:** **Dengue — SES**, do Dados Abertos Goiás; séries municipais do [InfoDengue](https://info.dengue.mat.br/services/api); população e indicadores agregados do IBGE. Clima do INMET é extensão, se houver tempo. Separar previsão epidemiológica municipal de análise de vulnerabilidade: dados municipais não sustentam previsões reais por quarteirão.
- **Implantação:** **R$ 500–1.500/município/mês** em infraestrutura, equivalentes a R$ 50–150 por UBS em uma rede de dez unidades. Atualização semanal; última análise permanece consultável sem conexão. Operação pela vigilância, sem necessidade de escrita no PEC.
- **Segurança/LGPD:** trabalhar com agregados; proteger contagens pequenas; mostrar incerteza, atualização e qualidade dos dados. Menos notificações não significam necessariamente menor necessidade. Gestor aprova a distribuição e pode reservar capacidade para territórios com informação precária. O painel não classifica risco individual de pacientes.
- **Escala e sustentabilidade:** SES, municípios e consórcios financiam análise regional compartilhada. Sustentabilidade depende da manutenção das fontes e do apoio à decisão, além do mapa.
- **MVP em 60h:** três municípios goianos, série semanal, um horizonte de previsão, uma referência sazonal, avaliação temporal e simulador simples de capacidade. Usar mapa municipal; qualquer cenário intramunicipal sintético deve aparecer claramente identificado.
- **Principal risco:** vazamento temporal ou uso de bases retrospectivamente corrigidas produzir uma precisão artificial. Sem histórico das versões disponíveis em cada data, apresentar o resultado como avaliação retrospectiva, sem alegar desempenho operacional prospectivo.

**Ideia 3 — Ponte Rua: encaminhamento assistido entre saúde e proteção social**

**Problema e relevância.** Uma orientação só é útil se o serviço realmente puder receber a pessoa e o encaminhamento tiver acompanhamento. Estudo do Ipea identificou **327.911 pessoas em situação de rua inscritas no Cadastro Único em dezembro de 2024**; esse é um registro administrativo, não um censo de toda a população em situação de rua. O Plano Municipal de Saúde de Goiânia informa **quatro equipes de Consultório na Rua em 2024**. [Ipea](https://www.ipea.gov.br/portal/publicacao-item?id=8afe8063-83e3-4fd5-babf-e0202e4d0345), [PMS Goiânia 2026–2029](https://saude.goiania.go.gov.br/wp-content/uploads/sites/3/2026/02/PMS-2026-A-2029-04fev2026.pdf).

- **Usuário principal:** profissional do Consultório na Rua, UBS ou assistência social. O cidadão participa do plano com apoio presencial.
- **Demo de 8 min:** **0–1:** apresentar uma necessidade fictícia. **1–3:** registrar relato com necessidades de saúde e dificuldades de acesso. **3–5:** extrair necessidades e mostrar opções de serviços com fonte, requisitos e atualização. **5–6:** marcar uma informação como desatualizada e demonstrar a necessidade de confirmação. **6–8:** produzir orientação simples e registrar o retorno do encaminhamento.
- **IA necessária:** LLM para estruturar demandas e produzir linguagem acessível; RAG sobre serviços e fluxos locais; classificação de necessidades revisada pelo profissional. A seleção final considera dados estruturados confirmados. O ganho é transformar um relato amplo em um encaminhamento executável.
- **Dados:** CNES; consulta pública do CadSUAS; Censo SUAS; páginas oficiais locais e diretório curado. Casos e disponibilidade de atendimento da demo são sintéticos. CNES e CadSUAS ajudam a identificar equipamentos, mas não garantem horário, vaga ou acolhimento atual. [Consulta pública CadSUAS](https://www.gov.br/mds/pt-br/acesso-a-informacao/perguntas_frequentes).
- **Implantação:** **R$ 50–150/equipe/mês** em infraestrutura. Diretório local consultável sem conexão; atualização quando disponível. Profissional da rede opera o produto; o município designa responsável pela curadoria. No e-SUS, entra apenas o registro assistencial pertinente, revisado. Articulação com o SUAS requer governança específica.
- **Segurança/LGPD:** cadastro mínimo com identificador local, sem exigir CPF para usar o protótipo. Compartilhar apenas o necessário para cada destino. Excluir localização contínua e reconhecimento facial. Falta de fonte ou atualização impede afirmar disponibilidade. Necessidades urgentes seguem o fluxo assistencial do profissional presente.
- **Escala e sustentabilidade:** contratação municipal articulada entre saúde e assistência, com responsável financeiro e operacional definido. Escala por implantação de diretórios locais. Indicadores: encaminhamentos efetivamente recebidos, retornos documentados e deslocamentos evitáveis.
- **MVP em 60h:** um distrito de Goiânia, oito a dez serviços, cinco tipos de necessidade, 20 casos sintéticos e acompanhamento de encaminhamento. Texto é suficiente; áudio entra apenas se o fluxo principal estiver completo.
- **Principal risco:** o diretório ficar desatualizado e causar deslocamentos inúteis. Curadoria e confirmação operacional precisam fazer parte do serviço contratado.

---

**Notas estimadas nos critérios do edital**

Estas notas pressupõem aderência ao kit e funcionamento demonstrável. A incerteza pré-revelação é de aproximadamente **±5–8 pontos**.

| Ideia | Impacto /20 | MVP /20 | IA /15 | Implantação /15 | Segurança /15 | Escala /10 | Pitch /5 | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Retoma APS | 19 | 18 | 13 | 14 | 14 | 9 | 4 | **91** |
| Encaminha Seguro | 19 | 19 | 14 | 13 | 14 | 9 | 5 | **93** |
| Vacina Legível | 18 | 17 | 14 | 12 | 13 | 9 | 4 | **87** |
| Vínculo TB | 20 | 18 | 14 | 13 | 14 | 9 | 5 | **93** |
| Radar Equidade | 20 | 18 | 14 | 12 | 13 | 9 | 4 | **90** |
| Ponte Rua | 19 | 18 | 13 | 13 | 14 | 8 | 4 | **89** |

Os principais motivos dos descontos:

- **Retoma APS:** boa implantação potencial, mas depende de dados locais e tem uma parcela grande de valor entregue por regras e organização.
- **Encaminha Seguro:** excelente demonstração e aderência à experiência da equipe; integração e atualização de protocolos reduzem a viabilidade imediata.
- **Vacina Legível:** IA muito pertinente, com maior risco de desempenho e segurança na leitura de documentos variados.
- **Vínculo TB:** alto impacto e equidade; implantação depende da capacidade de resposta da rede às barreiras encontradas.
- **Radar Equidade:** forte relevância pública; incerteza dos dados e validação temporal pesam na implantação e segurança.
- **Ponte Rua:** fluxo demonstrável e útil; curadoria local aumenta o custo de expansão, e a necessidade de IA exige uma comparação convincente com formulários e filtros.

---

**3. Arquitetura base reutilizável e preparação anterior à revelação**

Eu prepararia **componentes genéricos, separados e declarados**, preservando para depois da revelação o fluxo de saúde, as regras e a solução demonstrável. Essa é uma interpretação conservadora do briefing fornecido; restrições adicionais do kit devem orientar o uso desses componentes.

**Fluxo comum:**

Entrada → validação → extração por IA → evidências e regras → revisão humana → tarefa ou documento aprovado → auditoria.

**Componentes técnicos:**

| Componente | Implementação suficiente para o evento | Reutilização |
|---|---|---|
| Interface | React/Next.js, formulários e revisão lado a lado | Todas |
| API | FastAPI ou stack que a equipe já domina | Todas |
| Armazenamento | SQLite na demonstração; caminho para PostgreSQL | Todas |
| Importação/exportação | CSV, JSON e documento de saída | Todas |
| Extração | LLM com saída em esquema estruturado | Retoma, Encaminha, TB, Ponte |
| Recuperação | Corpus pequeno com busca textual/BM25 e metadados | Encaminha, TB, Ponte |
| Imagens | Adaptador de OCR/modelo multimodal | Vacina |
| Séries temporais | Pipeline separado de treinamento e avaliação | Radar |
| Auditoria | Entrada, versão, fonte, edição e aprovação | Todas |

A interface central deveria mostrar, em uma mesma tela: **entrada original → informação extraída → evidência → correção/aprovação**. Essa apresentação transforma a segurança em algo que a banca consegue observar.

**O que preparar antes:**

- Ambiente, dependências, deploy vazio e acesso às APIs.
- Componentes de formulário, tabela, upload e comparação de versões.
- Adaptadores genéricos de LLM, OCR e recuperação, sem fluxo clínico configurado.
- Validação de esquemas, tratamento de indisponibilidade e medição de latência/custo.
- Estrutura genérica de auditoria e testes com exemplos sem conteúdo de saúde.
- Inventário de bibliotecas, modelos, licenças e componentes preexistentes.

**O que construir após a revelação:**

- Jornada do usuário e telas específicas.
- Esquema dos dados de saúde, regras, prompts e corpus selecionado.
- Casos sintéticos, critérios de avaliação e respostas esperadas.
- Indicadores de impacto, pitch e demonstração integrada.

**Segurança comum às seis propostas**

No evento, eu usaria **dados individuais inteiramente sintéticos e dados públicos agregados**. Retirar nome ou substituir CPF não basta, por si só, para tornar um registro anônimo.

Para implantação real, o plano precisa definir controlador e operador, finalidade, hipótese legal, acesso por função, retenção, registro de operações e tratamento dos dados pelo fornecedor de IA. O uso assistencial pelo poder público deve seguir sua finalidade e enquadramento próprios; um consentimento genérico não resolve toda essa governança. [Guia da ANPD para o poder público](https://www.gov.br/anpd/pt-br/centrais-de-conteudo/materiais-educativos-e-publicacoes/guia_orientativo_tratamento_de_dados_pessoais_pelo_poder_publico).

Para alucinações:

1. Preservar evidência textual ou visual para cada campo extraído.
2. Validar datas, números, identificadores e existência das referências por código.
3. Separar fato documentado, interpretação e informação ausente.
4. Abster-se quando faltar suporte e permitir correção humana.
5. Avaliar erros em casos preparados para desafiar o sistema.

**Citação existente não garante interpretação correta**, e a concordância de dois modelos não comprova segurança. A experiência da equipe pode produzir um benchmark pequeno e convincente dessa diferença.

Produtos com finalidade médica precisam avaliar enquadramento como software como dispositivo médico. Revisão humana e o rótulo de protótipo não substituem essa avaliação. Durante o evento, soluções clínicas devem ser apresentadas como **protótipos não validados**; revisão pelo estudante de medicina ajuda na construção, mas não equivale a validação clínica. [Anvisa — perguntas e respostas sobre SaMD](https://www.gov.br/anvisa/pt-br/centraisdeconteudo/publicacoes/produtos-para-a-saude/manuais/software-como-dispositivo-medico-perguntas-e-respostas/%40%40download/file).

**Plano de execução em 60h**

| Janela | Resultado esperado |
|---|---|
| 0–4h | Aderência ao kit, usuário, decisão apoiada e recorte fechado |
| 4–16h | Um caso percorrendo entrada, processamento, revisão e saída |
| 16–32h | Fluxo completo e casos difíceis |
| 32–44h | Avaliação contra referência simples, correções e medição de custo |
| 44–52h | Deploy, modo degradado, ensaio e gravação de contingência |
| 52–60h | Resumo executivo, vídeo ≤2 min e pitch de 8 min |

Distribuição sugerida: um dev em backend/IA/avaliação; um em interface e revisão; um em dados, integração e deploy. O estudante de medicina mantém o recorte assistencial, os casos, as fontes e a narrativa do SUS. O escopo deve permitir descanso e ensaio.

---

**4. TOP 1 de cada trilha**

**Trilha 1 — Encaminha Seguro**

É a melhor combinação entre **demo forte, escopo controlável e vantagem técnica da equipe**. Em poucos minutos, a banca consegue observar um problema, uma informação recuperada, uma invenção rejeitada e um documento revisado.

A formulação de valor que eu usaria:

> “Ajudamos a APS a preparar encaminhamentos com informação verificável, reduzindo retrabalho para o profissional e para a regulação.”

O sucesso inicial deve ser medido por completude, fidelidade e tempo de elaboração. A redução de filas depende também da oferta assistencial. Se o kit se concentrar em longitudinalidade, ACS ou condições crônicas, **Retoma APS passa à frente**.

**Trilha 2 — Vínculo TB**

Tem um desfecho relevante, evidência estadual concreta e um recorte de vulnerabilidade ligado a ações reais. A IA pode demonstrar utilidade na leitura de relatos e continuidade da informação, enquanto o cuidado permanece com a equipe.

A formulação de valor:

> “Transformamos relatos dispersos e barreiras sociais em ações de acompanhamento, com responsável e retorno registrado.”

O momento decisivo da demo é mostrar **o que a equipe consegue fazer depois de identificar a barreira**. Se o kit trouxer séries epidemiológicas e uma decisão de alocação territorial, **Radar Equidade passa à frente**.
