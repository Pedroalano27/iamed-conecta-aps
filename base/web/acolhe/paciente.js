/* Entrada v2: a voz só escreve no relato; respostas de alarme exigem clique explícito. */
"use strict";

// Os desenhos só complementam as perguntas do formulário.
const questionPictures = {
  dor_peito: '<path d="M33 15v9l-16 7a9 9 0 0 0-5 8v37m51-61v9l16 7a9 9 0 0 1 5 8v37M26 49v27m44-27v27M48 61 36 49a8 8 0 0 1 12-10 8 8 0 0 1 12 10Z"/><path d="m54 27 4-6m7 12 6-4"/>',
  falta_ar: '<path d="M46 16v23l-8 8m12-31v23l8 8M41 32c-4-7-9-6-14 0-8 9-13 23-13 36 0 7 6 11 12 8l13-5a6 6 0 0 0 4-6V51m12-19c4-7 9-6 14 0 8 9 13 23 13 36 0 7-6 11-12 8l-13-5a6 6 0 0 1-4-6V51"/><path d="M23 17h12m26 0h12"/>',
  boca_torta_fraqueza_fala: '<circle cx="35" cy="31" r="17"/><path d="M27 29h.01m16 0h.01m-15 11 13-4M35 48v23m0-18L10 46m25 8 20 12M24 80l11-9 11 9M59 14h24v20H68l-9 7V14Zm7 8h10m-10 5h7"/>',
  visao_alterada: '<path d="M10 49s15-21 38-21 38 21 38 21-15 21-38 21S10 49 10 49Z"/><circle cx="48" cy="49" r="11"/><path d="M48 14v6M28 16l4 6m36-6-4 6M48 78v6"/>',
  desmaio_confusao: '<circle cx="72" cy="59" r="8"/><path d="m15 62 11 9 20 1 14-10m-44 1 13-11 17 11 10-4m-41 22h67M58 25h.01m8-8 6-5m6 14 7-1m-20 9 1 6"/>',
  dor_cabeca_subita_forte: '<path d="M22 74V53c0-15 9-26 23-29m13 0c13 4 19 14 19 25l8 10h-9v9a6 6 0 0 1-6 6h-9v10M40 84v-7M51 19l-8 13h13l-8 14m-18-27-5-5m47 8 6-4m-27-7V6"/>',
  gestacao: '<circle cx="45" cy="18" r="8"/><path d="M39 30c-6 3-9 9-9 16v15h8v22m15-53 6 13c10 3 16 9 16 18H53v22M38 61h15m-9-22 4 13h14"/>',
  urina_inchaco: '<path d="M33 17c-3 7-12 17-12 25a12 12 0 0 0 24 0c0-8-9-18-12-25Zm21 18 2 19-9 13-16 5a5 5 0 0 0 2 10h38c6 0 10-5 8-10l-6-15 2-22m-4 29c-6-4-12-4-19 0"/>',
  palpitacao_tontura: '<path d="M48 77 16 46a16 16 0 0 1 23-23l9 9 9-9a16 16 0 0 1 23 23L48 77Z"/><path d="M8 49h24l7-12 8 24 8-17 5 5h28"/>',
  risco_alto: '<path d="M48 11c10 7 20 10 31 11v23c0 19-11 32-31 41-20-9-31-22-31-41V22c11-1 21-4 31-11Z"/><path d="M43 32h10v12h12v10H53v12H43V54H31V44h12Z"/>'
};

