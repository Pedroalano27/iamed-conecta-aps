**Rodada 11 concluída.** O AcolheAPS agora aceita `LLM_PROVIDER=maritaca`. A integração valida o JSON, tenta mais uma vez quando a resposta é inválida e preserva o cache e o replay. O modelo padrão é `S5-br-sp`, com processamento no Brasil segundo a Maritaca. [Documentação oficial](https://docs.maritaca.ai/pt/modelos)

**Testes** — 227 passaram no pytest, 5/5 contratos e 11/11 grupos de interface. A porta 8780 foi liberada. O [smoke](<C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA MED/base/tools/smoke_maritaca.py>) passou com HTTP simulado. A validação com a API real segue pendente.

A configuração está no [Estado do MVP](<C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA MED/trabalho/ESTADO_MVP_2026-12-03.md:80>), e o [log da rodada](<C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA MED/trabalho/agentes/LOG_CODEX.md:101>) registra o C1 como próximo item, com sinalização WebRTC e configuração ICE.
