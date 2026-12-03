# Revisão cruzada nº 1: consolidado (03/12/2026)

**O que foi revisado:** o commit `5347e27` mais parte das mudanças do Godoy, que ainda estavam em andamento.
**Revisores:** Codex (gpt-6.1-sol, xhigh) e Antigravity (Gemini 4 Neon XHigh). Os dois trabalharam só em leitura.
**Relatórios completos:** `saida/codex_20261203_1603.md` e `saida/neon_20261203_1603.md`.

Bruno e Eduardo ainda não fizeram commits. A revisão dos PRs deles vem depois.

## 1. Nota estimada

| Critério | Peso | Codex | Neon | Onde perdemos |
|---|---:|---:|---:|---|
| Relevância e impacto | 20 | 16 | 15 | Benefício ainda proposto; números de ICSAP sem as ressalvas |
| Funcionamento do MVP | 20 | 12 | 12 | Teleconsulta sem chamada; transições deixam a decisão incoerente |
| Uso da IA | 15 | 11 | 12 | Métrica agrupada (90%) esconde o local estrito (77,5%); verificador das orientações com furos |
| Viabilidade | 15 | 9 | 9 | Estado só em memória; replay depende de cache fora do Git; custo só de tokens |
| Segurança, ética, LGPD | 15 | 7 | 9 | Papel autodeclarado; transcrição vai ao LLM sem mascarar |
| Escala | 10 | 6 | 6 | "Nova linha de cuidado só trocando o YAML" não é verdade no código |
| Pitch | 5 | 3 | 3 | O roteiro promete cenas que o app não faz |
| **Total** | 100 | **64** | **66** | O Neon estima um teto de 82–87 com cerca de 16 h de correções |

## 2. O que já foi resolvido hoje (implementação do Godoy, depois da revisão)

- PA muito alta passou para 180/120 (SBC). Sem sintoma, o caso vai para avaliação presencial garantida hoje, sem 192.
- O formulário ganhou a pergunta de **gestação** e mais três perguntas de prioridade (urina ou inchaço, palpitação ou tontura, dor de cabeça súbita).
- A pergunta de risco cardiovascular alto aparece como marcador na fila.
- Na barreira de acesso, a mensagem deixou de prometer visita no mesmo dia.
- Quando o relato desmente um "sim" do formulário, o caso ganha o aviso **"alarme contradito"** e a enfermagem rebaixa com um clique e uma justificativa.
- Orientações:
  - a seção de sinais de alerta (192) é obrigatória;
  - remédio que o médico não citou trava o item.

## 3. Bugs: os dois revisores encontraram (prioridade máxima)

| # | Sev. | Problema | Onde |
|---|---|---|---|
| 1 | Crítico | Qualquer cliente se declara `papel="medico"` e baixa um 192, sem login | `main.py:95`, `:166` |
| 2 | Crítico | Reclassificar ou check-in muda só a prioridade. Exemplo: imediato com `local=teleconsulta` e `ligar_192=false` | `main.py:175`, `:189` |
| 3 | Alto/Crít. | `ler_pa` pega a primeira PA: formulário 120x80 encobre 190x120 do relato. "18/11" (data) é lido como PA | `triagem.py:20-38`, `:78` |
| 4 | Alto/Crít. | Corrigir a PA em `/fatos` não recalcula a decisão. "Não sei" na PA apaga a lacuna | `main.py:257-268` |
| 5 | Alto/Crít. | Se a IA falha (503 ou replay sem cache), o relato some da revisão e o caso fica programado | `main.py:125-136` |
| 6 | Alto/Crít. | Orientações: transcrição e notas vão ao Gemini **sem mascarar**, e o cache grava trechos em disco mesmo depois do "descarte" | `orientacoes.py:121`, `llm.py:168` |
| 7 | Alto | Verificador das orientações: evidência vazia passa; número de outra fala do médico passa; "um" é ignorado | `orientacoes.py:73`, `:103`, `:143` |
| 8 | Alto | A demo em replay não reproduz: `data/cache/` está fora do Git, e o caso José sem NER dá "IA indisponível" | `base/.gitignore:3` |
| 9 | Médio | NER fora do ar → segue só com regex, sem avisar (o nome vai ao Gemini) | `pii.py:46-61` |
| 10 | Médio | Alarme "sim" ainda espera a IA antes de responder; retry de até 35 s | `main.py:122-137` |
| 11 | Médio | O grifo some quando a evidência tem `[...]` | `app.js:209` |
| 12 | Médio | Auditoria sem lock: duas requisições simultâneas quebram a cadeia de hash | `audit.py:13-32` |

