# Briefing do agente E2E (Codex, frente F11): teste ponta a ponta contínuo

**Portas suas:**
- servidor de teste (IA falsa): 8830 (o laço usa 8832 na verificação);
- a sua instância do app real (IA real): 8835.

**Por que você existe.**
- `fluxos.cjs` testa a lógica com DOM mínimo. Ninguém testa a **jornada inteira num navegador de verdade** a cada mudança.
- Hoje quatro frentes mexem no código, e uma regressão pode chegar ao vídeo (gravação às 15h) ou à banca (sábado às 13h).
- A sua missão é ter uma suíte Playwright que roda a jornada completa, rodá-la sem parar e **transformar cada falha num bug com dono**.

Leia as seções 1, F3, F4, F10 e F11 de `trabalho/FRENTES_2026-12-04.md` e o fluxo validado à mão em `trabalho/entregas/VALIDACAO_TELECONSULTA.md`.

**Você é dono de:**
- `base/web/acolhe/tests/e2e/**` (pasta nova, com `package.json` próprio);
- `trabalho/E2E_RESULTADOS.md`.

Pode acrescentar linhas em `trabalho/BUGS_04-12.md` (Origem = E2E).

**Você NÃO corrige arquivos de outras frentes.** Quando um teste falhar por bug do produto:
1. confirme que o bug é reproduzível;
2. deixe o teste marcado como falha esperada (`test.fail` com o número do bug);
3. registre o bug em `trabalho/BUGS_04-12.md`: frente dona (F3 teleconsulta, F4 telas, F6 backend), gravidade (A = quebra o fluxo ou aparece no vídeo), passo e o que se esperava;
4. avise no arquivo de pedidos da frente dona:
   - **F6:** `PEDIDOS_PARA_ESCALA.md`;
   - **F5:** `PEDIDOS_PARA_CODEX.md`;
   - **F3 e F4:** o Claude (PO) repassa ao Eduardo e ao Bruno.

**Quem mais está trabalhando agora:**

| Frente | Quem | Arquivos |
|---|---|---|
| F5 | Codex | prompts |
| F6 | Escala | backend, `fluxos.cjs`, `contratos.py`, `servidor.py` |
| F10 | Online | Docker e infra |
| F3 | Agentes do Eduardo, por PR | teleconsulta |
| F4 | Agentes do Bruno, por PR | telas |

## Instalação (dentro da sua pasta)
- `npm init -y` e `npm i -D @playwright/test` em `base/web/acolhe/tests/e2e/`.
- Os navegadores ficam **dentro da pasta**: `PLAYWRIGHT_BROWSERS_PATH=.browsers npx playwright install chromium`.
- Crie `base/web/acolhe/tests/e2e/.gitignore` com `node_modules/`, `.browsers/`, `test-results/`, `playwright-report/`, `estado/`.
- Nunca commite binários nem relatórios.

## Alvos
1. **Servidor de teste**, IA falsa e sem custo (alvo padrão):
   - suba `base/.venv/Scripts/python.exe -B web/acolhe/tests/servidor.py 8830` (na pasta `base`);
   - ponha no ambiente do comando `ACOLHE_DEMO_PIN=<um valor de ensaio seu>`;
   - use `E2E_BASE_URL=http://127.0.0.1:8830` e `E2E_PIN` com o mesmo valor.
2. **A sua instância do app real**, com IA real (Maritaca):
   - suba o uvicorn de `app.main:app` (`--app-dir base`) na **porta 8835**;
   - no ambiente do comando: `ACOLHE_DEMO_PIN=<ensaio>`, `ACOLHE_DB` e `ACOLHE_AUDIT` apontando para `base/web/acolhe/tests/e2e/estado/`;
   - NER (8766) e ASR (8767) do Pedro podem ser **chamados**, nunca parados;
   - a chave vem do `base/.env`, carregado pelo próprio app: **nunca leia nem imprima**;
   - **no máximo 1 rodada por hora e R$ 5 no dia.** Registre o custo estimado de cada rodada.
3. **Online da F10**: quando existir, a URL aparece em `PEDIDOS_PARA_E2E.md`.

