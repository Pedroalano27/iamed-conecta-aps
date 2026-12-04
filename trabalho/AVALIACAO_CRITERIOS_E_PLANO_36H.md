# AcolheAPS: onde estamos em cada critério e o plano das próximas 36 h (03/12, 23h55)

Fontes:
- **Critérios e pesos:** edital 01/2026, item 19.
- **Jornada esperada e pontos valorizados:** documento do desafio da Trilha 1.
- **Formato do pitch:** ata de 02/12. São 8 min no total, com o vídeo de 2 min **dentro** deles, mais 7 min de arguição com 5 jurados: SEIA, Faculdade de Medicina, iniciativa privada e hub do governo.

As notas abaixo são **estimativas nossas**, não da banca. Elas batem com as dos dois revisores (Codex e Antigravity deram 69/100 hoje, antes da conversa por IA).

---

## 1. O que está pronto e funcionando (testado hoje)

Tudo roda localmente neste PC com IA de verdade (Gemini, NER, Whisper, Jitsi). Suítes: pytest 121, contratos 5/5, fluxos de tela 10 grupos, todos verdes.

| Parte da jornada (desafio da trilha) | O que existe | Funcional? |
|---|---|---|
| Entrada digital e coleta estruturada | Consentimento; 10 perguntas fixas com figura e áudio; **conversa guiada por IA**; "Não entendi"; modo voz; modo assistido (ACS ou familiar); atendimento humano | ✅ ponta a ponta |
| Triagem e priorização com IA, transparente, com revisão humana | Alarme → 192 sem IA; IA extrai fatos com **evidência literal**; regras decidem a prioridade com fonte (CAB 37, SBC, CFM); fila ordenada; reclassificação com justificativa; comparação "só formulário × com IA" | ✅ |
| Encaminhamento para teleatendimento ou presencial | Destino pela regra dos 180 dias; "Não consigo ir à UBS" (barreira); sala de vídeo só se elegível | ✅ (o rótulo "Teleconsulta" ainda aparece como "Agendamento + elegível") |
| Resumo clínico antes ou durante a teleconsulta | Tela de revisão com campos, evidências, lacunas, conversa e tarefas; resumo lateral na teleconsulta | 🟡 funciona, mas não há um "resumo pré-consulta" de 1 tela pensado para o médico |
| Apoio à decisão sem substituir o profissional | Prioridade sugerida com motivos; o humano baixa com justificativa; rascunho de orientações que o médico aprova | ✅ |
| Acompanhamento pós-consulta | Orientação aprovada no link do paciente; **tira-dúvidas por IA** só com o texto aprovado; check-in (Melhorei / Igual / Piorei); "Piorei" volta à fila; silêncio vira busca ativa do ACS | 🟡 falta **lembrete de verdade**: o paciente precisa abrir o link sozinho |
| Privacidade, consentimento, segurança e registro | Consentimento; NER local + regex antes do LLM (falha fechada); Whisper local; auditoria com cadeia de hash; login por perfil; aprovação por versão e hash | ✅ (o Jitsi ainda está sem login/sala de espera) |

**Quanto está "criado e funcional":**

| Bloco | % | O que falta para 100% |
|---|---|---|
| Jornada do paciente (entrada, conversa, 192, link, dúvidas, check-in) | ~90% | Lembretes reais; conferência visual em celular |
| Jornada da equipe (fila, revisão, reclassificação, auditoria) | ~85% | Resumo pré-consulta; painel de gestão |
| Teleconsulta (vídeo, transcrição local, rascunho, aprovação, publicação) | ~80% | Jitsi pela rede ou celular e com login; encerrar a chamada de verdade |
| Infraestrutura de MVP | ~55% | **Dados somem ao reiniciar** (tudo em memória); só abre neste PC; nenhum endereço para a banca acessar |
| Evidência e avaliação | ~75% | Medir a conversa (pacientes simulados); números no slide |
| Entregáveis (resumo, pitch, vídeo, declaração, RIPD) | ~25% | Quase tudo: estão em rascunho e desatualizados |

---

## 2. Critério a critério (edital, item 19)

| Critério | Peso | Hoje | Possível em 36 h | O que já sustenta a nota | O que mais sobe a nota |
|---|---|---|---|---|---|
| **Relevância do problema e impacto em saúde** | 20 | ~14 | 18 | Hipertensão é a maior condição da APS; números de Goiânia (Vigitel); ICSAP (Portaria 221); 192 sem atraso | Contar na fala e no vídeo **um paciente** e o ganho dele; indicador de sucesso (tempo até contato, ICSAP evitáveis); **painel de gestão** com esses indicadores |
| **Qualidade e funcionamento do MVP** | 20 | ~15 | 19 | Jornada inteira funcional, 121 testes, IA real, 4 casos de demo, replay offline | **Persistência (SQLite)**; **endereço acessível** para a banca abrir no celular; Jitsi pela rede; lembretes; nenhum travamento (o Codex está nisso) |
| **Uso adequado e pertinente da IA** | 15 | ~12 | 14 | IA em 6 pontos certos (extração com evidência, NER treinado, Whisper local, rascunho verificado, conversa, tira-dúvidas); ablação formulário 57,5% × regex 60% × AcolheAPS 95%; 0 imediatos perdidos | **Medir a conversa** com pacientes simulados (alarmes reconhecidos, cobertura, bloqueios); mostrar na tela **por que** a IA sugeriu (já existe) |
| **Viabilidade de implantação** | 15 | ~9 | 13 | Encaixa no fluxo da UBS (enfermagem, ACS, médico); roda num PC com GPU; Jitsi próprio; PEC por cópia | **Quadro de custo por UBS** (tokens + servidor + implantação); plano de piloto (1 UBS, 3 meses, quem faz o quê); integração realista com o e-SUS PEC (exportação estruturada) |
| **Segurança, ética, LGPD e risco ao paciente** | 15 | ~12 | 14 | É o nosso ponto mais forte: 192 sem IA, só sobe prioridade, evidência literal, mascaramento local, auditoria com hash, verificador do rascunho, filtros da conversa | **Validação do Godoy** nos pontos pendentes; RIPD limpo; Jitsi com sala de espera; limite de requisições (o Codex está nisso) |
| **Escalabilidade e sustentabilidade** | 10 | ~5 | 8 | Formulário e extração por YAML; regras em módulo próprio; tudo de código aberto | **Multi-UBS** (equipe e fila por unidade); mostrar o custo marginal por paciente; caminho para outra linha de cuidado (diabetes), descrito sem prometer |
| **Pitch e respostas à banca** | 5 | ~2 | 5 | Perguntas prováveis já mapeadas (no consolidado) | Pitch de 6 min + vídeo de 2 min ensaiados; respostas prontas para os 5 perfis de jurado |
| **Total** | **100** | **~69** | **~91** | | |