window.AcolhePatient = async function ({ $, api, esc, feedback, caseURL, warningsHTML, iaWarning, EPISODIO_KEY = "acolhe_episodio", lembrarEpisodio = () => {} }) {
  const data = { consentimento: false, quem_preenche: "paciente", alarmes: {}, identificacao: null };
  const panels = ["consentimento", "autor", "identificacao", "perguntas", "relato", "resposta"];
  const stepNames = { consentimento: "Antes de começar", autor: "Como responder", identificacao: "Identificação", perguntas: "Perguntas rápidas", relato: "Conte o que sente", resposta: "Resumo e próximo passo" };
  const modeButtons = Array.from(document.querySelectorAll("[data-modo]"));
  const humanDialog = $("humano-modal");
  let questions = [], index = 0, pending = false, submitted = false, emergencyShown = false, currentStep = "consentimento";
  let mode = "texto", result, recognition, recording = false, spoken = "";
  let alarmMessage = "Não espere pela unidade. Ligue para o SAMU 192 agora.";
  let ajudaSeq = 0, ultimaAjudaFalada = "", ajudaCarregando = false, ajudaFalhou = false, conversaErroVazio = false;
  // Chave de idempotência fica apenas em memória nesta página (nunca em storage, URL ou logs).
  let idempotencyAttempt = null;
  const chat = { msgs: [], sugestoes: [], perguntados: [], ativo: true, iniciado: false, pendente: false, confirmar: null };
  // UBS escolhida na tela inicial ou pelo link da UBS (?ubs=<slug>). Sem escolha, o servidor usa a UBS de referência.
  let ubsEscolhida = null;
  (async () => {
    let slug = "";
    try {
      slug = new URLSearchParams(window.location?.search || "").get("ubs") || "";
      if (slug) localStorage.setItem("acolhe_ubs", slug); else slug = localStorage.getItem("acolhe_ubs") || "";
    } catch { /* modo privado */ }
    if (!slug) return;
    try {
      const { unidades = [] } = await api("/api/acolhe/ubs");
      ubsEscolhida = unidades.find(u => u.slug === slug) || null;
    } catch { return; }
    const aviso = $("ubs-paciente");
    if (ubsEscolhida && aviso) {
      aviso.innerHTML = `Sua UBS: <strong>${esc(ubsEscolhida.nome)}</strong> · <a href="index.html?trocar=1">trocar</a>`;
      aviso.hidden = false;
    }
  })();
  let lastChatPessoaLabel = "";
  const Speech = window.SpeechRecognition || window.webkitSpeechRecognition;
  // Voz neural pré-gerada para as frases FIXAS (perguntas e mensagens das regras): sem custo por uso,
  // funciona offline e nenhum dado do paciente vai para serviço de voz. Texto sem áudio usa a voz do navegador.
  let audioMap = {}, player = null, speakingButton = null;
  const norm = t => String(t || "").replace(/\s+/g, " ").trim();
  fetch("audio/manifest.json").then(r => r.ok ? r.json() : {}).then(m => { audioMap = m || {}; }).catch(() => {});
  function clearSpeakingButton(btn = speakingButton) {
    if (!btn) return;
    btn.setAttribute?.("aria-pressed", "false");
    if (btn.id === "ouvir-pergunta") {
      btn.setAttribute?.("aria-label", "Ouvir a pergunta");
      btn.setAttribute?.("title", "Ouvir a pergunta");
    } else {
      if (btn.dataset?.ouvir != null) btn.setAttribute?.("aria-label", "Ouvir fala do assistente");
      if (btn.dataset?.playLabel) btn.textContent = btn.dataset.playLabel;
    }
    if (speakingButton === btn) speakingButton = null;
  }
  function stopSpeech() {
    clearSpeakingButton();
    if (player) { player.pause(); player = null; }
    window.speechSynthesis?.cancel();
  }
  function speakBrowser(text, btn = null) {
    if (!window.speechSynthesis || !window.SpeechSynthesisUtterance) { clearSpeakingButton(btn); return; }
    try {
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.lang = "pt-BR";
      utterance.onend = () => clearSpeakingButton(btn);
      utterance.onerror = (e) => { clearSpeakingButton(btn); if (e?.error === "interrupted" || e?.error === "canceled") return; feedback("voz-status", "Não foi possível ler em voz alta. O texto continua disponível."); };
      window.speechSynthesis.speak(utterance);
    } catch { clearSpeakingButton(btn); feedback("voz-status", "Áudio indisponível. Continue pelo texto."); }
  }
  function speak(text, forcar = false, btn = null, stopLabel = "Parar áudio", playLabel = "") {
    if (!forcar && mode !== "voz") return;  // leitura automática só no modo voz; "Ouvir de novo" sempre lê
    if (btn && speakingButton === btn) { stopSpeech(); return; }
    stopSpeech();
    if (btn) {
      speakingButton = btn;
      btn.setAttribute?.("aria-pressed", "true");
      if (btn.id === "ouvir-pergunta") {
        btn.setAttribute?.("aria-label", "Parar leitura da pergunta");
        btn.setAttribute?.("title", "Parar leitura da pergunta");
      } else {
        if (btn.dataset?.ouvir != null) btn.setAttribute?.("aria-label", "Parar fala do assistente");
        if (btn.dataset && !btn.dataset.playLabel) btn.dataset.playLabel = playLabel || btn.textContent || "Ouvir";
        btn.textContent = stopLabel;
      }
    }
    const file = audioMap[norm(text)];
    if (!file) { speakBrowser(text, btn); return; }
    const audio = new Audio(`audio/${file}`);
    player = audio;
    audio.onended = () => { if (player === audio) player = null; clearSpeakingButton(btn); };
    audio.play().catch(() => { if (player === audio) { player = null; speakBrowser(text, btn); } });
  }
  function stopVoice() {
    if (recording) { try { recognition.stop(); } catch { /* O serviço pode ter encerrado antes. */ } }
  }
  function showModes(open) {
    $("modos-persistentes").hidden = !open;
    $("trocar-modo").setAttribute("aria-expanded", String(open));
    $("fechar-modos").hidden = !open || currentStep === "autor";
    if (!open) feedback("modo-status", "");
  }
  function showStep(name) {
    if (name !== "relato") stopVoice();
    stopSpeech();
    currentStep = name;
    panels.forEach(key => { $(`passo-${key}`).hidden = key !== name; });
    const step = panels.indexOf(name) + 1;
    $("progresso").dataset.step = String(step);
    $("passo-texto").textContent = `Passo ${step} de ${panels.length}`;
    $("passo-visivel").textContent = `Passo ${step} de ${panels.length} · ${stepNames[name] || ""}`;
    $("trocar-modo").hidden = name === "autor";
    updateModeIndicator();
    const hideHuman = step < 4 || submitted;
    $("humano").hidden = hideHuman;
    if ($("humano-dica")) $("humano-dica").hidden = hideHuman;
    showModes(name === "autor");
    $(name === "perguntas" ? "pergunta-titulo" : `${name}-titulo`).focus();
    if (name === "relato" && chat.ativo && !chat.iniciado) { chat.iniciado = true; turno(); }
  }
  function updateQuestionHint() {
    if (!questions[index]) return;
    const level = questions[index][2];
    const sobreOutro = data.quem_preenche !== "paciente";
    $("pergunta-dica").textContent = level === "historico"
      ? (sobreOutro ? "Pense na saúde da pessoa em geral." : "Pense na sua saúde em geral.")
      : (sobreOutro ? "Pense em como a pessoa está agora." : "Pense em como você está agora.");
  }
  function question() {
    if (index >= questions.length) { showStep("relato"); return; }
    const [id, text] = questions[index];
    const picture = Object.hasOwn(questionPictures, id) ? questionPictures[id] : "";
    $("pergunta-figura").innerHTML = picture
      ? `<svg viewBox="0 0 96 96" aria-hidden="true" focusable="false">${picture}</svg>` : "";
    $("pergunta-numero").textContent = `Pergunta ${index + 1} de ${questions.length}`;
    updateQuestionHint();
    $("pergunta-titulo").textContent = text;
    document.querySelectorAll("[data-resposta]").forEach(b => b.setAttribute("aria-pressed", String(data.alarmes[id] === b.dataset.resposta)));
    ajudaSeq++; ultimaAjudaFalada = "";
    ajudaCarregando = false; ajudaFalhou = false;
    $("ajuda-pergunta").hidden = true; $("ajuda-ouvir").hidden = true;
    $("nao-entendi").setAttribute("aria-expanded", "false");
    $("ajuda-texto").textContent = ""; $("ajuda-lembrete").textContent = ""; $("ajuda-duvida").value = "";
    $("ajuda-duvida").disabled = false; $("ajuda-duvida").removeAttribute("aria-invalid");
    feedback("ajuda-duvida-erro", "");
    $("ajuda-enviar").disabled = false; $("ajuda-enviar").removeAttribute("aria-busy"); $("ajuda-enviar").textContent = "Perguntar";
    showStep("perguntas");
    speak(text);
  }
  function emergency(stop = true) {
    emergencyShown = true;
    // Renderização síncrona: não depende do TTS, da rede ou da IA.
    $("alarme-live").innerHTML = `<section class="emergency" aria-labelledby="emergencia-titulo"><h2 id="emergencia-titulo" tabindex="-1">Ligue 192 agora</h2><p>${esc(alarmMessage)}</p><a class="button call-button" href="tel:192">Ligar para 192</a><p>Enviar o formulário não chama o SAMU. Não espere pela equipe.</p>${stop ? '<button type="button" id="enviar-alarme" class="secondary">Enviar estas respostas agora</button> <button type="button" id="continuar-alarme" class="secondary">Continuar preenchendo (opcional)</button>' : ""}</section>`;
    if (stop) {
      panels.forEach(key => { $(`passo-${key}`).hidden = true; });
      $("trocar-modo").hidden = true;
      $("modo-ativo").hidden = true;
      showModes(false);
      $("enviar-alarme").addEventListener("click", () => submit(null, true));
      $("continuar-alarme").addEventListener("click", () => { emergency(false); question(); });
    }
    $("emergencia-titulo").focus();
    stopVoice();
    speak(alarmMessage, true);
  }
  function who() { return data.quem_preenche === "familiar" ? "acompanhante" : data.quem_preenche; }
  const valueText = value => ({
    presente: "Sim, está acontecendo",
    negado: "Não está acontecendo",
    contraditorio: "Há informações diferentes; precisamos conferir",
    nao_informado: "Não informado",
    sim: "Sim",
    nao: "Não",
    nao_sei: "Não sei",
    sem_evidencia: "Não confirmado no relato"
  }[value] || value);
  function renderFacts() {
    const facts = result.fatos_para_confirmar || [];
    $("resposta-titulo").textContent = facts.length ? "Foi isso que você quis dizer?" : "Seu acolhimento foi enviado";
    $("fatos-lista").innerHTML = facts.map((fact, i) => {
      const isAlarm = questions.some(([id]) => id === fact.campo);
      const hint = isAlarm ? ' placeholder="Ex.: Sim, Não ou Não sei"' : "";
      return `<article class="fact-card" data-fact="${i}"><h3>${esc(fact.rotulo)}</h3><p>${esc(valueText(fact.valor))}</p>${fact.status === "incerto" ? '<p class="warning">A informação ficou incerta. Confira com atenção.</p>' : ""}<div class="fact-actions"><button type="button" data-action="confirmar" aria-pressed="false">Confirmar</button><button type="button" class="secondary" data-action="corrigir" aria-pressed="false" aria-expanded="false">Corrigir</button><button type="button" class="secondary" data-action="nao_sei" aria-pressed="false">Não sei</button><button type="button" class="secondary" data-action="pendente" aria-pressed="false">Deixar pendente</button></div><form data-correction hidden novalidate><label for="correcao-${i}">Como deve ficar esta informação?</label>${isAlarm ? '<p class="small muted">Escreva Sim, Não ou Não sei.</p>' : ""}<input id="correcao-${i}" required maxlength="500"${hint} aria-describedby="fato-status-${i}"><button type="submit">Salvar correção</button><button type="button" data-cancel class="text-button">Cancelar correção</button></form><p id="fato-status-${i}" data-fact-status class="feedback" role="status" aria-live="polite"></p></article>`;
    }).join("") || '<p>Não há outros pontos para confirmar agora. A equipe vai conferir suas respostas com você.</p>';
    const gaps = result.lacunas || [];
    const list = $("lacunas-paciente");
    list.hidden = !gaps.length;
    list.innerHTML = gaps.length ? `<summary>O que a equipe vai conferir</summary><ul>${gaps.map(l => `<li>${esc(l === "PA atual: não informada" ? "Qual foi a última medida da sua pressão?" : l)}</li>`).join("")}</ul>` : "";
  }
  async function saveFact(card, action, value) {
    if (card.dataset.pending) return;
    const fact = result.fatos_para_confirmar[Number(card.dataset.fact)];
    const alarm = questions.some(([id]) => id === fact.campo);
    const status = card.querySelector("[data-fact-status]");
    const input = card.querySelector("input");
    if (action === "nao_sei") value = "nao_sei";
    if (alarm && value != null) {
      const normalized = String(value).trim().toLocaleLowerCase("pt-BR");
      const options = { sim: "sim", presente: "sim", nao: "nao", "não": "nao", negado: "nao", nao_sei: "nao_sei", "não sei": "nao_sei", "nao sei": "nao_sei" };
      if (action === "corrigir" && !options[normalized]) {
        status.className = "feedback error";
        status.textContent = "Para corrigir este sinal de alarme, escreva Sim, Não ou Não sei. A equipe pode esclarecer outras informações na consulta.";
        input?.setAttribute("aria-invalid", "true");
        input?.focus(); return;
      }
      value = options[normalized] || value;
    }
    input?.removeAttribute("aria-invalid");
    let priorityRaised = false;
    card.dataset.pending = "true";
    card.querySelectorAll("button").forEach(b => { b.disabled = true; });
    status.className = "feedback";
    status.textContent = "Registrando…";
    try {
      const response = await api(`/api/acolhe/${encodeURIComponent(result.id)}/fatos`, { campo: fact.campo, acao: action, valor: value, quem: who() });
      status.className = "feedback success";
      status.textContent = `${({ confirmar: "Fato confirmado", corrigir: "Correção registrada", nao_sei: "Registrado: não sei", pendente: "Deixado pendente" })[action]}. ${response.aviso}`;
      (card.querySelectorAll?.("[data-action]") || []).forEach(b => b.setAttribute?.("aria-pressed", String(b.dataset?.action === action)));
      if (action === "corrigir" || action === "nao_sei") {
        fact.valor = value;
        const valEl = card.querySelector("h3 + p");
        if (valEl) valEl.textContent = valueText(value);
      }
      card.querySelector("[data-correction]").hidden = true;
      card.querySelector('[data-action="corrigir"]')?.setAttribute?.("aria-expanded", "false");
      if (response.subiu_prioridade) {
        priorityRaised = true;
        feedback("paciente-erro", "A equipe recebeu a mudança e vai olhar o seu caso mais rápido.", "caution");
        const lead = document.querySelector("#resposta-conteudo .lead");
        if (response.mensagem_paciente) {
          spoken = response.mensagem_paciente;
          if (lead) lead.textContent = response.mensagem_paciente;
        }
        if (response.prioridade === "imediato") {
          $("barreira").hidden = true;
          emergency(false);
        } else {
          if (response.local && !["presencial_ubs", "agendamento"].includes(response.local)) $("barreira").hidden = true;
          $("paciente-erro").focus();
        }
      }
    } catch (error) { status.className = "feedback error"; status.textContent = error.message; }
    finally {
      delete card.dataset.pending;
      card.querySelectorAll("button").forEach(b => { b.disabled = false; });
      if (!priorityRaised) card.querySelector(`[data-action="${action}"]`)?.focus?.();
    }
  }
  $("fatos-lista").addEventListener("input", event => {
    const card = event.target.closest?.("[data-fact]");
    if (!card) return;
    card.querySelector("input")?.removeAttribute("aria-invalid");
    const status = card.querySelector("[data-fact-status]");
    if (status && status.className === "feedback error") { status.className = "feedback"; status.textContent = ""; }
  });
  $("fatos-lista").addEventListener("click", event => {
    const card = event.target.closest("[data-fact]");
    if (!card) return;
    const button = event.target.closest("[data-action]");
    if (event.target.closest("[data-cancel]")) {
      card.querySelector("input")?.removeAttribute("aria-invalid");
      const status = card.querySelector("[data-fact-status]");
      if (status && status.className === "feedback error") { status.className = "feedback"; status.textContent = ""; }
      card.querySelector("[data-correction]").hidden = true;
      card.querySelector('[data-action="corrigir"]')?.setAttribute?.("aria-expanded", "false");
      card.querySelector('[data-action="corrigir"]')?.focus();
    }
    if (!button) return;
    if (button.dataset.action === "corrigir") {
      const form = card.querySelector("[data-correction]");
      const opening = form.hidden;
      card.querySelector("input")?.removeAttribute("aria-invalid");
      const status = card.querySelector("[data-fact-status]");
      if (status && status.className === "feedback error") { status.className = "feedback"; status.textContent = ""; }
      form.hidden = !opening;
      button.setAttribute?.("aria-expanded", String(opening));
      if (opening) card.querySelector("input").focus();
      else button.focus?.();
      return;
    }
    saveFact(card, button.dataset.action, button.dataset.action === "confirmar" ? String(result.fatos_para_confirmar[Number(card.dataset.fact)].valor) : null);
  });
  $("fatos-lista").addEventListener("keydown", event => {
    if (event.key !== "Escape") return;
    const card = event.target.closest?.("[data-fact]");
    const form = card?.querySelector?.("[data-correction]");
    if (!form || form.hidden) return;
    event.preventDefault();
    card.querySelector("input")?.removeAttribute("aria-invalid");
    const status = card.querySelector("[data-fact-status]");
    if (status && status.className === "feedback error") { status.className = "feedback"; status.textContent = ""; }
    form.hidden = true;
    const editBtn = card.querySelector('[data-action="corrigir"]');
    editBtn?.setAttribute?.("aria-expanded", "false");
    editBtn?.focus?.();
  });
  $("fatos-lista").addEventListener("submit", event => {
    event.preventDefault();
    const card = event.target.closest("[data-fact]");
    if (!card) return;
    const input = card.querySelector("input");
    const value = input.value.trim();
    if (!value) {
      const status = card.querySelector("[data-fact-status]");
      status.className = "feedback error";
      status.textContent = "Escreva como deve ficar esta informação antes de salvar.";
      input.setAttribute("aria-invalid", "true");
      input.focus();
      return;
    }
    input.removeAttribute("aria-invalid");
    saveFact(card, "corrigir", value);
  });
  function generateIdempotencyKey() {
    const cryptoApi = window.crypto || globalThis.crypto;
    if (!cryptoApi || typeof cryptoApi.getRandomValues !== "function") return null;
    try {
      const bytes = new Uint8Array(32);
      cryptoApi.getRandomValues(bytes);
      return Array.from(bytes, b => b.toString(16).padStart(2, "0")).join("");
    } catch { return null; }
  }
  function idempotencyKeyFor(payload) {
    const signature = JSON.stringify(payload);
    if (idempotencyAttempt && idempotencyAttempt.signature === signature) return idempotencyAttempt.key;
    const key = generateIdempotencyKey();
    idempotencyAttempt = key ? { signature, key } : null;
    return key;
  }
  function clearDaysError() {
    feedback("dias-erro", "");
    $("dias").removeAttribute("aria-invalid");
  }
  $("dias").addEventListener("input", clearDaysError);
  async function submit(event, onlyAlarm = false, human = false) {
    event?.preventDefault();
    if (pending || submitted) return;
    if (!$("consentimento").checked || !data.consentimento) {
      showStep("consentimento");
      consentError("Leia e marque a concordância para enviar suas informações.");
      return;
    }
    if (!onlyAlarm && !human && chat.confirmar) {
      $("conversa-confirmar-texto")?.focus?.();
      $("conversa-confirmar")?.scrollIntoView?.({ block: "center" });
      return;
    }
    clearDaysError();
    // A via humana envia só o formulário: relato vazio evita a extração por IA no backend.
    // "Enviar estas respostas agora" (alarme) leva também o que já foi contado na conversa; a via humana não leva relato.
    const minimal = human || (onlyAlarm && !falasPessoa().length && !$("relato").value.trim());
    if (!minimal && chat.ativo) {
      const pendente = $("conversa-texto").value.trim();  // escreveu e tocou direto em Enviar: entra no relato
      if (pendente) { chat.msgs.push({ papel: "pessoa", texto: pendente }); $("conversa-texto").value = ""; sincronizarRelato(); renderChat(); }
    }
    const rawDays = minimal ? "" : $("dias").value.trim();
    const daysValid = $("dias").checkValidity() && (!rawDays || (Number.isSafeInteger(Number(rawDays)) && Number(rawDays) >= 0));
    if (!minimal && !onlyAlarm && !daysValid) {
      feedback("dias-erro", "Escreva só números inteiros (ex.: 30) ou deixe em branco.", "error");
      $("dias").setAttribute("aria-invalid", "true");
      $("dias").focus();
      return;
    }
    const days = daysValid ? rawDays : "";
    const conversa = !minimal && chat.ativo && falasPessoa().length ? chat.msgs.map(({ papel, texto }) => ({ papel, texto })) : [];
    const payload = {
      ...data,
      alarmes: { ...data.alarmes },
      identificacao: data.identificacao ? { ...data.identificacao, quem_preenche: data.quem_preenche } : null,
      conversa,
      relato: minimal ? "" : $("relato").value.trim(),
      pa_referida: minimal ? null : $("pa").value.trim() || null,
      dias_desde_presencial: days ? Number(days) : null,
      pedido_humano: human,
      ...(ubsEscolhida ? { ubs: ubsEscolhida.nome } : {})
    };
    const idempotencyKey = idempotencyKeyFor(payload);
    const body = idempotencyKey ? { ...payload, chave_idempotencia: idempotencyKey } : payload;
    stopVoice();
    pending = true;
    const sendBtn = $("enviar-entrada");
    const alarmBtn = $("enviar-alarme");
    const relatoOculto = $("passo-relato").hidden;
    document.querySelectorAll("#enviar-entrada, #humano, #enviar-alarme, #continuar-alarme").forEach(b => { b.disabled = true; });
    sendBtn.setAttribute("aria-busy", "true");
    sendBtn.textContent = "Enviando…";
    if (onlyAlarm && alarmBtn) {
      alarmBtn.setAttribute("aria-busy", "true");
      alarmBtn.textContent = "Enviando…";
    }
    feedback("paciente-erro", "");
    const sendingMsg = human
      ? "Enviando seu pedido para a equipe ligar… Se precisar de socorro, ligue 192 sem esperar."
      : "Enviando suas respostas… Se precisar de socorro, ligue 192 sem esperar.";
    if (relatoOculto) {
      feedback("paciente-status", sendingMsg);
      feedback("envio-status", "");
    } else {
      feedback("paciente-status", "");
      feedback("envio-status", sendingMsg);
    }
    try {
      result = await api("/api/acolhe/entrada", body);
      idempotencyAttempt = null;
      submitted = true;
      feedback("paciente-erro", "");
      feedback("paciente-status", "");
      feedback("envio-status", "");
      chat.confirmar = null;
      $("form-entrada").hidden = false;
      $("conversa-form").hidden = true; $("conversa-sugestoes").innerHTML = ""; $("conversa-confirmar").hidden = true;
      const finalText = human ? "Seu pedido de atendimento humano foi registrado. A equipe fará contato para ouvir você e confirmar as informações." : result.mensagem_paciente;
      showStep("resposta");
      if (result.ligar_192 || emergencyShown) emergency(false);
      const avisosInternos = new Set(["ia_indisponivel", "ner_indisponivel", "alarme_contradito", "menor_de_idade", "acompanhamento_presencial_cfm"]);
      const avisosPaciente = (result.avisos || []).filter(a => !avisosInternos.has(a?.tipo));
      const avisoLeituraEquipe = result.erro_ia
        ? '<div class="warning"><strong>Relato recebido para leitura direta pela equipe</strong><br>A equipe da UBS vai ler o que você contou diretamente e entrar em contato com você.</div>'
        : "";
      $("resposta-conteudo").innerHTML = `<h3>Próximo passo</h3><p class="lead">${esc(finalText)}</p>${warningsHTML(avisosPaciente)}${avisoLeituraEquipe}<p>A equipe decide o atendimento depois de conferir as informações.</p>${ubsEscolhida ? `<p class="small">Sua UBS: <strong>${esc(ubsEscolhida.nome)}</strong> · ${esc(ubsEscolhida.endereco)} · Telefone ${esc(ubsEscolhida.telefone)}</p>` : ""}`;
      $("ver-caso-demo").href = caseURL("caso", result.id);
      // Link do paciente: o token fica só neste aparelho e dá acesso apenas a este atendimento.
      if (result.token_paciente) {
        // No aparelho do ACS/familiar o token NÃO fica guardado: o próximo atendimento não abre o deste paciente.
        lembrarEpisodio(result.token_paciente);
        try {
          if (data.quem_preenche === "paciente") localStorage.setItem(EPISODIO_KEY, result.token_paciente);
          else localStorage.removeItem(EPISODIO_KEY);
        } catch { /* navegador sem armazenamento: o token fica só na memória desta página */ }
        const assistido = data.quem_preenche !== "paciente";
        const careHref = `cuidado.html#${encodeURIComponent(result.token_paciente)}`;
        const careLinkHref = assistido ? `cuidado.html?privado=1#${encodeURIComponent(result.token_paciente)}` : careHref;
        const fullCareUrl = (() => {
          try { return window.location?.href ? new URL(careHref, window.location.href).href : careHref; }
          catch { return careHref; }
        })();
        $("meu-cuidado").href = careLinkHref;
        $("meu-cuidado-bloco").hidden = false;
        if ($("meu-cuidado-privacidade")) {
          $("meu-cuidado-privacidade").hidden = !assistido;
          $("meu-cuidado-privacidade").textContent = assistido
            ? "Como outra pessoa ajudou neste aparelho, o link não fica salvo aqui por privacidade. Copie o link abaixo para entregar à pessoa atendida."
            : "";
        }
        if ($("link-cuidado-manual")) $("link-cuidado-manual").hidden = true;
        if ($("link-cuidado-campo")) $("link-cuidado-campo").value = "";
        feedback("copiar-link-status", "");
        if ($("copiar-link-cuidado")) {
          $("copiar-link-cuidado").onclick = async () => {
            let copied = false;
            if (navigator.clipboard?.writeText) {
              try { await navigator.clipboard.writeText(fullCareUrl); copied = true; }
              catch { copied = false; }
            }
            if (copied) {
              if ($("link-cuidado-manual")) $("link-cuidado-manual").hidden = true;
              feedback("copiar-link-status", "Link copiado. Guarde em um lugar seguro ou entregue à pessoa atendida.", "success");
            } else {
              if ($("link-cuidado-campo")) $("link-cuidado-campo").value = fullCareUrl;
              if ($("link-cuidado-manual")) $("link-cuidado-manual").hidden = false;
              $("link-cuidado-campo")?.focus();
              $("link-cuidado-campo")?.select();
              feedback("copiar-link-status", "Toque no campo abaixo para copiar o link manualmente.");
            }
          };
        }
      }
      renderFacts();
      spoken = finalText;
      $("ouvir-final").setAttribute?.("aria-pressed", "false");
      $("ouvir-final").onclick = () => speak(spoken, true, $("ouvir-final"), "Parar áudio", "Ouvir de novo");
      if (!emergencyShown) speak(finalText);
      // "Não consigo ir à UBS": só quando o próximo passo depende de ir à unidade (nunca no 192).
      const lead = $("resposta-conteudo").querySelector(".lead");
      $("barreira").hidden = human || result.ligar_192 || emergencyShown || !["presencial_ubs", "agendamento"].includes(result.local);
      if ($("barreira-alterar")) $("barreira-alterar").hidden = true;
      let barreiraSalva = null;
      function syncBarreiraSelection() {
        $("barreira-opcoes").querySelectorAll("button").forEach(x => {
          x.disabled = false;
          x.setAttribute?.("aria-pressed", String(Boolean(barreiraSalva && x.dataset?.barreira === barreiraSalva.chave)));
        });
      }
      function fecharBarreira(focar = true) {
        $("barreira-motivos").hidden = true;
        if (barreiraSalva) {
          $("barreira-abrir").hidden = true;
          if ($("barreira-alterar")) $("barreira-alterar").hidden = false;
          feedback("barreira-status", barreiraSalva.statusMsg, "success");
          if (focar) $("barreira-alterar")?.focus?.();
        } else {
          $("barreira-abrir").hidden = false;
          $("barreira-abrir").disabled = false;
          if ($("barreira-alterar")) $("barreira-alterar").hidden = true;
          feedback("barreira-status", "");
          if (focar) $("barreira-abrir").focus();
        }
      }
      async function abrirBarreira() {
        const trigger = $("barreira-abrir");
        const alterarBtn = $("barreira-alterar");
        trigger.disabled = true;
        trigger.setAttribute("aria-busy", "true");
        trigger.textContent = "Carregando opções…";
        if (alterarBtn) alterarBtn.hidden = true;
        feedback("barreira-status", "");
        try {
          const motivos = await api("/api/acolhe/barreira/motivos");
          $("barreira-opcoes").innerHTML = Object.entries(motivos).map(([k, v]) => `<button type="button" data-barreira="${esc(k)}" class="secondary" aria-pressed="false">${esc(v)}</button>`).join("");
          syncBarreiraSelection();
          $("barreira-motivos").hidden = false; trigger.hidden = true;
          ($("barreira-opcoes").querySelector('button[aria-pressed="true"]') || $("barreira-opcoes").querySelector("button"))?.focus();
        } catch (error) {
          feedback("barreira-status", error.message, "error");
          trigger.disabled = false;
          if (barreiraSalva && alterarBtn) {
            alterarBtn.hidden = false;
            alterarBtn.focus?.();
          } else {
            trigger.focus?.();
          }
        }
        finally {
          trigger.removeAttribute("aria-busy");
          trigger.textContent = "Não consigo ir à UBS";
        }
      }
      $("barreira-abrir").onclick = abrirBarreira;
      if ($("barreira-alterar")) $("barreira-alterar").onclick = () => {
        if ($("barreira-opcoes").innerHTML) {
          $("barreira-motivos").hidden = false;
          $("barreira-alterar").hidden = true;
          syncBarreiraSelection();
          ($("barreira-opcoes").querySelector('button[aria-pressed="true"]') || $("barreira-opcoes").querySelector("button"))?.focus();
        } else {
          abrirBarreira();
        }
      };
      $("barreira-cancelar").onclick = () => fecharBarreira(true);
      $("barreira-motivos").onkeydown = event => {
        if (event.key === "Escape" && !$("barreira-motivos").hidden) {
          event.preventDefault();
          fecharBarreira(true);
        }
      };
      $("barreira-opcoes").onclick = async event => {
        const b = event.target.closest("[data-barreira]");
        if (!b) return;
        const motivoLabel = (b.textContent || "").trim();
        $("barreira-opcoes").querySelectorAll("button").forEach(x => { x.disabled = true; });
        b.setAttribute?.("aria-busy", "true");
        b.textContent = "Registrando…";
        feedback("barreira-status", "Registrando…");
        try {
          const r = await api(`/api/acolhe/${encodeURIComponent(result.id)}/barreira`, { motivo: b.dataset.barreira, quem: who() });
          b.removeAttribute?.("aria-busy");
          b.textContent = motivoLabel;
          spoken = r.mensagem_paciente;
          if (lead) lead.textContent = r.mensagem_paciente;
          $("barreira-motivos").hidden = true;
          const statusMsg = `Registrado${motivoLabel ? ` (${motivoLabel})` : ""}. A equipe já vê isso na fila.`;
          barreiraSalva = { chave: b.dataset.barreira, rotulo: motivoLabel, statusMsg };
          feedback("barreira-status", statusMsg, "success");
          if ($("barreira-alterar")) $("barreira-alterar").hidden = !!r.ligar_192;
          if (r.ligar_192) emergency(false);
          else {
            lead?.setAttribute("tabindex", "-1"); lead?.focus();
            speak(r.mensagem_paciente);
          }
        } catch (error) {
          b.removeAttribute?.("aria-busy");
          b.textContent = motivoLabel;
          feedback("barreira-status", error.message, "error");
          $("barreira-opcoes").querySelectorAll("button").forEach(x => { x.disabled = false; });
          b.focus?.();
        }
      };
    } catch (error) {
      if (error?.status === 409 || error?.status === 410) idempotencyAttempt = null;
      feedback("paciente-status", "");
      feedback("envio-status", "");
      if (error?.ligar_192) {
        emergency(false);
        feedback("paciente-erro", "Não foi possível salvar suas respostas agora porque a conexão recebeu muitos pedidos. Não espere pela unidade: ligue 192 agora.", "error");
      } else {
        feedback("paciente-erro", error.message, "error");
        $("paciente-erro").focus();
        $("paciente-erro").scrollIntoView?.({ block: "nearest" });
      }
    }
    finally {
      pending = false;
      sendBtn.removeAttribute("aria-busy");
      sendBtn.textContent = "Enviar para a equipe";
      if (alarmBtn) {
        alarmBtn.removeAttribute("aria-busy");
        alarmBtn.textContent = "Enviar estas respostas agora";
      }
      document.querySelectorAll("#enviar-entrada, #humano, #enviar-alarme, #continuar-alarme").forEach(b => { b.disabled = submitted; });
    }
  }
  function updateModeIndicator() {
    const indicator = $("modo-ativo");
    if (!indicator) return;
    if (mode === "voz") {
      indicator.textContent = "Modo ativo: Falar (leitura em voz alta e ditado)";
      indicator.hidden = false;
    } else if (mode === "assistido") {
      const helper = data.quem_preenche === "acs" ? "Agente de saúde (ACS)" : "Familiar ou acompanhante";
      indicator.textContent = `Respondendo com ajuda: ${helper}`;
      indicator.hidden = false;
    } else {
      indicator.textContent = "";
      indicator.hidden = true;
    }
  }
  function updateAuthor() {
    data.quem_preenche = mode === "assistido" ? $("autor-ajuda").value : "paciente";
    syncQuemRadios(data.quem_preenche);
    textosIdentificacao();
    updateModeIndicator();
    if (!$("passo-perguntas").hidden) updateQuestionHint();
    const nextLabel = data.quem_preenche === "paciente" ? "Você" : "Você (ajudando)";
    if (chat.msgs.length && lastChatPessoaLabel && lastChatPessoaLabel !== nextLabel) renderChat();
  }
  function changeMode(next) {
    if (pending || next === mode) return;
    stopVoice();
    stopSpeech();
    mode = next;
    modeButtons.forEach(button => button.setAttribute("aria-pressed", String(button.dataset.modo === mode)));
    $("apoio-autor").hidden = mode !== "assistido";
    $("voz-controles").hidden = mode !== "voz" || !recognition || submitted;
    updateAuthor();
    if (!$("passo-perguntas").hidden) speak(questions[index]?.[1] || "");
    feedback("modo-status", submitted
      ? "Você mudou como responde. A equipe verá quem ajudou nas próximas respostas."
      : "Você mudou como responde. Suas respostas continuam aqui.");
  }
  modeButtons.forEach(button => button.onclick = () => changeMode(button.dataset.modo));
  $("autor-ajuda").addEventListener("change", updateAuthor);
  $("trocar-modo").onclick = () => {
    if (currentStep === "autor") return;
    const opening = $("modos-persistentes").hidden;
    showModes(opening);
    if (opening) $("autor-titulo")?.focus();
  };
  $("fechar-modos").onclick = () => { showModes(false); $("trocar-modo").focus(); };
  $("modos-persistentes").addEventListener("keydown", event => {
    if (event.key === "Escape" && !$("modos-persistentes").hidden && currentStep !== "autor") {
      event.preventDefault();
      showModes(false);
      $("trocar-modo").focus();
    }
  });
  const voiceMode = modeButtons.find(button => button.dataset.modo === "voz");
  if (!Speech) {
    voiceMode.disabled = true;
    $("voz-disponibilidade").textContent = "A voz não está disponível neste navegador. Você pode digitar ou pedir ajuda.";
  } else {
    try {
      recognition = new Speech(); recognition.lang = "pt-BR"; recognition.continuous = true; recognition.interimResults = false;
      recognition.onstart = () => { recording = true; $("voz-iniciar").disabled = true; $("voz-parar").disabled = false; feedback("voz-status", "Microfone ativo. Seu relato aparecerá no campo de texto. Confira antes de enviar."); };
      recognition.onresult = event => {
        // Só resultados finais entram; silêncio jamais altera respostas estruturadas.
        if (pending || submitted || mode !== "voz") return;
        const additions = Array.from(event.results).slice(event.resultIndex).filter(r => r.isFinal).map(r => r[0].transcript).join(" ");
        const alvo = $(chat.ativo ? "conversa-texto" : "relato");  // na conversa, o ditado vira a próxima resposta
        if (additions) alvo.value += `${alvo.value ? " " : ""}${additions}`;
      };
      recognition.onerror = event => {
        const tipo = event?.error || "";
        if (tipo === "aborted") return;
        const msg = tipo === "not-allowed" || tipo === "service-not-allowed"
          ? "Permissão do microfone bloqueada neste navegador. Libere o microfone ou escolha Digitar."
          : tipo === "no-speech"
            ? "Não ouvimos fala no microfone. Tente falar mais perto ou escolha Digitar."
            : "Não foi possível reconhecer a fala. Confira o texto, tente novamente ou escolha Digitar. Nenhuma resposta de alarme foi preenchida.";
        feedback("voz-status", msg);
      };
      recognition.onend = () => {
        recording = false;
        $("voz-iniciar").disabled = false;
        $("voz-parar").disabled = true;
        if ($("voz-status")?.textContent?.startsWith("Microfone ativo")) feedback("voz-status", "Ditado parado. Confira o texto ou toque em Iniciar ditado.");
      };
      $("voz-iniciar").onclick = () => {
        stopSpeech();
        try { recognition.start(); recording = true; $("voz-iniciar").disabled = true; }
        catch { recording = false; $("voz-iniciar").disabled = false; feedback("voz-status", "Microfone indisponível. Continue digitando."); }
      };
      $("voz-parar").onclick = stopVoice;
    } catch {
      voiceMode.disabled = true;
      feedback("voz-disponibilidade", "Não foi possível iniciar a voz. Continue pelo texto ou com ajuda.");
    }
  }
  if (!window.speechSynthesis && !window.Audio) document.querySelectorAll("[data-tts]").forEach(b => { b.hidden = true; });
  $("ouvir-pergunta").onclick = () => speak(questions[index]?.[1] || "", true, $("ouvir-pergunta"));
  function consentError(message) {
    feedback("consentimento-erro", message, "error");
    $("consentimento").setAttribute("aria-invalid", "true");
    $("consentimento").focus();
  }
  function clearConsentError() {
    feedback("consentimento-erro", "");
    $("consentimento").removeAttribute("aria-invalid");
  }
  $("consentimento").onchange = clearConsentError;
  $("consentir").onclick = () => {
    if (!$("consentimento").checked) { consentError("Leia os pontos e marque a caixa para continuar."); return; }
    data.consentimento = true;
    clearConsentError();
    showStep("autor");
  };
  // Identificação do episódio (sem conta nem senha). Fica com a equipe; a IA não recebe nome, nascimento nem contato.
  const SEXOS = ["feminino", "masculino", "outro", "nao_informado"], CANAIS = ["whatsapp", "email"], QUEM = ["paciente", "familiar", "acs"];
  const IDENT_FIELDS = [
    "ident-nome", "ident-nascimento", "ident-celular", "ident-email",
    ...SEXOS.map(v => `ident-sexo-${v}`),
    ...CANAIS.map(v => `ident-canal-${v}`),
    ...QUEM.map(v => `ident-quem-${v}`)
  ];
  const IDENT_ERRORS = [
    "ident-quem-erro", "ident-nome-erro", "ident-nascimento-erro",
    "ident-sexo-erro", "ident-celular-erro", "ident-email-erro", "ident-canal-erro"
  ];
  const marcado = (grupo, valores) => valores.find(v => $(`ident-${grupo}-${v}`).checked) || "";
  function syncQuemRadios(valor) {
    QUEM.forEach(v => { $(`ident-quem-${v}`).checked = v === valor; });
  }
  function marcarCanal(valor) {
    CANAIS.forEach(v => { $(`ident-canal-${v}`).checked = v === valor; });
  }
  function clearIdentErrors() {
    IDENT_FIELDS.forEach(id => $(id)?.removeAttribute("aria-invalid"));
    IDENT_ERRORS.forEach(id => feedback(id, ""));
    feedback("ident-erro", "");
  }
  function formatarNascimento(valor) {
    const bruto = String(valor || "");
    const limpo = bruto.trim();
    if (/^\d{3,8}$/.test(limpo)) {
      if (limpo.length <= 4) return `${limpo.slice(0, 2)}/${limpo.slice(2)}`;
      return `${limpo.slice(0, 2)}/${limpo.slice(2, 4)}/${limpo.slice(4)}`;
    }
    if (/^\d{2}\/\d{3,6}$/.test(limpo)) {
      const resto = limpo.slice(3);
      return `${limpo.slice(0, 2)}/${resto.slice(0, 2)}/${resto.slice(2)}`;
    }
    return bruto;
  }
  function hojeISO() {
    const now = new Date();
    return `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, "0")}-${String(now.getDate()).padStart(2, "0")}`;
  }
  function idadeAnos(iso) {
    const [a, m, d] = iso.split("-").map(Number);
    const now = new Date();
    let anos = now.getFullYear() - a;
    if (now.getMonth() + 1 < m || (now.getMonth() + 1 === m && now.getDate() < d)) anos--;
    return anos;
  }
  function nascimentoISO(texto) {
    const t = String(texto || "").trim();
    let m = t.match(/^(\d{1,2})\D(\d{1,2})\D(\d{4})$/), d, mo, a;
    if (m) [, d, mo, a] = m; else if ((m = t.match(/^(\d{4})-(\d{2})-(\d{2})$/))) [, a, mo, d] = m;
    else if ((m = t.match(/^(\d{2})(\d{2})(\d{4})$/))) [, d, mo, a] = m; else return "";
    const data_ = new Date(Number(a), Number(mo) - 1, Number(d));
    if (data_.getFullYear() !== Number(a) || data_.getMonth() !== Number(mo) - 1 || data_.getDate() !== Number(d)) return "";
    return `${a}-${String(mo).padStart(2, "0")}-${String(d).padStart(2, "0")}`;
  }
  function normalizarDigitosCelular(valor) {
    return String(valor || "")
      .replace(/\D/g, "")
      .replace(/^55(?=(?:0[1-9]|[1-9])\d{9,10}$)/, "")
      .replace(/^0(?=[1-9]\d{9,10}$)/, "");
  }
  function lerIdentificacao() {
    const nome = $("ident-nome").value.replace(/\s+/g, " ").trim();
    const nascBruto = $("ident-nascimento").value.trim();
    const nascimento = nascimentoISO(nascBruto);
    const celular = $("ident-celular").value.trim(), email = $("ident-email").value.trim();
    const digitos = normalizarDigitosCelular(celular);
    const sexo = marcado("sexo", SEXOS), canal = marcado("canal", CANAIS), quem = marcado("quem", QUEM);
    const sobreOutro = quem && quem !== "paciente";
    if (!quem) return { erro: "Diga quem está preenchendo.", campo: "ident-quem-paciente", erroId: "ident-quem-erro", grupo: QUEM.map(v => `ident-quem-${v}`) };
    if (nome.length < 2 || !/[A-Za-zÀ-ÿ]/.test(nome)) return { erro: sobreOutro ? "Escreva o nome da pessoa atendida (use letras)." : "Escreva seu nome (use letras).", campo: "ident-nome", erroId: "ident-nome-erro" };
    if (!nascimento) {
      const pareceCompleta = /^\d{1,2}\D\d{1,2}\D\d{4}$/.test(nascBruto) || /^\d{4}-\d{2}-\d{2}$/.test(nascBruto) || /^\d{8}$/.test(nascBruto);
      return {
        erro: pareceCompleta
          ? "Essa data não existe. Confira o dia e o mês, por exemplo 14/08/1958."
          : "Escreva a data completa: dia, mês e ano, por exemplo 14/08/1958.",
        campo: "ident-nascimento",
        erroId: "ident-nascimento-erro"
      };
    }
    if (nascimento > hojeISO()) return { erro: "A data de nascimento não pode ser no futuro.", campo: "ident-nascimento", erroId: "ident-nascimento-erro" };
    if (idadeAnos(nascimento) > 120) return { erro: "Confira o ano de nascimento.", campo: "ident-nascimento", erroId: "ident-nascimento-erro" };
    if (idadeAnos(nascimento) < 18) {
      return {
        erro: "Este acolhimento digital é exclusivo para maiores de 18 anos. Para crianças e adolescentes, procure a UBS presencialmente com um responsável (em emergência, ligue 192).",
        campo: "ident-nascimento",
        erroId: "ident-nascimento-erro"
      };
    }
    if (!sexo) return { erro: "Escolha uma opção em Sexo. Pode ser \"Prefiro não informar\".", campo: "ident-sexo-feminino", erroId: "ident-sexo-erro", grupo: SEXOS.map(v => `ident-sexo-${v}`) };
    if (!celular && !email) return { erro: sobreOutro ? "Informe um celular ou um e-mail para a equipe falar com a pessoa ou com quem ajuda." : "Informe um celular ou um e-mail para a equipe falar com você.", campo: "ident-celular", erroId: "ident-celular-erro" };
    if (celular && ![10, 11].includes(digitos.length)) return { erro: "Confira o celular: DDD e número, por exemplo (62) 99999-9999.", campo: "ident-celular", erroId: "ident-celular-erro" };
    if (email && !/^[^@\s]{1,64}@[^@\s]+\.[A-Za-z]{2,}$/.test(email)) return { erro: "Confira o e-mail, por exemplo maria@email.com.", campo: "ident-email", erroId: "ident-email-erro" };
    if (!canal) return { erro: "Escolha por onde prefere que a equipe fale: WhatsApp ou e-mail.", campo: "ident-canal-whatsapp", erroId: "ident-canal-erro", grupo: CANAIS.map(v => `ident-canal-${v}`) };
    if (canal === "whatsapp" && !celular) return { erro: "Se preferir que a equipe fale pelo WhatsApp, informe o celular.", campo: "ident-celular", erroId: "ident-celular-erro" };
    if (canal === "email" && !email) return { erro: "Se preferir que a equipe fale por e-mail, informe o e-mail.", campo: "ident-email", erroId: "ident-email-erro" };
    const digitosSem55 = celular.replace(/\D/g, "").replace(/^55(?=\d{10,11}$)/, "");
    const celularEnvio = celular ? (digitos !== digitosSem55 ? formatarCelular(digitos) : celular) : null;
    return { valor: { nome, nascimento, sexo, celular: celularEnvio, email: email || null, canal, quem_preenche: quem } };
  }
  function textosIdentificacao() {
    const quem = marcado("quem", QUEM) || data.quem_preenche;
    const sobreOutro = quem && quem !== "paciente";
    if ($("autor-instrucao")) {
      $("autor-instrucao").textContent = sobreOutro
        ? "Responda sobre a pessoa que precisa de atendimento."
        : "Na próxima tela, pedimos seu nome, data de nascimento e contato, depois fazemos perguntas rápidas.";
    }
    $("ident-intro").textContent = sobreOutro
      ? "Use dados inventados nesta demonstração. Escreva os dados da pessoa que precisa de atendimento. Não pedimos CPF, endereço nem senha."
      : "Use dados inventados nesta demonstração. A equipe precisa saber quem será atendido e como falar com você. Não pedimos CPF, endereço nem senha.";
    $("ident-nome-rotulo").textContent = sobreOutro ? "Nome da pessoa atendida" : "Nome";
    $("ident-nascimento-rotulo").textContent = sobreOutro ? "Data de nascimento da pessoa" : "Data de nascimento";
    $("ident-contato-legenda").textContent = sobreOutro ? "Como a equipe fala com a pessoa ou com quem ajuda" : "Como a equipe fala com você";
    if ($("ident-canal-legenda")) {
      $("ident-canal-legenda").textContent = sobreOutro
        ? "Por onde prefere que a equipe fale com a pessoa ou com quem ajuda?"
        : "Por onde prefere que a equipe fale?";
    }
    $("conversa-texto-rotulo").textContent = sobreOutro ? "Resposta sobre a pessoa" : "Sua resposta";
    $("relato-rotulo").textContent = sobreOutro ? "Como a pessoa está?" : "Como você está?";
    $("relato").placeholder = sobreOutro ? "Hoje a pessoa está…" : "Hoje eu…";
    $("pa-rotulo").textContent = sobreOutro ? "Quanto deu a pressão da pessoa? (opcional)" : "Quanto deu a sua pressão? (opcional)";
    $("dias-rotulo").textContent = sobreOutro ? "Faz quantos dias que a pessoa foi a uma consulta presencial no posto? (opcional)" : "Faz quantos dias que você foi a uma consulta presencial no posto? (opcional)";
  }
  function abrirIdentificacao() {
    syncQuemRadios(data.quem_preenche);
    textosIdentificacao();
    clearIdentErrors();
    showStep("identificacao");
  }
  QUEM.forEach(v => $(`ident-quem-${v}`).addEventListener("change", () => {
    clearIdentErrors();
    syncQuemRadios(v);
    // Mantém "Responder com ajuda" e quem preenche em sincronia com a escolha feita aqui.
    if (v === "paciente") { if (mode === "assistido") changeMode("texto"); else { data.quem_preenche = "paciente"; updateModeIndicator(); } }
    else { $("autor-ajuda").value = v; if (mode !== "assistido") changeMode("assistido"); else updateAuthor(); }
    textosIdentificacao();
  }));
  $("ident-nascimento").addEventListener("input", () => {
    clearIdentErrors();
    const el = $("ident-nascimento");
    const valor = el.value;
    const noFim = el.selectionStart == null || el.selectionStart === valor.length;
    if (noFim || /^\d{3,8}$/.test(valor.trim())) {
      const formatado = formatarNascimento(valor);
      if (formatado !== valor) el.value = formatado;
    }
  });
  $("ident-nascimento").addEventListener("blur", () => {
    const el = $("ident-nascimento");
    const formatado = formatarNascimento(el.value);
    if (formatado !== el.value) el.value = formatado;
    const iso = nascimentoISO(el.value);
    if (iso && iso <= hojeISO() && idadeAnos(iso) < 18) {
      feedback(
        "ident-nascimento-erro",
        "Este acolhimento digital é exclusivo para maiores de 18 anos. Para crianças e adolescentes, procure a UBS presencialmente com um responsável (em emergência, ligue 192).",
        "error"
      );
      el.setAttribute("aria-invalid", "true");
    }
  });
  function formatarCelular(valor) {
    const bruto = String(valor || "").trim();
    if (!bruto) return bruto;
    const digitosBrutos = bruto.replace(/\D/g, "");
    const digitos = normalizarDigitosCelular(bruto);
    if (/[()]/.test(bruto) && digitos === digitosBrutos) return bruto;
    if (digitos.length === 11) return `(${digitos.slice(0, 2)}) ${digitos.slice(2, 7)}-${digitos.slice(7)}`;
    if (digitos.length === 10) return `(${digitos.slice(0, 2)}) ${digitos.slice(2, 6)}-${digitos.slice(6)}`;
    return bruto;
  }
  $("ident-celular").addEventListener("input", () => {
    clearIdentErrors();
    const temCel = !!$("ident-celular").value.trim(), temEmail = !!$("ident-email").value.trim();
    if (temCel && !temEmail) marcarCanal("whatsapp");
    else if (!temCel && temEmail && marcado("canal", CANAIS) === "whatsapp") marcarCanal("email");
  });
  $("ident-celular").addEventListener("blur", () => {
    const el = $("ident-celular");
    const formatado = formatarCelular(el.value);
    if (formatado !== el.value) el.value = formatado;
  });
  $("ident-email").addEventListener("input", () => {
    clearIdentErrors();
    const temCel = !!$("ident-celular").value.trim(), temEmail = !!$("ident-email").value.trim();
    if (temEmail && !temCel) marcarCanal("email");
    else if (!temEmail && temCel && marcado("canal", CANAIS) === "email") marcarCanal("whatsapp");
  });
  function clearFieldError(target) {
    const id = target?.id || "";
    const name = target?.name || "";
    feedback("ident-erro", "");
    if (id === "ident-nome") { feedback("ident-nome-erro", ""); $("ident-nome")?.removeAttribute("aria-invalid"); }
    else if (id === "ident-nascimento") { feedback("ident-nascimento-erro", ""); $("ident-nascimento")?.removeAttribute("aria-invalid"); }
    else if (id === "ident-celular") { feedback("ident-celular-erro", ""); $("ident-celular")?.removeAttribute("aria-invalid"); }
    else if (id === "ident-email") { feedback("ident-email-erro", ""); $("ident-email")?.removeAttribute("aria-invalid"); }
    else if (name === "ident-sexo") { feedback("ident-sexo-erro", ""); SEXOS.forEach(v => $(`ident-sexo-${v}`)?.removeAttribute("aria-invalid")); }
    else if (name === "ident-canal") { feedback("ident-canal-erro", ""); CANAIS.forEach(v => $(`ident-canal-${v}`)?.removeAttribute("aria-invalid")); }
    else if (name === "ident-quem") { feedback("ident-quem-erro", ""); QUEM.forEach(v => $(`ident-quem-${v}`)?.removeAttribute("aria-invalid")); }
    else clearIdentErrors();
  }
  $("ident-form").addEventListener("input", event => clearFieldError(event?.target));
  $("ident-form").addEventListener("change", event => clearFieldError(event?.target));
  $("ident-form").addEventListener("submit", event => {
    event.preventDefault();
    clearIdentErrors();
    const r = lerIdentificacao();
    if (r.erro) {
      if (r.erroId) feedback(r.erroId, r.erro, "error");
      feedback("ident-erro", r.erro, r.erroId ? "sr-only" : "error");
      (r.grupo || [r.campo]).forEach(id => $(id)?.setAttribute("aria-invalid", "true"));
      $(r.campo).focus();
      $(r.campo).scrollIntoView?.({ block: "center" });
      return;
    }
    data.identificacao = r.valor;
    data.quem_preenche = r.valor.quem_preenche;
    updateModeIndicator();
    question();
  });
  $("ident-voltar").onclick = () => showStep("autor");
  $("iniciar-perguntas").onclick = abrirIdentificacao;
  $("humano").onclick = () => {
    const step = panels.indexOf(currentStep) + 1;
    if (!pending && !submitted && data.identificacao && step >= 4) humanDialog.showModal();
  };
  function restoreHumanFocus() {
    ($("modos-persistentes").hidden ? $("trocar-modo") : $("humano")).focus();
  }
  $("humano-cancelar").onclick = () => {
    humanDialog.close();
    restoreHumanFocus();
  };
  humanDialog.addEventListener("cancel", () => {
    setTimeout(restoreHumanFocus, 0);
  });
  $("humano-confirmar").onclick = () => {
    if (!humanDialog.open) return;
    humanDialog.close();
    return submit(null, false, true);
  };
  $("voltar-consentimento").onclick = () => showStep("consentimento");
  $("voltar-pergunta").onclick = () => { if (index > 0) { index--; question(); } else abrirIdentificacao(); };
  $("voltar-relato").onclick = () => { index = questions.length - 1; question(); };
  $("form-entrada").addEventListener("submit", submit);
  document.querySelectorAll("[data-resposta]").forEach(b => b.addEventListener("click", () => {
    if (pending || submitted || !questions[index]) return;
    // Só os sinais de alarme (nível "imediato") mostram o 192 na hora; os demais sobem a prioridade na análise.
    const level = questions[index][2];
    data.alarmes[questions[index][0]] = b.dataset.resposta; index++;
    if (b.dataset.resposta === "sim" && level === "imediato") emergency(); else question();
  }));
  window.addEventListener("pagehide", () => { stopVoice(); stopSpeech(); });

  // ---------- "Não entendi a pergunta": a IA explica com outras palavras; o lembrete do botão é fixo ----------
  function clearAjudaErro() {
    feedback("ajuda-duvida-erro", "");
    $("ajuda-duvida").removeAttribute("aria-invalid");
  }
  function fecharAjuda(focar = true) {
    ajudaSeq++;
    ajudaCarregando = false; ajudaFalhou = false;
    clearAjudaErro();
    $("ajuda-duvida").disabled = false;
    $("ajuda-enviar").disabled = false; $("ajuda-enviar").removeAttribute("aria-busy"); $("ajuda-enviar").textContent = "Perguntar";
    $("ajuda-pergunta").hidden = true;
    $("nao-entendi").setAttribute("aria-expanded", "false");
    if (focar) $("nao-entendi").focus();
  }
  async function ajuda(duvida = "") {
    const id = questions[index]?.[0];
    if (!id) return;
    const seq = ++ajudaSeq;
    ajudaCarregando = true; ajudaFalhou = false;
    clearAjudaErro();
    $("ajuda-pergunta").hidden = false;
    $("nao-entendi").setAttribute("aria-expanded", "true");
    $("ajuda-pergunta").scrollIntoView?.({ block: "nearest" });
    $("ajuda-ouvir").hidden = true;
    $("ajuda-duvida").disabled = true;
    $("ajuda-enviar").disabled = true; $("ajuda-enviar").setAttribute("aria-busy", "true"); $("ajuda-enviar").textContent = "Enviando…";
    $("ajuda-texto").textContent = "Explicando…"; $("ajuda-lembrete").textContent = "";
    try {
      const r = await api("/api/conversa/pergunta", { pergunta_id: id, duvida });
      if (seq !== ajudaSeq) return;  // a pessoa já respondeu e seguiu: não mostra explicação de outra pergunta
      $("ajuda-texto").textContent = r.explicacao; $("ajuda-lembrete").textContent = r.lembrete;
      ultimaAjudaFalada = `${r.explicacao} ${r.lembrete}`.trim();
      $("ajuda-ouvir").setAttribute?.("aria-pressed", "false");
      $("ajuda-ouvir").hidden = !ultimaAjudaFalada || (!window.speechSynthesis && !window.Audio);
      speak(ultimaAjudaFalada);
    } catch (error) {
      if (seq === ajudaSeq) {
        ajudaFalhou = true;
        $("ajuda-texto").textContent = error?.status === 429 && error.message
          ? `${error.message} Se não tiver certeza, toque em Não sei.`
          : "Não consegui explicar agora. Se não tiver certeza, toque em Não sei.";
        if (duvida && !$("ajuda-duvida").value.trim()) $("ajuda-duvida").value = duvida;
      }
    } finally {
      if (seq === ajudaSeq) {
        ajudaCarregando = false;
        $("ajuda-duvida").disabled = false;
        $("ajuda-enviar").disabled = false; $("ajuda-enviar").removeAttribute("aria-busy"); $("ajuda-enviar").textContent = "Perguntar";
      }
    }
  }
  $("nao-entendi").onclick = () => {
    if (!$("ajuda-pergunta").hidden && !ajudaCarregando && !ajudaFalhou) { fecharAjuda(false); return; }
    return ajuda();
  };
  $("ajuda-ouvir").onclick = () => { if (ultimaAjudaFalada) speak(ultimaAjudaFalada, true, $("ajuda-ouvir"), "Parar áudio", "Ouvir explicação"); };
  $("ajuda-fechar").onclick = () => fecharAjuda(true);
  $("ajuda-pergunta").addEventListener("keydown", event => {
    if (event.key === "Escape" && !$("ajuda-pergunta").hidden) {
      event.preventDefault();
      fecharAjuda(true);
    }
  });
  $("ajuda-duvida").addEventListener("input", clearAjudaErro);
  $("ajuda-form").addEventListener("submit", event => {
    event.preventDefault();
    if (ajudaCarregando) return;
    const d = $("ajuda-duvida").value.trim();
    if (!d) {
      feedback("ajuda-duvida-erro", "Escreva sua dúvida antes de tocar em Perguntar.", "error");
      $("ajuda-duvida").setAttribute("aria-invalid", "true");
      $("ajuda-duvida").focus();
      return;
    }
    clearAjudaErro();
    $("ajuda-duvida").value = "";
    return ajuda(d);
  });

  // ---------- Acolhimento guiado: a IA conduz a conversa; alarme citado volta como pergunta FIXA (Sim = 192 sem IA) ----------
  const GRAVIDADE = { nao: 0, "": 0, nao_sei: 1, sim: 2 };
  function falasPessoa() { return chat.msgs.filter(m => m.papel === "pessoa" && !m.fixa).map(m => m.texto); }
  function sincronizarRelato() { if (chat.ativo) $("relato").value = falasPessoa().join("\n"); }
  function anunciarConversa(texto) { $("conversa-anuncio").textContent = texto || ""; }
  function clearConversaErro() {
    $("conversa-texto").removeAttribute("aria-invalid");
    if (conversaErroVazio) { conversaErroVazio = false; feedback("conversa-status", ""); }
  }
  function renderChat() {
    if (speakingButton?.dataset?.ouvir != null) stopSpeech();
    const podeOuvir = Boolean(window.speechSynthesis || window.Audio);
    const pessoaLabel = data.quem_preenche === "paciente" ? "Você" : "Você (ajudando)";
    lastChatPessoaLabel = pessoaLabel;
    $("conversa-log").innerHTML = chat.msgs.map((m, i) => `<div class="chat-msg ${m.papel === "pessoa" ? "chat-pessoa" : "chat-assistente"}"><p class="chat-quem">${m.papel === "pessoa" ? pessoaLabel : "Assistente da UBS"}</p><p>${esc(m.texto)}</p>${m.papel === "assistente" && podeOuvir ? `<button type="button" class="text-button chat-ouvir" data-ouvir="${i}" aria-pressed="false" aria-label="Ouvir fala do assistente">Ouvir</button>` : ""}</div>`).join("")
      + (chat.pendente ? '<p class="chat-digitando">O assistente está escrevendo…</p>' : "");
    $("conversa-log").scrollTop = $("conversa-log").scrollHeight || 0;
  }
  function renderSugestoes() {
    $("conversa-sugestoes").innerHTML = chat.sugestoes.length
      ? `<span class="chat-suggestions-label small muted">Respostas rápidas:</span>${chat.sugestoes.map((s, i) => `<button type="button" class="secondary chip-button" data-sugestao="${i}">${esc(s)}</button>`).join("")}`
      : "";
  }
  function travarConversa(sim) {
    $("conversa-texto").disabled = sim;
    $("conversa-enviar").disabled = sim;
    if (sim) {
      $("conversa-enviar").setAttribute("aria-busy", "true");
      $("conversa-enviar").textContent = "Enviando…";
    } else {
      $("conversa-enviar").removeAttribute("aria-busy");
      $("conversa-enviar").textContent = "Responder";
    }
  }
  function modoLivre(mensagem, manual = false) {
    chat.ativo = false; chat.pendente = false;
    clearConversaErro();
    anunciarConversa("");
    $("form-entrada").dataset.pronto = "false";
    $("relato").value = falasPessoa().join("\n");
    $("conversa-bloco").hidden = true; $("relato-livre").hidden = false;
    $("voltar-conversa").hidden = !manual;
    $("relato-dica").textContent = mensagem;
    $("relato").focus();
  }
  function shouldFocusChatInput() {
    const active = document.activeElement;
    if (!active || active === document.body || active === document.documentElement) return true;
    if (active === $("relato-titulo") || active === $("conversa-log") || active === $("conversa-texto") || active === $("conversa-enviar")) return true;
    return Boolean(typeof $("conversa-bloco")?.contains === "function" && $("conversa-bloco").contains(active));
  }
  async function turno() {
    if (chat.pendente || !chat.ativo || submitted) return;
    chat.pendente = true; chat.sugestoes = []; renderSugestoes(); renderChat(); travarConversa(true);
    anunciarConversa("O assistente está escrevendo…");
    try {
      const r = await api("/api/conversa/acolhimento", { consentimento: data.consentimento, quem_preenche: data.quem_preenche, alarmes: data.alarmes, historico: chat.msgs.map(({ papel, texto }) => ({ papel, texto })), perguntados: chat.perguntados, ocultar: [data.identificacao?.nome, data.identificacao?.nascimento, data.identificacao?.celular, data.identificacao?.email].filter(Boolean) });
      chat.pendente = false;
      if (!chat.ativo || submitted) return;
      if (r.confirmar) { anunciarConversa(""); confirmar(r.confirmar, r.resposta); return; }
      chat.msgs.push({ papel: "assistente", texto: r.resposta });
      chat.sugestoes = r.sugestoes || [];
      renderChat(); renderSugestoes();
      anunciarConversa(`Assistente da UBS: ${r.resposta}`);
      $("form-entrada").dataset.pronto = r.pronto ? "true" : "false";
      conversaErroVazio = false;
      feedback("conversa-status", r.pronto ? "Quando quiser, toque em \"Enviar para a equipe\". Você ainda pode contar mais." : "");
      speak(r.resposta);
      if (shouldFocusChatInput()) $("conversa-texto").focus();
    } catch (error) {
      chat.pendente = false; renderChat();
      const baseMsg = error.message || "O assistente está indisponível agora.";
      modoLivre(/escreva do seu jeito/i.test(baseMsg) ? baseMsg : `${baseMsg} Escreva do seu jeito; o que você já contou está aqui.`);
    } finally { travarConversa(false); }
  }
  function confirmar(pergunta, intro) {
    stopVoice();
    chat.confirmar = pergunta;
    clearConversaErro();
    chat.msgs.push({ papel: "assistente", texto: `${intro} ${pergunta.texto}`, fixa: true });
    renderChat();
    $("conversa-form").hidden = true;
    $("conversa-escrever").hidden = true;
    $("form-entrada").hidden = true;
    $("conversa-confirmar-texto").textContent = pergunta.texto;
    $("conversa-confirmar").hidden = false;
    $("conversa-confirmar-texto").focus();
    $("conversa-confirmar").scrollIntoView?.({ block: "center" });
    speak(pergunta.texto);
  }
  $("conversa-confirmar").addEventListener("click", event => {
    const b = event.target.closest("[data-confirmar]");
    const p = chat.confirmar;
    if (!b || !p || submitted) return;
    const valor = b.dataset.confirmar;
    chat.confirmar = null;
    $("conversa-confirmar").hidden = true; $("conversa-form").hidden = false; $("conversa-escrever").hidden = false; $("form-entrada").hidden = false;
    // A resposta nova só SOBE a gravidade do que já foi marcado no formulário (nunca apaga um "Sim").
    if (GRAVIDADE[valor] >= GRAVIDADE[data.alarmes[p.id] || ""]) data.alarmes[p.id] = valor;
    chat.perguntados.push(p.id);
    chat.msgs.push({ papel: "pessoa", texto: { sim: "Sim", nao: "Não", nao_sei: "Não sei" }[valor], fixa: true });
    renderChat();
    if (valor === "sim" && p.nivel === "imediato") { emergency(); return; }  // síncrono, sem rede e sem IA
    turno();
  });
  async function enviarFala(texto) {
    texto = String(texto || "").trim();
    if (!texto || chat.pendente || chat.confirmar || submitted) return;
    clearConversaErro();
    chat.msgs.push({ papel: "pessoa", texto });
    $("conversa-texto").value = "";
    sincronizarRelato(); renderChat();
    await turno();
  }
  function submeterFala() {
    if (chat.pendente || chat.confirmar || submitted) return;
    const texto = $("conversa-texto").value.trim();
    if (!texto) {
      conversaErroVazio = true;
      feedback("conversa-status", "Escreva sua resposta acima ou escolha uma das opções prontas.", "error");
      $("conversa-texto").setAttribute("aria-invalid", "true");
      $("conversa-texto").focus();
      return;
    }
    return enviarFala(texto);
  }
  $("conversa-form").addEventListener("submit", event => { event.preventDefault(); return submeterFala(); });
  $("conversa-texto").addEventListener("input", clearConversaErro);
  $("conversa-texto").addEventListener("keydown", event => {
    if (event.key === "Enter" && !event.shiftKey) { event.preventDefault(); submeterFala(); }
  });
  $("conversa-sugestoes").addEventListener("click", event => {
    const b = event.target.closest("[data-sugestao]");
    if (b) {
      clearConversaErro();
      const fromSuggestion = document.activeElement === b
        || (typeof $("conversa-sugestoes")?.contains === "function" && $("conversa-sugestoes").contains(document.activeElement));
      if (fromSuggestion) $("conversa-log")?.focus?.({ preventScroll: true });
      enviarFala(chat.sugestoes[Number(b.dataset.sugestao)]);
    }
  });
  $("conversa-log").addEventListener("click", event => {
    const b = event.target.closest("[data-ouvir]");
    if (b) speak(chat.msgs[Number(b.dataset.ouvir)]?.texto || "", true, b, "Parar", "Ouvir");
  });
  $("conversa-escrever").onclick = () => modoLivre("Escreva do seu jeito. O que você já contou na conversa está aqui.", true);
  $("voltar-conversa").onclick = () => {
    if (submitted) return;
    const baseText = falasPessoa().join("\n").trim();
    const livre = $("relato").value.trim();
    if (livre && livre !== baseText) {
      const extra = baseText && livre.startsWith(baseText) ? livre.slice(baseText.length).trim() : livre;
      if (extra && !$("conversa-texto").value.trim()) $("conversa-texto").value = extra;
    }
    chat.ativo = true;
    $("voltar-conversa").hidden = true;
    $("relato-livre").hidden = true;
    $("conversa-bloco").hidden = false;
    if (!chat.iniciado) { chat.iniciado = true; turno(); }
    else $("conversa-texto").focus();
  };
  updateModeIndicator();
  textosIdentificacao();
  async function load() {
    const startBtn = $("iniciar-perguntas");
    startBtn.disabled = true;
    startBtn.setAttribute("aria-busy", "true");
    startBtn.textContent = "Carregando perguntas…";
    try {
      const response = await api("/api/acolhe/perguntas");
      questions = response.perguntas ? response.perguntas.map(p => [p.id, p.texto, p.nivel])
        : Object.entries(response.alarmes || {}).map(([id, texto]) => [id, texto, "imediato"]);
      if (!questions.length) throw new Error("Perguntas indisponíveis agora. Tente novamente ou procure a sua UBS (em emergência, ligue 192).");
      alarmMessage = response.mensagem_alarme || alarmMessage;
      startBtn.disabled = false;
    } catch (error) {
      feedback("paciente-erro", error.message, "error");
      const retry = document.createElement("button");
      retry.type = "button";
      retry.className = "secondary retry-inline";
      retry.textContent = "Tentar carregar perguntas";
      retry.onclick = () => { retry.remove(); feedback("paciente-erro", ""); load(); };
      $("paciente-erro").append(retry);
    } finally {
      startBtn.removeAttribute("aria-busy");
      startBtn.textContent = "Continuar";
    }
  }
  await load();
};
