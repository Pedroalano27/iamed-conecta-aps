# Parecer da Banca Cética — Agente B (Gemini)

Avaliação crítica dos portfólios [10_ideias_codex.md](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/pesquisa/10_ideias_codex.md) (**A**), [12_ideias_claude.md](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/pesquisa/12_ideias_claude.md) (**C**) e autocrítica de [11_ideias_gemini.md](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/pesquisa/11_ideias_gemini.md) (**B**), sob os critérios de [00_briefing.md](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/pesquisa/00_briefing.md) (desempate: **Impacto > MVP > Viabilidade > Segurança**).

**Diagnóstico geral antes das notas:** os três portfólios inflaram suas autoavaliações (84–93). Como banca mista (gestor SUS, médico de família, especialista em IA, healthtech/Unimed e investidor), o perfil de erro de cada agente ficou nítido:
- **A (Codex)** tem a melhor disciplina de escopo, segurança e honestidade metodológica (não promete milagres), mas peca por **minimalismo excessivo** (várias ideias têm IA fraca ou escopo pequeno demais para empolgar a banca), **ignora completamente a Resolução CFM nº 2.454/2026** (em vigor desde ago/2026), ignora a **Portaria GM/MS 3.493/2024** e o **PMAE/OCIs**, e esquece a **Unimed Goiânia** (patrocinadora na banca).
- **C (Claude)** fez a melhor pesquisa local de Goiás (2025–2026) e entende bem a narrativa de negócio/regulação, mas cai repetidamente em **escopo "Frankenstein" inviável para 60h** (empilha 2–4 produtos numa mesma ideia) e deixa passar riscos sérios de segurança/ML (embedding facial de PSR, LLM-as-judge sem NLI, erro factual nas eSF).
- **B (Gemini — eu)** acerta no uso do diferencial **BRACIS/NLI** e no desenho regulatório, mas **também inflou escopos de 60h** (4 motores de IA por projeto), caiu na mesma armadilha de dados de C (`Kaggle Vitória 2016` e linkage impossível entre bases públicas) e subestimou o risco clínico de bot direto para gestante em emergência (`AlyneIA`).

---

## 1. Avaliação Rigorosa por Ideia (Critérios do Edital: 0–100)

Legenda: **Imp** (/20) · **MVP** (/20) · **IA** (/15) · **Impl** (/15) · **Seg** (/15) · **Esc** (/10) · **Pitch** (/5) = **Total (/100)**

### Portfólio A (Codex)

| Ideia | Imp | MVP | IA | Impl | Seg | Esc | Pitch | Total | Decisão |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **A-T1.1 Retoma APS** | 15 | 15 | 7 | 11 | 13 | 6 | 3 | **70** | **Descartar** |
| **A-T1.2 Encaminha Seguro** | 17 | 17 | 12 | 12 | 14 | 7 | 4 | **83** | **Fundir** |
| **A-T1.3 Vacina Legível** | 13 | 12 | 12 | 8 | 11 | 5 | 3 | **64** | **Descartar** |
| **A-T2.1 Vínculo TB** | 17 | 14 | 9 | 11 | 14 | 6 | 4 | **75** | **Fundir** |
| **A-T2.2 Radar Equidade** | 16 | 13 | 10 | 11 | 13 | 6 | 3 | **72** | **Fundir** |
| **A-T2.3 Ponte Rua** | 15 | 13 | 7 | 9 | 13 | 5 | 3 | **65** | **Descartar** |

- **A-T1.1 — Retoma APS (70/100) — DESCARTAR**
  - **Ponto mais forte:** distinção cirúrgica entre *"informação não encontrada"* e *"cuidado não realizado"*, evitando falsos alertas na APS, e recusa honesta de inventar um score de abandono sem dados reais.
  - **Falha mais grave:** **IA desnecessária + risco de virar "segunda planilha" na UBS.** A pendência é regra de calendário; a IA só classifica texto curto do ACS em 5 barreiras — algo resolvido com 5 botões no e-SUS Território. Desperdiça o trunfo técnico da equipe (CEIA/BRACIS) e ignora o ganho financeiro real da Portaria 3.493/2024.

- **A-T1.2 — Encaminha Seguro (83/100) — FUNDIR**
  - **Ponto mais forte:** **melhor desenho de segurança verificável e escopo de 60h entre todas as propostas individuais.** Separar o que veio do caso vs. o que exige o *Protocolo Estadual de Regulação de Goiás (2024)*, rejeitar ao vivo um exame inexistente e permitir justificativa médica para não travar urgências convence qualquer médico de família.
  - **Falha mais grave:** **subexplora o diferencial técnico e o contexto goiano/comercial.** Usa dados do RS (SES-RS) numa banca de Goiânia, ignora **CFM 2.454/2026**, ignora **PMAE/OCIs** e **Unimed Goiânia**, e valida citações só por código (o próprio A admite que *"citação existente não garante interpretação correta"*, mas não acopla o verificador **NLI/cross-encoder** offline que a equipe já domina).

- **A-T1.3 — Vacina Legível (64/100) — DESCARTAR**
  - **Ponto mais forte:** uso genuinamente visual de IA multimodal com conferência lado a lado de recortes da imagem e abstenção explícita (*"histórico insuficiente"*), reconhecendo que a RNDS não é aberta para importação individual.
  - **Falha mais grave:** **inviável na sala de vacina real + escopo de MVP que anula o problema.** Em 60h, restringir a *"1 formato, 2 vacinas, 1 faixa etária, priorizando campos impressos"* foge exatamente do problema real (cadernetas antigas com caligrafia ilegível, carimbos borrados e múltiplos layouts). Se abster ou errar em manuscritos, o técnico perde mais tempo conferindo recortes do que digitando direto; além disso, vacinas novas já entram digitalmente na RNDS.

- **A-T2.1 — Vínculo TB (75/100) — FUNDIR**
  - **Ponto mais forte:** dado goiano preciso (SES-GO 2024: 1.050 casos novos, 17,3% de interrupção), ética exemplar (recusa de rótulo punitivo por raça/rua/drogas; contato externo sem citar TB) e ótima cena de demo (detectar **contradição entre dois relatos**).
  - **Falha mais grave:** **IA rasa e 100% sintética + impasse operacional.** Sem treinar nos microdados públicos reais do SINAN-TB e sem conectar barreiras a encaminhamentos concretos da rede SUAS, parece um *Trello com resumidor de texto*. A banca de IA verá pouco valor técnico, e o gestor perguntará como o enfermeiro resolve a barreira identificada.

- **A-T2.2 — Radar Equidade (72/100) — FUNDIR**
  - **Ponto mais forte:** **maior rigor científico em séries temporais dos três portfólios** — separa previsão municipal de cenário intramunicipal sintético, exige baseline sazonal, alerta contra *data leakage* retrospectivo e lembra que *"menos notificações ≠ menor necessidade"*.
  - **Falha mais grave:** **escopo tímido demais + confusão parcial de trilha.** Prever apenas 3 municípios com horizonte de 1 semana quando o InfoDengue já cobre 246 municípios semanalmente não impressiona em MVP (20 pts) nem em IA (15 pts). Além disso, falta o elo operacional com **populações em situação de vulnerabilidade** na ponta.

