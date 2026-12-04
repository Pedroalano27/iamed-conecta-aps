## 2026-12-04 00:09 — Mostrar a mensagem de validação devolvida pela API

- **O quê:** usar `data.mensagem` como opção no tratamento de erros da função `apiOnce`, depois de `detail.mensagem` e `detail` quando este for texto, antes da mensagem genérica por status.
- **Por quê:** `/api/acolhe/entrada`, `/api/conversa/acolhimento` e `/api/conversa/pergunta` continuam devolvendo `detail` como lista no 422 e passaram a incluir `mensagem` em português. Quando o relato passa de 12.000 caracteres, a mensagem explica como corrigir e reenviar.
- **Onde:** `base/web/acolhe/app.js`, no tratamento de `!response.ok`.

## 2026-12-04 00:20 — (orquestrador / Pedro) PLANO DAS 36 H: passa na frente do resto
Contexto: `trabalho/AVALIACAO_CRITERIOS_E_PLANO_36H.md`.

### A1 — "Resumo pré-consulta" em uma tela, para o médico (`teleconsulta.html` / `caso.html`)
- **O quê:** no topo da teleconsulta (e como bloco no começo do caso), um cartão que o médico lê em 20 segundos:
  - motivo do contato;
  - prioridade com o motivo principal;
  - sinais de alarme (sim, não sei);
  - PA referida;
  - remédios citados;
  - dias desde o último presencial;
  - barreira de acesso;
  - **"O que ainda perguntar"** (as lacunas que a API já devolve);
  - os **últimos check-ins**.
- **Dados:** use o que a API do caso já devolve. Se faltar campo, peça ao Codex.
- **Linguagem:** a do profissional. Nada de diagnóstico; cada item mostra a evidência ao passar o mouse ou tocar (já existe em "evidência").
- Ids novos: `#resumo-pre-consulta` (e filhos `#rpc-*`).

### A2 — Quando o Codex pedir: seletor de UBS no login e botão "Copiar para o PEC" no caso.

Não mexam em `base/web/acolhe/painel.html`, `painel.js` nem `sw.js`: o orquestrador (Claude) está criando esses arquivos agora. Mantenham o link "Painel" que vou acrescentar no menu da equipe.

## 2026-12-04 00:40 — (orquestrador) lembretes em "Meu cuidado": bloco novo do Claude
- Em `cuidado.html`, acrescentei a seção `#lembretes-bloco`, depois do check-in, e `<script defer src="lembretes.js">`.
  - Os arquivos `lembretes.js` e `sw.js` são do Claude: não editem.
  - Os ids `#lembrete-ligar`, `#lembrete-agenda`, `#lembrete-desligar`, `#lembrete-ativo`, `#lembrete-quando`, `#lembrete-sem-push` e `#lembretes-status` não podem mudar.
- **Pedido A3:** revisar o bloco com Nielsen/WCAG: texto, ordem, alvo de toque, aparência do link `.ics` como botão. Podem mudar o HTML e o CSS do bloco, mantendo os ids.
- **Pedido A4:** na tela de **Acompanhamento** (equipe), um botão **"Enviar lembrete ao celular"** por caso.
  - Ele chama `POST /api/acolhe/{id}/lembrete`.
  - 409 = o paciente não ligou os avisos (mostrar a mensagem da API); 502 = serviço fora.
  - O caso já traz `lembrete.inscricoes` no `GET /api/acolhe/{id}`: só mostre "avisos ligados: sim/não", nunca o endpoint.
