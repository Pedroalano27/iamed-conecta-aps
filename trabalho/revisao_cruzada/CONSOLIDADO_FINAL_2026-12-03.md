# Revisão final consolidada — Codex (gpt-6.2-sol) + Antigravity (gemini-4-neon) — 03/12, noite

Fontes: `saida/final_codex_20261203_1901.md` (49 KB) e `saida/final_neon_20261203_1901.md` (79 KB). Prompt: `PROMPT_REVISAO_FINAL.md` (edital, desafio, ebook, ata 02/12, estado do produto e plano final). As notas são opinião dos revisores, não da banca.

## 1. Veredito (os dois concordam)

| | Codex | Antigravity |
|---|---|---|
| Rumo | Certo: produto responsável, com prova empírica acima da média | "No rumo de pódio" |
| Nota hoje | 69/100 | 69/100 |
| Com o plano e as correções | 80 → 87 | 86–91 |
| Maior risco | Afirmações nos materiais que o código não cumpre (item 26 do edital) e furos de segurança clínica | Os 4 entregáveis ainda em rascunho, desatualizados frente ao código |
| Maior alavanca | Congelar código e alinhar os 4 entregáveis ao que o app faz de verdade | Congelar código na sexta e dedicar ≥ 8 h aos entregáveis |

Regra de ouro dos dois revisores: **nada no vídeo, no pitch ou no resumo que o build entregue às 11h não faça de verdade**. Simulação só se estiver rotulada.

## 2. O que já foi corrigido hoje (no código, com teste)

Suítes: **pytest 91 ok** (eram 81), **contratos 5/5 ok**, **fluxos 8 grupos ok**. Teste ao vivo com Gemini e no navegador.

