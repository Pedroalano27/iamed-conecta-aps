# 22 — Avaliação cética dos portfólios (agente C — Claude)

> Base: `02_prompt_avaliacao.md`, `00_briefing.md`, `10_ideias_codex.md` (A), `11_ideias_gemini.md` (B), `12_ideias_claude.md` (C, meu, avaliado com autocrítica).
> Data: 02/12/2026. Fatos checados com busca web (fontes ao final).
> Observação: o `02_prompt_avaliacao.md` pede para não criar arquivos, mas o usuário pediu explicitamente este arquivo. Prevaleceu o pedido do usuário.

**Postura do jurado.** As notas que os próprios agentes deram às suas ideias (84–93) estão infladas. Nenhuma ideia ainda está aderente ao kit, que só sai às 20h, e todas foram pontuadas como se a execução fosse perfeita. Nesta avaliação, uma nota de 80 significa "forte candidata, se executada com o escopo cortado". Penalizo três coisas:

- escopo irreal para 60h;
- IA usada como enfeite;
- número sem fonte primária.

---

## 1. Avaliação ideia a ideia

Critérios: Imp = impacto (20), MVP (20), IA (15), Viab = viabilidade (15), Seg = segurança (15), Esc = escalabilidade (10), Pit = pitch (5).

### 1.1 Portfólio A — Codex

| Ideia | Imp | MVP | IA | Viab | Seg | Esc | Pit | **Total** | Decisão |
|---|---|---|---|---|---|---|---|---|---|
| T1 Retoma APS | 17 | 16 | 10 | 13 | 13 | 7 | 3 | **79** | Fundir (com ACS Voz/FaltaZero) |
| T1 Encaminha Seguro | 18 | 17 | 13 | 12 | 13 | 8 | 4 | **85** | **Manter como núcleo da fusão T1** |
| T1 Vacina Legível | 15 | 12 | 12 | 10 | 11 | 7 | 3 | **70** | Descartar (reserva só se o kit for vacinação) |
| T2 Vínculo TB | 18 | 16 | 12 | 12 | 14 | 7 | 4 | **83** | **Manter como núcleo da fusão T2** |
| T2 Radar Equidade | 16 | 16 | 11 | 12 | 13 | 8 | 3 | **79** | Fundir (com Sentinela Arbo) |
| T2 Ponte Rua | 16 | 14 | 11 | 10 | 13 | 6 | 3 | **73** | Fundir como módulo "navegador" da T2 |

**Retoma APS**
- Ponto forte: é a ideia mais honesta do lote sobre a rotina real. Ela distingue "informação não encontrada" de "cuidado não realizado" e foge da armadilha do "risco de abandono".
- Falha grave: a IA agrega pouco. Extrair "o ônibus deixou de passar" de 5 categorias de barreira é quase um classificador de palavras-chave, e o próprio texto admite que precisa comparar com keyword. Isso resulta em 10/15 em IA. Também cria a "segunda lista", risco que o próprio autor aponta.

**Encaminha Seguro**
- Ponto forte: o desenho de segurança é o melhor dos três portfólios. Cada campo mostra a evidência no caso e a exigência no protocolo; um campo sem evidência fica vazio; um exame inexistente é rejeitado ao vivo. Usa o Protocolo Estadual de Regulação de Goiás, o que a banca da SES vai valorizar.
- Falha grave: a demo é "certinha" demais e corre o risco de parecer formulário com LLM. Falta um momento-uau, como o verificador NLI do Gemini. O custo de R$ 80–200/UBS/mês não tem memória de cálculo.

**Vacina Legível**
- Ponto forte: a IA multimodal é genuinamente necessária, e o dado de pólio (90,3% contra meta de 95%) é citado com cautela.
- Falha grave: não dá para fabricar em 60h cadernetas sintéticas manuscritas que sejam realistas. A demo vai funcionar só nas imagens preparadas, como o próprio texto admite. Uma leitura errada de vacina ou dose pode levar a revacinação desnecessária ou a perder uma dose. O impacto também é indireto, porque a ilegibilidade não é a causa da baixa cobertura.

**Vínculo TB**
- Ponto forte: recusa explicitamente prever "quem vai abandonar" e proíbe rótulos punitivos (raça, situação de rua, substâncias). Para Segurança, essa é a melhor postura da trilha 2.
- Falha grave: falta impacto visual. Linha do tempo com tarefas é um CRM. Sem voz ou outro elemento de campo, a banca de IA vai perguntar "onde está a IA?". Os 17,3% de interrupção vêm do boletim estadual e não consegui conferir; o texto cita a fonte, mas é preciso abrir o PDF.

**Radar Equidade**
- Ponto forte: tem o rigor metodológico certo. Faz backtest sem vazamento temporal, compara com uma baseline sazonal e diz que "otimização não precisa ser chamada de IA".
- Falha grave: o InfoDengue já existe, e um forecast municipal em três municípios não traz nada de novo. O usuário (vigilância) fica longe de "vulnerabilidade", e o critério de equidade é declarado mas não operacionalizado.

**Ponte Rua**
- Ponto forte: é realista sobre o diretório. CNES e CadSUAS não garantem vaga.
- Falha grave: a parte que dá valor (curadoria do diretório) é trabalho humano, e a IA vira busca com reescrita simples. A escalabilidade é fraca, porque cada município precisa curar o próprio diretório.

