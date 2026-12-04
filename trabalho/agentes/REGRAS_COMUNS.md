# Regras comuns: Codex e Antigravity trabalhando no AcolheAPS (a partir de 03/12, noite)

Vocês dois trabalham **ao mesmo tempo, na mesma pasta**, em rodadas contínuas até o congelamento do MVP (sábado 05/12, 9h). O Claude Code (orquestrador) confere o que vocês fazem. O Pedro (dono do projeto) decide o que entra.

**Antes de tudo, leiam:**
- `trabalho/ESTADO_MVP_2026-12-03.md`: o estado atual do produto, que vale como contrato;
- o seu briefing (`BRIEF_CODEX.md` ou `BRIEF_ANTIGRAVITY.md`).

## Objetivo do produto (não muda)
- O AcolheAPS faz o acolhimento digital de adultos hipertensos na APS do SUS e concorre no 1º IA Med Challenge 2026, Trilha 1.
- A banca quer uma aplicação **funcional de ponta a ponta**: dados podem ser fictícios, funcionalidades não.
- Ele tem que ser usável por **qualquer pessoa**: idosos, baixa escolaridade, baixa visão, leitor de tela, celular simples, familiar ou ACS ajudando.

## Proibido (vale para os dois, sem exceção)
**Segredos e git**
1. Ler, imprimir ou editar `base/.env`, `docker-jitsi-meet/.env` ou qualquer chave. Não rodem `env`/`printenv` nem nada que mostre valores de variáveis.
2. Usar git que mude o histórico ou a árvore: `commit`, `push`, `reset`, `checkout`, `restore`, `stash`, `clean`, `rebase`, `merge`. Só `git status` e `git diff` são permitidos.

**Dados**
3. Apagar `base/data/cache/`, `base/data/audit.jsonl`, `base/data/demo_cache/` ou qualquer coisa em `trabalho/` que não seja seu.
4. Usar dado real de paciente. Só dados inventados.
5. Chamar LLM de verdade (Gemini, Claude etc.). Nos testes, usem `LLM_PROVIDER=mock`, monkeypatch ou o servidor de teste (`base/web/acolhe/tests/servidor.py`), que tem IA falsa. **Exceções:** o Codex pode rodar `base/tools/smoke_maritaca.py` e as avaliações de prompt com a **Maritaca**, até R$ 150 na noite (ver `BRIEF_CODEX.md`). O Antigravity continua sem IA real. O agente **E2E** (F11) pode usar a Maritaca só através da **própria instância do app na porta 8835**, no máximo 1 rodada por hora e R$ 5 no dia. O agente **Online** (F10) não usa IA real (`LLM_PROVIDER=replay`).

**Regras clínicas** (só o João Pedro/Godoy, de Medicina, muda)
6. Não mexam em nenhum destes:
   - `base/configs/triagem_has.yaml` e `base/configs/acolhe_has.yaml`;
   - limiares, prioridades e destinos em `base/app/triagem.py`;
   - frases de emergência e de segurança.
   
   Pode consertar um erro de programação que não mude o resultado clínico. Dúvida clínica vai para `trabalho/agentes/PERGUNTAS_GODOY.md`.
7. Não enfraqueçam nenhuma garantia de segurança da seção 5 e da seção 6 do `ESTADO_MVP`:
   - alarme → 192 sem IA;
   - só sobe prioridade;
   - humano baixa com justificativa;
   - evidência literal;
   - aprovação por versão e hash;
   - sala de vídeo só se elegível;
   - mascaramento antes do LLM;
   - filtros da conversa.

**Servidores e o produto**
8. Não parem nem reiniciem os serviços nas portas 8765, 8766, 8767, 8769 e 8001; o Pedro está testando neles (a 8765 está publicada por um túnel HTTPS para a demo). Cada um tem sua porta de teste (veja o briefing). **Exceção:** podem *chamar* o ASR (8767) e o NER (8766) para testar a transcrição e o mascaramento, sem pará-los.
9. Não removam funcionalidades. Não prometam na tela nada que o app não faça: item 26 do edital, nada de "enviamos SMS", "o SAMU foi chamado", "consulta marcada".
10. Nada de reescrita grande. Mudanças pequenas e verificáveis, uma de cada vez.

## Atualização 04/12 manhã: novos donos
O Antigravity e a Usabilidade estão desligados (limite do agy).
- **Bloco do Antigravity (teleconsulta):** passa para a **frente F3** (agentes do Eduardo).
- **Bloco da Usabilidade (telas, `app.js`, `styles.css`):** passa para a **frente F4** (agentes do Bruno).
- Codex (F5) e Escala (F6) mantêm os seus. Exceções:
  - `base/Dockerfile` e `base/infra/**` passam para a **F10** (produto online);
  - `base/web/acolhe/tests/e2e/**` é da **F11** (E2E contínuo).
Ver `trabalho/FRENTES_2026-12-04.md`.

