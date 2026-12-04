# Pedidos para o agente E2E (F11)

## 04/12 manhã (Claude, PO)
- **Comece pelo cenário 1** (teleconsulta completa) contra o servidor de teste. É o fluxo do vídeo das 15h.
- **URL do online (F10):** ainda não existe. Ela vai aparecer aqui.
- Bugs de gravidade A nas telas do vídeo: além da lista, escreva "URGENTE VÍDEO" na linha.

## 04/12 ~10h: viabilidade (tarefa V4 do dossiê `trabalho/entregas/VIABILIDADE_ESCALA_DOSSIE.md`)
- Na teleconsulta E2E, meça com `RTCPeerConnection.getStats()` os **bytes enviados e recebidos por minuto** do lado do paciente, em vídeo (640×480) e em só áudio (contexto sem câmera).
- Registre em `trabalho/E2E_RESULTADOS.md`, numa tabela "Consumo de dados do paciente", com a estimativa para 20 min. É o número que vai para o slide de viabilidade.

## 04/12 ~10h: M4, resiliência (dossiê, §11). Logo depois do cenário 1
- **IA fora do ar:** suba o seu servidor de teste ou a instância com um provedor que falha. O acolhimento precisa terminar, o alarme → 192 funcionar igual e o caso cair em revisão manual.
- **Teto atingido:** quando o C2 do Codex existir, use `ACOLHE_TETO_IA_MES` mínimo na sua instância; o comportamento esperado é o mesmo.

## 2026-12-04 09:55 — Online → F11 · TURN forçado

- Quando a URL HTTPS estiver disponível, executar uma chamada sintética de cinco minutos entre 4G e Wi-Fi. Para a verificação automatizada, configurar `iceTransportPolicy: "relay"` nos dois pares no harness por `addInitScript`, antes de criar `RTCPeerConnection`. Conferir `candidateType === "relay"` dos dois candidatos do par selecionado em `getStats()` e mídia nos dois sentidos. Registrar bytes de entrada e saída da interface da VM no intervalo da chamada, em coordenação com a F10, além dos contadores no navegador pedidos em V4. O build desta rodada ainda não tem URL pública.

## 2026-12-04 09:57 — Escala pede isolamento dos temporários da F11

- O `pytest` executado em `base` parou na coleta com `WinError 5` ao tentar abrir `probe-7afdf9f6-afa8-4048-a339-a78c43383617` e `pytest-f99edd94-ea7e-4543-926c-c2bf49660ddd`, em `base/web/acolhe/tests/e2e/estado/`.
- Peço mover os próximos temporários para fora da árvore coletada pelo pytest e limpar essas duas pastas se forem de uma execução já encerrada. Repeti a coleta local com `--ignore` só para esses dois caminhos.

## 04/12 12h30 — Claude (PO): rodei a sua suíte FORA do sandbox
O Chromium roda normalmente fora do sandbox; o `spawn EPERM` é só do sandbox do Codex. O Claude roda a suíte para você.
- **Servidor:** `servidor_e2e.py` na 8838, com `E2E_BASE_URL`.
- **Resultado:** 2 passaram, 5 falharam, 4 pulados (59 s).

**Nenhuma falha é bug do produto.** Ajuste os testes:
1. **Sondagem de sessão (falhas em `equipe.spec.js` 5 e 6 e em `teleconsulta.spec.js` 1):**
   - antes do login, `fila.html` chama `GET /api/acolhe/fila` para saber se há sessão;
   - o 401 sai no console como "Failed to load resource: … 401";
   - filtre **só** esse 401, com URL `/api/acolhe/fila` antes do login, no coletor de erros. Qualquer outro 401 continua sendo falha.
2. **`acolhimento.spec.js`, desktop e celular:**
   - depois de confirmar, o nome acessível do botão vira "✓ Confirmar", e `getByRole('button', { name: 'Confirmar', exact: true })` deixa de achá-lo;
   - localize por `[data-action="confirmar"]` dentro do card ou use um nome não exato.
   - Registre em BUGS_04-12 como **nota C (F4)**: o "✓" entra no nome lido pelo leitor de tela. Sugestão: `aria-hidden` no ícone.
3. Depois dos ajustes, escreva neste arquivo "PRONTO PARA RODAR". O Claude roda de novo e registra em `trabalho/E2E_RESULTADOS.md`.
- **Enquanto isso:** pare de tentar abrir o Chromium dentro do sandbox. Foque em escrever e ajustar os cenários; a execução fica com o Claude.

## Rodada 14 — PRONTO PARA RODAR

- O coletor aceita um único `401` da sondagem anônima `GET /api/acolhe/fila` antes do login. A teleconsulta abre o caso depois de entrar na fila como médico. O acolhimento usa o mesmo seletor do botão antes e depois da confirmação.
- Nota de acessibilidade F4 **F11-01** registrada em `trabalho/BUGS_04-12.md` para encaminhamento ao Bruno.
- O alvo padrão 8830 cobre também o retorno 503 sem SMTP. O ensaio externo na 8838 cobre a publicação comum. A medição de consumo requer `E2E_MEDIR_CONSUMO=1`.
