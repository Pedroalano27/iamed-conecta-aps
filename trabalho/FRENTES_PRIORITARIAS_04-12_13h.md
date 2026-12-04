# AcolheAPS: 5 frentes prioritárias (04/12, 13h). Substitui F1–F11

## 1. Revisão contra o desafio, o edital e o ebook

### Jornada pedida no documento da Trilha 1: completa
| Item do desafio | Estado |
|---|---|
| Entrada digital e coleta estruturada | ✅ celular, texto ou voz, modo assistido (ACS ou familiar), fatos confirmados |
| Triagem assistida por IA, com critério transparente e revisão humana | ✅ regras fixas + evidência grifada; só humano baixa a prioridade |
| Encaminhamento para teleatendimento ou presencial | ✅ 192 / no dia / teleconsulta / ACS (regra dos 180 dias) |
| Resumo clínico antes ou durante a consulta | ✅ resumo pré-consulta e resumo da teleconsulta com origem |
| Apoio à decisão sem substituir o profissional | ✅ rascunhos com [PENDENTE], aprovação explícita |
| Pós-consulta: orientações, lembretes, sinais de alerta, reavaliação | ✅ sinal de alerta obrigatório, Web Push, check-in "Piorei" volta à fila |
| Privacidade, consentimento, segurança e registro de decisões | ✅ NER local, 2 consentimentos, auditoria com hash, RIPD |

**Pontos valorizados:** explicabilidade, continuidade e profissional no centro estão fortes. "Simplicidade" ainda **não foi provada num celular real**.

### O que falta: os entregáveis (edital, item 16; ebook, "Antes de enviar")
| Entregável (até 05/12 às 11h) | Estado às 13h |
|---|---|
| MVP ou acesso à demo | 🟡 funciona, mas o link é de túnel temporário (muda a cada reinício) e não há plano B gravado |
| Pitch (arquivo) | 🔴 só o roteiro em `.md`, parado desde as 3h |
| Resumo executivo de 1 página | 🔴 o rascunho tem 1.241 palavras (cabem cerca de 550) |
| Vídeo de até 2 min | 🔴 só o roteiro |
| Componentes e fontes declarados | 🔴 `DECLARACAO_COMPONENTES.md` parado desde 03/12, 18h |

**Conclusão:** o código está bom, e a nota agora depende dos entregáveis. A partir de agora, **nenhuma feature nova**: só o que aparece no vídeo, na demo ou nos slides.

---

## 2. As 5 frentes
| # | Frente | Quem | Prazo | Pronto quando |
|---|---|---|---|---|
| **1** | **Entregáveis escritos:** resumo de 1 página (PDF), slides do pitch (8 min), declaração de componentes e fontes, arguição (perguntas difíceis) | **Claude** escreve; **Pedro** revisa | declaração 15h · resumo 16h · slides 18h · arguição 19h | PDF de 1 página; deck que baixa em .pptx/PDF; ensaio cronometrado ≤ 8 min |
| **2** | **Vídeo ≤ 2 min:** jornada inteira com a cena "3 dias depois, Piorei volta à fila" | **Pedro** grava; **Claude** faz o roteiro; **Codex (F5)** deixa 3 casos estáveis em replay | roteiro 14h · casos 14h30 · gravação 15h–16h · editado 20h | vídeo ≤ 2:00 sem pausa de IA, com dados inventados visíveis |
| **3** | **Teste contínuo ponta a ponta + celular real** | **script `e2e_continuo.sh`** (a cada 15 min, fora do sandbox) + **Codex (E2E)** corrige testes e registra bugs; **Bruno e Eduardo**: roteiros do guia em Android e iPhone e vídeo Wi-Fi × 4G | celular 15h · suíte sem falha A/B às 20h | `E2E_ULTIMA_EXECUCAO.md` verde; bugs de celular em `BUGS_04-12.md` |
| **4** | **Pesquisa para o pitch:** números de hipertensão e APS, custos, adesão, telessaúde e relatos, todos com fonte | **Codex (pesquisa)** | 10 números conferidos às 16h | `trabalho/entregas/PESQUISA_PITCH.md` com selo [conferido] |
| **5** | **Estabilidade e acesso para a banca:** link estável, bugs A/B, desempenho do painel, congelamento | **Codex (Escala)**: bugs de backend; **Codex (Online)**: link estável; **Bruno**: bugs de tela; **Eduardo**: bugs de teleconsulta e M2 (`/api/versao` + CHANGELOG) | decisão do link 16h (Pedro) · congelar 22h · dev→main sábado 7h | link que não muda; 0 bug A/B aberto; plano B (vídeo) pronto |

## 3. O que sai da mesa (pausado até depois da entrega)
- C4 (−20% de tokens);
- V3 e outros documentos de escala além do dossiê;
- MedGemma;
- novas telas ou rotas que não aparecem no vídeo nem nos slides;
- cenários E2E além da lista do briefing.

## 4. Regras até o congelamento
- **Bruno e Eduardo** mandam PR para dev, revisado pelo Claude em até 30 min. Não mexem em `base/configs/*.yaml`.
- **Depois das 22h:** só correção de bug A/B, com teste.
- A **demo (8765)** e a **versão dos médicos (8790)** não são alvo de nenhum agente.
