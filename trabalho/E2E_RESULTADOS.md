# Resultados do E2E contínuo (F11)

| Hora | Alvo | Commit | Cenários OK/total | Falhas (bug #) | Duração | Custo estimado |
|---|---|---|---|---|---|---|
| 04/12 ~09:58 | Teste local 8830, IA e ASR falsos | Não capturado nesta tentativa | 0/3 executados | `spawn EPERM` ao iniciar o worker Playwright, antes dos cenários | 1,2 s | R$ 0 |
| 04/12 10:01 | Teste local 8830, IA e ASR falsos | `a08bd75` + alterações locais | 0/3 executados | Bloqueio reproduzido no worker Playwright. Nenhum bug do produto confirmado. | 0,9 s | R$ 0 |
| 04/12 ~10:06 | 8830, Playwright, teleconsulta e V4 | `713c212` + alterações locais | 0/3 iniciados | `spawn EPERM` antes dos cenários | 0,53 s | R$ 0 |
| 04/12 ~10:10 | 8830, Playwright, alarme, teleconsulta e V4 | `bdca9c3` + alterações locais | 0/5 iniciados | `spawn EPERM` antes dos cenários | 0,56 s | R$ 0 |
| 04/12 ~10:10 | 8830, Playwright, M4 queda | `bdca9c3` + alterações locais | 0/1 iniciado | `spawn EPERM` antes do cenário | 0,49 s | R$ 0 |
| 04/12 ~10:10 | 8830, Playwright, M4 teto | `bdca9c3` + alterações locais | 0/1 iniciado | `spawn EPERM` antes do cenário | 0,49 s | R$ 0 |
| 04/12 ~10:10 | 8830, HTTP, M4 queda | `bdca9c3` + alterações locais | 1/1 checagem de API OK | — | 3,67 s | R$ 0 |
| 04/12 ~10:11 | 8830, HTTP, M4 teto | `bdca9c3` + alterações locais | 1/1 checagem de API OK | — | 1,16 s | R$ 0 |
| 04/12 ~12:16 | 8830, Playwright, suíte padrão | `8ae9815` + alterações locais | 0/11 iniciados | `spawn EPERM` ao iniciar o worker Playwright | 1,54 s | R$ 0 |
| 04/12 ~12:16 | 8830, HTTP, checagem preliminar multi-UBS | `8ae9815` + alterações locais | 0/1 confirmado | A asserção no PowerShell interrompeu a checagem. A repetição com leitura direta do JSON confirmou o isolamento. | 0,89 s | R$ 0 |
| 04/12 ~12:17 | 8830, HTTP, isolamento multi-UBS e painel | `8ae9815` + alterações locais | 2/2 checagens de API OK | — | 0,19 s | R$ 0 |
| 04/12 ~12:23 | Playwright, listagem local | Base `0e98a67` + alterações locais concorrentes | 11 testes listados, 0 executados | Rodada ajustada encaminhada ao Claude para execução fora do sandbox. Nota F11-01 (F4, C). | 2,38 s | R$ 0 |

`npm test -- --list` descobriu a teleconsulta completa e as duas medições V4. Em uma checagem separada por HTTP contra a 8830, a fixture criou um caso elegível, o login médico abriu a sala, o link pessoal abriu o atendimento e a orientação veio nula antes da publicação. O ensaio por HTTP não cobre mídia nem renderização. A abertura direta do Chromium chegou ao DevTools, mas a criação de outro contexto ou a navegação local não completaram sob as restrições do Windows.

## Consumo de dados do paciente

| Modo | Envio (bytes/min) | Recebimento (bytes/min) | Estimativa para 20 min | Situação |
|---|---:|---:|---:|---|
| Vídeo 640×480 | — | — | — | Aguardando execução no Chromium |
| Só áudio nas duas pontas | — | — | — | Aguardando execução no Chromium |

Cada coleta V4 usa 60 segundos de contadores RTP via `RTCPeerConnection.getStats()` no paciente. Os valores para o slide dependem de uma execução concluída. A URL de ensaio da F10 ainda não foi informada e a instância real da porta 8835 ficou sem execução nesta rodada.

## Verificação da Rodada 2

Em ambos os perfis, a abertura do assistente respondeu 200, a primeira fala do paciente recebeu o 503 esperado e o relato pôde ser enviado com retorno 200. A API manteve o alarme como imediato, devolveu o link do novo atendimento e colocou o relato na fila para revisão prioritária, com a tarefa “Ler o relato hoje”. No perfil de teto zerado, a resposta identificou o teto mensal como motivo da recusa.

A suíte listou sete cenários. A sessão Windows retornou `EPERM` também na checagem isolada de subprocessos Node com pipes ou IPC. A Rodada 2 ficou sem validação de interface no Chromium, screenshots ou medições V4. A instância 8835 e o alvo online ficaram sem execução. Nenhum bug do produto foi confirmado pelas checagens desta rodada.
| 04/12 12:40 | servidor de teste 8838 (Claude, fora do sandbox) | 4c82c2c | **6 ok**, 1 falha (1. teleconsulta: 409 no console do paciente), 4 pulados | 31,5 s | R$ 0 | nota C abaixo |
| 04/12 12:43 | contínuo :8838 | 6ba097c | 6 ok, 1 falhas, 4 pulados | 52 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |

## Verificações locais da rodada 15

| Hora | Alvo | Commit | Cenários OK/total | Falhas (bug #) | Duração | Custo estimado |
|---|---|---|---|---|---|---|
| 04/12 ~12:48 | Playwright, listagem local | `92e01ca` + alterações locais | 12 testes listados, 0 executados | Aguardando a próxima execução na 8838 | 2,6 s | R$ 0 |
| 04/12 ~12:49 | API em memória, IA falsa | `92e01ca` + alterações locais | 2/2 verificações OK: tarefa de ligação e sinalização antes da admissão, admitida e encerrada | Nenhuma | 2,3 s | R$ 0 |
| 04/12 12:59 | contínuo :8838 | d14fcb4 | 8 ok, 0 falhas, 4 pulados | 41 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 13:15 | contínuo :8838 | 43a12ea | 8 ok, 0 falhas, 4 pulados | 51 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 13:31 | contínuo :8838 | cc1ed47 | 8 ok, 0 falhas, 4 pulados | 37 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 13:46 | contínuo :8838 | fc4c72e | 8 ok, 0 falhas, 4 pulados | 39 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 14:02 | contínuo :8838 | 5e66e87 | 8 ok, 0 falhas, 4 pulados | 47 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 14:18 | contínuo :8838 | 2e01e0c | 8 ok, 0 falhas, 4 pulados | 39 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 14:33 | contínuo :8838 | 2e01e0c | 8 ok, 0 falhas, 4 pulados | 44 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 14:49 | contínuo :8838 | 2e01e0c | 8 ok, 0 falhas, 4 pulados | 42 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 15:05 | contínuo :8838 | 2e01e0c | 8 ok, 0 falhas, 4 pulados | 48 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 15:21 | contínuo :8838 | 2e01e0c | 8 ok, 0 falhas, 4 pulados | 48 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 15:36 | contínuo :8838 | 2e01e0c | 8 ok, 0 falhas, 4 pulados | 50 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 17:20 | contínuo :8838 | 11f0ff6 | 8 ok, 0 falhas, 4 pulados | 54 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 17:20 (R20) | Playwright, listagem local | 11f0ff6 + alterações locais | 13 listados, 0 executados | 2,02 s | R$ 0 | Chromium a confirmar na 8838 |
| 04/12 17:20 (R20) | API em memória, IA falsa | 11f0ff6 + alterações locais | 3/3: SMTP 503, orientação aos 180 dias e registro pós-teleconsulta | 0,57 s | R$ 0 | nenhum bug |
| 04/12 17:20 (R20) | Coletor de console, eventos simulados | 11f0ff6 + alterações locais | 5/5 grupos de eventos OK | 0,002 s | R$ 0 | nenhum bug |
| 04/12 17:30 (R21) | Playwright, listagem local | 242b87a + alterações locais | 15 listados, 0 executados | 2,15 s | R$ 0 | interface aguarda a 8838 |
| 04/12 17:30 (R21) | Playwright, cenário só de API | 242b87a + alterações locais | 1 selecionado, 0 executados | 1,88 s | R$ 0 | worker local bloqueado por spawn EPERM |
| 04/12 17:30 (R21) | API direta na 8832, IA falsa | 242b87a + alterações locais | 2/2: isolamento do link e dados agregados do território | 0,10 s | R$ 0 | nenhum bug |
| 04/12 17:36 | contínuo :8838 | 242b87a | 11 ok, 0 falhas, 4 pulados | 51 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 17:41 (R22) | Playwright, listagem local | 1052644 + alterações locais | 19 listados, 0 executados | 2,18 s | R$ 0 | auditorias e teclado aguardam a 8838 |
| 04/12 17:41 (R22) | HTTP direto :8832, IA falsa | 1052644 + alterações locais | 8 páginas OK, primeira checagem do episódio falhou | — | R$ 0 | expectativa da sondagem corrigida, sem bug do produto |
| 04/12 17:41 (R22) | HTTP direto :8832, IA falsa | 1052644 + alterações locais | 8 páginas e episódio sintético OK | 0,15 s | R$ 0 | nenhum bug |
| 04/12 17:47 (R23) | Playwright, listagem local | fba4fb7 + alterações locais | 21 listados, 0 executados | 2,35 s | R$ 0 | navegador aguarda a 8838 |
| 04/12 17:48 (R23) | API direta na 8832, IA falsa | fba4fb7 + alterações locais | 1/1: 192 preservado no envio, na revisão após extração sintética e no link pessoal | 0,06 s | R$ 0 | nenhum bug |
| 04/12 17:52 | contínuo :8838 | 0e334c7 | 15 ok, 2 falhas, 4 pulados | 67 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 17:55 (R24) | Playwright, listagem e sintaxe local | c4d37d9 + alterações locais | 21 listados, 0 executados | 4,04 s | R$ 0 | teleconsulta e e-mail aguardam confirmação na 8838 |
| 04/12 17:55 (R24) | Verificação textual das capturas da 8838 | c4d37d9 + alterações locais | 2/2: orientação de consulta presencial e aviso de envio automático desativado | 0,18 s | R$ 0 | falhas nas expectativas dos testes |
| 04/12 18:03 (R25) | Playwright, listagem e sintaxe local | 0bc0474 + alterações locais | 21 listados, 0 executados | 2,06 s | R$ 0 | teleconsulta e diagnóstico aguardam o Chromium externo |
| 04/12 18:03 (R25) | TestClient, IA falsa | 0bc0474 + alterações locais | 2/2: avaliação agregada com supressão e episódio antes/depois da publicação | 0,13 s | R$ 0 | nenhum bug |
| 04/12 18:08 | contínuo :8838 | 9305053 | 17 ok, 0 falhas, 4 pulados | 52 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 18:11 (R26) | Playwright, listagem e sintaxe local | 2009f8d + alterações locais | 21 listados, 0 executados | 1,96 s | R$ 0 | novos passos aguardam Chromium externo |
| 04/12 18:11 (R26) | TestClient, IA e ASR falsos | 2009f8d + alterações locais | 2/2: publicação com SMTP 503 e auditoria sem conteúdo da consulta | 0,58 s | R$ 0 | nenhum bug |
| 04/12 18:23 | contínuo :8838 | a2fdd36 | 16 ok, 1 falhas, 4 pulados | 61 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 18:26 (R27) | Playwright, listagem local | a2fdd36 + alterações locais | 22 listados, 0 executados | 1,84 s | R$ 0 | novos cenários aguardam Chromium externo |
| 04/12 18:26 (R27) | TestClient, IA falsa | a2fdd36 + alterações locais | 2/2: diretório por bairro e caso da UBS Norte restrito à sua fila | 0,06 s | R$ 0 | nenhum bug |
| 04/12 18:39 | contínuo :8838 | beda93d | 20 ok, 0 falhas, 4 pulados | 46 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 18:54 | contínuo :8838 | 930b6ab | 20 ok, 0 falhas, 4 pulados | 52 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 19:10 | contínuo :8838 | 4902b32 | 20 ok, 0 falhas, 4 pulados | 44 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 19:26 | contínuo :8838 | 624583c | 20 ok, 0 falhas, 4 pulados | 47 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 19:42 | contínuo :8838 | 8d1d8a4 | 20 ok, 0 falhas, 4 pulados | 53 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 19:58 | contínuo :8838 | 3d930cd | 20 ok, 0 falhas, 4 pulados | 50 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 20:14 | contínuo :8838 | 3d930cd | 20 ok, 0 falhas, 4 pulados | 44 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 20:29 | contínuo :8838 | d2d1676 | 20 ok, 0 falhas, 4 pulados | 60 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 20:45 | contínuo :8838 | 6766e74 | 20 ok, 0 falhas, 4 pulados | 53 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 21:01 | contínuo :8838 | 6766e74 | 20 ok, 0 falhas, 4 pulados | 59 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 21:17 | contínuo :8838 | 6766e74 | 20 ok, 0 falhas, 4 pulados | 61 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 21:33 | contínuo :8838 | 6766e74 | 20 ok, 0 falhas, 4 pulados | 65 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 21:49 | contínuo :8838 | 6766e74 | 20 ok, 0 falhas, 4 pulados | 58 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 22:05 | contínuo :8838 | 6766e74 | 20 ok, 0 falhas, 4 pulados | 60 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 22:21 | contínuo :8838 | 6766e74 | 20 ok, 0 falhas, 4 pulados | 55 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 22:29 | TestClient em memória, IA falsa | b3365a0 + alterações locais | 3/3 checagens de API OK, com controle de truncamento | 0,67 s | R$ 0 | nenhum bug novo |
| 04/12 22:29 | Playwright, listagem local | b3365a0 + alterações locais | 27 cenários listados. Chromium aguarda a 8838 | 1,82 s | R$ 0 | nenhum bug novo |
| 04/12 22:35 | Playwright, listagem local | 95f2a36 + alterações locais | 28 cenários listados | 2,60 s | R$ 0 | nenhum bug novo |
| 04/12 22:36 | HTTP local na 8832, IA falsa + análise dos MP3 | 95f2a36 + alterações locais | 2/2 arquivos atuais abaixo de 0,02 nos últimos 100 ms e 2/2 arquivos antigos acima | 0,27 s | R$ 0 | nenhum bug novo |
| 04/12 22:37 | contínuo :8838 | 95f2a36 | 24 ok, 0 falhas, 4 pulados | 63 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 22:45 | TestClient em memória, IA falsa | 579594f + alterações locais | 4/4 checagens de agendamento e privacidade aprovadas | 0,56 s | R$ 0 | sem falha na API |
| 04/12 22:46 | DOM mínimo, episódio fictício | 579594f + alterações locais | data exibida no link e frase anterior reproduzida | 0,22 s | R$ 0 | F11-02, F3 (C) |
| 04/12 22:47 | Playwright, listagem local | 579594f + alterações locais | 28 cenários listados. O cenário de retorno aguarda o Chromium externo | 2,13 s | R$ 0 | F11-02, falha esperada para a frase |
| 04/12 22:53 | contínuo :8838 | c640492 | 24 ok, 0 falhas, 4 pulados | 64 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 22:53 | Playwright, listagem local | c640492 + alterações locais | 28 cenários listados | 1,70 s | R$ 0 | F11-02, falha esperada restrita à frase anterior |
| 04/12 22:54 | TestClient em memória, IA falsa | c640492 + alterações locais | 4/4 checagens de pressão, fila e histórico em novas leituras do episódio | 1,31 s | R$ 0 | nenhum bug novo |
| 04/12 23:01 | Playwright, listagem local | `d393e27` + alterações locais | 28 cenários listados. Reabertura do link antes da publicação aguarda Chromium externo | nenhum bug novo | 1,81 s | R$ 0 |
| 04/12 23:02 | TestClient em memória, IA falsa | `d393e27` + alterações locais | 4/4 verificações de acesso à orientação aprovada antes e depois da publicação | nenhum bug novo | 1,23 s | R$ 0 |
| 04/12 23:07 | Playwright, listagem local | `0ab4db3` + alterações locais | 28 cenários listados. Sessão nova e tira-dúvidas aguardam Chromium externo | nenhum bug novo | 2,74 s | R$ 0 |
| 04/12 23:08 | TestClient em memória, IA falsa | `0ab4db3` + alterações locais | 4/4 checagens da publicação e do tira-dúvidas, com citação literal | nenhum bug novo | 1,30 s | R$ 0 |
| 04/12 23:09 | contínuo :8838 | 82be46a | 24 ok, 0 falhas, 4 pulados | 66 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 23:16 | Playwright, listagem local | 82be46a + alterações locais | 28 cenários listados | nenhum bug novo | 2,54 s | R$ 0 |
| 04/12 23:16 | TestClient em memória, IA falsa | 82be46a + alterações locais | 4/4 checagens de publicação e tira-dúvidas, incluindo o bloqueio de fonte inventada | nenhum bug novo | 0,51 s | R$ 0 |
| 04/12 23:21 | Playwright, listagem local | d5ecb67 + alterações locais | 28 cenários listados. Alarme no tira-dúvidas aguarda Chromium externo | nenhum bug novo | 3,90 s | R$ 0 |
| 04/12 23:22 | TestClient em memória, IA falsa | d5ecb67 + alterações locais | 4/4 checagens do tira-dúvidas. O alarme devolveu 192 com zero chamadas ao provedor e a auditoria omitiu a pergunta | nenhum bug novo | 1,33 s | R$ 0 |
| 04/12 23:26 | contínuo :8838 | b73b87b | 24 ok, 0 falhas, 4 pulados | 66 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 23:30 | TestClient em memória, IA falsa | `b73b87b` + alterações locais | 4/4 checagens de invalidação, nova aprovação, link e auditoria | nenhum bug novo | 1,11 s | R$ 0 |
| 04/12 23:30 | Playwright, listagem local | `b73b87b` + alterações locais | 28 cenários listados. Etapa de nova aprovação aguarda a 8838 | nenhum bug novo | 1,68 s | R$ 0 |
| 04/12 23:37 | TestClient em memória, IA falsa | `4b3a65b` + alterações locais | 4/4 checagens de publicação, reenvio, link e auditoria | nenhum bug novo | 1,73 s | R$ 0 |
| 04/12 23:37 | DOM mínimo, temporizadores controlados | `4b3a65b` + alterações locais | 3/3 checagens de espera, chegada, anúncio e foco | nenhum bug novo | 0,16 s | R$ 0 |
| 04/12 23:38 | Playwright, listagem local | `4b3a65b` + alterações locais | 28 cenários listados. Anúncio e reenvio aguardam Chromium externo | F11-02 segue como falha esperada | 2,18 s | R$ 0 |
| 04/12 23:42 | contínuo :8838 | 6bd855d | 24 ok, 0 falhas, 4 pulados | 65 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 04/12 23:44 | TestClient em memória, IA falsa | `6bd855d` + alterações locais | 4/4 checagens de revogação, bloqueio de áudio, encerramento manual e auditoria | nenhum bug novo | 0,09 s | R$ 0 |
| 04/12 23:45 | Playwright, listagem local | `6bd855d` + alterações locais | 29 cenários listados. Revogação aguarda Chromium externo | F11-02 segue como falha esperada | 1,58 s | R$ 0 |
| 04/12 23:58 | contínuo :8838 | ee8fec9 | 25 ok, 0 falhas, 4 pulados | 76 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 05/12 00:14 | contínuo :8838 | 5f73435 | 25 ok, 0 falhas, 4 pulados | 72 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 05/12 00:30 | contínuo :8838 | e2af294 | 24 ok, 1 falhas, 4 pulados | 90 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 05/12 00:47 | contínuo :8838 | 020527c | 25 ok, 0 falhas, 4 pulados | 78 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 05/12 01:03 | contínuo :8838 | a7a8b05 | 25 ok, 0 falhas, 4 pulados | 84 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 05/12 01:19 | contínuo :8838 | 7a40b5b | 25 ok, 0 falhas, 4 pulados | 81 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 05/12 01:22 | TestClient, IA falsa | `7a40b5b` + alterações locais | 4/4 checagens de check-in e painel com teto atingido | Nenhum bug novo | 1,50 s | R$ 0 |
| 05/12 01:22 | Playwright, listagem padrão | `7a40b5b` + alterações locais | 29 testes listados | Execução no Chromium externo pendente | 2,14 s | R$ 0 |
| 05/12 01:22 | Playwright, listagem M4 teto | `7a40b5b` + alterações locais | 1 teste listado | Ensaio do perfil teto em Chromium externo pendente | 1,94 s | R$ 0 |
| 05/12 01:29 | Playwright, listagem padrão | `19dde31` + alterações locais | 29 testes listados | Novos passos aguardam a 8838 | 3,66 s | R$ 0 |
| 05/12 01:29 | TestClient, IA falsa, primeira tentativa | `19dde31` + alterações locais | 2/4 checagens concluídas | A codificação da entrada do PowerShell alterou a frase usada na asserção | 1,94 s | R$ 0 |
| 05/12 01:29 | TestClient, IA falsa, repetição | `19dde31` + alterações locais | 4/4 checagens de avaliação, painel e publicação | Nenhum bug novo | 0,58 s | R$ 0 |
| 05/12 01:35 | TestClient em memória, IA falsa | `088263b` + alterações locais | 9/9 checagens de acesso à fila e ao painel | Nenhum bug novo | 0,54 s | R$ 0 |
| 05/12 01:35 | Playwright, primeira listagem | `088263b` + alterações locais | 0/29 listados | O PowerShell bloqueou o lançador npx.ps1 antes de iniciar | 0,29 s | R$ 0 |
| 05/12 01:35 | Playwright, listagem com npx.cmd | `088263b` + alterações locais | 29 testes listados | Novas checagens de teclado aguardam o Chromium externo | 3,04 s | R$ 0 |
| 05/12 01:36 | contínuo :8838 | 088263b | 24 ok, 1 falhas, 4 pulados | 84 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 05/12 01:41 | Playwright, listagem padrão | `6511403` + alterações locais | 29 testes listados | A correção da teleconsulta aguarda Chromium externo | 2,25 s | R$ 0 |
| 05/12 01:41 | Verificação do monitor em Node | `6511403` + alterações locais | 3/3 checagens OK | Navegação e erro de leitura simulados | 0,53 s | R$ 0 |
| 05/12 01:48 | Playwright, listagem padrão | `86c9b3f` + alterações locais | 29 testes listados | Aguardando a próxima execução externa | 2,25 s | R$ 0 |
| 05/12 01:48 | TestClient em memória, IA falsa | `86c9b3f` + alterações locais | 4/4 checagens OK | Fila autenticada e avaliação isolada por UBS e momento | 0,70 s | R$ 0 |
| 05/12 01:48 | Verificação do login em Node | `86c9b3f` + alterações locais | 3/3 checagens OK | Respostas de fila e painel simuladas | 0,01 s | R$ 0 |
| 05/12 01:52 | contínuo :8838 | cfffdd8 | 25 ok, 0 falhas, 4 pulados | 78 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 05/12 01:55 | Playwright, listagem padrão | `cfffdd8` + alterações locais | 29 testes listados | Recusa de aprovação com pendência aguarda Chromium externo | 2,01 s | R$ 0 |
| 05/12 01:55 | TestClient em memória, IA falsa | `cfffdd8` + alterações locais | 4/4 checagens de aprovação | Nenhum bug novo | 1,27 s | R$ 0 |
| 05/12 02:02 | Playwright, listagem padrão | `339f219` + alterações locais | 29 testes listados | Aprovação e reenvio após “Piorei” aguardam Chromium externo | 2,05 s | R$ 0 |
| 05/12 02:02 | TestClient com IA falsa, primeira tentativa | `339f219` + alterações locais | 2/4 checagens concluídas | Campo incorreto da resposta da fila no ensaio | 1,94 s | R$ 0 |
| 05/12 02:02 | TestClient com IA falsa, repetição | `339f219` + alterações locais | 4/4 checagens OK | Nenhum bug novo | 1,20 s | R$ 0 |
| 05/12 02:08 | Playwright, listagem padrão | `924994d` + alterações locais | 29 testes listados | Atualização do painel aguarda o Chromium externo | 2,80 s | R$ 0 |
| 05/12 02:09 | TestClient em memória, IA falsa | `924994d` + alterações locais | 7/7 checagens OK | Supressão até quatro respostas, 60% com cinco e isolamento por UBS | 1,09 s | R$ 0 |
| 05/12 02:09 | Playwright, listagem final | `924994d` + alterações locais | 29 testes listados | Atualização do painel aguarda o Chromium externo | 4,45 s | R$ 0 |
| 05/12 02:09 | contínuo :8838 | 924994d | 25 ok, 0 falhas, 4 pulados | 94 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 05/12 02:16 | Playwright, listagem padrão | `ec4cb16` + alterações locais | 29 testes listados | Novas asserções aguardam Chromium externo | 2,49 s | R$ 0 |
| 05/12 02:16 | TestClient em memória, IA falsa | `ec4cb16` + alterações locais | 5/5 checagens OK | Acesso médico, bloqueio ao paciente e auditoria da avaliação | 1,80 s | R$ 0 |
| 05/12 02:22 | TestClient em memória, IA falsa, primeira tentativa | `4260a38` + alterações locais | 4/4 checagens da avaliação OK | A comparação do diagnóstico incluiu o horário gerado a cada leitura | 2,33 s | R$ 0 |
| 05/12 02:22 | Playwright, listagem padrão | `4260a38` + alterações locais | 29 testes listados | — | 2,76 s | R$ 0 |
| 05/12 02:22 | Playwright, listagem de resiliência | `4260a38` + alterações locais | 2 testes listados | — | 2,72 s | R$ 0 |
| 05/12 02:23 | TestClient em memória, teto de IA zerado | `4260a38` + alterações locais | 4/4 checagens OK | Nenhum bug novo | 2,09 s | R$ 0 |
| 05/12 02:23 | Playwright, listagem padrão final | `4260a38` + alterações locais | 29 testes listados | Aguardando Chromium externo | 2,60 s | R$ 0 |
| 05/12 02:23 | Playwright, listagem final com filtro M4 teto | `4260a38` + alterações locais | 1 teste listado | Ensaio do perfil teto em Chromium externo pendente | 2,48 s | R$ 0 |
| 05/12 02:25 | contínuo :8838 | f72da71 | 25 ok, 0 falhas, 4 pulados | 83 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 05/12 02:29 | Playwright, listagem padrão | `f72da71` + alterações locais | 29 testes listados | — | 3,19 s | R$ 0 |
| 05/12 02:29 | TestClient em memória, IA falsa, primeira tentativa | `f72da71` + alterações locais | 0/10 checagens concluídas | A aprovação recusou o texto sintético sem a seção de alerta | 3,80 s | R$ 0 |
| 05/12 02:29 | Playwright, listagem padrão final | `f72da71` + alterações locais | 29 testes listados | As novas checagens aguardam Chromium externo | 3,66 s | R$ 0 |
| 05/12 02:30 | TestClient em memória, IA falsa, repetição | `f72da71` + alterações locais | 10/10 checagens OK | Acesso por perfil e UBS, orientação antes e depois de publicar | 0,73 s | R$ 0 |
| 05/12 02:38 | TestClient em memória, IA falsa | `3123916` + alterações locais | 11/11 checagens OK | Falha de publicação, nova tentativa com a mesma chave e auditoria. Nenhum bug novo. | 1,80 s | R$ 0 |
| 05/12 02:39 | Playwright, listagem padrão final | `3123916` + alterações locais | 29 testes listados | A recuperação da publicação aguarda o Chromium externo | 2,74 s | R$ 0 |
| 05/12 02:42 | contínuo :8838 | 7fe058b | 25 ok, 0 falhas, 4 pulados | 85 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 05/12 02:44 | Playwright, listagem padrão | `7fe058b` + alterações locais | 29 testes listados | Aguardando Chromium externo | 2,84 s | R$ 0 |
| 05/12 02:45 | TestClient em memória, IA falsa, primeira tentativa | `7fe058b` + alterações locais | 0/20 checagens concluídas | Login recusado antes de configurar o PIN sintético no processo | 2,05 s | R$ 0 |
| 05/12 02:45 | TestClient em memória, IA falsa, repetição | `7fe058b` + alterações locais | 20/20 checagens OK | Permissões de publicação e ordem da auditoria, com e sem falha simulada. Nenhum bug novo. | 1,29 s | R$ 0 |
| 05/12 02:50 | Playwright, listagem padrão | `8a6a84d` + alterações locais | 29 testes listados | As novas verificações aguardam Chromium externo | 4,13 s | R$ 0 |
| 05/12 02:52 | TestClient em memória, IA falsa | `8a6a84d` + alterações locais | E-mail e auditoria OK | HTTP 409 antes de publicar e para a versão anterior, HTTP 503 para a versão publicada sem SMTP e uma visualização após três aberturas. Nenhum bug novo. | 1,73 s | R$ 0 |
| 05/12 ~02:57 | Playwright, listagem padrão | `b0bdc0b` + alterações locais | 29 testes listados | Verificação no Chromium externo pendente | 3,45 s | R$ 0 |
| 05/12 ~02:58 | TestClient em memória, IA falsa, primeira tentativa | `b0bdc0b` + alterações locais | 0/9 checagens concluídas | O servidor recusou a origem pública sintética HTTP fora de loopback ao gerar o link | 2,61 s | R$ 0 |
| 05/12 02:59 | TestClient em memória, IA falsa, repetição com origem loopback | `b0bdc0b` + alterações locais | 9/9 checagens OK | Dois links distintos, orientação só após publicar, `no-store` e auditoria sem tokens com uma visualização | 1,14 s | R$ 0 |
| 05/12 02:58 | contínuo :8838 | b0bdc0b | 25 ok, 0 falhas, 4 pulados | 91 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 05/12 03:15 | contínuo :8838 | 20bccaa | 25 ok, 0 falhas, 4 pulados | 100 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 05/12 03:31 | contínuo :8838 | 20bccaa | 25 ok, 0 falhas, 4 pulados | 93 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 05/12 03:48 | contínuo :8838 | 20bccaa | 25 ok, 0 falhas, 4 pulados | 86 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 05/12 04:04 | contínuo :8838 | 20bccaa | 25 ok, 0 falhas, 4 pulados | 205 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 05/12 04:23 | contínuo :8838 | 20bccaa | 25 ok, 0 falhas, 4 pulados | 139 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 05/12 04:40 | contínuo :8838 | 20bccaa | 24 ok, 1 falhas, 4 pulados | 202 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 05/12 04:59 | contínuo :8838 | 20bccaa | 25 ok, 0 falhas, 4 pulados | 89 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 05/12 05:15 | contínuo :8838 | 20bccaa | 25 ok, 0 falhas, 4 pulados | 89 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 05/12 05:32 | contínuo :8838 | 20bccaa | 25 ok, 0 falhas, 4 pulados | 73 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 05/12 05:48 | contínuo :8838 | 20bccaa | 25 ok, 0 falhas, 4 pulados | 80 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 05/12 06:04 | contínuo :8838 | 20bccaa | 25 ok, 0 falhas, 4 pulados | 80 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 05/12 06:20 | contínuo :8838 | 20bccaa | 25 ok, 0 falhas, 4 pulados | 77 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 05/12 06:37 | contínuo :8838 | 20bccaa | 25 ok, 0 falhas, 4 pulados | 89 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
| 05/12 06:53 | contínuo :8838 | 20bccaa | 25 ok, 0 falhas, 4 pulados | 75 s | R$ 0 | ver E2E_ULTIMA_EXECUCAO.md |
