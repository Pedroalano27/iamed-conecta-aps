Concluí a **Rodada 14** focada na revisão completa (Nielsen, WCAG 2.2 AA, notebook 1366×768, celular 375px, sala de espera e renegociação WebRTC) das telas e lógica da teleconsulta ponta a ponta (A3–A5).

### Melhorias aplicadas

1. **WebRTC, sala de espera e renegociação de áudio** ([videochamada.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/videochamada.js), [videochamada.py](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/app/videochamada.py), [test_videochamada.py](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/tests/test_videochamada.py), [teleconsulta.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/teleconsulta.js)):
   - A oferta WebRTC do médico agora só é criada e enviada **após a admissão** do paciente (`aguardarAdmissao: true` + `iniciarConexao()` com promise deduplicada, mantendo degradação segura para servidores sem `sala_espera`).
   - HTTP 409 de admissão pendente no paciente não encerra mais a sessão como se a sala estivesse fechada; `consulta_encerrar` também limpa explicitamente `espera = "vazia"` no estado persistido.
   - `peer.ontrack` acumula trilhas vivas de áudio e vídeo sem sobrescrevê-las quando chegam em streams separados e dispara `onStreamRemoto`; o mixador WebAudio em `teleconsulta.js` reconecta imediatamente via `onStreamRemoto`, desconecta trilhas `ended` e usa `ConstantSourceNode` + `GainNode(0)` para sincronia contínua desde `t=0`.
   - Unificado o botão vermelho de desligar no palco WebRTC (`onDesligar` → `#consulta-encerrar`), impedindo cortar o áudio sem encerrar/transcrever.

2. **Teleconsulta do médico — Nielsen, WCAG 2.2 AA e notebook 1366×768** ([teleconsulta.html](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/teleconsulta.html), [teleconsulta.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/teleconsulta.js), [styles.css](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/styles.css)):
   - Compactação do cockpit em `>= 1024px`: oculta `.vc-intro-hint` com sala aberta (`data-sala-aberta="true"`), evita duplicar `.vc-estado` em `#video-status`, compacta `#consulta-concordancia-corpo` em 1 linha quando ambos concordam (com toggle acessível `#consulta-concordancia-alterar`), coloca `.vc-wait-box` em faixa horizontal e ajusta `max-height` + `tabindex="0"` no `#resumo-pre-consulta`.
   - Aplicadas as classes semânticas (`.is-recording`, `.is-processing`, `.is-ready`, `.is-error`) + marcadores textuais em `#consulta-estado-pill`, e centralizados anúncios assíncronos sem duplicação em `#consulta-anuncio` / `#consulta-espera-anuncio`.
   - Corrigido o botão `#consulta-usar-transcricao` (agora copia as falas formatadas para `#notas-medico`), adicionado `#consulta-resumo-manual` para fallback quando a IA falha, adicionado `#resumo-consulta-nao-salvo`, validação/foco na cópia do resumo, respeito a `prefers-reduced-motion: reduce` em `focarTrecho()` e remoção de promessa não verificada na mensagem de salvamento.

3. **Link do paciente — Nielsen, WCAG 2.2 AA e celular vertical 375px** ([cuidado.html](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/cuidado.html), [cuidado.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/cuidado.js), [styles.css](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/styles.css)):
   - Corrigido o aviso pós-consulta invisível: criado `#cuidado-pos-consulta` (`.vc-pos-consulta`) fora de `#cuidado-video`, acionado tanto no poll quanto em `onSaiu("remoto"/"sala_fechada")`, com estado `.is-arrived` quando as orientações chegam no mesmo link.
   - Movido `#video-entrar` + `#video-espera-box` para o topo de `#cuidado-video` (acima da dobra em 375px), restaurado `naEspera` automaticamente após recarga com polling acelerado para 1,5 s enquanto aguarda admissão, eliminado o botão `"Sair da consulta"` duplicado no WebRTC, silenciada a duplicação de `.vc-estado`, cancelado `orientTimer` no `pagehide` e ajustados textos de erro de vídeo para aderência ao item 26 do edital.

### Verificação e registro
- `node --check` (`videochamada.js`, `teleconsulta.js`, `cuidado.js`): **OK**
- `pytest -q -p no:cacheprovider`: **271 passed**
- `contratos.py`: **5/5 OK**
- `fluxos.cjs` (porta 8790, servidor encerrado ao final): **12 grupos OK**
- Script focalizado da rodada (fora do repositório, porta 8790): **4/4 grupos OK**
- Registro acrescentado em [LOG_ANTIGRAVITY.md](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/trabalho/agentes/LOG_ANTIGRAVITY.md#L483-L523). Conferência visual em 1366×768, 375px, zoom 200%, leitores de tela e chamada WebRTC real ficam anotadas para validação real (próximo item da fila: C6 em `VALIDACAO_TELECONSULTA.md`).
