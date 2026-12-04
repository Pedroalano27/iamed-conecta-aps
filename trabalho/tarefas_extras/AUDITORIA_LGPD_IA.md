# Auditoria contínua de LGPD e decisões da IA (AcolheAPS — 04/12/2026)

**Branch:** `auditoria/lgpd-ia-eduardo` (baseada em `origin/dev` `8cc03e3`)  
**Escopo:** roteiro de 12 itens em `trabalho/tarefas_extras/TAREFA_EDUARDO_AUDITORIA_LGPD_IA.md`, sob as invariantes de `trabalho/tarefas_extras/MATERIAL_CANONICO.md`.  
**Nota de linha de base:** antes de qualquer edição nossa, `pytest` em `dev` (`8cc03e3`) apresentava 341 passed e 1 falha pré-existente em `tests/test_eval_conversa.py::test_cli_distingue_consumo_do_acolhimento_das_chamadas_de_avaliacao` (`KeyError: 'por_grupo'`, fora do escopo desta auditoria); `contratos.py` (5/5) e `fluxos.cjs` (12/12) estavam verdes.

## Tabela de achados

| # | Item | Achado | Classe | Arquivo:linha | Status |
|---|---|---|---|---|---|
| 1.1 | 1 (LLM/PII) | `POST /api/acolhe/{item_id}/orientacoes` enviava `segmentos` e `notas_medico` ao `RASC.preparar()` sem aplicar `_ident.ocultar(..., _ident.termos(item.get("identificacao")))`, permitindo vazamento de nome/contato declarados ao LLM quando o NER está desligado ou falha em detectar o nome. | **A** | `base/app/main.py:855-874` | Corrigido (`95d76a7`) |
| 1.2 | 1 (LLM/PII) | Data de nascimento (`nascimento`) declarada na identificação não era extraída por `identificacao.termos()` nem ocultada por `identificacao.ocultar()`, e `pii.py` não possuía regex contextual para data de nascimento. | **A** | `base/app/identificacao.py:126-189`, `base/app/pii.py:15-22` | Corrigido (`6eda110`) |
| 1.3 | 1 (LLM/PII) | `pii.py` não possuía camada regex de fallback para endereços residenciais (`Rua`, `Av.`, `Qd.`, `Lt.`) quando o NER está desligado/falha, e a regex `TELEFONE` deixava escapar prefixo `+55` e formato com espaço após o `9` (`(62) 9 9123-4567`). | **A** | `base/app/pii.py:15-22` | Corrigido (`6eda110`) |
| 2.1 | 2 (Logs/Auditoria) | `POST /api/acolhe/{id}/reclassificar` e `checkin/agendar` não aplicavam `_ident.ocultar()` antes de `mascarar(..., uso_local=True)`, permitindo que nome/data de nascimento declarados do paciente fossem gravados em claro em `audit.jsonl` na justificativa. | **A** | `base/app/main.py:570-576, 655-660` | Corrigido (`de3d37a`) |
| 2.2 | 2 (Logs/Auditoria) | `audit.jsonl` grava o texto livre (mascarado) de `justificativa` no evento `reclassificacao` (comportamento explicitamente testado em `tests/test_fluxo_equipe.py:55`), enquanto `MATERIAL_CANONICO.md` §3.2 prevê auditoria sem conteúdo clínico. | **B** | `base/app/main.py:677` | Proposto no PR (muda contrato testado; aguarda decisão do PO) |
| 2.3 | 2 (Uso de IA) | `resumo_consulta.gerar()` chamava `complete_json` sem `with etapa("resumo_consulta"):`, registrando o consumo de tokens em `uso_ia.jsonl` sob `"outra"`. | **B** | `base/app/resumo_consulta.py:152` | Corrigido (`de3d37a`) |
| 3.1 | 3 (Retenção/Descarte) | `POST /api/orientacoes/{rid}/descartar-trechos` limpava `evidencia`/`trecho` no rascunho `RASC`, mas mantinha intactos `item["consulta"]["segmentos"]` (transcrição integral da chamada WebRTC) e as evidências em `item["consulta"]["resumo_medico"]`. | **A** | `base/app/main.py:1169-1182` | Corrigido (`de3d37a`) |
| 3.2 | 3 (Retenção/Descarte) | Verificado: áudio descartado após ASR (`del audio`, só memória); link do paciente expira em 7 dias (`VALIDADE_LINK`); rota `POST /api/demo/zerar` não existe no app. | OK | `base/app/main.py:170, 941`, `base/app/videochamada.py` | Verificado sem falha |
| 4.1 | 4 (Acesso) | `POST /api/login` não tinha limite de tentativas de PIN incorreto (força bruta ilimitada contra o PIN de 4 dígitos). | **A** | `base/app/sessao.py:36-40`, `base/app/main.py:141-147` | Corrigido (`c162902`) |
| 4.2 | 4 (Acesso) | Verificado: todas as rotas de equipe exigem sessão; multi-UBS isola casos ignorando `?ubs=` na query; token do paciente só abre o próprio atendimento. | OK | `base/app/main.py:184-205, 592-648, 1276-1326` | Verificado sem falha (teste adicionado) |
| 5.1 | 5 (Consentimento) | `POST /api/acolhe/entrada` com `pedido_humano=True` ("Prefiro que a equipe me ligue") ainda enviava `relato` não vazio à IA (`extrair`) tanto no fluxo síncrono quanto em `_completar_relato`. | **A** | `base/app/main.py:354-366, 473` | Corrigido (`c162902`) |
| 6.1 | 6 (Exportações) | Verificado: SOAP (`pec.py`) e FHIR (`fhir.py`) exportam apenas dados mínimos; e-mail (`email_retorno.py`) não tem dado sensível no assunto nem no corpo (só link `#token`); Web Push (`lembretes.py`) envia payload vazio (`Content-Length: 0`) com allowlist de hosts. | OK | `base/app/pec.py`, `base/app/fhir.py`, `base/app/email_retorno.py`, `base/app/lembretes.py` | Verificado sem falha |
| 7.1 | 7 (Front-end) | Página de teste `base/web/acolhe/jitsi-teste.html` continua exposta publicamente sem login em `/static/acolhe/jitsi-teste.html` (já listada em `ESTADO_MVP_2026-12-03.md:113`). Demais checagens OK: zero PII em `localStorage`/URL/console; cabeçalhos `nosniff`, `SAMEORIGIN`, `no-referrer`, `no-store` ativos; sem CORS permissivo. | **B** | `base/web/acolhe/jitsi-teste.html`, `base/app/main.py:117-127` | Proposto no PR (remoção de arquivo estático aguarda OK do PO) |
| 8.1 | 8 (Decisão da IA) | Verificado: nenhuma decisão clínica (prioridade, local, 192 ou dose) nasce da IA; extração só devolve `{valor, evidencia, status}`, conversa só dispara pergunta fixa (`confirmar`) e passa por filtro `PROIBIDO`, e orientações/resumo exigem revisão humana. | OK | `base/app/triagem.py`, `base/app/conversa.py`, `base/app/orientacoes.py` | Verificado sem falha |
| 9.1 | 9 (Prioridade só sobe) | Verificado: `triagem.decidir()` só sobe a partir de `programado`; `contraditorio` e `nao_informado` nunca baixam; reclassificar para baixo exige enfermeiro/médico + justificativa ≥ 10 chars auditada; check-in "Piorei" reabre como no mínimo `prioritario` e fecha a sala de vídeo. | OK | `base/app/triagem.py:73-152, 241-250`, `base/app/main.py:694-716` | Verificado sem falha |
| 10.1 | 10 (Evidência literal) | `extract._verifica()` usava apenas `fuzz.partial_ratio >= 88`, aceitando números trocados (ex.: `180` no lugar de `108`) como evidência literal verificada. | **A** | `base/app/extract.py:81-90` | Corrigido (volta 5) |
| 10.2 | 10 (Evidência literal) | `extract.extrair()` aceitava `valor="presente"` quando o modelo recortava uma frase diretamente negada (ex.: `"tenho dor no peito"` dentro de `"não tenho dor no peito"`, score 100) ou citava a frase negada como presente. | **A** | `base/app/extract.py:125-129` | Corrigido (volta 5) |
| 11.1 | 11 (Orientações) | Verificado: número/remédio sem fonte na fala citada ou notas bloqueia (`_numeros_inventados`, `_remedios`); `[PENDENTE` bloqueia `aprovar()`; paciente só vê `orientacao_enviada` após publicação; fala de paciente/incerto nunca vira orientação (`FALANTE_PROFISSIONAL`). | OK | `base/app/orientacoes.py:154-236, 300-340`, `base/app/main.py:1127-1140` | Verificado sem falha |
| 12.1 | 12 (Falha da IA) | Verificado: timeout, JSON inválido e teto mensal de gasto (`ACOLHE_TETO_IA_MES`) levantam `LLMIndisponivel`, subindo o caso para `prioritario` com tarefa de leitura manual (nunca cai para `programado`). | OK | `base/app/llm.py:46-67`, `base/app/main.py:363-377`, `base/app/triagem.py:148-150` | Verificado sem falha (teste adicionado) |

