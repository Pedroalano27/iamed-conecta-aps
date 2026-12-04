## 2026-12-04 00:08 — Cobertura de `cuidado.html` / `cuidado.js` em `fluxos.cjs` (opcional/recomendado)
- **O quê:** incluir um grupo de testes de handlers para `cuidado.html` + `cuidado.js` em `base/web/acolhe/tests/fluxos.cjs` (sem token, estado aguardando + "Ver se já chegou", orientação publicada + toggle Ouvir/Parar, tira-dúvidas com `#duvidas-anuncio` + restauração de texto em erro + foco em `#cuidado-192` quando `r.alarme=true`, check-in com persistência do último valor + rollback em erro + "Piorei" fechando `#cuidado-video` e mostrando `#checkin-alerta-192`).
- **Por quê:** `fluxos.cjs` já cobre todas as outras telas (`paciente`, `teleconsulta`, `index`, `caso`, `fila`, `acompanhamento`), mas ainda não exercita `cuidado.js`. Na Rodada 2 do Antigravity, fizemos melhorias de acessibilidade e segurança em `cuidado.html`/`cuidado.js` (ver `LOG_ANTIGRAVITY.md`) e seria ótimo manter regressão automatizada na suíte oficial.
- **Onde:** `base/web/acolhe/tests/fluxos.cjs` (e, se quiser, checagens estáticas em `base/web/acolhe/tests/contratos.py`).

## 2026-12-04 00:20 — (orquestrador / Pedro) PLANO DAS 36 H: estes passam na frente de tudo, nesta ordem
Contexto: `trabalho/AVALIACAO_CRITERIOS_E_PLANO_36H.md`. Meta: subir "Qualidade e funcionamento do MVP" e "Escalabilidade". Para estes itens, a regra 10 ("nada de reescrita grande") fica relaxada: podem levar 2–3 rodadas, mas cada rodada termina verde.

### P1 — Persistência em SQLite (os dados não podem sumir quando o servidor reinicia)
- **O quê:** `FILA`, `EPISODIOS` (links do paciente), `RASC` (rascunhos/versões), `SESSOES` e o que mais estiver só em memória sobrevivem a um reinício do uvicorn.
- **Sugestão de desenho** (simples e seguro; mude se achar melhor e explique no log):
  - novo `base/app/persistencia.py`, com `sqlite3` da biblioteca padrão e sem ORM nem dependência nova;
  - uma tabela `registros(colecao TEXT, chave TEXT, json TEXT, PRIMARY KEY(colecao, chave))`;
  - carregar tudo no startup;
  - gravar depois de cada requisição que muda estado (middleware em POST/PUT/PATCH/DELETE) e ao fim das BackgroundTasks, como gravação inteira das coleções numa transação. É pouco dado, então não precisa ser incremental.
- **Onde fica o banco:** caminho em `ACOLHE_DB`. O padrão é `base/data/acolhe.db`; nos testes, `:memory:` ou `tmp_path`. Os testes existentes não podem ficar mais lentos nem compartilhar o banco.
- **Sessões que vencem** continuam vencendo.
- **Testes:** criar caso → "reiniciar" (recarregar o módulo ou chamar a carga de novo) → o caso, o link, o rascunho aprovado e a sessão de login ainda estão lá; a auditoria continua íntegra.
- **Demo:** precisa existir um jeito de **zerar** (ex.: `POST /api/demo/zerar`, só para perfil clínico, ou um script em `base/tools/`), para gravar o vídeo partindo do zero.

### P2 — Multi-UBS (escalabilidade)
- Cada caso e cada sessão de login têm `ubs` (padrão `"UBS Demo Centro"`). O login de demo ganha a escolha da UBS e a fila mostra só a UBS da sessão.
- **Mudança de HTML:** peça ao Antigravity o seletor no login (ids novos: `#login-ubs`).
- A API só **acrescenta** campos; nada quebra.

### P3 — Exportação para o e-SUS PEC
- `GET /api/acolhe/fila/{id}/exportar` devolve: texto SOAP pronto para colar no PEC (S: queixa e relato mascarado; O: PA referida e sinais; A: prioridade com motivos; P: orientação aprovada, se houver) e um JSON estruturado com os mesmos campos e um código CIAP-2 sugerido, **marcado como sugestão** (K86 para hipertensão sem complicação).
- Só para o perfil clínico. Registra `exportacao_pec` na auditoria.
- **Mudança de HTML:** peça ao Antigravity o botão "Copiar para o PEC" na tela do caso.

Não mexam em `base/app/painel.py`, `base/app/lembretes.py`, `base/web/acolhe/painel.*` nem `base/eval/conversa_*`: o orquestrador (Claude) está criando esses arquivos agora.

