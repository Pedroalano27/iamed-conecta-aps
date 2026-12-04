# Arguição: perguntas difíceis e respostas de 30 segundos

Para os 7 minutos de perguntas de sábado, 13h. Cada resposta abre com a frase curta e fecha com um número ou uma trava. Se não souber, diga "não medimos isso ainda; no piloto mediríamos assim…". **Nunca invente número.**

**Quem responde:**
- Pedro: produto, IA e custo.
- João Pedro (Medicina): regras clínicas e validação.
- Bruno: tela e acessibilidade.
- Eduardo: teleconsulta e infraestrutura.

Quem não está respondendo anota a próxima pergunta.

## Números de bolso (decorar)

| Número | O que é | Fonte |
|---|---|---|
| 24% | adultos de Goiânia com diagnóstico de HAS; 68,6% acima de 65 anos | Vigitel 2023, tabulação da equipe |
| 38% | hipertensos de 30 a 79 anos controlados no Brasil | OMS, perfil do Brasil, estimativa para 2024 |
| 4.969 · R$ 18,2 mi · 426 | internações ICSAP cardiovasculares de residentes de Goiânia em 2025, valor e óbitos | SIH/SUS, grupos 9 a 12 da Portaria 221/2008 |
| 97,5% · 0 · 0 | acerto, emergências perdidas e subtriagem no holdout 2 (40 casos) | eval do projeto |
| 62,5% · 7 | formulário comum no mesmo holdout | eval do projeto |
| 92,5% · 0 | holdout 1 | eval do projeto |
| 94,7% · 0 | cobertura das orientações e doses inventadas aprovadas | eval de orientações |
| 98,4% contra 0% | nomes achados pelo NER contra a regex | eval do NER |
| R$ 0,017 · R$ 0,013 · ~R$ 32 | acolhimento, teleconsulta e IA por mês por UBS | `uso_ia`, tokens medidos |
| ~230 por minuto | acolhimentos com o servidor de 1 notebook, 2 UBS, 0 erros (sem LLM real) | ESCALABILIDADE.md |

---

## 1. Impacto em saúde

**"Essas internações são mesmo da hipertensão?"**
- São os grupos ICSAP cardiovasculares ligados à HAS (hipertensão, angina, insuficiência cardíaca e AVC), de residentes de Goiânia, no SIH de 2025.
- A HAS quase nunca é o CID principal: só 30 internações. Ela aparece como causa das complicações.
- Não dizemos que o app evita todas. O número mostra o tamanho do que a APS pode evitar.

**"Qual o impacto real que vocês esperam?"**
- Evidência hoje: só em casos sintéticos. Acerto de 97,5% e nenhuma emergência perdida.
- Hipótese para o piloto: menos tempo até o primeiro contato e mais PA registrada a cada semestre (C5).
- O piloto mede as duas coisas, com regra de parada.

**"Por que hipertensão e não outra condição?"**
- É a condição crônica mais comum da APS, um em cada quatro adultos de Goiânia.
- Tem protocolo claro do Ministério (CAB 37) e é o par do HIPERDIA com o diabetes, que é a próxima linha.

## 2. Uso da IA

**"Por que IA e não um formulário?"**
- O formulário acertou 62,5% e perdeu 7 emergências nos mesmos 40 casos.
- O que a pessoa conta com as próprias palavras ("tô vendo meio embaçado") não cabe num checkbox.
- A IA só lê. Quem decide é a regra fixa, e depois o humano.

**"E se a IA alucinar?"**
- Cada fato extraído vem com o trecho literal da fala. Se o trecho não existe no texto, o fato é bloqueado; isso vem da nossa pesquisa em detecção de alucinação.
- Na orientação, dose sem fonte e trecho [PENDENTE] travam a aprovação: 0 dose inventada aprovada nos testes.

**"E se a IA errar a classificação?"**
- A IA não classifica: a regra é fixa e só sobe a prioridade.
- O alarme vai ao 192 sem IA.
- Subtriagem foi 0 nos dois holdouts. Só a enfermagem baixa a prioridade, com justificativa registrada.

**"Por que Maritaca e não GPT ou Gemini?"**
- É brasileira, processa no Brasil e entende o português coloquial.
- O modelo se troca por configuração. Com o Gemini, o acerto é parecido (95% e 90%), porque quem decide é a regra.
- Há plano B 100% local: o Qwen 7B fez 87,5% com 0 emergências perdidas.

**"Testaram modelo médico, como o MedGemma?"**
- Sim, o MedGemma 2 em 04/12, como organizador das orientações.
- Cobriu só 28% contra 94,7%, e 8 de 12 respostas vieram quebradas. As travas seguraram tudo: nenhum item inseguro passou.
- Não adotamos; vamos retestar com contexto maior depois da entrega.

**"Os gabaritos foram feitos pela própria IA? Isso não é circular?"**
- Os casos e os gabaritos foram propostos por modelo e **revisados** pelo nosso integrante de Medicina.
- O holdout nunca foi usado para ajustar prompt ou regra.
- O limite é real: não há validação com caso real. Por isso o piloto começa em modo sombra.

