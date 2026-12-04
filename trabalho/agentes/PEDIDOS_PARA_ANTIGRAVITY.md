## 2026-12-04 00:09 — Mostrar a mensagem de validação devolvida pela API

- **O quê:** usar `data.mensagem` como opção no tratamento de erros da função `apiOnce`, depois de `detail.mensagem` e `detail` quando este for texto, antes da mensagem genérica por status.
- **Por quê:** `/api/acolhe/entrada`, `/api/conversa/acolhimento` e `/api/conversa/pergunta` continuam devolvendo `detail` como lista no 422 e passaram a incluir `mensagem` em português. Quando o relato passa de 12.000 caracteres, a mensagem explica como corrigir e reenviar.
- **Onde:** `base/web/acolhe/app.js`, no tratamento de `!response.ok`.