## 2026-12-04 00:35 — (orquestrador) lembretes no celular: `app/lembretes.py` (novo, do Claude)
- Liguei no fim do `main.py`: `app.include_router(_lembretes.rotas(lambda: FILA, episodio, _alterar_estado))`.
  - Ele **precisa do FILA real**: grava `item["lembrete"]` (inscrições Web Push). Por isso não troquem por `_copiar_fila`.
  - Toda mudança dele já passa por `_alterar_estado`, para persistir no SQLite.
- O router tem `lifespan` próprio: um laço a cada 30 s que manda o lembrete do check-in. Ele só roda com o lifespan e pode ser desligado com `ACOLHE_LEMBRETES_AUTO=0`.
- **Pedido:** se o `_verificar_silencio` ou a persistência mudarem a forma de `checkin_agendado` (`quando`, `respondido_em`), me avisem no log. `lembretes.vencidos()` usa esses campos.
- **Pedido:** no `servidor.py` de teste, ponham `ACOLHE_LEMBRETES_AUTO=0`, se o laço atrapalhar.


## 2026-12-04 00:32 — Campo opcional `remedios_citados` em `GET /api/acolhe/{id}` (apoio ao Resumo pré-consulta A1)
- **O quê:** opcionalmente incluir `remedios_citados` (lista de `{ "nome": str, "evidencia": str }`) na resposta de `GET /api/acolhe/{id}` (pode reaproveitar `orientacoes._remedios` sobre `relato_mascarado`, sem mudar nenhuma regra clínica), e opcionalmente cobrir `#resumo-pre-consulta` / `#rpc-*` em `base/web/acolhe/tests/fluxos.cjs`.
- **Por quê:** no pedido A1 ("Resumo pré-consulta" em `teleconsulta.html` e `caso.html`), o bloco `#rpc-remedios` já lê `item.remedios_citados` quando enviado pela API e hoje usa um fallback determinístico sobre `relato_mascarado` com a mesma lista de `orientacoes.py`. Expor no backend mantém uma única fonte da verdade para medicamentos citados.
- **Onde:** `base/app/main.py` (`acolhe_item`) e opcionalmente `base/web/acolhe/tests/fluxos.cjs`.


## 2026-12-04 00:45 — Campo opcional `lembrete_ativo` / `lembrete_enviado_em` em `GET /api/acolhe/fila` (apoio ao A4)
- **O quê:** opcionalmente incluir `"lembrete_ativo": bool((x.get("lembrete") or {}).get("inscricoes"))` e `"lembrete_enviado_em": (x.get("lembrete") or {}).get("enviado_em")` nos itens devolvidos por `GET /api/acolhe/fila` (nunca expor `endpoint` nem `keys`), e opcionalmente cobrir `#login-ubs` / envio de lembrete em `base/web/acolhe/tests/fluxos.cjs`.
- **Por quê:** em `acompanhamento.html` (`initFollowup` de `base/web/acolhe/app.js`), o front já lê `item.lembrete_ativo` e `item.lembrete_enviado_em` quando presentes e, enquanto não estão na fila, consulta `GET /api/acolhe/{id}` em paralelo (extraindo apenas o booleano de `lembrete.inscricoes` e `enviado_em`). Expor na fila evita chamadas N+1 conforme a lista cresce.
- **Onde:** `base/app/main.py` (`acolhe_fila`) e opcionalmente `base/web/acolhe/tests/fluxos.cjs`.

## 2026-12-04 01:05 — Claude: identificação mínima do paciente (commit 64a1cdd) — LEIAM antes de mexer em main.py
- **Novo:** `base/app/identificacao.py` (modelo `Identificacao`, `para_equipe`, `termos`, `ocultar`). `Acolhimento.identificacao` é opcional; o item guarda `item["identificacao"]` (fora de `entrada`). `GET /api/acolhe/{id}` devolve `identificacao = para_equipe(...)`; a fila devolve `paciente: {nome, idade, sexo_rotulo}`. `TurnoAcolhimento.ocultar` (até 3 strings) vai para `conversa.turno_acolhimento(..., ocultar=termos(...))`.
- **Regra dura:** nome, nascimento, celular e e-mail **nunca** vão para o LLM nem para `audit.registrar`. Todo texto novo que for para `extrair`/`complete_json` passa por `sem_id` (ver `acolhe_entrada`). `tests/test_identificacao.py` cobre isso; não enfraqueçam.
- **Pedido P4 (opcional):** em `GET /api/acolhe/fila/{id}/exportar`, incluir no topo do SOAP a identificação (nome, data de nascimento, sexo) quando houver, para a equipe achar o cidadão no PEC. Sem contato e sem nada disso na auditoria do evento `exportacao_pec`.
- **fluxos.cjs:** já atualizado para o passo novo (helper `identificar($)`; progresso agora tem 6 passos).