**Resolvidos em 03/12, à noite, com testes em `base/tests/test_api_estado.py`:**
- Bugs 2, 3, 4 e 5.
- Do Neon: atendimento humano, gestante na barreira, check-in inválido e "sem_resposta" sem tarefa.
- Do Codex: `"sim "` e dias negativos, e o check-in "piorou" agora reabre a revisão.

- Bugs 6 e 7, em `base/tests/test_orientacoes.py`:
  - a transcrição e as notas são mascaradas antes do LLM;
  - o cache só grava com `LLM_RECORD=1` + `LLM_RECORD_ORIENTACOES=1`, e o descarte apaga o cache;
  - evidência vazia não ancora;
  - número só vale se estiver na fala citada;
  - "um comprimido" conta como dose.

- Bug 8: as respostas da demo ficam versionadas em `base/data/demo_cache/`, com e sem NER, gravadas por `base/tools/gravar_demo.py`. O teste `test_demo_replay.py` roda a demo num clone limpo, e o `rodar_demo.ps1` espera o NER subir.
  - Atenção: na gravação, o caso José saiu prioritário sem NER e imediato com NER. O Gemini variou na leitura de "acordou meio estranho da cabeça". Para o vídeo, gravar com o NER no ar.

- Bug 1: login de demonstração em `base/app/sessao.py`, com testes em `base/tests/test_sessao.py`.
  - Perfil e PIN de teste geram uma sessão. Papel e usuário vêm da sessão; o `papel` enviado no JSON é ignorado.
  - Fila, caso, reclassificação, check-in e auditoria exigem sessão. Orientações são só para o perfil médico. As telas do paciente continuam abertas.
  - `GET /` abre o AcolheAPS; o protótipo antigo e as rotas legadas foram removidos.

- Bugs 9 a 12, com testes em `base/tests/test_robustez.py`:
  - **9:** o mascaramento informa o estado do NER (ativo, desligado ou falhou). Se o NER cai, o caso ganha o aviso `ner_indisponivel` e um evento de auditoria. Com `PII_EXIGIR_NER=1`, nada vai ao LLM sem o NER: o relato fica guardado localmente para a enfermagem.
  - **10:** com alarme "sim", a resposta com o 192 sai na hora. A IA lê o relato em segundo plano, e a fila mostra "IA lendo" até ela terminar.
  - **11:** o backend devolve uma posição para cada trecho da evidência separado por `[...]`, e a tela grifa cada um. Conferido no navegador no caso da Maria: três trechos grifados.
  - **12:** a auditoria usa um lock. O teste com 20 gravações simultâneas mantém a cadeia de hash íntegra.

Todos os bugs da tabela estão resolvidos. Testes: 70 do backend, 8 grupos de fluxo do front e 5 de contrato.

**Só um revisor encontrou** (a conferir):
- **Neon:**
  - Crítico, **confirmado por mim** (`paciente.js:125-139`; o backend não marca o pedido humano): "Prefiro atendimento humano sem IA" envia alarmes vazios e o caso cai em programado.
  - `gestante` é ignorada em `/fatos` e `/barreira`.
  - O LLM pode devolver `status=ausente` com `valor=presente`, e isso passa sem evidência.
  - `GET /` abre o protótipo antigo de dor no joelho.
  - O campo médico concatena "medico-demo" com o que se digita.
  - "tr?s" na tela.
  - Check-in aceita resposta inválida, e "sem_resposta" não gera tarefa.
- **Codex:**
  - PA baixa com sintoma (80x50 com tontura) vira programado com teleconsulta.
  - A API aceita `"sim "` e dias negativos sem erro.
  - No check-in "piorou", os alarmes não são perguntados de novo.

## 4. Onde os documentos exageram (os dois concordam)