- **A-T2.3 — Ponte Rua (65/100) — DESCARTAR**
  - **Ponto mais forte:** realismo ético (sem CPF, sem rastreamento, sem reconhecimento facial) e a excelente sacada de sinalizar informações de serviços **desatualizadas** para evitar deslocamentos inúteis.
  - **Falha mais grave:** **IA desnecessária + modelo operacional insustentável.** Usar LLM+RAG para navegar 8–10 serviços de um distrito que a equipe de Consultório na Rua já conhece de cor não justifica IA; e o gargalo real (manter vagas/horários atualizados diariamente entre SUS e SUAS) é humano/institucional, destruindo viabilidade e escala.

---

### Portfólio C (Claude)

| Ideia | Imp | MVP | IA | Impl | Seg | Esc | Pitch | Total | Decisão |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **C-T1-A Registro Certo** | 14 | 16 | 13 | 11 | 13 | 8 | 4 | **79** | **Manter (Plano B T1)** |
| **C-T1-B Encaminha+** | 18 | 12 | 11 | 12 | 11 | 8 | 4 | **76** | **Fundir** |
| **C-T1-C ACS Voz** | 15 | 13 | 10 | 8 | 11 | 7 | 3 | **67** | **Descartar** |
| **C-T2-A Rua Cuidada** | 19 | 11 | 12 | 9 | 9 | 7 | 5 | **72** | **Fundir** |
| **C-T2-B Sentinela Arbo** | 16 | 17 | 11 | 14 | 14 | 9 | 4 | **85** | **Fundir (Plano B T2)** |
| **C-T2-C Elo Gestante** | 18 | 14 | 9 | 12 | 12 | 8 | 4 | **77** | **Fundir (Plano C T2)** |

- **C-T1-A — Registro Certo (79/100) — MANTER COMO PLANO B (T1)**
  - **Ponto mais forte:** reposiciona o *AI scribe* para a dor financeira real dos municípios (**15 indicadores do Componente Qualidade — Portaria 3.493/2024**), acerta o enquadramento regulatório (**médio risco** na CFM 2.454/2026) e aproveita bem o verificador NLI frase-a-frase da equipe.
  - **Falha mais grave:** **categoria comoditizada + impacto clínico indireto + atrito real na UBS.** A banca de healthtech/investidor verá dezenas de concorrentes maduros no mercado; no desempate principal (**Impacto /20**), documentar melhor perde para resolver fila ou evitar abandono; e depender de ASR ao vivo em consultório ruidoso de UBS (ou no palco do pitch) com cópia manual campo-a-campo para o PEC reduz viabilidade.

- **C-T1-B — Encaminha+ (76/100) — FUNDIR**
  - **Ponto mais forte:** une dor de altíssima visibilidade em Goiás (26%/34% absenteísmo + 25% de compartilhamento UBS–especializada) com uma postura ética exemplar no modelo de no-show (usar risco apenas para apoiar, nunca para despriorizar vulneráveis).
  - **Falha mais grave:** **escopo Frankenstein para 60h + erro grave de escolha de IA.** Tenta construir **dois produtos inteiros** (qualificador clínico RAG + modelo tabular de no-show + 3 telas + WhatsApp) em 60h — alto risco de entregar metade mockado. Pior: usa **LLM-as-judge** para avaliar completude (alucinação correlacionada!) em vez do verificador **NLI** da equipe, mistura fila de *cirurgias eletivas* (50 mil) com encaminhamento ambulatorial da APS, e apoia o no-show no dataset Kaggle de 2016 sem apontar seus vieses graves.

- **C-T1-C — ACS Voz (67/100) — DESCARTAR**
  - **Ponto mais forte:** aderência aos instrumentos reais da APS (MIVDT, escala Coelho-Savassi, PNI) e separação correta entre extração por IA e alertas por regra determinística.
  - **Falha mais grave:** **colisão direta com o app oficial gratuito do MS (`e-SUS Território`) + privacidade/ruído em campo.** Sem escrita nativa no e-SUS Território (sincronização Thrift em rede local com o PEC), o ACS terá retrabalho; e ditar dados sensíveis de famílias (suspeita de TB, atraso vacinal, falta de remédio) em voz alta na calçada/portão expõe sigilo e quebra o ASR com ruído de rua.

- **C-T2-A — Rua Cuidada (72/100) — FUNDIR**
  - **Ponto mais forte:** aderência emocional e epidemiológica máxima à Trilha 2, com dados locais matadores (+121% PSR em GO, 54x risco de TB, situação das eCR de Goiânia, **Portaria 2975/2025 SES-GO**, piloto do Censo PSR 2026) e boa sacada do QR/identificador sem CPF.
  - **Falha mais grave:** **escopo impossível em 60h (5 módulos independentes) + risco ético/LGPD inaceitável na foto/biometria.** Querer construir cadastro sem documento + matching facial + voz/TB + timeline SUS-SUAS + navegador RAG de vagas de abrigo em tempo real + modelo SINAN-TB + mapa em 60h garante um MVP quebrado. E armazenar **embedding facial de pessoas em situação de rua** (mesmo "opt-in e local") dispara todos os alarmes da LGPD (dado biométrico sensível de grupo hipervulnerável, risco em furto de tablet) e provoca repulsa imediata dos jurados de saúde pública.

- **C-T2-B — Sentinela Arbo (85/100) — FUNDIR COMO PLANO B FORTE (T2)**
  - **Ponto mais forte:** **melhor combinação de viabilidade, timing e segurança do portfólio C** — dados 100% públicos (InfoDengue/INMET), hackathon no início das chuvas com alerta de El Niño 2026/27, uso do *Plano de Contingência de Arboviroses GO 2026–2027* no RAG e **árvore determinística** (zero LLM!) para estadiamento clínico A/B/C/D.
  - **Falha mais grave:** **risco de desencaixe da Trilha 2 ("populações em situação de vulnerabilidade") + sombra do InfoDengue.** Vulnerabilidade (IVS) aparece só como adaptação de última hora, não no coração do produto; sem colocar equidade territorial no centro, a banca dirá que é "mais um dashboard de dengue em cima do InfoDengue". Além disso, 3 personas distintas (SES + UBS + WhatsApp D3–D6) incham a demo.

- **C-T2-C — Elo Gestante (77/100) — FUNDIR COMO PLANO C (T2)**
  - **Ponto mais forte:** urgência incontestável em Goiás (protocolo SES-GO 2025 + Rede Nascer/Rede Alyne) e sensibilidade real de segurança/gênero (jamais escrever "sífilis" em celular compartilhado; convite anônimo ao parceiro).
  - **Falha mais grave:** **falha metodológica no ML ("SINASC + SINAN") + IA dispensável.** Não há chave aberta para cruzar SINASC e SINAN no nível individual; o score acaba virando modelo sintético artificial para algo em que o próprio protocolo já define regras determinísticas objetivas (VDRL reagente sem penicilina / parceiro não tratado). Risco alto de a banca chamar de *"CRM de gestante com maquiagem de IA"*.

---

### Autocrítica Honesta — Portfólio B (Gemini, o meu)

Aplicando a mesma régua cética às minhas próprias propostas, **inflei todas as notas em 7 a 11 pontos**:

- **B-1.1 RegulaAPS (85/100, não 92):** continua minha melhor base da Trilha 1 (verificador NLI + PMAE + CFM 2.454/2026 + Unimed), mas **cometi 3 erros claros:** (1) empilhei 4 motores em 60h incluindo um "classificador calibrado de prioridade" sem base real de encaminhamentos para calibrar; (2) esqueci o *Protocolo Estadual de Regulação de Goiás (2024)* que A encontrou; (3) vendi integração FHIR R4 fácil demais sem a ressalva honesta de A sobre os limites reais do PEC/SISREG.
- **B-1.2 FaltaZero APS (75/100, não 86):** **erro grave de consistência técnica** — citei o dataset *Kaggle Vitória-ES (2016)* para treinar o modelo e, na linha da demo, inventei uma explicação SHAP com *"distância > 6 km"*, sendo que **esse dataset não tem distância nem especialidade**! Também ignorei o viés da variável SMS e o risco de sobreposição com o *Canal Saúde Goiás*.
- **B-1.3 EscribaSUS Auditável (76/100, não 84):** mesmo risco comercial de C (mercado saturado de scribes), impacto clínico indireto e escopo exagerado (ASR ao vivo + SOAP + RAG CIAP-2/RENAME + NLI + doses + Cartão com pictogramas + TTS em 60h).
- **B-2.1 VínculoRua (84/100, não 91):** o insight central (app offline na mão do CnR/ACS + treino real no SINAN-TB) é fortíssimo, mas **errei ao empilhar 4 motores** (LightGBM/Fairlearn + Whisper + RAG/NLI + roteirização + PWA offline real em 60h), subestimei o peso dos campos "9-Ignorado" no SINAN-TB e deixei passar a *Portaria 2975/2025 SES-GO* e o piloto do Censo PSR em Goiânia (2026) que C achou.
- **B-2.2 AlyneIA (76/100, não 87):** **risco clínico subestimado** (bot recebendo áudio de possível pré-eclâmpsia/HELLP direto da gestante em casa entra em **alto risco** na CFM 2.454/2026 e atrai ataque mortal dos médicos na banca) + o mesmo erro metodológico de C ao sugerir calibrar ML individual cruzando SINASC/SIM públicos.
- **B-2.3 RadarTerritório (77/100, não 86):** **erro de Frankenstein** ao misturar **dengue** (surto agudo estadual) com **hanseníase em quilombolas** (doença crônica negligenciada) no mesmo produto — dois fluxos e públicos desconexos —, além de não explicitar o risco de *data leakage* / atraso de notificação como A fez.

---

## 2. Verificação de Fatos (Erros, Desatualizações e Alertas de Fonte)

Auditoria das normas e números citados nos três portfólios (verificados contra fontes oficiais de 2024–2026):

1. **ERRO FACTUAL EM C (`12_ideias_claude.md`, seção 0): *"105,8 mil eSF cofinanciadas"* — ERRADO.**
   - O Brasil possui cerca de **53 mil a 55 mil Equipes de Saúde da Família (eSF)** homologadas/pagas. O total de ~103–105,8 mil corresponde ao **conjunto de todas as modalidades de equipes da APS** avaliadas/cofinanciadas (eSF + eAP + eSB + eMulti). Falar "105,8 mil eSF" na frente de um gestor do SUS destrói credibilidade.
2. **CONTRADIÇÃO INTERNA EM B (`FaltaZero APS`) E ARMADILHA OCULTADA POR B E C (`Kaggle Vitória-ES`):**
   - O dataset *"Medical Appointment No-Shows"* (110.527 registros) é de **maio de 2016** (10 anos defasado), **não possui distância até a UBS nem especialidade** (logo a explicação SHAP *"distância > 6 km"* em B é impossível com essa base!), possui idades negativas (`Age = -1`), tem **confusão severa em `SMS_received`** (quem recebeu SMS faltou *mais*, porque o SMS era disparado para agendas longas) e sofre *data leakage* se o split não agrupar por `PatientId`.
3. **IMPOSSIBILIDADE METODOLÓGICA EM B (`AlyneIA`) E C (`Elo Gestante`):**
   - **SINASC, SIM e SINAN públicos do DATASUS são anonimizados e não possuem chave de linkage individual.** Não é possível "treinar modelo tabular individual cruzando SINASC + SIM/SINAN" com dados abertos. (Já o **SINAN-TB** funciona para ML real porque o desfecho `SITUA_ENCE` — cura/abandono — e as variáveis sociais como `POP_RUA` estão **na mesma tabela**!)
4. **DADOS DESATUALIZADOS EM C:**
   - **Mortalidade materna em GO = 69,7/100 mil NV (2019)** tem **7 anos**; **TB na PSR: cura 39,9% (2018) → 33% (2020)** tem **6 anos**. O dado oficial mais recente do MS para TB na PSR é ainda mais dramático e atual: **28,5% de cura e 41,9% de interrupção/abandono** (além do risco relativo consolidado de **54 vezes** maior adoecimento — este sim confirmado).
   - **Fila de cirurgias eletivas em GO = 50.029 (dez/2024)** é real (SES-GO), mas refere-se a **cirurgias eletivas** de quase 2 anos atrás; usar esse número para vender qualificação de *consultas ambulatoriais na APS* sem separar os denominadores gera cobrança imediata da banca.
5. **STATUS DE NORMAS REGULATÓRIAS (MUITO IMPORTANTE PARA A BANCA):**
   - **Resolução CFM nº 2.454/2026 (citada por B e C; OMITIDA por A):** **REAL E VIGENTE** (publicada em 11/02/2026, em vigor desde **26/08/2026**). Confirmado o **Art. 13** com 4 faixas de risco (*baixo, médio, alto, inaceitável*), registro obrigatório em prontuário, direito de recusa do paciente e exigência institucional de **Comissão de IA e Telemedicina** (acerto de C; omissão grave de A).
   - **PL 2.338/2023 (C):** **NÃO É LEI.** Aprovado no Senado em dez/2024 e remetido à Câmara em mar/2025, segue em tramitação em Comissão Especial em 2026. Citar apenas como horizonte regulatório, nunca como norma vigente.
   - **Decreto nº 12.560/2025 (B):** **REAL E VIGENTE** (23/07/2025 — institui RNDS e Plataformas SUS Digital como política de Estado, exige **RIPD** e padrões nacionais baseados em HL7 FHIR R4).
   - **Portaria GM/MS nº 3.493/2024 (B e C):** **REAL E VIGENTE** — Componente Qualidade tem exatamente **15 indicadores** (7 eSF/eAP + 6 eSB + 2 eMulti).
   - **Portaria SES-GO nº 2975/2025 (C):** **REAL** (10/09/2025 — contrapartida estadual de R$ 20 mil/mês, total R$ 120 mil jul–dez/2025, ao Fundo Municipal de Goiânia para eCR).
   - **Siaps / LEDI / Thrift / MIVDT (A e C):** **TODOS REAIS.** LEDI (*Layout e-SUS APS de Dados e Interface*) usa Apache Thrift/XML para envio de fichas como o MIVDT; porém **A acerta na ressalva crítica**: não existe API pública plug-and-play para leitura/escrita em tempo real no PEC durante piloto.
   - **Base legal LGPD no SUS (A vs. B/C):** B e C citam apenas **Art. 11, II, "f"** (tutela da saúde); A acerta ao apontar o *Guia da ANPD para o Poder Público* — na gestão pública do SUS, aplica-se também **Art. 11, II, "b"** (execução de políticas públicas), com contrato claro controlador (SMS/SES) vs. operador e RIPD obrigatório.
