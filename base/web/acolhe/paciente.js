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

window.AcolhePatient = async function ({ $, api, esc, feedback, caseURL, warningsHTML, iaWarning, EPISODIO_KEY = "acolhe_episodio" }) {
  const data = { consentimento: false, quem_preenche: "paciente", alarmes: {} };
  const panels = ["consentimento", "autor", "perguntas", "relato", "resposta"];
  const modeButtons = Array.from(document.querySelectorAll("[data-modo]"));
  const humanDialog = $("humano-modal");
  let questions = [], index = 0, pending = false, submitted = false, emergencyShown = false;
  let mode = "texto", result, recognition, recording = false;
  let alarmMessage = "Não espere pela unidade. Ligue para o SAMU 192 agora.";
  const Speech = window.SpeechRecognition || window.webkitSpeechRecognition;
  // Voz neural pré-gerada para as frases FIXAS (perguntas e mensagens das regras): sem custo por uso,
  // funciona offline e nenhum dado do paciente vai para serviço de voz. Texto sem áudio usa a voz do navegador.
  let audioMap = {}, player = null;
  const norm = t => String(t || "").replace(/\s+/g, " ").trim();
  fetch("audio/manifest.json").then(r => r.ok ? r.json() : {}).then(m => { audioMap = m || {}; }).catch(() => {});
  function stopSpeech() {
    if (player) { player.pause(); player = null; }
    window.speechSynthesis?.cancel();
  }
  function speakBrowser(text) {
    if (!window.speechSynthesis || !window.SpeechSynthesisUtterance) return;
    try {
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.lang = "pt-BR";
      utterance.onerror = (e) => { if (e?.error === "interrupted" || e?.error === "canceled") return; feedback("voz-status", "Não foi possível ler em voz alta. O texto continua disponível."); };
      window.speechSynthesis.speak(utterance);
    } catch { feedback("voz-status", "Áudio indisponível. Continue pelo texto."); }
  }
  function speak(text, forcar = false) {
    if (!forcar && mode !== "voz") return;  // leitura automática só no modo voz; "Ouvir de novo" sempre lê
    stopSpeech();
    const file = audioMap[norm(text)];
    if (!file) { speakBrowser(text); return; }
    const audio = new Audio(`audio/${file}`);
    player = audio;
    audio.play().catch(() => { if (player === audio) { player = null; speakBrowser(text); } });
  }
  function stopVoice() {
    if (recording) { try { recognition.stop(); } catch { /* O serviço pode ter encerrado antes. */ } }
  }
  function showModes(open) {
    $("modos-persistentes").hidden = !open;
    $("trocar-modo").setAttribute("aria-expanded", String(open));
    if (!open) feedback("modo-status", "");
  }
  function showStep(name) {
    if (name !== "relato") stopVoice();
    stopSpeech();
    panels.forEach(key => { $(`passo-${key}`).hidden = key !== name; });
    const step = panels.indexOf(name) + 1;
    $("progresso").dataset.step = String(step);
    $("passo-texto").textContent = `Passo ${step} de ${panels.length}`;
    $("trocar-modo").hidden = false;
    $("humano").hidden = step === 1 || submitted;
    showModes(name === "autor");
    $(name === "perguntas" ? "pergunta-titulo" : `${name}-titulo`).focus();
  }
  function question() {
    if (index >= questions.length) { showStep("relato"); return; }
    const [id, text, level] = questions[index];
    const picture = Object.hasOwn(questionPictures, id) ? questionPictures[id] : "";
    $("pergunta-figura").innerHTML = picture
      ? `<svg viewBox="0 0 96 96" aria-hidden="true" focusable="false">${picture}</svg>` : "";
    $("pergunta-numero").textContent = `Pergunta ${index + 1} de ${questions.length}`;
    $("pergunta-dica").textContent = level === "historico"
      ? "Pense na sua saúde em geral."
      : "Pense em como você está agora.";
    $("pergunta-titulo").textContent = text;
    document.querySelectorAll("[data-resposta]").forEach(b => b.setAttribute("aria-pressed", String(data.alarmes[id] === b.dataset.resposta)));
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
      showModes(false);
      $("enviar-alarme").addEventListener("click", () => submit(null, true));
      $("continuar-alarme").addEventListener("click", () => { emergency(false); question(); });
    }
    $("emergencia-titulo").focus();
    stopVoice();
    speak(alarmMessage, true);
  }
  function who() { return data.quem_preenche === "familiar" ? "acompanhante" : data.quem_preenche; }
  const valueText = value => ({ presente: "Sim, está acontecendo", negado: "Não está acontecendo", contraditorio: "Há informações diferentes; precisamos conferir", nao_informado: "Não informado" }[value] || value);
  function renderFacts() {
    $("fatos-lista").innerHTML = (result.fatos_para_confirmar || []).map((fact, i) => `<article class="fact-card" data-fact="${i}"><h3>${esc(fact.rotulo)}</h3><p>${esc(valueText(fact.valor))}</p>${fact.status === "incerto" ? '<p class="warning">A informação ficou incerta. Confira com atenção.</p>' : ""}<div class="fact-actions"><button type="button" data-action="confirmar">Confirmar</button><button type="button" class="secondary" data-action="corrigir">Corrigir</button><button type="button" class="secondary" data-action="nao_sei">Não sei</button><button type="button" class="secondary" data-action="pendente">Deixar pendente</button></div><form data-correction hidden><label for="correcao-${i}">Como deve ficar esta informação?</label><input id="correcao-${i}" required maxlength="500"><button type="submit">Salvar correção</button><button type="button" data-cancel class="text-button">Cancelar correção</button></form><p data-fact-status class="feedback" role="status" aria-live="polite"></p></article>`).join("") || '<p>Nenhum fato foi extraído para confirmar. A equipe vai conferir as respostas com você.</p>';
    const gaps = result.lacunas || [];
    const list = $("lacunas-paciente");
    list.hidden = !gaps.length;
    list.innerHTML = gaps.length ? `<summary>O que a equipe vai conferir</summary><ul>${gaps.map(l => `<li>${esc(l === "PA atual: não informada" ? "Qual foi a última medida da sua pressão?" : l)}</li>`).join("")}</ul>` : "";
  }
  async function saveFact(card, action, value) {
    if (card.dataset.pending) return;
    const fact = result.fatos_para_confirmar[Number(card.dataset.fact)];
    const alarm = questions.some(([id]) => id === fact.campo);
    if (action === "nao_sei") value = "nao_sei";
    if (alarm && value != null) {
      const normalized = String(value).trim().toLocaleLowerCase("pt-BR");
      const options = { sim: "sim", presente: "sim", nao: "nao", "não": "nao", negado: "nao", nao_sei: "nao_sei", "não sei": "nao_sei", "nao sei": "nao_sei" };
      if (action === "corrigir" && !options[normalized]) {
        card.querySelector("[data-fact-status]").textContent = "Para corrigir este sinal de alarme, escreva Sim, Não ou Não sei. A equipe pode esclarecer outras informações na consulta.";
        card.querySelector("input").focus(); return;
      }
      value = options[normalized] || value;
    }
    card.dataset.pending = "true";
    card.querySelectorAll("button").forEach(b => { b.disabled = true; });
    const status = card.querySelector("[data-fact-status]");
    status.textContent = "Registrando…";
    try {
      const response = await api(`/api/acolhe/${encodeURIComponent(result.id)}/fatos`, { campo: fact.campo, acao: action, valor: value, quem: who() });
      status.textContent = `${({ confirmar: "Fato confirmado", corrigir: "Correção registrada", nao_sei: "Registrado: não sei", pendente: "Deixado pendente" })[action]}. ${response.aviso}`;
      if (action === "corrigir") { fact.valor = value; card.querySelector("h3 + p").textContent = valueText(value); }
      card.querySelector("[data-correction]").hidden = true;
      if (response.subiu_prioridade) {
        feedback("paciente-erro", "A equipe recebeu a atualização e a prioridade de revisão aumentou.");
        if (response.prioridade === "imediato") emergency(false);
      }
    } catch (error) { status.textContent = error.message; }
    finally { delete card.dataset.pending; card.querySelectorAll("button").forEach(b => { b.disabled = false; }); }
  }
  $("fatos-lista").addEventListener("click", event => {
    const card = event.target.closest("[data-fact]");
    if (!card) return;
    const button = event.target.closest("[data-action]");
    if (event.target.closest("[data-cancel]")) { card.querySelector("[data-correction]").hidden = true; card.querySelector('[data-action="corrigir"]').focus(); }
    if (!button) return;
    if (button.dataset.action === "corrigir") { card.querySelector("[data-correction]").hidden = false; card.querySelector("input").focus(); return; }
    saveFact(card, button.dataset.action, button.dataset.action === "confirmar" ? String(result.fatos_para_confirmar[Number(card.dataset.fact)].valor) : null);
  });
  $("fatos-lista").addEventListener("submit", event => {
    event.preventDefault();
    const card = event.target.closest("[data-fact]");
    const value = card.querySelector("input").value.trim();
    if (value) saveFact(card, "corrigir", value);
  });
  async function submit(event, onlyAlarm = false, human = false) {
    event?.preventDefault();
    if (pending || submitted) return;
    if (!$("consentimento").checked || !data.consentimento) {
      showStep("consentimento");
      consentError("Leia e marque a concordância para enviar suas informações.");
      return;
    }
    // A via humana envia só o formulário: relato vazio evita a extração por IA no backend.
    const minimal = onlyAlarm || human;
    const days = minimal ? "" : $("dias").value.trim();
    if (!minimal && !$("dias").checkValidity()) { $("dias").reportValidity(); return; }
    if (days && (!Number.isSafeInteger(Number(days)) || Number(days) < 0)) { feedback("paciente-erro", "Informe dias inteiros ou deixe vazio.", "error"); return; }
    stopVoice();
    pending = true;
    document.querySelectorAll("#enviar-entrada, #humano, #enviar-alarme, #continuar-alarme").forEach(b => { b.disabled = true; });
    feedback("paciente-erro", "Enviando suas respostas… Se precisar de socorro, ligue 192 sem esperar.");
    try {
      result = await api("/api/acolhe/entrada", { ...data, relato: minimal ? "" : $("relato").value.trim(), pa_referida: minimal ? null : $("pa").value.trim() || null, dias_desde_presencial: days ? Number(days) : null, pedido_humano: human });
      submitted = true;
      feedback("paciente-erro", "");
      const finalText = human ? "Seu pedido de atendimento humano foi registrado. A equipe fará contato para ouvir você e confirmar as informações." : result.mensagem_paciente;
      showStep("resposta");
      if (result.ligar_192 || emergencyShown) emergency(false);
      $("resposta-conteudo").innerHTML = `<h3>Próximo passo</h3><p class="lead">${esc(finalText)}</p>${warningsHTML(result.avisos)}${iaWarning(result)}<p>A equipe decide o atendimento depois de conferir as informações.</p>`;
      $("ver-caso-demo").href = caseURL("caso", result.id);
      // Link do paciente: o token fica só neste aparelho e dá acesso apenas a este atendimento.
      if (result.token_paciente) {
        try { localStorage.setItem(EPISODIO_KEY, result.token_paciente); } catch { /* navegador sem armazenamento: o link abaixo ainda funciona */ }
        $("meu-cuidado").href = `cuidado.html#${encodeURIComponent(result.token_paciente)}`;
        $("meu-cuidado-bloco").hidden = false;
      }
      renderFacts();
      let spoken = finalText;
      $("ouvir-final").onclick = () => speak(spoken, true);
      if (!emergencyShown) speak(finalText);
      // "Não consigo ir à UBS": só quando o próximo passo depende de ir à unidade (nunca no 192).
      const lead = $("resposta-conteudo").querySelector(".lead");
      $("barreira").hidden = human || result.ligar_192 || emergencyShown || !["presencial_ubs", "agendamento"].includes(result.local);
      $("barreira-abrir").onclick = async () => {
        $("barreira-abrir").disabled = true;
        try {
          const motivos = await api("/api/acolhe/barreira/motivos");
          $("barreira-opcoes").innerHTML = Object.entries(motivos).map(([k, v]) => `<button type="button" data-barreira="${esc(k)}" class="secondary">${esc(v)}</button>`).join("");
          $("barreira-motivos").hidden = false; $("barreira-abrir").hidden = true;
          $("barreira-opcoes").querySelector("button")?.focus();
        } catch (error) { feedback("barreira-status", error.message, "error"); $("barreira-abrir").disabled = false; }
      };
      $("barreira-opcoes").onclick = async event => {
        const b = event.target.closest("[data-barreira]");
        if (!b) return;
        $("barreira-opcoes").querySelectorAll("button").forEach(x => { x.disabled = true; });
        feedback("barreira-status", "Registrando…");
        try {
          const r = await api(`/api/acolhe/${encodeURIComponent(result.id)}/barreira`, { motivo: b.dataset.barreira, quem: who() });
          spoken = r.mensagem_paciente;
          lead.textContent = r.mensagem_paciente;
          $("barreira-motivos").hidden = true;
          feedback("barreira-status", "Registrado. A equipe já vê isso na fila.", "success");
          if (r.ligar_192) emergency(false);
          else {
            lead.setAttribute("tabindex", "-1"); lead.focus();
            speak(r.mensagem_paciente);
          }
        } catch (error) { feedback("barreira-status", error.message, "error"); $("barreira-opcoes").querySelectorAll("button").forEach(x => { x.disabled = false; }); }
      };
    } catch (error) { feedback("paciente-erro", error.message, "error"); }
    finally { pending = false; document.querySelectorAll("#enviar-entrada, #humano, #enviar-alarme, #continuar-alarme").forEach(b => { b.disabled = submitted; }); }
  }
  function updateAuthor() {
    data.quem_preenche = mode === "assistido" ? $("autor-ajuda").value : "paciente";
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
  $("trocar-modo").onclick = () => showModes($("modos-persistentes").hidden);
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
        if (additions) $("relato").value += `${$("relato").value ? " " : ""}${additions}`;
      };
      recognition.onerror = () => feedback("voz-status", "Não foi possível reconhecer a fala. Confira o texto, tente novamente ou escolha Digitar. Nenhuma resposta de alarme foi preenchida.");
      recognition.onend = () => { recording = false; $("voz-iniciar").disabled = false; $("voz-parar").disabled = true; };
      $("voz-iniciar").onclick = () => {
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
  $("ouvir-pergunta").onclick = () => speak(questions[index]?.[1] || "", true);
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
  $("iniciar-perguntas").onclick = question;
  $("humano").onclick = () => {
    if (!pending && !submitted) humanDialog.showModal();
  };
  $("humano-cancelar").onclick = () => humanDialog.close();
  $("humano-confirmar").onclick = () => {
    if (!humanDialog.open) return;
    humanDialog.close();
    return submit(null, false, true);
  };
  $("voltar-consentimento").onclick = () => showStep("consentimento");
  $("voltar-pergunta").onclick = () => { if (index > 0) { index--; question(); } else showStep("autor"); };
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
  async function load() {
    $("iniciar-perguntas").disabled = true;
    try {
      const response = await api("/api/acolhe/perguntas");
      questions = response.perguntas ? response.perguntas.map(p => [p.id, p.texto, p.nivel])
        : Object.entries(response.alarmes || {}).map(([id, texto]) => [id, texto, "imediato"]);
      if (!questions.length) throw new Error("Perguntas indisponíveis. Use o atendimento humano ou tente novamente.");
      alarmMessage = response.mensagem_alarme || alarmMessage;
      $("iniciar-perguntas").disabled = false;
    } catch (error) {
      feedback("paciente-erro", error.message, "error");
      const retry = document.createElement("button"); retry.type = "button"; retry.textContent = "Tentar carregar perguntas";
      retry.onclick = () => { retry.remove(); feedback("paciente-erro", ""); load(); };
      $("paciente-erro").append(retry);
    }
  }
  await load();
};