### 1.2 Portfólio B — Gemini

| Ideia | Imp | MVP | IA | Viab | Seg | Esc | Pit | **Total** | Decisão |
|---|---|---|---|---|---|---|---|---|---|
| T1 RegulaAPS | 18 | 15 | 14 | 12 | 13 | 9 | 4 | **85** | **Fundir com Encaminha Seguro** (trazer o verificador NLI e o teste adversário) |
| T1 FaltaZero APS | 16 | 14 | 11 | 11 | 10 | 8 | 3 | **73** | Descartar como produto; reaproveitar só o "áudio → barreira" |
| T1 EscribaSUS Auditável | 15 | 16 | 13 | 11 | 12 | 8 | 4 | **79** | Fundir com Registro Certo (plano B da T1) |
| T2 VínculoRua | 18 | 13 | 12 | 11 | 11 | 7 | 4 | **76** | Fundir com Vínculo TB, cortando ML e rota |
| T2 AlyneIA | 19 | 12 | 12 | 9 | 9 | 8 | 4 | **73** | Fundir com Elo Gestante, sem triagem obstétrica direta à gestante |
| T2 RadarTerritório | 16 | 12 | 11 | 11 | 10 | 8 | 3 | **71** | Fundir com Sentinela Arbo; tirar hanseníase |

**RegulaAPS**
- Ponto forte: põe o diferencial da equipe (verificador NLI offline da experiência BRACIS/JusBrasil) no centro e o torna visível com o selo verde e o teste adversário ao vivo. Isso agrada a banca de IA e a de assistência.
- Falha grave: o escopo é irreal. Em 60h, ele junta RAG híbrido, NLI, classificador de prioridade calibrado, score de qualificação, gerador FHIR, duas visões, painel de impacto na fila e visualizador grifado. Além disso:
  - O "classificador de prioridade Vermelho/Amarelo/Verde" é decisão de regulação, ou seja, risco clínico alto. Sem rótulo real, a "probabilidade calibrada" não tem como ser calibrada.
  - Vários números não foram verificáveis (detalhe na seção 2).

**FaltaZero APS**
- Ponto forte: entender áudio coloquial de idoso é um uso legítimo de ASR + LLM.
- Falha grave: um bot que recebe "dor na nuca, pressão subiu" vira triagem de urgência hipertensiva feita direto com o paciente, e a responsabilidade clínica fica difusa. Outros problemas:
  - O modelo de no-show é treinado no dataset do Kaggle de Vitória-ES (2016, um município, com contexto de agendamento diferente da APS goiana). O SHAP sobre esse dado vende uma precisão que não existe.
  - "Overbooking" é eticamente explosivo diante de uma banca SUS.
  - A SES-GO já confirma por WhatsApp.

**EscribaSUS Auditável**
- Ponto forte: o "mapa de fidelidade por cor", com injeção de erro ao vivo, é a demo mais visual de todo o lote.
- Falha grave: a categoria está saturada (há escribas comerciais) e o impacto no paciente é indireto. Também acumula promessas demais: CIAP-2 + CID-10 + SIGTAP + RENAME + Cartão com TTS + pictogramas + FHIR.

**VínculoRua**
- Ponto forte: inverte bem a premissa. A IA fica na mão da equipe de Consultório na Rua, não exige celular do paciente e funciona offline.
- Falha grave: tem erro metodológico. O SINAN-TB tem o desfecho do encerramento, não a série semanal de doses. Por isso não dá para treinar "risco de abandono nas próximas 4 semanas" com ele. O que dá é um modelo de desfecho final, com variáveis que muitas vezes são preenchidas no próprio encerramento, o que gera vazamento. Além disso:
  - "Rota otimizada dos pontos de cena" e mapa de calor de pessoas em situação de rua são vigilância de população estigmatizada. A banca de ética ataca.
  - O escopo é o maior do lote: ML + Fairlearn + PWA offline real + Whisper + RAG + NLI + roteirização + mapa.

**AlyneIA**
- Ponto forte: é o maior impacto potencial e tem alinhamento político (Rede Alyne).
- Falha grave: é triagem de pré-eclâmpsia ou HELLP por áudio de WhatsApp com a gestante. Mesmo com camada determinística, um falso negativo ou um atraso pode matar, e essa é exatamente a ideia que a banca médica derruba. Também há dois problemas de dados e fonte:
  - "LightGBM calibrado sobre SINASC/SIM" é impossível em nível individual, porque o SINASC não liga com o pré-natal longitudinal.
  - "Templates clínicos aprovados pelo Ministério da Saúde" não existem com esse nome; é uma afirmação inventada.

**RadarTerritório**
- Ponto forte: usa dados 100% públicos e reais (InfoDengue, Open-Meteo).
- Falha grave: são dois produtos (forecast estadual + app de hanseníase em campo). E faz uma afirmação regulatória errada: "zero PII → isenção de risco LGPD e isenção de registro SaMD". O módulo de triagem de campo é apoio clínico e não está isento. "38 municípios hiperendêmicos" e "30–34% de reclassificação de GIF 2" não foram confirmados.

