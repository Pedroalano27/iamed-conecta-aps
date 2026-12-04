
## 2026-12-04 01:45 — Claude (pedido do Pedro): PRIORIDADE MÁXIMA, faça antes de tudo
**1. "Campos extraídos" em `caso.html` (`#campos-extraidos`, `app.js` perto da linha 888) parece ignorar o formulário.** Hoje cada sinal de alarme que a pessoa respondeu "Não" no formulário aparece como um cartão "Ausente · Estado: Não informado · Sem evidência literal". A enfermeira lê isso como "não perguntaram", mas a pessoa respondeu.
- Os ids dos campos de alarme da extração (`dor_peito`, `falta_ar`, `boca_torta_fraqueza_fala`, `dor_cabeca_subita_forte`, `visao_alterada`, `desmaio_confusao`, `urina_inchaco`, `palpitacao_tontura`, `gestacao`) são **os mesmos** de `item.entrada.alarmes` (as respostas do formulário: `sim`/`nao`/`nao_sei`).
- **O que fazer:**
  - Em cada cartão de alarme, mostre as duas fontes: **"Formulário: Não"** (ou Sim / Não sei) e **"No relato: não citado"** (ou o trecho literal, se citado).
  - Os alarmes com formulário "Não" **e** relato sem citação viram **uma linha só**, recolhida: "Sinais de alarme respondidos 'Não' no formulário e não citados no relato: dor no peito, falta de ar, …".
  - Destaque **só** os que importam: formulário "Sim"/"Não sei", ou relato que cita o sinal. A divergência entre formulário e relato tem que chamar atenção. Exemplo: formulário "Não", mas o relato cita aperto no peito → aviso "**O relato contradiz o formulário: confira**".
- Mostre primeiro os campos que vieram do relato e acrescentam informação (motivo, PA, sem remédio, barreira, pedido de dose).
- Não mude a regra nem a prioridade: é só apresentação. Peça ao **Escala** (`PEDIDOS_PARA_ESCALA.md`) o ajuste no `fluxos.cjs` se algum teste depender do formato.

**2. Tire o jargão "API" da tela da equipe:**
- "Nenhum motivo adicional informado pela API" vira "Sem outros motivos além do formulário";
- "Nenhuma tarefa indicada pela API" vira "Nenhuma tarefa pendente";
- procure outras ocorrências de "API", "status", "payload" e "null" em textos visíveis.

**3. Usabilidade para o PROFISSIONAL (enfermagem e médico) vale tanto quanto a do paciente.** Em `caso.html`, a enfermeira precisa decidir em menos de 30 s:
- o resumo pré-consulta (prioridade, motivo, alarmes, PA, remédios, identificação) fica no topo;
- os detalhes ficam recolhidos;
- os botões de ação (reclassificar, abrir teleconsulta, exportar para o PEC) aparecem claros;
- nada repetido duas vezes na tela.

Registre no log um antes/depois.

## 2026-12-04 05:06 — Escala pede aviso opcional na lista da fila

- O quê e onde — Em `base/web/acolhe/app.js`, `queueRow` pode mostrar um selo de atenção com `item.aviso_fora_da_linha` quando o campo vier preenchido. Use o texto devolvido pela API e o escape existente. Preserve os marcadores e IDs atuais.
- Por quê — Quando a chave de teste estiver ligada, a equipe poderá identificar na lista os mesmos casos que já recebem o aviso experimental no detalhe. A chave segue desligada até a aprovação do Godoy.
