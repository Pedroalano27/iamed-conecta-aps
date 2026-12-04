# Resultados do E2E contínuo (F11)

| Hora | Alvo | Commit | Cenários OK/total | Falhas (bug #) | Duração | Custo estimado |
|---|---|---|---|---|---|---|
| 04/12 ~09:58 | Teste local 8830, IA e ASR falsos | Não capturado nesta tentativa | 0/3 executados | `spawn EPERM` ao iniciar o worker Playwright, antes dos cenários | 1,2 s | R$ 0 |
| 04/12 10:01 | Teste local 8830, IA e ASR falsos | `a08bd75` + alterações locais | 0/3 executados | Bloqueio reproduzido no worker Playwright. Nenhum bug do produto confirmado. | 0,9 s | R$ 0 |

`npm test -- --list` descobriu a teleconsulta completa e as duas medições V4. Em uma checagem separada por HTTP contra a 8830, a fixture criou um caso elegível, o login médico abriu a sala, o link pessoal abriu o atendimento e a orientação veio nula antes da publicação. O ensaio por HTTP não cobre mídia nem renderização. A abertura direta do Chromium chegou ao DevTools, mas a criação de outro contexto ou a navegação local não completaram sob as restrições do Windows.

## Consumo de dados do paciente

| Modo | Envio (bytes/min) | Recebimento (bytes/min) | Estimativa para 20 min | Situação |
|---|---:|---:|---:|---|
| Vídeo 640×480 | — | — | — | Aguardando execução no Chromium |
| Só áudio nas duas pontas | — | — | — | Aguardando execução no Chromium |

Cada coleta V4 usa 60 segundos de contadores RTP via `RTCPeerConnection.getStats()` no paciente. Os valores para o slide dependem de uma execução concluída. A URL de ensaio da F10 ainda não foi informada e a instância real da porta 8835 ficou sem execução nesta rodada.
