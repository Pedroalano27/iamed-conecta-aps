# RIPD simplificado: AcolheAPS (rascunho para o piloto)

> Relatório de Impacto à Proteção de Dados Pessoais (LGPD, Lei nº 13.709/2018, art. 5º, XVII, e art. 38).
> Protótipo de hackathon: hoje só trafegam **dados sintéticos**. Este documento descreve o que valeria num piloto real com um município e o que já está implementado no MVP.
> Rascunho técnico-jurídico da equipe (não substitui parecer jurídico da Procuradoria Municipal). Estrutura alinhada ao art. 38 da LGPD e às orientações da ANPD (acesso em 04/12/2026).

## 1. Agentes de tratamento
| Papel | Quem (no piloto) |
|---|---|
| **Controlador** | Secretaria Municipal de Saúde (define finalidade, base legal e prazos de retenção) |
| **Operador** | Equipe/empresa AcolheAPS (trata dados em nome do município, sob contrato/DPA) |
| **Suboperador (LLM)** | **Maritaca Inteligência Artificial Ltda.** (CNPJ `48.565.396/0001-40`, empresa brasileira). Na API, atua estritamente como **operadora** sob DPA: não utiliza prompts nem respostas para treinamento/fine-tuning/RLHF, descarta o conteúdo logo após a geração (exceto logs de erro temporários por até 30 dias) e, com o modelo padrão `S5-br-sp`, mantém **inferência e logs do modelo `br-sp` no Brasil** (página de tratamento de dados, §4; DPA, §5.2; nota: o Anexo III do DPA lista Google Cloud em Brasil, EUA e UE para a empresa como um todo). Alternativa sem suboperador: **modelo local via Ollama (`qwen2.5:7b`)** |
| **Encarregado (DPO)** | Indicado pela Secretaria Municipal de Saúde; o operador mantém contato técnico dedicado |

## 2. Finalidade, necessidade e minimização
- **Finalidade:** organizar o acolhimento à demanda espontânea do adulto hipertenso na APS do SUS:
  - priorizar quem tem sinal de alarme (192 sem IA);
  - direcionar ao cuidado adequado (SAMU/UPA, UBS presencial, teleconsulta ou agendamento);
  - apoiar a continuidade do cuidado (orientações aprovadas, lembretes e check-in).
- **Por que precisa de dado pessoal:** sem identificar a pessoa não há como chamá-la, agendar nem registrar no e-SUS PEC.
- **Minimização:** coletamos apenas o mínimo para o episódio (nome, nascimento, sexo, celular e/ou e-mail, canal preferido). **Não coletamos** CPF, CNS, endereço, raça/cor, religião, renda, foto ou geolocalização.

## 3. Base legal e governança (decisão do Controlador)
- **Dados de saúde são dados pessoais sensíveis** (LGPD, art. 5º, II, e art. 11). Por envolverem dados sensíveis em saúde pública e idosos, a operação caracteriza tratamento de **alto risco** perante a ANPD, justificando este RIPD (art. 38).
- **Bases legais aplicáveis no piloto municipal (sem depender apenas do consentimento):**
  - **Art. 11, II, "b"** — tratamento compartilhado indispensável à execução de políticas públicas previstas em leis/regulamentos (SUS / APS);
  - **Art. 11, II, "f"** — tutela da saúde, exclusivamente em procedimento realizado por profissionais de saúde, serviços de saúde ou autoridade sanitária;
  - **Art. 23** — tratamento pelo poder público para atendimento de sua finalidade pública;
  - **Art. 16, I** — conservação obrigatória do registro clínico no prontuário oficial (e-SUS PEC) por **20 anos** a partir do último registro (Lei nº 13.787/2018, art. 6º; Res. CFM nº 1.821/2007; Parecer CFM nº 19/2026).
- **Consentimento do teleatendimento e transparência de IA:** exigências autônomas da **Lei nº 14.510/2022**, **Res. CFM nº 2.314/2022** e **Res. CFM nº 2.454/2026**, já implementadas na entrada do acolhimento e na dupla concordância antes da transcrição.

## 4. Dados tratados e ciclo de vida (retenção)
| Dado | Origem | Onde fica | Vai para o LLM? | Retenção (MVP → Piloto) |
|---|---|---|---|---|
| Identificação (nome, nascimento, sexo; celular/e-mail opcionais) | Paciente/familiar/ACS | Servidor do município (só equipe da UBS) | **Não**: nome, partes do nome, nascimento, celular e e-mail declarados são apagados antes da IA (`identificacao.ocultar`) e não entram na auditoria | Junto ao registro no PEC (20 anos após último registro, Lei 13.787/2018) |
| Respostas de alarme (sim/não/não sei) | Paciente/familiar/ACS | Servidor do município | Não (decididas por regra fixa) | Junto ao registro no PEC |
| Relato livre | Paciente/familiar/ACS | Servidor do município | **Sim, mascarado em 3 camadas** (`identificacao.ocultar` + NER local + regex; falha fechada com `PII_EXIGIR_NER=1`) | Rascunho temporário no AcolheAPS apagado em até 30 dias após registro no PEC [validar] |
| PA referida, dias sem consulta presencial | Paciente/cadastro | Servidor | Não | Idem |
| Decisão, reclassificação, eventos de acesso | Sistema/equipe | Log de auditoria (`audit.jsonl`, cadeia SHA-256) | Não | Prazo definido pelo município (sugestão: 5 anos / espelho de auditoria do prontuário) |
| Link do paciente (`#token`) | Servidor | Apenas hash SHA-256 no servidor (`EPISODIOS`) | Não | **Expira em 7 dias** (`VALIDADE_LINK`, `base/app/main.py:170`) |
| Vídeo da teleconsulta | WebRTC P2P (ou Jitsi local) | **Não gravado** (só sinalização no servidor) | Não | Não se aplica (STUN/TURN próprios do município no piloto) |
| Áudio da teleconsulta | Médico + paciente (**só com concordância dos dois**) | Apenas na memória RAM do servidor durante ASR local (`faster-whisper`) | **Não** | **Descartado imediatamente após transcrição** (`del audio`; zero bytes no banco) |
| Transcrição da teleconsulta (`segmentos`) | ASR local | Servidor, **só para o médico** | Sim, **mascarada** para gerar resumo e orientações | Descartada ao acionar `descartar-trechos` (`consulta["segmentos"] = []` + evidências limpas); no piloto, descarte automático após registro no PEC |
| Resumo médico e orientações aprovadas | IA + médico | Servidor (resumo **nunca** vai ao link do paciente; orientação só após aprovação e publicação) | Não | Cópia final vai ao PEC (20 anos); rascunhos não aprovados descartados em 30 dias |

