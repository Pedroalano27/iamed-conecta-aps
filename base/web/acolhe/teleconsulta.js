/* Orientações v2. O servidor é a autoridade sobre aprovação, versão e entrega. */
"use strict";
window.AcolheTele = async function ({ $, api, esc, feedback, caseURL, dateText, badge, places, sessaoAtual, iaWarning, warningsHTML, reasonsHTML, gapsHTML, factsHTML, selectCase, agendaHTML, renderPreConsulta = () => {} }) {
  let current, draft, segments = [], busy = false, expiry, editedSinceApproval = false;
  const keys = new Map();
  const labels = { rascunho: "Rascunho", em_revisao: "Em revisão", aprovado: "Aprovado", envio_pendente: "Publicando", enviado: "Publicado", falha_envio: "Falha ao publicar" };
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
  function publicacaoAtual() {
    const publicada = current?.orientacao_enviada;
    return draft && publicada?.rascunho === draft.id && publicada.versao === draft.versao ? publicada : null;
  }
  function state(value) {
    $("orient-estado").textContent = labels[value] || value;
    $("orient-etapas").querySelectorAll("[data-state]").forEach(node => {
      if (node.dataset.state === value) node.setAttribute("aria-current", "step"); else node.removeAttribute("aria-current");
    });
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
    ["orient-enviar", "copiar-pec"].forEach(id => { $(id).disabled = busy || !hasApproval; });
    const emailBtn = $("orient-email");
    if (emailBtn) {
      const email = current?.identificacao?.email;
      const publicada = publicacaoAtual();
      emailBtn.disabled = busy || !hasApproval || !email || Boolean(publicada?.email_enviado_em);
      if (!busy) emailBtn.textContent = publicada?.email_enviado_em ? "Link enviado por e-mail" : publicada ? "Enviar link por e-mail" : "Publicar e enviar link por e-mail";
      $("orient-email-dica").textContent = email
        ? publicada?.email_enviado_em ? `Enviado para ${email} em ${dateText(publicada.email_enviado_em)}.` : `O link será enviado para ${email}.`
        : "O e-mail precisa ser informado no acolhimento para usar esta opção.";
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
  function render(value) {
    draft = value;
    feedback("orient-aprovar-mensagem", "");
    feedback("aprovadas-mensagem", "");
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
    const s = sessaoAtual();
    const resp = await fetch(`/api/acolhe/${encodeURIComponent(current.id)}/transcrever?falante=${trilha}&concordam=${$("concordancia").checked}`, {
      method: "POST", body: blob,
      headers: { "Content-Type": blob.type || "audio/webm", ...(s?.token ? { Authorization: `Bearer ${s.token}` } : {}) }
    });
    const dados = await resp.json().catch(() => ({}));
    if (!resp.ok) throw new Error(typeof dados.detail === "string" ? dados.detail : "A transcrição falhou. Siga com notas manuais.");
    return dados.segmentos || [];
  }
  $("gravar-iniciar").onclick = async () => {
    if (!current || busy || gravacao) return;
    if (!$("concordancia").checked) { feedback("gravar-status", "Antes de gravar, confirme que os participantes concordaram com a transcrição.", "error"); $("concordancia").focus(); return; }
    if (!navigator.mediaDevices?.getUserMedia || !window.MediaRecorder) { feedback("gravar-status", "Este navegador não grava áudio. Use o Chrome ou siga com notas manuais.", "error"); return; }
    let mic, tela = null;
    try { mic = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true } }); }
    catch { feedback("gravar-status", "O microfone não foi liberado. Permita o microfone no navegador ou siga com notas manuais.", "error"); return; }
    feedback("gravar-status", "Na janela que abrir, escolha esta aba e deixe marcado \"Compartilhar áudio da aba\": é assim que a fala do paciente entra.");
    try {
      tela = await navigator.mediaDevices.getDisplayMedia({ video: true, audio: { suppressLocalAudioPlayback: false }, preferCurrentTab: true, selfBrowserSurface: "include", systemAudio: "exclude" });
    } catch { tela = null; }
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
    gravacao = { trilhas, mic, tela, timer: setInterval(atualizarTempo, 1000) };
    uiGravando(true); atualizarTempo(); feedback("gravar-status", aviso); $("gravar-parar").focus();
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
  async function send(porEmail) {
    if (busy || !approved()) return;
    const botao = porEmail ? "orient-email" : "orient-enviar";
    let publicada = publicacaoAtual();
    setBusy(true); setButtonBusy(botao, true, publicada && porEmail ? "Enviando e-mail…" : "Publicando…");
    if (!publicada) state("envio_pendente");
    feedback("orient-mensagem", "Publicando no link do paciente…");
    feedback("aprovadas-mensagem", publicada && porEmail ? "Enviando o link por e-mail…" : "Publicando no link do paciente…");
    try {
      const rota = `/api/orientacoes/${encodeURIComponent(draft.id)}`;
      if (!publicada || !porEmail) {
        const response = await api(`${rota}/enviar`, { chave_idempotencia: idempotencyKey() });
        draft.estado = response.estado; state(response.estado);
        if (response.estado !== "enviado") throw new Error("Tente publicar novamente.");
        publicada ||= { rascunho: draft.id, versao: response.versao };
        current.orientacao_enviada = publicada;
      }
      let msg = `Versão ${publicada.versao} publicada no link "Meu atendimento" do paciente.`;
      if (porEmail) {
        setButtonBusy(botao, true, "Enviando e-mail…");
        const resposta = await api(`${rota}/email`, { versao: publicada.versao });
        publicada.email_enviado_em = resposta.enviado_em;
        msg += " O link foi enviado por e-mail.";
      }
      feedback("orient-mensagem", msg, "success");
      feedback("aprovadas-mensagem", msg, "success");
    } catch (error) {
      state(draft.estado);
      const msg = publicada ? `As orientações já estão no link do paciente. ${error.message}`
        : `A publicação não foi confirmada. ${error.message}`;
      feedback("orient-mensagem", msg, "error");
      feedback("aprovadas-mensagem", msg, "error");
    } finally { setButtonBusy(botao, false, "", "Publicar no Meu atendimento"); setBusy(false); }
  }
  $("orient-enviar").onclick = () => send(false);
  if ($("orient-email")) $("orient-email").onclick = () => send(true);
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
  let processamentoTimer = null;
  let salvandoConcordancia = false;
  let gravacaoChamada = null;
  let gravacaoAutorizada = false;
  let iniciandoGravacao = false;
  let finalizandoChamada = false;
  function pararPollConsulta() { clearTimeout(consultaTimer); consultaTimer = null; }
  function rotaConsulta(id = current.id) { return `/api/acolhe/${encodeURIComponent(id)}/consulta`; }

  function descartarGravacaoChamada() {
    if (!gravacaoChamada) return;
    for (const trilha of gravacaoChamada.trilhas) {
      trilha.rec.ondataavailable = null;
      if (trilha.rec.state !== "inactive") trilha.rec.stop();
      trilha.partes.length = 0;
    }
    gravacaoChamada = null;
  }

  async function iniciarGravacaoChamada() {
    if (!gravacaoAutorizada || modoVideoAtivo !== "webrtc" || !window.MediaRecorder || iniciandoGravacao || gravacaoChamada || finalizandoChamada) return;
    const sessao = video?.ativa?.();
    const medico = sessao?.getStreamLocal()?.getAudioTracks().find(t => t.readyState === "live");
    const paciente = sessao?.getStreamRemoto()?.getAudioTracks().find(t => t.readyState === "live" && !t.muted);
    if (!medico || !paciente) return;
    const id = current.id;
    const rota = rotaConsulta(id);
    iniciandoGravacao = true;
    try {
      const { gravacao } = await api(`${rota}/gravar`, {});
      if (current?.id !== id || !gravacaoAutorizada || finalizandoChamada || video.ativa() !== sessao) return;
      const mimeType = ["audio/webm;codecs=opus", "audio/mp4", "audio/ogg;codecs=opus"].find(t => MediaRecorder.isTypeSupported(t));
      const trilhas = Object.entries({ medico, paciente }).map(([falante, track]) => {
        const rec = new MediaRecorder(new MediaStream([track]), mimeType ? { mimeType } : undefined);
        const partes = [];
        rec.ondataavailable = e => { if (e.data.size) partes.push(e.data); };
        return { falante, rec, partes };
      });
      gravacaoChamada = { id, gravacao, trilhas };
      trilhas.forEach(t => t.rec.start(1000));
      feedback("consulta-processamento", "O áudio do médico e do paciente está sendo capturado. Ao encerrar a sala, as falas serão transcritas.");
    } catch (error) {
      descartarGravacaoChamada();
      feedback("consulta-processamento", `Não foi possível iniciar a gravação. ${error.message}`, "error");
    } finally { iniciandoGravacao = false; }
  }

  async function enviarGravacaoChamada(g) {
    const rota = rotaConsulta(g.id);
    if (!g.audios) {
      await Promise.all(g.trilhas.map(({ rec }) => new Promise(resolve => {
        if (rec.state === "inactive") { resolve(); return; }
        rec.addEventListener("stop", resolve, { once: true });
        rec.stop();
      })));
      g.audios = g.trilhas.map(t => ({ falante: t.falante, blob: new Blob(t.partes, { type: t.rec.mimeType || "audio/webm" }) }));
      g.trilhas.forEach(t => { t.partes.length = 0; });
    }
    if (!g.enviadas) g.enviadas = new Set();
    for (const { falante, blob } of g.audios) {
      if (g.enviadas.has(falante)) continue;
      const url = `${rota}/audio?falante=${falante}&gravacao=${encodeURIComponent(g.gravacao)}`;
      const resp = await fetch(url, { method: "POST", body: blob, signal: AbortSignal.timeout(90000), headers: {
        "Content-Type": blob.type, "Authorization": `Bearer ${sessaoAtual()?.token || ""}`,
      } });
      if (!resp.ok) {
        const erro = await resp.json().catch(() => ({}));
        throw new Error(typeof erro.detail === "string" ? erro.detail : "Falha ao enviar o áudio. Tente encerrar novamente.");
      }
      g.enviadas.add(falante);
    }
    await api(`${rota}/encerrar`, { gravacao: g.gravacao });
    gravacaoChamada = null;
  }

  function mostrarResumo(resumo) {
    if (!$("resumo-medico-painel")) return;
    $("resumo-medico-painel").hidden = !resumo;
    $("resumo-medico-texto").value = resumo?.texto_final || "";
    const fontes = ["motivo", "pontos", "decisoes", "pendencias"].flatMap(chave => resumo?.[chave] || []).filter(i => i.evidencia);
    $("resumo-medico-fontes").innerHTML = fontes.length
      ? `<details><summary>Conferir trechos do resumo</summary><ul>${fontes.map(i => `<li>${esc(i.texto)}<blockquote>${esc(speakerName(i.falante))}: ${esc(i.evidencia)}</blockquote></li>`).join("")}</ul></details>` : "";
  }

  async function acompanharProcessamento(id) {
    if (current?.id !== id) return;
    try {
      const dados = await api(rotaConsulta(id));
      if (current?.id !== id) return;
      if (dados.estado === "pronto") {
        mostrarResumo(dados.resumo_medico);
        if (dados.orientacoes_id && draft?.id !== dados.orientacoes_id) await openDraft(dados.orientacoes_id);
        feedback("consulta-processamento", "Os rascunhos da consulta estão prontos para revisão.", "success");
        return;
      }
      if (dados.estado === "erro") {
        feedback("consulta-processamento", dados.erro || "Não foi possível preparar os rascunhos. Use suas notas.", "error");
        return;
      }
      if (!["transcrevendo", "gerando"].includes(dados.estado)) return;
      feedback("consulta-processamento", dados.estado === "transcrevendo" ? "Transcrevendo o áudio da consulta…" : "Preparando os rascunhos para revisão…");
    } catch (error) {
      if ([401, 403, 404].includes(error.status)) return;
      feedback("consulta-processamento", "Não foi possível consultar o progresso. Tentando novamente…", "error");
    }
    processamentoTimer = setTimeout(() => acompanharProcessamento(id), 2500);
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
    const ligada = salaAberta && medico === true && paciente === true && (estado === "aguardando" || estado === "gravando");
    gravacaoAutorizada = ligada;
    if (ligada) iniciarGravacaoChamada();
    else if (!finalizandoChamada && gravacaoChamada) {
      descartarGravacaoChamada();
      feedback("consulta-processamento", "A gravação foi descartada após a retirada da concordância.");
    }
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
    if ($("video-transcricao-badge")) $("video-transcricao-badge").hidden = !ligada;
    video?.ativa?.()?.definirTranscricaoLigada?.(ligada);
  }
  async function consultarEstadoChamada() {
    if (!current || !salaAberta) return;
    try {
      const dados = await api(`/api/acolhe/${encodeURIComponent(current.id)}/consulta`);
      if (current && salaAberta) aplicarEstadoConsulta(dados);
    } catch (error) {
      if (error?.status === 404 || error?.status === 401 || error?.status === 403) {
        pararPollConsulta();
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
      }, 2500);
    };
    agendar();
  }
  function videoUI(aberta) {
    salaAberta = Boolean(aberta);
    $("video-abrir").hidden = aberta || !!videoBloqueio;
    if ($("video-abrir-jitsi")) $("video-abrir-jitsi").hidden = aberta || !!videoBloqueio || !jitsi;
    $("video-encerrar").hidden = !aberta;
    if ($("video-compartilhar")) $("video-compartilhar").hidden = !aberta;
    if ($("gravar-manual")) $("gravar-manual").hidden = aberta && modoVideoAtivo === "webrtc";
    if ($("transcricao-concordancia-manual")) $("transcricao-concordancia-manual").hidden = aberta && modoVideoAtivo === "webrtc";
    if (!aberta) {
      pararPollConsulta();
      if ($("video-transcricao-badge")) $("video-transcricao-badge").hidden = true;
      if ($("consulta-concordancia-box")) $("consulta-concordancia-box").hidden = true;
      if ($("video-links")) {
        $("video-links").hidden = true;
        $("video-link-paciente").value = "";
        $("video-link-medico").value = "";
      }
    }
  }
  function videoReset(opts = {}) {
    pararPollConsulta();
    modoVideoAtivo = null;
    video?.fechar?.({ silencioso: true, restaurarFoco: false, enviarBye: Boolean(opts.enviarBye), origem: opts.origem || "fechar" });
    jitsi?.fechar({ silencioso: true, restaurarFoco: false });
    $("video-palco").replaceChildren();
    videoUI(false);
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
          } else if (tipo === "erro") feedback("video-status", d.mensagem, "error");
        }
      });
      if (r.ok) {
        modoVideoAtivo = "jitsi";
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
  $("video-abrir").onclick = async () => {
    if (!current) return;
    if (!video && !jitsi) { feedback("video-status", SEM_VIDEO, "error"); return; }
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
        elementoRetornoFoco: $("video-abrir"),
        onAlternativaJitsi: jitsi ? () => abrirSalaJitsi(sala) : undefined,
        onStreamRemoto: () => iniciarGravacaoChamada(),
        onEncerrar: () => $("video-encerrar").click(),
        onEstado: (_estado, msg) => {
          if (msg) feedback("video-status", msg);
        },
        onSaiu: ({ origem }) => {
          modoVideoAtivo = null;
          if (origem === "local") {
            videoUI(false);
            if (!finalizandoChamada) feedback("video-status", "Você saiu da chamada. A sala continua aberta para o paciente até você clicar em Encerrar sala.");
            $("video-encerrar").hidden = false;
          } else if (origem === "sala_fechada") {
            videoUI(false);
            feedback("video-status", "Sala encerrada. Ela não aparece mais no link do paciente.");
          }
        },
        onErro: ({ mensagem }) => {
          if (mensagem) feedback("video-status", mensagem, "error");
        }
      });
      if (r.ok) {
        modoVideoAtivo = "webrtc";
        videoUI(true);
        if ($("consulta-concordancia-box")) $("consulta-concordancia-box").hidden = false;
        await consultarEstadoChamada();
        iniciarPollConsulta();
        feedback("video-status", "Sala aberta. O paciente entra no celular pelo link \"Meu atendimento\".", "success");
      } else {
        // A sala já foi aberta no servidor: permite tentar novamente, usar Jitsi ou encerrar.
        $("video-encerrar").hidden = false;
        if (r.erro?.message) feedback("video-status", r.erro.message, "error");
      }
    } catch (error) { feedback("video-status", error.message, "error"); }
    finally {
      setButtonBusy("video-abrir", false, "", "Abrir sala de vídeo");
      $("video-abrir").disabled = false;
      if ($("video-abrir-jitsi")) $("video-abrir-jitsi").disabled = false;
    }
  };
  if ($("video-abrir-jitsi")) $("video-abrir-jitsi").onclick = () => abrirSalaJitsi();
  $("video-encerrar").onclick = async () => {
    if (!current || finalizandoChamada) return;
    const id = current.id;
    finalizandoChamada = true;
    $("video-encerrar").disabled = true;
    setButtonBusy("video-encerrar", true, "Encerrando…");
    try {
      const g = gravacaoChamada;
      if (g) {
        feedback("consulta-processamento", "Enviando as duas trilhas de áudio para transcrição…");
        await enviarGravacaoChamada(g);
      } else {
        await api(`/api/acolhe/${encodeURIComponent(id)}/sala/encerrar`, {});
      }
      videoReset({ origem: "encerrar" });
      feedback("video-status", "Sala encerrada.", "success");
      if (g) acompanharProcessamento(id);
      $("video-abrir").focus();
    } catch (error) {
      feedback("video-status", error.message, "error");
      feedback("consulta-processamento", "O encerramento não foi confirmado. Tente novamente.", "error");
    } finally {
      finalizandoChamada = false;
      setButtonBusy("video-encerrar", false, "", "Encerrar sala"); $("video-encerrar").disabled = false;
    }
  };
  if ($("video-compartilhar")) $("video-compartilhar").onclick = async () => {
    const botao = $("video-compartilhar");
    botao.disabled = true;
    try {
      const links = await api(`/api/acolhe/${encodeURIComponent(current.id)}/sala/link`, {});
      $("video-link-paciente").value = new URL(links.paciente, window.location.href).href;
      $("video-link-medico").value = new URL(links.medico, window.location.href).href;
      $("video-links").hidden = false;
      $("video-link-paciente").select();
      $("video-link-paciente").focus();
    } catch (error) { feedback("video-status", error.message, "error"); }
    finally { botao.disabled = false; }
  };
  if ($("resumo-medico-salvar")) $("resumo-medico-salvar").onclick = async () => {
    const botao = $("resumo-medico-salvar");
    botao.disabled = true;
    try {
      await api(`/api/acolhe/${encodeURIComponent(current.id)}/resumo-consulta/salvar`, { texto_final: $("resumo-medico-texto").value });
      feedback("resumo-medico-status", "Resumo salvo.", "success");
    } catch (error) { feedback("resumo-medico-status", error.message, "error"); }
    finally { botao.disabled = false; }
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
        feedback("consulta-concordancia-status", "Os dois concordaram com a transcrição.", "success");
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
    feedback("agenda-mensagem", "Combinando próximo check-in…");
    try {
      const r = await api(`/api/acolhe/${encodeURIComponent(current.id)}/checkin/agendar`, { quando: date.toISOString(), nota: $("checkin-nota").value.trim() });
      current.checkin_agendado = r.checkin_agendado;
      renderPreConsulta(current);
      feedback("agenda-mensagem", `Check-in combinado para ${dateText(r.checkin_agendado.quando)}. A data já aparece no link do paciente.`, "success");
    } catch (error) { feedback("agenda-mensagem", error.message, "error"); }
    finally {
      scheduling = false;
      setButtonBusy("agendar-enviar", false, "", "Combinar check-in");
      if ($("agendar-enviar")) $("agendar-enviar").disabled = false;
    }
  };
  window.addEventListener("pagehide", () => {
    pararPollConsulta();
    clearTimeout(processamentoTimer);
    descartarGravacaoChamada();
    video?.fechar?.({ silencioso: true, restaurarFoco: false, enviarBye: true });
    jitsi?.fechar({ silencioso: true, restaurarFoco: false });
    descartarGravacao("");
    clearTranscript("");
  });
  await selectCase("tele-mensagem", async item => {
    if (current?.id !== item.id) {
      clearTimeout(processamentoTimer);
      mostrarResumo(null);
      videoReset(); descartarGravacao(""); clearTranscript("");
      draft = null; editedSinceApproval = false;
      $("rascunho-painel").hidden = true; $("aprovadas-painel").hidden = true; $("manual-painel").hidden = true;
      $("copia-manual").hidden = true; $("texto-pec").value = "";
      $("transcricao-conteudo").hidden = false;
      feedback("orient-mensagem", ""); feedback("orient-aprovar-mensagem", ""); feedback("aprovadas-mensagem", ""); feedback("agenda-mensagem", "");
    }  // trocar de caso nunca leva sala, gravação nem rascunho junto
    current = item; $("tele-conteudo").hidden = false;
    if ($("tele-identidade")) {
      $("tele-identidade").textContent = `${item.identificacao ? `${item.identificacao.nome}, ${item.identificacao.idade} anos · ` : ""}Caso #${item.id} · Da conversa ao plano aprovado pelo médico.`;
    }
    renderPreConsulta(item);
    $("tele-perfil").textContent = `Perfil da sessão: ${sessaoAtual()?.nome || "equipe"}.`;
    const d = item.decisao || {};
    videoBloqueio = d.ligar_192 ? "Caso com sinal de alarme: oriente ligar 192 agora. Sem teleconsulta."
      : !d.elegivel_teleconsulta ? "Sala de vídeo indisponível: a regra atual não libera teleconsulta para este caso. Encaminhe para atendimento presencial." : "";
    if (!$("video-encerrar").hidden && !videoBloqueio) {
      videoUI(true);
    } else if (item.sala_video && !videoBloqueio) {
      videoUI(false);
      salaAberta = true;
      $("video-encerrar").hidden = false;
      if ($("consulta-concordancia-box")) $("consulta-concordancia-box").hidden = false;
      feedback("video-status", "Há uma sala de vídeo aberta para este caso. Clique em Abrir sala de vídeo para entrar ou em Encerrar sala.");
      consultarEstadoChamada();
      iniciarPollConsulta();
    } else {
      videoUI(false);
    }
    if (videoBloqueio) feedback("video-status", videoBloqueio, "error");
    $("tele-revisar").href = caseURL("caso", item.id);
    const pessoaResumo = item.identificacao ? `${item.identificacao.nome}, ${item.identificacao.idade} anos · ` : "";
    $("tele-resumo").innerHTML = `<p><strong>${esc(pessoaResumo)}Caso #${esc(item.id)}</strong> ${badge(d.prioridade)}</p><p>Local sugerido: ${esc(places[d.local] || d.local)}</p>${d.ligar_192 ? '<div class="warning">Sinal de alarme: orientar SAMU 192 agora. Teleconsulta não se aplica.</div>' : !d.elegivel_teleconsulta ? '<div class="warning">Teleconsulta não liberada pela regra atual: encaminhar para atendimento presencial.</div>' : '<p>Elegível para teleconsulta pela regra; a decisão final é sua.</p>'}<details class="tele-context"><summary>Relato, justificativa e confirmações</summary><p class="summary-text">${esc(item.relato_mascarado || item.extracao?.texto || "Relato não informado; coletar manualmente.")}</p>${iaWarning(item)}${warningsHTML(d.avisos)}${reasonsHTML(d.motivos, item)}<h3>Lacunas e contradições</h3>${gapsHTML(d.lacunas)}<h3>Confirmações factuais</h3>${factsHTML(item)}</details>${agendaHTML(item)}`;
    const local = new Date(Date.now() - new Date().getTimezoneOffset() * 60000);
    $("checkin-data").min = local.toISOString().slice(0, 16);
    const saved = item.checkin_agendado;
    $("checkin-data").value = ""; $("checkin-nota").value = "";
    if (saved?.quando && !Number.isNaN(new Date(saved.quando).getTime())) {
      const date = new Date(saved.quando); $("checkin-data").value = new Date(date.getTime() - date.getTimezoneOffset() * 60000).toISOString().slice(0, 16); $("checkin-nota").value = saved.nota || "";
    }
    if (item.rascunhos?.length) {
      try { await openDraft(item.rascunhos[item.rascunhos.length - 1]); }
      catch (error) { feedback("orient-mensagem", error.message, "error"); }
    }
    if (item.consulta && ["transcrevendo", "gerando", "pronto", "erro"].includes(item.consulta.estado)) acompanharProcessamento(item.id);
    controls();
  });
};
