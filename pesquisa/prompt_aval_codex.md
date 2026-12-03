Você é um JURADO CÉTICO do 1º IA Med Challenge (banca mista: gestor do SUS, médico de família, especialista em IA, healthtech, investidor). Abaixo estão o briefing e três portfólios de ideias produzidos por três agentes diferentes (A = Codex, B = Gemini, C = Claude). Você é o agente A (Codex): avalie com rigor sobretudo as ideias dos OUTROS dois agentes (pode comentar as suas para reconhecer erros). NÃO crie nem edite arquivos; responda apenas em texto, em português.

Entregue:
1. Para cada ideia dos outros agentes: nota 0–100 pelos critérios do edital (por critério), o ponto mais forte, a falha mais grave (ex.: dado inventado, escopo irreal para 60h, IA desnecessária, risco clínico, inviável numa UBS real, confunde trilha) e se você manteria, fundiria ou descartaria.
2. Verificação de fatos: aponte números ou normas citados que pareçam errados, desatualizados ou sem fonte confiável.
3. Convergências: quais conceitos aparecem em mais de um portfólio (sinal forte) e qual a melhor versão fundida de cada um.
4. Ranking final: TOP 3 por trilha (pode ser ideia fundida), com nota final e o escopo exato de MVP de 60h para o TOP 1 de cada trilha (telas, funcionalidade de IA demonstrada ao vivo, dados, divisão de tarefas entre 3 devs + 1 estudante de medicina, plano B se der errado).
5. Estratégia de adaptação: como reaproveitar o TOP 1 se o desafio revelado às 20h for diferente (ex.: saúde mental, idosos, indígenas, vacinação, saúde bucal, materno-infantil, crônicos).
6. As 10 perguntas mais difíceis que a banca faria ao TOP 1 de cada trilha e a melhor resposta curta.

=== BRIEFING ===
# Briefing — 1º IA Med Challenge 2026 (equipe selecionada)

## O evento
- Hackathon de IA em saúde, Faculdade de Medicina da UFG (Goiânia-GO). Realização: CEIA Saúde (UFG), Liga de IA, Inova FM. Correalização: HUB Goiás e SECTI/Governo de Goiás. Patrocínio: Unimed Goiânia.
- Desafio específico revelado HOJE 02/12 às 20h; equipes sorteadas entre duas trilhas (não escolhem):
  - TRILHA 1 — IA para Atenção Primária e Saúde Digital
  - TRILHA 2 — IA para Saúde Pública e Populações em Situação de Vulnerabilidade
- Desenvolvimento: 02/12 20h até 05/12 11h (~63h). Entregáveis às 11h de 05/12: MVP/demo, pitch, resumo executivo 1 página, vídeo ≤2 min. Pitch presencial: 8 min apresentação+demo + 7 min arguição.
- Permitido: IA generativa, LLMs, agentes, APIs, low-code, modelos open source, componentes preexistentes DECLARADOS. Proibido: solução integral pronta, dados reais identificáveis de pacientes (usar sintéticos, anonimizados, bases públicas). Soluções clínicas devem ser apresentadas como protótipo não validado.
- Kit do desafio pode trazer: problema, contexto clínico/gestão, público-alvo, restrições, dados disponíveis, critérios mínimos.

## Critérios de julgamento (100)
| Critério | Pts |
|---|---|
| Relevância do problema e impacto em saúde | 20 |
| Qualidade e funcionamento do MVP | 20 |
| Uso adequado e pertinente da IA | 15 |
| Viabilidade de implantação | 15 |
| Segurança, ética, LGPD e risco ao paciente | 15 |
| Escalabilidade e sustentabilidade | 10 |
| Qualidade do pitch e respostas à banca | 5 |
Desempate: impacto > MVP > viabilidade > segurança.
Banca: gestão pública/SUS, assistência/gestão em saúde, IA/tecnologia, healthtechs/iniciativa privada, empreendedorismo/investimento.

## Equipe (4)
- 3 graduandos de Ciência da Computação, pesquisadores do CEIA-UFG: nível avançado em programação, web/apps, LLMs/APIs/agentes, ML, pesquisa. Picos: um em low-code/no-code, um em UX/UI, um em negócios.
- 1 estudante de Medicina (conteúdo clínico, SUS).
- Experiência prévia: detecção de alucinações de LLM (Desafio BRACIS 2026/JusBrasil: classificar citações reais/inventadas, ensemble de transformers offline), RAG, benchmarks de LLM.
- Contexto pessoal (justificativa secundária, não central): equipe é de Goiânia; um integrante é do interior da Bahia — vivência com unidades de saúde precárias, distância, falta de profissionais.

## Ferramentas disponíveis no hackathon
Claude Code, Codex, Gemini/Antigravity, APIs de LLM, GPU local (RTX ~8GB), deploy em Vercel/Railway/Streamlit.

## Objetivo desta rodada
Antes da revelação do desafio: gerar um "portfólio" de ideias e planos para AS DUAS trilhas que maximizem TODOS os critérios, sejam construíveis em ~60h por 3 devs + 1 estudante de medicina, e possam ser ADAPTADAS rapidamente ao problema específico revelado. Pensar também em "blocos reutilizáveis" (arquitetura comum) que servem a várias ideias.

=== PORTFÓLIO A (Codex) ===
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

=== PORTFÓLIO B (Gemini) ===
Antes de entrar no portfólio, vale alinhar o **trunfo competitivo único** da equipe de vocês perante a banca (SUS, assistência, IA, healthtechs/Unimed e investimento):
1. **Diferencial técnico raro (CEIA/BRACIS 2026):** em hackathons de saúde, a objeção número 1 de médicos e gestores é *"e se a IA alucinar uma conduta?"*. Trazer um **verificador offline de citações/fidelidade (NLI/cross-encoder rodando na RTX local)** acoplado ao RAG transforma o que seria "mais um wrapper de LLM" em uma **IA auditável** — atacando diretamente **Segurança (15 pts)** e **Uso pertinente de IA (15 pts)**.
2. **Alinhamento regulatório atualizado (2025–2026):** citar na ponta da língua a **Resolução CFM nº 2.454/2026** (IA como ferramenta estritamente consultiva, autonomia médica e registro em prontuário), a **ANVISA RDC nº 657/2022** (SaMD — posicionando o MVP como protótipo não validado), a **LGPD Art. 11, II, "f"** (tutela da saúde + pseudonimização), o **Decreto nº 12.560/2025** (RNDS/HL7 FHIR R4) e as políticas vigentes (**PMAE/OCIs**, **Portaria GM/MS 3.493/2024** do novo cofinanciamento da APS e **Rede Alyne**) coloca a equipe dois degraus acima da média.

---

# 1. TRILHA 1 — Atenção Primária e Saúde Digital

---

## Ideia 1.1: **RegulaAPS** — Qualificador de Encaminhamentos e Telerregulação Auditável na APS

- **Nome curto e problema:** **RegulaAPS** — Reduzir encaminhamentos evitáveis, incompletos e sem priorização adequada da APS para a Atenção Especializada. Estudos do programa *TeleNordeste* (PROADI-SUS) mostraram redução de **9,4%** nos encaminhamentos gerais com suporte de telerregulação, enquanto teleinterconsultas em especialidades de alta fila (endocrinologia, cardiologia, psiquiatria) atingiram **96,5% a 98,7% de resolutividade na própria APS**; experiências como *RegulaSUS* e *Regula+Brasil* alcançaram cortes de até **30% nas filas especializadas** (MS/SciELO). Além disso, o **Programa Mais Acesso a Especialistas (PMAE / Agora Tem Especialistas)**, com **R$ 2,4 bilhões em 2025**, remunera estados e municípios por **Ofertas de Cuidado Integrado (OCIs)** com prazo máximo — exigindo encaminhamentos já qualificados na porta de entrada.
- **Usuário principal e fluxo da demo de 8 min:**
  - *Usuário principal:* Médico/enfermeiro da ESF na UBS (ponta solicitante) e médico regulador/teleconsultor (ponta reguladora).
  - *Demo (8 min):* **0–1,5 min:** Dor real da fila especializada em Goiás (1.536 UBS enviando pedidos vagos ao Complexo Regulador) e o custo de cada pedido devolvido. **1,5–5,5 min (ao vivo):** (1) Estudante de Medicina entra com um caso realístico sintético de APS (ex.: paciente hipertenso/diabético com dor torácica atípica ou nódulo tireoidiano) em texto livre/SOAP; (2) o **RegulaAPS** extrai dados clínicos, consulta os Protocolos de Encaminhamento (MS/TelessaúdeRS) via RAG e aciona o **Verificador Anti-Alucinação NLI local**, exibindo o selo verde de citação verificada (página/seção do protocolo clicável); (3) o sistema mostra um *Score de Qualificação* (ex.: 62% — falta TSH/ECG obrigatório antes de encaminhar), sugere manejo resolutivo na UBS ou teleconsultoria e calcula prioridade clínica (Vermelho/Amarelo/Verde); (4) teste adversário ao vivo: forçar pergunta fora do protocolo e mostrar o guardrail **recusando inventar conduta**; (5) com 1 clique, gera a guia estruturada pronta para copiar no e-SUS PEC/SISREG + payload JSON **HL7 FHIR R4 (`ServiceRequest`)**. **5,5–8 min:** Arquitetura, CFM 2.454/2026 + LGPD, viabilidade por UBS e modelo de escala (SUS + Unimed).
- **Onde e por que a IA é necessária:**
  - Regras rígidas (`if/else`) quebram diante de evoluções clínicas em texto livre (abreviações como *"HAS descomp, Cr 1,4, sem ECO"*), sinônimos e centenas de páginas de protocolos.
  - *Técnicas:* (1) **LLM com saída estruturada (JSON Schema)** para extrair entidades clínicas, exames presentes/ausentes e sinais de alarme; (2) **RAG Híbrido (BM25 + embeddings)** sobre os Protocolos de Encaminhamento do MS/TelessaúdeRS e linhas de cuidado das OCIs; (3) **Verificador de Alucinação/Entailment (NLI / cross-encoder offline na RTX 8GB)** que valida cada afirmação e critério gerado contra o trecho original do protocolo; (4) **Classificador de prioridade/completude** combinando escore clínico determinístico + probabilidade calibrada.
- **Dados utilizados (públicos/sintéticos):**
  - *Públicos oficiais:* Protocolos de Encaminhamento da Atenção Básica para a Atenção Especializada (MS + TelessaúdeRS — Cardiologia, Endocrinologia, Ginecologia, Ortopedia, Oftalmologia etc.), Manuais das OCIs/PMAE, tabelas públicas **CID-10**, **CIAP-2** e **SIGTAP**, e indicadores agregados de fila/produção ambulatorial do **SIA/SUS (DATASUS)** e **CNES** (Goiás).
  - *Sintéticos:* 30–50 vinhetas clínicas realistas de encaminhamento (incluindo casos completos, incompletos, evitáveis na APS e *red flags* urgentes) redigidas e revisadas pelo estudante de Medicina + conjunto de 15 casos "armadilha" para demonstrar métricas do verificador anti-alucinação.
- **Viabilidade de implantação real:**
  - *Conectividade e rotina:* Segundo o Censo UBS / TIC Saúde (2024–2025), **97,6%** das UBS já usam prontuário eletrônico e **94,6%** têm internet, mas apenas **25,3%** compartilham dados com a atenção especializada e **77,8%** têm PC conectado em todos os consultórios. Por isso, o RegulaAPS entra **sem trocar o PEC**: na Fase 1 opera como web app leve / extensão lateral (*copy-paste* estruturado para o e-SUS APS/SISREG/GERCON), e na Fase 2 integra via API **HL7 FHIR R4** (padrão oficial da RNDS pelo Decreto nº 12.560/2025).
  - *Custo estimado:* R$ 25 a R$ 60/UBS/mês em nuvem compartilhada pela secretaria (uso de LLM compacto + NLI local em servidor estadual/municipal), operado pelo próprio médico/enfermeiro durante os últimos 60 segundos da consulta e auditado pelo regulador.
- **Segurança, LGPD e risco ao paciente:**
  - *Humano no loop duplo:* apenas profissionais de saúde operam; a IA **nunca bloqueia** o médico de encaminhar — ela apenas aponta lacunas protocolares e exige confirmação explícita (justificativa clínica se divergir), gravando trilha de auditoria conforme a **Resolução CFM nº 2.454/2026**.
  - *Anti-alucinação:* toda recomendação sem suporte verificado pelo modelo NLI acima do limiar é suprimida ou marcada como *"Não consta no protocolo — avaliação médica soberana"*. Sinais de alarme críticos (*red flags*) possuem camada determinística redundante para nunca serem subestimados.
  - *LGPD e Regulação:* pseudonimização automática de PII (remoção de nome/CPF/CNS antes do LLM externo; base legal Art. 11, II, "f" para operação institucional futura, com zero retenção/treino de terceiros). Apresentado explicitamente como **protótipo não validado clinicamente**; em produção assistencial, prevê enquadramento e validação clínica como **SaMD (ANVISA RDC nº 657/2022)**.
- **Escalabilidade e modelo de sustentabilidade:**
  - *B2G (SUS):* contratação de piloto via **CPSI (Marco Legal das Startups — LC 182/2021)** por SMS/SES-GO ou Consórcios Intermunicipais de Saúde, financiada por recursos federais do **SUS Digital** (todos os 246 municípios de Goiás aderiram) e metas de eficiência do **PMAE/OCIs**.
  - *B2B (Saúde Suplementar — dupla via):* licenciamento SaaS por vida/médico para operadoras com rede própria de APS (ex.: modelo **Unimed Goiânia**), onde reduzir encaminhamentos desnecessários e exames repetidos gera ROI direto na sinistralidade.
- **Escopo de MVP construível em 60h (3 devs + 1 med):**
  - *Foco de corte:* cobrir **3 especialidades de altíssima fila** (ex.: Cardiologia, Endocrinologia e Ortopedia — alinhadas ao PMAE) em vez de todas as 30 especialidades.
  - *Divisão:* **Med (60h):** curadoria dos 3 protocolos MS/TelessaúdeRS, matriz de *red flags*, 40 casos sintéticos + roteiro de pitch; **Dev 1 (IA/NLI):** RAG híbrido + pipeline de extração + verificador anti-alucinação NLI rodando na RTX + benchmark quantitativo (precisão/taxa de bloqueio de alucinação); **Dev 2 (Backend/FHIR):** FastAPI, pseudonimizador PII, motor de regras *red flag*, gerador FHIR `ServiceRequest` + audit log; **Dev 3 (UX/Frontend):** interface limpa estilo SUS Digital (visão UBS + visão Regulador + painel de impacto simulado na fila + visualizador de protocolo com grifo).
