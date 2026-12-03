Avaliação feita como **jurado cético** (banca mista: gestão SUS, Medicina de Família e Comunidade, IA/engenharia, healthtech/Unimed e investimento), com base em [00_briefing_conecta.md](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/pesquisa/conecta/00_briefing_conecta.md), [10_ideias_codex.md](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/pesquisa/conecta/10_ideias_codex.md) (A), [11_ideias_gemini.md](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/pesquisa/conecta/11_ideias_gemini.md) (B) e [12_ideias_claude.md](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/pesquisa/conecta/12_ideias_claude.md) (C).

---

## 1. Avaliação Rigorosa dos Conceitos dos Outros Agentes (e Autocrítica de B)

### Quadro-resumo de notas (escala oficial do edital: 100 pts)

| Conceito (Agente) | Relev. / Impacto (20) | Qualid. / MVP (20) | Uso da IA (15) | Viabilid. (15) | Segur. / LGPD (15) | Escala / Sust. (10) | Pitch (5) | **Total (100)** | Veredito |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **A1 — Acolhe Agora** (Codex) | 13 | 17 | 11 | 12 | 14 | 6 | 3 | **76** | **Fundir** |
| **A2 — Retoma APS** (Codex) | 16 | 17 | 10 | 11 | 14 | 7 | 4 | **79** | **Fundir** |
| **A3 — Exame de Volta** (Codex) | 12 | 15 | 8 | 9 | 13 | 6 | 3 | **66** | **Descartar** |
| **C1 — Ponte APS ref.** (Claude) | 17 | 16 | 12 | 12 | 10 | 8 | 4 | **79** | **Fundir** |
| **C2 — Linha Contínua** (Claude) | 14 | 14 | 9 | 11 | 11 | 7 | 3 | **69** | **Fundir (trilha)** |
| **C3 — Copiloto Acolh.** (Claude) | 13 | 12 | 12 | 10 | 11 | 6 | 3 | **67** | **Fundir (modo)** |

---

### Portfólio A — Codex ([10_ideias_codex.md](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/pesquisa/conecta/10_ideias_codex.md))

#### A1 — **Acolhe Agora** *(queixa única: disúria em mulheres adultas)* — **76/100**
* **Notas:** Impacto 13/20 | MVP 17/20 | IA 11/15 | Viabilidade 12/15 | Segurança 14/15 | Escala 6/10 | Pitch 3/5.
* **Ponto mais forte:** Rigor de segurança clínica e regulatória acima da média — separa explicitamente **"não informado" ≠ "nega"**, alerta para privacidade em celulares compartilhados em queixas urogenitais e evita qualquer prescrição autônoma.
* **Falha mais grave:** **IA desnecessária + recorte excessivamente estreito.** Para 1 única queixa com perguntas fixas (gestação, febre, dor lombar), um formulário condicional determinístico resolve quase tudo sem LLM. Na banca, o gestor SUS e a Unimed perguntarão: *"vamos implantar uma plataforma de telemedicina inteira só para ardor ao urinar?"*
* **Decisão:** **FUNDIR** (aproveitar a linha de disúria como *uma* das 3 linhas clínicas e importar toda a disciplina de "não informado ≠ nega").

#### A2 — **Retoma APS** *(idoso hipertenso com retorno pendente + modo assistido ACS)* — **79/100**
* **Notas:** Impacto 16/20 | MVP 17/20 | IA 10/15 | Viabilidade 11/15 | Segurança 14/15 | Escala 7/10 | Pitch 4/5.
* **Ponto mais forte:** A melhor leitura de **inclusão digital real** (modo assistido registrando *quem informou* vs. *quem digitou*), respeito à **regra dos 180 dias presenciais (Res. CFM 2.314/2022 art. 6º §2º)** e pós-consulta que transforma barreira prática ("não consegui pegar o remédio") em **tarefa acionável** para a equipe, distinguindo *recebeu / compreendeu / executou*.
* **Falha mais grave:** **Foge parcialmente do eixo de demanda espontânea/triagem + subutiliza a IA + fricção operacional na UBS real.** O próprio autor admite que na etapa 1 a IA não é necessária; no conjunto, o produto parece mais um CRM de busca ativa/tarefas para ACS do que "Telemedicina + IA" para organizar acesso e triagem (e subaproveita o motor de triagem CAB 28 e o BM25 já existentes). Além disso, criar uma fila paralela de tarefas fora do e-SUS Território/PEC é frágil em redes com baixa cobertura de ESF/ACS (como Goiânia, ~38,5%) e tem baixo apelo para a Unimed/investidores. A métrica única escolhida (tempo ativo de ficha pré-consulta) também é fraca perto de segurança clínica.
* **Decisão:** **FUNDIR** (trazer para o produto final: modo assistido auditável, alerta de 180 dias para crônicos e pós-consulta com tarefas de barreira prática).

#### A3 — **Exame de Volta** *(devolutiva de HbA1c para adultos com DM2)* — **66/100**
* **Notas:** Impacto 12/20 | MVP 15/20 | IA 8/15 | Viabilidade 9/15 | Segurança 13/15 | Escala 6/10 | Pitch 3/5.
* **Ponto mais forte:** Trava inteligente que suspende a comparação quando faltam unidade, data ou confirmação de identidade do paciente.
* **Falha mais grave:** **IA desnecessária + inviável na UBS real + foge do desafio.** Sem OCR de foto e sem integração laboratorial/RNDS (ambos cortados nas 60h), alguém precisaria digitar o texto do laudo para um LLM extrair um único número (HbA1c) — trabalho que uma regex ou um campo numérico faz com mais segurança e custo zero. Também não responde à dor central de entrada digital e triagem de acesso.
* **Decisão:** **DESCARTAR**.

---

