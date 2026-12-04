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
