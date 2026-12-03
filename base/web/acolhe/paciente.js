/* Entrada v2: a voz só escreve no relato; respostas de alarme exigem clique explícito. */
"use strict";
window.AcolhePatient = async function ({ $, api, esc, feedback, caseURL, warningsHTML, iaWarning }) {
  const data = { consentimento: false, quem_preenche: "paciente", alarmes: {} };
  const panels = ["consentimento", "autor", "perguntas", "relato", "resposta"];
  const names = ["Sua escolha", "Modo e autoria", "Sinais de alarme", "Seu relato", "Confirmação de fatos"];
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
  function showStep(name) {
    if (name !== "relato") stopVoice();
    stopSpeech();
    panels.forEach(key => { $(`passo-${key}`).hidden = key !== name; });
    $("progresso").value = panels.indexOf(name) + 1;
    $("passo-texto").textContent = `Passo ${panels.indexOf(name) + 1} de 5 · ${names[panels.indexOf(name)]}`;
    $(`passo-${name}`).querySelector("h2").focus();
  }
  function question() {
    if (index >= questions.length) { showStep("relato"); return; }
    const [id, text, level] = questions[index];
    $("pergunta-numero").textContent = `Pergunta ${index + 1} de ${questions.length}`;
    $("pergunta-dica").textContent = level === "historico"
      ? "Esta pergunta é sobre a sua saúde em geral, não só sobre hoje. Escolha Sim, Não ou Não sei."
      : "Responda sobre o que está acontecendo agora. Escolha Sim, Não ou Não sei; o silêncio não conta como resposta.";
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
    $("lacunas-paciente").innerHTML = (result.lacunas || []).length ? `<h3>A equipe vai confirmar com você:</h3><ul>${result.lacunas.map(l => `<li>${esc(l)}</li>`).join("")}</ul>` : "";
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
    if (!$("consentimento").checked || !data.consentimento) { feedback("paciente-erro", "Leia e marque a concordância para enviar suas informações.", "error"); showStep("consentimento"); return; }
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
      if (result.ligar_192 || emergencyShown) emergency(false);
      const finalText = human ? "Seu pedido de atendimento humano foi registrado. A equipe fará contato para ouvir você e confirmar as informações." : result.mensagem_paciente;
      $("resposta-conteudo").innerHTML = `<p class="small">Acolhimento sintético #${esc(result.id)}</p><p class="lead">${esc(finalText)}</p>${warningsHTML(result.avisos)}${iaWarning(result)}<p>O profissional confere as informações e define o atendimento.</p><p class="small muted">Esta é uma simulação: nenhum contato, consulta ou socorro é acionado automaticamente.</p><a href="${esc(caseURL("caso", result.id))}">Ver este caso na demonstração →</a>`;
      renderFacts();
      showStep("resposta");
      // A autoria das próximas confirmações pode mudar sem apagar a entrada enviada.
      $("modos-persistentes").hidden = false;
      let spoken = finalText;
      $("ouvir-final").onclick = () => speak(spoken, true);
      speak(finalText);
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
          lead.setAttribute("tabindex", "-1"); lead.focus();
          speak(r.mensagem_paciente);
        } catch (error) { feedback("barreira-status", error.message, "error"); $("barreira-opcoes").querySelectorAll("button").forEach(x => { x.disabled = false; }); }
      };
    } catch (error) { feedback("paciente-erro", error.message, "error"); }
    finally { pending = false; document.querySelectorAll("#enviar-entrada, #humano, #enviar-alarme, #continuar-alarme").forEach(b => { b.disabled = submitted; }); }
  }
  function changeMode() {
    stopVoice();
    mode = $("modo").value;
    $("apoio-autor").hidden = mode !== "assistido";
    $("voz-controles").hidden = mode !== "voz" || !Speech;
    data.quem_preenche = mode === "assistido" ? $("autor-ajuda").value : "paciente";
    if (pending) return;
    if (submitted) { feedback("modo-status", "Modo atualizado. As próximas confirmações registrarão quem está ajudando agora; o envio original foi preservado."); return; }
    feedback("modo-status", "Modo atualizado. Suas respostas e seu relato foram preservados.");
  }
  $("modo").addEventListener("change", changeMode);
  $("autor-ajuda").addEventListener("change", changeMode);
  if (!Speech) {
    $("modo").querySelector('[value="voz"]').remove();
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
      $("modo").querySelector('[value="voz"]').remove();
      feedback("voz-disponibilidade", "Não foi possível iniciar a voz. Continue pelo texto ou com ajuda.");
    }
  }
  if (!window.speechSynthesis && !window.Audio) document.querySelectorAll("[data-tts]").forEach(b => { b.hidden = true; });
  $("ouvir-pergunta").onclick = () => speak(questions[index]?.[1] || "", true);
  $("consentir").onclick = () => {
    if (!$("consentimento").checked) { feedback("paciente-erro", "Leia os pontos e marque a caixa para continuar.", "error"); $("consentimento").focus(); return; }
    data.consentimento = true; feedback("paciente-erro", ""); $("modos-persistentes").hidden = false; showStep("autor");
  };
  $("iniciar-perguntas").onclick = () => { changeMode(); question(); };
  $("humano").onclick = () => submit(null, false, true);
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
