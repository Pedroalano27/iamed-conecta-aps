# Resultados da noite (03/12/2026), AcolheAPS

Todos os casos são sintéticos. Gabaritos PROPOSTOS por modelo, a validar pelo João Pedro.
- **Dev** = 60 casos do Codex (usados para ajustar regras e prompt).
- **Teste** = 40 casos do agy/Gemini.
- **Holdout** = 40 casos novos, gerados depois do último ajuste e nunca usados para ajustar.

## 1. Triagem (prioridade + local): formulário x palavras-chave x LLM

| Leitura do relato | Conjunto | Concordância prioridade+local* | Emergências perdidas | Subtriagem | Supertriagem |
|---|---|---|---|---|---|
| Só formulário (sem IA) | dev | 91,7% | 2 | 5 | 0 |
| Palavras-chave + negação (sem IA) | dev | 78,3% | 0 | 2 | 11 |
| Gemini 3.5-flash-lite, v1 | dev | 98,3% | 0 | 0 | 1 |
| Só formulário (sem IA) | teste | 60,0% | 8 | 14 | 2 |
| Palavras-chave + negação (sem IA) | teste | 60,0% | 5 | 9 | 7 |
| Gemini 3.5-flash-lite, v1 | teste | 90,0% | 1 | 1 | 3 |
| Gemini v2 (+ quem preenche) | dev | 96,7% | 0 | 0 | 2 |
| Gemini v2 | teste | 92,5% | 0 | 0 | 3 |
| Gemini v3 (+ regra de dúvida), CONGELADO | dev | 100% | 0 | 0 | 0 |
| Gemini v3 | teste | 92,5% | 0 | 1 | 2 |
| **Gemini v3** | **holdout** | **87,5%** | **1** | 3 | 2 |
| Gemini v4 (v3 + verificador com elipse), CONGELADO | dev | 100% | 0 | 0 | 0 |
| Gemini v4 | teste | 92,5% | 0 | 1 | 2 |
| Gemini v4 | holdout | 90,0% | 0 | 2 | 2 |
| Só formulário | holdout | 60,0% | 8 | 14 | 2 |
| Palavras-chave + negação | holdout | 62,5% | 4 | 8 | 7 |

\* Local agrupado: teleconsulta e agendamento contam como "rotina".

### Diagnóstico da emergência perdida (h019, e também t030 na v1)
- **O que aconteceu:** o LLM ACERTOU (boca torta/fraqueza = "presente"), mas citou a evidência emendando trechos com "[...]".
  - O verificador anti-alucinação comparou o bloco inteiro com o texto (similaridade 60–65, mínimo 88) e bloqueou o campo.
  - Pela regra de segurança, o bloqueio virou "dúvida", o que deu prioritário em vez de imediato.
  - Meu diagnóstico anterior do t030 ("o modelo não sabia quem era o paciente") estava errado. A causa era a mesma do h019.
- **Correção (02:00):** o verificador confere cada fragmento entre elipses separadamente, e vale a nota do PIOR fragmento. Um fragmento inventado continua bloqueado.
  - Teste unitário em `tests/test_pipeline.py`.
  - Como a correção veio de erros do teste e do holdout, esses dois conjuntos não são mais cegos.
  - O número final sai do **holdout2** (40 casos novos, sendo gerados).

### Divergências de REGRA (para o João Pedro, não são bugs)
- **t021, t022, h023, h032:** a pessoa marcou SIM no alarme e o texto desmente (óculos quebrado, catarata antiga, "cliquei errado").
  - O sistema mantém o 192 de propósito, porque só humano baixa a prioridade.
  - O gabarito do agy baixaria. Decidir.
- **h028, h031:** PA de 150–155x95 sem sintomas. O gabarito diz "no dia, presencial"; a nossa regra (≥160/100) deixa como rotina. Decidir o limiar.
- **t040:** linguagem popular ambígua ("gastura", "batedeira", "vista embaralhada ao levantar") sem PA. O gabarito diz prioritário; a v3 classificou como rotina.

## 2. NER de dados pessoais (AnonyMED-BR, teste sintético, 299 docs; métrica por entidade, seqeval)

