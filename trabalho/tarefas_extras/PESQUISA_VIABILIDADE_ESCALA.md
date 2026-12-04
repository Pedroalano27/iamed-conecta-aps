# Pesquisa de Viabilidade de Implantação e Escalabilidade — AcolheAPS (04/12/2026)

- **Branch:** `pesquisa/viabilidade-escala-bruno` (criada a partir de `origin/dev` `8485efc`)
- **Roteiro:** `trabalho/tarefas_extras/TAREFA_BRUNO_VIABILIDADE_ESCALA.md` (Issue #24 · 10 temas)
- **Material canônico:** `trabalho/tarefas_extras/MATERIAL_CANONICO.md`
- **Critérios da banca:** Viabilidade de implantação (**15 pts**, 3º critério de desempate) + Escalabilidade e sustentabilidade (**10 pts**) = **25/100 pontos**.
- **Legenda:** `oficial` = estatística/norma de órgão oficial ou artigo científico · `medido` = ensaio reproduzível neste repositório com dados sintéticos · `estimado` / `hipótese` = projeção declarada como tal.
- **Data de acesso às fontes externas:** 04/12/2026.

---

## Volta 1 — Realidade das UBS e do paciente médio com hipertensão (Temas 1 e 2)

### Tema 1: Conectividade e equipamento das UBS no Brasil

#### Achados (fontes oficiais, acesso 04/12/2026)
1. **Total de UBS ativas e informatização (Censo Nacional das UBS 2024 — SAPS/MS, Fiocruz e Rede APS/Abrasco — `oficial`):**
   - **44.938 UBS** ativas mapeadas com adesão nacional em 2024; **94,6%** declararam algum acesso à internet e **87,3%** usam prontuário eletrônico (85,3% dos enfermeiros e 85,2% dos médicos).
   - **Gargalo real de qualidade da rede:** apenas **65,2%** das UBS têm internet considerada **adequada** para saúde digital (71,5% no Sul, 67,0% no Sudeste, 65,0% no Nordeste e apenas **49,6%** no Norte). **77,8%** têm rede em todos os consultórios e só **52,2%** dispõem de infraestrutura adequada para webconferências.
   - **Interoperabilidade ainda baixa fora da APS:** 69,8% compartilham dados eletronicamente dentro da própria APS, mas apenas 33,2% com a média complexidade e 7,2% com hospitais.
   - Fontes: [Rede APS / Abrasco — Censo Nacional das UBS 2024](https://redeaps.org.br/) · [Fiocruz — Censo Nacional das UBS](https://portal.fiocruz.br/) (acesso 04/12/2026).
2. **Equipamentos e capacitação (TIC Saúde 2024 — Cetic.br / NIC.br / CGI.br — `oficial`):**
   - **99%** das UBS reportam acesso à internet (97% por cabo/fibra nos estabelecimentos em geral) e **97%** registram dados dos pacientes em sistema eletrônico.
   - Uso de **tablets nas UBS** subiu de 44% (2023) para **53%** (2024), reforçando a viabilidade do modo assistido por ACS.
   - **Alerta de adoção:** apenas **23% dos médicos** e **23% dos enfermeiros** receberam algum treinamento em informática em saúde nos últimos 12 meses.
   - Fontes: [Cetic.br — TIC Saúde 2024](https://cetic.br/pt/pesquisa/saude/) · [CGI.br / NIC.br](https://www.cgi.br/) (acesso 04/12/2026).
3. **Revogação do Informatiza APS (`oficial` — correção importante no dossiê!):**
   - O programa **Informatiza APS** (Portaria GM/MS nº 2.983/2019) foi **formalmente revogado** pela **Portaria GM/MS nº 3.493, de 10 de abril de 2024**, que instituiu a nova metodologia de cofinanciamento da APS (enquanto investimentos de conectividade e saúde digital migraram para o **Programa SUS Digital** e parcerias MS/MCom com recursos do Fust).
   - Fontes: [Ministério da Saúde — Portaria GM/MS nº 3.493/2024](https://www.gov.br/saude/pt-br) (acesso 04/12/2026).

#### O que significa para nós (comparação com o código atual do AcolheAPS)
- **Forças já entregues no build:**
  - **Zero instalação na UBS:** a equipe usa o navegador do computador onde já abre o e-SUS PEC (`base/web/acolhe/` — HTML/CSS/JS puro, sem build pesado).
  - **Alarme 192 síncrono sem rede:** se o paciente marcar "Sim" em sinal de alarme, a tela de emergência (`tel:192`) abre localmente no navegador sem depender de rede nem de TTS (`base/web/acolhe/paciente.js`, testado em `fluxos.cjs`).
  - **Reenvio seguro sob rede oscilante:** o acolhimento gera `chave_idempotencia` em memória (`paciente.js:29`, `main.py:460-470`) para evitar casos duplicados se a conexão oscilar durante o POST.
  - **Falha fechada se a internet externa/LLM cair:** qualquer falha de LLM ou teto atingido salva o relato mascarado e sobe o caso para revisão manual (`main.py:363-377`). Áudios das perguntas fixas (`audio/manifest.json`) não dependem de serviço externo.
  - **Vídeo adaptado a banda restrita:** WebRTC limitado a `640×480` e cai automaticamente para **só áudio** quando não há câmera (`base/web/acolhe/videochamada.js:164, 183, 759`).
- **Buracos e riscos reais identificados:**
  1. **Sem modo offline verdadeiro:** `base/web/acolhe/sw.js` trata apenas notificações Push (sem cache de páginas nem fila offline/Background Sync). Se a UBS perder totalmente a conexão com a VM municipal, a tela web não carrega e o ACS em área rural sem sinal não registra o acolhimento até recuperar rede.
  2. **Quase metade das UBS (47,8%) sem estrutura adequada para webconferência:** ainda falta um botão explícito **"Entrar só com áudio (gasta menos internet)"** antes de iniciar a chamada (`videochamada.js` hoje só entra em só áudio quando não há câmera).
  3. **Dossiê desatualizado sobre Informatiza APS:** `VIABILIDADE_ESCALA_DOSSIE.md` §2 ainda citava *Informatiza APS* como fonte de financiamento ativa — precisa ser corrigido para **novo cofinanciamento APS (Portaria 3.493/2024) + SUS Digital / Fust**.
  4. **Baixa capacitação da equipe (só 23% treinados):** valida a necessidade do guia rápido de 2 minutos (`base/web/acolhe/guia.html`), da interface limpa sem jargão e do treinamento curto de 2 h previsto no piloto.

#### Ação proposta / executada
- **Atualizar `VIABILIDADE_ESCALA_DOSSIE.md`** (na Volta 5 consolidada): remover a citação desatualizada ao Informatiza APS como vigente, incluir os dados do Censo Nacional das UBS 2024 (65,2% internet adequada; 52,2% webconferência) e TIC Saúde 2024 (99% internet, 53% tablets, 23% treinamento), e registrar honestamente no plano de piloto que o modo offline do ACS e o botão explícito "só áudio" são prioridades de campo.

---

### Tema 2: O paciente médio com hipertensão no Brasil e inclusão digital

#### Achados (fontes oficiais, acesso 04/12/2026)
1. **Perfil epidemiológico e socioeconômico da HAS (PNS 2019 — IBGE/MS / SciELO — `oficial`):**
   - Prevalência geral em adultos (18+): **23,9%** (~38,1 milhões de brasileiros; 26,4% mulheres, 21,1% homens).
   - **Forte gradiente etário:** 2,8% (18–29 anos), 20,3% (30–59 anos), **46,9%** (60–64 anos), **56,6%** (65–74 anos) e **62,1%** (75+ anos); ~55% dos idosos têm HAS. Em Goiânia (Vigitel 2023, `trabalho/numeros/numeros_goiania.md`): **24,0%** dos adultos e **68,6%** em 65+ anos; **25,9%** não usam remédio.
   - **Forte gradiente de escolaridade:** **36,6%** entre pessoas **sem instrução ou com fundamental incompleto** (43,3% mulheres, 29,2% homens) vs. 20,4% (fundamental completo/médio incompleto), 15,4% (médio completo/superior incompleto) e 18,2% (superior completo).
   - **Dependência do SUS/UBS:** **66,1%** dos hipertensos são atendidos no SUS e **45,8%** relatam acompanhamento diretamente na **UBS** (com concentração ainda maior nas faixas de menor escolaridade e renda).
   - Fontes: [IBGE — PNS 2019](https://www.ibge.gov.br/estatisticas/sociais/saude/9160-pesquisa-nacional-de-saude.html) · [SciELO / Fiocruz — Hipertensão e desigualdades na PNS 2019](https://www.scielo.br/) (acesso 04/12/2026).
2. **Acesso a internet, smartphone e WhatsApp entre idosos 60+ (PNAD Contínua TIC 2023–2024 IBGE e TIC Domicílios 2024 Cetic.br — `oficial`):**
   - **PNAD Contínua TIC 2024 (IBGE):** uso de internet em pessoas de **60+ anos** saltou para **69,8%** (~24,5 milhões de idosos, ante 66,0% em 2023 e 24,7% em 2016); entre os conectados, **87,9% acessam todos os dias**. A posse pessoal de celular em 60+ chegou a **78,1%**. No conjunto de usuários brasileiros, **>98%** acessam pelo celular, **94,4%** fazem chamadas de voz/vídeo e **91,1%–92,0%** enviam mensagens de texto, voz ou imagem por apps como **WhatsApp**.
   - **TIC Domicílios 2024 (Cetic.br):** confirma **78%** de uso de celular entre 60+ anos, mas evidencia a exclusão residual: dos **29 milhões de desconectados** no Brasil, **48,2% têm 60 anos ou mais**, concentrados em baixa escolaridade (analfabetos / fundamental incompleto) e classes D/E. Além disso, muitos idosos que dizem "não usar a internet" usam **WhatsApp** funcionalmente (indicador ampliado Cetic.br), mas enfrentam barreiras de letramento digital em fluxos com login, senha, formulários longos ou instalação de apps.
   - Fontes: [IBGE — PNAD Contínua TIC 2023/2024](https://www.ibge.gov.br/estatisticas/sociais/trabalho/17270-pnad-continua.html) · [Cetic.br — TIC Domicílios 2024](https://cetic.br/pt/pesquisa/domicilios/) (acesso 04/12/2026).

#### Quem fica de fora — e como o AcolheAPS responde hoje
- **Quem fica de fora do autoatendimento digital:** cerca de **30% dos idosos (60+)** ainda estão desconectados (sobretudo baixa renda D/E e baixa escolaridade, justamente onde a prevalência de HAS chega a **36,6%**), além de idosos conectados que só dominam áudios/mensagens simples no WhatsApp e não conseguem instalar apps ou criar senhas.
- **Como o AcolheAPS reduz a exclusão no build atual:**
  1. **Zero app, zero conta, zero senha:** link pessoal direto no navegador (`cuidado.html#<token>`), entregável pelo balcão, cartaz QR ou WhatsApp/e-mail da UBS (`paciente.js`, `main.py`).
  2. **Modo assistido de 1ª classe (`quem_preenche`: `paciente`, `familiar`, `acs`):** um filho/cuidador ou o **ACS na visita domiciliar** (inclusive aproveitando os 53% de UBS com tablets) preenche em nome da pessoa, preservando a autoria na fila e na revisão (`paciente.html`, `identificacao.py`, `main.py`).
  3. **Via humana garantida sem barreira:** botão **"Prefiro que a equipe me ligue"** (`pedido_humano=True`, `main.py:354-360, 404-408`) permite pular o relato/IA e cria tarefa explícita para a Enfermagem ligar e fazer o acolhimento.
  4. **Baixa escolaridade e baixa visão:** tipografia *Atkinson Hyperlegible Next*, 1 pergunta por tela com ilustrações SVG, botões grandes (`>= 48px`), leitura em voz alta (**"Ouvir"** com áudio neural pré-gerado + fallback TTS), ditado por voz no relato e botão **"Não entendi"** (explicação em linguagem simples) (`paciente.html`, `paciente.js`, `styles.css`).
  5. **Barreira de deslocamento e silêncio:** paciente pode registrar barreira de acesso (transporte, mobilidade, trabalho, cuidador) gerando tarefa ao ACS (`main.py:731-759`); check-in sem resposta vira pendência automática de **busca ativa pelo ACS** (`main.py:558-566`).
- **Buracos e riscos reais:**
  - Ainda **não existe teste com pacientes idosos reais de baixa escolaridade** (somente dados sintéticos e revisão heurística Nielsen/WCAG — edital item 14).
  - A entrega do link por **WhatsApp oficial da UBS** ainda não está automatizada no MVP (hoje o link é copiado ou enviado por e-mail SMTP em `email_retorno.py`; no piloto, a integração com WhatsApp Business institucional ou entrega impressa/QR no balcão será essencial, dado que ~92% usam mensageria e muitos idosos não usam e-mail).
  - **Medo de golpe em links:** precisa manter o aviso antigolpe visível e nome da UBS no topo (`paciente.html`, `cuidado.html`), e o link sempre entregue por canal confiável da própria unidade.

#### Ação proposta / executada
- Consolidar no dossiê os números oficiais atualizados de **PNAD Contínua TIC 2024** (69,8% idosos conectados; 78,1% com celular; ~92% mensageria), **TIC Domicílios 2024** (48,2% dos 29 mi desconectados têm 60+ anos) e **PNS 2019** (36,6% HAS em baixa escolaridade; 66,1% atendidos no SUS), deixando explícita a lacuna de integração com WhatsApp oficial para o piloto.

---

---

## Volta 2 — Fluxo de trabalho da equipe e custo real para o município (Temas 3 e 4)

### Tema 3: Fluxo de trabalho da equipe na APS e integração com o e-SUS APS/PEC

#### Achados (fontes oficiais/científicas e auditoria de código, acesso 04/12/2026)
1. **Tempo de consulta na APS e sobrecarga das eSF (`oficial` / científico):**
   - Revisão sistemática de **67 países** publicada no *BMJ Open* (**Irving et al., 2017**) reportou duração média de consulta na atenção primária no **Brasil de 6,13 a 7,13 minutos** (estudos INRUD), muito abaixo do parâmetro de referência de ~15 minutos usado pela gestão e SBMFC, associando consultas muito curtas a maior *burnout* profissional, menor resolutividade em crônicos multimórbidos e piora na qualidade da prescrição.
   - A **PNAB 2017** (Portaria nº 2.436/2017) prevê de 2.000 a 3.500 pessoas adscritas por eSF, mas na prática muitas equipes operam acima de 3.000–4.000 usuários, enquanto a **Portaria GM/MS nº 3.493/2024** passou a vincular parte do repasse federal à qualidade e ao acompanhamento efetivo de crônicos (hipertensos, diabéticos, gestantes).
   - Fontes: [Irving et al., *BMJ Open* 2017 (PMC5734231)](https://pmc.ncbi.nlm.nih.gov/articles/PMC5734231/) · [RBMFC / SBMFC](https://rbmfc.org.br/) · [Portaria GM/MS nº 3.493/2024](https://www.gov.br/saude/pt-br) (acesso 04/12/2026).
2. **Arquitetura oficial de integração com o e-SUS APS / PEC e RNDS (`oficial`):**
   - O **e-SUS APS PEC** é o prontuário de registro oficial para produção no **SISAB** e cômputo dos indicadores de cofinanciamento (incluindo o **C5**).
   - Sistemas externos se integram ao e-SUS APS pelo padrão **LEDI (Layout e-SUS APS de Dados e Interface)** via **Apache Thrift** ou **APIs REST** (versões recentes do PEC com credenciamento local), e ao barramento nacional da **RNDS** via **RESTful HL7 FHIR R4** com autenticação **mTLS** e certificado digital **ICP-Brasil** (e-CNPJ/e-CPF).
   - Fontes: [e-SUS APS / LEDI — Ministério da Saúde / UFSC](https://sisaps.saude.gov.br/esus/) · [Guia oficial de integração RNDS (FHIR R4)](https://fhir.saude.gov.br/pt-BR/integracao.html) (acesso 04/12/2026).

#### O AcolheAPS tira ou põe trabalho? (auditoria real no build atual)
- **Contagem real de passos/cliques no build atual (`fila.html`, `caso.html`, `teleconsulta.html`, `app.js` — `medido no código`):**
  - **Enfermagem — revisão de acolhimento:** `1` clique na fila ordenada por risco → tela `caso.html` já traz resumo pré-consulta, sinais grifados com trecho literal, lacunas e divergências entre formulário e relato → `1` clique em **"Copiar SOAP para o PEC"** (`GET /api/acolhe/fila/{id}/exportar`). Total: **2 a 3 cliques** (ou +2 cliques se reclassificar prioridade).
  - **Médico — teleconsulta completa:** abrir caso (`1`) → abrir sala WebRTC (`1`) → admitir paciente (`1`) → iniciar gravação após dupla concordância (`1`) → encerrar e gerar automaticamente transcrição local + resumo médico + orientações (`1`) → revisar/marcar declaração (`1`) → aprovar (`1`) → publicar no link do paciente (`1`) → **"Copiar SOAP para o PEC"** (`1`, já incluindo `SIGTAP 03.01.01.025-0`, CIAP-2 `K86` sugerido e orientações aprovadas). Total: **~9 cliques**, eliminando digitar anamnese, evolução SOAP e receita de orientações do zero.
- **Integração e-SUS PEC / FHIR — o que existe de verdade hoje vs. o que falta:**
  - ✅ **Exportação SOAP estruturada para o PEC** (`base/app/pec.py` + `GET /api/acolhe/fila/{id}/exportar`): separa corretamente **S** (queixa + HDA + sinais referidos), **O** (apenas dados objetivos/PA), **A** (prioridade, justificativa e sugestão CIAP-2 `K86` a confirmar) e **P** (orientações aprovadas + recomendação presencial 180d pela CFM 2.314/2022), sem vazar telefone/e-mail.
  - ✅ **Exportação HL7 FHIR R4 mínima** (`base/app/fhir.py` + `GET /api/acolhe/fila/{id}/fhir`): gera `Bundle` (`collection`) com `Patient` (sem contato), `Encounter` (`VR`), `Observation` (PA LOINC `85354-9`/`8480-6`/`8462-4`) e `Condition` (`BRCIAP2 K86` / `BRCID10 I10`, `unconfirmed`).
  - ❌ **O que ainda põe atrito (buracos reais):**
    1. **Dois sistemas e um login extra:** no MVP há login separado por PIN e cópia/cola manual do SOAP no PEC (não há envio automático via API LEDI/Thrift nem consulta ao cadastro do cidadão por CPF/CNS no e-SUS).
    2. **Homologação RNDS pendente:** o `Bundle` FHIR R4 ainda não envia para a RNDS (exige credenciamento do município, certificado ICP-Brasil mTLS e perfis completos da RNDS).
    3. **Ganho líquido de minutos não medido em campo:** se a equipe demorar mais revisando rascunhos da IA do que escrevendo do zero, o sistema "põe trabalho". Por isso o painel já mede `mediana_min_ate_aprovacao`, `pct_rascunhos_aprovados_sem_edicao` e `pct_resumos_editados` (`base/app/painel.py:94-150`) — métrica central da fase piloto.

#### Ação proposta / executada
- Corrigir em `IMPLANTACAO_PILOTO_CUSTOS.md` (§6) a menção desatualizada de que "o FHIR mínimo está na fila do agente Escala" (pois `GET /api/acolhe/fila/{id}/fhir` já está implementado e testado em `base/tests/test_exportacao_fhir.py`) e detalhar o caminho real para o piloto (SSO municipal/e-SUS + API LEDI/Thrift do PEC + homologação RNDS mTLS).

---

### Tema 4: Custo real para o município (conta refeita sobre medições)

#### Parcelas medidas e cotadas (04/12/2026)

| Parcela | Valor | Origem / Status |
|---|---|---|
| **IA por acolhimento** (conversa guiada + extração, Maritaca `S5-br-sp`, 4,4 chamadas, 9.305 tok entrada / 3.374 tok saída) | **R$ 0,0170** | `medido` (`trabalho/entregas/medicoes/custo_2026-12-04.json`) |
| **IA por teleconsulta** (resumo médico + orientações, 2 chamadas, 2.192 / 3.608 tok; ASR e NER locais = R$ 0) | **R$ 0,0132** | `medido` (`trabalho/entregas/medicoes/custo_2026-12-04.json`) |
| **IA por diagnóstico situacional do território** (1 rodada/UBS, Maritaca `S5-br-sp`) | **R$ 0,0155** | `medido` (`trabalho/tarefas_extras/DIAGNOSTICO_MODELOS.md`: R$ 0,0465 / 3 UBS) |
| **IA por UBS/mês — cenário moderado** (300 acolhimentos + 60 teleconsultas + 4 diagnósticos/mês; check-in e 192 sem IA) | **R$ 5,95/mês** | `estimado sobre medição` (`300×0,017 + 60×0,0132 + 4×0,0155`) |
| **IA por UBS/mês — cenário intenso do dossiê** (1.600 hipertensos, 1 acolhimento/mês, 20% = 320 teleconsultas + 4 diagnósticos) | **R$ 31,48/mês** (~R$ 32/mês · R$ 0,24/hipertenso/ano) | `estimado sobre medição` (`1.600×0,017 + 320×0,0132 + 4×0,0155`) |
| **Servidor central compartilhado** (VM Linux Brasil: OCI São Paulo `VM.Standard.E4.Flex`, 4 vCPU, 8 GB RAM, 50 GB disco, 10 TB/mês egress incluídos) | **US$ 47,39/mês** (~**R$ 284/mês** ao câmbio conservador de R$ 6,00/US$, antes de tributos) | `cotado em tabela pública` (`trabalho/entregas/DEPLOY_ONLINE.md`, 04/12/2026; câmbio = `hipótese`) |
| **Custo mensal estimado de infraestrutura + IA por UBS** (sem contar manutenção/suporte de TI) | **~R$ 316/mês** (1 UBS piloto isolada) · **~R$ 60/UBS/mês** (10 UBS na mesma VM) · **~R$ 41/UBS/mês** (30 UBS se validado sob carga) | `estimado` (rateio da VM + cenário intenso de IA; capacidade máxima por VM depende de ASR/carga — ver Tema 8) |
| **Tira-dúvidas do paciente, tráfego TURN acima de 10 TB e horas de manutenção/suporte** | **Não medidos** | `não medido` (a medir no piloto; `ACOLHE_TETO_IA_MES` trava o teto mensal da IA) |

#### Comparação com custos reais do SUS (`oficial` SIH/SUS + SIGTAP)
1. **Internações evitáveis ligadas à HAS em Goiânia (SIH/SUS 2025 — `trabalho/numeros/numeros_goiania.json` — `oficial`):**
   - **Média dos 4 grupos ICSAP cardiovasculares:** **R$ 3.669,27 por AIH** (4.969 internações; R$ 18.232.601,64; 426 óbitos hospitalares).
   - **Por grupo (2025):** Angina (I20) = **R$ 4.006,97/AIH** (inclui procedimentos); Insuficiência cardíaca (I50, J81) = **R$ 4.138,57/AIH**; AVC/Cerebrovascular = **R$ 2.546,07/AIH** (192 óbitos).
2. **Internações por AVC e IAM no Brasil (SIH/SUS + microcusteio — `oficial` / científico, acesso 04/12/2026):**
   - **Infarto Agudo do Miocárdio (IAM, CID I21):** valor médio de AIH no SIH/SUS entre **R$ 5.764 e R$ 6.015** (2025/2026).
   - **AVC isquêmico (CID I63–I66):** valor médio corrigido de AIH em torno de **R$ 2.795**, porém estudos de microcusteio hospitalar (TDABC / DRG Brasil) mostram que a tabela SUS cobre apenas ~39%–50% do custo real, com mediana hospitalar real de **R$ 8.500 (casos leves)** a **R$ 32.000+ (casos graves/UTI)** e permanência média de ~8 dias.
   - Fontes: [SIH/SUS DATASUS — `trabalho/numeros/numeros_goiania.json`](../numeros/numeros_goiania.md) · [JBES / Faculdade Unimed / Microcusteio AVC](https://www.jbes.com.br/) (acesso 04/12/2026).
3. **Custo de uma consulta na APS (`oficial` SIGTAP / IPEA, acesso 04/12/2026):**
   - Na tabela **SIGTAP**, consulta médica APS (`03.01.01.006-4`) e teleconsulta na APS (`03.01.01.025-0`) registram valor facial **R$ 0,00** (o custeio vem do bloco de cofinanciamento da APS, não por procedimento; o valor histórico referencial de consulta especializada é R$ 10,00).
   - Estudos de custeio do **IPEA** e da literatura científica (*SciELO* / *Saúde em Debate*) mostram que **58% a 80%+ do custo efetivo da APS é folha de pagamento de pessoal**. Logo, o custo marginal de IA (**R$ 0,017–R$ 0,030 por episódio**) é irrisório diante do custo-minuto da equipe — o verdadeiro ROI operacional está em **economizar minutos de digitação do médico e da enfermagem** e ampliar o vínculo longitudinal.
   - Fontes: [SIGTAP / DATASUS](http://sigtap.datasus.gov.br/) · [IPEA — Custos da Atenção Básica](https://www.ipea.gov.br/) (acesso 04/12/2026).

#### Ordem de grandeza (explicitamente NÃO é promessa de impacto)
- **Apenas IA (`R$ 31,48/UBS/mês` = R$ 377,76/ano):** uma única AIH média de ICSAP cardiovascular em Goiânia (`R$ 3.669`) equivale a **~9,7 anos de IA** de uma UBS (e uma AIH de IAM a `R$ 5.764` equivale a **~15,3 anos**).
- **IA + VM compartilhada por 10 UBS (`~R$ 60/UBS/mês` = R$ 720/ano, antes de suporte/TI):** uma única AIH média de ICSAP equivale a **~5,1 anos** de operação da UBS (e um AVC grave real de R$ 32.000 equivale a **>44 anos**).

#### Ação proposta / executada
- Atualizar `VIABILIDADE_ESCALA_DOSSIE.md` (§2) e `IMPLANTACAO_PILOTO_CUSTOS.md` (§2) na consolidação da Volta 5 para substituir `"servidor: a cotar ❌"` pela cotação datada da OCI São Paulo (`US$ 47,39/mês`, ~R$ 284/mês a R$ 6,00/US$), incluir o custo medido do diagnóstico territorial (`R$ 0,0155`) e apresentar a tabela de custo total por UBS (IA + VM rateada) com ressalva clara de que manutenção/suporte seguem `não medidos`.

---

---

## Volta 3 — Financiamento, compras públicas no SUS e regulação de implantação (Temas 5 e 6)

### Tema 5: Financiamento e caminho de compra no SUS

#### Achados (fontes oficiais, acesso 04/12/2026)
1. **Novo Cofinanciamento Federal da APS (Portaria GM/MS nº 3.493/2024 — `oficial`):**
   - Substituiu o Previne Brasil e **revogou o Informatiza APS** (Portaria 2.983/2019). Passou a estruturar os repasses em componentes fixo, de vínculo/acompanhamento territorial e **Componente de Qualidade** (repasses mensais recalculados quadrimestralmente em faixas *ótimo, bom, suficiente ou regular*, com incentivo anual adicional às equipes).
   - No Componente de Qualidade, o **Indicador C5 (Cuidado da Pessoa com Hipertensão Arterial)** avalia 4 boas práticas: **(A)** consulta presencial ou remota a cada 6 meses; **(B)** aferição de PA a cada 6 meses; **(C)** 2 visitas domiciliares do ACS em 12 meses (intervalo ≥ 30 dias); e **(D)** peso e altura uma vez ao ano.
   - Fontes: [Ministério da Saúde — Portaria GM/MS nº 3.493/2024](https://www.gov.br/saude/pt-br) · [Conasems — Nota metodológica C5](https://www.conasems.org.br/) (acesso 04/12/2026).
2. **Programa SUS Digital (Portaria GM/MS nº 3.232/2024 e Portaria GM/MS nº 3.333/2024 — `oficial`):**
   - Instituiu incentivo financeiro federal de **custeio** (fundo a fundo, em parcelas) para transformação digital municipal e estadual — cobrindo telessaúde, prontuários interoperáveis (RNDS), análise de dados, segurança da informação e capacitação.
   - A liberação da 2ª parcela condiciona-se à entrega do **PAISD (Plano de Ação de Transformação para a Saúde Digital)** pactuado na CIB, que exige **diagnóstico situacional do território** e elevação do Índice Nacional de Maturidade em Saúde Digital (INMSD).
   - Fontes: [Ministério da Saúde — Programa SUS Digital](https://www.gov.br/saude/pt-br/composicao/seidigi/sus-digital) · [Conass — Portaria 3.232/2024](https://www.conass.org.br/) (acesso 04/12/2026).
3. **Consórcios públicos intermunicipais (Lei nº 11.107/2005 — `oficial`):**
   - Permitem que municípios de pequeno e médio porte compartilhem infraestrutura (ex.: 1 VM + equipe de suporte nível 2) e façam compras/contratações conjuntas com rateio de custo, reduzindo o custo por UBS.
   - Fonte: [Planalto — Lei nº 11.107/2005](https://www.planalto.gov.br/ccivil_03/_ato2004-2006/2005/lei/l11107.htm) (acesso 04/12/2026).
4. **Caminhos jurídicos de contratação no SUS (`oficial`):**
   - **Marco Legal das Startups — LC nº 182/2021 (arts. 12–15, CPSI — Contrato Público para Solução Inovadora):** modalidade especial de licitação baseada em *desafio/problema* (dispensando requisitos inviáveis para startups nascentes), permitindo testar a solução em ambiente real por **12 meses (+12)** com teto legal de **R$ 1.600.000,00** e celebrar **contrato de fornecimento posterior sem nova licitação** (até 24+24 meses) se o piloto cumprir metas.
   - **Lei nº 14.133/2021 (Nova Lei de Licitações) e Lei de Inovação (Lei nº 10.973/2004):** dispensa por valor (para implantações/pilotos pequenos), pregão/concorrência (para operação gerenciada em nuvem/suporte) ou encomenda tecnológica / parceria com ICT pública (como o CEIA Saúde / UFG). Inexigibilidade (art. 74 da Lei 14.133) só se aplica com demonstração rigorosa de inviabilidade de competição (não deve ser assumida como atalho).
   - **Código aberto (bem público):** licença aberta zera o custo de software para o município (que paga apenas nuvem/VM e eventual suporte).
   - Fontes: [Planalto — LC nº 182/2021](https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp182.htm) · [Planalto — Lei nº 14.133/2021](https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm) (acesso 04/12/2026).

#### O que significa para nós (forças, buracos e riscos)
- **Forças:**
  - Alinhamento duplo a fontes de recurso **vigentes** em 2024–2026: **C5 da Portaria 3.493/2024** (teleconsulta remota + busca ativa do ACS + acompanhamento semestral) e **SUS Digital (Portaria 3.232/2024)** (telessaúde + interoperabilidade FHIR + diagnóstico territorial alinhado ao PAISD).
  - **CPSI (LC 182/2021)** resolve exatamente a trava clássica de "como a prefeitura contrata uma solução ainda em validação clínica sem licitação tradicional engessada".
  - Código-fonte próprio e pilha aberta (Python/FastAPI/Docker) permitem adoção sem *lock-in* de licença.
- **Buraco real no repositório:** o projeto ainda **não possui arquivo `LICENSE` na raiz** (decisão pendente do Pedro entre Apache-2.0 e AGPL-3.0 — item V8/M5 do dossiê). Sem licença explícita, juridicamente o código é *all rights reserved* e um município não pode legalmente copiar/instalar como bem público.

#### Ação proposta / executada
- Atualizar `VIABILIDADE_ESCALA_DOSSIE.md` (§2 e §8) com o tripé de financiamento vigente (**Portaria 3.493/2024 C5 + SUS Digital 3.232/2024 + Consórcios Lei 11.107/2005**) e os caminhos reais de contratação (**CPSI LC 182/2021**, **parceria ICT/CEIA Lei 10.973/2004**, **Lei 14.133/2021** e **código aberto após criação do `LICENSE`**).

---

### Tema 6: Regulação que afeta a implantação (telessaúde e IA/SaMD)

#### Achados (fontes oficiais, acesso 04/12/2026)
1. **Telessaúde — Lei nº 14.510/2022 e Resolução CFM nº 2.314/2022 (`oficial`):**
   - A **Lei nº 14.510/2022** autoriza a telessaúde em todo o território nacional para todas as profissões da saúde regulamentadas, exigindo autonomia do profissional, consentimento livre e esclarecido, sigilo/LGPD e dispensa de inscrição secundária em conselho de outro estado.
   - A **Res. CFM nº 2.314/2022** (art. 6º, § 3º) autoriza o início da relação médico-paciente por teleconsulta desde que cumpridos critérios técnicos e éticos e garantido seguimento presencial em doenças crônicas (recomendação a cada 180 dias), além de registro em prontuário e assinatura digital **ICP-Brasil** em receitas/atestados.
   - Fontes: [Planalto — Lei nº 14.510/2022](https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2022/lei/l14510.htm) · [CFM — Resolução nº 2.314/2022](https://sistemas.cfm.org.br/normas/visualizar/resolucoes/BR/2022/2314) (acesso 04/12/2026).
2. **IA em Saúde e Software como Dispositivo Médico (Anvisa RDC nº 657/2022 e CFM nº 2.454/2026 — `oficial`):**
   - Pela **Anvisa RDC nº 657/2022** (art. 1º, § 2º), ficam **excluídos** do regime SaMD softwares de bem-estar, administrativos/financeiros ou que tratam apenas dados demográficos/epidemiológicos sem finalidade clínica individual.
   - Contudo, segundo o entendimento oficial da Anvisa (*Perguntas & Respostas da RDC 657/2022*), softwares que executam **triagem/classificação de risco** ou **suporte à decisão clínica (CDSS)** com impacto na conduta sobre pacientes **enquadram-se como SaMD**, sujeitos a classificação de risco (Classes I a IV), comprovação de validade clínica, gestão de risco, cibersegurança e **notificação ou registro na Anvisa** antes de uso assistencial de rotina.
   - A **Res. CFM nº 2.454/2026** (referenciada também na pesquisa de LGPD/Segurança do Eduardo) reforça que a IA atua apenas como apoio, mantendo a decisão clínica exclusivamente humana e vedando comunicação autônoma de diagnóstico ao paciente.
   - Fontes: [Anvisa — RDC nº 657/2022 e Q&A SaMD](https://www.gov.br/anvisa/pt-br) · [trabalho/tarefas_extras/PESQUISA_LGPD_SEGURANCA.md](PESQUISA_LGPD_SEGURANCA.md) (acesso 04/12/2026).

#### O que significa para nós (comparação com o build atual)
- **O que já está alinhado no código:**
  - **CFM 2.314/2022:** dupla concordância na transcrição (`videochamada.py`), aviso e orientação de acompanhamento presencial ≥ 180 dias sem bloquear o acesso inicial à teleconsulta (PR #22, `triagem.py`, `pec.py:83-87`), registro SOAP estruturado para o PEC (`pec.py`).
  - **CFM 2.454/2026 e Lei 14.510/2022:** consentimento explícito antes da coleta (`paciente.html`), IA nunca decide prioridade nem dose, aprovação explícita por versão e hash antes de qualquer envio ao paciente (`orientacoes.py`), e rótulo claro de **protótipo não validado clinicamente** (edital item 14).
  - **Separação de escopo regulatório (RDC 657/2022):**
    - A aba **Diagnóstico do Território** (`diagnostico_territorio.py`) trata apenas agregados epidemiológicos sem ação clínica individual → tende a **fora de SaMD** (art. 1º, § 2º).
    - Já o núcleo de **acolhimento/triagem e suporte à decisão clínica** (`triagem.py`, `extract.py`, `orientacoes.py`) **precisa passar por consulta formal de enquadramento na Anvisa (RDC 657/2022)** e validação clínica (CEP/CONEP + fase sombra) antes de sair de protótipo/pesquisa para operação clínica rotineira!
- **Limites explícitos (o que o sistema NÃO faz — edital item 26):**
  - Não emite prescrição médica nem atestado com assinatura ICP-Brasil (o médico continua prescrevendo no e-SUS PEC ou Prescrição Eletrônica CFM).
  - Não possui registro/notificação Anvisa hoje (previsto na Fase 0 do plano de piloto — `IMPLANTACAO_PILOTO_CUSTOS.md` §3).

#### Ação proposta / executada
- Atualizar `VIABILIDADE_ESCALA_DOSSIE.md` e `IMPLANTACAO_PILOTO_CUSTOS.md` para refletir a decisão clínica vigente do PR #22 (CFM 2.314/2022 art. 6º § 3º: 180 dias avisa e orienta presencial, sem bloquear teleconsulta) e deixar cristalina a distinção regulatória da **RDC 657/2022** entre o painel epidemiológico agregado e o módulo clínico sujeito a enquadramento SaMD antes do uso assistencial real.

---

## Volta 4 — Escala (1 UBS → Goiânia → Goiás) e Medição Real de Carga Local (Temas 7 e 8)

### Tema 7 — Escala: 1 UBS piloto → Goiânia → Estado de Goiás

#### Fontes oficiais consultadas (acesso em 04/12/2026)
- **IBGE — Censo Demográfico 2022 (População residente total e de 18+ anos):**
  - **Goiânia (GO):** **1.437.366 habitantes**, dos quais **1.124.734 adultos (18+ anos)** (`oficial`).
  - **Estado de Goiás (246 municípios):** **7.055.228 habitantes**, dos quais **5.323.988 adultos (18+ anos)** (`oficial`).
  - Fonte: [IBGE Cidades / Panorama Censo 2022](https://cidades.ibge.gov.br/brasil/go/goiania/panorama) (acesso 04/12/2026).
- **Censo Nacional das UBS 2024 (SAPS/MS, CONASS, CONASEMS, OPAS, Abrasco):**
  - No estado de **Goiás**, foram mapeadas **1.402 UBS** no escopo do censo, com **1.255 unidades respondentes válidas** integradas à base final (`oficial`).
  - Fonte: [Ministério da Saúde — Censo Nacional das UBS 2024](https://www.gov.br/saude/pt-br/composicao/saps/censo-das-ubs) / relatório estadual Goiás (acesso 04/12/2026).
- **Rede de APS em Goiânia (SMS Goiânia / CNES / PNCP 2024–2025):**
  - A APS de Goiânia organiza-se em **7 Distritos Sanitários** (Campinas-Centro, Leste, Noroeste, Norte, Oeste, Sudoeste e Sul), com cerca de **193 Equipes de Saúde da Família (eSF)** registradas em documentos de contratação da SMS no PNCP (2024–2025), distribuídas entre Unidades de Saúde da Família (USF) e Centros de Saúde (CS).
  - *Nota de honestidade:* a contagem exata de estabelecimentos varia conforme o recorte (cerca de **74–75 USF/CS** principais em informes operacionais até **~106–107 estabelecimentos de atenção básica** no CNES/auditorias); antes de qualquer contrato municipal, deve-se extrair a lista nominal vigente do CNES código `02` (`munic_res=520870`).
  - Fontes: [CNES DATASUS](https://cnes.datasus.gov.br/), [PNCP — SMS Goiânia](https://www.gov.br/pncp/pt-br) e [SES-GO — 246 municípios](https://www.saude.go.gov.br/) (acesso 04/12/2026).
- **Epidemiologia e desfechos SIH/SUS (`oficial`, `trabalho/numeros/numeros_goiania.md`):**
  - **Vigitel 2023 Goiânia:** **24,0%** dos adultos declaram HAS (**68,6%** nos 65+ anos).
  - **PNS 2019 Brasil (proxy para divisão SUS/UBS):** **23,9%** dos adultos com HAS; **66,1%** recebem assistência no SUS (**45,8%** em UBS).
  - **SIH/SUS 2025 (ICSAP ligadas à HAS — Portaria SAS/MS 221/2008):** **Goiânia** = **4.969 internações**, **R$ 18,2 milhões** em AIH, **426 óbitos hospitalares**; **Goiás** = **20.692 internações**, **R$ 62,4 milhões** em AIH, **1.777 óbitos hospitalares**.

#### Tabela de dimensionamento: 1 UBS → Goiânia → Goiás

> **Convenção explícita:** `oficial` = IBGE/MS/DATASUS/tabela pública OCI · `medido` = benchmark local deste repositório (`custo_2026-12-04.json`, `DIAGNOSTICO_MODELOS.md`, `DEPLOY_ONLINE.md`) · `estimado` / `hipótese` = projeção explícita, não prometida como resultado.

| Dimensão | 1 UBS piloto (referência) | Município de Goiânia | Estado de Goiás (246 municípios) |
|---|---|---|---|
| **Unidades / equipes** | 1 UBS (3 eSF, referência do dossiê) (`hipótese`) | ~75–107 unidades básicas / ~193 eSF em 7 Distritos Sanitários (`faixa reportada` — validar no CNES) | **1.402 UBS mapeadas** (**1.255 válidas**, Censo UBS 2024) (`oficial`) |
| **População adulta (18+)** | ~6.300 adultos (3 eSF × 3.000 × 70%) (`hipótese`) | **1.124.734** (Censo IBGE 2022) (`oficial`) | **5.323.988** (Censo IBGE 2022) (`oficial`) |
| **Hipertensos estimados (total / UBS-SUS)** | ~1.600 cadastrados na UBS (~300 ativos/mês na fase inicial) (`estimado`) | ~270 mil adultos com HAS (24,0% Vigitel); **~124 mil (UBS, 45,8%) a ~178 mil (SUS, 66,1%)** (`estimado`) | ~1,27 mi adultos com HAS (23,9% PNS); **~583 mil (UBS) a ~841 mil (SUS)** (`estimado`) |
| **Internações ICSAP-HAS (SIH/SUS 2025)** | *(não desagregado por UBS)* | **4.969 internações · R$ 18,2 mi · 426 óbitos** (`oficial`) | **20.692 internações · R$ 62,4 mi · 1.777 óbitos** (`oficial`) |
| **Arquitetura de infraestrutura** | **MVP atual:** 1 VM Linux Brasil (4 vCPU, 8 GB, 50 GB) com Docker Compose (API 1 worker + SQLite + NER + ASR CPU + Caddy + coturn) (`medido` em partes) | **Evolução obrigatória pós-piloto:** PostgreSQL gerenciado (estado + auditoria), Redis (cotas + sinalização WebRTC), 2–4 réplicas da API + pool dedicado de ASR/NER + TURN dimensionado (`hipótese` arquitetural) | **Federação por controlador LGPD:** instâncias próprias nos maiores municípios (Goiânia, Aparecida, Anápolis) + clusters regionais via **Consórcios (Lei 11.107/2005)** ou macrorregiões da SES-GO com Postgres/Redis/ASR (`hipótese`) |
| **Custo mensal de IA (Maritaca `S5-br-sp`, sobre `medido`)** | ~**R$ 5,10–6,50/mês** (300 ativos) até **~R$ 31,40/mês** (1.600 ativos, 20% teleconsulta + diagnóstico) (`estimado`) | 30% adesão UBS (~37 mil/mês): **~R$ 727/mês**; 100% UBS (~124 mil/mês): **~R$ 2.432/mês** (~R$ 29 mil/ano = 0,16% da AIH ICSAP-HAS) (`estimado`) | 30% adesão UBS (~175 mil/mês): **~R$ 3.430/mês**; 100% UBS (~583 mil/mês): **~R$ 11.430/mês** (~R$ 137 mil/ano = 0,22% da AIH ICSAP-HAS) (`estimado`) |
| **Custo mensal de infraestrutura** | **US$ 47,39/mês** OCI São Paulo (~**R$ 284/mês** a R$ 6/USD `hipótese`); rateada por 10 UBS ≈ **R$ 28/UBS/mês** | **~R$ 2.500–6.000/mês** em nuvem BR com Postgres+Redis+ASR (`hipótese`, não cotada) ou datacenter municipal | **Não cotado (`hipótese`)** — dezenas de mil R$/mês rateados por 1.255–1.402 UBS (ordem de dezenas de R$/UBS/mês) + equipe de sustentação N2 |

#### Capacidade de 1 VM de referência (combinando API + ASR medido em `DEPLOY_ONLINE.md`)
- **Hardware de referência cotado (`oficial` 04/12/2026):** OCI `VM.Standard.E4.Flex` São Paulo (2 OCPUs AMD = 4 vCPU, 8 GB RAM, 50 GB disco, 10 TB egresso/mês) = **US$ 47,39/mês** (~R$ 284/mês a R$ 6,00/USD `hipótese`).
- **ASR em CPU (`medido` em `DEPLOY_ONLINE.md`):** `faster-whisper small` = **1,50 min de áudio/min de CPU** (5,80 min de áudio/min de relógio em 4 threads); `base` = **4,28 min de áudio/min de CPU** (16,49 min/min de relógio).
- **Estimativa de quantas UBS cabem em 1 VM (`estimado` — depende da correção do gargalo de `audit.jsonl` do Tema 8):**
  - Considerando **10 min de áudio transcrito por teleconsulta** (`hipótese`) e ~320 teleconsultas/mês/UBS (~16/dia útil ≈ 2/hora útil/UBS), `small` em CPU suporta ~25–35 teleconsultas/hora em fila contínua (ou ~70–90/hora em `base`), ou seja, **5 a 15 UBS por VM** quanto à CPU de ASR (`estimado`).
  - **Limite real mais restritivo hoje:** não é o ASR nem o custo de IA — é a **arquitetura de processo único (SQLite + `audit.jsonl` linear + memória local)** demonstrada no Tema 8 abaixo!

---

### Tema 8 — Medição Real de Carga Local nesta Máquina (`LLM_PROVIDER=mock`, porta `8854`)

#### Melhoria segura realizada no código
- Em `base/tools/carga.py`, a porta `8800` era fixa no módulo. Adicionamos a opção CLI `--porta` (padrão `8800`, mantendo 100% de compatibilidade retroativa, validada em `1024..65535`) e testes unitários em `base/tests/test_carga_cli.py` (2/2 passando). Isso permitiu executar toda a bateria de carga isolada na **porta `8854`** (faixa segura `8850–8859`, sem tocar em nenhuma porta reservada).

#### Ambiente da medição local (04/12/2026, 19h52–20h00 BRT)
- **Máquina:** AMD Ryzen 7 7800X3D (8 núcleos físicos / 16 threads lógicos), **30,9 GB RAM**, Microsoft Windows 11 Pro (`10.0.26300`), Python **3.11.9**.
- **Configuração isolada:** servidor local efêmero em `127.0.0.1:8854`, SQLite + `audit.jsonl` temporários por rodada, `LLM_PROVIDER=mock`, `PII_EXIGIR_NER=0`, `ACOLHE_LEMBRETES_AUTO=0`, dados 100% sintéticos.

#### Resultados medidos (6 ensaios, 0 erros em todos)

| # | Ensaio (`tools/carga.py --porta 8854`) | Base inicial | Concorrência | Duração | Sucessos (Erros) | Entrada p50 / p95 | Fila p50 / p95 | Painel p50 / p95 | Vazão extrapolada |
|---:|---|---:|---:|---:|---|---:|---:|---:|---:|
| 1 | `--entradas-multi-ubs --acolhimentos 60 --concorrencia 8` | 0 | 8 | 0,998 s | 60 POST + 21 GET (0) | 120 / 171 ms | 90–95 / 131–146 ms | — | 3.605,5 /min |
| 2 | `--entradas-multi-ubs --acolhimentos 60 --concorrencia 30` | 0 | 30 | 1,084 s | 60 POST + 7 GET (0) | 465 / 564 ms | 204–465 / 440–605 ms | — | 3.320,5 /min |
| 3 | `--fila-painel` (1 UBS, 30 leituras cada) | 1.000 | 1 | — | 30 fila + 30 painel (0) | — | 302 / 357 ms | 276 / 339 ms | — |
| 4 | `--multi-ubs` (600 Centro + 400 Norte, 2 sessões simultâneas) | 1.000 | 2 | — | 60 fila + 60 painel (0) | — | 427–441 / 506–509 ms | 435–440 / 622–627 ms | — |
| 5 | `--carga-mista --acolhimentos 60 --concorrencia 8 --detalhar-painel` | 1.000 | 8 + 4 leitores | 18,362 s | 60 POST + 18 fila + 14 painel (0) | **2.275 / 2.780 ms** | 2.139–2.200 / 2.597–2.869 ms | **2.928–3.156 / 3.439–3.929 ms** | 196,1 /min |
| 6 | `--carga-mista --acolhimentos 60 --concorrencia 24 --detalhar-painel` | 1.000 | 24 + 4 leitores | 14,364 s | 60 POST + 9 fila + 6 painel (0) | **4.860 / 5.995 ms** | 2.727–4.257 / 4.716–5.099 ms | **6.230–6.642 / 6.665–6.853 ms** | 250,6 /min |

- **Verificações de segurança e integridade em todos os ensaios:**
  - Isolamento multi-UBS: **100% respeitado** (inclusive enviando a outra UBS no parâmetro `ubs` em todas as leituras de fila e painel).
  - Integridade da cadeia SHA-256 (`auditoria_integra: true`) e contagem final exata (`630` Centro / `430` Norte): **100% conferidas**.
  - Proteção contra abuso (cota compartilhada de 60 POST/min/IP): todas as sondas pós-ensaio receberam **HTTP 429** com `Retry-After` entre `42 s` e `60 s`.

#### Detalhamento interno do servidor em `GET /api/painel` sob carga mista (`--detalhar-painel`)

| Etapa interna do `GET /api/painel` | Ensaio 5 (c=8, n=14) p50 / p95 | Ensaio 6 (c=24, n=6) p50 / p95 |
|---|---:|---:|
| `copia_casos` (`_copiar_fila`, cópia profunda sob trava) | 767 / 1.144 ms | 1.303 / 3.064 ms |
| `leitura_e_filtro_auditoria` (`_registros_da_ubs`, lê `audit.jsonl` inteiro) | 995 / 1.367 ms | 1.163 / 2.692 ms |
| `verificacao_auditoria` (`audit.verificar_integridade`, relê e recalcula SHA-256) | 38 / 131 ms | 78 / 141 ms |
| **Total no servidor (`total_servidor`)** | **2.929 / 3.890 ms** | **6.017 / 6.843 ms** |

#### Diagnóstico exato dos gargalos (comprovados no código-fonte)
1. **Gargalo #1 — Escrita `O(N)` por evento em `base/app/audit.py:18-48` (efeito `O(N²)` acumulado):**
   - Ao comparar o Ensaio 1 (base vazia, c=8) com o Ensaio 5 (1.000 casos, c=8), os mesmos 60 acolhimentos saltaram de **0,998 s → 18,362 s** (**18,4× mais lentos**; entrada p50 de **120 ms → 2.275 ms**).
   - **Causa raiz exata no código:** toda chamada a `audit.registrar()` segura `_TRAVA` (`threading.Lock`) e chama `_ultimo_hash()` → `listar(1)` → `LOG.read_text(encoding="utf-8").strip().split("\n")[-1:]`. Ou seja, **cada único evento gravado lê e quebra em linhas o arquivo `audit.jsonl` inteiro do disco dentro de uma trava global!** Além disso, `GET /api/painel` lê o arquivo **duas vezes** (`_registros_da_ubs` e `verificar_integridade`).
   - **Correção cirúrgica futura (pós-MVP):** manter o último hash em memória (validado na inicialização) ou ler apenas a última linha por `seek` reverso; em escala municipal, gravar a auditoria em tabela append-only no **PostgreSQL**.
2. **Gargalo #2 — Serialização de escrita em processo único (`base/app/persistencia.py:14-60` + `_TRAVA_ESTADO`):**
   - Aumentar a concorrência de 8 → 30 na fila vazia (**3,75×**) não aumentou a vazão (3.605 → 3.321/min) e elevou o p50 em **3,86×** (120 → 465 ms). Na base de 1.000 casos, subir de 8 → 24 levou o painel a **p95 de 6,85 s**.
   - **Causa raiz:** SQLite em modo rollback journal padrão (`PRAGMA secure_delete = ON`, `BEGIN IMMEDIATE`), com verificação explícita de `PRAGMA data_version` que impede múltiplos workers (`BancoIndisponivel`), somado a cópia profunda da fila (`_copiar_fila`) sob trava em memória.
3. **Gargalo #3 — Componentes não incluídos neste ensaio `mock` (a medir com servidor dedicado):**
   - Latência de API externa de IA (Maritaca S5-br-sp: mediana **3,7 s** por chamada no acolhimento e **8,2 s** na teleconsulta — `custo_2026-12-04.json`, rodando em I/O paralelo);
   - Tempo de NER BERTimbau + ASR `faster-whisper` em CPU sob teleconsultas concorrentes;
   - Tráfego de relay TURN em 4G/Wi-Fi (`base/infra/online/medir_turn.py`, pendente de VM pública).

#### Ação proposta / executada
- Adicionado `--porta` em `base/tools/carga.py` + testes unitários em `base/tests/test_carga_cli.py`; resultados registrados aqui e incorporados em `trabalho/entregas/ESCALABILIDADE.md`.

---

*(Volta 5 em andamento — Temas 9 e 10, atualização de `VIABILIDADE_ESCALA_DOSSIE.md` / `IMPLANTACAO_PILOTO_CUSTOS.md`, "Slide 7 em 30 segundos" e "6 perguntas da banca".)*
