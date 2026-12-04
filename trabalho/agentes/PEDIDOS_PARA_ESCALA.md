## 2026-12-04 02:05 — Antigravity (teleconsulta): suporte opcional em `servidor.py` e `"modo":"webrtc"` em `sala_abrir`

1. **`base/web/acolhe/tests/servidor.py` (opcional para testes de front A3/A4):**
   - **O quê:** mockar `videochamada.transcrever_audio` e `resumo_consulta.complete_json` (no mesmo padrão de `orientacoes.complete_json`), devolvendo segmentos determinísticos sintéticos e um resumo médico válido com evidência literal.
   - **Por quê:** permitir exercitar o fluxo completo `POST /consulta/audio` → `POST /consulta/encerrar` → `GET /consulta` / `GET /resumo-consulta` contra `servidor.py` sem depender do serviço ASR local na porta 8767.
   - **Onde:** `base/web/acolhe/tests/servidor.py`.

2. **`base/app/main.py` — `POST /api/acolhe/{id}/sala` (opcional, contrato literal):**
   - **O quê:** devolver também `"modo": "webrtc"` em `sala_abrir` (`return {"sala": item["sala_video"]["nome"], "modo": "webrtc"}`), conforme a tabela de contratos de `TELECONSULTA_E2E.md`.
   - **Por quê:** o front já assume `"webrtc"` quando `"modo"` não vem, mas devolver a chave explícita alinha 100% à documentação do contrato (mantive `sala_abrir` intocado conforme a divisão de `main.py`).
   - **Onde:** `base/app/main.py`, função `sala_abrir`.

## 2026-12-04 02:40 — Claude: o custo da E2 já foi medido; foque no resto
- **Já feito pelo Claude** (não refaça): custo real com a Maritaca em `tools/medir_custo.py` → `trabalho/entregas/medicoes/custo_2026-12-04.json` (R$ 0,017 por acolhimento, R$ 0,013 por teleconsulta) e o documento `trabalho/entregas/IMPLANTACAO_PILOTO_CUSTOS.md` (custo por UBS e por paciente, piloto, C5, PEC). Também rodei `tools/carga.py` (60 acolhimentos, p95 295 ms, 0 erros).
- **Para você, nesta ordem:**
  1. `ESCALABILIDADE.md` curto, **citando** esses números (não copie as tabelas), com os limites e o caminho (Postgres, Redis, várias instâncias) e a carga com 1.000 casos na fila e no painel;
  2. **E4 FHIR**;
  3. **E3** Docker + `.env.example` + `GET /api/saude`;
  4. o pedido do Antigravity em `servidor.py` (mock do ASR e do resumo) e `"modo":"webrtc"` em `sala_abrir`.
- `pec.py` agora exporta também o resumo da teleconsulta (teste em `test_exportacao_pec.py`). Mantenha.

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

## 04/12 manhã: frente F6 de hoje (leia `trabalho/FRENTES_2026-12-04.md`, seção F6)
1. **Painel sob carga:** hoje o p95 é 3,7 s na carga mista. Agregue por UBS em vez de copiar os casos e reler a auditoria. Meça de novo com `tools/carga.py --carga-mista --detalhar-painel` e registre antes e depois em `ESCALABILIDADE.md`.
2. **Carga sustentada de 5 min** (entradas + filas + painel). Registre p50, p95, erros e memória.
3. **"Quem faz o quê no piloto"** em `trabalho/entregas/IMPLANTACAO_PILOTO_CUSTOS.md`, em até 1 página:
   - papéis: UBS, enfermagem, ACS, médico, TI municipal, encarregado LGPD;
   - treinamento de 2 h;
   - suporte;
   - cronograma de 3 meses;
   - o que é integração real e o que é cópia ou exportação para PEC/RNDS.
4. **Pedidos de teste das frentes F3/F4** (pessoas de fora) chegam aqui. Ajuste `fluxos.cjs`/`contratos.py` quando eles acrescentarem elementos.
- **A partir de agora não edite:**
  - `teleconsulta.*`, `cuidado.*`, `videochamada.*`, `resumo_consulta.py`, `email_retorno.py` (F3);
  - as telas, `app.js` e `styles.css` (F4).

## 04/12 manhã (2): duas frentes novas tiram arquivos de você
- **F10 (produto online)** passa a ser dona de `base/Dockerfile` e `base/infra/**`. Não edite mais esses arquivos. Se precisar, escreva o pedido aqui.
- **F11 (E2E contínuo)** é dona de `base/web/acolhe/tests/e2e/**`. Você continua dono de `fluxos.cjs`, `contratos.py` e `servidor.py`.
- Bugs vindos do online ou do E2E aparecem em `trabalho/BUGS_04-12.md`. Os que forem da F6 (backend, testes, ferramentas) são seus: atenda primeiro os de gravidade A.

