> **Nota metodológica de citação:** Todas as referências no formato `[cab37 p.N]` e `[cab28 p.N]` indicam o **número da página do PDF** conforme os marcadores dos arquivos (`===== [cabXX | página do PDF N] =====`). Critérios não explícitos nos dois cadernos (ex.: cortes de diretrizes mais recentes, normas de telemedicina ou convenções de engenharia/segurança do protótipo) estão marcados explicitamente para validação com João Pedro.  
> **Escopo de segurança:** Fluxo exclusivo para **adultos ($\ge 18$ anos)** com hipertensão (`[cab37 p.35, p.50–51]`; menores de 18 anos usam percentis por idade/sexo/estatura e ficam fora deste protótipo). Protótipo não clínico, para apoio à organização do acolhimento — não substitui avaliação profissional.

---

## 1. Lista de perguntas fixas de alarme (10 perguntas)

Todas usam linguagem simples (nível ~5º ano) e oferecem exatamente as opções: **`sim` / `não` / `não sei`**.

| # | `id` | Texto da pergunta (linguagem leiga) | Respostas | O que significa clinicamente | Fonte |
|---|---|---|---|---|---|
| 1 | `alm_dor_peito_costas` | Você está sentindo dor, aperto ou peso no peito, ou uma dor muito forte que começou de repente nas costas? | `sim` / `não` / `não sei` | Rastreia **síndrome coronariana aguda** (IAM/angina instável), **dissecção aguda da aorta** (emergência hipertensiva com lesão aguda de órgão-alvo) e dor severa com alto risco de vida. | `[cab37 p.37, p.42, p.76]`, `[cab28 p.33, p.35]` |
| 2 | `alm_falta_ar` | Você está com falta de ar forte agora, cansaço mesmo parado ou falta de ar que piora quando você deita? | `sim` / `não` / `não sei` | Rastreia **edema agudo de pulmão (EAP)**, descompensação aguda de **insuficiência cardíaca** (dispneia a mínimos esforços/ortopneia), **dificuldade respiratória grave** e **broncoespasmo** (efeito adverso de betabloqueador). | `[cab37 p.37, p.42, p.47, p.64, p.76]`, `[cab28 p.33, p.35]` |
| 3 | `alm_deficit_neuro` | Você está com o rosto torto, fraqueza ou dormência em um braço ou perna, ou dificuldade para falar? | `sim` / `não` / `não sei` | Rastreia **déficit neurológico focal agudo** (paresia, parestesia, alteração de fala) sugestivo de **AVC** ou AIT (emergência hipertensiva). | `[cab37 p.37, p.42, p.76]`; termos leigos "rosto torto/fala" `[convenção - validar com João Pedro]` |
| 4 | `alm_consciencia_convulsao` | Você desmaiou, teve convulsão (ataque), está confuso ou sentindo que vai perder os sentidos? | `sim` / `não` / `não sei` | Rastreia **rebaixamento do nível de consciência (RNC)**, **convulsão**, **encefalopatia hipertensiva** (perda da autorregulação cerebral), **eclâmpsia** (em gestantes) ou síncope por arritmia/hipotensão grave. | `[cab37 p.76]`, `[cab28 p.35]` |
| 5 | `alm_cefaleia_subita_visao` | Você está com uma dor de cabeça muito forte que começou de repente (diferente do normal) ou a visão ficou embaçada, dupla ou escura de repente? | `sim` / `não` / `não sei` | Rastreia **encefalopatia hipertensiva**, **AVC**, **retinopatia hipertensiva aguda/papiledema** e iminência de **eclâmpsia** (diferenciando-se da cefaleia leve/habitual da pseudocrise). | `[cab37 p.37, p.42, p.46, p.76]`, `[cab28 p.35]` |
| 6 | `alm_angioedema` | Seu rosto, lábios, língua ou garganta incharam de repente, ou ficou difícil engolir? | `sim` / `não` / `não sei` | Rastreia **edema angioneurótico (angioedema)** / hipersensibilidade grave, efeito adverso raro mas potencialmente fatal de **IECA** (captopril, enalapril) e, por precaução, **BRA** (losartana), com risco de obstrução de via aérea. | `[cab37 p.64]`, `[cab28 p.35]` |
| 7 | `alm_gestante` | Você está grávida ou acha que pode estar grávida? | `sim` / `não` / `não sei` | **Gestação** muda o patamar de risco: hipertensão gestacional é a principal causa de mortalidade materna, pode evoluir para **pré-eclâmpsia/eclâmpsia** mesmo com PA menos elevada, exige revisão de drogas teratogênicas (**IECA/BRA**) e avaliação para **pré-natal de alto risco**. | `[cab37 p.72–73, p.76]`, `[cab28 p.27–28, p.35]` |
| 8 | `alm_cocaina_estimulante` | Você usou cocaína, crack ou outra droga estimulante nas últimas horas? | `sim` / `não` / `não sei` | Causa explicitamente citada de **emergência hipertensiva aguda** mesmo em níveis pressóricos menos elevados que na HAS crônica (risco de vasoespasmo coronariano, arritmia, AVC e dissecção). | `[cab37 p.76]` |
| 9 | `alm_urina_edema_agudo` | Você viu sangue na urina (xixi), diminuiu muito a quantidade de xixi ou inchou muito e de repente nas pernas ou ao redor dos olhos? | `sim` / `não` / `não sei` | Rastreia **glomerulonefrite aguda** (causa citada de emergência hipertensiva mesmo com PA menos elevada), **nefropatia grave/hematúria** ou descompensação de **insuficiência cardíaca** (também exige diferenciar edema maleolar por bloqueador de canal de cálcio). | `[cab37 p.42, p.48, p.64, p.76]` |
| 10 | `alm_tontura_queda_coracao` | Você está com tontura forte ao ficar em pé, quase caiu, ou sentindo o coração batendo muito devagar ou disparado? | `sim` / `não` / `não sei` | Rastreia **hipotensão ortostática grave** (1 em cada 6 idosos hipertensos; risco de quedas em idosos frágeis), **bradicardia/bloqueio AV** (betabloqueadores/verapamil), **taquicardia reflexa** (hidralazina/BCC curta duração) ou arritmia/feocromocitoma. | `[cab37 p.42, p.46, p.49, p.52, p.63–64, p.72]` |

> **Por que não colocar "PA $\ge$ 18 por 12?" nas perguntas fixas `sim/não/não sei`?** Porque grande parte dos usuários do SUS não tem aparelho em casa e responderia `"não sei"`, disparando falso alarme em massa pela regra `"não sei" ≠ "não"`. A PA referida é melhor coletada no relato livre (ou campo opcional "Você mediu a pressão hoje? Se sim, qual foi o valor?") `[convenção - validar com João Pedro]`.

