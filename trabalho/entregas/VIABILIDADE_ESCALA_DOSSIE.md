# AcolheAPS: dossiê de viabilidade e escalabilidade

*04/12/2026. Base para o slide 7, o slide 8 e a arguição.*

**Legenda:** ✅ medido nesta máquina, com dados sintéticos · 🟡 estimativa ou hipótese, a dizer como tal · ❌ não medido (vira tarefa na §10).

**Fontes internas:**
- `IMPLANTACAO_PILOTO_CUSTOS.md`
- `ESCALABILIDADE.md`
- `medicoes/custo_2026-12-04.json`
- `base/infra/ubs/README.md`

**Critérios envolvidos:** Viabilidade de implantação (15) e Escalabilidade e sustentabilidade (10). Viabilidade é o **3º critério de desempate**.

---

## 1. Resposta de 30 segundos (para o pitch)

> "Para a UBS, o custo é um navegador. A equipe usa o computador que já tem para o e-SUS, e o paciente usa o celular que já tem, sem baixar aplicativo e sem criar conta. Um único servidor do município atende todas as UBS. A IA custa cerca de **R$ 32 por mês por UBS** (medido), e uma única internação cardiovascular evitada paga cerca de **9 anos** disso. O profissional não ganha trabalho: recebe o caso resumido e o rascunho do registro e das orientações, e só revisa e aprova. Para manter, basta Python, HTML puro e Docker. Regra clínica é um arquivo YAML. Trocar o modelo de IA é uma variável, e nenhuma troca entra sem passar de novo pelo mesmo teste de 40 casos."

---

## 2. Custo

| Item | Valor | Status |
|---|---|---|
| IA por acolhimento (conversa + extração, Maritaca S5) | R$ 0,017 | ✅ |
| IA por teleconsulta (resumo + orientações) | R$ 0,013 | ✅ |
| Transcrição (faster-whisper) e filtro de nomes (NER) | R$ 0 de IA externa; rodam no servidor | ✅ |
| IA por UBS por mês (1.600 hipertensos, 1 acolhimento ou check-in por mês, 20% com teleconsulta) | **~R$ 32** (1.600 × 0,017 + 320 × 0,013 = R$ 31,36) | 🟡 conta sobre medição |
| IA por hipertenso por ano | ~R$ 0,24 | 🟡 |
| Com 10× mais uso | < R$ 400 por UBS por mês | 🟡 |
| Servidor (VM do município ou nuvem no Brasil, compartilhada por todas as UBS) | **a cotar** (a F10 registra especificação e preço com data) | ❌ |
| Banda do TURN (só nas chamadas que não conectam direto) | a medir | ❌ |
| Treinamento | 2 h por profissional | 🟡 |
| Suporte e manutenção | ver §6 | 🟡 |

**Ordem de grandeza do retorno:**
- No SIH/SUS de 2025, Goiânia teve 4.969 internações cardiovasculares evitáveis pela APS, a um custo de R$ 18,2 mi, ou seja, ~R$ 3.660 por internação.
- **Uma internação evitada ≈ 9,5 anos de IA de uma UBS** (R$ 3.660 ÷ R$ 384 por ano). *É comparação de ordem de grandeza, não um resultado.*

**Quem paga (hipóteses de financiamento a validar com o município):**
- **Cofinanciamento da APS, componente de qualidade, indicador C5** (Portaria GM/MS nº 3.493/2024). A teleconsulta conta como consulta remota (boa prática A). Ver `IMPLANTACAO_PILOTO_CUSTOS.md` §1.
- **Informatiza APS:** criado pela Portaria nº 2.983/2019, com incentivo mensal a equipes informatizadas e recurso para equipamentos de UBS (Portaria nº 3.193/2020). A UBS que já usa prontuário eletrônico tem o computador de que o AcolheAPS precisa. *Conferir o texto consolidado em vigor.*
- **UBS Digital** (Portaria GM/MS nº 1.355/2022): piloto com incentivo mensal adicional por equipe informatizada. *Conferir se está vigente antes de citar valor.*

**Sem dependência de fornecedor:** o provedor de IA é uma variável (`LLM_PROVIDER`: Maritaca, Gemini ou Ollama local). No modo local, o custo por token vai a zero, em troca de um servidor com GPU.

---

## 3. Infraestrutura