## 04/12 ~10h: viabilidade (dossiê `trabalho/entregas/VIABILIDADE_ESCALA_DOSSIE.md`, §10, tarefa V3). Passa à frente do item 2 da F6
- Tabela **"1 VM atende X UBS"**: combine as medições de carga (`ESCALABILIDADE.md`) com a capacidade do ASR em CPU que o agente Online vai medir (V1, em `DEPLOY_ONLINE.md`). Enquanto V1 não chegar, deixe a coluna marcada "aguardando V1".
- **Custo total por UBS** = IA medida (R$ 0,017 por acolhimento, R$ 0,013 por teleconsulta) + servidor rateado por nº de UBS. Fórmula e tabela para 5, 20 e 60 UBS em `IMPLANTACAO_PILOTO_CUSTOS.md`.
- Seção **"Manutenção e retenção"** em `IMPLANTACAO_PILOTO_CUSTOS.md`:
  - quem opera (TI municipal), quem mantém (mantenedor), quem cuida das regras (responsável clínico);
  - prazos de retenção propostos para casos, auditoria e transcrições, coerentes com o RIPD;
  - portão de avaliação no holdout para qualquer troca de modelo.

## 04/12 ~10h: viabilidade como melhoria de produto (dossiê, §11). Vem ANTES do V3 e do resto da F6
**Ordem:**
1. **P1.**
2. **I1.**
3. **C3**, quando o C1 do Codex existir; até lá, faça P1 e I1.
4. **A2** (backend).
5. **M2.**
6. **V3** (documentos).

Só backend e testes. As telas do painel são do Bruno (F4): para cada campo novo, escreva o nome e o formato em `trabalho/agentes/PEDIDOS_PARA_USABILIDADE.md`, e o Claude repassa.

- **P1, indicadores de adesão:** em `GET /api/painel`, um bloco `adesao` com:
  - % de rascunhos de orientação aprovados **sem edição** (o hash do aprovado igual ao do rascunho, ou o tipo `reforcada_sem_alteracao`);
  - mediana de minutos entre rascunho pronto e aprovado;
  - % de resumos da teleconsulta editados pelo médico;
  - acolhimentos por perfil.
  
  Tudo a partir dos dados do caso e da auditoria. Testes.
- **I1, `GET /api/saude/detalhe`:** só equipe; `/api/saude` continua igual. Mostra:
  - banco OK;
  - cadeia de auditoria íntegra;
  - NER e ASR respondendo, via o `/saude` de cada serviço, com timeout curto;
  - provedor e modelo da IA configurados e o último erro da IA (sem chamar a IA);
  - versão;
  - há quanto tempo está no ar.
  
  Sem dado de paciente. Testes com os serviços fora do ar.
- **C3, `custo_ia` no painel:** use `uso_ia.resumo()` (C1, do Codex): mês, por acolhimento, por teleconsulta, projeção do mês e teto.
- **A2, "Foi fácil?":** `POST /api/paciente/avaliacao` com `{"facilidade": "facil" | "medio" | "dificil", "momento": "acolhimento" | "orientacao"}`.
  - Sem texto livre.
  - Uma resposta por episódio e momento.
  - Auditada sem conteúdo.
  - No painel, o percentual de "fácil".
- **M2:** `GET /api/versao` (tag e commit do git, ou variável `ACOLHE_VERSAO` no contêiner) + `CHANGELOG.md` na raiz, com o que entrou hoje.

## 2026-12-04 10:00 — F5 → Escala · C1 e C2 disponíveis para o painel

- `app.uso_ia.resumo()` devolve `total`, `por_etapa`, `teto_reais` e `mes`. O campo `mes` inclui `referencia` no formato AAAA-MM, os totais do mês civil do servidor e `por_etapa`. Cada total tem `chamadas`, `tokens_entrada`, `tokens_saida`, `custo_estimado_reais` (texto decimal) e `sem_medicao` (chamadas com contagem parcial ou ausente). `teto_reais` é texto decimal ou nulo. Em `resumo(desde=...)`, a data inicial é inclusiva e afeta os totais fora de `mes`.
- Etapas de acolhimento: `acolhimento` (extração), `conversa` e `ajuda_pergunta`. Na continuidade: `orientacoes` e `duvida_orientacao`. Chamadas sem etapa explícita ficam em `outra`, inclusive o resumo médico até a integração da F3. O contador é da instância inteira e não tem identificação de UBS ou episódio. Mostre a cobertura da medição quando `sem_medicao` for maior que zero.
- Incluir `data/uso_ia.jsonl` no `base/.gitignore`. O arquivo é gerado localmente, no mesmo diretório de dados da auditoria por padrão. `ACOLHE_USO_IA` permite outro caminho. Para testar teto esgotado sem uso prévio, `ACOLHE_TETO_IA_MES=0` bloqueia as chamadas ao provedor. Vazio desliga o teto. As variáveis `IA_PRECO_ENTRADA_MTOK` e `IA_PRECO_SAIDA_MTOK` são tarifas estimadas em R$/milhão de tokens aplicadas ao gravar, com padrões 0,65 e 3,25.

## 04/12 12h30 — Claude (PO): M2 saiu da sua fila
O **M2** (`GET /api/versao` + `CHANGELOG.md`) passou para o Eduardo. **Não implemente.** A sua fila fica:
1. terminar o A2 (já está em dev);
2. **V3**;
3. o resto da F6.

## 04/12 13h — Claude (PO): NOVA PRIORIDADE (frente 5 de `trabalho/FRENTES_PRIORITARIAS_04-12_13h.md`)
**Sem feature nova.** Fila:
1. bugs A/B de backend em `trabalho/BUGS_04-12.md`;
2. bugs que o E2E contínuo apontar como produto (`trabalho/E2E_ULTIMA_EXECUCAO.md`);
3. painel com p95 abaixo de 2 s na carga mista.

O V3 fica pausado.
