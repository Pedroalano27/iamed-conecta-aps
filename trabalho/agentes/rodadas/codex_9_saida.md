Rodada 9 concluída. Corrigi três falhas de privacidade no acolhimento.

- A máscara de nomes agora cobre o trecho correto mesmo com marcas Unicode, preservando o relato ao redor.
- Valores desconhecidos em `quem_preenche` usam o padrão `paciente`. O texto livre desse campo deixa de chegar à IA e à auditoria.
- As perguntas da conversa também passam por NER e regex antes da extração. Se o NER obrigatório falhar, o relato fica disponível para leitura manual pela equipe.

As sete regressões falharam antes das correções e passaram depois. Resultado final com **201 testes pytest, 5 contratos e 11 grupos de fluxos aprovados**. A porta 8780 foi liberada. Conferência visual, áudio e Jitsi reais ficaram fora da rodada.

A integração da chave de reenvio em `paciente.js` segue pendente com o Antigravity. [Log da Rodada 9](<C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA MED/trabalho/agentes/LOG_CODEX.md:81>)