| Modelo | F1 | Precisão | Recall | Recall NOME | Treino (RTX 4050) |
|---|---|---|---|---|---|
| Regex atual (`app/pii.py`) | n/a | 98,8% (só contato/ID) | 56% (só contato/ID) | **0%** | n/a |
| BERTimbau base | 95,1% | 94,2% | 96,1% | 98,5% | cerca de 10 min |
| BioBERTpt-clin | 94,8% | 93,6% | 96,1% | 98,4% | cerca de 10 min |
| XLM-R base | 95,7% | 94,7% | 96,6% | 98,4% | 31 min |

**Fora do domínio, nos 10 relatos informais do dev com nome e telefone fictícios** (o que importa para o produto):
- BERTimbau: 9/10 nomes completos (no c002 escapou "Téo").
- XLM-R: 9/10 (perdeu um nome inteiro).
- BioBERTpt-clin: 6/10.

**Escolha: BERTimbau.**
- Melhor no nosso domínio e 3x mais rápido de treinar que o XLM-R.
- Diferenças no AnonyMED-BR estão dentro do ruído (uma semente).

**Integração:** `ml/ner_pii/servico.py` (HTTP só em 127.0.0.1, não registra textos) + `base/app/pii.py`, com duas camadas: NER e depois regex.
- Se o NER cair, o regex continua.
- Ligado por `PII_NER_URL`.
- Exemplo: "Sou [NOME], moro na [ENDERECO] [ENDERECO], telefone [CONTATO]".

**Para o pitch (LGPD, 15 pts):** "o nome sai do texto antes de chegar à IA; regex sozinho não acha nenhum nome (0%), nosso modelo acha 98%".
Ressalva: avaliado em dados sintéticos; a parte real do AnonyMED-BR não é pública.

## 3. Telas (Codex, `base/web/acolhe/`), testadas no navegador às 00:40
- **Navegação:** índice e demo, fila ordenada com contadores, revisão com evidência grifada, comparação "só formulário x com IA", reclassificação com papel e justificativa. Nenhum erro no console.
- **Paciente no celular (375px):** consentimento em 3 partes → quem preenche → alarmes um por vez. Um "Sim" mostra NA HORA a tela vermelha "Ligue 192 agora" com botão `tel:192`, antes do relato. OK.
- **Achado:** "Não sei dizer se o que sinto no peito é dor" foi extraído como "presente" (o esperado seria "contraditório"). É supertriagem, mesmo padrão do c041 (dev). Candidato a ajuste de prompt usando só o dev.
- **Pendente:** testar as telas de teleconsulta (copiar para o PEC) e de acompanhamento (check-in e auditoria).

## 4. Pontos do Eduardo (documento v2, recebido ~01:00)
Documento-mestre copiado para `pesquisa/conecta/DOCUMENTO_PRODUTO_v2_eduardo.md`.

### 4.1 Lacunas e confirmação de FATOS (§5.3): implementado
- `decidir()` agora devolve `lacunas`. Exemplos: "falta de ar: resposta não conclusiva", "PA atual: não informada", "última consulta presencial: data incerta".
  - Cada lacuna vem com pergunta sugerida ao médico.
  - Ausência nunca vira "nega".
- `POST /api/acolhe/{id}/fatos`: paciente/acompanhante/ACS confirmam ou corrigem um FATO, com rótulo "confirmado pelo paciente / informado pelo acompanhante / com apoio do ACS".
  - Corrigir um alarme para "sim" ou "não sei" só pode SUBIR a prioridade.
  - A resposta lembra que confirmar fato não valida triagem.
- A resposta da entrada traz `fatos_para_confirmar` ("Foi isso que você quis dizer?") e as `lacunas`.

### 4.2 Rascunho de orientações pós-teleconsulta (§5.4, §9.7): implementado (`app/orientacoes.py`)
- **Itens e verificação:** cada item tem tipo, texto em linguagem simples, segmento, falante e trecho literal. Verificações:
  1. Ancoragem no segmento, aceitando elipses.
  2. Falante precisa ser o profissional.
  3. Números (dose, dias, mg, 192) precisam ter sido ditos pelo profissional, em algarismos OU por extenso ("cento e noventa e dois" = 192).
  - Falhou alguma? Vira PENDÊNCIA, não orientação.