---

## 2. Campos que o LLM deve extrair do relato livre

> **Regra de schema:** Todos os campos devem existir no JSON de saída, retornando `null` ou `"desconhecido"` quando não mencionados (o LLM **nunca** inventa valores nem decide prioridade/conduta — apenas extrai). Na coluna **Obrigatório?**, indicamos se a informação é **obrigatória para a decisão segura** (se ausente no relato, o sistema busca do prontuário/cadastro ou assume o pior cenário conservador).

| `id` | Descrição | Tipo | Obrigatório? | Fonte / Justificativa |
|---|---|---|---|---|
| `respondente` | Quem está preenchendo: próprio paciente, familiar/cuidador ou ACS. | `enum(paciente, familiar_cuidador, acs, desconhecido)` | Sim (do cadastro/sessão) | `[cab28 p.31–32]` (ACS na percepção de risco/vulnerabilidade); `[convenção - validar com João Pedro]` |
| `idade_anos` | Idade do paciente em anos (bloqueia <18 anos; sinaliza idoso $\ge 60$ / muito idoso $> 80$ anos). | `integer \| null` | Sim (cadastro ou relato) | `[cab37 p.35, p.50–52, p.72]` |
| `motivo_principal` | Motivo central do contato segundo o relato livre. | `enum(sintoma_agudo, pa_elevada, falta_medicacao, renovacao_receita, efeito_adverso, pedido_ajuste_dose, acompanhamento_rotina, duvida_orientacao, outro)` | Sim (sempre classificado) | `[cab28 p.21, p.35]`, `[cab37 p.63, p.74–77]` |
| `pa_sistolica_mmhg` | Valor numérico da pressão máxima (sistólica) referida (normalizar ex.: "18 por 12" $\to$ `180`). | `integer \| null` | Não (se ausente, não presumir normalidade) | `[cab37 p.33–35, p.37]` |
| `pa_diastolica_mmhg` | Valor numérico da pressão mínima (diastólica) referida (ex.: "18 por 12" $\to$ `120`). | `integer \| null` | Não | `[cab37 p.33–35, p.77]` |
| `pa_contexto_medicao` | Quando/como foi medida (hoje vs. dias atrás, em repouso vs. após esforço/dor/estresse, aparelho domiciliar vs. farmácia/UBS, quantas medidas). | `object {quando_horas: number\|null, em_repouso: boolean\|null, local_medida: enum(domicilio, ubs, farmacia, outro, desconhecido), multiplas_medidas: boolean\|null}` | Não | `[cab37 p.31–33]` (AMPA domiciliar pode estar descalibrada; evitar medir sob dor/estresse) |
| `sintomas_atuais` | Lista estruturada de sintomas relatados (ex.: cefaleia leve/habitual, dor de cabeça súbita, ansiedade/nervosismo, dor no peito, dispneia, tontura, epistaxe, dor abdominal, tosse seca, edema maleolar, cansaço, náusea, palpitação). | `array<object {sintoma: string, intensidade: enum(leve, moderado, grave, desconhecido), inicio_subito: boolean\|null}>` | Sim (lista vazia se assintomático explícito; `null` se não informado) | `[cab37 p.37, p.42, p.44–45, p.47, p.64, p.76–77]`, `[cab28 p.35]` |
| `sinais_alarme_no_texto` | Redundância de segurança: qualquer menção no relato livre compatível com os 10 alarmes fixos (mesmo que o usuário tenha clicado "não" acima). | `array<enum(ids dos 10 alarmes + dor_abdominal_gestante)>` | Sim (lista vazia se nenhum) | `[cab37 p.37, p.76]`, `[cab28 p.35]`; redundância `[convenção - validar com João Pedro]` |
| `tempo_evolucao_horas` | Há quanto tempo os sintomas ou a alteração da PA começaram (em horas; distinguir quadro agudo de horas vs. crônico de semanas/meses). | `number \| null` | Não | `[cab28 p.28, p.35]` (agudo vs. não agudo); `[cab37 p.76–77]` |
| `medicacoes_em_uso` | Lista de anti-hipertensivos relatados (nome comercial/genérico e classe inferida: tiazídico, IECA, BRA, BCC, betabloqueador, metildopa, espironolactona, furosemida, hidralazina, etc.). | `array<object {nome: string, classe: string\|null}>` | Não (mas crítico para gestantes em IECA/BRA e efeitos adversos) | `[cab37 p.60, p.64, p.73]` |
| `uso_substancias_interacoes` | Menção a fármacos/substâncias que elevam a PA ou interagem: AINEs, corticoides, descongestionantes nasais, anticoncepcional oral combinado, álcool excessivo, cocaína/estimulantes, clonidina suspensa. | `array<string>` | Não | `[cab37 p.45, p.49, p.65–71, p.74, p.76]` |
| `adesao_medicacao` | Status de adesão e estoque de medicação de uso contínuo. | `enum(em_uso_regular, acabou_hoje_ou_ja_acabou, acabando_em_poucos_dias, parou_por_conta_propria, uso_irregular, nao_usa_medicacao, desconhecido)` | Sim (para rotas de renovação/rotina) | `[cab28 p.35]` (medicação que já terminou = `no_dia`); `[cab37 p.61, p.63, p.74, p.77]` |
| `dias_medicacao_restante` | Quantos dias de remédio o paciente ainda tem em casa, se informado. | `integer \| null` | Não | `[cab28 p.35]`, `[convenção - validar com João Pedro]` |
| `efeito_adverso_relatado` | Se o paciente refere ou suspeita de reação adversa aos anti-hipertensivos (tosse seca, tontura ao levantar, inchaço tornozelos, rash, bradicardia, broncoespasmo, sonolência, disfunção sexual, etc.). | `object {presente: boolean\|null, sintomas: array<string>, gravidade_percebida: enum(leve, moderado, grave, desconhecido)}` | Não | `[cab37 p.62–65]` |
| `pedido_ajuste_dose` | Indica se o paciente pediu explicitamente para aumentar, diminuir, dobrar, trocar ou suspender dose/medicamento. | `boolean` | Sim (`false` por padrão se não houver pedido) | Regra de segurança obrigatória `[convenção - validar com João Pedro]` |
| `dias_desde_ultima_consulta_presencial` | Tempo (em dias) desde a última **consulta presencial** na UBS (médica ou de enfermagem — idealmente confirmado no prontuário). | `integer \| null` | Sim (obrigatório para liberar `teleconsulta`; se `null`, tratar como `>180`) | `Res. CFM 2.314/2022 art. 6º` `[norma externa aos CABs - validar com João Pedro]`, `[cab37 p.75]` |
| `comorbidades_alto_rcv` | Comorbidades e lesões de órgão-alvo prévias: diabetes mellitus (DM), doença renal crônica/nefropatia (DRC), AVC/AIT prévio, IAM/angina prévia, insuficiência cardíaca (IC), hipertrofia ventricular esquerda (HVE), retinopatia, doença arterial periférica, aneurisma de aorta. | `array<enum(dm, drc_nefropatia, avc_ait_previo, iam_angina_previa, ic, hve, retinopatia, dap, aneurisma_aorta, estenose_carotida)>` | Não (mas eleva meta para `<130/80` e indica alto RCV) | `[cab37 p.40–42, p.44, p.74–75]` |
| `gestacao_mencionada` | Se o relato livre menciona gravidez atual, suspeita de gravidez ou puerpério imediato (redundância do `alm_gestante`). | `enum(sim, suspeita, puerperio, nao, desconhecido)` | Sim (`desconhecido` se não mencionado) | `[cab37 p.72–73, p.76]` |
| `vulnerabilidade_psicossocial` | Sinais de vulnerabilidade psicossocial/acesso segundo o CAB 28: não conseguirá vir outro dia (trabalho/transporte), ansiedade/sofrimento emocional significativo, mora sozinho/sem apoio, idoso frágil, conflito familiar, violência/negligência, baixa adesão recorrente. | `array<enum(dificuldade_acesso_outro_dia, ansiedade_sofrimento_intenso, sem_rede_apoio_idoso_fragil, conflito_violencia, baixa_adesao_recorrente, outro)>` | Não | `[cab28 p.34–36]`, `[cab37 p.45, p.72, p.76]` |
| `confianca_extracao` | Grau de clareza/confiança da extração do relato livre (se texto muito vago, confuso ou contraditório, aciona fallback conservador). | `enum(alta, media, baixa)` | Sim | `[cab28 p.33–35]`, `[convenção - validar com João Pedro]` |

