/* AcolheAPS — Módulo isolado de teleconsulta com Jitsi Meet hospedado localmente.
 * Sem dependências externas. Protótipo com dados sintéticos.
 *
 * API pública:
 *   window.AcolheJitsi = {
 *     disponivel(timeoutMs?),          // Promise<boolean>
 *     abrir(container, opcoes?),       // Promise<{ ok, sala, urlSala, fechar?, erro? }>
 *     fechar()                         // boolean
 *   }
 *
 * Opções aceitas em abrir(container, opcoes):
 *   - casoId / idCaso: identificador sintético do caso (nunca nome do paciente)
 *   - sala: sala "acolheaps-..." já gerada (opcional, para reentrada/2º participante)
 *   - nomeExibicao: rótulo do participante (ex.: "Médico(a)", "Paciente")
 *   - tituloIframe: atributo title acessível do iframe
 *   - altura: altura CSS do contêiner de vídeo (padrão "520px")
 *   - timeoutMs: tempo-limite de carregamento do external_api.js (padrão 8000 ms)
 *   - iniciarAudioMudo / iniciarVideoMudo: booleanos opcionais
 *   - onEvento(tipo, dados): callback único para "entrou" | "saiu" | "erro"
 *   - onEntrou / onSaiu / onErro ou eventos: { entrou, saiu, erro }
 */