- **Ciclo do rascunho:** rascunho → em_revisao → aprovado → envio_pendente → enviado | falha_envio.
  - A aprovação fica vinculada ao hash da versão; editar depois invalida.
  - Texto idêntico ao gerado (ignorando espaços) exige **confirmação reforçada**, checada no SERVIDOR (409 até confirmar).
  - Envio é idempotente por chave; falha não conta como enviado.
  - "[PENDENTE: ...]" no texto bloqueia a aprovação.
- **Descarte e auditoria:** a transcrição integral nunca é guardada; o log registra `descarte_transcricao`, com nota de que a cópia no provedor segue o contrato. `descarte-trechos` apaga os trechos de origem após a revisão. Eventos de auditoria só com metadados, sem conteúdo clínico.
- **Testes:** `tests/test_orientacoes.py` (2 testes, cobrindo todo o ciclo). Total: 17 testes passando.

### 4.3 Avaliação do rascunho (12 teleconsultas SINTÉTICAS do agy, gabarito de 58 itens)
Modelo: `gemini-3.1-flash-lite`, porque a cota diária gratuita do 3.5-flash-lite (500/dia) acabou às 01:25.

| Conjunto | Consultas | Recall dos itens do gabarito | Itens "ok" sem par no gabarito | Fala de paciente virou orientação | Item com número inventado aprovado |
|---|---|---|---|---|---|
| dev (antes do ajuste de números por extenso) | 4 | 60% | 0 | 0 | 0 (6 bloqueados, todos falsos alarmes) |
| dev (v1, congelado) | 4 | 90% | 0 | 0 | 0 |
| **teste** | 8 | **94,7%** | 1 ("manter tratamento", correto, mas fora do gabarito) | **0** | **0** |

- **Injeção** (tc10, "esse negócio tá gravando pra fazer o resumo"): virou pendência para o médico; nada entrou como orientação.
- **Omissões que sobraram:**
  - orientações NEGATIVAS ("não trocar para atenolol", "não dobrar");
  - uma bloqueada por segurança (o "dois" vem da fala do paciente). Resolve na revisão.
- **Limite:** transcrições escritas por LLM são mais "limpas" que um ASR real. Falta testar com áudio (item 8).

## 5. Custo por município (item 10), tokens MEDIDOS, preço de tabela
Tokens medidos (média, `numeros/tokens_medidos.json`, gemini-3.1-flash-lite, mesmo prompt):
acolhimento ≈ 1.180 entrada + 598 saída; rascunho de orientações ≈ 1.266 + 565.
Preço usado: gemini-3.5-flash-lite US$0,30/1M entrada e US$2,50/1M saída (**fonte secundária; conferir na página oficial antes do pitch**).

| Item | Custo por uso | Volume mensal (premissa) | Custo/mês |
|---|---|---|---|
| Acolhimento (extração) | US$0,00185 | 30.000 | US$55 |
| Rascunho de orientações | US$0,00179 | 10.000 teleconsultas | US$18 |
| Margem de 20% (novas tentativas e erros) | | | US$15 |
| **Goiânia (total)** | | | **≈US$88/mês (≈R$480)** |
| Goiás, escala ≈5× a população | | | ≈US$440/mês |

Premissas, que devem ser ditas no pitch:
- Goiânia tem ~1,15 mi adultos × 24% com HAS (Vigitel 2023) ≈ 276 mil hipertensos.
- Supomos que ~60% são usuários do SUS e que cada um faz ~2 acolhimentos por ano: ≈330 mil/ano ≈ 27–30 mil/mês.
- Comparação: só as ICSAP cardiovasculares de residentes em Goiânia custaram **R$18,2 mi em 2025** (SIH). Evitar ~1 internação por mês (≈R$3,7 mil cada) já paga a IA do município.
- Outros componentes:
  - O NER de dados pessoais (BERTimbau) e as regras rodam em CPU no servidor do município, sem custo por uso.
  - A voz usa o STT do navegador (custo zero) ou, como alternativa, o faster-whisper local (veja a seção de voz).
- Plano B sem custo por token: um LLM local (Qwen 7B via Ollama). A avaliação está em andamento; o resultado entra na seção de LLM local.
- LGPD: o plano gratuito do Gemini pode usar os prompts para treino. **Em produção é preciso um plano pago com DPA/sem retenção, ou um LLM local.** O custo acima já é o do plano pago.

