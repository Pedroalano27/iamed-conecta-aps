Concluída a **Rodada 9** com as etapas **A1** (módulo WebRTC 1:1) e **A2** (concordância dupla e indicador `"Transcrição ligada"` nas duas telas, mantendo Jitsi como alternativa).

### O que foi feito
1. **Módulo WebRTC 1:1 ([videochamada.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/videochamada.js)):**
   - Consulta `GET /api/video/config` (STUN/TURN), solicita câmera/microfone com fallback para só áudio quando não há câmera (`NotFoundError`/`OverconstrainedError`/`NotReadableError`), exibe passos claros em linguagem simples se a permissão for negada ou se o acesso estiver fora de HTTPS (`isSecureContext === false`), e faz sinalização `offer`/`answer`/`ice`/`bye` por polling (~1 s) com ordem garantida de `offer`/`answer` antes dos candidatos ICE e reconexão controlada.
   - Monta palco mobile-first vertical com vídeo remoto grande, vídeo local pequeno (mudo/espelhado), controles grandes de microfone, câmera e desligar (com `aria-pressed`, ícone + rótulo explícito), badge interno `"Transcrição ligada"` e hooks (`getStreamLocal`, `getStreamRemoto`, `onStreamRemoto`) prontos para a etapa A3.
2. **Teleconsulta do médico ([teleconsulta.html](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/teleconsulta.html) e [teleconsulta.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/teleconsulta.js)):**
   - `#video-abrir` inicia chamada WebRTC por padrão, mantendo o Jitsi preservado em `#video-abrir-jitsi` (`"Usar Jitsi"`) e todos os IDs anteriores intactos.
   - Adicionados `#consulta-concordancia-box` (`POST /api/acolhe/{id}/consulta/concordancia` + polling de `GET /api/acolhe/{id}/consulta` para acompanhar o paciente) e o indicador `#video-transcricao-badge` (`"Transcrição ligada"`), visível somente com concordância dos dois lados e sala aberta.
3. **Link *Meu atendimento* do paciente ([cuidado.html](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/cuidado.html) e [cuidado.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/cuidado.js)):**
   - Explica a permissão de câmera/microfone antes de pedir (com ajuda passo a passo se negar), inclui o bloco `#video-concordancia` com o texto simples do contrato (`POST /api/paciente/consulta/concordancia`), exibe `"Transcrição ligada"` em tempo real (sem bloquear a consulta em caso de recusa) e mantém `"Usar Jitsi"` em `#video-alt-jitsi`.
4. **Estilos da videochamada ([styles.css](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/styles.css#L955-L1235)):**
   - Bloco isolado `/* === teleconsulta e videochamada === */` no fim do arquivo, mobile-first (375px vertical / zoom 200%, contraste WCAG 2.2 AA e alvos ≥ 52–56px).

### Testes
- `node --check` em `videochamada.js`, `teleconsulta.js`, `cuidado.js` e `jitsi.js`: **OK**
- `pytest`: **245 passed**
- `contratos.py`: **5/5 OK**
- `fluxos.cjs` (porta 8790, servidor encerrado ao final): **11 grupos OK**
- Script focalizado (fora do repositório) contra o servidor real na porta 8790: **2/2 grupos OK** (WebRTC médico↔paciente, ordem `offer`→`ice`, microfone/câmera, dupla concordância, `"Transcrição ligada"`, revogação sem derrubar, permissão negada, fallback só áudio, HTTPS, 404 honesto e Jitsi).
- **Não testado:** conferência visual em navegador real (desktop/375px/zoom 200%) e chamada WebRTC real entre computador e celular via túnel HTTPS.

Registro acrescentado em [LOG_ANTIGRAVITY.md](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/trabalho/agentes/LOG_ANTIGRAVITY.md). Próximo na fila: **C3 + C4** (recepção de pedaços `audio/webm`, pipeline assíncrono com ASR e geração dos dois rascunhos).
