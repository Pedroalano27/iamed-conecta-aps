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
