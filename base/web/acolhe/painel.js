// Painel da UBS: lê /api/painel (só contagens) e mostra em blocos de números com explicação curta.
window.AcolhePainel = async function ({ $, api, esc, feedback, priorityName, badge, sessaoAtual = () => null, entrar = null, dateText = null }) {
  let loading = false;
  let loadedOnce = false;
  const num = (v) => (v === null || v === undefined ? "—" : String(v).replace(".", ","));
  const plural = (n, singular, pluralWord) => `${num(n)} ${Number(n) === 1 ? singular : pluralWord}`;
  const tempo = (min) => {
    if (min === null || min === undefined || !Number.isFinite(Number(min))) return "—";
    const val = Number(min);
    if (val < 60) return `${num(Math.round(val))} min`;
    const h = Math.floor(val / 60), m = Math.round(val % 60);
    return h < 48 ? `${h} h${m ? ` ${m} min` : ""}` : `${Math.round(h / 24)} dias`;
  };
  const formatarDataHora = (iso) => {
    if (dateText) {
      const formatted = dateText(iso);
      if (formatted && formatted !== "Data não informada") return formatted;
    }
    const d = new Date(iso);
    return iso && !Number.isNaN(d.getTime()) ? d.toLocaleString("pt-BR", { dateStyle: "short", timeStyle: "short" }) : "";
  };
  const formatarHora = (iso) => {
    const d = new Date(iso);
    return iso && !Number.isNaN(d.getTime()) ? d.toLocaleTimeString("pt-BR") : "";
  };
  // Cada número vem com o que ele quer dizer e, quando há destaque, rótulo textual (nunca só cor).
  const tagDestaque = (destaque) => destaque === "critico"
    ? '<span class="painel-tag critico">Alerta</span>'
    : destaque === "atencao"
      ? '<span class="painel-tag atencao">Atenção</span>'
      : "";
  const tile = (valor, rotulo, explica, destaque = "") =>
    `<div class="painel-numero${destaque ? ` ${destaque}` : ""}">${tagDestaque(destaque)}<strong>${esc(valor)}</strong><span class="painel-rotulo">${esc(rotulo)}</span>${explica ? `<span class="small muted">${esc(explica)}</span>` : ""}</div>`;

  function checkinsTile(ck = {}) {
    const extras = [];
    if (ck.barreira) extras.push(`${plural(ck.barreira, "barreira", "barreiras")}`);
    if (ck.sem_resposta) extras.push(`${num(ck.sem_resposta)} sem resposta`);
    const extraTexto = extras.length ? `Outros retornos: ${extras.join(" · ")}` : "retornos registrados pelo link ou pela equipe";
    return `<div class="painel-numero"><span class="painel-rotulo">Respostas dos check-ins</span><ul class="painel-breakdown"><li><strong>${esc(num(ck.melhorou ?? 0))}</strong> melhorou</li><li><strong>${esc(num(ck.igual ?? 0))}</strong> igual</li><li><strong>${esc(num(ck.piorou ?? 0))}</strong> piorou</li></ul><span class="small muted">${esc(extraTexto)}</span></div>`;
  }

  function render(d) {
    const a = d?.acesso || {}, s = d?.seguranca || {}, ia = d?.ia || {}, e = d?.equipe || {}, t = d?.teleconsulta || {}, c = d?.continuidade || {};
    $("painel-acesso").innerHTML = [
      tile(num(a.acolhimentos ?? 0), "acolhimentos digitais", "sem fila na porta da UBS"),
      tile(num(a.com_ajuda ?? 0), "com ajuda de familiar ou ACS", "quem não usa celular sozinho também entra"),
      tile(num(a.conversa_guiada ?? 0), "usaram a conversa guiada", "a IA ajudou a contar o que está sentindo"),
      tile(num(a.barreira_de_acesso ?? 0), "disseram que não conseguem ir à UBS", "o cuidado foi até a pessoa"),
      tile(num(a.pedido_atendimento_humano ?? 0), "pediram atendimento humano", "a pessoa sempre pode escolher"),
    ].join("");
    const avaliados = Number(e.casos_com_acao_da_equipe) || 0;
    const esperaExplica = avaliados > 0
      ? `em ${plural(avaliados, "caso já avaliado", "casos já avaliados")} pela equipe`
      : "nenhum caso avaliado pela equipe ainda";
    $("painel-equipe").innerHTML = [
      tile(num(e.aguardando_revisao ?? 0), "aguardando revisão agora", e.aguardando_revisao ? "abra a fila para revisar por prioridade" : "nenhum caso pendente agora", e.aguardando_revisao ? "atencao" : ""),
      tile(tempo(e.mediana_min_ate_primeira_acao), "tempo mediano até a 1ª ação da equipe", esperaExplica),
    ].join("");
    const esperaMap = e.espera_por_prioridade || {};
    const esperaRows = Object.entries(esperaMap);
    $("painel-espera").querySelector("tbody").innerHTML = esperaRows.length
      ? esperaRows.map(([p, v]) => {
        const qtd = Number(v?.casos) || 0;
        const casosCell = qtd > 0
          ? `<a class="painel-espera-link" href="fila.html?prioridade=${encodeURIComponent(p)}">${esc(plural(qtd, "caso", "casos"))} · ver na fila</a>`
          : "0";
        const esperaCell = qtd > 0 ? esc(tempo(v?.mais_antigo_min)) : '<span aria-label="Sem casos aguardando">—</span>';
        return `<tr><th scope="row">${badge(p)}</th><td>${casosCell}</td><td>${esperaCell}</td></tr>`;
      }).join("")
      : '<tr><td colspan="3" class="muted">Nenhum dado de espera disponível.</td></tr>';
    const integra = s.auditoria_integra !== false;
    $("painel-seguranca").innerHTML = [
      tile(num(s.orientados_192 ?? 0), "orientados a ligar 192 na hora", "sem esperar a IA nem a equipe", s.orientados_192 ? "critico" : ""),
      tile(num(s.pergunta_de_alarme_refeita_na_conversa ?? 0), "perguntas de alarme refeitas na conversa", "a IA percebeu um sinal e refez a pergunta fixa"),
      tile(num(s.respostas_da_ia_bloqueadas ?? 0), "respostas da IA bloqueadas pelo filtro", "dose, diagnóstico ou promessa nunca chegam ao paciente"),
      tile(integra ? "✓ Íntegra" : "! Alterada", "cadeia de auditoria", integra ? "cada decisão fica protegida contra alteração" : "conferir integridade na tela de Acompanhamento", integra ? "" : "critico"),
    ].join("");
    $("painel-ia").innerHTML = [
      tile(num(ia.ia_subiu_prioridade ?? 0), "casos em que a IA subiu a prioridade", "o formulário sozinho deixaria mais abaixo na fila"),
      tile(num(ia.imediatos_que_so_o_formulario_nao_veria ?? 0), "urgências que só o formulário não pegaria", "achadas no relato, com a frase do paciente como evidência", ia.imediatos_que_so_o_formulario_nao_veria ? "critico" : ""),
      tile(num(ia.humano_baixou_com_justificativa ?? 0), "prioridades baixadas por profissional", "sempre com justificativa registrada"),
      tile(num(ia.humano_subiu ?? 0), "prioridades subidas por profissional", "a decisão final é da equipe"),
      tile(num(ia.duvidas_respondidas_no_link ?? 0), "dúvidas respondidas no link", "só com o texto que o médico aprovou"),
      tile(num(ia.ia_indisponivel_revisao_manual ?? 0), "casos com IA fora do ar", "foram para revisão manual, sem perder o caso"),
    ].join("");
    $("painel-tele").innerHTML = [
      tile(num(t.elegiveis ?? 0), "elegíveis para teleconsulta", "regra dos 180 dias do CFM"),
      tile(num(t.salas_abertas ?? 0), "salas de vídeo abertas", "vídeo da própria UBS, sem instalar app"),
      tile(num(t.orientacoes_publicadas ?? 0), "orientações aprovadas e publicadas", "o médico aprova cada versão"),
      tile(num(t.orientacoes_lidas_pelo_paciente ?? 0), "orientações lidas pelo paciente", "abertas no link do atendimento"),
    ].join("");
    $("painel-continuidade").innerHTML = [
      tile(num(c.checkins_agendados ?? 0), "check-ins combinados", "a equipe marca quando volta a perguntar"),
      checkinsTile(c.checkins),
      tile(num(c.piora_voltou_para_fila ?? 0), "pioras que voltaram para a fila", "como prioritário, no mesmo dia", c.piora_voltou_para_fila ? "atencao" : ""),
      tile(num(c.busca_ativa_pendente ?? 0), "buscas ativas pelo ACS", "silêncio não é melhora", c.busca_ativa_pendente ? "atencao" : ""),
      tile(num(c.links_abertos_pelo_paciente ?? 0), "pacientes que abriram o link", "acompanhamento depois da consulta"),
    ].join("");
  }

  function mostrarRestritoAcs() {
    const ubs = sessaoAtual?.()?.ubs;
    if ($("painel-conteudo")) $("painel-conteudo").hidden = true;
    $("painel-atualizar").hidden = true;
    $("painel-periodo").textContent = ubs ? `Unidade da sessão: ${ubs}` : "";
    feedback("painel-mensagem", "");
    if ($("painel-estado")) {
      const trocarBtn = entrar ? '<button type="button" class="secondary" id="painel-trocar-perfil" data-switch-profile="true">Entrar como enfermagem ou médico(a)</button>' : "";
      $("painel-estado").innerHTML = `<div class="empty painel-restricted"><h2>Painel restrito à enfermagem e ao médico(a)</h2><p>Você está conectado(a) como ACS. Este painel mostra indicadores gerenciais apenas para enfermagem e médicos. Sua sessão como ACS continua ativa.</p><div class="painel-empty-actions"><a class="button" href="fila.html">Voltar para a fila</a>${trocarBtn}</div></div>`;
    }
  }

  async function carregar(manual = false) {
    if (loading) return;
    if (sessaoAtual?.()?.perfil === "acs") {
      mostrarRestritoAcs();
      return;
    }
    loading = true;
    let hadError = false;
    const botao = $("painel-atualizar");
    const conteudo = $("painel-conteudo");
    botao.hidden = false;
    botao.disabled = true;
    botao.setAttribute("aria-busy", "true");
    if (conteudo) conteudo.setAttribute("aria-busy", "true");
    if (manual) {
      botao.textContent = "Atualizando…";
      feedback("painel-mensagem", "Atualizando indicadores…");
    }
    try {
      const d = await api("/api/painel");
      loadedOnce = true;
      render(d);
      if (conteudo) conteudo.hidden = false;
      const ubs = sessaoAtual?.()?.ubs;
      const desde = formatarDataHora(d?.desde);
      const agora = formatarHora(d?.gerado_em);
      const periodoParts = [ubs || "", desde ? `Desde ${desde}` : "", agora ? `atualizado às ${agora}` : ""].filter(Boolean);
      $("painel-periodo").textContent = periodoParts.join(" · ");
      const total = Number(d?.acesso?.acolhimentos) || 0;
      if ($("painel-estado")) {
        $("painel-estado").innerHTML = total
          ? ""
          : '<div class="empty painel-empty"><h2>Ainda não há acolhimentos nesta unidade</h2><p>Carregue os quatro exemplos da demonstração na página inicial ou faça um novo acolhimento para acompanhar os números.</p><div class="painel-empty-actions"><a class="button" href="index.html">Ir para o início</a><a class="button secondary" href="paciente.html">Novo acolhimento</a></div></div>';
      }
      feedback("painel-mensagem", total ? (manual ? "Indicadores atualizados." : "") : (manual ? "Indicadores atualizados. Ainda não há acolhimentos nesta unidade." : ""));
    } catch (error) {
      hadError = true;
      if (!loadedOnce) {
        if (conteudo) conteudo.hidden = true;
        if ($("painel-estado")) {
          $("painel-estado").innerHTML = '<div class="empty"><h2>Não foi possível carregar os indicadores</h2><p>Confira a conexão e tente novamente.</p><div class="painel-empty-actions"><button type="button" class="secondary" data-retry-painel="true">Tentar novamente</button><a class="button secondary" href="fila.html">Voltar para a fila</a></div></div>';
        }
        feedback("painel-mensagem", error.message, "error");
      } else {
        const msg = `${error.message} Os números abaixo são da última atualização bem-sucedida.`;
        if (manual || $("painel-mensagem").textContent !== msg) feedback("painel-mensagem", msg, "error");
      }
      if (manual) $("painel-mensagem")?.focus?.();
    } finally {
      loading = false;
      botao.disabled = false;
      botao.removeAttribute("aria-busy");
      if (conteudo) conteudo.removeAttribute("aria-busy");
      botao.textContent = "Atualizar agora";
      if (manual && !hadError && !botao.hidden) botao.focus?.();
    }
  }

  $("painel-estado")?.addEventListener("click", async (event) => {
    if (event.target?.closest?.("[data-retry-painel]")) {
      await carregar(true);
      return;
    }
    if (event.target?.closest?.("[data-switch-profile]") && entrar) {
      const nextSession = await entrar("Entre com perfil de enfermagem ou médico(a) para ver o Painel da UBS.");
      if (nextSession) await carregar(true);
      else $("painel-trocar-perfil")?.focus?.();
    }
  });
  $("painel-atualizar").addEventListener("click", () => carregar(true));
  const timer = setInterval(() => {
    if (!document.hidden && sessaoAtual?.()?.perfil !== "acs") carregar(false);
  }, 30000);
  window.addEventListener("pagehide", () => clearInterval(timer), { once: true });
  await carregar(false);
};
