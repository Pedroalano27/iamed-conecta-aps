# Log do agente E2E (Codex, frente F11)

## Rodada 1 — 2026-12-04 10:01
- Feito: pacote Playwright isolado, servidor de teste na 8830 e microfone sintético → `base/web/acolhe/tests/e2e/playwright.config.js:19`. Cenário da sala de espera até a publicação, com os dois consentimentos, dois rascunhos com evidência e SMTP indisponível → `teleconsulta.js:98`. V4 com amostras de 60 s para vídeo 640×480 e só áudio → `specs/consumo.spec.js:46`.
- Execuções: 8830 → 0/3 testes iniciados (`spawn EPERM`, última tentativa 0,9 s, R$ 0). A listagem descobriu os três testes. Fixture de caso elegível, login, sala e link sem orientação validados por HTTP. Sem capturas da jornada, medições V4 ou execução nas instâncias real e online.
- Bugs registrados: nenhum. A falha é do ambiente de execução. Os dois temporários inacessíveis apontados pela F6 foram movidos junto com o diretório de ensaio para `.browsers/estado-temporario-rodada-1`, ignorado pelo Git e pela coleta. A coleta normal de `base` voltou a encontrar 319 testes.
- Testes do laço: linha de base com 312 aprovados e rodada com 319 aprovados usando temporários isolados e criação de diretório compatível com a sandbox do Windows. Contratos 5 OK · fluxos 12 grupos OK na 8832. Servidores de ensaio encerrados.
- Próximo na fila: executar a teleconsulta e V4 em ambiente que permita os processos do Chromium e então implementar M4 para IA indisponível e teto, além do alarme imediato. TURN forçado aguarda URL HTTPS e coordenação com a F10.

## Rodada 2 — 2026-12-04 10:12
- Feito: teste Playwright do primeiro alarme em desktop e em celular 360×740 com toque, com conferência do `tel:192` antes do envio e do registro com relato vazio → `base/web/acolhe/tests/e2e/specs/alarme.spec.js:9` e `acolhimento.js:38`. M4 em dois perfis locais, provedor sintético fora do ar e teto real zerado → `servidor_resiliencia.py:8` e `specs/resiliencia.spec.js:12`. Os testes conferem que a primeira fala permanece no campo de texto e que a enfermagem recebe o relato para revisão manual.
- Execuções: 8830 Playwright → 0/7 cenários iniciados nas três seleções finais (`spawn EPERM`, 0,56 s + 0,49 s + 0,49 s, R$ 0). Sete testes descobertos, sem capturas ou medições V4. Verificação independente por HTTP na 8830 → 2/2 perfis M4 aprovados (queda 3,67 s, teto 1,16 s, R$ 0). Alvos 8835 e online sem execução. Servidores locais de ensaio encerrados.
- Bugs registrados: nenhum confirmado no produto. A sessão Windows bloqueou subprocessos Node com pipes ou IPC também numa checagem isolada.
- Testes do laço: pytest 332 aprovados em 26,92 s · contratos 5 OK · fluxos 12 grupos OK na 8832. A tentativa anterior de pytest falhou em um teste de teleconsulta por `WinError 10055` ao abrir um socket interno do Python e passou na repetição. Os temporários ficaram isolados em `.browsers/`.
- Próximo na fila: executar os sete testes em um ambiente com workers Playwright e Chromium, obter os números V4 e automatizar o acolhimento típico. TURN forçado aguarda URL HTTPS e coordenação com a F10.

## Rodada 13 — 2026-12-04 12:17
- Feito: cenário 5 cobre fila da própria UBS, parâmetro `ubs` de outra unidade e resposta 404 ao abrir o caso de fora → `base/web/acolhe/tests/e2e/specs/equipe.spec.js:41`. Cenário 6 confere o total de acolhimentos e a espera por prioridade do painel com a fila da enfermagem → `base/web/acolhe/tests/e2e/specs/equipe.spec.js:63`. A configuração agora recusa a porta 8790 antes de iniciar a suíte → `base/web/acolhe/tests/e2e/playwright.config.js:14`.
- Execuções: 8830 Playwright, 0/11 iniciados (`spawn EPERM`, 1,54 s, R$ 0). Checagem por HTTP na 8830, 2/2 aprovadas (0,19 s, R$ 0). A listagem encontrou os 11 testes e confirmou o bloqueio da porta 8790 sem contato com o serviço. Servidor próprio da 8830 encerrado. A rodada ficou sem Chromium, capturas ou medição V4. A 8835 ficou sem uso e a F10 ainda não informou uma URL de ensaio.
- Bugs registrados: nenhum reproduzido no produto. O `ECONNREFUSED` da rodada anterior na 8832 não se repetiu com o servidor de verificação respondendo a `/api/saude`. O processo da 8832 já estava ativo quando tentei iniciá-lo e permaneceu sob controle do laço.
- Testes do laço: pytest 340 aprovados em 55,45 s após isolar os temporários em `.browsers/` e ajustar, só no processo de teste, o modo de criação desses diretórios no Windows. A primeira tentativa teve erros `WinError 5` nas fixtures temporárias. Contratos 5 OK · fluxos 12 grupos OK na 8832.
- Próximo na fila: rodar os 11 testes no Chromium, conferir as capturas e medir o consumo V4. TURN forçado aguarda a URL HTTPS e coordenação com a F10.

## Rodada 14 — 2026-12-04 12:24
- Feito: o coletor aceita um único `401` da sondagem anônima da fila antes do login e continua registrando os demais `401` e `5xx` inesperados → `base/web/acolhe/tests/e2e/teleconsulta.js:8`. A teleconsulta entra como médico pela fila e abre o caso com a sessão estabelecida → `teleconsulta.js:82`. O acolhimento encontra o botão pelo `data-action` dentro do card e continua conferindo `aria-pressed` → `specs/acolhimento.spec.js:63`.
- Execuções: listagem Playwright encontrou 11 cenários (2,38 s, R$ 0). Sintaxe dos dois arquivos e cinco grupos de eventos simulados do coletor verificados localmente. Execução no Chromium encaminhada ao Claude fora do sandbox. Sem capturas, medição V4 ou execução na 8835 e online nesta rodada.
- Bugs registrados: F11-01, F4, C. O marcador visual “✓” entra no nome acessível de “Confirmar”. Nota encaminhada ao Claude para repasse ao Bruno.
- Testes do laço: pytest 342 aprovados em 31,02 s · contratos 5 OK · fluxos 12 grupos OK na 8832. A primeira execução teve uma falha em `test_eval_conversa.py:217` (`KeyError: 'por_grupo'`), registrada para F5 e resolvida na repetição completa. Servidor próprio da 8832 encerrado.
- Próximo na fila: conferir o resultado da rodada Playwright do Claude e as capturas de teleconsulta e acolhimento. Medir V4 com os dois modos. TURN forçado aguarda URL HTTPS e coordenação com F10.

## Rodada 15 — 2026-12-04 12:44
- Feito: o navegador do paciente pode receber um 409 terminal na sinalização durante o encerramento. A suíte tolera uma única resposta ao GET de sinal após o POST de encerramento e confere a mensagem “A sala de vídeo está fechada.”; 409 de sinal antes do encerramento, de POST ou repetido continua falhando → `base/web/acolhe/tests/e2e/teleconsulta.js:42`. O novo cenário “Prefiro que a equipe me ligue” cobre cancelamento, envio das respostas já dadas sem relato ou conversa, link pessoal e tarefa na enfermagem → `base/web/acolhe/tests/e2e/specs/equipe.spec.js:96`.
- Execuções: 8838 do laço externo, antes das mudanças → 6 passaram, 1 falhou no console da teleconsulta e 4 foram pulados (52 s, R$ 0). As capturas dessa execução chegaram a “Piorei” e ao caso de volta na fila. Nesta rodada, Playwright listou 12 testes (cerca de 2,6 s, R$ 0), nove verificações simuladas do coletor passaram e a API em memória confirmou a tarefa de ligação e os estados da sinalização (2/2, cerca de 2,3 s, R$ 0). As mudanças aguardam Chromium no laço externo. Sem execução na 8835 ou no online e sem medição V4.
- Bugs registrados: nenhum novo. A observação de console da F3 (gravidade C) já está na lista e corresponde ao retorno terminal previsto pela API. Sem nova marcação de falha esperada do fluxo.
- Testes do laço: pytest 346 aprovados em 28,37 s · 5 contratos OK · 12 grupos de fluxos OK na 8832. A primeira execução do pytest acusou `WinError 5` nas fixtures temporárias. A repetição ficou verde com os temporários isolados em `.browsers/` e o ajuste de permissões limitado ao processo de teste. Servidor próprio da 8832 encerrado.
- Próximo na fila: conferir o novo resultado da 8838 e cobrir “Foi fácil?” quando a tela entrar. V4 aguarda execução externa dedicada. TURN forçado aguarda a URL HTTPS de ensaio e coordenação com a F10.


