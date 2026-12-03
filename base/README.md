# IA Med: esqueleto base (preexistente, declarado)

Pipeline genérico: **texto → mascaramento de dados pessoais → extração por campos com evidência → verificador anti-alucinação → regras fixas → busca no protocolo com página → revisão humana → aprovação auditada.**

O problema específico entra **só por configuração** (`configs/*.yaml`), regras e documentos de referência.

## Rodar

```powershell
cd base
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
copy .env.example .env      # preencha ANTHROPIC_API_KEY e LLM_PROVIDER=anthropic
.venv\Scripts\python -m uvicorn app.main:app --reload --port 8765
```
Abra http://localhost:8765.

Testes (sem LLM): `.venv\Scripts\python -m pytest -q tests`

## Modos do LLM (`LLM_PROVIDER` no .env)
- `anthropic`: Claude ao vivo (padrão `claude-opus-5-5`). Grava cada resposta em `data/cache/`.
- `replay`: usa só as respostas gravadas (cache local e `data/demo_cache/`, versionado). Sem chave e sem internet. Regravar a demo: `tools/gravar_demo.py`.
- `mock`: sem LLM (testar tela e fluxo).

## Depois das 20h: adaptar ao desafio (cerca de 1h)
1. Copie `configs/exemplo.yaml` → `configs/desafio.yaml`. Defina `campos` (id, rótulo, descrição, obrigatório), `usuario` e `instrucoes`.
2. Coloque os PDFs oficiais (protocolos/manuais) em `data/corpus/` (ou outra pasta em `corpus_dir`).
3. O estudante de Medicina escreve as regras críticas em `configs/regras_desafio.yaml` (red flags por regex, com `exceto_se` para negações).
4. No `.env`: `TASK_CONFIG=configs/desafio.yaml`.
5. Casos: `python -m eval.gerar_casos 30 eval/casos.json` → **revisar o gabarito à mão** → `python -m eval.run_eval eval/casos.json` gera as métricas do slide.
6. Crie telas específicas do problema (carteira, fila, painel) em `web/` reaproveitando a tela de revisão.

## Estrutura
| Arquivo | Papel |
|---|---|
| `app/llm.py` | Claude com saída JSON por schema; fallback em recusa; record/replay |
| `app/extract.py` | Prompt por campo, evidência literal obrigatória, verificador (RapidFuzz) que **esvazia campo sem evidência** |
| `app/rag.py` | Índice BM25 de PDFs/TXT com arquivo + página |
| `app/rules.py` | Regras determinísticas em YAML (críticas não ficam com o LLM) |
| `app/pii.py` | Mascara CPF, CNS, telefone, e-mail, CEP, RG |
| `app/audit.py` | Log append-only com cadeia de hash |
| `app/main.py` | API do AcolheAPS (`/api/acolhe/...`, `/api/orientacoes/...`, `/api/login`, `/api/auditoria`); `/` abre o AcolheAPS |
| `app/sessao.py` | Login de demonstração da equipe: papel e usuário vêm da sessão, não do navegador |
| `eval/` | Métricas (acerto, omissão, **invenção**, bloqueios) e gerador de casos sintéticos |
| `docs/` | Declaração de componentes (item 12) e templates de pitch, resumo e vídeo |

## Limites conhecidos (dizer à banca se perguntarem)
- O verificador confere se a evidência **existe** no texto, não se a interpretação está correta. A revisão humana continua obrigatória.
- O mascaramento não detecta nomes próprios. Usar só dados sintéticos.
- BM25 não entende sinônimos. Se precisar, adicionar embeddings.