| # | Achado (quem apontou) | Correção | Teste |
|---|---|---|---|
| 1 | Repetir o envio podia publicar um texto editado **não aprovado** (Codex, crítico) | Envio guarda o texto e o hash aprovados; repetir devolve a mesma resposta e nunca publica versão nova | `test_paciente_ve_so_a_orientacao_enviada...` (V1/V2) |
| 2 | Sala de vídeo abria em caso 192 ou inelegível (os dois, crítico/alto) | Servidor recusa (409) quando tem alarme ou a regra não libera; a sala aberta **fecha sozinha** se o caso piora, muda de destino ou ganha alarme; botão some na tela com o motivo | 2 testes novos; conferido no navegador (Maria × Antônio) |
| 3 | Alarme novo depois de um rebaixamento não reabria o caso (Codex) | Alarme que muda de resposta (não → sim/não sei) é fato novo e sobe acima da decisão atual; reconfirmar o que o profissional avaliou não desfaz o rebaixamento | `test_alarme_novo_depois_de_rebaixamento...` |
| 4 | Título "Ligue 192 se piorar muito" mesmo em caso 192; "Piorei" prometia ligação no mesmo dia (Codex) | Título "Ligue 192 agora" quando é 192; "Piorei" diz "Avisamos a equipe da UBS: seu caso voltou para a fila como prioridade" | idem |
| 5 | "Piorei" repetido duplicava tarefa (Codex) | Tarefa aberta não se repete | `test_piorei_repetido...` |
| 6 | Prévia de WhatsApp, botão "Simular falha de envio" e "A entrega é simulada" (os dois) | Removidos. Botão virou **"Publicar no Meu atendimento"**; PEC virou **"Copiar texto para registro manual no PEC"** | fluxos.cjs |
| 7 | "Nada é gravado" ao lado de "Gravar a consulta" (Antigravity, alto/LGPD) | "O vídeo não é gravado"; texto de concordância "Perguntei ao paciente e ele concordou"; **aviso ao paciente** no link | — |
| 8 | Uma trilha de áudio com erro derrubava a outra (Antigravity) | `Promise.allSettled`: a que deu certo segue, com aviso | fluxos |
| 9 | `initial_prompt` do Whisper com "dor no peito" e PA podia ser "ouvido" no silêncio (Antigravity) | Só nomes de remédio no vocabulário | — |
| 10 | Verificador do extrator: `status="ausente"` com valor "negado" escapava (Antigravity, crítico) | Ausente nunca vira negado nem presente | `test_status_ausente...` |
| 11 | "Traga **uma** caderneta" liberava dose "1" inventada (Antigravity, crítico) | "um/uma" só conta como 1 em posologia ("um comprimido", "um por dia") | `test_artigo_uma...` |
| 12 | Remédio sustentado por qualquer fala do médico ("suspender atenolol" em s2 liberava "tome atenolol" em s8) (Antigravity) | Remédio precisa estar na fala citada, nas notas ou nas 3 falas anteriores (mantém o caso real "renovo a losartana" → "um por dia") | `test_remedio_de_fala_distante...` |
| 13 | "PA 192x100" passava como "orientou ligar 192" (Antigravity) | Regex exige 192 fora de leitura de PA | `test_pa_192_no_texto...` |
| 14 | PA baixa (80x50) caía em programado; "ontem 140x90, hoje 80x50" sumia (os dois) | PAS < 90 ou PAD < 60 → **prioritário presencial no dia**, marcado "[convenção de segurança - validar com João Pedro]" | `test_pa_baixa...` |
| 15 | NER exigido mas desligado passava só com regex (Codex) | `PII_EXIGIR_NER=1` falha fechada também quando o NER nem está configurado | `test_ner_exigido_e_desligado...` |
| 16 | Agendar check-in dava 500 com NER exigido fora do ar (Antigravity) | Nota mascarada com `uso_local=True` (fica no servidor da UBS) | — |
| 17 | Serviço de voz com erro 500 virava "não foi possível ler o áudio" (Antigravity) | Só 400/413/422 viram 422; resto vira 503; chamadas locais ignoram proxy (ASR e NER) | test_transcricao |
| 18 | Cada recarga do link do paciente gerava 2 linhas de auditoria (os dois) | Uma linha por mudança de estado/versão | — |
| 19 | Token do paciente no localStorage do celular do ACS/familiar (os dois) | No modo assistido o token fica só na memória da página e o anterior é apagado; sem armazenamento, o link funciona mesmo assim | fluxos |
| 20 | Histórico mostrava "Não informada → Não informada" para barreira; auditoria com rótulos crus; acompanhamento sem tarefas (Antigravity) | Histórico legível, 10 rótulos novos, "Últimas tarefas" no card e atualização sem F5 | fluxos |
| 21 | Dona Lúcia inelegível para teleconsulta bem na hora da demo (Antigravity) | Novo caso de demo **"Antônio, 58 anos · pode ser teleconsulta"** (PA 130x80, 60 dias); cache do replay regravado | `test_demo_replay` |
| 22 | Check-in combinado não aparecia antes da orientação (Antigravity) | A data aparece também na tela "A equipe está conferindo" | — |

## 3. O que NÃO foi feito (decisão ou trabalho de vocês)

### Precisa do João Pedro (Medicina), 5–10 min
1. **PA baixa**: confirmar o limiar < 90/60 → prioritário no dia (hoje é convenção). Com sintoma, deveria ser 192?
2. **Cefaleia súbita sem PA conhecida** e **hipotensão sintomática** (Codex).
3. **José, 62 anos (familiar, "acordou meio estranho da cabeça")**: com o NER ligado a IA lê como alarme (192); só com regex fica prioritário. Godoy: "estranho da cabeça" deve ser tratado como confusão (192)?
4. **H3 — "Sim" acidental no alarme**: hoje a tela mantém "Ligue 192" mesmo se a pessoa voltar e trocar para "Não", enquanto o servidor recebe "Não". Decidir: "Marquei errado" registrado em auditoria, ou manter 192 sempre.
5. **Escopo ≥ 18 anos** (resposta dele sobre menores contradiz "adulto hipertenso").
6. Assinatura/data na `DECLARACAO_COMPONENTES.md` e no retorno de revisão.

### Precisa do Pedro (decisão de configuração)
- **Desligar `LLM_RECORD` e `LLM_RECORD_ORIENTACOES`** no `base/.env` antes da entrega e apagar `base/data/cache/` e `base/data/audit.jsonl` locais. Não mexi no `.env`.
- Ligar `PII_EXIGIR_NER=1` para a demo (com o NER no ar não muda nada; se o NER cair, o relato não vai ao Gemini só com regex).

