# Validação da teleconsulta de ponta a ponta

Contrato em `TELECONSULTA_E2E.md`. Tudo com **dados fictícios**.

## A. Validação automatizada feita pelo Claude (04/12, madrugada)
- **Como foi:**
  - Duas abas do navegador embutido em `127.0.0.1:8765`, com o app ao vivo (ASR local na 8767 e Maritaca S5).
  - Aba 1: médico logado com o PIN de demonstração. Aba 2: paciente pelo link *Meu atendimento* do caso.
  - O microfone de cada aba foi trocado por uma **fala sintética inédita**, a voz local Microsoft Maria. São dois arquivos intercalados, com a fala do médico numa aba e a do paciente na outra.
  - Roteiro: seu Antônio (fictício), PA de 17 por 10 em casa e esquecimento do remédio. O médico mantém a hidroclorotiazida e acrescenta a losartana 50 mg duas vezes ao dia, orienta pouco sal e medir a pressão por 5 dias, explica o 192 e combina exames e retorno com a enfermagem em 2 semanas.
  - Os arquivos ficam em `base/web/acolhe/_validacao/` (fora do git).
- **Resultado:** caso fictício `e5338220`, todos os critérios OK (seção C).

## B. Passo a passo com o celular (Pedro, pelo túnel HTTPS)

### B.1 Antes de começar (conferência rápida de 2 minutos)
- **Serviços ativos:** app na porta `8765`, NER na `8766`, ASR na `8767` e túnel **HTTPS** apontando para a `8765` (o navegador do celular só libera câmera e microfone em `https://`).
- **Fone de ouvido no computador do médico:** obrigatório na validação real para a voz do médico não vazar no microfone do celular (trilha do paciente).
- **Caso sintético elegível:** use um caso `programado` com última consulta presencial **≤ 180 dias** e sem gestação/alarme — por exemplo, **Antônio, 58 anos** (criado em **Carregar demo** na tela inicial) ou um novo acolhimento fictício com todos os alarmes em **Não**, PA em torno de `130x80` a `145x90` e última presencial há 30–60 dias.
- **Rede:** computador e celular podem estar na mesma Wi-Fi ou em redes diferentes (Wi-Fi + 4G). Se o 4G da operadora usar NAT simétrico restritivo e o vídeo não conectar via STUN público, configure `TURN_URL`, `TURN_USER` e `TURN_PASS` antes de reiniciar o app (ou faça o ensaio em Wi-Fi).
- **Só dados inventados:** nunca use nome, telefone, documento ou queixa de paciente real.

### B.2 Fluxo passo a passo (computador ↔ celular)
1. **No computador (médico):**
   - abra `https://<túnel>/static/acolhe/fila.html` e entre como **Médico(a)** (mesma UBS do caso, PIN de demonstração);
   - abra um caso **elegível para teleconsulta** (ex.: Antônio, 58 anos) e clique em **Teleconsulta**;
   - clique em **Abrir sala de vídeo** e clique em **Permitir** quando o navegador pedir câmera e microfone;
   - confira no notebook (1366×768) que o palco de vídeo, a pílula de estado da transcrição e o **Resumo pré-consulta** aparecem juntos sem precisar rolar.
2. **No celular (paciente, na vertical):**
   - abra o link *Meu atendimento* do caso (`https://<túnel>/static/acolhe/cuidado.html#<token>`), sem conta e sem aplicativo;
   - confira que o botão **Entrar na consulta por vídeo** já aparece no topo da tela (acima da dobra em 375px), com a explicação de câmera e microfone antes do pedido do navegador;
   - toque em **Entrar na consulta por vídeo**. A tela exibe **"Você está na sala de espera. O médico vai chamar você em instantes."** (teste extra opcional: recarregue a página no celular agora e confira que a tela continua na sala de espera sozinha).
3. **No computador (admissão):**
   - aparece a faixa **"O paciente está na sala de espera."** — clique em **Admitir paciente**;
   - só depois da admissão a oferta WebRTC é enviada e o celular entra automaticamente na chamada; no celular, toque em **Permitir** para câmera e microfone (se o som do médico ficar bloqueado pelo autoplay do celular, toque no botão grande **"Tocar para ouvir o médico(a)"**).