## Rodada 20 — 2026-12-04 17:20
- Feito: o caso publicado sai da fila ativa do médico e da enfermagem, aparece no Acompanhamento e preserva as orientações publicadas. O resumo salvo fica no registro do médico e uma nova abertura de sala recebe 409 → base/web/acolhe/tests/e2e/teleconsulta.js:298. O fluxo usa o caso de 180 dias sem consulta presencial, confere a orientação de acompanhamento no rascunho e no link do paciente só após publicação, e mantém o check-in “Piorei” → base/web/acolhe/tests/e2e/teleconsulta.js:198. O ensaio de e-mail na 8838 cobre o 503 por falta de SMTP, a publicação das orientações no link e a alternativa “Escrever e-mail pelo meu aplicativo” no caso, com mensagem genérica e sem link pessoal → base/web/acolhe/tests/e2e/specs/teleconsulta.spec.js:34 e base/web/acolhe/tests/e2e/servidor_e2e.py:11. O coletor aceita uma mensagem de console por POST com falha esperada e continua sinalizando 5xx inesperados → base/web/acolhe/tests/e2e/teleconsulta.js:10.
- Execuções: laço externo 8838 às 17h20, antes destas mudanças → 8 aprovados, 0 falhas, 4 pulados (54 s, R$ 0). Listagem Playwright → 13 testes descobertos (2,02 s). API em memória → 3/3 verificações (0,57 s). Coletor → 5/5 grupos de eventos simulados. Ensaios locais com custo de R$ 0. A confirmação da interface e as novas capturas aguardam o laço externo. Sem execução na 8835, no online ou da medição V4.
- Bugs registrados: nenhum novo.
- Testes do laço: pytest 379 aprovados em 35,99 s · contratos 5 OK · fluxos 12 grupos OK na 8832. O servidor próprio da 8832 foi encerrado.
- Próximo na fila: conferir na 8838 os cenários de pós-teleconsulta e e-mail. Em seguida, cobrir os dados agregados da aba Diagnóstico do território. “Foi fácil?” aguarda a tela do paciente. V4 e TURN seguem na fila de ensaios externos.

## Rodada 21 — 2026-12-04 17:30
- Feito: o novo cenário abre o Diagnóstico do território usando o teclado, confere o aviso de dados sintéticos, a tabela de C5 e a exibição de “<5” para poucos casos. Verifica na resposta da API e na tela a ausência de identificadores do episódio e dos dados sintéticos cadastrados → base/web/acolhe/tests/e2e/specs/equipe.spec.js:123. O cenário de API usa dois pacientes da mesma UBS para conferir que cada link só lê o próprio episódio, que o check-in fica no caso certo e que a fila exige sessão de equipe → base/web/acolhe/tests/e2e/specs/equipe.spec.js:66.
- Execuções: último relatório externo da 8838 (17h20, anterior à rodada) → 8 aprovados, 0 falhas e 4 pulados (54 s, R$ 0). Playwright → 15 testes listados (2,15 s). O runner local foi bloqueado por spawn EPERM ao criar o worker do teste só de API. O mesmo cenário e as verificações dos agregados passaram por chamadas diretas à 8832 (2/2, 0,10 s, R$ 0). A interação pelo teclado, a renderização e a captura do novo cenário aguardam o laço externo. Sem execução na 8835, no online ou da medição V4.
- Bugs registrados: nenhum novo.
- Testes do laço: pytest 379 aprovados em 36,93 s · 5 contratos OK · 12 grupos de fluxos OK na 8832. Servidor de teste encerrado e porta 8832 conferida.
- Próximo na fila: conferir a próxima execução da 8838, incluindo pós-teleconsulta, e-mail e território. Iniciar as verificações automatizadas de acessibilidade. “Foi fácil?” e o bloco de custo de IA aguardam as telas correspondentes. V4 e TURN seguem pendentes de ensaio externo.

## Rodada 22 — 2026-12-04 17:38
- Feito: incluí auditorias axe de WCAG A e AA a 360×740 no início, guia, pergunta do acolhimento, Meu atendimento, fila, revisão do caso, teleconsulta e painel. Os testes capturam cada estado e falham se encontrarem violações sérias ou críticas, incluindo contraste e nome acessível → base/web/acolhe/tests/e2e/specs/acessibilidade.spec.js:8. A auditoria do guia usa as fontes de fallback para rodar sem depender do CDN. Incluí um cenário que usa Tab e Enter para passar pelo atalho de conteúdo e pelo link do SAMU, conferir foco visível e abrir o acolhimento → base/web/acolhe/tests/e2e/specs/acessibilidade.spec.js:71.
- Execuções: laço externo na 8838 às 17h36, antes da rodada → 11 aprovados, 0 falhas, 4 pulados (51 s, R$ 0). Listagem Playwright → 19 testes listados (2,18 s). HTTP direto na 8832 → oito páginas e o episódio sintético acessíveis (0,15 s, R$ 0). Na primeira sondagem, usei um estado de fila como expectativa da API do paciente. A repetição confirmou o estado `em_revisao` consumido pela tela. As auditorias, a navegação por teclado e as capturas novas aguardam o laço externo. Sem ensaio na 8835, online, V4 ou TURN.
- Bugs registrados: nenhum novo.
- Testes do laço: pytest 379 aprovados em 35,42 s · 5 contratos OK · 12 grupos de fluxos OK na 8832. Temporários do pytest isolados na pasta ignorada do E2E. Servidor próprio encerrado e porta 8832 conferida.
- Próximo na fila: conferir as auditorias no próximo resultado da 8838 e reproduzir eventuais violações antes de encaminhá-las. Estender a verificação por teclado ao alarme. “Foi fácil?” e o bloco de custo de IA aguardam as telas correspondentes.

## Rodada 23 — 2026-12-04 17:45
- Feito: às 360×740, o novo cenário usa Tab e Enter nas perguntas de alarme, confere o foco no título “Ligue 192 agora” e no link `tel:192` com contorno visível, registra a resposta pelo teclado e verifica o tráfego da API → base/web/acolhe/tests/e2e/specs/acessibilidade.spec.js:99. O cenário de API usa relato sintético que nega a falta de ar e pede prioridade programada: confirma o 192 na resposta inicial, na revisão após a extração sintética do sinal negado e no link pessoal → base/web/acolhe/tests/e2e/specs/equipe.spec.js:91.
- Execuções: laço externo na 8838 às 17h36, antes da rodada → 11 aprovados, 0 falhas, 4 pulados (51 s, R$ 0). Playwright → 21 testes listados (2,35 s). API direta na 8832 → 1/1 (0,06 s, R$ 0). A navegação por teclado e suas capturas aguardam o Chromium externo. Sem execução na 8835, no online, de V4 ou de TURN.
- Bugs registrados: nenhum novo.
- Testes do laço: pytest 379 aprovados em 33,72 s após ajustar a criação dos temporários da rodada no processo de teste para contornar `WinError 5` do sandbox. 5 contratos OK · 12 grupos de fluxos OK na 8832. Servidor de teste encerrado e porta conferida sem processo em escuta.
- Próximo na fila: conferir auditorias axe e navegação por teclado na próxima execução da 8838. “Foi fácil?” e o bloco de custo de IA aguardam as telas correspondentes.