| Onde | O que precisa | Status |
|---|---|---|
| **UBS (enfermagem, médico)** | Computador com navegador, webcam e fone (o mesmo do e-SUS PEC). Nada instalado | ✅ funciona em navegador comum |
| **ACS** | Celular ou tablet com navegador (modo assistido) | ✅ |
| **Paciente** | Qualquer celular com navegador. Sem aplicativo, sem conta, sem CPF. Link pessoal com validade | ✅ |
| **Servidor central** | 1 VM por município (ou consórcio): app + NER + ASR em CPU + HTTPS (Caddy) + TURN (coturn), em Docker Compose | 🟡 compose da UBS ✅; pilha online em andamento (F10) |
| **Rede do paciente** | Vídeo limitado a 640×480; cai para **só áudio** quando não há câmera | ✅ |
| **Consumo de dados do paciente** | Estimativa para 20 min: vídeo ≈ 75–150 MB; só áudio ≈ 5–10 MB | 🟡 a medir com `getStats` (F11) |
| **Capacidade de 1 VM** | Fila e painel com 1.000 casos: p95 de 333–422 ms, 0 erros. Carga mista em duas UBS: p95 de 2,2–3,7 s, 0 erros | ✅ (`ESCALABILIDADE.md`) |
| **Transcrição em CPU** | Minutos de áudio por minuto de CPU; teleconsultas por hora por VM | ❌ (F10) |

**Contexto do paciente (TIC Domicílios 2024, Cetic.br):**
- 84% da população com 10 anos ou mais usa a internet;
- entre pessoas de **60 anos ou mais**, cerca de **59%** são usuárias (63% no indicador ampliado);
- nessa faixa, a maioria acessa **só pelo celular**;
- quase metade dos desconectados tem 60 anos ou mais.

*Conferir os números na tabela C2 antes do slide.*

**Implicação de desenho:** celular em primeiro lugar, mais o **modo assistido** (ACS ou familiar) e o atendimento humano para quem está fora da internet.

---

## 4. Adesão dos profissionais

**Por que aderir:**

| Ganho | Como o AcolheAPS entrega |
|---|---|
| Menos digitação | Resumo pré-consulta pronto, texto SOAP pronto para o PEC e rascunho das orientações a partir da própria fala |
| Fila organizada | Prioridade por regra com fonte (CAB 37, SBC, CFM) e a evidência grifada no relato |
| Menos idas desnecessárias à UBS | Teleconsulta só quando elegível; presencial quando a regra pede |
| Proteção do profissional | A IA não decide; aprovação explícita por versão e hash; auditoria encadeada; [PENDENTE] bloqueia a aprovação; consentimento registrado (CFM 2.314/2022) |
| Ganho para a gestão | Painel com indicadores ligados ao C5 e ao Previne |

**Barreiras e como respondemos:**

| Barreira provável | Resposta | Status |
|---|---|---|
| "Mais um login" | No piloto, login do município (SSO ou gov.br/e-SUS, perfil do CNES). No MVP, PIN de demonstração | 🟡 planejado (`sessao.py`) |
| "Mais uma tela" | Um clique copia o SOAP para o PEC; FHIR R4 pronto para a integração oficial | ✅ cópia / 🟡 integração |
| "Não confio na IA" | Fase **sombra** de 8 semanas (o app sugere, a equipe decide como hoje, e comparamos); números do holdout; evidência literal | ✅ desenho / ❌ campo |
| "Revisar rascunho dá trabalho" | Rascunho curto, por seções, com o trecho de origem de cada item | ❌ tempo não medido |
| "E se errar?" | Regra de parada do piloto; só o humano baixa a prioridade; 192 sem IA | ✅ |

**Evidência que dá para produzir hoje** (honesta, sem ser campo) → §10:
- tempo de revisão e aprovação de rascunho × escrever do zero, com o Godoy;
- questionário SUS (System Usability Scale) com 3–5 pessoas.

**Estratégia de adesão no piloto:**
- 1 profissional de referência por UBS;
- treinamento de 2 h;
- fase sombra;
- reunião semanal de 15 min com os casos discordantes;
- indicador "% de rascunhos editados".

---

## 5. Adesão dos pacientes

| Barreira | Resposta no produto | Status |
|---|---|---|
| Idoso, pouca escolaridade | Letras grandes, 1 pergunta por tela, figuras, **"Ouvir"**, voz, "Não entendi" | ✅ (revisão Nielsen/WCAG) |
| Sem celular ou sem internet | **Modo assistido** (ACS ou familiar), atendimento humano, telefone | ✅ |
| Custo de dados | Vídeo limitado; só áudio sem câmera | ✅ / ❌ falta botão explícito "Entrar só com áudio (gasta menos internet)" (F3) |
| **Medo de golpe por link** | O link é entregue pela própria UBS (balcão, ACS ou QR no cartaz) e a página mostra o nome da unidade; o e-mail não tem conteúdo clínico | 🟡 pôr no roteiro do piloto e na arguição |
| Esquecer de voltar | Lembrete no celular **sem conteúdo**, agenda do celular, data combinada visível; silêncio vira busca ativa do ACS | ✅ |
| Privacidade | Sem CPF ou conta; mascaramento local antes da IA; áudio não guardado | ✅ |