4. **Dupla concordância (nos dois aparelhos):**
   - antes de concordar, confira que o selo **Transcrição ligada** está **apagado** nas duas telas e o cronômetro não está rodando;
   - no celular, role logo abaixo do vídeo e toque em **Sim, eu concordo**; no computador, clique em **Sim, concordo**;
   - confira que o selo **Transcrição ligada** acende nas **duas telas**, o bloco de concordância do médico se compacta (mantendo o botão **Alterar**), a pílula vira **"● Gravando duas trilhas"** e o relógio (`00:00`) começa a contar.
5. **A consulta (2–3 minutos):**
   - leiam em voz alta um dos **3 roteiros sintéticos inéditos** abaixo, cada um no seu aparelho, com pausas naturais de ~1 s entre falas para o ASR segmentar cada frase;
   - mantenha o fone de ouvido no computador durante toda a fala.
6. **Encerrar e processar sozinho:**
   - no computador, clique em **Encerrar consulta** (o botão vermelho do topo e o botão vermelho do vídeo executam o mesmo encerramento);
   - não baixe arquivo, não importe e não cole nada;
   - acompanhe no computador o passo a passo automático **Gravando → Transcrevendo áudio → Gerando rascunhos → Pronto para revisão**;
   - confira no celular que a caixa de vídeo some e aparece, fora dela, o aviso pós-consulta: *"A consulta por vídeo terminou. O médico está preparando as suas orientações…"*
7. **Conferir, editar, aprovar e publicar:**
   - confira que apareceram sozinhos na tela do médico:
     - a **Transcrição da consulta**, com falas de **Médico(a)** e **Paciente** separadas e o aviso **áudio descartado**;
     - o **Resumo da consulta (só para você)**, marcado como exclusivo da equipe;
     - as **Orientações para o paciente**, com a faixa **"O paciente ainda não vê isto."**;
   - **conferência de isolamento (antes de aprovar):** olhe o celular agora (e toque em **Ver se já chegou** se quiser) — **nenhum rascunho, resumo ou trecho** pode aparecer no link do paciente;
   - abra **"Conferir trecho"** e **"Ver na transcrição"** em itens dos dois rascunhos para verificar a ancoragem literal (e confira se itens inventados/não falados ou pedidos negados do paciente foram barrados/marcados como pendência);
   - edite os dois textos, clique em **Salvar resumo** (confira a versão 2), resolva ou remova eventuais marcadores `[PENDENTE]` nas orientações, marque a declaração de revisão integral, clique em **Aprovar** e depois em **Publicar no Meu atendimento**.
8. **Chegada automática no mesmo link (celular):**
   - sem recarregar a página no celular, aguarde até ~10 s (o link confere sozinho a cada 8 s por até 40 min): aparece o aviso **"As orientações da sua consulta chegaram logo abaixo."** e o texto aprovado pelo médico;
   - confira que o paciente vê **somente** as orientações aprovadas (nada do resumo médico nem da transcrição), podendo testar **Ouvir**, **Tirar dúvidas sobre as orientações** e o check-in (**Melhorei / Estou igual / Piorei**).

### B.3 Testes rápidos de segurança e solução de problemas ao vivo
- **Recusa / revogação de concordância:** durante uma chamada teste, toque em **Não concordo** no celular → o selo **Transcrição ligada** apaga nos dois aparelhos, o cronômetro para, o áudio temporário é descartado e a chamada por vídeo segue normalmente sem gravar.
- **Permissão negada no celular:** ao negar câmera/microfone, confira se aparece o cartão de ajuda passo a passo (ícone de cadeado/configurações → liberar Câmera e Microfone → **Tentar de novo**) e o `<details>` **"E se eu negar a câmera ou o microfone sem querer?"**.
- **Tabela rápida de contingência durante o ensaio:**
  - *Eco ou fala do médico na trilha do paciente:* coloque fone de ouvido no computador e reduza o volume do alto-falante do celular.
  - *Sem som no celular:* toque no botão **"Tocar para ouvir o médico(a)"** sobre o vídeo.
  - *Vídeo preso em "Conectando…" no 4G:* teste na mesma Wi-Fi ou configure `TURN_URL`/`TURN_USER`/`TURN_PASS`.
  - *ASR ou IA fora do ar:* a tela mantém o fluxo manual — clique em **Escrever resumo manualmente** (ou **Copiar falas para as notas manuais** se o ASR funcionou) e siga normalmente.