## Rodada 24 — 2026-12-04 17:52
- Feito: atualizei a asserção da teleconsulta para a redação atual da consulta presencial na UBS. O cenário continua exigindo a orientação no rascunho do caso de 180 dias e no link do paciente após publicação → base/web/acolhe/tests/e2e/teleconsulta.js:8. No cenário de e-mail sem SMTP, a asserção agora confirma o aviso visível de que o envio automático está desativado, além do 503 e da alternativa sem informação clínica ou link pessoal → base/web/acolhe/tests/e2e/specs/teleconsulta.spec.js:50.
- Execuções: laço externo na 8838 às 17h52, antes dos ajustes → 15 aprovados, 2 falhas de texto e 4 pulados (67 s, R$ 0). As auditorias axe e a navegação por teclado passaram nessa execução. As duas expressões ajustadas passaram contra as capturas da 8838 e rejeitaram controles negativos (2/2, 0,18 s, R$ 0). Playwright → 21 testes listados, com sintaxe conferida (4,04 s, R$ 0). A execução dos ajustes no Chromium aguarda o laço externo. Sem execução na 8835, no online, de V4 ou de TURN.
- Bugs registrados: nenhum novo. As capturas confirmam que os dois comportamentos esperados estavam presentes.
- Testes do laço: pytest 379 aprovados em 37,10 s · 5 contratos OK · 12 grupos de fluxos OK na 8832. Temporários e auditoria do pytest isolados na pasta ignorada do E2E. Servidor encerrado e porta 8832 conferida.
- Próximo na fila: conferir os dois cenários corrigidos na próxima execução da 8838. “Foi fácil?” no acolhimento e o cartão de custo de IA aguardam as telas correspondentes.

## Rodada 25 — 2026-12-04 18:03
- Feito: o cenário do diagnóstico do território envia uma nota sintética de “Foi fácil?” pela API do paciente e confere que tanto a contagem quanto o percentual aparecem como `<5`, sem identificador nem token do episódio nos agregados → base/web/acolhe/tests/e2e/specs/equipe.spec.js:162. A teleconsulta confere a resposta da API pelo link gerado no vídeo em três momentos: rascunho, aprovação e publicação. A API recusa dúvidas com 409 antes de publicar e depois entrega apenas o texto aprovado e a data da orientação, sem resumo nem transcrição → base/web/acolhe/tests/e2e/teleconsulta.js:264.
- Execuções: Playwright → 21 testes listados em 2,06 s. TestClient com IA falsa → 2/2 checagens de API aprovadas em 0,13 s. Custo R$ 0. O último resultado da 8838 ainda é o das 17h52 (15 aprovados, 2 falhas de texto, 4 pulados), anterior aos ajustes da rodada 24. A validação em Chromium das duas rodadas aguarda o laço externo. Sem execução na 8835, no online, de V4 ou de TURN.
- Bugs registrados: nenhum novo.
- Testes do laço: pytest 379 aprovados em 34,42 s · 5 contratos OK · 12 grupos de fluxos OK na 8832. Temporários e auditoria do pytest isolados na pasta ignorada do E2E. Servidor próprio encerrado e porta 8832 conferida.
- Próximo na fila: conferir teleconsulta, e-mail sem SMTP e a avaliação agregada na próxima 8838. O controle “Foi fácil?” no fim do acolhimento e o cartão de custo de IA ainda aguardam as telas correspondentes.


## Rodada 26 — 2026-12-04 18:06
- Feito: o cenário da teleconsulta confirma que a API publicou a mesma versão que seria enviada por e-mail. No ensaio sem SMTP, exige 503, aviso de que a orientação já está no link e acesso pelo paciente → base/web/acolhe/tests/e2e/teleconsulta.js:299. A auditoria do caso precisa registrar o descarte das duas trilhas, o resumo salvo e a versão publicada, sem nome, e-mail, token, textos clínicos ou registro de e-mail enviado quando o SMTP falha → base/web/acolhe/tests/e2e/teleconsulta.js:365.
- Execuções: laço externo na 8838 às 18h08 → 17 aprovados, 0 falhas e 4 pulados (52 s, R$ 0). Essa execução confirmou as rodadas 24 e 25. Playwright local → 21 testes listados (1,96 s). TestClient com IA e ASR falsos → 2/2 checagens de API aprovadas para a publicação com SMTP 503 e a privacidade da auditoria (0,58 s, R$ 0). Os passos novos em Chromium aguardam a próxima execução externa.
- Bugs registrados: nenhum novo.
- Testes do laço: pytest 379 aprovados em 35,72 s · 5 contratos OK · 12 grupos de fluxos OK na 8832. Temporários e auditoria do pytest isolados na pasta ignorada do E2E. Servidor da 8832 encerrado e porta conferida.
- Próximo na fila: confirmar os passos novos na 8838. Adaptar Tab, axe e o caminho da UBS Norte assim que a nova entrada do PR #28 chegar à branch de rodadas. “Foi fácil?” no acolhimento e o cartão de custo de IA seguem aguardando as telas correspondentes. Sem execução na 8835, no online, de V4 ou de TURN.

## Rodada 27 — 2026-12-04 18:22
- Feito: substituí o teste de Tab que ainda procurava “Sou paciente”. A 360×740, os cenários conferem a ordem do foco, a busca por Vila Aurora, a seleção da UBS Norte pelo teclado e a entrada direta pelo link da unidade → base/web/acolhe/tests/e2e/specs/acessibilidade.spec.js:84. A auditoria axe agora cobre a escolha da UBS, o cartão aberto por `?ubs=norte` e a entrada da equipe com o link para divulgar → base/web/acolhe/tests/e2e/specs/acessibilidade.spec.js:19. O acolhimento guiado no desktop começa pelo link da UBS Norte e confere o envio, a fila da Norte e a ausência do mesmo caso na fila do Centro, sob outra sessão de enfermagem → base/web/acolhe/tests/e2e/specs/acolhimento.spec.js:26 e :138.
- Execuções: laço externo na 8838 às 18h23, com o código anterior aos ajustes → 16 aprovados, 1 falha no seletor antigo e 4 pulados (61 s, R$ 0). Os passos da rodada 26 passaram. Playwright local → 22 testes listados (1,84 s, R$ 0). TestClient com IA falsa → 2/2 checagens de API aprovadas para o bairro da UBS Norte e o isolamento nas filas (0,06 s, R$ 0). Tab, axe e a jornada nova em Chromium aguardam o próximo laço externo. Sem execução na 8835, no online, de V4 ou de TURN.
- Bugs registrados: nenhum novo. A falha da 8838 veio do seletor da entrada antiga.
- Testes do laço: pytest 382 aprovados em 32,17 s · 5 contratos OK · 14 grupos de fluxos OK na 8832. Temporários e auditoria do pytest isolados na pasta ignorada do E2E. Servidor da 8832 encerrado e porta conferida.
- Próximo na fila: conferir Tab, axe e o caminho da UBS Norte na próxima execução da 8838. “Foi fácil?” no acolhimento e o cartão de custo de IA aguardam as telas correspondentes.

## Rodada 34 — 2026-12-04 22:23
- Feito: a jornada médica parte da fila e da revisão do caso, cola 15.266 caracteres sintéticos no campo de notas da teleconsulta e exige um rascunho com a evidência do último trecho → base/web/acolhe/tests/e2e/specs/teleconsulta.spec.js:34 e base/web/acolhe/tests/e2e/servidor_e2e.py:30. O teste de agendamento usa o formulário atual de check-in e confere a data no link pessoal, com a nota visível apenas no lado da equipe → base/web/acolhe/tests/e2e/specs/teleconsulta.spec.js:68. O cenário de pressão em casa verifica 130x80 com o caso ainda fora da fila ativa e 185x125 com aviso à equipe, orientação condicional de ligar 192 e retorno à fila prioritária → base/web/acolhe/tests/e2e/specs/teleconsulta.spec.js:113.
- Execuções: 8838 externa às 22h21, anterior aos ajustes → 20 aprovados, 0 falhas e 4 pulados (55 s, R$ 0), incluindo o fluxo já existente da UBS Norte. TestClient em memória, IA falsa → 3/3 checagens, incluindo um controle com as notas truncadas (0,67 s, R$ 0). Playwright → 27 testes listados (1,82 s). A interação e as capturas dos três cenários novos aguardam a 8838. Sem execução na 8835 ou na VM pública.
- Bugs registrados: nenhum novo.
- Testes do laço: pytest 392 aprovados em 46,46 s · 5 contratos OK · 14 grupos de fluxos OK na 8832. A primeira coleta encontrou WinError 5 em dois diretórios temporários antigos de E2E. A repetição excluiu apenas a pasta do Playwright da coleta e isolou temporários e auditoria. Servidor da 8832 encerrado e porta conferida.
- Próximo na fila: conferir os três cenários na próxima 8838, acompanhar o rótulo “Agendar retorno” quando chegar e medir a amplitude dos últimos 100 ms de duas falas reproduzidas.


