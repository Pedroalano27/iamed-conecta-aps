Avaliação de Frontend e Usabilidade — Conecta APS

Dec 3, 2026 · @Bruno

O frontend do AcolheAPS tem uma base sólida de segurança e de acessibilidade semântica. O ponto fraco é a tela do paciente no celular, a primeira que a banca vê: ela destaca o "Sim" e esconde o "Não". Encontrei 26 problemas: 5 de severidade 3 (maior), 12 de severidade 2 e 9 de severidade 1. Nenhum é catastrófico.

Avaliei o commit 5347e27 em 03/12/2026. Naveguei as 6 telas no Chromium (desktop), em 375×812, 320×640 e 1280×800, usando o servidor de teste do projeto (regras reais, IA simulada, só dados sintéticos). Os critérios foram a skill Frontend Design da Anthropic, as 10 heurísticas de Nielsen e a WCAG 2.2 AA. Cada achado diz se foi observado no navegador ou lido no código. A severidade segue a escala de Nielsen: 0 = não é problema, 1 = cosmético, 2 = menor, 3 = maior, 4 = catástrofe.

O que corrigir primeiro (detalhes na seção Recomendações):

Tela do paciente no celular (H1, H2): em 375×812, só o "Sim" cabe na tela, e ele é o único botão preenchido.

"Sim" por engano (H3): não há como desfazer; o bloco do 192 fica na tela mesmo depois da correção.

Revisão do caso (H5): lacunas e fatos sempre vêm antes da decisão sugerida; no caso do José, ela começa a 2.181px do topo, depois de 8 cartões de lacuna.

Teleconsulta (H4): o erro de "Aprovar" aparece fora da tela, 1.368px acima do botão.

O que manter: o alerta do 192 é imediato, enorme e fica numa região de alerta para leitor de tela; a cadeia "Dado → Regra → Fonte → Trecho" explica cada prioridade; as travas (justificativa para baixar prioridade, [PENDENTE] bloqueando a aprovação, confirmação reforçada) funcionam como prometido.

Design visual (skill Frontend Design)

O visual é calmo, coerente e concentra a ousadia num só lugar, o alerta do 192. O que destoa são marcas de template que a skill aponta como padrão automático, não como escolha. A skill não define limites numéricos: os números abaixo vêm do código e da WCAG.

Boas práticas

Paleta ligada ao tema: verde de saúde e quatro cores de prioridade, definidas em variáveis CSS (styles.css:2-17). [código]

Ousadia num só lugar, como a skill pede: o bloco "Ligue 192 agora" é o único fundo saturado da interface, com título de 32px e botão branco de 64px. [navegador]

Movimento contido: só transições de fundo de 0,15s, desligadas com prefers-reduced-motion (styles.css:1140). Há também estilos de impressão. [código]

Nenhum recurso externo: a fonte do sistema (system-ui) faz a página abrir offline e rápida no celular. A skill pede uma fonte escolhida de propósito; aqui a escolha se justifica pelo contexto, mas dá pouca personalidade. [código]

Botões que dizem o que acontece: "Enviar para a equipe", "Ligar para 192", "Salvar correção", "Começar outro acolhimento". [navegador]

Problemas

| ID | Problema | Evidência | Sev. | Quem muda |
| V1 | Uma sobrelinha em caixa alta e espaçada acima de quase todo título (14 nas telas), uma das marcas de template que a skill lista. Algumas informam ("Pergunta 1 de 6", "Revisão integral obrigatória"); outras só enfeitam ("Cuidado que começa pela escuta", "Estamos aqui para ouvir"). | Classe .eyebrow em 14 lugares [código]; 11,7px em caixa alta no paciente [navegador] | 2 | Bruno |
| V4 | Não há escala tipográfica: são 33 valores de font-size, 16 deles entre 0,72rem e 0,94rem. Na prática, sobra texto miúdo nas telas da equipe (ver A5). | styles.css [código] | 2 | Bruno |
| V2 | Setas "→" no fim de 11 links e botões, e textos unidos por " · " ("Passo 1 de 5 · Sua escolha"). A skill lista os dois como enfeite de template. | index.html, app.js [código] | 1 | Bruno |
| V3 | Kit de cartões genérico: cartões iguais com a mesma sombra (--shadow) e 12 raios de borda diferentes (de 3 a 20px), sem relação com a hierarquia. | styles.css [código] | 1 | Bruno |
| V5 | O destaque da página inicial é genérico ("Uma porta de entrada. Uma equipe para acolher.", com um "+" decorativo). A skill pede abrir com o elemento mais característico do tema: aqui, a pergunta de alarme ou a frase do README "a IA organiza o relato, regras fixas classificam, o profissional decide". | Página inicial [navegador] | 1 | Bruno |

