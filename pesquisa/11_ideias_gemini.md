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
