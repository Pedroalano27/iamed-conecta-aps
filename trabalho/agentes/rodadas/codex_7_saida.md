Rodada 7 concluída e registrada no [LOG_CODEX.md](<C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA MED/trabalho/agentes/LOG_CODEX.md:61>).

- A entrada aceita 60 requisições por minuto por IP. As duas rotas de conversa compartilham outra cota de 60. Acima da cota, o envio fica sem registro na fila, mas a orientação de ligar 192 e as perguntas fixas continuam disponíveis quando as regras locais detectam um alarme.
- A API passou a usar `Cache-Control: no-store` e recebeu cabeçalhos básicos de segurança.
- Quando o filtro de dados pessoais está indisponível, “Não entendi” mostra a pergunta original e o lembrete fixo, sem enviar a dúvida à IA.

**Testes verdes:** 176 no pytest, 5 contratos e 11 grupos de fluxos. Porter 8780 livre. A conferência visual, o áudio e o Jitsi reais ficam para validação manual.
