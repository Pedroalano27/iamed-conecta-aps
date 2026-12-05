# Declaração de componentes preexistentes (item 12 do edital)

## Preparado ANTES do início oficial (02/12/2026, 20h)
Esqueleto genérico, sem relação com o desafio específico (que ainda não era conhecido):

| Componente | O que faz | Origem |
|---|---|---|
| `app/llm.py` | Chamada ao LLM com saída JSON validada; gravação e replay para demo offline | Equipe, antes do evento |
| `app/extract.py` | Extração por campos configuráveis com evidência obrigatória e verificação anti-alucinação | Equipe, antes do evento (adaptado da pesquisa da equipe em detecção de alucinações) |
| `app/rag.py` | Busca BM25 em documentos com citação de arquivo e página | Equipe, antes do evento |
| `app/rules.py` | Motor de regras determinísticas em YAML | Equipe, antes do evento |
| `app/pii.py` | Mascaramento de CPF, CNS, telefone, e-mail, CEP e RG | Equipe, antes do evento |
| `app/audit.py` | Log de auditoria com cadeia de hash | Equipe, antes do evento |
| `web/index.html` (removida em 03/12) | Tela genérica de revisão lado a lado do esqueleto anterior | Equipe, antes do evento |
| `eval/` | Script de métricas e gerador de casos sintéticos | Equipe, antes do evento |

## Bibliotecas, serviços e modelos de terceiros (atualizado em 05/12, versão 0.1)

### Modelos de linguagem (LLM)
| Modelo | Fornecedor | Uso | Situação |
|---|---|---|---|
| **Sabiá S5 (`S5-br-sp`)** | **Maritaca AI** (Brasil), via API | conversa guiada, triagem assistida, resumo e rascunho de orientações | **provedor principal da demo e das métricas**; inferência e logs do modelo `br-sp` no Brasil e dados da API sem uso para treino (DPA) |
| gemini-3.5-flash-lite e gemini-3.1-flash-lite | Google, via API (`google-genai`) | triagem (v4), rascunho de orientações e medição de tokens | alternativo e comparação |
| Qwen2.5 7B (`qwen2.5:7b`, padrão) e 3B | Alibaba (pesos abertos), via **Ollama** local | plano B 100% local | avaliado (7B: 87,5% no holdout2, 0 emergências perdidas) |
| MedGemma 2 E4B (q4) | Google, pesos abertos sob os termos HAI-DEF, via Ollama local | teste como organizador de orientações (04/12) | **avaliado e não adotado**: 28% de cobertura |

A troca é por variável (`LLM_PROVIDER`). Toda saída é JSON validado por schema e passa pelas travas determinísticas.

### IA local (sem envio a terceiros)
- **NER de dados pessoais:** fine-tune do **BERTimbau** (neuralmind); também testados BioBERTpt-clin (PUCPR) e XLM-RoBERTa base (Meta). Usa PyTorch, Hugging Face Transformers/Datasets e seqeval.
- **Transcrição (ASR):** **faster-whisper**/CTranslate2 (modelo Whisper, OpenAI, pesos abertos; `large-v3-turbo` com GPU, `small` em CPU), num serviço local só em 127.0.0.1; o áudio é descartado depois da transcrição. jiwer para o WER.
- **Voz no navegador:** Web Speech API, opcional e com aviso. System.Speech do Windows (voz Microsoft Maria) **só para gerar áudio sintético de teste**.

### Backend, front e integrações
- FastAPI, Uvicorn, Pydantic, PyYAML, httpx, python-dotenv, pypdf, rank-bm25, RapidFuzz, pandas/pyarrow, SQLite (biblioteca padrão), Anthropic SDK (instalado, não usado na demo).
- **Web Push** (lembretes sem conteúdo clínico): implementação própria de VAPID com a biblioteca `cryptography`.
- **E-mail ao paciente:** `smtplib` (biblioteca padrão), com SMTP configurável. Sem SMTP, responde 503.
- **FHIR R4:** exportação JSON gerada pelo código da equipe (`app/fhir.py`). Não é integração homologada com a RNDS.
- **Vídeo:** sala WebRTC própria (`app/videochamada.py`; navegador ponto a ponto, servidor só de sinalização), com TURN configurável. **Jitsi Meet** (docker-jitsi-meet, 8x8/Jitsi, Apache 2.0) como alternativa local em Docker.
- **Publicação para teste:** Cloudflare Tunnel (`cloudflared`, túnel temporário).
- **Pilha online:** Docker, Caddy 2 (HTTPS) e coturn (TURN), em `base/infra/online/`.
- **Testes ponta a ponta:** Playwright com Chromium. Rodam em contínuo fora do sandbox: `trabalho/agentes/e2e_continuo.sh`.
- **Fonte tipográfica:** Atkinson Hyperlegible Next (Braille Institute, SIL OFL 1.1; obtida do Fontsource).
- **Atalho de WhatsApp:** botão que o profissional aciona na ficha do caso. Abre um link `wa.me` com o celular do paciente e uma mensagem fixa de contato, sem conteúdo clínico. Ao clicar, o número e a mensagem vão ao WhatsApp (Meta); o sistema não envia nada sozinho.

