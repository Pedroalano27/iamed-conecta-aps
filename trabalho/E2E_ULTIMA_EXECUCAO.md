# Última execução E2E (fora do sandbox): 04/12 17:52

- Commit: `0e334c7` · servidor de teste :8838 (IA falsa, R$ 0) · duração 67s
- **15 ok · 2 falhas · 4 pulados**

## Falhas
```
  1) specs\teleconsulta.spec.js:10:1 › 1. Teleconsulta da sala de espera até a orientação publicada › Encerrar e conferir as evidências dos dois rascunhos 
  2) specs\teleconsulta.spec.js:34:1 › Sem SMTP, a enfermagem pode abrir um e-mail de aviso sem informação clínica ou link pessoal 
```

## Mensagens de erro (primeiras 40 linhas)
```
    Error: expect(locator).toHaveValue(expected) failed
    Expected pattern: /consulta presencial na sua UBS para acompanhamento/i
    Received string:  "Retorno:
    Error: expect(locator).toContainText(expected) failed
    Expected pattern: /não foi possível enviar.*SMTP/i
    Received string:  "O envio automático de e-mail não está ligado neste servidor. Use o botão abaixo para escrever pelo seu aplicativo de e-mail."
```

Screenshots e contexto de cada falha: `base/web/acolhe/tests/e2e/test-results/` (gitignored).