- **Nota estimada (0–100):**
  - Relevância e impacto (20): **19**
  - Qualidade e funcionamento do MVP (20): **18**
  - Uso adequado e pertinente da IA (15): **14**
  - Viabilidade de implantação (15): **13**
  - Segurança, ética, LGPD e risco (15): **14**
  - Escalabilidade e sustentabilidade (10): **9**
  - Pitch e respostas à banca (5): **5**
  - **Total estimado: 92/100**
- **Principal risco de dar errado:** Latência alta (RAG + LLM + NLI > 15 segundos) travar a percepção de fluidez durante a demo de 8 minutos ou na rotina real da UBS. *Mitigação:* streaming da resposta, modelo LLM rápido para extração, NLI quantizado em GPU local e *cache/replay* de contingência caso o Wi-Fi do evento oscile.

---

## Ideia 1.2: **FaltaZero APS** — Predição de Absenteísmo e Busca Ativa Inteligente de Crônicos (HAS/DM)

- **Nome curto e problema:** **FaltaZero APS** — Combater o absenteísmo em consultas/exames e a perda de seguimento de pacientes crônicos (hipertensão e diabetes), que desperdiçam vagas, inflam hospitalizações evitáveis e derrubam o repasse financeiro dos municípios. Na rede estadual de Goiás (**SES-GO**), o absenteísmo atinge **26% nas consultas e 34% nos exames**; na atenção básica de Goiânia (**SMS**), gira em torno de **28%** (média Brasil ~25%). Em paralelo, as **Internações por Condições Sensíveis à Atenção Primária (ICSAP)** representam **~20,8% das internações do SUS** (~R$ 0,15 de cada R$ 1 gasto em internação hospitalar — DATASUS/SIH), e o **novo cofinanciamento da APS (Portaria GM/MS nº 3.493/2024)** vincula recursos federais a boas práticas longitudinais (consulta e PA aferida a cada 6 meses; HbA1c e exame dos pés anuais).
- **Usuário principal e fluxo da demo de 8 min:**
  - *Usuário principal:* Enfermeiro coordenador da eSF, recepção/agendamento da UBS e Agentes Comunitários de Saúde (ACS).
  - *Demo (8 min):* **0–1,5 min:** Os números de absenteísmo em Goiânia/Goiás (26%–34%) e o impacto duplo: paciente descompensado na UPA + perda de repasse da Portaria 3.493/2024. **1,5–5,5 min (ao vivo):** (1) Painel da eSF lista a agenda da semana seguinte já ranqueada por **risco de falta** + **risco de descompensação/pendência de indicador** (com explicação SHAP em português: *"distância > 6 km, 2 faltas anteriores, 45 dias entre marcação e consulta"*); (2) disparo ao vivo no simulador/WhatsApp para um paciente idoso hipertenso sintético: o paciente responde com um **áudio coloquial** (*"moça, tô sem dinheiro da passagem amanhã e minha pressão subiu, tô com dor na nuca"*); (3) Whisper transcreve, a IA classifica **cancelamento + possível sinal de alarme** -> automaticamente (a) **não** dá conduta clínica, envia orientação segura padronizada e abre **alerta vermelho** na tela da enfermeira/ACS para contato imediato; (b) sugere **encaixe inteligente em cascata** para o próximo paciente de maior risco clínico compatível na fila de espera da microárea; (4) dashboard de gestão mostra o ganho simulado nos indicadores do Siaps/Portaria 3.493 e vagas recuperadas/mês. **5,5–8 min:** Viabilidade, LGPD/segurança e modelo financeiro (municípios + Unimed).
- **Onde e por que a IA é necessária:**
  - Lembretes burros de SMS/WhatsApp ("Digite 1 para confirmar") falham com idosos, baixo letramento digital e não priorizam quem tem risco clínico real — como visto na própria necessidade de evoluir canais estáticos de confirmação.
  - *Técnicas:* (1) **ML tabular (LightGBM + SHAP)** para prever probabilidade de *no-show* e priorizar busca ativa combinando risco de falta × risco clínico (evitando desperdício de tempo do ACS); (2) **ASR (Whisper)** para compreender áudios informais de pacientes com baixa escolaridade; (3) **Classificador de intenção + detector determinístico/ML de sinais de alarme** para triar respostas livres sem deixar o LLM improvisar conselho médico; (4) **Otimizador de overbooking seguro / fila de encaixe** baseado na distribuição de probabilidade de comparecimento.
- **Dados utilizados (públicos/sintéticos):**
  - *Públicos reais:* **Medical Appointment No-Shows (SUS Vitória-ES / Kaggle)** — ~110 mil agendamentos públicos brasileiros anonimizados (com variáveis de hipertensão, diabetes, Bolsa Família, SMS, dias de espera e comparecimento) para treinar e validar o modelo de *no-show* com métricas reais; dados agregados de **ICSAP (DATASUS/SIH)** e parâmetros de boas práticas do **SISAB/Siaps (Portaria 3.493/2024)**.
  - *Sintéticos:* Microárea simulada de uma UBS em Goiânia (500 pacientes crônicos sintéticos) com histórico de PA, HbA1c, exames pendentes e interações de áudio simuladas.
- **Viabilidade de implantação real:**
  - *Operação:* não exige que o médico mude nada na consulta; opera na recepção/coordenação da eSF e gera lista diária enxuta para o ACS (compatível com a rotina do **e-SUS Território**).
  - *Integração:* importação diária de relatório CSV/JSON da agenda do PEC e-SUS APS (ou sistema municipal como *Mais Saúde Goiânia*) na Fase 1; webhook/FHIR `Appointment` na Fase 2.
  - *Conectividade e custo:* WhatsApp já está no bolso de >90% das famílias urbanas e periurbanas; quando o paciente não tem WhatsApp/sinal, o sistema direciona automaticamente para a rota presencial do ACS. Custo estimado: **R$ 80 a R$ 150/UBS/mês** (mensageria oficial Meta + inferência leve).
- **Segurança, LGPD e risco ao paciente:**
  - *Fronteira clínica rígida:* o bot **é estritamente administrativo-logístico** (confirmar, remarcar, lembrar jejum/documentos conforme folheto oficial). Proibido por arquitetura gerar diagnóstico ou ajuste de dose; qualquer menção a sintomas no áudio aciona uma camada de classificação de alarme + escalonamento humano imediato para a enfermagem da UBS.
  - *LGPD:* mensagens ao paciente **não expõem diagnóstico nem exames** na tela bloqueada (ex.: *"Consulta na UBS Setor X"*, nunca *"Consulta de HIV/Psiquiatria"*); coleta de opt-in no cadastro da UBS; dados tratados sob finalidade administrativa/assistencial da secretaria (controladora), sem treinamento de modelos de terceiros.
  - *Vieses:* auditoria de equidade no modelo de *overbooking* para impedir que pacientes vulneráveis (ex.: beneficiários de transferência de renda) sejam penalizados na marcação — o escore serve para **reforçar apoio/busca ativa**, nunca para negar vaga!
- **Escalabilidade e modelo de sustentabilidade:**
  - *Quem paga:* Secretarias Municipais de Saúde (o ganho no componente de qualidade da **Portaria 3.493/2024** e a redução de vagas ociosas se pagam em semanas), SES-GO (complemento inteligente ao *Canal Saúde Goiás*) e **operadoras privadas/Unimed Goiânia** (onde absenteísmo + gestão de crônicos em programas de medicina preventiva têm orçamento direto de redução de sinistralidade).
- **Escopo de MVP construível em 60h (3 devs + 1 med):**
  - *Foco de corte:* usar simulador web de WhatsApp + 1 número sandbox real para o áudio ao vivo (evitando burocracia de aprovação de template da Meta em 60h) e focar apenas em **HAS e DM**.
  - *Divisão:* **Dev 1 (ML):** treino LightGBM + calibração + SHAP na base real de Vitória-ES (110k registros) + auditoria de viés; **Dev 2 (Backend/Áudio):** FastAPI, pipeline Whisper, classificador de intenção/sinais de alarme + algoritmo de fila de encaixe; **Dev 3 (Frontend):** painel da enfermeira/ACS + simulador de WhatsApp interativo com microfone + calculadora de impacto financeiro/Siaps; **Med:** definição das regras da Portaria 3.493/2024, dicionário de *red flags* em linguagem popular goiana/nordestina, casos sintéticos e validação de fluxo.
- **Nota estimada (0–100):**
  - Relevância e impacto (20): **18**
  - Qualidade e funcionamento do MVP (20): **17**
  - Uso adequado e pertinente da IA (15): **13**
  - Viabilidade de implantação (15): **13**
  - Segurança, ética, LGPD e risco (15): **12**
  - Escalabilidade e sustentabilidade (10): **9**
  - Pitch e respostas à banca (5): **4**
  - **Total estimado: 86/100**
- **Principal risco de dar errado:** A banca achar que *"a SES-GO já faz confirmação por WhatsApp no Canal Saúde Goiás"*. *Mitigação:* diferenciar radicalmente logo no minuto 1 — o canal atual é disparo reativo/estático; o **FaltaZero APS** une **predição clínica + explicabilidade SHAP + compreensão de áudio coloquial + detecção de alarme + cascata inteligente de encaixe ligada aos indicadores da Portaria 3.493/2024**.

---

## Ideia 1.3: **EscribaSUS Auditável** — Copiloto de Documentação SOAP/CIAP-2 com Verificação de Fidelidade e Resumo Acessível ao Paciente

- **Nome curto e problema:** **EscribaSUS Auditável** — Reduzir a sobrecarga burocrática do registro no prontuário eletrônico da APS, o sub-registro de indicadores de qualidade e a incompreensão terapêutica do paciente. Embora **97,6%** das UBS usem prontuário eletrônico (Censo UBS 2024–2025), médicos e enfermeiros da ESF gastam boa parte da consulta de 15 minutos digitando no PEC e-SUS APS; registros em texto livre que não preenchem campos estruturados (CIAP-2, PA em mmHg, solicitação de HbA1c, exame dos pés) **não pontuam no SISAB/Siaps (Portaria 3.493/2024)**. No outro extremo, pacientes com baixo letramento em saúde saem da UBS sem entender horários e sinais de retorno da receita.
- **Usuário principal e fluxo da demo de 8 min:**
  - *Usuário principal:* Médico e enfermeiro da ESF na UBS (beneficiário secundário: paciente de baixo letramento).
  - *Demo (8 min):* **0–1,5 min:** O dilema da consulta de 15 minutos no SUS ("médico olhando para a tela, não para o paciente") e a perda de indicadores por sub-registro estruturado. **1,5–5,5 min (ao vivo):** (1) Simulação ao vivo de 60 segundos de consulta (estudante de Medicina como médico + integrante da equipe como paciente diabético/hipertenso usando regionalismos) gravada no microfone; (2) transcrição em tempo real (Whisper) -> geração de **Nota SOAP estruturada** + sugestões de **CIAP-2 / CID-10 / SIGTAP** + alerta de lacuna de boa prática (*"Paciente DM2: lembrete de registrar avaliação dos pés — pendente há 13 meses"*); (3) **O diferencial CEIA/BRACIS:** cada frase do SOAP aparece com **mapa de fidelidade por cor** (verde = sustentado na fala, clicando toca/destaca o trecho exato da transcrição; amarelo = inferência para revisão; vermelho = afirmação sem lastro/alucinação bloqueada — demonstrado ao vivo injetando um erro sintético para a banca ver o verificador pegar!); (4) após revisão/aprovação do médico, gera em 1 clique o **Cartão do Paciente** em linguagem simples + ícones de horário (manhã/almoço/noite) + botão de **áudio explicativo** para enviar/ouvir. **5,5–8 min:** CFM 2.454/2026, processamento local de áudio (LGPD), integração e-SUS e viabilidade.
- **Onde e por que a IA é necessária:**
  - Capturar uma conversa clínica natural e transformá-la em campos estruturados (SOAP + códigos CIAP-2/SIGTAP), checar fielmente se nenhum achado foi inventado e adaptar a conduta para letramento nível 5º ano + pictogramas exige NLP multimodal impossível por formulários tradicionais.
  - *Técnicas:* (1) **ASR (Whisper otimizado para PT-BR)**; (2) **LLM estruturado** para sumarização SOAP, codificação CIAP-2/CID-10 (com RAG sobre a tabela oficial CIAP-2/SIGTAP para evitar códigos inventados) e simplificação textual; (3) **Detector de Alucinação/Fidelidade (NLI / entailment frase-a-frase contra a transcrição na RTX local)** garantindo que o escriba nunca "invente" um exame físico normal que não foi dito!
- **Dados utilizados (públicos/sintéticos):**
  - *Públicos:* Tabela oficial **CIAP-2** (Classificação Internacional de Atenção Primária), **CID-10**, tabela **SIGTAP/SUS**, Notas Técnicas dos indicadores da **Portaria GM/MS 3.493/2024** e **RENAME** (Relação Nacional de Medicamentos Essenciais — para conferir nomes/apresentações do SUS).
  - *Sintéticos:* 10 diálogos clínicos simulados (áudio e texto) cobrindo HAS, DM, pré-natal, puericultura e queixa aguda, mais um conjunto de testes com alucinações injetadas (ex.: negação trocada, dose alterada) para benchmark do verificador.
- **Viabilidade de implantação real:**
  - *Conectividade e hardware:* 77,8% das UBS têm PC conectado em todos os consultórios; basta um microfone USB simples (~R$ 60) ou celular corporativo da UBS em modo PWA. Na Fase 1, gera texto estruturado com botão "Copiar campos para o PEC e-SUS APS"; na Fase 2, exporta bundle **HL7 FHIR R4 (`Encounter`, `Condition`, `Observation`)**.
  - *Custo estimado:* R$ 35 a R$ 80/profissional/mês (ou ainda menos com Whisper/NLI em servidor municipal com GPU compartilhada).
- **Segurança, LGPD e risco ao paciente:**
  - *Consentimento e transparência:* aviso sonoro/visual de gravação com consentimento do paciente e registro automático no prontuário de que houve apoio de IA (**Resolução CFM nº 2.454/2026**).
  - *Privacidade do áudio:* descarte efêmero do arquivo de áudio imediatamente após aprovação do rascunho pelo profissional (armazena-se apenas a nota clínica aprovada); opção de transcrição 100% local (on-premise na secretaria) evitando tráfego de voz em nuvens externas.
  - *Segurança clínica:* o médico **precisa revisar e clicar em "Aprovar"** antes de qualquer exportação; o verificador de fidelidade destaca qualquer divergência numérica (doses, PA, glicemia) e códigos fora da tabela oficial RENAME/CIAP-2. Protótipo apresentado como apoio documental/administrativo não validado clinicamente.
