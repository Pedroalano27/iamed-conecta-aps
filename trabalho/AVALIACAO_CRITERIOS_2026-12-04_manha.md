# AcolheAPS: reavaliação por critério do edital (04/12, ~08h30)

Esta é a mesma verificação de `AVALIACAO_CRITERIOS_E_PLANO_36H.md` (03/12, 23h55), refeita com o estado atual.

**Fontes:**
- **Critérios e pesos:** edital 01/2026, item 19.
- **Entregáveis:** item 16.
- **Jornada e pontos valorizados:** documento do desafio da Trilha 1.
- **Roteiro e checklist:** ebook das equipes.

> **As notas são estimativas nossas, não da banca.** Servem para escolher onde pôr as próximas horas.

**Conferido ao vivo agora:**
- túnel público com HTTP 200 em 0,8 s;
- os quatro containers do Jitsi no ar;
- pytest 312, contratos OK, fluxos 12 grupos OK;
- teleconsulta validada ao vivo às 07:40.

---

## 1. Pontuação: ontem × hoje (parcial) × possível no freeze (final)

| Critério | Peso | 03/12 23h55 | **Hoje (parcial)** | **Possível até sáb. 9h** | O que sustenta a nota hoje | O que falta para subir |
|---|---:|---:|---:|---:|---|---|
| Relevância e impacto em saúde | 20 | 14 | **16** | 18 | Hipertensão em Goiânia (Vigitel); 4.969 internações evitáveis pela APS em 2025 (SIH); painel com indicadores ligados a Previne/ICSAP; indicador C5; 192 sem atraso | **Vídeo** com um paciente do início ao fim; **indicador de sucesso do piloto** com meta declarada como hipótese |
| Qualidade e funcionamento do MVP | 20 | 15 | **17** | 19 | Jornada inteira funcionando: SQLite, multi-UBS, painel, lembretes Web Push, teleconsulta validada 2× ao vivo, 312 testes, túnel público | **Teste em celular real** pelo túnel, com câmera e microfone de verdade; acesso estável para a banca; plano B gravado |
| Uso adequado da IA | 15 | 12 | **13** | 14 | Triagem Maritaca 97,5% / 92,5% com 0 subtriagem; dois LLMs com resultado parecido (a regra decide); conversa guiada 8/8 × formulário 3/8; NER e ASR locais; rascunhos com evidência e [PENDENTE] | Conversa nas **30 personas reservadas** (hoje só o dev de 8, o que abre a pergunta de sobreajuste); orientações (tc01–tc04) medidas com a Maritaca |
| Viabilidade de implantação | 15 | 9 | **12** | 14 | Custo **medido**: R$0,017 por acolhimento, R$0,013 por teleconsulta, cerca de R$32/mês por UBS; plano de piloto; SOAP para o PEC; FHIR R4; Docker para uma UBS; e-mail ao paciente | Uma página "quem faz o quê no piloto" no pitch, com treinamento, suporte e responsável LGPD; deixar claro que PEC/RNDS é cópia ou exportação, não integração homologada |
| Segurança, ética, LGPD e risco | 15 | 12 | **14** | 14–15 | 192 sem IA; só o humano baixa prioridade; evidência literal; NER local antes do LLM; auditoria com hash; sala de espera; dois consentimentos; áudio não guardado; enfermagem sem transcrição; cota por IP; RIPD; gabaritos revisados pelo Godoy | **Declaração de componentes desatualizada** (ver §3); assinatura do Godoy na revisão clínica |
| Escalabilidade e sustentabilidade | 10 | 5 | **8** | 9 | Multi-UBS medido sob carga (0 erros, isolamento 120/120); linha de cuidado plugável; Docker; FHIR; custo marginal por paciente | Painel com p95 de 3,7 s em carga mista (gargalo identificado: cópia e auditoria por UBS); capacidade sustentada não medida |
| Pitch e respostas à banca | 5 | 2 | **2** | 5 | Roteiro de 8 slides, roteiro do vídeo e perguntas difíceis em rascunho | **Não há arquivo de slides nem vídeo gravado**; ensaio cronometrado (8 + 7 min) |
| **Total** | **100** | **~69** | **~82** | **~93** | | |

**Leitura:**
- O produto subiu cerca de 13 pontos em uma noite.
- O que mais separa a nota de hoje da final **não é código**: são os entregáveis (vídeo, slides, resumo de 1 página) e um teste num celular de verdade.
- O edital exige **quatro entregáveis até sábado às 11h**. Hoje existem com qualidade só o MVP e os rascunhos. Sem vídeo e slides, a nota "parcial" não se sustenta.
- **Desempate:** impacto, MVP, viabilidade e segurança. O vídeo e o teste no celular reforçam justamente os dois primeiros.

---

## 2. Checklist do ebook ("Antes de enviar")