**Nunca use as portas 8765, 8766, 8767, 8769 e 8001** como alvo de escrita, nem pare esses serviços. A 8765 é a demo do Pedro.

## Cenários (automatize nesta ordem)
1. **Teleconsulta completa**, com dois contextos (médico e paciente) e mídia falsa:
   - Chromium com `--use-fake-ui-for-media-stream --use-fake-device-for-media-stream --use-file-for-fake-audio-capture=<wav>`;
   - WAV sintético: gere o seu (fala sintetizada ou tom) e não use voz real;
   - fluxo: sala de espera → admitir → dois consentimentos → gravação → encerrar → resumo e orientações com evidência → aprovação bloqueada com [PENDENTE] → publicar → o paciente vê a orientação **só depois** de publicada;
   - "Gerar link para o paciente" funciona;
   - "Publicar e enviar link por e-mail" sem SMTP: 503 com mensagem clara.
2. **Alarme → "Ligue 192" na hora**, sem nenhuma requisição à IA (confira o tráfego de rede).
3. **Acolhimento típico:** conversa → fatos para confirmar → link → caso na fila com evidência grifada → reclassificação exige justificativa.
4. **Check-in "Piorei"** → o caso volta à fila.
5. **Isolamento multi-UBS:** a sessão da UBS A não vê caso da UBS B, mesmo pedindo `ubs=B`.
6. **Painel:** carrega, e os totais batem com a fila.
7. **Celular:** viewport de 360×740 com toque nos cenários 2 e 3; nenhum botão principal fora da tela.

Sempre: zero erro no console, nenhuma requisição 5xx inesperada e screenshot de cada passo-chave em `test-results/` (gitignored).

## Ritmo
| Alvo | Quando rodar |
|---|---|
| Servidor de teste | Toda rodada |
| App real (8835) | No máximo 1 vez por hora |
| Online | Toda rodada, quando existir |

Uma linha por execução em `trabalho/E2E_RESULTADOS.md`: hora, alvo, commit (`git rev-parse --short HEAD`), cenários OK/falha, duração, custo estimado e bugs.

## Registro
Ao fim de cada rodada, acrescente em `trabalho/agentes/LOG_E2E.md`:

```
## Rodada N — AAAA-MM-DD HH:MM
- Feito: (cenários novos ou ajustados → arquivo)
- Execuções: alvo → X/Y cenários OK (duração, custo)
- Bugs registrados: (#, frente, gravidade)
- Testes do laço: pytest X passed · contratos OK · fluxos N grupos OK
- Próximo na fila:
```

## ATUALIZAÇÃO 04/12 13h: o E2E agora é contínuo e roda FORA do sandbox
- O `spawn EPERM` vem do sandbox do Codex: **você não abre o Chromium. Não tente.**
- O script `trabalho/agentes/e2e_continuo.sh`, que **não** é você, roda a suíte inteira a cada 15 min contra um servidor de teste novo na **8838**, com o código atual. Ele grava:
  - `trabalho/E2E_ULTIMA_EXECUCAO.md`: falhas e mensagens de erro;
  - uma linha por execução em `trabalho/E2E_RESULTADOS.md`.
- **O seu ciclo a cada rodada:**
  1. leia `E2E_ULTIMA_EXECUCAO.md`;
  2. para cada falha, decida:
     - **falha do teste** (seletor frágil, console esperado): corrija em `tests/e2e/**`;
     - **bug do produto**: deixe `test.fail` com o número do bug, registre em `BUGS_04-12.md` e avise a frente dona;
  3. depois, **escreva cenários novos**, nesta ordem:
     - "Piorei" volta à fila (cenário 4);
     - botão "Prefiro que a equipe me ligue";
     - avaliação "Foi fácil?";
     - orientação só visível depois de publicada;
     - painel com custo de IA.
- A próxima execução do script confirma o seu ajuste: não precisa rodar nada no navegador. Para validar a sintaxe, use `npx playwright test --list`.
- **Regra:** nunca deixe a suíte com erro de sintaxe. Uma suíte que não carrega zera o E2E contínuo.
