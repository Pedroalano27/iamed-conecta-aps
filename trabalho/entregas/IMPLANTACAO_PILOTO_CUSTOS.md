# AcolheAPS: custo, plano de piloto e integração com o PEC

> MVP com **dados sintéticos**. Os números marcados **medido** saíram de execuções nesta máquina em 04/12/2026. O que não foi medido está escrito como "estimativa" ou "não medido". Nada aqui substitui a validação clínica nem o RIPD formal com o município.

## 1. Por que um município adotaria
**Financiamento:** o cofinanciamento federal da APS (Portaria GM/MS nº 3.493/2024) tem um componente de qualidade. Um dos seus indicadores é o **C5, Cuidado da pessoa com hipertensão** ([nota metodológica C5](https://www.gov.br/saude/pt-br/composicao/saps/publicacoes/fichas-tecnicas/equipe-de-atencao-primaria-e-saude-da-familia/nota-metodologica-c5-cuidado-da-pessoa-com-hipertensao)). Cada pessoa vale até 100 pontos, 25 por boa prática.

| Boa prática do C5 | Como o AcolheAPS ajuda |
|---|---|
| **A.** Consulta **presencial ou remota** com médico ou enfermeiro nos últimos 6 meses | A teleconsulta conta como consulta remota. Quem está há mais de 180 dias sem consulta presencial (`dias_max_sem_presencial`) **não é bloqueado** na teleconsulta (CFM 2.314/2022 art. 6º § 3º, decisão clínica PR #22): o app alerta a equipe e inclui orientação de acompanhamento presencial, além de manter o vínculo pelo check-in mensal |
| **B.** Registro de aferição de PA nos últimos 6 meses | O acolhimento e o check-in pedem a última medida. A equipe registra no PEC; se a PA referida pelo paciente conta para o indicador, a conferir com o município |
| **C.** Peso e altura nos últimos 12 meses | Não coletamos hoje. Fica como pendência na orientação pós-consulta, se o médico pedir |
| **D.** Duas visitas do ACS em 12 meses | No modo assistido, o ACS faz o acolhimento na casa da pessoa. Quem registra a visita é o ACS, no e-SUS |

Esse alinhamento é uma **hipótese a testar** no piloto, não um resultado.

## 2. Custo da IA por paciente e por UBS
### Medido
Modelo **Maritaca S5-br-sp**, tarifa padrão de R$ 0,65 por milhão de tokens de entrada e R$ 3,25 por milhão de saída ([preços](https://docs.maritaca.ai/en/precos)), sem descontos. Arquivo: `trabalho/entregas/medicoes/custo_2026-12-04.json`; para refazer, `python -m tools.medir_custo`.

| Etapa | Chamadas | Tokens (entrada / saída) | Custo | Latência mediana por chamada |
|---|---|---|---|---|
| Acolhimento: conversa guiada + extração (8 personas sintéticas) | 4,4 por acolhimento | 9.305 / 3.374 por acolhimento | **R$ 0,017 por acolhimento** | 3,7 s |
| Teleconsulta: resumo para o médico + orientações para o paciente (14 falas) | 2 | 2.192 / 3.608 | **R$ 0,013 por teleconsulta** | 8,2 s |

- A transcrição da teleconsulta usa **faster-whisper local**: zero custo de IA externa, e o áudio não sai do servidor.
- O filtro de nomes (NER) também é local.
- As falas do "paciente" vieram de um simulador; as chamadas dele foram medidas à parte e **não** entram na conta.

### Estimativa para uma UBS (parâmetros ajustáveis)
**Hipóteses:**
- 3 equipes de Saúde da Família;
- cerca de 3.000 pessoas por equipe (a PNAB 2017 prevê de 2.000 a 3.500);
- cerca de 70% de adultos;
- cerca de 25% de adultos com hipertensão diagnosticada (o Vigitel 2023 traz algo perto de 28% nas capitais; a PNS 2019, 23,9%).

Isso dá cerca de **1.600 hipertensos por UBS**.

| Cenário mensal | Conta | Custo de IA por mês |
|---|---|---|
| Todos fazem 1 acolhimento por mês, e 20% fazem teleconsulta | 1.600 × R$ 0,017 + 320 × R$ 0,013 | **R$ 31,36 por UBS** |
| Por hipertenso acompanhado | R$ 0,017 + 0,2 × R$ 0,013 | **cerca de R$ 0,02 por mês, ou R$ 0,24 por ano** |

- O cenário é conservador: o check-in de rotina não chama a IA (é regra).
- O tira-dúvidas do paciente sobre a orientação aprovada chama a IA, mas **não foi medido**.
- Mesmo com 10 vezes mais uso, a IA fica abaixo de R$ 400 por UBS por mês.

### Infraestrutura
**Medido** (servidor do app com a IA simulada, `python -m tools.carga` — ver detalhes completos em `ESCALABILIDADE.md` e `trabalho/tarefas_extras/PESQUISA_VIABILIDADE_ESCALA.md`):
- fila vazia (60 acolhimentos, c=8): **0,998–1,9 s**, p95 **171–295 ms**, 0 erros;
- base de 1.000 casos, 2 UBS simultâneas (`--multi-ubs`): p95 de **506–627 ms**, 0 erros, 100% isolamento;
- carga mista em 1.000 casos (c=8): p95 entrada **2,2–2,8 s**, painel **3,4–3,9 s**, 0 erros; em estresse c=24, painel p95 **6,85 s** devido à leitura linear de `audit.jsonl` por escrita (`app/audit.py:18-48`) + SQLite single-writer.
- **Referência de VM cotada (04/12/2026, `DEPLOY_ONLINE.md`):** OCI São Paulo `VM.Standard.E4.Flex` (4 vCPU, 8 GB RAM, 50 GB disco, 10 TB egresso) = **US$ 47,39/mês** (R$ 260,65/mês à taxa hipotética de R$ 5,50/US$, a mesma do rateio abaixo).
- **ASR em CPU medido em notebook (`DEPLOY_ONLINE.md`):** `faster-whisper small` = **1,50 min de áudio/min de CPU** (20,70 s para 120 s); `base` = **4,28 min/min de CPU** (7,28 s).
- nos ensaios de IA da tabela acima, a mediana por chamada foi de 3,7 s no acolhimento e 8,2 s na teleconsulta.

**Não medido:**
- capacidade sustentada do NER + ASR em CPU dentro da VM Linux pública com teleconsultas concorrentes;
- tráfego real de relay TURN em 4G/Wi-Fi (`base/infra/online/medir_turn.py` pronto para executar na VM).

No piloto, a proposta é uma VM no datacenter do município ou numa nuvem no Brasil, compartilhada por várias UBS (o app já separa as unidades; ver seção 5). Para escala municipal (ex.: Goiânia, 88 Centros de Saúde/UBS no CNES em dez/2025), migrar estado e auditoria para PostgreSQL + Redis.

**Custo que importa mais do que a IA:** o tempo da equipe.
- A conversa guiada chega com o resumo pronto, as fontes indicadas (formulário ou relato) e as divergências destacadas.
- A orientação pós-consulta vem como rascunho para o médico revisar.

O ganho de tempo é a métrica principal do piloto, ainda **não medida** com profissionais.

### Custo mensal por UBS com servidor rateado

Usando os valores unitários medidos, 1.600 acolhimentos e 320 teleconsultas por UBS somam `1.600 × R$ 0,017 + 320 × R$ 0,013 = R$ 31,36` de IA por mês. O check-in de rotina usa regras locais. Para dimensionar a infraestrutura, a referência de 04/12/2026 é uma VM Linux de 4 vCPUs, 8 GB e 50 GB em São Paulo por US$ 47,39/mês. À taxa hipotética de R$ 5,50/US$, a VM com disco sai por R$ 260,65/mês. A fórmula por UBS é `custo de IA por UBS + custo mensal de todas as VMs ÷ número de UBS`. [Referência de hospedagem](DEPLOY_ONLINE.md#custo-do-servidor).

| UBS no rateio | IA por UBS/mês | Fração de 1 VM por UBS/mês | IA + fração de 1 VM por UBS/mês |
| ---: | ---: | ---: | ---: |
| 5 | R$ 31,36 | R$ 52,13 | R$ 83,49 |
| 20 | R$ 31,36 | R$ 13,03 | R$ 44,39 |
| 60 | R$ 31,36 | R$ 4,34 | R$ 35,70 |

A tabela mostra o efeito contábil de dividir a mesma VM. No cenário de 1.600 pessoas por unidade, até o menor grupo da tabela supera a estimativa de 2 UBS por VM pelo orçamento de CPU do ASR. Cada faixa exige medir a pilha e recalcular o rateio com o número de VMs necessário. Tributos, backup adicional, eventual tráfego TURN cobrado, uso do tira-dúvidas e tempo da equipe ficam fora desse subtotal. [Premissas de capacidade](ESCALABILIDADE.md#quantas-ubs-cabem-em-uma-vm).

## 3. Plano de piloto
| Fase | Duração | Onde | O que acontece | Critério para seguir |
|---|---|---|---|---|
| **0. Preparação** | 4–6 semanas | Secretaria + 1 UBS | Validação clínica das regras com médico de família (a SEIA ofereceu caminho de validação clínica); RIPD formal com o encarregado; base legal publicada; contrato de operador; DPA com a Maritaca **ou** modelo local; enquadramento na Anvisa (RDC 657/2022); treino da equipe (2 h) | Regras assinadas por médico responsável; RIPD aprovado |
| **1. Sombra** | 8 semanas | 1 UBS, 2 equipes | O ACS e a enfermagem usam o app no modo assistido. **A prioridade do app é registrada, mas a decisão continua sendo a da equipe, como hoje.** Comparamos as duas | Nenhuma emergência que o app deixaria passar; subtriagem auditada em amostra semanal |
| **2. Uso assistido** | 12 semanas | 3 UBS | Link aberto ao paciente; teleconsulta com transcrição (com a concordância dos dois); orientações aprovadas pelo médico | Indicadores da seção 4 estáveis ou melhores; nenhuma orientação enviada sem aprovação |
| **3. Expansão** | — | Mais UBS | Mesma instalação, uma unidade a mais por vez (seção 5) | Decisão da Secretaria com os dados das fases 1 e 2 |

**Regra de parada em qualquer fase:** um caso de emergência perdido pelo app ou uma orientação errada enviada suspende o uso até a análise do caso pelo médico responsável.

### Manutenção e retenção

| Responsável | Papel no piloto |
| --- | --- |
| TI municipal | Opera a instância, acompanha API, NER e ASR, verifica banco e auditoria e executa backup, restauração e atualizações. É o primeiro contato da UBS quando o sistema falha. |
| Mantenedor do AcolheAPS | Investiga falhas encaminhadas pela TI, prepara correções e versões, documenta a reversão e roda a avaliação antes de propor troca de modelo. |
| Responsável clínico | Aprova mudanças de regras, revisa incidentes de segurança clínica e decide com a coordenação da UBS quando retomar o piloto após uma suspensão. |
| Encarregado de dados do município | Valida a política de retenção e descarte, incluindo backups, e o contrato de tratamento com o provedor de IA antes de usar dados reais. |

Antes de trocar o modelo, o mantenedor roda `python -m eval.portao` no ambiente autorizado de avaliação. O portão exige, separadamente em desenvolvimento e holdout, zero subtriagens, zero emergências perdidas e acerto da prioridade até 2 pontos percentuais abaixo da linha de base. TI e responsável clínico conferem o resultado antes de liberar a versão. [Portão de avaliação](../../base/eval/portao.py) · [Roteiro de operação e reversão](../../base/infra/online/README.md).

| Registro | Retenção proposta para validação municipal |
| --- | --- |
| Caso no AcolheAPS | Usar 30 dias após o registro no PEC para descartar o relato de trabalho e a PA referida. Identificação, respostas de alarme e orientação aprovada seguem vinculadas ao registro do atendimento. |
| Auditoria | Reter pelo prazo de prontuário definido pelo município, com acesso restrito, verificação da cadeia de hashes e descarte conforme a política aprovada. |
| Áudio e transcrição | O áudio é descartado após a transcrição local. Propor o descarte dos trechos de texto 30 dias após o registro no PEC, mantendo apenas o evento na auditoria. |

Esses prazos são uma proposta do piloto. O município precisa aprovar os prazos e estabelecer a rotina de descarte do ambiente de trabalho e dos backups. [RIPD simplificado](RIPD_simplificado.md).

## 4. Indicadores do piloto
- **Segurança:**
  - subtriagem (prioridade do app abaixo da prioridade da equipe), por amostra auditada;
  - número de "Ligue 192" mostrados e o que aconteceu depois.
- **Acesso:**
  - tempo entre o acolhimento e o primeiro contato da equipe;
  - proporção resolvida por teleconsulta sem precisar de ida presencial.
- **Continuidade:**
  - hipertensos com consulta (presencial ou remota) e PA registradas nos últimos 6 meses, as boas práticas A e B do C5;
  - adesão ao check-in.
- **Trabalho da equipe:**
  - minutos por acolhimento e por registro pós-consulta, antes e depois;
  - percentual de rascunhos editados pelo médico.
- **Experiência:** facilidade de uso relatada por pacientes, ACS, enfermagem e médicos.

## 5. Várias UBS no mesmo sistema (já no MVP)
- Cada caso pertence a uma unidade (`ubs`). A fila, o painel, a exportação e a videochamada só mostram os casos da unidade da sessão; outra UBS recebe 404. Testes: `tests/test_multi_ubs.py`, `tests/test_teleconsulta.py`.
- A linha de cuidado é um módulo plugável (`ACOLHE_LINHA`, `GET /api/linhas`; guia em `base/docs/LINHAS_DE_CUIDADO.md`). Hoje só a hipertensão está ativa e validada; outra linha exigiria as próprias regras clínicas e a própria validação.
- **Limites conhecidos:**
  - estado em memória (cotas e sinalização da videochamada) e SQLite numa instância;
  - para muitas UBS, Postgres e Redis, com mais de uma instância.
  
  Detalhes em `trabalho/entregas/ESCALABILIDADE.md` (agente Escala).

## 6. Integração com o e-SUS APS / PEC
**Hoje (MVP):**
- `GET /api/acolhe/fila/{id}/exportar` (só enfermagem ou médico da mesma UBS, auditado sem conteúdo) gera um texto **SOAP** para copiar no PEC:
  - nome, nascimento e sexo, **sem contato**;
  - S: queixa e relato mascarado;
  - O: PA referida e sinais com a fonte (formulário ou trecho do relato);
  - A: prioridade, motivos, reclassificação com justificativa e sugestão de CIAP-2 K86 a confirmar;
  - P: orientação aprovada (versão e hash);
  - **resumo da teleconsulta revisado pelo médico**, marcado como "editado pelo médico" ou "texto gerado pela IA: conferir".
- `GET /api/acolhe/fila/{id}/fhir` (já implementado em `base/app/fhir.py`): exporta um `Bundle` **FHIR R4** mínimo com o paciente sem contato, o acolhimento, a PA referida quando disponível e a condição de hipertensão a confirmar (acesso de enfermagem/médico da mesma UBS, auditado sem conteúdo).
- **Por que copiar e não enviar automaticamente ainda:** o registro no PEC é o que conta para o C5 (atendimento individual com CBO de médico ou enfermeiro) e depende da revisão do profissional e de credenciamento municipal.

**No piloto:**
- buscar a pessoa no cadastro do e-SUS por CNS ou CPF; o C5 identifica por nome, nascimento e CPF ou CNS, que o canal não pede ao paciente;
- validar com o município a integração oficial do e-SUS APS (Thrift/LEDI) e os perfis exigidos pela RNDS (mTLS ICP-Brasil) antes de enviar atendimentos; o `Bundle` FHIR R4 já existe para essa ligação.

## 7. O que ainda não está provado
- Nenhum teste com paciente ou profissional real.
- As regras clínicas foram revisadas por um estudante de Medicina (Godoy) em casos sintéticos, não validadas clinicamente.
- Não medimos tempo de equipe, desfecho clínico nem desempenho de ASR/TURN em VM pública real (a cotação da VM OCI e o benchmark local de ASR já constam em `DEPLOY_ONLINE.md`, e a análise completa de viabilidade e escala com fontes oficiais consta em `trabalho/tarefas_extras/PESQUISA_VIABILIDADE_ESCALA.md`).
- A política de retenção da Maritaca precisa ser conferida no contrato (DPA) antes de dado real. A alternativa é o modelo local, que o app já suporta (Ollama — Qwen 2.5 7B e MedGemma 2 E4B com `num_ctx=16384`).
