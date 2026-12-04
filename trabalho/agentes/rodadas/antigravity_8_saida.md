**Rodada 8 concluída** — iniciada a teleconsulta ponta a ponta ([TELECONSULTA_E2E.md](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/trabalho/agentes/TELECONSULTA_E2E.md)) com as etapas **C1**, **C2** e a suíte automatizada de testes.

### Resumo das entregas
1. **C1 — Configuração ICE e sinalização WebRTC 1:1 em memória** ([videochamada.py](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/app/videochamada.py#L27-L325)):
   - `GET /api/video/config` (médico ou paciente via `X-Episodio`): STUN padrão `stun:stun.l.google.com:19302` e inclusão opcional de TURN quando `TURN_URL`, `TURN_USER` e `TURN_PASS` existem.
   - `POST/GET /api/acolhe/{id}/sinal` (perfil médico na mesma UBS) e `POST/GET /api/paciente/sinal` (`X-Episodio`): fila estritamente em memória por sala aberta, leitura apenas do outro lado filtrada por `desde=N`, limite de 32 KB em `dados` (HTTP 413), limite de quantidade por sala (`MAX_SINAIS_SALA = 200`, HTTP 429), recusa imediata com HTTP 409 e limpeza automática dos sinais ao encerrar/trocar de sala, e auditoria sem conteúdo (sem SDP/ICE).
2. **C2 — Concordância dupla, status da consulta e integração em `main.py`** ([videochamada.py](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/app/videochamada.py#L94-L358), [main.py](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/app/main.py#L988-L1144)):
   - `POST /api/acolhe/{id}/consulta/concordancia`, `POST /api/paciente/consulta/concordancia` (`StrictBool`, com descarte de áudio em memória e parada de `gravando` ao revogar, sem derrubar a chamada) e `GET /api/acolhe/{id}/consulta`.
   - Em [main.py](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/app/main.py), alterados apenas os dois pontos autorizados: campo `consulta` (`concordancia_paciente`, `transcricao_ligada`) em `GET /api/paciente/episodio` ([L988](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/app/main.py#L988)) e `include_router` no padrão de `lembretes.rotas` ([L1141-L1144](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/app/main.py#L1141-L1144)). `sala_abrir` não foi tocado; o front da etapa A1 assumirá `"webrtc"` por padrão quando `"modo"` não vier na resposta.
3. **Testes pytest C1 + C2** ([test_videochamada.py](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/tests/test_videochamada.py)):
   - 7 testes cobrindo STUN/TURN, troca bidirecional de sinais e auditoria sem SDP/ICE, limites 413/429/422, recusa 409 e descarte ao encerrar sala ou após check-in `"piorou"`, concordância dupla/revogação/nova sala, recusas 401/403/404 (perfil, outra UBS, token inválido/vencido), isolamento de `/api/paciente/episodio` e persistência SQLite sem gravar SDP.

### Testes e registro
- `pytest tests/test_videochamada.py -v`: **7 passed**
- `pytest -q`: **237 passed**
- `contratos.py`: **5/5 OK**
- `fluxos.cjs` (porta 8790, servidor encerrado ao final): **11 grupos OK**
- Entrada **Rodada 8** registrada em [LOG_ANTIGRAVITY.md](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/trabalho/agentes/LOG_ANTIGRAVITY.md). Próximo na fila: **A1 + A2** (`videochamada.js`, telas mobile-first com explicação prévia de permissões, concordância dupla, indicador `"Transcrição ligada"` e alternativa Jitsi).
