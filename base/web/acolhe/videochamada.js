/* AcolheAPS — Módulo WebRTC 1:1 para teleconsulta (médico no computador ↔ paciente no celular).
 * Sinalização HTTP pela própria API (/api/acolhe/{id}/sinal e /api/paciente/sinal), ICE via /api/video/config.
 * Sem bibliotecas externas, sem armazenamento em localStorage e sem dados pessoais na sinalização.
 */
(() => {
  "use strict";

  const POLL_PADRAO_MS = 1000;
  const RECONEXAO_ATRASO_MS = 5000;
  const MAX_ICE_POR_OFERTA = 40;
  const MAX_RENEGOCIACOES = 4;
  const COOLDOWN_RENEGOCIACAO_MS = 2000;

  const ICONES = {
    micOn: '<svg class="icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 3a3 3 0 0 1 3 3v6a3 3 0 0 1-6 0V6a3 3 0 0 1 3-3zm-6 9a6 6 0 0 0 12 0m-6 6v3m-4 0h8"/></svg>',
    micOff: '<svg class="icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M9 9v3a3 3 0 0 0 5.1 2.1M15 9V6a3 3 0 0 0-5.4-1.8M6 12a6 6 0 0 0 9.6 4.8M12 18v3m-4 0h8M4 4l16 16"/></svg>',
    camOn: '<svg class="icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M3 7h12v10H3zm12 4 6-4v10l-6-4"/></svg>',
    camOff: '<svg class="icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M3 7h6m6 2.5V7h-2m2 8v2H3V7m12 4 6-4v10l-4.5-3M4 4l16 16"/></svg>',
    hangup: '<svg class="icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 15c2.2-2.2 5-3.3 8-3.3s5.8 1.1 8 3.3l-2 2.2-3.2-1.4v-1.8a11 11 0 0 0-5.6 0v1.8L6 17.2z"/></svg>',
    retry: '<svg class="icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M20 11a8 8 0 1 0 2 5.3M20 4v7h-7"/></svg>',
    sound: '<svg class="icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M3 9h4l5-4v14l-5-4H3zm12-1a6 6 0 0 1 0 8m3-11a10 10 0 0 1 0 14"/></svg>'
  };

  let sessaoAtiva = null;
  let seqAbertura = 0;

  function suportado() {
    return Boolean(
      typeof window !== "undefined"
      && typeof window.RTCPeerConnection === "function"
      && navigator.mediaDevices
      && typeof navigator.mediaDevices.getUserMedia === "function"
    );
  }

  function contextoSeguro() {
    return typeof window === "undefined" || window.isSecureContext !== false;
  }

  function resolverContainer(container) {
    if (container && container.nodeType === 1) return container;
    if (typeof container === "string" && container.trim()) {
      return document.querySelector(container.trim());
    }
    return null;
  }

  function restaurarFocoSeguro(el) {
    if (
      el
      && el !== document.body
      && el !== document.documentElement
      && el.isConnected
      && !el.disabled
      && typeof el.focus === "function"
    ) {
      el.focus({ preventScroll: true });
    }
  }

  function chamarSeguro(fn, ...args) {
    if (typeof fn !== "function") return;
    try { fn(...args); } catch { /* Callback do chamador não interrompe a chamada. */ }
  }

  function rotasSinal(papel, casoId) {
    if (papel === "medico") {
      const base = `/api/acolhe/${encodeURIComponent(casoId)}/sinal`;
      return { enviar: base, ler: base };
    }
    return { enviar: "/api/paciente/sinal", ler: "/api/paciente/sinal" };
  }

  function montarAjudaPermissao(container, opcoes, motivo, detalheTexto) {
    const ehPaciente = opcoes.papel === "paciente";
    const caixa = document.createElement("div");
    caixa.className = "vc-help-card";
    caixa.setAttribute("role", "alert");
    caixa.tabIndex = -1;

    const titulo = document.createElement("h3");
    titulo.textContent = motivo === "inseguro"
      ? (ehPaciente ? "Abra pelo link seguro (HTTPS)" : "Conexão segura (HTTPS) necessária")
      : motivo === "sem_suporte"
        ? (ehPaciente ? "Este navegador não abre a chamada de vídeo" : "Navegador sem suporte a chamada de vídeo direta")
        : motivo === "ocupado"
          ? "Câmera ou microfone em uso"
          : motivo === "permissao_negada"
            ? (ehPaciente ? "Câmera ou microfone bloqueados" : "Permissão de câmera ou microfone negada")
            : (ehPaciente ? "Não foi possível abrir a câmera e o microfone" : "Falha ao acessar câmera e microfone");

    const resumo = document.createElement("p");
    resumo.textContent = detalheTexto;
    caixa.append(titulo, resumo);

    if (motivo === "permissao_negada") {
      const passos = document.createElement("ol");
      passos.className = "vc-help-steps";
      const lista = ehPaciente
        ? [
          "Toque no ícone de cadeado ou configurações perto do endereço lá em cima da tela.",
          "Libere a Câmera e o Microfone para este site.",
          "Depois, toque no botão abaixo para tentar entrar de novo."
        ]
        : [
          "Clique no ícone de cadeado ou câmera na barra de endereço do navegador.",
          "Permita o uso da Câmera e do Microfone para este endereço.",
          "Recarregue ou clique em Tentar novamente abaixo."
        ];
      lista.forEach((txt) => {
        const li = document.createElement("li");
        li.textContent = txt;
        passos.append(li);
      });
      caixa.append(passos);
    } else if (motivo === "ocupado") {
      const dica = document.createElement("p");
      dica.className = "small";
      dica.textContent = ehPaciente
        ? "Feche outros aplicativos que estejam usando a câmera ou o microfone e tente de novo."
        : "Feche outra aba ou programa que esteja usando a câmera ou o microfone e tente novamente.";
      caixa.append(dica);
    }

    const acoes = document.createElement("div");
    acoes.className = "vc-help-actions";

    if (motivo !== "sem_suporte" && motivo !== "inseguro") {
      const btnTentar = document.createElement("button");
      btnTentar.type = "button";
      btnTentar.className = "vc-btn-retry";
      btnTentar.innerHTML = `${ICONES.retry}<span>Tentar de novo</span>`;
      btnTentar.onclick = () => {
        if (typeof opcoes.onTentarNovamente === "function") opcoes.onTentarNovamente();
        else abrir(container, opcoes);
      };
      acoes.append(btnTentar);
    }

    if (typeof opcoes.onAlternativaJitsi === "function") {
      const btnJitsi = document.createElement("button");
      btnJitsi.type = "button";
      btnJitsi.className = "secondary";
      btnJitsi.textContent = "Usar Jitsi";
      btnJitsi.onclick = () => opcoes.onAlternativaJitsi();
      acoes.append(btnJitsi);
    }

    if (acoes.children.length) caixa.append(acoes);

    const rodape = document.createElement("p");
    rodape.className = "small muted";
    rodape.textContent = ehPaciente
      ? "Se não conseguir liberar o vídeo, fale com a UBS para combinar o atendimento por telefone."
      : "Se o problema continuar, siga o contato por telefone com o paciente.";
    caixa.append(rodape);

    container.replaceChildren(caixa);
    caixa.focus?.({ preventScroll: true });
  }

  async function solicitarMidia(ehPaciente) {
    const audioOpts = { echoCancellation: true, noiseSuppression: true, autoGainControl: true };
    const videoOpts = { facingMode: "user", width: { ideal: 640 }, height: { ideal: 480 } };
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: audioOpts, video: videoOpts });
      return { ok: true, stream, soAudio: false };
    } catch (erro) {
      const nome = erro?.name || "";
      if (nome === "NotAllowedError" || nome === "PermissionDeniedError" || nome === "SecurityError") {
        return {
          ok: false,
          motivo: "permissao_negada",
          mensagem: ehPaciente
            ? "O celular bloqueou a câmera ou o microfone. Sem o microfone, o médico não consegue ouvir você."
            : "O navegador bloqueou o acesso à câmera ou ao microfone.",
          erro
        };
      }
      // Se não há câmera ou a câmera está ocupada/incompatível, tenta seguir só com áudio.
      if (["NotFoundError", "DevicesNotFoundError", "OverconstrainedError", "NotReadableError", "TrackStartError"].includes(nome)) {
        try {
          const streamAudio = await navigator.mediaDevices.getUserMedia({ audio: audioOpts, video: false });
          return { ok: true, stream: streamAudio, soAudio: true };
        } catch (erroAudio) {
          const nomeAudio = erroAudio?.name || "";
          if (nomeAudio === "NotAllowedError" || nomeAudio === "PermissionDeniedError") {
            return {
              ok: false,
              motivo: "permissao_negada",
              mensagem: ehPaciente
                ? "O celular bloqueou o microfone. Libere o microfone para conversar com o médico."
                : "O navegador bloqueou o acesso ao microfone.",
              erro: erroAudio
            };
          }
          if (nomeAudio === "NotReadableError" || nomeAudio === "TrackStartError") {
            return {
              ok: false,
              motivo: "ocupado",
              mensagem: ehPaciente
                ? "A câmera ou o microfone parecem estar sendo usados por outro aplicativo."
                : "A câmera ou o microfone estão ocupados por outro aplicativo ou aba.",
              erro: erroAudio
            };
          }
          return {
            ok: false,
            motivo: "dispositivo",
            mensagem: ehPaciente
              ? "Não encontramos microfone nem câmera disponíveis neste aparelho."
              : "Não foi possível encontrar câmera ou microfone disponíveis neste computador.",
            erro: erroAudio
          };
        }
      }
      return {
        ok: false,
        motivo: "dispositivo",
        mensagem: ehPaciente
          ? "Não foi possível ligar a câmera e o microfone agora. Tente de novo ou fale com a UBS por telefone."
          : "Não foi possível iniciar câmera e microfone. Tente novamente ou faça contato por telefone.",
        erro
      };
    }
  }

  function criarPalco(opcoes, soAudio) {
    const ehPaciente = opcoes.papel === "paciente";
    const outroNome = ehPaciente ? "médico(a)" : "paciente";

    const root = document.createElement("div");
    root.className = "vc-root";
    root.setAttribute("role", "region");
    root.setAttribute("aria-label", ehPaciente ? "Área da consulta por vídeo" : "Área da teleconsulta por vídeo");
    root.tabIndex = -1;
    root.dataset.papel = opcoes.papel;
    root.dataset.estado = "conectando";

    const topbar = document.createElement("div");
    topbar.className = "vc-topbar";

    const estadoEl = document.createElement("p");
    estadoEl.className = "vc-estado";
    estadoEl.setAttribute("role", "status");
    estadoEl.setAttribute("aria-live", "polite");
    estadoEl.textContent = "Conectando…";

    const badgeTranscricao = document.createElement("span");
    badgeTranscricao.className = "vc-transcricao-badge";
    badgeTranscricao.hidden = true;
    badgeTranscricao.innerHTML = '<span class="vc-dot" aria-hidden="true"></span><span>Transcrição ligada</span>';

    topbar.append(estadoEl, badgeTranscricao);

    const stage = document.createElement("div");
    stage.className = "vc-stage";

    const remoteVideo = document.createElement("video");
    remoteVideo.className = "vc-remote";
    remoteVideo.autoplay = true;
    remoteVideo.playsInline = true;
    remoteVideo.setAttribute("autoplay", "");
    remoteVideo.setAttribute("playsinline", "");
    remoteVideo.setAttribute("aria-label", ehPaciente ? "Vídeo do médico" : "Vídeo do paciente");

    const placeholder = document.createElement("div");
    placeholder.className = "vc-placeholder";
    const placeholderText = document.createElement("p");
    placeholderText.className = "vc-placeholder-text";
    placeholderText.textContent = `Aguardando o ${outroNome} entrar…`;
    placeholder.append(placeholderText);

    const localWrap = document.createElement("div");
    localWrap.className = "vc-local-wrap";
    if (soAudio) localWrap.className += " vc-local-audio-only";

    const localVideo = document.createElement("video");
    localVideo.className = "vc-local";
    localVideo.autoplay = true;
    localVideo.playsInline = true;
    localVideo.muted = true;
    localVideo.setAttribute("autoplay", "");
    localVideo.setAttribute("playsinline", "");
    localVideo.setAttribute("muted", "");
    localVideo.setAttribute("aria-label", "Seu vídeo");

    const localLabel = document.createElement("span");
    localLabel.className = "vc-local-label";
    localLabel.textContent = soAudio ? "Você (só áudio)" : "Você";

    localWrap.append(localVideo, localLabel);

    const unmuteBtn = document.createElement("button");
    unmuteBtn.type = "button";
    unmuteBtn.className = "vc-unmute-btn";
    unmuteBtn.hidden = true;
    unmuteBtn.innerHTML = `${ICONES.sound}<span>Tocar para ouvir o ${outroNome}</span>`;

    stage.append(remoteVideo, placeholder, localWrap, unmuteBtn);

    const controls = document.createElement("div");
    controls.className = "vc-controls";
    controls.setAttribute("role", "group");
    controls.setAttribute("aria-label", "Controles da consulta por vídeo");

    const btnMic = document.createElement("button");
    btnMic.type = "button";
    btnMic.className = "vc-btn vc-btn-mic";
    btnMic.setAttribute("aria-pressed", "true");
    btnMic.innerHTML = `${ICONES.micOn}<span>Microfone ligado</span>`;

    const btnCam = document.createElement("button");
    btnCam.type = "button";
    btnCam.className = "vc-btn vc-btn-cam";
    btnCam.setAttribute("aria-pressed", soAudio ? "false" : "true");
    btnCam.disabled = soAudio;
    btnCam.innerHTML = `${soAudio ? ICONES.camOff : ICONES.camOn}<span>${soAudio ? "Sem câmera" : "Câmera ligada"}</span>`;

    const btnHangup = document.createElement("button");
    btnHangup.type = "button";
    btnHangup.className = "vc-btn vc-btn-hangup";
    const rotuloHangup = opcoes.rotuloDesligar || (ehPaciente ? "Sair da consulta" : "Desligar chamada");
    btnHangup.innerHTML = `${ICONES.hangup}<span>${rotuloHangup}</span>`;

    controls.append(btnMic, btnCam, btnHangup);

    const auxActions = document.createElement("div");
    auxActions.className = "vc-aux-actions";
    auxActions.hidden = true;

    const btnReconnect = document.createElement("button");
    btnReconnect.type = "button";
    btnReconnect.className = "secondary vc-btn-reconnect";
    btnReconnect.innerHTML = `${ICONES.retry}<span>Tentar reconectar</span>`;
    auxActions.append(btnReconnect);

    root.append(topbar, stage, controls, auxActions);

    return {
      root,
      estadoEl,
      badgeTranscricao,
      remoteVideo,
      placeholder,
      placeholderText,
      localWrap,
      localVideo,
      localLabel,
      unmuteBtn,
      btnMic,
      btnCam,
      btnHangup,
      auxActions,
      btnReconnect
    };
  }

  function fechar(controle) {
    const opts = controle || {};
    seqAbertura += 1;
    if (!sessaoAtiva) return false;
    const atual = sessaoAtiva;
    sessaoAtiva = null;
    atual._encerrarInterno(opts);
    return true;
  }

  async function abrir(container, opcoesEntrada) {
    const opcoes = opcoesEntrada && typeof opcoesEntrada === "object" ? opcoesEntrada : {};
    const alvo = resolverContainer(container);
    if (!alvo) {
      const erro = new Error("Contêiner de vídeo não encontrado.");
      chamarSeguro(opcoes.onErro, { motivo: "container", mensagem: erro.message, erro });
      return { ok: false, motivo: "container", erro };
    }
    if (opcoes.papel !== "medico" && opcoes.papel !== "paciente") {
      const erro = new Error("Papel da chamada inválido.");
      chamarSeguro(opcoes.onErro, { motivo: "config", mensagem: erro.message, erro });
      return { ok: false, motivo: "config", erro };
    }
    if (typeof opcoes.api !== "function") {
      const erro = new Error("Função de API não informada para a videochamada.");
      chamarSeguro(opcoes.onErro, { motivo: "config", mensagem: erro.message, erro });
      return { ok: false, motivo: "config", erro };
    }

    const ehPaciente = opcoes.papel === "paciente";
    const outroNome = ehPaciente ? "médico(a)" : "paciente";
    const retornoFoco = opcoes.elementoRetornoFoco || (
      document.activeElement && document.activeElement !== document.body && document.activeElement !== document.documentElement
        ? document.activeElement
        : null
    );

    if (sessaoAtiva) {
      fechar({ silencioso: true, restaurarFoco: false, enviarBye: false });
    }

    const seq = ++seqAbertura;

    if (!contextoSeguro()) {
      const msg = ehPaciente
        ? "Para ligar a câmera e o microfone no celular, abra este link pelo endereço seguro (https://)."
        : "O navegador só libera câmera e microfone em endereço seguro (https:// ou localhost).";
      montarAjudaPermissao(alvo, opcoes, "inseguro", msg);
      chamarSeguro(opcoes.onErro, { motivo: "inseguro", mensagem: msg });
      return { ok: false, motivo: "inseguro", erro: new Error(msg) };
    }

    if (!suportado()) {
      const msg = ehPaciente
        ? "Este navegador não consegue abrir a chamada de vídeo. Tente abrir no Chrome ou Safari, ou fale com a UBS por telefone."
        : "Este navegador não suporta WebRTC. Use Chrome, Edge ou Firefox, ou tente o Jitsi como alternativa.";
      montarAjudaPermissao(alvo, opcoes, "sem_suporte", msg);
      chamarSeguro(opcoes.onErro, { motivo: "sem_suporte", mensagem: msg });
      return { ok: false, motivo: "sem_suporte", erro: new Error(msg) };
    }

    const preparando = document.createElement("p");
    preparando.className = "vc-estado";
    preparando.setAttribute("role", "status");
    preparando.setAttribute("aria-live", "polite");
    preparando.textContent = "Preparando a chamada…";
    alvo.replaceChildren(preparando);
    chamarSeguro(opcoes.onEstado, "conectando", "Preparando a chamada…");

    // 1. Configuração ICE (STUN + TURN opcional) vinda do servidor.
    let iceServers;
    try {
      const cfg = await opcoes.api("/api/video/config");
      iceServers = Array.isArray(cfg?.ice_servers) && cfg.ice_servers.length
        ? cfg.ice_servers
        : [{ urls: ["stun:stun.l.google.com:19302"] }];
    } catch (erro) {
      if (seq !== seqAbertura) return { ok: false, motivo: "cancelado", erro: new Error("Abertura cancelada.") };
      const msg = erro?.status === 404
        ? "A chamada de vídeo direta ainda não está disponível neste servidor."
        : (erro?.message || "Não foi possível preparar a chamada de vídeo agora.");
      montarAjudaPermissao(alvo, opcoes, "config", msg);
      chamarSeguro(opcoes.onErro, { motivo: erro?.status === 404 ? "rota_indisponivel" : "config", mensagem: msg, erro });
      return { ok: false, motivo: "config", erro };
    }

    if (seq !== seqAbertura) {
      return { ok: false, motivo: "cancelado", erro: new Error("Abertura cancelada.") };
    }

    // 2. Permissão de câmera e microfone (a tela já explicou antes de o navegador perguntar).
    preparando.textContent = ehPaciente
      ? "O celular vai pedir para usar a câmera e o microfone. Toque em Permitir…"
      : "Aguardando permissão de câmera e microfone no navegador…";
    chamarSeguro(opcoes.onEstado, "permissoes", preparando.textContent);

    const midia = await solicitarMidia(ehPaciente);
    if (seq !== seqAbertura) {
      midia.stream?.getTracks?.().forEach((t) => t.stop());
      return { ok: false, motivo: "cancelado", erro: new Error("Abertura cancelada.") };
    }
    if (!midia.ok) {
      montarAjudaPermissao(alvo, opcoes, midia.motivo, midia.mensagem);
      chamarSeguro(opcoes.onErro, { motivo: midia.motivo, mensagem: midia.mensagem, erro: midia.erro });
      return { ok: false, motivo: midia.motivo, mensagem: midia.mensagem, erro: midia.erro || new Error(midia.mensagem) };
    }

    const localStream = midia.stream;
    const soAudio = midia.soAudio;
    const ui = criarPalco(opcoes, soAudio);
    alvo.replaceChildren(ui.root);

    try {
      ui.localVideo.srcObject = localStream;
      ui.localVideo.play?.().catch?.(() => { /* Autoplay local mudo */ });
    } catch { /* Ambiente DOM mínimo */ }
    chamarSeguro(opcoes.onStreamLocal, localStream);

    const rotas = rotasSinal(opcoes.papel, opcoes.casoId);
    const pollMs = Number.isFinite(opcoes.intervaloPollingMs) && opcoes.intervaloPollingMs >= 250
      ? opcoes.intervaloPollingMs
      : POLL_PADRAO_MS;

    const aguardarAdmissao = Boolean(opcoes.aguardarAdmissao && opcoes.papel === "medico");
    let encerrada = false;
    let jaNotificouSaida = false;
    let conexaoIniciada = !aguardarAdmissao;
    let conexaoPromise = null;
    let pc = null;
    let remoteStream = null;
    let ultimoSeq = 0;
    let pollTimer = null;
    let reconexaoTimer = null;
    let emPoll = false;
    let falhasPollRede = 0;
    let estadoAtual = "conectando";
    let ofertaAtualId = null;
    let ofertaEnviadaN = 0;
    let contadorOferta = 0;
    let renegociacoes = 0;
    let ultimaRenegociacaoMs = 0;
    let iceEnviadosNestaOferta = 0;
    let icePendentes = [];
    let iceLocaisFila = [];
    let sdpLocalEnviado = false;
    let temRemotoConectado = false;
    let micLigado = localStream.getAudioTracks().some((t) => t.enabled !== false);
    let camLigada = !soAudio && localStream.getVideoTracks().some((t) => t.enabled !== false);

    function definirEstado(novoEstado, mensagem, mostrarReconectar = false) {
      const mudou = estadoAtual !== novoEstado
        || ui.estadoEl.textContent !== mensagem
        || ui.auxActions.hidden !== !mostrarReconectar
        || (!temRemotoConectado && ui.placeholderText.textContent !== mensagem);
      estadoAtual = novoEstado;
      ui.root.dataset.estado = novoEstado;
      ui.estadoEl.textContent = mensagem;
      ui.auxActions.hidden = !mostrarReconectar;
      if (!temRemotoConectado) {
        ui.placeholder.hidden = false;
        ui.placeholderText.textContent = mensagem;
      }
      if (mudou) chamarSeguro(opcoes.onEstado, novoEstado, mensagem);
    }

    function atualizarBotaoMic() {
      ui.btnMic.setAttribute("aria-pressed", String(micLigado));
      ui.btnMic.className = micLigado ? "vc-btn vc-btn-mic" : "vc-btn vc-btn-mic is-off";
      ui.btnMic.innerHTML = `${micLigado ? ICONES.micOn : ICONES.micOff}<span>${micLigado ? "Microfone ligado" : "Microfone desligado"}</span>`;
    }

    function atualizarBotaoCam() {
      if (soAudio) return;
      ui.btnCam.setAttribute("aria-pressed", String(camLigada));
      ui.btnCam.className = camLigada ? "vc-btn vc-btn-cam" : "vc-btn vc-btn-cam is-off";
      ui.btnCam.innerHTML = `${camLigada ? ICONES.camOn : ICONES.camOff}<span>${camLigada ? "Câmera ligada" : "Câmera desligada"}</span>`;
      ui.localLabel.textContent = camLigada ? "Você" : "Você (câmera desligada)";
    }

    async function enviarSinal(tipo, dados) {
      if (encerrada && tipo !== "bye") return null;
      try {
        return await opcoes.api(rotas.enviar, { tipo, dados: dados || {} });
      } catch (erro) {
        if (encerrada) return null;
        if (erro?.status === 409) {
          if (ehPaciente && /admitir/i.test(erro?.message || "")) {
            definirEstado("aguardando", "Aguardando o médico admitir você na consulta…", false);
            return null;
          }
          tratarSalaFechada();
          return null;
        }
        if (erro?.status === 429) {
          definirEstado(
            "erro",
            ehPaciente
              ? "A sala atingiu o limite de tentativas. Peça ao médico para abrir uma nova sala."
              : "Limite de sinais atingido nesta sala. Encerre e abra uma nova sala.",
            false
          );
          chamarSeguro(opcoes.onErro, { motivo: "limite_sinais", mensagem: ui.estadoEl.textContent, erro });
          return null;
        }
        if (tipo !== "ice" && tipo !== "bye") {
          definirEstado("reconectando", "A conexão oscilou. Tentando de novo…", true);
        }
        return null;
      }
    }

    function limparPeer() {
      clearTimeout(reconexaoTimer);
      reconexaoTimer = null;
      icePendentes = [];
      iceLocaisFila = [];
      sdpLocalEnviado = false;
      iceEnviadosNestaOferta = 0;
      if (pc) {
        try {
          pc.onicecandidate = null;
          pc.ontrack = null;
          pc.oniceconnectionstatechange = null;
          pc.onconnectionstatechange = null;
          pc.close();
        } catch { /* Já fechado */ }
        pc = null;
      }
    }

    async function enviarIceLocaisEnfileirados(peer, ofertaId) {
      if (encerrada || pc !== peer) return;
      sdpLocalEnviado = true;
      const fila = iceLocaisFila.splice(0, iceLocaisFila.length);
      for (const cand of fila) {
        if (encerrada || pc !== peer) return;
        await enviarSinal("ice", { candidate: cand, oferta_id: ofertaId });
      }
    }

    function anexarStreamRemoto(stream) {
      remoteStream = stream;
      try {
        if (ui.remoteVideo.srcObject !== stream) {
          ui.remoteVideo.srcObject = stream;
        }
        const p = ui.remoteVideo.play?.();
        if (p && typeof p.then === "function") {
          p.then(() => {
            if (!encerrada) ui.unmuteBtn.hidden = true;
          }).catch(() => {
            if (!encerrada) ui.unmuteBtn.hidden = false;
          });
        } else if (p && typeof p.catch === "function") {
          p.catch(() => {
            if (!encerrada) ui.unmuteBtn.hidden = false;
          });
        }
      } catch { /* Ambiente DOM mínimo */ }
      chamarSeguro(opcoes.onStreamRemoto, stream);
    }

    function adicionarTrackRemota(track) {
      if (!track || !remoteStream || typeof remoteStream.addTrack !== "function") return;
      const existentes = typeof remoteStream.getTracks === "function" ? remoteStream.getTracks() : [];
      for (const antiga of existentes) {
        if (antiga.readyState === "ended" && typeof remoteStream.removeTrack === "function") {
          try { remoteStream.removeTrack(antiga); } catch { /* já removida */ }
        }
      }
      const jaTem = (typeof remoteStream.getTracks === "function" ? remoteStream.getTracks() : [])
        .some((t) => t === track || (t.id && t.id === track.id));
      if (!jaTem) {
        try { remoteStream.addTrack(track); } catch { /* já anexada */ }
      }
    }

    async function drenarIcePendentes(peer) {
      if (!peer || !peer.remoteDescription || !icePendentes.length) return;
      const fila = icePendentes.splice(0, icePendentes.length);
      for (const cand of fila) {
        if (encerrada || pc !== peer) return;
        try {
          await peer.addIceCandidate(cand);
        } catch { /* Candidato obsoleto ou incompatível */ }
      }
    }

    function criarPeer(ofertaId) {
      limparPeer();
      ofertaAtualId = ofertaId || ofertaAtualId;
      const peer = new window.RTCPeerConnection({ iceServers });
      pc = peer;

      const novoRemoto = typeof window.MediaStream === "function" ? new window.MediaStream() : null;
      remoteStream = novoRemoto;

      localStream.getTracks().forEach((track) => {
        try { peer.addTrack(track, localStream); } catch { /* Ignora se já encerrado */ }
      });

      peer.onicecandidate = (event) => {
        if (encerrada || pc !== peer || !event?.candidate || !event.candidate.candidate) return;
        if (iceEnviadosNestaOferta >= MAX_ICE_POR_OFERTA) return;
        iceEnviadosNestaOferta += 1;
        const cand = typeof event.candidate.toJSON === "function"
          ? event.candidate.toJSON()
          : {
            candidate: event.candidate.candidate,
            sdpMid: event.candidate.sdpMid ?? null,
            sdpMLineIndex: event.candidate.sdpMLineIndex ?? null
          };
        if (!sdpLocalEnviado) {
          iceLocaisFila.push(cand);
          return;
        }
        enviarSinal("ice", { candidate: cand, oferta_id: ofertaAtualId });
      };

      peer.ontrack = (event) => {
        if (encerrada || pc !== peer) return;
        const stream = event?.streams?.[0];
        if (remoteStream && typeof remoteStream.addTrack === "function") {
          if (stream && typeof stream.getTracks === "function") {
            stream.getTracks().forEach(adicionarTrackRemota);
          }
          if (event?.track) adicionarTrackRemota(event.track);
          anexarStreamRemoto(remoteStream);
        } else if (stream) {
          anexarStreamRemoto(stream);
        }
        temRemotoConectado = true;
        ui.placeholder.hidden = true;
        definirEstado(
          "conectado",
          ehPaciente ? "Médico(a) entrou na consulta." : "Paciente entrou na consulta.",
          false
        );
      };

      const acompanharEstadoConexao = () => {
        if (encerrada || pc !== peer) return;
        const ice = peer.iceConnectionState;
        const conn = peer.connectionState;

        if (ice === "connected" || ice === "completed" || conn === "connected") {
          clearTimeout(reconexaoTimer);
          reconexaoTimer = null;
          renegociacoes = 0;
          temRemotoConectado = true;
          ui.placeholder.hidden = true;
          definirEstado(
            "conectado",
            ehPaciente ? "Médico(a) entrou na consulta." : "Paciente entrou na consulta.",
            false
          );
          return;
        }

        if (ice === "disconnected" || conn === "disconnected") {
          definirEstado("reconectando", "A conexão caiu. Tentando de novo…", true);
          if (!reconexaoTimer) {
            reconexaoTimer = setTimeout(() => {
              reconexaoTimer = null;
              if (encerrada || pc !== peer) return;
              if (opcoes.papel === "medico") {
                renegociarMedico("queda_ice");
              } else {
                definirEstado("reconectando", "A conexão caiu. Tentando de novo…", true);
              }
            }, RECONEXAO_ATRASO_MS);
          }
          return;
        }

        if (ice === "failed" || conn === "failed") {
          clearTimeout(reconexaoTimer);
          reconexaoTimer = null;
          definirEstado("reconectando", "A conexão caiu. Tentando de novo…", true);
          if (opcoes.papel === "medico") {
            renegociarMedico("falha_ice");
          }
        }
      };

      peer.oniceconnectionstatechange = acompanharEstadoConexao;
      peer.onconnectionstatechange = acompanharEstadoConexao;

      return peer;
    }

    async function enviarOfertaMedico(motivo) {
      if (encerrada || opcoes.papel !== "medico") return;
      contadorOferta += 1;
      const novaOfertaId = `o${contadorOferta}-${Date.now().toString(36)}`;
      const peer = criarPeer(novaOfertaId);
      if (motivo === "inicial") {
        definirEstado(
          "aguardando",
          soAudio
            ? "Conectado sem câmera (só áudio). Aguardando o paciente entrar…"
            : "Sala aberta. Aguardando o paciente entrar…",
          false
        );
      } else if (motivo === "admissao") {
        definirEstado("aguardando", "Conectando com o paciente…", false);
      } else if (motivo === "paciente_saiu") {
        definirEstado("aguardando", "O paciente saiu da chamada. Aguardando voltar…", false);
      } else {
        definirEstado("reconectando", "Reconectando com o paciente…", true);
      }
      try {
        const offer = await peer.createOffer();
        if (encerrada || pc !== peer) return;
        await peer.setLocalDescription(offer);
        if (encerrada || pc !== peer) return;
        const publicado = await enviarSinal("offer", { type: offer.type, sdp: offer.sdp, oferta_id: novaOfertaId });
        if (publicado) {
          if (typeof publicado.n === "number") {
            ofertaEnviadaN = publicado.n;
            if ((motivo === "inicial" || motivo === "admissao") && publicado.n > ultimoSeq) {
              // Ignora sinais históricos (como bye antigo) publicados antes desta nova oferta na mesma sala.
              ultimoSeq = publicado.n;
            }
          }
          await enviarIceLocaisEnfileirados(peer, novaOfertaId);
        }
      } catch (erro) {
        if (!encerrada) {
          definirEstado("erro", "Não foi possível iniciar a conexão de vídeo. Tente reconectar.", true);
          chamarSeguro(opcoes.onErro, { motivo: "offer", mensagem: ui.estadoEl.textContent, erro });
        }
      }
    }

    async function renegociarMedico(motivo) {
      if (encerrada || opcoes.papel !== "medico") return;
      const agora = Date.now();
      if (agora - ultimaRenegociacaoMs < COOLDOWN_RENEGOCIACAO_MS) return;
      if (renegociacoes >= MAX_RENEGOCIACOES) {
        definirEstado(
          "reconectando",
          "A conexão não voltou sozinha. Toque em Tentar reconectar ou encerre e abra a sala de novo.",
          true
        );
        return;
      }
      renegociacoes += 1;
      ultimaRenegociacaoMs = agora;
      await enviarOfertaMedico(motivo);
    }

    async function processarOfertaPaciente(sinal) {
      if (encerrada || opcoes.papel !== "paciente") return;
      const dados = sinal.dados || {};
      if (!dados.sdp) return;
      const ofertaId = dados.oferta_id || `s-${sinal.n}`;
      if (pc && ofertaAtualId === ofertaId && pc.remoteDescription) return;
      const peer = criarPeer(ofertaId);
      definirEstado("conectando", "Conectando com o médico…", false);
      try {
        await peer.setRemoteDescription({ type: dados.type || "offer", sdp: dados.sdp });
        if (encerrada || pc !== peer) return;
        await drenarIcePendentes(peer);
        const answer = await peer.createAnswer();
        if (encerrada || pc !== peer) return;
        await peer.setLocalDescription(answer);
        if (encerrada || pc !== peer) return;
        const publicado = await enviarSinal("answer", { type: answer.type, sdp: answer.sdp, oferta_id: ofertaId });
        if (publicado) await enviarIceLocaisEnfileirados(peer, ofertaId);
      } catch (erro) {
        if (!encerrada) {
          definirEstado("reconectando", "Não foi possível completar a conexão. Tentando de novo…", true);
          chamarSeguro(opcoes.onErro, { motivo: "answer", mensagem: ui.estadoEl.textContent, erro });
        }
      }
    }

    async function processarRespostaMedico(sinal) {
      if (encerrada || opcoes.papel !== "medico") return;
      const dados = sinal.dados || {};
      if (!dados.sdp) return;
      if (dados.oferta_id && ofertaAtualId && dados.oferta_id !== ofertaAtualId) return;
      // Se o médico já tinha aplicado uma resposta nesta oferta (ex.: paciente recarregou o celular), gera oferta nova.
      if (!pc || pc.signalingState === "stable") {
        renegociacoes = 0;
        await renegociarMedico("reentrada_paciente");
        return;
      }
      try {
        await pc.setRemoteDescription({ type: dados.type || "answer", sdp: dados.sdp });
        await drenarIcePendentes(pc);
      } catch {
        await renegociarMedico("erro_answer");
      }
    }

    async function processarIce(sinal) {
      if (encerrada) return;
      const dados = sinal.dados || {};
      const cand = dados.candidate || (dados.sdpMid !== undefined ? dados : null);
      if (!cand) return;
      if (dados.oferta_id && ofertaAtualId && dados.oferta_id !== ofertaAtualId) return;
      if (!pc || !pc.remoteDescription) {
        icePendentes.push(cand);
        return;
      }
      try {
        await pc.addIceCandidate(cand);
      } catch { /* Candidato tardio ignorado */ }
    }

    async function processarBye(sinal) {
      if (encerrada) return;
      if (opcoes.papel === "medico" && typeof sinal.n === "number" && sinal.n < ofertaEnviadaN) return;
      const motivo = sinal.dados?.motivo || "";
      if (opcoes.papel === "medico") {
        temRemotoConectado = false;
        ui.placeholder.hidden = false;
        ui.unmuteBtn.hidden = true;
        try { ui.remoteVideo.srcObject = null; } catch { /* DOM mínimo */ }
        if (motivo === "reconectar") {
          renegociacoes = 0;
          ultimaRenegociacaoMs = 0;
          await enviarOfertaMedico("pedido_paciente");
        } else {
          renegociacoes = 0;
          await enviarOfertaMedico("paciente_saiu");
        }
      } else {
        // Médico encerrou ou saiu da chamada.
        temRemotoConectado = false;
        ui.placeholder.hidden = false;
        ui.unmuteBtn.hidden = true;
        try { ui.remoteVideo.srcObject = null; } catch { /* DOM mínimo */ }
        if (motivo === "encerrar" || motivo === "sala_encerrada" || motivo === "consulta_encerrada") {
          definirEstado("encerrado", "O médico encerrou a consulta por vídeo.", false);
          fechar({ origem: "remoto", enviarBye: false, silencioso: false, restaurarFoco: false });
        } else {
          definirEstado("aguardando", "O médico saiu momentaneamente. Aguardando voltar…", true);
        }
      }
    }

    function tratarSalaFechada() {
      if (encerrada) return;
      definirEstado(
        "encerrado",
        ehPaciente
          ? "A consulta por vídeo foi encerrada pelo médico."
          : "A sala de vídeo foi encerrada.",
        false
      );
      if (sessaoAtiva === controle) sessaoAtiva = null;
      controle._encerrarInterno({ origem: "sala_fechada", enviarBye: false, silencioso: false, restaurarFoco: false });
    }

    async function processarLoteSinais(sinais) {
      if (!Array.isArray(sinais) || !sinais.length) return;
      // Para paciente: se chegarem várias offers no lote inicial, processa a última oferta e os ICE dela.
      let ultimaOfertaIdx = -1;
      let ultimaOfertaId = null;
      if (opcoes.papel === "paciente") {
        for (let i = sinais.length - 1; i >= 0; i -= 1) {
          if (sinais[i].tipo === "offer") {
            ultimaOfertaIdx = i;
            ultimaOfertaId = sinais[i].dados?.oferta_id || null;
            break;
          }
        }
      }
      if (opcoes.papel === "paciente" && ultimaOfertaIdx !== -1) {
        await processarOfertaPaciente(sinais[ultimaOfertaIdx]);
        for (let i = 0; i < sinais.length; i += 1) {
          if (encerrada || i === ultimaOfertaIdx) continue;
          const s = sinais[i];
          if (i < ultimaOfertaIdx) {
            if (s.tipo === "ice" && ultimaOfertaId && s.dados?.oferta_id === ultimaOfertaId) {
              await processarIce(s);
            }
            continue;
          }
          if (s.tipo === "ice") await processarIce(s);
          else if (s.tipo === "bye") await processarBye(s);
        }
        return;
      }
      for (let i = 0; i < sinais.length; i += 1) {
        if (encerrada) return;
        const s = sinais[i];
        if (s.tipo === "offer") await processarOfertaPaciente(s);
        else if (s.tipo === "answer") await processarRespostaMedico(s);
        else if (s.tipo === "ice") await processarIce(s);
        else if (s.tipo === "bye") await processarBye(s);
      }
    }

    async function pollSinais() {
      if (encerrada || emPoll) return;
      emPoll = true;
      try {
        const res = await opcoes.api(`${rotas.ler}?desde=${ultimoSeq}`);
        if (encerrada) return;
        const recuperouRede = falhasPollRede >= 3;
        falhasPollRede = 0;
        if (recuperouRede && estadoAtual === "reconectando") {
          definirEstado(
            temRemotoConectado ? "conectado" : "aguardando",
            temRemotoConectado
              ? (ehPaciente ? "Conexão restabelecida com o médico(a)." : "Conexão restabelecida com o paciente.")
              : `Conexão restabelecida. Aguardando o ${outroNome}…`,
            false
          );
        }
        if (typeof res?.ultimo === "number" && res.ultimo > ultimoSeq) {
          ultimoSeq = res.ultimo;
        }
        if (Array.isArray(res?.sinais) && res.sinais.length) {
          await processarLoteSinais(res.sinais);
        }
      } catch (erro) {
        if (encerrada) return;
        if (erro?.status === 409) {
          falhasPollRede = 0;
          if (ehPaciente && /admitir/i.test(erro?.message || "")) {
            definirEstado("aguardando", "Aguardando o médico admitir você na consulta…", false);
            return;
          }
          tratarSalaFechada();
          return;
        }
        if (erro?.status === 401 || erro?.status === 403 || erro?.status === 404) {
          definirEstado("erro", erro.message || "A sessão da chamada foi encerrada.", false);
          chamarSeguro(opcoes.onErro, { motivo: "autorizacao", mensagem: ui.estadoEl.textContent, erro });
          if (sessaoAtiva === controle) sessaoAtiva = null;
          controle._encerrarInterno({ origem: "erro", enviarBye: false, silencioso: false, restaurarFoco: false });
          return;
        }
        falhasPollRede += 1;
        if (falhasPollRede >= 3) {
          definirEstado("reconectando", "Sem conexão com o servidor. Tentando voltar…", true);
        }
      } finally {
        emPoll = false;
        if (!encerrada) {
          const esperaMs = falhasPollRede > 0 ? Math.min(pollMs * (falhasPollRede + 1), 4000) : pollMs;
          pollTimer = setTimeout(pollSinais, esperaMs);
        }
      }
    }

    ui.btnMic.onclick = () => {
      if (encerrada) return;
      micLigado = !micLigado;
      localStream.getAudioTracks().forEach((t) => { t.enabled = micLigado; });
      atualizarBotaoMic();
    };

    ui.btnCam.onclick = () => {
      if (encerrada || soAudio) return;
      camLigada = !camLigada;
      localStream.getVideoTracks().forEach((t) => { t.enabled = camLigada; });
      atualizarBotaoCam();
    };

    ui.btnHangup.onclick = () => {
      if (typeof opcoes.onDesligar === "function") {
        chamarSeguro(opcoes.onDesligar);
        return;
      }
      fechar({ origem: "local", enviarBye: true, restaurarFoco: true });
    };

    ui.unmuteBtn.onclick = () => {
      try {
        ui.remoteVideo.muted = false;
        const p = ui.remoteVideo.play?.();
        if (p && typeof p.then === "function") {
          p.then(() => { if (!encerrada) ui.unmuteBtn.hidden = true; })
            .catch(() => { if (!encerrada) ui.unmuteBtn.hidden = false; });
        } else {
          ui.unmuteBtn.hidden = true;
        }
      } catch {
        ui.unmuteBtn.hidden = true;
      }
    };

    function iniciarConexaoMedico(forcar = false) {
      if (encerrada || opcoes.papel !== "medico") return Promise.resolve();
      if (conexaoIniciada && !forcar) return conexaoPromise || Promise.resolve();
      const primeira = !conexaoIniciada;
      const motivo = aguardarAdmissao || !primeira ? "admissao" : "inicial";
      conexaoIniciada = true;
      renegociacoes = 0;
      ultimaRenegociacaoMs = 0;
      conexaoPromise = (async () => {
        await enviarOfertaMedico(motivo);
        if (!encerrada && !pollTimer && !emPoll) {
          pollSinais();
        }
      })();
      return conexaoPromise;
    }

    ui.btnReconnect.onclick = async () => {
      if (encerrada) return;
      renegociacoes = 0;
      ultimaRenegociacaoMs = 0;
      if (opcoes.papel === "medico") {
        if (!conexaoIniciada) {
          await iniciarConexaoMedico(false);
          return;
        }
        await enviarOfertaMedico("manual");
      } else {
        definirEstado("reconectando", "Pedindo nova conexão ao médico…", false);
        await enviarSinal("bye", { motivo: "reconectar" });
      }
    };

    const controle = {
      getStreamLocal: () => (encerrada ? null : localStream),
      getStreamRemoto: () => (encerrada ? null : remoteStream),
      getEstado: () => estadoAtual,
      conexaoIniciada: () => conexaoIniciada,
      iniciarConexao: (forcar = false) => iniciarConexaoMedico(forcar),
      alternarMicrofone: () => { ui.btnMic.click(); return micLigado; },
      alternarCamera: () => { ui.btnCam.click(); return camLigada; },
      definirTranscricaoLigada: (ativa) => {
        ui.badgeTranscricao.hidden = !ativa;
      },
      reiniciarConexao: () => ui.btnReconnect.onclick(),
      fechar: (opts) => {
        if (sessaoAtiva === controle) return fechar(opts);
        controle._encerrarInterno(opts || {});
        return true;
      },
      _encerrarInterno: (opts) => {
        if (encerrada) return;
        encerrada = true;
        clearTimeout(pollTimer);
        pollTimer = null;
        limparPeer();
        localStream.getTracks().forEach((t) => {
          try { t.stop(); } catch { /* Já parada */ }
        });
        try { ui.localVideo.srcObject = null; } catch { /* DOM mínimo */ }
        try { ui.remoteVideo.srcObject = null; } catch { /* DOM mínimo */ }

        if (opts.enviarBye !== false) {
          const motivoBye = opts.motivoBye || (opcoes.papel === "medico" && opts.origem === "encerrar" ? "encerrar" : "sair");
          opcoes.api(rotas.enviar, { tipo: "bye", dados: { motivo: motivoBye } }).catch?.(() => {});
        }

        if (alvo.isConnected) {
          if (opts.silencioso) {
            alvo.replaceChildren();
          } else {
            const p = document.createElement("p");
            p.className = "vc-estado";
            p.setAttribute("role", "status");
            p.setAttribute("aria-live", "polite");
            p.textContent = opts.origem === "sala_fechada" || opts.origem === "remoto" || opts.origem === "encerrar"
              ? (ehPaciente ? "A consulta por vídeo foi encerrada pelo médico." : "A consulta por vídeo foi encerrada.")
              : "Você saiu da chamada de vídeo.";
            alvo.replaceChildren(p);
          }
        }

        estadoAtual = "encerrado";
        if (!opts.silencioso && !jaNotificouSaida) {
          jaNotificouSaida = true;
          chamarSeguro(opcoes.onSaiu, { origem: opts.origem || "fechar" });
        }
        if (opts.restaurarFoco !== false) {
          restaurarFocoSeguro(retornoFoco);
        }
      }
    };

    sessaoAtiva = controle;

    if (opcoes.papel === "medico") {
      if (aguardarAdmissao) {
        definirEstado(
          "aguardando",
          soAudio
            ? "Sala aberta sem câmera (só áudio). Aguardando o paciente entrar na sala de espera…"
            : "Sala aberta. Aguardando o paciente entrar na sala de espera…",
          false
        );
      } else {
        await enviarOfertaMedico("inicial");
      }
    } else {
      definirEstado(
        "aguardando",
        soAudio
          ? "Microfone ligado (sem câmera). Aguardando o médico conectar…"
          : "Câmera e microfone ligados. Aguardando o médico conectar…",
        false
      );
    }

    if (!encerrada && conexaoIniciada) {
      pollSinais();
    }
    if (!encerrada) {
      ui.root.focus?.({ preventScroll: true });
    }

    return { ok: true, sessao: controle, soAudio };
  }

  window.AcolheVideo = {
    suportado,
    contextoSeguro,
    abrir,
    fechar,
    ativa: () => sessaoAtiva
  };
})();