### 1.3 Portfólio C — Claude (autocrítica)

| Ideia | Nota que eu dei | Nota de jurado | Principal erro meu |
|---|---|---|---|
| T1-A Registro Certo | 87 | **79** | Superestimei o impacto. "Risco médio na CFM" é interpretação minha, não classificação oficial. |
| T1-B Encaminha+ | 89 | **80** | Juntei dois produtos (qualificação + no-show). O absenteísmo citado (26/34%) é da rede estadual, não da APS. O modelo de no-show sobre o Kaggle de Vitória 2016 é fraco. |
| T1-C ACS Voz | 84 | **76** | Sobrepõe-se ao e-SUS Território. Os "150 mil dispositivos" não foram verificados. |
| T2-A Rua Cuidada | 88 | **74** | Matching por foto/biometria de pessoas em situação de rua é tóxico eticamente, mesmo com opt-in. Escopo de três produtos. Usei "abandono de 43%" de um estudo do RJ como se fosse geral. |
| T2-B Sentinela Arbo | 90 | **80** | Usei "436 a 452 óbitos" para 2024, mas a SES-GO confirmou 414 (23/12/2024) e 426 (jan/2025). A IA é clássica e o InfoDengue já existe. |
| T2-C Elo Gestante | 86 | **77** | Score tabular "treinado em SINASC + Sinan agregados" tem o mesmo problema da AlyneIA. Isso não é treino individual. |

**Acertos meus a manter:**
- manejo da dengue A/B/C/D por árvore determinística, não por LLM;
- mensagens que nunca citam "sífilis" ou "TB";
- "risco serve para apoiar, nunca para despriorizar";
- tabela de dados com URL;
- verificação de que a Resolução CFM 2.454/2026 existe (existe; ver seção 2).

---

## 2. Verificação de fatos

Legenda: ✅ confirmado · ⚠️ impreciso, desatualizado ou dependente de data · ❌ errado ou sem base · ❓ não verificável na busca (não usar no slide sem abrir a fonte primária).

