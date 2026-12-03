# AcolheAPS: acolhimento digital da pessoa com hipertensão, com IA que organiza e humano que decide

**Equipe:** Integrantes · **Trilha 1:** IA para Atenção Primária e Saúde Digital, desafio Conecta APS
**Integrantes:**
- Pedro Alano Portela (CC, CEIA-UFG)
- Bruno Massahiro Watanabe (CC, CEIA-UFG)
- Eduardo Civitate P. Sigilião (CC, CEIA-UFG)
- João Pedro de G. Pitaluga (Medicina, UFG)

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
   A teleconsulta só entra se a última consulta presencial tiver sido há ≤180 dias (CFM 2.314/2022).
4. **Revisão.** Na fila, a enfermagem vê as evidências grifadas e as **lacunas** com a pergunta sugerida. Só um humano pode baixar a prioridade, e precisa justificar.
5. **Teleconsulta e orientações.** Com a concordância dos participantes, uma transcrição temporária gera um **rascunho de orientações**. Cada item fica ancorado na fala do profissional. O médico edita e aprova (com confirmação reforçada se não editou nada), e só então o texto vai ao paciente. A transcrição é descartada.

### 03 IA: papel, tecnologias e fontes
- **A IA não decide.** Ela faz quatro coisas:
  - **extrai** (LLM Gemini 3.5 Flash-Lite, saída JSON validada, com estados presente / negado / não informado / contraditório);
  - **comprova:** um verificador de evidência literal bloqueia o que não está no texto;
  - **protege:** NER BERTimbau treinado por nós em dados sintéticos AnonyMED-BR, mais regex, mascara dados pessoais antes do LLM;
  - **redige** o rascunho pós-consulta com bloqueio de número inventado.
- **Fontes:** CAB 37 (Hipertensão), CAB 28 (Acolhimento), CFM 2.314/2022, Cofen 696/2022, Lei 14.510/2022 e LGPD.
- **Alternativa local:** Qwen 7B via Ollama, para municípios que não podem usar API externa.

### 04 Impacto e evidências (testes sintéticos; **evidência de protótipo, não de campo**)
| Métrica (prioridade + local corretos) | Só formulário | Palavras-chave sem IA | **AcolheAPS** |
|---|---|---|---|
| Concordância com o gabarito, holdout de 40 casos nunca vistos | 57,5% | 60% | **90%** |
| Emergências perdidas | 7 | 6 | **0** |

- **Dados pessoais:** o NER encontra 98,4% dos nomes; a regex encontra 0%.
- **Rascunho pós-consulta:** recall de 94,7% dos itens do gabarito; **0** itens com número inventado aprovados; 0 itens vindos da fala do paciente.
- **Custo:** ≈R$0,01 por acolhimento, ou ≈R$480/mês para Goiânia inteira. Para comparar, evitar **uma** internação cardiovascular por mês (≈R$3,7 mil) já paga o sistema.

### 05 Viabilidade e segurança
- **Uso:** pelo navegador do celular. Roda no servidor do município com FastAPI, e a fila é para a enfermagem.
- **Integração:** com o e-SUS/PEC, via exportação do resumo (próxima etapa).
- **LGPD:**
  - consentimento e aviso de IA;
  - mascaramento antes do LLM;
  - transcrição temporária;
  - log de auditoria com cadeia de hash;
  - RIPD preliminar pronto.
- **Em produção:** plano pago sem treino com os dados, ou LLM local.
- **Risco ao paciente:**
  - alarme vai a 192 sem passar pela IA;
  - a IA só **sobe** a prioridade;
  - toda saída tem evidência visível e revisão humana.

### 06 Próximos passos
1. Validação clínica das regras e do gabarito com médicos e enfermeiros da APS.
2. Piloto em 1–2 UBS com o CEIA Saúde, medindo o tempo até o primeiro contato e as internações evitáveis.
3. Avaliação regulatória (Anvisa, RDC 657/2022) e RIPD formal com o município.
4. Novas linhas de cuidado (diabetes, gestação) trocando só a configuração YAML.
