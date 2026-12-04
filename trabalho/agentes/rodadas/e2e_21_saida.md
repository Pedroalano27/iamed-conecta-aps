Rodada 21 registrada no [LOG_E2E.md](<C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA MED/trabalho/agentes/LOG_E2E.md:46>). Acrescentei dois cenários:

- **Diagnóstico do território:** abertura pelo teclado, conferência da tabela C5, exibição de contagens pequenas como `<5` e ausência de dados individuais.
- **Isolamento do paciente:** dois links da mesma UBS acessam apenas seus próprios episódios, o check-in fica no caso certo e a fila exige sessão de equipe.

Passaram **379 testes Python, 5 contratos, 12 grupos de fluxos e 2 verificações diretas da API**. O Playwright listou 15 testes. O sandbox bloqueou o processo auxiliar com `spawn EPERM`, e a validação visual aguarda o laço externo na 8838. O servidor de teste da 8832 foi encerrado. Nenhum bug novo foi registrado.
