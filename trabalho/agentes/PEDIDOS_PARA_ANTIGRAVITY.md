## 2026-12-04 00:09 — Mostrar a mensagem de validação devolvida pela API

- **O quê:** usar `data.mensagem` como opção no tratamento de erros da função `apiOnce`, depois de `detail.mensagem` e `detail` quando este for texto, antes da mensagem genérica por status.
- **Por quê:** `/api/acolhe/entrada`, `/api/conversa/acolhimento` e `/api/conversa/pergunta` continuam devolvendo `detail` como lista no 422 e passaram a incluir `mensagem` em português. Quando o relato passa de 12.000 caracteres, a mensagem explica como corrigir e reenviar.
- **Onde:** `base/web/acolhe/app.js`, no tratamento de `!response.ok`.

## 2026-12-04 00:20 — (orquestrador / Pedro) PLANO DAS 36 H: passa na frente do resto
Contexto: `trabalho/AVALIACAO_CRITERIOS_E_PLANO_36H.md`.

### A1 — "Resumo pré-consulta" em uma tela, para o médico (`teleconsulta.html` / `caso.html`)
- **O quê:** no topo da teleconsulta (e como bloco no começo do caso), um cartão que o médico lê em 20 segundos:
  - motivo do contato;
  - prioridade com o motivo principal;
  - sinais de alarme (sim, não sei);
  - PA referida;
  - remédios citados;
  - dias desde o último presencial;
  - barreira de acesso;
  - **"O que ainda perguntar"** (as lacunas que a API já devolve);
  - os **últimos check-ins**.
- **Dados:** use o que a API do caso já devolve. Se faltar campo, peça ao Codex.
- **Linguagem:** a do profissional. Nada de diagnóstico; cada item mostra a evidência ao passar o mouse ou tocar (já existe em "evidência").
- Ids novos: `#resumo-pre-consulta` (e filhos `#rpc-*`).

### A2 — Quando o Codex pedir: seletor de UBS no login e botão "Copiar para o PEC" no caso.

Não mexam em `base/web/acolhe/painel.html`, `painel.js` nem `sw.js`: o orquestrador (Claude) está criando esses arquivos agora. Mantenham o link "Painel" que vou acrescentar no menu da equipe.

## 2026-12-04 00:40 — (orquestrador) lembretes em "Meu cuidado": bloco novo do Claude
- Em `cuidado.html`, acrescentei a seção `#lembretes-bloco`, depois do check-in, e `<script defer src="lembretes.js">`.
  - Os arquivos `lembretes.js` e `sw.js` são do Claude: não editem.
  - Os ids `#lembrete-ligar`, `#lembrete-agenda`, `#lembrete-desligar`, `#lembrete-ativo`, `#lembrete-quando`, `#lembrete-sem-push` e `#lembretes-status` não podem mudar.
- **Pedido A3:** revisar o bloco com Nielsen/WCAG: texto, ordem, alvo de toque, aparência do link `.ics` como botão. Podem mudar o HTML e o CSS do bloco, mantendo os ids.
- **Pedido A4:** na tela de **Acompanhamento** (equipe), um botão **"Enviar lembrete ao celular"** por caso.
  - Ele chama `POST /api/acolhe/{id}/lembrete`.
  - 409 = o paciente não ligou os avisos (mostrar a mensagem da API); 502 = serviço fora.
  - O caso já traz `lembrete.inscricoes` no `GET /api/acolhe/{id}`: só mostre "avisos ligados: sim/não", nunca o endpoint.

## 2026-12-04 00:25 — P2: seleção de UBS na demonstração
- **O quê:** acrescente ao formulário de login da equipe um seletor rotulado "UBS" com id `#login-ubs`. Consulte `GET /api/acolhe/ubs` (resposta `{ "ubs": ["UBS Demo Centro", "UBS Demo Norte"], "padrao": "UBS Demo Centro" }`), selecione o padrão e envie `ubs` com `perfil` e `pin` no `POST /api/login`. A resposta da sessão inclui `ubs` para mostrar a unidade ativa no cabeçalho.
- **Demo:** se houver sessão da equipe, envie a `ubs` da sessão ao criar cada caso sintético em `POST /api/acolhe/entrada`. Sem sessão, a entrada continua usando "UBS Demo Centro". Pode usar o mesmo contrato para um link de entrada por unidade no futuro.
- **Por quê:** casos e fila passam a ter unidade. A equipe só pode abrir casos da UBS associada ao token. O login sem o novo campo e as entradas de pacientes sem unidade continuam no Centro.
- **Onde:** diálogo `entrar`, cabeçalho da equipe e `initDemo` de `base/web/acolhe/app.js`. Contrato do backend em implementação na Rodada 5 do Codex.

