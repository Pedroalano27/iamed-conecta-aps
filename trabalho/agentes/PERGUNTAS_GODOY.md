
## 2026-12-04 00:12 — (orquestrador) texto novo de alerta no check-in "Piorei"
O Antigravity acrescentou em `cuidado.html` (`#checkin-alerta-192`), mostrado quando o paciente marca "Piorei":
"Se piorar muito ou tiver dor no peito, falta de ar, boca torta, fraqueza de um lado ou desmaio, ligue 192 agora."
e, perto dos botões: "Isso não chama o SAMU: em emergência, ligue 192."
Godoy: a lista de sinais está adequada? Falta algum (ex.: dor de cabeça súbita e muito forte, confusão)?

## 2026-12-04 02:00 — (orquestrador, a pedido do Pedro) PARA REVISÃO: queixa fora da hipertensão
Hoje qualquer pessoa que entra no AcolheAPS passa pelo fluxo de hipertensão (perguntas, regras e extração de HAS). Se alguém vier com outra queixa (diarreia, dor nas costas, gripe, ansiedade), o sistema classifica pelas regras de HAS.
- **Proposta para o Godoy avaliar:**
  - os alarmes universais continuam valendo para todos (dor no peito, falta de ar, boca torta, desmaio → 192);
  - se a queixa principal não for da linha de cuidado, o caso vai para a fila com o aviso **"Fora da linha de cuidado: equipe avalia"**, **sem classificação automática para baixo**. A prioridade mínima seria "no dia"?
- **Perguntas:**
  1. Faz sentido clinicamente?
  2. Qual prioridade mínima?
  3. Que texto o paciente deve ver?
- **Status:** o agente de escalabilidade pode deixar o código pronto atrás de uma chave **desligada** (`ACOLHE_FORA_DA_LINHA=0`). Só ligamos com o OK do Godoy.