**Métricas do piloto:**
- taxa de conclusão do acolhimento;
- % feito em modo assistido;
- tempo para concluir;
- % de check-in respondido;
- "foi fácil?" (1 pergunta).

**Hoje:** o teste das 11h no celular inclui uma pessoa de fora no papel de paciente idosa (F4). Registrar tempo e se precisou de ajuda.

---

## 6. Manutenção

**O que já facilita:**

| Item | Situação |
|---|---|
| Pilha simples | Python/FastAPI, HTML/CSS/JS puro (sem build), SQLite, Docker Compose. Um desenvolvedor júnior entende |
| Regra clínica sem código | YAML (`configs/triagem_has.yaml`, `acolhe_has.yaml`) + testes + assinatura do responsável clínico |
| Nova linha de cuidado | Módulo plugável (`ACOLHE_LINHA`, `docs/LINHAS_DE_CUIDADO.md`) |
| Troca de modelo de IA com portão de qualidade | `LLM_PROVIDER` + avaliação no **holdout** (`eval/run_triagem.py`, `run_conversa.py`). Regra: nenhuma troca vai para produção sem repetir 0 subtriagem e 0 emergência perdida |
| Testes automáticos | 312 de backend + contratos + 12 grupos de fluxo + E2E de navegador (F11, em construção) |
| Rastreabilidade | Auditoria com cadeia de hash, sem conteúdo clínico; `GET /api/saude` |

**O que falta (vira tarefa na §10):**
- ❌ **Backup e restauração** do SQLite e da auditoria (roteiro testado).
- ❌ **Atualização e reversão** (versão com tag, `docker compose pull`/`up`, como voltar).
- ❌ **Monitoramento:** checagem do `/api/saude`, NER e ASR, com alerta.
- ❌ **Retenção:** prazos para casos, auditoria e transcrições (alinhar com o RIPD).
- ❌ **Licença do código:** o repositório **não tem LICENSE**. Decisão do Pedro e da equipe:
  - **Apache-2.0** (permissiva, facilita parcerias e startup);
  - **AGPL-3.0** (obriga quem oferecer como serviço a abrir as mudanças, mais "bem público").
- 🟡 Para muitas UBS numa instância: Postgres + Redis (hoje há estado em memória e uma instância só).

**Quem mantém (modelo proposto):**
- **TI do município:** opera a VM (backup, atualização, monitoramento).
- **Mantenedor** (CEIA Saúde ou spin-off): atualizações, avaliação de modelos e suporte nível 2.
- **Responsável clínico:** regras e frases de segurança.

O esforço mensal estimado ainda não foi medido. Dizer "a medir no piloto".

---

## 7. Escalabilidade

**O que existe:**

| Item | Status |
|---|---|
| Multi-UBS: fila, painel e vídeo isolados por unidade, inclusive sob carga (120 de 120 respostas corretas) | ✅ |
| Uma instância por município: o município é o **controlador** (LGPD) e os dados ficam com ele; consórcios regionais podem compartilhar a VM | 🟡 |
| Novas linhas de cuidado (diabetes, gestação) por configuração, cada uma com validação clínica própria | 🟡 mecanismo ✅, conteúdo ❌ |

**Limites ditos com honestidade:**
- instância única;
- SQLite;
- painel lento sob carga mista (p95 de 3,7 s; a F6 está otimizando);
- capacidade sustentada não medida.

## 8. Sustentabilidade (modelo de continuidade)

Três caminhos, que **não se excluem**. A equipe escolhe a frase do pitch:
1. **Bem público:** código aberto e o município opera, com apoio do CEIA Saúde.
2. **Spin-off do CEIA:** serviço por UBS com suporte e atualização. O preço cobre infraestrutura, IA e suporte.
3. **Consórcio regional:** uma VM para vários municípios pequenos, com custo rateado.

O edital prevê "continuidade junto ao CEIA Saúde", então o **piloto com o CEIA** é o próximo passo natural.

---

## 9. Perguntas prováveis da banca (respostas curtas)