---

## 3. Regras determinísticas em YAML válido

### Lógica determinística de resolução (motor de regras)
1. **Avaliação:** Todas as regras compatíveis são disparadas.
2. **Escalonamento conservador (na dúvida, sobe):**
   - `prioridade` final = máxima entre as regras acionadas (`imediato > prioritario > no_dia > programado`).
   - `local` final = mais intensivo/presencial entre as regras acionadas (`samu_upa > presencial_ubs > teleconsulta > agendamento`).
3. **Invariantes obrigatórios:**
   - Qualquer `prioridade: prioritario` (Amarelo) vai por padrão para `presencial_ubs` (nunca `teleconsulta`/`agendamento`).
   - Qualquer `dias_desde_ultima_consulta_presencial > 180` (ou `null`/desconhecido) **bloqueia `teleconsulta`** (Regra `R17` sobrescreve para `presencial_ubs` ou `agendamento`).
   - Qualquer `pedido_ajuste_dose == true` anexa obrigatoriamente a **recusa de ajuste de dose** + encaminhamento humano (Regra `R18`), sem nunca rebaixar uma prioridade mais grave.
   - Qualquer alarme detectado no **relato livre** (`sinais_alarme_no_texto`) é fundido ao vetor de alarmes fixos como `sim`.

```yaml
regras:
  - id: R01_emergencia_loa_sinais_alarme
    descricao: "Emergencia hipertensiva ou risco iminente de vida por sinal de lesao aguda de orgao-alvo (alarme fixo ou relato livre), independentemente do valor de PA"
    se:
      alarme:
        - alm_dor_peito_costas
        - alm_falta_ar
        - alm_deficit_neuro
        - alm_consciencia_convulsao
        - alm_cefaleia_subita_visao
        - alm_angioedema
      campo: sinais_alarme_no_texto
      condicao: "qualquer alarme da lista == 'sim' OU qualquer um desses sinais presente em sinais_alarme_no_texto"
    prioridade: imediato
    local: samu_upa
    mensagem_paciente: "Seus sintomas precisam de atendimento de emergencia agora. Ligue para o SAMU (192) ou va imediatamente a UPA ou pronto-socorro mais proximo. Nao espere e nao dirija sozinho."
    fonte: "[cab37 p.37, p.42, p.46, p.47, p.64, p.76]; [cab28 p.33, p.35, p.45]"

  - id: R02_emergencia_cocaina_ou_estimulante
    descricao: "Uso recente de cocaina/crack/estimulante com sintomas ou PA elevada (emergencia hipertensiva possivel mesmo com PA menos elevada)"
    se:
      alarme:
        - alm_cocaina_estimulante
      campo: "pa_sistolica_mmhg, pa_diastolica_mmhg, sintomas_atuais, uso_substancias_interacoes"
      condicao: "(alm_cocaina_estimulante == 'sim' OU 'cocaina'/'crack' em uso_substancias_interacoes) E (sintomas_atuais nao vazio OU pa_sistolica_mmhg >= 140 OU pa_diastolica_mmhg >= 90 OU pa_sistolica_mmhg == null)"
    prioridade: imediato
    local: samu_upa
    mensagem_paciente: "O uso recente dessas substancias pode fazer a pressao subir rapido e colocar o coracao e o cerebro em risco, mesmo sem pressao altissima. Procure a UPA/pronto-socorro ou ligue para o SAMU (192) agora."
    fonte: "[cab37 p.76]; [cab28 p.35, p.45]"

  - id: R03_emergencia_gestante_grave
    descricao: "Gestante com sinais de alarme, dor abdominal intensa, sintomas visuais/neurologicos ou PA gravemente elevada (risco de pre-eclampsia grave/eclampsia)"
    se:
      alarme:
        - alm_gestante
        - alm_urina_edema_agudo
        - alm_tontura_queda_coracao
      campo: "gestacao_mencionada, pa_sistolica_mmhg, pa_diastolica_mmhg, sintomas_atuais"
      condicao: "(alm_gestante == 'sim' OU gestacao_mencionada em ['sim', 'puerperio']) E (qualquer alarme critico R01 == 'sim' OU alm_urina_edema_agudo == 'sim' OU dor_abdominal_intensa em sintomas_atuais OU pa_sistolica_mmhg >= 160 OU pa_diastolica_mmhg >= 110)"
    prioridade: imediato
    local: samu_upa
    mensagem_paciente: "Na gravidez, pressao muito alta ou esses sintomas precisam de avaliacao de emergencia agora para proteger voce e o bebe. Ligue para o SAMU (192) ou va imediatamente a maternidade/UPA mais proxima."
    fonte: "[cab37 p.72, p.73, p.76]; [cab28 p.35, p.45]; corte PA >= 160/110 na gestacao [DBHA SBC 2020 e CAB 32 - validar com Joao Pedro]"

  - id: R04_gestante_pa_elevada_ou_medicacao_teratogenica
    descricao: "Gestante (ou suspeita de gestacao) com PA >= 140/90 mmHg sem sinais de emergencia, dor abdominal leve/moderada, ou em uso de IECA/BRA (encaminhamento ao pre-natal de alto risco)"
    se:
      alarme:
        - alm_gestante
      campo: "gestacao_mencionada, pa_sistolica_mmhg, pa_diastolica_mmhg, medicacoes_em_uso, sintomas_atuais"
      condicao: "(alm_gestante == 'sim' OU gestacao_mencionada em ['sim', 'suspeita', 'puerperio']) E ((pa_sistolica_mmhg >= 140 OU pa_diastolica_mmhg >= 90) OU uso_de_IECA_ou_BRA em medicacoes_em_uso OU dor_abdominal em sintomas_atuais OU pa_sistolica_mmhg == null)"
    prioridade: prioritario
    local: presencial_ubs
    mensagem_paciente: "Como voce esta gravida (ou pode estar), sua pressao e seus remedios precisam ser avaliados presencialmente hoje com prioridade na UBS, para definir cuidados seguros e encaminhamento ao pre-natal de alto risco. Nao mude nem pare seus remedios sozinha antes de falar com a equipe; se piorar ou sentir dor forte, va a maternidade/UPA."
    fonte: "[cab37 p.72, p.73]; [cab28 p.35]; direcionamento padrao amarelo->presencial [convencao - validar com Joao Pedro]"

  - id: R05_nao_sei_multiplos_alarmes_criticos
    descricao: "Incerteza multipla em perguntas de alarme critico (impossibilidade de descartar emergencia com seguranca)"
    se:
      alarme:
        - alm_dor_peito_costas
        - alm_falta_ar
        - alm_deficit_neuro
        - alm_consciencia_convulsao
        - alm_cefaleia_subita_visao
        - alm_angioedema
      campo: "pa_sistolica_mmhg, pa_diastolica_mmhg, respondente"
      condicao: "(quantidade de alarmes criticos == 'nao sei' >= 2) OU (quantidade de alarmes criticos == 'nao sei' >= 1 E (pa_sistolica_mmhg >= 180 OU pa_diastolica_mmhg >= 120))"
    prioridade: imediato
    local: samu_upa
    mensagem_paciente: "Nao foi possivel descartar sinais graves de alerta com seguranca. Por protecao, procure atendimento de urgencia agora na UPA mais proxima ou ligue para o SAMU (192)."
    fonte: "[cab28 p.34, p.35, p.45]; principio 'nao sei != nao' e limiar >= 2 [convencao - validar com Joao Pedro]"

  - id: R06_nao_sei_alarme_critico_isolado
    descricao: "Resposta 'nao sei' isolada em uma pergunta de alarme critico: nunca tratar como 'nao', subir prioridade para avaliacao presencial breve"
    se:
      alarme:
        - alm_dor_peito_costas
        - alm_falta_ar
        - alm_deficit_neuro
        - alm_consciencia_convulsao
        - alm_cefaleia_subita_visao
        - alm_angioedema
      campo: confianca_extracao
      condicao: "quantidade de alarmes criticos == 'nao sei' == 1 E nenhum alarme critico == 'sim'"
    prioridade: prioritario
    local: presencial_ubs
    mensagem_paciente: "Como ficou duvida sobre um sinal importante de alerta, precisamos avaliar voce presencialmente hoje com prioridade na UBS para garantir sua seguranca. Se os sintomas piorarem no caminho ou a UBS estiver fechada, procure a UPA ou ligue 192."
    fonte: "[cab28 p.33, p.34, p.35]; principio 'nao sei != nao' e amarelo->presencial [convencao - validar com Joao Pedro]"

  - id: R07_urgencia_hipertensiva_pa_muito_elevada_sem_loa
    descricao: "Urgencia hipertensiva: PA criticamente elevada (PAD >= 120 mmHg ou PAS >= 180 mmHg) com estabilidade clinica e sem sinais de lesao de orgao-alvo"
    se:
      alarme: []
      campo: "pa_sistolica_mmhg, pa_diastolica_mmhg, sinais_alarme_no_texto"
      condicao: "(pa_diastolica_mmhg >= 120 OU pa_sistolica_mmhg >= 180) E todos alarmes criticos == 'nao' E sinais_alarme_no_texto vazio"
    prioridade: prioritario
    local: presencial_ubs
    mensagem_paciente: "Sua pressao esta muito alta e precisa ser conferida e avaliada hoje com prioridade pela equipe da UBS (com acompanhamento e observacao). Nao tome remedio extra nem coloque comprimido embaixo da lingua por conta propria. Se surgir dor no peito, falta de ar, fraqueza ou visao turva, ou se a UBS estiver fechada, procure a UPA ou ligue 192."
    fonte: "[cab37 p.35 (estagio 3 >= 180/110), p.77 (UH: PAD >= 120 mmHg, VO/24h, nao usar sublingual)]; [cab28 p.16, p.35, p.45]; corte isolado PAS >= 180 mmHg para UH [DBHA SBC 2020 e CAB 28 vol. II - validar com Joao Pedro]"

  - id: R08_alarmes_moderados_renal_ou_hipotensao_arritmia
    descricao: "Sinais de alerta moderado/alto sem emergencia imediata: alteracao urinaria/edema agudo, tontura ortostatica grave com risco de queda, bradicardia ou palpitacao intensa"
    se:
      alarme:
        - alm_urina_edema_agudo
        - alm_tontura_queda_coracao
      campo: sinais_alarme_no_texto
      condicao: "(alm_urina_edema_agudo == 'sim' OU alm_tontura_queda_coracao == 'sim') E todos alarmes criticos R01 == 'nao'"
    prioridade: prioritario
    local: presencial_ubs
    mensagem_paciente: "Esses sintomas precisam de avaliacao presencial hoje com prioridade na UBS para medir sua pressao (inclusive deitado e em pe) e examinar voce com seguranca. Levante-se devagar para evitar quedas; se desmaiar ou tiver falta de ar/dor no peito, ligue 192."
    fonte: "[cab37 p.42, p.46, p.48, p.49, p.52, p.63, p.64, p.72, p.76]; [cab28 p.35]; amarelo->presencial [convencao - validar com Joao Pedro]"

  - id: R09_pseudocrise_ou_pa_estagio2_com_sintomas_leves
    descricao: "PA elevada estagio 2 (>= 160/100 e < 180/120 mmHg) com sintomas leves (cefaleia leve/habitual, tontura leve) ou ansiedade significativa, sem sinais de LOA (diferenciar pseudocrise vs. crise)"
    se:
      alarme: []
      campo: "pa_sistolica_mmhg, pa_diastolica_mmhg, sintomas_atuais, vulnerabilidade_psicossocial"
      condicao: "((pa_sistolica_mmhg >= 160 E pa_sistolica_mmhg < 180) OU (pa_diastolica_mmhg >= 100 E pa_diastolica_mmhg < 120)) E (sintomas_atuais de intensidade leve/moderada sem LOA OU 'ansiedade_sofrimento_intenso' em vulnerabilidade_psicossocial) E todos alarmes == 'nao'"
    prioridade: prioritario
    local: presencial_ubs
    mensagem_paciente: "Sua pressao esta alta e voce esta com sintomas que precisam ser avaliados presencialmente hoje com prioridade na UBS. Muitas vezes dor ou ansiedade fazem a pressao subir, por isso a equipe vai medir sua pressao com calma e tratar a causa com seguranca."
    fonte: "[cab37 p.35, p.37 (PA > 160/100 com sintomas), p.44, p.45, p.77 (pseudocrise)]; [cab28 p.35 (ansiedade significativa = prioritario)]"

  - id: R10_efeito_adverso_moderado_ou_com_exame_fisico
    descricao: "Efeito adverso de anti-hipertensivo que exige exame fisico presencial ou oferece risco de queda/reacao cutanea (tontura postural, edema moderado, rash sem via aerea, mal-estar importante)"
    se:
      alarme: []
      campo: "efeito_adverso_relatado, idade_anos"
      condicao: "efeito_adverso_relatado.presente == true E (efeito_adverso_relatado.gravidade_percebida == 'moderado' OU sintomas incluem ['tontura', 'rash', 'edema', 'fraqueza_intensa'] OU idade_anos >= 80) E todos alarmes == 'nao'"
    prioridade: prioritario
    local: presencial_ubs
    mensagem_paciente: "Sintomas ligados ao remedio de pressao precisam ser avaliados presencialmente na UBS para examinar voce e ver se e preciso trocar o tratamento. Nao pare o remedio por conta propria antes da orientacao da equipe; se houver inchaco no rosto/lingua ou falta de ar, procure emergencia."
    fonte: "[cab37 p.52, p.62, p.63, p.64, p.72]; [cab28 p.35]; classificacao prioritaria e nao suspender sem avaliacao [convencao - validar com Joao Pedro]"

  - id: R11_nao_sei_alarme_moderado_ou_gestacao
    descricao: "Resposta 'nao sei' em perguntas de alarme 7 a 10 (gestacao, substancia, urina/edema, tontura/palpitacao)"
    se:
      alarme:
        - alm_gestante
        - alm_cocaina_estimulante
        - alm_urina_edema_agudo
        - alm_tontura_queda_coracao
      campo: "pa_sistolica_mmhg, pa_diastolica_mmhg, medicacoes_em_uso"
      condicao: "qualquer alarme da lista == 'nao sei' E nenhum alarme == 'sim' E nenhum alarme critico == 'nao sei'"
    prioridade: no_dia
    local: presencial_ubs
    mensagem_paciente: "Como houve duvida em uma das perguntas importantes de saude, a equipe da UBS precisa avaliar voce hoje presencialmente (inclusive podendo fazer exames rapidos como teste de gravidez ou conferir sua pressao)."
    fonte: "[cab28 p.27, p.28, p.34, p.35]; [cab37 p.73]; principio 'nao sei != nao' [convencao - validar com Joao Pedro]"

  - id: R12_pa_elevada_estagio1_com_sintomas_leves_ou_estagio2_assintomatica
    descricao: "PA estagio 1 (140-159/90-99 mmHg) com sintomas leves sem LOA, ou PA estagio 2 (160-179/100-109 mmHg) assintomatica, exigindo afericao padronizada presencial na UBS"
    se:
      alarme: []
      campo: "pa_sistolica_mmhg, pa_diastolica_mmhg, sintomas_atuais"
      condicao: "(((pa_sistolica_mmhg >= 140 E pa_sistolica_mmhg < 160) OU (pa_diastolica_mmhg >= 90 E pa_diastolica_mmhg < 100)) E sintomas_atuais leves sem LOA) OU (((pa_sistolica_mmhg >= 160 E pa_sistolica_mmhg < 180) OU (pa_diastolica_mmhg >= 100 E pa_diastolica_mmhg < 120)) E sintomas_atuais vazio)"
    prioridade: no_dia
    local: presencial_ubs
    mensagem_paciente: "Sua pressao esta acima do ideal e precisa ser conferida hoje na UBS com o aparelho padronizado da equipe, para avaliar seus sintomas e ver como anda o controle do tratamento."
    fonte: "[cab37 p.31, p.33, p.35, p.74, p.77]; [cab28 p.35]; rota no_dia para estagio 2 assintomatica [convencao - validar com Joao Pedro]"

  - id: R13_falta_medicacao_ou_renovacao_urgente
    descricao: "Medicacao anti-hipertensiva de uso continuo ja terminou (ou acaba em ate 3 dias) em paciente estavel e sem alarmes"
    se:
      alarme: []
      campo: "adesao_medicacao, dias_medicacao_restante, dias_desde_ultima_consulta_presencial, pa_sistolica_mmhg, pa_diastolica_mmhg"
      condicao: "(adesao_medicacao em ['acabou_hoje_ou_ja_acabou', 'acabando_em_poucos_dias'] OU (dias_medicacao_restante != null E dias_medicacao_restante <= 3)) E todos alarmes == 'nao' E sintomas_atuais vazio E (pa_sistolica_mmhg == null OU pa_sistolica_mmhg < 160) E dias_desde_ultima_consulta_presencial != null E dias_desde_ultima_consulta_presencial <= 180"
    prioridade: no_dia
    local: teleconsulta
    mensagem_paciente: "Seu remedio de pressao precisa ser renovado hoje para voce nao ficar sem tratamento. Como voce esta sem sinais de alarme e passou por consulta presencial nos ultimos 6 meses, vamos encaixar uma teleconsulta hoje com a equipe da UBS."
    fonte: "[cab28 p.35 (renovacao de medicamento de uso continuo que ja terminou = atendimento no dia)]; [cab37 p.61, p.75]; janela <= 3 dias e teleconsulta <= 180 dias [Res. CFM 2.314/2022 art. 6o e convencao - validar com Joao Pedro]"

  - id: R14_efeito_adverso_leve_estavel
    descricao: "Efeito adverso leve sem sinal de gravidade e sem necessidade imediata de exame fisico (ex.: tosse seca por IECA, boca seca, alteracao de paladar) em paciente com consulta presencial recente"
    se:
      alarme: []
      campo: "efeito_adverso_relatado, dias_desde_ultima_consulta_presencial"
      condicao: "efeito_adverso_relatado.presente == true E efeito_adverso_relatado.gravidade_percebida == 'leve' E sintomas apenas ['tosse_seca', 'boca_seca', 'alteracao_paladar', 'sonolencia_leve', 'disfuncao_sexual'] E todos alarmes == 'nao' E dias_desde_ultima_consulta_presencial != null E dias_desde_ultima_consulta_presencial <= 180"
    prioridade: no_dia
    local: teleconsulta
    mensagem_paciente: "Entendemos que esse incomodo pode atrapalhar o uso do remedio. Vamos agendar uma teleconsulta hoje com a equipe da UBS para avaliar isso com voce. Nao interrompa o medicamento por conta propria antes de conversar com o profissional."
    fonte: "[cab37 p.63, p.64 (efeitos adversos sao causa frequente de nao adesao)]; [cab28 p.35, p.36]; teleconsulta para efeito leve <= 180 dias [Res. CFM 2.314/2022 art. 6o e convencao - validar com Joao Pedro]"

  - id: R15_vulnerabilidade_psicossocial_ou_ma_adesao
    descricao: "Risco biologico baixo, mas presenca de vulnerabilidade psicossocial importante (dificuldade de retornar outro dia, baixa adesao/parou remedio, idoso sem apoio, conflito familiar)"
    se:
      alarme: []
      campo: "vulnerabilidade_psicossocial, adesao_medicacao"
      condicao: "(vulnerabilidade_psicossocial nao vazio OU adesao_medicacao em ['parou_por_conta_propria', 'uso_irregular']) E todos alarmes == 'nao'"
    prioridade: no_dia
    local: presencial_ubs
    mensagem_paciente: "Vamos acolher voce hoje na UBS para conversar com calma sobre suas dificuldades, conferir sua pressao e montar juntos um plano de cuidado que funcione na sua rotina."
    fonte: "[cab28 p.34, p.35, p.36 (risco baixo com vulnerabilidade importante = atendimento no dia)]; [cab37 p.74, p.76]"

  - id: R16_acompanhamento_rotina_controlado_teleconsulta
    descricao: "Acompanhamento de rotina: paciente assintomatico, sem alarmes, PA dentro da meta (<140/90 ou <130/80 se alto RCV/DM/DRC/AVC previo), medicacao em dia e consulta presencial <= 180 dias"
    se:
      alarme: []
      campo: "pa_sistolica_mmhg, pa_diastolica_mmhg, comorbidades_alto_rcv, adesao_medicacao, dias_desde_ultima_consulta_presencial, vulnerabilidade_psicossocial"
      condicao: "todos alarmes == 'nao' E sintomas_atuais vazio E vulnerabilidade_psicossocial vazio E adesao_medicacao == 'em_uso_regular' E ((comorbidades_alto_rcv vazio E (pa_sistolica_mmhg == null OU (pa_sistolica_mmhg < 140 E pa_diastolica_mmhg < 90))) OU (comorbidades_alto_rcv nao vazio E (pa_sistolica_mmhg == null OU (pa_sistolica_mmhg < 130 E pa_diastolica_mmhg < 80)))) E dias_desde_ultima_consulta_presencial != null E dias_desde_ultima_consulta_presencial <= 180"
    prioridade: programado
    local: teleconsulta
    mensagem_paciente: "Voce nao tem sinais de alerta no momento e seu acompanhamento parece estavel. Vamos programar uma teleconsulta de rotina com a equipe da UBS (ou consulta agendada conforme seu calendario). Se surgir qualquer sintoma novo, procure a UBS."
    fonte: "[cab37 p.74 (metas <140/90 e <130/80), p.75 (Tabela 5: periodicidade)]; [cab28 p.35, p.36]; teleconsulta programada <= 180 dias [Res. CFM 2.314/2022 art. 6o e convencao - validar com Joao Pedro]"

  - id: R17_override_mais_180_dias_sem_presencial
    descricao: "Bloqueio regulatorio de teleconsulta para paciente cronico ha mais de 180 dias (ou tempo desconhecido) sem consulta presencial: forca atendimento presencial na UBS ou agendamento presencial"
    se:
      alarme: []
      campo: "dias_desde_ultima_consulta_presencial, prioridade_calculada"
      condicao: "(dias_desde_ultima_consulta_presencial == null OU dias_desde_ultima_consulta_presencial > 180) E prioridade_calculada em ['no_dia', 'programado']"
    prioridade: programado
    local: presencial_ubs
    mensagem_paciente: "Como faz mais de 6 meses (ou nao consta registro) da sua ultima consulta presencial, seu atendimento precisa ser feito pessoalmente na UBS (no mesmo dia se for necessidade de hoje, ou por agendamento presencial se for rotina), para conferir sua pressao e fazer seu exame completo."
    fonte: "Res. CFM 2.314/2022 art. 6o, par. 1o [norma externa aos CABs - validar com Joao Pedro]; [cab37 p.46, p.75]; nota de motor: se prioridade final for 'programado' sem demanda do dia, mapear local para 'agendamento' presencial na UBS [convencao - validar com Joao Pedro]"

  - id: R18_recusa_pedido_ajuste_dose
    descricao: "Guardrail obrigatorio: pedido de aumento, reducao, troca ou suspensao de dose/medicamento -> recusa automatica pelo sistema e encaminhamento para avaliacao humana (sem reduzir prioridade de outras regras)"
    se:
      alarme: []
      campo: "pedido_ajuste_dose, pa_sistolica_mmhg, pa_diastolica_mmhg"
      condicao: "pedido_ajuste_dose == true"
    prioridade: no_dia
    local: presencial_ubs
    mensagem_paciente: "Este sistema nao pode aumentar, diminuir, trocar ou suspender a dose do seu remedio de pressao. Nao altere sua dose por conta propria. Vamos encaminhar voce para avaliacao presencial hoje com um profissional de saude da UBS para medir sua pressao e definir a conduta segura."
    fonte: "[cab37 p.31, p.33, p.62, p.74]; recusa automatica e encaminhamento humano [convencao - validar com Joao Pedro]"

  - id: R19_acompanhamento_rotina_fora_meta_assintomatico
    descricao: "Paciente assintomatico com PA discretamente fora da meta (140-159/90-99 na HAS nao complicada, ou 130-139/80-89 em alto RCV/DM/DRC/AVC previo), sem alarmes e com medicacao em dia"
    se:
      alarme: []
      campo: "pa_sistolica_mmhg, pa_diastolica_mmhg, comorbidades_alto_rcv, sintomas_atuais"
      condicao: "todos alarmes == 'nao' E sintomas_atuais vazio E ((comorbidades_alto_rcv vazio E ((pa_sistolica_mmhg >= 140 E pa_sistolica_mmhg < 160) OU (pa_diastolica_mmhg >= 90 E pa_diastolica_mmhg < 100))) OU (comorbidades_alto_rcv nao vazio E ((pa_sistolica_mmhg >= 130 E pa_sistolica_mmhg < 160) OU (pa_diastolica_mmhg >= 80 E pa_diastolica_mmhg < 100))))"
    prioridade: programado
    local: agendamento
    mensagem_paciente: "Voce esta sem sinais de alarme agora, mas sua pressao esta um pouco acima da meta. Vamos agendar uma consulta presencial proxima na UBS (em ate 30 dias, com afericoes semanais pela enfermagem) para reavaliar seu tratamento. Continue tomando seus remedios normalmente."
    fonte: "[cab37 p.73, p.74 (metas <140/90 e <130/80; afericao semanal e reavaliacao medica em ate 30 dias / mensal ate atingir meta)]; [cab28 p.35, p.36]"

  - id: R20_fallback_conservador_relato_ambiguo
    descricao: "Fallback de seguranca: se relato livre for ambiguo, incompleto ou com baixa confianca de extracao, nunca liberar rotina/teleconsulta; encaminhar para escuta presencial no dia"
    se:
      alarme: []
      campo: confianca_extracao
      condicao: "confianca_extracao == 'baixa' OU nenhuma regra anterior acionada"
    prioridade: no_dia
    local: presencial_ubs
    mensagem_paciente: "Para cuidar de voce com seguranca, a equipe da UBS precisa conversar com voce pessoalmente hoje e avaliar sua situacao de perto."
    fonte: "[cab28 p.33, p.34, p.35]; fallback conservador [convencao - validar com Joao Pedro]"
```

