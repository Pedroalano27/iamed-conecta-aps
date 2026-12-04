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

## Bibliotecas e serviços de terceiros
FastAPI, Uvicorn, Pydantic, PyYAML, pypdf, rank-bm25, RapidFuzz, httpx, cryptography, pandas/pyarrow,
**Maritaca AI** (API Sabiá, modelo principal **`S5-br-sp`**, com inferência e logs do modelo `br-sp` no Brasil, sem uso de dados da API para treino),
google-genai (Gemini API, modelo em `LLM_MODEL`, avaliação comparativa),
**Ollama + `qwen2.5:7b`** (modelo aberto local, plano B sem envio externo de dados),
PyTorch, Hugging Face Transformers/Datasets, seqeval, **faster-whisper / CTranslate2** (ASR local `large-v3-turbo` em CPU/GPU, áudio apenas em memória), jiwer (WER), Web Speech API do navegador (voz no MVP), System.Speech do Windows (voz sintética Microsoft Maria para gerar áudio de teste).
Fonte tipográfica Atkinson Hyperlegible Next (Braille Institute, licença SIL OFL 1.1; arquivos em `web/acolhe/fonts/`, obtidos do Fontsource).
**WebRTC 1:1** (sala de vídeo nativa ponto a ponto, sem gravação, com sinalização no servidor) e **Jitsi Meet** via `docker-jitsi-meet` (8x8/Jitsi, licença Apache 2.0, alternativa hospedada localmente em Docker pelo script `infra/jitsi/subir_jitsi.ps1`, não versionado).
Modelos pré-treinados para o **NER de dados pessoais**: **BERTimbau** (neuralmind — modelo em produção no serviço local), BioBERTpt-clin (PUCPR) e XLM-RoBERTa base (Meta, avaliação comparativa).
Ferramentas de desenvolvimento assistido: Claude Code (orquestração, revisão PO, backend), Codex (casos sintéticos de desenvolvimento, telas, escalabilidade, E2E),
Antigravity/Gemini (extração das regras dos protocolos com página, casos sintéticos de teste e holdout, teleconsultas sintéticas com gabarito, auditoria LGPD/IA).
Modelos de LLM usados: **Maritaca `S5-br-sp`** (principal em produção/demo), **`qwen2.5:7b` via Ollama** (plano B 100% local), `gemini-3.5-flash-lite` e `gemini-3.1-flash-lite` (comparação e medição de tokens).

## Desenvolvido DURANTE a competição (a partir de 02/12/2026, 20h)
- Tarefa AcolheAPS (campos com estado presente/negado/não informado/contraditório): `configs/acolhe_has.yaml`
- Regras de prioridade e local, com fonte por limiar: `configs/triagem_has.yaml`, `app/triagem.py` (o sistema só sobe a prioridade; baixar é humano, com justificativa)
- Linha de base sem IA para comparação: `app/extract_regex.py`
- Endpoints da jornada (entrada, fila, revisão, reclassificação, check-in): `app/main.py` (seção AcolheAPS)
- Integração Maritaca AI (`S5-br-sp`), Gemini e Ollama (`qwen2.5:7b`) + contabilidade/teto mensal de custo (`app/uso_ia.py`): `app/llm.py`
- Conversa guiada de acolhimento, explicação de perguntas ("Não entendi") e tira-dúvidas ancorado nas orientações aprovadas: `app/conversa.py`
- Identificação mínima do episódio e ocultamento determinístico de nome, nascimento, celular e e-mail antes do LLM/auditoria: `app/identificacao.py`
- Persistência em SQLite (`app/persistencia.py`), sessões multi-UBS com limite de tentativas de PIN (`app/sessao.py`) e painel de indicadores (`app/painel.py`)
- Videochamada WebRTC 1:1 com sala de espera, dupla concordância, captura em duas trilhas e pipeline pós-consulta: `app/videochamada.py`, `web/acolhe/videochamada.js` (e alternativa Jitsi em `web/acolhe/jitsi.js`)
- Resumo clínico da teleconsulta exclusivo para o médico (ancorado por trecho): `app/resumo_consulta.py`
- Exportação SOAP para registro manual no e-SUS PEC (`app/pec.py`) e HL7 FHIR R4 (`app/fhir.py`)
- Lembretes de check-in via Web Push/VAPID sem conteúdo clínico (`app/lembretes.py`) e envio de links por SMTP sem texto clínico (`app/email_retorno.py`)
- Serviço local do NER BERTimbau (só 127.0.0.1, não registra texto): `../ml/ner_pii/servico.py`, integrado em `app/pii.py` (NER com falha fechada `PII_EXIGIR_NER=1` + regex)
- Serviço local de ASR (`faster-whisper`: `large-v3-turbo` com GPU, `small` em CPU; só 127.0.0.1, áudio descartado em memória): `../ml/asr/servico.py`; avaliação com áudio sintético em `../ml/asr/sintetizar.ps1` e `../ml/asr/avaliar_asr.py`
- Lacunas e confirmação de FATOS (doc. v2 §5.3): `app/triagem.py` (`lacunas`) e `POST /api/acolhe/{id}/fatos`
- Rascunho de orientações pós-teleconsulta (doc. v2 §5.4, §9.7): `app/orientacoes.py`, com ancoragem por trecho, bloqueio de número inventado, pendências, aprovação por versão, confirmação reforçada, envio idempotente, descarte da transcrição e aviso de acompanhamento presencial (CFM 2.314/2022); endpoints `/api/acolhe/{id}/orientacoes` e `/api/orientacoes/...`
- Link do paciente sem conta (token por atendimento, orientação publicada e check-in): `app/main.py` (`/api/paciente/...`)
- Telas AcolheAPS (entrada do paciente com escolha da UBS, área da equipe, fila, revisão, teleconsulta, painel, guia): `web/acolhe/`
- Avaliação de triagem (concordância, subtriagem, supertriagem): `eval/run_triagem.py`; avaliação do rascunho de orientações: `eval/run_orientacoes.py`, com teleconsultas sintéticas em `../trabalho/teleconsultas_sinteticas.json`
- Testes automatizados: `tests/` (pytest), `web/acolhe/tests/` (contratos e fluxos) e `web/acolhe/tests/e2e/` (Playwright com auditoria axe)
- NER de dados pessoais (fine-tune): `../ml/ner_pii/train_ner.py`
- Números de Goiânia (SIH, SIM, Vigitel; só agregados): `../trabalho/numeros/`
- Casos sintéticos: `../trabalho/casos_codex.json` (desenvolvimento), `../trabalho/casos_teste_gemini.json` (teste) e holdouts sintéticos. Gabaritos PROPOSTOS por modelo; regras e decisões clínicas revisadas por João Pedro de Godoy Pitaluga (Medicina, UFG). Protótipo não validado clinicamente.

## Fontes de dados
- Documentos públicos: CAB 37 (Hipertensão, MS 2013), CAB 28 vol. I (Acolhimento, MS 2013), Portaria SAS/MS 221/2008 (ICSAP).
- Dados públicos agregados: SIH/SUS e SIM (DATASUS, Goiás), Vigitel 2023 (MS). Usados só em agregados para dimensionar o problema; nunca entram no produto nem em LLM.
- AnonyMED-BR (Venturus, parte sintética pública) para treinar e avaliar o NER.
- Casos de teste do produto: 100% sintéticos. Nenhum dado real de paciente.
