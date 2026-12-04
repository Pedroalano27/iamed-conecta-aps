# AcolheAPS: estado do MVP (03/12/2026, noite)

Contexto para agentes (Codex, Antigravity, Claude ou outros) que vão revisar, testar ou mexer no projeto. O documento descreve o que o código faz **hoje**, conferido no próprio código e nas suítes de teste. Onde houver diferença entre este texto e o código, vale o código.

---

## 0. Regras para quem for mexer

**Prazos e normas**
- Siga sempre o edital, o ebook e a trilha, que estão em `trabalho/revisao_cruzada/referencias/`. Essa pasta está no gitignore e não pode ser commitada.
- O congelamento do MVP é **sábado 05/12 às 9h**. A entrega oficial é às **11h**.

**O que a banca quer**
- Uma aplicação funcional **de ponta a ponta**.
- Os **dados** podem ser fictícios. As **funcionalidades** não podem ser simuladas.
- Nada no vídeo, no pitch ou no resumo pode prometer o que o build das 11h não faz (item 26 do edital). Simulação só aparece se estiver rotulada.

**Dados e segredos**
- Use só dados sintéticos e inventados. Nunca use paciente real.
- Nunca leia, copie nem commite `base/.env` (tem chaves de API) nem `docker-jitsi-meet/.env`.
- O PIN `2026` é só valor de demonstração.
- Não apague `base/data/cache/` (493 respostas antigas). O Pedro pediu para deixar isso para depois.

**Mudanças**
- Não faça commit nem push sem o Pedro pedir.
- O último commit é `a49c22c`. Há 37 arquivos alterados ou novos ainda sem commit; são as correções das revisões de 03/12.
- Quem revisa (Codex e Antigravity) trabalha em modo só leitura.

**Quem decide o quê**
- A IA **nunca decide a prioridade**. Só organiza o relato.
- Quem decide é a tabela de regras, e a decisão final é do profissional.
- Qualquer mudança clínica (limiar, alarme, destino) depende do João Pedro (Godoy, Medicina).

---

## 1. O que é o produto

O **AcolheAPS** faz o acolhimento digital de **adultos hipertensos** na Atenção Primária (UBS). O projeto concorre no 1º IA Med Challenge 2026, Trilha 1 (Conecta APS).

**Equipe**
- Pedro: código e IA (CC, CEIA-UFG).
- Bruno: UX.
- Eduardo.
- João Pedro de Godoy Pitaluga: Medicina, revisão clínica.

**O fluxo em uma frase.** A pessoa responde às perguntas de alarme e conta o que sente, sozinha ou com ajuda de um familiar ou do ACS. Os passos são:

1. O alarme manda **ligar 192 na hora, sem IA**.
2. Um **assistente de IA conversa com a pessoa** (acolhimento guiado): uma pergunta por vez, explica por que pergunta e tira dúvidas sobre o processo. Se a pessoa citar um sinal de alarme, a pergunta fixa volta, e "Sim" leva ao 192 sem IA.
3. A IA organiza as respostas em fatos, cada um com a evidência literal do texto.
4. As regras decidem a prioridade e o local.
5. A enfermagem revisa na fila e lê a conversa.
6. Se o caso for elegível, o médico faz a teleconsulta por vídeo (Jitsi local), com transcrição local.
7. A IA monta um **rascunho** de orientações, que o médico revisa e aprova.
8. A orientação aprovada é publicada no link do paciente (sem conta), onde a IA **tira dúvidas só com base no texto aprovado**.
9. O check-in de acompanhamento fecha o ciclo: "Piorei" devolve o caso à fila.

---

## 2. Como rodar

```powershell
# na pasta "IA MED"
powershell -ExecutionPolicy Bypass -File base\rodar_demo.ps1            # IA ao vivo (Gemini)
powershell -ExecutionPolicy Bypass -File base\rodar_demo.ps1 -Replay    # sem internet: só respostas gravadas da demo
powershell -ExecutionPolicy Bypass -File base\rodar_demo.ps1 -Rede      # libera na mesma rede Wi-Fi
```

O script sobe o NER e o ASR, espera os dois responderem e depois sobe o app. Abra `http://localhost:8765/static/acolhe/index.html` e clique em "Carregar demo".