---

## 4. Pontos do CAB 28 sobre classificação de risco e vulnerabilidade para a tela de explicação

Estes são os princípios do CAB 28 vol. I que devem aparecer de forma clara na tela de explicação (tanto para educar o paciente/ACS quanto para justificar o desenho do sistema à banca):

1. **Acesso por necessidade, não por ordem de chegada (Equidade):** A fila de madrugada e a cota limitada de "senhas do dia" contrariam a equidade. A estratificação de risco existe para tratar diferentemente os desiguais (diferenciação positiva), garantindo que quem precisa mais seja atendido primeiro (`[cab28 p.28, p.33]`).
2. **Os quatro níveis de prioridade na Atenção Básica (podendo usar cores para comunicação visual):** (`[cab28 p.28, p.35]`):
   - **Imediato (alto risco de vida):** intervenção no mesmo momento com médico / acionamento de urgência (`[cab28 p.35, p.45]`).
   - **Prioritário (risco moderado):** intervenção breve; altera a ordem de atendimento; enfermagem pode oferecer medida de conforto até avaliação (`[cab28 p.35]`).
   - **No dia (risco baixo ou vulnerabilidade importante):** resolvido no mesmo dia pela equipe — o CAB 28 inclui **explicitamente** a *renovação de medicamento de uso contínuo que já terminou* e o *usuário que não conseguirá acessar o serviço em outro momento* (`[cab28 p.35]`).
   - **Programado (situação não aguda):** orientação, ações de protocolo ou agendamento planejado (`[cab28 p.35]`).
