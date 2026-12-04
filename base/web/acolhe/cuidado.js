/* AcolheAPS — link do paciente (sem conta): ver a orientação aprovada e contar como está. Somente dados sintéticos. */
"use strict";

window.AcolheCare = async function ({ $, api, esc, feedback, EPISODIO_KEY = "acolhe_episodio", lembrarEpisodio = () => {} }) {
  const ALERTA_192 = "Se tiver dor no peito, falta de ar, boca torta, fraqueza de um lado ou desmaio, ligue 192 agora.";
  // O token chega no fragmento (#), que não vai ao servidor nem aos logs. Guardamos neste aparelho e limpamos o endereço.
  const doLink = decodeURIComponent((location.hash || "").slice(1));
  if (doLink) {
    try { localStorage.setItem(EPISODIO_KEY, doLink); } catch { /* sem armazenamento: segue com o token da sessão da página */ }
    history.replaceState?.(null, "", location.pathname);
  }
  let token = doLink;
  try { token = localStorage.getItem(EPISODIO_KEY) || doLink; } catch { /* idem */ }
  lembrarEpisodio(token);

  function speak(text) {
    if (!window.speechSynthesis || !text) return;
    window.speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(text);
    u.lang = "pt-BR";
    window.speechSynthesis.speak(u);
  }
  function alerta192(texto, agora = false) {
    const titulo = agora ? "Ligue 192 agora" : "Se piorar muito, ligue 192";
    $("cuidado-alerta").innerHTML = `<section class="emergency" aria-labelledby="cuidado-192"><h2 id="cuidado-192" tabindex="-1">${titulo}</h2><p>${esc(texto)}</p><a class="button call-button" href="tel:192">Ligar para 192</a></section>`;
  }

  async function carregar() {
    feedback("cuidado-erro", "");
    if (!token) {
      feedback("cuidado-erro", "Abra o link que você recebeu da sua UBS. Em caso de urgência, ligue 192.", "error");
      return;
    }
    let ep;
    try { ep = await api("/api/paciente/episodio"); }
    catch (error) { feedback("cuidado-erro", error.message, "error"); return; }
    if (ep.ligar_192) alerta192(ALERTA_192, true);
    sala = ep.sala_video || null;
    $("cuidado-video").hidden = !sala;
    if (!sala) sairVideo();
    const temOrientacao = ep.estado === "orientacao_disponivel" && ep.orientacao;
    $("cuidado-estado").hidden = temOrientacao;
    $("cuidado-orientacao").hidden = !temOrientacao;
    $("cuidado-checkin").hidden = !temOrientacao;
    $("cuidado-duvidas").hidden = !temOrientacao;
    if (temOrientacao) {
      // Texto aprovado pelo médico, exatamente como foi enviado. Quebras de linha preservadas, nada interpretado como HTML.
      $("orientacao-texto").innerHTML = ep.orientacao.texto.split("\n").filter(l => l.trim())
        .map(l => /:\s*$/.test(l) && !/^\s*[-•]/.test(l)
          ? `<h3>${esc(l.trim().replace(/:\s*$/, ""))}</h3>`  // título de seção do rascunho ("Retorno:")
          : `<p>${esc(l.replace(/^\s*[-•]\s*/, ""))}</p>`).join("");
      const quando = new Date(ep.orientacao.quando);
      $("orientacao-quando").textContent = `Aprovado pela equipe em ${quando.toLocaleDateString("pt-BR")}, às ${quando.toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" })}.`;
      $("ouvir-orientacao").onclick = () => speak(ep.orientacao.texto);
      const prox = ep.proximo_checkin ? new Date(ep.proximo_checkin) : null;
      $("checkin-proximo").hidden = !prox;
      if (prox) $("checkin-proximo").textContent = `A equipe combinou de saber como você está em ${prox.toLocaleDateString("pt-BR")}, às ${prox.toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" })}. Pode responder antes, se quiser.`;
      if (ep.checkins.length) feedback("checkin-status", "Sua última resposta já chegou à equipe. Você pode responder de novo se mudar.");
    } else {
      const prox = ep.proximo_checkin ? new Date(ep.proximo_checkin) : null;
      $("estado-texto").textContent = ep.mensagem_paciente + (prox ? ` A equipe combinou de saber como você está em ${prox.toLocaleDateString("pt-BR")}.` : "");
    }
    $(sala ? "video-titulo" : temOrientacao ? "orientacao-titulo" : "estado-titulo").focus();
  }

  // Consulta por vídeo: a sala vem do servidor (aberta pelo médico). Sem conta, sem aplicativo, sem gravação.
  let sala = null;
  function sairVideo() {
    window.AcolheJitsi?.fechar({ silencioso: true, restaurarFoco: false });
    $("video-palco").replaceChildren();
    $("video-entrar").hidden = false; $("video-sair").hidden = true;
  }
  $("video-entrar").onclick = async () => {
    if (!sala) return;
    if (!window.AcolheJitsi) { feedback("video-status", "A consulta por vídeo não abriu. A equipe vai ligar para você.", "error"); return; }
    $("video-entrar").disabled = true;
    feedback("video-status", "Entrando…");
    const r = await window.AcolheJitsi.abrir($("video-palco"), {
      sala, nomeExibicao: "Paciente", tituloIframe: "Consulta por vídeo com a equipe da UBS", altura: "70vh",
      onEvento: tipo => { if (tipo === "saiu") { sairVideo(); feedback("video-status", "Você saiu da consulta. Pode entrar de novo pelo botão."); } }
    });
    $("video-entrar").disabled = false;
    if (r.ok) { $("video-entrar").hidden = true; $("video-sair").hidden = false; feedback("video-status", ""); }
    else feedback("video-status", "A consulta por vídeo não abriu. A equipe vai ligar para você.", "error");
  };
  $("video-sair").onclick = () => { sairVideo(); feedback("video-status", "Você saiu da consulta. Pode entrar de novo pelo botão."); $("video-entrar").focus(); };
  window.addEventListener("pagehide", () => window.AcolheJitsi?.fechar({ silencioso: true, restaurarFoco: false }));

  document.querySelectorAll("[data-checkin]").forEach(b => b.addEventListener("click", async () => {
    const botoes = document.querySelectorAll("[data-checkin]");
    botoes.forEach(x => { x.disabled = true; x.setAttribute("aria-pressed", String(x === b)); });
    feedback("checkin-status", "Enviando…");
    try {
      const r = await api("/api/paciente/checkin", { resposta: b.dataset.checkin });
      feedback("checkin-status", r.mensagem, "success");
      if (b.dataset.checkin === "piorou" || r.ligar_192) alerta192(r.alerta_192, r.ligar_192);
      speak(r.mensagem);
    } catch (error) { feedback("checkin-status", error.message, "error"); }
    finally { botoes.forEach(x => { x.disabled = false; }); }
  }));
  // ---------- Tirar dúvidas: a IA explica SÓ o texto aprovado; fora dele, manda perguntar à equipe ----------
  const duvidas = [];
  let perguntando = false;
  function renderDuvidas() {
    $("duvidas-log").innerHTML = duvidas.map((m, i) => `<div class="chat-msg ${m.papel === "pessoa" ? "chat-pessoa" : "chat-assistente"}"><p class="chat-quem">${m.papel === "pessoa" ? "Você" : "Assistente da UBS"}</p><p>${esc(m.texto)}</p>${m.trecho ? `<p class="small chat-fonte">Está nas suas orientações: “${esc(m.trecho)}”</p>` : ""}${m.papel === "assistente" ? `<button type="button" class="text-button chat-ouvir" data-ouvir="${i}">Ouvir</button>` : ""}</div>`).join("")
      + (perguntando ? '<p class="chat-digitando">O assistente está escrevendo…</p>' : "");
    $("duvidas-log").scrollTop = $("duvidas-log").scrollHeight || 0;
  }
  async function perguntar(texto) {
    texto = String(texto || "").trim();
    if (!texto || perguntando) return;
    const historico = duvidas.slice(-6).map(({ papel, texto: t }) => ({ papel, texto: t }));
    duvidas.push({ papel: "pessoa", texto });
    $("duvidas-texto").value = "";
    perguntando = true; $("duvidas-enviar").disabled = true; renderDuvidas(); feedback("duvidas-status", "");
    try {
      const r = await api("/api/paciente/duvida", { pergunta: texto, historico });
      duvidas.push({ papel: "assistente", texto: r.resposta, trecho: r.trecho });
      if (r.alarme) alerta192(ALERTA_192, true);
      speak(r.resposta);
    } catch (error) { feedback("duvidas-status", error.message, "error"); }
    finally { perguntando = false; $("duvidas-enviar").disabled = false; renderDuvidas(); }
  }
  $("duvidas-form").addEventListener("submit", event => { event.preventDefault(); perguntar($("duvidas-texto").value); });
  $("duvidas-texto").addEventListener("keydown", event => {
    if (event.key === "Enter" && !event.shiftKey) { event.preventDefault(); perguntar($("duvidas-texto").value); }
  });
  $("duvidas-sugestoes").addEventListener("click", event => { const b = event.target.closest("[data-duvida]"); if (b) perguntar(b.dataset.duvida); });
  $("duvidas-log").addEventListener("click", event => { const b = event.target.closest("[data-ouvir]"); if (b) speak(duvidas[Number(b.dataset.ouvir)]?.texto); });

  $("cuidado-atualizar").onclick = carregar;
  await carregar();
};