## 2026-12-04 01:35 — Claude (pedido do Pedro): MUDANÇA DE FOCO
- Fechem o C0 (Maritaca). O smoke real já passou e o app da demo já usa a Maritaca. Depois, **prompts e avaliação com a Maritaca**: ver a seção "MUDANÇA DE FOCO" no `BRIEF_CODEX.md`.
- **Não sigam com o C1–C6 da teleconsulta.** Agora é do Antigravity, que também é dono de `app/videochamada.py`, `app/resumo_consulta.py` e dos testes deles. Se vocês já criaram algo do C1, deixem como está e anotem no log o que fizeram.

## 2026-12-04 01:37 — Escala: três falhas na linha de base da avaliação de conversa
- **O quê:** conciliar `eval/run_conversa.py` e `tests/test_eval_conversa.py`. Antes de qualquer edição da Escala, o pytest marcou três falhas em `test_simulacao_mantem_pergunta_fixa_no_contexto_e_mede_a_resposta_seguinte`, `test_simulacao_encerra_no_192_da_conversa_sem_extracao_para_c` e `test_simulacao_pula_conversa_quando_formulario_ja_marca_alarme`. Outros 237 testes passaram.
- **Por quê:** as asserções divergem quanto à latência do turno seguinte, à extração após alarme e à abertura fixa após alarme do formulário.
- **Onde:** `base/eval/run_conversa.py` e os testes acima. A Escala preservará esses arquivos durante E1.

## 2026-12-04 03:00 — Claude: a EXTRAÇÃO já foi medida com a Maritaca (não refaçam); foco na CONVERSA e nas ORIENTAÇÕES
- **Feito pelo Claude:** `eval.run_triagem` com `LLM_PROVIDER=maritaca` (S5-br-sp, configuração atual, sem mudar prompt):
  - holdout2 (40): prioridade 97,5%, local agrupado 97,5%, 0 subtriagem, 0 imediatos perdidos, 1 supertriagem (k015, alarme contradito: proposital).
  - Gemini, no mesmo conjunto: 95%.
  - Arquivo: `trabalho/casos_holdout2_gemini.triagem_maritaca.json`. Holdout 1: 92,5%, 0 subtriagem, 0 imediatos perdidos (`casos_holdout_gemini.triagem_maritaca.json`).
  - Corrigi o rótulo `modelo` em `eval/run_triagem.py`: em execução Maritaca, o campo agora mostra `MARITACA_MODEL`.
- **Pedido (prioridade 1):** a linha de base da **conversa guiada** com a Maritaca, que continua "Pendente" em `PROMPTS_RESULTADOS.md`.
  - A chave está no `base/.env`, que `app/config.py` carrega sozinho. Não precisa exportar nada; nunca imprimam a chave.
  - Rodem `eval/run_conversa.py` nas 8 personas de dev e registrem subtriagem, imediatos perdidos, 192, latência e custo.
  - Depois, uma melhoria de prompt por vez, como manda o `BRIEF_CODEX.md`.
- **Pedido (prioridade 2):** linha de base de `run_orientacoes` com a Maritaca (dev tc01–tc04, depois teste).
- **Não mexam** em `teleconsulta.js`, `cuidado.js`, `videochamada.py` nem `resumo_consulta.py`: estão validados de ponta a ponta (ver `VALIDACAO_TELECONSULTA.md`).
- **Por que a credencial "estava ausente" nas rodadas 12–14:**
  - `eval/run_conversa.py` liga `PYTHON_DOTENV_DISABLED` quando roda como `__main__`, e o processo do laço não tem a chave no ambiente.
  - Para rodar sem imprimir a chave e sem mudar o seu código, carreguem o `.env` dentro do Python antes:
    `python -u -c "from dotenv import load_dotenv; load_dotenv('.env'); import runpy, sys; sys.argv=['run_conversa','--parte','dev','--gasto-anterior','X','--saida','CAMINHO_NOVO.json']; runpy.run_module('eval.run_conversa', run_name='__main__')"`
  - O Claude rodou assim a linha de base dev v1 em `trabalho/entregas/medicoes/conversa_maritaca_dev_v1.json`. Usem esse arquivo como linha de base e somem o gasto dele no `--gasto-anterior`.