## Rodada 35 — 2026-12-04 22:32
- Feito: o cenário toca duas perguntas do acolhimento pelo botão “Ouvir a pergunta” e exige o fim da reprodução de dois MP3 distintos. Captura as telas e mede o pico dos últimos 100 ms de cada arquivo, com limite de 0,02 da escala (≈ −34 dBFS) → base/web/acolhe/tests/e2e/specs/audio.spec.js:5.
- Execuções: Chromium externo na 8838 às 22h37 → 24 aprovados, 0 falhas e 4 pulados (63 s, R$ 0), incluindo o áudio e os três cenários da rodada 34. Playwright local → 28 cenários listados (2,60 s). Na 8832, decodificação dos MP3 servidos → 2/2 aprovados (0,27 s, R$ 0), com picos finais de 0,00089 e 0,00103 da escala. As duas versões anteriores falharam no mesmo limite, como esperado. Sem execução na 8835 ou na VM pública.
- Bugs registrados: nenhum novo.
- Testes do laço: pytest 392 aprovados em 44,86 s · 5 contratos OK · 14 grupos de fluxos OK na 8832. A primeira tentativa do pytest encontrou WinError 5 nos temporários. A repetição isolou a auditoria e ajustou a criação de diretórios apenas no processo de testes. Servidor da 8832 encerrado e porta conferida.
- Próximo na fila: conferir o novo rótulo “Agendar retorno” quando chegar. Consumo V4 e TURN continuam dependentes de ensaio externo específico.

## Rodada 36 — 2026-12-04 22:42
- Feito: o cenário “Agendar retorno” usa `#checkin-data` e `#agendar-enviar` para interagir com o formulário e verifica o título, os nomes acessíveis e a confirmação atualizados. Compara o instante escolhido com o horário enviado, gravado e retornado no link do paciente. Confere que a nota da equipe fica fora da página e da resposta da API do paciente → `base/web/acolhe/tests/e2e/specs/teleconsulta.spec.js:68`.
- Execuções: última 8838 disponível, às 22h37 e anterior ao ajuste → 24 aprovados, 0 falhas e 4 pulados (63 s, R$ 0). TestClient em memória com IA falsa → 4/4 checagens de agendamento e privacidade (0,56 s, R$ 0). DOM mínimo → data correta exibida com a frase anterior (0,22 s, R$ 0). `playwright test --list` → 28 cenários listados (2,13 s). O cenário revisado aguarda o Chromium externo. Sem ensaio na 8835 ou na VM pública.
- Bugs registrados: F11-02, F3, gravidade C. O link do paciente ainda usa a frase anterior para o retorno. Só essa asserção ficou marcada como falha esperada → `base/web/acolhe/tests/e2e/specs/teleconsulta.spec.js:134`. Pedido à F3 via Claude em `trabalho/agentes/PEDIDOS_PARA_ANTIGRAVITY.md:96`.
- Testes do laço: pytest 399 aprovados em 44,50 s · 5 contratos OK · 14 grupos de fluxos OK na 8832. Temporários e auditoria isolados para o pytest. A porta ainda respondeu na primeira verificação logo após encerrar o servidor. Na repetição, o servidor encerrou e a porta ficou livre.
- Próximo na fila: confirmar o cenário de retorno na 8838 e remover a falha esperada depois que a F3 corrigir a frase. Consumo V4 e TURN continuam dependentes de ensaio externo específico.

## Rodada 37 — 2026-12-04 22:51
- Feito: a falha esperada F11-02 só se aplica quando o link exibe a frase antiga do retorno. A frase nova passa e um texto diferente que omita a frase nova falha normalmente → `base/web/acolhe/tests/e2e/specs/teleconsulta.spec.js:134`. O cenário de aferição recarrega Meu atendimento e confere as duas medidas registradas, sem duplicatas, na resposta da API e no histórico visível, com captura da tela → `base/web/acolhe/tests/e2e/specs/teleconsulta.spec.js:194`.
- Execuções: Chromium externo na 8838 às 22h53, anterior aos ajustes desta rodada → 24 aprovados, 0 falhas, 4 pulados (64 s, R$ 0). TestClient em memória com IA falsa → 4/4 checagens de pressão, fila e histórico em novas leituras (1,31 s, R$ 0). `playwright test --list` → 28 cenários listados (1,70 s). Os dois ajustes aguardam Chromium externo. Sem ensaio na 8835 ou na VM pública.
- Bugs registrados: nenhum novo. F11-02 continua com a F3.
- Testes do laço: pytest 399 aprovados em 40,07 s · 5 contratos OK · 14 grupos de fluxos OK na 8832. Servidor de teste executado no processo de verificação, encerrado e porta conferida. Temporários do pytest isolados em `estado/`, que é ignorada pelo Git. O sandbox bloqueou a limpeza do diretório ao fim.
- Próximo na fila: conferir o histórico de aferições após recarga e o cenário de retorno na próxima 8838. Remover a marca de F11-02 quando a frase nova chegar ao link do paciente. Consumo V4 e TURN dependem de ensaio externo específico.

## Rodada 38 — 2026-12-04 22:58
- Feito: a jornada de teleconsulta reabre o link do paciente em outra aba depois da aprovação e antes da publicação. Confere a ausência do texto aprovado e da nota interna na API, a ausência do texto aprovado na página e registra uma captura da tela de espera. A seção de dúvidas permanece oculta durante a revisão e a aprovação, e aparece na aba original quando a orientação é publicada → `base/web/acolhe/tests/e2e/teleconsulta.js:304` e `:352`.
- Execuções: último Chromium externo na 8838, às 22h53, anterior aos ajustes → 24 aprovados, 0 falhas e 4 pulados (64 s, R$ 0). TestClient em memória com IA falsa → 4/4 verificações de privacidade e publicação (1,23 s, R$ 0). `playwright test --list` → 28 cenários listados (1,81 s). A nova aba e a visibilidade da seção de dúvidas aguardam o Chromium externo. Sem ensaio na 8835 ou na VM pública.
- Bugs registrados: nenhum novo. F11-02 continua com a F3. A frase anterior segue em `base/web/acolhe/cuidado.js:372`.
- Testes do laço: pytest 399 aprovados em 44,11 s · 5 contratos OK · 14 grupos de fluxos OK na 8832. Auditoria e temporários do pytest isolados na pasta ignorada do E2E. O servidor de teste da 8832 foi encerrado e a porta ficou livre.
- Próximo na fila: verificar na próxima 8838 o histórico de aferições após recarga e a reabertura do link antes da publicação. Remover a falha esperada F11-02 quando a nova frase chegar. Consumo V4 e TURN dependem de ensaio externo específico.

## Rodada 39 — 2026-12-04 23:05
- Feito: a jornada abre o link do paciente em uma sessão nova, sem o armazenamento da chamada, para confirmar que o texto aprovado segue oculto antes da publicação. Nos servidores com IA falsa, depois de publicar, o paciente toca em “Quando devo voltar à UBS?” e o teste confere a resposta, o trecho literal da orientação na tela e o anúncio acessível, com captura → `base/web/acolhe/tests/e2e/teleconsulta.js:305` e `:367`.
- Execuções: último Chromium externo na 8838 às 22h53 → 24 aprovados, 0 falhas, 4 pulados (64 s, R$ 0). TestClient com IA falsa → 4/4 checagens da API (1,30 s, R$ 0), incluindo bloqueio do tira-dúvidas antes de publicar sem chamada à IA e resposta com trecho literal depois de publicar. `playwright test --list` → 28 cenários listados (2,74 s). A validação em navegador das mudanças desta rodada aguarda a 8838.
- Bugs registrados: nenhum novo. F11-02 continua com a F3, com a frase anterior ainda presente no link do paciente.
- Testes do laço: pytest 399 aprovados em 44,35 s · 5 contratos OK · 14 grupos de fluxos OK na 8832. Auditoria e temporários do pytest isolados em `estado/`. Servidor da 8832 encerrado e porta conferida.
- Próximo na fila: conferir as novas verificações da teleconsulta e o histórico de aferições no Chromium externo. Remover a falha esperada F11-02 quando a frase nova chegar ao link do paciente. Consumo V4 e TURN dependem de ensaio externo específico.

## Rodada 40 — 2026-12-04 23:11