- **Escalabilidade e modelo de sustentabilidade:**
  - *Dupla via imediata:* SaaS B2B para cooperativas e clínicas privadas (**Unimed Goiânia**, clínicas populares — alta disposição a pagar por ganho de produtividade médica) + contratos B2G via CPSI/consórcios municipais para municípios que buscam elevar a pontuação no novo cofinanciamento da APS (reduzindo sub-registro).
- **Escopo de MVP construível em 60h (3 devs + 1 med):**
  - *Foco de corte:* não construir plugin que injeta DOM no PEC real (frágil em hackathon); entregar tela lateral limpa + exportação estruturada + FHIR JSON + Cartão do Paciente em PDF/áudio.
  - *Divisão:* **Dev 1 (Áudio + Anti-Alucinação):** Whisper PT-BR + verificador NLI frase-a-frase (transcrição → SOAP) + checagem determinística de números/doses; **Dev 2 (Backend/Codificação):** FastAPI + RAG sobre CIAP-2/RENAME/Portaria 3.493 + gerador de Cartão Acessível (TTS); **Dev 3 (UX/Frontend):** interface em tempo real com destaques clicáveis de evidência + visualizador de Cartão com pictogramas; **Med:** roteiros de consulta realista, validação de códigos CIAP-2, criação de "erros clínicos sutis" para o teste de auditoria.
- **Nota estimada (0–100):**
  - Relevância e impacto (20): **16**
  - Qualidade e funcionamento do MVP (20): **18**
  - Uso adequado e pertinente da IA (15): **13**
  - Viabilidade de implantação (15): **12**
  - Segurança, ética, LGPD e risco (15): **13**
  - Escalabilidade e sustentabilidade (10): **8**
  - Pitch e respostas à banca (5): **4**
  - **Total estimado: 84/100**
- **Principal risco de dar errado:** Categoria muito saturada ("mais um escriba médico com IA" já existente no mercado privado) somada a falhas de microfone/ruído ambiente na sala do pitch ou em UBS movimentadas. *Mitigação:* ter áudio pré-gravado de backup como plano B e focar o pitch inteiramente no que o mercado **não tem**: **auditoria anti-alucinação verificável + fechamento de lacunas da Portaria 3.493/2024 + Cartão Acessível para baixo letramento no SUS**.

---

# 2. TRILHA 2 — Saúde Pública e Populações em Situação de Vulnerabilidade

---

## Ideia 2.1: **VínculoRua** — Predição de Abandono de Tratamento e Copiloto Intersetorial Offline (TB/Sífilis na População em Situação de Rua e Extrema Vulnerabilidade)

- **Nome curto e problema:** **VínculoRua** — Prevenir o abandono de tratamentos longos e transmissíveis (foco inicial em **Tuberculose**, expansível para Sífilis e HIV) na **População em Situação de Rua (PSR)** e grupos de extrema vulnerabilidade. Segundo os **Boletins Epidemiológicos de Tuberculose do Ministério da Saúde (2024–2026)**, enquanto a meta da OMS é curar ≥ **85%** dos casos, na PSR a taxa de **abandono atinge 41,9% a 43%** e a taxa de **cura cai para apenas 28,5% a 29,9%**. Em Goiás, foram **1.053 casos novos e 43 óbitos por TB em 2024** (com 175 coinfecções por HIV) e **914 registros preliminares em 2025** (SES-GO). Equipes de **Consultório na Rua (CnR)** e ACS perdem o vínculo porque o paciente não tem endereço fixo nem celular contínuo, enfrenta fome/uso de substâncias e a rede SUS não conversa com o SUAS (CRAS/CREAS/benefícios).
- **Usuário principal e fluxo da demo de 8 min:**
  - *Usuário principal:* Equipes de **Consultório na Rua (CnR)**, enfermeiros de vigilância/APS e ACS (note o acerto de design: **não exige que o paciente vulnerável tenha smartphone nem internet!**).
  - *Demo (8 min):* **0–1,5 min:** O abismo epidemiológico (42% de abandono e <30% de cura na PSR vs. meta de 85% da OMS) e por que apps "para o paciente baixar" falham na rua. **1,5–5,5 min (ao vivo):** (1) **Dashboard de Priorização de Vínculo** treinado em **dados reais do SINAN-TB (DATASUS)**: mostra 20 casos ativos sintéticos de Goiânia ranqueados por risco de abandono nas próximas 4 semanas, com explicação **SHAP** (*"sem TDO estruturado + uso de álcool + recém-saído de acolhimento + 1 falta de dose"*) e **painel de auditoria de equidade (fairness)** provando que o modelo não discrimina por raça/cor; (2) **Modo Campo Offline-First (PWA no celular/tablet do CnR):** simulando modo avião, o agente grava um relato de voz de 20s após abordagem na Praça Cívica/Estação (*"Encontramos seu João perto do abrigo, tomou a dose de hoje, reclamou de náusea e tá sem documento pra cesta básica"*); (3) ao reconectar (ou localmente), o **VínculoRua** estrutura a ficha de visita + registra o **TDO (Tratamento Diretamente Observado)**, checa via **RAG auditado (Manual de Recomendações para o Controle da TB — MS)** o manejo de efeito adverso menor/maior (com selo de verificação NLI!) e gera **Plano Intersetorial SUS+SUAS** (encaminhamento pronto para CRAS/Centro Pop/benefício alimentar que fixa o paciente ao tratamento) + **Rota Otimizada** dos pontos de cena com maior risco no dia seguinte. **5,5–8 min:** Validação estatística real no SINAN-TB, salvaguardas anti-estigma/LGPD, viabilidade e escala nacional.
- **Onde e por que a IA é necessária:**
  - *Por que não apenas regras:* o risco de abandono decorre de interações não-lineares entre dezenas de fatores clínicos e sociais (coinfecção HIV, reingresso, tipo de tratamento, vulnerabilidade social, território), e as anotações de rua são relatos falados rápidos, desestruturados e cheios de sinais sociais implícitos.
  - *Técnicas:* (1) **ML Tabular (LightGBM + calibração + SHAP + Fairlearn)** treinado em microdados públicos reais do **SINAN-TB** para prever risco de interrupção de tratamento; (2) **Whisper (ASR leve)** + **LLM estruturado** para converter relato vocal pós-abordagem em registro clínico-social + alertas de quebra de vínculo; (3) **RAG Híbrido + Verificador Anti-Alucinação NLI** sobre o Manual de TB do MS e o catálogo de equipamentos SUAS/SUS do município; (4) **Heurística de roteirização territorial** ponderada por risco × janela horária de encontro no território.
- **Dados utilizados (públicos/sintéticos):**
  - *Públicos reais:* **Microdados anonimizados do SINAN-TB (DATASUS / OpenDataSUS)** (centenas de milhares de notificações brasileiras reais com colunas `POP_RUA`, `HIV`, `AGRAVALCOO`, `AGRAVDROGA`, `TRAT_SUPER` [TDO], `SITUA_ENCE` [cura/abandono/óbito]); **CNES** (unidades de Consultório na Rua e UBS de Goiânia/GO); **Censo SUAS / Mapa de Equipamentos CRAS, CREAS e Centros Pop**; **Manual de Recomendações para o Controle da Tuberculose no Brasil (MS)**.
  - *Sintéticos:* Carteira fictícia de 50 acompanhamentos em Goiânia (com coordenadas aproximadas de zonas urbanas e relatos simulados de campo) para demonstração do PWA offline.
- **Viabilidade de implantação real:**
  - *Realismo operacional:* resolve o maior gargalo de tecnologia para vulneráveis — **o paciente não precisa de celular, CPF em mãos nem internet**. Quem opera é a equipe de CnR/ACS (que já utiliza tablet/smartphone no **e-SUS Território**).
  - *Conectividade e integração:* **PWA offline-first (IndexedDB)** que funciona em becos, zonas rurais ou abrigos sem sinal e sincroniza ao voltar à UBS; exporta resumo compatível com a ficha de visita domiciliar/atendimento do **e-SUS APS** e boletim do **SINAN**.
  - *Custo estimado:* **R$ 300 a R$ 600/município de médio porte/mês** (infraestrutura nuvem compartilhada para vigilância + equipes CnR), exigindo zero compra de hardware novo.
- **Segurança, LGPD e risco ao paciente:**
  - *Proteção contra estigmatização e uso indevido (crítico em vulneráveis!):* o escore de risco é estritamente para **alocar mais cuidado e proteção social (TDO + auxílio-alimentação)** — nunca punitivo; localização é registrada por **polígono/ponto de referência amplo**, jamais rastreamento policial ou georreferenciamento invasivo do indivíduo; acesso com controle por perfil (RBAC) e criptografia local no dispositivo em caso de perda/roubo do tablet em campo.
  - *Segurança clínica:* efeitos adversos graves da medicação RIPE (ex.: icterícia, hepatotoxicidade, neuropatia) disparam **alerta determinístico de avaliação médica imediata**, com citação verificada (NLI) do Manual do MS; humano no loop obrigatório (**CFM 2.454/2026**).
  - *LGPD:* pseudonimização de identificadores sociais/nome social respeitado (Portaria MS nº 1.820/2009 — Carta dos Direitos dos Usuários); tratamento sob tutela da saúde (Art. 11, II, "f") quando operado pela secretaria municipal.
- **Escalabilidade e modelo de sustentabilidade:**
  - *Quem paga:* Secretarias Municipais e Estaduais de Saúde (linhas de financiamento federal do **Programa Brasil Saudável** — iniciativa interministerial para eliminação de doenças socialmente determinadas como TB e sífilis —, recursos do **SUS Digital**, incentivos de equipes de Consultório na Rua e **CPSI/LC 182/2021**), além de fomento via **FAPEG / FINEP / OPAS / CNPq**. Escalável horizontalmente para **qualquer agravo de tratamento prolongado em vulneráveis** (hanseníase, HIV/TARV, sífilis gestacional, saúde mental/CAPS AD).
- **Escopo de MVP construível em 60h (3 devs + 1 med):**
  - *Foco de corte:* focar 100% em **Tuberculose em PSR/vulneráveis** (onde há microdados reais abundantes no SINAN-TB) e mostrar a extensibilidade para Sífilis/Hanseníase no pitch.
  - *Divisão:* **Dev 1 (ML + Fairness):** download/limpeza de recorte real do SINAN-TB (GO + BR), treino LightGBM + SHAP + relatório de equidade (Fairlearn) + verificador NLI; **Dev 2 (Backend/RAG):** FastAPI, ingestão do Manual TB-MS + catálogo real de Centros Pop/CRAS/UBS de Goiânia, Whisper e gerador de encaminhamento SUS-SUAS; **Dev 3 (PWA Offline + Mapa):** app mobile-first com fila offline real (funciona se desligar o Wi-Fi na frente da banca!) + mapa de calor/rotas de busca ativa em Goiânia; **Med:** seleção de variáveis clínicas do SINAN, definição de sinais de toxicidade RIPE, casos realistas e alinhamento com protocolos de CnR.
- **Nota estimada (0–100):**
  - Relevância e impacto (20): **19**
  - Qualidade e funcionamento do MVP (20): **18**
  - Uso adequado e pertinente da IA (15): **14**
  - Viabilidade de implantação (15): **13**
  - Segurança, ética, LGPD e risco (15): **14**
  - Escalabilidade e sustentabilidade (10): **8**
  - Pitch e respostas à banca (5): **5**
  - **Total estimado: 91/100**
- **Principal risco de dar errado:** Subnotificação e campos ignorados ("9 - Ignorado") nos microdados reais do SINAN-TB prejudicarem a performance do modelo, ou a banca questionar a sustentabilidade comercial por ser 100% SUS/SUAS. *Mitigação:* tratar explicitamente *missingness* como sinal informativo (ausência de registro em si correlaciona com fragilidade de vínculo!) e demonstrar o modelo de financiamento público real (**Programa Brasil Saudável + SUS Digital + CPSI**), além do custo evitado de cada internação por TB multirresistente (TB-MDR).

---

## Ideia 2.2: **AlyneIA (Sentinela Materna)** — Vigilância Ativa de Risco Materno-Territorial e Sífilis Congênita em Gestantes Vulneráveis

- **Nome curto e problema:** **AlyneIA** — Reduzir mortes maternas evitáveis e casos de sífilis congênita em gestantes negras, quilombolas, rurais e periféricas. No Brasil, **mulheres pretas e pardas têm risco ~2 vezes maior (ou mais) de morte materna** em comparação a mulheres brancas (MS / Cátedra Çarê-IEPS), motivado por atraso na detecção de sinais de alarme (pré-eclâmpsia, hemorragia, infecção) e barreiras territoriais/raciais de acesso — motivo pelo qual o MS lançou a **Rede Alyne (2024)** com meta de reduzir a mortalidade materna geral em **25%** e entre **mulheres negras em 50%**. Em Goiás, a **sífilis congênita** (100% evitável no pré-natal) somou **514 casos e 6 óbitos em 2024** (a partir de 3.304 gestantes diagnosticadas) e **469 casos / 6 óbitos preliminares em 2025** (SES-GO).
- **Usuário principal e fluxo da demo de 8 min:**
  - *Usuário principal:* Enfermeira/médico da ESF e ACS (painel de vigilância ativa da coorte de gestantes) + interface auxiliar por áudio de WhatsApp para gestantes (ou operada pelo ACS em visita rural/quilombola sem cobertura individual).
  - *Demo (8 min):* **0–1,5 min:** O contraste brutal — sífilis congênita em Goiás (514 casos/ano) + desigualdade racial materna (Rede Alyne) + realidade de gestantes em zonas rurais/quilombolas (como Território Kalunga-GO ou interior da Bahia, a horas de uma maternidade). **1,5–5,5 min (ao vivo):** (1) **Painel Sentinela da Coorte Obstétrica:** lista gestantes sintéticas priorizadas por **Escore Combinado (Risco Clínico + Vulnerabilidade Territorial/Equidade)**, destacando pendências críticas (ex.: *"Gestante 29 semanas, zona rural a 85 km de maternidade, VDRL reagente sem registro da 2ª dose de Penicilina Benzatina nem tratamento do parceiro — risco crítico de sífilis congênita"*); (2) **Checagem Semanal por Áudio (WhatsApp / Modo ACS):** gestante envia áudio em linguagem simples (*"tô com dor de cabeça forte desde ontem, vista embaçada e meu pé inchou muito"*); (3) **Camada Híbrida de Segurança:** Whisper transcreve -> **classificador + regras determinísticas de pré-eclâmpsia/eclâmpsia** disparam **ALERTA VERMELHO** instantâneo (sem depender da criatividade do LLM!) -> devolve orientação curta, acolhedora e padronizada para ida imediata à maternidade de referência vinculada (com nome/endereço do CNES) e dispara **alerta crítico com resumo estruturado + protocolo verificado (Manual de Gestação de Alto Risco/MS via RAG+NLI)** na tela da enfermeira da UBS/regulação obstétrica. **5,5–8 min:** Arquitetura híbrida anti-falha, LGPD, Rede Alyne e sustentabilidade.