| Serviço | Porta | Arquivo | Observação |
|---|---|---|---|
| App FastAPI + telas estáticas | 8765 | `base/app/main.py`, `base/web/acolhe/` | `uvicorn app.main:app --app-dir base` |
| NER de dados pessoais (BERTimbau) | 8766 | `ml/ner_pii/servico.py` | Local. Se faltar, entra só a regex; com `PII_EXIGIR_NER=1` o envio falha fechado |
| Transcrição (faster-whisper large-v3-turbo, CUDA) | 8767 | `ml/asr/servico.py` | Só escuta em 127.0.0.1. Áudio só em memória |
| Jitsi Meet (Docker) | 8001 | `base/infra/jitsi/subir_jitsi.ps1` | URL fixa em `web/acolhe/jitsi.js` (`JITSI_URL_PADRAO`) |
| Servidor de teste do front | 8769 | `base/web/acolhe/tests/servidor.py` | Usado por `fluxos.cjs` |

**Variáveis do `base/.env`** (só os nomes; os valores não devem ser lidos):

| Variável | Uso | Valor hoje |
|---|---|---|
| `LLM_PROVIDER` | `gemini`, `maritaca`, `ollama`, `anthropic`, `replay` (só cache gravado) ou `mock` | — |
| `LLM_MODEL` | Modelo de Gemini, Ollama ou Anthropic | — |
| `GEMINI_API_KEY` | Chave do Gemini | — |
| `MARITACA_API_KEY` | Chave da Maritaca | — |
| `MARITACA_MODEL` | Modelo Sabiá | Padrão `S5-br-sp` |
| `MARITACA_BASE_URL` | URL base para `/chat/completions` | Padrão `https://chat.maritaca.ai/api` |
| `LLM_RECORD` | Grava respostas em `data/cache` | `0` |
| `LLM_RECORD_ORIENTACOES` | Grava também as orientações da teleconsulta | `0` |
| `PII_NER_URL` | Endereço do NER local | — |
| `PII_EXIGIR_NER` | `1` = sem NER, nada vai ao LLM externo | `1` |
| `ACOLHE_DEMO_PIN` | PIN de demonstração | `2026` |
| `ASR_URL` | Endereço do ASR | Padrão `http://127.0.0.1:8767` |

Nos testes, `tests/conftest.py` força `PII_EXIGIR_NER=0`. Os testes que precisam da exigência ligam a variável um por um.

