# IA Med Challenge 2026 · Trilha 1 · Conecta APS

Acolhimento digital da pessoa adulta com hipertensão: **a IA organiza o relato, regras fixas classificam, o profissional decide.**
Nome do produto provisório (AcolheAPS); o repositório será renomeado quando a equipe decidir.

> Protótipo **não validado clinicamente**. Todos os casos são **sintéticos**. Nunca coloque dado real de paciente aqui.

Equipe: Pedro (IA/back), Bruno (UX/acessibilidade), Eduardo (negócio), João Pedro Godoy (Medicina).
Entrega: **05/12, 11h**. Congelamento do MVP: **05/12, 9h**.

## Rodar (Windows, PowerShell, na raiz do repo)

Uma vez:

```powershell
cd base; python -m venv .venv; .venv\Scripts\pip install -r requirements.txt; cd ..
```

Subir sem chave de API (respostas gravadas):

```powershell
powershell -ExecutionPolicy Bypass -File base\rodar_demo.ps1 -Replay
```

Abra `http://localhost:8765/static/acolhe/index.html` e clique em **Carregar demo**.
No modo replay funcionam os 3 casos do botão "Carregar demo" e a transcrição de demonstração da teleconsulta. As respostas ficam versionadas em `base/data/demo_cache/`. Para regravar depois de mudar prompts ou casos, suba o NER e rode `base\.venv\Scripts\python base\tools\gravar_demo.py` (precisa da chave). Textos novos digitados na hora não funcionam em replay.
Com chave Gemini: crie `base/.env` (veja `base/.env.example`) e rode sem `-Replay`. **Nunca commite o `.env`.**
`-Rede` libera o acesso para colegas na mesma rede Wi-Fi.

## Depois da teleconsulta: e-mail e link do paciente
- **Publicar no Meu atendimento** deixa a versão aprovada no link do paciente. O caso sai da fila ativa do médico e continua no **Acompanhamento**; um check-in "Piorei" reabre o caso.
- **Publicar e enviar link por e-mail** (opcional) manda ao e-mail informado no acolhimento um link pessoal novo, válido por 7 dias. A mensagem não leva texto clínico.
  - Configure em `base/.env`: `ACOLHE_PUBLIC_URL` (endereço HTTPS desta instância) e `ACOLHE_SMTP_HOST`, `ACOLHE_SMTP_PORT`, `ACOLHE_SMTP_SECURITY`, `ACOLHE_SMTP_FROM` e, se o servidor exigir, usuário e senha (veja `base/.env.example`).
  - Para teste local, `ACOLHE_SMTP_SECURITY=local` aceita SMTP sem TLS em `127.0.0.1`.
- **Gerar link para o paciente** (na sala aberta) cria um link novo do mesmo atendimento, para quem perdeu o link do acolhimento.
- Dependências do serviço de voz: `python -m pip install -r ml/asr/requirements.txt`.

## Testes

```powershell
cd base; .venv\Scripts\python -m pytest -q tests
.venv\Scripts\python.exe -B web\acolhe\tests\contratos.py
```

## Onde está cada coisa

| Pasta | Conteúdo |
| --- | --- |
| `base/app/` | Backend FastAPI: extração com evidência, triagem por regras, PII, orientações, auditoria |
| `base/web/acolhe/` | Telas (HTML/CSS/JS puros): paciente, fila, caso, teleconsulta, acompanhamento |
| `base/eval/` | Casos sintéticos e avaliação (holdout2: 90%, 0 emergências perdidas) |
| `ml/` | NER de dados pessoais (BERTimbau), ASR; modelos treinados não versionados |
| `pesquisa/` | Pesquisa do desafio, protocolos, documento de produto |
| `trabalho/entregas/` | Resumo executivo, pitch, RIPD, **revisão do Godoy**, **revisão de UX do Bruno** |

## Como trabalhar

1. `git pull` antes de começar.
2. Crie um branch: `ux/...`, `clinico/...`, `negocio/...`.
3. Commits pequenos; rode os testes.
4. Abra um Pull Request e marque o Pedro. Não mexa em `base/app/` nem nas travas de segurança sem combinar.