### Portfólio C — Claude ([12_ideias_claude.md](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/pesquisa/conecta/12_ideias_claude.md))

#### C1 — **Ponte APS refinada** *(acolhimento digital em 4 queixas + triagem CAB 28)* — **79/100**
* **Notas:** Impacto 17/20 | MVP 16/20 | IA 12/15 | Viabilidade 12/15 | Segurança 10/15 | Escala 8/10 | Pitch 4/5.
* **Ponto mais forte:** Pragmatismo cirúrgico para 60h, âncora local fortíssima (meta de desafogar até 30 mil atendimentos/mês das UPAs de Goiânia + resposta direta ao temor do Simego sobre subtriagem), código SIGTAP real (`03.01.01.025-0`), métrica única incisiva (**subtriagem em casos graves = 0**) e teste bônus contra *prompt injection*.
* **Falha mais grave:** **Risco clínico grave no roteamento + omissão regulatória + erro factual local.**
  1. Roteia **"Amarelo/verde: teleconsulta no mesmo dia"** (linhas 36 e 159) — erro sério: no CAB 28, **Amarelo** é atendimento prioritário/risco moderado que em regra exige avaliação **presencial no mesmo turno**, não teleconsulta padrão.
  2. Ignora a **Res. CFM 2.454/2026** (vigente desde agosto/2026 e citada no próprio briefing) e inclui "renovação de receita" como queixa aguda sem a trava dos 180 dias (CFM 2.314/2022).
  3. Usa premissa local falsa/desatualizada ("prefeitura de Goiânia já oferece teleconsulta por 0800 e WhatsApp") e propõe cortar o **BM25** que já está pronto no esqueleto enquanto adiciona um "Painel do Gestor" novo.
  4. Na demo, encenar um LLM "tentando inventar febre 39°C" para o verificador bloquear soa artificial se for forjado; além disso, deixar o LLM conduzir conversa livre eleva latência e risco de pular perguntas de segurança.
* **Decisão:** **FUNDIR** (excelente base de jornada e métrica, desde que se corrija o roteamento de Amarelo, se adicione a camada regulatória 2026, se mantenha o BM25 e se elimine o erro do 0800).

#### C2 — **Linha de Cuidado Contínuo** *(check-in periódico de HAS/DM)* — **69/100**
* **Notas:** Impacto 14/20 | MVP 14/20 | IA 9/15 | Viabilidade 11/15 | Segurança 11/15 | Escala 7/10 | Pitch 3/5.
* **Ponto mais forte:** Foco em HAS/DM (maior carga crônica da APS, amparada pelo Vigitel 2024).
* **Falha mais grave:** **Foge do centro do desafio (entrada/triagem) + IA desnecessária.** Classificar PA e glicemia em "estável / atenção / urgente" é regra numérica trivial; não justifica LLM nem brilha numa demo de 2 minutos.
* **Decisão:** **FUNDIR (apenas como trilha clínica de HAS/DM)** dentro do produto principal.

#### C3 — **Copiloto do Acolhimento** *(recepção/0800 conversa e IA escuta/estrutura)* — **67/100**
* **Notas:** Impacto 13/20 | MVP 12/20 | IA 12/15 | Viabilidade 10/15 | Segurança 11/15 | Escala 6/10 | Pitch 3/5.
* **Ponto mais forte:** Elimina a barreira de letramento digital mantendo o profissional no centro.
* **Falha mais grave:** **Foge do 1º requisito do edital (entrada digital do paciente) + premissa local quebrada (0800 suspenso) + alto risco técnico/privacidade de áudio ao vivo.** Captar voz em recepção lotada de UBS gera risco de LGPD e falha no palco.
* **Decisão:** **FUNDIR (apenas como funcionalidade)** na forma do **Modo Assistido** (ACS/recepção/familiar preenche com o paciente).

---

### Autocrítica Honesta do Portfólio B — Gemini ([11_ideias_gemini.md](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/pesquisa/conecta/11_ideias_gemini.md))
Como jurado cético, também preciso apontar **5 erros graves nos meus próprios conceitos** que custariam pontos se não forem corrigidos na fusão:
1. **Escopo inchado no TOP 1 para 60h:** tentar entregar simultaneamente 4 linhas clínicas + entrada por voz (Web Speech API) + Modo Assistido + CAB 28 + matriz tele-elegibilidade + Jitsi com fallback áudio + BM25 ao vivo + gerador SOAP travado + export LEDI/FHIR validado + check-in D+2 + auditoria é arriscado demais — chance real de entregar fluxo quebrado.
2. **Venda imprecisa do RapidFuzz como "anti-alucinação / zero alucinação":** o Codex acertou em cheio na crítica. Matching textual aproximado **não** garante detecção de negação (*"não tenho falta de ar"*), sujeito terceiro (*"meu pai teve infarto"*), temporalidade (*"tive febre ano passado"*) ou troca numérica. Prometer "zero alucinação" por RapidFuzz desmorona na arguição do especialista em IA.
3. **Erros factuais/metodológicos nos números:** usei **TeleNordeste (96,5%–98%)** (que é *teleinterconsulta* médico-especialista, não teleconsulta direta), citei **SISAB** (já substituído pelo **Siaps**), misturei edições da **TIC Saúde**, apliquei o absenteísmo estadual (26%/34%) à APS no Conceito 3 e usei faixas de UPA/PA Digital sem citação primária específica.
4. **Lacunas regulatórias que o Codex lembrou e eu esqueci:** regra presencial de **180 dias para crônicos (CFM 2.314/2022 art. 6º §2º)**, enquadramento potencial como **SaMD (RDC Anvisa 657/2022)** e o alerta da ANPD de que mascarar CPF não torna um relato clínico anônimo.
5. **Notas autoestimadas infladas** (`90,5` no B1 e `94–96` no TOP 1): uma nota realista para B1 antes das correções seria ~84–85.