Para usar a Maritaca, Pedro configura `MARITACA_API_KEY` e `LLM_PROVIDER=maritaca` em `base/.env` antes da próxima inicialização do app. Em `base`, `& ".venv/Scripts/python.exe" -B tools/smoke_maritaca.py` verifica a API com uma chamada sintética e mostra o modelo e a latência. O `S5-br-sp` mantém a capacidade do S5 e processa no Brasil, segundo a [documentação da Maritaca](https://docs.maritaca.ai/pt/modelos).

---

## 3. Telas (`base/web/acolhe/`)

| Tela | Arquivo | Quem usa | O que faz |
|---|---|---|---|
| Início | `index.html` + `app.js` | Todos | Entrada do paciente, login da equipe (perfil + PIN) e "Carregar demo" com 4 exemplos |
| Seu acolhimento | `paciente.html` + `paciente.js` | Paciente, familiar ou ACS | Ver detalhe abaixo |
| Meu atendimento | `cuidado.html` + `cuidado.js` | Paciente (link com token) | Ver detalhe abaixo |
| Fila de acolhimento | `fila.html` | Equipe | Casos ordenados por prioridade, com selos: risco alto, alarme contradito, IA indisponível, IA lendo, pedido humano, barreira, check-in agendado ou atrasado |
| Revisão do caso | `caso.html` | Equipe | Motivos com fonte, evidência destacada no relato mascarado, lacunas, tarefas, reclassificação (subir é livre; baixar exige enfermagem/médico e justificativa de 10 caracteres ou mais), histórico legível |
| Teleconsulta e orientações | `teleconsulta.html` + `teleconsulta.js` + `jitsi.js` | Só perfil médico | Ver detalhe abaixo |
| Acompanhamento | `acompanhamento.html` | Equipe | Check-ins, "Últimas tarefas", painel de auditoria com a verificação da cadeia de hash |
| Teste do Jitsi | `jitsi-teste.html` | — | **Página de teste exposta sem login. Mover ou apagar antes da entrega** |

**Seu acolhimento (`paciente.html`)** (novo na noite de 03/12: conversa guiada e "Não entendi")
- Consentimento.
- Modo de resposta: sozinho, ou com familiar ou ACS no modo assistido.
- Perguntas de alarme uma por vez, com áudio pré-gerado (TTS neural em `web/acolhe/audio/`). Em cada pergunta há o botão **"Não entendi a pergunta"**: a IA explica com outras palavras e aceita uma dúvida escrita. O lembrete de qual botão tocar é fixo.
- **Conversa guiada** com o assistente da UBS, no lugar do campo de relato:
  - respostas rápidas sugeridas e botão "Ouvir" em cada fala;
  - o ditado por voz vira a próxima resposta;
  - as falas da pessoa formam o relato;
  - "Prefiro escrever tudo de uma vez" ou IA fora do ar levam ao campo de texto livre de antes, com o que já foi dito.
- PA e dias desde a última consulta presencial continuam como campos opcionais.
- "Foi isso que você quis dizer?": confirmar ou corrigir fatos.
- Lacunas.
- "Não consigo ir à UBS".
- "Pedir atendimento humano".

**Meu atendimento (`cuidado.html`)**
- Estado do caso: "A equipe está conferindo", com a data do check-in combinado.
- Alerta 192: "Ligue 192 agora" no caso imediato, "Se piorar muito, ligue 192" nos demais.
- Sala de vídeo, quando foi aberta.
- Orientação aprovada (cópia imutável).
- **Tirar dúvidas sobre as orientações**: chat que responde só com o texto aprovado e mostra o trecho usado ("Está nas suas orientações: …"). Fora do texto, a resposta é fixa: "pergunte à equipe".
- Check-in: melhorou, igual ou piorei.

**Teleconsulta e orientações (`teleconsulta.html`)**
- Vídeo Jitsi. O botão só aparece se o caso for elegível; senão a tela mostra o motivo.
- Transcrição temporária em duas trilhas (microfone do médico e áudio da chamada), com concordância marcada.
- Rascunho por IA, editável, com pendências.
- Aprovação, que pede confirmação reforçada quando o texto não foi alterado.
- "Publicar no Meu atendimento".
- "Copiar texto para registro manual no PEC".
- Combinar o próximo check-in.
- Escrita manual quando a IA está fora.

**Detalhes de acessibilidade e privacidade**
- Fonte Atkinson Hyperlegible.
- ARIA nas etapas e alerta com `aria-live`.
- No modo assistido o token do paciente fica **só na memória da página**, não no localStorage do aparelho do ACS ou do familiar.

**Casos de demo (`app.js`, "Carregar demo")**

| Caso | Entrada | Resultado esperado |
|---|---|---|
| Dona Lúcia, 67 anos, com ACS | Sem remédio há 4 dias, última presencial desconhecida | `no_dia`, presencial |
| José, 62 anos, pelo filho | "Acordou meio estranho da cabeça", pede para dobrar a dose, alarmes "não sei" | Prioritário, com aviso de pedido de dose. Com NER ligado a IA pode ler como alarme (192); decisão pendente com o Godoy |
| Maria, 70 anos | Alarme imediato: dor no peito = sim | 192 na hora. Sala de vídeo recusada (409) |
| Antônio, 58 anos | PA 130x80, 60 dias, quer renovar losartana | Programado, agendamento, **elegível para teleconsulta**. É o caso do fluxo completo de vídeo |

As respostas do LLM desses casos estão gravadas em `base/data/demo_cache/` (versionado) para o modo `-Replay`. Para regravar, use `base/tools/gravar_demo.py`.

---

## 4. API (`base/app/main.py`)

Autenticação:
- **Equipe**: `Authorization: Bearer <token>` obtido em `/api/login` (perfil + PIN). O papel vem da sessão no servidor, nunca do JSON.
- **Paciente**: cabeçalho `X-Episodio: <token do link>`. O servidor guarda só o sha256, fora do caso. Validade de 7 dias.

| Método e rota | Acesso | Função |
|---|---|---|
| `POST /api/login`, `/api/logout` | — | Sessão de 8 h; perfis `enfermeiro`, `medico`, `acs` |
| `GET /api/acolhe/perguntas` | Público | Alarmes (nível imediato), perguntas de prioridade e de histórico |
| `POST /api/acolhe/entrada` | Público (exige consentimento) | Cria o caso e devolve mensagem, 192, prioridade, fatos para confirmar, lacunas e `token_paciente` |
| `GET /api/acolhe/fila` | Equipe | Fila ordenada. Também verifica o silêncio: check-in vencido vira tarefa de busca ativa do ACS |
| `GET /api/acolhe/{id}` | Equipe | Caso completo |
| `POST /api/acolhe/{id}/reclassificar` | Equipe (baixar só enfermagem/médico) | Muda a prioridade com justificativa; local, 192 e teleconsulta acompanham |
| `POST /api/acolhe/{id}/checkin` | Equipe | melhorou, igual, piorou, barreira ou sem_resposta |
| `POST /api/acolhe/{id}/checkin/agendar` | Equipe | Data futura e nota (mascarada) |
| `GET /api/acolhe/barreira/motivos` e `POST /api/acolhe/{id}/barreira` | Paciente (token do caso) ou equipe | "Não consigo ir à UBS": muda **como** o cuidado chega; a prioridade nunca baixa |
| `POST /api/acolhe/{id}/fatos` | Paciente (token do caso) ou equipe | Confirmar ou corrigir fatos. Pode **subir** a prioridade (detalhe na seção 5) |
| `POST /api/acolhe/{id}/transcrever?falante=&concordam=` | Médico | Uma trilha de áudio vai ao ASR local; devolve segmentos. Áudio descartado |
| `POST /api/acolhe/{id}/orientacoes` | Médico | Gera o rascunho a partir dos segmentos e notas. Exige concordância |
| `GET /api/orientacoes/{rid}` e `POST .../salvar` | Médico | Abrir ou editar o rascunho |
| `POST /api/orientacoes/{rid}/aprovar` | Médico | Declaração de revisão integral. 409 pede confirmação reforçada se o texto não mudou |
| `POST /api/orientacoes/{rid}/enviar` | Médico | Publica no link do paciente (idempotente) |
| `POST /api/orientacoes/{rid}/descartar-trechos` | Médico | Descarta os segmentos da transcrição |
| `POST /api/acolhe/{id}/sala` e `.../sala/encerrar` | Médico | Abre (409 se não elegível) ou encerra a sala Jitsi. O nome é aleatório (`acolheaps-<hex>`) |
| `GET /api/paciente/episodio` | Paciente | Só o que é do paciente: estado, mensagem, 192, local, orientação enviada, check-ins, sala, próximo check-in |
| `POST /api/paciente/checkin` | Paciente | melhorou, igual ou piorou |
| `POST /api/conversa/acolhimento` | Público (exige consentimento) | Um turno da conversa guiada. O navegador manda o histórico; o servidor não guarda nada. Devolve fala, sugestões, `confirmar` (pergunta fixa a refazer) e `pronto` |
| `POST /api/conversa/pergunta` | Público | "Não entendi": explicação da pergunta (IA) + lembrete fixo |
| `POST /api/paciente/duvida` | Paciente (409 sem orientação enviada) | Dúvida sobre a orientação aprovada |
| `GET /api/auditoria` | Enfermagem ou médico | 30 últimos registros e integridade da cadeia de hash |

**Persistência.** Tudo fica **em memória**: `FILA`, `EPISODIOS`, `RASC` e `SESSOES`. Reiniciar o servidor apaga casos, links e sessões. Só a auditoria é gravada em disco (`base/data/audit.jsonl`, append-only, cada linha com o hash da anterior).

---

## 5. Lógica clínica (`base/app/triagem.py` + `base/configs/triagem_has.yaml`)

Prioridades, da maior para a menor:

| Prioridade | Destino |
|---|---|
| `imediato` | 192, `samu_upa` |
| `prioritario` | `presencial_ubs`, contato hoje |
| `no_dia` | `presencial_ubs` |
| `programado` | `agendamento` |

**Alarmes** (resposta "sim" no formulário ou relato com o sinal presente → `imediato`):
- dor ou aperto no peito;
- falta de ar em repouso;
- boca torta, fraqueza de um lado ou fala enrolada;
- visão alterada de repente;
- desmaio ou confusão.

**Resposta "não sei", relato ambíguo ou alarme sem resposta** → `prioritario`.

**Perguntas de prioridade** ("sim" ou "não sei" → `prioritario`, nunca 192 sozinhas):
- cefaleia súbita forte. Vira `imediato` se a PA for ≥ 160/100 ou se houver risco alto;
- gestação. Gestante é prioritário presencial e nunca teleconsulta;
- sangue na urina, pouca urina ou inchaço súbito;
- palpitação ou tontura forte ao levantar.

**Histórico.** `risco_alto` (diabetes, doença renal, infarto, AVC ou doença do coração) marca o caso na fila e decide a cefaleia súbita.

**Pressão arterial.** O sistema lê todas as PAs de todas as fontes (formulário, relato, correções) e usa a mais grave:

| PA | Prioridade | Fonte |
|---|---|---|
| ≥ 180/120 | `prioritario`, presencial garantida | SBC |
| ≥ 160/100 | `no_dia` | CAB 37, p. 37 |
| ≥ 140/90 com sintoma leve | `no_dia` | Convenção |
| **< 90 ou < 60** (PA baixa, qualquer leitura) | `prioritario` | **Convenção de segurança, validar com o Godoy** |

**Sem remédio.** → `no_dia`, com tarefa para o ACS.

**Teleconsulta.** Só em `programado` (`agendamento`) com última presencial **≤ 180 dias** e não gestante (Res. CFM 2.314/2022, art. 6º). Data desconhecida conta como mais de 180 dias e leva a presencial. Observação: `destino()` nunca devolve `local="teleconsulta"`. O caso elegível aparece como "Agendamento" com o selo "Elegível para teleconsulta". Só a barreira de acesso devolve `teleconsulta`.

**Barreira de acesso.**
- `imediato`: nada muda.
- `prioritario`: a enfermagem liga hoje e decide. Com PA ≥ 180/120 ou gestante, a presencial é garantida.
- `no_dia` ou `programado`: teleconsulta se for elegível; senão o ACS combina visita ou outro horário.

**Lacunas.** Ausência nunca vira "nega". Viram pergunta para a consulta:
- alarme sem resposta ou com "não sei";
- pergunta de prioridade com "não sei" ou ambígua;
- PA não informada;
- data da última presencial incerta;
- sem remédio ou gestação contraditórios.

**Invariantes de segurança** (há teste para cada um):
- O alarme do formulário decide **antes** da IA. Se houver relato, a IA lê depois, em segundo plano (`_completar_relato`), sem apagar tarefas, barreira ou fatos registrados enquanto isso, e sem baixar a prioridade.
- O sistema **só sobe** a prioridade. Só um humano baixa, com justificativa auditada.
- Quando o formulário diz "sim" e o relato nega, o 192 continua e a fila mostra "alarme contradito" com a prioridade sugerida.
- `/fatos`:
  - um alarme que muda de resposta é fato novo e sobe acima da decisão atual, mesmo depois de um rebaixamento;
  - reconfirmar o que o profissional já avaliou não desfaz o rebaixamento;
  - a PA só pode ser corrigida com número; confirmar um texto como "alta" só registra;
  - `sem_remedio` e `gestacao` vão para `campos_corrigidos` como presente, negado ou contraditório.
- Check-in "piorou": o caso volta à fila como no mínimo prioritário, sai da teleconsulta e a sala fecha. A tarefa não se repete se já estiver aberta.
- Falha da IA: o relato nunca se perde (fica mascarado para a equipe), o caso sobe para `prioritario` e ganha a tarefa "Ler o relato hoje".
- NER fora do ar: aparece aviso `ner_indisponivel` na fila e um registro na auditoria. Com `PII_EXIGIR_NER=1`, nada vai ao LLM externo.

---

## 6. IA e privacidade

**Extração do relato (`app/extract.py` + `configs/acolhe_has.yaml`)**
- O LLM (Gemini, Maritaca, Ollama ou Anthropic via `app/llm.py`) devolve JSON com esquema fixo: cada campo traz valor, status e **evidência literal**.
- O verificador exige que a evidência apareça no texto, com similaridade mínima de 88/100. Afirmação sem evidência vira dúvida (`sem_evidencia`) e nunca "presente".
- `status="ausente"` nunca vira negado nem presente.

**Mascaramento antes do LLM (`app/pii.py`)**
- Regex para telefone, CPF, CNS, datas e números ditados.
- NER BERTimbau local para nomes e endereços.
- O LLM só recebe o texto mascarado (`[NOME]` e similares).
- O NER foi treinado em `ml/ner_pii/train_ner.py`, com dados sintéticos. Teste sintético: F1 0,951, precisão 0,942, recall 0,961. Recall de nomes: 98,45%.

**Transcrição (`ml/asr/servico.py`)**
- faster-whisper large-v3-turbo na GPU local.
- Áudio só em memória, descartado. A auditoria guarda a duração, não o conteúdo.
- O vocabulário inicial tem **só nomes de remédios**: sintomas no prompt poderiam ser "ouvidos" no silêncio.

**Rascunho de orientações (`app/orientacoes.py`)**
- Itens tipados: decisão, orientação, retorno, sinal de alerta, próximo passo.
- Cada item é ancorado num segmento literal da fala do profissional.
- Números que não aparecem na fala viram pendência. "um" ou "uma" só conta como 1 em posologia.
- Um remédio só vale se estiver na fala citada, nas notas ou nas 3 falas anteriores do profissional.
- Aprovar exige:
  - a declaração de revisão integral;
  - nenhuma pendência no texto;
  - a seção de sinais de alerta com 192. A regex não aceita "PA 192x100" como orientação de ligar 192.
- O envio guarda o texto e o hash aprovados. O paciente vê a **cópia imutável**; repetir o envio devolve a mesma resposta e nunca publica versão nova nem antiga.

**Cache e replay (`app/llm.py`)**
- `LLM_RECORD=0` por padrão, porque são dados de saúde.
- `data/demo_cache/` guarda só os casos sintéticos da demo.
- `data/cache/` tem respostas antigas de desenvolvimento, que serão apagadas antes da entrega.

**Conversa com o paciente (`app/conversa.py`)**
- **Antes da IA, sem IA:** a última fala passa pela regex de sinais (a mesma da linha de base, com negação). Se aparecer um sinal ainda não perguntado, a resposta é a **pergunta fixa do formulário** (`confirmar`). "Sim" num alarme mostra o 192 no navegador, de forma síncrona. Na tela, a nova resposta só sobe a gravidade do que já tinha sido marcado.
- **A IA só pode pedir a pergunta fixa** (`possivel_alarme`); não muda prioridade, local nem 192. Na conversa, as regras da seção 5 continuam valendo sobre o relato e o formulário.
- **Filtro de saída** troca por frase fixa qualquer resposta com:
  - dose ou troca de remédio;
  - tranquilização ("não é grave", "fique tranquilo");
  - diagnóstico;
  - promessa de atendimento ou prioridade;
  - pedido de dado pessoal.
  O bloqueio fica na auditoria, sem conteúdo.
- **Dúvidas sobre a orientação:** a resposta só passa se:
  - o trecho citado estiver no texto aprovado (similaridade ≥ 88);
  - não houver número nem remédio fora do texto;
  - não houver verbo de mudar dose numa frase sobre remédio.
  Senão, vira "pergunte à equipe". Um sinal de alarme descrito como atual leva a "ligue 192" sem IA.
- O texto vai ao LLM **mascarado** (falha fechada com `PII_EXIGIR_NER=1`), com `gravar=False`. A conversa não fica no servidor; só a versão final, mascarada, fica no caso, para a enfermagem.
- Na extração, as perguntas do assistente entram como **contexto**; a **evidência continua só nas falas da pessoa**. O prompt congelado da extração não mudou, e o cache da demo continua válido.
- Medido ao vivo (Gemini flash-lite): 2 a 6 s por turno. A tela mostra "O assistente está escrevendo…".

**Auditoria (`app/audit.py`)**
- JSONL com cadeia de hash e verificação de integridade pela API.
- Uma linha por mudança de estado do link do paciente, não por recarga.

**Login (`app/sessao.py`)**
- PIN único de demonstração. No piloto seria SSO, gov.br ou e-SUS, com perfil vindo do CNES.
- Perfis:
  - ACS: vê a fila;
  - enfermagem: vê a fila, reclassifica e vê a auditoria;
  - médico: tudo, mais teleconsulta e orientações.

---

## 7. Testes (todos passando em 03/12, noite)

| Suíte | Comando (na pasta `base`) | Resultado |
|---|---|---|
| pytest | `.venv/Scripts/python.exe -m pytest -q` | **121 passed** |
| Contratos de API do front | `.venv/Scripts/python.exe web/acolhe/tests/contratos.py` | 5/5 OK |
| Fluxos de tela | `node web/acolhe/tests/fluxos.cjs` (com o servidor de teste em 8769) | 10 grupos OK |

Arquivos do pytest:

| Arquivo | Testes | Cobre |
|---|---|---|
| `test_triagem.py` | 25 | Regras, PA, PA baixa, lacunas |
| `test_conversa.py` | 27 | Pergunta fixa sem IA, filtro de saída, mascaramento, injeção, IA fora, limite de turnos, dúvidas com invenção barrada |
| `test_api_estado.py` | 14 | — |
| `test_orientacoes.py` | 14 | Verificador, idempotência, 192 |
| `test_paciente_link.py` | 14 | Link, sala, piora, fatos, relato tardio |
| `test_pipeline.py` | 7 | — |
| `test_robustez.py` | 7 | Inclui NER exigido e desligado |
| `test_sessao.py` | 6 | — |
| `test_transcricao.py` | 3 | — |
| `test_pii.py` | 2 | — |
| `test_demo_replay.py` | 2 | — |

**Avaliação** (`base/eval/`, resultados em `trabalho/`). Todos os casos são sintéticos e informados com o `n`.

| Avaliação | Resultado |
|---|---|
| holdout2: prioridade | 38/40 |
| holdout2: destino estrito | 33/40 |
| holdout2: imediatos perdidos | **0/11** |
| holdout2: supertriagens | 2 |
| Outro holdout: prioridade | 36/40 |
| Outro holdout: imediatos perdidos | 0/10 |
| Ablação no holdout2: formulário só | 57,5% |
| Ablação no holdout2: regex | 60% |
| Ablação no holdout2: AcolheAPS | 95% |
| Rascunho de orientações | 36/38 itens em 8 teleconsultas sintéticas |

---

## 8. O que **não** está pronto ou é limitação conhecida

**Código**
- **Jitsi:**
  - sem autenticação (JWT) e sem sala de espera;
  - "Encerrar sala" tira a sala do link, mas quem já está na chamada continua;
  - a URL fixa `localhost:8001` não funciona no celular pela rede.
- **Persistência em memória:** reiniciar apaga tudo. SQLite é opcional (cerca de 2 h).
- **`jitsi-teste.html`** está exposto sem login.
- A chamada ao NER é **síncrona** no caminho do 192 (o alarme já respondeu antes, mas a leitura em segundo plano depende dela).
- `app/rag.py` e `app/rules.py` são herança e ficam **fora do fluxo final**.
- `base/README.md` está desatualizado.
- Conversa: sem limite de requisições por IP (a rota é pública); as explicações da IA ("o que conta e o que não conta" em cada pergunta) ainda **não foram validadas pelo Godoy**; o replay offline não cobre a conversa (sem IA, a tela cai no campo de texto livre).
- Os check-ins não são enviados ao paciente: ele precisa abrir o link. Não há SMS nem WhatsApp, de propósito, para não prometer integração.

**Decisões clínicas pendentes (Godoy)**
1. Limiar de PA baixa (< 90/60 → prioritário). Com sintoma, deveria ser 192?
2. Cefaleia súbita sem PA conhecida; hipotensão sintomática.
3. Caso José: tratar "acordou meio estranho da cabeça" como confusão (192)?
4. "Sim" acidental num alarme: hoje a tela mantém o 192 se a pessoa voltar e trocar para "Não", enquanto o servidor recebe "Não". Decidir entre registrar "Marquei errado" ou manter o 192 sempre.
5. Escopo ≥ 18 anos.
6. Se o destino do caso elegível deve aparecer como "Teleconsulta" em vez de "Agendamento".
7. Assinaturas na declaração de componentes e no retorno de revisão.

**Antes da entrega (Pedro)**
- Apagar `base/data/cache/` e `base/data/audit.jsonl`. Só com o OK do Pedro.
- Fazer o commit das alterações do dia.

**Entregáveis** (em `trabalho/entregas/`, ainda rascunhos)

| Entregável | Arquivo | O que falta |
|---|---|---|
| Resumo executivo | `RESUMO_EXECUTIVO_rascunho.md` (PDF de 1 página) | Nome oficial da equipe; números atualizados; trocar "trocar só a configuração YAML" por "formulário e extração por YAML + módulo de regras por linha de cuidado"; qualificar ICSAP; custo completo (tokens + servidor + implantação) |
| Pitch e vídeo | `PITCH_E_VIDEO_rascunho.md` | Pitch: 8 min no total, sendo 6 min de fala e o vídeo de 2 min **dentro** dos 8 min; sem demo ao vivo no palco. Vídeo: ≤ 2:00, 1080p, um mesmo paciente do início ao fim, sem cena que o app não faça |
| Declaração de componentes | `base/docs/DECLARACAO_COMPONENTES.md` | Incluir ASR (faster-whisper), TTS + `lameenc` + `tools/gerar_audios.py`; marcar `rag.py` e `rules.py` como fora do fluxo |
| RIPD | `RIPD_simplificado.md` | Limpar `[validar]` e `[conferir]`; descrever a transcrição temporária; incluir CFM 2.454/2026 e RDC Anvisa 657/2022 (avaliar SaMD) |

Outros materiais de apoio:
- Revisões: `REVISAO_CLINICA_GODOY*`, `REVISAO_UX_BRUNO.md`.
- Números de Goiânia: `trabalho/numeros/`.
- Protocolos em texto (CAB 28, CAB 37, Portaria 221/ICSAP): `trabalho/protocolos/`.
- Revisão cruzada final: `trabalho/revisao_cruzada/CONSOLIDADO_FINAL_2026-12-03.md`. Os dois revisores deram 69/100 hoje e projetam 80 a 91 com as correções e os entregáveis.

---

## 9. Mapa rápido de arquivos

```
IA MED/
├─ base/
│  ├─ app/
│  │  ├─ main.py          API, fila, link do paciente, sala, fatos, check-in (717 linhas)
│  │  ├─ triagem.py       regras determinísticas de prioridade, destino, lacunas, barreira
│  │  ├─ extract.py       extração por LLM com verificação de evidência literal
│  │  ├─ orientacoes.py   rascunho pós-teleconsulta, verificador, aprovação, envio
│  │  ├─ conversa.py      conversa guiada, "Não entendi", dúvidas sobre a orientação (filtros fora da IA)
│  │  ├─ pii.py           mascaramento (regex + NER local)
│  │  ├─ llm.py           provedores (gemini/maritaca/ollama/anthropic/replay/mock) e cache
│  │  ├─ sessao.py        login de demonstração por perfil
│  │  ├─ audit.py         auditoria com cadeia de hash
│  │  ├─ config.py, extract_regex.py
│  │  └─ rag.py, rules.py herança, fora do fluxo
│  ├─ configs/            triagem_has.yaml (regras), acolhe_has.yaml (formulário e campos)
│  ├─ web/acolhe/         telas, áudios TTS, fontes, tests/ (contratos.py, fluxos.cjs, servidor.py)
│  ├─ tests/              pytest (94)
│  ├─ eval/               run_triagem.py, run_orientacoes.py, gerar_casos.py
│  ├─ tools/              gravar_demo.py, gerar_audios.py
│  ├─ infra/jitsi/        subir/derrubar o Jitsi em Docker
│  ├─ data/               demo_cache/ (versionado), cache/ e audit.jsonl (locais, apagar antes da entrega)
│  └─ rodar_demo.ps1
├─ ml/
│  ├─ ner_pii/            servico.py, train_ner.py
│  ├─ asr/                servico.py, avaliar_asr.py
│  └─ runs/               métricas dos NER (bertimbau, biobertpt_clin, xlmr_base)
└─ trabalho/
   ├─ entregas/           rascunhos dos entregáveis e revisões do Godoy e do Bruno
   ├─ revisao_cruzada/    prompts, saídas do Codex e do Antigravity, consolidado
   ├─ numeros/, protocolos/
   └─ casos_*.json        conjuntos sintéticos e resultados de avaliação
```

---

## 10. Atualização 04/12/2026 (madrugada)

Entraram desde a versão acima (todas com testes; `pytest` 188 passando, `contratos.py` e `fluxos.cjs` ok):

- **Identificação mínima do paciente** (`app/identificacao.py`, passo 3 de 6 em `paciente.html`): nome, nascimento, sexo, celular e/ou e-mail, canal preferido (WhatsApp/e-mail) e quem preenche. Não coleta CPF, CNS, endereço nem senha; não cria conta. A equipe vê tudo no resumo pré-consulta e o nome/idade/sexo na fila. A IA **não** recebe nome, nascimento, idade nem contato: além do NER/regex, os valores declarados são apagados do relato, do contexto e do chat antes do LLM (`ocultar`). Nada disso vai para a auditoria. Menor de 18 anos gera aviso para a equipe (não bloqueia). Em produção: buscar a identidade no e-SUS APS e só confirmar.
- **Painel da UBS** (`painel.html`, `GET /api/painel`, enfermagem/médico): só contagens (acesso, segurança, IA, equipe, teleconsulta, continuidade).
- **Lembretes do check-in** (`app/lembretes.py`, `lembretes.js`, `sw.js`): Web Push **sem conteúdo** (texto fixo no aparelho) e arquivo `.ics` para a agenda. Envio automático 2 h antes do check-in e botão manual na tela de Acompanhamento. Push real em celular ainda não testado (o navegador embutido nega notificações).
- **SQLite** (`ACOLHE_DB`), **multi-UBS** ("UBS Demo Centro"/"UBS Demo Norte"), **exportação para o PEC** (SOAP para copiar; registro manual) e **resumo pré-consulta**: ver commits do Codex (rodadas 4–7) e do Antigravity (rodadas 4–5).
- **Avaliação da conversa guiada** (`eval/run_conversa.py`, 30 personas sintéticas, 25 avaliadas): concordância com o oráculo 10/25 só com formulário, 23/25 com formulário + primeira fala, 23/25 com a conversa inteira. Subtriagem: 15 → 2 → **0**. Imediatos perdidos: 8/8 → 1 → **0**. A conversa gerou 2 supertriagens. Limites: pacientes simulados por LLM e gabarito = regras aplicadas aos fatos da persona; mede a coleta, não a validade clínica.
- **Atenção:** a cota diária gratuita do Gemini (500/dia) foi esgotada pela avaliação na madrugada de 04/12; a demo ao vivo fica sem IA até a cota renovar ou até uma chave nova ser posta no `.env` (o app cai no texto livre/regex sem travar).