| Afirmação | Correção |
|---|---|
| "90% prioridade + local" | Dizer que é agrupado (teleconsulta e agendamento contam como rotina). O local estrito é 77,5%. O gabarito foi proposto pelo Gemini; agora tem a revisão do Godoy |
| "0 emergências perdidas" | "Neste conjunto sintético". Não cobre os bugs de estado acima |
| "Mascaramento antes do LLM" | Vale para o relato. Na transcrição da teleconsulta, só depois de corrigir o bug 6 |
| "~R$480/mês para Goiânia; uma internação paga" | É só inferência, com preço de fonte secundária e tokens de outro modelo (n=8). Separar infraestrutura e operação |
| "4.969 internações evitáveis" | "Sensíveis à APS". 53% são angina, e ICSAP não significa 100% evitável |
| "Nova linha de cuidado só trocando YAML" | "Parcialmente configurável". As regras de HAS estão em Python |
| "Recall 94,7%" / "98,4% NER" | O 94,7% foi medido com o gemini-3.1-flash-lite em 8 consultas. O NER acertou 9/10 nos relatos informais |
| Roteiro: "demo ao vivo", Lúcia com "18 por 11", item "5 mg" bloqueado, [PENDENTE] e modal reforçado no mesmo rascunho | O MVP vai em vídeo. Essas cenas não existem ou são impossíveis no app atual: reescrever o roteiro a partir do app |

## 5. Plano até sábado 05/12, 9h (ganho ÷ esforço)

| Ordem | Ação | Esforço | Quem |
|---:|---|---:|---|
| 1 | Corrigir as afirmações do resumo e do pitch (tabela 4) | 1 h | Pedro + Eduardo |
| 2 | Pacote de estado clínico: `ler_pa` pega a mais grave e ignora datas; `/fatos` recalcula; reclassificar e check-in recalculam local e 192; falha da IA preserva o relato e vira pendência; alarmes vazios não caem em programado | 3–4 h | Pedro |
| 3 | Orientações: mascarar a transcrição, não gravar cache fora do modo demo, recusar evidência vazia | 1,5 h | Pedro |
| 4 | Demo reproduzível: versionar fixtures sintéticas da demo (com e sem NER) | 1–2 h | Pedro |
| 5 | Login mínimo por perfil nas rotas profissionais (papel vem do servidor) + lock na auditoria | 2–3 h | Pedro |
| 6 | Roteiro do vídeo de 2 min fiel ao app, com um episódio coerente do começo ao fim | 1,5 h | Bruno + Pedro |
| 7 | Bugs visíveis no vídeo + top 3 de UX do Bruno (botões no lugar do `<select>`, esconder o id técnico, placeholder do médico) | 2 h | Bruno |
| 8 | **A decidir:** sala Jitsi embutida na teleconsulta (Neon) **ou** assumir no vídeo que a chamada é encenada (Codex) | 2 h / 0 h | Equipe |
| 9 | **A decidir:** tela do paciente com o plano aprovado + check-in (Neon: fecha a jornada 6 no vídeo) | 2 h | Bruno |

**Tirar do vídeo:** o ditado ao vivo como dependência, "simular falha de envio", a comparação de modelos, os 24 botões de confirmação (mostrar 2 ou 3 fatos), a promessa de RAG e a de "só YAML". O protótipo antigo em `GET /` sai do app.

## 6. Perguntas prováveis da banca

- **CEIA:**
  - "O que é exatamente o 90%? Qual o local estrito?"
  - "Como vocês pegam uma orientação errada que cita um trecho verdadeiro?"
- **Medicina:**
  - "120x80 no formulário e 190x120 no relato: o que acontece?"
  - "E PA baixa com tontura?"
  - "E 'prefiro atendimento humano' com dor no peito?"
- **Privado:**
  - "R$480 pagam o quê? Cadê vídeo, STT, servidor, suporte?"
  - "Quanto tempo da enfermagem isso economiza, e quanto trabalho novo cria?"
- **Governo:**
  - "Quem liga hoje, e com qual prazo? Como entra no PEC?"
  - "Posso me declarar médico e baixar uma prioridade? A transcrição vai crua ao Google?"

## 7. Pendências da equipe apontadas pelos revisores

- Godoy: parecer geral e data na `DECLARACAO_COMPONENTES.md`.
- Eduardo: custo completo e o checklist da CFM 2.454/2026 com a ANPD (transferência internacional).
- Bruno: aplicar a `REVISAO_UX_BRUNO.md`.