| Afirmação | Quem | Status | Comentário |
|---|---|---|---|
| Resolução CFM nº 2.454/2026 sobre IA na medicina | B, C | ✅ | É de 11/02/2026, publicada no DOU em 27/02/2026, com retificação em 05/03. A vigência é de cerca de 180 dias (fontes citam 26/08/2026), então **já está em vigor no evento**. Prevê direito de recusa do paciente, decisão final do médico e auditoria. Gemini exagera quando diz "estritamente consultiva": a resolução trata de apoio com autonomia médica. |
| Decreto nº 12.560/2025 (RNDS / HL7 FHIR R4) | B | ⚠️ | O decreto existe (23/07/2025, RNDS e Plataformas SUS Digital), mas **não "institui o FHIR R4"**. O padrão FHIR vem da documentação técnica da RNDS/MS. Citar o decreto como base da RNDS e o FHIR como padrão técnico da RNDS. |
| Portaria GM/MS 3.493/2024 (novo cofinanciamento da APS) | B, C | ⚠️ | Existe (10/04/2024), com componentes fixo, vínculo e qualidade. Foi **alterada pela Portaria GM/MS 10.994, de 13/05/2026** (implementação de "Vínculo e Qualidade") e por outras em 2025. Nenhum portfólio cita a atualização de 2026; checar se os indicadores e números citados (por exemplo, "15 indicadores") continuam valendo. |
| PMAE, R$ 2,4 bi em 2025, Portaria 3.492/2024, OCIs | B | ✅/⚠️ | Valor e portaria confirmados. O programa foi reestruturado como "Agora Tem Especialistas" (Portaria GM/MS 7.273/2025). No slide, usar o nome atual. |
| ANVISA RDC 657/2022 (SaMD) | A, B | ✅ | Correto. Mas a afirmação do Gemini de que o software epidemiológico seria "isento de SaMD" e de "risco LGPD" ❌ é uma inferência indevida. O módulo de triagem não é isento, e dados agregados com contagens pequenas ainda podem reidentificar. |
| LGPD art. 11, II, "f" (tutela da saúde) | B, C | ✅ | Correto, mas vale só para procedimento feito por profissionais, serviços de saúde ou autoridade sanitária. Não cobre o envio de dado a LLM de terceiros sem contrato. |
| Vigitel 2024: HAS 29,7%, DM 12,9% | A, C | ✅ | Confirmado. A ressalva do Codex está certa: o dado é das capitais e do DF. |
| Hanseníase: Brasil 22.129 casos novos (10,41/100 mil) em 2024, 2º país do mundo | B | ✅ | Confirmado pelo MS. Goiás 868 versus 866 em outra tabela: ✅ aproximado. |
| Goiás "38 municípios hiperendêmicos" de hanseníase | B | ❓ | Não encontrado. Não usar. |
| "30–34% de reclassificação de GIF 2 em GO" | B | ❓ | Não encontrado. Não usar. |
| Dengue GO 2024: 414 óbitos | B | ⚠️ | Era o número de 23/12/2024. Em jan/2025, a SES reportou 426 confirmados e 38 em investigação. Usar "mais de 420 óbitos confirmados, ano recorde". |
| Dengue GO 2024: "436 a 452 óbitos" | **C (meu)** | ⚠️/❌ | Acima do que a SES confirmou nas fontes encontradas. Corrigir para "mais de 420". |
| Dengue GO 2025: 91,3 mil casos e 100 óbitos até out/2025 | C | ⚠️ | Uma nota da SES cita 122 óbitos no "mesmo período de 2025". Os números dependem do corte. |
| Dengue GO 2026: 179.860 notificações (SE 1–46) | A | ✅ plausível | A SES cita 158.461 notificações e cerca de 103–108 mil confirmados em 2026 (em corte anterior), alta de 16–17%, com DENV-3 predominante. É coerente com a fonte do painel. |
| TB em GO 2024: 1.050 (A) ou 1.053 casos e 43 óbitos (B) | A, B | ⚠️ | 1.053 casos e 43 óbitos aparece em fonte da SES. Outra reportagem cita 1.077 casos e 106 óbitos. Os óbitos divergem muito; usar casos, não óbitos. |
| TB em GO: 17,3% de interrupção | A | ❓ | Está no boletim citado, mas não conferi o PDF. Abrir antes de usar. |
| TB na população em situação de rua: "abandono de 41,9–43% e cura de 28,5–29,9%" (atribuídos aos Boletins do MS) | B | ❓/⚠️ | Não encontrei nos boletins. A literatura mostra abandono de cerca de 39% (2014–2019, RESS 2021) e 43% num estudo do RJ. Gemini atribui ao MS números que parecem vir de estudos. |
| TB na população em situação de rua: "54 vezes mais chance" | C | ✅ | Página do MS. |
| TB na população em situação de rua: cura de 39,9% para 33% (2018→2020) | C | ❓ | Vem de artigo (RBEpid 2023), não do MS. Citar como estudo. |
| População em situação de rua no CadÚnico: 327.911 em dez/2024 (Ipea) | A | ✅ plausível | A série conhecida tem 293.807 em mai/2024 e 335.151 em mar/2025, então o número cabe nela. |
| População em situação de rua no CadÚnico: 365,8 mil em dez/2025 | C | ❓ | Coerente com a tendência, mas a fonte é jornalística. |
| Goiânia: 4 equipes de Consultório na Rua em 2024 (A) ou 5 eCR (C) | A, C | ⚠️ | Não é contradição, são datas diferentes (PMS 2024 versus reportagem de 2026). Usar "5 equipes incompletas (2026)". |
| TeleNordeste: −9,4% de encaminhamentos; 96,5–98,7% de resolutividade | B | ❓/⚠️ | A resolutividade de cerca de 98% aparece para o RN. **Os 9,4% não foram encontrados.** "RegulaSUS/Regula+Brasil: até 30% a menos nas filas" também não foi encontrado. |
| "1.536 UBS em Goiás" | B | ❓ | Não verificado; checar no CNES. |
| Censo UBS: 97,6% com PEP, 94,6% com internet, cerca de 25% compartilham com a atenção especializada | B, C | ✅ (fonte MS/Abrasco) | O "77,8% com PC conectado em **todos** os consultórios" (B) contra "77% têm computador com internet" (C) é uma diferença de definição. Usar a formulação do relatório. |
| Absenteísmo GO: 26% em consultas e 34% em exames | B, C | ✅ (rede **estadual**) | Não é dado da APS. A extrapolação para o Brasil (cerca de 25%) e para Goiânia (28%) feita pelo Gemini não tem fonte citada. |
| Sífilis congênita GO 2024: 514 casos, 6 óbitos; 3.304 gestantes | B | ❓ | Não encontrado. O boletim SES 2019–2024 traz outros recortes. Abrir o painel da SES. |
| Aparecida de Goiânia: 61,5 casos de sífilis em gestantes por 1.000 nascidos vivos | C | ❓ | Vem de fonte jornalística; o valor é muito alto e precisa de conferência. |
| RS: fila de 403.942 pessoas e −26,6 mil com o TelessaúdeRS | A | ❓ | Não conferido, mas tem URL oficial da SES-RS. |
| ICSAP: cerca de 20,8% das internações | B | ❓ | A ordem de grandeza é plausível na literatura, mas o texto não cita a fonte. |
| "WhatsApp em >90% das famílias" | B | ❓ | Sem fonte. |
| Kaggle "Medical Appointment No Shows", Vitória-ES, cerca de 110 mil registros | B, C | ✅ (o dataset existe) | ⚠️ É de 2016, de um único município, e não representa a APS goiana. Usar apenas como prova de conceito. |

**Padrão de erro:**
- O **Gemini** é o portfólio mais "confiante" e o que mais atribui ao MS números que vêm de estudos ou não foram localizados (9,4%, 30%, 41,9–43%, 38 municípios, 30–34%). Ele também faz afirmações regulatórias de isenção que estão erradas.
- O **Codex** é o mais conservador e o que melhor separa fonte, recorte e limitação.
- O **meu (C)** tem números de dengue 2024 inflados e mistura estudo com dado oficial na TB.

---

## 3. Convergências (sinal forte) e melhor versão fundida