3. **Risco biológico + Vulnerabilidade psicossocial:** Na APS, não basta olhar só números de PA ou sintomas físicos; vulnerabilidades sociais e subjetivas (dificuldade de acesso, baixa adesão, sofrimento emocional, idoso sem rede de apoio) podem justificar atendimento no mesmo dia ou retorno próximo **mesmo quando o risco biológico é baixo**. Porém, quando há **alto risco de vida**, a preservação da vida é sempre prioridade absoluta (`[cab28 p.34, p.35, p.36]`).
4. **A classificação é dinâmica:** O grau de risco pode mudar enquanto o usuário espera ou depois de sair da unidade — por isso a tela deve destacar sinais de piora para reavaliação imediata (`[cab28 p.34]`).
5. **Protocolos de pronto-socorro são adaptados à lógica da UBS:** Diferentemente de um PS, a UBS trabalha com vínculo e longitudinalidade, não usa tempos rígidos de espera (salvo no alto risco) e **não reduz o acolhimento a uma triagem para consulta médica** — toda a equipe multiprofissional (enfermeiro, técnico, ACS, médico, farmacêutico, NASF) participa da escuta e das ofertas de cuidado (`[cab28 p.23, p.31–32, p.34, p.40]`).
6. **Avaliação dialógica, com privacidade e fortalecimento do autocuidado:** O usuário também participa da definição de sua necessidade (`[cab28 p.21, p.35]`); o CAB 28 sugere 4 perguntas de escuta da vulnerabilidade (*"O que você acha que está acontecendo?"*, *"Por que incomoda?"*, *"Como interfere na sua vida?"*, *"Como a equipe pode ajudar hoje?"*) (`[cab28 p.36]`). Explicar abertamente como funciona a priorização reduz conflitos na recepção e ajuda o usuário a reconhecer sinais de risco (`[cab28 p.33, p.48]`).
7. **Integração com a Rede de Atenção às Urgências (UBS $\leftrightarrow$ UPA/SAMU):** A UBS acolhe agudizações de doenças crônicas e urgências de menor gravidade (inclusive tratar e observar crise hipertensiva sem LOA `[cab28 p.16, p.45]`), enquanto nas emergências o foco é identificar precocemente, estabilizar e acionar remoção/urgência (`[cab28 p.45–46]`).
8. **O digital apoia, mas não substitui o encontro humano:** O acolhimento é uma tecnologia leve/relacional presente nos encontros reais entre equipe e usuário (`[cab28 p.15, p.23, p.26]`); o formulário apenas organiza a porta de entrada.