- **Onde e por que a IA é necessária:**
  - *Por que não formulários simples:* gestantes de baixa escolaridade e áreas rurais não preenchem apps complexos, descrevem sintomas graves com termos regionais (*"batedeira"*, *"vista turva"*, *"dor na boca do estômago"* — sinal de síndrome HELLP!), e os serviços hoje enxergam apenas o fator clínico isolado, ignorando o efeito multiplicador de distância até a maternidade + atraso de exame + vulnerabilidade social.
  - *Técnicas:* (1) **Modelo de Escore Clínico-Territorial (LightGBM + SHAP)** calibrado sobre estatísticas reais de **SINASC/SIM + CNES (distância geodésica à maternidade de referência)** + dados longitudinais sintéticos de pré-natal; (2) **Whisper PT-BR** para áudio coloquial; (3) **Classificador de Sinais de Alarme Obstétricos + motor determinístico de segurança** (garantia de altíssima sensibilidade/recall para evitar falso negativo); (4) **RAG + Verificador NLI** sobre o *Manual de Gestação de Alto Risco (MS)* e *PCDT de IST/Sífilis (MS)* para apoiar a conduta da enfermeira/médico na UBS.
- **Dados utilizados (públicos/sintéticos):**
  - *Públicos reais:* **SINASC** e **SIM/Mortalidade Materna (DATASUS)** (para perfil epidemiológico e recorte raça/cor/macrorregião de GO), **CNES** (localização real de UBS e maternidades com leito obstétrico/UTI neonatal em Goiás), **IBGE** (malha rural e territórios quilombolas, ex.: Cavalcante/Teresina de Goiás/Monte Alegre — Kalunga), **Manual de Gestação de Alto Risco (MS)** e **PCDT de IST (MS)**.
  - *Sintéticos:* Coorte de 120 gestantes sintéticas (urbanas periféricas e rurais/quilombolas) com linha do tempo de consultas, PA, exames (VDRL, HIV, glicemia), doses de penicilina e 20 áudios simulados (casos normais, dúvidas comuns e emergências hipertensivas/hemorrágicas).
- **Viabilidade de implantação real:**
  - *Conectividade e inclusão:* em periferias urbanas, funciona via **WhatsApp (áudio)** sem baixar app; em áreas rurais/quilombolas sem sinal contínuo, o **ACS aplica o mesmo questionário de voz offline** durante a visita domiciliar e sincroniza na UBS.
  - *Integração:* usa as variáveis já coletadas na ficha de pré-natal do **e-SUS APS** (compatível com exportação FHIR `CarePlan`/`Observation` e indicadores de pré-natal/sífilis da Portaria 3.493/2024).
  - *Custo estimado:* R$ 40 a R$ 90/UBS/mês (ou ~R$ 3–5/gestante/gestação completa).
- **Segurança, LGPD e risco ao paciente:**
  - *Tolerância zero a falso negativo:* qualquer sinal de alarme obstétrico (cefaleia, escotomas, epigastralgia, sangramento, perda de líquido, febre, redução de movimentos fetais) passa por **camada determinística de alta sensibilidade** que **nunca tranquiliza a gestante** — sempre aciona alerta vermelho para a equipe humana e orienta busca presencial imediata.
  - *Anti-alucinação:* mensagens à gestante vêm de **templates clínicos aprovados pelo Ministério da Saúde** (o LLM extrai e entende o áudio, mas **não redige conselho médico livre** para a gestante!); o RAG com verificador NLI atua apenas na tela do profissional de saúde.
  - *LGPD e Regulação:* consentimento informado simples (inclusive em áudio) no início do pré-natal; dados sensíveis pseudonimizados; transparência explícita e posicionamento como **protótipo não validado clinicamente** (exigiria validação clínica e registro **ANVISA RDC 657/2022** antes de uso real, sob **CFM 2.454/2026**).
- **Escalabilidade e modelo de sustentabilidade:**
  - *Quem paga:* Financiamento federal dedicado da **Rede Alyne** (repasses específicos para qualificação do pré-natal e redução da mortalidade materna negra), Secretarias Estaduais/Municipais (SES-GO / COSEMS-GO) e **Unimed Goiânia / operadoras** (gestão de gestantes de alto risco, onde evitar 1 única internação em UTI neonatal de sífilis congênita ou eclâmpsia paga anos de operação do sistema!).
- **Escopo de MVP construível em 60h (3 devs + 1 med):**
  - *Foco de corte:* focar nos **2 maiores causadores evitáveis em Goiás**: **Doença Hipertensiva da Gestação (pré-eclâmpsia)** e **Sífilis Gestacional/Congênita**.
  - *Divisão:* **Med:** matriz determinística de sinais de alarme obstétricos (incluindo linguagem leiga/regional), protocolo de sífilis/penicilina + 120 gestantes sintéticas realistas; **Dev 1 (IA/Segurança):** Whisper + classificador híbrido de sinais de alarme (otimizado para recall ~100% no teste) + RAG/NLI do Manual de Alto Risco e PCDT IST; **Dev 2 (Backend/Geo):** FastAPI + cálculo de distância real até maternidades do CNES-GO + motor de alertas + FHIR; **Dev 3 (Frontend):** Painel Sentinela da enfermeira + simulador WhatsApp com voz + modo ACS offline + mapa de vazios obstétricos em Goiás.
- **Nota estimada (0–100):**
  - Relevância e impacto (20): **20**
  - Qualidade e funcionamento do MVP (20): **17**
  - Uso adequado e pertinente da IA (15): **13**
  - Viabilidade de implantação (15): **11**
  - Segurança, ética, LGPD e risco (15): **12**
  - Escalabilidade e sustentabilidade (10): **9**
  - Pitch e respostas à banca (5): **5**
  - **Total estimado: 87/100**
- **Principal risco de dar errado:** Bancas médicas têm aversão legítima a qualquer IA que converse diretamente com gestantes de alto risco (*"e se a paciente achar que o bot resolve e atrasar ir ao hospital?"*). *Mitigação:* deixar cristalino na arquitetura e na demo que o **LLM nunca gera texto clínico livre para a gestante** (apenas interpreta o áudio e dispara protocolos determinísticos pré-aprovados + alerta imediato para a enfermeira humana).

---

## Ideia 2.3: **RadarTerritório** — Vigilância Preditiva Espaço-Temporal e Busca Ativa Offline para Dengue e Doenças Negligenciadas (Hanseníase) em Goiás

- **Nome curto e problema:** **RadarTerritório** — Antecipar surtos epidêmicos e reduzir o diagnóstico tardio de doenças negligenciadas em populações periféricas, rurais e quilombolas de Goiás. Em 2024, Goiás sofreu um recorde histórico de **>428 mil casos notificados, ~314 mil confirmados e 414 óbitos por dengue** (SES-GO). Simultaneamente, o Brasil é o 2º país com mais casos de **hanseníase** no mundo (22.129 casos novos; 10,41/100 mil hab.), e **Goiás figurou entre os estados com mais municípios hiperendêmicos (38 municípios)**, registrando **868 novos casos em 2024** (**7,8%** já com algum grau de incapacidade física no diagnóstico; **6,7%** nos dados preliminares de 2025), além de auditorias locais em GO apontarem **30% a 34% de reclassificação de GIF 2** por dificuldade técnica na avaliação na atenção básica (SES-GO/MS/SciELO). No maior território quilombola do Brasil (**Kalunga — Nordeste goiano**), a distância agrava o subdiagnóstico de hanseníase, Chagas e leishmaniose.
- **Usuário principal e fluxo da demo de 8 min:**
  - *Usuário principal:* Gestor da Vigilância Epidemiológica (SES-GO / SMS) + Agentes de Combate às Endemias (ACE), ACS e enfermeiros da APS em municípios hiperendêmicos e territórios rurais/quilombolas.
  - *Demo (8 min):* **0–1,5 min:** A dupla crise goiana (414 óbitos de dengue em 2024 + 38 municípios hiperendêmicos de hanseníase e diagnóstico tardio com deformidade evitável) e o fato de a vigilância atual agir *depois* que a UPA já lotou. **1,5–5,5 min (ao vivo):** (1) **Mapa Preditivo de Goiás (246 municípios):** treinado com séries reais de **InfoDengue + clima (Open-Meteo/INMET) + IVS (IPEA) + CNES**, mostra previsão para as próximas **2 a 4 semanas** destacando municípios/regiões de maior risco composto (*alta incidência prevista × alta vulnerabilidade social × baixa oferta de leitos/UBS*) e sugere alocação otimizada de insumos (hidratação oral, testes rápidos) e equipes móveis; (2) **Módulo Busca Ativa Offline (ACS/Enfermeiro em território rural/Kalunga):** funciona offline no celular; o profissional conduz uma **triagem estruturada guiada** (sintomas dermato-neurológicos de hanseníase + busca de comunicantes domiciliares OU estadiamento de sinais de alarme de dengue Grupos A/B/C/D) com **guia interativo passo a passo da Avaliação Neurológica Simplificada** ancorado por **RAG + Verificador Anti-Alucinação NLI** no *PCDT de Hanseníase / Manual de Dengue (MS)*; (3) gera encaminhamento prioritário de teleinterconsulta dermatológica/clínica para o caso suspeito (sem jamais dar diagnóstico autônomo). **5,5–8 min:** Validação retrospectiva da previsão em 2024–2025, segurança/LGPD (dados agregados = baixíssimo risco) e sustentabilidade B2G.
- **Onde e por que a IA é necessária:**
  - *Por que não dashboards descritivos (Power BI/TabNet):* painéis atuais olham no retrovisor (notificação atrasa semanas no SINAN); combinar clima (chuva, temperatura, umidade), dinâmica sazonal, vulnerabilidade socioeconômica e atraso de notificação (*nowcasting*) para prever explosão de casos com semanas de antecedência exige modelos preditivos espaço-temporais. Em campo, o guia contextual via RAG auditado reduz os 30%–34% de erro técnico na avaliação básica sem exigir especialista presencial.
  - *Técnicas:* (1) **Previsão de séries temporais / espaço-temporal (LightGBM / XGBoost com lags climáticos e epidemiológicos + *nowcasting*)** com intervalos de confiança e explicabilidade; (2) **Índice composto de priorização equitativa** (risco epidemiológico × IVS × distância assistencial); (3) **RAG + Verificador NLI** sobre PCDTs oficiais (Hanseníase e Dengue — MS) para checklists guiados offline.
- **Dados utilizados (públicos/sintéticos):**
  - *Públicos reais (100% abertos!):* **API do InfoDengue (Fiocruz/FGV)** (séries semanais reais de dengue dos 246 municípios de Goiás!), **API Open-Meteo / INMET** (temperatura, precipitação, umidade por município), **DATASUS / SINAN** (séries municipais de hanseníase e dengue), **IPEA — Índice de Vulnerabilidade Social (IVS)**, **IBGE** (população e áreas quilombolas/rurais), **CNES** (capacidade instalada por município) e **PCDT de Hanseníase / Manual de Manejo Clínico da Dengue (MS)**.
  - *Sintéticos:* 15 fichas simuladas de busca ativa de campo (contatos intradomiciliares e triagem de risco dengue/hanseníase) para a demo do app do ACS.
- **Viabilidade de implantação real:**
  - *Operação:* integra-se diretamente às salas de situação da **SES-GO** e das SMS (já habituadas a informes semanais) e entrega listas de ação práticas para ACE/ACS no campo, com app PWA offline para zonas sem cobertura (ex.: Nordeste goiano / Kalunga).
  - *Custo estimado:* **R$ 1.500 a R$ 3.500/mês para cobrir todo um estado (246 municípios)** ou consórcio regional — custo marginal por UBS praticamente irrisório (< R$ 3/UBS/mês!).
- **Segurança, LGPD e risco ao paciente:**
  - *Módulo preditivo:* usa **exclusivamente dados agregados e públicos** (zero PII -> isenção de risco de vazamento individual na LGPD e isenção de registro SaMD na ANVISA RDC 657/2022 por ser software epidemiológico/gestão).
  - *Módulo de campo (triagem):* **não realiza diagnóstico por foto nem substitui exame médico** — funciona estritamente como *checklist* guiado de rastreamento de suspeitos e comunicantes para encaminhar à avaliação médica/teleinterconsulta, com citação verificada (NLI) dos manuais oficiais do MS e humano no loop (**CFM 2.454/2026**).
- **Escalabilidade e modelo de sustentabilidade:**
  - *Quem paga:* Secretarias Estaduais de Saúde (**SES-GO**), Consórcios Intermunicipais, Ministério da Saúde (SVSA — Secretaria de Vigilância em Saúde e Ambiente / Programa Brasil Saudável / SUS Digital), além de projetos de cooperação e pesquisa aplicada (**FAPEG, FINEP, OPAS, UFG/CEIA** — inclusive com sinergia direta com o projeto *Saúde Quilombola* da UFG/SES-GO).
- **Escopo de MVP construível em 60h (3 devs + 1 med):**
  - *Foco de corte:* treinar o modelo preditivo real nos **246 municípios de Goiás** (dados reais da API do InfoDengue + Open-Meteo — fácil e rápido de baixar!) com *backtest* real no pico de 2024–2025, e acoplar o módulo de busca ativa offline para **1 doença negligenciada (Hanseníase)** ou **Manejo de Dengue**, adaptando facilmente ao tema exato do kit das 20h!
  - *Divisão:* **Dev 1 (Séries Temporais/ML):** ingestão InfoDengue + Open-Meteo + IVS, treino LightGBM temporal com *backtest* real (MAE/RMSE/alertas antecipados no surto de 2024 em GO); **Dev 2 (Backend/RAG/NLI):** FastAPI, motor de alocação de recursos + RAG auditado sobre PCDT Hanseníase e Manejo Clínico Dengue; **Dev 3 (Geo/PWA):** mapa interativo coroplético de Goiás (Leaflet/MapLibre) com linha do tempo + PWA offline de busca ativa; **Med:** curadoria dos fluxos de estadiamento (Dengue A/B/C/D e Avaliação Neurológica Simplificada da Hanseníase), criação de casos de campo e leitura epidemiológica para o pitch.
- **Nota estimada (0–100):**
  - Relevância e impacto (20): **19**
  - Qualidade e funcionamento do MVP (20): **17**
  - Uso adequado e pertinente da IA (15): **13**
  - Viabilidade de implantação (15): **12**
  - Segurança, ética, LGPD e risco (15): **13**
  - Escalabilidade e sustentabilidade (10): **8**
  - Pitch e respostas à banca (5): **4**
  - **Total estimado: 86/100**
