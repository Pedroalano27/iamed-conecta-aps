/* Orientações v2. O servidor é a autoridade sobre aprovação, versão e entrega. */
"use strict";
window.AcolheTele = async function ({ $, api, esc, feedback, caseURL, dateText, badge, places, sessaoAtual, iaWarning, warningsHTML, reasonsHTML, gapsHTML, factsHTML, selectCase, readAgenda, agendaHTML, agendaKey }) {
  let current, draft, segments = [], busy = false, expiry, editedSinceApproval = false;
  const keys = new Map();
  const labels = { rascunho: "Rascunho", em_revisao: "Em revisão", aprovado: "Aprovado", envio_pendente: "Envio pendente", enviado: "Enviado", falha_envio: "Falha de envio" };
  const types = { decisao: "Decisão", orientacao: "Orientação", retorno: "Retorno", sinal_alerta: "Sinal de alerta", proximo_passo: "Próximo passo" };
  const dialog = $("confirmacao-modal");
  const speakers = { medico: "Médico(a)", médico: "Médico(a)", enfermeiro: "Enfermeiro(a)", enfermeira: "Enfermeiro(a)", profissional: "Profissional de saúde", paciente: "Paciente", acompanhante: "Acompanhante", incerto: "Pessoa não identificada" };
  const speakerName = value => speakers[value?.toLowerCase()] || "Pessoa não identificada";
  const sourceName = item => item.segmento === "n1" ? "Notas do profissional"
    : ["transcricao", "transcrição"].includes(item.fonte?.toLowerCase()) ? "Transcrição da consulta" : "Origem não identificada";
  const hasPending = () => $("orient-texto").value.includes("[PENDENTE");
  function approved() {
    return !editedSinceApproval && !!draft?.aprovacao && draft.aprovacao.versao === draft.versao && $("orient-texto").value === draft.texto_atual;
  }
  function state(value) {
    $("orient-estado").textContent = labels[value] || value;
    $("orient-etapas").querySelectorAll("[data-state]").forEach(node => {
      if (node.dataset.state === value) node.setAttribute("aria-current", "step"); else node.removeAttribute("aria-current");
    });
  }
  function controls() {
    const hasApproval = approved();
    const pendingMarkers = hasPending();
    $("orient-salvar").disabled = busy || !draft;
    $("orient-aprovar").disabled = busy || !draft || !$("declaracao").checked || !$("orient-texto").value.trim() || pendingMarkers;
    $("orient-restricao").hidden = !pendingMarkers;
    ["orient-enviar", "orient-falha", "copiar-pec"].forEach(id => { $(id).disabled = busy || !hasApproval; });
    $("descartar-trechos").disabled = busy || !draft?.trechos_retidos;
    $("gerar-orientacoes").disabled = busy || !current;
    ["orient-texto", "notas-medico", "concordancia", "carregar-transcricao", "nova-entrada", "declaracao"].forEach(id => { $(id).disabled = busy; });
  }
  function setBusy(value) { busy = value; controls(); }
  function clearTranscript(message) {
    clearTimeout(expiry); segments = [];
    $("transcricao-segmentos").replaceChildren(); $("simulacao-aviso").hidden = true;
    $("transcricao-status").textContent = message;
  }
  function render(value) {
    draft = value;
    feedback("orient-aprovar-mensagem", "");
    editedSinceApproval = false;
    $("rascunho-painel").hidden = false;
    $("rascunho-id").textContent = `Rascunho #${draft.id} · versão ${draft.versao}`;
    $("orient-texto").value = draft.texto_atual || "";
    $("declaracao").checked = false;
    $("itens-orientacoes").innerHTML = (draft.itens || []).map(item => `<article class="field-card ${item.status === "bloqueado" ? "blocked" : ""}"><h3>${esc(types[item.tipo] || item.tipo)} ${item.status === "bloqueado" ? "— Bloqueado" : ""}</h3><p>${esc(item.texto_paciente)}</p><p class="small">Quem falou: ${esc(speakerName(item.falante))}<br>Origem: ${esc(sourceName(item))}${item.segmento ? ` (trecho ${esc(item.segmento)})` : ""}</p>${item.status === "bloqueado" ? `<ul class="error">${(item.problemas || []).map(p => `<li>${esc(p)}</li>`).join("")}</ul>` : ""}${item.evidencia ? `<details><summary>Conferir trecho de origem</summary><blockquote>${esc(item.evidencia)}</blockquote><p class="small muted">Uma citação existente não garante interpretação correta. Confira também o falante.</p></details>` : '<p class="small muted">Trecho de origem indisponível ou descartado.</p>'}</article>`).join("") || '<p>Sem itens organizados pela IA. Escreva e revise o texto final.</p>';
    $("orient-pendencias").innerHTML = (draft.pendencias || []).length ? `<div class="warning"><h3>Pendências para revisão</h3><p>Resolva, remova ou trate cada pendência no texto final. Marcadores [PENDENTE: …] impedem a aprovação.</p><ul>${draft.pendencias.map(p => `<li>${esc(p.descricao)}<span class="source">Segmento: ${esc(p.segmento || "não informado")} · Origem: ${esc(p.origem || "geração")}</span>${p.trecho ? `<details><summary>Conferir trecho da pendência</summary><blockquote>${esc(p.trecho)}</blockquote></details>` : ""}</li>`).join("")}</ul></div>` : '<p class="small muted">Sem pendências apontadas pelo gerador. A revisão integral continua obrigatória.</p>';
    $("trechos-status").textContent = draft.trechos_retidos ? "Trechos de origem retidos temporariamente para revisão. Descarte ao encerrá-la." : "Trechos de origem descartados pela aplicação. O documento final aprovado permanece disponível.";
    const ap = draft.aprovacao;
    $("aprovadas-painel").hidden = !approved();
    $("aprovadas-texto").textContent = ap ? draft.texto_atual : "";
    $("aprovadas-carimbo").textContent = ap ? `Orientações assistidas por IA, revisadas e aprovadas por ${ap.medico} em ${dateText(ap.quando)} · versão ${ap.versao}` : "";
    $("copia-manual").hidden = true; $("texto-pec").value = "";
    state(draft.estado); controls();
  }
  async function openDraft(id) {
    const value = await api(`/api/orientacoes/${encodeURIComponent(id)}`);
    render(value);
    $("transcricao-conteudo").hidden = true;
    $("transcricao-status").textContent = "transcrição integral descartada pela aplicação";
  }
  $("carregar-transcricao").onclick = async () => {
    if (busy) return;
    setBusy(true);
    try {
      const demo = await api("/static/acolhe/demo_teleconsulta.json");
      if (!Array.isArray(demo.segmentos) || !demo.segmentos.every(s => typeof s.id === "string" && typeof s.falante === "string" && typeof s.texto === "string")) throw new Error("A transcrição de demonstração não está no formato esperado.");
      clearTranscript(""); segments = demo.segmentos;
      $("simulacao-aviso").hidden = false;
      $("demo-aviso").textContent = demo.aviso || "Somente conversa sintética encenada.";
      $("transcricao-segmentos").innerHTML = segments.map(s => `<p><strong>${esc(speakerName(s.falante))} (trecho ${esc(s.id)})</strong><br>${esc(s.texto)}</p>`).join("");
      // Material não enviado expira nesta sessão; nada clínico vai para localStorage.
      expiry = setTimeout(() => clearTranscript("A transcrição temporária expirou após 15 minutos. Carregue uma nova entrada autorizada para gerar."), 15 * 60000);
      feedback("orient-mensagem", "Simulação carregada. Confira a concordância dos participantes antes de usar a transcrição.");
    } catch (error) { feedback("orient-mensagem", error.message, "error"); }
    finally { setBusy(false); }
  };
  $("concordancia").onchange = () => {
    if (!$("concordancia").checked && segments.length) clearTranscript("Transcrição retirada. A consulta pode seguir com notas manuais.");
  };
  $("nova-entrada").onclick = () => {
    clearTranscript(""); $("concordancia").checked = false;
    $("transcricao-conteudo").hidden = false; $("notas-medico").value = ""; $("concordancia").focus();
  };
  $("gerar-orientacoes").onclick = async () => {
    if (busy || !current) return;
    if (segments.length && !$("concordancia").checked) { feedback("orient-mensagem", "A transcrição só pode ser usada com a concordância dos participantes. Marque a caixa ou retire a transcrição e use notas manuais.", "error"); $("concordancia").focus(); return; }
    if (!segments.length && !$("notas-medico").value.trim()) { feedback("orient-mensagem", "Carregue uma transcrição autorizada ou escreva notas do profissional.", "error"); $("notas-medico").focus(); return; }
    setBusy(true); feedback("orient-mensagem", "Gerando rascunho para revisão médica…");
    try {
      const value = await api(`/api/acolhe/${encodeURIComponent(current.id)}/orientacoes`, { participantes_concordam: $("concordancia").checked, segmentos: segments, notas_medico: $("notas-medico").value.trim() });
      render(value);
      clearTranscript("transcrição integral descartada pela aplicação");
      $("notas-medico").value = ""; $("transcricao-conteudo").hidden = true; $("manual-painel").hidden = true; $("manual-texto").value = "";
      $("rascunho-titulo").focus();
      // GET também registra que o rascunho foi aberto para revisão.
      try { await openDraft(value.id); } catch (error) { feedback("orient-mensagem", `Rascunho gerado. ${error.message}`, "error"); return; }
      feedback("orient-mensagem", "Rascunho gerado e aberto para revisão. Ainda não foi enviado.", "success");
    } catch (error) {
      feedback("orient-mensagem", error.message, "error");
      if (error.status === 503) {
        $("manual-painel").hidden = false;
        $("manual-texto").value = $("notas-medico").value;
        $("manual-texto").focus();
      }
    } finally { setBusy(false); }
  };
  $("manual-usar-notas").onclick = () => {
    $("notas-medico").value = $("manual-texto").value;
    $("transcricao-conteudo").hidden = false;
    clearTranscript("Notas manuais selecionadas; nenhuma transcrição será enviada.");
    $("notas-medico").focus();
    feedback("orient-mensagem", "Notas manuais prontas. Você pode tentar gerar novamente quando a IA estiver disponível.");
  };
  $("orient-texto").oninput = () => {
    // Desfazer a digitação também exige nova aprovação explícita nesta interface.
    editedSinceApproval = true;
    feedback("orient-aprovar-mensagem", "");
    $("declaracao").checked = false;
    $("aprovadas-painel").hidden = true;
    $("copia-manual").hidden = true; $("texto-pec").value = "";
    state("em_revisao"); controls();
    feedback("orient-mensagem", "Texto alterado. Salve e aprove a versão final antes de enviar ou copiar para o PEC.");
  };
  $("declaracao").onchange = controls;
  $("orient-salvar").onclick = async () => {
    if (busy || !draft) return;
    const wasEdited = editedSinceApproval;
    setBusy(true);
    try {
      render(await api(`/api/orientacoes/${encodeURIComponent(draft.id)}/salvar`, { texto: $("orient-texto").value }));
      // Mesmo ao desfazer a edição, salvar não equivale a confirmar a revisão.
      if (wasEdited && draft.aprovacao) {
        editedSinceApproval = true; $("aprovadas-painel").hidden = true; state("em_revisao"); controls();
      }
      feedback("orient-mensagem", approved() ? "Salvo. A aprovação desta versão permanece registrada pelo servidor." : "Salvo em revisão. É necessária nova aprovação para enviar.", "success");
    } catch (error) { feedback("orient-mensagem", error.message, "error"); }
    finally { setBusy(false); }
  };
  function closeModal() { dialog.close(); $("orient-aprovar").focus(); }
  function showModal(message) {
    $("confirmacao-mensagem").textContent = message;
    dialog.showModal(); $("confirmacao-voltar").focus();
  }
  $("confirmacao-voltar").onclick = () => { closeModal(); feedback("orient-aprovar-mensagem", "Confirmação cancelada. O rascunho continua sem nova aprovação e sem envio."); };
  dialog.addEventListener("cancel", event => { event.preventDefault(); $("confirmacao-voltar").click(); });
  // Complementa o isolamento nativo do dialog e mantém a navegação de teclado dentro dele.
  dialog.addEventListener("keydown", event => {
    if (event.key !== "Tab") return;
    const first = $("confirmacao-voltar"), last = $("confirmacao-aceitar");
    if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
    else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
  });
  function approvalError(message) {
    feedback("orient-aprovar-mensagem", message, "error");
    $("orient-aprovar-mensagem").focus();
  }
  async function approve(reinforced = false) {
    if (busy || !draft || hasPending()) return;
    if (!$("declaracao").checked) { approvalError("Declare a revisão integral antes de aprovar."); return; }
    feedback("orient-aprovar-mensagem", "");
    setBusy(true);
    let modalMessage, failure;
    try {
      render(await api(`/api/orientacoes/${encodeURIComponent(draft.id)}/aprovar`, { texto: $("orient-texto").value, declaracao: true, confirmacao_reforcada: reinforced }));
      feedback("orient-aprovar-mensagem", "Versão aprovada pelo médico. Use Enviar ao paciente para registrar a entrega simulada.", "success");
    } catch (error) {
      if (error.status === 409 && error.detail?.requer_confirmacao_reforcada) modalMessage = error.detail.mensagem;
      else failure = error.message;
    } finally { setBusy(false); }
    if (modalMessage) showModal(modalMessage);
    else if (failure) approvalError(failure);
    else $("orient-aprovar-mensagem").focus();
  }
  $("orient-aprovar").onclick = () => approve();
  $("confirmacao-aceitar").onclick = () => { closeModal(); return approve(true); };
  function idempotencyKey() {
    // Só identificadores são persistidos; a mesma versão reutiliza a chave após recarga.
    const storageKey = `acolhe-envio:${draft.id}:${draft.aprovacao.versao}`;
    if (!keys.has(storageKey)) {
      let saved;
      try { saved = sessionStorage.getItem(storageKey); } catch { /* Mapa em memória é a alternativa. */ }
      keys.set(storageKey, saved || (window.crypto?.randomUUID ? crypto.randomUUID() : `${Date.now()}-${Math.random().toString(36).slice(2)}`));
      try { sessionStorage.setItem(storageKey, keys.get(storageKey)); } catch { /* Não bloqueia o envio. */ }
    }
    return keys.get(storageKey);
  }
  async function send(failure) {
    if (busy || !approved()) return;
    const key = idempotencyKey();
    setBusy(true); state("envio_pendente");
    feedback("orient-mensagem", "Envio pendente: aguardando confirmação do serviço…");
    try {
      const response = await api(`/api/orientacoes/${encodeURIComponent(draft.id)}/enviar`, { chave_idempotencia: key, simular_falha: failure });
      draft.estado = response.estado; state(response.estado);
      feedback("orient-mensagem", response.estado === "enviado" ? `Versão ${response.versao} enviada na simulação. Repetir o clique reutiliza a mesma chave e não duplica o envio.` : "Falha de envio. A versão continua aprovada, mas não foi entregue. Tente Enviar ao paciente novamente.", response.estado === "enviado" ? "success" : "error");
      // Prévia do aviso que o paciente recebe: só avisa que há orientação nova, sem conteúdo clínico (o texto fica no link).
      const aviso = $("aviso-simulado");
      if (aviso) {
        aviso.hidden = !response.aviso_simulado;
        if (response.aviso_simulado) aviso.innerHTML = `<h3>Aviso ao paciente · ${esc(response.aviso_simulado.canal)}</h3><p>${esc(response.aviso_simulado.texto)}</p><p class="small muted">O conteúdo clínico não vai na mensagem: o paciente lê as orientações no link do atendimento.</p>`;
      }
    } catch (error) { state(draft.estado); feedback("orient-mensagem", `${error.message} A entrega não foi confirmada. Tente novamente com a mesma chave.`, "error"); }
    finally { setBusy(false); }
  }
  $("orient-enviar").onclick = () => send(false);
  $("orient-falha").onclick = () => send(true);
  $("copiar-pec").onclick = async () => {
    if (busy || !approved()) return;
    const ap = draft.aprovacao;
    const text = `${draft.texto_atual}\n\nOrientações assistidas por IA, revisadas e aprovadas por ${ap.medico} em ${dateText(ap.quando)}\nVersão ${ap.versao} · caso sintético #${current.id}\nSIGTAP 03.01.01.025-0 — teleconsulta na APS`;
    try {
      if (!navigator.clipboard?.writeText) throw new Error("manual");
      await navigator.clipboard.writeText(text);
      feedback("orient-mensagem", "Versão aprovada copiada. Confira e registre no PEC.", "success");
    } catch {
      $("texto-pec").value = text; $("copia-manual").hidden = false;
      $("texto-pec").focus(); $("texto-pec").select();
      feedback("orient-mensagem", "A cópia automática não está disponível. Selecione o texto aprovado abaixo e copie com Ctrl+C.");
    }
  };
  $("descartar-trechos").onclick = async () => {
    if (busy || !draft?.trechos_retidos) return;
    // Não sobrescreve edições ainda não salvas ao atualizar os metadados do descarte.
    const unsavedText = $("orient-texto").value;
    const changed = unsavedText !== draft.texto_atual || editedSinceApproval;
    setBusy(true);
    try {
      render(await api(`/api/orientacoes/${encodeURIComponent(draft.id)}/descartar-trechos`, {}));
      if (changed) { $("orient-texto").value = unsavedText; $("orient-texto").oninput(); }
      feedback("orient-mensagem", "Trechos descartados pela aplicação. A versão aprovada é preservada. O descarte local não comprova exclusão em provedores.", "success");
    } catch (error) { feedback("orient-mensagem", `Não foi possível confirmar o descarte. ${error.message}`, "error"); }
    finally { setBusy(false); }
  };
  // Sala de vídeo: o servidor sorteia o nome (sem dado do paciente); o paciente entra pelo link "Meu atendimento".
  const jitsi = window.AcolheJitsi;
  const SEM_VIDEO = "Sala de vídeo indisponível. Faça o contato por telefone.";
  function videoUI(aberta) { $("video-abrir").hidden = aberta; $("video-encerrar").hidden = !aberta; }
  function videoReset() { jitsi?.fechar({ silencioso: true, restaurarFoco: false }); $("video-palco").replaceChildren(); videoUI(false); feedback("video-status", ""); }
  $("video-abrir").onclick = async () => {
    if (!current) return;
    if (!jitsi) { feedback("video-status", SEM_VIDEO, "error"); return; }
    $("video-abrir").disabled = true;
    feedback("video-status", "Abrindo a sala…");
    try {
      const { sala } = await api(`/api/acolhe/${encodeURIComponent(current.id)}/sala`, {});
      const r = await jitsi.abrir($("video-palco"), {
        sala, nomeExibicao: "Médico(a)", tituloIframe: "Sala de vídeo da teleconsulta", elementoRetornoFoco: $("video-abrir"),
        onEvento: (tipo, d) => {
          if (tipo === "saiu") { videoUI(false); feedback("video-status", "Você saiu da sala. Ela continua aberta para o paciente até você encerrar."); $("video-encerrar").hidden = false; }
          else if (tipo === "erro") feedback("video-status", d.mensagem, "error");
        }
      });
      if (r.ok) { videoUI(true); feedback("video-status", "Sala aberta. O paciente entra pelo link \"Meu atendimento\", no botão \"Entrar na consulta por vídeo\".", "success"); }
      else feedback("video-status", SEM_VIDEO, "error");
    } catch (error) { feedback("video-status", error.message, "error"); }
    finally { $("video-abrir").disabled = false; }
  };
  $("video-encerrar").onclick = async () => {
    if (!current) return;
    videoReset();
    try { await api(`/api/acolhe/${encodeURIComponent(current.id)}/sala/encerrar`, {}); feedback("video-status", "Sala encerrada. Ela não aparece mais no link do paciente."); }
    catch (error) { feedback("video-status", error.message, "error"); }
    $("video-abrir").focus();
  };
  window.addEventListener("pagehide", () => jitsi?.fechar({ silencioso: true, restaurarFoco: false }));
  $("form-agendar").onsubmit = event => {
    event.preventDefault(); if (!current) return;
    const date = new Date($("checkin-data").value);
    if (Number.isNaN(date.getTime()) || date.getTime() <= Date.now()) { feedback("agenda-mensagem", "Escolha data e horário futuros.", "error"); return; }
    try {
      const agenda = readAgenda(); agenda[current.id] = { date: date.toISOString(), note: $("checkin-nota").value.trim() };
      localStorage.setItem(agendaKey, JSON.stringify(agenda));
      feedback("agenda-mensagem", "Check-in simulado salvo neste navegador. Nenhuma mensagem será enviada.", "success");
    } catch { feedback("agenda-mensagem", "Não foi possível salvar o check-in neste navegador.", "error"); }
  };
  window.addEventListener("pagehide", () => clearTranscript(""));
  await selectCase("tele-mensagem", async item => {
    if (current?.id !== item.id) videoReset();  // trocar de caso nunca leva a sala aberta junto
    current = item; $("tele-conteudo").hidden = false;
    $("tele-perfil").textContent = `Perfil da sessão: ${sessaoAtual()?.nome || "equipe"}.`;
    const d = item.decisao || {};
    $("tele-revisar").href = caseURL("caso", item.id);
    $("tele-resumo").innerHTML = `<p><strong>Caso #${esc(item.id)}</strong> ${badge(d.prioridade)}</p><p>Local sugerido: ${esc(places[d.local] || d.local)}</p>${!d.elegivel_teleconsulta ? '<div class="warning">Teleconsulta não liberada pela regra atual. Avalie o encaminhamento profissionalmente.</div>' : '<p>Elegibilidade sujeita à avaliação profissional.</p>'}<details class="tele-context"><summary>Relato, justificativa e confirmações</summary><p class="summary-text">${esc(item.relato_mascarado || item.extracao?.texto || "Relato não informado; coletar manualmente.")}</p>${iaWarning(item)}${warningsHTML(d.avisos)}${reasonsHTML(d.motivos, item)}<h3>Lacunas e contradições</h3>${gapsHTML(d.lacunas)}<h3>Confirmações factuais</h3>${factsHTML(item)}</details>${agendaHTML(item.id)}`;
    const local = new Date(Date.now() - new Date().getTimezoneOffset() * 60000);
    $("checkin-data").min = local.toISOString().slice(0, 16);
    const saved = readAgenda()[item.id];
    if (saved?.date && !Number.isNaN(new Date(saved.date).getTime())) {
      const date = new Date(saved.date); $("checkin-data").value = new Date(date.getTime() - date.getTimezoneOffset() * 60000).toISOString().slice(0, 16); $("checkin-nota").value = saved.note || "";
    }
    if (item.rascunhos?.length) {
      try { await openDraft(item.rascunhos[item.rascunhos.length - 1]); }
      catch (error) { feedback("orient-mensagem", error.message, "error"); }
    }
    controls();
  });
};