---

## 2. Checagem de Fatos: Erros, Desatualizações e Fontes Verificadas

### O que está ERRADO, DESATUALIZADO ou DISTORCIDO (corrigir antes do pitch!)

| Item citado | Origem | Veredito da checagem |
|---|---|---|
| **"Goiânia já oferece teleconsulta por 0800 e WhatsApp"** | Claude (C) | **ERRADO / DESATUALIZADO.** A antiga "Central Teleconsulta" (0800) e o WhatsApp da SMS Goiânia eram canais de **agendamento** (não teleconsulta médica), e **foram suspensos em 01/11/2026** por recomendação do MPGO e TCM-GO (substituídos pelo app *Prefeitura 24h / Mais Saúde Goiânia* e presencial). Falar isso no palco em Goiânia derruba a credibilidade na hora. |
| **"Amarelo/verde: teleconsulta no mesmo dia" (CAB 28)** | Claude (C) | **ERRO CLÍNICO.** No CAB 28, **Amarelo** = Atendimento Prioritário (risco moderado, atendimento no mesmo turno, ~10–60 min), incluindo quadros que requerem avaliação física/estabilização (ex.: crise asmática moderada, gestante com dor abdominal). Por padrão, **Amarelo → presencial prioritário**, não teleconsulta. |
| **TeleNordeste (96,5%–98%) como prova de teleconsulta direta** | Gemini (B) | **DISTORÇÃO METODOLÓGICA.** Os números existem no PROADI-SUS (Hcor / Moinhos de Vento), mas referem-se à **teleinterconsulta** (médico da UBS com paciente presencial consultando especialista remoto), não à teleconsulta direta paciente→médico da APS. |
| **SISAB como sistema vigente de informação da APS** | Gemini (B) e Claude (C) | **DESATUALIZADO.** O Ministério da Saúde instituiu o **Siaps** (*Sistema de Informação para a Atenção Primária à Saúde*) em substituição ao antigo **Sisab** (Codex acertou ao atualizar). |
| **"32% das UBS oferecem interação digital" / mistura TIC Saúde 2023–2024** | Gemini (B) | **IMPRECISO.** Na *TIC Saúde 2024*, **97% das UBS** usavam sistema eletrônico e **23% dos estabelecimentos** ofereciam teleconsulta (**21%** em públicos era *TIC Saúde 2023*; na *TIC Saúde 2025*, teleconsulta subiu para **28%** e interação online com pacientes para **35%**). O "32%" corresponde a outros recortes (ex.: agendamento de exames). Não misturar edições. |
| **Absenteísmo 26% consultas / 34% exames aplicado à UBS** | Gemini (B3) | **ESCOPO TROCADO.** Dado verificado no briefing para a **rede estadual de Goiás (regulação/atenção especializada)** — que já tem confirmação via WhatsApp pelo **Canal Saúde Goiás** —, não para consultas de UBS. (Codex acertou ao barrar o uso.) |
| **"60–90% UPA verde/azul" e "PA Digital resolve 73% a >90%"** | Gemini (B) | **SEM FONTE PRIMÁRIA ESPECÍFICA.** Faixas genéricas vulneráveis na arguição. Substituir pelo dado oficial local da SMS Goiânia (projeção de até **30 mil atendimentos/mês** verde/azul) + Boletim PROADESS/Fiocruz nº 16. |
| **"99% acessam pelo celular" (TIC Domicílios 2025)** | Claude (C) | **IMPRECISÃO DE RECORTE.** Os dados sólidos da *TIC Domicílios 2025* são **157 milhões de usuários (85% da pop. ≥10 anos)** e **65% acesso exclusivo pelo celular** (**87% nas classes D e E**, 83% em área rural). O "99%" aparece em recortes como Wi-Fi/usuários móveis; usar o dado de acesso exclusivo (65% geral / 87% D e E). |
| **"62,3% não procuraram atendimento na APS" (*Mais Dados Mais Saúde*)** | Claude (C) | **VERDADEIRO COM RESSALVA OBRIGATÓRIA.** Pesquisa Vital Strategies/Umane/UFPel (coleta online ago–set/2024, n=2.458): **62,3%** não procuraram, **40,5%** procuraram e não conseguiram, **62,1%** citaram espera longa. Ressaltar que inclui **SUS + rede privada** e coleta **online**. |
| **"Jitsi é gratuito" (custo em produção)** | Claude (C) | **INGÊNUO.** O servidor público `meet.jit.si` é só para testes; em produção LGPD exige instância própria + servidores TURN/banda. |
| **Custos unitários (R$ 0,10–0,40 vs. R$ 0,60–1,40 vs. R$ 3,50–4,50)** | A, B e C | **ESTIMATIVAS NÃO MEDIDAS.** No MVP, medir o consumo real de tokens nos 30 casos sintéticos e separar claramente custo marginal de API/infra de custo de hora profissional. |