| Conceito | Aparece em | Melhor versão fundida |
|---|---|---|
| **Qualificador de encaminhamento APS → especialista com RAG de protocolo** | A (Encaminha Seguro), B (RegulaAPS), C (Encaminha+) — **3/3** | **"Encaminha Seguro"** com: o desenho de evidência por campo e abstenção (A) + o verificador NLI visível e o teste adversário ao vivo (B) + o protocolo estadual de Goiás e a tela mínima do regulador (A/C). **Cortar:** modelo de no-show, prioridade "calibrada" e FHIR completo (fica só um JSON `ServiceRequest` de exemplo). |
| **Continuidade do cuidado em TB e população vulnerável (equipes de rua/ACS)** | A (Vínculo TB), B (VínculoRua), C (Rua Cuidada) — **3/3** | **"Vínculo TB"** com: a postura não preditiva e anti-rótulo (A) + o relato de voz pós-abordagem que vira registro estruturado (B/C) + o navegador SUS-SUAS com fonte e data de atualização (A Ponte Rua / C). **Cortar:** biometria, rota de "pontos de cena" e modelo de abandono SINAN como funcionalidade (no máximo um slide de contexto epidemiológico). |
| **Previsão de arboviroses + ação** | A (Radar), B (RadarTerritório), C (Sentinela Arbo) — **3/3** | **"Sentinela Arbo"** com: backtest honesto contra baseline sazonal e InfoDengue (A) + priorização por IVS (B) + plano de contingência GO 2026–27 via RAG e manejo A–D determinístico (C). **Cortar:** hanseníase e "isenção SaMD". |
| **Escriba SOAP auditável** | B (EscribaSUS), C (Registro Certo) — 2/3 | Registro Certo + o mapa de fidelidade por cor do EscribaSUS. Foco em indicadores do componente Qualidade (verificando a Portaria 10.994/2026). |
| **Busca ativa de crônicos e barreiras** | A (Retoma), B (FaltaZero), C (ACS Voz) — 3/3, de forma frouxa | **"ACS Voz + Retoma"**: o ACS dita o relato, a IA estrutura barreiras e pendências, e regras geram a lista do enfermeiro. Sem bot com paciente e sem overbooking. |
| **Materno-infantil e sífilis** | B (AlyneIA), C (Elo Gestante) — 2/3 | **Elo Gestante (cascata da sífilis)**: painel de pendências + mensagens neutras + barreira por voz. **Sem** triagem obstétrica por WhatsApp. |
| **Bloco transversal: verificador de alucinação NLI + revisão humana + auditoria** | 3/3 | É o principal ativo técnico da equipe. Deve ser **um componente declarado** (`verify_claims`), aparecer em qualquer TOP 1 e gerar **um número próprio** (por exemplo, "em 40 casos-armadilha, o verificador bloqueou X% das afirmações sem suporte"). |

---

## 4. Ranking final por trilha

### TRILHA 1 — IA para Atenção Primária e Saúde Digital

| # | Ideia (fundida) | Nota final |
|---|---|---|
| **1** | **Encaminha Seguro** (A + B + C): qualificação verificável de encaminhamentos | **86** |
| 2 | Registro Certo Auditável (C + B): escriba SOAP com mapa de fidelidade e indicadores | 80 |
| 3 | ACS Voz + Retoma (C + A): busca ativa por voz do ACS | 78 |

#### MVP de 60h — Encaminha Seguro

**Recorte:** 1 especialidade com fila real em Goiás (sugestão: **endocrinologia** ou **ortopedia**, conforme o protocolo estadual GO 2024), com 3 a 4 motivos de encaminhamento, 1 protocolo principal (estadual GO) e 1 de apoio (MS/TelessaúdeRS).

**Telas:**
1. **Entrada (médico da APS):** texto livre ou SOAP do caso, colado ou ditado. O ditado é opcional.
2. **Revisão lado a lado:** à esquerda o caso com trechos grifados; no centro, os campos do encaminhamento; à direita, o trecho do protocolo com página. Cada campo tem selo **verde** (sustentado), **amarelo** (inferido, confirmar) ou **vazio** (sem evidência). Há uma lista de "pendências do protocolo" (por exemplo, falta TSH ou RX) com o botão "justificar e encaminhar mesmo assim". A IA nunca bloqueia.
3. **Encaminhamento final:** texto pronto para copiar no SISREG/sistema estadual + JSON de exemplo + log "gerado com apoio de IA, revisado por CRM X" (CFM 2.454/2026).
4. **Tela de avaliação:** métricas em 30 a 40 casos sintéticos, comparando completude manual contra a assistida, alucinações bloqueadas e citações válidas.

**IA demonstrada ao vivo:**
- extração estruturada do caso (LLM com JSON Schema);
- RAG híbrido com citação de página;
- **verificador NLI local (RTX)** sobre cada afirmação;
- **teste adversário**: inserir "ECG normal" que não está no caso, e o campo fica vermelho e é removido; perguntar sobre uma conduta fora do protocolo, e o sistema se abstém.

**Dados:** protocolo estadual GO + protocolo do MS/TelessaúdeRS (PDF público); 30 a 40 vinhetas sintéticas da estudante de medicina, sendo 10 completas, 15 incompletas, 5 resolvíveis na APS e 5 com sinal de alarme (estas levam a "encaminhar urgente pelo fluxo local", por regra); 10 armadilhas de alucinação.

