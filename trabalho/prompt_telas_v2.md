Tarefa: evoluir o front-end AcolheAPS já existente em web/acolhe/ (HTML/CSS/JS puro, sem dependências externas, pt-BR) conforme o documento de produto v2.
EDITE/CRIE ARQUIVOS SOMENTE dentro de web/acolhe/. Leia antes: app/main.py, app/orientacoes.py, app/triagem.py e ../pesquisa/conecta/DOCUMENTO_PRODUTO_v2_eduardo.md (seções 5, 8.7 e 9.7). Não altere o backend.

API nova/alterada (ver app/main.py):
- POST /api/acolhe/entrada agora devolve também "fatos_para_confirmar": [{campo, rotulo, valor, status}] e "lacunas": [texto].
- GET /api/acolhe/{id}: decisao.lacunas = [{campo, situacao, texto, pergunta_sugerida, evidencia}], e item.fatos = histórico de confirmações.
- POST /api/acolhe/{id}/fatos {campo, acao: confirmar|corrigir|nao_sei|pendente, valor, quem: paciente|acompanhante|acs|medico} -> {ok, prioridade, subiu_prioridade, aviso}
- POST /api/acolhe/{id}/orientacoes {participantes_concordam, segmentos:[{id,falante,texto}], notas_medico, medico} -> rascunho {id, versao, estado, itens:[{id,tipo,texto_paciente,segmento,falante,evidencia,score_ancora,status:ok|bloqueado,problemas}], pendencias:[{descricao,segmento,trecho,origem}], texto_gerado, texto_atual, aprovacao, transcricao, trechos_retidos}
  (400 se participantes_concordam=false com segmentos; 503 se IA indisponível -> oferecer escrever manualmente)
- GET /api/orientacoes/{rid} (marca "aberto" na auditoria)
- POST /api/orientacoes/{rid}/salvar {texto, medico}
- POST /api/orientacoes/{rid}/aprovar {texto, medico, declaracao, confirmacao_reforcada} -> 200 rascunho aprovado | 400 {detail} (pendência, sem declaração) | 409 {detail:{requer_confirmacao_reforcada:true, mensagem}}
- POST /api/orientacoes/{rid}/enviar {chave_idempotencia, usuario, simular_falha} -> {estado: enviado|falha_envio, versao} | 409 se versão não aprovada
- POST /api/orientacoes/{rid}/descartar-trechos
- Arquivo de demonstração: /static/acolhe/demo_teleconsulta.json ({aviso, segmentos}) — transcrição SINTÉTICA encenada.

Mudanças:
1. paciente.html (entrada):
   a) Antes das perguntas, escolha do modo: "Conversar por voz", "Digitar", "Responder com ajuda de ACS/familiar". Trocar de modo a qualquer momento sem perder respostas. Botão "Prefiro atendimento humano sem IA" (envia sem relato e mostra que a equipe fará contato; registre quem_preenche normalmente).
   b) Voz: usar Web Speech API se existir (window.SpeechRecognition || webkitSpeechRecognition, lang pt-BR) para ditar o relato, com botões iniciar/parar, texto SEMPRE visível e editável antes de enviar, e aviso curto: "No navegador, o reconhecimento de voz pode ser feito pelo serviço do fabricante do navegador; no protótipo use só dados fictícios." Se não houver suporte, esconder a voz e mostrar o modo texto (nunca travar).
   c) TTS com speechSynthesis (pt-BR) para ler cada pergunta de alarme e a mensagem final, com botão "Ouvir de novo". Os botões Sim/Não/Não sei continuam obrigatórios; silêncio ou falha nunca vira "não". Alarme "Sim" continua mostrando a tela vermelha IMEDIATAMENTE, sem esperar o TTS.
   d) Depois do envio: passo "Foi isso que você quis dizer?" listando fatos_para_confirmar em linguagem simples, cada um com botões Confirmar / Corrigir (campo de texto) / Não sei / Deixar pendente, chamando /fatos com quem = paciente|acompanhante|acs conforme o modo. Mostrar o aviso de que confirmar um fato não é classificação de risco. Mostrar as lacunas como "A equipe vai confirmar com você: ...".
2. caso.html (revisão): painel "Lacunas a confirmar" (texto, situação, pergunta sugerida, evidência quando houver) e "Fatos confirmados" (rótulo de quem confirmou + horário). Card "Por que esta prioridade?" = dado → regra → fonte → trecho.
3. teleconsulta.html (médico):
   a) Painel com resumo + lacunas/contradições ("PA atual: não informada" etc.).
   b) Bloco "Transcrição temporária": texto explicando finalidade e uso de IA; checkbox "Os participantes concordaram com a transcrição" (desmarcado por padrão); botão "Carregar transcrição de demonstração (simulação)" que busca demo_teleconsulta.json e mostra a faixa "SIMULAÇÃO – transcrição pré-preparada, não é captura ao vivo"; área de notas do profissional; botão "Gerar rascunho de orientações".
   c) Três áreas visualmente distintas: "Transcrição/resumo da conversa" (some após gerar, com aviso "transcrição integral descartada pela aplicação"), "Rascunho gerado por IA — ainda não enviado" e "Orientações aprovadas".
   d) Rascunho: lista de itens com tipo, texto, falante, segmento e trecho de origem (clicável/expandível); itens bloqueados em destaque com os problemas; pendências em amarelo. Editor (textarea) com texto_atual; botão "Salvar" (salvar invalida aprovação anterior se houver). Checkbox (desmarcado) "Declaro que revisei integralmente estas orientações e que correspondem à minha decisão para este atendimento".
   e) "Aprovar": se 409 requer_confirmacao_reforcada -> MODAL acessível com a mensagem do servidor e botões "Voltar e revisar" (fecha sem aprovar) e "Li, revisei e confirmo o envio" (reenvia com confirmacao_reforcada=true). Nenhuma opção pré-marcada; Esc fecha = cancela.
   f) Depois de aprovado: estado visível (rascunho → em revisão → aprovado → envio pendente → enviado/falha), botões "Enviar ao paciente" (gera chave_idempotencia uma vez por versão aprovada e reutiliza em novo clique), "Simular falha de envio", "Copiar para o PEC" (só a versão aprovada, com carimbo "Orientações assistidas por IA, revisadas e aprovadas por <medico> em <data>" e a linha SIGTAP 03.01.01.025-0), "Descartar trechos de origem".
4. acompanhamento.html: mostrar os novos eventos de auditoria com nomes amigáveis (rascunho_gerado, descarte_transcricao, rascunho_aberto, rascunho_editado, aprovacao_invalidada, confirmacao_reforcada_apresentada/cancelada, aprovacao, envio_tentativa/sucesso/falha, descarte_trechos, fato_*).
5. index.html: o "carregar demo" deve incluir os 3 casos da demo do documento v2 (Dona Lúcia 67 com ACS: remédio acabou há 4 dias; José 62 pelo filho: "acordou meio estranho da cabeça... pode dobrar o comprimido?"; Maria 70: "aperto no peito desde cedo, suando frio, não tenho falta de ar" com alarme dor_peito=sim).
Requisitos: acessível (labels, foco, aria-live, modal com foco preso), mensagens de erro amigáveis, nada de dados reais, código comentado em português. Ao final, liste o que mudou e o que testou.