- **Principal risco de dar errado:** A banca perguntar *"qual a diferença disso para o InfoDengue da Fiocruz que já existe?"*. *Mitigação:* posicionar o InfoDengue como **fonte de entrada (parceiro, não concorrente!)** e mostrar o salto de valor que falta na ponta: **cruzar o sinal epidemiológico com vulnerabilidade social (IVS) e capacidade instalada (CNES) para gerar plano operacional de alocação + fechar o ciclo na ponta com o app offline do ACS/ACE auditado por PCDT**.

---

# 3. Arquitetura Base Reutilizável (Preparável ANTES das 20h, dentro das regras)

### Limite ético e regulatório (para não violar o edital)
- **O que É permitido preparar antes (e DECLARAR explicitamente no README e no slide técnico):** setup de ambiente/deploy, contas de API, download de modelos open-source locais e bases públicas de domínio, e **módulos genéricos de infraestrutura agnósticos de problema** (sem lógica de negócio, sem telas do produto final, sem prompts clínicos específicos).
- **O que SÓ começa após as 20h (com o kit na mão):** definição do caso de uso, prompts/regras clínicas, ingestão dos documentos específicos do desafio, treino do modelo para a variável-alvo revelada, design das telas e criação dos casos sintéticos.

### Os 6 Blocos Reutilizáveis ("Core Stack CEIA-Saúde")

```text
[CANAL DE ENTRADA] (Adaptável ao usuário do kit)
 ├── PWA Web/Mobile Offline-First (IndexedDB + Fila de Sync) -> UBS / ACS / Consultório na Rua
 ├── Captura de Áudio PT-BR (Whisper API ou faster-whisper local na RTX 8GB)
 └── Simulador WhatsApp / Webhook (áudio + texto para demos sem risco de aprovação Meta)
           │
           ▼
[CAMADA 1 — PRIVACIDADE & GOVERNANÇA (LGPD + CFM 2.454/2026)]
 ├── Pseudonimizador PII (regex + NER: mascara CPF, CNS, nome, telefone antes de LLM externo)
 ├── Camada Determinística de Segurança ("Red Flags" configuráveis via YAML — 0% criatividade)
 └── Audit Log Imutável (timestamp, versão do modelo, evidência citada, decisão humana aceitar/rejeitar)
           │
           ▼
[CAMADA 2 — MOTORES DE IA INTERCAMBIÁVEIS]
 ├── Motor A (Conhecimento Auditável): RAG Híbrido (BM25 + Embeddings)
 │      └── Guardrail Anti-Alucinação CEIA/BRACIS (Cross-Encoder/NLI local na RTX 8GB):
 │          verifica cada afirmação contra o chunk citado -> Selo Verde / Amarelo / Bloqueio
 ├── Motor B (Predição & Equidade): Pipeline LightGBM/XGBoost + Calibração + SHAP
 │      └── Auditoria de Fairness (métricas de desempenho por subgrupo: raça/cor, região, idade)
 └── Motor C (Extração/Síntese): LLM com JSON Schema estrito (saída tipada + simplificação textual)
           │
           ▼
[CAMADA 3 — INTEROPERABILIDADE SUS & VISUALIZAÇÃO]
 ├── Adaptador HL7 FHIR R4 (schemas Pydantic: Patient, Encounter, Observation, ServiceRequest, CarePlan)
 ├── Exportação Prática Fase 1 ("Copiar estruturado p/ e-SUS PEC" + PDF/Resumo Acessível)
 └── UI Starter: Dashboard de Prioridade + Visualizador de Evidência Grifada + Mapa Leaflet (GO/BR)
     + MODO DEMO RESILIENTE (cache/replay offline caso o Wi-Fi do auditório falhe nos 8 min!)
```

### Checklist prático de preparação ANTES das 20h (2–3 horas de trabalho limpo)
1. **Infra & Deploy testados (Dev 2 + Dev 3):**
   - Repositório template vazio com **FastAPI (Python 3.11+)** + **Next.js/Tailwind (ou React/Vite PWA)** já conectados com deploy "Hello World" rodando na **Vercel + Railway** (e fallback 100% `localhost` rodando no notebook da RTX!).
   - Componente genérico de mapa do Brasil/Goiás (GeoJSON oficial dos **246 municípios de Goiás — IBGE**) pronto para colorir qualquer indicador em 10 minutos.
2. **GPU Local & Modelos Open-Source baixados (Dev 1):**
   - Testar na RTX (~8 GB VRAM): `faster-whisper` (`small`/`medium` int8 para PT-BR), modelo de embeddings multilíngue (`intfloat/multilingual-e5-small` ou `bge-m3` leve) e um **modelo NLI/Cross-Encoder multilíngue** (ex.: `MoritzLaurer/mDeBERTa-v3-base-mnli-xnli` ou similar já conhecido do time no BRACIS) validando latência < 1s em batch!
   - Wrapper genérico de `verify_claims(generated_text, retrieved_chunks) -> list[ClaimVerification]` (componente genérico de verificação textual — 100% reutilizável em qualquer trilha e facilmente declaravel).
3. **Biblioteca de Referência Pública baixada (Med + Dev 2):**
   - Baixar localmente (sem processar ainda para nenhum produto) as tabelas oficiais abertas: **CID-10**, **CIAP-2**, **CNES de Goiás**, **malha IBGE GO**, **IVS/IPEA**, além de deixar nos favoritos os portais oficiais de **Protocolos de Encaminhamento MS/TelessaúdeRS**, **PCDTs do MS**, **API do InfoDengue** e **OpenDataSUS/SINAN**.
4. **Protocolo de Adaptação Pós-20h (Primeiros 90 minutos do hackathon):**
   - *Min 0–20:* Ler o kit inteiro, identificar os **critérios mínimos ocultos**, o público-alvo e se o kit trouxe base de dados própria.
   - *Min 20–50:* Escolher qual das 3 ideias da trilha sorteada tem maior encaixe (ou fundir dois blocos — ex.: se a Trilha 1 pedir saúde mental na APS, o `RegulaAPS` vira qualificador de encaminhamento APS↔CAPS/Psiquiatria; se a Trilha 2 pedir indígenas/quilombolas, o `VínculoRua` ou `AlyneIA` troca o território/protocolo mantendo o núcleo intacto!).
   - *Min 50–90:* Congelar escopo do MVP, dividir os 4 papéis (Med, IA/NLI, Backend/FHIR, UX/PWA) e travar a história da demo de 8 minutos de trás para frente.

---

# 4. TOP 1 de Cada Trilha (com Justificativa Estratégica)

## TOP 1 — TRILHA 1: **RegulaAPS** (Nota estimada: **92/100**)

**Por que vence a Trilha 1 (especialmente nos critérios de desempate: Impacto > MVP > Viabilidade > Segurança):**
1. **Explora o diferencial imbatível da equipe:** nenhuma outra equipe conseguirá construir em 60h um qualificador de encaminhamentos com **verificação anti-alucinação NLI frase-a-frase** fundamentada nos protocolos do MS/TelessaúdeRS — aplicando na veia a bagagem do Desafio BRACIS 2026.
2. **Agrada TODOS os 5 perfis da banca ao mesmo tempo:**
   - *Gestão SUS (SES-GO / SMS):* ataca a dor nº 1 (filas especializadas) e destrava recursos federais do **PMAE/OCIs (R$ 2,4 bi)** e do **SUS Digital**.
   - *Assistência/Médicos:* protege a autonomia clínica (**CFM 2.454/2026**), economiza tempo e mostra a página exata do protocolo sem tentar "dar diagnóstico no lugar do médico".
   - *IA/Tecnologia:* vai muito além de prompt engineering — tem extração estruturada, RAG híbrido, classificador de prioridade e benchmark real do verificador anti-alucinação.
   - *Unimed Goiânia / Investidores:* possui dupla via comercial imediata (B2G + operadoras privadas de saúde, reduzindo encaminhamentos evitáveis e exames duplicados na APS suplementar).
3. **Menor risco clínico e maior adaptabilidade ao kit:** como opera **entre profissionais** (não em conversa autônoma com paciente leigo), reduz drasticamente o risco de danos ao paciente — e se adapta em menos de 1 hora para qualquer especialidade ou foco clínico que o kit das 20h exigir.

---

## TOP 1 — TRILHA 2: **VínculoRua** (Nota estimada: **91/100**)
*(Com **AlyneIA** [87/100] como Plano B imediato caso o kit das 20h direcione explicitamente para saúde materno-infantil, Rede Alyne ou comunidades rurais/quilombolas).*

**Por que vence a Trilha 2:**
1. **Insight real de equidade que impressiona qualquer banca de saúde pública:** soluções comuns de hackathon para vulneráveis falham porque assumem que o paciente tem smartphone, plano de dados e letramento digital. O **VínculoRua** inverte essa premissa: coloca a IA **offline-first na mão de quem já vai até o território (equipes de Consultório na Rua e ACS)**, garantindo inclusão real de quem está fora do mundo digital.
2. **Dados REAIS do SUS brasileiro no MVP (diferencial gigantesco em Qualidade do MVP — 20 pts):** diferentemente de projetos 100% simulados, o modelo preditivo de abandono do **VínculoRua** é treinado e avaliado em **microdados públicos reais do SINAN-TB (DATASUS)** — permitindo apresentar métricas concretas (ROC-AUC, *Precision@K*, explicabilidade SHAP e **auditoria de equidade/fairness por raça/cor**) para atacar um indicador chocante (**41,9%–43% de abandono e <30% de cura na PSR vs. meta de 85% da OMS**).
3. **Excelente perfil de segurança e risco ao paciente (14/15 pts):** enquanto bots diretos para gestantes de alto risco (*AlyneIA*) sofrem escrutínio severo por risco de falso negativo em emergência, o **VínculoRua** atua em **retenção, adesão ao TDO e articulação intersetorial SUS+SUAS** mediada por profissionais, com salvaguardas claras contra estigmatização e sigilo territorial.
4. **Fácil pivotagem às 20h:** o mesmo esqueleto (ML de risco de perda de vínculo em base pública + PWA offline por voz para equipe de campo + RAG auditado de protocolos e rede de apoio) se adapta rapidamente para **sífilis gestacional, hanseníase, saúde mental/CAPS, população quilombola (Kalunga) ou idosos vulneráveis** conforme o kit revelado.

---

### Fontes e Referências Principais Citadas
- **Absenteísmo (Brasil / Goiás / Goiânia):** Secretaria de Estado da Saúde de Goiás (SES-GO — *Canal Saúde Goiás*: 26% consultas, 34% exames); Secretaria Municipal de Saúde de Goiânia (SMS — ~28% na atenção básica); estudos nacionais SciELO/MS (~25% média Brasil).
- **Telessaúde, Telerregulação e PMAE:** Ministério da Saúde (*Programa Mais Acesso a Especialistas / Agora Tem Especialistas*, Portaria GM/MS nº 3.492/2024 — orçamento de R$ 2,4 bi em 2025; expansão para 63 Núcleos de Telessaúde e >12 mi procedimentos em 2025–2026); *TeleNordeste* (PROADI-SUS — queda de 9,4% em encaminhamentos); estudos SciELO sobre teleinterconsultas (96,5%–98,7% resolutividade na APS) e *RegulaSUS/Regula+Brasil* (redução de até 30% em filas).
- **Informatização da APS e SUS Digital:** Censo das UBS e Pesquisa TIC Saúde (Cetic.br/NIC.br, 2024–2025 — 97,6% PEP, 94,6% internet, 77,8% PC conectado em todos os consultórios, 25,3% compartilhamento com especializada); CNES/SES-GO (~1.536 UBS ativas em Goiás); Portaria GM/MS nº 3.232/2024 (*SUS Digital*, adesão dos 246 municípios goianos) e **Decreto nº 12.560/2025** (RNDS / HL7 FHIR R4).
- **Cofinanciamento APS e ICSAP:** Portaria GM/MS nº 3.493/2024 e normativas de 2025 (substituição do Previne Brasil pelo componente de qualidade/boas práticas HAS e DM no SISAB/Siaps); DATASUS/SIH-SUS e literatura SciELO sobre ICSAP (~20,8% das internações gerais do SUS; ~15% do gasto hospitalar).
- **Vigilância Epidemiológica e Vulneráveis (Brasil e Goiás):** Boletins Epidemiológicos da **SES-GO (2024–2025)** — Dengue (2024: >428 mil notificados, ~314 mil confirmados, 414 óbitos), Sífilis (2024: 3.304 gestantes, 514 congênita, 6 óbitos; 2025 prelim.: 469 congênita, 6 óbitos), Tuberculose (2024: 1.053 casos novos, 43 óbitos; 2025 prelim.: 914 casos), Hanseníase (2024: 868 novos casos, 7,8% com GIF; 38 municípios hiperendêmicos em GO; Brasil: 22.129 casos novos — MS; auditorias GIF 2 em GO: 30%–34% reclassificação — SciELO); Boletim Epidemiológico de Tuberculose do **Ministério da Saúde (2024–2026)** (PSR: 41,9%–43% abandono e 28,5%–29,9% cura vs. meta OMS ≥85%); **Rede Alyne (MS, 2024)** e Cátedra Çarê-IEPS (risco ≥2x de mortalidade materna em mulheres negras; metas de -25% geral e -50% em mulheres negras); Projeto *Saúde Quilombola* (UFG/SES-GO) e Painel SAGE/MS (Território Kalunga).
- **Marco Regulatório de IA e Dados em Saúde:** **Resolução CFM nº 2.454/2026** (IA na medicina); **ANVISA RDC nº 657/2022** (SaMD); **Lei nº 14.510/2022** e **Resolução CFM nº 2.314/2022** (Telemedicina); **LGPD (Lei nº 13.709/2018, Art. 11, II, "f")**; **Marco Legal das Startups (LC nº 182/2021 — CPSI)**.

=== PORTFÓLIO C (Claude) ===
# 12 — Portfólio de ideias (Claude) para o 1º IA Med Challenge 2026

> Resposta ao `01_prompt_ideacao.md` com base no `00_briefing.md`. Data da pesquisa: 02/12/2026.
> Observação: o prompt de ideação diz "não crie arquivos", mas o pedido direto do usuário foi salvar aqui; prevaleceu o pedido do usuário.
> Todos os números têm fonte (URL) na seção 0 e ao longo do texto. Onde as fontes divergem, isso está sinalizado. **Confira o número na fonte primária antes de colocá-lo no slide.**

---

## 0. Dados de contexto (Brasil / Goiás) para usar no pitch