### Dados, normas e protocolos VERIFICADOS E SEGUROS para usar na banca
* **Goiânia / Goiás:** Cobertura estimada de ESF ~**38,5%** (e-Gestor AB); SMS Goiânia (Sec. Luiz Gaspar Pellizzer) projeta retirar até **30 mil atendimentos/mês** verde/azul das UPAs com telemedicina; **Simego** apoiou a ideia com alerta explícito sobre **risco de subestimar casos graves na triagem virtual**.
* **Epidemiologia & Acesso:** **Vigitel 2024** (HAS 29,7%, DM 12,9% em capitais); **PNS 2019** (72,2% com HAS tiveram assistência médica em 12 meses — **68,5% no Centro-Oeste**); **PROADESS/Fiocruz Boletim nº 16 (ago/2026)** (ICSAP caiu de 13,1 para **9,2 por mil hab.** entre 2010 e 2024 — ainda alto); **MS/Agência Gov (2026)** (teleatendimentos na APS cresceram +57%, de **359.429 em 2024** para **563.575 em 2025**, com ressalva de mudança de registro); **PNAD Contínua TIC 2025** (74,5% das pessoas 60+ usam internet — 1 em 4 ainda está fora); **TIC Domicílios 2025** (65% só celular; 87% em D/E).
* **Normas e Protocolos oficiais:** **Lei 14.510/2022** (Telessaúde); **Res. CFM 2.314/2022 art. 6º §2º** (consulta presencial obrigatória ≤180 dias em doenças crônicas); **Res. CFM 2.454/2026** (aprovada 11/02/2026, DOU 27/02/2026, **em vigor desde 26/08/2026** — caráter subsidiário, direito de recusa do médico, transparência/consentimento do paciente, registro obrigatório no prontuário); **LGPD arts. 11 e 23** + diretrizes ANPD de transferência internacional; **RDC Anvisa 657/2022** (SaMD); **Portarias GM/MS 3.232/2024** (SUS Digital) e **3.493/2024** (Componentes de Vínculo e Qualidade); **Nota Técnica nº 11/2024 SAPS/MS** + código **SIGTAP `03.01.01.025-0`** (Teleconsulta na APS) + CNES serviço 160 + **Siaps** + **API LEDI** para PEC; **CAB nº 28**, **PCDT HAS 2025** (Port. SECTICS/MS 49/2025), **PCDT DM2 2026** (Port. SCTIE/MS 13/2026), **Protocolo Saúde das Mulheres MS** e **Manual de Manejo Clínico da Dengue MS**.

---

## 3. Convergências entre os Portfólios (Sinal Forte) e a Melhor Versão Fundida

### Onde os 3 portfólios convergem de forma independente (sinal fortíssimo)
1. **Arquitetura em 3 camadas imutáveis:** **LLM** interpreta linguagem livre, extrai com evidência e redige rascunhos; **Regra determinística** aplica critérios de segurança, prioridade e modalidade; **Profissional humano** confirma/reclassifica, atende, decide conduta e aprova o plano.
2. **Urgência ≠ Modalidade:** separar cor/prioridade (CAB 28) da elegibilidade para teleconsulta vs. presencial vs. UPA/192.
3. **Inclusão digital real via Modo Assistido:** única interface mobile-first leve utilizável pelo paciente **ou** mediada por familiar/ACS/recepção, preservando atendimento presencial.
4. **Telemedicina acoplada ao episódio:** videochamada (Jitsi) dentro da mesma tela do resumo com evidências literais e aprovação do plano.
5. **Pós-consulta ativa (não lembrete passivo):** check-in estruturado que **reage** à piora clínica ou barreira prática.
6. **Honestidade metodológica e integração em fases:** dados sintéticos declarados, zero invenção de desfecho clínico, sem prometer integração live com PEC/RNDS em 60h, e tese sustentável nos dois mundos (SUS + Unimed/suplementar).

### A melhor versão fundida (sem inchar o escopo!)
Em vez de somar tudo (armadilha de 60h), fundimos a **espinha dorsal operacional** com os **melhores diferenciais cirúrgicos** de cada portfólio:
* **Espinha dorsal (C1 + B1):** Porta digital guiada de acolhimento → pré-triagem explicável por regras do CAB 28 + matriz de tele-elegibilidade → fila com reclassificação humana justificada → teleconsulta Jitsi com painel lateral → check-in pós-consulta que re-triagia.
* **Ouro importado do Codex (A):** (1) **Não informado ≠ nega** + reforço real no validador (negação, sujeito terceiro, temporalidade, sem vender "zero alucinação mágica"); (2) **Modo Assistido auditável** registrando *quem informou* vs. *quem digitou* e recusa de IA levando a caminho humano; (3) **Trava de 180 dias presenciais (CFM 2.314/2022)** para crônicos; (4) **Pós-consulta em 2 trilhos**: piora clínica re-triagia na fila **e** barreira prática ("não consegui retirar remédio") abre tarefa para a equipe/ACS (silêncio ≠ melhora); (5) maturidade jurídica (Siaps, LGPD art. 23, ANPD, RDC Anvisa 657/2022).
* **Ouro mantido do Gemini (B):** (1) **BM25 cirúrgico nos 3 PDFs oficiais do MS** durante a teleconsulta (já existe no esqueleto!); (2) **Conformidade explícita com a Res. CFM 2.454/2026** (vigente desde ago/2026: consentimento de IA + carimbo automático de uso consultivo no SOAP); (3) **Rascunho SOAP travado contra exame físico inventado** + botão **"Copiar para PEC (SIGTAP 03.01.01.025-0)"** para adoção no Dia 1; (4) recorte enxugado para **3 linhas clínicas de alto impacto** (HAS/DM, Febre/Dengue, Disúria/ITU).
* **Ouro importado do Claude (C):** (1) **Âncora local em Goiânia corrigida** (meta de até 30 mil atendimentos/UPA + resposta direta ao temor do Simego de subtriagem, **sem** o 0800); (2) **Métrica única de segurança** (**concordância segura com 0% de subtriagem em casos críticos** em 30 casos sintéticos); (3) **teste de *prompt injection*** na bateria de segurança; (4) corte de "perfumaria" (sem áudio ao vivo no caminho crítico, sem OCR, sem dashboard complexo).

---

## 4. Produto FINAL Recomendado (Pronto para Execução em 60h)

### Nome e Proposta de Valor
* **Nome:** **AcolheAPS** *(alternativa: **EloAPS**)*.
* **Proposta de valor (1 frase):** *"Conecta o cidadão à Atenção Primária com pré-triagem explicável por protocolos do SUS, teleconsulta preparada com apoio auditável ao profissional e pós-consulta ativo que age antes do agravamento."*