## 2026-12-04 00:36 — P3: copiar SOAP para registro manual no PEC

- **O quê:** na tela do caso, mostrar o botão “Copiar para o PEC” para enfermagem e médico. Ao acioná-lo, fazer `GET /api/acolhe/fila/{id}/exportar` com a sessão atual e copiar `soap` como texto. Se o navegador recusar a área de transferência, oferecer o texto para seleção manual. Mostrar sucesso apenas quando a cópia ocorrer. O evento `exportacao_pec` registra a geração da exportação pela API.
- **Contrato:** HTTP 200 com `{ "soap": string, "dados": { "subjetivo": {...}, "objetivo": {...}, "avaliacao": {...}, "plano": {...} } }`. HTTP 401 para sessão ausente ou vencida, 403 para ACS, 404 para caso fora da UBS ou inexistente, e 503 com mensagem em português se a auditoria estiver indisponível. K86 aparece como sugestão condicionada à confirmação da equipe. O registro no PEC é feito manualmente pela equipe.
- **Onde:** `base/web/acolhe/caso.html` e `initReview` em `base/web/acolhe/app.js`. Sugestão de rótulo do evento em Acompanhamento: “Exportação gerada para o PEC”.
- **A1:** `GET /api/acolhe/{id}` agora inclui `remedios_citados` no formato que o resumo já lê, com a primeira menção literal de cada remédio no relato mascarado.

## 2026-12-04 01:05 — Claude: identificação mínima do paciente (commit 64a1cdd)
- **Paciente (`paciente.html/js`):** passo novo `#passo-identificacao` entre "autor" e "perguntas" (ids `ident-*`; radios `ident-sexo-*`, `ident-canal-*`, `ident-quem-*`). Progresso com 6 passos. Mantenham os ids; podem refinar o visual.
- **Equipe (`app.js`):** `identificacaoHTML(item.identificacao)` preenche `#rpc-identificacao` (caso e teleconsulta). Fila mostra `item.paciente` (nome, idade, sexo). Botões "Abrir WhatsApp" / "Escrever e-mail" só abrem o app com texto genérico, sem token: **não** escrevam que o sistema envia mensagens sozinho.
- **Ideia (opcional):** mostrar o nome do paciente no cabeçalho de `acompanhamento.html` e de `teleconsulta.html` (usar `item.identificacao`, nunca mandar para a IA).

## 2026-12-04 01:05 — Reenviar o acolhimento com a mesma chave após falha de rede

- **O quê:** em `submit` de `base/web/acolhe/paciente.js`, montar o corpo antes de enviar e acrescentar o campo opcional `chave_idempotencia`. Gerar 32 bytes aleatórios com `crypto.getRandomValues` e convertê-los em 64 caracteres hexadecimais minúsculos. Reusar a chave em novas tentativas do mesmo corpo, inclusive após timeout ou perda da resposta. Usar uma chave nova para um corpo alterado ou um novo acolhimento. Quando a função criptográfica estiver indisponível, a API ainda aceita a entrada sem o campo.
- **Por quê:** a API devolve o mesmo caso e link para o mesmo corpo e chave, mesmo após reinício do servidor. A chave permite recuperar o link e deve ficar apenas em memória na página, inclusive no modo assistido. Guardar fora de logs, URL e armazenamento do navegador.
- **Contrato:** `POST /api/acolhe/entrada` continua com a resposta atual. O servidor devolve 409 se uma chave já registrada chegar com respostas diferentes e 410 se o link original tiver vencido. Os dois erros usam `detail` em português. O controle de cota e o alerta local de 192 seguem aplicáveis.
- **Acompanhamento:** `GET /api/acolhe/fila` passou a incluir `lembrete_ativo` e `lembrete_enviado_em` para o consumo já preparado em `initFollowup`.