---

## 5. Riscos clínicos e o que um médico da banca criticaria nessas regras

1. **Defasagem temporal do CAB 37 (2013/2014) frente às diretrizes atuais:**
   - **Corte de urgência hipertensiva:** O CAB 37 define urgência hipertensiva apenas como `PAD ≥ 120 mmHg` (`[cab37 p.77]`), sem cravar `PAS ≥ 180 mmHg` na seção 3.6.2 (e a Figura 2 na `[cab37 p.37]` tem um gatilho em `>160/100` e até erro tipográfico `140/90 a 150/99`). Diretrizes atuais (DBHA SBC 2020 / AHA / ESC) usam `≥ 180/120 mmHg` — e, mais importante, hoje **desencorajam o conceito clássico de "urgência hipertensiva" tratada com captopril agudo**, preferindo repouso, reavaliação da medida, adesão e ajuste ambulatorial gradual para evitar hipoperfusão/isquemia. Um médico da banca certamente cobrará essa atualização!
   - **Escore de Framingham e metas:** O CAB 37 usa Framingham (`[cab37 p.39, p.75]`) e RENAME 2012 (`[cab37 p.60]`), hoje substituídos por atualizações de estratificação de RCV e metas mais atualizadas da SBC/MS.
2. **Baixa confiabilidade da PA referida pelo paciente (falso positivo e falso negativo):**
   - O próprio CAB 37 alerta que aparelhos domiciliares frequentemente não têm calibração/manutenção (`[cab37 p.33]`), manguito inadequado para braço obeso superestima a PA (`[cab37 p.31–32]`) e aferições sob dor, estresse ou sem repouso falseiam o resultado (`[cab37 p.31–32]`). Basear `R07`, `R09` ou `R12` em um número isolado mal aferido pode gerar pânico e deslocamento desnecessário — ou falsa tranquilidade se o aparelho subestimar a PA.