### Materiais de apresentação (pitch e vídeo, fora do repositório)
- **Pitch:** Reveal.js 5, pptxgenjs (PPTX), ícones Lucide (`lucide-static`), fontes Inter e Plus Jakarta Sans (Fontsource) e Playwright para as capturas de tela.
- **Vídeo:** narração com **voz sintética** (Microsoft Edge TTS, voz `pt-BR-ThalitaMultilingualNeural`, via `edge-tts`), montagem com FFmpeg e capturas com Playwright. As cenas de teleconsulta são gravações de integrantes da equipe, que consentiram.

### Ferramentas de desenvolvimento assistido por IA
O código foi escrito pela equipe com apoio de agentes, sempre com revisão humana antes de entrar em `dev`.

| Ferramenta | Papel |
|---|---|
| **Claude Code** (Anthropic) | orquestração, revisão de código, backend, documentos |
| **Codex CLI** (OpenAI) | agentes em laço por frente: prompts e avaliação, backend e escala, infra online, testes E2E, pesquisa de dados para o pitch |
| **Antigravity/Gemini** (Google) | extração das regras dos protocolos com página, casos sintéticos de teste e holdout, teleconsultas sintéticas com gabarito, revisão de usabilidade (até 04/12, de manhã) |

Os agentes trabalham com dados 100% sintéticos, sem acesso a chaves (o `.env` nunca é lido por eles) e sem permissão para editar as regras clínicas (`configs/*.yaml`).

