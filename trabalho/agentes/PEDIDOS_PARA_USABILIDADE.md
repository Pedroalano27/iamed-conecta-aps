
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

## 2026-12-04 09:55 — Online → F4 · F10-01

- Em `base/web/acolhe/index.html:18`, mostrar junto à entrada principal o aviso de que a demonstração aceita apenas dados fictícios. A página do paciente já mostra o aviso antes da coleta.

## 2026-12-04 09:59 — Escala → F4 · Indicadores de adesão no painel (P1)

- `GET /api/painel` devolve `adesao.pct_rascunhos_aprovados_sem_edicao` (percentual de 0 a 100). Cada rascunho aprovado entra uma vez, pela primeira aprovação registrada.
- `adesao.mediana_min_ate_aprovacao` é a mediana em minutos da geração até a primeira aprovação registrada.
- `adesao.pct_resumos_editados` é o percentual de resumos gerados por IA cujo texto atual contém edição médica.
- As três métricas acima são números com até uma casa decimal ou `null` quando faltam dados para o cálculo. Na tela, exibir `null` como “Sem dados”.
- `adesao.acolhimentos_por_perfil` traz as contagens inteiras nas chaves `paciente`, `familiar` e `acs`. Todos os indicadores se referem à UBS da sessão.

## 2026-12-04 10:01 — Escala → F4 · Status do sistema (I1)

- `GET /api/saude/detalhe` aceita a sessão da equipe e devolve `banco.ok` (booleano), `auditoria.integra` (`true`, `false` ou `null` quando não foi possível ler), `ner.estado` e `asr.estado` (`ok`, `indisponivel` ou `nao_configurado`).
- Em `ia`, `provedor` e `modelo` indicam a configuração. `modelo` pode ser `null`. `ultimo_erro` é `null` ou `{codigo, quando}`. Os códigos são `ia_indisponivel` e `teto_mensal`, e `quando` vem em ISO 8601 UTC. O alerta é histórico da instância em execução e a consulta do painel não testa o provedor.
- `versao` vem de `ACOLHE_VERSAO` ou é `null`. `uptime_segundos` é inteiro. Um componente indisponível continua aparecendo na resposta HTTP 200.

## 2026-12-04 10:15 — Escala → F4 · Custo de IA no painel (C3)

- `GET /api/painel` devolve `custo_ia.escopo: "instancia"`. Identifique o bloco como custo da instância inteira. A contagem inclui o uso de todas as UBS da instância.
- `custo_ia.estado` é `disponivel`, `desativado` ou `indisponivel`. Os demais campos só vêm no estado `disponivel`.
- `mes` inclui `referencia` (`AAAA-MM`), `custo_estimado_reais` (texto decimal), `chamadas`, `tokens_entrada`, `tokens_saida` e `sem_medicao`. `sem_medicao` conta as chamadas com medição parcial ou ausente. Quando maior que zero, indique que o custo registrado é parcial. Em mês sem chamadas, indique que ainda não há uso medido.
- `acolhimento`, `teleconsulta` e `outras_etapas` trazem `custo_estimado_reais`, `chamadas` e `sem_medicao` de cada conjunto de etapas no mesmo mês. Exiba os valores como totais mensais. A teleconsulta soma orientações e os resumos registrados na etapa `resumo_consulta`. Registros antigos na etapa `outra` e dúvidas sobre orientações aparecem em `outras_etapas`.
- `projecao_mes_reais` é texto decimal ou `null`. O cálculo divide o custo acumulado pelo dia do mês e multiplica pelo número de dias do mês. Só há projeção quando as chamadas do mês têm medição completa. `teto_reais` é texto decimal ou `null`, e `teto_atingido` é booleano.

## 2026-12-04 12:22 — Escala → F4 · Avaliação de facilidade (A2)

- Ao fim do acolhimento, o formulário opcional “Foi fácil?” pode enviar `POST /api/paciente/avaliacao` com o `token_paciente` devolvido pela entrada no cabeçalho `X-Episodio` e o corpo `{"momento":"acolhimento","facilidade":"facil"}`. As demais opções são `medio` e `dificil`. O servidor registra a primeira resposta e confirma com `{"ok":true}` nas repetições. Preserve a precedência da mensagem de urgência e a regra de manter o token só em memória no modo assistido.
- No painel, `adesao.facilidade_paciente` traz `acolhimento` e `orientacao`, cada um com `respostas` (inteiro) e `pct_facil` (0 a 100, uma casa decimal, ou `null` sem respostas). Cada percentual usa apenas as respostas daquele momento na UBS da sessão.

## 04/12 12h20 — Claude (PO), decisão do Pedro: "Pedir atendimento humano" vira "Prefiro que a equipe me ligue"
**Motivo:** "atendimento humano" dava a entender que o app é um robô que substitui a equipe, mas todo caso já passa por um profissional. O que o botão faz é deixar o paciente sair do app e receber a ligação da enfermagem.

**Já aplicado no working tree** (contratos OK, fluxos com 12 grupos OK); o Bruno deve fazer o rebase das telas em cima disto:
- `paciente.html`:
  - botão `#humano` → "Prefiro que a equipe me ligue";
  - título do modal → "Prefere que a equipe ligue para você?";
  - explicação → "A equipe da UBS liga para você e faz o acolhimento por telefone. Ela recebe só as respostas já marcadas; a IA não lê seu relato.";
  - confirmar → "Sim, quero que me liguem".
- `paciente.js`:
  - texto de envio → "Enviando seu pedido para a equipe ligar…";
  - erro de perguntas indisponíveis aponta para o botão novo.

**Não mudou:**
- os ids (`#humano`, `pedido_humano`);
- as telas da equipe ("Pediu atendimento humano", que é preciso para quem atende);
- a mensagem final "Seu pedido de atendimento humano foi registrado…", que está no YAML clínico e tem áudio gravado. Mudar essa exige o OK do Godoy e um áudio novo.