## 3. MVP e usabilidade

**"Uma idosa de 70 anos consegue usar?"**
- Abre no navegador do celular, sem app, sem conta, sem senha. Responde por voz e as letras são grandes.
- Pode usar com o ACS ou um familiar (modo assistido).
- Quem não quer usar toca em "Prefiro que a equipe me ligue".
- Ainda não testamos com idosos reais; é o primeiro passo do piloto.

**"E quem não tem internet?"**
- O ACS faz o acolhimento no celular dele, na visita.
- O servidor fica no município, e o modelo pode rodar local.

**"E se o paciente mentir ou exagerar?"**
- Exagerar só sobe a prioridade, e a enfermagem confere ligando.
- Omitir é o mesmo risco do telefone de hoje. Por isso os alarmes são perguntados um a um, em sim ou não.

## 4. Viabilidade

**"Quanto custa e quem paga?"**
- Medido: R$ 0,017 por acolhimento e R$ 0,013 por teleconsulta, cerca de R$ 32 de IA por mês por UBS.
- Paga o município, no custeio da APS. Uma internação evitada (cerca de R$ 3,7 mil) paga mais de 9 anos de IA de uma UBS.
- Ressalva: isso é conta, não resultado; a economia só se prova no piloto.

**"Integra com o e-SUS/PEC?"**
- Hoje exporta o texto SOAP e um FHIR R4 para o profissional revisar e registrar.
- A integração oficial (LEDI ou RNDS) fica para o piloto, porque exige homologação.

**"Aguenta uma cidade inteira?"**
- Um notebook processou cerca de 230 acolhimentos por minuto, em 2 UBS isoladas, sem erros.
- O limite real é a API do modelo e o vídeo. Isso ainda não foi medido em escala.

## 5. Segurança, ética e LGPD

**"Onde ficam os dados? A IA treina com eles?"**
- No servidor do município.
- Antes de ir ao modelo, o NER local mascara nome, CPF e telefone (98,4% dos nomes, contra 0% da regex).
- O áudio é transcrito no servidor e descartado. O plano de API não treina com os dados, e há modelo local como alternativa.

**"Qual a base legal?"**
- Tutela da saúde (LGPD, art. 11, II, f), mais consentimento específico para a teleconsulta (Lei 14.510/2022).
- Há RIPD preliminar e auditoria com cadeia de hash, sem conteúdo clínico no log.

**"Isso é dispositivo médico? Precisa de Anvisa?"**
- Provavelmente sim, como software de apoio (RDC 657/2022). A avaliação regulatória está nos próximos passos, antes de uso real.
- Hoje é protótipo, não validado clinicamente, e só com dados sintéticos.

**"A enfermagem pode classificar a distância? E a teleconsulta sem presencial?"**
- A classificação de risco é da enfermagem (Cofen 661/2021) e a telenfermagem é regulada (Cofen 696/2022). O app só organiza.
- Sem consulta presencial há 180 dias ou mais (ou sem data), a teleconsulta não é bloqueada: a equipe é avisada e a orientação ao paciente inclui a volta presencial à UBS (CFM 2.314/2022, art. 6º, decisão revisada pelo Godoy). Gestante não entra em teleconsulta.

**"Quem é responsável se der errado?"**
- O profissional, como hoje: ele revisa, decide e aprova, e tudo fica registrado com autor e horário.
- O sistema foi desenhado para que o erro da IA nunca baixe a prioridade de ninguém.

## 6. Escala e equipe

**"Isso escala para outras condições?"**
- Quase tudo já é genérico: fila, multi-UBS, teleconsulta com transcrição, orientações aprovadas, check-in, lembretes, painel e mascaramento.
- O que é específico da hipertensão é o questionário e as regras, em arquivo de configuração.
- O diabetes entra trocando esse arquivo, com regras validadas por médico, sem reescrever o sistema.

**"Por que vocês?"**
- Somos três pesquisadores de IA do CEIA-UFG, com pesquisa em detecção de alucinação de LLM, que é o verificador de evidência do produto.
- Temos um integrante de Medicina, que revisou as regras.
- Queremos fazer o piloto com o CEIA Saúde.

**"Usaram IA para programar?"**
- Sim, e declaramos (Claude Code, Codex, Gemini), sempre com revisão humana antes de entrar no código.
- As regras clínicas e os gabaritos passaram pelo integrante de Medicina.
- O componente de IA do produto, que é o NER e o verificador de evidência, é nosso.

---

## Cuidados na hora
- Diga sempre **"em casos sintéticos"** junto dos percentuais.
- Separe evidência (o que medimos) de hipótese (C5, economia, impacto).
- Pergunta sobre o desfecho clínico: responda que não medimos e diga como o piloto mediria.
- Se a demo cair: "o plano B é o vídeo", e siga sem pedir desculpa duas vezes.
