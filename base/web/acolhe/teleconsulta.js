/* Orientações v2. O servidor é a autoridade sobre aprovação, versão e entrega. */
"use strict";
window.AcolheTele = async function ({ $, api, esc, feedback, caseURL, dateText, badge, places, sessaoAtual, iaWarning, warningsHTML, reasonsHTML, gapsHTML, factsHTML, selectCase, agendaHTML, renderPreConsulta = () => {} }) {
  let current, draft, segments = [], busy = false, expiry, editedSinceApproval = false;
  const keys = new Map();
  const labels = { rascunho: "Rascunho", em_revisao: "Em revisão", aprovado: "Aprovado", envio_pendente: "Publicando", enviado: "Publicado", falha_envio: "Falha ao publicar" };
  const types = { decisao: "Decisão", orientacao: "Orientação", retorno: "Retorno", sinal_alerta: "Sinal de alerta", proximo_passo: "Próximo passo" };
  const dialog = $("confirmacao-modal");
  const speakers = { medico: "Médico(a)", médico: "Médico(a)", enfermeiro: "Enfermeiro(a)", enfermeira: "Enfermeiro(a)", profissional: "Profissional de saúde", paciente: "Paciente", acompanhante: "Acompanhante", sistema: "Sistema (regra clínica)", incerto: "Pessoa não identificada" };
  const speakerName = value => speakers[value?.toLowerCase()] || "Pessoa não identificada";
  const sourceName = item => item.fonte === "regra_cfm_2314" ? "Regra automática · Resolução CFM nº 2.314/2022"
    : item.segmento === "n1" ? "Notas do profissional"
    : ["transcricao", "transcrição"].includes(item.fonte?.toLowerCase()) ? "Transcrição da consulta" : "Origem não identificada";
  const hasPending = () => $("orient-texto").value.includes("[PENDENTE");
  function approved() {
    return !editedSinceApproval && !!draft?.aprovacao && draft.aprovacao.versao === draft.versao && $("orient-texto").value === draft.texto_atual;
  }
  function state(value) {
    $("orient-estado").textContent = labels[value] || value;
    avisoVisibilidade(value);
    $("orient-etapas").querySelectorAll("[data-state]").forEach(node => {
      if (node.dataset.state === value) node.setAttribute("aria-current", "step"); else node.removeAttribute("aria-current");
    });
  }
  function avisoVisibilidade(value = draft?.estado) {  // o médico sempre sabe se o paciente já vê o texto
    const aviso = $("orient-visibilidade-aviso");
    if (aviso && draft) {
      const publicado = value === "enviado";
      const aprovado = !publicado && approved();
      aviso.className = `tele-visibility-banner ${publicado ? "is-published" : aprovado ? "is-approved-waiting" : "is-hidden-patient"}`;
      aviso.innerHTML = publicado ? "<strong>Publicado.</strong> O paciente vê esta versão no link Meu atendimento."
        : aprovado ? "<strong>Aprovado, ainda não publicado.</strong> Clique em \"Publicar no Meu atendimento\" para o paciente ver."
        : "<strong>O paciente ainda não vê isto.</strong> Revise, aprove e clique em \"Publicar no Meu atendimento\" para liberar no link do paciente.";
    }
  }
  function setButtonBusy(id, isBusy, busyLabel, idleLabel) {
    const node = $(id);
    if (!node) return;
    if (isBusy) {
      node.setAttribute("aria-busy", "true");
      if (busyLabel) node.textContent = busyLabel;
    } else {
      node.removeAttribute("aria-busy");
      if (idleLabel) node.textContent = idleLabel;
    }
  }
  function controls() {
    if (draft && draft.estado !== "enviado") avisoVisibilidade();
    const hasApproval = approved();
    const pendingMarkers = hasPending();
    const hasText = Boolean($("orient-texto").value.trim());
    const declared = $("declaracao").checked;
    $("orient-salvar").disabled = busy || !draft;
    $("orient-aprovar").disabled = busy || !draft || !declared || !hasText || pendingMarkers;
    $("orient-restricao").hidden = !pendingMarkers;
    const hint = $("orient-aprovar-dica");
    if (hint) {
      hint.textContent = !draft || busy || pendingMarkers
        ? ""
        : !hasText
          ? "Escreva o texto final das orientações acima para liberar a aprovação."
          : !declared
            ? "Marque a declaração de revisão integral acima para liberar o botão Aprovar."
            : "";
    }
    const temOrientPub = Boolean(current?.orientacao_enviada?.texto);
    $("orient-enviar").disabled = busy || !hasApproval;
    $("copiar-pec").disabled = busy || !(hasApproval || temOrientPub);
    const emailBtn = $("orient-email");
    if (emailBtn) {  // e-mail com o link (porta do PR #6): só com e-mail cadastrado no acolhimento
      const email = current?.identificacao?.email;
      const pub = current?.orientacao_enviada;
      const publicada = draft && pub?.rascunho === draft.id && pub.versao === draft.versao ? pub : null;
      emailBtn.disabled = busy || !hasApproval || !email || Boolean(publicada?.email_enviado_em);
      if (!busy) emailBtn.textContent = publicada?.email_enviado_em ? "Link enviado por e-mail" : publicada ? "Enviar link por e-mail" : "Publicar e enviar link por e-mail";
      $("orient-email-dica").textContent = email
        ? (publicada?.email_enviado_em ? `Enviado para ${email} em ${dateText(publicada.email_enviado_em)}.` : `O link será enviado para ${email}.`)
        : "Para enviar por e-mail, o e-mail precisa ter sido informado no acolhimento.";
    }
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
  function sincronizarGridRascunhos() {
    const temResumo = Boolean($("resumo-consulta-painel") && !$("resumo-consulta-painel").hidden);
    const temOrient = Boolean($("rascunho-painel") && !$("rascunho-painel").hidden);
    if ($("rascunhos-consulta-grid")) {
      $("rascunhos-consulta-grid").classList?.toggle("has-both", temResumo && temOrient);
    }
    if (temResumo && temOrient && $("rascunhos-consulta-bloco")) {
      $("rascunhos-consulta-bloco").hidden = false;
    }
  }
  function render(value) {
    draft = value;
    feedback("orient-aprovar-mensagem", "");
    feedback("aprovadas-mensagem", "");
    editedSinceApproval = false;
    $("rascunho-painel").hidden = false;
    $("rascunho-id").textContent = `Rascunho #${draft.id} · versão ${draft.versao}`;
    $("orient-texto").value = draft.texto_atual || "";
    $("declaracao").checked = false;
    const btnVerTransc = segId => (segId && ultimosSegmentosConsulta.some(s => s.id === segId))
      ? `<button type="button" class="text-button" data-ir-trecho="${esc(segId)}">Ver na transcrição</button>`
      : "";
    $("itens-orientacoes").innerHTML = (draft.itens || []).map(item => `<article class="field-card ${item.status === "bloqueado" ? "blocked" : ""}"><h3>${esc(types[item.tipo] || item.tipo)} ${item.status === "bloqueado" ? "— Bloqueado" : ""}</h3><p>${esc(item.texto_paciente)}</p><p class="small">Quem falou: ${esc(speakerName(item.falante))}<br>Origem: ${esc(sourceName(item))}${item.segmento ? ` (trecho ${esc(item.segmento)})` : ""}</p>${item.status === "bloqueado" ? `<ul class="error">${(item.problemas || []).map(p => `<li>${esc(p)}</li>`).join("")}</ul>` : ""}${item.evidencia ? `<details><summary>Conferir trecho de origem</summary><blockquote>${esc(item.evidencia)}</blockquote>${btnVerTransc(item.segmento)}<p class="small muted">Uma citação existente não garante interpretação correta. Confira também o falante.</p></details>` : '<p class="small muted">Trecho de origem indisponível ou descartado.</p>'}</article>`).join("") || '<p>Sem itens organizados pela IA. Escreva e revise o texto final.</p>';
    $("orient-pendencias").innerHTML = (draft.pendencias || []).length ? `<div class="warning"><h3>Pendências para revisão</h3><p>Resolva, remova ou trate cada pendência no texto final. Marcadores [PENDENTE: …] impedem a aprovação.</p><ul>${draft.pendencias.map(p => `<li>${esc(p.descricao)}<span class="source">Segmento: ${esc(p.segmento || "não informado")} · Origem: ${esc(p.origem || "geração")}</span>${p.trecho ? `<details><summary>Conferir trecho da pendência</summary><blockquote>${esc(p.trecho)}</blockquote>${btnVerTransc(p.segmento)}</details>` : ""}</li>`).join("")}</ul></div>` : '<p class="small muted">Sem pendências apontadas pelo gerador. A revisão integral continua obrigatória.</p>';
    $("trechos-status").textContent = draft.trechos_retidos ? "Trechos de origem retidos temporariamente para revisão. Descarte ao encerrá-la." : "Trechos de origem descartados pela aplicação. O documento final aprovado permanece disponível.";
    const ap = draft.aprovacao;
    $("aprovadas-painel").hidden = !approved();
    $("aprovadas-texto").textContent = ap ? draft.texto_atual : "";
    $("aprovadas-carimbo").textContent = ap ? `Orientações assistidas por IA, revisadas e aprovadas por ${ap.medico} em ${dateText(ap.quando)} · versão ${ap.versao}` : "";
    $("copia-manual").hidden = true; $("texto-pec").value = "";
    sincronizarGridRascunhos();
    state(draft.estado); controls();
  }
  async function openDraft(id) {
    const casoId = current?.id;
    const value = await api(`/api/orientacoes/${encodeURIComponent(id)}`);
    if (casoId && current?.id !== casoId) return;
    render(value);
    $("transcricao-conteudo").hidden = true;
    $("transcricao-status").textContent = "transcrição integral descartada pela aplicação";
  }
  $("carregar-transcricao").onclick = async () => {
    if (busy) return;
    setBusy(true);
    setButtonBusy("carregar-transcricao", true, "Carregando exemplo…");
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
    finally { setButtonBusy("carregar-transcricao", false, "", "Carregar conversa de exemplo (simulação)"); setBusy(false); }
  };
  // ---- Transcrição real em duas trilhas: microfone do médico + som da chamada (fala do paciente). ----
  // Cada trilha vira um arquivo só em memória, é transcrita no computador da UBS (faster-whisper) e descartada.
  let gravacao = null;
  const relogio = s => `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`;
  function uiGravando(sim) {
    $("gravar-iniciar").hidden = sim;
    $("gravar-parar").hidden = !sim;
    const tempo = $("gravar-tempo");
    if (tempo) {
      tempo.hidden = !sim;
      tempo.className = sim ? "small muted recording-timer recording" : "small muted recording-timer";
      if (!sim) tempo.textContent = "";
    }
  }
  function soltar(g) { clearInterval(g.timer); [g.mic, g.tela].forEach(s => s?.getTracks().forEach(t => t.stop())); }
  function descartarGravacao(msg) {
    const g = gravacao; if (!g) return;
    gravacao = null; soltar(g);
    g.trilhas.forEach(t => { t.rec.ondataavailable = null; if (t.rec.state !== "inactive") t.rec.stop(); t.partes = []; });
    uiGravando(false); feedback("gravar-status", msg || "");
  }
  async function enviarAudio(trilha, blob) {
    for (let tentativa = 0; tentativa < 2; tentativa++) {
      const s = sessaoAtual();
      const resp = await fetch(`/api/acolhe/${encodeURIComponent(current.id)}/transcrever?falante=${trilha}&concordam=${$("concordancia").checked}`, {
        method: "POST", body: blob,
        headers: { "Content-Type": blob.type || "audio/webm", ...(s?.token ? { Authorization: `Bearer ${s.token}` } : {}) }
      });
      if (resp.status === 401 && tentativa === 0) {
        const renovou = await reautenticarSessao(current.id);
        if (renovou) continue;
        throw new Error("Sua sessão expirou. Entre novamente como médico(a) para transcrever; suas notas nesta página continuam preservadas.");
      }
      const dados = await resp.json().catch(() => ({}));
      if (!resp.ok) throw new Error(typeof dados.detail === "string" ? dados.detail : "A transcrição falhou. Siga com notas manuais.");
      return dados.segmentos || [];
    }
    throw new Error("Sua sessão expirou. Entre novamente como médico(a) para transcrever; suas notas nesta página continuam preservadas.");
  }
  let iniciandoGravacao = false;
  $("gravar-iniciar").onclick = async () => {
    if (!current || busy || gravacao || iniciandoGravacao) return;
    const casoId = current.id;
    if (!$("concordancia").checked) { feedback("gravar-status", "Antes de gravar, confirme que os participantes concordaram com a transcrição.", "error"); $("concordancia").focus(); return; }
    if (!navigator.mediaDevices?.getUserMedia || !window.MediaRecorder) { feedback("gravar-status", "Este navegador não grava áudio. Use o Chrome ou siga com notas manuais.", "error"); return; }
    iniciandoGravacao = true;
    $("gravar-iniciar").disabled = true;
    let mic, tela = null;
    try {
      try { mic = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true } }); }
      catch { feedback("gravar-status", "O microfone não foi liberado. Permita o microfone no navegador ou siga com notas manuais.", "error"); return; }
      feedback("gravar-status", "Na janela que abrir, escolha esta aba e deixe marcado \"Compartilhar áudio da aba\": é assim que a fala do paciente entra.");
      try {
        tela = await navigator.mediaDevices.getDisplayMedia({ video: true, audio: { suppressLocalAudioPlayback: false }, preferCurrentTab: true, selfBrowserSurface: "include", systemAudio: "exclude" });
      } catch { tela = null; }
      if (!current || current.id !== casoId || !$("concordancia").checked) {
        [mic, tela].forEach(s => s?.getTracks?.().forEach(t => t.stop()));
        return;
      }
      const somChamada = tela?.getAudioTracks()[0];
      tela?.getVideoTracks().forEach(t => t.stop());  // só o som interessa; a imagem não é gravada
      const trilhas = [{ falante: "medico", stream: new MediaStream(mic.getAudioTracks()) }];
      if (somChamada) trilhas.push({ falante: "paciente", stream: new MediaStream([somChamada]) });
      const tipo = MediaRecorder.isTypeSupported("audio/webm;codecs=opus") ? "audio/webm;codecs=opus" : "";
      trilhas.forEach(t => {
        t.partes = [];
        t.rec = new MediaRecorder(t.stream, tipo ? { mimeType: tipo } : undefined);
        t.rec.ondataavailable = e => { if (e.data.size) t.partes.push(e.data); };
        t.rec.start(1000);
      });
      const inicio = Date.now();
      const aviso = somChamada ? "Gravando o médico e o som da chamada (paciente)." : "Gravando só o seu microfone: o som da chamada não foi compartilhado, então a fala do paciente não entra.";
      // O cronômetro fica fora da região aria-live para não interromper leitores de tela a cada segundo.
      const atualizarTempo = () => {
        const tempo = $("gravar-tempo");
        if (tempo) tempo.textContent = `Tempo de gravação: ${relogio(Math.round((Date.now() - inicio) / 1000))}`;
      };
      gravacao = { casoId, trilhas, mic, tela, timer: setInterval(atualizarTempo, 1000) };
      uiGravando(true); atualizarTempo(); feedback("gravar-status", aviso); $("gravar-parar").focus();
    } finally {
      iniciandoGravacao = false;
      if (!gravacao) $("gravar-iniciar").disabled = false;
    }
  };
  $("gravar-parar").onclick = async () => {
    const g = gravacao; if (!g) return;
    gravacao = null; clearInterval(g.timer);
    await Promise.all(g.trilhas.map(t => new Promise(res => { if (t.rec.state === "inactive") return res(); t.rec.onstop = res; t.rec.stop(); })));
    soltar(g); uiGravando(false);
    feedback("gravar-status", "Transcrevendo neste computador… O áudio não sai da UBS.");
    setBusy(true);
    try {
      // Uma trilha que falha não derruba a outra: o que deu certo segue, com aviso do que faltou.
      const res = await Promise.allSettled(g.trilhas.map(t => {
        const blob = new Blob(t.partes, { type: t.rec.mimeType || "audio/webm" }); t.partes = [];
        return enviarAudio(t.falante, blob);
      }));
      const falhas = g.trilhas.filter((t, i) => res[i].status === "rejected").map(t => speakerName(t.falante));
      if (falhas.length === res.length) throw res[0].reason;
      const segs = res.filter(r => r.status === "fulfilled").map(r => r.value).flat().sort((a, b) => a.inicio - b.inicio).map((s, i) => ({ id: `s${i + 1}`, falante: s.falante, texto: s.texto }));
      if (!segs.length) throw new Error("Nenhuma fala foi reconhecida. Confira o microfone ou siga com notas manuais.");
      clearTranscript(""); segments = segs;
      $("simulacao-aviso").hidden = true;
      $("transcricao-segmentos").innerHTML = segments.map(s => `<p><strong>${esc(speakerName(s.falante))} (trecho ${esc(s.id)})</strong><br>${esc(s.texto)}</p>`).join("");
      expiry = setTimeout(() => clearTranscript("A transcrição temporária expirou após 15 minutos. Grave de novo ou use notas manuais."), 15 * 60000);
      feedback("gravar-status", `Transcrição pronta: ${segs.length} trechos. Confira quem falou o quê antes de gerar o rascunho. O áudio já foi descartado.${falhas.length ? ` Atenção: a trilha de ${falhas.join(" e ")} não foi transcrita; complete com notas manuais.` : ""}`, falhas.length ? "error" : "success");
    } catch (error) { feedback("gravar-status", error.message, "error"); }
    finally { setBusy(false); }
  };
  $("concordancia").onchange = () => {
    if (!$("concordancia").checked && gravacao) descartarGravacao("Gravação descartada: sem concordância, nada é transcrito.");
    if (!$("concordancia").checked && segments.length) clearTranscript("Transcrição retirada. A consulta pode seguir com notas manuais.");
  };
  window.addEventListener("pagehide", () => descartarGravacao(""));
  $("nova-entrada").onclick = () => {
    descartarGravacao("");
    clearTranscript(""); $("concordancia").checked = false;
    $("transcricao-conteudo").hidden = false; $("notas-medico").value = ""; $("concordancia").focus();
  };
  $("gerar-orientacoes").onclick = async () => {
    if (busy || !current) return;
    if (segments.length && !$("concordancia").checked) { feedback("orient-mensagem", "A transcrição só pode ser usada com a concordância dos participantes. Marque a caixa ou retire a transcrição e use notas manuais.", "error"); $("concordancia").focus(); return; }
    if (!segments.length && !$("notas-medico").value.trim()) { feedback("orient-mensagem", "Carregue uma transcrição autorizada ou escreva notas do profissional.", "error"); $("notas-medico").focus(); return; }
    setBusy(true);
    setButtonBusy("gerar-orientacoes", true, "Gerando rascunho…");
    feedback("orient-mensagem", "Gerando rascunho para revisão médica…");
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
    } finally { setButtonBusy("gerar-orientacoes", false, "", "Gerar rascunho de orientações"); setBusy(false); }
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
    feedback("aprovadas-mensagem", "");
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
    setButtonBusy("orient-salvar", true, "Salvando…");
    try {
      render(await api(`/api/orientacoes/${encodeURIComponent(draft.id)}/salvar`, { texto: $("orient-texto").value }));
      // Mesmo ao desfazer a edição, salvar não equivale a confirmar a revisão.
      if (wasEdited && draft.aprovacao) {
        editedSinceApproval = true; $("aprovadas-painel").hidden = true; state("em_revisao"); controls();
      }
      feedback("orient-mensagem", approved() ? "Salvo. A aprovação desta versão permanece registrada pelo servidor." : "Salvo em revisão. É necessária nova aprovação para enviar.", "success");
    } catch (error) { feedback("orient-mensagem", error.message, "error"); }
    finally { setButtonBusy("orient-salvar", false, "", "Salvar"); setBusy(false); }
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
    setButtonBusy("orient-aprovar", true, "Aprovando…");
    let modalMessage, failure;
    try {
      render(await api(`/api/orientacoes/${encodeURIComponent(draft.id)}/aprovar`, { texto: $("orient-texto").value, declaracao: true, confirmacao_reforcada: reinforced }));
      feedback("orient-aprovar-mensagem", "Versão aprovada pelo médico. Use Publicar no Meu atendimento para o paciente ver no link.", "success");
    } catch (error) {
      if (error.status === 409 && error.detail?.requer_confirmacao_reforcada) modalMessage = error.detail.mensagem;
      else failure = error.message;
    } finally { setButtonBusy("orient-aprovar", false, "", "Aprovar"); setBusy(false); }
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
    setBusy(true); setButtonBusy("orient-enviar", true, "Publicando…"); state("envio_pendente");
    feedback("orient-mensagem", "Publicando no link do paciente…");
    feedback("aprovadas-mensagem", "Publicando no link do paciente…");
    try {
      const response = await api(`/api/orientacoes/${encodeURIComponent(draft.id)}/enviar`, { chave_idempotencia: key, simular_falha: failure });
      draft.estado = response.estado; state(response.estado);
      const ok = response.estado === "enviado";
      if (ok && current) { const pub = current.orientacao_enviada || {}; current.orientacao_enviada = pub.rascunho === draft.id && pub.versao === response.versao ? pub : { rascunho: draft.id, versao: response.versao }; }
      const msg = ok
        ? `Versão ${response.versao} publicada no link "Meu atendimento" do paciente. Repetir o clique não publica de novo.`
        : "Falha ao publicar. A versão continua aprovada, mas o paciente ainda não a vê. Tente Publicar novamente.";
      feedback("orient-mensagem", msg, ok ? "success" : "error");
      feedback("aprovadas-mensagem", msg, ok ? "success" : "error");
    } catch (error) {
      state(draft.estado);
      const msg = `${error.message} A entrega não foi confirmada. Tente novamente com a mesma chave.`;
      feedback("orient-mensagem", msg, "error");
      feedback("aprovadas-mensagem", msg, "error");
    } finally { setButtonBusy("orient-enviar", false, "", "Publicar no Meu atendimento"); setBusy(false); }
  }
  $("orient-enviar").onclick = () => send(false);
  if ($("orient-email")) $("orient-email").onclick = async () => {
    if (busy || !approved() || !draft) return;
    if (draft.estado !== "enviado") { await send(false); if (draft.estado !== "enviado") return; }
    const versao = draft.versao;
    setBusy(true); setButtonBusy("orient-email", true, "Enviando e-mail…");
    try {
      const r = await api(`/api/orientacoes/${encodeURIComponent(draft.id)}/email`, { versao });
      current.orientacao_enviada = { ...(current.orientacao_enviada || {}), rascunho: draft.id, versao, email_enviado_em: r.enviado_em };
      const msg = `Versão ${versao} publicada e link enviado por e-mail${r.repetido ? " (já tinha sido enviado)" : ""}.`;
      feedback("orient-mensagem", msg, "success"); feedback("aprovadas-mensagem", msg, "success");
    } catch (error) {
      const msg = `As orientações já estão no link do paciente, mas o e-mail não foi enviado: ${error.message}`;
      feedback("orient-mensagem", msg, "error"); feedback("aprovadas-mensagem", msg, "error");
    } finally { setButtonBusy("orient-email", false, ""); setBusy(false); }
  };
  $("copiar-pec").onclick = async () => {
    if (busy || !approved()) return;
    const ap = draft.aprovacao;
    const text = `${draft.texto_atual}\n\nOrientações assistidas por IA, revisadas e aprovadas por ${ap.medico} em ${dateText(ap.quando)}\nVersão ${ap.versao} · caso sintético #${current.id}\nSIGTAP 03.01.01.025-0 — teleconsulta na APS`;
    try {
      if (!navigator.clipboard?.writeText) throw new Error("manual");
      await navigator.clipboard.writeText(text);
      const msg = "Texto aprovado copiado. Cole e registre no PEC; o AcolheAPS não grava no prontuário.";
      feedback("orient-mensagem", msg, "success");
      feedback("aprovadas-mensagem", msg, "success");
    } catch {
      $("texto-pec").value = text; $("copia-manual").hidden = false;
      $("texto-pec").focus(); $("texto-pec").select();
      const msg = "A cópia automática não está disponível. Selecione o texto aprovado abaixo e copie com Ctrl+C.";
      feedback("orient-mensagem", msg);
      feedback("aprovadas-mensagem", msg);
    }
  };
  $("descartar-trechos").onclick = async () => {
    if (busy || !draft?.trechos_retidos) return;
    // Não sobrescreve edições ainda não salvas ao atualizar os metadados do descarte.
    const unsavedText = $("orient-texto").value;
    const changed = unsavedText !== draft.texto_atual || editedSinceApproval;
    setBusy(true);
    setButtonBusy("descartar-trechos", true, "Descartando…");
    try {
      render(await api(`/api/orientacoes/${encodeURIComponent(draft.id)}/descartar-trechos`, {}));
      mostrarTranscricao([]);
      if (changed) { $("orient-texto").value = unsavedText; $("orient-texto").oninput(); }
      feedback("orient-mensagem", "Trechos descartados pela aplicação. A versão aprovada é preservada. O descarte local não comprova exclusão em provedores.", "success");
    } catch (error) { feedback("orient-mensagem", `Não foi possível confirmar o descarte. ${error.message}`, "error"); }
    finally { setButtonBusy("descartar-trechos", false, "", "Descartar trechos de origem"); setBusy(false); }
  };
  // Sala de vídeo: WebRTC 1:1 como padrão (funciona no celular por HTTPS); Jitsi permanece como alternativa.
  const jitsi = window.AcolheJitsi;
  const video = window.AcolheVideo;
  const SEM_VIDEO = "Sala de vídeo indisponível. Faça o contato por telefone.";
  let videoBloqueio = "";  // a regra decide; o servidor também recusa (409), isto só evita oferecer o que não pode
  let salaAberta = false;
  let modoVideoAtivo = null;
  let consultaTimer = null;
  let salvandoConcordancia = false;
  let concordanciaExpandidaManual = false;
  let esperaAnterior = "vazia";
  let transcricaoAnterior = false;
  let ultimosSegmentosConsulta = [];
  let resumoSalvoTexto = "";
  let reautenticacaoAtiva = null;
  async function reautenticarSessao(casoId) {
    if (!casoId) return false;
    if (reautenticacaoAtiva) return reautenticacaoAtiva;
    reautenticacaoAtiva = (async () => {
      try {
        // Reusa api(), que abre o diálogo de login sem recarregar a página e preserva notas e rascunhos digitados.
        await api(`/api/acolhe/${encodeURIComponent(casoId)}/consulta`);
        return true;
      } catch {
        return false;
      } finally {
        reautenticacaoAtiva = null;
      }
    })();
    return reautenticacaoAtiva;
  }
  function pararPollConsulta() { clearTimeout(consultaTimer); consultaTimer = null; }
  function anunciarConsulta(texto) {
    const el = $("consulta-anuncio");
    if (el) el.textContent = texto || "";
  }
  function anunciarEspera(texto) {
    const el = $("consulta-espera-anuncio");
    if (el) el.textContent = texto || "";
  }
  function atualizarCompactacaoConcordancia(ambosConcordam) {
    const corpo = $("consulta-concordancia-corpo");
    const toggle = $("consulta-concordancia-alterar");
    if (!corpo || !toggle) return;
    const podeCompactar = salaAberta && ambosConcordam;
    if (!podeCompactar) {
      concordanciaExpandidaManual = false;
      corpo.hidden = false;
      toggle.hidden = true;
      toggle.setAttribute("aria-expanded", "true");
      return;
    }
    const expandido = concordanciaExpandidaManual;
    const focoEstavaNoCorpo = !expandido && typeof document !== "undefined" && document.activeElement && corpo.contains?.(document.activeElement);
    corpo.hidden = !expandido;
    toggle.hidden = false;
    toggle.textContent = expandido ? "Ocultar opções" : "Alterar";
    toggle.setAttribute("aria-expanded", String(expandido));
    if (focoEstavaNoCorpo) toggle.focus?.({ preventScroll: true });
  }
  function rotuloConcordancia(quem, valor) {
    return `${quem}: ${valor === true ? "concordou" : valor === false ? "não concordou" : "aguardando"}`;
  }
  function classeConcordancia(valor) {
    return `vc-consent-pill${valor === true ? " is-yes" : valor === false ? " is-no" : ""}`;
  }
  function aplicarEstadoConsulta(dados) {
    const conc = dados?.concordancia || {};
    const medico = typeof conc.medico === "boolean" ? conc.medico : null;
    const paciente = typeof conc.paciente === "boolean" ? conc.paciente : null;
    const estado = dados?.estado || "aguardando";
    const ligada = salaAberta && modoVideoAtivo === "webrtc" && medico === true && paciente === true && (estado === "aguardando" || estado === "gravando");
    if ($("consulta-concordancia-box")) {
      $("consulta-concordancia-box").hidden = !salaAberta && medico === null && paciente === null;
    }
    if ($("consulta-concordancia-medico")) {
      $("consulta-concordancia-medico").textContent = rotuloConcordancia("Médico(a)", medico);
      $("consulta-concordancia-medico").className = classeConcordancia(medico);
    }
    if ($("consulta-concordancia-paciente")) {
      $("consulta-concordancia-paciente").textContent = rotuloConcordancia("Paciente", paciente);
      $("consulta-concordancia-paciente").className = classeConcordancia(paciente);
    }
    $("consulta-concordar-sim")?.setAttribute("aria-pressed", String(medico === true));
    $("consulta-concordar-nao")?.setAttribute("aria-pressed", String(medico === false));
    atualizarCompactacaoConcordancia(medico === true && paciente === true);
    if ($("video-transcricao-badge")) $("video-transcricao-badge").hidden = !ligada;
    video?.ativa?.()?.definirTranscricaoLigada?.(ligada);
    if (salaAberta && ligada !== transcricaoAnterior) {
      anunciarConsulta(ligada
        ? "Transcrição ligada. Gravando as falas do médico e do paciente."
        : "Transcrição desligada. A consulta segue sem gravar o áudio.");
    }
    transcricaoAnterior = ligada;

    const espera = salaAberta ? (dados?.sala_espera || "vazia") : "vazia";
    const naEspera = salaAberta && espera === "na_espera";
    if ($("consulta-espera-box")) $("consulta-espera-box").hidden = !naEspera;
    if (naEspera && esperaAnterior !== "na_espera") {
      anunciarEspera("O paciente entrou na sala de espera. Clique em Admitir paciente para liberar a entrada na chamada.");
    } else if (!naEspera) {
      anunciarEspera("");
    }
    esperaAnterior = espera;

    // A oferta WebRTC só é enviada depois da admissão (ou se o servidor não suportar sala_espera).
    if (salaAberta && modoVideoAtivo === "webrtc" && dados) {
      const semSuporteEspera = !Object.hasOwn(dados, "sala_espera");
      if (espera === "admitido" || semSuporteEspera) {
        video?.ativa?.()?.iniciarConexao?.();
      }
    }
    if (dados && salaAberta) {
      if (estado === "gravando" && $("consulta-encerrar")) {
        $("consulta-encerrar").hidden = false;
      }
      // Se o servidor voltou a "aguardando" após revogação rápida/reinício de buffer, reinicia a captura do seq=0.
      if (ligada && grav?.ativa && grav.enviados > 0 && estado === "aguardando") {
        pararGravacao({ descartar: true });
      }
      sincronizarGravacao(ligada);
      if (!grav) pill(estado === "gravando" ? "aguardando" : estado);
    }
  }
  async function consultarEstadoChamada() {
    if (!current || !salaAberta) return;
    const casoId = current.id;
    try {
      const dados = await api(`/api/acolhe/${encodeURIComponent(casoId)}/consulta`);
      if (current?.id === casoId && salaAberta) aplicarEstadoConsulta(dados);
    } catch (error) {
      if (error?.status === 404 && modoVideoAtivo === "webrtc") {
        // Servidor antigo sem /consulta: inicia WebRTC sem esperar sala de espera.
        video?.ativa?.()?.iniciarConexao?.();
      }
      if (error?.status === 404 || error?.status === 401 || error?.status === 403) {
        pararPollConsulta();
      }
      if (error?.status === 401 || error?.status === 403) {
        if (grav) pararGravacao({ descartar: true });
        feedback("video-status", "Sua sessão expirou ou o perfil atual não tem acesso à teleconsulta. Suas notas e textos nesta página continuam preservados; entre novamente como médico(a).", "error");
      }
    }
  }
  function iniciarPollConsulta() {
    pararPollConsulta();
    if (!current || !salaAberta) return;
    const agendar = () => {
      if (!current || !salaAberta) return;
      consultaTimer = setTimeout(async () => {
        await consultarEstadoChamada();
        if (current && salaAberta) agendar();
      }, 2000);
    };
    agendar();
  }
  function videoUI(aberta) {
    salaAberta = Boolean(aberta);
    $("video-painel")?.setAttribute("data-sala-aberta", salaAberta ? "true" : "false");
    $("video-abrir").hidden = aberta || !!videoBloqueio;
    if ($("video-abrir-jitsi")) $("video-abrir-jitsi").hidden = aberta || !!videoBloqueio || !jitsi;
    $("video-encerrar").hidden = !aberta;
    if ($("video-compartilhar")) $("video-compartilhar").hidden = !aberta;
    if (!aberta && $("video-links")) { $("video-links").hidden = true; $("video-link-paciente").value = ""; }
    if (!aberta) {
      pararPollConsulta();
      esperaAnterior = "vazia";
      transcricaoAnterior = false;
      concordanciaExpandidaManual = false;
      anunciarEspera("");
      anunciarConsulta("");
      if ($("video-transcricao-badge")) $("video-transcricao-badge").hidden = true;
      if ($("consulta-espera-box")) $("consulta-espera-box").hidden = true;
      if ($("consulta-concordancia-box")) $("consulta-concordancia-box").hidden = true;
    }
  }
  function videoReset(opts = {}) {
    pararPollConsulta();
    pararGravacao({ descartar: true });
    encerrandoConsulta = false;
    gravacaoFinalizadaSala = false;
    $("consulta-encerrar").hidden = true;
    modoVideoAtivo = null;
    video?.fechar?.({ silencioso: true, restaurarFoco: false, enviarBye: Boolean(opts.enviarBye), origem: opts.origem || "fechar" });
    jitsi?.fechar({ silencioso: true, restaurarFoco: false });
    $("video-palco").replaceChildren();
    videoUI(false);
    pill(null);
    aplicarEstadoConsulta(null);
    feedback("video-status", "");
    feedback("consulta-concordancia-status", "");
  }
  async function abrirSalaJitsi(salaJaAberta = "") {
    if (!current) return;
    if (!jitsi) { feedback("video-status", SEM_VIDEO, "error"); return; }
    video?.fechar?.({ silencioso: true, restaurarFoco: false, enviarBye: false });
    $("video-abrir").disabled = true;
    if ($("video-abrir-jitsi")) $("video-abrir-jitsi").disabled = true;
    setButtonBusy("video-abrir-jitsi", true, "Abrindo Jitsi…");
    feedback("video-status", "Abrindo sala no Jitsi…");
    try {
      const sala = salaJaAberta || (await api(`/api/acolhe/${encodeURIComponent(current.id)}/sala`, {})).sala;
      const r = await jitsi.abrir($("video-palco"), {
        sala, nomeExibicao: "Médico(a)", tituloIframe: "Sala de vídeo da teleconsulta (Jitsi)", elementoRetornoFoco: $("video-abrir"),
        onEvento: (tipo, d) => {
          if (tipo === "saiu") {
            modoVideoAtivo = null;
            videoUI(false);
            feedback("video-status", "Você saiu da sala Jitsi. Ela continua aberta para o paciente até você encerrar.");
            $("video-encerrar").hidden = false;
            if ($("video-compartilhar")) $("video-compartilhar").hidden = false;
          } else if (tipo === "erro") feedback("video-status", d.mensagem, "error");
        }
      });
      if (r.ok) {
        modoVideoAtivo = "jitsi";
        encerrandoConsulta = false;
        gravacaoFinalizadaSala = false;
        pararPollPipeline();
        progresso(null);
        if ($("consulta-resumo-manual")) $("consulta-resumo-manual").hidden = true;
        videoUI(true);
        if ($("consulta-concordancia-box")) $("consulta-concordancia-box").hidden = false;
        await consultarEstadoChamada();
        iniciarPollConsulta();
        feedback("video-status", "Sala Jitsi aberta. O paciente pode entrar em \"Outras opções de vídeo\" no link \"Meu atendimento\".", "success");
      } else {
        feedback("video-status", SEM_VIDEO, "error");
      }
    } catch (error) { feedback("video-status", error.message, "error"); }
    finally {
      setButtonBusy("video-abrir-jitsi", false, "", "Usar Jitsi");
      $("video-abrir").disabled = false;
      if ($("video-abrir-jitsi")) $("video-abrir-jitsi").disabled = false;
    }
  }
  let abrindoSala = false;
  async function abrirSalaWebRTC() {
    if (!current || abrindoSala) return;
    if (!video && !jitsi) { feedback("video-status", SEM_VIDEO, "error"); return; }
    abrindoSala = true;
    prepararAudio();
    $("video-abrir").disabled = true;
    if ($("video-abrir-jitsi")) $("video-abrir-jitsi").disabled = true;
    setButtonBusy("video-abrir", true, "Abrindo sala…");
    feedback("video-status", "Abrindo a sala…");
    try {
      const resp = await api(`/api/acolhe/${encodeURIComponent(current.id)}/sala`, {});
      const sala = resp.sala;
      const usarJitsi = resp.modo === "jitsi" || !video;
      if (usarJitsi) {
        await abrirSalaJitsi(sala);
        return;
      }
      const r = await video.abrir($("video-palco"), {
        papel: "medico",
        casoId: current.id,
        api,
        aguardarAdmissao: true,
        rotuloDesligar: "Encerrar consulta",
        elementoRetornoFoco: $("video-abrir"),
        onTentarNovamente: () => abrirSalaWebRTC(),
        onAlternativaJitsi: jitsi ? () => abrirSalaJitsi(sala) : undefined,
        onDesligar: () => { $("consulta-encerrar")?.click(); },
        onStreamRemoto: () => { if (grav) conectarFontes(grav); },
        onEstado: (est, msg) => {
          // Quando o palco WebRTC está aberto, .vc-estado já anuncia o status no topo do vídeo sem duplicar #video-status.
          if (modoVideoAtivo !== "webrtc" && msg) feedback("video-status", msg);
          if (est === "conectado" && modoVideoAtivo === "webrtc") feedback("video-status", "");
        },
        onSaiu: ({ origem }) => {
          modoVideoAtivo = null;
          if (origem === "local") {
            pararGravacao({ descartar: true });
            $("video-palco").replaceChildren();
            videoUI(false);
            feedback("video-status", "Você saiu da chamada. A sala continua aberta para o paciente. Abra de novo para voltar ou clique em Encerrar consulta.");
            $("video-encerrar").hidden = false;
            if ($("video-compartilhar")) $("video-compartilhar").hidden = false;
            $("consulta-encerrar").hidden = false;
          } else if (origem === "sala_fechada") {
            pararGravacao({ descartar: true });
            $("video-palco").replaceChildren();
            videoUI(false);
            $("consulta-encerrar").hidden = true;
            feedback("video-status", "Sala encerrada. Ela não aparece mais no link do paciente.");
          } else if (origem === "erro") {
            pararGravacao({ descartar: true });
            $("video-palco").replaceChildren();
            videoUI(false);
            $("consulta-encerrar").hidden = true;
            feedback("video-status", "A chamada foi interrompida porque a sessão expirou ou perdeu acesso. Suas notas e textos nesta página continuam preservados; entre novamente como médico(a).", "error");
          }
        },
        onErro: ({ mensagem }) => {
          if (mensagem) feedback("video-status", mensagem, "error");
        }
      });
      if (r.ok) {
        modoVideoAtivo = "webrtc";
        encerrandoConsulta = false;
        gravacaoFinalizadaSala = false;
        pararPollPipeline();
        progresso(null);
        if ($("consulta-resumo-manual")) $("consulta-resumo-manual").hidden = true;
        videoUI(true);
        $("consulta-encerrar").hidden = false;
        $("video-encerrar").hidden = true;
        pill("aguardando");
        if ($("consulta-concordancia-box")) $("consulta-concordancia-box").hidden = false;
        feedback("video-status", "");
        await consultarEstadoChamada();
        iniciarPollConsulta();
      } else {
        // A sala já foi aberta no servidor: permite tentar novamente, usar Jitsi ou encerrar.
        $("video-encerrar").hidden = false;
        if ($("video-compartilhar")) $("video-compartilhar").hidden = false;
        if (r.mensagem || r.erro?.message) feedback("video-status", r.mensagem || r.erro.message, "error");
      }
    } catch (error) { feedback("video-status", error.message, "error"); }
    finally {
      abrindoSala = false;
      setButtonBusy("video-abrir", false, "", "Abrir sala de vídeo");
      $("video-abrir").disabled = false;
      if ($("video-abrir-jitsi")) $("video-abrir-jitsi").disabled = false;
    }
  }
  $("video-abrir").onclick = () => abrirSalaWebRTC();
  if ($("video-abrir-jitsi")) $("video-abrir-jitsi").onclick = () => abrirSalaJitsi();
  if ($("video-compartilhar")) $("video-compartilhar").onclick = async () => {  // porta do PR #6: paciente sem o link
    if (!current) return;
    $("video-compartilhar").disabled = true;
    try {
      const links = await api(`/api/acolhe/${encodeURIComponent(current.id)}/sala/link`, {});
      const url = links.paciente.startsWith("/") ? `${location.origin}${links.paciente}` : links.paciente;
      $("video-link-paciente").value = url; $("video-links").hidden = false;
      $("video-link-paciente").focus(); $("video-link-paciente").select();
      feedback("video-status", "Link novo gerado. Ele abre o mesmo atendimento e a sala de espera.", "success");
    } catch (error) { feedback("video-status", error.message, "error"); }
    finally { $("video-compartilhar").disabled = false; }
  };
  $("video-encerrar").onclick = async () => {
    if (!current) return;
    const casoId = current.id;
    $("video-encerrar").disabled = true;
    setButtonBusy("video-encerrar", true, "Encerrando…");
    const eraWebrtc = modoVideoAtivo === "webrtc";
    try {
      await api(`/api/acolhe/${encodeURIComponent(casoId)}/sala/encerrar`, {});
      if (current?.id === casoId) current.sala_video = null;
      videoReset({ enviarBye: eraWebrtc, origem: "encerrar" });
      feedback("video-status", "Sala encerrada. Ela não aparece mais no link do paciente.");
      $("video-abrir").focus();
    } catch (error) {
      feedback("video-status", error.message, "error");
    } finally {
      setButtonBusy("video-encerrar", false, "", "Encerrar sala");
      $("video-encerrar").disabled = false;
    }
  };
  async function responderConcordanciaMedico(concorda) {
    if (!current || salvandoConcordancia) return;
    salvandoConcordancia = true;
    if ($("consulta-concordar-sim")) $("consulta-concordar-sim").disabled = true;
    if ($("consulta-concordar-nao")) $("consulta-concordar-nao").disabled = true;
    feedback("consulta-concordancia-status", "Salvando sua escolha…");
    try {
      const dados = await api(`/api/acolhe/${encodeURIComponent(current.id)}/consulta/concordancia`, { concorda });
      aplicarEstadoConsulta(dados);
      if (concorda && dados?.concordancia?.paciente === true) {
        feedback("consulta-concordancia-status", "Os dois concordaram. O aviso de Transcrição ligada está visível para você e para o paciente.", "success");
      } else if (concorda) {
        feedback("consulta-concordancia-status", "Você concordou. Aguardando o paciente responder no link Meu atendimento.");
      } else {
        feedback("consulta-concordancia-status", "Você escolheu não transcrever. A consulta por vídeo segue normalmente sem gravar o áudio.");
      }
    } catch (error) {
      const msg = error?.status === 404
        ? "O registro de concordância ainda não está disponível neste servidor. Siga com a consulta normalmente."
        : error.message;
      feedback("consulta-concordancia-status", msg, "error");
    } finally {
      salvandoConcordancia = false;
      if ($("consulta-concordar-sim")) $("consulta-concordar-sim").disabled = false;
      if ($("consulta-concordar-nao")) $("consulta-concordar-nao").disabled = false;
    }
  }
  if ($("consulta-concordar-sim")) $("consulta-concordar-sim").onclick = () => responderConcordanciaMedico(true);
  if ($("consulta-concordar-nao")) $("consulta-concordar-nao").onclick = () => responderConcordanciaMedico(false);
  if ($("consulta-concordancia-alterar")) {
    $("consulta-concordancia-alterar").onclick = () => {
      concordanciaExpandidaManual = !concordanciaExpandidaManual;
      atualizarCompactacaoConcordancia(true);
      if (concordanciaExpandidaManual) $("consulta-concordar-nao")?.focus();
    };
  }

  // ---- Consulta de ponta a ponta: grava as duas trilhas sozinha, encerra, transcreve e mostra os dois rascunhos. ----
  // Cada trilha passa por um mixador WebAudio estável: se a chamada reconectar, a trilha nova entra no mesmo arquivo.
  const PEDACO_MS = 5000;
  const ESTADOS_PILL = {
    aguardando: "Transcrição: aguardando concordância",
    gravando: "● Gravando duas trilhas",
    transcrevendo: "… Transcrevendo o áudio",
    gerando: "… Gerando os dois rascunhos",
    pronto: "✓ Rascunhos prontos para revisão",
    erro: "! Transcrição não concluída"
  };
  const CLASSES_PILL = {
    gravando: " is-recording",
    transcrevendo: " is-processing",
    gerando: " is-processing",
    pronto: " is-ready",
    erro: " is-error"
  };
  const ETAPAS = ["gravando", "transcrevendo", "gerando", "pronto"];
  let audioCtx = null;
  let grav = null;
  let pipelineTimer = null;
  let encerrandoConsulta = false;
  let gravacaoFinalizadaSala = false;
  function prepararAudio() {  // chamado num clique: o navegador só libera o áudio depois de um gesto
    const Ctx = window.AudioContext || window.webkitAudioContext;
    if (!Ctx) return null;
    try { audioCtx = audioCtx || new Ctx(); audioCtx.resume?.().catch?.(() => {}); } catch { audioCtx = null; }
    return audioCtx;
  }
  function pill(estado, texto) {
    const p = $("consulta-estado-pill");
    if (!p) return;
    p.textContent = texto || ESTADOS_PILL[estado] || "Transcrição: aguardando sala";
    p.className = `vc-status-pill${CLASSES_PILL[estado] || ""}`;
  }
  function progresso(estado, mensagem) {
    const box = $("consulta-progresso-box");
    if (!box) return;
    box.hidden = !estado || estado === "aguardando";
    box.classList?.toggle("is-ready", estado === "pronto");
    box.classList?.toggle("is-error", estado === "erro");
    const atual = ETAPAS.indexOf(estado);
    box.querySelectorAll?.("[data-consulta-step]")?.forEach(li => {
      const i = ETAPAS.indexOf(li.dataset.consultaStep);
      if (i === atual) li.setAttribute("aria-current", "step"); else li.removeAttribute("aria-current");
      li.classList?.toggle("is-done", atual > i || estado === "pronto");
    });
    feedback("consulta-progresso-texto", mensagem || "", estado === "erro" ? "error" : estado === "pronto" ? "success" : undefined);
    pill(estado);
  }
  function conectarFontes(g) {
    const ctl = video?.ativa?.();
    if (!ctl) return;
    const origens = { medico: ctl.getStreamLocal?.(), paciente: ctl.getStreamRemoto?.() };
    for (const [falante, stream] of Object.entries(origens)) {
      const t = g.trilhas[falante];
      const tracksAtivas = (stream?.getAudioTracks?.() || []).filter(tr => tr && tr.readyState === "live");
      const idsAtivos = new Set(tracksAtivas.map(tr => tr.id));
      // Desconecta trilhas antigas encerradas após renegociação WebRTC para evitar vazamento no grafo WebAudio.
      for (const [id, entrada] of t.fontes.entries()) {
        if (!idsAtivos.has(id) || entrada.track?.readyState !== "live") {
          try { entrada.fonte.disconnect(); } catch { /* já solta */ }
          t.fontes.delete(id);
        }
      }
      for (const track of tracksAtivas) {
        if (t.fontes.has(track.id)) continue;
        try {
          const fonte = g.ctx.createMediaStreamSource(new MediaStream([track]));
          fonte.connect(t.destino);
          t.fontes.set(track.id, { fonte, track });
          if (falante === "paciente") g.pacienteConectado = true;
        } catch { /* trilha ainda não pronta: tenta no próximo segundo */ }
      }
    }
  }
  async function enviarUmPedaco(g, falante, seq, blob) {
    let tentouReautenticar = false;
    for (let tentativa = 0; tentativa < 3; tentativa++) {
      if (!g.ativa || !current || current.id !== g.casoId) return "cancelado";
      const s = sessaoAtual();
      try {
        const resp = await fetch(`/api/acolhe/${encodeURIComponent(g.casoId)}/consulta/audio?falante=${falante}&seq=${seq}&offset_s=0`, {
          method: "POST", body: blob,
          headers: { "Content-Type": (blob.type || "audio/webm").split(";")[0], ...(s?.token ? { Authorization: `Bearer ${s.token}` } : {}) }
        });
        if (resp.ok) { g.enviados++; return "ok"; }
        if (resp.status === 401 && !tentouReautenticar) {
          tentouReautenticar = true;
          const renovou = await reautenticarSessao(g.casoId);
          if (renovou && g.ativa) continue;
        }
        if (resp.status === 401 || resp.status === 403) {
          g.ativa = false;
          g.falhas++;
          pararGravacao({ descartar: true });
          feedback("video-status", "Sua sessão expirou durante a gravação. Entre novamente como médico(a) para continuar; suas notas e textos nesta página continuam preservados.", "error");
          return "parado";
        }
        if (resp.status === 409) {  // concordância retirada, reiniciada ou sala fechada: para de gravar e não reenvia
          g.ativa = false;
          const d = await resp.json().catch(() => ({}));
          const detalhe = typeof d.detail === "string" ? d.detail : "A gravação parou.";
          pararGravacao({ descartar: true });
          if (/reiniciada/i.test(detalhe)) {
            feedback("video-status", "A gravação foi reiniciada após mudança na concordância. Retomando do início…");
            if (salaAberta) consultarEstadoChamada();
          } else {
            feedback("video-status", detalhe, "error");
          }
          return "parado";
        }
        if (resp.status < 500 && resp.status !== 429) { g.falhas++; return "erro_definitivo"; }
      } catch { /* rede instável: tenta de novo */ }
      await new Promise(r => setTimeout(r, 800 * (tentativa + 1)));
    }
    g.falhas++;
    return "erro_rede";
  }
  async function enviarPedaco(g, falante, seq, blob) {
    if (!g.ativa || !current || current.id !== g.casoId) return;
    const t = g.trilhas[falante];
    // Se o cabeçalho WebM (seq=0) falhou por oscilação de rede, reenvia antes de qualquer pedaço seguinte.
    if (seq > 0 && t?.cabecalhoPendente) {
      const rCab = await enviarUmPedaco(g, falante, 0, t.cabecalhoPendente);
      if (rCab !== "ok") {
        if (rCab === "erro_definitivo") t.cabecalhoPendente = null;
        return;
      }
      t.cabecalhoPendente = null;
      if (g.falhas > 0) g.falhas--;
    }
    const r = await enviarUmPedaco(g, falante, seq, blob);
    if (seq === 0 && r === "erro_rede" && g.ativa && t) {
      t.cabecalhoPendente = blob;
    }
  }
  function iniciarGravacao() {
    if (grav || !current) return;
    const ctl = video?.ativa?.();
    const ctx = audioCtx || prepararAudio();
    if (!ctl?.getStreamLocal?.() || !ctx || !window.MediaRecorder) {
      feedback("video-status", "Este navegador não consegue gravar o áudio da consulta. A chamada segue; use as notas manuais.", "error");
      return;
    }
    const tipo = ["audio/webm;codecs=opus", "audio/webm", "audio/ogg;codecs=opus"].find(t => window.MediaRecorder.isTypeSupported?.(t)) || "";
    const g = { ctx, casoId: current.id, trilhas: {}, inicio: Date.now(), envios: Promise.resolve(), enviados: 0, falhas: 0, ativa: true, pacienteConectado: false };
    try {
      for (const falante of ["medico", "paciente"]) {
        const destino = ctx.createMediaStreamDestination();
        let silencio = null;
        try {
          // Mantém relógio contínuo de t=0 mesmo antes do remoto entrar ou durante reconexões WebRTC.
          if (typeof ctx.createConstantSource === "function" && typeof ctx.createGain === "function") {
            const osc = ctx.createConstantSource();
            const ganho = ctx.createGain();
            ganho.gain.value = 0;
            osc.connect(ganho);
            ganho.connect(destino);
            osc.start();
            silencio = { osc, ganho };
          }
        } catch { silencio = null; }
        const t = { destino, fontes: new Map(), silencio, seq: 0, cabecalhoPendente: null };
        t.rec = new MediaRecorder(destino.stream, tipo ? { mimeType: tipo } : undefined);
        t.rec.ondataavailable = e => {
          if (!e.data?.size || !g.ativa) return;
          const seq = t.seq++;
          g.envios = g.envios.then(() => enviarPedaco(g, falante, seq, e.data));
        };
        g.trilhas[falante] = t;
      }
      conectarFontes(g);
      Object.values(g.trilhas).forEach(t => t.rec.start(PEDACO_MS));
    } catch (error) {
      g.ativa = false;
      Object.values(g.trilhas).forEach(t => {
        try { if (t.rec && t.rec.state !== "inactive") { t.rec.ondataavailable = null; t.rec.stop(); } } catch { /* já parado */ }
        t.fontes?.forEach(e => { try { (e.fonte || e).disconnect(); } catch { /* já solta */ } });
        t.fontes?.clear?.();
        try { t.silencio?.osc?.stop(); t.silencio?.osc?.disconnect(); t.silencio?.ganho?.disconnect(); } catch { /* já parado */ }
      });
      feedback("video-status", "Não foi possível iniciar a gravação. A chamada segue; use as notas manuais.", "error");
      return;
    }
    ctx.resume?.().catch?.(() => {});
    grav = g;
    const tempo = $("consulta-gravacao-tempo");
    g.timer = setInterval(() => {
      conectarFontes(g);
      if (tempo) tempo.textContent = relogio(Math.floor((Date.now() - g.inicio) / 1000));
    }, 1000);
    if (tempo) { tempo.hidden = false; tempo.textContent = "00:00"; }
    $("consulta-encerrar").hidden = false;
    pill("gravando");
  }
  async function pararGravacao({ descartar = false } = {}) {
    const g = grav;
    if (!g) return null;
    grav = null;
    clearInterval(g.timer);
    if ($("consulta-gravacao-tempo")) $("consulta-gravacao-tempo").hidden = true;
    const trilhas = Object.values(g.trilhas);
    if (descartar) {
      g.ativa = false;
      trilhas.forEach(t => { t.rec.ondataavailable = null; if (t.rec.state !== "inactive") t.rec.stop(); });
    } else {
      // O último pedaço chega antes do evento "stop"; timeout defensivo evita travar se o navegador não emitir onstop.
      await Promise.all(trilhas.map(t => new Promise(res => {
        if (t.rec.state === "inactive") return res();
        let feito = false;
        const concluir = () => { if (feito) return; feito = true; clearTimeout(limite); res(); };
        const limite = setTimeout(concluir, 3000);
        t.rec.onstop = concluir;
        try { t.rec.stop(); } catch { concluir(); }
      })));
      await g.envios;
    }
    trilhas.forEach(t => {
      t.cabecalhoPendente = null;
      t.fontes.forEach(e => { try { (e.fonte || e).disconnect(); } catch { /* já solta */ } });
      t.fontes.clear();
      try { t.silencio?.osc?.stop(); t.silencio?.osc?.disconnect(); t.silencio?.ganho?.disconnect(); } catch { /* já parado */ }
    });
    return g;
  }
  function sincronizarGravacao(ligada) {
    if (encerrandoConsulta || gravacaoFinalizadaSala) return;
    if (ligada && modoVideoAtivo === "webrtc" && !grav) iniciarGravacao();
    else if (!ligada && grav) pararGravacao({ descartar: true });
  }
  function pararPollPipeline() { clearTimeout(pipelineTimer); pipelineTimer = null; }
  const tempoFala = s => Number.isFinite(s) ? relogio(Math.max(0, Math.floor(s))) : "";
  function focarTrecho(segId) {
    const alvo = segId && document.getElementById(`seg-${segId}`);
    if (!alvo) return;
    document.querySelectorAll(".rc-turn.is-focus").forEach(n => n.classList?.remove("is-focus"));
    alvo.classList?.add("is-focus");
    const semAnimacao = Boolean(window.matchMedia?.("(prefers-reduced-motion: reduce)")?.matches);
    alvo.scrollIntoView?.({ behavior: semAnimacao ? "auto" : "smooth", block: "center" });
    alvo.focus({ preventScroll: true });
  }
  function formatarErroConsulta(erroTexto, temAlgo = false) {
    const base = (erroTexto || "Não foi possível concluir.").trim();
    if (temAlgo) return `${base} O que ficou pronto está abaixo.`;
    if (/notas manuais/i.test(base)) return base;
    return `${base} Use as notas manuais abaixo.`;
  }
  function itemResumoHTML(item) {
    const bloqueado = item.status === "bloqueado";
    const quem = item.falante ? `${esc(speakerName(item.falante))}${Number.isFinite(item.inicio) ? ` · ${tempoFala(item.inicio)}` : ""}` : "";
    const temTrechoNaTransc = Boolean(item.segmento && ultimosSegmentosConsulta.some(s => s.id === item.segmento));
    return `<div class="rc-item${bloqueado ? " is-blocked" : ""}"><p>${esc(item.texto)}</p>${bloqueado ? `<p class="small"><strong>Não confirmado na fala:</strong> ${esc((item.problemas || []).join("; "))}</p>` : ""}${item.evidencia ? `<details class="rc-ev"><summary>Conferir trecho${quem ? ` (${quem})` : ""}</summary><blockquote>${esc(item.evidencia)}</blockquote>${temTrechoNaTransc ? `<button type="button" class="text-button" data-ir-trecho="${esc(item.segmento)}">Ver na transcrição</button>` : ""}</details>` : '<p class="small muted">Sem trecho de origem: confira antes de usar.</p>'}</div>`;
  }
  function atualizarAvisoResumoNaoSalvo() {
    const aviso = $("resumo-consulta-nao-salvo");
    if (!aviso) return;
    aviso.hidden = $("resumo-consulta-texto").value === resumoSalvoTexto;
  }
  function mostrarResumo(resumo) {
    const painel = $("resumo-consulta-painel");
    if (!resumo) { painel.hidden = true; resumoSalvoTexto = ""; atualizarAvisoResumoNaoSalvo(); return; }
    const secoes = [["motivo", "Motivo do contato"], ["pontos", "Pontos discutidos"], ["decisoes", "Decisões"], ["pendencias", "Pendências"]];
    $("resumo-consulta-itens").innerHTML = secoes.map(([k, titulo]) => {
      const itens = resumo[k] || [];
      return `<section class="rc-section${k === "pendencias" && itens.length ? " is-pending" : ""}"><h3>${titulo}</h3>${itens.length ? itens.map(itemResumoHTML).join("") : '<p class="small muted">Nada registrado.</p>'}</section>`;
    }).join("");
    resumoSalvoTexto = resumo.texto_final || "";
    $("resumo-consulta-texto").value = resumoSalvoTexto;
    atualizarAvisoResumoNaoSalvo();
    $("resumo-consulta-meta").textContent = `Versão ${resumo.versao || 1} · ${resumo.origem_llm === "manual" ? "escrito por você" : resumo.editado ? "editado por você" : "rascunho da IA: confira cada item"}`;
    $("resumo-copia-manual").hidden = true;
    painel.hidden = false;
    sincronizarGridRascunhos();
  }
  function mostrarTranscricao(segs) {
    const bloco = $("consulta-transcricao-bloco");
    ultimosSegmentosConsulta = Array.isArray(segs) ? segs.slice() : [];
    if (!ultimosSegmentosConsulta.length) { bloco.hidden = true; return; }
    $("consulta-transcricao-lista").innerHTML = ultimosSegmentosConsulta.map(s => `<p id="seg-${esc(s.id)}" class="rc-turn ${s.falante === "medico" ? "is-medico" : "is-paciente"}" tabindex="-1"><span class="rc-turn-meta">${esc(speakerName(s.falante))} · ${tempoFala(s.inicio)}</span>${esc(s.texto)}</p>`).join("");
    $("consulta-transcricao-meta").textContent = `${ultimosSegmentosConsulta.length} falas · áudio descartado`;
    bloco.hidden = false;
  }
  async function mostrarResultado(d) {
    mostrarTranscricao(d.segmentos);
    mostrarResumo(d.resumo_medico);
    if (d.orientacoes_id) {
      try { await openDraft(d.orientacoes_id); } catch (error) { feedback("orient-mensagem", error.message, "error"); }
    }
    const temAlgo = Boolean(d.resumo_medico || d.orientacoes_id);
    if ($("consulta-resumo-manual")) {
      $("consulta-resumo-manual").hidden = !(d.estado === "erro" && !d.resumo_medico);
    }
    $("rascunhos-consulta-bloco").hidden = !temAlgo;
    sincronizarGridRascunhos();
    return temAlgo;
  }
  async function acompanharPipeline(casoId, focar = true) {
    pararPollPipeline();
    const passo = async () => {
      if (!current || current.id !== casoId) return;
      let d;
      try { d = await api(`/api/acolhe/${encodeURIComponent(casoId)}/consulta`); }
      catch (error) {
        if ([401, 403, 404].includes(error?.status)) {
          const msgSessao = error?.status === 404
            ? "Este caso não foi encontrado no servidor. Suas notas manuais nesta página continuam preservadas."
            : "Sua sessão expirou durante o processamento. Entre novamente como médico(a) para acompanhar os rascunhos; suas notas nesta página continuam preservadas.";
          progresso("erro", msgSessao);
          if ($("consulta-resumo-manual") && $("resumo-consulta-painel")?.hidden) {
            $("consulta-resumo-manual").hidden = false;
          }
          if (focar) $("consulta-progresso-titulo")?.focus?.();
          return;
        }
        pipelineTimer = setTimeout(passo, 3000);
        return;
      }
      if (!current || current.id !== casoId) return;
      if (d.estado === "transcrevendo" || d.estado === "gerando") {
        progresso(d.estado, d.estado === "transcrevendo" ? "Transcrevendo as falas do médico e do paciente neste servidor. O áudio é apagado logo depois." : "Transcrição pronta. A IA está escrevendo o resumo para você e as orientações para o paciente.");
        pipelineTimer = setTimeout(passo, 2000);
        return;
      }
      if (d.estado === "pronto" || d.estado === "erro") {
        const temAlgo = await mostrarResultado(d);
        progresso(d.estado, d.estado === "pronto"
          ? "Pronto. Confira os dois rascunhos abaixo. O paciente só vê as orientações depois que você aprovar e publicar."
          : formatarErroConsulta(d.erro, temAlgo));
        if (focar && temAlgo) $("rascunhos-consulta-titulo")?.focus();
        else if (focar && d.estado === "erro") $("consulta-progresso-titulo")?.focus?.();
      }
    };
    await passo();
  }
  $("consulta-admitir").onclick = async () => {
    if (!current) return;
    $("consulta-admitir").disabled = true;
    setButtonBusy("consulta-admitir", true, "Admitindo…");
    try {
      const dados = await api(`/api/acolhe/${encodeURIComponent(current.id)}/consulta/admitir`, {});
      aplicarEstadoConsulta(dados);
      if (modoVideoAtivo === "webrtc") {
        await video?.ativa?.()?.iniciarConexao?.();
        feedback("video-status", "Paciente admitido. Conectando a chamada…", "success");
        $("video-palco")?.querySelector?.(".vc-root")?.focus?.({ preventScroll: true });
      } else if (modoVideoAtivo === "jitsi") {
        feedback("video-status", "Paciente admitido na sala Jitsi.", "success");
      } else {
        feedback("video-status", "Paciente admitido. Clique em Abrir sala de vídeo para entrar na chamada.", "success");
        $("video-abrir")?.focus?.({ preventScroll: true });
      }
    } catch (error) { feedback("video-status", error.message, "error"); }
    finally {
      setButtonBusy("consulta-admitir", false, "", "Admitir paciente");
      $("consulta-admitir").disabled = false;
    }
  };
  if ($("consulta-resumo-manual")) {
    $("consulta-resumo-manual").onclick = () => {
      if (!current) return;
      $("rascunhos-consulta-bloco").hidden = false;
      $("resumo-consulta-painel").hidden = false;
      $("resumo-consulta-itens").innerHTML = '<p class="small muted">Escrita manual: a IA não gerou o resumo desta consulta. Redija abaixo e clique em Salvar resumo.</p>';
      $("resumo-consulta-meta").textContent = "Modo manual · não salvo ainda";
      resumoSalvoTexto = "";
      atualizarAvisoResumoNaoSalvo();
      sincronizarGridRascunhos();
      $("resumo-consulta-texto").focus();
    };
  }
  if ($("consulta-usar-transcricao")) {
    $("consulta-usar-transcricao").onclick = () => {
      // As notas manuais contam como fala do PROFISSIONAL na verificação de dose/remédio: só falas dele entram.
      const falasProf = ultimosSegmentosConsulta.filter(s => ["medico", "médico", "enfermeiro", "enfermeira", "profissional"]
        .includes(String(s.falante || "").toLowerCase()));
      if (!falasProf.length) {
        feedback("orient-mensagem", "A transcrição não tem falas do profissional para copiar. Escreva as notas à mão.", "error");
        return;
      }
      const textoTransc = falasProf
        .map(s => `[${speakerName(s.falante)}${Number.isFinite(s.inicio) ? ` ${tempoFala(s.inicio)}` : ""}] ${s.texto}`)
        .join("\n");
      const atual = $("notas-medico").value.trim();
      $("notas-medico").value = atual ? `${atual}\n\n${textoTransc}` : textoTransc;
      $("transcricao-conteudo").hidden = false;
      $("notas-medico").focus();
      feedback("orient-mensagem", "Falas do profissional copiadas para as notas manuais abaixo (as do paciente ficam de fora). Confira antes de gerar.", "success");
    };
  }
  $("consulta-encerrar").onclick = async () => {
    if (!current || encerrandoConsulta) return;
    const casoId = current.id;
    encerrandoConsulta = true;
    // Para o polling da sala ANTES de parar a gravação para evitar que um poll concorrente reinicie seq=0
    // e sobrescreva o cabeçalho WebM no servidor durante ou após uma falha transitória do /encerrar.
    pararPollConsulta();
    $("consulta-encerrar").disabled = true;
    setButtonBusy("consulta-encerrar", true, "Encerrando…");
    feedback("video-status", "Encerrando a consulta e enviando o último trecho de áudio…");
    try {
      const g = await pararGravacao();
      if (g) {
        gravacaoFinalizadaSala = true;
        if ($("video-transcricao-badge")) $("video-transcricao-badge").hidden = true;
        video?.ativa?.()?.definirTranscricaoLigada?.(false);
      }
      if (g?.falhas) feedback("video-status", `${g.falhas} trecho(s) de áudio não chegaram ao servidor. A transcrição pode ter lacunas.`, "error");
      const r = await api(`/api/acolhe/${encodeURIComponent(casoId)}/consulta/encerrar`, { notas_medico: $("notas-medico").value.trim() });
      video?.fechar?.({ silencioso: true, restaurarFoco: false, enviarBye: false, origem: "encerrar" });
      modoVideoAtivo = null;
      gravacaoFinalizadaSala = false;
      videoUI(false);
      $("video-encerrar").hidden = true;
      if ($("video-compartilhar")) $("video-compartilhar").hidden = true;
      $("consulta-encerrar").hidden = true;
      if (!g?.falhas) feedback("video-status", "Consulta encerrada. A sala foi fechada para o paciente.", "success");
      if (r.estado === "erro") {
        progresso("erro", formatarErroConsulta(r.erro || "A consulta não foi transcrita.", false));
        if ($("consulta-resumo-manual")) $("consulta-resumo-manual").hidden = false;
        $("consulta-progresso-titulo")?.focus?.();
      } else {
        progresso(r.estado || "transcrevendo", "Transcrevendo as falas do médico e do paciente neste servidor. O áudio é apagado logo depois.");
        $("consulta-progresso-titulo")?.focus?.();
        await acompanharPipeline(casoId);
      }
    } catch (error) {
      if (gravacaoFinalizadaSala) {
        pill("erro", "! Gravação parada — tente encerrar de novo");
      }
      const extra = gravacaoFinalizadaSala
        ? " O áudio já enviado continua pronto no servidor; clique em Encerrar consulta novamente."
        : "";
      feedback("video-status", `${error.message}${extra}`, "error");
    } finally {
      encerrandoConsulta = false;
      setButtonBusy("consulta-encerrar", false, "", "Encerrar consulta");
      $("consulta-encerrar").disabled = false;
    }
  };
  $("rascunhos-consulta-grid").addEventListener?.("click", event => {
    const alvo = event.target.closest?.("[data-ir-trecho]");
    if (alvo) focarTrecho(alvo.dataset.irTrecho);
  });
  if ($("resumo-consulta-texto")) {
    $("resumo-consulta-texto").oninput = () => atualizarAvisoResumoNaoSalvo();
  }
  $("resumo-consulta-salvar").onclick = async () => {
    if (!current) return;
    const texto = $("resumo-consulta-texto").value;
    if (!texto.trim()) { feedback("resumo-consulta-mensagem", "Escreva o resumo antes de salvar.", "error"); $("resumo-consulta-texto").focus(); return; }
    $("resumo-consulta-salvar").disabled = true;
    setButtonBusy("resumo-consulta-salvar", true, "Salvando…");
    try {
      const r = await api(`/api/acolhe/${encodeURIComponent(current.id)}/resumo-consulta/salvar`, { texto_final: texto });
      mostrarResumo(r);
      if ($("consulta-resumo-manual")) $("consulta-resumo-manual").hidden = true;
      feedback("resumo-consulta-mensagem", `Resumo salvo (versão ${r.versao}). Uso exclusivo da equipe.`, "success");
    } catch (error) { feedback("resumo-consulta-mensagem", error.message, "error"); }
    finally { setButtonBusy("resumo-consulta-salvar", false, "", "Salvar resumo"); $("resumo-consulta-salvar").disabled = false; }
  };
  $("resumo-consulta-copiar").onclick = async () => {
    const texto = $("resumo-consulta-texto").value;
    if (!texto.trim()) {
      feedback("resumo-consulta-mensagem", "Escreva ou gere o resumo antes de copiar.", "error");
      $("resumo-consulta-texto").focus();
      return;
    }
    try {
      if (!navigator.clipboard?.writeText) throw new Error("manual");
      await navigator.clipboard.writeText(texto);
      feedback("resumo-consulta-mensagem", "Resumo copiado. Cole no PEC e confira antes de salvar lá.", "success");
    } catch {
      $("resumo-texto-pec").value = texto; $("resumo-copia-manual").hidden = false;
      $("resumo-texto-pec").focus(); $("resumo-texto-pec").select();
      feedback("resumo-consulta-mensagem", "Não deu para copiar sozinho. O texto está selecionado abaixo: use Ctrl+C.");
    }
  };
  function limparConsulta() {
    pararPollPipeline();
    pararGravacao({ descartar: true });
    encerrandoConsulta = false;
    gravacaoFinalizadaSala = false;
    ultimosSegmentosConsulta = [];
    resumoSalvoTexto = "";
    if ($("resumo-consulta-texto")) $("resumo-consulta-texto").value = "";
    if ($("resumo-texto-pec")) $("resumo-texto-pec").value = "";
    if ($("resumo-copia-manual")) $("resumo-copia-manual").hidden = true;
    atualizarAvisoResumoNaoSalvo();
    progresso(null);
    pill(null);
    ["consulta-transcricao-bloco", "resumo-consulta-painel", "rascunhos-consulta-bloco", "consulta-resumo-manual"].forEach(id => { if ($(id)) $(id).hidden = true; });
    sincronizarGridRascunhos();
    $("consulta-encerrar").hidden = true;
    feedback("resumo-consulta-mensagem", "");
  }
  async function retomarConsulta(item) {  // ao abrir o caso de novo (ou recarregar), mostra o que já foi processado
    try {
      const d = await api(`/api/acolhe/${encodeURIComponent(item.id)}/consulta`);
      if (!current || current.id !== item.id) return;
      if (["transcrevendo", "gerando", "pronto"].includes(d.estado) || (d.estado === "erro" && (d.resumo_medico || d.orientacoes_id || d.segmentos?.length))) {
        await acompanharPipeline(item.id, false);
      }
    } catch { /* servidor sem a rota ou sem permissão: segue sem a consulta automática */ }
  }
  let scheduling = false;
  $("checkin-data").oninput = () => { $("checkin-data").removeAttribute("aria-invalid"); };
  $("form-agendar").onsubmit = async event => {
    event.preventDefault(); if (!current || scheduling) return;
    const date = new Date($("checkin-data").value);
    if (Number.isNaN(date.getTime()) || date.getTime() <= Date.now()) {
      $("checkin-data").setAttribute("aria-invalid", "true");
      feedback("agenda-mensagem", "Escolha data e horário futuros.", "error");
      $("checkin-data").focus();
      return;
    }
    $("checkin-data").removeAttribute("aria-invalid");
    scheduling = true;
    if ($("agendar-enviar")) $("agendar-enviar").disabled = true;
    setButtonBusy("agendar-enviar", true, "Salvando…");
    feedback("agenda-mensagem", "Agendando o retorno…");
    try {
      const r = await api(`/api/acolhe/${encodeURIComponent(current.id)}/checkin/agendar`, { quando: date.toISOString(), nota: $("checkin-nota").value.trim() });
      current.checkin_agendado = r.checkin_agendado;
      renderPreConsulta(current);
      feedback("agenda-mensagem", `Retorno agendado para ${dateText(r.checkin_agendado.quando)}. A data já aparece no link do paciente.`, "success");
    } catch (error) { feedback("agenda-mensagem", error.message, "error"); }
    finally {
      scheduling = false;
      setButtonBusy("agendar-enviar", false, "", "Agendar retorno");
      if ($("agendar-enviar")) $("agendar-enviar").disabled = false;
    }
  };
  window.addEventListener("pagehide", () => {
    pararPollConsulta();
    pararPollPipeline();
    pararGravacao({ descartar: true });
    video?.fechar?.({ silencioso: true, restaurarFoco: false, enviarBye: true });
    jitsi?.fechar({ silencioso: true, restaurarFoco: false });
    descartarGravacao("");
    clearTranscript("");
  });
  await selectCase("tele-mensagem", async item => {
    if (current?.id !== item.id) {
      videoReset(); descartarGravacao(""); clearTranscript(""); limparConsulta();
      draft = null; editedSinceApproval = false;
      if (dialog?.open) dialog.close();
      $("rascunho-painel").hidden = true; $("aprovadas-painel").hidden = true; $("manual-painel").hidden = true;
      $("copia-manual").hidden = true; $("texto-pec").value = "";
      if ($("notas-medico")) $("notas-medico").value = "";
      if ($("manual-texto")) $("manual-texto").value = "";
      if ($("concordancia")) $("concordancia").checked = false;
      if ($("declaracao")) $("declaracao").checked = false;
      ["orient-enviar", "orient-email", "orient-email-dica", "nova-entrada"].forEach(idBotao => { if ($(idBotao)) $(idBotao).hidden = false; });
      $("transcricao-conteudo").hidden = false;
      feedback("gravar-status", "");
      feedback("orient-mensagem", ""); feedback("orient-aprovar-mensagem", ""); feedback("aprovadas-mensagem", ""); feedback("agenda-mensagem", "");
    }  // trocar de caso nunca leva sala, gravação nem rascunho junto
    current = item; $("tele-conteudo").hidden = false;
    if ($("tele-identidade")) {
      $("tele-identidade").textContent = `${item.identificacao ? `${item.identificacao.nome}, ${item.identificacao.idade} anos · ` : ""}Caso #${item.id} · Da conversa ao plano aprovado pelo médico.`;
    }
    renderPreConsulta(item);
    const ehMedico = sessaoAtual()?.perfil === "medico";
    $("tele-perfil").textContent = ehMedico
      ? `Perfil da sessão: ${sessaoAtual()?.nome || "Médico(a)"}.`
      : `Perfil da sessão: ${sessaoAtual()?.nome || "equipe"} (somente visualização — teleconsulta e orientações são exclusivas do perfil médico).`;
    const d = item.decisao || {};
    const concluido = item.status === "concluido";
    const temOrientPub = Boolean(item.orientacao_enviada?.texto);
    videoBloqueio = !ehMedico
      ? "Acesso à sala de vídeo e às orientações exclusivo do perfil médico(a)."
      : concluido
        ? (temOrientPub
          ? "Teleconsulta concluída e orientações publicadas ao paciente. Consulte abaixo o resumo médico e as orientações enviadas."
          : "Atendimento concluído (classificado como Atendido na fila). A sala de vídeo não pode ser reaberta.")
        : d.ligar_192 ? "Caso com sinal de alarme: oriente ligar 192 agora. Sem teleconsulta."
        : !d.elegivel_teleconsulta ? "Sala de vídeo indisponível: a regra atual não libera teleconsulta para este caso. Encaminhe para atendimento presencial." : "";
    if ((modoVideoAtivo || !$("video-encerrar").hidden) && !videoBloqueio) {
      videoUI(true);
    } else if (ehMedico && item.sala_video && !videoBloqueio) {
      videoUI(false);
      salaAberta = true;
      $("video-encerrar").hidden = false;
      if ($("video-compartilhar")) $("video-compartilhar").hidden = false;
      if ($("consulta-concordancia-box")) $("consulta-concordancia-box").hidden = false;
      feedback("video-status", "Há uma sala de vídeo aberta para este caso. Clique em Abrir sala de vídeo para entrar ou em Encerrar sala.");
      consultarEstadoChamada();
      iniciarPollConsulta();
    } else {
      videoUI(false);
    }
    if (videoBloqueio) feedback("video-status", videoBloqueio, concluido && ehMedico ? "success" : "error");
    $("tele-revisar").href = caseURL("caso", item.id);
    const pessoaResumo = item.identificacao ? `${item.identificacao.nome}, ${item.identificacao.idade} anos · ` : "";
    const avisoCfm = d.orientar_presencial_pos_tele && d.elegivel_teleconsulta
      ? '<div class="warning">Resolução CFM nº 2.314/2022: teleconsulta permitida sem consulta presencial nos últimos 180 dias. Orientar acompanhamento presencial posterior (incluído automaticamente no rascunho de orientações).</div>'
      : "";
    const statusResumoHTML = concluido
      ? `<div class="feedback success">${temOrientPub ? "Atendimento concluído: orientações já publicadas ao paciente." : "Atendimento concluído (classificado como Atendido na fila)."}</div>`
      : d.ligar_192 ? '<div class="warning">Sinal de alarme: orientar SAMU 192 agora. Teleconsulta não se aplica.</div>'
      : !d.elegivel_teleconsulta ? '<div class="warning">Teleconsulta não liberada pela regra atual: encaminhar para atendimento presencial.</div>'
      : '<p>Elegível para teleconsulta pela regra; a decisão final é sua.</p>';
    $("tele-resumo").innerHTML = `<p><strong>${esc(pessoaResumo)}Caso #${esc(item.id)}</strong> ${badge(d.prioridade)}</p><p>Local sugerido: ${esc(places[d.local] || d.local)}</p>${statusResumoHTML}${avisoCfm}<details class="tele-context"><summary>Relato, justificativa e confirmações</summary><p class="summary-text">${esc(item.relato_mascarado || item.extracao?.texto || "Relato não informado; coletar manualmente.")}</p>${iaWarning(item)}${warningsHTML(d.avisos)}${reasonsHTML(d.motivos, item)}<h3>Lacunas e contradições</h3>${gapsHTML(d.lacunas)}<h3>Confirmações factuais</h3>${factsHTML(item)}</details>${agendaHTML(item)}`;
    const local = new Date(Date.now() - new Date().getTimezoneOffset() * 60000);
    $("checkin-data").min = local.toISOString().slice(0, 16);
    const saved = item.checkin_agendado;
    $("checkin-data").value = ""; $("checkin-nota").value = "";
    if (saved?.quando && !Number.isNaN(new Date(saved.quando).getTime())) {
      const date = new Date(saved.quando); $("checkin-data").value = new Date(date.getTime() - date.getTimezoneOffset() * 60000).toISOString().slice(0, 16); $("checkin-nota").value = saved.nota || "";
    }
    if (ehMedico) {
      await retomarConsulta(item);
      if (item.rascunhos?.length) {
        const ultimoRascunho = item.rascunhos[item.rascunhos.length - 1];
        if (!draft || draft.id !== ultimoRascunho) {
          try { await openDraft(ultimoRascunho); }
          catch (error) { feedback("orient-mensagem", error.message, "error"); }
        }
      }
    }
    if (concluido || !ehMedico) {
      $("transcricao-conteudo").hidden = true;
      if ($("nova-entrada")) $("nova-entrada").hidden = true;
      // Já publicado ou não-médico: oculta o editor do rascunho.
      $("rascunho-painel").hidden = true;
      if ($("orient-enviar")) $("orient-enviar").hidden = true;
      const mostrarEmailPosPub = Boolean(ehMedico && concluido && temOrientPub && item.identificacao?.email && !item.orientacao_enviada?.email_enviado_em);
      if ($("orient-email")) $("orient-email").hidden = !mostrarEmailPosPub;
      if ($("orient-email-dica")) $("orient-email-dica").hidden = !mostrarEmailPosPub;
      if (temOrientPub && $("aprovadas-painel").hidden) {
        $("aprovadas-painel").hidden = false;
        $("aprovadas-texto").textContent = item.orientacao_enviada.texto;
        $("aprovadas-carimbo").textContent = `Versão ${item.orientacao_enviada.versao || 1} publicada em ${dateText(item.orientacao_enviada.quando)}.`;
      }
      if (ehMedico && item.consulta?.resumo_medico?.texto_final && $("resumo-consulta-painel") && $("resumo-consulta-painel").hidden) {
        mostrarResumo(item.consulta.resumo_medico);
      }
    }
    controls();
  });
};
