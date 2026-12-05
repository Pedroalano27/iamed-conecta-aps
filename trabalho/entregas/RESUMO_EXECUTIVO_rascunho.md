# AcolheAPS: acolhimento digital da pessoa com hipertensão, com IA que organiza e humano que decide

**Equipe:** Integrantes · **Trilha 1:** IA para Atenção Primária e Saúde Digital, desafio Conecta APS
**Integrantes:**
- Pedro Alano Portela (CC, CEIA-UFG)
- Bruno Massahiro Watanabe (CC, CEIA-UFG)
- Eduardo Civitate P. Sigilião (CC, CEIA-UFG)
- João Pedro de G. Pitaluga (Medicina, UNIFIMES — Campus Trindade)

> **Protótipo NÃO validado clinicamente.** Todos os casos e transcrições são sintéticos. Nenhum dado real de paciente foi usado.

### 01 Problema e público
- **Público:** adultos com hipertensão acompanhados pela APS de Goiânia.
  - 24,0% dos adultos têm HAS; entre os idosos, 68,6% (Vigitel 2023).
- **A dificuldade:** hoje a pessoa ou liga ou vai à UBS sem saber se o caso é urgente. A equipe recebe relatos soltos, sem PA e sem sinais de alarme, e a decisão entre teleconsulta e presencial depende de quem atende.
- **Quando falha, vira internação evitável:**
  - Em 2025 foram **4.969 internações cardiovasculares sensíveis à APS** de residentes em Goiânia, com custo de **R$18,2 mi** e **426 óbitos hospitalares** (SIH/SUS, Portaria SAS/MS 221/2008).
  - Os óbitos por doença hipertensiva passaram de 339 em 2023 para 435 em 2025 (SIM).

### 02 Solução e MVP
O MVP funciona de ponta a ponta com dados sintéticos e segue 5 passos.
1. **Acolhimento.** A pessoa (ou o familiar/ACS, no modo assistido) responde aos sinais de alarme por toque ou por voz. Qualquer "sim" mostra **"Ligue 192 agora"** antes de qualquer IA. Depois ela conta o problema com as próprias palavras.
2. **Organização.** A IA extrai os fatos com o trecho literal que os comprova. O paciente confirma os **fatos** ("a PA era 170x100?"), nunca a triagem.
3. **Classificação por regra fixa.** A prioridade e o local seguem regras do CAB 28 e do CAB 37, cada limiar com sua fonte:
   - prioridade: imediato / prioritário / no dia / programado;
   - local: SAMU/UPA, UBS, teleconsulta ou agendamento.
   Pela Resolução CFM nº 2.314/2022 (art. 6º, § 3º), ficar 180 dias ou mais sem consulta presencial (ou sem data informada) não bloqueia a teleconsulta: o sistema avisa a equipe e inclui automaticamente nas orientações ao paciente a recomendação de acompanhamento presencial posterior na UBS.
4. **Revisão.** Na fila, a enfermagem vê as evidências grifadas e as **lacunas** com a pergunta sugerida. Só um humano pode baixar a prioridade, e precisa justificar.
5. **Teleconsulta e orientações.**
   - O médico abre a sala de vídeo. O paciente entra pelo link *Meu atendimento* e espera na **sala de espera** até ser admitido.
   - Só com a concordância **dos dois** a fala é transcrita, em duas trilhas (médico e paciente), por um ASR **local**. O áudio é descartado.
   - Ao encerrar, aparecem sozinhos dois rascunhos:
     - o **resumo da consulta para o médico**;
     - as **orientações para o paciente**.
   - Cada item tem o trecho e o minuto da fala que o sustenta. Dose sem fonte fica bloqueada, e o que não ficou claro vira [PENDENTE], que trava a aprovação.
   - O médico edita e aprova. Só então o paciente vê as orientações, no mesmo link.

### 03 IA: papel, tecnologias e fontes
- **A IA não decide.** Ela faz quatro coisas:
  - **extrai** (LLM brasileiro Maritaca Sabiá S5, processado no Brasil; também testado com Gemini 3.5 Flash-Lite. Saída JSON validada, com estados presente / negado / não informado / contraditório);
  - **comprova:** um verificador de evidência literal bloqueia o que não está no texto;
  - **protege:** NER BERTimbau treinado por nós em dados sintéticos AnonyMED-BR, mais regex, mascara dados pessoais antes do LLM;
  - **transcreve** a teleconsulta com faster-whisper **local** (o áudio não sai do servidor) e **redige** dois rascunhos, o resumo para o médico e as orientações para o paciente, com bloqueio de número inventado.