- Feito: o tira-dúvidas confere também o trecho literal na resposta da API. Uma segunda pergunta, sobre estacionamento, aciona uma resposta sintética com fonte inventada. O cenário exige que a API descarte essa resposta, que o chat encaminhe à equipe da UBS sem exibir citação e que o leitor de tela receba o mesmo aviso. O teste registra uma captura dessa etapa → `base/web/acolhe/tests/e2e/servidor_e2e.py:44` e `base/web/acolhe/tests/e2e/teleconsulta.js:379` e `:387`.
- Execuções: Chromium externo na 8838 às 23h09 → 24 aprovados, 0 falhas inesperadas e 4 pulados (66 s, R$ 0). As capturas confirmam a sessão nova antes da publicação, a dúvida com fonte e o histórico de pressão após recarga. TestClient com IA falsa → 4/4 checagens (0,51 s, R$ 0). Playwright → 28 cenários listados (2,54 s). A etapa nova aguarda o Chromium externo. Sem ensaio na 8835 ou na VM pública.
- Bugs registrados: nenhum novo. O contexto da 8838 confirma a frase anterior no retorno. F11-02 segue como falha esperada da F3, gravidade C.
- Testes do laço: pytest 399 aprovados em 44,15 s · 5 contratos OK · 14 grupos de fluxos OK na 8832. A primeira execução do pytest esbarrou nas permissões de temporários do Windows. A repetição usou permissões herdadas para os temporários em `estado/` e concluiu a suíte. O servidor da 8832 foi encerrado e a porta ficou livre.
- Próximo na fila: conferir o encaminhamento à UBS no Chromium externo. Remover a falha esperada F11-02 quando a frase nova chegar ao link do paciente. Consumo V4 e TURN dependem de ensaio externo específico.

## Rodada 41 — 2026-12-04 23:19

- Feito: depois da publicação, o paciente relata falta de ar no tira-dúvidas pelo teclado. O cenário verifica a resposta da regra, o aviso “Ligue 192 agora”, o foco no título, o link `tel:192` e o anúncio acessível, com captura dessa etapa. A auditoria deve registrar o alarme e a versão da orientação sem o texto da pergunta → `base/web/acolhe/tests/e2e/teleconsulta.js:408` e `:482`.
- Execuções: TestClient em memória com IA falsa → 4/4 checagens (1,33 s, R$ 0). Confirmou a fonte literal, rejeitou a fonte inventada, verificou zero chamadas ao provedor no alarme e conferiu a auditoria sem a pergunta. Playwright → 28 cenários listados (3,90 s). A última execução externa disponível foi a da 8838 às 23h09, anterior ao ajuste → 24 aprovados, 0 falhas, 4 pulados (66 s, R$ 0). A nova etapa aguarda o Chromium externo. Sem ensaio na 8835 ou na VM pública.
- Bugs registrados: nenhum novo. A frase anterior do retorno segue no código do link do paciente. F11-02 continua como falha esperada da F3, gravidade C.
- Testes do laço: pytest 399 aprovados em 43,74 s · 5 contratos OK · 14 grupos de fluxos OK na 8832, com a porta encerrada e conferida. A primeira coleta encontrou quatro diretórios temporários antigos inacessíveis. A repetição excluiu apenas a pasta ignorada `estado/` da coleta e isolou os novos temporários e a auditoria.
- Próximo na fila: conferir no Chromium externo o encaminhamento à UBS e o alarme no tira-dúvidas. Remover a falha esperada F11-02 quando chegar a nova frase. Consumo V4 e TURN dependem de ensaio externo específico.


## Rodada 42 — 2026-12-04 23:26

- Feito: o médico edita a orientação após aprovar. O teste confere que a edição retira a aprovação da tela, desabilita a publicação e que a API recusa publicar até o médico revisar de novo. O link segue sem orientação nesse intervalo. Depois da publicação, o paciente vê a versão final e a auditoria registra a invalidação e uma única publicação, com a versão e o hash finais, sem o texto → `base/web/acolhe/tests/e2e/teleconsulta.js:314` e `:516`.
- Execuções: Chromium externo na 8838 às 23h26 → 24 aprovados, 0 falhas inesperadas e 4 pulados (66 s, R$ 0). As capturas confirmam o encaminhamento à UBS e o aviso 192 no tira-dúvidas. TestClient com IA falsa → 4/4 checagens da nova aprovação (1,11 s, R$ 0). Playwright → 28 cenários listados (1,68 s). A etapa nova aguarda o Chromium externo. Sem ensaio na 8835 ou na VM pública.
- Bugs registrados: nenhum novo. O Chromium externo ainda mostra a frase anterior para o retorno. F11-02 segue como falha esperada da F3, gravidade C.
- Testes do laço: pytest 399 aprovados em 43,23 s · 5 contratos OK · 14 grupos de fluxos OK na 8832. O pytest usou temporários isolados com permissões herdadas no Windows. O servidor da 8832 foi encerrado e a porta ficou livre.
- Próximo na fila: conferir no Chromium externo a edição após a aprovação. Remover a falha esperada F11-02 quando a frase nova chegar ao link do paciente. Consumo V4 e TURN dependem de ensaio externo específico.

## Rodada 43 — 2026-12-04 23:33

- Feito: na teleconsulta, a orientação aparece sozinha no link do paciente após a publicação. O cenário confere o anúncio em uma região de status acessível e o foco no título das orientações. Em seguida, repete a requisição de publicação com a mesma chave e confere o mesmo recibo, o texto e a data no link e um único envio na auditoria → `base/web/acolhe/tests/e2e/teleconsulta.js:403`, `:416` e `:541`.
- Execuções: TestClient em memória com IA falsa → 4/4 checagens de publicação (1,73 s, R$ 0). DOM mínimo com temporizadores controlados → 3/3 checagens de espera, chegada e acessibilidade (0,16 s, R$ 0), após corrigir o estado do episódio no ensaio sintético. Playwright → 28 cenários listados (2,18 s, R$ 0). A última execução externa disponível na 8838 foi a das 23h26, anterior às mudanças das rodadas 42 e 43 → 24 aprovados, 0 falhas inesperadas e 4 pulados (66 s, R$ 0). Sem ensaio na 8835 ou na VM pública.
- Bugs registrados: nenhum novo. F11-02 segue como falha esperada da F3, gravidade C. O link do paciente ainda usa a frase anterior para o retorno.
- Testes do laço: pytest 399 aprovados em 46,72 s · 5 contratos OK · 14 grupos de fluxos OK na 8832. O pytest coletou a pasta `tests/` com temporários isolados e permissões herdadas no Windows. O comando de inicialização com Start-Process e Stop-Process foi bloqueado pela política do terminal. Os fluxos passaram com o mesmo servidor de teste executado em uma thread do processo Python, encerrada ao final. A porta 8832 ficou livre.
- Próximo na fila: conferir no Chromium externo a nova aprovação, o anúncio da publicação e o reenvio idempotente. Retirar a falha esperada F11-02 quando a frase nova chegar ao link. Consumo V4 e TURN dependem de ensaio externo específico.

## Rodada 44 — 2026-12-04 23:41

- Feito: novo cenário em duas abas. Depois de o servidor aceitar as duas trilhas, o paciente toca em “Não concordo”. O teste confere que o áudio remoto segue ativo nas duas abas, a indicação e o relógio da gravação somem, a API recusa um trecho tardio e o encerramento abre o caminho para resumo manual sem transcrição na auditoria → `base/web/acolhe/tests/e2e/specs/teleconsulta.spec.js:34`.
- Execuções: Chromium externo na 8838 às 23h42, commit `6bd855d` anterior ao cenário novo → 24 aprovados, 0 falhas inesperadas e 4 pulados (65 s, R$ 0). Essa execução cobre a edição após aprovação, o anúncio acessível e a publicação idempotente das rodadas anteriores. TestClient em memória, com IA falsa → 4/4 checagens da revogação (0,09 s, R$ 0). Playwright → 29 cenários listados (1,58 s, R$ 0). A revogação na interface aguarda Chromium externo. Sem ensaio na 8835 ou na VM pública.
- Bugs registrados: nenhum novo. F11-02 segue como falha esperada da F3, gravidade C, porque o link ainda mostra a frase anterior sobre o retorno.
- Testes do laço: pytest 399 aprovados em 46,82 s · 5 contratos OK · 14 grupos de fluxos OK na 8832. O pytest coletou `tests/` e usou temporários isolados com permissões herdadas no Windows. O servidor da 8832 foi encerrado e a porta ficou livre.
- Próximo na fila: conferir a revogação no Chromium externo e retirar a falha esperada F11-02 quando a frase nova chegar ao link. Consumo V4 e TURN seguem pendentes de ensaio externo específico.