(() => {
  "use strict";

  // http://localhost conta como contexto seguro: câmera e microfone funcionam sem aceitar certificado na demo.
  // Na rede local ou em produção, defina window.ACOLHE_JITSI_URL com o endereço https do servidor.
  const JITSI_URL_PADRAO = "http://localhost:8001";
  const TIMEOUT_PADRAO_MS = 8000;
  const BOTOES_MINIMOS = ["microphone", "camera", "hangup", "fullscreen"];
  const PERMISSOES_IFRAME = "camera; microphone; display-capture; autoplay";
  const MSG_INDISPONIVEL = "Sala de vídeo indisponível. Faça o contato por telefone.";

  let sessaoAtiva = null;
  let sequenciaAbertura = 0;
  let apiCarregadaUrl = null;
  let promessaApi = null;
  let promessaApiUrl = null;

  // Lê a URL do servidor Jitsi local (configurável via window.ACOLHE_JITSI_URL).
  function obterBaseUrl() {
    const bruto = typeof window.ACOLHE_JITSI_URL === "string" && window.ACOLHE_JITSI_URL.trim()
      ? window.ACOLHE_JITSI_URL.trim()
      : JITSI_URL_PADRAO;
    const limpa = bruto.replace(/\/+$/, "");
    let parsed;
    try {
      parsed = new URL(limpa);
    } catch {
      throw new Error("Endereço do servidor Jitsi inválido.");
    }
    if (parsed.protocol !== "https:" && parsed.protocol !== "http:") {
      throw new Error("Protocolo do servidor Jitsi não suportado.");
    }
    return { baseUrl: limpa, dominio: parsed.host };
  }

  // Gera sufixo criptograficamente aleatório em hexadecimal (sem Math.random).
  function gerarSufixoAleatorio(qtdBytes = 6) {
    if (!window.crypto || typeof window.crypto.getRandomValues !== "function") {
      throw new Error("API crypto.getRandomValues indisponível neste navegador.");
    }
    const bytes = new Uint8Array(qtdBytes);
    window.crypto.getRandomValues(bytes);
    return Array.from(bytes, (b) => b.toString(16).padStart(2, "0")).join("");
  }

  // Monta o nome da sala apenas com prefixo, id do caso e sufixo aleatório (nunca dados pessoais).
  function montarNomeSala(opcoes) {
    const salaExistente = typeof opcoes.sala === "string" ? opcoes.sala.trim() : "";
    if (/^acolheaps-[a-z0-9][a-z0-9_-]{1,63}$/i.test(salaExistente)) {
      return salaExistente.toLowerCase();
    }
    const bruto = String(opcoes.casoId ?? opcoes.idCaso ?? "sessao")
      .toLowerCase()
      .replace(/[^a-z0-9_-]+/g, "-")
      .replace(/-+/g, "-")
      .replace(/^-|-$/g, "")
      .slice(0, 24);
    const casoLimpo = bruto || "sessao";
    return `acolheaps-${casoLimpo}-${gerarSufixoAleatorio(6)}`;
  }

  function obterNomeExibicao(opcoes) {
    const valor = String(opcoes.nomeExibicao ?? opcoes.displayName ?? "Médico(a)").trim();
    return (valor || "Médico(a)").slice(0, 60);
  }

  function resolverContainer(container) {
    if (container && container.nodeType === 1) return container;
    if (typeof container === "string" && container.trim()) {
      return document.querySelector(container.trim());
    }
    return null;
  }

  function emitir(opcoes, tipo, dados) {
    if (!opcoes) return;
    const payload = Object.assign({ tipo }, dados || {});
    const callbacks = [
      typeof opcoes.onEvento === "function" ? () => opcoes.onEvento(tipo, payload) : null,
      opcoes.eventos && typeof opcoes.eventos[tipo] === "function" ? () => opcoes.eventos[tipo](payload) : null,
      tipo === "entrou" && typeof opcoes.onEntrou === "function" ? () => opcoes.onEntrou(payload) : null,
      tipo === "saiu" && typeof opcoes.onSaiu === "function" ? () => opcoes.onSaiu(payload) : null,
      tipo === "erro" && typeof opcoes.onErro === "function" ? () => opcoes.onErro(payload) : null
    ];
    for (const fn of callbacks) {
      if (!fn) continue;
      try { fn(); } catch { /* Callback do chamador não interrompe o ciclo da sala. */ }
    }
  }

  // Carrega external_api.js do próprio servidor Jitsi com tempo-limite.
  function carregarApiExterna(baseUrl, timeoutMs = TIMEOUT_PADRAO_MS) {
    if (typeof window.JitsiMeetExternalAPI === "function" && apiCarregadaUrl === baseUrl) {
      return Promise.resolve();
    }
    if (promessaApi && promessaApiUrl === baseUrl) {
      return promessaApi;
    }

    const limite = Number.isFinite(timeoutMs) && timeoutMs > 0 ? timeoutMs : TIMEOUT_PADRAO_MS;
    promessaApiUrl = baseUrl;
    promessaApi = new Promise((resolve, reject) => {
      const script = document.createElement("script");
      script.async = true;
      script.src = `${baseUrl}/external_api.js`;
      script.dataset.acolheJitsi = baseUrl;

      let finalizado = false;
      const timer = setTimeout(() => {
        if (finalizado) return;
        finalizado = true;
        script.remove();
        promessaApi = null;
        promessaApiUrl = null;
        reject(new Error(`Tempo limite excedido (${limite} ms) ao carregar external_api.js.`));
      }, limite);

      script.addEventListener("load", () => {
        if (finalizado) return;
        finalizado = true;
        clearTimeout(timer);
        if (typeof window.JitsiMeetExternalAPI === "function") {
          apiCarregadaUrl = baseUrl;
          promessaApi = null;
          promessaApiUrl = null;
          resolve();
        } else {
          script.remove();
          promessaApi = null;
          promessaApiUrl = null;
          reject(new Error("external_api.js carregou sem expor JitsiMeetExternalAPI."));
        }
      }, { once: true });

      script.addEventListener("error", () => {
        if (finalizado) return;
        finalizado = true;
        clearTimeout(timer);
        script.remove();
        promessaApi = null;
        promessaApiUrl = null;
        reject(new Error("Falha ao carregar external_api.js do servidor Jitsi local."));
      }, { once: true });

      (document.head || document.documentElement).appendChild(script);
    });

    return promessaApi;
  }

  // Verifica se o servidor Jitsi local responde e tem certificado aceito no navegador.
  async function disponivel(timeoutMs = 5000) {
    let baseUrl;
    try {
      ({ baseUrl } = obterBaseUrl());
    } catch {
      return false;
    }

    const limite = Number.isFinite(timeoutMs) && timeoutMs > 0 ? timeoutMs : 5000;

    if (typeof window.JitsiMeetExternalAPI !== "function" || apiCarregadaUrl !== baseUrl) {
      try {
        await carregarApiExterna(baseUrl, limite);
        return true;
      } catch {
        return false;
      }
    }

    // Se a API já está em memória, confirma que o servidor local continua acessível.
    if (typeof window.fetch !== "function") return true;
    const controller = typeof AbortController === "function" ? new AbortController() : null;
    const timer = controller ? setTimeout(() => controller.abort(), limite) : null;
    try {
      await fetch(`${baseUrl}/external_api.js`, {
        mode: "no-cors",
        cache: "no-store",
        signal: controller ? controller.signal : undefined
      });
      return true;
    } catch {
      return false;
    } finally {
      if (timer) clearTimeout(timer);
    }
  }

  function criarStatus(texto) {
    const p = document.createElement("p");
    p.className = "acolhe-jitsi-status";
    p.setAttribute("role", "status");
    p.setAttribute("aria-live", "polite");
    p.tabIndex = -1;
    p.style.margin = "0 0 0.5rem";
    p.style.padding = "0.5rem 0.75rem";
    p.style.background = "#e9f0f1";
    p.style.color = "#124957";
    p.style.borderLeft = "3px solid #124957";
    p.style.fontSize = "0.95rem";
    p.textContent = texto;
    return p;
  }

  // Fallback seguro quando o Jitsi local não responde ou o navegador bloqueia o vídeo embutido.
  function renderizarFallback(container, urlSala, ehPaciente = false) {
    const caixa = document.createElement("div");
    caixa.className = "acolhe-jitsi-fallback";
    caixa.setAttribute("role", "status");
    caixa.setAttribute("aria-live", "polite");
    caixa.tabIndex = -1;
    caixa.style.padding = "1rem";
    caixa.style.background = "#fae8ea";
    caixa.style.color = "#9c2033";
    caixa.style.borderLeft = "3px solid #9c2033";
    caixa.style.borderRadius = "4px";

    const titulo = document.createElement("p");
    titulo.style.margin = "0 0 0.5rem";
    titulo.style.fontWeight = "700";
    titulo.textContent = ehPaciente ? "A consulta por vídeo não abriu aqui." : MSG_INDISPONIVEL;

    const dica = document.createElement("p");
    dica.style.margin = "0 0 0.75rem";
    dica.style.color = "#202827";
    dica.textContent = ehPaciente
      ? "Toque no botão abaixo para tentar abrir em outra janela. Se não abrir, fale com a UBS para combinar o atendimento por telefone."
      : "Você também pode tentar abrir a sala em outra aba (em ambiente local, pode ser preciso aceitar o aviso de segurança do servidor).";

    const link = document.createElement("a");
    link.className = "button secondary";
    link.href = urlSala;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    link.style.display = "inline-flex";
    link.style.alignItems = "center";
    link.style.minHeight = "48px";
    link.style.padding = "0.4rem 0.75rem";
    link.style.fontWeight = "700";
    link.style.color = "#124957";
    link.style.background = "#ffffff";
    link.style.border = "1px solid #124957";
    link.style.borderRadius = "4px";
    link.textContent = ehPaciente ? "Abrir vídeo em outra janela" : "Abrir sala em outra aba";

    caixa.append(titulo, dica, link);
    container.replaceChildren(caixa);
    caixa.focus({ preventScroll: true });
  }

  function configurarIframe(iframe, tituloIframe) {
    if (!iframe) return;
    iframe.setAttribute("allow", PERMISSOES_IFRAME);
    iframe.setAttribute("allowfullscreen", "true");
    iframe.setAttribute("title", tituloIframe);
    iframe.style.width = "100%";
    iframe.style.height = "100%";
    iframe.style.border = "0";
    iframe.style.display = "block";
  }

  function restaurarFocoSeguro(elementoOrigem, elementoAlternativo) {
    const origemValida = elementoOrigem
      && elementoOrigem !== document.body
      && elementoOrigem !== document.documentElement
      && elementoOrigem.isConnected
      && !elementoOrigem.disabled
      && typeof elementoOrigem.focus === "function";
    if (origemValida) {
      elementoOrigem.focus({ preventScroll: true });
      return;
    }
    if (elementoAlternativo && elementoAlternativo.isConnected && typeof elementoAlternativo.focus === "function") {
      elementoAlternativo.focus({ preventScroll: true });
    }
  }

  // Fecha a sala ativa, libera câmera/microfone e devolve o foco de forma previsível.
  function fechar(controle) {
    const opts = controle || {};
    sequenciaAbertura += 1;

    if (!sessaoAtiva) return false;
    const atual = sessaoAtiva;
    sessaoAtiva = null;

    try {
      if (atual.api && typeof atual.api.dispose === "function") {
        atual.api.dispose();
      }
    } catch { /* Evita falha no descarte caso o iframe já tenha sido removido. */ }

    let statusFinal = null;
    if (atual.container && atual.container.isConnected) {
      if (opts.silencioso) {
        atual.container.replaceChildren();
      } else {
        statusFinal = criarStatus(atual.ehPaciente ? "A consulta por vídeo terminou." : "Sala de vídeo encerrada.");
        atual.container.replaceChildren(statusFinal);
      }
    }

    if (!opts.silencioso && !atual.jaSaiu) {
      atual.jaSaiu = true;
      emitir(atual.opcoes, "saiu", {
        sala: atual.sala,
        urlSala: atual.urlSala,
        origem: opts.origem || "fechar"
      });
    }

    if (opts.restaurarFoco !== false) {
      restaurarFocoSeguro(atual.elementoOrigem, statusFinal);
    }

    return true;
  }

  // Abre e embute uma sala do Jitsi local dentro do contêiner informado.
  async function abrir(container, opcoesEntrada) {
    const opcoes = opcoesEntrada && typeof opcoesEntrada === "object" ? opcoesEntrada : {};
    const alvo = resolverContainer(container);
    if (!alvo) {
      const erro = new Error("Contêiner de vídeo não encontrado.");
      emitir(opcoes, "erro", { motivo: "container", mensagem: erro.message });
      return { ok: false, sala: null, urlSala: null, erro };
    }

    const retornoExplicito = opcoes.elementoRetornoFoco instanceof HTMLElement ? opcoes.elementoRetornoFoco : null;
    const focoAtual = document.activeElement instanceof HTMLElement
      && document.activeElement !== document.body
      && document.activeElement !== document.documentElement
      ? document.activeElement
      : null;
    const elementoOrigem = retornoExplicito || focoAtual;
    if (sessaoAtiva) {
      fechar({ silencioso: true, restaurarFoco: false });
    }

    const seq = ++sequenciaAbertura;
    const nomeExibicao = obterNomeExibicao(opcoes);
    const ehPaciente = opcoes.contexto === "paciente"
      || document.body?.dataset?.page === "cuidado"
      || nomeExibicao.toLowerCase() === "paciente";
    let baseUrl;
    let dominio;
    let sala;
    try {
      ({ baseUrl, dominio } = obterBaseUrl());
      sala = montarNomeSala(opcoes);
    } catch (erro) {
      const urlFallback = `${JITSI_URL_PADRAO}/acolheaps-sessao`;
      renderizarFallback(alvo, urlFallback, ehPaciente);
      emitir(opcoes, "erro", { motivo: "configuracao", mensagem: MSG_INDISPONIVEL, detalhe: erro.message });
      return { ok: false, sala: null, urlSala: urlFallback, erro };
    }

    const urlSala = `${baseUrl}/${encodeURIComponent(sala)}`;
    const tituloIframe = String(opcoes.tituloIframe || "Sala de vídeo da teleconsulta — AcolheAPS");
    const altura = typeof opcoes.altura === "number"
      ? `${opcoes.altura}px`
      : (typeof opcoes.altura === "string" && opcoes.altura.trim() ? opcoes.altura.trim() : "520px");
    const timeoutMs = Number.isFinite(opcoes.timeoutMs) ? opcoes.timeoutMs : TIMEOUT_PADRAO_MS;

    const statusCarregando = criarStatus(ehPaciente ? "Entrando na consulta por vídeo…" : "Conectando à sala de vídeo…");
    alvo.replaceChildren(statusCarregando);

    try {
      await carregarApiExterna(baseUrl, timeoutMs);
    } catch (erro) {
      if (seq !== sequenciaAbertura) {
        return { ok: false, sala, urlSala, erro: new Error("Abertura cancelada.") };
      }
      renderizarFallback(alvo, urlSala, ehPaciente);
      emitir(opcoes, "erro", {
        motivo: "indisponivel",
        mensagem: MSG_INDISPONIVEL,
        sala,
        urlSala,
        detalhe: erro.message
      });
      return { ok: false, sala, urlSala, erro };
    }

    // Se fechar() ou outro abrir() aconteceu enquanto o script carregava, cancela sem vazar iframe.
    if (seq !== sequenciaAbertura) {
      return { ok: false, sala, urlSala, erro: new Error("Abertura cancelada.") };
    }

    const wrapper = document.createElement("div");
    wrapper.className = "acolhe-jitsi-wrapper";

    const status = criarStatus(ehPaciente ? "Abrindo a consulta por vídeo…" : "Carregando sala de vídeo…");
    const palco = document.createElement("div");
    palco.className = "acolhe-jitsi-palco";
    palco.style.width = "100%";
    palco.style.maxWidth = "100%";
    palco.style.height = altura;
    palco.style.minHeight = "300px";
    palco.style.background = "#1a2221";
    palco.style.borderRadius = "4px";
    palco.style.overflow = "hidden";

    wrapper.append(status, palco);
    alvo.replaceChildren(wrapper);

    const sessao = {
      api: null,
      container: alvo,
      opcoes,
      sala,
      urlSala,
      elementoOrigem,
      ehPaciente,
      jaSaiu: false
    };

    const notificarSaida = (origem) => {
      if (sessao.jaSaiu) return;
      sessao.jaSaiu = true;
      status.textContent = ehPaciente ? "Você saiu da consulta por vídeo." : "Você saiu da sala de vídeo.";
      emitir(opcoes, "saiu", { sala, urlSala, origem });
    };

    const configOverwrite = {
          defaultLanguage: "ptBR",
          disableDeepLinking: true,
          prejoinConfig: { enabled: false },
          prejoinPageEnabled: false,
          startWithAudioMuted: Boolean(opcoes.iniciarAudioMudo),
          startWithVideoMuted: Boolean(opcoes.iniciarVideoMudo),
          toolbarButtons: BOTOES_MINIMOS,
          disableInviteFunctions: true,
          disableThirdPartyRequests: true,
          gravatar: { disabled: true },
          analytics: { disabled: true },
          recordingService: { enabled: false, sharingEnabled: false, hideStorageWarning: true },
          localRecording: { disable: true, notifyAllParticipants: false },
          liveStreaming: { enabled: false },
          enableWelcomePage: false,
          enableClosePage: false,
          enableCalendarIntegration: false,
          enableInsecureRoomNameWarning: false,
          p2p: { enabled: false, stunServers: [] }
    };
    const interfaceConfigOverwrite = {
          TOOLBAR_BUTTONS: BOTOES_MINIMOS,
          SHOW_JITSI_WATERMARK: false,
          SHOW_WATERMARK_FOR_GUESTS: false,
          SHOW_BRAND_WATERMARK: false,
          SHOW_POWERED_BY: false,
          MOBILE_APP_PROMO: false
    };

    // A External API sempre monta o iframe em https://. Na demo em http://localhost (contexto seguro,
    // sem certificado), o iframe é montado direto com os mesmos parâmetros no fragmento da URL.
    // Perde-se só o aviso de "entrou/saiu"; os botões da própria página abrem e fecham a sala.
    if (baseUrl.startsWith("http:")) {
      const hash = [
        ...Object.entries(configOverwrite).map(([k, v]) => `config.${k}=${encodeURIComponent(JSON.stringify(v))}`),
        ...Object.entries(interfaceConfigOverwrite).map(([k, v]) => `interfaceConfig.${k}=${encodeURIComponent(JSON.stringify(v))}`),
        `userInfo.displayName=${encodeURIComponent(JSON.stringify(nomeExibicao))}`
      ].join("&");
      const iframe = document.createElement("iframe");
      iframe.src = `${urlSala}?lang=ptBR#${hash}`;
      configurarIframe(iframe, tituloIframe);
      iframe.addEventListener("load", () => {
        if (sessaoAtiva !== sessao) return;
        status.textContent = ehPaciente
          ? "Consulta por vídeo aberta. Use os botões na tela para microfone, câmera ou sair."
          : "Sala de vídeo aberta. Use os controles na tela ou a tecla Tab para navegar.";
        iframe.focus({ preventScroll: true });
      }, { once: true });
      sessao.api = { dispose: () => iframe.remove() };
      sessaoAtiva = sessao;
      palco.append(iframe);
      return { ok: true, sala, urlSala, fechar: () => fechar() };
    }

    try {
      const api = new window.JitsiMeetExternalAPI(dominio, {
        roomName: sala,
        parentNode: palco,
        width: "100%",
        height: "100%",
        lang: "ptBR",
        userInfo: {
          displayName: nomeExibicao
        },
        configOverwrite,
        interfaceConfigOverwrite,
        onload: () => {
          const iframeCarregado = typeof api.getIFrame === "function" ? api.getIFrame() : palco.querySelector("iframe");
          configurarIframe(iframeCarregado, tituloIframe);
          if (sessaoAtiva === sessao) {
            status.textContent = ehPaciente
              ? "Consulta por vídeo aberta. Use os botões na tela para microfone, câmera ou sair."
              : "Sala de vídeo aberta. Use os controles na tela ou a tecla Tab para navegar.";
            if (iframeCarregado && typeof iframeCarregado.focus === "function") {
              iframeCarregado.focus({ preventScroll: true });
            } else {
              status.focus({ preventScroll: true });
            }
          }
        }
      });

      sessao.api = api;
      sessaoAtiva = sessao;

      const iframeInicial = typeof api.getIFrame === "function" ? api.getIFrame() : palco.querySelector("iframe");
      configurarIframe(iframeInicial, tituloIframe);

      api.addEventListener("videoConferenceJoined", (participante) => {
        if (sessaoAtiva !== sessao) return;
        status.textContent = ehPaciente ? "Você entrou na consulta por vídeo." : `Conectado à sala de vídeo como ${nomeExibicao}.`;
        emitir(opcoes, "entrou", { sala, urlSala, nomeExibicao, participante });
      });

      api.addEventListener("videoConferenceLeft", () => {
        notificarSaida("desligar");
      });

      api.addEventListener("readyToClose", () => {
        notificarSaida("encerrado");
        if (sessaoAtiva === sessao) {
          fechar({ origem: "encerrado" });
        }
      });

      api.addEventListener("cameraError", (detalhe) => {
        if (sessaoAtiva !== sessao) return;
        status.textContent = ehPaciente
          ? "Não conseguimos ligar a câmera. Libere a câmera no celular ou siga sem vídeo."
          : "Não foi possível acessar a câmera. Verifique a permissão no navegador.";
        emitir(opcoes, "erro", { motivo: "camera", mensagem: status.textContent, sala, urlSala, detalhe });
      });

      api.addEventListener("micError", (detalhe) => {
        if (sessaoAtiva !== sessao) return;
        status.textContent = ehPaciente
          ? "Não conseguimos ligar o microfone. Libere o microfone no celular ou fale com a UBS por telefone."
          : "Não foi possível acessar o microfone. Verifique a permissão no navegador ou siga por telefone.";
        emitir(opcoes, "erro", { motivo: "microfone", mensagem: status.textContent, sala, urlSala, detalhe });
      });

      api.addEventListener("errorOccurred", (evento) => {
        if (sessaoAtiva !== sessao) return;
        const mensagem = ehPaciente
          ? "O vídeo parou de funcionar. Se continuar assim, fale com a UBS para combinar o atendimento por telefone."
          : "Ocorreu um erro na sala de vídeo. Se o problema continuar, faça o contato por telefone.";
        status.textContent = mensagem;
        emitir(opcoes, "erro", { motivo: "jitsi", mensagem, sala, urlSala, detalhe: evento });
      });

      return { ok: true, sala, urlSala, fechar: () => fechar() };
    } catch (erro) {
      sessaoAtiva = null;
      renderizarFallback(alvo, urlSala, ehPaciente);
      emitir(opcoes, "erro", {
        motivo: "inicializacao",
        mensagem: MSG_INDISPONIVEL,
        sala,
        urlSala,
        detalhe: erro.message
      });
      return { ok: false, sala, urlSala, erro };
    }
  }

  window.AcolheJitsi = {
    disponivel,
    abrir,
    fechar
  };
})();