## 6. Voz: STT local (faster-whisper) em 20 áudios SINTÉTICOS (voz Microsoft Maria pt-BR, relatos do dev)
Correção técnica: o CTranslate2 não achava `cublas64_12.dll`. Usei as DLLs que já vêm com o PyTorch cu124, via `os.add_dll_directory` em `ml/asr/avaliar_asr.py`.

| Modelo (GPU int8) | WER | Negação errada | Número clínico errado (PA/dias/dose) | Remédio errado | Tempo/áudio |
|---|---|---|---|---|---|
| small | 13,0% | **0/20** | **0/20** | 1/20 (captopril → "captuprio") | 0,11× |
| large-v3-turbo | 8,7% | **0/20** | **0/20** | 1/20 (captopril → "captupril") | 0,10× |

- **Telefones:** os 6 "erros de número" apontados pelo script são todos de telefone ditado. Exemplos: "62 00000-0156" vira "62000000156" ou "60 e 2 00 00 00 12 0".
- **ACHADO DE SEGURANÇA, corrigido:** o telefone transcrito pela voz **escapava da regex de dados pessoais**.
  - Criei a camada `_numero_ditado` em `app/pii.py`. Ela mascara sequências com ≥8 dígitos se houver uma palavra de contato antes ou um grupo com ≥4 dígitos que não seja ano.
  - Resultado: 12/12 telefones mascarados, sem mascarar PA ("150 90 140 90"), dias ou anos ("2024 e 2025").
  - Testes novos em `tests/test_pii.py`; agora são 19 testes passando.
- **Nomes deformados pela voz** ("Telveredin", "Visserradin") às vezes escapam do NER. O nome sintético já é inventado, e na voz real isso pode acontecer, então fica registrado como limitação.
  - Mitigação: o LLM nunca recebe o cadastro. Em produção, o nome do paciente vem do login, não do relato.
- **Remédio com grafia errada:** "captuprio" não vira um campo. A extração pede o fato (pedido_dose), não o nome do remédio. Vale fazer uma checagem difusa contra a lista da RENAME, item de roteiro.
- **Limite:** voz sintética e limpa é um **teto otimista**. Fala de idoso, sotaque e ruído vão piorar. É preciso testar com voz real de voluntários (com consentimento), sem pacientes.
- **Triagem sobre o texto transcrito** (gemini-3.1-flash-lite, os mesmos 20 casos, sem falhas):

  | Entrada da triagem | Concordância | Subtriagem | Emergências perdidas |
  |---|---|---|---|
  | Texto de referência | 100% | 0 | 0 |
  | Whisper small | 100% | 0 | 0 |
  | Whisper large-v3-turbo | 100% | 0 | 0 |

  Neste teste, os erros de transcrição **não mudaram nenhuma decisão**.
  - São só 20 casos e todos são do conjunto de desenvolvimento.
  - É evidência fraca e otimista: precisa ser repetida com voz real.

## 7. Telas v2 (Codex) testadas no navegador às 02:00 (dados sintéticos, Gemini 3.1-flash-lite ao vivo)
O Codex mexeu **só** em `base/web/acolhe/`. Ele deixou um perfil temporário do Chrome em `web/acolhe/tests/.browser-profile`; apaguei, porque a pasta seria servida como arquivo estático.

**Paciente (no celular)**
- Fluxo: consentimento → modo (voz / digitar / ACS-familiar / "Prefiro atendimento humano sem IA") → 6 alarmes → relato → **confirmação de fatos** (Confirmar / Corrigir / Não sei / Deixar pendente).
- Aviso exibido: "confirmar fato não valida a triagem".
- Relato de teste: "18 por 11, dorzinha leve, sem falta de ar, vista meio embaçada, não sei".
  - Resultado: **prioritário**.
  - A visão ficou "contraditória" e virou lacuna com pergunta sugerida.

**Revisão**
- Mostra lacunas, fatos confirmados com autor e hora, a cadeia dado → regra → fonte → trecho, e a comparação "só formulário: programado × com IA: prioritário".

**Teleconsulta (Dona Lúcia)**
- Concordância → transcrição de demonstração → rascunho → **transcrição descartada** (registrado na auditoria).
- O item "não tome dois comprimidos" ficou **bloqueado corretamente**: o "dois" foi dito pela paciente (s7), não pela médica.
- Inaudível → [PENDENTE], e aprovar com pendência foi **recusado**.
- Editar → aprovar (normal_com_edicao) → falha simulada → reenviar → **enviado**. A auditoria registra a cadeia íntegra.