**Divisão de tarefas:**
- **Dev 1 (IA):** ingestão do protocolo, RAG, verificador NLI e harness de avaliação.
- **Dev 2 (back/integr.):** FastAPI, esquema dos campos, regras de pendência e de sinal de alarme em YAML, export, log e deploy.
- **Dev 3 (UX):** as 4 telas, vídeo e slides.
- **Estudante de medicina:** escolha do motivo, matriz de campos obrigatórios por motivo, vinhetas, rótulos-ouro, roteiro clínico do pitch e respostas clínicas na arguição.

**Plano B:**
- Se o NLI estiver lento ou ruim: rodar o verificador offline em lote e mostrar os resultados pré-computados + um caso ao vivo com o LLM verificando via citação literal (*string match*).
- Se a API cair: modelo local via Ollama ou um replay gravado.
- Se o kit não for sobre regulação: o mesmo motor vira "checklist de protocolo" para qualquer documento (receita, notificação, plano de cuidado).

### TRILHA 2 — IA para Saúde Pública e Populações Vulneráveis

| # | Ideia (fundida) | Nota final |
|---|---|---|
| **1** | **Vínculo TB** (A + B + C): continuidade do tratamento de TB por equipes de Consultório na Rua e ACS, com relato de voz e navegador SUS-SUAS | **83** |
| 2 | Sentinela Arbo (C + A + B): previsão honesta + priorização por IVS + plano de contingência + manejo A–D | 81 |
| 3 | Elo Gestante (C + B): cascata da sífilis na gestação, sem triagem obstétrica com o paciente | 78 |

**Regra de decisão:** o Sentinela Arbo tem menor risco técnico. Se o kit trouxer séries e dados territoriais, ele passa a ser o TOP 1.

#### MVP de 60h — Vínculo TB

**Recorte:** pessoas em tratamento de TB (com recorte de situação de rua), equipe de Consultório na Rua de Goiânia fictícia, 30 trajetórias sintéticas e 5 tipos de barreira (transporte/local, documento, alimentação, efeito adverso, uso de substâncias).

**Telas:**
1. **Registro de campo (PWA mobile):** a equipe grava 20 s de relato ("encontramos o seu João perto do abrigo, tomou a dose, náusea, sem documento pra cesta"). Funciona offline com fila local e sincroniza ao reconectar (*service worker* + IndexedDB, simples).
2. **Ficha estruturada revisável:** dose observada sim/não, efeito adverso, barreiras e local de referência *amplo*, cada um com o trecho de origem. Distingue relato, confirmação e inferência.
3. **Linha do tempo + tarefas:** dias desde a última dose observada (regra explícita, sem predição), tarefas com responsável e estado "ainda sem solução".
4. **Navegador SUS-SUAS:** RAG sobre um diretório de 8 a 10 serviços (Centro POP, CRAS, CAPS AD, UBS) com fonte e data. Gera um encaminhamento em linguagem simples, também em áudio.
5. **Painel do enfermeiro:** pessoas sem dose observada há mais de X dias, por regra; barreiras abertas.

**IA demonstrada ao vivo:**
- Whisper (local) seguido de extração estruturada, com tratamento de negação ("não tomou") e de data vaga ("anteontem");
- **efeito adverso grave** (icterícia, por exemplo) aciona um **alerta determinístico** para avaliação médica imediata, com citação verificada do Manual de TB do MS;
- RAG do navegador com verificador NLI;
- contradição entre dois relatos, que fica marcada para confirmação.

**Dados:** 30 trajetórias sintéticas, 20 áudios gravados pela equipe, Manual de Recomendações TB (MS), diretório sintético baseado em equipamentos reais do CNES/CadSUAS (com aviso de "não garante vaga"). Os dados agregados SINAN/SES-GO entram **apenas** no slide de contexto.

**Divisão de tarefas:**
- **Dev 1 (IA):** ASR, extração, alertas YAML, verificador e avaliação (30 relatos difíceis).
- **Dev 2 (back/PWA):** API, fila offline, sincronização, timeline e deploy.
- **Dev 3 (UX):** PWA, painel, navegador, vídeo.
- **Estudante de medicina:** fluxo TDO, sinais de toxicidade RIPE, vinhetas, áudios e ética/estigma.

**Plano B:**
- Se o offline real falhar: simular com um toggle "modo avião" e fila visível.
- Se o ASR estiver ruim no ambiente: entrada por texto + áudio pré-gravado.
- Se a banca exigir predição: mostrar um modelo de desfecho SINAN só como "análise exploratória retrospectiva", com as limitações explícitas e sem uso individual.

---

## 5. Estratégia de adaptação dos TOP 1 ao desafio revelado

O núcleo comum de ambos é: **entrada livre (texto/voz) → extração estruturada → regras de protocolo → RAG com citação → verificador NLI → revisão humana → saída exportável + auditoria**. O que muda é o protocolo, o usuário e as telas.