## 5. Riscos, medidas e risco residual
| Risco | Risco inicial | Medida implementada (✅ = no MVP com teste) | Risco residual |
|---|---|---|---|
| Vazamento de dado pessoal ao provedor de IA | Alto | ✅ 3 camadas locais (`identificacao.ocultar` + NER BERTimbau: recall de **98,4% dos nomes** e 96,1% geral + regex); ✅ `PII_EXIGIR_NER=1` falha fechada; ✅ Maritaca `S5-br-sp` sem treino, com inferência e logs do modelo `br-sp` no Brasil (ou Ollama local) | **Baixo** (com `PII_EXIGIR_NER=1` e DPA assinado) |
| Transferência internacional (art. 33) | Médio | ✅ Modelo padrão `S5-br-sp` com **inferência e logs do modelo `br-sp` no Brasil** (conferir Anexo III do DPA no contrato) ou Ollama local | **Muito baixo** |
| Subtriagem / erro da IA que atrasa emergência | **Muito alto** | ✅ Alarme → 192 sem IA; ✅ prioridade só sobe; ✅ evidência literal + bloqueio de números trocados (`180`↔`108`); ✅ falha da IA/teto → `prioritario` manual; ✅ 0 emergências perdidas nos holdouts sintéticos | **Baixo** (condicionado à validação clínica no piloto) |
| Prompt injection (OWASP LLM01) | Médio | ✅ Relato tratado como dado; ✅ prioridade sai só de regra fixa; ✅ filtro `PROIBIDO` na conversa; ✅ testes automatizados de injeção | **Baixo** |
| Dose/orientação inventada enviada ao paciente | **Alto** | ✅ Verificador de números/remédios e falante profissional; ✅ `[PENDENTE]` trava aprovação; ✅ confirmação reforçada sem edição; ✅ paciente só vê versão publicada imutável | **Baixo** |
| Acesso indevido / força bruta / vazamento entre UBS | Alto | ✅ Sessão por perfil no servidor; ✅ isolamento multi-UBS estrito; ✅ limite de tentativas de PIN por IP (HTTP 429); ✅ cadeia de hash SHA-256 em `audit.jsonl`. Limite MVP: PIN compartilhado (piloto exige login nominal + 2FA/SSO) | **Médio** no MVP; **Baixo** no piloto com SSO/2FA |
| Gravação sem consentimento | Alto | ✅ Dupla concordância validada no servidor; ✅ áudio descartado em memória; ✅ descarte de `segmentos` e evidências | **Baixo** |
| Teleconsulta sem seguimento presencial (>180 dias) | Médio | ✅ Decisão clínica (Godoy, 04/12, Res. CFM 2.314/2022 art. 6º, § 3º): teleconsulta permitida com aviso à equipe e orientação automática de agendar consulta presencial posterior | **Baixo** |

## 6. Direitos do titular (art. 18 e art. 20)
- **Acesso, correção e transparência (art. 18):** via canal da UBS e tela de confirmação de fatos; aviso claro de uso de IA antes do acolhimento (`paciente.html`). Eliminação de registros já consolidados no prontuário segue a exceção legal de 20 anos (art. 16, I, c/c Lei 13.787/2018).
- **Revisão de decisão automatizada (art. 20):** a triagem **não é decisão exclusivamente automatizada** — combina regras clínicas transparentes com revisão humana obrigatória pela enfermagem/médico, e o paciente pode optar a qualquer momento por atendimento sem IA (`"Prefiro que a equipe me ligue"`, que impede o envio do relato ao LLM e sobe o caso para leitura manual prioritária).

## 7. Resposta a incidentes e aprovação
- **Incidentes de segurança:** ver plano operacional de 1 página em `trabalho/entregas/PLANO_INCIDENTE_LGPD.md` (prazo de **3 dias úteis** à ANPD e titulares, Res. CD/ANPD nº 15/2024).
- **Conclusão provisória:** risco residual aceitável para **piloto controlado** mediante: (1) DPA assinado com a Maritaca ou uso de LLM local; (2) publicação da base legal pelo município; (3) validação clínica formal das regras; (4) enquadramento regulatório na Anvisa (RDC 657/2022); (5) login nominal + 2FA/SSO.

### Quadro de aprovação (obrigatório antes de dados reais)
| Papel | Responsável | Data / Assinatura |
|---|---|---|
| Controlador (Secretaria Municipal de Saúde) | [A preencher no piloto] | ____/____/2026 |
| Encarregado pelo Tratamento de Dados (DPO) | [A preencher no piloto] | ____/____/2026 |
| Operador (Responsável técnico AcolheAPS) | Equipe AcolheAPS | ____/____/2026 |
| Revisão Clínica (Protótipo sintético) | João Pedro de Godoy Pitaluga (Medicina, UNIFIMES — Campus Trindade) | 04/12/2026 |
