# AcolheAPS — caderneta de saúde da UBS

## Direção visual

Papel quase branco com temperatura levemente quente, tinta quase preta e azul-petróleo para navegação, controles e foco. Linhas de 1 px organizam as seções e separam os registros. Os raios são de 4 px nos controles e de 8 px no modal e no alerta. A sombra fica no modal. O bloco **Ligue 192 agora** conserva o maior destaque, com título de 32 px, fundo vermelho e botão de chamada de 64 px.

A família é `"Atkinson Hyperlegible Next", "Atkinson Hyperlegible", system-ui, sans-serif`. As declarações de 400 e 700 usam arquivos WOFF2 locais e `font-display: swap`. Os arquivos foram adicionados em paralelo por outra pessoa e ambos responderam com HTTP 200 na rota estática. A implementação mantém a pilha de fallback para quando a fonte local estiver ausente.

O paciente tem corpo de 18 px, textos auxiliares de 16 px, pergunta de 24 px e respostas de 20 px. As três respostas e o botão de áudio têm 56 px de altura, com alvos de pelo menos 48 px nos demais controles. A equipe tem corpo de 16 px, texto auxiliar de 14 px, títulos de seção de 22 px e números tabulares. A abertura usa título de 44 px em telas largas e de 32 px nas estreitas.

### Paleta e contraste

Contrastes calculados pela razão de luminância relativa sRGB. O texto usa o mínimo de 4,5:1. Bordas, faixas e outros indicadores usam o mínimo de 3:1.

| Uso | Primeiro plano | Fundo | Contraste |
| --- | --- | --- | --- |
| Texto principal | `#202827` | Papel `#f8f7f2` | 14,04:1 |
| Texto secundário | `#4c5c5d` | Papel `#f8f7f2` / foco suave `#e9f0f1` | 6,53:1 / 6,07:1 |
| Azul-petróleo | `#124957` | Papel `#f8f7f2` / branco `#ffffff` / suave `#e9f0f1` | 9,25:1 / 9,92:1 / 8,60:1 |
| Linha de separação | `#7e8986` | Papel / branco / suave | 3,37:1 / 3,61:1 / 3,13:1 |
| Borda dos controles e segmentos vazios | `#647675` | Papel / branco / suave | 4,46:1 / 4,78:1 / 4,15:1 |
| Texto do alarme | `#ffffff` | Vermelho `#8d1427` | 9,28:1 |
| Contorno do grifo ativo | `#956707` | Âmbar claro `#f7e5a7` | 3,96:1 |

| Prioridade | Texto | Fundo do rótulo | Texto sobre o rótulo | Faixa | Faixa sobre papel / foco |
| --- | --- | --- | --- | --- | --- |
| Imediato | `#9c2033` | `#fae8ea` | 6,67:1 | `#9c2033` | 7,34:1 / 6,82:1 |
| Prioritário | `#943e10` | `#f9ebe0` | 6,09:1 | `#943e10` | 6,62:1 / 6,16:1 |
| No dia | `#4b3400` | `#f7e5a7` | 9,34:1 | `#956707` | 4,64:1 / 4,31:1 |
| Programado | `#245d85` | `#e6eff8` | 6,06:1 | `#245d85` | 6,57:1 / 6,11:1 |

## Mudanças por tela

