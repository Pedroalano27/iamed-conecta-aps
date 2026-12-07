# Briefing — vídeo final de demonstração do AcolheAPS (05/12/2026, madrugada)

Instruções do Pedro (PO), reunidas para a sessão que vai produzir o vídeo. Entrega: 05/12 às 11h; apresentação às 13h.

> **Antes de tudo:** se o seu worktree foi criado a partir da `main`, rode `git fetch origin && git reset --hard origin/dev`. A `main` está cerca de 350 commits atrás. O `origin/dev` (o mesmo código da VM, commit `0b4724a`) tem a logo em `base/web/acolhe/marca/`, o painel longitudinal, a fila com "Atendido" e o verificador corrigido.

Pedido do Pedro: refazer o vídeo "do zero" com estas instruções. Os vídeos dele e do Godoy (teleconsulta do Otávio) devem ser **usados e adicionados** ao vídeo.

## Materiais (em `C:\Users\pedro\Downloads\`)
- `AcolheAPS_Demonstracao_Definitivo (2).mp4` — versão atual. Os arquivos `(1)` e `(2)` são idênticos.
- `COMO_OS_VIDEOS_FORAM_FEITOS (1).md` — pipeline anterior, feita pelo Bruno com Antigravity.
  - Ferramentas: HyperFrames, GSAP, Playwright, edge-tts e FFmpeg.
  - Os scripts estavam na máquina do Bruno (`C:\Users\Bruno Massahiro\.gemini\antigravity\scratch\producao_video_acolheaps\`) e **não existem nesta máquina**. Use o documento como referência e recrie o que for necessário.
- `Consulta Simulada.mp4` — perspectiva desktop do médico. 2min25s, 1890×942.
- `WhatsApp Video 2026-12-05 at 02.08.38.mp4` — perspectiva mobile do paciente. 2min53s, 392×850.
  - Os primeiros segundos mostram apps pessoais, conversas do WhatsApp e o link de atendimento. **Não podem aparecer.**
- Kit oficial da marca: `base/web/acolhe/marca/` no repositório.
  - Inclui `logo-horizontal`, `logo-horizontal-dark`, `simbolo` e `logo-vertical`, em .svg e .png.
  - Paleta: azul-marinho `#033b61` e verde-petróleo `#08745c`.

## Avaliação da versão atual (feita pelo time)
O acabamento é bom, mas falta **clareza para quem nunca viu o produto**. Cada cena precisa responder a três perguntas:
1. O que o usuário faz?
2. O que o sistema faz com isso?
3. Qual benefício isso traz?

Mostrar sempre **causa → consequência**.

| Trecho | Problema | Melhoria |
|---|---|---|
| 00:00–00:08 | Muito espaço vazio ao redor do celular | Começar já pela necessidade do paciente e destacar a interação |
| 00:08–00:16 | A pergunta da IA está pouco legível | Ampliar a pergunta e ligá-la à resposta anterior |
| 00:16–00:26 | A animação de extração está desconectada da interface | Mostrar os fatos realmente preenchidos pela IA |
| 00:26–00:38 | Priorização e revisão passam rápido demais | Mostrar o motivo da prioridade e a decisão do profissional |
| 00:38–00:52 | Videochamada com imagens verdes artificiais | Substituir pelas gravações reais enviadas |
| 00:52–01:10 | Muita informação e rolagem na documentação | Destacar a transformação da transcrição em resumo e orientações |
| 01:10–01:26 | O contexto do assistente pós-consulta não fica claro | Mostrar a pergunta, a resposta e a orientação médica que a fundamenta |
| 01:26–01:40 | Registro de PA e retorno à fila estão pouco conectados | Mostrar a ação do paciente e a consequência na fila |
| 01:40–01:47 | Gráfico pequeno e resumo denso | Ampliar o gráfico e destacar a síntese |
| 01:47–01:56 | O valor da IA no painel territorial não fica claro | Mostrar um indicador virando uma proposta de ação para a gestão |

**Gravação:** fazer **microgravações por ação**, com enquadramento planejado antes, em vez de navegações longas.

## Estrutura entrada → processamento → resultado

| Aplicação | Entrada | Resultado mostrado |
|---|---|---|
| Conversa guiada | Relato espontâneo | Pergunta contextualizada |
| BERTimbau + regex | Relato com identificação | Dados pessoais mascarados |
| Extração clínica | Texto do paciente | Fatos estruturados e evidências |
| Triagem (regras) | Fatos extraídos | Prioridade sugerida |
| Documentação | Conversa da consulta | Resumo SOAP e orientações |
| Assistente pós-consulta | Dúvida do paciente | Resposta fundamentada nas orientações |
| Resumo longitudinal | Histórico de acompanhamento | Síntese para reavaliação |
| Diagnóstico territorial | Indicadores agregados | Sugestões de ação para a gestão |

Use três linguagens visuais distintas, com cores e indicadores discretos e sem excesso de etiquetas ao mesmo tempo:
- **IA:** extração, conversa, transcrição, síntese.
- **Regras determinísticas:** segurança, priorização.
- **Supervisão humana:** revisão, decisão, aprovação.

## Cronograma (1:58)

| Cena | Tempo | Conteúdo |
|---|---|---|
| C01 | 00:00–00:14 | Acolhimento acessível e conversa inteligente |
| C02 | 00:14–00:25 | Mascaramento e extração estruturada |
| C03 | 00:25–00:36 | Emergência (caso separado, ligue 192), fila e revisão da triagem |
| C04 | 00:36–00:49 | Consentimento e teleconsulta real |
| C05 | 00:49–01:09 | Transcrição, documentação e aprovação |
| C06 | 01:09–01:24 | Plano de cuidado e assistente pós-consulta |
| C07 | 01:24–01:38 | Monitoramento, reavaliação e síntese longitudinal |
| C08 | 01:38–01:55 | Acompanhamento por exceção e gestão territorial |
| C09 | 01:55–01:58 | Encerramento com a logo oficial |

Corte o tempo gasto com seleção de UBS, cadastro e cliques intermediários.

## Detalhe das cenas

### C01 — Acolhimento
- Entrar direto no acolhimento.
- Mostrar rapidamente as opções de voz, texto e apoio de familiar ou ACS.
- Mostrar o relato espontâneo, a pergunta contextualizada da IA, a resposta e a continuação da conversa.
- Ampliar a pergunta da IA.
- Narração sugerida: "Com o AcolheAPS, o paciente acessa sua unidade de saúde pelo celular, falando ou digitando. A IA conduz a conversa e identifica informações importantes para o atendimento."

### C02 — Proteção de dados e extração
- Mostrar o relato original, os dados pessoais mascarados (BERTimbau + regex), os trechos clínicos destacados, os campos estruturados e a confirmação ou correção pelo paciente.
- A animação deve ligar cada trecho ao campo correspondente, sempre conectada à interface real.
- Narração sugerida: "Um modelo próprio protege os dados pessoais. A IA transforma o relato em informações clínicas estruturadas, que o paciente pode conferir e corrigir."

### C03 — Segurança e triagem
- Mostrar rapidamente o caso separado de alarme → ligue 192.
- Na fila, mostrar a prioridade, o motivo, a evidência, as lacunas, a revisão profissional e o encaminhamento.
- Usar zoom só nas justificativas.
- **Não afirmar que o sistema liga para o SAMU.**
- Narração sugerida: "Sinais de alarme acionam orientações imediatas. Nos demais casos, regras clínicas sugerem a prioridade com evidências, e a equipe define o encaminhamento."

### C04 — Teleconsulta real
- Usar os dois vídeos: cerca de 10 s úteis de cada.
  - Faixas a procurar: Consulta Simulada 00:30–02:20; WhatsApp 00:50–02:30.
- Sincronizar pelo áudio original e depois **remover todo o áudio original**.
- Montar uma tela dividida:
  - desktop do médico na maior área e celular do paciente ao lado;
  - identificação discreta de cada perspectiva;
  - destaque para a transcrição ativa.
- Não esticar os vídeos.
- Ocultar links, tokens, identificadores, notificações e dados pessoais.
- Não simular falas em legenda.
- Narração sugerida: "Na teleconsulta, paciente e médico se conectam pela própria plataforma. Com a autorização dos dois, a conversa é transcrita localmente para apoiar a documentação."

### C05 — Documentação (o momento principal)
- Mostrar o encerramento e a transcrição sendo processada.
- Mostrar o resumo clínico e as orientações geradas, com a evidência ligada à fala.
- Mostrar uma pendência e o médico **resolvendo de forma coerente**. Apagar a pendência não conta como validação.
- Mostrar a aprovação, a publicação e a exportação SOAP.
  - Apresentar a exportação como apoio ao registro no prontuário, **não** como integração automática com o e-SUS.
- Sequência visual: conversa → transcrição → IA → resumo e orientações → revisão médica.
- Usar close-ups. Nada de rolar a página.
- Narração sugerida: "A IA transforma a transcrição em resumo clínico e orientações para o paciente. O médico recebe rascunhos estruturados, confere as evidências, resolve pendências e aprova o conteúdo, sem precisar começar a documentação do zero."

### C06 — Plano de cuidado e assistente
- Mostrar o caminho: orientações aprovadas → tarefas no celular → lembretes.
- Mostrar uma pergunta realista ao assistente (por exemplo, sobre o retorno combinado) e a resposta baseada na orientação aprovada.
- Não apresentar o assistente como aconselhamento clínico autônomo.
- Narração sugerida: "Após a consulta, as orientações aprovadas tornam-se um plano de cuidado. Se surgir uma dúvida, a IA ajuda a compreender o que o profissional orientou, sem alterar a conduta médica."

### C07 — Monitoramento
- Mostrar um salto temporal **identificado como simulação de dias posteriores**.
- Mostrar o registro de PA, o gráfico, a dificuldade ou piora, a sinalização, o retorno à fila e o resumo longitudinal.
- Compor a ação no celular junto com a consequência na tela da equipe.
- Usar gráfico grande.
- Distinguir as estatísticas determinísticas da síntese feita pela IA.
- Não afirmar que o sistema evita internações ou idas à UPA.
- Narração sugerida: "Entre consultas, o paciente registra sua evolução e dificuldades. As regras identificam situações que precisam de revisão, enquanto a IA organiza o histórico para o próximo atendimento."

### C08 — Exceção e gestão
- Mostrar o filtro "precisa de atenção", os casos sinalizados e os motivos.
- Mostrar os indicadores agregados e o diagnóstico territorial.
- Mostrar a IA gerando síntese e sugestões de ação, com revisão do gestor.
- Se houver tempo, mostrar a troca de UBS.
- Usar uma população sintética rica, sem desligar a privacidade.
- Mostrar um indicador virando uma ação concreta.
- Narração sugerida: "A equipe acompanha os casos que precisam de atenção. Para a gestão, a IA analisa dados agregados e organiza propostas de ações territoriais, apoiando a Atenção Primária."

### C09 — Encerramento
- Logo oficial e a frase "A IA organiza. O profissional decide. O cuidado continua."
- Manter os avisos "protótipo não validado clinicamente" e "dados sintéticos".

## Edição
- Usar close-ups, zoom localizado, tela dividida, transições entre paciente e profissional e match cuts entre orientação e tarefa.
- Destacar evidências reais e animar no ritmo da narração.
- Usar menos cards laterais estáticos.
- Não deixar a tela vazia.
- Legendas não cobrem botões, alertas, gráficos ou informações clínicas.
- Dar tempo de leitura.
- Narração natural em pt-BR: enxugar o texto em vez de acelerar a voz.
- Narração e imagem mostram a mesma ação no mesmo momento.

## IA real × replay
- A pipeline anterior usava `LLM_PROVIDER=mock`, `ACOLHE_USO_IA=0` e replay.
- Priorizar resultados **reais**: conversa, extração, mascaramento, documentação, assistente, resumo longitudinal e diagnóstico territorial.
- Se for preciso usar replay, usar saídas obtidas numa execução real e registrar a origem.
- Identificar replay e simulação.
- **Nunca apresentar saída mock como inferência real. Não modificar o MVP para fabricar resultados.**

## COMPLEMENTO OBRIGATÓRIO — caso real do Otávio
Substituir **toda** a narrativa da "Dona Maria Helena" pela jornada do paciente **Otávio**, que é o caso das gravações da teleconsulta. O atendimento dele já foi feito na aplicação, com acolhimento, teleconsulta e transcrição real.

- **Acolhimento e pré-consulta:**
  - Localizar o atendimento do Otávio na aplicação.
  - Recuperar o formulário, o relato, as respostas, os fatos extraídos e a classificação.
  - Reproduzir numa instância isolada se for preciso regravar.
  - Não inventar sintomas, informações ou justificativas.
- **Teleconsulta:** usar as duas gravações, cerca de 10 s sincronizados, sem áudio original e com narração.
- **Documentação:**
  - Usar a **transcrição real** do Otávio que está no sistema, junto com o resumo, as orientações e as evidências.
  - Gravar novos takes dessas telas, destacando a correspondência entre transcrição e documento.
  - Mostrar a revisão e a aprovação.
  - Não usar a transcrição fictícia da Maria Helena nem mock.
- **Pós-consulta:**
  - Montar o plano a partir das orientações realmente aprovadas.
  - Mostrar as tarefas, os lembretes e o assistente.
  - Mostrar o monitoramento e a reavaliação no mesmo caso.
  - Os registros extras devem ser sintéticos, coerentes com o plano e marcados como salto temporal simulado.
  - Gerar o resumo longitudinal com IA real, se possível.
- **Consistência:**
  - Atualizar narração, legendas, cards, animações, dados, capturas e manifesto.
  - **Nenhuma referência à Maria Helena.**
  - Manter o caso separado de emergência.
- Preservar os dados originais e trabalhar numa cópia isolada.
- Ocultar informações pessoais reais, links e credenciais.
- A continuidade deve existir **dentro da aplicação**, não só na edição.

## Prioridade (pelo horário)
- **P0:** os dois vídeos na teleconsulta; regravar a documentação com foco nas evidências; conferir se cada resposta de IA é real ou simulada.
- **P1:** conversa guiada; ligação do pós-consulta com a reavaliação; diagnóstico territorial.
- **P2:** zooms, composições, transições e identidade visual.

## Controle de qualidade
1. Renderizar e extrair frames das transições e dos momentos-chave.
2. Ler os frames em tamanho reduzido, como num telão.
3. Conferir que narração e interface batem.
4. Conferir que as duas perspectivas da teleconsulta estão sincronizadas e que o áudio original saiu.
5. Conferir que não há links, tokens ou notificações, nem placeholders.
6. Conferir a consistência clínica, as legendas, o áudio e a duração.
7. Fazer uma revisão como jurado que nunca viu o produto.

## Entregáveis
- `AcolheAPS_Demonstracao_Final.mp4`: 118 s (nunca mais de 120 s), 1920×1080, 30 FPS, H.264 e AAC.
- Legendas SRT e manifesto de cenas atualizado.
- Takes novos, composição reproduzível e relatório de controle de qualidade.