## Registro por volta

### Volta 1 — 2026-12-04 14:02 (Item 1: O que vai ao LLM)
- **Achado 1.1 (Classe A):** `orient_gerar` em `base/app/main.py:855-874` não aplicava `_ident.ocultar` com os dados declarados do paciente (`item.get("identificacao")`) sobre `segmentos` e `notas_medico` antes de chamar `RASC.preparar(...)`, diferentemente do que `videochamada.py:595-599` já fazia.
- **Correção:** aplicado `_ident.ocultar(..., _ident.termos(item.get("identificacao")))` em cada segmento e nas notas do médico antes de chamar `RASC.preparar`.
- **Teste:** adicionado `test_orientacoes_oculta_identificacao_declarada_antes_do_llm` em `base/tests/test_auditoria_lgpd_ia.py` (falhou antes da correção comprovando vazamento de nome sintético; passou após a correção).
- **Suíte:** `test_auditoria_lgpd_ia.py` 1 passed · `contratos.py` 5/5 OK · `fluxos.cjs` 12/12 grupos OK.

### Volta 2 — 2026-12-04 14:05 (Item 1: Data de nascimento, endereço e telefone antes do LLM)
- **Achados 1.2 e 1.3 (Classe A):** `identificacao.termos()`/`ocultar()` não incluíam a data de nascimento declarada; `pii.py` não tinha regex contextual para data de nascimento nem fallback para endereços residenciais (`Rua`/`Av.`/`Qd.`/`Lt.`), e `TELEFONE` deixava escapar `+55` e espaço após o `9`.
- **Correção:** adicionado mascaramento de `nascimento` em `base/app/identificacao.py` (`[DATA_NASCIMENTO]`) e padrões de `DATA_NASCIMENTO`, `ENDERECO` e melhoria em `TELEFONE` em `base/app/pii.py` (preservando dados clínicos como PA, doses e datas de consulta).
- **Testes:** adicionados `test_ocultar_identificacao_mascara_data_de_nascimento_declarada`, `test_pii_mascara_nascimento_contextual_endereco_e_telefone_variacoes` e `test_todos_fluxos_llm_bloqueiam_pii_sintetico_completo` (cobrindo extração, conversa, orientações, resumo da teleconsulta e tira-dúvidas).
- **Suíte:** 64 passed (incluindo `test_pii.py` e `test_demo_replay.py`) · `contratos.py` 5/5 OK · `fluxos.cjs` 12/12 grupos OK.