Heurísticas de Nielsen

As 10 heurísticas têm pelo menos uma boa prática sólida. Os problemas maiores estão na prevenção de erros e no minimalismo da tela do paciente no celular, e na hierarquia das telas da equipe.

Boas práticas por heurística

| # | Heurística | O que já funciona |
| 1 | Visibilidade do estado do sistema | "Passo N de 5" com barra de progresso; ciclo do rascunho com a etapa atual destacada; fila com "Atualizado às 15:58:50" e o tempo de espera de cada caso. [navegador] |
| 2 | Correspondência com o mundo real | Perguntas de alarme em linguagem leiga ("boca torta, fraqueza de um lado do corpo ou fala enrolada"); motivos para não ir à UBS na fala do dia a dia ("Não tenho transporte ou é longe"). [navegador] |
| 3 | Controle e liberdade | "Voltar" em cada passo; trocar de modo preserva as respostas; Esc cancela a confirmação reforçada e avisa "sem nova aprovação e sem envio". [navegador] |
| 4 | Consistência e padrões | As mesmas 4 cores de prioridade, sempre com a palavra, em fila, revisão, teleconsulta e acompanhamento. [navegador] |
| 5 | Prevenção de erros | Para baixar a prioridade, exige papel e justificativa de 10+ caracteres e mostra a direção ("Prioritário → Programado. Você está baixando a prioridade"). [PENDENTE] bloqueia a aprovação, e texto da IA sem edição pede confirmação reforçada. [navegador] |
| 6 | Reconhecer em vez de lembrar | "Por que esta prioridade?" mostra Dado → Regra → Fonte → Trecho; o fato a confirmar vem com o valor lido ("Sim, está acontecendo"). [navegador] |
| 7 | Flexibilidade e eficiência | Modo assistido (ACS ou familiar), via humana sem IA, filtro por prioridade e atualização automática que pode ser desligada. [navegador] |
| 8 | Estética e minimalismo | Fluxo do paciente em coluna única de 620px, com uma pergunta de alarme por vez. [navegador] |
| 9 | Reconhecer e recuperar erros | As mensagens dizem o que fazer ("escreva uma justificativa com pelo menos 10 caracteres"); falha de rede lembra "Se houver urgência, ligue 192" (app.js:106-107). [navegador e código] |
| 10 | Ajuda e documentação | Consentimento em 3 pontos (o que coletamos, quem vê, não é emergência); o acompanhamento mostra a regra de cada resposta ("Piorou → volta à fila"). [navegador] |

Problemas (da maior para a menor severidade)