6. **DIVERGÊNCIAS E NÚMEROS A CONFERIR NA FONTE PRIMÁRIA ANTES DOS SLIDES:**
   - **Dengue GO:** 2024 teve **414 óbitos** no balanço consolidado da SES-GO (B), embora cortes posteriores/fontes jornalísticas citem 436–452 (C); em **2026**, A trouxe o dado fresco de **179.860 notificações (SE 1–46/2026)** (já superando 181 mil em balanços seguintes de 2026). A **Nota Informativa nº 10/2026 (MS)** alertando para El Niño moderado/forte em 2026/27 (C) é **REAL**.
   - **TB GO 2024:** 1.050 (A) vs. 1.053 (B) casos novos são ambos de boletins oficiais da SES-GO em datas de extração distintas — padronizar em 1 fonte com data.
   - **PSR CadÚnico:** 327.911 em dez/2024 (A, Ipea) vs. 365,8 mil em dez/2025 (C) são coerentes com a série crescente; **manter a ressalva de A** de que o CadÚnico é registro administrativo, não censo.
   - **eCR em Goiânia:** 4 equipes no PMS 2026–2029 (A) vs. 5 equipes em reportagem (C) — conferir CNES atual antes do slide.
   - **Números confirmados sem ressalva:** Vigitel 2024 (29,7% HAS; 12,9% DM), Censo UBS (97,6% PEP; 94,6% internet; 77,8% PCs nos consultórios), 1.536 UBS em GO, absenteísmo SES-GO (26% consultas; 34% exames) e SMS Goiânia (28%), 285,5 mil ACS, Rede Alyne (-25% geral / -50% mulheres negras), PMAE Portaria 3.492/2024 (R$ 2,4 bi anunciados em 2024, hoje sob o guarda-chuva *Agora Tem Especialistas*), TeleNordeste (96,5%–98,7% resolutividade em teleinterconsulta; 9,4% queda geral), SES-RS (403.942 na fila jul/2025; -26,6 mil), Polio 2024 (~90,3%–90,83% vs. meta 95%), Sífilis GO 2024 (10.148 adquirida; 3.304 gestantes; 514 congênita), Hanseníase 2024 (22.129 Brasil, 10,41/100 mil; 868 GO; 38 municípios hiperendêmicos), 275 eCR no Brasil (meta 600).
   - **Números frágeis/vagos (NÃO usar no slide sem checar PDF original):** *"30%–34% de reclassificação de GIF 2 em GO"* (B — há estudos sobre reclassificação em regionais específicas de GO, mas B não cita autor/ano/regional) e *"Aparecida de Goiânia: 61,5 casos de sífilis em gestantes por 1.000 NV"* (C — taxa altíssima, conferir diretamente no Boletim SES-GO/MS).

---

## 3. Convergências (Sinal Forte entre Portfólios) e Melhor Versão Fundida

Quatro conceitos surgiram independentemente em 2 ou 3 portfólios — sinal claro de alto encaixe com o desafio:

### Convergência 1 (3/3 — Trilha 1): Qualificação Auditável de Encaminhamentos APS → Especializada
*Fontes:* `Encaminha Seguro` (A) + `RegulaAPS` (B) + `Encaminha+` (C).
- **Melhor versão fundida (`RegulaSeguro APS`):**
  - De **A:** foco enxuto, *Protocolo Estadual de Regulação de Goiás (2024)*, exibição transparente *campo do caso ↔ requisito do protocolo*, campo sem evidência fica vazio, rejeição ao vivo de dado inventado e botão de justificativa médica para não atrasar urgências/exames indisponíveis.
  - De **B:** **Verificador Anti-Alucinação NLI/Cross-Encoder local na RTX 8GB** (trunfo BRACIS 2026) validando entailment frase-a-frase contra o protocolo, alinhamento com **PMAE / Agora Tem Especialistas (OCIs)**, **CFM 2.454/2026**, **Decreto 12.560/2025 (FHIR `ServiceRequest`)** e dupla via comercial (**SUS + Unimed Goiânia**).
  - De **C:** tela compacta do regulador (fila priorizada por completude/risco) e contexto de Goiás (só 25% das UBS compartilham dados com a especializada).
  - **O que cortar:** todo o módulo de predição de no-show/WhatsApp de C e o "classificador calibrado" sem dados de B.

### Convergência 2 (3/3 — Trilha 2): Continuidade do Cuidado em Tuberculose na População em Situação de Rua (SUS + SUAS)
*Fontes:* `Vínculo TB` (A) + `VínculoRua` (B) + `Rua Cuidada` (C).
- **Melhor versão fundida (`VínculoRua TB`):**
  - De **B:** princípio de design matador (**PWA offline-first na mão do Consultório na Rua/ACS — o paciente não precisa de celular nem CPF**) + **ML real treinado nos microdados públicos do SINAN-TB** com SHAP e auditoria de *fairness* (usado estritamente para alocar proteção social/TDO) + **Verificador NLI local** sobre o Manual de TB do MS (toxicidade RIPE).
  - De **A:** rigor clínico e ético impecável — linha do tempo que distingue *relato / confirmação / inferência*, **detecção ao vivo de contradição temporal entre relatos**, notificações sem mencionar TB, estado *"barreira ainda sem solução"* e sinalização de serviço desatualizado.
  - De **C:** dados locais fortes de Goiás (+121% PSR, 54x risco de TB, situação das eCR de Goiânia, **Portaria 2975/2025 SES-GO**, piloto Censo PSR 2026) e cartão/QR de continuidade controlado pela própria pessoa (sem CPF).
  - **O que cortar:** foto/embedding facial (risco ético mortal de C), "vagas de abrigo em tempo real" (ficção de C) e roteirização complexa de B.

### Convergência 3 (3/3 — Trilha 2): Vigilância Preditiva de Arboviroses (Dengue) com Equidade Territorial e Manejo Determinístico
*Fontes:* `Radar Equidade` (A) + `RadarTerritório` (B) + `Sentinela Arbo` (C).
- **Melhor versão fundida (`Sentinela Equidade GO`):**
  - De **A:** rigor anti-*data leakage* temporal, comparação obrigatória contra baseline sazonal, honestidade sobre escala municipal (sem fingir previsão por bairro sem dado real) e reserva de capacidade para áreas subnotificadas.
  - De **B:** cobertura dos **246 municípios de Goiás** (InfoDengue + Open-Meteo/INMET) cruzada com **IVS (IPEA) + capacidade instalada (CNES)** — colocando a vulnerabilidade no centro da alocação.
  - De **C:** **RAG auditado (NLI) sobre o Plano de Contingência de Arboviroses GO 2026–2027** + **árvore determinística (sem LLM)** do fluxograma clínico A/B/C/D do MS para a UBS.
  - **O que cortar:** hanseníase misturada (erro de B) e bot WhatsApp D3–D6 (inchaço de C).

