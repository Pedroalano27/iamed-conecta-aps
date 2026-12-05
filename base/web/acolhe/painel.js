// Painel da UBS: lê /api/painel (só contagens) e a aba Diagnóstico do território (/api/painel/diagnostico).
window.AcolhePainel = async function ({ $, api, esc, feedback, priorityName, badge, sessaoAtual = () => null, entrar = null, dateText = null }) {
  let loading = false;
  let loadedOnce = false;
  let activeTab = "indicadores";
  let diagLoading = false;
  let diagData = null;
  let diagDirty = false;
  let diagAcoesEdit = [];

  const num = (v) => (v === null || v === undefined ? "—" : String(v).replace(".", ","));
  const fmtInt = (v) => {
    if (v === null || v === undefined) return "—";
    if (typeof v === "string") return v;
    const n = Number(v);
    return Number.isFinite(n) ? n.toLocaleString("pt-BR") : String(v);
  };
  const fmtPct = (v) => {
    if (v === null || v === undefined) return "—";
    if (typeof v === "string") return v;
    return `${num(v)}%`;
  };
  const fmtMi = (v) => (v === null || v === undefined ? "—" : `R$ ${num(v)} mi`);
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

  // ---- Aba Diagnóstico do território ----
  const estadoLabels = {
    rascunho: "Rascunho gerado",
    em_revisao: "Em revisão",
    aprovado: "Aprovado pelo gestor",
    publicado: "Publicado para a equipe",
  };
  const eixosOrdem = ["promocao", "prevencao", "cura", "reabilitacao"];

  function renderBarraMeta(item) {
    const atual = Math.max(0, Math.min(100, Number(item.atual_pct) || 0));
    const meta = Math.max(0, Math.min(100, Number(item.meta_pct) || 70));
    const abaixo = atual < meta;
    return `<div class="diag-bar-row">
      <div class="diag-bar-label">
        <span>${esc(item.rotulo)}</span>
        <span class="diag-bar-value">${esc(fmtPct(item.atual_pct))} · <span class="diag-status-txt${abaixo ? " is-warn" : " is-ok"}">${esc(item.situacao)}</span></span>
      </div>
      <div class="diag-bar-track">
        <div class="diag-bar-fill${abaixo ? " is-warn" : ""}" style="width:${atual}%"></div>
        <div class="diag-bar-meta" style="left:${meta}%" title="Meta ${esc(fmtPct(meta))}"></div>
      </div>
      <span class="small muted">Meta: ${esc(fmtPct(item.meta_pct))}${abaixo ? ` · diferença de ${esc(num(item.deficit_pp))} p.p.` : ""}</span>
    </div>`;
  }

  function renderBarraSimples(rotulo, valorTexto, pct, parcial = false) {
    const largura = Math.max(2, Math.min(100, Number(pct) || 0));
    return `<div class="diag-bar-row">
      <div class="diag-bar-label">
        <span>${esc(rotulo)}${parcial ? ' <span class="diag-parcial-tag">parcial jan–set</span>' : ""}</span>
        <span class="diag-bar-value">${esc(valorTexto)}</span>
      </div>
      <div class="diag-bar-track">
        <div class="diag-bar-fill${parcial ? " is-partial" : ""}" style="width:${largura}%"></div>
      </div>
    </div>`;
  }

  function renderVerificacao(rascunho) {
    const box = $("diag-verificacao");
    if (!box) return;
    if (!rascunho) {
      box.hidden = true;
      box.innerHTML = "";
      return;
    }
    const v = rascunho.verificacao || {};
    const eixosRot = diagData?.eixos_rotulos || { promocao: "Promoção", prevencao: "Prevenção", cura: "Cura", reabilitacao: "Reabilitação" };
    const eixosChips = eixosOrdem.map((e) => {
      const ok = Boolean(v.cobertura_eixos?.[e]);
      return `<span class="diag-eixo-chip ${ok ? "is-ok" : "is-missing"}">${ok ? "✓" : "!"} ${esc(eixosRot[e] || e)}</span>`;
    }).join("");
    const bloqueioHtml = v.bloqueado
      ? `<div class="error-box"><strong>Publicação bloqueada até corrigir:</strong><ul class="compact-list">${(v.motivos_bloqueio || []).map((m) => `<li>${esc(m)}</li>`).join("")}</ul></div>`
      : '<div class="success-box"><strong>✓ Verificador aprovado:</strong> todos os números citados existem nos agregados de entrada, todas as ações têm indicador de origem e não há conduta individual proibida.</div>';
    box.hidden = false;
    box.innerHTML = `${bloqueioHtml}<div class="diag-eixos-wrap"><span class="small muted">Cobertura dos 4 eixos do SUS (${esc(v.eixos_cobertos ?? 0)}/4):</span><div class="diag-eixos-chips">${eixosChips}</div></div>`;
  }

  function opcoesIndicador(selecionado) {
    const mapa = diagData?.indicadores_rotulos || {};
    const opcoes = ['<option value="">— Selecione o indicador de origem —</option>'];
    for (const [chave, rotulo] of Object.entries(mapa)) {
      opcoes.push(`<option value="${esc(chave)}"${chave === selecionado ? " selected" : ""}>${esc(rotulo)} (${esc(chave)})</option>`);
    }
    if (selecionado && !Object.hasOwn(mapa, selecionado)) {
      opcoes.push(`<option value="${esc(selecionado)}" selected>Inválido: ${esc(selecionado)}</option>`);
    }
    return opcoes.join("");
  }

  function opcoesEixo(selecionado) {
    const mapa = diagData?.eixos_rotulos || { promocao: "Promoção da saúde", prevencao: "Prevenção de doença", cura: "Cura e manejo assistencial", reabilitacao: "Reabilitação e acompanhamento" };
    return eixosOrdem.map((e) => `<option value="${esc(e)}"${e === selecionado ? " selected" : ""}>${esc(mapa[e] || e)}</option>`).join("");
  }

  function renderAcoesEditor() {
    const lista = $("diag-acoes-lista");
    if (!lista) return;
    if (!diagAcoesEdit.length) {
      lista.innerHTML = '<p class="muted">Nenhuma ação listada. Use “Adicionar ação” ou gere um novo rascunho.</p>';
      return;
    }
    lista.innerHTML = diagAcoesEdit.map((a, idx) => {
      const revisar = a.status === "revisar";
      const probs = (a.problemas || []).length
        ? `<p class="feedback error">${esc(a.problemas.join(" · "))}</p>`
        : "";
      return `<article class="diag-acao-card${revisar ? " is-revisar" : ""}" data-acao-index="${idx}">
        <div class="diag-acao-head">
          <div class="diag-acao-tags">
            <span class="pill">${esc(a.eixo_rotulo || a.eixo || "Eixo")}</span>
            <span class="diag-sugestao-tag">Sugestão para a equipe planejar</span>
            ${revisar ? '<span class="painel-tag critico">Revisar âncora/números</span>' : '<span class="diag-ok-tag">✓ Ancorada</span>'}
          </div>
          <button type="button" class="text-button" data-remover-acao="${idx}">Remover</button>
        </div>
        ${probs}
        <div class="diag-acao-grid">
          <div>
            <label for="diag-acao-eixo-${idx}">Eixo do SUS</label>
            <select id="diag-acao-eixo-${idx}" data-acao-campo="eixo" data-acao-idx="${idx}">${opcoesEixo(a.eixo)}</select>
          </div>
          <div>
            <label for="diag-acao-ind-${idx}">Indicador de origem (âncora)</label>
            <select id="diag-acao-ind-${idx}" data-acao-campo="indicador_origem" data-acao-idx="${idx}">${opcoesIndicador(a.indicador_origem)}</select>
          </div>
        </div>
        <div class="diag-campo">
          <label for="diag-acao-titulo-${idx}">Título da ação</label>
          <input id="diag-acao-titulo-${idx}" type="text" data-acao-campo="titulo" data-acao-idx="${idx}" value="${esc(a.titulo || "")}">
        </div>
        <div class="diag-campo">
          <label for="diag-acao-desc-${idx}">Descrição da ação coletiva</label>
          <textarea id="diag-acao-desc-${idx}" rows="2" data-acao-campo="descricao" data-acao-idx="${idx}">${esc(a.descricao || "")}</textarea>
        </div>
        <div class="diag-acao-grid">
          <div>
            <label for="diag-acao-evid-${idx}">Evidência do indicador</label>
            <input id="diag-acao-evid-${idx}" type="text" data-acao-campo="evidencia_indicador" data-acao-idx="${idx}" value="${esc(a.evidencia_indicador || "")}">
          </div>
          <div>
            <label for="diag-acao-pub-${idx}">Público-alvo coletivo</label>
            <input id="diag-acao-pub-${idx}" type="text" data-acao-campo="publico_alvo" data-acao-idx="${idx}" value="${esc(a.publico_alvo || "")}">
          </div>
        </div>
      </article>`;
    }).join("");
  }

  function atualizarBotoesDiagnostico() {
    const r = diagData?.rascunho;
    const bloqueado = Boolean(r?.verificacao?.bloqueado);
    const aprovado = Boolean(r && r.estado === "aprovado" && r.aprovacao && !diagDirty && !bloqueado);
    const publicado = Boolean(r && r.estado === "publicado" && !diagDirty && !bloqueado);
    const btnPub = $("diag-publicar");
    if (btnPub) btnPub.disabled = !aprovado;
    const badgeEl = $("diag-estado-badge");
    if (badgeEl) {
      badgeEl.textContent = !r ? "Sem rascunho" : diagDirty ? "Editado (salvar revisão)" : (bloqueado ? "Bloqueado pelo verificador" : (estadoLabels[r.estado] || r.estado));
    }
    const btnApr = $("diag-aprovar");
    if (btnApr) btnApr.disabled = !r && !diagDirty;
    if (publicado && btnPub) btnPub.disabled = true;
  }

  function renderPublicado(pub) {
    const box = $("diag-publicado-bloco");
    if (!box) return;
    if (!pub) {
      box.hidden = true;
      box.innerHTML = "";
      return;
    }
    const eixosRot = diagData?.eixos_rotulos || {};
    const porEixo = eixosOrdem.map((eixo) => {
      const itens = (pub.acoes_sugeridas || []).filter((a) => a.eixo === eixo);
      if (!itens.length) return "";
      return `<div class="diag-pub-eixo">
        <h4>${esc(eixosRot[eixo] || eixo)}</h4>
        <ul class="compact-list">${itens.map((a) => `<li><strong>${esc(a.titulo)}:</strong> ${esc(a.descricao)} <span class="small muted">(Indicador: ${esc(a.indicador_rotulo || a.indicador_origem)} · ${esc(a.evidencia_indicador)})</span></li>`).join("")}</ul>
      </div>`;
    }).join("");
    box.hidden = false;
    box.innerHTML = `<div class="success-box">
      <h3>Diagnóstico publicado para a equipe (${esc(pub.ubs)})</h3>
      <p class="small">Versão ${esc(pub.versao)} · Aprovado por <strong>${esc(pub.aprovacao?.usuario || pub.publicado_por)}</strong> em ${esc(formatarDataHora(pub.publicado_em))}</p>
      <p>${esc(pub.diagnostico_situacional)}</p>
      ${porEixo}
      <p class="small muted">${esc(pub.limitacoes)}</p>
    </div>`;
  }

  function preencherEditor(rascunho) {
    const editor = $("diag-editor");
    if (!editor) return;
    if (!rascunho) {
      editor.hidden = true;
      diagAcoesEdit = [];
      diagDirty = false;
      renderVerificacao(null);
      atualizarBotoesDiagnostico();
      return;
    }
    editor.hidden = false;
    $("diag-resumo-texto").value = rascunho.diagnostico_situacional || "";
    $("diag-destaques-texto").value = (rascunho.destaques_chave || []).join("\n");
    $("diag-limitacoes-texto").value = rascunho.limitacoes || "";
    diagAcoesEdit = (rascunho.acoes_sugeridas || []).map((a) => ({ ...a }));
    diagDirty = false;
    renderVerificacao(rascunho);
    renderAcoesEditor();
    atualizarBotoesDiagnostico();
  }

  function coletarPayloadEditor() {
    const destaques = ($("diag-destaques-texto").value || "")
      .split("\n")
      .map((l) => l.trim())
      .filter(Boolean);
    return {
      diagnostico_situacional: $("diag-resumo-texto").value || "",
      destaques_chave: destaques,
      acoes_sugeridas: diagAcoesEdit.map((a) => ({
        id: a.id || null,
        eixo: a.eixo || "promocao",
        titulo: a.titulo || "",
        descricao: a.descricao || "",
        indicador_origem: a.indicador_origem || "",
        evidencia_indicador: a.evidencia_indicador || "",
        publico_alvo: a.publico_alvo || "",
      })),
      limitacoes: $("diag-limitacoes-texto").value || "",
    };
  }

  function renderDiagnostico(d) {
    diagData = d;
    const ag = d?.agregados || {};
    const ter = ag.territorio_esus || {};
    const vig = ag.vigilancia_municipio || {};
    const vigitel = vig.vigitel_2023 || {};
    const sim25 = vig.obitos_sim?.["2025"] || {};
    const ac = ag.acolheaps_ubs || {};
    const graf = d?.graficos || {};

    $("diag-territorio-grade").innerHTML = [
      tile(fmtInt(ter.populacao_adscrita), "população adscrita (sintético)", `${fmtInt(ter.adultos_18_mais)} adultos · ${ter.equipes_esf ?? "—"} equipes ESF`),
      tile(ter.tipo_bairro === "planejado" ? "Planejado" : ter.tipo_bairro === "nao_planejado" ? "Não planejado" : "Em expansão", "perfil do bairro (sintético)", ter.tipo_bairro_rotulo || ""),
      tile(fmtPct(ter.pct_hipertensos_cadastrados), "hipertensos cadastrados", `${fmtInt(ter.hipertensos_cadastrados)} de ${fmtInt(ter.hipertensos_estimados)} estimados`),
      tile(fmtPct(ter.pa_aferida_semestre_pct), "PA aferida no semestre (C5)", `meta ${fmtPct(ter.meta_pa_aferida_semestre_pct)}`, Number(ter.pa_aferida_semestre_pct) < Number(ter.meta_pa_aferida_semestre_pct) ? "atencao" : ""),
      tile(fmtPct(ter.cobertura_acs_pct), "cobertura de ACS", `idosos 65+ anos: ${fmtPct(ter.faixa_etaria_adulta_pct?.["65_mais"])}`),
    ].join("");
    $("diag-territorio-notas").innerHTML = (ter.caracteristicas_territorio || []).map((c) => `<li>${esc(c)}</li>`).join("");

    // Gráfico + tabela PA vs Meta
    const paItens = graf.pa_vs_meta?.itens || [];
    $("diag-pa-meta-grafico").innerHTML = paItens.map(renderBarraMeta).join("");
    $("diag-pa-meta-tabela").querySelector("tbody").innerHTML = paItens.map((it) =>
      `<tr><th scope="row">${esc(it.rotulo)}</th><td>${esc(fmtPct(it.atual_pct))}</td><td>${esc(fmtPct(it.meta_pct))}</td><td>${esc(it.situacao)}</td></tr>`
    ).join("");

    // Vigilância municipal (Goiânia)
    $("diag-vigilancia-grade").innerHTML = [
      tile(fmtPct(vigitel.has_autorreferida_pct), "adultos com HAS em Goiânia", `Vigitel 2023 (n=${fmtInt(vigitel.n_entrevistas)}) · 65+: ${fmtPct(vigitel.has_65_mais_pct)}`),
      tile(fmtPct(vigitel.hipertensos_sem_remedio_pct), "hipertensos sem uso de remédio", `${fmtPct(vigitel.hipertensos_usam_remedio_pct)} referem uso contínuo`),
      tile(fmtInt(sim25.doencas_hipertensivas_i10_i15), "óbitos por HAS (SIM 2025*)", `alta de ${fmtPct(vig.obitos_sim?.variacao_hipertensivas_2023_2025_pct)} vs 2023 · *preliminar`, "atencao"),
      tile(fmtInt(sim25.cerebrovasculares_i60_i69), "óbitos cerebrovasculares (SIM 2025*)", `${fmtInt(sim25.aparelho_circulatorio_i00_i99)} no aparelho circulatório`),
    ].join("");

    // Gráfico + tabela ICSAP por grupo 2025
    const grupos = graf.icsap_por_grupo_2025?.itens || [];
    $("diag-icsap-grupos-grafico").innerHTML = grupos.map((g) =>
      renderBarraSimples(g.rotulo, `${fmtInt(g.internacoes)} int. · ${fmtMi(g.valor_sus_milhoes)}`, g.pct_barra, false)
    ).join("");
    $("diag-icsap-grupos-tabela").querySelector("tbody").innerHTML = grupos.map((g) =>
      `<tr><th scope="row">${esc(g.rotulo)}</th><td>${esc(fmtInt(g.internacoes))}</td><td>${esc(fmtMi(g.valor_sus_milhoes))}</td><td>${esc(fmtInt(g.obitos_hospitalares))}</td></tr>`
    ).join("");

    // Gráfico + tabela ICSAP por ano
    const anos = graf.icsap_por_ano?.itens || [];
    $("diag-icsap-anos-grafico").innerHTML = anos.map((a) =>
      renderBarraSimples(String(a.ano), `${fmtInt(a.internacoes)} int. · ${fmtMi(a.valor_sus_milhoes)}`, a.pct_barra, Boolean(a.parcial))
    ).join("");
    $("diag-icsap-anos-tabela").querySelector("tbody").innerHTML = anos.map((a) =>
      `<tr><th scope="row">${esc(a.ano)}${a.parcial ? " (parcial jan–set)" : ""}</th><td>${esc(fmtInt(a.internacoes))}</td><td>${esc(fmtPct(a.pct_total_internacoes))}</td><td>${esc(fmtMi(a.valor_sus_milhoes))}</td><td>${esc(fmtInt(a.obitos_hospitalares))}</td></tr>`
    ).join("");

    // AcolheAPS UBS (<5 protegido)
    $("diag-acolhe-grade").innerHTML = [
      tile(fmtInt(ac.acolhimentos_total), "acolhimentos na UBS", "células de 1 a 4 exibidas como <5"),
      tile(fmtInt(ac.orientados_192), "orientados ao 192", "alarmes imediatos da unidade", ac.orientados_192 && ac.orientados_192 !== 0 ? "critico" : ""),
      tile(fmtInt(ac.barreiras_acesso), "barreiras de acesso", `tarefas ao ACS: ${fmtInt(ac.tarefas_acs)}`),
      tile(fmtInt(ac.piora_voltou_para_fila), "retornos por “Piorei”", `buscas ativas pendentes: ${fmtInt(ac.busca_ativa_pendente)}`),
      tile(fmtInt(ac.orientacoes_publicadas), "orientações publicadas", `lidas: ${fmtInt(ac.orientacoes_lidas)}`),
      tile(fmtPct(ac.facilidade_acolhimento_pct), "“Foi fácil?” no acolhimento", `respostas: ${fmtInt(ac.respostas_facilidade_acolhimento)}`),
    ].join("");

    // Teto de IA vs editor
    const modoNumeros = Boolean(d?.modo_somente_numeros || d?.custo_ia?.teto_atingido);
    $("diag-teto-aviso").hidden = !modoNumeros;
    $("diag-gerar").hidden = modoNumeros;
    $("diag-gerar").disabled = modoNumeros;
    if (modoNumeros) {
      $("diag-estado-badge").textContent = "Teto de IA atingido";
      $("diag-meta").textContent = d?.motivo_ia_indisponivel || "Teto mensal de IA atingido.";
      preencherEditor(null);
      renderPublicado(null);
      return;
    }

    const r = d?.rascunho;
    $("diag-meta").textContent = r
      ? `Versão ${r.versao} · Origem: ${r.origem_llm} · Atualizado em ${formatarDataHora(r.atualizado_em)}`
      : "Nenhum rascunho gerado ainda para esta unidade.";
    preencherEditor(r);
    renderPublicado(d?.publicado || null);
  }

  async function carregarDiagnostico(manual = false) {
    if (diagLoading) return;
    if (sessaoAtual?.()?.perfil === "acs") return;
    diagLoading = true;
    const painelDiag = $("diag-painel");
    if (painelDiag) painelDiag.setAttribute("aria-busy", "true");
    if (manual) feedback("diag-mensagem", "Atualizando diagnóstico do território…");
    try {
      const d = await api("/api/painel/diagnostico");
      renderDiagnostico(d);
      feedback("diag-mensagem", manual ? "Dados do território atualizados." : "");
    } catch (error) {
      feedback("diag-mensagem", error.message, "error");
    } finally {
      diagLoading = false;
      if (painelDiag) painelDiag.removeAttribute("aria-busy");
    }
  }

  function ativarAba(aba) {
    if (sessaoAtual?.()?.perfil === "acs") {
      mostrarRestritoAcs();
      return;
    }
    activeTab = aba;
    const emIndicadores = aba === "indicadores";
    const tabInd = $("diag-aba-indicadores");
    const tabTer = $("diag-aba-territorio");
    if (tabInd) {
      tabInd.setAttribute("aria-selected", String(emIndicadores));
      tabInd.tabIndex = emIndicadores ? 0 : -1;
    }
    if (tabTer) {
      tabTer.setAttribute("aria-selected", String(!emIndicadores));
      tabTer.tabIndex = emIndicadores ? -1 : 0;
    }
    if (!emIndicadores && $("painel-estado")) $("painel-estado").innerHTML = "";
    if ($("painel-conteudo")) $("painel-conteudo").hidden = !emIndicadores || !loadedOnce;
    if ($("diag-painel")) $("diag-painel").hidden = emIndicadores;
    const ubsSessao = sessaoAtual?.()?.ubs;
    if (diagData && ubsSessao && diagData.ubs && diagData.ubs !== ubsSessao) diagData = null;
    if (!emIndicadores && !diagData) carregarDiagnostico(false);
  }

  function mostrarRestritoAcs() {
    const ubs = sessaoAtual?.()?.ubs;
    if ($("painel-conteudo")) $("painel-conteudo").hidden = true;
    if ($("diag-abas")) $("diag-abas").hidden = true;
    if ($("diag-painel")) $("diag-painel").hidden = true;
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
    if ($("diag-abas")) $("diag-abas").hidden = false;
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
      if (conteudo) conteudo.hidden = activeTab !== "indicadores";
      const ubs = sessaoAtual?.()?.ubs;
      if (diagData && ubs && diagData.ubs && diagData.ubs !== ubs) diagData = null;
      const desde = formatarDataHora(d?.desde);
      const agora = formatarHora(d?.gerado_em);
      const periodoParts = [ubs || "", desde ? `Desde ${desde}` : "", agora ? `atualizado às ${agora}` : ""].filter(Boolean);
      $("painel-periodo").textContent = periodoParts.join(" · ");
      const total = Number(d?.acesso?.acolhimentos) || 0;
      if ($("painel-estado")) {
        $("painel-estado").innerHTML = total || activeTab !== "indicadores"
          ? ""
          : '<div class="empty painel-empty"><h2>Ainda não há acolhimentos nesta unidade</h2><p>Carregue os quatro exemplos da demonstração na área da equipe ou faça um novo acolhimento para acompanhar os números.</p><div class="painel-empty-actions"><a class="button" href="equipe.html">Ir para a área da equipe</a><a class="button secondary" href="paciente.html">Novo acolhimento</a></div></div>';
      }
      feedback("painel-mensagem", total ? (manual ? "Indicadores atualizados." : "") : (manual ? "Indicadores atualizados. Ainda não há acolhimentos nesta unidade." : ""));
      if (activeTab === "territorio" && manual) await carregarDiagnostico(true);
    } catch (error) {
      hadError = true;
      if (sessaoAtual?.()?.perfil === "acs") {
        mostrarRestritoAcs();
        return;
      }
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

  // Eventos das abas
  $("diag-aba-indicadores")?.addEventListener("click", () => {
    ativarAba("indicadores");
    if ($("painel-estado") && loadedOnce) carregar(false);
  });
  $("diag-aba-territorio")?.addEventListener("click", () => {
    if ($("painel-estado")) $("painel-estado").innerHTML = "";
    ativarAba("territorio");
  });
  $("diag-abas")?.addEventListener("keydown", (event) => {
    if (!["ArrowLeft", "ArrowRight", "Home", "End"].includes(event.key)) return;
    event.preventDefault();
    const prox = (event.key === "Home" || (event.key === "ArrowLeft" && activeTab === "territorio") || (event.key === "ArrowRight" && activeTab === "territorio"))
      ? "indicadores"
      : "territorio";
    ativarAba(prox);
    $(prox === "indicadores" ? "diag-aba-indicadores" : "diag-aba-territorio")?.focus?.();
  });

  // Eventos do editor do diagnóstico territorial
  function marcarEditado() {
    diagDirty = true;
    if ($("diag-declaracao")) $("diag-declaracao").checked = false;
    atualizarBotoesDiagnostico();
  }
  $("diag-resumo-texto")?.addEventListener("input", marcarEditado);
  $("diag-destaques-texto")?.addEventListener("input", marcarEditado);
  $("diag-limitacoes-texto")?.addEventListener("input", marcarEditado);

  $("diag-acoes-lista")?.addEventListener("input", (event) => {
    const campo = event.target?.dataset?.acaoCampo;
    const idx = Number(event.target?.dataset?.acaoIdx);
    if (!campo || !Number.isInteger(idx) || !diagAcoesEdit[idx]) return;
    diagAcoesEdit[idx][campo] = event.target.value;
    marcarEditado();
  });
  $("diag-acoes-lista")?.addEventListener("change", (event) => {
    const campo = event.target?.dataset?.acaoCampo;
    const idx = Number(event.target?.dataset?.acaoIdx);
    if (!campo || !Number.isInteger(idx) || !diagAcoesEdit[idx]) return;
    diagAcoesEdit[idx][campo] = event.target.value;
    if (campo === "eixo") {
      const eixoMap = { promocao: "Promoção da saúde", prevencao: "Prevenção", cura: "Cura e controle clínico", reabilitacao: "Reabilitação" };
      diagAcoesEdit[idx].eixo_rotulo = eixoMap[event.target.value] || event.target.value;
      const badgeEl = event.target.closest?.("article")?.querySelector?.(".pill");
      if (badgeEl) badgeEl.textContent = diagAcoesEdit[idx].eixo_rotulo;
    }
    marcarEditado();
  });
  $("diag-acoes-lista")?.addEventListener("click", (event) => {
    const btn = event.target?.closest?.("[data-remover-acao]");
    if (!btn) return;
    const idx = Number(btn.dataset.removerAcao);
    if (!Number.isInteger(idx)) return;
    diagAcoesEdit.splice(idx, 1);
    renderAcoesEditor();
    marcarEditado();
  });
  $("diag-adicionar-acao")?.addEventListener("click", () => {
    diagAcoesEdit.push({
      id: `m${Date.now().toString(36)}`,
      eixo: "promocao",
      eixo_rotulo: "Promoção da saúde",
      titulo: "",
      descricao: "",
      indicador_origem: "",
      evidencia_indicador: "",
      publico_alvo: "",
      status: "revisar",
      problemas: ["preencha título, descrição e indicador de origem"],
    });
    renderAcoesEditor();
    marcarEditado();
  });

  $("diag-gerar")?.addEventListener("click", async () => {
    const btn = $("diag-gerar");
    btn.disabled = true;
    btn.setAttribute("aria-busy", "true");
    btn.textContent = "Gerando…";
    feedback("diag-acao-mensagem", "Gerando diagnóstico situacional a partir dos agregados…");
    try {
      const rascunho = await api("/api/painel/diagnostico/gerar", {});
      if (diagData) diagData.rascunho = rascunho;
      $("diag-declaracao").checked = false;
      preencherEditor(rascunho);
      $("diag-meta").textContent = `Versão ${rascunho.versao} · Origem: ${rascunho.origem_llm} · Atualizado em ${formatarDataHora(rascunho.atualizado_em)}`;
      feedback("diag-acao-mensagem", "Rascunho gerado. Revise os números e os indicadores antes de aprovar.", "success");
    } catch (error) {
      feedback("diag-acao-mensagem", error.message, "error");
      await carregarDiagnostico(false);
    } finally {
      btn.removeAttribute("aria-busy");
      btn.textContent = "Gerar diagnóstico e ações";
      btn.disabled = Boolean(diagData?.modo_somente_numeros);
    }
  });

  $("diag-salvar")?.addEventListener("click", async () => {
    const btn = $("diag-salvar");
    btn.disabled = true;
    try {
      const rascunho = await api("/api/painel/diagnostico/salvar", coletarPayloadEditor());
      if (diagData) diagData.rascunho = rascunho;
      preencherEditor(rascunho);
      $("diag-meta").textContent = `Versão ${rascunho.versao} · Atualizado em ${formatarDataHora(rascunho.atualizado_em)}`;
      feedback("diag-acao-mensagem", "Revisão salva e conferida pelo verificador.", "success");
    } catch (error) {
      feedback("diag-acao-mensagem", error.message, "error");
    } finally {
      btn.disabled = false;
    }
  });

  $("diag-aprovar")?.addEventListener("click", async () => {
    const btn = $("diag-aprovar");
    if (!$("diag-declaracao")?.checked) {
      feedback("diag-acao-mensagem", "Marque a declaração de revisão humana antes de aprovar.", "error");
      $("diag-declaracao")?.focus?.();
      return;
    }
    btn.disabled = true;
    try {
      const rascunho = await api("/api/painel/diagnostico/aprovar", {
        ...coletarPayloadEditor(),
        declaracao: true,
      });
      if (diagData) diagData.rascunho = rascunho;
      preencherEditor(rascunho);
      $("diag-meta").textContent = `Versão ${rascunho.versao} · Aprovado em ${formatarDataHora(rascunho.aprovacao?.quando)}`;
      feedback("diag-acao-mensagem", "Diagnóstico aprovado e registrado na auditoria. Agora você pode publicar para a equipe da UBS.", "success");
    } catch (error) {
      feedback("diag-acao-mensagem", error.message, "error");
      if (error?.status === 400 || error?.status === 409) await carregarDiagnostico(false);
    } finally {
      btn.disabled = false;
      atualizarBotoesDiagnostico();
    }
  });

  $("diag-publicar")?.addEventListener("click", async () => {
    const btn = $("diag-publicar");
    btn.disabled = true;
    try {
      const pub = await api("/api/painel/diagnostico/publicar", {});
      if (diagData) {
        diagData.publicado = pub;
        if (diagData.rascunho) diagData.rascunho.estado = "publicado";
      }
      renderPublicado(pub);
      atualizarBotoesDiagnostico();
      feedback("diag-acao-mensagem", "Diagnóstico publicado para a equipe da UBS e registrado na auditoria.", "success");
    } catch (error) {
      feedback("diag-acao-mensagem", error.message, "error");
      if (error?.status === 400 || error?.status === 409) await carregarDiagnostico(false);
    } finally {
      atualizarBotoesDiagnostico();
    }
  });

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
    if (!document.hidden && sessaoAtual?.()?.perfil !== "acs" && activeTab === "indicadores") carregar(false);
  }, 30000);
  window.addEventListener("pagehide", () => clearInterval(timer), { once: true });
  await carregar(false);
};