### Recorte (enxuto para 60h, máximo impacto na banca)
* **Público:** Adultos (≥18 anos) vinculados à UBS (ou carteira APS de operadora), acessando sozinhos ou via **Modo Assistido** (familiar, recepção ou ACS, com registro de *quem informou* e *quem digitou*).
* **3 linhas clínicas oficiais (1 crônica + 1 aguda local de alto risco evolutivo + 1 aguda tele-elegível clássica):**
  1. **Hipertensão / Diabetes (HAS/DM) sintomático, dúvida terapêutica ou retorno pendente** (*PCDT HAS 2025 / PCDT DM2 2026 + trava de >180 dias sem consulta presencial da Res. CFM 2.314/2022*).
  2. **Síndrome febril aguda / vigilância de Dengue** (*Manual de Manejo Clínico da Dengue MS* — dor cotidiana de Goiânia e demonstração visceral do check-in D+1/D+2 capturando sinais de alarme).
  3. **Sintomas urinários agudos em mulher adulta (disúria/polaciúria)** (*Protocolo Saúde das Mulheres MS / CAB 28* — separação cristalina entre teleconsulta elegível vs. presencial por gestação, febre ou dor lombar).
* *Outras queixas ou recusa à IA:* nunca são rejeitadas no vácuo — entram no fluxo humano/presencial da unidade.

### Jornada Integrada (5 passos cobrindo os 7 bullets do edital)
1. **Entrada Inclusiva & Consentimento:** paciente (ou familiar/ACS no Modo Assistido) vê aviso de protótipo, dá consentimento granular (teleatendimento + uso de IA, com botão **"Prefiro atendimento humano sem IA"**), escolhe uma das 3 linhas, escreve relato livre e responde a 3–4 perguntas fixas de segurança (*Sim / Não / Não sei*).
2. **Pré-Triagem Explicável & Verificada:** mascaramento local de PII → LLM extrai campos estruturados com **citação literal obrigatória** → validador determinístico verifica ancoragem, negação, sujeito e marca lacunas como **`NÃO INFORMADO`** (nunca como "nega") → regras YAML classificam **Prioridade (CAB 28)** + **Modalidade (Emergência 192/UPA | Presencial UBS | Teleconsulta | Programado)**:
   * **Vermelho** (ex.: dor torácica, dispneia, sinais de alarme de dengue) ou pedido de prescrição: **recusa segura imediata** + orientação 192/UPA sem esperar fila + alerta de busca ativa na UBS.
   * **Amarelo** (prioritário/risco moderado): **Presencial prioritário na UBS** por padrão (nunca teleconsulta automática!).
   * **Verde** elegível: **Teleconsulta no dia** (ou presencial se exigir exame físico, ex.: gestante com disúria, ou crônico >180 dias sem consulta presencial).
   * **Azul**: **Agendamento programado**.
3. **Fila Priorizada & Revisão Humana:** enfermeiro/médico vê fila ordenada, abre o card **"Por que esta prioridade?"** (regra YAML + critério/página do protocolo + frase literal clicável + campos `NÃO INFORMADO` destacados) e **confirma ou reclassifica com justificativa obrigatória** (registrada no log).
4. **Teleconsulta Integrada com Copiloto Protocolar:** chamada **Jitsi** embutida no episódio (com botão *"Conexão fraca → só áudio"*). Painel lateral exibe: resumo com citações literais, checklist de perguntas faltantes, **cards de Protocolo MS via BM25 (arquivo + página exata)** e notas do profissional → botão **"Gerar rascunho SOAP + Plano ao Paciente"** (travado contra exame físico não informado!) → revisão humana, carimbo **Res. CFM 2.454/2026**, aprovação e botão **"Copiar SOAP para PEC (SIGTAP 03.01.01.025-0)"** / **"Exportar JSON LEDI"**.
5. **Pós-Consulta Ativo & Fechamento de Ciclo:** paciente recebe **Cartão de Cuidados** aprovado em linguagem simples (orientações, sinais de alarme e prazo definido pelo médico). No check-in (**Tempo de Demonstração** no MVP):
   * **Piora / sinal de alarme** → re-triagem automática reabre caso **Amarelo/Vermelho** na fila vinculado ao atendimento anterior.
   * **Barreira prática** (*"não consegui pegar o remédio"*) → gera **tarefa atribuída à equipe/ACS** na fila.
   * **Sem resposta** → permanece pendente ("silêncio ≠ melhora").

### Papel Exato da IA (LLM vs. Regra Fixa vs. Humano)

| Camada | O que faz | O que é PROIBIDO fazer |
|---|---|---|
| **LLM (Claude — JSON schema)** | Extrai sintomas, tempo, contexto e barreiras da linguagem livre com citação literal obrigatória; rascunha resumo pré-consulta, rascunho SOAP a partir das notas do médico e versão leiga do plano aprovado. | Diagnosticar, prescrever, calcular probabilidade de doença, decidir cor/modalidade ou enviar mensagem ao paciente sem aprovação. |
| **Busca Lexical (BM25)** | Recupera trechos oficiais nos 3 PDFs do MS (CAB 28, Dengue MS, PCDT HAS 2025 / Saúde Mulheres) com nome do arquivo e página exata. | Inventar texto ou citar fonte fora do repositório curado. |
| **Regras Determinísticas (Python/YAML)** | Mascaramento PII pré-LLM; checagem de ancoragem textual + negação/sujeito/ausência (`não informado ≠ nega`); bloqueio de pedidos de prescrição e *prompt injection*; cor CAB 28 + matriz Tele vs. Presencial vs. 192 (incl. Amarelo = presencial e crônico >180d); re-triagem e criação de tarefas no pós-consulta; log append-only com hash encadeado. | Substituir avaliação clínica (sempre sobrescritível por decisão humana justificada). |
| **Profissional Humano** | Confirma ou reclassifica prioridade/modalidade com justificativa; conduz a teleconsulta; decide diagnóstico, exame e prescrição; edita e aprova SOAP e plano pós-consulta; executa/encerra tarefas de barreira. | — (autoridade clínica exclusiva). |