| Tema | Dado | Fonte |
|---|---|---|
| Digitalização das UBS (Censo UBS 2024) | 94,6% das UBS com internet e 97,6% usando prontuário eletrônico. Outra tabela do mesmo censo traz 87,3%: as fontes divergem. 5,4% têm internet "inadequada". | https://agenciagov.ebc.com.br/noticias/202506/mais-de-97-das-unidades-basicas-de-saude-utilizam-prontuario-eletronico-e-quase-a-totalidade-tem-acesso-a-internet ; https://www.gov.br/saude/pt-br/centrais-de-conteudo/apresentacoes/2025/censo-das-unidades-basicas-de-saude.pdf/@@download/file |
| Integração APS e outros níveis | Só 25% das UBS compartilham dados do prontuário com a atenção especializada e 9,3% com hospitais | https://futurodasaude.com.br/atencao-primaria-saude-digital-nas-ubs/ ; https://abrasco.org.br/wp-content/uploads/2025/07/SUMARIO-EXECUTIVO-CENSO-DAS-UBS.pdf |
| Infraestrutura das UBS | 77% têm computador com internet; 6 em cada 10 UBS precisam de reforma; só 9% têm eletrocardiógrafo | https://www.folhape.com.br/noticias/ubs-97-utilizam-prontuario-eletronico-e-77-possuem-computador-com/419040/ ; https://tribunademinas.com.br/especiais/saude/30-07-2025/seis-em-cada-dez-ubs-precisam-de-reformas-e-so-9-tem-eletrocardiograma-aponta-censo.html?amp=1 |
| ACS | 285,5 mil ACS em 2025 (eram 265 mil em 2022); 105,8 mil eSF cofinanciadas | https://www.gov.br/saude/pt-br/centrais-de-conteudo/publicacoes/cartilhas/2025/tres-anos-de-entregas-para-fortalecer-o-sus/@@download/file |
| e-SUS Território | Funciona offline e sincroniza fichas com o PEC (formato Thrift) por rede local. Há estudos sobre problemas de usabilidade. | https://sol.sbc.org.br/index.php/webmedia_estendido/article/download/21997/21820 ; https://www.scielo.br/j/sdeb/a/bFqjR66NXwmHFNPXyZ6HhxL/?lang=en |
| Novo cofinanciamento da APS | Portaria GM/MS 3.493/2024. O componente Qualidade tem 15 indicadores (eSF/eAP, eMulti, eSB) que dependem de registro correto no PEC, e o repasse federal depende deles. | https://portal.conasems.org.br/noticias/1116_webserie-explica-novos-indicadores-de-cofinanciamento-federal-da-aps ; https://www.medway.com.br/conteudos/ministerio-da-saude-lanca-novos-indicadores-para-qualificar-a-atencao-primaria-no-sus/ ; https://info.saude.df.gov.br/wp-content/uploads/2025/10/Caderno_de_acoes_Componente_Qualidade___Versao_1___Publicacao.pdf |
| Absenteísmo em Goiás | 26% em consultas e 34% em exames da rede estadual (SES-GO). A SES já usa confirmação por WhatsApp. | https://www.maisgoias.com.br/cidades/26-dos-pacientes-nao-comparecem-a-consultas-e-exames-agendados-em-goias-diz-governo/ |
| Fila de cirurgias eletivas em GO | 50.029 pacientes aguardando em dez/2024. Há relatos de espera de até 4 anos (Agora Tem Especialistas começou em GO em set/2026). | https://goias.gov.br/saude-realiza-mais-de-338-mil-cirurgias-eletivas-em-dois-anos/ ; https://ohoje.com/2026/09/04/programa-federal-comeca-a-atender-pacientes-que-esperam-por-cirurgias-em-goias/ |
| Dengue em GO | 2025: cerca de 91,3 mil casos e 100 óbitos até out/2025, 4º estado do país. 2024: 436 a 452 óbitos (as fontes divergem). O MS prevê aumento em 2026/27 por causa de El Niño forte. | https://www.jornalopcao.com.br/ultimas-noticias/com-91-mil-casos-e-100-mortes-goias-e-o-quarto-estado-com-mais-ocorrencias-de-dengue-no-pais-769274/ ; https://www.gov.br/saude/pt-br/centrais-de-conteudo/publicacoes/estudos-e-notas-informativas/2026/nota-informativa-no-10-2026-cgarb-dedt-svsa-ms.pdf/@@download/file |
| IA para dengue em Goiânia | Estudo com as 27 capitais: em Goiânia, o CatBoost teve o melhor desempenho e antecipa a tendência em até 4 semanas | https://www.jornalopcao.com.br/ultimas-noticias/ia-preve-avanco-da-dengue-com-ate-quatro-semanas-de-antecedencia-e-tem-melhor-resultado-em-goiania-862841/ ; https://www.maisgoias.com.br/cidades/goiania/ia-ajuda-a-antecipar-ciclos-da-dengue-em-goiania-e-colabora-com-tomada-de-decisoes-entenda/ |
| Pop. em situação de rua (PSR) | Brasil: 365,8 mil no CadÚnico (dez/2025). GO: 6.084 pessoas, +121% desde 2023. Goiânia: estimativas de 1,5 mil a 4 mil, conforme a fonte. | https://www.jornalopcao.com.br/ultimas-noticias/populacao-em-situacao-de-rua-quase-dobra-no-brasil-desde-o-inicio-do-governo-lula-goias-registra-alta-de-121-844337/ ; https://www.maisgoias.com.br/cidades/moradores-em-situacao-de-rua-estao-em-quase-60-dos-municipios-goianos/ |
| Censo da PSR (IBGE) | Prova-piloto em Goiânia (2026) | https://agenciagov.ebc.com.br/noticias/202609/censo-da-populacao-em-situacao-de-rua-tem-prova-piloto-em-goiania |
| Tuberculose na PSR | Chance de adoecer 54 vezes maior que a da população geral. Cura na PSR caiu de 39,9% (2018) para 33% (2020). Abandono de 43% num estudo no RJ. | https://www.gov.br/aids/pt-br/assuntos/tuberculose/populacoes-vulneraveis ; https://scielosp.org/pdf/rbepid/2023.v26/e230048/pt ; https://pmc.ncbi.nlm.nih.gov/articles/PMC10581682 |
| Consultório na Rua | Goiânia tem 5 eCR, que "mal equivalem a duas equipes completas", e houve fechamento do turno noturno. Brasil: cerca de 275 equipes em 2024, com meta de 600. | https://www.jornalopcao.com.br/ultimas-noticias/goias-realiza-encontro-sobre-consultorios-na-rua-em-meio-a-denuncias-de-desmonte-no-atendimento-a-populacao-em-situacao-de-rua-822815/ ; https://www.brasildefato.com.br/?p=610293 |
| Indígenas e quilombolas em GO (Censo 2022) | 19,5 mil indígenas, 95,5% em área urbana (maior urbanização do país; 4.028 em Goiânia). 30,4 mil quilombolas, 83% fora de territórios delimitados. | https://jornalopcao.com.br/ultimas-noticias/goias-tem-mais-de-30-mil-quilombolas-e-quase-20-mil-indigenas-aponta-censo-602801/ ; https://jornalopcao.com.br/ultimas-noticias/goias-e-o-estado-com-mais-indigenas-em-area-urbana-do-pais-diz-ibge-chefe-da-funai-explica-666289/ |
| Sífilis em GO | Cenário de alerta com alta contínua em gestantes e na congênita. 10.148 casos de sífilis adquirida em 2024. Aparecida de Goiânia: 61,5 casos em gestantes por 1.000 nascidos vivos. | https://ohoje.com/2025/11/20/sifilis-em-gestantes-coloca-goias-em-alerta/ ; https://goias.gov.br/saude/wp-content/uploads/sites/34/boletins/epidemiologicos/sifilis/sifilis-2019-2024.pdf ; https://www.gov.br/aids/pt-br/central-de-conteudo/boletins-epidemiologicos/2025/boletim_sifilis_2025.pdf |
| Hanseníase em GO | Entre 786 e 868 casos novos por ano (as fontes divergem), cerca de 8% com diagnóstico tardio e área de alta endemicidade | https://www.jornalopcao.com.br/ultimas-noticias/goias-registra-743-novos-casos-de-hanseniase-em-2025-e-intensifica-acoes-de-prevencao-durante-o-janeiro-roxo-787090/ ; https://www.conass.org.br/?p=55828 |
| Doenças crônicas | Brasil (Vigitel 2024): quase 30% de hipertensos e cerca de 13% de diabéticos. GO registra alta de HAS, DM e obesidade. | https://agenciabrasil.ebc.com.br/radioagencia-nacional/saude/audio/2026-01/quase-30-dos-brasileiros-sao-hipertensos ; https://www.jornalopcao.com.br/ultimas-noticias/tabagismo-cresce-em-goias-e-uso-de-cigarro-eletronico-entre-jovens-acende-alerta-da-saude-762753/ |
| Materno-infantil em GO | Mortalidade materna de 69,7 por 100 mil NV (2019). A Rede Nascer mira menos de 30. Óbitos infantis: 1.096 (2024) e 1.003 (2025). | https://goias.gov.br/saude/rede-nascer-em-goias-visa-a-reducao-da-mortalidade-materno-infantil/ ; https://www.jornalopcao.com.br/ultimas-noticias/goias-tem-93-mortes-de-bebes-a-menos-e-menor-taxa-de-mortalidade-infantil-em-16-anos-874150/ |
| Regulação de IA | Resolução CFM 2.454/2026: risco baixo/médio/alto/inaceitável, médico decide, uso de IA registrado no prontuário, direito de recusa do paciente, comitê de IA. O PL 2.338/2023 classifica IA em saúde como alto risco. | https://portal.cfm.org.br/noticias/cfm-normatiza-uso-da-ia-na-medicina ; https://futurodasaude.com.br/resolucao-de-ia-do-cfm/ ; https://www.migalhas.com.br/depeso/451919/ia-na-medicina-riscos-regulatorios-da-resolucao-cfm-2-454-26 |

**Leitura estratégica para a banca:** a infraestrutura digital já existe (97% com prontuário, 95% com internet). O gargalo está em três pontos:

1. Qualidade do registro, que agora define o dinheiro federal.
2. Integração e regulação entre níveis de atenção (só 25% compartilham dados).
3. Equidade no acesso para quem está fora do fluxo da UBS (PSR, gestantes vulneráveis, áreas endêmicas).

Ideias que **se encaixam no fluxo existente (e-SUS/PEC, WhatsApp, ACS)** pontuam mais em Viabilidade do que ideias que pedem sistema novo. Mencione a Resolução CFM 2.454/2026 no slide de segurança: mostra que a equipe conhece a regulação.

---

## TRILHA 1 — IA para Atenção Primária e Saúde Digital

### T1-A. "Registro Certo": copiloto de consulta APS que transforma conversa em registro SOAP qualificado no PEC

**Problema.** O novo cofinanciamento federal da APS (Portaria 3.493/2024) paga por 15 indicadores de qualidade calculados **a partir do que está registrado no PEC**: consulta de hipertensos e diabéticos com PA/HbA1c aferidas, pré-natal com exames e desenvolvimento infantil (C2), entre outros. O cuidado feito e não registrado (ou registrado sem CIAP-2, sem PA no campo estruturado) não conta e o município perde receita. Ao mesmo tempo, o médico da APS gasta parte relevante da consulta digitando. Fontes: Conasems e caderno do DF citados na seção 0.

**Usuário principal.** Médico/enfermeiro da eSF. Usuário secundário: coordenador da APS do município.

**Demo de 8 min.**
1. Teatro de 90 s: estudante de medicina como médica, um dev como paciente hipertenso diabético. O áudio é capturado no notebook.
2. Em cerca de 20 s aparece a nota SOAP estruturada, com a CIAP-2 sugerida (K86 HAS, T90 DM) e PA/glicemia extraídas para os campos estruturados. Cada frase da nota tem **destaque clicável que leva ao trecho do áudio/transcrição de onde veio** (rastreabilidade anti-alucinação).
3. Painel "Pendências de boas práticas": o paciente está sem HbA1c há mais de 6 meses e sem exame do pé diabético no ano. Há botão para gerar solicitação de exame e orientação ao paciente em linguagem simples.
4. A médica edita, aceita e gera o JSON/ficha no padrão e-SUS (CDS/FHIR BR Core), com registro "conteúdo gerado com apoio de IA, revisado por CRM X" (exigência da Resolução CFM 2.454/2026).
5. Visão do gestor: % de consultas com registro completo antes e depois, e estimativa de impacto no indicador (dados sintéticos).

**Onde a IA é necessária.**
- ASR pt-BR com faster-whisper large-v3-turbo local na RTX 8GB (privacidade) ou API.
- LLM para estruturar SOAP e extrair entidades (PA, glicemia, medicamentos).
- Classificador/LLM com RAG para codificação CIAP-2/CID-10, usando a tabela CIAP-2 como base de recuperação, não a memória do modelo.
- **Verificador de suporte** (diferencial da equipe, herdado do trabalho de alucinação BRACIS/JusBrasil): NLI ou cross-encoder que checa se cada afirmação da nota é sustentada pela transcrição e marca em vermelho o que não for.
- Regras determinísticas, não LLM, para as pendências de boas práticas.

**Dados.** Consultas simuladas, roteirizadas pela estudante de medicina e gravadas pela equipe (15 a 30 casos). Tabela CIAP-2. Fichas técnicas dos indicadores do componente Qualidade (MS/Conasems). Cadernos de Atenção Básica 36/37 (DM/HAS). Layout CDS e-SUS APS / RNDS BR Core (público).

**Viabilidade de implantação.**
- Roda no navegador do computador da UBS, que já existe em 77% delas, com microfone USB de cerca de R$ 50.
- Opção on-premise com Whisper em servidor municipal, ou API com contrato e DPA.
- Integração em fases: (1) copiar e colar no PEC; (2) envio de fichas CDS/Thrift pelo mecanismo de terceiros do e-SUS; (3) RNDS.
- Quem opera é o próprio profissional. O gestor vê o painel.
- Custo estimado por consulta (ASR + LLM pequeno) na ordem de centavos de real.

**Segurança/LGPD.**
- Consentimento verbal registrado. Paciente pode recusar (CFM 2.454).
- Áudio descartado após a transcrição. Pseudonimização com Presidio pt-BR antes de qualquer API externa.
- Nada vai para o PEC sem clique de "revisado". Sem sugestão de diagnóstico ou conduta: só documentação e lembrete de protocolo.
- Verificador marca frases sem suporte. Log de auditoria.
- Classificação de risco "médio" (documentação), não "alto" (decisão clínica). Isso é argumento forte para a banca.

