# RIPD simplificado: AcolheAPS (rascunho para o piloto)

> Relatório de Impacto à Proteção de Dados Pessoais (LGPD art. 5º, XVII, e art. 38).
> Protótipo de hackathon: hoje só trafegam **dados sintéticos**. Este documento descreve o que valeria num piloto real com um município e o que já está implementado no MVP.
> Rascunho da equipe; não é parecer jurídico. A estrutura segue o modelo de RIPD da ANPD (a conferir pelo Eduardo).

## 1. Agentes de tratamento
| Papel | Quem (no piloto) |
|---|---|
| Controlador | Secretaria Municipal de Saúde (define finalidade e base legal) |
| Operador | Equipe/empresa AcolheAPS (trata dados em nome do município, por contrato) |
| Suboperador | Provedor do LLM: **Maritaca AI** (empresa brasileira; a política de privacidade a coloca como operadora do conteúdo da API, sob contrato de tratamento de dados, e há modelos com inferência no Brasil, `br-sp`) **ou** modelo local (Ollama), sem suboperador. Retenção e uso para treino: conferir no contrato antes de dado real |
| Encarregado (DPO) | Indicado pelo município; o operador indica um contato técnico |

## 2. Finalidade e necessidade
- **Finalidade:** organizar o acolhimento à demanda espontânea do adulto hipertenso na APS:
  - priorizar quem tem sinal de alarme;
  - direcionar ao local adequado (SAMU/UPA, UBS presencial, teleconsulta, agendamento);
  - apoiar o acompanhamento (check-in).
- **Por que precisa de dado pessoal:** sem identificar a pessoa não há como chamá-la, agendar nem registrar no PEC.
- **Minimização:** só o necessário para a linha de cuidado. Não coletamos CPF pelo canal: a identificação é a do cadastro do e-SUS. Também não coletamos raça/cor, religião, renda, foto ou geolocalização.

## 3. Base legal (decisão do controlador)
- **Dados de saúde são sensíveis** (art. 5º, II, e art. 11).
- **Bases candidatas para o município:**
  - art. 11, II, "b" (execução de políticas públicas);
  - art. 11, II, "f" (tutela da saúde, por profissionais/serviços de saúde);
  - art. 23 (tratamento pelo poder público).
- **Consentimento do teleatendimento** é exigência própria da Lei 14.510/2022 e já está no fluxo, separado da base legal da LGPD.

## 4. Dados tratados e ciclo de vida
| Dado | Origem | Onde fica | Vai para o LLM? | Retenção (proposta) |
|---|---|---|---|---|
| Identificação (nome, nascimento, sexo; celular e e-mail opcionais) | Paciente/familiar/ACS | Servidor do município, só para a equipe da UBS | **Não**: nome, celular e e-mail são apagados do texto antes da IA e não entram no log de auditoria | Junto ao registro no PEC |
| Respostas de alarme (sim/não/não sei) | Paciente/familiar/ACS | Servidor do município | Não (decididas por regra) | Junto ao registro no PEC |
| Relato livre | Paciente/familiar/ACS | Servidor do município | **Sim, depois de mascarado** (nome, endereço, contato e IDs removidos) | Rascunho apagado em 30 dias após registro no PEC [validar] |
| PA referida, dias sem consulta presencial | Paciente/cadastro | Servidor | Não | Idem |
| Decisão, reclassificação, justificativa | Sistema/enfermagem | Log de auditoria | Não | Prazo do prontuário [validar com o município] |
| Vídeo da teleconsulta | Sala própria WebRTC (ponto a ponto; o servidor só troca a sinalização) ou Jitsi como alternativa | **Não gravado** e não passa pelo servidor | Não | Não se aplica. Obs.: o STUN público revela o IP dos participantes ao provedor do STUN; no piloto, STUN/TURN do município |
| Áudio do relato (voz) | Paciente | **Não guardado**: o STT do navegador (Web Speech API) envia o áudio ao fornecedor do navegador; alternativa: Whisper local no servidor | Não (só o texto, depois de mascarado) | Não se aplica; o texto segue a regra do relato |
| Áudio da teleconsulta | Médico + paciente, **só com a concordância dos dois**, uma trilha por pessoa | Só na memória do servidor, em pedaços | **Não**: a transcrição é local (faster-whisper no servidor) | **Descartado logo depois da transcrição**; zero bytes de áudio no banco (teste automatizado) |
| Transcrição da teleconsulta (falas com médico/paciente e tempo) | ASR local | Servidor, junto ao atendimento, **só para o médico** ("Conferir trecho") | Sim, **com nome, celular e e-mail apagados** antes, para gerar os dois rascunhos | Proposta: apagar 30 dias após o registro no PEC [validar]; o log guarda só o evento |
| Resumo da consulta para o médico | IA + médico | Servidor; **nunca aparece no link do paciente** | Não | Vai ao PEC na exportação, marcado como editado pelo médico ou não |
| Rascunho e versão aprovada das orientações | IA + médico | Servidor; o texto aprovado vai ao paciente | Não | O texto aprovado fica com o registro do atendimento; os rascunhos não aprovados são apagados [validar] |