## Divisão de arquivos (desde 04/12 02:00, com QUATRO agentes; para não pisar um no outro)
| Quem | É dono de (pode editar) |
|---|---|
| **Codex (prompts)** | `base/app/conversa.py`, `orientacoes.py`, `llm.py`, `extract.py`; `base/eval/**`; `base/configs/propostas/**`; `base/tools/smoke_maritaca.py`; os testes desses arquivos (`test_conversa*`, `test_orientacoes*`, `test_llm*`, `test_extract*`, `test_pipeline*`) |
| **Antigravity (teleconsulta)** | `teleconsulta.html/js`, `cuidado.html/js`, `videochamada.js`, `jitsi.js`, o bloco `/* === teleconsulta e videochamada === */` no fim de `styles.css`; `base/app/videochamada.py`, `base/app/resumo_consulta.py` e os testes deles; em `main.py`, só o `include_router` e o campo `consulta` do episódio |
| **Escala (Codex, 2ª instância)** | o resto de `base/app/**` (`main.py`, `triagem.py` sem regra clínica, persistência etc.), o resto de `base/tests/**`, `base/web/acolhe/tests/**` (`fluxos.cjs`, `contratos.py`, `servidor.py`), `base/tools/**`, `base/infra/**`, `base/docs/**`, Docker, `trabalho/entregas/ESCALABILIDADE.md` |
| **Usabilidade (Antigravity, 2ª instância)** | `index.html`, `paciente.html/js`, `fila.html`, `caso.html`, `acompanhamento.html`, `painel.html/js`, `app.js`, `styles.css` (menos o bloco da teleconsulta) |

- Cada um recebe pedidos em `PEDIDOS_PARA_<AGENTE>.md` (`CODEX`, `ANTIGRAVITY`, `ESCALA`, `USABILIDADE`). Ajustes em `fluxos.cjs`/`contratos.py` são pedidos ao **Escala**.
- Arquivo compartilhado (`styles.css`, `main.py`): edição pequena e localizada, relendo o arquivo logo antes.
- Precisa de mudança no arquivo do outro? Escreva o pedido em `trabalho/agentes/PEDIDOS_PARA_CODEX.md` ou `trabalho/agentes/PEDIDOS_PARA_ANTIGRAVITY.md` (data, o quê, por quê, onde) e siga com outra coisa. No começo de cada rodada, leia os pedidos para você e atenda primeiro.
- **IDs de elemento, `data-*` e nomes de função** usados pelo JS ou pelos testes (`fluxos.cjs`, `contratos.py`) **não podem ser renomeados nem removidos**. Podem ser acrescentados.
  - Se o Antigravity precisar mudar um, faz o pedido ao Codex, que ajusta o teste.
  - Se o Codex precisar mudar um HTML, faz o pedido ao Antigravity.

## Toda rodada termina com os testes verdes
Rodem os testes na pasta `base`:

```bash
.venv/Scripts/python.exe -m pytest -q
.venv/Scripts/python.exe -B web/acolhe/tests/contratos.py
.venv/Scripts/python.exe -B web/acolhe/tests/servidor.py <SUA_PORTA> &   # depois:
ACOLHE_TEST_SERVER=http://127.0.0.1:<SUA_PORTA> node web/acolhe/tests/fluxos.cjs
```

**No PowerShell** (o Codex usa PowerShell), o mesmo fica assim, na pasta `base`:

```powershell
& ".venv/Scripts/python.exe" -m pytest -q -p no:cacheprovider
& ".venv/Scripts/python.exe" -B web/acolhe/tests/contratos.py
$s = Start-Process -PassThru -WindowStyle Hidden ".venv/Scripts/python.exe" "-B web/acolhe/tests/servidor.py <SUA_PORTA>"; Start-Sleep 7
$env:ACOLHE_TEST_SERVER = "http://127.0.0.1:<SUA_PORTA>"; node web/acolhe/tests/fluxos.cjs; Stop-Process -Id $s.Id
```

- Encerre o servidor de teste no fim.
- Se não conseguir deixar verde, **desfaça a sua mudança** e registre o motivo no log.
- Como o outro agente pode estar editando ao mesmo tempo, uma falha em arquivo do outro vai para o log e para os pedidos dele. Não "conserte" o arquivo dele.

## Registro (obrigatório, em português)
Ao fim de cada rodada, acrescente ao seu log (`trabalho/agentes/LOG_CODEX.md` ou `trabalho/agentes/LOG_ANTIGRAVITY.md`):

```
## Rodada N — AAAA-MM-DD HH:MM
- Feito: (cada mudança: problema → correção → arquivo:linha)
- Testes: pytest X passed · contratos OK · fluxos N grupos OK (ou o que falhou)
- Pedidos feitos ao outro / perguntas ao Godoy:
- Próximo na fila:
```

Não apaguem entradas antigas. Sejam honestos: o que não testaram, digam que não testaram.

## 04/12 11h50 — porta 8790 reservada (versão de testes de terceiros)
- A porta **8790** e a pasta `C:/Users/pedro/acolhe_online` (worktree congelada em 8ae9815) são a versão online que o Godoy e outros médicos estão testando, publicada por túnel Cloudflare.
- **Nenhum agente** usa a 8790 como alvo de escrita, para esse serviço ou mexe nessa pasta. O E2E pode **ler** `GET /api/saude` dela.