### Volta 3 — 2026-12-04 14:08 (Itens 2 e 3: Logs, auditoria, retenção e descarte)
- **Achados 2.1 (A), 2.3 (B) e 3.1 (A):**
  - `acolhe_reclassificar` e `checkin_agendar` não ocultavam nome/nascimento declarados antes de gravar `justificativa`/`nota` (vazava nome para `audit.jsonl`).
  - `resumo_consulta.gerar` não envolvia `complete_json` em `etapa("resumo_consulta")` para `uso_ia.jsonl`.
  - `POST /api/orientacoes/{rid}/descartar-trechos` não descartava `item["consulta"]["segmentos"]` nem as evidências em `resumo_medico`.
- **Proposto (2.2 — Classe B):** texto livre mascarado de `justificativa` ainda é gravado em `audit.jsonl` (testado por `tests/test_fluxo_equipe.py:55`); registrado no PR para decisão do PO.
- **Testes:** adicionados 3 testes de regressão em `base/tests/test_auditoria_lgpd_ia.py` (todos falharam antes e passaram após); `46 passed` · `contratos.py` 5/5 OK · `fluxos.cjs` 12/12 grupos OK.

### Volta 4 — 2026-12-04 14:12 (Itens 4, 5, 6 e 7: Acesso, consentimento, exportações e front-end)
- **Achados 4.1 (A) e 5.1 (A):**
  - `POST /api/login` não limitava tentativas de PIN incorreto: adicionado bloqueio por IP em `base/app/sessao.py` (5 falhas em 5 min → HTTP 429 com `Retry-After`; login válido limpa contador).
  - `POST /api/acolhe/entrada` com `pedido_humano=True` ainda enviava `relato` não vazio à IA: bloqueado no servidor em `_ler_relato` e `acolhe_entrada` (mantendo o relato mascarado localmente para a equipe).