| Tema do kit | Trilha 1 (adaptar Encaminha Seguro) | Trilha 2 (adaptar Vínculo TB) |
|---|---|---|
| Saúde mental | Encaminhamento APS→CAPS/psiquiatria com protocolo de saúde mental e estratificação por critérios. Sinal de risco de suicídio leva a fluxo de urgência por regra. | Acompanhamento de pessoas em uso de substâncias pelo CAPS AD/Consultório na Rua: barreiras e navegador RAPS. |
| Idosos | Encaminhamento para geriatria e reabilitação + checklist de polifarmácia (RENAME), sem sugerir dose. | ACS registra visita a idoso isolado, com barreiras e rede de apoio (CRAS, BPC). |
| Indígenas / quilombolas | Encaminhamento com interculturalidade (DSEI/CASAI) e linguagem simples. | Navegador intercultural; Goiás tem 95,5% dos indígenas em área urbana, então o foco é urbano, com agente de saúde e mediador. |
| Vacinação | Checklist de pendências vacinais na consulta (calendário 2026 por regras + RAG da instrução normativa). | Busca ativa de faltosos com barreiras por voz do ACS (o mesmo pipeline do relato). |
| Saúde bucal | Encaminhamento eSB→CEO (protocolo de especialidades odontológicas). | Raramente cabe; usar o núcleo de barreiras e busca ativa. |
| Materno-infantil | Encaminhamento ao pré-natal de alto risco (critérios do MS) com verificador. | Cascata da sífilis na gestação (Elo Gestante): mesma linha do tempo, tarefas e mensagens neutras. |
| Crônicos (HAS/DM) | Encaminhamento a cardio/endócrino + pendências de boas práticas (indicadores do componente Qualidade). | Busca ativa de crônicos faltosos em território vulnerável (Retoma + ACS Voz). |
| Dados epidemiológicos / vigilância | Trocar para o 2º colocado (Registro Certo) só se for sobre registro; senão manter. | **Trocar para Sentinela Arbo** (pipeline InfoDengue já mapeado). |

**Regra das primeiras 2h:**
1. Ler o kit e listar os critérios mínimos.
2. Pontuar aderência de 0 a 5 para os três do ranking da trilha.
3. Escolher pela aderência, não pela preferência.
4. Congelar o escopo até H3.

---

## 6. As 10 perguntas mais difíceis da banca e as respostas curtas

### TOP 1 T1 — Encaminha Seguro

1. **"Por que não um formulário com campos obrigatórios?"** O formulário obriga a preencher, mas não lê o texto clínico já escrito nem confere o que foi dito contra o protocolo. Medimos isso: comparamos regras/keyword contra a IA nos 40 casos e a IA ganhou X pontos em completude.
2. **"E se a IA inventar um exame?"** Ela é proibida por arquitetura de afirmar sem evidência. O verificador NLI checa cada afirmação contra o texto, e um campo sem suporte fica vazio. Mostramos ao vivo o "ECG normal" injetado sendo removido.
3. **"Isso não vai atrasar casos urgentes?"** A IA nunca bloqueia. Sinal de alarme vira regra determinística que orienta o fluxo de urgência local, e o médico pode encaminhar com justificativa.
4. **"O protocolo do município é diferente."** O corpus é configurável e versionado por jurisdição. A implantação começa com a curadoria do protocolo local pela regulação.
5. **"Como integra com SISREG/PEC?"** Na fase 1, copiar e colar o texto estruturado, sem nenhuma integração. Na fase 2, conectores autorizados (LEDI/RNDS). Não prometemos escrita no prontuário.
6. **"Mandam dado de paciente para o ChatGPT?"** Na demo, os dados são 100% sintéticos. Na implantação, há pseudonimização antes do LLM, contrato e DPA, e há a opção de modelo local. Base: LGPD art. 11, II, "f", com a secretaria como controladora.
7. **"Isso é dispositivo médico?"** Pode ser enquadrado como SaMD (RDC 657/2022). Por isso apresentamos como protótipo não validado; a validação clínica e o enquadramento regulatório são etapa de implantação.
8. **"Qual o impacto real na fila?"** O que medimos agora é completude, fidelidade e tempo. A redução de devoluções e de espera é hipótese para o piloto, porque a fila também depende da oferta.
9. **"Quem paga?"** SES/SMS ou consórcio, em contrato por rede, alinhado ao Agora Tem Especialistas (ex-PMAE), que remunera OCIs concluídas. Operadoras com APS própria são uma segunda via.
10. **"Qual o diferencial da equipe?"** A experiência em detecção de citações inventadas (BRACIS/JusBrasil). O verificador é o mesmo problema, aplicado a protocolo clínico, e temos a métrica para mostrar.

### TOP 1 T2 — Vínculo TB

