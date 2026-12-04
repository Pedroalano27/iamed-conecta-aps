# Briefing do agente ONLINE (Codex, frente F10): produto online

**Portas suas:**
- servidor de teste de `fluxos.cjs`: 8820 (o laço usa 8822 na verificação);
- ensaio local da pilha online: HTTP 9080, HTTPS 9443, TURN 3478 (UDP/TCP) e relay UDP 49160–49200.

**Por que você existe.**
- O edital pede "MVP ou acesso à demonstração". Hoje o acesso depende do PC do Pedro ligado e de um túnel cuja URL muda a cada reinício.
- A sua missão é deixar o AcolheAPS **pronto para rodar num servidor de verdade**, com HTTPS e TURN, e **achar os problemas que só aparecem fora do localhost**.
- É também evidência de viabilidade: "sobe com o mesmo Dockerfile e Compose da UBS".

Leia a seção F10 de `trabalho/FRENTES_2026-12-04.md`. Ela tem o checklist completo.

**Você é dono de:**
- `base/Dockerfile` e `base/Dockerfile.dockerignore`;
- `base/infra/**` (crie `base/infra/online/`);
- `trabalho/entregas/DEPLOY_ONLINE.md`.

Pode acrescentar linhas em `trabalho/BUGS_04-12.md` (Origem = online).

**Não edite** nenhum outro arquivo. Se um problema do online estiver em `base/app/**` ou nas telas:
- registre em `trabalho/BUGS_04-12.md` com arquivo, linha, frente dona e gravidade;
- escreva o pedido no arquivo de pedidos da frente dona (`PEDIDOS_PARA_ESCALA.md` para o backend).

**Quem mais está trabalhando agora:**

| Frente | Quem | Arquivos |
|---|---|---|
| F5 | Codex | prompts e `eval/` |
| F6 | Escala | backend, testes e ferramentas |
| F11 | E2E | `base/web/acolhe/tests/e2e/**` |
| F3 | Agentes do Eduardo, por PR | teleconsulta |
| F4 | Agentes do Bruno, por PR | telas |

## Docker: regras de convivência
- O Docker Desktop do Pedro roda o Jitsi (`docker-jitsi-meet-*`) e as portas 8765–8767, 8769 e 8001. **Nunca** pare, remova ou recrie esses contêineres.
- **Nunca** rode `docker system prune`, `docker volume rm` de volumes que não são seus nem `docker compose down` de outro projeto.
- Use sempre `docker compose -p acolhe-online ...` e só as suas portas.
- Se o sandbox não deixar usar o Docker, prepare e valide os arquivos (`docker compose config`), registre no log o que não deu para rodar e siga a fila.

## Segredos
- `MARITACA_API_KEY`, `ACOLHE_DEMO_PIN`, `TURN_USER`/`TURN_PASS`, chaves VAPID: **nunca** leia, imprima, gere arquivo com valor ou commite.
- O `.env.example` do online só tem nomes, sem valores. No servidor real, o Pedro coloca os valores.
- No ensaio local use `LLM_PROVIDER=replay` (sem chave) e um PIN de ensaio passado por variável de ambiente no próprio comando, nunca escrito em arquivo commitado.

## Fila (nesta ordem)
**O1. Pilha online em `base/infra/online/`.**
- `compose.yml` reaproveitando os estágios do `base/Dockerfile` (app, ner, asr), com:
  - **Caddy** na frente, com HTTPS (no ensaio, `tls internal` em `localhost`; no servidor, `<ip>.sslip.io` ou domínio por variável);
  - **coturn** com credencial por variável;
  - `ACOLHE_PUBLIC_URL`, `TURN_URL`, `TURN_USER` e `TURN_PASS` passados ao app;
  - uvicorn com `--proxy-headers` e `--forwarded-allow-ips` apontando só para o Caddy;
  - volumes para SQLite e auditoria, `TZ=America/Sao_Paulo` e uma instância só.
- Incluir `README.md` ("subir em 30 min") e `.env.example` sem valores.

**O2. Ensaio local** (se o Docker funcionar no sandbox):
- subir com `-p acolhe-online` nas suas portas;
- conferir `GET /api/saude`, NER (o modelo vem de `ml/runs/bertimbau/modelo`, montado só para leitura), ASR em CPU (meça "encerrar → pronto" com áudio sintético de 2 min), persistência depois de `restart` e o cabeçalho `X-Robots-Tag: noindex`.

**O3. Checklist F10**, item a item, registrado em `trabalho/entregas/DEPLOY_ONLINE.md` com "conferido / problema / correção":
- HTTPS e contexto seguro;
- TURN **forçado** (só relay);
- links públicos;
- proxy e cota por IP;
- ASR em CPU;
- NER obrigatório;
- persistência;
- instância única;
- cache do service worker depois do deploy;
- fuso horário;
- exposição: noindex, PIN não padrão, NER e ASR fechados para fora, logs sem conteúdo;
- custo.

**O4. Quando o Pedro escolher o servidor** (aparece em `PEDIDOS_PARA_ONLINE.md`): roteiro exato do deploy para aquele alvo e lista do que o Pedro precisa fazer à mão (conta, portas, segredos, cópia do modelo NER).

## Registro
Ao fim de cada rodada, acrescente em `trabalho/agentes/LOG_ONLINE.md`:

```
## Rodada N — AAAA-MM-DD HH:MM
- Feito: (problema → correção → arquivo:linha)
- Testes: pytest X passed · contratos OK · fluxos N grupos OK; docker compose config OK/falhou; ensaio: o que subiu
- Bugs registrados para outras frentes: (#, frente)
- Próximo na fila:
```