- **Verificações OK:** multi-UBS (inclusive forçando `?ubs=`), SOAP/FHIR/e-mail/Web Push, `localStorage`/URL/console, cabeçalhos de segurança e ausência de CORS permissivo.
- **Proposto (7.1 — Classe B):** remoção de `base/web/acolhe/jitsi-teste.html` (exposta sem login) antes da entrega.
- **Testes:** 3 novos testes em `base/tests/test_auditoria_lgpd_ia.py`; `54 passed` · `contratos.py` 5/5 OK · `fluxos.cjs` 12/12 grupos OK.

### Volta 5 — 2026-12-04 14:15 (Itens 8 a 12: Decisões da IA, prioridade, evidência literal, orientações e falha da IA)
- **Achados 10.1 (A) e 10.2 (A):**
  - `extract._verifica()` agora exige que todos os números presentes na evidência citada existam literalmente no texto de origem (impede trocas como `180` ↔ `108` passarem por `partial_ratio >= 88`).
  - `extract.extrair()` agora bloqueia como `sem_evidencia` quando o modelo marca `presente` recortando ou citando uma frase diretamente negada (ex.: `"não tenho dor no peito"` → `"tenho dor no peito"`), preservando o campo `sem_remedio` e deixando `triagem.decidir()` tratar como dúvida para revisão humana.
- **Verificações OK:** Itens 8 (nenhuma decisão clínica nasce da IA), 9 (prioridade só sobe; "Piorei" reabre como prioritário), 11 (orientações com bloqueio de dose/número/paciente/`[PENDENTE]` e publicação explícita) e 12 (teto de gasto / timeout / JSON inválido levam a revisão manual `prioritario`).
- **Testes:** 3 novos testes em `base/tests/test_auditoria_lgpd_ia.py`; suíte completa verde (todos os testes de `pytest` exceto a falha pré-existente em `test_eval_conversa.py`, `contratos.py` 5/5 OK, `fluxos.cjs` 12/12 grupos OK).

---

## 5 respostas para a banca

1. **“Se o paciente escrever o próprio nome, telefone, CPF, data de nascimento ou endereço no relato ou falar isso na teleconsulta, esses dados vão para o provedor de IA?”**  
   **Resposta:** Não. Antes de qualquer chamada ao LLM (extração, conversa guiada, rascunho de orientações, resumo médico e tira-dúvidas), o texto passa por **três camadas locais**: (1) apagamento determinístico da identificação declarada pelo paciente (`nome`, partes do nome, `celular`, `e-mail` e `nascimento`), (2) NER local (BERTimbau na própria máquina, com modo *fail-closed* via `PII_EXIGIR_NER=1` que bloqueia o envio se o NER cair), e (3) regex de fallback para CPF, CNS, telefone, e-mail, CEP, RG, data de nascimento contextual, endereço e números ditados.  
   **Prova no código:** `base/app/identificacao.py` (`termos`, `ocultar`), `base/app/pii.py` (`PADROES`, `mascarar_com_status`), `base/app/main.py` (`_ler_relato`, `orient_gerar`, `conversa_acolhimento`, `paciente_duvida`), `base/app/videochamada.py:595-599` e `base/tests/test_auditoria_lgpd_ia.py`.