**Desempate (edital):** impacto → MVP → viabilidade → segurança. Impacto e MVP valem 40 pontos e decidem empates.

**Pontos especialmente valorizados pela trilha** (cada um precisa aparecer no vídeo ou no pitch):

| Ponto | Situação | Como mostrar |
|---|---|---|
| Simplicidade da experiência | Em melhoria contínua (Antigravity) | — |
| Impacto em acesso e resolutividade | Falta indicador | Painel |
| Integração real telemedicina + IA | ✅ | Vídeo do Jitsi + transcrição + rascunho |
| Explicabilidade da triagem | ✅ | Motivos com fonte e evidência grifada |
| Continuidade do cuidado | 🟡 | Lembretes + check-in + "Piorei" |
| Viabilidade | 🟡 | Custo + piloto |
| Segurança | ✅ | — |
| Proteção de dados | ✅ | — |
| Papel do profissional | ✅ | O humano baixa a prioridade e aprova o texto |

---

## 3. Plano ambicioso para as 36 h (até sábado 9h; entrega às 11h)

### A. Código: o que mais sobe a nota

Em ordem de ganho por esforço:

| # | Item | Critérios | Esforço | Quem |
|---|---|---|---|---|
| 1 | **Persistência em SQLite** (casos, links, rascunhos e sessões sobrevivem a reinício) | MVP | 2–3 h | Codex (pedido) |
| 2 | **Painel de gestão da UBS**: fila por prioridade, tempo até a 1ª revisão, % que a IA subiu, check-ins, busca ativa, casos de 192 | Impacto, viabilidade, escala | 3–4 h | Claude (tela nova) |
| 3 | **Lembretes reais** do check-in (notificação no celular por PWA/Web Push; sem SMS pago) | Continuidade, MVP | 3–4 h | Claude |
| 4 | **Endereço público da demo** (túnel seguro deste PC) para a banca abrir no celular; Jitsi com URL configurável | MVP, pitch | 1–2 h | Claude, com OK do Pedro |
| 5 | **Avaliação da conversa** com 30–40 pacientes simulados (alarme reconhecido, cobertura dos 6 itens, respostas bloqueadas, tempo) | IA | 2–3 h | Claude |
| 6 | **Resumo pré-consulta** em 1 tela para o médico (motivo, alarmes, PA, remédios, lacunas e o que perguntar) | Jornada, IA | 2 h | Antigravity + Codex |
| 7 | **Multi-UBS** (equipe e fila por unidade no login de demo) | Escala | 2–3 h | Codex |
| 8 | Jitsi com sala de espera; "Encerrar" derruba a chamada | Segurança | 2 h | Claude |
| 9 | Exportação estruturada para o PEC (texto SOAP + JSON) | Viabilidade | 1–2 h | Codex |

Em paralelo e contínuos:
- **Codex:** robustez, erros, testes e limite de requisições.
- **Antigravity:** Nielsen, acessibilidade e linguagem simples.

### B. Clínico: 30 min com o Godoy (hoje ou sexta de manhã)
- PA baixa;
- José ("estranho da cabeça");
- "Sim" acidental;
- escopo ≥ 18 anos;
- rótulo "Teleconsulta";
- revisar as explicações da IA no "Não entendi";
- assinaturas.

### C. Entregáveis (a equipe, a partir de sexta de manhã)

| Entregável | Responsável sugerido | Prazo |
|---|---|---|
| Resumo executivo (1 página, PDF) | Eduardo | Sexta 18h |
| Pitch (slides, 6 min de fala) | Pedro + Eduardo; Bruno no visual | Sexta 22h |
| Vídeo (≤ 2 min, um paciente do início ao fim) | Pedro grava, Bruno edita | Gravar sexta 20h–23h, com o código "congelado para vídeo" |
| Declaração de componentes + RIPD | Pedro + Godoy | Sexta 18h |
| Ensaio cronometrado (8 + 7 min) | Todos | Sábado 7h–9h |

### D. Marcos
| Quando | Marco |
|---|---|
| **Sexta 12h** | Itens 1–4 do código prontos |
| **Sexta 18h** | Congelamento para o vídeo: só correção de bug depois disso |
| **Sábado 7h** | Os laços dos agentes param; merge de `agentes/rodadas` na `main` |
| **Sábado 9h** | Congelamento oficial |
| **Sábado 11h** | Entrega |
