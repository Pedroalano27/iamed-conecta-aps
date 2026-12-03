# AcolheAPS — aplicação da avaliação de UX do Bruno

A avaliação de Bruno corresponde ao commit 5347e27. A implementação partiu de c6cfeb0 e está no working tree.

## Situação por achado

| ID | Situação | Resultado |
| --- | --- | --- |
| H1 | Parcial | O painel de modo começa recolhido a cada pergunta e pode ser aberto em **Trocar modo**. A via humana pede confirmação antes do envio. O layout foi compactado para 375×812. Falta medir, no navegador, se as três respostas cabem em todas as perguntas nessa altura. |
| H2 | Feito | **Sim**, **Não** e **Não sei** têm o mesmo tamanho, estilo e peso visual. Ao rever uma pergunta, apenas a resposta registrada ganha o destaque de seleção. |
| H3 | Não feito | Fora do escopo. A equipe médica precisa decidir a recuperação de um **Sim** marcado por engano. O teste de fluxo cobre o 192 síncrono, com foco no título, antes de qualquer requisição. |
| H4 | Feito | O retorno de **Aprovar** aparece junto ao botão. O erro recebe foco e a região tem `aria-live`. O fluxo usa uma falha simulada para verificar a mensagem e o foco. |
| H5 | Feito | A decisão e o título **Por que esta prioridade?** vêm primeiro. Cada motivo se expande para mostrar dado, regra, fonte e trecho. As lacunas começam recolhidas, com contagem e uma linha por pergunta, e o formulário de reclassificação vem antes dos campos extraídos. |
| H6 | Feito | O servidor diz **Você está aprovando** e o botão diz **Li, revisei e confirmo a aprovação**. O fluxo cobre cancelamento, confirmação reforçada e envio separado. |
| H7 | Feito | Fila e revisão mostram nomes legíveis de regras. A teleconsulta usa rótulos como **Quem falou — Médico(a)** e **Origem — Transcrição da consulta**. Na tela do paciente, saiu o identificador do cabeçalho e a lacuna de pressão virou uma pergunta em linguagem comum. |
| H8 | Feito | Os fatos precedem a orientação, com ações em duas colunas e lacunas recolhidas. A tela final esconde o acesso à via humana e limpa a mensagem de troca de modo. A troca continua disponível para ajustar a autoria das confirmações. |
| H9 | Feito | O seletor deu lugar aos botões **Falar**, **Digitar** e **Alguém me ajuda**. Quando o navegador não oferece ditado, **Falar** fica desabilitado com uma explicação. |
| H10 | Feito | A API já identificava a equipe pela sessão. A revisão e a teleconsulta passaram a mostrar o perfil da sessão e retiraram os campos de identificação editáveis. |
| H11 | Já estava feito | A rota `/` em c6cfeb0 redireciona para a página inicial do AcolheAPS. |
| H12 | Feito | A mensagem de modo só aparece ao selecionar outro modo. Começar as perguntas, selecionar o modo ativo e mudar apenas quem ajuda dispensam o aviso. |
| H13 | Feito | O perfil ACS vê apenas opções de manutenção ou elevação da prioridade. Marcadores `[PENDENTE` no texto desabilitam **Aprovar** e exibem a causa. Os testes exercitam a prevenção na interface e a recusa pela API. |
| H14 | Feito | O erro aparece imediatamente abaixo da caixa de consentimento, com vínculo acessível e foco na caixa. |
| H15 | Feito | A tela sem casos diz **carregue os três exemplos**. |
| H16 | Feito | O espaço de vídeo segue a altura do conteúdo, com a transcrição logo abaixo. **Falha de envio** aparece no estado atual, fora da sequência de etapas. A altura percebida ainda precisa de conferência no navegador. |
| A1 | Feito | A escala do paciente tem mínimo de 16 px e a fonte base é de 18 px. A inspeção dos estilos computados no navegador continua pendente. |
| A2 | Feito | A borda `#6d857b` dos campos tem contraste calculado de 3,97:1 sobre branco, 3,65:1 sobre o fundo geral e 3,91:1 sobre o painel do rascunho. |
| A3 | Parcial | A grade empilha abaixo de 760 px e os campos e as colunas podem encolher. Falta medir a largura real a 320 px com rascunho, modal e seletor de data. |
| A4 | Feito | A fila restaura o foco no link do mesmo caso após um redesenho e volta ao filtro se o caso sair da lista. O horário fica fora da região de anúncios. O teste cobre atualização automática com chegada de um caso. |
| A5 | Feito | O menor tamanho definido na escala da equipe é de 13 px, inclusive nas informações de auditoria. |
| V1 | Feito | Saíram as sobrelinhas decorativas. **Revisão integral obrigatória** continua no rascunho e a contagem de perguntas permanece no paciente. |
| V2 | Feito | Saíram as setas decorativas de navegação. As setas que indicam mudança de prioridade ou resultado de check-in continuam com essa função. |
| V3 | Feito | Painéis, cartões e controles compartilham dois raios de borda. A sombra fica reservada ao modal, e a fila preserva as bordas de prioridade. |
| V4 | Feito | A escala compartilhada usa seis tamanhos principais, com valores próprios para os textos menores e de base do paciente. |
| V5 | Feito | A abertura dá destaque ao fluxo do protótipo. A IA organiza o relato, regras fixas classificam a prioridade e o profissional decide o atendimento. |