### Convergência 4 (2/3 — Reservas Estratégicas)
- **Copiloto Documental SOAP/CIAP-2 Auditável (`Registro Certo` C + `EscribaSUS` B):** manter o foco financeiro nos 15 indicadores da Portaria 3.493/2024 + verificador NLI clicável frase-a-frase + classificação médio risco CFM 2.454/2026 + resumo simples ao paciente (cortando TTS e injeção no PEC).
- **Vigilância de Sífilis Congênita e Gestantes Vulneráveis (`Elo Gestante` C + `AlyneIA` B):** manter Protocolo SES-GO 2025 + proteção contra violência doméstica (sem citar sífilis no SMS/WhatsApp) + notificação anônima do parceiro + distância CNES/Kalunga (cortando chat autônomo de IA com gestante em crise e o falso linkage SINASC+SINAN).

---

## 4. Ranking Final (TOP 3 por Trilha) e Escopo Exato de MVP de 60h

### TRILHA 1 — Atenção Primária e Saúde Digital

| Pos. | Ideia | Origem | Nota Final | Papel na Estratégia |
|---|---|---|---:|---|
| **#1** | **RegulaSeguro APS** | Fusão A2 + B1 + C2 | **90/100** | **Aposta principal** (Imp 19 · MVP 18 · IA 14 · Impl 13 · Seg 14 · Esc 8 · Pitch 4) |
| **#2** | **Registro Certo Auditável** | Fusão C1 + B3 | **82/100** | **Plano B imediato** (se o kit focar em consulta/PEP/indicadores 3.493) |
| **#3** | **Retoma Crônicos APS** | Fusão A1 + B2* | **77/100** | **Plano C** (se o kit focar em crônicos/absenteísmo — sem Vitória 2016) |

#### Escopo Exato de MVP de 60h — TOP 1 Trilha 1: `RegulaSeguro APS`
- **Recorte fechado:** **3 especialidades de alta fila alinhadas ao PMAE/OCIs** (Cardiologia, Endocrinologia e Ortopedia), usando como corpus primário o **Protocolo Estadual de Regulação do Acesso Ambulatorial de Goiás (2024)** + **Protocolos de Encaminhamento MS/TelessaúdeRS** (com tag de jurisdição e versão).
- **Telas exatas (apenas 3):**
  1. **Tela da UBS (Médico/Enfermeiro):** campo de evolução clínica / resumo SOAP (ou seletor de casos sintéticos) + escolha da especialidade → painel lado a lado em tempo real: *(esq.)* texto original com trechos grifados; *(dir.)* checklist de critérios obrigatórios do protocolo (Presente / Ausente / *Red Flag* determinístico), **Selo NLI** por justificativa (Verde = entailment confirmado no protocolo; Amarelo = requer revisão; Vermelho = bloqueado/sem lastro), botão de *"Justificar divergência clínica"* (autonomia médica CFM 2.454/2026) e exportação em 1 clique (**Texto estruturado p/ copiar no PEC/SISREG + JSON HL7 FHIR R4 `ServiceRequest` + carimbo CFM 2.454**).
  2. **Tela da Regulação (Médico Regulador):** fila de 20 solicitações sintéticas ordenadas por prioridade (*Red Flag* determinístico + completude), comparação *"Antes vs. Depois do RegulaSeguro"* com clique direto na página/parágrafo citado do protocolo e botões Aprovar / Devolver / Sugerir Teleconsultoria.
  3. **Painel de Auditoria & Benchmark (para a banca de IA e Segurança):** log imutável de aprovações + tabela ao vivo do **mini-benchmark da equipe** (30 casos sintéticos + 15 casos "armadilha" com exames inventados ou fora do protocolo), comparando **Regras simples vs. LLM puro vs. RAG + Verificador NLI local** (taxa de alucinação bloqueada, completude, latência e custo/requisição).
- **Funcionalidade de IA demonstrada ao vivo (na apresentação de 8 min):**
  1. Inserir caso sintético incompleto em linguagem real de UBS (*"HAS descomp, dor precordial atípica, Cr 1,3, sem ECO"*) → extração JSON estruturada + RAG recupera critério exato do Protocolo GO/MS + NLI local valida cada frase com selo verde e aponta lacunas (ex.: falta ECG/estratificação antes do encaminhamento, ou manejo resolutivo na APS).
  2. **Teste adversário ao vivo (momento "uau" BRACIS):** injetar uma afirmação/exame inexistente ou pergunta fora do protocolo → a banca vê o **verificador NLI bloquear a afirmação em vermelho** e deixar o campo vazio (*"Sem evidência no texto / fora do protocolo — decisão médica soberana"*).
  3. Mostrar um caso com *red flag* urgente → a camada determinística sobrepõe prioridade **Vermelha** e permite encaminhar mesmo sem exame prévio (mostrando que o sistema nunca atrasa emergência).
- **Dados:** 100% sintéticos para pacientes (30 casos clínicos realistas + 15 casos armadilha redigidos pelo estudante de Medicina) + documentos públicos oficiais (Protocolo Estadual de Regulação GO 2024, Protocolos MS/TelessaúdeRS, CID-10/CIAP-2/SIGTAP e estatísticas agregadas SES-GO/Censo UBS). Zero PII.
- **Divisão de tarefas (60h):**
  - **Dev 1 (IA/Pesquisa — RTX local):** ingestão dos 3 protocolos (chunks com página/seção) + RAG híbrido (BM25 + embeddings) + **Verificador NLI/Cross-Encoder local na RTX 8GB** (ex.: `mDeBERTa-v3-base-mnli-xnli`) + execução do benchmark comparativo (30 + 15 casos) até H40.
  - **Dev 2 (Backend/Negócios):** FastAPI, pseudonimizador PII (regex BR), camada determinística de *red flags* (YAML), gerador de payload FHIR `ServiceRequest` + audit log, deploy (Railway/Docker + fallback localhost), modelagem de custos/CPSI/Unimed e resumo executivo de 1 página.
  - **Dev 3 (Frontend/UX-UI):** Next.js/Tailwind limpo padrão SUS Digital — as 3 telas com destaque clicável de evidência lado a lado, modo demo resiliente com cache/replay local, e edição do vídeo ≤ 2 min.
  - **Estudante de Medicina:** curadoria das regras de *red flag* e dos critérios obrigatórios das 3 especialidades nos protocolos de GO/MS, autoria e revisão dos 45 casos sintéticos (30 reais + 15 armadilhas), narrativa clínica do pitch e respostas clínicas na arguição.
- **Plano B se der errado:**
  - *Corte às H36 se atrasar:* fechar em **2 especialidades** (Cardiologia e Ortopedia) e simplificar a Tela 2 (Regulação) para visão estática pré-carregada com os 20 casos processados.
  - *Se o Wi-Fi ou API externa cair no palco:* chave `OFFLINE_DEMO_MODE=true` rodando LLM compacto local na RTX (ou replay cacheado dos 3 casos de palco) + NLI rodando 100% offline na RTX.
  - *Se a latência do pipeline passar de 8s:* streaming da extração + batch único de NLI em FP16/ONNX na GPU (latência alvo < 3s).

---

### TRILHA 2 — Saúde Pública e Populações em Situação de Vulnerabilidade