## Roteiros sintéticos inéditos (2–3 min cada, ler em voz alta)

Todos os nomes, idades, valores de PA e contextos abaixo são **100% fictícios**. Os três roteiros foram redigidos para **2 a 3 minutos de leitura natural em voz alta**, incluem checagem explícita de sinais de alarme + orientação de **ligar 192** (exigida pelo verificador de segurança de `orientacoes.py`), e trazem **um ponto de teste intencional** (pedido do paciente recusado pelo médico) para conferir se o verificador bloqueia qualquer mistura de falante ou dose não prescrita.

### Roteiro 1 — Dona Lurdes (fictícia, 64 anos): renovação de losartana, esquecimento noturno e pedido de dobrar dose
- *Caso sintético sugerido:* acolhimento `programado`, última consulta presencial há 45 dias, sem sinais de alarme.
- *O que testa no verificador:* manutenção de dose (`losartana 50 mg`, 1 comprimido), mudança de horário, prazo de receita (`6 meses`), retorno (`3 meses`), **recusa de dobrar dose** (fala da paciente não pode virar decisão médica) e orientação explícita de **192**.
- **M:** Boa tarde, dona Lurdes! A senhora está me ouvindo e me vendo bem aí no celular?
- **P:** Boa tarde, doutora! Estou vendo e ouvindo direitinho, sim.
- **M:** Que ótimo. Antes de começarmos, a senhora concordou lá na tela com a transcrição da nossa conversa, certo? Lembrando que o áudio não fica guardado, serve só para ajudar nas anotações e nas suas orientações.
- **P:** Concordei sim, doutora, toquei no botão verde aqui.
- **M:** Perfeito. Vi no seu acolhimento que a senhora procurou a UBS para renovar a receita do remédio da pressão. Como a senhora tem passado nas últimas semanas?
- **P:** Eu estou me sentindo bem, doutora, fazendo as coisas de casa normal. Só que a minha receita da losartana está acabando esta semana e eu queria renovar.
- **M:** Certo. A senhora tem conseguido tomar a losartana todos os dias ou tem falhado algum dia?
- **P:** Olha, pra falar a verdade, eu tomo à noite antes de dormir, e umas duas vezes por semana eu acabo esquecendo porque me dá sono cedo.
- **M:** Entendi, isso acontece bastante. E quando a senhora esquece à noite, o que costuma fazer no dia seguinte?
- **P:** Aí é que está a minha dúvida, doutora: quando eu esqueço à noite, eu posso tomar dois comprimidos juntos no outro dia para compensar?
- **M:** Que bom que a senhora perguntou! **Não pode dobrar a dose, dona Lurdes.** Se esquecer um dia, nunca tome dois comprimidos juntos; basta tomar a dose normal no horário seguinte.
- **P:** Ah, ainda bem que eu perguntei antes de fazer isso.
- **M:** E a pressão em casa, a senhora mediu nesses últimos dias? Quanto tem dado?
- **P:** Medi ontem de manhã e antes de ontem na farmácia perto de casa. Deu catorze por nove num dia e treze e meio por oito e meio no outro.
- **M:** Tá certo. Sentiu alguma dor ou aperto no peito, falta de ar parado, dor de cabeça muito forte de repente, visão embaçada ou tontura?
- **P:** Não, doutora, graças a Deus não senti nada disso.
- **M:** Ótimo. Como a senhora está bem, sem sintomas e com a pressão próxima da meta, nós vamos **manter a losartana cinquenta miligramas**, mas vamos mudar o horário para ajudar a não esquecer: tome **um comprimido pela manhã, logo depois do café**, todo dia.
- **P:** De manhã junto com o café fica bem mais fácil de lembrar, porque eu deixo a cartela perto da garrafa de café.
- **M:** Excelente ideia. Vou renovar a sua receita da losartana cinquenta miligramas com validade de **seis meses**; a senhora pode retirar na recepção da UBS a partir de amanhã.
- **P:** Combinado, eu passo lá amanhã cedo.
- **M:** Além do remédio, procure reduzir o sal da comida, evitar temperos prontos e embutidos, e fazer uma **caminhada leve de trinta minutos por dia**, cinco vezes por semana, se for possível para a senhora.
- **P:** Eu já caminho até a praça uns três dias na semana, vou tentar aumentar para cinco.
- **M:** Muito bem. Meça a pressão duas vezes por semana durante um mês e anote num papel para trazer na próxima consulta. Vamos combinar o seu **retorno com a enfermeira em três meses** para reavaliar a pressão e os exames de rotina. E em **quinze dias** vamos deixar um check-in no seu link para saber como a senhora se adaptou ao horário da manhã.
- **P:** Tá ótimo, doutora, eu respondo no celular sim.
- **M:** E para fechar, dona Lurdes, o aviso mais importante: **se a qualquer momento tiver dor ou aperto no peito, falta de ar em repouso, boca torta, fraqueza de um lado do corpo, alteração súbita na vista ou desmaio, ligue 192 na hora** ou procure a UPA imediatamente. Ficou alguma dúvida?
- **P:** Não, doutora, ficou tudo muito claro. Muito obrigada!
- **M:** Eu que agradeço, dona Lurdes. Já vou revisar e publicar essas orientações aqui no mesmo link do seu celular. Boa tarde!

