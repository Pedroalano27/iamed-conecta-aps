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

## Pós-teleconsulta

- Para testar o e-mail de verdade, registre um endereço temporário no acolhimento, configure `ACOLHE_PUBLIC_URL` com o endereço HTTPS acessível ao paciente e preencha `ACOLHE_SMTP_HOST`, `ACOLHE_SMTP_PORT`, `ACOLHE_SMTP_FROM` e as credenciais do seu servidor SMTP, se exigidas. Use `ACOLHE_SMTP_SECURITY=starttls` na porta indicada pelo provedor ou `ssl` para TLS desde a conexão. Para uma caixa de entrada de teste local, `ACOLHE_SMTP_SECURITY=local` permite SMTP sem TLS em `127.0.0.1`. Um endereço local no link só é útil no mesmo dispositivo.
- Em **Teleconsulta**, abra a sala para um caso elegível e use **Gerar links da consulta**. Em uma chamada direta com áudio nos dois lados, a gravação começa depois que médico e paciente concordam. Ao encerrar a sala, o serviço de transcrição processa as duas trilhas. O médico pode revisar o resumo e as orientações separadamente.
- Instale as dependências de voz com `python -m pip install -r ml/asr/requirements.txt` no ambiente do serviço de voz. A partir da raiz do repositório, inicie `python ml/asr/servico.py --porta 8767`. `ASR_URL` permite usar outra porta local.
- Depois de revisar e aprovar, escolha **Publicar no Meu atendimento** ou **Publicar e enviar link por e-mail**. O e-mail leva um link pessoal de sete dias. A publicação conclui o atendimento na fila médica, e o caso continua acessível no **Acompanhamento**.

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