### Entregáveis (os dois revisores: maior ganho de nota)
- **Resumo executivo (PDF 1 página)**: nome oficial da equipe (está "Integrantes"); números atualizados; **tirar "trocar só a configuração YAML"** (as regras de HAS estão em `triagem.py`; dizer "motor reaproveitável: formulário/extração por YAML + módulo de regras por linha de cuidado"); qualificar ICSAP; custo completo (tokens + servidor + implantação), não só US$ 88 de tokens.
- **Pitch**: o vídeo de 2 min fica **dentro** dos 8 min (ata 02/12) → 6 min de fala + 2 min de vídeo; nada de demo ao vivo no palco; app rodando só para a arguição.
- **Vídeo ≤ 2:00, 1080p**, um mesmo paciente do início ao fim, sem cena que o app não faz. Sugestão do Codex: 0–12 s problema · 12–35 acolhimento + alarme 192 · 35–60 fila/revisão com evidência · 60–88 vídeo Jitsi + transcrição local · 88–110 aprovação e link do paciente · 110–120 "Piorei" reabre a fila + auditoria íntegra.
- **Declaração de componentes**: incluir `ml/asr/servico.py` (faster-whisper large-v3-turbo), TTS `gemini-3.8-flash-lite-tts` + `lameenc` + `tools/gerar_audios.py`; dizer que `app/rag.py` e `app/rules.py` são herança fora do fluxo final.
- **RIPD**: limpar `[validar]`/`[conferir]`; descrever a transcrição temporária (áudio em memória, descartado) e incluir CFM 2.454/2026 e RDC Anvisa 657/2022 (avaliar SaMD).
- Números para usar (com `n` e "sintético"): holdout2 38/40 prioridade, 33/40 destino estrito, **0/11 imediatos perdidos**, 2 supertriagens; outro holdout 36/40, 0/10 imediatos perdidos; rascunho 36/38 itens em 8 consultas sintéticas; NER 98,45% de recall de nomes.

### Código ainda aberto (menor prioridade ou depende de decisão)
- `/fatos` não recalcula `sem_remedio`/`risco_alto` e dá 400 ao confirmar `pa_no_texto` textual (Antigravity).
- `_completar_relato` em segundo plano pode sobrescrever tarefas de barreira se o paciente agir antes de a IA terminar (Antigravity).
- `lacunas()` ignora as 4 perguntas de prioridade novas.
- Jitsi: sem autenticação/lobby; "Encerrar sala" tira a sala do link, mas quem já está no iframe continua; URL fixa em `localhost:8001` (não funciona em celular pela rede). Dizer na arguição: "no piloto, JWT/lobby do Jitsi e transcrição no próprio videobridge".
- Tudo em memória (reiniciar o servidor apaga casos e links). Opcional: SQLite (2 h).
- `web/acolhe/jitsi-teste.html` exposto sem login: mover ou apagar antes da entrega.
- `destino()` nunca sugere `local="teleconsulta"` (o caso elegível aparece como "Agendamento" + "Elegível para teleconsulta"). Decidir com o Godoy se vira "Teleconsulta".

## 4. Perguntas prováveis da banca (resumo dos dois)
- **SUS/gestão**: "Quem atende a fila e em quanto tempo?" → a fila é da enfermagem da UBS no horário normal; o app não promete atendimento, só organiza e registra.
- **Medicina**: "E se a IA errar um alarme?" → alarme vem de pergunta direta, sem IA; a IA só pode **subir**; 0 imediatos perdidos nos dois holdouts sintéticos; humano é o único que baixa, com justificativa.
- **IA**: "Por que LLM e não regras?" → ablação: formulário 57,5% · regex 60% · AcolheAPS 95% de prioridade no holdout2.
- **Privado/investimento**: "Quanto custa por UBS?" → ter o quadro de custo completo pronto.
- **LGPD**: "O áudio vai para a nuvem?" → não: Whisper local na GPU, áudio em memória e descartado; ao Gemini só vai texto mascarado pelo NER local.
