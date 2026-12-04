# AcolheAPS: dossiê de viabilidade e escalabilidade

*04/12/2026. Base para o slide 7, o slide 8 e a arguição.*

**Legenda:** ✅ medido nesta máquina, com dados sintéticos · 🟡 estimativa ou hipótese, a dizer como tal · ❌ não medido (vira tarefa na §10).

**Fontes internas:**
- `IMPLANTACAO_PILOTO_CUSTOS.md`
- `ESCALABILIDADE.md`
- `DEPLOY_ONLINE.md`
- `medicoes/custo_2026-12-04.json`
- `base/infra/ubs/README.md`
- `base/infra/online/README.md`
- `trabalho/tarefas_extras/PESQUISA_VIABILIDADE_ESCALA.md` (pesquisa com fontes oficiais de 04/12/2026)
- `trabalho/tarefas_extras/DIAGNOSTICO_MODELOS.md` (Maritaca S5 vs. MedGemma 2 local com `num_ctx=16384`)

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
| IA por diagnóstico situacional do território (4 eixos SUS, sob demanda) | R$ 0,015 (`S5-br-sp`) ou R$ 0,00 (MedGemma 2 local `num_ctx=16384`) | ✅ (`DIAGNOSTICO_MODELOS.md`) |
| Transcrição (faster-whisper) e filtro de nomes (NER) | R$ 0 de IA externa; rodam no servidor | ✅ |
| IA por UBS por mês (1.600 hipertensos, 1 acolhimento ou check-in por mês, 20% com teleconsulta) | **~R$ 32** (1.600 × 0,017 + 320 × 0,013 = R$ 31,36) | 🟡 conta sobre medição |
| IA por hipertenso por ano | ~R$ 0,24 | 🟡 |
| Com 10× mais uso | < R$ 400 por UBS por mês | 🟡 |
| Servidor (VM Linux no Brasil, compartilhada por várias UBS) | **US$ 47,39/mês** (`OCI VM.Standard.E4.Flex` São Paulo: 4 vCPU, 8 GB, 50 GB disco, 10 TB egresso; R$ 260,65/mês à taxa hipotética de R$ 5,50/US$ 🟡; rateada por 10 UBS ≈ R$ 26/UBS/mês) | ✅ cotação oficial 04/12 (`DEPLOY_ONLINE.md`) |
| Banda do TURN (só nas chamadas que não conectam direto) | Sonda pronta (`medir_turn.py`); medição em 4G/Wi-Fi pendente (OCI inclui 10 TB/mês) | ❌ |
| Treinamento | 2 h por profissional | 🟡 |
| Suporte e manutenção | ver §6 | 🟡 |

**Ordem de grandeza do retorno:**
- No SIH/SUS de 2025, Goiânia teve 4.969 internações cardiovasculares evitáveis pela APS, a um custo de R$ 18,2 mi, ou seja, **R$ 3.669/AIH** na média (IAM, valor médio nacional por AIH em 2025: R$ 5.764; microcusteio real de AVC: R$ 8.500–32.000+).
- **Uma internação evitada ≈ 9,5 anos de IA de uma UBS** (R$ 3.669 ÷ R$ 384 por ano). *É comparação de ordem de grandeza, não um resultado.*

**Quem paga (fontes vigentes conferidas em 04/12/2026 — ver `PESQUISA_VIABILIDADE_ESCALA.md` §Tema 5):**
- **Cofinanciamento da APS, componente de qualidade, indicador C5** (Portaria GM/MS nº 3.493/2024). A teleconsulta conta como consulta remota (boa prática A). Ver `IMPLANTACAO_PILOTO_CUSTOS.md` §1.
- **Programa SUS Digital** (Portaria GM/MS nº 3.232/2024, que institui o programa, e nº 3.233/2024, dos Planos de Ação de Saúde Digital): financia infraestrutura digital, interoperabilidade e telessaúde em estados e municípios. *(Atenção: o antigo **Informatiza APS**, Portaria 2.983/2019, foi **revogado pela Portaria 3.493/2024**; não citar Informatiza APS nem UBS Digital como vigentes no pitch.)*
- **Conectividade e equipamentos:** Fust (acordo MS/MCom) e Novo PAC Saúde para ampliação de conectividade nas UBS (no Censo UBS 2024, 94,6% têm alguma internet, 65,2% declaram acesso adequado e 52,2% têm equipamentos disponíveis para webconferência).
- **Contratação pública segura do piloto:** **CPSI (LC 182/2021, arts. 13–15)** — até R$ 1,6 milhão para testar solução inovadora com contratação subsequente sem nova licitação — além de **Consórcios Intermunicipais de Saúde (Lei 11.107/2005)** para ratear a VM entre municípios pequenos.