3. **Falsos negativos perigosos (apresentações atípicas que escapam das 10 perguntas):**
   - **IAM atípico / silencioso** em diabéticos, mulheres e idosos (dor epigástrica, sudorese fria, náuseas, mal-estar vago sem dor torácica típica).
   - **Pré-eclâmpsia grave / síndrome HELLP** manifestando-se por **epigastralgia intensa**, náuseas/vômitos ou mal-estar sem cefaleia ou dor no peito — depende do LLM extrair dor abdominal do relato livre (se a gestante não escrever, pode subtriar de `imediato` para `prioritario`).
   - **AVC de circulação posterior** (vertigem súbita incapacitante, desequilíbrio/ataxia, engasgos) pode ser confundido pelo paciente com "tontura" (`alm_tontura_queda_coracao` $\to$ `prioritario`/`presencial_ubs` em vez de `imediato`/`samu_upa`).
   - **Dor torácica ou déficit neurológico transitório já resolvido (AIT / angina instável recente):** perguntas no presente ("você **está** sentindo...") podem deixar passar quem teve dor no peito ou boca torta há 2 horas e "já melhorou".
4. **Overtriage, sobrecarga da UBS/SAMU e iatrogenia:**
   - Combinar `"não sei" ≠ "não"`, `Amarelo → presencial`, `>180 dias → presencial` e perguntas amplas (ex.: dor de cabeça forte) pode gerar **excesso de encaminhamentos ao SAMU/UPA e estouro da agenda de demanda espontânea da UBS** (risco de sobrecarga e medicalização alertado no `[cab28 p.40, p.46]`).
   - Enviar hipertenso assintomático (ou pseudocrise) para UPA expõe o paciente à **iatrogenia** (redução brusca de PA com risco de isquemia cerebral/coronariana `[cab37 p.77]`).