| ID | Heur. | Problema | Evidência | Sev. | Quem muda |
| H1 | 8, 5 | No celular (375×812), na pergunta de alarme só o "Sim" cabe na tela; "Não" e "Não sei" ficam abaixo da dobra (de 819 a 945px). O painel de modo fixo acima (208px) empurra as respostas para baixo. O mesmo painel traz "Prefiro atendimento humano sem IA", que envia o formulário num toque, sem confirmação (paciente.js:224, lido no código). | paciente.html:22 [navegador] | 3 | Bruno |
| H2 | 5 | "Sim" é o único botão preenchido entre Sim, Não e Não sei. Somado a H1, a resposta que leva ao 192 é a única visível e a mais chamativa. A trava "Sim mostra o 192 na hora" continua; muda só o peso visual. | paciente.html:35 [navegador] | 3 | Bruno |
| H3 | 3 | Não dá para desfazer um "Sim" por engano: não existe "marquei errado". Voltar e responder "Não" deixa o bloco vermelho do 192 na tela de vez, e a pergunta seguinte desce ainda mais. | paciente.js:58-70 [navegador] | 3 | Pedro e Godoy (trava de segurança) |
| H4 | 1, 9 | Na teleconsulta, o erro de "Aprovar" (por exemplo, pendência no texto) aparece 1.368px acima do botão, fora da tela. O médico clica e nada muda à vista. | teleconsulta.html:27 [navegador] | 3 | Bruno |
| H5 | 8 | Na revisão do caso, lacunas e fatos sempre vêm antes da decisão. No caso do José (todas as respostas "Não sei"), são 8 cartões amarelos, e a decisão começa a 2.181px do topo (quase 3 telas no desktop). A reclassificação fica a 5.176px. Cada cartão repete a mesma pergunta 3 vezes. | caso.html:6 [navegador] | 3 | Bruno |
| H6 | 4, 2 | O modal de confirmação reforçada diz "Você está enviando…" e o botão diz "confirmo o envio". Logo abaixo, porém, a tela diz que ele só aprova e que o envio é outra ação. | main.py:331-334, teleconsulta.html:45 [navegador] | 2 | Pedro (texto do servidor e rótulo especificado) |
| H7 | 2 | Nomes de sistema à vista: regras ("duvida_dor_peito") na fila e na revisão; "Falante: medico · Fonte: transcricao" no rascunho. O paciente vê "Acolhimento sintético #62c8bd13" e "PA atual: não informada". | app.js:66, teleconsulta.js:45, paciente.js:141 [navegador] | 2 | Bruno (rótulos); Pedro (texto das lacunas) |
| H8 | 8 | A tela final do paciente pergunta "Foi isso que você quis dizer?", mas começa pela orientação. Tem 2.109px e mantém o botão desativado "Prefiro atendimento humano sem IA" e a mensagem velha "Modo atualizado…". Cada fato ocupa cerca de 270px com 4 botões; com 6 fatos, seriam 24 botões. | Tela final [navegador]; 4 botões por fato em paciente.js:74 [código] | 2 | Bruno |
| H9 | 6 | O modo de resposta é um menu suspenso num painel separado, e o passo 2 se chama "Escolha seu modo acima". Para um idoso, 3 botões visíveis (Falar, Digitar, Alguém me ajuda) dispensam lembrar o que há no menu. | paciente.html:23,34 [navegador] | 2 | Bruno |
| H10 | 5 | Os campos de identificação vêm com valor preenchido ("enfermeiro-demo", "medico-demo"), não com um exemplo apagado. Segundo a revisão de 03/12, o que se digita gruda no texto; aqui só conferi o valor preenchido. | caso.html:10, teleconsulta.html:15 [navegador] | 2 | Bruno |
| H11 | 4 | O endereço raiz do servidor (/) abre a página antiga "Resumo estruturado de atendimento (exemplo)", com "LLM: anthropic", e não o AcolheAPS. | main.py:32 [navegador] | 2 | Pedro |
| H12 | 1 | "Modo atualizado. Suas respostas e seu relato foram preservados." aparece ao começar as perguntas, sem a pessoa ter trocado de modo. | paciente.js:223 [navegador] | 1 | Bruno |
| H13 | 5 | A opção ACS fica disponível para baixar prioridade e só é recusada depois do envio. "Aprovar" fica ativo mesmo com [PENDENTE] no texto. | Revisão e teleconsulta [navegador] | 1 | Bruno |
| H14 | 9 | O erro do consentimento aparece no topo, meio cortado (22px acima da tela) e longe da caixa de marcar. | paciente.js:220 [navegador] | 1 | Bruno |
| H15 | 9 | Caractere corrompido na tela sem casos: "carregue os tr?s exemplos". | app.js:190 [código] | 1 | Bruno |
| H16 | 8 | Na teleconsulta, o espaço reservado do vídeo ocupa metade da primeira tela; a transcrição e o rascunho, o momento "a IA não inventa", ficam abaixo da dobra. A barra de estados mostra "Falha de envio" como se fosse a última etapa. | Teleconsulta [navegador] | 1 | Bruno |