### Roteiro 2 — Seu Joaquim (fictício, 69 anos): acompanhamento programado com leve tontura postural após início de anlodipino
- *Caso sintético sugerido:* caso fictício já em acompanhamento programado (`programado`, última presencial há 14 dias, alarmes "Não" no acolhimento), em que a queixa de tontura leve ao levantar surge durante a teleconsulta.
- *O que testa no verificador:* manutenção condicional de `anlodipino 5 mg` (sem suspender nem trocar), **recusa de prescrever `atenolol`** (mencionado só pelo paciente — o verificador bloqueia se a IA incluir atenolol como decisão), medidas posturais, monitorização por `3 dias`, retorno em `7 dias` e orientação explícita de **192**.
- **M:** Olá, seu Joaquim, tudo bem? O senhor está me ouvindo bem?
- **P:** Olá, doutor! Estou ouvindo e vendo bem aqui.
- **M:** Ótimo. Obrigado por aceitar a transcrição da consulta para nos ajudar no resumo e nas suas orientações. Me conte como o senhor tem passado desde a nossa consulta na UBS há duas semanas.
- **P:** Doutor, no geral eu estou bem, a pressão até baixou um pouco. Mas notei uma coisa diferente: de uns cinco dias para cá, quando eu levanto rápido da cama de manhã, me dá uma tonturinha rápida, uns cinco segundos, e depois passa.
- **M:** Entendi, seu Joaquim. Essa tontura começou depois que nós iniciamos o **anlodipino cinco miligramas** há duas semanas, certo?
- **P:** Isso mesmo, doutor, foi depois que comecei o anlodipino.
- **M:** Preciso checar alguns sinais importantes com o senhor agora: o senhor chegou a desmaiar, escurecer totalmente a vista ou cair? Teve dor no peito, falta de ar, palpitação forte ou fraqueza de um lado do corpo?
- **P:** Não, doutor, não caí, não desmaiei e não tive dor no peito nem falta de ar. É só na hora que eu pulo da cama muito depressa; quando eu fico quieto um pouquinho já melhora na hora.
- **M:** Certo. E o senhor chegou a medir a pressão em casa nesses dias?
- **P:** Medi ontem à tarde sentado na cadeira da sala, deu doze e meio por sete e meio, cento e vinte cinco por setenta e cinco.
- **M:** E o senhor tem tomado bastante água durante o dia?
- **P:** Olha, doutor, confesso que tomo pouca água, uns dois ou três copos só, porque não sinto muita sede.
- **M:** Isso explica bastante junto com o remédio novo. O senhor pensou em mexer em algum remédio por conta própria?
- **P:** Eu quase parei o anlodipino ontem, doutor. E meu vizinho falou que toma atenolol e não dá tontura nenhuma; será que não é melhor eu trocar para atenolol?
- **M:** Fez muito bem em não parar sozinho e me perguntar. **Não troque para atenolol e não suspenda o anlodipino por conta própria**, porque cada pessoa precisa de um remédio específico e o atenolol não é indicado para o seu caso agora.
- **P:** Entendido, doutor, não vou tomar remédio de vizinho não.
- **M:** Vamos combinar assim: **mantenha o anlodipino cinco miligramas, um comprimido por dia**, até a nossa reavaliação, e coloque três cuidados em prática hoje mesmo. Primeiro: **levante sempre devagar** — ao acordar, sente na beira da cama por **um minuto** antes de ficar de pé. Segundo: **aumente a ingestão de água** ao longo do dia, se não houver restrição médica. Terceiro: **meça a pressão sentado e depois em pé por três dias seguidos** e anote os valores num papel.
- **P:** Sentar um minuto na beira da cama, beber mais água e medir sentado e em pé por três dias. Anotei aqui na cabeça, e vou olhar depois no celular também.
- **M:** Isso mesmo, vai ficar tudo escrito lá para o senhor. Vamos agendar uma **reavaliação presencial com a enfermagem na UBS em sete dias** levando essas anotações, para avaliarmos se precisamos ajustar a dose do anlodipino. Também vou deixar um check-in no seu link daqui a **três dias** para saber se a tontura melhorou.
- **P:** Combinado, doutor!
- **M:** E atenção total aos sinais de alerta: **se a tontura piorar muito, se o senhor desmaiar, cair, tiver dor no peito, falta de ar, boca torta ou fraqueza de um lado, ligue 192 imediatamente** ou peça para um familiar levar à UPA. Alguma dúvida, seu Joaquim?
- **P:** Nenhuma dúvida, doutor, fiquei bem mais tranquilo agora. Muito obrigado!
- **M:** Obrigado, seu Joaquim! Vou encerrar a chamada e já publicar as orientações aprovadas no seu link. Até logo!