1. **"Vocês estão vigiando pessoas em situação de rua?"** Não. Não há rastreamento, biometria ou rota de pessoas; a localização é só um ponto de referência amplo, e nada é compartilhado com segurança pública. O sistema serve para levar cuidado, e isso está no slide de ética.
2. **"Onde está a IA? Parece um CRM."** Está no relato falado e desestruturado que vira registro com negação, datas vagas e contradições, e no navegador com citação verificada. As regras ficam com o que é protocolo (dias sem dose, toxicidade).
3. **"Por que não preveem quem vai abandonar?"** Sem a série de doses, um modelo treinado no SINAN preveria mal e rotularia pessoas. Preferimos sinais observáveis e ação. Uma predição só entraria com dados locais e auditoria de viés.
4. **"E se a IA errar 'tomou' por 'não tomou'?"** Cada campo mostra o trecho de origem, a negação é testada no conjunto de avaliação e o profissional confirma antes de salvar.
5. **"Sem internet na rua?"** Registro e fila funcionam offline. A interpretação roda ao sincronizar, ou em modelo local no notebook da equipe.
6. **"O serviço indicado pode não ter vaga."** O diretório mostra fonte e data. Sem confirmação, o sistema não afirma disponibilidade. A curadoria faz parte do contrato.
7. **"Efeito adverso grave?"** Icterícia, rash e outros sinais definidos pela estudante de medicina com o manual do MS disparam alerta determinístico para avaliação médica. A IA não ajusta esquema nem dose.
8. **"Consentimento de quem está em situação de rua?"** Consentimento verbal registrado, cadastro mínimo sem CPF obrigatório, direito de exclusão e uso só pela equipe responsável.
9. **"Isso escala?"** Para qualquer tratamento longo em população vulnerável (hanseníase, HIV, sífilis) e para as cerca de 275 eCR do país. O financiamento vem de recursos de TB e de Consultório na Rua e de contrapartida estadual (Portaria SES-GO 2975/2025).
10. **"Qual indicador muda?"** No piloto: tempo até restabelecer contato, proporção de doses observadas e barreiras resolvidas. Cura e abandono exigem seguimento real; não prometemos isso em 60h.

---

## Fontes consultadas na checagem

- CFM 2.454/2026: https://sistemas.cfm.org.br/normas/arquivos/resolucoes/BR/2026/2454_2026.pdf ; https://portal.cfm.org.br/noticias/regras-sobre-uso-da-ia-na-medicina-entram-em-vigor-no-dia-26-de-agosto ; https://www.mayerbrown.com/pt/insights/publications/2026/03/brazilian-cfm-issues-resolution-on-the-use-of-artificial-intelligence-in-medicine
- Decreto 12.560/2025: https://planalto.gov.br/ccivil_03/_ato2023-2026/2025/decreto/d12560.htm
- Portaria 3.493/2024 e alteração 10.994/2026: https://med.estrategia.com/portal/wp-content/uploads/2024/05/PORTARIA-GM_MS-No-3.493-DE-10-DE-ABRIL-DE-2024-PORTARIA-GM_MS-No-3.493-DE-10-DE-ABRIL-DE-2024-DOU-Imprensa-Nacional.pdf ; https://jaguariaiva.pr.gov.br/wp-content/uploads/2026/06/Portaria-GM_MS-No-10.994-DE-13-DE-maio-DE-2026-implementacao-metodologia-cofinanciamento-Vinculo-e-Qualidade.pdf
- PMAE R$ 2,4 bi: https://agenciagov.ebc.com.br/noticias/202412/programa-mais-acesso-a-especialistas-recebera-investimentos-de-r-2-4-bilhoes-em-2025
- Vigitel 2024: https://www.gov.br/saude/pt-br/centrais-de-conteudo/publicacoes/svsa/vigitel/vigitel-brasil-2006-2024.pdf/@@download/file
- Hanseníase 2024: https://www.gov.br/saude/pt-br/centrais-de-conteudo/publicacoes/boletins/epidemiologicos/especiais/2026/boletim-epidemiologico-de-hanseniase-numero-especial-jan-2026.pdf
- Dengue GO 2024: https://jornalopcao.com.br/ultimas-noticias/com-mais-de-400-mortes-2024-foi-ano-mais-impactado-pela-dengue-na-historia-de-goias-diz-ses-666212/ ; https://ohoje.com/2025/01/06/goias-contabiliza-mais-de-300-mil-casos-de-dengue-em-2024/
- Dengue GO 2026: https://goias.gov.br/saude/daniel-vilela-mobiliza-prefeitos-para-conter-avanco-da-dengue-zika-e-chikungunya-em-goias/
- TB GO 2024: https://goias.gov.br/saude/ceap-sol-alerta-sobre-a-importancia-do-diagnostico-precoce-da-tuberculose/ ; https://ohoje.com/2025/03/24/goias-registra-queda-nos-casos-de-tuberculose/
- TB na população em situação de rua: https://www.gov.br/aids/pt-br/assuntos/tuberculose/populacoes-vulneraveis ; https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11998905/ ; https://scielosp.org/pdf/ress/2021.v30n1/e2020566/pt
- População em situação de rua no CadÚnico: https://istoe.com.br/mais-de-335-mil-pessoas-vivem-em-situacao-de-rua-no-brasil
- Consultório na Rua em Goiânia: https://www.jornalopcao.com.br/ultimas-noticias/goias-realiza-encontro-sobre-consultorios-na-rua-em-meio-a-denuncias-de-desmonte-no-atendimento-a-populacao-em-situacao-de-rua-822815/
- Sífilis GO: https://goias.gov.br/saude/wp-content/uploads/sites/34/boletins/epidemiologicos/sifilis/sifilis-2019-2024.pdf
- TeleNordeste: https://medicinasa.com.br/?p=156503 ; https://scielosp.org/article/ress/2025.v34/e20240256