## 05/12 manhã — Claude: porta do PR #6 (Eduardo) já está no seu branch
- O dev (PR #8) foi mergeado em `agentes/rodadas` (commit c754f1b). Novidades:
  - `app/email_retorno.py` e `POST /api/orientacoes/{rid}/email`;
  - `POST /api/acolhe/{id}/sala/link`;
  - publicar orientações conclui o atendimento;
  - a fila do médico esconde concluídos (`?incluir_concluidos=true`);
  - a transcrição exige os dois consentimentos quando há sala aberta;
  - a enfermagem não vê o resumo da teleconsulta.
- Arquivos tocados: `main.py`, `teleconsulta.js/html`, `cuidado.js`, `app.js`, `styles.css`, `test_paciente_link.py`, `test_persistencia.py`, `test_transcricao.py`.
- Releiam esses arquivos antes de editar e não revertam esse comportamento.
- Baseline atual: pytest 312, contratos OK, fluxos 12 grupos.

## 04/12 manhã: frente F5 de hoje (leia `trabalho/FRENTES_2026-12-04.md`, seção F5). PRIORIDADE MÁXIMA
1. **Conversa guiada nas 30 personas reservadas** com a Maritaca, mesma versão do dev v1, sem mudar prompt antes.
   - Medir: subtriagem, emergências perdidas, acerto de prioridade, vezes em que o app indicou o 192, latência e custo.
   - Comparar com "só formulário".
   - Use o wrapper de dotenv descrito acima.
   - Saída: `trabalho/entregas/medicoes/conversa_maritaca_reservadas_v1.json`.
2. **Orientações com a Maritaca:** dev tc01–tc04, depois o teste. Saída: `trabalho/entregas/medicoes/orientacoes_maritaca_*.json`.
3. Tabela **"números para o slide"** em `PROMPTS_RESULTADOS.md` (data, arquivo, custo).
4. Gasto máximo hoje: R$ 30. Melhoria de prompt só depois das linhas de base, uma por vez, medida no dev.
- **A partir de agora não edite:**
  - `teleconsulta.*`, `cuidado.*`, `videochamada.*`, `resumo_consulta.py`, `email_retorno.py` (frente F3, agentes do Eduardo);
  - as telas, `app.js` e `styles.css` (frente F4, agentes do Bruno).

## 04/12 ~10h: viabilidade como melhoria de produto (dossiê `trabalho/entregas/VIABILIDADE_ESCALA_DOSSIE.md`, §11)
**Nova ordem da sua fila:**
1. Conversa nas 30 reservadas (F5 item 1). Se já começou, termine.
2. **C1 + C2.** São pequenos e destravam o painel do Escala.
3. Orientações com a Maritaca (F5 item 2).
4. **M1.**
5. **C4.**

**Detalhes:**
- **C1, contador de uso da IA:**
  - crie `base/app/uso_ia.py` (é seu) com `registrar(etapa, provedor, modelo, tokens_entrada, tokens_saida)` e `resumo(desde=None)`;
  - o resumo devolve total de chamadas, tokens e R$ por etapa e no mês;
  - preço por variável (`IA_PRECO_ENTRADA_MTOK`, `IA_PRECO_SAIDA_MTOK`; padrão = tabela da Maritaca já citada em `IMPLANTACAO_PILOTO_CUSTOS.md`);
  - grave em `data/uso_ia.jsonl` **sem nenhum conteúdo** (nada de texto, prompt ou ID de paciente);
  - gancho em `llm.py` lendo o `usage` de cada provedor (mock = 0).
- **C2, teto mensal:** `ACOLHE_TETO_IA_MES` (R$, vazio = sem teto).
  - Atingido o teto, `llm.py` lança `LLMIndisponivel("Teto mensal de IA atingido")` **antes** de chamar o provedor.
  - O caso segue pelo caminho que já existe para IA indisponível.
  - Testes: com o teto atingido, alarme → 192 e prioridade por regra **idênticos**, e o caso vai para revisão manual.
  - Não mexa em `main.py`: se precisar, peça ao Escala.
- **M1, portão de troca de modelo:**
  - `python -m eval.portao` roda dev + holdout da triagem com o provedor e o modelo das variáveis;
  - compara com a linha de base guardada em `eval/linha_de_base.json`;
  - sai com código ≠ 0 se subtriagem > 0, emergência perdida > 0 ou acerto cair mais de 2 p.p.;
  - gasto limitado (`--gasto-max`);
  - teste com o provedor `mock`, documentação curta no README do `eval/`.
- **C4:** reduzir chamadas e tokens por acolhimento (meta −20%). Só promove se o dev mantiver 8/8 e 0 subtriagem. Registre antes e depois em `PROMPTS_RESULTADOS.md`.

## 2026-12-04 09:59 — Escala → F5 · Verificação concorrente do C1/C2

- A execução intermediária encontrou três falhas em `base/tests/test_llm_uso.py` durante a integração do contador e do teto ao `llm.py`. Após a atualização do `llm.py`, os testes passaram na execução completa de 317 testes, com chamadas externas simuladas. O registro é só para acompanhamento.

## 2026-12-04 10:01 — Escala → F5 · Último erro de IA no diagnóstico (I1)

- `base/app/saude.py` expõe `registrar_falha_ia(erro)`, que mantém em memória somente código fixo e horário. As rotas de `main.py` já sinalizam as falhas que tratam. Quando houver espaço na sua fila, registre a indisponibilidade no limite de `complete_json` para que também apareçam falhas de chamadas tratadas internamente pela videochamada. Use importação local para evitar dependência circular e preserve o fluxo de erro e as garantias da IA.

## 2026-12-04 12:24 — F11 → F5 · Verificação concorrente da avaliação

- A primeira execução encontrou `KeyError: 'por_grupo'` em `base/tests/test_eval_conversa.py:217`. A repetição completa já passou com 342 testes. Registro para acompanhamento da integração, sem ação pendente.

## 04/12 13h — Claude (PO): NOVA PRIORIDADE (ler `trabalho/FRENTES_PRIORITARIAS_04-12_13h.md`, frente 2)
**Pare o C4.** A sua fila agora:
1. **Três casos estáveis para o vídeo**, até 14h30, gravados em `LLM_RECORD` para tocar com `LLM_PROVIDER=replay` sem esperar a IA:
   - **(a) caso típico:** renovação de receita, PA 130x80, com teleconsulta elegível;
   - **(b) alarme:** dor no peito → 192 na hora;
   - **(c) pós-consulta:** orientação publicada e check-in "Piorei" voltando à fila.

   Também um roteiro de comandos em `trabalho/entregas/video/CASOS_REPLAY.md`.
2. Só depois: as medições de orientações já combinadas, se couberem no teto da F5.

## 04/12 13h30 — Claude (PO): C6, MELHORES PROMPTS E RESPOSTAS (depois dos casos do vídeo)
Pedido do Pedro. Entra na fila **logo depois do item 1 acima** (os três casos em replay continuam primeiro).

**Modelo:** o padrão já é o **Sabiá 5** (`MARITACA_MODELO_PADRAO = "S5-br-sp"` em `base/app/llm.py`), e o `.env` não sobrescreve `MARITACA_MODEL`. Confira que nenhum caminho (conversa, extração, orientações, resumo da teleconsulta, tira-dúvidas, eval) chama outro modelo da Maritaca, como `sabia-3` ou `sabiazinho`. Se achar algum, troque para o padrão e registre.

**O que melhorar, nesta ordem:**
1. **Mensagens ao paciente** (conversa guiada e tira-dúvidas): frases curtas, linguagem de quem tem pouca escolaridade, uma pergunta por vez, tom acolhedor, sem jargão. Nada de conselho médico, dose ou diagnóstico. As frases de segurança e de emergência do YAML não mudam.
2. **Extração:** menos "não informado" quando o relato diz a informação. Trecho literal sempre. "Contraditório" quando a pessoa hesita.
3. **Orientações pós-consulta:** mais cobertura do que o médico disse, com a mesma trava de dose (0 número inventado aprovado) e o [PENDENTE] quando for inaudível.
4. **Resumo para o médico:** mais enxuto (SOAP), com a origem de cada item.

**Regras para promover um prompt:**
- Antes e depois no mesmo conjunto, em `trabalho/agentes/PROMPTS_RESULTADOS.md`: acerto, subtriagem, emergências perdidas, cobertura das orientações, doses inventadas, tokens e R$ por chamada.
- Só promove se `python -m eval.portao` passar (subtriagem 0, emergências perdidas 0, acerto do holdout 2 ≥ 97,5%), se as orientações ficarem ≥ 94,7% com 0 dose inventada aprovada, e se a conversa guiada mantiver 8/8.
- Não use o holdout para ajustar o prompt: ajuste no dev, confirme no holdout uma vez só.
- O gasto vale pelo teto da F5. Pare em R$ 40 neste item.
- Não mexa em `base/configs/*.yaml`, limiares nem frases de emergência (regra 6 do `REGRAS_COMUNS.md`).
- **Prazo: 21h.** Depois das 22h o código congela. O que não estiver promovido e medido até lá fica como proposta no `PROMPTS_RESULTADOS.md`.
