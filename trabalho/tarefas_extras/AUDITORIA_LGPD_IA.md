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
| 4.1 | 4 (Acesso) | `POST /api/login` não tinha limite de tentativas de PIN incorreto (força bruta ilimitada contra o PIN de 4 dígitos). | **A** | `base/app/sessao.py:36-40`, `base/app/main.py:141-147` | Corrigido (volta 4) |
| 4.2 | 4 (Acesso) | Verificado: todas as rotas de equipe exigem sessão; multi-UBS isola casos ignorando `?ubs=` na query; token do paciente só abre o próprio atendimento. | OK | `base/app/main.py:184-205, 592-648, 1276-1326` | Verificado sem falha (teste adicionado) |
| 5.1 | 5 (Consentimento) | `POST /api/acolhe/entrada` com `pedido_humano=True` ("Prefiro que a equipe me ligue") ainda enviava `relato` não vazio à IA (`extrair`) tanto no fluxo síncrono quanto em `_completar_relato`. | **A** | `base/app/main.py:354-366, 473` | Corrigido (volta 4) |
| 6.1 | 6 (Exportações) | Verificado: SOAP (`pec.py`) e FHIR (`fhir.py`) exportam apenas dados mínimos; e-mail (`email_retorno.py`) não tem dado sensível no assunto nem no corpo (só link `#token`); Web Push (`lembretes.py`) envia payload vazio (`Content-Length: 0`) com allowlist de hosts. | OK | `base/app/pec.py`, `base/app/fhir.py`, `base/app/email_retorno.py`, `base/app/lembretes.py` | Verificado sem falha |
| 7.1 | 7 (Front-end) | Página de teste `base/web/acolhe/jitsi-teste.html` continua exposta publicamente sem login em `/static/acolhe/jitsi-teste.html` (já listada em `ESTADO_MVP_2026-12-03.md:113`). Demais checagens OK: zero PII em `localStorage`/URL/console; cabeçalhos `nosniff`, `SAMEORIGIN`, `no-referrer`, `no-store` ativos; sem CORS permissivo. | **B** | `base/web/acolhe/jitsi-teste.html`, `base/app/main.py:117-127` | Proposto no PR (remoção de arquivo estático aguarda OK do PO) |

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