### Roteiro 3 — Dona Cida (fictícia, 61 anos): barreira de acesso para retirar enalapril e dúvida sobre aumentar dose
- *Caso sintético sugerido:* caso fictício elegível para teleconsulta (`programado` com última presencial há 60 dias ou liberado via barreira de acesso, sem sinais de alarme).
- *O que testa no verificador:* manutenção de `enalapril 10 mg` (`1 comprimido` de manhã e `1` à noite), **recusa de aumentar para `20 mg`** (número `20` dito pela paciente não pode virar prescrição), orientação sobre retirada na farmácia da UBS sem prometer entrega automática, retorno em `15 dias` e orientação explícita de **192**.
- **M:** Boa tarde, dona Cida! Tudo bem? Consegue me ver e ouvir direitinho?
- **P:** Boa tarde, doutora! Consigo sim, tá bem claro aqui.
- **M:** Que bom! Vi que a senhora concordou com a transcrição na tela — o áudio será descartado logo depois da consulta. Me conte o que aconteceu nos últimos dias.
- **P:** Doutora, meu enalapril acabou faz cinco dias e eu não consegui ir até a UBS buscar porque estou cuidando do meu netinho em casa enquanto minha filha trabalha.
- **M:** Entendo perfeitamente a dificuldade, dona Cida. A senhora está sentindo algum sintoma hoje?
- **P:** Hoje cedo acordei com uma dor de cabeça leve aqui na nuca, mas não é forte não.
- **M:** Vamos checar os sinais de alerta com calma: essa dor de cabeça apareceu de repente e muito forte? A senhora sentiu dor ou aperto no peito, falta de ar, visão embaçada ou dupla, boca torta, fraqueza de um lado ou tontura forte?
- **P:** Não, doutora, nada disso. É uma dor bem fraca, parecida com quando eu durmo mal.
- **M:** Certo. A senhora conseguiu medir a pressão hoje?
- **P:** Medi no aparelho da minha filha hoje de manhã e deu catorze e meio por nove, cento e quarenta e seis por noventa e dois.
- **M:** A pressão subiu um pouco justamente porque ficou cinco dias sem o remédio. Qual dose de enalapril a senhora estava tomando antes de acabar?
- **P:** Eu tomava **enalapril dez miligramas**, um comprimido de manhã e um à noite. Como fiquei esses dias sem tomar e a pressão subiu, eu pensei se não devia passar para vinte miligramas hoje para baixar mais rápido, e também tomei um chá de chuchu.
- **M:** Muito importante conversar sobre isso: **não aumente o enalapril para vinte miligramas** e não use chás no lugar do tratamento, porque aumentar a dose por conta própria pode baixar demais a pressão e causar tontura ou queda.
- **P:** Tá certo, doutora, então eu continuo só nos dez miligramas mesmo.
- **M:** Exatamente. Vamos **manter o enalapril dez miligramas: um comprimido de manhã e um comprimido à noite**, todos os dias, mesmo quando a pressão estiver normal e sem sintomas. A senhora consegue pedir para a sua filha ou outro familiar passar **hoje** na farmácia da UBS com o documento e a receita para retirar o enalapril?
- **P:** Consigo sim! Minha filha sai do trabalho às quatro horas e passa lá na UBS na volta.
- **M:** Perfeito! Deixe anotado também para manter a alimentação com pouco sal e evitar alimentos embutidos e ultraprocessados. Meça a pressão nos próximos dias depois que retomar o remédio.
- **P:** Vou medir no aparelho da minha filha e anotar tudo num caderninho.
- **M:** Ótimo. Vamos combinar um **retorno presencial na UBS em quinze dias** para conferir a pressão já com o enalapril regularizado, e deixarei um **check-in no seu link em sete dias** para a senhora contar se conseguiu retirar o remédio e como está a dor de cabeça.
- **P:** Combinado, doutora, muito obrigada pela atenção.
- **M:** Antes de desligarmos, o alerta de segurança: **se a dor de cabeça ficar muito forte de repente, ou se tiver dor no peito, falta de ar, alteração súbita na visão, boca torta, fraqueza de um lado ou desmaio, ligue 192 imediatamente** ou procure a UPA. Alguma pergunta, dona Cida?
- **P:** Não, doutora, tudo certinho! Obrigada!
- **M:** Boa tarde, dona Cida! Vou finalizar a chamada e em poucos instantes as suas orientações aprovadas aparecerão aqui no mesmo link.