## Rodada 53 — 2026-12-05 01:19

- Feito: no check-in “Piorei”, o cenário recarrega Meu atendimento e confere a resposta selecionada, o link para o 192 e a orientação publicada. Confere a volta à fila prioritária e, após uma segunda resposta, verifica que o caso tem uma única tarefa de Enfermagem → `base/web/acolhe/tests/e2e/teleconsulta.js:560`. No perfil M4 teto, o painel confirma o limite de R$ 0 pela API, mostra o aviso e mantém a tabela de indicadores acessível, com a geração e o editor de diagnóstico ocultos → `base/web/acolhe/tests/e2e/specs/resiliencia.spec.js:76`.
- Execuções: a 8838 externa das 01h19, anterior aos ajustes, registrou 25 aprovados, 0 falhas inesperadas e 4 pulados (81 s, R$ 0). TestClient com IA falsa → 4/4 checagens de API (1,50 s, R$ 0). Playwright → 29 testes listados no padrão (2,14 s) e 1 no perfil M4 teto (1,94 s). As novas verificações de tela e capturas aguardam Chromium externo.
- Bugs registrados: nenhum novo. F11-02 segue como falha esperada da F3, gravidade C.
- Testes do laço: pytest 399 aprovados em 45,21 s · 5 contratos OK · 14 grupos de fluxos OK na 8832. A primeira tentativa de contornar as permissões do pytest falhou na inicialização. A repetição coletou a pasta de testes e isolou auditoria e temporários com permissões herdadas no Windows. O servidor de teste foi encerrado e a porta 8832 ficou livre.
- Próximo na fila: conferir o check-in ampliado no laço externo e o painel em Chromium com o perfil M4 teto. Consumo V4 e TURN seguem pendentes de ensaio externo. Sem execução na 8835 ou na VM pública.

## Rodada 54 — 2026-12-05 01:26

- Feito: no cenário do território, a API do painel conta a primeira resposta de “Foi fácil?” e preserva a contagem e o percentual após uma tentativa de enviar outra resposta. O link indica que a avaliação foi respondida e o painel do território mantém a proteção para contagens abaixo de cinco → `base/web/acolhe/tests/e2e/specs/equipe.spec.js:171`. Na teleconsulta, a API recusa a avaliação da orientação aprovada enquanto ela aguarda publicação. Depois que a orientação chega ao link, a API aceita a avaliação e preserva o texto publicado → `base/web/acolhe/tests/e2e/teleconsulta.js:377` e `:440`.
- Execuções: Chromium externo na 8838 às 01h19, anterior aos ajustes → 25 aprovados, 0 falhas inesperadas e 4 pulados (81 s, R$ 0). Playwright → 29 testes listados (3,66 s, R$ 0). TestClient com IA falsa → 4/4 checagens (0,58 s, R$ 0), após corrigir a codificação da frase usada na primeira tentativa.
- Bugs registrados: nenhum novo. F11-02 segue como falha esperada da F3, gravidade C.
- Testes do laço: pytest 399 aprovados em 41,79 s · 5 contratos OK · 14 grupos de fluxos OK na 8832. O pytest usou temporários com permissões herdadas e isolou a auditoria. O servidor de teste foi encerrado e a porta ficou livre.
- Próximo na fila: conferir os novos passos no Chromium externo. Os testes de clique em “Foi fácil?” e do cartão de custo de IA aguardam os controles na interface. V4 e TURN seguem pendentes de ensaio externo. Sem execução na 8835 ou na VM pública.

## Rodada 55 — 2026-12-05 01:32

- Feito: o teste de acesso à fila e ao painel verifica que visitante e paciente recebem 401 nos dois endpoints com custos de IA, e que o ACS recebe 403 mesmo com sessão válida para a fila → `base/web/acolhe/tests/e2e/specs/equipe.spec.js:76`. O pedido de ligação verifica foco inicial em “Voltar”, cancelamento por Esc com retorno do foco e sem envio, permanência na pergunta seguinte e confirmação por Tab e Enter → `base/web/acolhe/tests/e2e/specs/equipe.spec.js:264`.
- Execuções: último Chromium externo disponível na 8838, às 01h19 → 25 aprovados, 0 falhas inesperadas e 4 pulados (81 s, R$ 0). TestClient com IA falsa → 9/9 checagens de acesso (0,54 s, R$ 0). Playwright → 29 testes listados com npx.cmd (3,04 s, R$ 0) após o PowerShell bloquear npx.ps1. O teclado no navegador aguarda a próxima execução externa.
- Bugs registrados: nenhum novo. F11-02 segue como falha esperada da F3, gravidade C.
- Testes do laço: pytest 399 aprovados em 44,22 s · 5 contratos OK · 14 grupos de fluxos OK na 8832. A auditoria e os temporários do pytest foram isolados com permissões herdadas no Windows. O servidor de teste foi encerrado e a porta 8832 ficou livre.
- Próximo na fila: conferir os novos passos no Chromium externo. A avaliação pelo paciente e o cartão de custo de IA ainda aguardam os controles correspondentes na interface. V4 e TURN seguem pendentes de ensaio externo. Sem execução na 8835 ou na VM pública.

## Rodada 56 — 2026-12-05 01:41

- Feito: o teste da teleconsulta agora lê o JSON do primeiro 409 de sinalização recebido durante o encerramento assim que a resposta chega. O Chromium da rodada externa descartava o corpo quando o link do paciente recarregava no check-in. A asserção continua exigindo a mensagem de sala fechada e o monitor continua sinalizando outro 409 de sinalização → `base/web/acolhe/tests/e2e/teleconsulta.js:57` e `:621`.
- Execuções: Chromium externo na 8838 às 01h36, anterior à correção → 24 aprovados, 1 falha do teste e 4 pulados (84 s, R$ 0). As capturas chegam ao fim do check-in e à tarefa única na fila. Playwright → 29 testes listados (2,25 s, R$ 0). Monitor simulado em Node → 3/3 checagens (0,53 s, R$ 0), incluindo leitura antes da navegação e propagação de erro de leitura.
- Bugs registrados: nenhum novo. F11-02 segue como falha esperada da F3, gravidade C.
- Testes do laço: pytest 399 aprovados em 42,49 s · 5 contratos OK · 14 grupos de fluxos OK na 8832. O pytest coletou `tests/` com auditoria e temporários isolados e permissões herdadas no Windows. O servidor de teste foi encerrado e a porta 8832 ficou livre.
- Próximo na fila: confirmar a correção da teleconsulta no Chromium externo. Os cliques em “Foi fácil?” e o cartão de custo de IA aguardam os controles correspondentes na interface. Perfil M4 teto, V4 e TURN seguem pendentes de ensaio externo. Sem execução na 8835 ou na VM pública.

## Rodada 57 — 2026-12-05 01:48

- Feito: os testes da equipe reutilizam o login compartilhado e esperam a resposta autenticada da fila. A sondagem anônima pode terminar durante o login e não deve satisfazer essa espera → `base/web/acolhe/tests/e2e/specs/equipe.spec.js:35`. Na avaliação de acolhimento, o cenário confere que o primeiro envio soma uma resposta na UBS Norte, preserva os indicadores da orientação e da UBS Centro e mantém a primeira resposta após reenvio → `base/web/acolhe/tests/e2e/specs/equipe.spec.js:181`.
- Execuções: Playwright → 29 testes listados (2,25 s, R$ 0). TestClient com IA falsa → 4/4 checagens (0,70 s, R$ 0). Login simulado em Node → 3/3 checagens (0,01 s, R$ 0). A última execução externa disponível é a das 01h36 na 8838, anterior à correção da rodada 56, com 24 aprovados, 1 falha do teste de teleconsulta e 4 pulados (84 s, R$ 0).
- Bugs registrados: nenhum novo. F11-02 segue como falha esperada da F3, gravidade C.
- Testes do laço: pytest 399 aprovados em 40,44 s · 5 contratos OK · 14 grupos de fluxos OK na 8832. A primeira tentativa do pytest falhou por permissões na pasta temporária do Windows. A repetição usou auditoria e temporários isolados em `e2e/estado/`, com permissões herdadas e coleta em `tests/`. O servidor de teste foi encerrado e a porta 8832 ficou livre.
- Próximo na fila: conferir a correção da teleconsulta e as mudanças desta rodada no Chromium externo. Os cliques em “Foi fácil?” e o cartão de custo de IA aguardam os controles na interface. Perfil M4 teto, V4 e TURN seguem pendentes de ensaio externo.

