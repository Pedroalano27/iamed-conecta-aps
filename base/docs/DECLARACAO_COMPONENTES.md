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
FastAPI, Uvicorn, Pydantic, PyYAML, pypdf, rank-bm25, RapidFuzz, pandas/pyarrow, google-genai (Gemini API, modelo em `LLM_MODEL`),
Ollama + Qwen2.5 (modelo aberto local, comparação), PyTorch, Hugging Face Transformers/Datasets, seqeval, faster-whisper/CTranslate2 (STT local, avaliação), jiwer (WER), Web Speech API do navegador (voz no MVP), System.Speech do Windows (voz sintética Microsoft Maria para gerar áudio de teste).
Fonte tipográfica Atkinson Hyperlegible Next (Braille Institute, licença SIL OFL 1.1; arquivos em `web/acolhe/fonts/`, obtidos do Fontsource).
Jitsi Meet via docker-jitsi-meet (8x8/Jitsi, licença Apache 2.0), hospedado localmente em Docker; baixado pelo script `infra/jitsi/subir_jitsi.ps1`, não versionado no repositório.
Modelos pré-treinados para o NER de dados pessoais: BERTimbau (neuralmind), BioBERTpt-clin (PUCPR), XLM-RoBERTa base (Meta).
Ferramentas de desenvolvimento assistido: Claude Code (orquestração, backend), Codex (casos sintéticos de desenvolvimento, telas),
Antigravity/Gemini (extração das regras dos protocolos com página, casos sintéticos de teste e holdout, teleconsultas sintéticas com gabarito).
Modelos de LLM usados: gemini-3.5-flash-lite (triagem), gemini-3.1-flash-lite (rascunho de orientações e medição de tokens), Qwen2.5 7B/3B via Ollama (comparação local).

## Desenvolvido DURANTE a competição (a partir de 02/12/2026, 20h)
- Tarefa AcolheAPS (campos com estado presente/negado/não informado/contraditório): `configs/acolhe_has.yaml`
- Regras de prioridade e local, com fonte por limiar: `configs/triagem_has.yaml`, `app/triagem.py` (o sistema só sobe a prioridade; baixar é humano, com justificativa)
- Linha de base sem IA para comparação: `app/extract_regex.py`
- Endpoints da jornada (entrada, fila, revisão, reclassificação, check-in): `app/main.py` (seção AcolheAPS)
- Integração Gemini e Ollama: `app/llm.py`
- Avaliação de triagem (concordância, subtriagem, supertriagem): `eval/run_triagem.py`
- Telas AcolheAPS: `web/acolhe/`
- NER de dados pessoais (fine-tune): `../ml/ner_pii/train_ner.py`
- Números de Goiânia (SIH, SIM, Vigitel; só agregados): `../trabalho/numeros/`
- Lacunas e confirmação de FATOS (doc. v2 §5.3): `app/triagem.py` (`lacunas`) e `POST /api/acolhe/{id}/fatos`
- Rascunho de orientações pós-teleconsulta (doc. v2 §5.4, §9.7): `app/orientacoes.py`, com ancoragem por trecho, bloqueio de número inventado, pendências, aprovação por versão, confirmação reforçada, envio idempotente e descarte da transcrição; endpoints `/api/acolhe/{id}/orientacoes` e `/api/orientacoes/...`
- Link do paciente sem conta (token por atendimento, orientação enviada e check-in): `app/main.py` (`/api/paciente/...`)
- Sala de vídeo na teleconsulta e no link do paciente (nome sorteado pelo backend, sem gravação): `app/main.py` (`/api/acolhe/{id}/sala`), `web/acolhe/jitsi.js`, `infra/jitsi/` (scripts e config gerados com o Gemini e revisados pela equipe)
- Avaliação do rascunho: `eval/run_orientacoes.py`, com teleconsultas sintéticas em `../trabalho/teleconsultas_sinteticas.json`
- Serviço local do NER (só 127.0.0.1, não registra texto): `../ml/ner_pii/servico.py`, integrado em `app/pii.py` (NER e depois regex)
- Avaliação de STT local com áudio sintético: `../ml/asr/sintetizar.ps1` e `../ml/asr/avaliar_asr.py`
- Casos sintéticos: `../trabalho/casos_codex.json` (desenvolvimento) e `../trabalho/casos_teste_gemini.json` (teste), gabaritos PROPOSTOS por modelo e revisados por: (integrante de Medicina, preencher)

## Fontes de dados
- Documentos públicos: CAB 37 (Hipertensão, MS 2013), CAB 28 vol. I (Acolhimento, MS 2013), Portaria SAS/MS 221/2008 (ICSAP).
- Dados públicos agregados: SIH/SUS e SIM (DATASUS, Goiás), Vigitel 2023 (MS). Usados só em agregados para dimensionar o problema; nunca entram no produto nem em LLM.
- AnonyMED-BR (Venturus, parte sintética pública) para treinar e avaliar o NER.
- Casos de teste do produto: 100% sintéticos. Nenhum dado real de paciente.
