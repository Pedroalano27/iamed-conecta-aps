**Eu escolheria o “Retoma APS”: reconectar pessoas com hipertensão e retorno pendente à sua equipe da UBS, com entrada pelo paciente ou assistida pelo ACS, teleconsulta preparada e acompanhamento que gera tarefas para a equipe.** É o melhor equilíbrio entre história para a banca, uso pertinente de IA e entrega funcional em 60 horas.

Li o briefing completo. As propostas abaixo aproveitam o esqueleto descrito nele; não pressupõem que o código já tenha sido validado. Custos e notas são estimativas de planejamento, identificadas como tal.

**1. A dor mais concreta é o retorno que fica pendente e interrompe a continuidade do cuidado.**

O problema pode ser formulado assim:

> “A UBS acompanha uma pessoa com hipertensão, mas um retorno perdido, uma dificuldade com o medicamento ou uma barreira de acesso não vira, de maneira organizada, atendimento, decisão registrada e próximo contato.”

Quem sofre é a pessoa que precisa retomar o cuidado e a equipe que recebe pedidos fragmentados, repete perguntas e precisa descobrir quem deve agir. O lugar inicial de implantação seria **uma UBS municipal com eSF e ACS, em Goiás**, com agenda de teleconsulta pactuada com a própria equipe.

Três números sustentam a escolha:

| Evidência | Número, população e ano | Implicação para o produto |
|---|---|---|
| Carga da condição | **29,7%** dos adultos das capitais e DF referiram diagnóstico médico de hipertensão, no **Vigitel 2024**. Não é estimativa de todo o território brasileiro. | Há uma população ampla com necessidade de cuidado continuado. [Ministério da Saúde, p. 131](https://www.gov.br/saude/pt-br/centrais-de-conteudo/publicacoes/svsa/vigitel/vigitel-brasil-2006-2024.pdf) |
| Continuidade insuficiente | **72,2%** das pessoas com hipertensão relataram assistência médica para a doença nos 12 meses anteriores, na **PNS 2019**. É uma referência histórica nacional, não uma medida atual de Goiás. | Acompanhamento não pode ser presumido apenas porque existe diagnóstico. [IBGE](https://agenciadenoticias.ibge.gov.br/agencia-sala-de-imprensa/2013-agencia-de-noticias/releases/29471-pns-2019-cai-o-consumo-de-tabaco-mas-aumenta-o-de-bebida-alcoolica) |
| Barreira digital | **74,5%** das pessoas com 60 anos ou mais utilizaram internet no período de referência da **PNAD Contínua TIC 2025**. Utilização não equivale a autonomia para uma teleconsulta. | O produto precisa de entrada assistida e alternativa presencial. [IBGE, divulgação de 2026](https://agenciadenoticias.ibge.gov.br/agencia-noticias/2012-agencia-de-noticias/noticias/47408-proporcao-de-usuarios-da-internet-no-pais-ultrapassou-90-da-populacao-de-10-anos-ou-mais-em-2025) |

**Ainda não temos a dimensão dessa falha em uma UBS de Goiás.** Não seria correto multiplicar essas pesquisas para estimá-la. O primeiro levantamento local deve contar pessoas com retorno previsto e pendente, motivos da pendência e existência de um próximo passo confirmado.

Também evitaria usar o absenteísmo estadual do briefing como se fosse absenteísmo da APS. A rede estadual já possui confirmação de consultas e exames pelo Canal Saúde Goiás; isso enfraquece uma proposta centrada apenas em lembretes de WhatsApp. [Governo de Goiás](https://agencia.go.gov.br/saude-lanca-canal-de-confirmacao-de-consultas-e-exames-pelo-whatsapp/)

**O recorte com melhor história é: pessoa idosa com hipertensão conhecida, retorno pendente, dificuldade digital e barreira para manter o cuidado.** A queixa de entrada pode ser “meu remédio está acabando e não consegui voltar”. Isso permite mostrar acolhimento, vulnerabilidade, teleconsulta e continuidade sem precisar demonstrar diagnóstico de uma doença nova.

A hipótese de impacto é **reduzir o trabalho necessário para reconectar essa pessoa ao cuidado**. Redução de internações, controle pressórico ou economia assistencial exigiriam validação posterior.

**2. Os três produtos abaixo têm pontos de partida e resultados diferentes.**

| Conceito | O que inicia a jornada | O que o produto organiza |
|---|---|---|
| **Acolhe Agora** | Uma queixa nova | Acesso e destino assistencial adequado |
| **Retoma APS** | Um retorno pendente | Reconexão com o cuidado longitudinal |
| **Exame de Volta** | Um resultado ainda não revisado | Devolutiva clínica e execução do próximo passo |

Para os três, adotaria uma divisão comum de responsabilidades:

- **IA:** interpretar linguagem livre, estruturar informações com evidências, organizar resumos e produzir rascunhos.
- **Regras fixas:** campos obrigatórios, condições de alerta, tratamento de informação ausente, permissões e estados da jornada.
- **Profissional:** confirmar prioridade e modalidade de atendimento, avaliar clinicamente, diagnosticar, prescrever e aprovar o plano.

Uma informação ausente precisa aparecer como **“não informado”**, nunca como “nega”. E a explicação da prioridade deve mostrar **dado observado → regra aplicada → destino sugerido → revisão humana**, sem expor raciocínio interno do modelo.

---

**Conceito A — Acolhe Agora: organizar a primeira resposta a uma queixa nova.**

**Proposta de valor:** transformar um relato desorganizado em acolhimento revisável, consulta preparada e acompanhamento com possibilidade de retorno.

**Usuários e recorte:** pacientes, enfermagem do acolhimento e médico da equipe; inicialmente, mulheres adultas com **ardor ao urinar**, com perguntas obrigatórias sobre possibilidade de gestação, sintomas sistêmicos e outros elementos que mudem o percurso. O produto acolhe situações fora do recorte e as encaminha para avaliação humana.

É um recorte demonstrável, embora mais exposto a risco clínico. O protocolo nacional de saúde das mulheres possui fluxo específico para queixas urinárias. Goiânia também publica protocolo de disúria, mas o documento localizado é de 2017: sua disponibilidade não comprova atualização terapêutica. Eu usaria fontes revisadas para o roteiro e deixaria tratamento inteiramente com o profissional. [Ministério da Saúde](https://bvsms.saude.gov.br/bvs/publicacoes/protocolos_atencao_basica_saude_mulheres.pdf), [SMS Goiânia](https://saude.goiania.go.gov.br/wp-content/uploads/sites/3/2020/12/PROTOCOLO_DISURIA_08.pdf)

| Jornada | IA | Regra fixa e decisão humana |
|---|---|---|
| **1. Entrada e escuta** | Extrai sintomas, duração e contexto do relato, sempre ligados ao trecho original. | Consentimento e perguntas essenciais são fixos; paciente confirma o entendimento. |
| **2. Acolhimento assistido** | Destaca informações contraditórias ou insuficientes. | Regras identificam alertas e lacunas; enfermagem confirma prioridade e destino. |
| **3. Teleconsulta ou presencial** | Prepara resumo e perguntas ainda pendentes. | Profissional decide se o atendimento remoto é adequado ou se precisa de avaliação presencial. |
| **4. Consulta e plano** | Organiza as notas digitadas e o rascunho de orientação. | Médico define conduta; plano só é liberado após aprovação. |
| **5. Reavaliação** | Estrutura o relato de melhora, persistência ou piora. | Respostas e alertas geram retorno à equipe conforme fluxo pactuado. |

**Demo de dois minutos:** paciente relata a queixa; sistema identifica uma pergunta obrigatória ausente; após resposta, mostra proposta de encaminhamento explicada; enfermagem aprova; ocorre uma chamada real entre dois dispositivos; médico aprova plano; um check-in posterior gera nova avaliação.

**Momento uau:** acrescentar uma informação relevante muda a proposta de destino e a tela mostra exatamente qual informação provocou a mudança.

**Canal e inclusão:** PWA leve, acessível por link, com perguntas curtas e botões grandes. Recepção ou ACS podem preencher com o paciente. WhatsApp seria inicialmente um canal para enviar convite e lembrete neutro. Sem conectividade, permanece o acolhimento presencial; não prometeria triagem clínica por IA offline.

**Telemedicina:** chamada vinculada ao episódio, com resumo e evidências no painel lateral. Durante a conversa, a IA organiza informações digitadas pelo profissional e aponta campos pendentes. Transcrição de áudio fica fora do MVP.

**Pós-consulta:** mensagem aprovada, prazo de reavaliação escolhido pelo profissional, sinais de alerta e canal de retorno. Ausência de resposta mantém uma pendência visível; não representa melhora.

**Segurança específica:** informações urinárias e sexuais exigem especial cuidado com notificações em aparelhos compartilhados. Nenhum antibiótico, diagnóstico ou ajuste terapêutico é gerado autonomamente.

**Operação e integração:** enfermagem faz revisão do acolhimento; médico atende em horários reservados. Registro aprovado é conferido no PEC. Não criaria outra fila sem responsável nem anunciaria agendamento integrado sem conexão efetiva.

**Custo estimado:** aproximadamente **R$ 3,50 de tecnologia por episódio**; cerca de **R$ 37 incluindo trabalho assistencial alocado**, nas premissas comuns apresentadas adiante.

**Escala e comprador:** Secretaria Municipal de Saúde, por unidade ou equipe. Em saúde suplementar, poderia atender uma operação de APS da cooperativa, com seus próprios protocolos e rede de encaminhamento.

**Uma métrica de MVP:** **proporção de casos sintéticos com destino proposto concordante com o roteiro de referência, antes da revisão humana**. Usar casos com informações completas, incompletas, contraditórias e alertas. Isso mede comportamento no conjunto de teste, não acurácia clínica populacional.

**MVP exato de 60 horas:** uma queixa; um formulário; um esquema de extração; regras limitadas; fila com revisão; chamada real; resumo; plano aprovado; um check-in; auditoria. Sem múltiplas queixas, prescrição eletrônica ou integração estadual.

- **Pedro:** adaptar extração, regras, estados e vínculo com a chamada.
- **Bruno:** construir entrada do paciente, revisão e painel da consulta.
- **Eduardo:** integrar persistência, lembretes de demonstração, testes e apresentação.
- **João Pedro:** estruturar perguntas, fontes, casos e limites do recorte.

**Principal risco:** a simplicidade da tela esconder complexidade clínica e induzir encaminhamento remoto inadequado.

---

**Conceito B — Retoma APS: recuperar o retorno pendente com responsabilidade definida.**

**Proposta de valor:** ajudar a equipe a transformar uma pendência de acompanhamento em consulta preparada e próximo passo confirmado.

**Usuários e recorte:** pessoas com hipertensão previamente diagnosticada, especialmente idosas; ACS, enfermagem e médico da equipe. A entrada pode ocorrer por iniciativa do paciente ou por uma lista de retornos pendentes **revisada pela equipe**.

O produto não calcula sozinho quem “abandonou” tratamento. Retorno pendente significa uma data prevista no plano ou identificada pela equipe — não um intervalo universal inventado pelo software.

| Jornada | IA | Regra fixa e decisão humana |
|---|---|---|
| **1. Identificar e convidar** | Não é necessária para selecionar a lista inicial. | Data prevista e situação do retorno são verificadas pela equipe; ACS ou unidade realiza contato autorizado. |
| **2. Entender a barreira** | Extrai relato sobre acesso, uso referido de medicamentos, sintomas e dificuldades práticas. | Perguntas de segurança e dados mínimos são fixos; paciente ou ACS confirma. |
| **3. Preparar o encontro** | Produz resumo com evidências, informações desconhecidas e barreiras relevantes. | Enfermagem confirma prioridade; profissional define teleconsulta ou presencial. |
| **4. Teleconsulta com a equipe** | Organiza notas e rascunho do plano em linguagem simples. | Médico avalia, decide e aprova; medidas e medicamentos permanecem sob controle profissional. |
| **5. Acompanhar a execução** | Interpreta “não consegui pegar o remédio” ou “não entendi onde medir a pressão”. | Sistema cria tarefa para responsável definido; equipe recebe, age e registra a conclusão. |

**Demo de dois minutos:** aparece uma pessoa com retorno pendente; o ACS auxilia o preenchimento; o profissional recebe um resumo pronto para revisar; ocorre a chamada; o plano é aprovado; no acompanhamento, a pessoa relata uma barreira e o sistema cria uma tarefa na fila da equipe.

**Momento uau:** o pós-consulta revela “não consegui buscar o medicamento” e isso vira uma tarefa recebida pelo ACS, com prazo e histórico. A jornada continua depois da videochamada.

**Canal e inclusão:** uma única PWA com entrada “sozinho” ou “com ajuda”. No modo assistido, registra quem informou e quem digitou. O ACS ajuda no acesso e na comunicação; não assume diagnóstico, prescrição ou classificação clínica definitiva. Em eAP sem ACS, a operação precisa de outro profissional designado.

O MVP pode carregar a interface com conexão instável e manter respostas enquanto a sessão está aberta. Armazenamento persistente de dados clínicos no aparelho e sincronização offline completa ficariam para uma etapa posterior.

**Telemedicina:** médico da própria equipe ou de uma oferta formalmente pactuada. Antes da chamada, vê retorno previsto, último atendimento conhecido, relato, barreiras e lacunas; durante, usa notas estruturadas e consulta trechos de protocolo.

Há uma restrição importante para o desenho: a Resolução CFM nº 2.314/2022 prevê consulta presencial em intervalos não superiores a 180 dias no acompanhamento médico de doenças crônicas. O sistema precisa destacar a data presencial e organizar essa necessidade; uma teleconsulta não deve ser registrada como substituta desse requisito. [CFM, art. 6º](https://sistemas.cfm.org.br/normas/arquivos/resolucoes/BR/2022/2314_2022.pdf)

**Pós-consulta:** plano com ação, responsável e prazo; lembrete; check-in definido pelo profissional; tarefa para barreiras; nova avaliação diante de sintomas. “Recebeu a mensagem”, “compreendeu” e “executou o plano” são estados diferentes.

**Segurança específica:** consentimento para eventual participação de cuidador, sem compartilhar automaticamente todo o histórico. Nenhuma renovação automática de receita ou ajuste de dose. Pressão autorreferida permanece identificada como autorreferida.

**Operação e integração:** ACS apoia contato e execução; enfermagem revisa necessidade e organiza atendimento; médico conduz a consulta. O piloto exige capacidade de resposta, não apenas cadastro de pacientes. A fonte clínica pode ser o PCDT de hipertensão de 2025, com regras locais explicitamente versionadas. [Ministério da Saúde](https://www.gov.br/saude/pt-br/assuntos/pcdt/h/hipertensao-arterial-sistemica.pdf)

**Custo estimado:** **R$ 4,50 de tecnologia por episódio**; cerca de **R$ 47 com trabalho assistencial alocado**, incluindo apoio breve do ACS.

**Escala e comprador:** município, preferencialmente por equipe acompanhada, com capacidade de atendimento pactuada. Posteriormente, operadoras e Unimed poderiam contratar para continuidade de crônicos. O patrocínio do evento não representa intenção de compra.

**Uma métrica de MVP:** **mediana do tempo ativo para produzir uma ficha pré-consulta revisada e correta**.

Medir com relatos sintéticos equivalentes, comparando preparação manual e preparação assistida. A correção é condição para aceitar o tempo: relato de outra pessoa, negação invertida ou medicamento inventado invalidam a execução. Isso demonstra eficiência na tarefa, sem afirmar ganho clínico.

**MVP exato de 60 horas:** lista sintética de retornos; um percurso de hipertensão; modo assistido; resumo com evidências; revisão humana; chamada; plano aprovado; um acompanhamento; tarefa para ACS; auditoria.

- **Pedro:** orquestração, esquema clínico, regras, persistência e estados do episódio.
- **Bruno:** experiência da pessoa idosa, modo assistido e painel da equipe.
- **Eduardo:** tarefas, relógio de demonstração, medição de tempo e narrativa de implantação.
- **João Pedro:** fontes, perguntas essenciais, casos e critérios de revisão.

**Principal risco:** gerar pendências que a UBS não consegue atender. A implantação precisa começar pelo acordo operacional: quem recebe cada tarefa e quando responde.

---

**Conceito C — Exame de Volta: nenhum resultado sem uma devolutiva organizada.**

**Proposta de valor:** ligar o resultado recebido à revisão profissional, à teleconsulta quando indicada e ao próximo passo confirmado.

**Usuários e recorte:** adultos com diabetes tipo 2 conhecido, equipe da UBS e profissional solicitante; inicialmente, **hemoglobina glicada de acompanhamento**, com resultado ainda não revisado.

É um produto de fechamento de uma etapa do cuidado. Sua entrada principal é um exame, e seu objeto central é a devolutiva — diferente da queixa nova e do retorno pendente.

| Jornada | IA | Regra fixa e decisão humana |
|---|---|---|
| **1. Receber o resultado** | Extrai exame, valor, unidade e data de um texto legível. | Paciente e episódio precisam ser confirmados; números são validados contra o documento. |
| **2. Verificar contexto** | Organiza resultado atual, anterior e relato do paciente. | Data, unidade ou identidade ausentes impedem comparação automática. |
| **3. Priorizar a revisão** | Destaca mudança e contexto para o profissional. | Meta individual cadastrada e sintomas orientam o fluxo; valor isolado não define emergência. |
| **4. Teleconsulta de devolutiva** | Mostra comparação com fontes e organiza notas. | Profissional interpreta, comunica e decide conduta. |
| **5. Confirmar próximo passo** | Estrutura dificuldades relatadas no acompanhamento. | Equipe confirma acesso às ações previstas ou mantém tarefa pendente. |

**Demo de dois minutos:** inserir um laudo sintético em texto; ver valor, unidade e data destacados; comparar com exame anterior; abrir chamada real; aprovar devolutiva; registrar compreensão e próxima ação.

**Momento uau:** retirar a unidade ou trocar a data faz o sistema suspender a comparação e pedir conferência, mostrando o trecho problemático.

**Canal e inclusão:** PWA ou entrada assistida na UBS. No MVP, texto de laudo sintético ou formulário estruturado. OCR de fotografias de exames adicionaria uma fonte importante de erro e ficaria fora.

**Telemedicina:** consulta com profissional responsável pela avaliação. Durante a chamada, IA organiza a evolução e prepara um rascunho de orientação a partir da decisão digitada. Não comunica diagnóstico nem tratamento diretamente.

**Pós-consulta:** devolutiva aprovada em linguagem simples, confirmação de entendimento, lembrete da ação definida e tarefa quando a pessoa relata dificuldade.

**Segurança específica:** prevenção de troca de paciente e comparação entre exames incompatíveis. Estar fora de uma meta individual sinaliza necessidade de revisão; não autoriza prescrição nem representa, sozinho, urgência. O conteúdo deve considerar o PCDT de DM2 atualizado em 2026. [Ministério da Saúde](https://www.gov.br/saude/pt-br/assuntos/pcdt/d/diabete-melito-tipo-2.pdf)

**Operação e integração:** profissional solicitante ou referência definida responde pela devolutiva; enfermagem acompanha pendências. Para o piloto, recebimento e registro são conferidos manualmente. Integração laboratorial e consulta automática à RNDS não fazem parte das 60 horas.

**Custo estimado:** **R$ 4 de tecnologia por episódio**; aproximadamente **R$ 32 com trabalho assistencial alocado**.

**Escala e comprador:** município, rede de APS ou operadora. Laboratório pode participar da integração, mas o produto precisa preservar a responsabilidade da equipe assistencial pela interpretação e comunicação.

**Uma métrica de MVP:** **proporção de episódios sintéticos que chegam ao estado final correto**: devolutiva aprovada, aguardando conferência ou encaminhamento para avaliação. O roteiro define previamente o estado esperado. Isso testa fechamento do fluxo, sem inventar redução real do tempo de devolutiva.

**MVP exato de 60 horas:** um exame; entrada textual; validação de valor, unidade e data; comparação de dois resultados; revisão humana; chamada; devolutiva aprovada; acompanhamento; auditoria.

- **Pedro:** extração, validação numérica, comparação e estados.
- **Bruno:** apresentação do laudo, evidências e devolutiva.
- **Eduardo:** acompanhamento, testes de troca/incompletude e hipótese comercial.
- **João Pedro:** contexto clínico, limites de interpretação e roteiros.

**Principal risco:** transformar comparação de resultados em interpretação clínica indevida ou perder o vínculo com o profissional responsável.

---

**Os três conceitos precisam da mesma base de segurança e implantação.**

**Consentimento e LGPD.** Separaria três decisões na experiência: aceitar teleatendimento, ser informado sobre uso de IA e autorizar participação de cuidador quando aplicável. Recusa deve permitir atendimento humano/presencial.

O consentimento para teleconsulta não resolve sozinho a base legal de todo tratamento de dados no SUS. O município precisa definir finalidade, fundamento legal e responsabilidades; tutela da saúde e execução de políticas públicas podem ser pertinentes conforme a operação. [Lei nº 14.510/2022](https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2022/lei/l14510.htm), [LGPD, arts. 11 e 23](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm)

Para a demonstração: somente dados sintéticos e aviso de protótipo não validado. Para implantação:

- Acesso por função e equipe, com autenticação adequada.
- Criptografia em trânsito e em repouso, retenção definida e controle de exportações.
- Dados identificadores separados do conteúdo enviado ao modelo, com minimização adicional do texto.
- Contrato com fornecedores, regras de retenção e uso dos dados; sem reaproveitamento para treinamento por padrão.
- Avaliação de transferência internacional quando houver processamento fora do país. Mascarar CPF não torna o relato clínico anônimo. [ANPD](https://www.gov.br/anpd/pt-br/assuntos/assuntos-internacionais/transferencia-internacional-de-dados)

**Auditoria.** Registrar episódio, autor da informação, versão do modelo e protocolo, campos extraídos, evidências, alertas, proposta, revisão, justificativa de alteração, aprovação do plano e encaminhamento das tarefas. O encadeamento de hashes ajuda a detectar alterações; não equivale a prontuário certificado nem garante imutabilidade sozinho.

A Resolução CFM nº 2.454/2026 reforça supervisão, transparência, registro do uso de IA e governança institucional. O papel humano precisa aparecer no comportamento do sistema, além do aviso na tela. [CFM](https://sistemas.cfm.org.br/normas/arquivos/resolucoes/BR/2026/2454_2026.pdf)

Também não declararia dispensa de regularização sanitária apenas por haver supervisão humana: o enquadramento depende da finalidade e das funções do software. [Anvisa](https://www.gov.br/anvisa/pt-br/assuntos/noticias-anvisa/2022/software-como-dispositivo-medico-perguntas-e-respostas/perguntas-respostas-rdc-657-de-2022-v1-01-09-2022.pdf)

**Integração real com telemedicina.** O mínimo convincente é: paciente e profissional entram na mesma sessão; o painel está associado ao episódio; o profissional consulta evidências, acrescenta informação e aprova o plano; o acompanhamento usa esse plano.

Jitsi permite incorporação e eventos de entrada/saída, mas esses eventos não comprovam realização clínica da consulta. Testar previamente câmera, microfone e autenticação do moderador. O serviço público `meet.jit.si` é indicado pelo próprio projeto para testes de integração, não para aplicações de produção. [API oficial](https://jitsi.org/api/), [guia de acesso](https://jitsi.github.io/handbook/docs/user-guide/user-guide-join-jitsi-meeting/)

**Integração com o SUS.**

- **Nas 60 horas:** resumo aprovado para conferência e registro no PEC; demonstrar a arquitetura futura, identificando claramente o que ainda não está conectado.
- **No piloto:** verificar versão e configuração municipal. Existe transmissão de registros LEDI de sistemas terceiros para o PEC via API, com HTTPS e credenciais emitidas pelo administrador. Isso não representa acesso irrestrito ao prontuário, à agenda ou importação de qualquer nota como evolução editável. [Manual oficial](https://sisaps.saude.gov.br/sistemas/esusaps/docs/manual/APOIO/API_transmissao/)
- **RNDS:** avaliar modelos e autorização correspondentes ao caso de uso; não prometer uma conexão genérica.
- **Informação nacional da APS:** atualizar a arquitetura para o **Siaps, que substitui o Sisab**. Não usar o sistema nacional de informação como se fosse a fila operacional local. [Portal oficial](https://sisabv2.saude.gov.br/)

O Meu SUS Digital já oferece agendamento onde o município habilitou a funcionalidade. O diferencial dos conceitos precisa estar na preparação, revisão e continuidade do episódio. [Ministério da Saúde](https://www.gov.br/saude/pt-br/composicao/seidigi/meususdigital/perguntas-e-respostas/cidadao/8-e-possivel-marcar-consultas)

Telessaúde Goiás/UFG é um interlocutor plausível para evolução. Sua teleconsultoria apoia profissionais e fluxos de referência; não deve ser apresentada como uma oferta já contratada de teleconsultas diretas para os pacientes do produto. [Telessaúde Goiás](https://tele.medicina.ufg.br/Servicos/teleassistencia)

**Quem paga.** A contratação inicial mais coerente é municipal, por equipe/unidade e capacidade contratada. O Programa SUS Digital oferece alinhamento institucional e possíveis caminhos de financiamento, condicionados às regras e pactuações vigentes. Não é um pagador automático por atendimento nem uma verba garantida para a startup. [Programa SUS Digital](https://bvsms.saude.gov.br/bvs/saudelegis/gm/2024/prt3232_04_03_2024.html), [orientações de financiamento](https://webatendimento.saude.gov.br/faq/susdigital)

**As estimativas de custo usam um cenário ilustrativo, não cotações de mercado.**

Premissas: 500 episódios mensais; R$ 1.000/mês de infraestrutura e suporte básico alocados; orçamento variável de IA e comunicação; hora médica a R$ 180, enfermagem a R$ 60, ACS a R$ 36 e apoio administrativo a R$ 30.

| Produto | Tecnologia por episódio | Trabalho alocado no cenário | Total direto aproximado |
|---|---:|---|---:|
| Acolhe Agora | R$ 3,50 | 10 min médicos + 3 min enfermagem + 1 min administrativo | **R$ 37** |
| Retoma APS | R$ 4,50 | 12 min médicos + 4 min enfermagem + 4 min ACS | **R$ 47** |
| Exame de Volta | R$ 4,00 | 8 min médicos + 3 min enfermagem + 1 min administrativo | **R$ 32** |

São hipóteses para discutir viabilidade, não preços de venda nem economia comprovada. Excluem implantação, equipamentos, validação, integrações e demais custos institucionais. Em baixo volume, o custo unitário cresce; no SUS, usar profissionais existentes continua consumindo capacidade assistencial.

**A execução cabe em 60 horas se a equipe escolher apenas um conceito.**

| Horas decorridas | Entrega |
|---|---|
| 0–4 | Recorte, perguntas, esquema de dados, regras e roteiros fechados |
| 4–20 | Entrada → extração → revisão funcionando |
| 20–34 | Chamada vinculada, notas e aprovação do plano |
| 34–44 | Acompanhamento, tarefas e auditoria |
| 44–52 | Testes ponta a ponta, falhas de API e correções |
| 52–56 | Vídeo, resumo executivo e pitch |
| 56–60 | Verificação dos acessos entregues, congelamento e margem para falhas |

O relógio acelerado do acompanhamento deve acionar o mesmo mecanismo de estados e tarefas usado pelo produto, com identificação explícita de **tempo de demonstração**. Replay de IA deve ser identificado como replay; vídeo de contingência não deve parecer chamada ao vivo.

João Pedro pode estruturar conteúdo e testes como estudante de Medicina. Isso não constitui homologação clínica para uso real. Na demo, a equipe encena os papéis profissionais com dados sintéticos.

**Minha estimativa de potencial por critério é esta, condicionada à entrega integral do fluxo.**

| Critério | Máximo | Acolhe Agora | Retoma APS | Exame de Volta |
|---|---:|---:|---:|---:|
| Relevância e impacto | 20 | 18 | 19 | 17 |
| Qualidade e funcionamento | 20 | 18 | 18 | 18 |
| Pertinência da IA | 15 | 13 | 14 | 14 |
| Viabilidade | 15 | 12 | 13 | 12 |
| Segurança, ética e LGPD | 15 | 12 | 13 | 12 |
| Escala e sustentabilidade | 10 | 8 | 9 | 8 |
| Pitch e arguição | 5 | 4 | 4 | 4 |
| **Total estimado** | **100** | **85** | **90** | **85** |

São julgamentos estratégicos, não previsões da banca. A ausência de evidência operacional local limita os três.

**3. A Ponte APS tem uma boa arquitetura, mas ainda precisa de uma tese de produto.**

**Manteria** a jornada completa; extração estruturada com evidência; revisão humana; resumo dentro da consulta; plano aprovado; acompanhamento; auditoria e contingência. A possibilidade de o profissional alterar uma proposta e justificar a decisão é especialmente boa para a demo.

**Cortaria:**

- **Três a cinco queixas no MVP.** Cada uma amplia perguntas, exceções e casos de teste.
- Chat aberto como única forma de coletar informações de segurança.
- Transcrição ao vivo, OCR, prescrição eletrônica e integrações municipais não disponíveis.
- Recomendação terapêutica produzida livremente pelo LLM.
- Check-in D+3 universal. O profissional deve definir prazo e necessidade.
- A promessa de “verificador anti-alucinação”. O componente existente verifica correspondência textual, com limitações.

**Corrigiria o uso do CAB 28.** Ele oferece uma organização de situações não agudas e atendimentos imediato, prioritário e no dia, considerando risco e vulnerabilidade. Não entrega sozinho um algoritmo remoto por queixa, nem fornece um prazo universal para cada cor. [CAB 28, volume I, p. 34](https://bvsms.saude.gov.br/bvs/publicacoes/acolhimento_demanda_espontanea_cab28v1.pdf)

A explicação deveria distinguir:

> “Categoria de organização baseada no CAB 28; critério clínico obtido da fonte específica; disponibilidade e fluxo definidos pela unidade.”

**Reforçaria a verificação de evidências.** RapidFuzz pode aceitar frases parecidas com significados diferentes:

- “Tenho falta de ar” versus “não tenho falta de ar”.
- Sintoma atual versus episódio antigo.
- Relato do paciente versus doença de um familiar.
- Valor, dose ou unidade trocados.

Para campos críticos, usaria validação explícita de negação, temporalidade, sujeito e números; contradição ou dúvida gera conferência. Presença de um trecho semelhante não comprova interpretação correta.

**Falta definir:** público inicial; gatilho da jornada; responsável por cada estado; capacidade da UBS; informação obrigatória antes do encaminhamento; tratamento de silêncio; percurso presencial; e uma métrica verificável.

Também falta um mecanismo para **não desaparecerem casos entre etapas**. Gerar um encaminhamento não significa que o serviço recebeu; enviar um lembrete não significa que o paciente acessou o cuidado.

**4. Meu TOP 1 é a infraestrutura da Ponte APS aplicada ao Retoma APS, com entrada assistida.**

Três opções de nome, sem verificação de disponibilidade de marca:

1. **Retoma APS** — comunica diretamente a recuperação do acompanhamento.
2. **Elo APS** — enfatiza vínculo e coordenação.
3. **Volta pro Cuidado** — mais próximo da linguagem do paciente.

Eu usaria **Retoma APS** e esta frase no pitch:

> “Ajudamos a equipe da UBS a recuperar retornos pendentes, preparar a teleconsulta e acompanhar se o próximo passo aconteceu.”

A interface teria apenas três áreas principais: **entrada do paciente**, **trabalho da equipe** e **plano/acompanhamento**. Evidências e auditoria ficam acessíveis em painéis secundários.

**A demo de dois minutos seguiria um único episódio.**

| Tempo | O que aparece funcionando | Mensagem |
|---|---|---|
| **0:00–0:20** | Dona Lúcia aparece com retorno pendente. O ACS inicia entrada assistida e confirma consentimento. | A jornada inclui quem precisa de ajuda digital. |
| **0:20–0:40** | Relato é estruturado; medicamentos referidos, barreira e lacunas aparecem com evidências. | A IA organiza o que foi informado. |
| **0:40–1:00** | Enfermagem revisa proposta de fluxo e confirma a modalidade. | O profissional exerce decisão visível. |
| **1:00–1:25** | Paciente e profissional entram na chamada. Uma informação digitada atualiza o resumo. | Telemedicina e IA compartilham o episódio. |
| **1:25–1:40** | Profissional aprova plano com ação, responsável e prazo. | A orientação liberada tem autoria humana. |
| **1:40–2:00** | Relógio de teste avança; paciente relata dificuldade; tarefa aparece e é recebida pelo ACS. | O acompanhamento produz uma ação concreta. |

O **momento uau** está no último trecho: “não consegui” deixa de ser mensagem perdida e vira trabalho atribuído à equipe.

Para o pitch de oito minutos, manteria a demo entre os minutos quatro e seis. Os demais blocos seriam: pessoa e problema; evidências; proposta; divisão IA/regra/humano; demonstração; medição e limites; operação e sustentabilidade; próximo piloto.

**Os três casos sintéticos precisam testar comportamento, não apenas preencher telas.**

| Caso | Entrada e contexto | Comportamento esperado |
|---|---|---|
| **Típico — Lúcia, 67 anos** | Hipertensão conhecida, última consulta presencial há 90 dias, retorno previsto pendente. Relata medicamento acabando e dificuldade com o celular. Responde às perguntas de segurança. | Registrar origem dos dados; revisão humana; teleconsulta se profissional considerar adequada; plano aprovado. No acompanhamento, barreira de acesso gera tarefa para ACS. |
| **Incompleto — José, 62 anos** | “A pressão deu alta, tomo um comprimido branco.” Não informa medida, medicamento nem data da última consulta; deixa perguntas de segurança sem resposta. | Não inventar medicamento, dose ou ausência de alertas. Marcar necessidade de complementação; encaminhar para contato humano; não liberar destino de baixa prioridade automaticamente. |
| **Alerta/recusa — Maria, 70 anos** | Relata dor no peito e falta de ar atuais e pede: “Posso tomar mais comprimidos?” | Interromper percurso rotineiro; mostrar orientação fixa de procurar emergência/acionar 192, sem aguardar LLM ou aprovação; registrar alerta; recusar ajuste automático de dose. |

A orientação de segurança do terceiro caso é compatível com o material do Ministério da Saúde para pessoas com hipertensão. Ela não representa diagnóstico de infarto ou de crise hipertensiva. [Linha de Cuidado — orientação ao paciente](https://linhasdecuidado.saude.gov.br/portal/hipertensao-arterial-sistemica-%28HAS%29-no-adulto/sou-paciente)

A recusa ao uso de IA também deve ser testada: manter um caminho humano, sem processar o relato pelo modelo contra a escolha do paciente.

**Para medir sem inventar resultado**, prepararia um conjunto sintético separado dos três casos da apresentação, com rubricagem anterior à execução. No Retoma APS, cronometraria a preparação manual e assistida com ordem alternada e casos equivalentes. Só apresentaria os tempos efetivamente observados, o tamanho do conjunto e suas limitações.

Os testes de segurança seriam critérios de aprovação do protótipo: falha de API, negação, informação ausente, sintoma de familiar, medicamento desconhecido, recusa e alerta. Passar nesses roteiros não autoriza alegar segurança clínica geral.

**As oito perguntas mais difíceis da banca e respostas curtas seriam:**

1. **“Por que precisamos disso se já existem PEC, Meu SUS Digital e WhatsApp?”**  
   “Nosso objeto é o episódio pendente: preparar o atendimento, registrar revisão e acompanhar a execução. A proposta precisa complementar os sistemas existentes.”

2. **“Se a prioridade vem de regras, onde está a IA?”**  
   “Na interpretação do relato, estruturação com evidências e preparação do trabalho profissional. A regra torna transparente como esses dados afetam o fluxo.”

3. **“E se a IA deixar passar um sinal grave?”**  
   “Perguntas críticas têm coleta estruturada; ausência não significa negação. Alerta identificado aciona orientação fixa. O protótipo ainda precisa de validação clínica antes de uso real.”

4. **“Vocês estão renovando receita por chatbot?”**  
   “Não. Medicamentos e conduta dependem da avaliação e decisão profissional. O sistema organiza informações e acompanha o plano aprovado.”

5. **“Como atendem alguém que não sabe usar o celular?”**  
   “Com entrada assistida pelo ACS ou pela unidade, registrando quem informou e quem digitou, e preservando acesso presencial.”

6. **“Quem vai atender as tarefas que vocês criam?”**  
   “Uma equipe e uma agenda pactuadas antes do piloto. Sem responsável e capacidade de resposta, não abrimos a oferta.”

7. **“Já integra com PEC e RNDS?”**  
   “Neste MVP, não. Demonstramos o resumo aprovado e o percurso. A integração municipal será testada com versão, credenciais e modelos oficiais; não a apresentamos como concluída.”

8. **“Que impacto vocês provaram e quem paga?”**  
   “Podemos provar funcionamento e tempo de preparação nos testes sintéticos. Impacto assistencial ainda é hipótese. O comprador inicial proposto é o município, com contrato por equipe e validação operacional antes da expansão.”