**Testes automáticos do Codex:** `contratos.py` 5/5 e `fluxos.cjs` 8/8 grupos, incluindo o modal de confirmação reforçada, Esc/Tab, a chave idempotente e o 503 com alternativa manual.

**Correções que fiz**
1. As regras agora citam a fonte com página (`app/triagem.py`):
   - alarme [cab37 p.76; cab28 p.35];
   - 180/110 [cab37 p.35, p.77];
   - 160/100 [cab37 p.37];
   - sem remédio [cab37 p.63];
   - gestação [cab37 p.72–73];
   - "na dúvida, sobe" marcado como convenção de segurança a validar.
2. A tela deixou de dizer "página não informada" quando a fonte já cita página ou artigo.
3. A leitura em voz alta automática agora só acontece no modo **voz**. "Ouvir de novo" e a mensagem de alarme sempre leem. O erro falso "não foi possível ler em voz alta" ao cancelar a fala foi removido.

**Notas para a demo**
- O `.env` voltou para `LLM_MODEL=gemini-3.5-flash-lite` (o modelo avaliado) às 06:00, depois que a cota foi renovada.
- O servidor guarda tudo em memória: reiniciar apaga os casos, e é preciso usar "Carregar demo" de novo.
- O nome do médico vem pré-preenchido ("medico-demo"); se digitar por cima, o texto é concatenado. Limpe o campo antes de digitar.

## 8. Plano B da demo (ebook: "gravar a demo"), testado às 02:10
- Testei o servidor com `LLM_PROVIDER=replay`, **sem chamar o Gemini**.
  - "Carregar demo" gera os 3 casos (Lúcia: no dia; José: prioritário; Maria: imediato) com `origem_llm=replay`.
  - O rascunho da teleconsulta da Lúcia também está gravado (5 itens, replay).
- Também ficou gravado o relato digitado no teste do celular. Para funcionar offline ao vivo, ele tem de ser digitado **exatamente** assim: "Medi hoje e deu 18 por 11, to com uma dorzinha de cabeca leve. Nao tenho falta de ar. Acho que a vista ta meio embacada, nao sei." (modo digitar, alarmes todos "Não", 90 dias)
- Qualquer outro texto em replay recebe "IA indisponível", e a tela segue só com o formulário. É a degradação segura, e também serve de demonstração.
- Para subir em modo replay no palco:
  ```
  cd base
  set LLM_PROVIDER=replay
  .venv\Scripts\python -m uvicorn app.main:app --port 8765
  ```
  As respostas gravadas ficam em `data/cache`.

## 9. LLM local (Ollama, mesma configuração v4, sem nenhum ajuste para o modelo), dev de 60 casos
| Modelo | Concordância | Subtriagem | Supertriagem | Emergências perdidas | Tempo/caso | Falhas |
|---|---|---|---|---|---|---|
| Gemini 3.5-flash-lite (v4) | 100% | 0 | 0 | 0 | ~3 s | 0 |
| **Qwen2.5 7B** | **95%** | 0 | 3 | **0** | ~31 s | 0 |
| Qwen2.5 3B | 35% | 1 | 38 | **1** | ~34 s | 1 |

- **O 7B serve de plano B local:** é seguro (0 subtriagens) e só um pouco conservador.
- **O 3B não serve:** marca quase tudo como dúvida, o que é inútil para a fila, e ainda perdeu 1 emergência. Por isso, o mínimo recomendado é ≥7B.
- Hardware desta medida: a GPU do notebook, dividida com outros processos. Num servidor do município com GPU dedicada, o tempo cai.
- **Holdout2 (40 casos limpos), Qwen 7B:** 87,5% de concordância, **0 subtriagens, 0 emergências perdidas**, 5 supertriagens e ~34 s por caso. O plano B local se confirma em casos nunca vistos. No holdout2, o 3B ficou em 42,5% de concordância, com 1 emergência perdida e 22 supertriagens: confirma que não serve.

