# Relatório da noite de 03 → 04/12/2026 (AcolheAPS, IA Med Challenge, Trilha 1)

*Gerado em 04/12, por volta das 08h. Todos os números vêm de medições guardadas no repositório, sempre com dados sintéticos.*

## Em uma frase

A teleconsulta funciona de ponta a ponta: o médico abre a sala, o paciente espera, o médico admite, os dois consentem, a gravação começa e, ao encerrar, chegam a transcrição, o resumo e as orientações. O paciente só vê as orientações depois que o médico publica. Esse fluxo foi validado ao vivo duas vezes. A triagem e a conversa guiada foram medidas com a Maritaca. A escalabilidade, o FHIR e o Docker ganharam números e artefatos, e as melhorias do PR do Eduardo estão no `dev`.

## Números da noite

| Item | Valor |
| --- | ---: |
| Commits no `dev` desde 03/12 18h (sem merges) | 108 |
| Arquivos alterados / linhas adicionadas | 276 / +28.105 |
| Rodadas dos agentes com commit | 86 (Codex 33 · Escala 18 · Antigravity 19 · Usabilidade 16) |
| PRs mergeados no `dev` | 8 (#1–#5, #7, #8; o #6 foi portado, não mergeado) |
| Testes atuais | pytest 312 ✔ · contratos ✔ · fluxos 12 grupos ✔ |

## 1. Teleconsulta de ponta a ponta (spec do Eduardo)

- **Sala de espera:** o paciente entra pelo link pessoal e aguarda. A oferta WebRTC só sai depois que o médico admite. O mesmo bloqueio vale para a alternativa Jitsi: o botão "Usar Jitsi" só é liberado depois da admissão.
- **Consentimentos:** a gravação começa sozinha quando os dois aceitam. Se alguém recusa, a consulta segue sem gravação. A API recusa a transcrição (409) enquanto faltar um consentimento.
- **Gravação:** áudio em pedaços, uma trilha por pessoa. O ASR local (faster-whisper) separa as falas por pausa. O áudio não é guardado.
- **Encerrar consulta:** gera a transcrição e dois rascunhos, resumo SOAP e orientações, com evidência por trecho ("Conferir trecho") e marcações [PENDENTE].
- **Publicação:** o paciente só vê as orientações depois que o médico publica. Publicar conclui o atendimento.
- **Câmera negada:** aparece uma mensagem amigável, com passos para liberar e a opção do Jitsi.
- **UX (Antigravity e Usabilidade):**
  - revisão Nielsen/WCAG;
  - um único botão de desligar;
  - painel pós-consulta;
  - layout conferido em 1366×768 e 375 px.

### Validações ao vivo (navegador, dois lados, áudio sintético de 108 s por trilha)

| Validação | Resultado |
| --- | --- |
| 1ª, madrugada (antes do lote #7) | Fluxo completo OK; achados corrigidos nos commits 73b0cd6 e e9b6e1c |
| 2ª, 07:40 (caso c0aeffe1, depois do lote #7) | Conexão nos dois sentidos; 6 + 6 pedaços com HTTP 200; pronto cerca de 20 s depois de encerrar; 18 falas (10 do médico, 8 do paciente); 24 trechos conferíveis; 2 [PENDENTE]; paciente sem orientação antes de publicar ✔ |

Detalhes em `trabalho/entregas/VALIDACAO_TELECONSULTA.md`.

## 2. IA medida com a Maritaca S5 (provedor brasileiro)

| Medição | Maritaca S5 | Gemini (referência) | Só formulário | Palavras-chave |
| --- | ---: | ---: | ---: | ---: |
| Triagem, holdout2 (40 casos nunca vistos) | **97,5 %** | 95 % | 62,5 % | 62,5 % |
| Triagem, holdout1 | **92,5 %** | 90 % | 65 % | 65 % |
| Subtriagem / emergências perdidas | **0 / 0** | — | — | — |
| Conversa guiada, 8 personas de dev | **8/8**, achou as 3 emergências | — | 3/8, perdeu as 3 emergências | — |

**Custo medido:** R$ 0,017 por acolhimento e R$ 0,013 por teleconsulta, cerca de **R$ 32 por mês por UBS**. Ver `IMPLANTACAO_PILOTO_CUSTOS.md`.

Arquivos: `trabalho/RESULTADOS_NOITE.md` (seções de 04/12), `trabalho/entregas/medicoes/conversa_maritaca_dev_v1.json` e `trabalho/agentes/PROMPTS_RESULTADOS.md`.

## 3. Segurança e LGPD

- **RIPD simplificado atualizado** (`RIPD_simplificado.md`). Cobre:
  - o áudio, que não é guardado;
  - a transcrição, visível só para o médico;
  - a auditoria encadeada por hash, sem conteúdo clínico;
  - o NER local que mascara dados pessoais antes do LLM.
- **Enfermagem** não vê transcrição nem resumo da teleconsulta. O teste novo veio do PR #6.
- **E-mail ao paciente:** leva só o link, sem texto clínico. Sem SMTP configurado, a API responde 503 sem vazar dados.
- **Isolamento multi-UBS:** sob carga, cada sessão só vê a própria unidade, mesmo quando a requisição pede outra (120 de 120 respostas).
- **Cota por IP:** HTTP 429 com `Retry-After` confirmado.

## 4. Escalabilidade e viabilidade (agente Escala)

- **Medições de carga** (`tools/carga.py`, máquina local, SQLite, 1.000 casos sintéticos):

  | Ensaio | p95 | Erros |
  | --- | ---: | ---: |
  | Fila com 1.000 casos | 422 ms | 0 |
  | Painel com 1.000 casos | 333 ms | 0 |
  | Duas UBS em leitura simultânea | 575–720 ms | 0 |
  | 60 entradas em 1,9 s com filas vazias (até 8 simultâneas) | 308 ms | 0 |
  | Carga mista sobre 1.000 casos: entrada | 2,2 s | 0 |
  | Carga mista: filas | 2,3 s | 0 |
  | Carga mista: painéis | 3,7 s | 0 |

  A instrumentação do painel mostra onde está o gargalo: a cópia dos casos e o filtro da auditoria por UBS.
- **FHIR R4** (`app/fhir.py`): exportação do caso para integração com PEC/RNDS.
- **Docker/Compose** para uma UBS: `base/infra/ubs`.
- **Plano de piloto, PEC com resumo SOAP da teleconsulta, linhas de cuidado plugáveis:** HAS é a linha ativa; uma segunda linha fictícia testa o mecanismo.
- **Aviso de queixa fora da linha HAS:** desligado por padrão, à espera da revisão clínica.

## 5. Robustez dos avaliadores (agente Codex)

São 33 rodadas. Cada uma corrige um furo e acrescenta testes que falham antes da correção e passam depois. Os furos fechados:

- **Conjunto de personas inválido:** a avaliação da conversa aceitava conjuntos vazios ou repetidos. Agora o conjunto inteiro é validado antes de gastar créditos.
- **Orientações malformadas:** a avaliação de orientações podia gastar créditos antes de achar segmentos ou gabaritos inválidos.
- **Erros escondidos:** números inventados e itens sem fonte eram filtrados antes de contar. Agora entram no relatório.
- **Tokens perdidos:** o medidor de custo ignorava tokens vindos de respostas HTTP de erro e podia repetir um 429.
- **Pareamento lexical:** dava crédito a repetições e a prazos trocados. Agora o pareamento é um-para-um e exige os mesmos números.
- **Relatório:** novo campo `pares_cobertos`, que mostra qual item cobriu cada entrada do gabarito.

Resultado: a suíte foi de cerca de 270 para **312 testes**.

## 6. PR #6 do Eduardo ("correções gerais"): revisado e portado

**Por que não foi mergeado como está:**

- estava em conflito com o `dev`;
- reimplementava rotas que já existiam e estavam validadas: gravar, áudio, encerrar e salvar resumo.

**O que tinha de bom foi portado no PR #8**, já no `dev`:

- e-mail de orientações por SMTP, só com o link, idempotente e auditado;
- publicar conclui o atendimento; a fila do médico esconde os concluídos;
- botão **"Gerar link para o paciente"** na sala, conferido no navegador: o link abre a sala de espera do paciente;
- transcrição só com os dois consentimentos;
- enfermagem sem acesso ao resumo e à transcrição;
- queda no meio de uma leitura vira erro, registrado na auditoria;
- link do paciente com precedência sobre o localStorage;
- ajustes de CSS para celular;
- `requirements` do ASR e variáveis SMTP no `.env.example`.

**Corrigido durante a revisão:** o botão de link sumia quando o médico não estava na chamada (câmera negada ou saída da chamada), mesmo com a sala aberta. Agora ele aparece sempre que a sala está aberta.

**Crédito:** o commit leva `Co-Authored-By` do Eduardo. **Pendente:** comentar no PR #6 explicando a porta e fechá-lo. Não fiz isso sem o seu OK.

## 7. Infraestrutura depois do reinício do PC

| Serviço | Estado |
| --- | --- |
| App (8765, já com o PR #8), NER (8766), ASR (8767), servidor de teste (8769), túnel Cloudflare | No ar |
| Túnel atual | `https://slides-describe-acquire-martin.trycloudflare.com` (muda a cada reinício) |
| Laços Codex e Escala | Rodando; param sozinhos em 05/12 às 07:00 |
| Antigravity e Usabilidade | Desligados (`PARAR_*`); o limite do agy acabou |
| Branch `agentes/rodadas` | Já recebeu o `dev` com o PR #8; os agentes foram avisados nos `PEDIDOS_PARA_*.md` |

## 8. O que ainda não está provado (honesto)

- **Celular real pelo túnel:** a validação ao vivo foi feita só no navegador do PC, com áudio sintético.
- **Jitsi local** (porta 8001): o Docker subiu, mas os containers não foram conferidos depois do reinício.
- **E-mail:** testado sem servidor SMTP real (caminho 503 e envio simulado).
- **Conversa guiada nas 30 personas reservadas e orientações (tc01–tc04) com a Maritaca:** ainda sem linha de base. É a próxima tarefa do Codex.
- **Capacidade sustentada, rede externa e vídeo + ASR + NER simultâneos:** não medidos.

## 9. Próximos passos sugeridos (até o freeze de sábado às 9h)

1. **Teste no celular pelo túnel**, com duas pessoas, uma como médico e outra como paciente.
2. **Gravar o vídeo da demo** como plano B, seguindo o roteiro de `PITCH_E_VIDEO_rascunho.md`.
3. **Fechar o PR #6** com um comentário de agradecimento e o link para o PR #8.
4. **Revisar os lotes dos agentes** e fazer o merge `dev` → `main` no sábado às 7h.
