# RIPD simplificado: AcolheAPS (rascunho para o piloto)

> Relatório de Impacto à Proteção de Dados Pessoais (LGPD art. 5º, XVII, e art. 38).
> Protótipo de hackathon: hoje só trafegam **dados sintéticos**. Este documento descreve o que valeria num piloto real com um município e o que já está implementado no MVP.
> Rascunho da equipe; não é parecer jurídico. A estrutura segue o modelo de RIPD da ANPD (a conferir pelo Eduardo).

## 1. Agentes de tratamento
| Papel | Quem (no piloto) |
|---|---|
| Controlador | Secretaria Municipal de Saúde (define finalidade e base legal) |
| Operador | Equipe/empresa AcolheAPS (trata dados em nome do município, por contrato) |
| Suboperador | Provedor do LLM (Gemini pago com contrato sem treino) **ou** modelo local, sem suboperador |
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
| Respostas de alarme (sim/não/não sei) | Paciente/familiar/ACS | Servidor do município | Não (decididas por regra) | Junto ao registro no PEC |
| Relato livre | Paciente/familiar/ACS | Servidor do município | **Sim, depois de mascarado** (nome, endereço, contato e IDs removidos) | Rascunho apagado em 30 dias após registro no PEC [validar] |
| PA referida, dias sem consulta presencial | Paciente/cadastro | Servidor | Não | Idem |
| Decisão, reclassificação, justificativa | Sistema/enfermagem | Log de auditoria | Não | Prazo do prontuário [validar com o município] |
| Vídeo da teleconsulta | Jitsi | **Não gravado** | Não | Não se aplica |
| Áudio do relato (voz) | Paciente | **Não guardado**: o STT do navegador (Web Speech API) envia o áudio ao fornecedor do navegador; alternativa: Whisper local no servidor | Não (só o texto, depois de mascarado) | Não se aplica; o texto segue a regra do relato |
| Transcrição temporária da teleconsulta (§9.7) | Médico + paciente, **só com a concordância dos dois** | Memória do servidor durante a geração | Sim, só para gerar o rascunho | **Descartada logo após gerar o rascunho**; o log guarda apenas o evento (sem texto) |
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
| Gravação ou uso indevido da conversa | Média | Alto | ✅ transcrição só com a concordância dos participantes; ✅ descarte após gerar o rascunho, registrado em auditoria; ✅ o áudio não é gravado |
| Áudio de voz enviado ao fornecedor do navegador | Alta (se usar Web Speech) | Médio | Aviso na tela; a opção de digitar ou de ser ajudado por ACS sempre existe; no piloto, preferir Whisper local (avaliado em áudio sintético) |
| Uso fora da finalidade (ex.: auditoria punitiva do paciente) | Baixa | Médio | Contrato de operador limita a finalidade; sem venda nem compartilhamento |

## 6. Direitos do titular (art. 18)
- **Acesso e correção** pelo canal da UBS.
- **Informação clara de que há IA** organizando o relato (tela de consentimento, item "Quem vê").
- **Revisão humana de decisão automatizada** (art. 20): toda decisão já é revisada pela enfermagem, e a pessoa pode pedir atendimento sem a IA.

## 7. Conclusão provisória
- O risco residual é aceitável para um **piloto controlado** se:
  1. o modelo for local ou o contrato vedar treino;
  2. o município publicar a base legal;
  3. houver validação clínica do conjunto de regras;
  4. houver avaliação regulatória da Anvisa (RDC 657/2022: software de apoio à triagem pode ser SaMD).
- **Próximo passo:** RIPD formal com o encarregado do município antes de qualquer dado real.