Acessibilidade e responsividade

A base técnica passa na maior parte da WCAG 2.2 AA que deu para testar aqui. As falhas de WCAG estão no contraste da borda dos campos, no reflow da teleconsulta e no foco perdido na fila. Fora da WCAG, que não fixa tamanho mínimo de fonte, a tela do paciente não cumpre o mínimo do checklist da equipe. A tabela confere o checklist de trabalho/entregas/REVISAO_UX_BRUNO.md com medidas tiradas no navegador.

Checklist da revisão de 03/12

| Item | Resultado | Medida |
| Texto do paciente com 18px ou mais, nada abaixo de 16px | Falha (A1) | Faixa "Protótipo…" com 11,7px; "Pergunta 1 de 6" com 11,7px; "Passo 1 de 5" com 14,4px; "Em caso de urgência, SAMU 192" com 13,6px |
| Contraste de texto de 4,5:1 ou mais (1.4.3) | Passa | Menor valor entre os 13 pares de texto calculados: 5,36:1 (texto atenuado sobre o fundo) |
| Cor nunca é a única pista | Passa | Toda prioridade vem com a palavra |
| Sem rolagem lateral em 320px (1.4.10) | Falha em 1 de 6 telas (A3) | A teleconsulta rola até 349px |
| Alvos de 48×48px ou mais | Passa no paciente | Botões de 56px; "Ligar para 192" com 64px; a caixa de marcar tem 23px, mas a linha inteira é clicável (309×86px) |
| Sim e Não bem separados | Parcial | 13,6px entre os botões, mas o "Não" fica fora da tela (H1) |
| Nada depende de gesto | Passa | Só toques e cliques |
| Uma pergunta por tela | Passa nas perguntas de alarme | A sigla "PA" ainda aparece para o paciente (H7) |
| "Ouvir de novo" em toda pergunta | Presente [código] | Áudio não testado |
| Microfone com estado claro | Presente [código] | "Microfone ativo…"; não testado |
| Foco visível | Passa | Contorno de 3px azul (#1956be), 6,2:1 sobre o fundo |
| Modal fecha com Esc | Passa | Esc cancela e avisa "sem nova aprovação e sem envio"; a devolução do foco não foi verificada |
| Nome acessível em botões e campos | Passa | 0 botões sem nome e 0 campos sem rótulo nas 6 telas |
| Alerta do 192 anunciado na hora | Passa | Região role="alert" criada antes do clique; o foco vai para o título (anúncio em leitor de tela real não testado) |

Também passam: lang="pt-BR", link "Pular para o conteúdo", um h1 por página e nenhum ID duplicado.

Problemas

| ID | Critério | Problema | Evidência | Sev. | Quem muda |
| A1 | Checklist da equipe (legibilidade) | As fontes em rem seguem o html (16px), não os 18px do body da página do paciente. Por isso o aviso obrigatório "Protótipo…" sai com 11,7px e a linha do SAMU 192 com 13,6px. | styles.css:474 [navegador] | 2 | Bruno |
| A2 | 1.4.11 | A borda dos campos (#8da59b) tem 2,63:1 sobre branco, abaixo dos 3:1. A borda dos botões secundários (#a6bcb2, 2,01:1) não é exigida, porque o texto já identifica o botão, mas reforçá-la ajuda: "Não" e "Não sei" são botões secundários. | styles.css:86,107 [código e cálculo] | 2 | Bruno |
| A3 | 1.4.10 | A teleconsulta transborda em 320px (349px de largura), o equivalente a zoom de 400% no desktop: a grade de vídeo e resumo não empilha. | Teleconsulta [navegador] | 2 | Bruno |
| A4 | 2.4.3 | A fila se redesenha a cada 10s: o foco do teclado volta ao início da página, e o leitor de tela ouve "Atualizado às…" a cada ciclo (a 4.1.3 permite, mas cansa). | app.js:159-178 [navegador] | 2 | Bruno |
| A5 | Legibilidade | Texto miúdo nas telas da equipe: 37 elementos abaixo de 13px no acompanhamento e 16 na fila e na página inicial. | Varredura das telas [navegador] | 1 | Bruno |

Recomendações priorizadas

A ordem segue o que a banca vê primeiro, e o MVP congela em 05/12, às 9h. Os itens 1, 2 e 7 dependem só do frontend (base/web/acolhe/); os itens 3 a 6 mexem, em parte, em trava de segurança ou em texto do servidor e precisam de combinação com o Pedro.

| Ordem | O que fazer | Achados | Quem | Onde mexer |
| 1 | Tela do paciente: recolher o painel de modo durante as perguntas (deixar um link "Trocar modo"), dar o mesmo peso visual a Sim, Não e Não sei e garantir que as 3 respostas caibam em 375×812. Trocar o menu suspenso de modo por 3 botões. | H1, H2, H9 | Bruno | paciente.html:22-35, styles.css |
| 2 | Corrigir os tamanhos de fonte da página do paciente: usar em ou subir a fonte do html só nessa página. | A1 | Bruno | styles.css:474 |
| 3 | Definir um "Marquei Sim por engano" no bloco do 192 que volte à pergunta e registre a correção, sem atrasar o alerta. | H3 | Pedro e Godoy | paciente.js:58-70 |
| 4 | Revisão do caso: subir a decisão e o "por quê" para o topo, recolher as lacunas numa lista curta e trocar os nomes de regra por frases. | H5, H7 | Bruno (Pedro para o texto das lacunas) | caso.html, app.js:59-71 |
| 5 | Teleconsulta: mostrar a mensagem ao lado do botão que a gerou e alinhar o texto do modal ao que ele faz ("aprovar", não "enviar"). | H4, H6 | Bruno e Pedro | teleconsulta.html:27,45, main.py:331 |
| 6 | Ajustes rápidos: exemplos apagados (placeholder) nos campos de identificação, raiz / abrindo o AcolheAPS, "tr?s" corrigido, contraste das bordas, teleconsulta que empilha em 320px e fila que preserva o foco e não anuncia toda atualização. | H10, H11, H15, A2, A3, A4 | Bruno (H11: Pedro) | caso.html:10, teleconsulta.html:15, main.py:32, app.js:159-190, styles.css |
| 7 | Polimento, se sobrar tempo: tirar as sobrelinhas que só enfeitam e as setas, montar uma escala de 5 ou 6 tamanhos de fonte e destacar na página inicial o modelo "a IA organiza, regras classificam, o profissional decide". | V1–V5, A5, H12–H14, H16 | Bruno | styles.css, index.html |

Limitações e próximos passos

Esta é uma inspeção de um único avaliador, sem usuários reais; Nielsen recomenda de 3 a 5 avaliadores para achar a maior parte dos problemas.

Servidor de teste: a extração é simulada (1 fato por relato, sem posição de grifo, hash de auditoria falso). Por isso os grifos do relato e os dados mascarados da revisão foram julgados pelo código, não pela tela.

Não testado: microfone, voz neural e voz do navegador, leitor de tela real (TalkBack ou Narrador), Safari no iPhone e zoom de 200% num celular de verdade.

Ambiente: Chromium (desktop), uma rodada em 03/12/2026, commit 5347e27.

Próximo passo: um teste de 15 minutos com 3 a 5 pessoas de 60 anos ou mais no fluxo do paciente, pensando em voz alta, anotando onde cada uma trava. Vale repetir depois das correções 1 e 2.

Fontes: skill Frontend Design (anthropics/skills) · trabalho/entregas/REVISAO_UX_BRUNO.md · código em base/web/acolhe/ e base/app/main.py.