- **Fontes:** CAB 37 (Hipertensão), CAB 28 (Acolhimento), CFM 2.314/2022, Cofen 696/2022, Lei 14.510/2022 e LGPD.
- **Alternativa local:** Qwen 7B via Ollama, para municípios que não podem usar API externa.

### 04 Impacto e evidências (testes sintéticos; **evidência de protótipo, não de campo**)
| Holdout 2 (40 casos nunca vistos; gabarito revisado pelo integrante de Medicina) | Só formulário | Palavras-chave sem IA | **AcolheAPS (Maritaca S5)** |
|---|---|---|---|
| Prioridade e local corretos | 62,5% | 62,5% | **97,5%** |
| Emergências perdidas | 7 | 6 | **0** |
| Subtriagem (prioridade abaixo da correta) | 14 | 11 | **0** |

- **Holdout 1** (outros 40 casos): o AcolheAPS acertou 92,5%, sem subtriagem e sem emergência perdida. O formulário sozinho acertou 65% e perdeu 8 emergências.
- **Com Gemini 3.5 Flash-Lite**, nos mesmos conjuntos: 95% e 90%, também com 0 emergências perdidas.
- **Os erros que restam são todos supertriagem**, a direção segura. Em geral é um alarme marcado no formulário e negado no relato: o caso vai ao 192 por decisão clínica, e a fila avisa a enfermagem.

- **Conversa guiada** (8 pacientes simulados por LLM, Maritaca): 8 de 8 prioridades corretas. O formulário sozinho acertou 3 de 8 e perdeu as 3 emergências; a conversa encontrou as 3 e mostrou "Ligue 192". O conjunto é pequeno, de desenvolvimento.
- **Dados pessoais:** o NER encontra 98,4% dos nomes; a regex encontra 0%.
- **Rascunho pós-consulta:** recall de 94,7% dos itens do gabarito; **0** itens com número inventado aprovados; 0 itens vindos da fala do paciente.
- **Custo medido** (Maritaca Sabiá S5, tarifa cheia):
  - **R$0,017 por acolhimento** e **R$0,013 por teleconsulta** (os dois rascunhos);
  - para uma UBS com cerca de 1.600 hipertensos, cerca de **R$32 por mês** de IA, ou R$0,24 por paciente por ano.
  - Para comparar, **uma** internação cardiovascular evitada (≈R$3,7 mil) paga mais de 9 anos de IA de uma UBS.
- **Teleconsulta validada de ponta a ponta** numa chamada de vídeo real com fala sintética. A sequência foi sala de espera, transcrição ao vivo, os dois rascunhos em cerca de 30 s, edição, aprovação e o paciente vendo as orientações só depois da publicação.

### 05 Viabilidade e segurança
- **Uso:** pelo navegador do celular. Roda no servidor do município com FastAPI, e a fila é para a enfermagem.
- **Integração com o e-SUS/PEC:**
  - **Já no MVP:** exportação em formato SOAP, para o profissional revisar e registrar. Inclui a orientação aprovada e o resumo da teleconsulta, marcado como "editado pelo médico" ou "gerado pela IA: conferir".
  - **No piloto:** envio pela integração oficial (LEDI) ou em FHIR para a RNDS.
- **Financiamento:** o app ajuda nas boas práticas A (consulta, que pode ser remota) e B (PA registrada) do indicador **C5** do cofinanciamento federal da APS (Portaria GM/MS 3.493/2024). É uma hipótese a medir no piloto.
- **Várias UBS:** o mesmo servidor atende várias unidades, e cada equipe vê só os seus casos.
- **LGPD:**
  - consentimento e aviso de IA;
  - mascaramento antes do LLM;
  - sala de espera, concordância dos dois antes de transcrever, ASR local e áudio descartado;
  - log de auditoria com cadeia de hash;
  - RIPD preliminar pronto, cobrindo vídeo, áudio e transcrição.
- **Em produção:** plano pago sem treino com os dados, ou LLM local.
- **Risco ao paciente:**
  - alarme vai a 192 sem passar pela IA;
  - a IA só **sobe** a prioridade;
  - toda saída tem evidência visível e revisão humana.

### 06 Próximos passos
1. Validação clínica das regras e do gabarito com médicos e enfermeiros da APS.
2. Piloto em fases (sombra → uso assistido em 3 UBS → expansão), com regra de parada. Mede o tempo até o primeiro contato, o tempo da equipe e as boas práticas do C5.
3. Avaliação regulatória (Anvisa, RDC 657/2022) e RIPD formal com o município.
4. Novas linhas de cuidado (diabetes, gestação) trocando só a configuração YAML.