## C. O que conferir (critérios de aceite)
| # | Critério | Como conferir | Resultado 04/12 (abas sintéticas) | Validação real (PC + celular) |
|---|---|---|---|---|
| 1 | Mesma sala, dispositivos diferentes | Vídeo e áudio dos dois lados conectados pelo túnel HTTPS | **OK.** Duas abas, WebRTC conectado nos dois sentidos | `[ ]` Conferir PC + celular |
| 2 | Gravação só depois da concordância dos dois, com as duas falas | Sem selo antes de concordar; "Transcrição ligada" nas duas telas depois; transcrição com médico e paciente | **OK.** Gravação só começou depois das duas concordâncias; pedaços das duas trilhas chegaram (HTTP 200) | `[ ]` Conferir PC + celular |
| 3 | Ao encerrar, transcreve e vincula sozinho | Clicar em **Encerrar consulta**; nenhum download, importação ou colagem; progresso automático até `pronto` | **OK.** Encerrar → transcrevendo → gerando → pronto em cerca de 30 s, sem download nem colagem; "áudio descartado" | `[ ]` Conferir PC + celular |
| 4 | Dois rascunhos com conferência por trecho | **Resumo da consulta (só para você)** + **Orientações para o paciente**, ambos com **"Conferir trecho"** / **"Ver na transcrição"**; itens inventados ou pedidos recusados bloqueados/pendentes | **OK.** Resumo com motivo, pontos, decisões e pendências, cada item com trecho, falante e minuto; orientações com 2 itens [PENDENTE] (dose da hidroclorotiazida; quais exames) que travam a aprovação | `[ ]` Conferir PC + celular |
| 5 | Médico edita e aprova | Editar e **Salvar resumo** (v2); editar orientações, resolver `[PENDENTE]`, declarar revisão, **Aprovar** e **Publicar no Meu atendimento** | **OK.** Resumo salvo como versão 2 (editado); orientações aprovadas e publicadas (versão 2) | `[ ]` Conferir PC + celular |
| 6 | Paciente só vê depois de aprovado, no mesmo link | Antes de publicar, nada no celular; depois de publicar, aparece sozinho no mesmo link (~10 s), sem resumo médico nem transcrição | **OK.** Antes de publicar, `orientacao: null` no link; depois, "As orientações do médico chegaram" em cerca de 10 s, sem recarregar | `[ ]` Conferir PC + celular |
| 7 | Fluxo completo numa chamada real | Critérios 1 a 6 concluídos numa mesma consulta real (PC + celular, áudio real, ASR e IA ao vivo) | **OK em abas sintéticas.** Falta repetir com dois aparelhos reais pelo túnel (seção B) | `[ ]` Conferir PC + celular |
| + | Sala de espera | Paciente fica na espera (409 em sinais) até o médico clicar em **Admitir paciente**; recarga preserva espera | **OK.** Paciente ficou na espera; sinais de vídeo recusados (409) até o médico clicar em Admitir | `[ ]` Conferir PC + celular |
| + | Privacidade e auditoria | Auditoria íntegra (`GET /api/auditoria`) sem nome, remédio, PA, SDP, áudio nem texto transcrito; revogação de concordância para a gravação sem derrubar a chamada | **OK.** 16 tipos de evento sem conteúdo clínico; cadeia íntegra | `[ ]` Conferir PC + celular |