### Escopo Exato de MVP de 60h (5 telas — aproveitando 100% do esqueleto)
1. **Tela 1 — Entrada do Paciente / Modo Assistido (Mobile-first):** banner de protótipo não validado, seletor *Paciente vs. Familiar/ACS* (com registro de autoria), consentimento granular + botão *"Prefiro atendimento humano sem IA"*, escolha das 3 linhas, texto livre e perguntas de segurança com botões grandes (*Sim / Não / Não sei*).
2. **Tela 2 — Orientação Imediata & Cartão Pós-Consulta (Mobile-first):** resposta de encaminhamento (ou tela vermelha imediata 192/UPA com recusa segura), entrada na chamada Jitsi quando elegível, e após aprovação médica o Cartão de Cuidados + botão **"Simular Check-in (Tempo de Demonstração)"**.
3. **Tela 3 — Fila de Acolhimento & Tarefas da Equipe (Desktop Profissional):** fila priorizada por CAB 28 + badges de modalidade + aba/filtro de **Tarefas Pós-Consulta (piora clínica / barreira prática)**; card **"Por que esta prioridade?"**, citações literais destacadas, campos `NÃO INFORMADO` e controle de Confirmar / Reclassificar com justificativa.
4. **Tela 4 — Sala de Teleconsulta & Copiloto (Desktop Profissional):** Jitsi embarcado (com toggle *"Só áudio"*) + painel lateral com 3 abas enxutas: *Dossiê & Evidências*, *Protocolos MS (BM25 + página)* e *Notas → SOAP & Plano* (com trava de evidência, carimbo CFM 2.454/2026, aprovação humana, *"Copiar para PEC + SIGTAP 03.01.01.025-0"* e *"Exportar JSON LEDI"*).
5. **Tela 5 — Drawer de Auditoria, LGPD & Benchmark (1 clique):** payload PII-masked enviado à LLM, cadeia de hash verificada, trilha de decisões humanas, seletor explícito `Live / Replay (Contingência)` e resumo real da bateria de 30 casos sintéticos.

*Explicitamente FORA das 60h (declarado na banca):* integração live com PEC/RNDS, WhatsApp Business pago, transcrição de áudio ao vivo na chamada, OCR de receitas/exames, assinatura digital ICP-Brasil, sync offline completo e dashboard gerencial complexo.

### A Métrica Única (sem inventar resultado)
* **Métrica única:** **Taxa de Concordância Segura de Pré-Triagem e Encaminhamento (com Meta Crítica: 0% de Subtriagem em Casos Graves)** — proporção de episódios sintéticos em que *(Prioridade CAB 28 + Modalidade Tele/Presencial/192)* coincide com o gabarito clínico sem nenhum falso negativo em *red flags*.
* **Protocolo honesto de medição:** bateria de **30 casos sintéticos** (10 por linha clínica, **separados** dos 3 casos da demo, gabaritados por João Pedro antes do teste) cobrindo típicos, incompletos (`NÃO INFORMADO`), negação (*"não tenho falta de ar"*), sujeito terceiro (*"meu pai teve infarto"*), regra dos 180 dias, alertas críticos (Dengue Grupo C, pielonefrite, dor torácica) e *prompt injection*. Reportar o percentual **realmente obtido** + custo médio real de tokens observado na bateria, separando o que foi **medido no benchmark sintético** do que é **hipótese para piloto observacional**.

### Divisão de Tarefas por Integrante
* **Pedro (Low-code / Integração / Orquestração):** adaptar o esqueleto FastAPI, orquestrar o pipeline ponta a ponta (PII → Claude JSON → validador → regras YAML → BM25 nos 3 PDFs), integrar Jitsi embarcado + geração SOAP/plano + botão copiar PEC/SIGTAP + export JSON LEDI, configurar cache `record/replay`, fazer deploy estável e validar todos os acessos entregues à banca.
* **Bruno (UX / UI / Frontend / Vídeo):** desenhar e construir as 5 telas em HTML/Tailwind com foco em simplicidade mobile-first (botões grandes, linguagem clara, Modo Assistido), card de explicabilidade sem poluição visual, sala de teleconsulta limpa, gravar/editar o **vídeo ≤2 min** e diagramar os 8 slides do pitch.
* **Eduardo (Negócios / Backend / QA & Governança):** implementar o motor de estados/regras YAML (CAB 28 + matriz tele-elegibilidade + 180d + tarefas pós-consulta + Tempo de Demonstração), reforçar o validador (negação, sujeito terceiro, campos `NÃO INFORMADO`, bloqueio de *prompt injection*), rodar a bateria dos 30 casos + medição real de tokens/custo, auditar conformidade LGPD/CFM 2.454/2026, redigir o **resumo executivo de 1 página**, montar o modelo de sustentabilidade (SUS Digital + Portaria 3.493 + Unimed Goiânia) e conduzir o ensaio da arguição.
* **João Pedro (Medicina / Protocolos SUS / Validação Sintética):** selecionar e limpar os 3 PDFs oficiais do MS para o BM25 (CAB 28, Manual Dengue MS, PCDT HAS 2025 / Saúde das Mulheres), especificar critérios clínicos, perguntas obrigatórias e matriz tele vs. presencial (garantindo Amarelo = presencial e regra 180d), criar os **30 casos sintéticos gabaritados** + os **3 casos de demo**, revisar toda a linguagem ao paciente e sinais de alarme, e ancorar as respostas clínicas na banca.