| Pos. | Ideia | Origem | Nota Final | Papel na Estratégia |
|---|---|---|---:|---|
| **#1** | **VínculoRua TB** | Fusão B4 + A4 + C4 | **89/100** | **Aposta principal** (Imp 19 · MVP 17 · IA 14 · Impl 12 · Seg 14 · Esc 8 · Pitch 5) |
| **#2** | **Sentinela Equidade GO** | Fusão C5 + B6 + A5 | **87/100** | **Plano B imediato** (menor risco técnico; ativar se o kit for vigilância/dengue/clima) |
| **#3** | **Elo Materno GO** | Fusão C6 + B5* | **81/100** | **Plano C** (se o kit for materno-infantil/sífilis/quilombolas — sem bot autônomo) |

#### Escopo Exato de MVP de 60h — TOP 1 Trilha 2: `VínculoRua TB`
- **Recorte fechado:** **Tuberculose na População em Situação de Rua (PSR) e extrema vulnerabilidade em Goiânia**, operado por equipes de **Consultório na Rua (eCR)** e enfermeiros da APS/vigilância — **zero exigência de smartphone, internet contínua ou CPF do paciente**.
- **Telas exatas (apenas 3):**
  1. **PWA Campo Offline-First (Celular/Tablet da eCR):** cadastro mínimo sem CPF (nome social/apelido + código/QR imprimível controlado pelo usuário + região ampla de encontro, sem rastreamento policial e **sem biometria facial**) → registro rápido de abordagem por **texto ou áudio pós-visita** (funciona em **modo avião** via IndexedDB e sincroniza ao reconectar) → registra TDO, extrai barreiras sociais e exibe alertas determinísticos de toxicidade RIPE.
  2. **Painel de Vínculo e Linha do Tempo (Enfermeiro/eCR):** carteira de 30 trajetórias sintéticas ranqueadas por **Prioridade de Suporte Social** (modelo **LightGBM + SHAP** treinado nos microdados **reais do SINAN-TB**) → ao abrir um caso: linha do tempo separando **Fato confirmado / Relato / Inferência**, destaque automático de **contradição entre relatos**, orientação verificada por **RAG + NLI** do *Manual de Recomendações para o Controle da TB (MS)* e gerador de **Plano Intersetorial SUS+SUAS** (encaminhamento pronto para CRAS/Centro POP/benefício alimentar com data da última verificação do serviço e status *"barreira ainda sem solução"*).
  3. **Painel de Equidade, Ética e Avaliação (Gestor + Banca):** métricas reais de validação no SINAN-TB (ROC-AUC, *Precision@Top-20%*), **auditoria de fairness (Fairlearn)** por raça/cor e sexo provando ausência de discriminação, e benchmark do verificador NLI + detecção de contradições em 20 trajetórias difíceis.
- **Funcionalidade de IA demonstrada ao vivo (na apresentação de 8 min):**
  1. Mostrar o ranking real calibrado no **SINAN-TB** com explicação SHAP em português (*"sem TDO estruturado + reingresso pós-interrupção + uso de álcool → alta prioridade para oferta de TDO assistido + auxílio-alimentação"*) e o painel de *fairness*.
  2. **Modo avião ao vivo no PWA:** registrar um relato pós-abordagem (*"Seu João encontrado perto do Centro POP, tomou dose hoje, queixou de olho amarelado e perdeu o contato porque mudou de abrigo"*) → ao reconectar, o sistema estrutura a ficha de TDO, dispara **alerta determinístico vermelho de icterícia/hepatotoxicidade RIPE** com trecho verificado por **NLI** do Manual do MS, e **sinaliza contradição** com um relato anterior (ex.: data divergente de última dose).
  3. Gerar o encaminhamento intersetorial SUS+SUAS (sem expor diagnóstico de TB na via social externa!) e mostrar o selo de serviço desatualizado exigindo confirmação telefônica.
- **Dados:** **microdados públicos reais do SINAN-TB (OpenDataSUS/DATASUS)** — recorte Brasil + Goiás, usando CSV/Parquet direto (evitando que o `PySUS` quebre por FTP/DBC no Windows!) + *Manual de Recomendações para o Controle da Tuberculose (MS)* + catálogo curado de 10–15 equipamentos reais de Goiânia (CNES/CadSUAS: Centros POP, CRAS, eCR, UBS) + 30 trajetórias sintéticas revisadas pelo estudante de Medicina.
- **Divisão de tarefas (60h):**
  - **Dev 1 (IA/ML — RTX local):** limpeza do SINAN-TB real (tratando explicitamente `"9 - Ignorado"` como sinal de vulnerabilidade/sub-registro), treino LightGBM + calibração + SHAP + **Fairlearn** + **Verificador NLI local** sobre o Manual de TB + benchmark de contradições.
  - **Dev 2 (Backend/Negócios):** FastAPI, pipeline de extração de eventos/barreiras/contradições + motor determinístico de toxicidade RIPE (YAML) + RAG do Manual TB e catálogo SUS-SUAS + PII Guard + deploy/fallback local + plano de sustentabilidade (Programa Brasil Saudável + Portaria 2975/2025 SES-GO + custo evitado de TB-MDR) e resumo executivo.
  - **Dev 3 (Frontend/UX-UI):** PWA mobile-first com **IndexedDB + fila de sync offline real** (testada desligando a rede!), painel da linha do tempo com selos de evidência/contradição, cartão QR sem CPF e vídeo ≤ 2 min.
  - **Estudante de Medicina:** seleção das variáveis clínicas do SINAN-TB, matriz determinística de efeitos adversos menores vs. maiores do esquema RIPE, protocolos reais de TDO/eCR, criação das 30 trajetórias (com contradições propositais) e condução da narrativa de saúde pública.
- **Plano B se der errado:**
  - *Corte às H36 se atrasar:* manter entrada por **texto** no PWA (cortar áudio/Whisper ao vivo para eliminar risco de microfone e economizar 8h) e manter o diretório SUAS fixo em 8 serviços curados de Goiânia.
  - *Se o download/limpeza do SINAN-TB travar nas primeiras 6h:* usar imediatamente recorte CSV já disponível no OpenDataSUS (ou base tabulada oficial + gerador fiel às distribuições reais declarando explicitamente como sintético — jamais mentir que treinou no SINAN real se não treinou!).
  - *Se o kit das 20h vier voltado a vigilância epidemiológica/clima:* acionar o **TOP 2 (`Sentinela Equidade GO`)** imediatamente na hora 1.

---

## 5. Estratégia de Adaptação Rápida Pós-20h

A arquitetura comum (**PII Guard + Red Flags YAML + Extração JSON + RAG Híbrido + Verificador NLI BRACIS + Tela Revisão Lado a Lado + Audit Log + PWA Offline**) permite pivotar o TOP 1 em **menos de 2 horas** se o kit revelado às 20h mudar o tema:

| Tema revelado às 20h | Base a reaproveitar | O que trocar (em ~1–2h) | O que fica 100% intacto |
|---|---|---|---|
| **Saúde Mental** | `RegulaSeguro` (T1) ou `VínculoRua` (T2) | Corpus → protocolos RAPS (APS ↔ CAPS / CAPS AD); *Red Flags* determinísticos → ideação suicida ativa, psicose aguda, abstinência grave; plano intersetorial → CAPS + Residência Terapêutica/CRAS. | Extração estruturada, NLI anti-alucinação, autonomia médica CFM 2.454, linha do tempo sem estigma e audit log. |
| **Idosos** | `RegulaSeguro` (T1) ou `VínculoRua` (T2) | Corpus → Caderneta da Pessoa Idosa, critérios de **Beers** (polifarmácia) e escala **IVCF-20**; indicador C6 da Portaria 3.493; *Red Flags* → quedas recorrentes, delirium, interação medicamentosa grave, idoso morando só sem rede. | Mesmo motor RAG+NLI, revisão lado a lado, exportação estruturada e PWA offline para visita domiciliar do ACS. |
| **Indígenas** | `VínculoRua` (T2) | **Trunfo local de Goiás:** 95,5% dos 19,5 mil indígenas em GO vivem em **área urbana** (4.028 em Goiânia)! Trocar protocolo TB por linha de cuidado indígena urbana / DSEI–CASAI–UBS + guia de acolhimento intercultural e tradução em linguagem simples + cadastro sem endereço fixo. | PWA offline na mão da equipe, identificador sem burocracia, RAG+NLI sobre protocolos oficiais, zero biometria, governança LGPD. |
| **Vacinação** | `RegulaSeguro` (T1) | Trocar protocolos de regulação pela **Instrução Normativa do Calendário Nacional de Vacinação 2026** + regras determinísticas de doses/intervalos mínimos; **não prometer OCR mágico de rabisco** — focar em reconciliação assistida de histórico + busca ativa priorizada de atraso vacinal com abstenção explícita. | Motor de regras YAML, tela de conferência lado a lado com evidência, registro de pendências e audit log. |
| **Saúde Bucal** | `RegulaSeguro` (T1) | Trocar protocolos médicos pelos **Protocolos de Encaminhamento APS → CEO (Centro de Especialidades Odontológicas)** e incluir os **6 indicadores de eSB** da Portaria 3.493/2024 (exodontias, TRA, tratamento concluído); *Red Flags* → celulite facial, lesão suspeita de câncer bucal >15 dias. | Exatamente a mesma arquitetura, 3 telas, NLI local, visão do regulador e modelo de negócio (SMS + planos odontológicos/Unimed). |
| **Materno-Infantil** | `VínculoRua` (T2) ou `RegulaSeguro` (T1) | Corpus → *Protocolo SES-GO Sífilis na Gestação 2025* + *Manual de Gestação de Alto Risco (MS)* + Rede Nascer/Rede Alyne; *Red Flags* determinísticos de pré-eclâmpsia/HELLP e VDRL sem penicilina; distância real até maternidade CNES; **nunca** deixar LLM responder livremente à gestante. | Painel de priorização da eSF, PWA offline para ACS rural/quilombola (Kalunga), RAG+NLI para o profissional, notificação discreta (proteção contra violência). |
| **Crônicos (HAS/DM)** | `RegulaSeguro` (T1) | Trocar foco para **estratificação de risco cardiovascular + encaminhamento de descompensados/lesão de órgão-alvo** + checklist determinístico dos indicadores HAS/DM da Portaria 3.493/2024 (PA semestral, HbA1c, exame dos pés) + extração de barreiras de adesão. | Mesma tela lado a lado, RAG+NLI sobre PCDT HAS/DM, exportação PEC/FHIR e dupla via SUS + Unimed Goiânia. |

**Regra de ouro das 20h00–21h30:** ler o kit procurando (1) se há **dataset fornecido pelo evento** (se sim, ele manda no recorte!), (2) qual **usuário** é exigido e (3) quais **critérios mínimos** eliminatórios constam. Nunca forçar a ideia favorita contra o enunciado.

---

## 6. As 10 Perguntas Mais Difíceis da Banca (com Melhor Resposta Curta)

### TOP 1 Trilha 1 — `RegulaSeguro APS`

1. **[Médico de Família] "Eu tenho 15 minutos por consulta no SUS. Isso não vai só aumentar meu tempo clicando em tela?"**
   - *Resposta:* O médico já gasta minutos redigindo a guia no PEC/SISREG e perde semanas quando ela volta devolvida. O RegulaSeguro lê a própria nota da consulta e pré-preenche a guia verificada em menos de 5 segundos, exigindo um único clique de revisão — reduzindo retrabalho, não adicionando formulário.
2. **[Médico de Família] "E se o paciente precisar de encaminhamento urgente, mas o exame exigido pelo protocolo demora 6 meses no meu município?"**
   - *Resposta:* O sistema **nunca bloqueia** o encaminhamento. Sinais de alarme disparam prioridade vermelha determinística e qualquer pendência tem o botão *"Justificar indisponibilidade local / critério clínico"*, preservando 100% a soberania médica prevista na Resolução CFM 2.454/2026.
3. **[Especialista em IA] "Como isso não é só um wrapper de ChatGPT com RAG? Como provam que não alucina?"**
   - *Resposta:* Em vez de confiar no LLM ou em *LLM-as-judge*, acoplamos um **verificador NLI/cross-encoder offline rodando na GPU local** — derivado da nossa pesquisa no Desafio BRACIS 2026 — que checa entailment frase-a-frase contra o trecho exato do protocolo e bloqueia sem lastro. E mostramos na tela o benchmark comparando regras vs. LLM puro vs. RAG+NLI nos 15 casos armadilha.
4. **[Gestor SUS] "O PEC e-SUS APS e o SISREG não têm API aberta para vocês gravarem direto. Como isso entra na UBS amanhã?"**
   - *Resposta:* Exatamente por conhecermos essa restrição (e a transição SISAB→Siaps/LEDI), desenhamos em duas fases: na Fase 1, roda no navegador como copiloto lateral com cópia estruturada pronta para colar no PEC/SISREG sem alterar o sistema legado; na Fase 2, o payload já nasce em **HL7 FHIR R4 (`ServiceRequest`)** alinhado ao Decreto 12.560/2025 para integração oficial autorizada pela secretaria.
5. **[Gestor SUS] "O protocolo de Goiás diverge do protocolo do meu município ou do TelessaúdeRS. Quem atualiza isso?"**
   - *Resposta:* Cada documento no índice carrega metadados de **jurisdição, vigência e versão**. O município ou a SES seleciona o protocolo vigente da sua rede no painel administrativo, e a manutenção/curadoria de protocolos faz parte do contrato contínuo — nunca fica engessada no peso do modelo.
6. **[Jurídico / Segurança] "Vocês mandam dados clínicos de pacientes do SUS para APIs americanas de LLM? Isso viola a LGPD!"**
   - *Resposta:* No hackathon usamos exclusivamente casos sintéticos. Na arquitetura real, há um **pseudonimizador PII local** antes de qualquer API sob DPA sem retenção/treino, com opção de rodar o pipeline inteiro **on-premise** em servidor estadual/municipal (já rodamos o NLI localmente em 8 GB de VRAM), amparado nos arts. 11, II, "b" e "f" da LGPD e precedido de RIPD (Decreto 12.560/2025).
7. **[Regulatório / Médico] "Isso se enquadra como SaMD na ANVISA e Alto Risco na Resolução CFM 2.454/2026?"**
   - *Resposta:* Aqui apresentamos explicitamente um **protótipo não validado clinicamente**. Em produção, por apoiar priorização/qualificação de encaminhamentos com supervisão humana ativa e sem decisão autônoma, exige governança sob a CFM 2.454/2026 (registro no prontuário, comissão de IA, auditoria) e avaliação formal de enquadramento e validação clínica na ANVISA (RDC 657/2022) antes de uso assistencial.