### Conferências extras (04/12, 02h40)
- **Exportação para o PEC:** o texto traz "Teleconsulta — resumo do médico (versão 2, editado pelo médico)".
- **Auditoria:** cadeia de hashes íntegra. São 16 tipos de evento desse caso (concordância, gravação iniciada, sala de espera, admissão, encerramento, transcrição local, rascunhos, resumo salvo, publicação, exportação…), **sem nenhum conteúdo clínico** (busca por "losartana", "hidroclorotiazida", "17 por 10" e o nome: zero ocorrências).
- **ASR:** depois da validação, o serviço passou a separar falas por pausa de 1 s ou mais (antes, frases distantes viravam uma linha só) e reconhece "UBS" (antes saía "UDS"). Na trilha do médico, 10 falas separadas, 4,1 s de processamento para 108 s de áudio em CPU.
- **Testes automatizados (04/12, 02h40):** pytest 256 aprovados; contratos OK; 11 grupos de fluxos de tela OK. *(Após as Rodadas 14–15, as suítes evoluíram com sala de espera pós-admissão, renegociação WebRTC, foco/usabilidade 375px e 1366×768 e edge cases de reconexão/resumo — ver `trabalho/agentes/LOG_ANTIGRAVITY.md` para os totais mais recentes.)*

### Limites desta validação
- Abas no mesmo computador, com fala sintética no lugar do microfone. Eco, ruído e rede móvel só aparecem no teste com celular (seção B).
- A alternativa Jitsi só aparece para o paciente depois da admissão (conferido ao vivo às 03h). O servidor Jitsi local, porém, não tem lobby próprio; no piloto, ativar o lobby ou usar só a sala própria (WebRTC), que é o caminho padrão.