- **Início.** Duas entradas, **Sou paciente** e **Sou da equipe**, a frase sobre a divisão de responsabilidades e o bloco **Carregar demo** com os mesmos controles e resultados.
- **Paciente.** Cabeçalho com aviso de protótipo e SAMU 192. Dez desenhos vetoriais de traço uniforme acompanham as dez perguntas. Ícones com rótulos de texto distinguem **Sim**, **Não** e **Não sei** com o mesmo peso visual. O alto-falante usa o comando existente e a leitura automática continua quando a pessoa escolhe **Falar**. Os cinco segmentos têm uma descrição textual para leitor de tela. **Alguém me ajuda** abre as opções de resposta no topo das etapas. Durante a pausa do alarme imediato, a ajuda fica recolhida até a pessoa retomar o formulário. A via humana continua com confirmação. O relato, as confirmações e a orientação final usam a mesma linguagem visual.
- **Fila.** Contagem compacta e um link por caso, organizado em linha. A prioridade tem faixa e palavra, o motivo principal usa o rótulo da regra e a espera fica à direita. As setas verticais movem o foco e Enter ativa o link. A atualização periódica preserva o foco no mesmo caso ou volta ao filtro se ele sair da lista. O horário de atualização fica fora da região de anúncios.
- **Revisão.** A partir de 1100 px, o relato mascarado, os grifos e os campos extraídos ficam à esquerda. A decisão sugerida começa a coluna direita, seguida de justificativa, tarefas e reclassificação. Em telas estreitas, a decisão abre a coluna única. A interação que leva de um campo ao trecho grifado permanece disponível.
- **Teleconsulta.** O espaço de vídeo é um painel reservado e a transcrição vem logo abaixo. Linhas separam o resumo, o rascunho e as orientações aprovadas. A revisão integral continua indicada por texto.
- **Acompanhamento.** Registros e ações de check-in usam linhas mais compactas. A auditoria segue na coluna lateral em telas largas e abaixo dos casos em telas estreitas.

O contrato atual de fila fornece o ID curto e, quando houver, a interface aceita nome e idade explícitos. O marcador **192 mostrado** usa o sinal explícito quando disponível ou a evidência de alarme respondido no formulário, alarme contradito ou IA ainda lendo após o alerta. A lista da API não confirma todas as exibições do aviso. Casos classificados apenas pelo relato podem, portanto, aparecer sem esse marcador.

## Arquivos desta rodada

- `base/web/acolhe/styles.css`, `index.html`, `paciente.html`, `paciente.js`, `fila.html`, `caso.html`, `teleconsulta.html`, `acompanhamento.html` e `app.js`.
- `base/web/acolhe/tests/contratos.py` e `fluxos.cjs`, com as verificações anteriores e cobertura para as dez figuras, o botão de áudio, a ajuda, a navegação por setas e a restauração de foco.
- `trabalho/revisao_cruzada/saida/design_codex_RELATORIO.md`.

## Testes executados em `base/`

| Comando | Resultado |
| --- | --- |
| `.venv/Scripts/python.exe -m pytest -q` | 72 passaram e 4 deram erro na preparação de `tmp_path` por permissão no Windows. |
| Repetição do pytest com `--basetemp` exclusivo no workspace | **76 passaram**. A criação de subpastas herdou as permissões do workspace somente nessa execução. O diretório temporário foi removido. |
| `.venv/Scripts/python.exe -B web/acolhe/tests/contratos.py` | **5 passaram**. |
| `.venv/Scripts/python.exe -B web/acolhe/tests/servidor.py 8771` | Servidor em segundo plano, encerrado ao final. Porta 8771 conferida sem escuta. |
| `ACOLHE_TEST_SERVER=http://127.0.0.1:8771 node web/acolhe/tests/fluxos.cjs` | **8 grupos passaram**, incluindo foco no título do alarme antes de qualquer requisição. |
| `node --check` para `app.js`, `paciente.js` e `teleconsulta.js` | **3 verificações passaram**. |

## Conferência visual pendente

O host de acesso ao navegador integrado estava indisponível e o Chromium headless não iniciou. Os fluxos executam com um DOM de teste, sem medidas de layout.

- Em **375×812**, verificar as três respostas acima da dobra nas dez perguntas, com atenção às de visão e histórico. Repetir com a fonte local e com o fallback.
- Em **320 px**, medir a largura com o painel de ajuda, os fatos, os modais e o seletor de data. Conferir os alvos, o foco visível e o zoom de 200%.
- Na **fila**, conferir a leitura dos marcadores, a posição do foco após uma atualização real e o silêncio do horário com leitor de tela.
- Na **revisão**, conferir a passagem de uma para duas colunas em 1100 px e a localização de um grifo. Na **teleconsulta**, conferir a proporção da área reservada e a revisão do rascunho em tela estreita.
- Em **celular real**, conferir a clareza dos desenhos, o áudio e o ditado, além do anúncio imediato do 192 por leitor de tela.