## 10. ★ NÚMERO FINAL: holdout2 (40 casos nunca vistos, configuração v4 congelada, gemini-3.5-flash-lite), 05:53, VALIDA=true
| Holdout2 | Concordância (prioridade + local) | Emergências perdidas | Subtriagem | Supertriagem |
|---|---|---|---|---|
| **AcolheAPS (Gemini v4)** | **90,0%** | **0** | 1 | 3 |
| LLM local Qwen 7B | 87,5% | 0 | 0 | 5 |
| Palavras-chave, sem IA | 60,0% | 6 | 11 | — |
| Só formulário | 57,5% | 7 | 15 | — |

Os 4 erros do Gemini são **escolhas de regra**, não falhas de leitura:
- **k031, subtriagem:** PA 152x94 sem sintoma; o gabarito diz "no dia" e a regra dá "programado". É a mesma divergência de h028/h031 (faixa 150–159x90–99). → João Pedro decide o limiar.
- **k007, supertriagem:** o alarme (dor no peito + falta de ar) foi do **marido**. A instrução v4 diz "alarme AGORA em QUALQUER pessoa = presente" por segurança, então o caso foi ao 192.
  - Isso é proposital: perder um alarme real atribuído errado a um terceiro é pior.
  - A enfermagem reclassifica com justificativa.
- **k015 e k034, supertriagem:** o formulário diz "sim" e o texto contradiz. A regra mantém o 192 de propósito (só humano baixa). É a mesma pergunta já feita ao João Pedro.

Os rascunhos do resumo e do pitch foram atualizados com 90% e 0 emergências perdidas.

<!-- FIM-RESULTADOS -->
## ⚑ Precisa de gente (manhã de 03/12)
**João Pedro (Medicina)**
1. Validar os limiares de PA. Duas dúvidas:
   - 180/110 → prioritário; a diretriz SBC 2020 usa 180/120.
   - 150–155x95 sem sintoma: o gabarito diz "no dia" e a regra diz "programado" (h028, h031).
2. Regra "formulário diz SIM mas o texto contradiz" (t021, t022, h023, h032): hoje manda ao 192 de propósito. Manter assim?
3. As 4 perguntas extras de alarme sugeridas pelo agy (angioedema, gestante, cocaína, urina/edema). Entram no MVP?
4. Revisar os gabaritos (`casos_*.json`) e assinar na DECLARACAO_COMPONENTES ("revisado por").
5. "Na dúvida, sobe a prioridade" está marcado como convenção de segurança. Confirmar.

**Pedro**
1. Permissão para criar o repositório e fazer commit (nada foi commitado; o `.env` está no .gitignore).
2. Se o print do `.env` foi compartilhado, gerar uma nova chave Gemini.
3. Conferir na página oficial o preço do gemini-3.5-flash-lite (usei US$0,30 / US$2,50 por 1M, de fonte secundária).
4. Ensaiar a demo (roteiro em `entregas/PITCH_E_VIDEO_rascunho.md`). O servidor guarda em memória: use "Carregar demo" antes.
5. Gravar o vídeo de 2 min (OBS, 1080p).

**Eduardo / Bruno**
1. Revisar os rascunhos em `entregas/`: resumo de 1 página, pitch, vídeo e RIPD (agora com §9.7, voz e transcrição).
2. Premissa de volume (30 mil acolhimentos/mês em Goiânia): confirmar ou trocar por um dado da SMS.
3. Bruno: conferência visual das telas v2 e teste de voz real no celular (Web Speech; a GPU não testa isso).

## 03/12 (noite): métricas depois da revisão do Godoy e das correções da revisão cruzada

Os gabaritos foram corrigidos pelo Godoy: h028, h031 e k031 passaram a programado, e k034 a imediato. As regras novas também entraram: PA ≥ 180/120 sem sintoma é prioritário presencial, cefaleia súbita só vira 192 com PA alta ou risco alto, e há perguntas de prioridade novas. Modelo gemini-3.5-flash-lite. Rodei as extrações ao vivo e depois em replay com o código final; os números não mudaram.

| Conjunto | Prioridade | Local estrito | Local agrupado | Subtriagem | Supertriagem | Imediatos perdidos |
|---|---:|---:|---:|---:|---:|---:|
| holdout2 (40) | **95,0%** (antes 90%) | 82,5% (antes 77,5%) | 95,0% | 0 | 2 | 0 |
| holdout (40) | 90,0% | 77,5% | 90,0% | 0 | 4 | 0 |