**Escalabilidade e sustentabilidade.** SaaS municipal por eSF por mês, pago com o próprio ganho do componente Qualidade. Venda via consórcios intermunicipais/Cosems-GO e SES-GO (piloto em uma regional). Encaixe com Telessaúde e projetos SECTI. A Unimed (patrocinadora) usa o mesmo motor na saúde suplementar, o que dá receita cruzada.

**MVP em 60h.**
- Dev 1: ASR + front de gravação.
- Dev 2: pipeline LLM SOAP/CIAP + verificador.
- Dev 3 (UX): tela de revisão + painel do gestor.
- Estudante: casos clínicos, roteiros, regras dos indicadores, validação das notas.
- Fora do escopo: integração real com o PEC (mostrar só o export JSON/ficha).

**Nota estimada.**

| Critério | Pts |
|---|---|
| Relevância/impacto | 16/20 (dor real; impacto indireto no paciente) |
| MVP | 18/20 (demo ao vivo é muito "visível") |
| IA pertinente | 14/15 |
| Viabilidade | 13/15 |
| Segurança | 13/15 |
| Escalabilidade | 9/10 |
| Pitch | 4/5 |
| **Total** | **≈ 87** |

**Principal risco.** A banca vê como "mais um scribe" (já existem produtos comerciais). Mitigação: posicionar como "registro que gera indicador e receita no SUS", com verificador de alucinação e foco no fluxo e-SUS. Risco técnico: ASR em sala ruidosa. Levar microfone de lapela.

---

### T1-B. "Encaminha+": qualificação inteligente de encaminhamentos APS → especialista, com previsão de absenteísmo

**Problema.**
- Em GO, o absenteísmo é de 26% em consultas e 34% em exames da rede estadual: vagas caras perdidas enquanto 50 mil pessoas aguardavam cirurgia em dez/2024.
- Muitos encaminhamentos chegam incompletos ou seriam resolvíveis na APS (por isso existem protocolos de regulação e teleconsultoria do Telessaúde).
- Só 25% das UBS compartilham dados com a especializada.

**Usuário principal.** Médico da APS (ao encaminhar) e médico regulador / central de regulação municipal ou estadual.

**Demo.**
1. O médico da APS cola ou dita o encaminhamento ("dor no joelho há 6 meses, encaminho ortopedia").
2. A IA confere o encaminhamento contra o protocolo de regulação da especialidade (RAG com citação): "faltam RX e tentativa de tratamento conservador de 6 semanas; critérios de prioridade ausentes". Sugere perguntas e manejo na APS com trecho citado do protocolo.
3. O encaminhamento reescrito sai completo, com classificação de prioridade sugerida (vermelho/amarelo/verde/azul) e justificativa.
4. Tela do regulador: fila ordenada, com cada caso mostrando score de completude, prioridade sugerida e **risco de falta** (modelo tabular: distância, histórico, dia/horário, tempo de espera).
5. Pacientes de alto risco de falta recebem confirmação ativa por WhatsApp simulado, em linguagem simples, com opção "não posso ir: liberar vaga". A vaga liberada vai para o próximo da fila.
6. KPIs: vagas recuperadas e encaminhamentos devolvidos evitados.

**IA.**
- LLM + RAG sobre protocolos de encaminhamento (TelessaúdeRS-UFRGS e protocolos do MS/SES), com citação obrigatória.
- Classificador de completude (LLM-as-judge com rubrica da estudante de medicina).
- Gradient boosting (LightGBM/CatBoost) para no-show.
- LLM para mensagem em linguagem simples.

**Dados.**
- Protocolos de regulação públicos (Protocolos de Encaminhamento da APS para Atenção Especializada – MS/TelessaúdeRS).
- SIA/SUS via PySUS para volumes por especialidade.
- CNES para distâncias UBS→policlínica (geocodificação).
- Base sintética de agendamentos gerada com as taxas reais (26%/34%).
- Para treino de no-show, usar dataset público de absenteísmo (Kaggle "Medical Appointment No Shows", Vitória-ES, 110 mil consultas, dados públicos e anonimizados). Diga explicitamente: "treinado em base pública brasileira; recalibrar com dados locais".

**Viabilidade.** Funciona como camada antes do SISREG/sistema estadual, sem substituí-lo. Começa como extensão/web app ao lado. Operam o médico da APS e o regulador. A SES-GO já usa WhatsApp para confirmação, então o canal existe.

**Segurança.**
- A IA nunca nega nem aprova regulação: só sugere. O regulador decide.
- Prioridade sugerida sempre com justificativa e citação do protocolo.
- Auditoria de viés no modelo de falta: não pode reduzir o acesso de quem mora longe ou é pobre. Usar o risco **para apoiar** (lembrete, transporte), nunca para despriorizar. Esse ponto vale muitos pontos de ética; coloque no slide.
- Pseudonimização e mensagens WhatsApp sem diagnóstico no texto.

**Escalabilidade e sustentabilidade.** Cada falta evitada é dinheiro (consulta especializada e exame já contratados). Venda para SES/consórcios e policlínicas estaduais. Replicável por especialidade, adicionando o protocolo da especialidade ao RAG.

**MVP em 60h.**
- RAG com 3 especialidades (ortopedia, cardiologia, endocrinologia).
- Modelo de no-show treinado.
- Tela da APS, tela do regulador e WhatsApp simulado (ou Twilio sandbox).

**Nota estimada.**

| Critério | Pts |
|---|---|
| Relevância | 18/20 (fila é a maior dor do SUS e está na mídia) |
| MVP | 17/20 |
| IA | 14/15 |
| Viabilidade | 13/15 |
| Segurança | 13/15 |
| Escalabilidade | 9/10 |
| Pitch | 5/5 |
| **Total** | **≈ 89** |

**Principal risco.** Escopo grande: três telas e dois modelos. Corte de emergência: o regulador e o WhatsApp viram mock e a demo foca na qualificação do encaminhamento e no risco de falta. Risco de a banca de gestão perguntar sobre integração com o SISREG: resposta "fase 2 via exportação/robô; fase 1 roda em paralelo".

---

### T1-C. "ACS Voz": assistente offline-first do ACS para registro por voz e busca ativa priorizada

**Problema.** São 285,5 mil ACS no Brasil, o elo entre o território e a UBS, e o e-SUS Território tem problemas de usabilidade documentados. A visita gera fichas (MIVDT) e, mais importante, deveria gerar **busca ativa** de gestantes sem consulta, hipertensos faltosos, crianças com vacina atrasada e sintomáticos de TB/hanseníase. Os indicadores de qualidade dependem disso.

**Usuário.** ACS (baixa digitação, conectividade intermitente). Secundário: enfermeiro da eSF.

**Demo.**
1. No celular (PWA), o ACS fala: "Visitei dona Maria, 62 anos, diz que acabou o remédio da pressão faz 10 dias, o neto de 2 anos tá com a vacina atrasada, e o marido tosse há 4 semanas."
2. A IA preenche a ficha de visita domiciliar estruturada (motivos, desfechos).
3. Alertas por regra, com explicação: adesão (HAS), vacinação, **sintomático respiratório, avaliar TB**.
4. Gera a agenda de amanhã: lista de busca ativa ordenada pela estratificação de risco familiar (escala Coelho-Savassi, que é pública) e pelas pendências dos indicadores.
5. Funciona em modo avião e sincroniza quando volta a conexão.
6. Tela do enfermeiro: mapa da microárea com os alertas.

**IA.**
- ASR (Whisper; versão pequena no dispositivo ou no servidor).
- LLM para extrair dados da fala livre e preencher campos estruturados.
- Regras de protocolo para os alertas (LLM não decide alerta clínico).
- Priorização por score de risco.

**Dados.** Ficha de Visita Domiciliar e Territorial e-SUS (layout CDS). Escala Coelho-Savassi. Calendário vacinal PNI. Território sintético com famílias geradas (com geolocalização fake em bairro de Goiânia). Dados do SISAB para contexto de cobertura.

**Viabilidade.** O MS distribuiu tablets/celulares aos ACS (programa de 150 mil dispositivos). Offline-first resolve conectividade. Integração: exportar ficha compatível e, no futuro, plugin/integração com o e-SUS Território. Quem opera é o ACS, e o treinamento cabe em 1 hora.

**Segurança.** O ACS não diagnostica: os alertas dizem "orientar a ir à UBS / avisar enfermeiro". Dados ficam no dispositivo com criptografia e são apagados após a sincronização. Pseudonimização. Revisão do enfermeiro.

**Escalabilidade.** Escala nacional enorme (285 mil usuários). Modelo: municípios ou MS (Mais Saúde com Agente). Custo baixo porque o LLM pode ser pequeno.

**MVP em 60h.** PWA com gravação, extração e ficha + regras de alerta + lista priorizada + painel do enfermeiro. Offline completo é difícil: simular com service worker e fila local.

**Nota estimada.**

| Critério | Pts |
|---|---|
| Relevância | 17/20 |
| MVP | 16/20 |
| IA | 13/15 |
| Viabilidade | 12/15 |
| Segurança | 13/15 |
| Escalabilidade | 9/10 |
| Pitch | 4/5 |
| **Total** | **≈ 84** |

**Principal risco.** Sobrepõe-se ao e-SUS Território oficial (a pergunta "por que não usar o app do MS?"). Resposta: camada de voz e priorização que exporta para ele. Risco técnico: ASR em celular com ruído de rua.

---

## TRILHA 2 — IA para Saúde Pública e Populações em Situação de Vulnerabilidade

### T2-A. "Rua Cuidada": continuidade do cuidado e adesão ao tratamento de TB para a população em situação de rua

**Problema.**
- A PSR em GO cresceu 121% desde 2023 e chegou a 6.084 pessoas no CadÚnico (Goiânia concentra cerca de 25%).
- Essa população tem 54 vezes mais chance de ter TB, cura de apenas 33% e abandono que chega a 43% em estudos locais.
- Goiânia tem 5 equipes de Consultório na Rua sub-dimensionadas.
- Sem endereço, documento ou celular estável, a pessoa "some" entre atendimentos. Cada equipe recomeça do zero, e o TDO (tratamento diretamente observado) se perde.

**Usuário.** Equipe de Consultório na Rua (eCR), redutores de danos e técnicos do Centro POP/SUAS.

**Demo.**
1. Atendimento na rua pelo celular da eCR. Cadastro **sem documento**: apelido, ponto de referência, foto opcional com consentimento e QR code impresso num cartão ou pulseira, que a pessoa guarda.
2. Anamnese por voz em fala livre, que a IA estrutura: sintomas respiratórios ("tosse há 3 semanas") geram alerta de TB pelo protocolo, solicitação de baciloscopia/TRM-TB e contatos.
3. Linha do tempo do cuidado unificada SUS + SUAS (CAPS, Centro POP, abrigo).
4. **Navegador de serviços**: um agente responde, com RAG sobre a carta de serviços municipal e os PCDTs, onde tomar banho, onde fazer RX hoje e qual abrigo tem vaga. A resposta sai em linguagem simples, também por áudio.
5. Painel de TB: pacientes em TDO, com **risco de abandono** e dias sem tomada, mostrados num mapa de pontos de encontro. Dispara busca ativa: "fulano costuma estar na Praça X à tarde".
6. KPIs: TDO completo e tempo até o diagnóstico.

**IA.**
- ASR + LLM para estruturar o atendimento.
- RAG com citação para o navegador de serviços e protocolo TB.
- Classificador de risco de abandono (fatores conhecidos na literatura: uso de álcool/drogas, abandono prévio, HIV).
- Matching probabilístico de identidade sem CPF (fuzzy: apelido + idade aproximada + local + foto opcional). Aqui a IA é essencial.

**Dados.**
- Sinan-TB (microdados públicos via PySUS/DATASUS, com campo "pop. em situação de rua" desde 2014) para treinar o modelo de abandono.
- CadÚnico agregado (painel MDS).
- Carta de serviços da Prefeitura de Goiânia/SUAS.
- Manual de Recomendações para o Controle da TB no Brasil (MS).
- Pessoas sintéticas.

**Viabilidade.** Celular comum (as eCR já levam). Funciona offline. Exporta ficha CDS (o e-SUS tem o campo PSR). Quem opera é a eCR. Integração com o SUAS via relatório. A SES-GO já faz repasse de contrapartida estadual para eCR (Portaria 2975/2025), então há linha de financiamento.

**Segurança/LGPD (crítica nesta população).**
- Dados sensíveis de população estigmatizada. Foto e biometria somente opt-in, armazenadas como hash/embedding local, nunca enviadas a APIs.
- Pessoa tem o direito de ser "esquecida".
- **Sem compartilhamento com segurança pública/polícia**: dizer isso explicitamente.
- Modelo de abandono só dispara apoio (visita, incentivo), nunca punição ou exclusão.
- Teste de viés por raça/gênero. Humano no loop em todo alerta clínico.

**Escalabilidade.** São cerca de 275 eCR no país, com meta de 600. Modelo: MS/SES, MDS (interface SUAS) e ONGs/fundações (Fundo Global/Stop TB, filantropia). A arquitetura de identidade sem documento serve também a migrantes e indígenas urbanos.

**MVP em 60h.** Cadastro sem documento + QR + estruturação por voz + alerta TB + navegador RAG + painel de abandono com modelo treinado no Sinan. A estudante de medicina valida o fluxo TB/TDO.

**Nota estimada.**

| Critério | Pts |
|---|---|
| Relevância | 19/20 (vulnerabilidade extrema + dado GO forte) |
| MVP | 16/20 |
| IA | 14/15 |
| Viabilidade | 12/15 |
| Segurança | 14/15 (se bem argumentada) |
| Escalabilidade | 8/10 |
| Pitch | 5/5 (história humana forte) |
| **Total** | **≈ 88** |

**Principal risco.** Escopo (cadastro + TB + navegador). Se o tempo apertar, cortar o matching por foto e focar em TB + navegador. Risco ético percebido (vigilância de pessoas vulneráveis): mitigar com a narrativa "a pessoa controla o próprio QR".

---

### T2-B. "Sentinela Arbo": previsão de arboviroses por município/bairro + apoio ao manejo clínico na APS

**Problema.**
- GO teve cerca de 91 mil casos e 100 óbitos por dengue em 2025, com 436 a 452 óbitos em 2024 (4º estado do país).
- O MS projeta aumento em 2026/27 por El Niño forte, e o hackathon cai exatamente no início do período chuvoso.
- Mortes por dengue são majoritariamente evitáveis com hidratação e reconhecimento precoce de sinais de alarme.
- Um estudo mostrou que CatBoost antecipa a tendência em Goiânia em até 4 semanas.

**Usuários.**
1. Gestor de vigilância municipal/SES (sala de situação).
2. Médico/enfermeiro da UBS no manejo do caso.
3. ACE/ACS no território.

