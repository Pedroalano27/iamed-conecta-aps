Concluída a **Rodada 1** do agente **Usabilidade** (foco em celular 375px no fluxo do paciente: `#passo-identificacao`, "Não entendi" e conversa guiada).

### Melhorias aplicadas
1. **Erros inline acessíveis em `#passo-identificacao`** ([paciente.html](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/paciente.html#L60-L103), [paciente.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/paciente.js#L451-L604), [styles.css](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/styles.css#L339-L346)):
   - Acrescentados elementos de erro ao lado de cada campo/grupo (`#ident-quem-erro`, `#ident-nome-erro`, `#ident-nascimento-erro`, `#ident-sexo-erro`, `#ident-celular-erro`, `#ident-email-erro`, `#ident-canal-erro` com `data-inline-feedback data-field-error`) vinculados por `aria-describedby`, com marcação/limpeza de `aria-invalid` (incluindo grupos de rádio) e `scrollIntoView({ block: "center" })` no campo focado, preservando `#ident-erro`.
2. **Digitação assistida da data de nascimento e orientações para celular** ([paciente.html](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/paciente.html#L72-L86), [paciente.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/paciente.js#L467-L573)):
   - Formatação progressiva `dd/mm/aaaa` em `formatarNascimento()` no `input`/`blur` de `#ident-nascimento` (sem travar Backspace, sem mover o cursor em edições no meio e preservando formatos `5/3/1958`, `14/3/1958` e `1958-08-14`), distinção entre data incompleta e data inexistente, e dicas objetivas em `#ident-nascimento-dica` e `#ident-contato-dica`.
3. **Conversa guiada e "Não entendi" em 375px + WCAG 2.2 AA** ([paciente.html](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/paciente.html#L131-L163), [paciente.js](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/paciente.js#L633-L824), [styles.css](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/base/web/acolhe/styles.css#L429-L450)):
   - Validação de envio vazio com foco e `aria-invalid` em `#ajuda-form` (`#ajuda-duvida-erro`) e `#conversa-form`/`Enter` (`submeterFala()`), preservação da dúvida escrita em erro de rede, toggle disclosure em `#nao-entendi`, `aria-busy` + `"Enviando…"` em `#ajuda-enviar` e `#conversa-enviar`, rótulo visível `#conversa-texto-rotulo` + adaptação ao modo assistido nos rótulos da etapa de relato, ocultação de `#conversa-escrever` durante `#conversa-confirmar`, checagem de suporte a áudio em `.chat-ouvir`, `.chip-button` legível em múltiplas linhas e `.voice-controls`/`.voice-actions`.

### Verificação
- `pytest`: **243 passed** (linha de base: 237 passed).
- `contratos.py`: **5/5 OK**.
- `fluxos.cjs` (porta 8810, servidor encerrado): **11 grupos OK**.
- `node --check base/web/acolhe/paciente.js` e verificação focada em DOM mínimo (`3/3` grupos): **OK**.
- A conferir visualmente em navegador real (375px / zoom 200% / leitor de tela): layout de `[data-field-error]`, teclado virtual em `#ident-nascimento`, `.chip-button` em múltiplas linhas e `.voice-controls`.

Registro completo salvo em [LOG_USABILIDADE.md](file:///C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA%20MED/trabalho/agentes/LOG_USABILIDADE.md).
