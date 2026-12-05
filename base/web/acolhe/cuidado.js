/* AcolheAPS — link do paciente (sem conta): ver a orientação aprovada e contar como está. Somente dados sintéticos. */
"use strict";

window.AcolheCare = async function ({ $, api, esc, feedback, EPISODIO_KEY = "acolhe_episodio", lembrarEpisodio = () => {} }) {
  const ALERTA_192 = "Se tiver dor no peito, falta de ar, boca torta, fraqueza de um lado ou desmaio, ligue 192 agora.";
  const CHECKIN_ROTULOS = { melhorou: "Melhorei", igual: "Estou igual", piorou: "Piorei" };
  const temVoz = Boolean(window.speechSynthesis && window.SpeechSynthesisUtterance);
  const TOKEN_RX = /^[\w-]{16,120}$/;
  const modoPrivado = new URLSearchParams(location.search || "").get("privado") === "1";
  // O token chega no fragmento (#), que não vai ao servidor nem aos logs. Ignora âncoras internas como #conteudo.
  let doLink = "";
  try {
    const candidato = decodeURIComponent((location.hash || "").slice(1)).trim();
    if (TOKEN_RX.test(candidato)) doLink = candidato;
  } catch { doLink = ""; }
  if (doLink) {
    history.replaceState?.(null, "", location.pathname + (location.search || ""));
  }
  // Um link aberto agora (por exemplo, o novo link do e-mail) vale mais que o link antigo guardado neste aparelho.
  let token = doLink;
  try { if (!token && !modoPrivado) token = localStorage.getItem(EPISODIO_KEY) || ""; } catch { /* sem armazenamento */ }
  if (token && !TOKEN_RX.test(token)) token = "";
  lembrarEpisodio(token);
  window.addEventListener("hashchange", () => {  // outro link colado na mesma aba: recarrega com o atendimento certo
    if (/^#[\w-]{16,120}$/.test(location.hash)) location.reload();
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

  const MSG_POS_CONSULTA = "A consulta por vídeo terminou. O médico está preparando as suas orientações. Quando ficarem prontas, elas aparecem sozinhas nesta tela — deixe a página aberta ou toque em Ver se já chegou.";
  const MSG_POS_CONSULTA_NOVA = "A consulta por vídeo terminou. O médico está preparando as novas orientações. Quando ficarem prontas, elas aparecem sozinhas nesta tela — deixe a página aberta.";
  let sala = null;
  let modoVideo = null;
  let salaPollTimer = null;
  let salvandoConcordancia = false;
  let abrindoVideo = false;
  let consulta = { concordancia_paciente: null, transcricao_ligada: false, sala_espera: "vazia" };
  let transcricaoAnterior = false;
  let naEspera = false;  // sala de espera: o paciente só conecta o vídeo depois que o médico admite
  let semSalaDeEspera = false;  // servidor antigo (404): entra direto, como antes
  let aguardandoPosConsulta = false;
  let orientacaoAssinatura = "";
  let assinaturaAntesPosConsulta = "";
  const assinaturaOrientacao = ep => (ep?.estado === "orientacao_disponivel" && ep?.orientacao)
    ? `${ep.orientacao.quando || ""}|${ep.orientacao.texto || ""}`
    : "";
  const msgPosConsultaAtual = () => (assinaturaAntesPosConsulta ? MSG_POS_CONSULTA_NOVA : MSG_POS_CONSULTA);
  const definirEmChamada = sim => { $("cuidado-video")?.setAttribute("data-em-chamada", sim ? "true" : "false"); };
  const liberadoParaVideo = () => semSalaDeEspera || consulta.sala_espera === "admitido";
  let carregando = false;
  let carregadoUmaVez = false;
  function pararPollSala() {
    clearTimeout(salaPollTimer);
    salaPollTimer = null;
  }
  function mostrarPosConsulta(texto, chegou = false, focar = false) {
    const box = $("cuidado-pos-consulta");
    const p = $("cuidado-pos-consulta-texto");
    if (!box || !p) return;
    if (!texto) {
      box.hidden = true;
      p.textContent = "";
      box.className = "vc-pos-consulta";
      return;
    }
    p.textContent = texto;
    box.className = `vc-pos-consulta${chegou ? " is-arrived" : ""}`;
    box.hidden = false;
    if (focar) box.focus?.({ preventScroll: true });
  }
  function atualizarBotaoEntrar() {
    const btn = $("video-entrar");
    const txt = $("video-entrar-texto");
    if (!btn) return;
    const emEspera = Boolean(sala && naEspera && !modoVideo && !abrindoVideo);
    if ($("video-espera-box")) $("video-espera-box").hidden = !emEspera;
    btn.disabled = abrindoVideo || emEspera;
    if (emEspera) btn.setAttribute("aria-busy", "true");
    else if (!abrindoVideo) btn.removeAttribute("aria-busy");
    if (txt) {
      txt.textContent = emEspera
        ? "Aguardando o médico chamar…"
        : consulta.sala_espera === "admitido"
          ? "Entrar na consulta agora"
          : "Entrar na consulta por vídeo";
    }
  }
  function atualizarConsultaUI(novaConsulta) {
    const conc = typeof novaConsulta?.concordancia_paciente === "boolean" ? novaConsulta.concordancia_paciente : null;
    const ligada = Boolean(sala && novaConsulta?.transcricao_ligada);
    const espera = sala ? (novaConsulta?.sala_espera || "vazia") : "vazia";
    consulta = { concordancia_paciente: conc, transcricao_ligada: ligada, sala_espera: espera };
    if (sala && espera === "na_espera" && !modoVideo) {
      naEspera = true;
    } else if (!sala) {
      naEspera = false;
    }
    if (naEspera && espera === "admitido" && !modoVideo && !abrindoVideo) {
      naEspera = false;
      feedback("video-status", "O médico chamou você. Abrindo a consulta…", "success");
      abrirVideoPaciente();
    }
    $("video-concordar-sim")?.setAttribute("aria-pressed", String(conc === true));
    $("video-concordar-nao")?.setAttribute("aria-pressed", String(conc === false));
    if ($("video-transcricao-badge")) $("video-transcricao-badge").hidden = !ligada;
    if (sala && ligada !== transcricaoAnterior) {
      const anuncio = $("video-transcricao-anuncio");
      if (anuncio) {
        anuncio.textContent = ligada
          ? "Transcrição ligada. A fala da consulta será passada para texto para o médico."
          : "Transcrição desligada.";
      }
    }
    transcricaoAnterior = ligada;
    // A opção alternativa (Jitsi) também respeita a sala de espera: só aparece depois que o médico admite.
    if ($("video-alt-jitsi")) $("video-alt-jitsi").hidden = !window.AcolheJitsi || !sala || !liberadoParaVideo();
    atualizarBotaoEntrar();
    window.AcolheVideo?.ativa?.()?.definirTranscricaoLigada?.(ligada);
  }
  function iniciarPollSala() {
    pararPollSala();
    if (!sala || !token) return;
    const agendar = () => {
      if (!sala || !token) return;
      const intervalo = naEspera ? 1500 : 3500;
      salaPollTimer = setTimeout(async () => {
        if (!sala || !token) return;
        try {
          const ep = await api("/api/paciente/episodio");
          const salaAnterior = sala;
          const salaNova = ep.sala_video || null;
          const tinhaSalaAntes = Boolean(salaAnterior);
          sala = salaNova;
          if (salaNova !== salaAnterior) {
            feedback("video-concordancia-status", "");
            if (salaNova) feedback("video-status", "");
          }
          atualizarConsultaUI(ep.consulta);
          const novaAss = assinaturaOrientacao(ep);
          if (tinhaSalaAntes && !salaNova) {
            pararPollSala();
            $("cuidado-video").hidden = true;
            sairVideo({ enviarBye: false });
            assinaturaAntesPosConsulta = orientacaoAssinatura;
            aguardandoPosConsulta = true;
            if (novaAss && novaAss !== assinaturaAntesPosConsulta) {
              await carregar(false);
            } else {
              mostrarPosConsulta(msgPosConsultaAtual(), false, true);
              esperarOrientacao();
            }
            return;
          }
          if (novaAss && ($("cuidado-orientacao").hidden || novaAss !== orientacaoAssinatura)) {
            await carregar(false);
          }
        } catch (error) {
          if (error?.status === 401 || error?.status === 404) {
            pararPollSala();
            return;
          }
        }
        if (sala && token) agendar();
      }, intervalo);
    };
    agendar();
  }
  // Depois da consulta, o médico revisa e aprova as orientações. A página confere sozinha por até 40 minutos
  // e mostra a versão aprovada no mesmo link, sem a pessoa precisar recarregar.
  let orientTimer = null;
  function esperarOrientacao() {
    clearTimeout(orientTimer);
    const limite = Date.now() + 40 * 60000;
    const passo = async () => {
      if (!token || Date.now() > limite) return;
      try {
        const ep = await api("/api/paciente/episodio");
        if (ep.sala_video) {
          // O médico reabriu a sala de vídeo para este caso: exibe a chamada de volta automaticamente.
          aguardandoPosConsulta = false;
          assinaturaAntesPosConsulta = "";
          await carregar(false);
          return;
        }
        const novaAss = assinaturaOrientacao(ep);
        if (novaAss && novaAss !== assinaturaAntesPosConsulta) {
          aguardandoPosConsulta = true;
          await carregar(false);
          return;
        }
      } catch (error) {
        if (error?.status === 401 || error?.status === 404) return;
      }
      orientTimer = setTimeout(passo, 8000);
    };
    orientTimer = setTimeout(passo, 8000);
  }
  async function carregar(manual = false) {
    if (carregando) return;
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
    const salaAnterior = sala;
    const tinhaSala = Boolean(salaAnterior);
    const assAnterior = orientacaoAssinatura;
    let ep;
    try { ep = await api("/api/paciente/episodio"); }
    catch (error) {
      carregando = false;
      $("cuidado-carregando").hidden = true;
      $("cuidado-atualizar").disabled = false;
      if (error?.status === 401) {
        try { if (localStorage.getItem(EPISODIO_KEY) === token) localStorage.removeItem(EPISODIO_KEY); } catch { /* sem armazenamento */ }
      }
      if (manual && carregadoUmaVez) {
        feedback("estado-status", error.message, "error");
      } else {
        feedback("cuidado-erro", error.message, "error");
        $("cuidado-tentar").hidden = error?.status === 401;
        $("cuidado-erro-acoes").hidden = false;
      }
      return;
    }
    if (doLink && !modoPrivado) {
      try { localStorage.setItem(EPISODIO_KEY, doLink); } catch { /* sem armazenamento */ }
    }
    carregando = false;
    carregadoUmaVez = true;
    $("cuidado-carregando").hidden = true;
    $("cuidado-atualizar").disabled = false;

    const checkinsLista = ep.checkins || [];
    const ultimoCheckin = checkinsLista.length ? checkinsLista[checkinsLista.length - 1] : "";
    if (ep.ligar_192) alerta192(ALERTA_192, true, false);
    else if (ultimoCheckin === "piorou") alerta192(ALERTA_192, false, false);
    else $("cuidado-alerta").replaceChildren();

    sala = ep.sala_video || null;
    if (sala !== salaAnterior) {
      feedback("video-concordancia-status", "");
      if (sala) feedback("video-status", "");
    }
    $("cuidado-video").hidden = !sala;
    atualizarConsultaUI(ep.consulta);
    if (!sala) {
      pararPollSala();
      sairVideo({ enviarBye: false });
    } else {
      aguardandoPosConsulta = false;
      assinaturaAntesPosConsulta = "";
      mostrarPosConsulta("");
      if ($("video-alt-jitsi")) $("video-alt-jitsi").hidden = !window.AcolheJitsi || !liberadoParaVideo();
      iniciarPollSala();
    }
    const novaAss = assinaturaOrientacao(ep);
    orientacaoAssinatura = novaAss;
    const temOrientacao = Boolean(novaAss);
    const chegouOrientacaoNova = Boolean(temOrientacao && novaAss !== assinaturaAntesPosConsulta);
    const mostrarEstadoUrgente = Boolean(temOrientacao && ep.em_revisao_urgente);
    $("cuidado-estado").hidden = temOrientacao && !mostrarEstadoUrgente;
    $("cuidado-orientacao").hidden = !temOrientacao;
    $("cuidado-checkin").hidden = !temOrientacao;
    $("cuidado-duvidas").hidden = !temOrientacao;
    renderLongitudinalPaciente(ep, temOrientacao);
    if (mostrarEstadoUrgente) {
      $("estado-titulo").textContent = "A equipe está revisando sua atualização";
      $("estado-texto").textContent = ep.mensagem_paciente;
    }
    if (temOrientacao) {
      if (!aguardandoPosConsulta || chegouOrientacaoNova) {
        clearTimeout(orientTimer);
        orientTimer = null;
        if (aguardandoPosConsulta && chegouOrientacaoNova) {
          aguardandoPosConsulta = false;
          assinaturaAntesPosConsulta = "";
          mostrarPosConsulta("As orientações da sua consulta chegaram logo abaixo.", true);
        }
      }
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
      $("estado-titulo").textContent = ep.estado === "concluido"
        ? "Seu atendimento foi concluído"
        : ep.estado === "revisado"
          ? "A equipe já conferiu seu caso"
          : "A equipe está conferindo";
      const proxData = formatarDataHora(ep.proximo_checkin, false);
      $("estado-texto").textContent = (ep.estado === "concluido"
        ? "A equipe da UBS registrou a conclusão do seu atendimento. Se precisar de nova avaliação ou piorar, procure a UBS ou comece um novo acolhimento."
        : ep.mensagem_paciente) + (proxData ? ` A equipe combinou de saber como você está em ${proxData}.` : "");
      if (manual) {
        const agora = new Date().toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" });
        feedback("estado-status", !tinhaSala && sala
          ? "A consulta por vídeo foi aberta acima."
          : ep.estado === "concluido"
            ? `Conferido às ${agora}. Atendimento concluído.`
            : `Conferido às ${agora}. Ainda não chegaram orientações novas.`);
      }
    }
    const chegouNovidade = Boolean(ep.ligar_192 || (temOrientacao && novaAss !== assAnterior) || (!tinhaSala && sala));
    if (!manual || chegouNovidade) {
      $(ep.ligar_192 ? "cuidado-192" : sala ? "video-titulo" : temOrientacao ? "orientacao-titulo" : "estado-titulo")?.focus();
    }
  }

  // Consulta por vídeo: WebRTC 1:1 pelo link (HTTPS), sem conta e sem app; Jitsi permanece como alternativa.
  function sairVideo(opts = {}) {
    modoVideo = null;
    definirEmChamada(false);
    window.AcolheVideo?.fechar?.({ silencioso: true, restaurarFoco: false, enviarBye: Boolean(opts.enviarBye), origem: opts.origem || "local" });
    window.AcolheJitsi?.fechar({ silencioso: true, restaurarFoco: false });
    $("video-palco").replaceChildren();
    $("video-entrar").hidden = false; $("video-sair").hidden = true;
    atualizarBotaoEntrar();
  }
  async function entrarJitsi() {
    if (!sala) return;
    if (!liberadoParaVideo()) { feedback("video-status", "Aguarde: o médico vai admitir você na consulta. Toque em Entrar na consulta por vídeo para ir à sala de espera."); return; }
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
    if (r.ok) { modoVideo = "jitsi"; definirEmChamada(true); $("video-entrar").hidden = true; $("video-sair").hidden = false; feedback("video-status", ""); }
    else feedback("video-status", "Não foi possível abrir o vídeo aqui. Se continuar sem funcionar, fale com a UBS para combinar o atendimento por telefone.", "error");
    atualizarBotaoEntrar();
  }
  async function abrirVideoPaciente() {
    if (!sala || abrindoVideo) return;
    if (!window.AcolheVideo) {
      if (window.AcolheJitsi) { await entrarJitsi(); return; }
      feedback("video-status", "A consulta por vídeo não abriu neste aparelho. Tente recarregar a página ou fale com a UBS.", "error");
      return;
    }
    abrindoVideo = true;
    atualizarBotaoEntrar();
    if ($("video-usar-jitsi")) $("video-usar-jitsi").disabled = true;
    feedback("video-status", "Abrindo a consulta por vídeo…");
    let r;
    try {
      r = await window.AcolheVideo.abrir($("video-palco"), {
        papel: "paciente",
        api,
        elementoRetornoFoco: $("video-entrar"),
        onTentarNovamente: () => abrirVideoPaciente(),
        onAlternativaJitsi: window.AcolheJitsi ? entrarJitsi : undefined,
        onEstado: (est, msg) => {
          // Quando o palco WebRTC está aberto, .vc-estado já anuncia o status no topo do vídeo sem duplicar #video-status.
          if (modoVideo !== "webrtc" && msg) feedback("video-status", msg);
          if (est === "conectado" && modoVideo === "webrtc") feedback("video-status", "");
        },
        onSaiu: ({ origem }) => {
          modoVideo = null;
          definirEmChamada(false);
          $("video-palco").replaceChildren();
          $("video-entrar").hidden = false;
          $("video-sair").hidden = true;
          if (origem === "sala_fechada" || origem === "remoto") {
            sala = null;
            pararPollSala();
            atualizarConsultaUI(null);
            feedback("video-concordancia-status", "");
            $("cuidado-video").hidden = true;
            assinaturaAntesPosConsulta = orientacaoAssinatura;
            aguardandoPosConsulta = true;
            mostrarPosConsulta(msgPosConsultaAtual(), false, true);
            esperarOrientacao();
          } else if (origem === "local") {
            atualizarBotaoEntrar();
            feedback("video-status", "Você saiu da consulta. Pode entrar de novo pelo botão acima.");
          } else if (origem === "erro") {
            pararPollSala();
            atualizarBotaoEntrar();
          } else {
            atualizarBotaoEntrar();
          }
        },
        onErro: ({ mensagem }) => {
          if (mensagem) feedback("video-status", mensagem, "error");
        }
      });
    } finally {
      abrindoVideo = false;
      if ($("video-usar-jitsi")) $("video-usar-jitsi").disabled = false;
    }
    if (r?.ok) {
      modoVideo = "webrtc";
      definirEmChamada(true);
      $("video-entrar").hidden = true;
      // No WebRTC o botão grande "Sair da consulta" já está nos controles do vídeo; evita botão duplicado.
      $("video-sair").hidden = true;
      feedback("video-status", "");
      r.sessao?.definirTranscricaoLigada?.(consulta.transcricao_ligada);
    } else if (r?.mensagem || r?.erro?.message) {
      // Mensagem amigável (ex.: microfone bloqueado) em vez do texto técnico do navegador ("Permission denied").
      feedback("video-status", r.mensagem || r.erro.message, "error");
    }
    atualizarBotaoEntrar();
  }
  $("video-entrar").onclick = async () => {
    if (!sala || abrindoVideo) return;
    if (naEspera) { feedback("video-status", "Você já está na sala de espera. O médico vai chamar você."); return; }
    $("video-entrar").disabled = true;
    try {
      const r = await api("/api/paciente/consulta/entrar", {});
      atualizarConsultaUI(r);
      if (r.sala_espera === "admitido") { await abrirVideoPaciente(); return; }
      naEspera = true;
      atualizarBotaoEntrar();
      feedback("video-status", "");
      $("video-espera-box")?.focus?.({ preventScroll: true });
      iniciarPollSala();
    } catch (error) {
      // Servidor antigo sem sala de espera: entra direto, como antes.
      if (error?.status === 404) { semSalaDeEspera = true; await abrirVideoPaciente(); return; }
      feedback("video-status", error.message, "error");
    } finally {
      atualizarBotaoEntrar();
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
        feedback("video-concordancia-status", "Você concordou. A transcrição está ligada. O áudio não é guardado.", "success");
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
  function renderLongitudinalPaciente(ep, temOrientacao) {
    if ($("cuidado-medicoes")) {
      $("cuidado-medicoes").hidden = !(temOrientacao || (ep.medicoes && ep.medicoes.length));
      const lista = $("medicao-lista");
      if (lista) {
        const meds = ep.medicoes || [];
        lista.innerHTML = meds.length
          ? `<ul class="reasons">${meds.slice(-5).reverse().map(m => `<li><strong>${esc(m.valor)} mmHg</strong> · ${esc(({ prioritario: "fora da faixa segura: a equipe foi avisada", atencao: "acima da meta: a equipe vai acompanhar", elevada: "um pouco acima da meta", normal: "dentro da faixa esperada" })[m.alerta] || "registrada")}</li>`).join("")}</ul>`
          : '<p class="muted">Nenhuma aferição registrada ainda.</p>';
      }
    }
    if ($("cuidado-plano")) {
      const plano = ep.plano_cuidado;
      $("cuidado-plano").hidden = !plano || !(plano.tarefas || []).length;
      const box = $("plano-tarefas-lista");
      const statusRotulo = { pendente: "Pendente", feito: "Feita", dificuldade: "Com dificuldade" };
      if (box && plano?.tarefas?.length) {
        box.innerHTML = plano.tarefas.map(t => `<div class="note"><p><strong>${esc(t.titulo)}</strong> <span class="small muted">(${esc(statusRotulo[t.status] || t.status)})</span></p><div class="fact-actions"><button type="button" class="secondary" data-plano-id="${esc(t.id)}" data-plano-acao="feito" aria-pressed="${String(t.status === "feito")}">Feito</button><button type="button" class="secondary" data-plano-id="${esc(t.id)}" data-plano-acao="dificuldade" aria-pressed="${String(t.status === "dificuldade")}">Tive dificuldade</button></div></div>`).join("");
        box.querySelectorAll?.("[data-plano-id]")?.forEach(btn => {
          btn.onclick = async () => {
            if (btn.disabled) return;
            const tid = btn.getAttribute("data-plano-id");
            const acao = btn.getAttribute("data-plano-acao");
            const botoesTarefa = Array.from(box.querySelectorAll(`[data-plano-id="${tid}"]`));
            botoesTarefa.forEach(x => { x.disabled = true; });
            try {
              const res = await api(`/api/paciente/plano/${encodeURIComponent(tid)}`, { status: acao, dificuldade: acao === "dificuldade" ? "Relatada pelo paciente no celular" : "" });
              feedback("plano-status", acao === "feito" ? "Tarefa marcada como feita." : "Dificuldade registrada: a equipe da UBS será avisada.", "success");
              renderLongitudinalPaciente({ ...ep, plano_cuidado: res.plano }, temOrientacao);
            } catch (err) {
              botoesTarefa.forEach(x => { x.disabled = false; });
              feedback("plano-status", err.message, "error");
            }
          };
        });
      }
    }
  }
  if ($("form-medicao")) {
    let enviandoMedicao = false;
    $("form-medicao").onsubmit = async ev => {
      ev.preventDefault();
      if (enviandoMedicao) return;
      const valor = ($("medicao-valor")?.value || "").trim();
      const obs = ($("medicao-obs")?.value || "").trim();
      if (!valor) { feedback("medicao-status", "Informe a pressão medida, por exemplo 130x80.", "error"); return; }
      const btnMed = $("medicao-enviar");
      enviandoMedicao = true;
      if (btnMed) btnMed.disabled = true;
      try {
        const res = await api("/api/paciente/medicoes", { tipo: "pa", valor, observacao: obs });
        if ($("medicao-valor")) $("medicao-valor").value = "";
        if ($("medicao-obs")) $("medicao-obs").value = "";
        const critica = res.medicao.alerta === "prioritario";
        feedback("medicao-status", critica
          ? `Aferição ${res.medicao.valor} mmHg registrada. Esse valor está fora da faixa segura: a equipe da UBS foi avisada e deve entrar em contato hoje. ${res.alerta_192 || ""}`
          : `Aferição ${res.medicao.valor} mmHg registrada.`, critica ? "error" : "success");
        await carregar(false);
      } catch (err) { feedback("medicao-status", err.message, "error"); }
      finally {
        enviandoMedicao = false;
        if (btnMed) btnMed.disabled = false;
      }
    };
  }
  if ($("video-concordar-sim")) $("video-concordar-sim").onclick = () => responderConcordanciaPaciente(true);
  if ($("video-concordar-nao")) $("video-concordar-nao").onclick = () => responderConcordanciaPaciente(false);
  window.addEventListener("pagehide", () => {
    pararPollSala();
    clearTimeout(orientTimer);
    orientTimer = null;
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
        pararPollSala();
        clearTimeout(orientTimer);
        orientTimer = null;
        aguardandoPosConsulta = false;
        assinaturaAntesPosConsulta = "";
        mostrarPosConsulta("");
        feedback("video-concordancia-status", "");
        atualizarConsultaUI(null);
        $("cuidado-video").hidden = true;
        sairVideo({ enviarBye: modoVideo === "webrtc" });
        alerta192(r.alerta_192, r.ligar_192, r.ligar_192);
      } else {
        $("cuidado-alerta").replaceChildren();
      }
      if ($("checkin-proximo")) $("checkin-proximo").hidden = true;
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
