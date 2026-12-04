Rodada 18 concluída e registrada em [LOG_ANTIGRAVITY.md](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/trabalho/agentes/LOG_ANTIGRAVITY.md).

### Melhorias aplicadas (3 blocos)
1. **Integridade do cabeçalho WebM após revogação rápida / falha de rede no `seq=0` e concordância pós-encerramento:**
   - [videochamada.py](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/app/videochamada.py): adicionado `_REINICIAR_TRILHAS` em memória para exigir novo `seq=0` por trilha após `_revogar_gravacao()` (recusando `seq > 0` órfão com HTTP 409 `"reiniciada"`), e estendida a recusa HTTP 409 de concordância pós-encerramento para incluir `estado == "erro"`.
   - [teleconsulta.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/teleconsulta.js): adicionado reenvio do cabeçalho `seq=0` (`cabecalhoPendente`) antes de `seq > 0` em oscilações de rede (com descarte imediato em `descartar: true`) e reinício automático do `MediaRecorder` a partir de `seq=0` em HTTP 409 `"reiniciada"` ou quando o servidor volta a `estado: "aguardando"` com `grav.enviados > 0`.
   - Cobertura adicionada em [test_videochamada.py](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/tests/test_videochamada.py) e [test_teleconsulta.py](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/tests/test_teleconsulta.py).

2. **Estado limpo, 2ª teleconsulta no mesmo caso e espaço vertical em 375px no link do paciente:**
   - [cuidado.html](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/cuidado.html), [cuidado.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/cuidado.js) e bloco `/* === teleconsulta e videochamada === */` de [styles.css](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/styles.css): limpeza de `#video-concordancia-status` ao trocar/fechar sala; detecção por assinatura `quando|texto` (`orientacaoAssinatura`) + mensagem `MSG_POS_CONSULTA_NOVA` para que uma 2ª teleconsulta aguarde efetivamente a orientação nova (sem falso positivo na antiga nem referência ao botão oculto `"Ver se já chegou"`); ocultação dos parágrafos pré-entrada (`.vc-patient-intro`) durante chamada ativa via `data-em-chamada="true"` e alvo de toque `min-height: 44px` em `.vc-perm-help summary, .vc-alt-jitsi summary`.

3. **Estados de saída/admissão no WebRTC e recarga limpa na tela do médico:**
   - [videochamada.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/videochamada.js): preservadas as mensagens `"O paciente saiu da chamada. Aguardando voltar…"` (`paciente_saiu`) e `"Conectando com o paciente…"` (`admissao`) em `enviarOfertaMedico`, ocultado `ui.unmuteBtn` em `processarBye` e alinhado o texto de encerramento para `origem === "encerrar"`.
   - [teleconsulta.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/teleconsulta.js): fechamento silencioso do palco ao encerrar a consulta (evitando anúncio duplicado), exibição de `#consulta-encerrar` ao recarregar sala com `estado: "gravando"`, e execução de `retomarConsulta(item)` antes do fallback de `item.rascunhos` para evitar `GET /api/orientacoes/{rid}` duplicado.

### Verificações executadas
- `node --check` (`videochamada.js`, `teleconsulta.js`, `cuidado.js`, `jitsi.js`): **OK**
- Verificação focalizada local (script em scratch fora do repositório): **3/3 grupos OK**
- `pytest tests/test_videochamada.py tests/test_resumo_consulta.py tests/test_teleconsulta.py -v -p no:cacheprovider`: **22 passed in 9.69s**
- `pytest -q -p no:cacheprovider`: **308 passed in 31.96s**
- `web/acolhe/tests/contratos.py`: **5/5 OK**
- `web/acolhe/tests/fluxos.cjs` (porta 8790, servidor encerrado ao final): **12 grupos OK**
- **A conferir manualmente:** validação visual em 1366×768, zoom 200% e celular 375px, NVDA/TalkBack e chamada real PC ↔ celular pelo túnel HTTPS ([VALIDACAO_TELECONSULTA.md](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/trabalho/agentes/VALIDACAO_TELECONSULTA.md)).