8. **[Investidor / Healthtech] "Vender para prefeitura via licitação leva 2 anos. Como vocês sobrevivem e escalam?"**
   - *Resposta:* Temos **dupla via de receita**: no curto prazo, venda B2B rápida para operadoras com APS própria (como a **Unimed Goiânia**), onde reduzir encaminhamentos evitáveis e exames repetidos gera ROI direto em sinistralidade; no setor público, entrada ágil via **CPSI (Marco Legal das Startups)** com recursos federais já carimbados do **SUS Digital** e do **PMAE/Agora Tem Especialistas**.
9. **[Gestor SUS] "Qualificar encaminhamento não cria vaga de especialista — como vocês provam que isso reduz fila?"**
   - *Resposta:* Não prometemos criar oferta onde não há médico. Nosso KPI imediato e mensurável é **redução de devoluções por incompletude, tempo de regulação e retenção resolutiva na APS** (evidenciada em programas como RegulaSUS/TeleNordeste); impacto na espera total é hipótese validada no piloto regional.
10. **[Especialista em IA] "Se um prontuário malicioso ou um PDF corrompido tiver prompt injection, o sistema sugere conduta errada?"**
    - *Resposta:* Tratamos todo texto recuperado estritamente como **dado delimitado**, com extração tipada via JSON Schema, camada de *red flags* 100% determinística fora do LLM e barreira final do verificador NLI: qualquer instrução sem lastro literal no protocolo oficial aprovado é descartada.

---

### TOP 1 Trilha 2 — `VínculoRua TB`

1. **[Gestor SUS / Direitos Humanos] "Criar um 'score de risco de abandono' para pessoas em situação de rua não vai estigmatizar e gerar discriminação racial/social?"**
    - *Resposta:* Essa é a nossa regra ética número 1: o escore **jamais nega serviço ou rotula o cidadão** — ele dispara **mais proteção social** (TDO assistido, cesta básica, vínculo com CRAS/Centro POP). Além disso, rodamos auditoria explícita de *fairness* por raça/cor e sexo no painel para detectar e corrigir vieses do SINAN.
2. **[Médico de Família / CnR] "O paciente na rua não tem celular, não tem CPF e muda de praça toda semana. Como o sistema não morre no dia 1?"**
    - *Resposta:* Por isso **o paciente não usa app nenhum**: o PWA offline roda no celular/tablet da equipe de Consultório na Rua e ACS. O cadastro aceita nome social/apelido e gera um cartão/QR simples controlado pela própria pessoa, sem exigir CPF nem endereço fixo, preservando a continuidade entre equipes.
3. **[Especialista em IA] "O SINAN-TB real é cheio de subnotificação e campos '9 - Ignorado'. Seu modelo LightGBM não aprendeu lixo?"**
    - *Resposta:* Na saúde pública, o dado faltante não é aleatório: ausência de registro de TDO ou de acompanhamento frequentemente sinaliza justamente **fragilidade de vínculo**. Tratamos *missingness* explicitamente como categoria informativa, avaliamos com validação temporal/estratificada e apresentamos *Precision@Top-K* com total transparência sobre as limitações do SINAN.
4. **[Gestor SUS] "Identificar que o paciente parou o remédio por fome ou falta de ônibus é fácil — o que adianta se o CRAS não tem vaga ou cesta?"**
    - *Resposta:* O sistema não finge criar recursos inexistentes: ele transforma o relato em **encaminhamento estruturado com responsável nomeado na rede SUS+SUAS**, sinaliza quando a informação do serviço está desatualizada e registra explicitamente o estado **"barreira sem solução disponível"** — gerando evidência auditável para o gestor cobrar intersetorialidade e orçamento.
5. **[Jurídico / LGPD] "Se um tablet do Consultório na Rua for roubado em campo, vocês vazaram localização e diagnóstico de TB/HIV de pessoas vulneráveis?"**
    - *Resposta:* Aplicamos quatro travas: (1) armazenamento offline criptografado com autenticação por sessão e limpeza após sincronização; (2) localização registrada apenas como **região/ponto de referência amplo**, nunca rastreamento individual nem integração com segurança pública; (3) zero foto/biometria facial; (4) encaminhamentos externos ao SUAS **nunca** mencionam diagnóstico de TB ou HIV.
6. **[Médico de Família] "E se o agente registrar uma reação adversa grave da medicação RIPE e a IA minimizar?"**
    - *Resposta:* Reações graves do esquema RIPE (como icterícia/hepatotoxicidade, sangramento, alteração visual) passam por uma **camada determinística de alta sensibilidade** que aciona alerta vermelho imediato para avaliação médica, acompanhado do trecho exato do *Manual de TB do MS* checado pelo nosso verificador NLI — sem nunca deixar o LLM improvisar conduta.
7. **[Gestor SUS] "Goiânia tem apenas 4–5 equipes de Consultório na Rua sucateadas. Quem vai operar e quem paga por isso?"**
    - *Resposta:* A ferramenta foi desenhada para **multiplicar o alcance das equipes existentes** (reduzindo retrabalho entre eCR, UBS e vigilância) e se financia por linhas públicas já ativas: contrapartida estadual de Goiás (**Portaria SES-GO 2975/2025**), **Programa Brasil Saudável** (foco federal em doenças socialmente determinadas), **SUS Digital** e CPSI — lembrando que evitar poucos casos de TB multirresistente já paga anos de operação.
8. **[Investidor / Healthtech] "Com 275–600 equipes de Consultório na Rua no país todo, esse mercado não é minúsculo demais?"**
    - *Resposta:* O Consultório na Rua é o **caso mais extremo de validação** (41,9% de abandono), mas o mesmo motor de continuidade longitudinal offline + proteção social escala imediatamente para **todas as 53+ mil eSF e programas de vigilância** em doenças crônicas de longa duração com alta perda de vínculo: TB geral, hanseníase, HIV/TARV, sífilis gestacional e CAPS AD.
9. **[Especialista em IA] "Por que vocês precisam de LLM além do LightGBM? Não bastava um formulário fixo no PWA?"**
    - *Resposta:* Em campo, a equipe registra narrativas rápidas cheias de fatores sociais implícitos e versões conflitantes entre atendimentos (*"disse que mudou de abrigo e parou há 1 semana"* vs. visita anterior). O LLM estruturado + verificador NLI extrai barreiras, **detecta contradições na linha do tempo** e vincula orientações verificadas do Manual do MS sem obrigar o profissional a navegar 40 checkboxes na rua.
10. **[Gestor SUS] "Isso substitui o SINAN ou o e-SUS Território? Vai gerar dupla digitação?"**
    - *Resposta:* Não substitui nenhum dos dois: opera como camada de coordenação de vínculo entre visitas (o que nem o SINAN nem o e-SUS Território fazem entre SUS e SUAS) e gera resumo estruturado pronto para exportação/compatibilização com o boletim de acompanhamento de TB e a ficha do e-SUS, evitando redigitar relatórios intersetoriais do zero.