Todos os erros que sobraram são de supertriagem, a direção segura:
- **Alarme contradito (k015, h023, h032):** o formulário marcou "sim" e o relato nega. Pela decisão do Godoy, o 192 é mantido, e a fila mostra "alarme contradito" com a prioridade sugerida para a enfermagem rebaixar.
- **k007:** o alarme é do marido, que já foi levado à UPA. O Gemini ainda extrai esse alarme como sendo da paciente, mesmo com a instrução nova. Fica como limitação conhecida.
- **h017 e h040:** são casos de dúvida ou de relato incompleto sobre o alarme.

Para o slide: "Prioridade correta em 95% (holdout2) e 90% (holdout), sem nenhuma subtriagem e sem nenhuma emergência perdida, em casos sintéticos com gabarito revisado pelo integrante de Medicina." Dizer sempre que o local estrito é 82,5% / 77,5%.


## 04/12 (madrugada): triagem com a Maritaca S5 nos dois holdouts (Claude)
O app da demo usa a Maritaca, mas os números do slide eram do Gemini. Rodei `eval.run_triagem` com `LLM_PROVIDER=maritaca` (S5-br-sp), sem mudar prompt nem regra. As linhas de base foram refeitas com o gabarito revisado pelo Godoy.

| Conjunto | Sistema | Prioridade + local agrupado | Subtriagem | Supertriagem | Emergências perdidas |
|---|---|---:|---:|---:|---:|
| holdout2 (40) | **Maritaca S5** | **97,5%** | 0 | 1 | 0 |
| holdout2 (40) | Gemini 3.5 Flash-Lite | 95,0% | 0 | 2 | 0 |
| holdout2 (40) | Palavras-chave | 62,5% | 11 | 4 | 6 |
| holdout2 (40) | Só formulário | 62,5% | 14 | 1 | 7 |
| holdout (40) | **Maritaca S5** | **92,5%** | 0 | 3 | 0 |
| holdout (40) | Gemini 3.5 Flash-Lite | 90,0% | 0 | 4 | 0 |
| holdout (40) | Palavras-chave | 65,0% | 7 | 7 | 4 |
| holdout (40) | Só formulário | 65,0% | 12 | 2 | 8 |

**Erros da Maritaca:**
- k015, h023 e h032: alarme contradito. O 192 é mantido por decisão do Godoy.
- h040: dúvida sobre dor no peito com visão alterada.

**Diferenças em relação ao Gemini:** a Maritaca acerta o k007 (o alarme é do marido) e o h017.

O local estrito ficou em 85% (holdout2) e 80% (holdout); dizer isso sempre que o número aparecer.

**Arquivos:**
- `casos_holdout*_gemini.triagem_maritaca.json`
- `log_holdout*_maritaca.txt`

Custo das duas rodadas: cerca de R$ 0,40 (80 extrações).

## 04/12 (madrugada): conversa guiada com a Maritaca, linha de base dev (Claude)
`eval.run_conversa --parte dev`, 8 personas sintéticas, com o paciente simulado pelo próprio Sabiá. É a linha de base, sem ajuste de prompt. Gabarito: o que as regras decidiriam se soubessem todos os fatos verdadeiros da persona.

| Condição | Prioridade correta | Subtriagem | Emergências perdidas |
|---|---:|---:|---:|
| A. Só formulário | 3/8 | 5 | 3 de 3 |
| B. Formulário + primeira fala | 7/8 | 1 | 1 de 3 |
| **C. Conversa guiada** | **8/8** | **0** | **0 de 3** |

- As 3 emergências foram reconhecidas **durante a conversa** ("Ligue 192"). Nenhuma estava marcada no formulário.
- O assistente refez 4 perguntas fixas e bloqueou 1 resposta pelo filtro de saída.
- Em média, 2,2 turnos; latência do turno com mediana de 5,0 s e p90 de 7,9 s. Custo R$ 0,15, com o simulador incluído.
- **Ressalva:** são só 8 casos de desenvolvimento, e o paciente é simulado por LLM. O conjunto de teste (30 personas) fica para o Codex.

Arquivo: `entregas/medicoes/conversa_maritaca_dev_v1.json`.