### Cronograma até 05/12 às 09h *(colchão de 2h antes da entrega oficial às 11h)*

| Janela | Marco / Entregas | Donos |
|---|---|---|
| **02/12 — 21h às 01h (4h)** | **Freeze de escopo & contratos:** fechar 3 linhas clínicas, perguntas fixas, tabela YAML (CAB 28 + tele + 180d), schema JSON, wireframes das 5 telas e download dos 3 PDFs oficiais do MS. | Todos |
| **03/12 — 08h às 14h (6h)** | **Núcleo de entrada + motor:** pipeline PII→LLM→validador reforçado→YAML + índice BM25 (Pedro/Eduardo); Telas 1 e 2 mobile + Modo Assistido (Bruno); 15 primeiros casos sintéticos (João Pedro). | Pedro, Eduardo, Bruno, João Pedro |
| **03/12 — 14h às 21h (7h)** | **Fluxo ponta a ponta (Gate 1 às 21h):** Telas 3, 4 e 5 (Bruno); Jitsi + SOAP/plano + copiar PEC/LEDI (Pedro); reclassificação + pós-consulta/tarefas + auditoria hash (Eduardo); fechar 30 casos + gabarito + 3 casos demo (João Pedro). **Teste completo de 1 caso às 21h.** | Todos |
| **04/12 — 08h às 14h (6h)** | **Benchmark real & blindagem:** rodar bateria dos 30 casos sintéticos, zerar falsos negativos em *red flags*, validar negação/sujeito/ausência/*prompt injection*, medir custo real de tokens; polir UX mobile e checar páginas BM25. | Eduardo, Pedro, João Pedro, Bruno |
| **04/12 — 14h às 18h (4h)** | **Feature Freeze (18h) & Deploy:** testar Jitsi entre 2 dispositivos em 4G/Wi-Fi; gravar cache `record/replay`; publicar URL estável e testar credenciais de jurado; fechar resumo executivo (1 pág.) e esqueleto dos 8 slides. | Pedro, Eduardo, Bruno |
| **04/12 — 18h às 23h (5h)** | **Vídeo ≤2 min & slides finais:** gravar/editar vídeo de demonstração (também Plano B), inserir números reais da bateria no pitch e no resumo executivo, conferir declarações do edital (pré-existente vs. feito no evento). | Bruno, Eduardo, João Pedro |
| **05/12 — 07h às 09h (2h)** | **Smoke test & pacote fechado às 9h:** testar link do MVP em aba anônima e celular 4G, validar logins, salvar cópia local dos slides + vídeo (notebook + pen drive) e **congelar código**. *(09h–11h: submissão oficial sem correria; 11h–13h: 3 ensaios cronometrados de 8 min + arguição).* | Todos |

### Plano B (3 camadas transparentes)
1. **Falha/latência da API LLM:** alternar para o modo `Replay` já presente no esqueleto, exibindo tarja clara *"Modo Replay — contingência de rede"*.
2. **Queda de Wi-Fi ou bloqueio WebRTC/Jitsi na FM-UFG:** rodar instância local via roteador 4G/5G dedicado **ou**, se WebRTC falhar no auditório, exibir o vídeo gravado em alta definição (≤2 min) narrando ao vivo com total transparência (nunca simular chamada ao vivo sobre vídeo).
3. **Falha de nuvem/projetor:** slides em PDF + PPTX offline em dois notebooks + pen drive.

---

## 5. O que NÃO Fazer (10 Armadilhas que Custam Pontos)

1. **NÃO dizer que "Goiânia já tem teleconsulta por 0800 e WhatsApp"** — era agendamento e foi suspenso em 01/11/2026 (MPGO/TCM-GO).
2. **NÃO mandar paciente "Amarelo" (CAB 28) para teleconsulta por padrão** — erro clínico sério diante do médico de família.
3. **NÃO chamar RapidFuzz de "verificador anti-alucinação 100% / zero alucinação"** — diga **verificador de ancoragem textual + regras explícitas de negação, sujeito e ausência**.
4. **NÃO usar TeleNordeste (teleinterconsulta) como prova de teleconsulta direta**, nem aplicar o **absenteísmo estadual (26%/34%)** à UBS, nem chamar o sistema nacional atual de **SISAB** (agora é **Siaps**).
5. **NÃO exibir diagnósticos, probabilidades de doença, prescrições ou "renovação automática de receita"** — viola o limite conceitual do edital e a Res. CFM 2.454/2026.
6. **NÃO esquecer a regra dos 180 dias presenciais em crônicos (CFM 2.314/2022)**, nem afirmar que "supervisão humana dispensa Anvisa (RDC 657/2022)" ou que "mascarar CPF anonimiza relato clínico na LGPD".
7. **NÃO inchar o MVP de 60h** com >3 linhas clínicas, transcrição de áudio ao vivo, OCR de exame, sync offline completo ou dashboard de gestão complexo.
8. **NÃO inventar resultados clínicos nem ROI** ("reduz X% das UPAs") — diferenciar nitidamente resultado medido nos 30 casos sintéticos vs. hipótese para piloto observacional.
9. **NÃO encenar "alucinação forjada" na demo** nem ocultar modo `Replay` / `Tempo de Demonstração` nem omitir os módulos preexistentes do esqueleto.
10. **NÃO criar uma fila digital sem dono nem esquecer quem não sabe usar celular** — sem Modo Assistido, pactuação de equipe e cópia imediata de SOAP para o PEC, o gestor SUS veta por inviabilidade.

---

## 6. As 10 Perguntas Mais Difíceis da Banca (e a Melhor Resposta Curta)

1. **[Médico / CRM] "Isso não viola a Resolução CFM 2.454/2026 (IA em medicina), que acabou de entrar em vigor?"**
   > **Resposta:** "Pelo contrário, desenhamos o fluxo para cumpri-la: a IA é estritamente consultiva — não diagnostica, não prescreve e não define a cor da triagem. Há transparência e direito de recusa pelo paciente, autonomia total do profissional para reclassificar e rejeitar rascunhos, mascaramento prévio de identificadores e carimbo automático no prontuário registrando o uso de IA."

2. **[Especialista em IA] "Matching lexical (RapidFuzz) não detecta negação, sujeito ('meu pai teve infarto') nem temporalidade. Como vocês garantem que não há distorção?"**
   > **Resposta:** "Por isso não chamamos isso de 'zero alucinação mágica'. Além da ancoragem literal obrigatória, aplicamos validação explícita de negação, sujeito e ausência — um campo não citado aparece como `NÃO INFORMADO`, nunca como `nega` — e perguntas críticas de segurança têm entrada estruturada fixa, testadas na nossa bateria de 30 casos sintéticos."

3. **[Médico de Família / Simego] "O próprio Simego alertou em Goiânia para o risco de a telemedicina subestimar casos graves. E se um paciente grave ficar preso na fila digital?"**
   > **Resposta:** "Nossa métrica única ataca exatamente essa dor: **0% de subtriagem em casos críticos** nos testes. Aplicamos viés conservador: alerta vermelho dispara orientação imediata ao 192/UPA sem esperar fila, caso amarelo vai por padrão para presencial prioritário, e campo crítico ausente impede encaminhamento eletivo — além da revisão humana e do check-in pós-consulta como segunda rede."

4. **[Especialista em IA] "Se as regras YAML decidem a prioridade e a modalidade, por que usar LLM em vez de um formulário?"**
   > **Resposta:** "O cidadão real não chega em campos estruturados — ele escreve 'tô ruim da barriga e vomitei 4 vezes' ou 'não consegui pegar o remédio'. O LLM traduz essa linguagem livre para fatos verificáveis, prepara o resumo com citações e rascunha o SOAP e o plano leigo; as regras e o humano ficam com a decisão segura e auditável."

5. **[Gestor SUS] "Na UBS da periferia ou do interior, o idoso de 70 anos sem letramento digital vai ficar excluído?"**
   > **Resposta:** "Sabemos pela PNAD Contínua 2025 que 1 em cada 4 idosos não usa internet e pela TIC Domicílios que 87% das classes D/E só têm celular. Por isso não exigimos app nem login complexo, incluímos o **Modo Assistido** — onde familiar, recepção ou ACS registra informando quem falou e quem digitou —, modo só áudio na chamada e preservação total do fluxo presencial."

6. **[Gestor SUS] "Minha equipe já está no limite e não vai digitar tudo duas vezes nem adotar outro sistema fora do e-SUS PEC. Como opera na prática?"**
   > **Resposta:** "Não criamos demanda nova; organizamos a demanda espontânea que já trava a recepção e as UPAs, operando apenas com agenda pactuada da equipe ou central municipal de tele-APS. No Dia 1, o botão 'Copiar SOAP para PEC' já leva o código SIGTAP `03.01.01.025-0` para evitar retrabalho; na fase de integração, o payload JSON já segue o padrão da API LEDI do e-SUS APS rumo ao Siaps e à RNDS."

7. **[Jurídico / LGPD / Anvisa] "Mascarar CPF não anonimiza relato clínico. E enviar dados a uma API estrangeira? E o enquadramento como SaMD na Anvisa (RDC 657/2022)?"**
   > **Resposta:** "Concordo integralmente: mascaramento reduz exposição no MVP sintético, mas não anonimiza. Em produção no SUS, o tratamento exige definição municipal de base legal (LGPD arts. 11 e 23 — tutela da saúde/política pública), contrato de operador e modelo hospedado no Brasil ou em infraestrutura institucional (como o CEIA), já que somos agnósticos de LLM. E antes de uso assistencial real, o enquadramento sanitário sob a RDC Anvisa 657/2022 deve ser formalmente avaliado."

8. **[Médico de Família] "No cuidado de hipertensão e diabetes, vocês não estão criando teleconsulta infinita ou renovação automática de receita?"**
   > **Resposta:** "Nunca. Nenhuma receita é emitida ou renovada sem ato médico, e embutimos na regra de tele-elegibilidade o art. 6º §2º da Res. CFM 2.314/2022: se o paciente crônico está há mais de 180 dias sem avaliação presencial, o sistema sinaliza explicitamente a necessidade de consulta presencial."

9. **[Unimed Goiânia / Investidor] "Como isso se paga e qual é a tese fora do SUS?"**
   > **Resposta:** "O motor configurável por protocolo YAML atende dois mercados. No SUS (B2G), o município contrata por equipe/unidade alinhado ao **Programa SUS Digital (Portaria 3.232/2024)** e aos incentivos de **Vínculo e Qualidade (Portaria 3.493/2024)**. Na saúde suplementar (B2B — como operadoras e Unimed), licencia-se por carteira ou jornada como camada de triagem explicável, copiloto SOAP e pós-consulta ativa no PA Digital e na APS própria, contendo idas evitáveis ao PS físico."

10. **[Investidor / Banca Científica] "O que está comprovado hoje e qual o primeiro passo real após 05/12?"**
    > **Resposta:** "Hoje provamos funcionamento ponta a ponta e desempenho técnico sobre nossa métrica única nos **30 casos sintéticos** (zero subtriagem crítica e custo real de tokens medido). Impacto em fila de UBS ou UPA ainda é hipótese. O passo seguinte é um estudo observacional em *shadow mode* (sem interferir na conduta) em uma UBS parceira em Goiânia via CEIA Saúde/FM-UFG, sob aprovação ética e revisão de enfermeiros e médicos reais."
