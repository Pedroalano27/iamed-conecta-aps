/* AcolheAPS — link do paciente (sem conta): ver a orientação aprovada e contar como está. Somente dados sintéticos. */
"use strict";

window.AcolheCare = async function ({ $, api, esc, feedback, EPISODIO_KEY = "acolhe_episodio", lembrarEpisodio = () => {} }) {
  const ALERTA_192 = "Se tiver dor no peito, falta de ar, boca torta, fraqueza de um lado ou desmaio, ligue 192 agora.";
  const CHECKIN_ROTULOS = { melhorou: "Melhorei", igual: "Estou igual", piorou: "Piorei" };
  const temVoz = Boolean(window.speechSynthesis && window.SpeechSynthesisUtterance);
  // O token chega no fragmento (#), que não vai ao servidor nem aos logs. Guardamos neste aparelho e limpamos o endereço.
  const doLink = location.hash === "#conteudo" ? "" : (location.hash || "").slice(1);
  if (doLink) {
    try { localStorage.setItem(EPISODIO_KEY, doLink); } catch { /* sem armazenamento: segue com o token da sessão da página */ }
    history.replaceState?.(null, "", location.pathname);
  }
  let token = doLink;
  try { if (!token) token = localStorage.getItem(EPISODIO_KEY); } catch { /* idem */ }
  lembrarEpisodio(token);
  window.addEventListener("hashchange", () => {
    if (/^#[\w-]{40,80}$/.test(location.hash)) location.reload();
  });

  if (!temVoz) document.querySelectorAll("[data-tts]").forEach(b => { b.hidden = true; });

  let falandoOrigem = null;
  let utteranceAtiva = null;
  function atualizarBotoesAudio() {
    const ouvindoOrient = falandoOrigem === "orientacao";
    const btnOrient = $("ouvir-orientacao");
    if (btnOrient) {
      btnOrient.setAttribute("aria-pressed", String(ouvindoOrient));
      btnOrient.setAttribute("aria-label", ouvindoOrient ? "Parar leitura das orientações" : "Ouvir as orientações");
      btnOrient.title = ouvindoOrient ? "Parar leitura das orientações" : "Ouvir as orientações";
      const txt = $("ouvir-orientacao-texto");
      if (txt) txt.textContent = ouvindoOrient ? "Parar" : "Ouvir";
    }
    $("duvidas-log")?.querySelectorAll("[data-ouvir]").forEach(b => {
      const ativo = falandoOrigem === `duvida-${b.dataset.ouvir}`;
      b.setAttribute("aria-pressed", String(ativo));
      b.setAttribute("aria-label", ativo ? "Parar leitura da resposta" : "Ouvir resposta do assistente");
      b.textContent = ativo ? "Parar" : "Ouvir";
    });
  }
  function pararFala() {
    utteranceAtiva = null;
    falandoOrigem = null;
    try { window.speechSynthesis?.cancel(); } catch { /* sem áudio ativo */ }
    atualizarBotoesAudio();
  }
  function speak(text, origem = "sistema") {
    if (!temVoz || !text) return;
    pararFala();
    try {
      const u = new SpeechSynthesisUtterance(text);
      u.lang = "pt-BR";
      utteranceAtiva = u;
      falandoOrigem = origem;
      u.onend = () => { if (utteranceAtiva === u) { utteranceAtiva = null; falandoOrigem = null; atualizarBotoesAudio(); } };
      u.onerror = (e) => {
        if (utteranceAtiva === u) { utteranceAtiva = null; falandoOrigem = null; atualizarBotoesAudio(); }
        if (e?.error === "interrupted" || e?.error === "canceled") return;
        const destino = origem === "orientacao" ? "orientacao-audio-status" : origem?.startsWith("duvida-") ? "duvidas-status" : "";
        if (destino) feedback(destino, "Não foi possível ler em voz alta agora. O texto continua na tela.");
      };
      atualizarBotoesAudio();
      window.speechSynthesis.speak(u);
    } catch {
      utteranceAtiva = null; falandoOrigem = null; atualizarBotoesAudio();
      if (origem === "orientacao") feedback("orientacao-audio-status", "Áudio indisponível neste aparelho. O texto continua na tela.");
    }
  }
  function alerta192(texto, agora = false, focar = false) {
    const titulo = agora ? "Ligue 192 agora" : "Se piorar muito, ligue 192";
    $("cuidado-alerta").innerHTML = `<section class="emergency" aria-labelledby="cuidado-192"><h2 id="cuidado-192" tabindex="-1">${titulo}</h2><p>${esc(texto)}</p><a class="button call-button" href="tel:192">Ligar para 192</a></section>`;
    if (focar) $("cuidado-192")?.focus();
  }
  function formatarDataHora(iso, comHora = true) {
    if (!iso) return "";
    const d = new Date(iso);
    if (Number.isNaN(d.getTime())) return "";
    const data = d.toLocaleDateString("pt-BR");
    return comHora ? `${data}, às ${d.toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" })}` : data;
  }
  let checkinAtual = "";
  function marcarCheckin(valor) {
    checkinAtual = valor || "";
    document.querySelectorAll("[data-checkin]").forEach(x => {
      x.setAttribute("aria-pressed", String(Boolean(checkinAtual) && x.dataset.checkin === checkinAtual));
    });
  }

  let sala = null;
  let modoVideo = null;
  let salaPollTimer = null;
  let salvandoConcordancia = false;
  let consulta = { concordancia_paciente: null, transcricao_ligada: false };
  let carregando = false;
  let carregadoUmaVez = false;
  let ultimaOrientacao = null;
  let ultimoEstado = null;
  let ultimoAlarme = false;
  function pararPollSala() {
    clearTimeout(salaPollTimer);
    salaPollTimer = null;
  }
  function atualizarConsultaUI(novaConsulta) {
    const conc = typeof novaConsulta?.concordancia_paciente === "boolean" ? novaConsulta.concordancia_paciente : null;
    const ligada = Boolean(sala && novaConsulta?.transcricao_ligada);
    consulta = { concordancia_paciente: conc, transcricao_ligada: ligada };
    $("video-concordar-sim")?.setAttribute("aria-pressed", String(conc === true));
    $("video-concordar-nao")?.setAttribute("aria-pressed", String(conc === false));
    if ($("video-transcricao-badge")) $("video-transcricao-badge").hidden = !ligada;
    window.AcolheVideo?.ativa?.()?.definirTranscricaoLigada?.(ligada);
  }
  function iniciarPollSala() {
    pararPollSala();
    if (!token) return;
    const agendar = () => {
      salaPollTimer = setTimeout(async () => {
        if (carregando) { agendar(); return; }
        try {
          const ep = await api("/api/paciente/episodio");
          const salaNova = ep.sala_video || null;
          const orientacaoNova = ep.orientacao?.quando || null;
          if (salaNova !== sala || orientacaoNova !== ultimaOrientacao || ep.estado !== ultimoEstado || ep.ligar_192 !== ultimoAlarme) {
            await carregar(false, ep);
            return;
          }
          atualizarConsultaUI(ep.consulta);
        } catch (error) {
          if (error?.status === 401 || error?.status === 404) {
            pararPollSala();
            return;
          }
        }
        agendar();
      }, sala ? 3500 : ultimaOrientacao ? 15000 : 8000);
    };
    agendar();
  }
  async function carregar(manual = false, atualizacao = null) {
    if (carregando) return;
    pararPollSala();
    carregando = true;
    feedback("cuidado-erro", "");
    $("cuidado-erro-acoes").hidden = true;
    if (!carregadoUmaVez) $("cuidado-carregando").hidden = false;
    if (manual) {
      $("cuidado-atualizar").disabled = true;
      feedback("estado-status", "Conferindo com a UBS…");
    }
    if (!token) {
      carregando = false;
      $("cuidado-carregando").hidden = true;
      $("cuidado-atualizar").disabled = false;
      feedback("cuidado-erro", "Abra o link do seu atendimento que você recebeu ao terminar o acolhimento. Em caso de urgência, ligue 192.", "error");
      $("cuidado-tentar").hidden = true;
      $("cuidado-erro-acoes").hidden = false;
      return;
    }
    const tinhaSala = sala;
    let ep;
    try { ep = atualizacao || await api("/api/paciente/episodio"); }
    catch (error) {
      carregando = false;
      $("cuidado-carregando").hidden = true;
      $("cuidado-atualizar").disabled = false;
      if (manual && carregadoUmaVez) {
        feedback("estado-status", error.message, "error");
        if (error.status !== 401 && error.status !== 404) iniciarPollSala();
      } else {
        feedback("cuidado-erro", error.message, "error");
        $("cuidado-tentar").hidden = false;
        $("cuidado-erro-acoes").hidden = false;
      }
      return;
    }
    carregando = false;
    carregadoUmaVez = true;
    const recebeuOrientacao = Boolean(ep.orientacao?.quando && ep.orientacao.quando !== ultimaOrientacao);
    ultimaOrientacao = ep.orientacao?.quando || null;
    ultimoEstado = ep.estado;
    ultimoAlarme = ep.ligar_192;
    $("cuidado-carregando").hidden = true;
    $("cuidado-atualizar").disabled = false;

    const checkinsLista = ep.checkins || [];
    const ultimoCheckin = checkinsLista.length ? checkinsLista[checkinsLista.length - 1] : "";
    if (ep.ligar_192) alerta192(ALERTA_192, true, false);
    else if (ultimoCheckin === "piorou") alerta192(ALERTA_192, false, false);
    else $("cuidado-alerta").replaceChildren();

    sala = ep.sala_video || null;
    $("cuidado-video").hidden = !sala;
    atualizarConsultaUI(ep.consulta);
    if (tinhaSala && tinhaSala !== sala) {
      sairVideo({ enviarBye: false });
    }
    if ($("video-alt-jitsi")) $("video-alt-jitsi").hidden = !window.AcolheJitsi;
    iniciarPollSala();
    const temOrientacao = ep.estado === "orientacao_disponivel" && ep.orientacao;
    $("cuidado-estado").hidden = Boolean(temOrientacao || sala);
    $("cuidado-orientacao").hidden = !temOrientacao;
    $("cuidado-checkin").hidden = !temOrientacao;
    $("cuidado-duvidas").hidden = !temOrientacao;
    if (temOrientacao) {
      feedback("estado-status", "");
      // Texto aprovado pelo médico, exatamente como foi enviado. Quebras de linha preservadas, nada interpretado como HTML.
      $("orientacao-texto").innerHTML = ep.orientacao.texto.split("\n").filter(l => l.trim())
        .map(l => /:\s*$/.test(l) && !/^\s*[-•]/.test(l)
          ? `<h3>${esc(l.trim().replace(/:\s*$/, ""))}</h3>`  // título de seção do rascunho ("Retorno:")
          : `<p>${esc(l.replace(/^\s*[-•]\s*/, ""))}</p>`).join("");
      const quandoTxt = formatarDataHora(ep.orientacao.quando, true);
      $("orientacao-quando").textContent = quandoTxt ? `Aprovado pela equipe em ${quandoTxt}.` : "Aprovado pela equipe.";
      $("ouvir-orientacao").onclick = () => {
        feedback("orientacao-audio-status", "");
        if (falandoOrigem === "orientacao") { pararFala(); return; }
        speak(ep.orientacao.texto, "orientacao");
      };
      const proxTxt = formatarDataHora(ep.proximo_checkin, true);
      $("checkin-proximo").hidden = !proxTxt;
      if (proxTxt) $("checkin-proximo").textContent = `A equipe combinou de saber como você está em ${proxTxt}. Pode responder antes, se quiser.`;
      marcarCheckin(CHECKIN_ROTULOS[ultimoCheckin] ? ultimoCheckin : "");
      $("checkin-alerta-192").hidden = !(ultimoCheckin === "piorou" && !ep.ligar_192);
      if (ep.checkins.length) {
        const rotulo = CHECKIN_ROTULOS[ultimoCheckin];
        feedback("checkin-status", rotulo
          ? `Sua última resposta (“${rotulo}”) já chegou à equipe. Se algo mudou, toque em outra opção.`
          : "Sua última resposta já chegou à equipe. Você pode responder de novo se algo mudou.");
      } else {
        feedback("checkin-status", "");
      }
    } else {
      const consultaTerminou = ep.estado === "aguardando_orientacoes";
      $("estado-titulo").textContent = consultaTerminou ? "Sua consulta terminou" : ep.estado === "revisado" ? "A equipe já conferiu seu caso" : "A equipe está conferindo";
      const proxData = formatarDataHora(ep.proximo_checkin, false);
      const mensagem = consultaTerminou ? "As orientações aparecem aqui depois que o médico revisar." : ep.mensagem_paciente;
      $("estado-texto").textContent = mensagem + (proxData ? ` A equipe combinou de saber como você está em ${proxData}.` : "");
      if (manual) {
        const agora = new Date().toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" });
        feedback("estado-status", !tinhaSala && sala
          ? "A consulta por vídeo foi aberta acima."
          : `Conferido às ${agora}. Ainda não chegaram orientações novas.`);
      }
    }
    const novidade = $("cuidado-novidade");
    if (atualizacao && novidade) {
      if (sala && sala !== tinhaSala) novidade.textContent = "O médico já pode atender você. O botão para entrar na consulta está disponível.";
      else if (recebeuOrientacao) novidade.textContent = "As orientações da sua consulta estão disponíveis nesta página.";
      else if (tinhaSala && !sala) novidade.textContent = "A consulta por vídeo terminou.";
    }
    const chegouNovidade = Boolean(ep.ligar_192 || temOrientacao || (!tinhaSala && sala));
    if (!atualizacao && (!manual || chegouNovidade)) {
      $(ep.ligar_192 ? "cuidado-192" : sala ? "video-titulo" : temOrientacao ? "orientacao-titulo" : "estado-titulo")?.focus();
    }
  }

  // Consulta por vídeo: WebRTC 1:1 pelo link (HTTPS), sem conta e sem app; Jitsi permanece como alternativa.
  function sairVideo(opts = {}) {
    modoVideo = null;
    window.AcolheVideo?.fechar?.({ silencioso: true, restaurarFoco: false, enviarBye: Boolean(opts.enviarBye), origem: opts.origem || "local" });
    window.AcolheJitsi?.fechar({ silencioso: true, restaurarFoco: false });
    $("video-palco").replaceChildren();
    $("video-entrar").hidden = false; $("video-sair").hidden = true;
  }
  async function entrarJitsi() {
    if (!sala) return;
    if (!window.AcolheJitsi) { feedback("video-status", "A sala alternativa não abriu neste aparelho. Tente recarregar a página ou fale com a UBS.", "error"); return; }
    window.AcolheVideo?.fechar?.({ silencioso: true, restaurarFoco: false, enviarBye: false });
    $("video-entrar").disabled = true;
    if ($("video-usar-jitsi")) $("video-usar-jitsi").disabled = true;
    feedback("video-status", "Entrando pela opção alternativa…");
    const r = await window.AcolheJitsi.abrir($("video-palco"), {
      sala, contexto: "paciente", nomeExibicao: "Paciente", tituloIframe: "Consulta por vídeo com a equipe da UBS", altura: "70vh",
      onEvento: tipo => { if (tipo === "saiu") { sairVideo({ enviarBye: false }); feedback("video-status", "Você saiu da consulta. Pode entrar de novo pelo botão."); } }
    });
    $("video-entrar").disabled = false;
    if ($("video-usar-jitsi")) $("video-usar-jitsi").disabled = false;
    if (r.ok) { modoVideo = "jitsi"; $("video-entrar").hidden = true; $("video-sair").hidden = false; feedback("video-status", ""); }
    else feedback("video-status", "Não foi possível abrir o vídeo aqui. Se continuar sem funcionar, a equipe da UBS fala com você por telefone.", "error");
  }
  $("video-entrar").onclick = async () => {
    if (!sala) return;
    if (!window.AcolheVideo) {
      if (window.AcolheJitsi) { await entrarJitsi(); return; }
      feedback("video-status", "A consulta por vídeo não abriu neste aparelho. Tente recarregar a página ou fale com a UBS.", "error");
      return;
    }
    $("video-entrar").disabled = true;
    if ($("video-usar-jitsi")) $("video-usar-jitsi").disabled = true;
    feedback("video-status", "Abrindo a consulta por vídeo…");
    const r = await window.AcolheVideo.abrir($("video-palco"), {
      papel: "paciente",
      api,
      elementoRetornoFoco: $("video-entrar"),
      onAlternativaJitsi: window.AcolheJitsi ? entrarJitsi : undefined,
      onEstado: (_estado, msg) => {
        if (msg) feedback("video-status", msg);
      },
      onSaiu: ({ origem }) => {
        modoVideo = null;
        $("video-entrar").hidden = false;
        $("video-sair").hidden = true;
        if (origem === "sala_fechada" || origem === "remoto") {
          feedback("video-status", "O médico encerrou a consulta por vídeo. Quando as orientações ficarem prontas, elas aparecem aqui.");
        } else if (origem === "local") {
          feedback("video-status", "Você saiu da consulta. Pode entrar de novo pelo botão.");
        }
      },
      onErro: ({ mensagem }) => {
        if (mensagem) feedback("video-status", mensagem, "error");
      }
    });
    $("video-entrar").disabled = false;
    if ($("video-usar-jitsi")) $("video-usar-jitsi").disabled = false;
    if (r.ok) {
      modoVideo = "webrtc";
      $("video-entrar").hidden = true;
      $("video-sair").hidden = false;
      r.sessao?.definirTranscricaoLigada?.(consulta.transcricao_ligada);
    } else if (r.erro?.message) {
      feedback("video-status", r.erro.message, "error");
    }
  };
  if ($("video-usar-jitsi")) $("video-usar-jitsi").onclick = () => entrarJitsi();
  $("video-sair").onclick = () => {
    const eraWebrtc = modoVideo === "webrtc";
    sairVideo({ enviarBye: eraWebrtc, origem: "local" });
    feedback("video-status", "Você saiu da consulta. Pode entrar de novo pelo botão.");
    $("video-entrar").focus();
  };
  async function responderConcordanciaPaciente(concorda) {
    if (!sala || salvandoConcordancia) return;
    salvandoConcordancia = true;
    if ($("video-concordar-sim")) $("video-concordar-sim").disabled = true;
    if ($("video-concordar-nao")) $("video-concordar-nao").disabled = true;
    feedback("video-concordancia-status", "Salvando sua resposta…");
    try {
      const res = await api("/api/paciente/consulta/concordancia", { concorda });
      atualizarConsultaUI(res);
      if (concorda && res?.transcricao_ligada) {
        feedback("video-concordancia-status", "Você e o médico autorizaram a transcrição. O áudio é descartado após o processamento.", "success");
      } else if (concorda) {
        feedback("video-concordancia-status", "Você concordou. A transcrição só liga se o médico também concordar. Se mudar de ideia, toque em Não concordo.", "success");
      } else {
        feedback("video-concordancia-status", "Tudo bem. A consulta por vídeo acontece normalmente, sem gravar o áudio.");
      }
    } catch (error) {
      const msg = error?.status === 404
        ? "O registro de concordância ainda não está disponível neste servidor. Você pode entrar na consulta normalmente."
        : error.message;
      feedback("video-concordancia-status", msg, "error");
    } finally {
      salvandoConcordancia = false;
      if ($("video-concordar-sim")) $("video-concordar-sim").disabled = false;
      if ($("video-concordar-nao")) $("video-concordar-nao").disabled = false;
    }
  }
  if ($("video-concordar-sim")) $("video-concordar-sim").onclick = () => responderConcordanciaPaciente(true);
  if ($("video-concordar-nao")) $("video-concordar-nao").onclick = () => responderConcordanciaPaciente(false);
  window.addEventListener("pagehide", () => {
    pararPollSala();
    pararFala();
    window.AcolheVideo?.fechar?.({ silencioso: true, restaurarFoco: false, enviarBye: true });
    window.AcolheJitsi?.fechar({ silencioso: true, restaurarFoco: false });
  });

  document.querySelectorAll("[data-checkin]").forEach(b => b.addEventListener("click", async () => {
    const botoes = Array.from(document.querySelectorAll("[data-checkin]"));
    const anterior = checkinAtual;
    botoes.forEach(x => { x.disabled = true; x.setAttribute("aria-pressed", String(x === b)); });
    checkinAtual = b.dataset.checkin;
    feedback("checkin-status", "Enviando…");
    try {
      const r = await api("/api/paciente/checkin", { resposta: b.dataset.checkin });
      feedback("checkin-status", r.mensagem, "success");
      const piorou = b.dataset.checkin === "piorou";
      if (piorou || r.ligar_192) {
        sala = null;
        atualizarConsultaUI(null);
        $("cuidado-video").hidden = true;
        sairVideo({ enviarBye: modoVideo === "webrtc" });
        alerta192(r.alerta_192, r.ligar_192, r.ligar_192);
      }
      $("checkin-alerta-192").hidden = !(piorou && !r.ligar_192);
      speak(r.mensagem, "checkin");
    } catch (error) {
      marcarCheckin(anterior);
      feedback("checkin-status", error.message, "error");
    } finally { botoes.forEach(x => { x.disabled = false; }); }
  }));
  // ---------- Tirar dúvidas: a IA explica SÓ o texto aprovado; fora dele, manda perguntar à equipe ----------
  const duvidas = [];
  let perguntando = false;
  function anunciarDuvida(texto) { $("duvidas-anuncio").textContent = texto || ""; }
  function travarDuvidas(sim) {
    $("duvidas-texto").disabled = sim;
    $("duvidas-enviar").disabled = sim;
    $("duvidas-sugestoes").querySelectorAll("button").forEach(b => { b.disabled = sim; });
  }
  function renderDuvidas() {
    $("duvidas-log").innerHTML = duvidas.map((m, i) => {
      const ativo = falandoOrigem === `duvida-${i}`;
      return `<div class="chat-msg ${m.papel === "pessoa" ? "chat-pessoa" : "chat-assistente"}"><p class="chat-quem">${m.papel === "pessoa" ? "Você" : "Assistente da UBS"}</p><p>${esc(m.texto)}</p>${m.trecho ? `<p class="small chat-fonte">Está nas suas orientações: “${esc(m.trecho)}”</p>` : ""}${m.papel === "assistente" && temVoz ? `<button type="button" class="text-button chat-ouvir" data-ouvir="${i}" aria-pressed="${ativo}" aria-label="${ativo ? "Parar leitura da resposta" : "Ouvir resposta do assistente"}">${ativo ? "Parar" : "Ouvir"}</button>` : ""}</div>`;
    }).join("")
      + (perguntando ? '<p class="chat-digitando">O assistente está escrevendo…</p>' : "");
    $("duvidas-log").scrollTop = $("duvidas-log").scrollHeight || 0;
  }
  async function perguntar(texto) {
    texto = String(texto || "").trim();
    if (perguntando) return;
    if (!texto) {
      feedback("duvidas-status", "Escreva sua dúvida ou toque em uma das perguntas prontas.");
      $("duvidas-texto").focus();
      return;
    }
    const historico = duvidas.slice(-6).map(({ papel, texto: t }) => ({ papel, texto: t }));
    duvidas.push({ papel: "pessoa", texto });
    $("duvidas-texto").value = "";
    perguntando = true; travarDuvidas(true); renderDuvidas(); feedback("duvidas-status", "");
    anunciarDuvida("O assistente está escrevendo…");
    let teveAlarme = false;
    try {
      const r = await api("/api/paciente/duvida", { pergunta: texto, historico });
      duvidas.push({ papel: "assistente", texto: r.resposta, trecho: r.trecho });
      const idx = duvidas.length - 1;
      anunciarDuvida(`Assistente da UBS: ${r.resposta}${r.trecho ? ` Está nas suas orientações: ${r.trecho}` : ""}`);
      if (r.alarme) { teveAlarme = true; alerta192(ALERTA_192, true, true); }
      speak(r.resposta, `duvida-${idx}`);
    } catch (error) {
      duvidas.pop();
      if (!$("duvidas-texto").value) $("duvidas-texto").value = texto;
      anunciarDuvida("");
      feedback("duvidas-status", error.message, "error");
    } finally {
      perguntando = false; travarDuvidas(false); renderDuvidas();
      if (!teveAlarme) $("duvidas-texto").focus();
    }
  }
  $("duvidas-form").addEventListener("submit", event => { event.preventDefault(); return perguntar($("duvidas-texto").value); });
  $("duvidas-texto").addEventListener("keydown", event => {
    if (event.key === "Enter" && !event.shiftKey) { event.preventDefault(); perguntar($("duvidas-texto").value); }
  });
  $("duvidas-sugestoes").addEventListener("click", event => { const b = event.target.closest("[data-duvida]"); if (b) perguntar(b.dataset.duvida); });
  $("duvidas-log").addEventListener("click", event => {
    const b = event.target.closest("[data-ouvir]");
    if (!b) return;
    const idx = Number(b.dataset.ouvir);
    const origem = `duvida-${idx}`;
    if (falandoOrigem === origem) { pararFala(); return; }
    speak(duvidas[idx]?.texto, origem);
  });

  $("cuidado-atualizar").onclick = () => carregar(true);
  $("cuidado-tentar").onclick = () => carregar(false);
  await carregar(false);
};