| Item | Estado |
|---|---|
| MVP funciona de ponta a ponta e os acessos foram testados | 🟡 Funciona no PC (2 validações ao vivo). **Celular real pelo túnel ainda não testado** |
| Pitch final preparado e ensaiado em 8 minutos | 🔴 Só o roteiro em `.md`; sem arquivo de slides e sem ensaio |
| Resumo executivo de uma página concluído | 🔴 O rascunho tem **1.241 palavras**; uma página comporta cerca de 500–550. Falta cortar e gerar o PDF |
| Vídeo de demonstração de até 2 minutos gravado | 🔴 Só o roteiro |
| Tecnologias, componentes e fontes declarados | 🟡 `base/docs/DECLARACAO_COMPONENTES.md` parou em 03/12 18:30 |
| Riscos, limites, ética e privacidade revisados | ✅ RIPD atualizado; limites no resumo e no relatório |
| Quatro entregáveis enviados até 05/12 às 11h | ⏳ |

## 3. Achado: a declaração de componentes está desatualizada

`base/docs/DECLARACAO_COMPONENTES.md` **não cita**:
- a **Maritaca** (o LLM principal da demo e das métricas do slide);
- Web Push e lembretes;
- FHIR R4;
- SMTP para o e-mail ao paciente;
- cloudflared (túnel);
- `httpx`.

Também precisa listar Jitsi/Docker e os agentes de código usados (Codex, Antigravity, Claude) com o papel de cada um. Um jurado de IA ou da SEIA pode pedir esse documento. Se o modelo citado no slide não estiver declarado, perdemos ponto em segurança e ética. **Correção de cerca de 20 min.**

## 4. Pontos valorizados pela trilha

| Ponto | 03/12 | Hoje | Onde mostrar |
|---|---|---|---|
| Simplicidade da experiência | Em melhoria | ✅ Revisão Nielsen/WCAG, 375 px e 1366×768 | Vídeo (paciente no celular) |
| Impacto em acesso e resolutividade | Falta indicador | 🟡 Painel com indicadores; falta meta do piloto | Slide 6 |
| Integração real telemedicina + IA | ✅ | ✅✅ Sala de espera → gravação → resumo e orientações | Demo e vídeo |
| Explicabilidade da triagem | ✅ | ✅ | Evidência grifada na fila |
| Continuidade do cuidado | 🟡 | ✅ Lembretes, check-in, "Piorei" volta à fila, e-mail com link | Vídeo |
| Viabilidade | 🟡 | ✅ Custo medido, piloto, PEC, FHIR, Docker | Slide 7 |
| Segurança e proteção de dados | ✅ | ✅ | Slide 7 |
| Papel do profissional | ✅ | ✅ O humano baixa a prioridade e aprova cada orientação | Demo |

---

## 5. O que melhorar, em ordem de pontos por hora

| # | Ação | Critérios | Ganho estimado | Esforço | Quem |
|---|---|---|---:|---|---|
| 1 | **Gravar o vídeo de 2 min** (roteiro pronto em `PITCH_E_VIDEO_rascunho.md`). Também é o plano B da demo | Pitch, MVP, impacto | +3 a +4 | 2–3 h | Pedro grava, Bruno edita |
| 2 | **Montar os 8 slides** a partir do rascunho, com os números atuais | Pitch | +2 | 2 h | Pedro + Eduardo |
| 3 | **Teste em celular real pelo túnel**, com duas pessoas (médico no PC, paciente no celular), câmera, microfone e ASR reais | MVP | +1 a +2 | 30 min | Pedro + 1 pessoa; Claude acompanha os logs |
| 4 | **Resumo executivo em 1 página (PDF)**: cortar de 1.241 para cerca de 550 palavras, mantendo os 6 blocos do ebook | Entregável obrigatório | (evita perder) | 1 h | Claude rascunha, Eduardo revisa |
| 5 | **Atualizar a declaração de componentes** (§3) | Segurança e ética | +0,5 a +1 | 20 min | Claude |
| 6 | **Conversa nas 30 personas reservadas** e orientações tc01–tc04 com a Maritaca | IA | +1 | Codex já tem como prioridade 1 | Codex (laço) |
| 7 | Slide "quem faz o quê no piloto": UBS, enfermagem, ACS, TI municipal, DPO, treinamento de 2 h | Viabilidade | +1 a +2 | 30 min | Eduardo + Godoy |
| 8 | Indicador de sucesso do piloto, declarado como hipótese (tempo até o 1º contato dos prioritários, % de check-in respondido, ICSAP de HAS por trimestre) | Impacto | +1 | 20 min | Godoy + Pedro |
| 9 | Painel mais rápido sob carga (agregar por UBS em vez de copiar casos e auditoria) | Escala | +0,5 | Agente Escala | Escala (laço) |
| 10 | **Acesso estável para a banca:** o túnel temporário muda de URL a cada reinício. Deixar o PC ligado e sem suspensão no sábado, conferir a URL às 10h e entregar também o repositório com o Docker | MVP | (evita perder) | 15 min | Pedro |
| 11 | Ensaio cronometrado de 8 + 7 min, com respostas para os 5 perfis de jurado | Pitch | +1 | 1 h | Todos, sáb. 7h–9h |

**Riscos para a banca, com resposta pronta:**
- **k007** (alarme do marido lido como da paciente): limitação conhecida; na dúvida o caso sobe, e o humano baixa.
- **Local estrito 82,5% / 77,5%:** dizer o número estrito, não só o agrupado.
- **Tudo sintético:** "evidência de protótipo, não de campo; o piloto mede o resto".