## Rodada 58 — 2026-12-05 01:51

- Feito: o cenário de teleconsulta salva o rascunho com `[PENDENTE]`, confirma que a API recusa a aprovação com HTTP 400 mesmo com a declaração de revisão e espera a próxima versão ser salva antes de aprová-la → `base/web/acolhe/tests/e2e/teleconsulta.js:287`.
- Execuções: Chromium externo na 8838 às 01h52, no commit `cfffdd8` anterior a este ajuste → 25 aprovados, 0 falhas inesperadas e 4 pulados (78 s, R$ 0). Playwright → 29 testes listados (2,01 s, R$ 0). TestClient com IA falsa → 4/4 checagens de gravação, recusa, nova versão e aprovação (1,27 s, R$ 0). A repetição do TestClient preservou os acentos na entrada do PowerShell.
- Bugs registrados: nenhum novo. F11-02 segue como falha esperada da F3, gravidade C.
- Testes do laço: pytest 399 aprovados em 45,27 s · 5 contratos OK · 14 grupos de fluxos OK na 8832. O pytest coletou `tests/` com auditoria e temporários isolados. A repetição dos fluxos confirmou o encerramento do servidor e a liberação da porta 8832.
- Próximo na fila: confirmar o novo passo da teleconsulta no Chromium externo. “Foi fácil?” e o cartão de custo de IA aguardam os controles na interface. Perfil M4 teto, V4 e TURN ainda aguardam ensaio externo.

## Rodada 59 — 2026-12-05 02:03

- Feito: o cenário de teleconsulta confere a versão e recalcula o SHA-256 do texto em cada aprovação. Depois de “Piorei”, repete o envio com a mesma chave e confirma que o recibo e a orientação continuam iguais, que a auditoria registra uma única publicação e que o caso segue na fila prioritária após recarregar → `base/web/acolhe/tests/e2e/teleconsulta.js:326`, `:375` e `:633`.
- Execuções: Playwright → 29 testes listados (2,05 s, R$ 0). TestClient em memória com IA falsa → 4/4 checagens (1,20 s, R$ 0). A primeira tentativa do TestClient consultou um campo incorreto da resposta da fila. O Chromium externo mais recente foi o das 01h52, anterior aos ajustes, com 25 aprovados, 0 falhas inesperadas e 4 pulados (78 s, R$ 0).
- Bugs registrados: nenhum novo. F11-02 segue como falha esperada da F3, gravidade C.
- Testes do laço: pytest 399 aprovados em 42,18 s · 5 contratos OK · 14 grupos de fluxos OK na 8832. O pytest usou auditoria e temporários isolados com permissões herdadas no Windows. O servidor de teste foi encerrado e a porta 8832 ficou livre.
- Próximo na fila: conferir a aprovação e o reenvio após “Piorei” no Chromium externo. A avaliação pelo paciente e o cartão de custo de IA aguardam os controles correspondentes na interface. Perfil M4 teto, V4 e TURN aguardam ensaio externo.

## Rodada 60 — 2026-12-05 02:10

- Feito: o teste de “Foi fácil?” atualiza o Diagnóstico do território e confere na API e na tela que quatro respostas continuam como “<5”. Com a quinta resposta, o cartão mostra 5 respostas e 60% de avaliações “fácil”. A asserção espera o fim da atualização do painel → `base/web/acolhe/tests/e2e/specs/equipe.spec.js:260`.
- Execuções: TestClient em memória com IA falsa → 7/7 checagens (1,09 s, R$ 0). Playwright → 29 testes listados na revisão final (4,45 s, R$ 0). Último Chromium externo disponível na 8838 às 01h52, commit `cfffdd8` anterior ao ajuste → 25 aprovados, 0 falhas inesperadas e 4 pulados (78 s, R$ 0).
- Bugs registrados: nenhum novo. F11-02 segue como falha esperada da F3, gravidade C.
- Testes do laço: pytest 399 aprovados em 44,21 s · 5 contratos OK · 14 grupos de fluxos OK na 8832. A auditoria e os temporários do pytest foram isolados com permissões herdadas. O comando PowerShell de início e parada do servidor foi bloqueado antes de executar. A repetição usou o mesmo app de teste em uma thread do Uvicorn, encerrou o servidor e confirmou a liberação da porta 8832.
- Próximo na fila: conferir a atualização do painel e os passos recentes da teleconsulta no Chromium externo. A interação com “Foi fácil?” pelo paciente e o cartão de custo de IA aguardam os controles na interface. Perfil M4 teto, V4 e TURN aguardam ensaio externo.

## Rodada 61 — 2026-12-05 02:16

- Feito: a teleconsulta confere que, antes da publicação, a sessão médica lê o rascunho e o resumo pelas rotas da equipe e que o token do paciente recebe 401 nas duas rotas → `base/web/acolhe/tests/e2e/teleconsulta.js:404`. O teste de “Foi fácil?” confirma que duas respostas para o mesmo momento geram um único evento de auditoria, cujos dados contêm apenas a UBS → `base/web/acolhe/tests/e2e/specs/equipe.spec.js:198`.
- Execuções: TestClient em memória com IA falsa → 5/5 checagens (1,80 s, R$ 0). Playwright → 29 testes listados (2,49 s, R$ 0). Chromium externo mais recente, às 02h09 na 8838, commit `924994d` anterior à rodada → 25 aprovados, 0 falhas inesperadas e 4 pulados (94 s, R$ 0).
- Bugs registrados: nenhum novo. F11-02 segue como falha esperada da F3, gravidade C.
- Testes do laço: pytest 399 aprovados em 45,31 s · 5 contratos OK · 14 grupos de fluxos OK. O pytest coletou `tests/` e isolou a auditoria e os temporários. Os fluxos usaram o servidor de teste em uma thread do Uvicorn, encerrada ao final, com a porta 8832 livre.
- Próximo na fila: conferir as novas asserções e a atualização do painel da rodada 60 no Chromium externo. A avaliação pelo paciente e o cartão de custo de IA aguardam os controles na interface. Perfis M4, V4 e TURN aguardam ensaio externo.

## Rodada 62 — 2026-12-05 02:19

- Feito: a teleconsulta confere que a primeira avaliação da orientação publicada soma uma resposta no painel e que um segundo envio com resposta diferente preserva o indicador e a publicação → `base/web/acolhe/tests/e2e/teleconsulta.js:478`. Com o teto de IA zerado, o cenário M4 chama a rota de geração do diagnóstico, exige HTTP 503 e confere que os agregados da UBS, os gráficos e a contagem de chamadas permanecem iguais → `base/web/acolhe/tests/e2e/specs/resiliencia.spec.js:111`.
- Execuções: TestClient em memória com IA falsa → 4/4 checagens de avaliação (2,33 s na primeira tentativa conjunta) e 4/4 checagens de teto (2,09 s na repetição), com R$ 0. A primeira comparação do diagnóstico incluía o horário gerado em cada leitura. Playwright → 29 testes listados na suíte padrão (2,60 s) e 1 no filtro M4 teto (2,48 s). Último Chromium externo disponível, às 02h09 na 8838, commit `924994d` anterior a esta rodada → 25 aprovados, 0 falhas inesperadas e 4 pulados (94 s, R$ 0).
- Bugs registrados: nenhum novo. F11-02 segue como falha esperada da F3, gravidade C.
- Testes do laço: pytest 399 aprovados em 45,79 s · 5 contratos OK · 14 grupos de fluxos OK. O pytest coletou `tests/` com auditoria e temporários isolados. Os fluxos usaram o servidor de teste em uma thread do Uvicorn, encerrada ao final, com a porta 8832 livre.
- Próximo na fila: confirmar a avaliação e as checagens de teleconsulta no Chromium externo. O ensaio de M4 teto no navegador, V4 e TURN segue pendente. A avaliação pelo paciente e o cartão de custo de IA aguardam os controles na interface.

## Rodada 63 — 2026-12-05 02:26