## Desenvolvido DURANTE a competição (a partir de 02/12/2026, 20h)
- Tarefa AcolheAPS (campos com estado presente/negado/não informado/contraditório): `configs/acolhe_has.yaml`
- Regras de prioridade e local, com fonte por limiar: `configs/triagem_has.yaml`, `app/triagem.py` (o sistema só sobe a prioridade; baixar é humano, com justificativa)
- Linha de base sem IA para comparação: `app/extract_regex.py`
- Endpoints da jornada (entrada, fila, revisão, reclassificação, check-in): `app/main.py` (seção AcolheAPS)
- Integração Maritaca AI (`S5-br-sp`), Gemini e Ollama (`qwen2.5:7b`): `app/llm.py`
- Avaliação de triagem (concordância, subtriagem, supertriagem): `eval/run_triagem.py`
- Telas AcolheAPS (entrada do paciente com escolha da UBS por link ou bairro, área da equipe, fila, revisão, teleconsulta, painel, guia): `web/acolhe/`
- NER de dados pessoais (fine-tune): `../ml/ner_pii/train_ner.py`
- Números de Goiânia (SIH, SIM, Vigitel; só agregados): `../trabalho/numeros/`
- Lacunas e confirmação de FATOS (doc. v2 §5.3): `app/triagem.py` (`lacunas`) e `POST /api/acolhe/{id}/fatos`
- Rascunho de orientações pós-teleconsulta (doc. v2 §5.4, §9.7): `app/orientacoes.py`, com ancoragem por trecho, bloqueio de número inventado, pendências, aprovação por versão, confirmação reforçada, envio idempotente, descarte da transcrição e aviso de acompanhamento presencial (CFM 2.314/2022); endpoints `/api/acolhe/{id}/orientacoes` e `/api/orientacoes/...`
- Link do paciente sem conta (token por atendimento, orientação enviada e check-in): `app/main.py` (`/api/paciente/...`)
- Sala de vídeo na teleconsulta e no link do paciente (nome sorteado pelo backend, sem gravação): `app/main.py` (`/api/acolhe/{id}/sala`), `web/acolhe/jitsi.js`, `infra/jitsi/` (scripts e config gerados com o Gemini e revisados pela equipe)
- Avaliação do rascunho: `eval/run_orientacoes.py`, com teleconsultas sintéticas em `../trabalho/teleconsultas_sinteticas.json`
- Serviço local do NER (só 127.0.0.1, não registra texto): `../ml/ner_pii/servico.py`, integrado em `app/pii.py` (NER com falha fechada `PII_EXIGIR_NER=1` e depois regex)
- Serviço local de ASR (só 127.0.0.1, áudio descartado em memória): `../ml/asr/servico.py`; avaliação com áudio sintético: `../ml/asr/sintetizar.ps1` e `../ml/asr/avaliar_asr.py`
- Conversa guiada de acolhimento, explicação de perguntas ("Não entendi") e tira-dúvidas ancorado nas orientações aprovadas: `app/conversa.py`
- Identificação mínima do episódio e ocultamento determinístico de nome, nascimento, celular e e-mail antes do LLM e da auditoria: `app/identificacao.py`
- Casos sintéticos: `../trabalho/casos_codex.json` (desenvolvimento) e `../trabalho/casos_teste_gemini.json` (teste). Os gabaritos foram PROPOSTOS por modelo (Codex). João Pedro Godoy, integrante de Medicina da equipe, revisou as regras e os casos em que sistema e gabarito discordaram (revisão clínica de 03/12, `../trabalho/entregas/REVISAO_CLINICA_GODOY.md`); os demais casos não tiveram revisão individual. Protótipo não validado clinicamente
- Sala de vídeo própria (WebRTC) com sala de espera, dois consentimentos, transcrição local e resumo da consulta: `app/videochamada.py`, `app/resumo_consulta.py`
- Persistência em SQLite e multi-UBS (isolamento por unidade): `app/persistencia.py`, `app/sessao.py`
- Painel da gestão (fila, adesão, custo de IA do mês, avaliação "Foi fácil?"): `app/painel.py`, `web/acolhe/painel.html`
- Medição de uso e teto mensal de IA, sem conteúdo: `app/uso_ia.py` (`ACOLHE_TETO_IA_MES`)
- Lembretes Web Push e e-mail de retorno: `app/lembretes.py`, `app/email_retorno.py`
- Exportação FHIR R4 e texto SOAP para o PEC: `app/fhir.py`, `app/pec.py`
- Diagnóstico de saúde dos serviços: `app/saude.py` (`GET /api/saude/detalhe`)
- Portão de troca de modelo: `eval/portao.py`
- Pilha online (Docker, Caddy, coturn): `infra/online/`
- Suíte Playwright: `web/acolhe/tests/e2e/`
- Acompanhamento longitudinal (medições de PA com gráfico, plano de cuidado derivado das orientações aprovadas, resumo longitudinal pré-consulta e acompanhamento por exceção): `app/longitudinal.py`, `web/acolhe/acompanhamento.html`, `web/acolhe/cuidado.html`
- Diagnóstico situacional do território (só agregados, supressão de células < 5, número inventado bloqueia, aprovação pela equipe da UBS): `app/diagnostico_territorio.py`, aba no `web/acolhe/painel.html`
- Registro de linhas de cuidado e sinalização "fora da linha" para a equipe: `app/linhas.py`, `app/fora_da_linha.py`
- Validação e cotas por IP nas rotas públicas: `app/entrada_publica.py`
- Verificador de remédio tolerante a erro de transcrição (variantes faladas e aproximação só no lado da fala): `app/orientacoes.py` (`_remedios_falados`)
- Identidade visual oficial (logo, símbolo, ícones PWA e manifest), criada pela equipe: `web/acolhe/marca/`, `web/acolhe/manifest.webmanifest`
- Resumo executivo de uma página: `../entrega/Resumo_Executivo_AcolheAPS.pdf` (fonte em `../entrega/resumo_executivo.html`)

## Fontes de dados
- Documentos públicos: CAB 37 (Hipertensão, MS 2013), CAB 28 vol. I (Acolhimento, MS 2013), Portaria SAS/MS 221/2008 (ICSAP), Diretriz Brasileira de Hipertensão (SBC; limiar de 180/120).
- Normas citadas no fluxo: Res. CFM 2.314/2022 (telemedicina; presencial a cada 180 dias no crônico), Res. Cofen 661/2021 e 696/2022 (classificação e telenfermagem), Lei 14.510/2022 (consentimento do teleatendimento), LGPD (Lei 13.709/2018), RDC Anvisa 657/2022 (software como dispositivo médico, para o piloto).
- Números do pitch: `../trabalho/entregas/PESQUISA_PITCH.md`, só fontes oficiais ou artigos, com link e selo [conferido]/[a conferir].
- Dados públicos agregados: SIH/SUS e SIM (DATASUS, Goiás), Vigitel 2023 (MS). Usados só em agregados para dimensionar o problema; nunca entram no produto nem em LLM.
- AnonyMED-BR (Venturus, parte sintética pública) para treinar e avaliar o NER.
- Casos de teste do produto: 100% sintéticos. Nenhum dado real de paciente.
