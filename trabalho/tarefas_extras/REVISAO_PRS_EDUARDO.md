# Revisão dos PRs do Eduardo (04/12, 15h)

Revisor: Claude (PO). Rascunho para o Pedro aprovar antes de postar no GitHub.

## PR #18: auditoria de LGPD e decisões da IA

**Veredito: pedir mudanças.** A auditoria está muito boa e a maioria das correções entra, mas três mudanças pioram a segurança clínica. Os testes passam (354), só que nenhum deles cobre os casos abaixo.

### Bloqueia o merge

**1. O regex novo de endereço (`pii.py`, `ENDERECO`) apaga sintomas.** O padrão aceita "rua" sem maiúscula e engole até 6 palavras seguintes, inclusive "e", "com", "dor". Rodando `mascarar()` no branch:

| Entrada | Saída |
|---|---|
| desmaiei na rua hoje de manhã com dor no peito | desmaiei na [ENDERECO]r no peito |
| caí na rua e bati a cabeça, estou com tontura | caí na [ENDERECO], estou com tontura |
| moro na Rua das Flores 120 e minha pressão deu 180 por 110 | moro na [ENDERECO] deu 180 por 110 |

A IA deixa de ver "dor no peito", "bati a cabeça" e "pressão". É subtriagem. Endereço já é coberto pelo NER, que é obrigatório fora da demo (`PII_EXIGIR_NER=1`).
**Pedido:** tirar o padrão `ENDERECO` do regex, ou restringir a logradouro com inicial maiúscula seguido de número, sem atravessar conjunções, com teste das três frases acima.

**2. A checagem de negação (`extract._evidencia_negada`) bloqueia sintoma positivo escrito com "não".** Qualquer evidência que começa com "não", "nunca" ou "nega" vira `sem_evidencia`:

| Campo | Evidência | Resultado no branch |
|---|---|---|
| fraqueza | não consigo mexer o braço direito | bloqueia |
| fala | não consigo falar direito | bloqueia |
| visão | nao enxergo nada do olho esquerdo | bloqueia |

São sinais de AVC. Bloqueados, viram "dúvida → prioritário" em vez de emergência.
**Pedido:** só bloquear quando a negação nega o próprio sintoma ("não tenho dor no peito", "sem falta de ar"), nunca "não consigo / não enxergo / não sinto o braço". Teste com as três frases acima e com as negações verdadeiras.

**3. "Prefiro que a equipe me ligue" deixa o relato sem leitura e sem alerta.** Com `pedido_humano=True`, o relato não vai à IA (correto pela LGPD), mas `decidir()` recebe `relato_nao_lido=False`. Se a pessoa escreveu "dor no peito forte" só no texto, o caso pode ficar como rotina, e a única tarefa é "ligar e fazer o acolhimento", sem prazo.
**Pedido:** com `pedido_humano` e relato não vazio, passar `relato_nao_lido=True`. Isso usa a regra que já existe ("um profissional precisa ler hoje", sobe para prioritário). O 192 vindo do formulário continua funcionando: conferi que `decidir()` usa os alarmes do formulário nesse caminho.

### Pode entrar como está
- Ocultar identificação antes do LLM em orientações, reclassificação e agendamento (1.1, 2.1).
- Data de nascimento declarada em `identificacao.ocultar` (1.2).
- Telefone com `+55` e "9 " separado.
- Limpar `consulta.segmentos` e evidências ao descartar trechos (3.1).
- Limite de tentativas de PIN por IP (4.1). Observação: no dia da banca, todo mundo atrás do mesmo Wi-Fi compartilha o contador; 5 erros seguidos travam 5 minutos para todos.
- `etapa("resumo_consulta")` no uso de IA (2.3).
- Exigir que os números da evidência existam no texto (10.1): conservador, porque bloqueado vira dúvida.

### Propostas do relatório (decisão do PO)
- 2.2, justificativa mascarada no `audit.jsonl`: manter como está até a entrega; mudar depois.
- 7.1, `jitsi-teste.html` sem login: remover antes da entrega (pode vir num PR à parte).

### Para o Godoy
A pergunta do PR (negação recortada vira dúvida) só faz sentido depois da correção do item 2.

## PR #19: aviso de atendimento por e-mail

**Veredito: aprovar com um ajuste.** O código está correto: só a equipe envia, a UBS é respeitada, o e-mail não leva conteúdo clínico e o link novo não invalida os antigos. Os testes passam.

**Ajuste pedido:** sem SMTP configurado (é o caso da demo online), o botão agora só mostra erro 503, enquanto antes abria o e-mail do profissional. Quando der 503, voltar a abrir o `mailto:` com o texto genérico, para a demo não ficar com um botão quebrado.

Menores, não bloqueiam:
- O rótulo "teleconsulta" no navegador (`salaAtiva`) e no servidor (`sala_ativa`) usam regras diferentes; podem divergir.
- `tipo: "teleconsulta"` explícito envia o aviso de teleconsulta mesmo sem sala aberta.
