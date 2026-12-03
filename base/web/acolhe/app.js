/* AcolheAPS — JS compartilhado, sem dependências. Somente dados sintéticos. */
(() => {
  "use strict";

  const $ = (id) => document.getElementById(id);
  const page = document.body.dataset.page;
  const priorities = ["imediato", "prioritario", "no_dia", "programado"];
  const priorityLabels = { imediato: "Imediato", prioritario: "Prioritário", no_dia: "No dia", programado: "Programado" };
  const places = { samu_upa: "SAMU / UPA", presencial_ubs: "Presencial na UBS", teleconsulta: "Teleconsulta", agendamento: "Agendamento" };
  const authors = { paciente: "A própria pessoa", familiar: "Familiar", acs: "ACS" };
  const states = { presente: "Presente", negado: "Negado", nao_informado: "Não informado", contraditorio: "Contraditório" };
  const statuses = { encontrado: "Encontrado", ausente: "Ausente", incerto: "Incerto · revisar", sem_evidencia: "IA afirmou sem evidência: bloqueado" };
  const checkins = { melhorou: "Melhorou", igual: "Igual", piorou: "Piorou", barreira: "Barreira", sem_resposta: "Sem resposta" };
  const actions = {
    volta_para_fila_prioritario: "Retorno à fila: prioridade ao menos prioritária. Abra a fila para revisão.",
    tarefa_ACS: "Tarefa criada para o ACS verificar a barreira de acesso.",
    pendencia_busca_ativa: "Pendência de busca ativa registrada para a equipe.",
    segue_acompanhamento: "Segue em acompanhamento pela equipe."
  };
  const agendaKey = "acolheaps-checkins-demo-v1";
  const auditLabels = {
    acolhimento: "Acolhimento registrado", reclassificacao: "Prioridade revisada pelo profissional", checkin: "Check-in registrado",
    transcricao_consentida: "Concordância com a transcrição registrada", transcricao_recusada: "Transcrição recusada; uso de notas manuais",
    rascunho_gerado: "Rascunho de orientações gerado", descarte_transcricao: "Transcrição integral descartada pela aplicação",
    rascunho_aberto: "Rascunho aberto para revisão", rascunho_editado: "Rascunho editado e nova versão registrada",
    aprovacao_invalidada: "Aprovação anterior invalidada pela edição",
    confirmacao_reforcada_apresentada: "Confirmação reforçada apresentada",
    confirmacao_reforcada_cancelada: "Confirmação reforçada não concluída",
    aprovacao: "Versão aprovada pelo profissional", envio_tentativa: "Tentativa de envio das orientações",
    envio_sucesso: "Envio das orientações concluído", envio_falha: "Falha no envio das orientações",
    descarte_trechos: "Trechos de origem descartados pela aplicação",
    fato_confirmar: "Fato confirmado", fato_corrigir: "Fato corrigido", fato_nao_sei: "Fato marcado como não sei", fato_pendente: "Fato deixado pendente"
  };
  const esc = (value) => String(value ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const display = (value) => value == null || value === "" ? "Não informado" : typeof value === "object" ? JSON.stringify(value) : String(value);
  const priorityName = (value) => priorityLabels[value] || "Não informada";
  const badge = (value) => `<span class="badge ${priorities.includes(value) ? value : ""}">${esc(priorityName(value))}</span>`;
  const caseURL = (screen, id) => `${screen}.html?id=${encodeURIComponent(id)}`;
  const dateText = (value) => {
    const date = new Date(value);
    return value && !Number.isNaN(date.getTime()) ? date.toLocaleString("pt-BR", { dateStyle: "short", timeStyle: "short" }) : "Data não informada";
  };
  function feedback(id, text, type = "") {
    const node = $(id);
    if (!node) return;
    node.textContent = text;
    node.className = `feedback ${type}`;
  }
  function waitText(created) {
    const elapsed = Date.now() - new Date(created).getTime();
    if (!Number.isFinite(elapsed)) return "Tempo não informado";
    const minutes = Math.max(0, Math.floor(elapsed / 60000));
    if (minutes < 1) return "Chegou agora";
    if (minutes < 60) return `${minutes} min de espera`;
    const hours = Math.floor(minutes / 60);
    return hours < 24 ? `${hours} h ${minutes % 60} min de espera` : `${Math.floor(hours / 24)} dia(s) de espera`;
  }
  // Todo texto externo inserido em HTML passa por esc(); relatos nunca viram HTML executável.
  function reasonsHTML(reasons = [], item) {
    if (!reasons.length) return '<p class="small muted">Nenhum motivo adicional informado pela API.</p>';
    if (item) return `<div class="reason-chain">${reasons.map(m => {
      const id = (m.regra || "").replace(/^(alarme|duvida)_/, "");
      const field = (item.extracao?.campos || []).find(f => f.id === id || (/^pa_/.test(id) && f.id === "pa_no_texto"));
      const form = item.entrada?.alarmes?.[id];
      const evidence = m.fonte === "formulário" && form ? `Resposta do formulário: ${{ sim: "Sim", nao: "Não", nao_sei: "Não sei" }[form] || form}` : field?.status !== "sem_evidencia" && field?.evidencia ? field.evidencia : form ? `Resposta do formulário: ${{ sim: "Sim", nao: "Não", nao_sei: "Não sei" }[form] || form}` : id === "presencial_180d" ? `Dias desde presencial: ${display(item.entrada?.dias_desde_presencial)}` : /^pa_/.test(id) && item.entrada?.pa_referida ? `PA no formulário: ${item.entrada.pa_referida}` : "Trecho literal não informado pela API; conferir a fonte.";
      return `<article><dl class="data-list"><div><dt>Dado</dt><dd>${esc(m.detalhe || display(field?.valor))}</dd></div><div><dt>→ Regra</dt><dd>${esc(m.regra)} · ${esc(priorityName(m.nivel))}</dd></div><div><dt>→ Fonte</dt><dd>${esc(m.fonte || "Não informada")}${/(p\.\s*\d|art\.)/.test(m.fonte || "") ? "" : ' <span class="small muted">(sem página citada)</span>'}</dd></div><div><dt>→ Trecho</dt><dd>${esc(evidence)}</dd></div></dl></article>`;
    }).join("")}</div>`;
    return `<ul class="reasons">${reasons.map((m) => `<li>${esc(m.detalhe || m.regra)}<span class="source">${esc(priorityName(m.nivel))} · Fonte: ${esc(m.fonte || "não informada")} · Regra: ${esc(m.regra)}</span></li>`).join("")}</ul>`;
  }
  function gapsHTML(gaps = []) {
    return gaps.length ? gaps.map(g => `<article class="gap-card"><h3>${esc(g.texto)}</h3><p><strong>Situação:</strong> ${esc(({ nao_informado: "Não informado", nao_conclusivo: "Resposta não conclusiva", contraditorio: "Informação contraditória", incerto: "Incerto" })[g.situacao] || g.situacao)}</p><p><strong>Pergunta sugerida:</strong> ${esc(g.pergunta_sugerida || "Confirmar durante a consulta.")}</p>${g.evidencia ? `<blockquote>${esc(g.evidencia)}</blockquote>` : ""}</article>`).join("") : '<p class="small muted">Nenhuma lacuna apontada pelas regras. Confira as informações durante a avaliação.</p>';
  }
  function factsHTML(item) {
    const actions = { confirmar: "Confirmado", corrigir: "Corrigido", nao_sei: "Não sei", pendente: "Pendente" };
    return (item.fatos || []).length ? `<ol class="history-list">${item.fatos.map(f => `<li><strong>${esc(item.extracao?.campos?.find(c => c.id === f.campo)?.rotulo || ({ pa: "Pressão arterial", ultima_consulta_presencial: "Última consulta presencial" })[f.campo] || f.campo.replaceAll("_", " "))}</strong><p>${esc(actions[f.acao] || f.acao)}${f.valor == null ? "" : `: ${esc(states[f.valor] || f.valor)}`}</p><p class="small">${esc(f.rotulo || "Autoria não informada")} · ${esc(dateText(f.quando))}</p></li>`).join("")}</ol>` : '<p class="small muted">Nenhuma confirmação factual registrada.</p>';
  }
  function warningsHTML(warnings = []) {
    return warnings.map((w) => `<div class="warning"><strong>${w.tipo === "pedido_dose_recusado" ? "Pedido de dose recusado" : "Atenção"}</strong><p>${esc(w.mensagem)}</p></div>`).join("");
  }
  function iaWarning(item) {
    if (item.ia_em_andamento) return `<div class="warning"><strong>A IA ainda está lendo o relato</strong><p>O "Ligue 192" já foi mostrado ao paciente. Atualize em instantes para ver os fatos extraídos.</p></div>`;
    return item.erro_ia ? `<div class="warning"><strong>Revisão manual necessária</strong><p>${esc(item.erro_ia)}</p></div>` : "";
  }
  // Sessão da equipe (login de demonstração): o papel vem do servidor, nunca do formulário.
  const SESSAO_KEY = "acolhe_sessao";
  function sessaoAtual() {
    try { return JSON.parse(sessionStorage.getItem(SESSAO_KEY) || "null"); } catch { return null; }
  }
  function entrar(mensagem) {
    return new Promise((resolve) => {
      const d = document.createElement("dialog");
      d.className = "login-dialog";
      d.setAttribute("aria-labelledby", "login-titulo");
      const padrao = page === "teleconsulta" ? "medico" : "enfermeiro";
      d.innerHTML = `<form class="login-form"><h2 id="login-titulo">Entrar como equipe</h2><p class="small">${esc(mensagem || "Esta tela é só para a equipe da UBS.")}</p><p class="small muted">Demonstração: perfis fictícios e PIN de teste. Num piloto, o login é o do município.</p><label for="login-perfil">Perfil</label><select id="login-perfil">${[["enfermeiro", "Enfermagem"], ["medico", "Médico(a)"], ["acs", "ACS"]].map(([v, l]) => `<option value="${v}"${v === padrao ? " selected" : ""}>${l}</option>`).join("")}</select><label for="login-pin">PIN</label><input id="login-pin" type="password" inputmode="numeric" autocomplete="off" required><p class="small login-erro" role="alert"></p><button type="submit" class="button">Entrar</button></form>`;
      document.body.append(d);
      d.addEventListener("cancel", (ev) => ev.preventDefault());
      d.querySelector("form").addEventListener("submit", async (ev) => {
        ev.preventDefault();
        try {
          const s = await apiOnce("/api/login", { perfil: d.querySelector("#login-perfil").value, pin: d.querySelector("#login-pin").value });
          sessionStorage.setItem(SESSAO_KEY, JSON.stringify(s));
          d.close(); d.remove(); header(); resolve(s);
        } catch (error) { d.querySelector(".login-erro").textContent = error.message; }
      });
      d.showModal();
      d.querySelector("#login-pin").focus();
    });
  }
  async function api(path, body) {
    try { return await apiOnce(path, body); }
    catch (error) {
      // 401: sem sessão; 403: perfil sem permissão (ex.: enfermagem na teleconsulta). Entra e tenta de novo, uma vez.
      if ((error.status === 401 || error.status === 403) && path !== "/api/login" && page !== "paciente") {
        if (error.status === 403) sessionStorage.setItem(SESSAO_KEY, "");
        await entrar(error.status === 403 ? error.message : undefined);
        return apiOnce(path, body);
      }
      throw error;
    }
  }
  async function apiOnce(path, body) {
    const controller = new AbortController();
    // A extração pode levar mais tempo. O alarme do formulário é totalmente local e imediato.
    const timeout = setTimeout(() => controller.abort(), 90000);
    let response;
    try {
      response = await fetch(path, {
        method: body === undefined ? "GET" : "POST",
        headers: { Accept: "application/json", ...(body === undefined ? {} : { "Content-Type": "application/json" }), ...(sessaoAtual()?.token ? { Authorization: `Bearer ${sessaoAtual().token}` } : {}) },
        ...(body === undefined ? {} : { body: JSON.stringify(body) }),
        signal: controller.signal,
        cache: "no-store"
      });
      let data;
      try { data = await response.json(); }
      catch { throw new Error("O serviço retornou uma resposta inesperada. Tente novamente em instantes."); }
      if (!response.ok) {
        const detail = data.detail;
        const error = new Error(typeof detail === "object" && detail?.mensagem ? detail.mensagem : typeof detail === "string" ? detail : response.status === 404 ? "Este caso não foi encontrado. Ele pode ter sido removido ao reiniciar o protótipo." : `Não foi possível concluir a solicitação (HTTP ${response.status}). Confira os dados e tente novamente.`);
        error.status = response.status; error.detail = detail; throw error;
      }
      return data;
    } catch (error) {
      if (error.name === "AbortError") throw new Error("O serviço demorou para responder. Confira a fila antes de reenviar: o registro pode ter sido recebido. Se houver urgência, ligue 192.");
      if (!response) throw new Error("Não conseguimos acessar o serviço. Confira sua conexão e tente novamente. Se houver urgência, ligue 192.");
      throw error;
    } finally { clearTimeout(timeout); }
  }

  function header() {
    const nav = [["inicio", "index.html", "Início"], ["paciente", "paciente.html", "Paciente"], ["fila", "fila.html", "Fila"], ["caso", "caso.html", "Revisão"], ["teleconsulta", "teleconsulta.html", "Teleconsulta"], ["acompanhamento", "acompanhamento.html", "Acompanhamento"]];
    $("cabecalho").innerHTML = `<header class="site-header"><div class="header-inner"><a class="brand" href="index.html" aria-label="AcolheAPS · Início"><span class="brand-icon" aria-hidden="true">+</span><span>Acolhe<span>APS</span></span></a><nav class="site-nav" aria-label="Navegação principal">${nav.map(([key, href, label]) => `<a href="${href}"${page === key ? ' aria-current="page"' : ""}>${label}</a>`).join("")}</nav>${sessaoAtual() && page !== "paciente" ? `<span class="session-chip">${esc(sessaoAtual().nome)} <button type="button" id="sair" class="link-button">Sair</button></span>` : ""}</div></header><div class="prototype-banner" role="note">Protótipo – dados sintéticos – decisão final é do profissional</div>`;
    const sair = document.getElementById("sair");
    if (sair && sessaoAtual()) sair.onclick = async () => {
      try { await apiOnce("/api/logout", {}); } catch { /* sessão já expirada */ }
      sessionStorage.setItem(SESSAO_KEY, "");
      window.location.reload?.();
    };
  }

  async function initDemo() {
    $("carregar-demo").addEventListener("click", async () => {
      const button = $("carregar-demo");
      button.disabled = true;
      $("demo-resultados").replaceChildren();
      let success = 0;
      let failures = 0;
      try {
        feedback("demo-mensagem", "Buscando perguntas de alarme…");
        const questions = await api("/api/acolhe/perguntas");
        const negative = Object.fromEntries(Object.keys(questions.alarmes).map((key) => [key, "nao"]));
        if (!Object.keys(negative).length) throw new Error("As perguntas de alarme não estão disponíveis. Tente novamente.");
        const samples = [
          { title: "Dona Lúcia, 67 anos · com ACS", quem_preenche: "acs", relato: "Tenho 67 anos. O remédio da pressão acabou faz 4 dias, não consegui voltar no posto.", dias_desde_presencial: null },
          { title: "José, 62 anos · pelo filho", quem_preenche: "familiar", relato: "Meu pai José tem 62 anos, acordou meio estranho da cabeça, acho que a pressão subiu, ele pode dobrar o comprimido?", alarmes: Object.fromEntries(Object.keys(negative).map(key => [key, "nao_sei"])) },
          { title: "Maria, 70 anos · alarme imediato", relato: "Tenho 70 anos. Aperto no peito desde cedo, suando frio, não tenho falta de ar.", alarmes: { ...negative, dor_peito: "sim" } }
        ];
        // Sequencial para não sobrecarregar a IA. Cada resultado fica visível mesmo em falha parcial.
        for (let i = 0; i < samples.length; i++) {
          const { title, ...sample } = samples[i];
          feedback("demo-mensagem", `Enviando exemplo ${i + 1} de ${samples.length}: ${title}…`);
          const li = document.createElement("li");
          try {
            const result = await api("/api/acolhe/entrada", { consentimento: true, quem_preenche: "paciente", alarmes: { ...negative }, pa_referida: null, dias_desde_presencial: null, ...sample });
            success++;
            li.innerHTML = `<a href="${esc(caseURL("caso", result.id))}">${esc(title)} · #${esc(result.id)}</a> — ${esc(priorityName(result.prioridade))}${result.erro_ia ? " (revisão manual: IA indisponível)" : ""}`;
          } catch (error) { failures++; li.textContent = `${title}: ${error.message}`; }
          $("demo-resultados").append(li);
        }
        feedback("demo-mensagem", `${success} de ${samples.length} casos criados.${failures ? ` ${failures} envio(s) sem confirmação; confira a fila antes de carregar novamente.` : " A fila está pronta para revisão."}`, failures ? "error" : "success");
      } catch (error) { feedback("demo-mensagem", error.message, "error"); }
      finally { button.disabled = false; }
    });
  }

  async function initPatient() {
    await window.AcolhePatient({ $, api, esc, feedback, caseURL, warningsHTML, iaWarning });
  }

  async function initQueue() {
    let items = [];
    let loading = false;
    function render() {
      $("fila-resumo").innerHTML = priorities.map((key) => `<div class="stat ${key}"><span>${esc(priorityName(key))}</span><strong>${items.filter((i) => i.prioridade === key).length}</strong></div>`).join("");
      const filter = $("filtro-prioridade").value;
      const visible = items.filter((item) => !filter || item.prioridade === filter);
      $("fila-lista").innerHTML = visible.length ? visible.map((item) => `<article class="queue-card ${priorities.includes(item.prioridade) ? item.prioridade : ""}"><div class="queue-card-top"><div class="case-meta">${badge(item.prioridade)}<h3>Caso #${esc(item.id)}</h3></div><span class="small muted" title="${esc(dateText(item.criado))}">${esc(waitText(item.criado))}</span></div><p><strong>Local sugerido:</strong> ${esc(places[item.local] || item.local)}</p>${item.barreira ? `<p class="warning"><strong>Não consegue ir à UBS:</strong> ${esc(item.barreira)}</p>` : ""}${item.alarme_contradito ? `<p class="warning"><strong>Alarme contradito pelo relato:</strong> confirmar e, se for o caso, rebaixar.</p>` : ""}${item.ia_indisponivel ? `<p class="warning"><strong>A IA não leu o relato:</strong> ler hoje e procurar sinais de alarme.</p>` : ""}${item.ia_em_andamento ? `<p class="small muted">IA lendo o relato…</p>` : ""}${item.pedido_humano ? `<p class="warning"><strong>Pediu atendimento humano:</strong> ligar e fazer o acolhimento.</p>` : ""}${item.risco_alto ? `<p class="small"><strong>Risco cardiovascular alto</strong> (diabetes, doença renal ou cardiovascular)</p>` : ""}${reasonsHTML((item.motivos || []).slice(0, 3))}<div class="queue-card-bottom"><span>Preenchido por: ${esc(authors[item.quem_preenche] || item.quem_preenche)} · ${esc(item.status === "revisado" ? "Revisado" : "Aguardando revisão")}</span><a class="button secondary" href="${esc(caseURL("caso", item.id))}">Revisar caso →</a></div></article>`).join("") : `<div class="empty"><h3>${filter ? "Nenhum caso nesta prioridade" : "A fila está vazia"}</h3><p>${filter ? "Selecione outra prioridade para ver os demais casos." : 'Comece um acolhimento ou carregue os exemplos na página inicial.'}</p><a href="${filter ? "fila.html" : "index.html"}">${filter ? "Ver todas as prioridades" : "Ir para o início"}</a></div>`;
    }
    async function load() {
      if (loading) return;
      loading = true;
      $("atualizar-fila").disabled = true;
      try {
        items = await api("/api/acolhe/fila");
        render();
        feedback("fila-mensagem", `${items.length} caso(s) · Atualizado às ${new Date().toLocaleTimeString("pt-BR")}.`);
      } catch (error) { feedback("fila-mensagem", `${error.message} ${items.length ? "Os dados abaixo são da última atualização bem-sucedida." : "Use Atualizar agora para tentar novamente."}`, "error"); }
      finally { loading = false; $("atualizar-fila").disabled = false; }
    }
    $("filtro-prioridade").addEventListener("change", render);
    $("atualizar-fila").addEventListener("click", load);
    const timer = setInterval(() => { if ($("auto-refresh").checked && !document.hidden) load(); }, 10000);
    window.addEventListener("pagehide", () => clearInterval(timer), { once: true });
    await load();
  }

  // Em páginas abertas sem ?id, a própria API oferece a seleção de um caso.
  async function selectCase(messageId, load) {
    const id = new URLSearchParams(window.location.search).get("id");
    const picker = $("seletor-caso");
    async function choose() {
      try {
        const items = await api("/api/acolhe/fila");
        if (!items.length) { picker.innerHTML = '<div class="empty"><h2>Nenhum caso disponível</h2><p>Crie um acolhimento ou carregue os tr?s exemplos.</p><a class="button" href="index.html">Ir para o início</a></div>'; return; }
        picker.innerHTML = `<form class="case-picker panel"><div><label for="caso-selecionado">Escolha um caso sintético</label><select id="caso-selecionado">${items.map((item) => `<option value="${esc(item.id)}">#${esc(item.id)} · ${esc(priorityName(item.prioridade))} · ${esc(authors[item.quem_preenche])}</option>`).join("")}</select></div><button type="submit">Abrir caso</button></form>`;
        picker.querySelector("form").addEventListener("submit", (event) => { event.preventDefault(); window.location.href = caseURL(page, $("caso-selecionado").value); });
      } catch (error) {
        feedback(messageId, error.message, "error");
        picker.innerHTML = '<button type="button" class="secondary">Tentar carregar casos</button>';
        picker.querySelector("button").addEventListener("click", choose);
      }
    }
    if (!id) { await choose(); return; }
    feedback(messageId, "Carregando caso…");
    try { await load(await api(`/api/acolhe/${encodeURIComponent(id)}`)); feedback(messageId, ""); }
    catch (error) { feedback(messageId, error.message, "error"); await choose(); }
  }

  // Índices Python contam pontos Unicode; Array.from preserva posições mesmo com emoji.
  // A segmentação em fronteiras preserva evidências sobrepostas sem duplicar o texto.
  function highlightedText(text, fields) {
    const chars = Array.from(text || "");
    // Evidência com "[...]" ou "…" vira um grifo por trecho; a conferência ignora maiúsculas e espaços.
    const norm = (value) => String(value || "").toLowerCase().replace(/\s+/g, " ").trim();
    const fragments = (value) => String(value || "").split(/\s*(?:\[\s*(?:\.\.\.|…)\s*\]|\.\.\.|…)\s*/).filter((f) => f.trim().length >= 3);
    const spans = fields.filter((field) => field.status !== "sem_evidencia").flatMap((field) => {
      const positions = Array.isArray(field.posicoes) && field.posicoes.length ? field.posicoes : Array.isArray(field.posicao) ? [field.posicao] : [];
      const parts = fragments(field.evidencia);
      return positions.map((p, k) => ({ start: p?.[0], end: p?.[1], id: String(field.id), label: field.rotulo || field.id, evidence: parts[k] ?? parts[0] ?? field.evidencia }));
    }).filter((span) => {
      if (!(Number.isInteger(span.start) && Number.isInteger(span.end) && span.start >= 0 && span.end > span.start && span.end <= chars.length)) return false;
      if (!span.evidence) return true;
      const slice = norm(chars.slice(span.start, span.end).join("")), ev = norm(span.evidence);
      return slice === ev || Math.abs(slice.length - ev.length) <= Math.max(3, ev.length * 0.2); // aproximação aceita pelo backend (fuzzy)
    });
    const bounds = [...new Set([0, chars.length, ...spans.flatMap((span) => [span.start, span.end])])].sort((a, b) => a - b);
    return bounds.slice(0, -1).map((start, index) => {
      const end = bounds[index + 1];
      const active = spans.filter((span) => span.start <= start && span.end >= end);
      const value = esc(chars.slice(start, end).join(""));
      return active.length ? `<mark data-fields="${esc(JSON.stringify([...new Set(active.map((span) => span.id))]))}" title="${esc(active.map((span) => span.label).join("; "))}">${value}</mark>` : value;
    }).join("");
  }
  function historyHTML(history = []) {
    if (!history.length) return '<p class="muted">Nenhuma mudança ou check-in registrado.</p>';
    return `<ol class="history-list">${history.map((entry, index) => `<li><strong>${index + 1}. ${entry.checkin ? `Check-in: ${esc(checkins[entry.checkin] || entry.checkin)}` : `${esc(priorityName(entry.de))} → ${esc(priorityName(entry.para))}`}</strong><p>${esc(entry.checkin ? actions[entry.acao] || entry.acao : entry.justificativa || "Sem justificativa adicional (prioridade mantida ou elevada).")}</p>${entry.papel ? `<span class="small muted">Papel: ${esc(entry.papel)}</span>` : ""}</li>`).join("")}</ol>`;
  }
  async function initReview() {
    let current;
    let selected = null;
    let changing = false;
    function render(item) {
      current = item;
      selected = null;
      $("caso-conteudo").hidden = false;
      $("caso-identidade").textContent = `Caso #${item.id} · Preenchido por: ${authors[item.entrada?.quem_preenche || item.quem_preenche] || "não informado"}`;
      const extraction = item.extracao;
      const fields = extraction?.campos || [];
      const text = item.relato_mascarado ?? extraction?.texto ?? "";
      $("relato-mascarado").innerHTML = text ? highlightedText(text, fields) : "Relato mascarado indisponível. O relato pode não ter sido enviado ou a extração pode estar indisponível. Confira o formulário e faça a revisão manual.";
      // Chips nunca reproduzem valores pessoais originais da metadata de mascaramento.
      const masks = [...new Set(text.match(/\[[^\]\n]{1,50}\]/g) || [])];
      const pii = extraction?.pii_mascarados;
      const count = Array.isArray(pii) ? pii.length : typeof pii === "number" ? pii : pii && typeof pii === "object" ? Object.keys(pii).length : 0;
      $("pii-chips").innerHTML = masks.length ? masks.map((mask) => `<span class="chip">Mascarado: ${esc(mask)}</span>`).join("") : `<span class="small muted">${count ? `${count} registro(s) de mascaramento; valores originais ocultos.` : "Nenhum dado pessoal mascarado informado."}</span>`;
      $("extracao-origem").textContent = extraction ? `Origem: ${display(extraction.origem_llm)} · Bloqueados: ${display(extraction.bloqueados ?? 0)}` : "Extração indisponível";
      $("campos-extraidos").innerHTML = iaWarning(item) + (fields.length ? fields.map((field, index) => `<article class="field-card${field.status === "sem_evidencia" ? " blocked" : ""}" id="campo-${index}"><h3>${esc(field.rotulo || field.id)}</h3><span class="field-status ${["encontrado", "ausente", "incerto", "sem_evidencia"].includes(field.status) ? field.status : "incerto"}">${esc(statuses[field.status] || field.status || "Status não informado")}</span><p class="field-value">${states[field.valor] ? `Estado: ${esc(states[field.valor])}` : `Valor: ${esc(display(field.valor))}`}</p>${field.status === "sem_evidencia" ? `<p class="small">Proposta do modelo: ${esc(display(field.valor_proposto_pelo_modelo))}. Não aceita como evidência.</p>` : field.evidencia ? `<button type="button" class="text-button" data-evidence-index="${index}">Ver evidência: “${esc(field.evidencia)}”</button>` : '<p class="small muted">Sem evidência literal disponível.</p>'}</article>`).join("") : '<p class="muted">Nenhum campo extraído. A revisão segue com as respostas do formulário.</p>');
      document.querySelectorAll("[data-evidence-index]").forEach((button) => button.addEventListener("click", () => {
        const field = fields[Number(button.dataset.evidenceIndex)];
        let first;
        $("relato-mascarado").querySelectorAll("mark").forEach((mark) => { const active = JSON.parse(mark.dataset.fields).includes(String(field.id)); mark.classList.toggle("active", active); if (active && !first) first = mark; });
        if (first) { first.scrollIntoView({ block: "center", behavior: "auto" }); $("relato-mascarado").focus({ preventScroll: true }); }
        else feedback("caso-mensagem", "Este campo não tem posição válida no relato mascarado. Confira o texto manualmente.");
      }));
      const original = item.entrada || {};
      $("formulario-original").innerHTML = `<details><summary>Respostas do formulário</summary><dl class="data-list"><div><dt>PA referida</dt><dd>${esc(display(original.pa_referida))}</dd></div><div><dt>Dias sem presencial</dt><dd>${esc(display(original.dias_desde_presencial))}</dd></div>${Object.entries(original.alarmes || {}).map(([key, value]) => `<div><dt>${esc(fields.find((field) => field.id === key)?.rotulo || key.replaceAll("_", " "))}</dt><dd>${esc({ sim: "Sim", nao: "Não", nao_sei: "Não sei" }[value] || value)}</dd></div>`).join("")}</dl></details>`;
      const decision = item.decisao || {};
      $("caso-lacunas").innerHTML = gapsHTML(decision.lacunas);
      $("caso-fatos").innerHTML = factsHTML(item);
      $("decisao-conteudo").innerHTML = `${badge(decision.prioridade)}${decision.risco_alto ? '<p class="small"><strong>Risco cardiovascular alto</strong> (informado pela pessoa)</p>' : ""}${item.barreira ? `<p class="warning"><strong>Barreira de acesso:</strong> não consegue ir à UBS (${esc(item.barreira.rotulo)}). ${esc(({ prioritario: "A enfermagem liga hoje e decide presencial ou teleconsulta conforme o quadro (PA ≥ 180/120 ou gestante: presencial).", teleconsulta: "Última presencial ≤180 dias: teleconsulta permitida (CFM 2.314/2022).", presencial_necessario: "Presencial obrigatória (>180 dias ou data desconhecida): ACS combina visita domiciliar ou horário alternativo.", imediato: "Caso de 192: o SAMU vai até a pessoa." })[item.barreira.caso] || "")}</p>` : ""}<dl class="data-list"><div><dt>Local sugerido</dt><dd>${esc(places[decision.local] || decision.local)}</dd></div><div><dt>PA lida</dt><dd>${esc(display(decision.pa_lida))}</dd></div><div><dt>Elegível para teleconsulta</dt><dd>${decision.elegivel_teleconsulta ? "Sim, sujeito à revisão" : "Não"}</dd></div></dl><h3>Por que esta prioridade?</h3>${reasonsHTML(decision.motivos, item)}${warningsHTML(decision.avisos)}<p class="small muted">Ao reclassificar, o local, o 192 e a teleconsulta são recalculados; os motivos continuam os da avaliação inicial.</p>`;
      const formPriority = typeof item.decisao_so_formulario === "object" ? item.decisao_so_formulario?.prioridade : item.decisao_so_formulario;
      const updated = (item.historico || []).some((entry) => entry.de || entry.checkin === "piorou");
      $("comparacao").innerHTML = `<div><p>Só formulário</p>${badge(formPriority)}</div><div><p>${extraction ? "Com IA" : "Sem extração de IA"}${updated ? " · decisão atual" : ""}</p>${badge(decision.prioridade)}</div>${updated ? '<p class="comparison-note small muted">A decisão atual inclui as mudanças registradas no histórico.</p>' : ""}`;
      const tasks = decision.tarefas || [];
      $("tarefas-acs").innerHTML = `<h3>Tarefas da equipe</h3>${tasks.length ? `<ul class="reasons">${tasks.map((task) => `<li><strong>${esc(task.tarefa)}</strong>${task.detalhe ? `<br>${esc(task.detalhe)}` : ""}<span class="source">Para: ${esc(task.para || "ACS")}</span></li>`).join("")}</ul>` : '<p class="small muted">Nenhuma tarefa indicada pela API.</p>'}<a class="button secondary" href="${esc(caseURL("teleconsulta", item.id))}">Abrir painel de teleconsulta →</a>`;
      $("prioridade-botoes").innerHTML = priorities.map((key) => `<button type="button" data-priority="${key}" aria-pressed="false">${esc(priorityName(key))}${key === decision.prioridade ? " (atual)" : ""}</button>`).join("");
      $("confirmar-prioridade").disabled = true;
      $("justificativa").required = false;
      $("justificativa").minLength = 0;
      feedback("mudanca-prevista", "");
      $("historico").innerHTML = historyHTML(item.historico);
      document.querySelectorAll("[data-priority]").forEach((button) => button.addEventListener("click", () => {
        if (changing) return;
        selected = button.dataset.priority;
        const lowering = priorities.indexOf(selected) > priorities.indexOf(current.decisao.prioridade);
        document.querySelectorAll("[data-priority]").forEach((b) => b.setAttribute("aria-pressed", String(b === button)));
        $("justificativa").required = lowering;
        $("justificativa").minLength = lowering ? 10 : 0;
        $("justificativa-exigencia").textContent = lowering ? "(obrigatória · mínimo 10 caracteres)" : "(opcional nesta mudança)";
        $("confirmar-prioridade").disabled = selected === current.decisao.prioridade;
        feedback("mudanca-prevista", `${priorityName(current.decisao.prioridade)} → ${priorityName(selected)}. ${lowering ? "Você está baixando a prioridade. Informe a justificativa." : selected === current.decisao.prioridade ? "A prioridade já é esta." : "Você está elevando a prioridade."}`);
      }));
      // "Sim" no formulário que o relato nega: o 192 foi mostrado por segurança; o profissional confirma e rebaixa (Godoy 03/12).
      const contra = (decision.avisos || []).find((a) => a.tipo === "alarme_contradito");
      if (contra && decision.prioridade === "imediato" && contra.prioridade_sugerida && contra.prioridade_sugerida !== "imediato") {
        $("decisao-conteudo").insertAdjacentHTML("afterbegin", `<div class="warning contradito"><p><strong>Alarme contradito pelo relato.</strong> O formulário marcou SIM, mas o relato nega. Confirme com a pessoa antes de rebaixar.</p><button type="button" id="rebaixar-contradito" class="secondary">Confirmei: rebaixar para ${esc(priorityName(contra.prioridade_sugerida))}</button></div>`);
        $("rebaixar-contradito").addEventListener("click", () => {
          document.querySelector(`[data-priority="${contra.prioridade_sugerida}"]`)?.click();
          $("justificativa").placeholder = "Ex.: liguei para a pessoa; marcou SIM por engano, nega o sinal agora.";
          $("justificativa").scrollIntoView({ block: "center" }); $("justificativa").focus();
        });
      }
    }
    $("form-reclassificar").addEventListener("submit", async (event) => {
      event.preventDefault();
      if (!selected || changing || !current) return;
      const justification = $("justificativa").value.trim();
      const lowering = priorities.indexOf(selected) > priorities.indexOf(current.decisao.prioridade);
      if (lowering && justification.length < 10) { feedback("reclassificar-mensagem", "Para baixar a prioridade, escreva uma justificativa com pelo menos 10 caracteres.", "error"); $("justificativa").focus(); return; }
      if (!$("usuario").value.trim()) { feedback("reclassificar-mensagem", "Informe sua identificação sintética.", "error"); return; }
      changing = true;
      $("confirmar-prioridade").disabled = true;
      document.querySelectorAll("[data-priority]").forEach((button) => { button.disabled = true; });
      feedback("reclassificar-mensagem", "Registrando reclassificação…");
      try {
        const result = await api(`/api/acolhe/${encodeURIComponent(current.id)}/reclassificar`, { nova_prioridade: selected, justificativa: justification || null, papel: $("papel").value, usuario: $("usuario").value.trim() });
        // A resposta confirma a gravação mesmo se uma consulta posterior ficar indisponível.
        current.decisao.prioridade = result.para;
        current.historico = [...(current.historico || []), { de: result.de, para: result.para, baixou: result.baixou, papel: $("papel").value, justificativa: justification }];
        render(current);
        $("justificativa").value = "";
        feedback("reclassificar-mensagem", `Prioridade atualizada: ${priorityName(result.de)} → ${priorityName(result.para)}. Registro #${result.registro}.`, "success");
      } catch (error) {
        feedback("reclassificar-mensagem", error.message, "error");
        $("confirmar-prioridade").disabled = false;
      } finally { changing = false; document.querySelectorAll("[data-priority]").forEach((button) => { button.disabled = false; }); }
    });
    await selectCase("caso-mensagem", render);
  }

  function readAgenda() {
    try {
      const value = JSON.parse(localStorage.getItem(agendaKey) || "{}");
      return value && typeof value === "object" && !Array.isArray(value) ? value : {};
    } catch { return {}; }
  }
  function agendaHTML(id) {
    const entry = readAgenda()[id];
    return entry?.date ? `<div class="note small"><strong>Check-in simulado neste navegador</strong><p>${esc(dateText(entry.date))}${entry.note ? ` · ${esc(entry.note)}` : ""}</p></div>` : "";
  }
  async function initTeleconsultation() {
    await window.AcolheTele({ $, api, esc, feedback, caseURL, dateText, badge, places, iaWarning, warningsHTML, reasonsHTML, gapsHTML, factsHTML, selectCase, readAgenda, agendaHTML, agendaKey });
  }

  async function initFollowup() {
    let loading = false;
    let auditLoading = false;
    let itemMap = new Map();
    const results = new Map();
    async function audit() {
      if (auditLoading) return;
      auditLoading = true;
      $("atualizar-auditoria").disabled = true;
      feedback("auditoria-mensagem", "Conferindo cadeia de hash…");
      try {
        const response = await api("/api/auditoria");
        $("auditoria-integridade").innerHTML = `<div class="audit-integrity${response.integro ? "" : " broken"}">${response.integro ? "✓ Cadeia de hash íntegra" : "! Cadeia de hash com falha de integridade"}</div>`;
        const records = (response.registros || []).slice(-30).reverse();
        $("auditoria-registros").innerHTML = records.length ? records.map((record) => `<article class="audit-entry"><strong>${esc(auditLabels[record.evento || record.acao] || (record.evento || record.acao || "Registro").replaceAll("_", " "))}</strong><p>${esc(dateText(record.quando || record.criado))} · ${esc(record.usuario || "sistema")}</p><code>Hash: ${esc(record.hash || "não informado")}</code><details><summary>Ver metadados do registro</summary><pre>${esc(JSON.stringify(record, null, 2))}</pre></details></article>`).join("") : '<p class="small muted">Nenhum registro de auditoria.</p>';
        feedback("auditoria-mensagem", `Atualizado às ${new Date().toLocaleTimeString("pt-BR")}.`);
      } catch (error) { feedback("auditoria-mensagem", `${error.message} A integridade não foi verificada nesta tentativa.`, "error"); $("auditoria-integridade").replaceChildren(); }
      finally { auditLoading = false; $("atualizar-auditoria").disabled = false; }
    }
    async function loadCases() {
      if (loading) return;
      loading = true;
      $("atualizar-acompanhamento").disabled = true;
      try {
        const items = await api("/api/acolhe/fila");
        itemMap = new Map(items.map((item, index) => [String(index), item]));
        $("acompanhamento-lista").innerHTML = items.length ? items.map((item, index) => `<article class="queue-card ${priorities.includes(item.prioridade) ? item.prioridade : ""}" data-case-index="${index}"><div class="queue-card-top"><h3><a href="${esc(caseURL("caso", item.id))}">Caso #${esc(item.id)}</a></h3>${badge(item.prioridade)}</div><p class="small muted">${esc(places[item.local] || item.local)} · ${esc(authors[item.quem_preenche] || item.quem_preenche)}</p>${agendaHTML(item.id)}<div class="follow-detail"><label for="detalhe-${index}">Detalhe do check-in (opcional, sintético)</label><input id="detalhe-${index}" maxlength="500" placeholder="Ex.: dificuldade de transporte"></div><div class="checkin-actions" role="group" aria-label="Simular check-in do caso ${esc(item.id)}">${Object.entries(checkins).map(([key, label]) => `<button type="button" class="secondary" data-checkin="${key}">${esc(label)}</button>`).join("")}</div><p class="feedback${results.has(item.id) ? " success" : ""}" data-checkin-result role="status" aria-live="polite">${esc(results.get(item.id) || "")}</p></article>`).join("") : '<div class="empty"><h3>Nenhum caso para acompanhar</h3><p>Crie casos sintéticos para experimentar os check-ins.</p><a href="index.html">Carregar demonstração →</a></div>';
        feedback("acompanhar-mensagem", `${items.length} caso(s) · Todos os botões simulam respostas e registram a ação na API.`);
      } catch (error) { feedback("acompanhar-mensagem", `${error.message} Use Atualizar painel para tentar novamente.`, "error"); }
      finally { loading = false; $("atualizar-acompanhamento").disabled = false; }
    }
    $("acompanhamento-lista").addEventListener("click", async (event) => {
      const button = event.target.closest("[data-checkin]");
      if (!button) return;
      const card = button.closest("[data-case-index]");
      const item = itemMap.get(card.dataset.caseIndex);
      if (!item || card.dataset.pending === "true") return;
      const resultNode = card.querySelector("[data-checkin-result]");
      const response = button.dataset.checkin;
      card.dataset.pending = "true";
      // Mantém os índices de casos estáveis durante a gravação.
      $("atualizar-acompanhamento").disabled = true;
      card.querySelectorAll("button").forEach((b) => { b.disabled = true; });
      resultNode.className = "feedback";
      resultNode.textContent = "Registrando check-in…";
      try {
        const result = await api(`/api/acolhe/${encodeURIComponent(item.id)}/checkin`, { resposta: response, detalhe: card.querySelector("input").value.trim() || null });
        const message = `${checkins[response]}: ${actions[result.acao] || result.acao}`;
        results.set(item.id, message);
        resultNode.className = "feedback success";
        resultNode.textContent = message;
        if (result.acao === "volta_para_fila_prioritario" && priorities.indexOf(item.prioridade) > 1) {
          item.prioridade = "prioritario";
          card.className = "queue-card prioritario";
          card.querySelector(".badge").outerHTML = badge("prioritario");
        }
        await audit();
      } catch (error) { resultNode.className = "feedback error"; resultNode.textContent = error.message; }
      finally {
        delete card.dataset.pending;
        card.querySelectorAll("button").forEach((b) => { b.disabled = false; });
        $("atualizar-acompanhamento").disabled = !!document.querySelector('[data-pending="true"]');
      }
    });
    $("atualizar-acompanhamento").addEventListener("click", async () => { if (!document.querySelector('[data-pending="true"]')) await Promise.all([loadCases(), audit()]); });
    $("atualizar-auditoria").addEventListener("click", audit);
    await Promise.all([loadCases(), audit()]);
  }

  header();
  const initialize = { inicio: initDemo, paciente: initPatient, fila: initQueue, caso: initReview, teleconsulta: initTeleconsultation, acompanhamento: initFollowup }[page];
  if (initialize) initialize().catch((error) => {
    // Última proteção para falhas inesperadas sem apagar o restante da navegação.
    const message = document.createElement("p");
    message.className = "feedback error";
    message.setAttribute("role", "alert");
    message.textContent = `Não foi possível abrir esta tela. Atualize a página para tentar novamente. ${error.message}`;
    $("conteudo").prepend(message);
  });
})();