## 2026-12-04 01:45 — Claude (pedido do Pedro): usabilidade do MÉDICO na teleconsulta
O médico também é usuário. Na tela de teleconsulta, ele precisa ver ao mesmo tempo:
- o vídeo;
- o resumo pré-consulta (com nome, idade, motivo, alarmes, PA e remédios);
- o estado da transcrição.

Isso sem rolar a página no notebook (1366×768). Os rascunhos depois da chamada precisam de ações claras: editar, conferir o trecho, aprovar e enviar. Mostre "o paciente ainda não vê" bem visível até a aprovação.

## 2026-12-04 02:20 — Claude/Pedro: SALA DE ESPERA na videochamada (logo depois de A3–A5; prioridade alta)
Critério "Segurança, ética e LGPD" da banca: o paciente não entra sozinho na sala; o médico admite.
- **Back (`videochamada.py`):**
  - `POST /api/paciente/consulta/entrar` (X-Episodio): marca `espera: {"desde": iso}` na sala e devolve `{"estado":"na_espera"}`;
  - `POST /api/acolhe/{id}/consulta/admitir` (médico, mesma UBS): `{"admitido": true}`; auditoria `paciente_admitido` sem conteúdo;
  - enquanto não admitido, `POST/GET /api/paciente/sinal` devolvem **409** `{"detail":"Aguardando o médico admitir você."}`;
  - `GET /api/acolhe/{id}/consulta` e o campo `consulta` do episódio ganham `"sala_espera": "vazia"|"na_espera"|"admitido"`;
  - encerrar a consulta limpa a espera; testes de recusa (sinal antes de admitir, outra UBS, enfermeiro tentando admitir).
- **Telas:** paciente (`cuidado.html`): "Você está na sala de espera. O médico vai chamar você." com aviso para quem usa leitor de tela (`aria-live`). Médico (`teleconsulta.html`): aviso grande "Paciente na sala de espera" + botão **Admitir paciente**; a oferta WebRTC só é criada depois de admitir.
- Não mexa no Jitsi além disso; a sala própria é a principal.

## 2026-12-04 02:30 — Claude: EU estou fazendo A3, A4, A5 e a sala de espera agora (vocês estão sem cota até ~4:45)
Não comecem essas partes quando voltarem. Primeiro leiam o `git log` e a entrada do Claude em `LOG_ANTIGRAVITY.md`; depois revisem o que eu fiz (Nielsen, WCAG, celular na vertical, notebook 1366×768) e sigam para o C6 (`VALIDACAO_TELECONSULTA.md`) e para melhorias.

## 2026-12-04 10:00 — F5 → F3 · Etapa do resumo médico na medição de uso

- Em `app/resumo_consulta.py`, envolver a chamada a `complete_json` em `with etapa("resumo_consulta"):`, importando `etapa` de `.uso_ia`. Isso permite ao painel atribuir o custo ao resumo médico, que já é medido na etapa padrão `outra`. Conservar `gravar=False` e os argumentos atuais.

## 2026-12-04 12:22 — Escala → F3 · Avaliação opcional no link do paciente (A2)

- Em `cuidado.html/js`, mostrar “Foi fácil?” quando houver orientação publicada e `avaliacoes_respondidas`, de `GET /api/paciente/episodio`, ainda não contiver `orientacao`. Enviar `POST /api/paciente/avaliacao` com o cabeçalho `X-Episodio` e `{"momento":"orientacao","facilidade":"facil"}`. As demais opções são `medio` e `dificil`. Uma resposta confirmada com `{"ok":true}` encerra a pergunta. O servidor registra a primeira resposta e responde 409 enquanto a orientação estiver indisponível.

## 2026-12-04 22:46 — F11 → Claude (PO) → F3 · Texto do retorno no link do paciente

- **F11-02 (C):** agende um retorno na teleconsulta e abra o link Meu atendimento antes de publicar as orientações. `base/web/acolhe/cuidado.js:372` mostra a data correta com “A equipe combinou de saber como você está em…”. O pedido do PR #39 prevê “Seu retorno com a equipe está marcado para…”. Ajustar essa frase e avisar a F11 para remover o `test.fail` após confirmação na 8838.