## Arquivos alterados

- `base/web/acolhe/paciente.html`, `paciente.js` e `styles.css` para o fluxo do paciente e os estilos compartilhados.
- `base/web/acolhe/caso.html`, `fila.html` e `app.js` para a revisão, a fila e os rótulos compartilhados.
- `base/web/acolhe/teleconsulta.html` e `teleconsulta.js` para o rascunho, a aprovação e a grade da teleconsulta.
- `base/web/acolhe/index.html` e `acompanhamento.html` para o polimento das telas.
- `base/app/main.py` para a frase do modal de confirmação reforçada.
- `base/web/acolhe/tests/contratos.py` e `fluxos.cjs` para as verificações da interface e das travas existentes.
- `trabalho/revisao_cruzada/saida/ux_codex_RELATORIO.md` para este relatório.

## Testes executados em `base/`

| Comando | Resultado |
| --- | --- |
| `.venv/Scripts/python.exe -m pytest -q` | **70 passaram** na execução final. A execução inicial passou em 66 e teve quatro erros de preparação de `tmp_path` por permissão no Windows. A repetição usou diretório temporário no workspace e herança de permissões apenas para a criação de subdiretórios desse teste. |
| `.venv/Scripts/python.exe -B web/acolhe/tests/contratos.py` | **5 passaram**. |
| `.venv/Scripts/python.exe -B web/acolhe/tests/servidor.py 8769` | Executado em segundo plano para os fluxos. Encerrado ao final e porta 8769 conferida. |
| `node web/acolhe/tests/fluxos.cjs` | **8 grupos passaram**. |
| `node --check` | **3 arquivos passaram**, com checagem individual de `app.js`, `paciente.js` e `teleconsulta.js`. |

## Conferência visual no navegador

A aprovação automática de controle recusou o acesso ao Chrome. O navegador integrado estava indisponível e o Chrome headless falhou ao iniciar por permissão do ambiente. Os testes de fluxo usam um DOM mínimo e não medem a dobra ou a largura real.

- **Paciente em 375×812.** Conferir todas as perguntas, em especial as de texto mais longo. Na vista inicial de cada pergunta, os três botões devem caber sem rolar. Conferir também o tamanho computado do aviso, do passo, da contagem de perguntas e do rodapé. Verificar o modal da via humana, o retorno do foco e a leitura imediata do 192 com leitor de tela.
- **Revisão em 1280×800.** Abrir o exemplo do José. Conferir a decisão e a justificativa na primeira tela, a lista de lacunas ao expandir e a localização dos trechos quando há grifos do relato.
- **Teleconsulta em 320×640.** Conferir a ausência de rolagem horizontal com a transcrição, o rascunho, a confirmação reforçada e o seletor de data. Conferir a altura do espaço de vídeo e o erro junto a **Aprovar**.
- **Fila com teclado e leitor de tela.** Deixar o foco em **Revisar caso** por dois ciclos de 10 segundos, com entrada de outro caso na fila. Conferir a posição visível do foco e o silêncio do horário de atualização.
- **Celular real.** Conferir o layout no Safari, o ditado e a reprodução dos áudios, além do zoom de 200%.