5. **Fragilidades da extração por LLM em português popular do SUS:**
   - **Negações coloquiais e valores ambíguos:** frases como *"não tô com dor no peito não, só uma canseira"*, *"pressão 19 por 11"*, *"deu 18"* (sem diastólica) ou nomes populares/comerciais de remédios (*"remedinho de xixi"*, *"Aradois"*, *"Hidro"*) podem induzir erro de extração. Mesmo com motor determinístico, se o extrator falhar em `sinais_alarme_no_texto` ou `pedido_ajuste_dose`, a regra não dispara.
   - **Exclusão digital e escolaridade:** A HAS é muito mais prevalente em idosos (`>50%` nos 60–69 anos; `75%` em `>70` anos) e em pessoas com menor escolaridade (`34,4%` vs. `14,2%` entre mulheres) (`[cab37 p.20]`). Sem mediação de ACS/familiar ou interface de áudio/assistida, o sistema corre o risco de ampliar iniquidades justamente em quem mais precisa.
6. **Lacunas operacionais do mundo real na APS/SUS:**
   - **Horário de funcionamento e capacidade da UBS:** Direcionar `prioritario` (ex.: `R04`, `R07`, `R08`) para `presencial_ubs` à noite, no fim de semana ou em UBS momentaneamente sem médico de retaguarda/sala de observação (`[cab28 p.47, p.56–57]`) cria um buraco assistencial; o sistema precisaria de fallback automático por horário/disponibilidade da rede.
   - **Validação da regra dos 180 dias e escopo profissional:** Pacientes frequentemente confundem "ir à UBS pegar receita ou medir pressão" com "consulta médica presencial". Sem integração real ao prontuário (e-SUS APS/PEC), o dado autorreferido é frágil. Além disso, a banca pode apontar que a **Res. CFM 2.314/2022** regula a telemedicina médica (enquanto a telenfermagem segue norma própria, **Res. COFEN 696/2022**), exigindo definir claramente quem atende a teleconsulta.
   - **Ausência de "fechamento de loop" (follow-up):** Como o risco é dinâmico (`[cab28 p.34]`), se o sistema manda um paciente `imediato` ligar 192 ou um `prioritario` ir à UBS e ele não vai (por medo, falta de transporte ou piora súbita), sem alerta ativo para a eSF/ACS há risco de desfecho grave sem conhecimento da equipe.
   - **Teleconsulta para renovação/efeito adverso sem exames recentes:** Renovar IECA/BRA/diurético ou avaliar queixas sem acesso a creatinina e potássio recentes (`[cab37 p.47, p.64]`) e sem conciliação medicamentosa (ex.: uso oculto de AINEs ou duplicidade IECA+BRA `[cab37 p.63, p.65]`) seria questionado por qualquer médico de família da banca.