**Sem dependência de fornecedor:** o provedor de IA é uma variável (`LLM_PROVIDER`: Maritaca, Gemini ou Ollama local). No modo local, o custo por token vai a zero, em troca de servidor com GPU (ou CPU mais lenta): **Qwen 2.5 7B** atingiu 95% dev / 87,5% holdout2 com 0 subtriagens na triagem (`MEDGEMMA2_VIABILIDADE.md`) e **MedGemma 2 E4B q4** com `OLLAMA_NUM_CTX=16384` e `OLLAMA_THINK=0` gerou 3/3 JSONs válidos em 12,56 s no diagnóstico do território (`DIAGNOSTICO_MODELOS.md`).

---

## 3. Infraestrutura

| Onde | O que precisa | Status |
|---|---|---|
| **UBS (enfermagem, médico)** | Computador com navegador, webcam e fone (o mesmo do e-SUS PEC). Nada instalado | ✅ funciona em navegador comum |
| **ACS** | Celular ou tablet com navegador (modo assistido — TIC Saúde 2024: 53% das UBS utilizavam tablets) | ✅ |
| **Paciente** | Qualquer celular com navegador. Sem aplicativo, sem conta, sem CPF. Link pessoal com validade | ✅ |
| **Servidor central** | 1 VM por município (ou consórcio): app + NER + ASR em CPU + HTTPS (Caddy) + TURN (coturn), em Docker Compose | ✅ compose + scripts de operação (`base/infra/online/`); VM pública com HTTPS no ar desde 04/12 (GCP). 🟡 capacidade sustentada com NER + ASR + TURN não medida |
| **Rede do paciente** | Vídeo limitado a 640×480; cai para **só áudio** quando não há câmera | ✅ |
| **Consumo de dados do paciente** | Estimativa para 20 min: vídeo ≈ 75–150 MB; só áudio ≈ 5–10 MB | 🟡 a medir com `getStats` (F11) |
| **Capacidade de 1 VM** | Fila e painel com 1.000 casos: p95 de 333–422 ms, 0 erros (`i7` e `Ryzen 7800X3D`, porta 8854). Carga mista c=8: p95 de 2,2–3,9 s, 0 erros; estresse c=24: painel p95 6,85 s por leitura linear de `audit.jsonl` (`ESCALABILIDADE.md`) | ✅ (`ESCALABILIDADE.md`) |
| **Transcrição em CPU** | `faster-whisper small`: **1,50 min áudio/min CPU** (20,70 s relógio para 120 s); `base`: **4,28 min áudio/min CPU** (7,28 s) | ✅ medido em notebook (`DEPLOY_ONLINE.md`); validar na VM |

**Contexto do paciente (IBGE PNAD Contínua TIC 2024, PNS 2019 e Cetic.br TIC Domicílios 2024 — conferido em 04/12/2026):**
- **PNS 2019:** 23,9% dos adultos têm HAS (**36,6%** entre sem instrução/fundamental incompleto; **56,6%** em 65–74 anos; **62,1%** em 75+); dos atendimentos por hipertensão, **66,1%** em serviço público e **45,8%** em UBS.
- **PNAD Contínua TIC 2024 (IBGE):** **69,8%** das pessoas de **60+ anos** usam internet (87,9% diariamente), **78,1%** têm celular próprio, >98% acessam pelo celular e >91% usam aplicativos de mensagem (WhatsApp).
- **TIC Domicílios 2024 (Cetic.br):** 84% da população 10+ usa internet; dos cerca de 29 milhões que não usaram internet, **cerca de metade (14 milhões) tem 60 anos ou mais**.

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
| Troca de modelo de IA com portão de qualidade | `LLM_PROVIDER` + portão automático (`eval/portao.py`, hoje para `mock`/`maritaca`; `eval/run_triagem.py` para `ollama`/`gemini`). Regra: nenhuma troca vai para produção sem repetir 0 subtriagem e 0 emergência perdida |
| Testes automáticos | 378+ testes de backend (`pytest`) + 5 contratos + 14 grupos de fluxo (`fluxos.cjs`) + E2E de navegador |
| Rastreabilidade | Auditoria com cadeia de hash, sem conteúdo clínico; `GET /api/saude` e `GET /api/saude/detalhe` |