## 5. Riscos e medidas
| Risco | Prob. | Impacto | Medida (✅ = já no MVP) |
|---|---|---|---|
| Vazamento de dado sensível ao provedor de IA | Média | Alto | ✅ NER local (BERTimbau, 98% dos nomes no teste sintético) + regex antes do LLM; ✅ só sintético no MVP; piloto: tier pago sem treino ou **modelo local** (Qwen via Ollama, já suportado) |
| Transferência internacional (art. 33) | Alta se usar API estrangeira | Médio | Piloto: modelo local ou hospedado no Brasil; ou cláusulas da ANPD (Res. 19/2024) [conferir] |
| Reidentificação pelo contexto do relato | Média | Alto | Mascarar NÃO é anonimizar: o relato continua dado pessoal e é tratado como tal (acesso por papel, retenção curta) |
| Erro da IA que atrasa atendimento (subtriagem) | Baixa | **Muito alto** | ✅ IA não decide prioridade (regras); ✅ alarme no formulário vai a 192 antes da IA; ✅ só humano baixa a prioridade; ✅ verificador de evidência literal; ✅ 0 emergências perdidas no holdout v4 (sintético) |
| Manipulação do sistema (prompt injection) | Média | Médio | ✅ texto do paciente é dado, não instrução; ✅ prioridade sai de regra determinística; ✅ casos de injeção na bateria de testes |
| Acesso indevido por profissional | Média | Alto | Controle de acesso por papel (MVP simplificado); ✅ log encadeado por hash (detecta alteração; **não é imutável** sozinho) |
| Exclusão digital | Alta | Médio | ✅ modo assistido (familiar/ACS); linguagem simples; a UBS presencial continua sendo porta de entrada |
| Orientação errada enviada ao paciente (dose/prazo inventado) | Média | **Alto** | ✅ cada item é ancorado num trecho do profissional; ✅ número que não aparece na fala vira bloqueio; ✅ trecho inaudível vira [PENDENTE] e impede aprovar; ✅ aprovação explícita do médico, com confirmação reforçada se ele não editou nada; ✅ editar invalida a aprovação (teste sintético: 0 itens com número inventado aprovados, recall de 94,7%) |
| Gravação ou uso indevido da conversa | Média | Alto | ✅ a gravação só começa com a concordância **dos dois** (servidor recusa áudio sem ela); ✅ indicador "Transcrição ligada" visível para os dois; ✅ recusar não impede a consulta; ✅ áudio descartado depois do ASR local, registrado em auditoria sem conteúdo |
| Pessoa errada entrando na videochamada | Baixa | Alto | ✅ o paciente entra só pelo link do próprio atendimento (token, sem conta); ✅ rotas do médico exigem perfil médico e a mesma UBS; ✅ sala de espera: o paciente só conecta o vídeo (inclusive a alternativa Jitsi) depois que o médico admite, e o servidor recusa a sinalização antes disso. Limite: o Jitsi local não tem sala de espera própria; no piloto, ativar o lobby do Jitsi ou usar só a sala própria |
| Rascunho de orientação visto antes da revisão | Baixa | Alto | ✅ o paciente só vê a versão aprovada pelo médico, no mesmo link; ✅ teste automatizado confirma que o rascunho e o resumo do médico não aparecem antes |
| Áudio de voz enviado ao fornecedor do navegador | Alta (se usar Web Speech) | Médio | Aviso na tela; a opção de digitar ou de ser ajudado por ACS sempre existe; no piloto, preferir Whisper local (avaliado em áudio sintético) |
| Uso fora da finalidade (ex.: auditoria punitiva do paciente) | Baixa | Médio | Contrato de operador limita a finalidade; sem venda nem compartilhamento |

## 6. Direitos do titular (art. 18)
- **Acesso e correção** pelo canal da UBS.
- **Informação clara de que há IA** organizando o relato (tela de consentimento, item "Quem vê").
- **Revisão humana de decisão automatizada** (art. 20): toda decisão já é revisada pela enfermagem, e a pessoa pode pedir atendimento sem a IA.
- **Alarme contradito:** se o formulário diz Sim e o relato nega, o "Ligue 192" continua; só um profissional rebaixa, com um clique e justificativa (decisão do Godoy, 03/12).
- **Menores de 18 anos:** não são excluídos; a fila avisa a equipe para avaliar por teleconsulta, com presencial só se o profissional indicar (Godoy, 03/12).

## 7. Conclusão provisória
- O risco residual é aceitável para um **piloto controlado** se:
  1. o modelo for local ou o contrato vedar treino;
  2. o município publicar a base legal;
  3. houver validação clínica do conjunto de regras;
  4. houver avaliação regulatória da Anvisa (RDC 657/2022: software de apoio à triagem pode ser SaMD).
- **Próximo passo:** RIPD formal com o encarregado do município antes de qualquer dado real.