**Demo.**
1. Mapa de GO por município (246) ou de Goiânia por distrito sanitário, com previsão de 1 a 4 semanas e intervalo de incerteza.
2. Explicação do modelo (SHAP): "chuva acumulada + temperatura + tendência das últimas 3 semanas".
3. O gestor clica num município e o agente gera um **plano de ação** com base no Plano de Contingência de Arboviroses GO 2026-2027 (RAG com citação): abrir unidade de hidratação, remanejar ACE, comunicar a população.
4. Modo clínico: a enfermeira insere sinais e sintomas e recebe a classificação de risco A/B/C/D do fluxograma do MS, por **árvore determinística** derivada do protocolo, sem LLM decidindo. O LLM só explica e gera o cartão de acompanhamento do paciente em linguagem simples.
5. WhatsApp de retorno: no D3–D6 o paciente recebe "você tem dor abdominal intensa, vômitos ou sangramento? Se sim, volte agora".

**IA.**
- Previsão de séries temporais (CatBoost/LightGBM ou Prophet, com baseline InfoDengue para comparação honesta).
- LLM + RAG para plano de ação e comunicação.
- O manejo clínico é deliberadamente **regra**, não IA. Isso é argumento de segurança: "usamos IA onde ela agrega".

**Dados.**
- Sinan Dengue/Chik (DATASUS/PySUS) por município/semana.
- API InfoDengue (Fiocruz, pública, com clima e casos por município).
- INMET (clima).
- IBGE (população).
- CNES (unidades).
- Plano de Contingência GO 2026-2027: https://goias.gov.br/saude/wp-content/uploads/sites/34/vigilancia-em-saude/emergencias-em-saude-publica/planos/Plano%20de%20Contig%C3%AAncia%20-%20Arboviroses%202026-2027-2.pdf
- Guia "Dengue: diagnóstico e manejo clínico" (MS).

**Viabilidade.** Só dados públicos, sem integração difícil. Web dashboard. A SES-GO tem Sala de Situação de Arboviroses reativada, que é o usuário pronto. Custo quase zero.

**Segurança.**
- Previsão com incerteza explícita e aviso de "não é contagem exata".
- Manejo clínico por regra auditável, com o protocolo citado.
- Dados agregados, sem PII no módulo de vigilância.
- WhatsApp com opt-in e sem diagnóstico explícito em texto.

**Escalabilidade.** Replicável para qualquer UF (dados nacionais). Sustentado por SES/MS e pela Unimed (ganha em prevenção de internação).

**MVP em 60h.** Pipeline Sinan/InfoDengue → modelo → mapa: dá para começar a coletar no minuto 1. Fluxograma A–D + RAG do plano + bot simulado. É o MVP de **menor risco técnico** do portfólio.

**Nota estimada.**

| Critério | Pts |
|---|---|
| Relevância | 18/20 |
| MVP | 18/20 |
| IA | 13/15 (previsão é "clássica"; a banca pode achar pouco inovador) |
| Viabilidade | 14/15 |
| Segurança | 14/15 |
| Escalabilidade | 9/10 |
| Pitch | 4/5 |
| **Total** | **≈ 90** |

**Principal risco.** Falta de originalidade: InfoDengue já existe. Mitigação: o diferencial é ligar previsão, ação e cuidado na APS (fechar o ciclo até o paciente), mais o foco em GO. Também é menos "populações vulneráveis" se o desafio pedir um grupo específico. Para adaptar, cruzar previsão com o IVS (Índice de Vulnerabilidade Social – IPEA) e priorizar bairros vulneráveis.

---

### T2-C. "Elo Gestante": busca ativa e navegação de gestantes vulneráveis contra sífilis congênita

**Problema.**
- GO está em alerta, com alta contínua de sífilis em gestantes e congênita. Aparecida de Goiânia registra 61,5 casos de sífilis em gestantes por 1.000 NV.
- A Rede Nascer mira reduzir a mortalidade materna de cerca de 70 para menos de 30 por 100 mil.
- A sífilis congênita é 100% evitável com teste e penicilina no pré-natal. Falham a captação precoce, o tratamento do parceiro e a busca de faltosas, sobretudo em gestantes adolescentes, em situação de rua, migrantes, indígenas urbanas e quilombolas.

**Usuário.** Enfermeira da eSF (pré-natal) e coordenação de vigilância de IST. A gestante interage via WhatsApp/áudio.

**Demo.**
1. Painel da eSF com a lista de gestantes do território (sintética). Para cada uma, um "semáforo de risco de desfecho ruim" (VDRL não feito no 1º tri, parceiro não tratado, faltou 2 consultas, adolescente, PSR).
2. A IA explica por que cada gestante está vermelha e sugere a próxima ação pelo protocolo SES-GO "Sífilis na Gestação" (RAG com citação).
3. Mensagem/áudio personalizado à gestante em linguagem simples, com opção de áudio para baixa escolaridade. Fluxo de convite **anônimo ao parceiro** para testagem (modelo de notificação de parceiro).
4. A gestante responde por áudio ("não tenho dinheiro pra passagem"). A IA classifica a barreira e aciona o recurso (passe, visita do ACS).
5. Visão do gestor: cascata de cuidado (testada → positiva → tratada → parceiro tratado) por UBS.

**IA.**
- Score de risco (modelo tabular treinado em SINASC + Sinan sífilis agregados/sintéticos).
- LLM + RAG com protocolo para próxima ação e mensagens.
- ASR + classificação de barreiras em respostas livres.
- Geração de comunicação adaptada (letramento).

**Dados.**
- Sinan sífilis gestante/congênita e SINASC (PySUS).
- Boletim Sífilis 2025 (MS) e Boletim SES-GO 2019-2024.
- Protocolo SES-GO Sífilis na Gestação 2025: https://goias.gov.br/saude/wp-content/uploads/sites/34/atencao-a-saude/notas-tecnicas-informativas/2025/PROTOCOLO%20S%C3%8DFILIS%20NA%20GESTA%C3%87%C3%83O.pdf
- Coorte sintética.

**Viabilidade.** Usa dados que já estão no PEC (pré-natal) e WhatsApp, que a SES já usa. Quem opera é a enfermeira. Integra-se com a Rede Nascer (programa estadual existente): ótimo argumento para a SES/SECTI na banca.

**Segurança.**
- Mensagens **nunca** mencionam "sífilis" no texto (risco de exposição em celular compartilhado e de violência doméstica). Usam "resultado de exame, venha à UBS".
- Notificação ao parceiro anônima.
- Score usado só para priorizar cuidado.
- Humano aprova mensagens sensíveis. Consentimento da gestante.

**Escalabilidade.** Linha de cuidado replicável (HIV, hepatites, pré-natal geral). Sustentação: SES (Rede Nascer), MS (Rede Alyne), município (indicador de pré-natal do cofinanciamento).

**MVP em 60h.** Painel + score + RAG + bot simulado + cascata. Viável.

**Nota estimada.**

| Critério | Pts |
|---|---|
| Relevância | 18/20 |
| MVP | 16/20 |
| IA | 13/15 |
| Viabilidade | 13/15 |
| Segurança | 14/15 |
| Escalabilidade | 8/10 |
| Pitch | 4/5 |
| **Total** | **≈ 86** |

**Principal risco.** Parece "CRM de gestante" com pouca IA. É preciso mostrar a classificação de barreiras por voz e a explicação do risco. A sensibilidade de dados pode gerar arguição dura, mas a resposta está preparada acima.

### Reservas rápidas (caso o desafio caia nelas)
- **Hanseníase / "Mancha Alerta"** (T2): GO tem 786 a 868 casos novos/ano e cerca de 8% de diagnóstico tardio. Questionário de sinais + exame de contatos priorizado. **Evite** IA de diagnóstico por foto de pele: é alto risco (CFM), não há dataset aberto confiável e a banca vai atacar.
- **Saúde indígena urbana / quilombola** (T2): 95,5% dos indígenas de GO são urbanos. O "Navegador Intercultural" (T2-A sem TB) com linguagem simples e acolhimento pode ser adaptado.
- **Teleconsultoria assíncrona APS–especialista com RAG** (T1): variante de T1-B.
- **Renovação de receita de crônicos / "Receita Segura"** (T1): triagem de pedidos de renovação de HAS/DM via WhatsApp com checagem de pendências.

---

## 3. Arquitetura base reutilizável (preparar ANTES da revelação)

Regra do edital: pode trazer componentes preexistentes **declarados**, não a solução pronta. Então prepare **blocos genéricos e agnósticos ao problema**, num repo template público e com data, e liste-os no resumo executivo como "componentes preexistentes".

```
[Front]  Next.js (PWA, offline com service worker) ou Streamlit p/ painéis rápidos
            │   componentes: Gravador de áudio · Chat · Tela "revisar e aprovar" · Mapa (Leaflet) · Painel KPI
[API]    FastAPI (Python)  ── auth simples (perfis: profissional/gestor/paciente) ── log de auditoria (quem viu/aceitou o quê)
            │
  ┌─────────┼──────────────────────────────────────────────────────────────┐
  │ LLM Gateway   (LiteLLM: Claude/Gemini/GPT + fallback local Qwen2.5-7B/Llama via Ollama na RTX 8GB)
  │ ASR           (faster-whisper large-v3-turbo, int8, local)
  │ PII Guard     (Presidio + regex BR: CPF, CNS, telefone, endereço → pseudônimos reversíveis só no servidor)
  │ RAG           (Docling/PyMuPDF → chunks → bge-m3/multilingual-e5 → Qdrant/Chroma; resposta SEMPRE com citação de página)
  │ Verificador   ("ALUCINÔMETRO": NLI/cross-encoder checa cada sentença vs fonte → verde/amarelo/vermelho)  ← diferencial da equipe
  │ Regras        (motor de regras YAML p/ protocolos determinísticos: escores, fluxogramas, pendências)
  │ ML tabular    (template LightGBM/CatBoost + SHAP + relatório de fairness por subgrupo)
  │ Extração      (LLM → JSON Schema/Pydantic validado; retry se inválido)
  │ Mensageria    (simulador de WhatsApp no front + adaptador Twilio/Z-API sandbox)
  └────────────────────────────────────────────────────────────────────────┘
[Dados]  PySUS/DATASUS (SIM, SINASC, Sinan, SIA, SIH, CNES) · API InfoDengue · IBGE/SIDRA · INMET
         Gerador de pacientes sintéticos (Synthea + adaptação BR via LLM, ou script próprio com distribuições DATASUS)
[Interop] Exportadores: FHIR R4 (perfis BR Core/RNDS), ficha CDS e-SUS (JSON), CSV
[Eval]   Mini-harness: conjunto-ouro de 20–50 casos da estudante → métricas (precisão de extração, taxa de alucinação, acurácia de classificação) → slide "como medimos"
[Deploy] Docker compose · Railway (API) + Vercel (front) · .env de chaves
```

**Por que isso maximiza os critérios:**
- **MVP:** a tela "revisar e aprovar" + citações deixam qualquer demo profissional desde a hora 20.
- **IA pertinente:** cada ideia combina LLM onde há linguagem natural, regras onde há protocolo e ML onde há previsão. A banca de IA gosta de ver que vocês **não usam LLM para tudo**.
- **Segurança:** o mesmo pacote serve a todas as ideias e vira um slide pronto: PII Guard, humano no loop, verificador de alucinação, auditoria, fairness, CFM 2.454 e LGPD (art. 11, dado sensível; finalidade de tutela da saúde), RIPD resumido.
- **Viabilidade/escala:** exportadores FHIR/e-SUS e LLM local resolvem "e se não puder mandar dado pra fora?" e "e se não tiver internet?".

**Kit de pitch pré-pronto (genérico):** template do resumo de 1 página, slide de LGPD/CFM, slide de arquitetura, slide de custo por usuário, roteiro de vídeo de 2 min.

**Divisão de papéis sugerida:**
- **Dev A (ML/back):** dados, modelos, RAG, verificador.
- **Dev B (UX/low-code):** front, demo, vídeo.
- **Dev C (negócios):** integração, pitch, sustentabilidade, resumo executivo, além do back-end leve.
- **Estudante de medicina:** protocolo, casos-ouro, validação clínica, narrativa do paciente, respostas clínicas na arguição.

**Cronograma de 63h:**

| Período | Atividade |
|---|---|
| H0–3 | Ler o kit, escolher a ideia e cortar o escopo |
| H3–24 | Fluxo ponta a ponta "feio" funcionando |
| H24–44 | Qualidade e métricas de avaliação |
| H44–54 | Polimento, vídeo e resumo |
| H54–63 | Ensaio do pitch 3 vezes e buffer. Congelar o código às H58. |

---

## 4. TOP 1 por trilha

### TRILHA 1 — TOP 1: **T1-B "Encaminha+"** (≈ 89)

**Por quê:**
- A fila e o absenteísmo são a dor nº 1 do SUS, com número goiano forte e recente: 26% de faltas em consultas, 34% em exames e 50 mil na fila cirúrgica. Isso marca muitos pontos em Relevância (20) e no desempate (impacto).
- Combina três técnicas de IA de forma justificada: RAG com citação, LLM-juiz de completude e ML de no-show com auditoria de viés.
- Fala diretamente com a banca de gestão pública (SES-GO, que é correalizadora via SECTI) e com a de investimento: o ROI de cada vaga recuperada é mensurável.
- O risco de escopo é controlável com o corte descrito acima.

**Plano B da T1:** T1-A "Registro Certo", se o desafio for sobre consulta, documentação ou indicadores. É a demo mais impressionante ao vivo e aproveita o verificador de alucinação da equipe.

### TRILHA 2 — TOP 1: **T2-A "Rua Cuidada"** (≈ 88)

Escolha pela aderência ao tema "populações em situação de vulnerabilidade". Pela nota bruta, a T2-B "Sentinela Arbo" (≈ 90) é a mais segura.

**Por quê:**
- É a ideia mais aderente ao nome da trilha, com dado goiano impressionante: +121% de PSR, 54 vezes mais risco de TB e cura de 33%.
- Tem a história humana mais forte para o pitch.
- A IA é de fato necessária: identidade sem documento, voz para baixa escolaridade, navegador de serviços com RAG e risco de abandono.
- Permite um slide de ética exemplar (sem polícia, opt-in, direito ao esquecimento), que pontua em Segurança.

**Regra de decisão:**
- Se o kit trouxer dados epidemiológicos/territoriais ou falar em vigilância, troque para a **T2-B Sentinela Arbo**: menor risco técnico, MVP quase garantido e ótimo timing (período chuvoso + alerta de El Niño).
- Se o kit falar em materno-infantil, IST ou equidade de gênero, use a **T2-C Elo Gestante**.