- Feito: a teleconsulta verifica que a enfermagem da UBS Centro recebe 403 ao abrir diretamente o rascunho e o resumo, e que a sessão médica da UBS Norte recebe 404 nas mesmas rotas mesmo com a UBS Centro na URL → `base/web/acolhe/tests/e2e/teleconsulta.js:404`. Depois de publicar, o teste reabre o link em um contexto novo, confere o texto e o horário da versão publicada, verifica que a nota interna continua protegida e captura a tela → `base/web/acolhe/tests/e2e/teleconsulta.js:495`.
- Execuções: TestClient em memória, com IA falsa → 10/10 checagens (0,73 s, R$ 0). A primeira tentativa de API usou texto sintético sem a seção de alerta exigida para aprovação. A repetição preservou a seção do rascunho gerado pelo servidor de teste. Playwright → 29 testes listados na revisão final (3,66 s, R$ 0). Chromium externo às 02h25 na 8838, commit `f72da71` com a rodada 62 → 25 aprovados, quatro pulados e zero falhas inesperadas (83 s, R$ 0).
- Bugs registrados: nenhum novo. F11-02 segue como falha esperada da F3, gravidade C.
- Testes do laço: pytest 399 aprovados em 47,82 s · 5 contratos OK · 14 grupos de fluxos OK. O pytest coletou `tests/` com auditoria e temporários isolados. Servidor de teste com IA falsa encerrado e porta 8832 livre.
- Próximo na fila: conferir os novos passos de teleconsulta no Chromium externo. A avaliação pelo paciente e o cartão de custo de IA aguardam os controles na interface. M4, V4 e TURN aguardam ensaio externo.

## Rodada 64 — 2026-12-05 02:34

- Feito: no servidor de teste, a primeira tentativa pelo botão de publicar usa a falha simulada da API. O médico vê o aviso e pode tentar de novo, o caso fica na fila ativa e a orientação continua oculta para o paciente → `base/web/acolhe/tests/e2e/teleconsulta.js:452`. A nova tentativa usa a mesma chave, publica a versão aprovada e deixa na auditoria uma falha, um sucesso e uma publicação → `base/web/acolhe/tests/e2e/teleconsulta.js:491` e `:748`.
- Execuções: TestClient em memória, com IA falsa → 11/11 checagens (1,80 s, R$ 0). Playwright → 29 testes listados na revisão final (2,74 s, R$ 0). Último Chromium externo disponível às 02h25 na 8838, commit `f72da71` anterior à rodada → 25 aprovados, quatro pulados e zero falhas inesperadas (83 s, R$ 0).
- Bugs registrados: nenhum novo. F11-02 segue como falha esperada da F3, gravidade C.
- Testes do laço: pytest 399 aprovados em 41,58 s · 5 contratos OK · 14 grupos de fluxos OK. O primeiro pytest encontrou permissões do Windows no diretório temporário. A repetição coletou `tests/` com auditoria isolada e permissões herdadas nos temporários em `e2e/estado/`. O ambiente bloqueou a remoção das pastas temporárias da rodada. O servidor de teste encerrou e liberou a porta 8832.
- Próximo na fila: conferir a falha de publicação e a nova tentativa no Chromium externo. A avaliação pelo paciente e o cartão de custo de IA aguardam os controles na interface. M4, V4 e TURN aguardam ensaio externo.

## Rodada 65 — 2026-12-05 02:42

- Feito: a teleconsulta confirma que o token do paciente recebe 401, a enfermagem da UBS do caso recebe 403 e o médico de outra UBS recebe 404 ao tentar publicar uma orientação aprovada. Depois das três recusas, a orientação continua oculta no link do paciente → `base/web/acolhe/tests/e2e/teleconsulta.js:405`. Após a publicação e o reenvio idempotente, a auditoria deve mostrar a ordem exata das tentativas e uma única publicação, todos os eventos vinculados à versão aprovada → `base/web/acolhe/tests/e2e/teleconsulta.js:760`.
- Execuções: TestClient em memória, com IA falsa → 20/20 checagens (1,29 s, R$ 0) nos caminhos com e sem falha simulada. O primeiro ensaio parou no login porque faltou definir o PIN de teste no ambiente do processo. Playwright → 29 testes listados (2,84 s, R$ 0). Chromium externo às 02h42 na 8838, commit `7fe058b` com a rodada 64 → 25 aprovados, quatro pulados e zero falhas inesperadas (85 s, R$ 0).
- Bugs registrados: nenhum novo. F11-02 segue como falha esperada da F3, gravidade C.
- Testes do laço: pytest 399 aprovados em 44,72 s · 5 contratos OK · 14 grupos de fluxos OK. O pytest coletou `tests/` com auditoria e temporários isolados. O servidor de teste na 8832 foi encerrado e a porta ficou livre. O sandbox bloqueou a remoção da pasta temporária ignorada da rodada.
- Próximo na fila: confirmar as restrições de publicação e a sequência da auditoria no Chromium externo. A avaliação pelo paciente e o cartão de custo de IA aguardam os controles da interface. M4 teto, V4 e TURN aguardam ensaio externo.

## Rodada 66 — 2026-12-05 02:49

- Feito: no servidor de teste, a teleconsulta verifica que o e-mail recebe HTTP 409 para a versão aprovada ainda privada e para a versão anterior após publicar. Para a versão publicada, a falta de SMTP continua dando HTTP 503 com aviso na tela → `base/web/acolhe/tests/e2e/teleconsulta.js:467`, `:521` e `:549`. A auditoria deve registrar a publicação e uma única visualização da mesma versão, nessa ordem, mesmo após a reabertura do link em outro contexto → `base/web/acolhe/tests/e2e/teleconsulta.js:706`.
- Execuções: TestClient em memória com IA falsa → recusas de e-mail, resposta sem SMTP e auditoria confirmadas após três aberturas do link (1,73 s, R$ 0). Playwright → 29 testes listados (4,13 s, R$ 0). O resultado externo mais recente é o das 02h42 na 8838, commit `7fe058b` com a rodada 64 → 25 aprovados, quatro pulados e zero falhas inesperadas (85 s, R$ 0).
- Bugs registrados: nenhum novo. F11-02 segue como falha esperada da F3, gravidade C.
- Testes do laço: pytest 399 aprovados em 46,63 s · 5 contratos OK · 14 grupos de fluxos OK. O pytest coletou `tests/` com auditoria e temporários isolados. Os temporários da rodada foram removidos, o servidor de teste foi encerrado e a porta 8832 ficou livre.
- Próximo na fila: confirmar no Chromium externo o bloqueio de e-mail por versão e a visualização única na auditoria. A avaliação pelo paciente e o cartão de custo de IA aguardam os controles da interface. M4 teto, V4 e TURN aguardam ensaio externo.

## Rodada 67 — 2026-12-05 02:55

- Feito: a teleconsulta confere `Cache-Control: no-store` nas respostas do episódio antes e depois de publicar → `base/web/acolhe/tests/e2e/teleconsulta.js:19`. O link gerado pelo médico usa um token distinto. Depois de publicar, o link original abre a mesma orientação em um contexto novo, envia o token em `X-Episodio`, retira o fragmento da barra de endereço e preserva um único evento de visualização. A auditoria exclui os dois tokens → `base/web/acolhe/tests/e2e/teleconsulta.js:220`, `:558` e `:711`.
- Execuções: Playwright listou 29 testes (3,45 s). A primeira checagem em memória usou uma origem HTTP fora de loopback e parou na geração do link. A repetição com origem loopback confirmou 9/9 checagens (1,14 s). O Chromium externo das 02h58 na 8838 registrou 25 aprovados, quatro pulados e zero falhas inesperadas (91 s). A captura `10-link-original-com-orientacao.png` confirma que essa execução incluiu a rodada 67. Custo total de R$ 0.
- Bugs registrados: nenhum novo. F11-02 segue como falha esperada da F3, gravidade C.
- Testes do laço: pytest 399 aprovados em 44,42 s · 5 contratos OK · 14 grupos de fluxos OK. As duas primeiras tentativas do pytest esbarraram nas permissões de diretórios temporários do Windows. A repetição ajustou a criação dos diretórios apenas no processo de teste. Duas pastas ignoradas das tentativas iniciais ficaram em `estado/` porque o sandbox barrou a remoção. O servidor de teste foi encerrado e a porta 8832 ficou livre.
- Próximo na fila: a avaliação pelo paciente e o cartão de custo de IA aguardam os controles da interface. M4 teto, V4 e TURN aguardam ensaio externo.