**O que já está pronto em `base/infra/online/` e o que ainda falta:**
- ✅ **Backup, restauração, atualização, reversão e monitoramento:** scripts e roteiro implementados em `base/infra/online/` (`README.md`, `validar_backup.py`, `monitorar.py`, `GET /api/saude/detalhe`); testados localmente em arquivos/processos nativos (validação em volumes Docker da VM pública pendente — ver `DEPLOY_ONLINE.md`).
- ❌ **Retenção:** prazos para casos, auditoria e transcrições (alinhar com o RIPD).
- ❌ **Licença do código:** o repositório **não tem LICENSE**. Decisão do Pedro e da equipe:
  - **Apache-2.0** (permissiva, facilita parcerias e startup);
  - **AGPL-3.0** (obriga quem oferecer como serviço a abrir as mudanças, mais "bem público").
- ❌ **Enquadramento Anvisa (RDC 657/2022):** o painel territorial trabalha apenas com agregados (fora de SaMD), mas o módulo clínico de acolhimento/suporte à decisão precisa de consulta formal de enquadramento na Anvisa na Fase 0 do piloto antes de uso clínico rotineiro.
- 🟡 Para muitas UBS numa instância (ex.: Goiânia, 88 Centros de Saúde/UBS no CNES em dez/2025): **PostgreSQL + Redis** + réplicas stateless (hoje há estado em memória, 1 worker SQLite e leitura linear de `audit.jsonl` por escrita — ver `ESCALABILIDADE.md` e `PESQUISA_VIABILIDADE_ESCALA.md`).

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
- instância única (1 worker Uvicorn) e SQLite com escrita serializada;
- `audit.py` lê o `audit.jsonl` inteiro a cada escrita (`O(N)`), levando o painel a p95 de 3,4–3,9 s em c=8 e 6,85 s em c=24 com 1.000 casos (`ESCALABILIDADE.md`);
- capacidade sustentada em VM pública (NER + ASR + TURN simultâneos) ainda não medida;
- para escala municipal (ex.: Goiânia, 88 Centros de Saúde/UBS no CNES em dez/2025), migrar estado e auditoria para PostgreSQL + Redis.

## 8. Sustentabilidade (modelo de continuidade)

Três caminhos, que **não se excluem**. A equipe escolhe a frase do pitch:
1. **Bem público:** código aberto e o município opera, com apoio do CEIA Saúde.
2. **Spin-off do CEIA:** serviço por UBS com suporte e atualização (contratável via CPSI — LC 182/2021, até R$ 1,6 milhão com contratação subsequente sem nova licitação). O preço cobre infraestrutura, IA e suporte.
3. **Consórcio regional:** uma VM ou cluster compartilhado por vários municípios pequenos (Lei 11.107/2005), com custo rateado.

O edital prevê "continuidade junto ao CEIA Saúde", então o **piloto com o CEIA** é o próximo passo natural.

---

## 9. Perguntas prováveis da banca (respostas curtas)

> Ver também as **"6 perguntas da banca" por perfil de jurado** (gestão pública, assistência, tecnologia, healthtech, investimento e surpresa) com arquivos/fontes em `trabalho/tarefas_extras/PESQUISA_VIABILIDADE_ESCALA.md`.

| Pergunta | Resposta |
|---|---|
| **"Quanto custa por UBS?"** | IA ~R$ 32/mês (medido por chamada, projetado para 1.600 hipertensos). VM de referência em São Paulo: **US$ 47,39/mês** (R$ 260,65/mês a R$ 5,50/US$, ~R$ 26/UBS rateada por 10 UBS — `DEPLOY_ONLINE.md`). Na UBS, zero: usa o computador do e-SUS |
| **"E o idoso sem smartphone?"** | Modo assistido com o ACS ou um familiar e atendimento humano; o link é só um dos canais (PNAD TIC 2024: 69,8% dos 60+ usam internet; 30,2% precisam de canal assistido/presencial) |
| **"Por que o médico usaria?"** | Porque ele digita menos (consultas curtas: estudos brasileiros citados por Irving et al., *BMJ Open* 2017, mediram 6 a 7 min; medir no piloto): recebe o resumo, o SOAP e o rascunho das orientações e só revisa. A decisão continua dele, e fica registrada |
| **"Quem mantém depois do desafio?"** | TI do município opera (backup, restauração, atualização e monitoramento já roteirizados em `base/infra/online/`); mantenedor (CEIA ou spin-off) atualiza; responsável clínico cuida das regras. Pilha simples, testes automáticos e portão de avaliação para qualquer troca de modelo |
| **"E se a Maritaca subir o preço ou sair do ar?"** | Troca por variável (Gemini ou modelo local — Qwen 7B / MedGemma 2 E4B `num_ctx=16384`). Se cair ou atingir `ACOLHE_TETO_IA_MES`, o caso segue por regra local para revisão manual sem perder o 192 |
| **"Integra com o e-SUS?"** | Hoje, cópia SOAP de um clique e exportação FHIR R4 (`GET /api/acolhe/fila/{id}/fhir`). No piloto, a integração oficial (LEDI/Thrift ou RNDS), quando o município habilitar |
| **"Escala para o Brasil?"** | Uma instância por município (controlador LGPD) ou consórcio regional; multi-UBS medido; novas linhas por configuração (fila, vídeo, auditoria e orientações são comuns; cada linha nova precisa de configuração e validação clínica) |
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

