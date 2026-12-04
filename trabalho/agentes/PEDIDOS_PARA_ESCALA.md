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