2. **“A IA pode decidir a prioridade do paciente, rebaixar uma emergência ou inventar uma dose na orientação?”**  
   **Resposta:** Não. A IA apenas organiza o texto em campos com evidência literal ou rascunhos editáveis. A prioridade e o destino saem exclusivamente de regras fixas em `triagem.py`; alarmes do formulário acionam o 192 de forma síncrona antes da IA; a prioridade só sobe automaticamente e apenas enfermeiro ou médico pode baixar, com justificativa ≥ 10 caracteres auditada. Nas orientações pós-teleconsulta, o verificador bloqueia números e remédios fora da fala do médico, rejeita falas do paciente, trava a aprovação se houver `[PENDENTE]` e exige aprovação + publicação explícitas do médico.  
   **Prova no código:** `base/app/triagem.py` (`decidir`, `reclassificar`), `base/app/orientacoes.py` (`gerar`, `_numeros_inventados`, `Rascunhos.aprovar`, `Rascunhos.enviar`) e `base/app/conversa.py` (`PROIBIDO`, `filtrar`).

3. **“E se a IA alucinar um número parecido (como trocar 108 por 180) ou inverter uma negação (‘não tenho dor no peito’) na extração?”**  
   **Resposta:** O verificador determinístico em `extract.py` bloqueia ambos os casos sem depender do LLM: além da similaridade literal ≥ 88, exige que **todos os números** da evidência existam literalmente no relato e bloqueia como `sem_evidencia` qualquer afirmação `presente` cuja evidência recorte ou cite uma negação direta na mesma cláusula. Em vez de descartar silenciosamente ou disparar alarme falso, o motor de triagem transforma `sem_evidencia` em dúvida para revisão humana.  
   **Prova no código:** `base/app/extract.py` (`_verifica`, `_evidencia_negada`, `extrair`), `base/app/triagem.py:79-84` e `base/tests/test_auditoria_lgpd_ia.py`.

4. **“O que acontece com o áudio e a transcrição da teleconsulta, e com os dados enviados por e-mail ou notificação no celular?”**  
   **Resposta:** A transcrição só acontece com concordância explícita dos dois participantes; o áudio fica apenas em memória, é transcrito localmente (faster-whisper) e descartado imediatamente (`del audio`, zero bytes em banco). Ao acionar "Descartar trechos de origem", o servidor apaga os trechos do rascunho, os `segmentos` da consulta WebRTC, as evidências do resumo médico e eventual cache local. E-mails levam apenas o link pessoal com validade de 7 dias (`#token` no fragmento, sem conteúdo clínico no assunto ou corpo) e o Web Push envia payload vazio (`Content-Length: 0`), sem dado pessoal saindo da UBS.  
   **Prova no código:** `base/app/main.py:924-945, 1169-1183`, `base/app/orientacoes.py:342-352`, `base/app/email_retorno.py:42-50` e `base/app/lembretes.py:92-105`.

5. **“E se o provedor de IA cair, der timeout, devolver JSON inválido, atingir o teto de gasto, ou se o paciente recusar o atendimento com IA?”**  
   **Resposta:** Em qualquer falha da IA (timeout, JSON inválido, NER exigido indisponível ou teto mensal `ACOLHE_TETO_IA_MES` atingido), o sistema falha fechado para revisão humana: o relato é preservado mascarado localmente, o caso sobe automaticamente para `prioritario` (nunca cai em `programado`) e gera tarefa de leitura manual hoje. Se o paciente escolher "Prefiro que a equipe me ligue" (`pedido_humano=True`), o backend impede o envio do relato à IA mesmo que haja texto preenchido.  
   **Prova no código:** `base/app/llm.py:46-67, 343-367`, `base/app/main.py:354-378, 473` e `base/app/triagem.py:148-150`.