| Pergunta | Resposta |
|---|---|
| **"Quanto custa por UBS?"** | IA ~R$ 32/mês (medido por chamada, projetado para 1.600 hipertensos). Servidor compartilhado por todas as UBS do município (a cotar). Na UBS, zero: usa o computador do e-SUS |
| **"E o idoso sem smartphone?"** | Modo assistido com o ACS ou um familiar e atendimento humano; o link é só um dos canais |
| **"Por que o médico usaria?"** | Porque ele digita menos: recebe o resumo, o SOAP e o rascunho das orientações e só revisa. A decisão continua dele, e fica registrada |
| **"Quem mantém depois do desafio?"** | TI do município opera; mantenedor (CEIA ou spin-off) atualiza; responsável clínico cuida das regras. Pilha simples, testes automáticos e portão de avaliação para qualquer troca de modelo |
| **"E se a Maritaca subir o preço ou sair do ar?"** | Troca por variável (Gemini ou modelo local). A regra clínica não depende do LLM, por isso dois modelos deram resultado parecido |
| **"Integra com o e-SUS?"** | Hoje, cópia SOAP de um clique e exportação FHIR R4. No piloto, a integração oficial (LEDI/Thrift ou RNDS), quando o município habilitar |
| **"Escala para o Brasil?"** | Uma instância por município (controlador LGPD); multi-UBS medido; novas linhas por configuração, com validação clínica |
| **"E o golpe do link?"** | O link é entregue pela UBS, a página mostra o nome da unidade, nada clínico vai por e-mail ou aviso, e nunca pedimos senha nem dado bancário |

---

## 10. Tarefas de hoje (distribuídas nas frentes)

| # | Tarefa | Frente | Saída |
|---|---|---|---|
| V1 | Especificação e **preço datado** da VM de referência (4 vCPU, 8 GB, Brasil); **minutos de áudio por minuto de CPU** do ASR; tráfego do TURN numa chamada | F10 (Codex `online`) | `DEPLOY_ONLINE.md`, tabela "custo do servidor" |
| V2 | **Backup e restauração** testados, **atualização e reversão**, **monitoramento** (`/api/saude` + NER + ASR) | F10 (infra) | `base/infra/online/README.md` |
| V3 | Tabela **"1 VM atende X UBS"**, combinando a carga medida com a capacidade do ASR (V1); **custo total por UBS** (IA + servidor rateado); seção **Manutenção e retenção** | F6 (Escala) | `IMPLANTACAO_PILOTO_CUSTOS.md`, `ESCALABILIDADE.md` |
| V4 | **Consumo de dados** por minuto em vídeo e em só áudio, com `getStats` | F11 (Codex `e2e`) | `E2E_RESULTADOS.md` |
| V5 | Botão **"Entrar só com áudio (gasta menos internet)"** no link do paciente e na tela do médico | F3 (Eduardo) | PR |
| V6 | **Tempo de revisão e aprovação** de 2 rascunhos × escrever do zero (cronômetro) | F8 (Godoy) | `medicoes/usabilidade_2026-12-04.md` |
| V7 | **Questionário SUS** (10 itens) com 3–5 pessoas no teste das 11h, incluindo a pessoa de fora no papel de idosa | F4 (Bruno) + Pedro | idem |
| V8 | **Decidir a licença** (Apache-2.0 ou AGPL-3.0) e criar `LICENSE` | Pedro | `LICENSE` |
| V9 | Slide 7 em 4 quadrantes (Custo · Infra · Adesão · Manutenção), um número por quadrante, com ✅/🟡 | F1 (Eduardo) | slide |
| V10 | Conferir os números da TIC Domicílios (C2) e das portarias (Informatiza APS, UBS Digital) antes do slide | F9 (Claude) | este dossiê |

**Referências externas:**
- [TIC Domicílios 2024: principais resultados (Cetic.br)](https://cetic.br/media/analises/tic_domicilios_2024_principais_resultados.pdf)
- [TIC Domicílios 2024: tabela C2](https://cetic.br/en/tics/domicilios/2024/individuos/C2/)
- [TIC Domicílios 2024: tabela C16A](https://cetic.br/en/tics/domicilios/2024/individuos/C16A)
- [Portaria nº 2.983/2019 (Informatiza APS)](https://www.saude.sp.gov.br/resources/cve-centro-de-vigilancia-epidemiologica/areas-de-vigilancia/doencas-cronicas-nao-transmissiveis/observatorio-promocao-a-saude/legislacao/portarian2.983de11denovembrode2019.pdf)
- [Portaria nº 3.193/2020](https://www.saude.mg.gov.br/wp-content/uploads/2025/01/PORTARIA-No-3.193-DE-27-DE-NOVEMBRO-DE-2020.pdf)
- [Portaria GM/MS nº 1.355/2022 (UBS Digital)](https://ses.sp.bvs.br/wp-content/uploads/2022/06/U_PT-MS-GM-1355_030622.pdf)