**Referências externas (atualizadas em 04/12/2026 — lista completa com datas de acesso em `trabalho/tarefas_extras/PESQUISA_VIABILIDADE_ESCALA.md`):**
- [Censo Nacional das UBS 2024 (SAPS/MS)](https://www.gov.br/saude/pt-br/composicao/saps/censo-das-ubs)
- [TIC Saúde 2024 (Cetic.br)](https://cetic.br/pt/pesquisa/saude/)
- [PNAD Contínua TIC 2024 (IBGE)](https://www.ibge.gov.br/estatisticas/sociais/trabalho/17270-pnad-continua.html)
- [TIC Domicílios 2024: principais resultados (Cetic.br)](https://cetic.br/media/analises/tic_domicilios_2024_principais_resultados.pdf)
- [Portaria GM/MS nº 3.493/2024 (Cofinanciamento APS e revogação do Informatiza APS)](https://bvsms.saude.gov.br/bvs/saudelegis/gm/2024/prt3493_11_04_2024.html)
- [Portaria GM/MS nº 3.232/2024 (Programa SUS Digital)](https://bvsms.saude.gov.br/bvs/saudelegis/gm/2024/prt3232_04_03_2024.html)
- [Lei Complementar nº 182/2021 — CPSI (Marco Legal das Startups)](https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp182.htm)
- [Anvisa RDC nº 657/2022 (Software como Dispositivo Médico — SaMD)](https://bvsms.saude.gov.br/bvs/saudelegis/anvisa/2022/rdc0657_24_03_2022.html)
- *(Histórico — revogadas/encerradas, não citar como vigentes: Portaria nº 2.983/2019 Informatiza APS, Portaria nº 3.193/2020 e Portaria GM/MS nº 1.355/2022 UBS Digital.)*

---

## 11. Melhorias de produto que agregam a viabilidade (04/12, ~10h)

Não basta medir e documentar: o produto precisa **mostrar** custo, facilidade e manutenção funcionando.

**Regras para todos os itens:**
- nenhuma regra clínica muda;
- nada de conteúdo clínico em contadores e logs;
- checagens de saúde não chamam a IA paga;
- testes verdes e PRs pequenos;
- o que aparece no vídeo entra até as **14h30**.

**O que já existe e conta a favor:**
- se a IA cai, o acolhimento segue com formulário + regras e vai para revisão manual (`LLMIndisponivel` → `ia_indisponivel_revisao_manual` no painel);
- o painel já mede o tempo até a 1ª ação, os casos com ajuda, as orientações lidas e a piora que voltou à fila.

| # | Ponto | Melhoria | Por que agrega | Dono | Pronto quando |
|---|---|---|---|---|---|
| **C1** | Custo | **Contador de uso da IA** (`app/uso_ia.py` + gancho em `llm.py`): etapa, provedor, modelo, tokens de entrada e saída e custo pela tabela de preço configurável. **Sem conteúdo.** Grava em `data/uso_ia.jsonl` | Troca o "R$ 32 projetado" por um "R$ X medido no uso" | Codex (F5) | Testes; acolhimento e teleconsulta registram as chamadas |
| **C2** | Custo / segurança | **Teto mensal de IA** (`ACOLHE_TETO_IA_MES`, em R$): ao atingir, `llm.py` lança `LLMIndisponivel("teto mensal")` e o caso segue pelo caminho que já existe (formulário + regras + revisão manual) | O gestor controla o gasto, e a IA nunca vira ponto único de falha | Codex (F5) | Teste: com o teto atingido, alarme → 192 e prioridade por regra iguais |
| **C3** | Custo | **Bloco "Custo de IA" no painel**: mês corrente, por acolhimento, por teleconsulta, projeção do mês e aviso de teto | O custo fica visível para quem paga | Escala (F6) na API; Bruno (F4) na tela | `GET /api/painel` com `custo_ia`; bloco no painel |
| **C4** | Custo | **Acolhimento mais barato**: menos chamadas e tokens (hoje 4,4 chamadas e ~12,7 mil tokens). Meta −20% | Custo menor, provado | Codex (F5), depois das linhas de base | Só promove se o dev mantiver 8/8 e 0 subtriagem |
| **I1** | Infra / manutenção | **`GET /api/saude/detalhe`** (equipe ou TI): banco, cadeia da auditoria, NER, ASR, LLM configurado e último erro (sem chamada paga), versão, há quanto tempo está no ar. `/api/saude` continua simples | A TI vê o estado sem abrir o servidor | Escala (F6); bloco "Status do sistema" no painel: Bruno (F4) | Testes; sem dado de paciente |
| **I2** | Infra | **"Entrar só com áudio (gasta menos internet)"** | Pacote de dados do paciente | Eduardo (F3) | É o V5 |
| **P1** | Adesão (profissionais) | **Indicadores de adesão** no painel: % de rascunhos de orientação aprovados **sem edição**; mediana de minutos entre rascunho pronto e aprovado; % de resumos da teleconsulta editados; acolhimentos por perfil | Mede, no próprio uso, se o rascunho poupa trabalho: é a métrica do piloto | Escala (F6) na API; Bruno (F4) na tela | `GET /api/painel` com `adesao` |
| **P2** | Adesão (profissionais) | **"Como usar em 2 minutos"** por perfil (enfermagem, médico, ACS): página curta com prints, link no cabeçalho da equipe | Treinamento e autonomia | Bruno (F4) | Página + link |
| **P3** | Adesão (profissionais) | **Guia rápido imprimível** (1 página por perfil) + **roteiro do treinamento de 2 h** | Viabilidade concreta para o piloto | Claude | `trabalho/entregas/TREINAMENTO.md` |
| **A1** | Adesão (pacientes) | **Aviso contra golpe** nas páginas do paciente: "A UBS nunca pede senha, dinheiro ou dados de banco por aqui", com o nome da UBS visível | Confiança no link | Bruno (F4) em `paciente.html`; Eduardo (F3) em `cuidado.html` | Texto simples, sem alarmismo |
| **A2** | Adesão (pacientes) | **"Foi fácil?"** no fim do acolhimento e no link (3 carinhas, sem texto livre) → % de "fácil" no painel | Dá número à adesão do paciente | Escala (F6): `POST /api/paciente/avaliacao` + painel; Bruno (F4): a interface | Testes; sem dado pessoal |
| **A3** | Adesão (pacientes) | **Cartaz A4 da UBS** com QR para o acolhimento, aviso contra golpe e 192 | Entrada sem atrito; mostra a implantação real no vídeo e no pitch | Claude (depois da URL online da F10) | PDF ou HTML imprimível |
| **M1** | Manutenção | **Portão automático para troca de modelo**: `python -m eval.portao` roda dev + holdout da triagem e falha se subtriagem > 0, emergência perdida > 0 ou acerto cair mais de 2 p.p. em relação à linha de base guardada | "Nenhuma troca de modelo vai para produção sem passar no portão" vira código | Codex (F5) | Comando + README; teste do portão com o mock |
| **M2** | Manutenção | **`GET /api/versao`** (tag e commit), versão no rodapé da equipe e `CHANGELOG.md` | Suporte sabe o que está rodando | Escala (F6); rodapé: Bruno (F4) | Testes |
| **M3** | Manutenção | Backup, restauração, atualização, reversão e monitoramento | Operação pela TI municipal | Online (F10) | É o V2 |
| **M4** | Manutenção / segurança | **E2E de resiliência**: IA fora do ar e teto atingido (C2) → o acolhimento continua, o 192 funciona e o caso vai para revisão manual | Prova que a IA não é ponto único de falha | E2E (F11) | 2 cenários verdes |
| **M5** | Sustentabilidade | `LICENSE` | Código aberto de fato | Pedro decide (Apache-2.0 ou AGPL-3.0) | Arquivo na raiz |
