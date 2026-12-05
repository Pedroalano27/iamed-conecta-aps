// Lembretes do check-in na tela "Meu cuidado": aviso no celular (Web Push) e lembrete na agenda (.ics).
// Independente de cuidado.js: lê o token do atendimento salvo neste aparelho e fala direto com a API.
(function () {
  const $ = (id) => document.getElementById(id);
  const bloco = $("lembretes-bloco");
  if (!bloco) return;
  // Primeira abertura pelo link: o token ainda está no # (ignora âncoras como #conteudo ou hash malformado).
  const TOKEN_RX = /^[\w-]{16,120}$/;
  let doLink = "";
  try {
    const candidato = decodeURIComponent((location.hash || "").slice(1)).trim();
    if (TOKEN_RX.test(candidato)) doLink = candidato;
  } catch { doLink = ""; }
  const token = doLink
    || (() => { try { const salvo = localStorage.getItem("acolhe_episodio") || ""; return TOKEN_RX.test(salvo) ? salvo : ""; } catch { return ""; } })();
  if (!token) return;  // sem atendimento salvo neste aparelho: nada a lembrar

  const status = (texto, tipo = "") => { const n = $("lembretes-status"); n.textContent = texto; n.className = `feedback ${tipo}`; };
  async function chamar(caminho, corpo) {
    const r = await fetch(caminho, {
      method: corpo === undefined ? "GET" : "POST",
      headers: { "Content-Type": "application/json", "X-Episodio": token },
      body: corpo === undefined ? undefined : JSON.stringify(corpo),
    });
    const dados = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(typeof dados.detail === "string" ? dados.detail : "Não deu certo agora. Tente de novo.");
    return dados;
  }
  const b64 = (texto) => {
    const p = "=".repeat((4 - (texto.length % 4)) % 4);
    return Uint8Array.from(atob((texto + p).replace(/-/g, "+").replace(/_/g, "/")), (c) => c.charCodeAt(0));
  };
  const temPush = "serviceWorker" in navigator && "PushManager" in window && "Notification" in window && window.isSecureContext;

  function mostrar(estado) {
    $("lembrete-ligar").hidden = !temPush || estado.ativo;
    $("lembrete-desligar").hidden = !estado.ativo;
    $("lembrete-ativo").hidden = !estado.ativo;
    $("lembrete-sem-push").hidden = temPush;
  }

  // Agenda: arquivo .ics com alarme na hora do check-in. Sem o token: o link abre o atendimento salvo neste celular.
  function agenda(quando) {
    const d = new Date(quando);
    if (Number.isNaN(d.getTime())) return;
    const fmt = (x) => x.toISOString().replace(/[-:]/g, "").replace(/\.\d{3}/, "");
    const fim = new Date(d.getTime() + 15 * 60000);
    const url = new URL("cuidado.html", window.location.href).href;
    const ics = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//AcolheAPS//Lembrete//PT-BR", "BEGIN:VEVENT",
      `UID:checkin-${fmt(d)}@acolheaps`, `DTSTAMP:${fmt(new Date())}`, `DTSTART:${fmt(d)}`, `DTEND:${fmt(fim)}`,
      "SUMMARY:AcolheAPS: contar à UBS como você está",
      `DESCRIPTION:Abra o AcolheAPS e toque em Melhorei\\, Estou igual ou Piorei. Em urgência\\, ligue 192. ${url}`,
      `URL:${url}`, "BEGIN:VALARM", "ACTION:DISPLAY", "DESCRIPTION:AcolheAPS: como você está?", "TRIGGER:PT0M", "END:VALARM",
      "END:VEVENT", "END:VCALENDAR"].join("\r\n");
    const a = $("lembrete-agenda");
    a.href = URL.createObjectURL(new Blob([ics], { type: "text/calendar;charset=utf-8" }));
    a.download = "lembrete-acolheaps.ics";
    a.hidden = false;
    $("lembrete-quando").textContent = `Seu retorno com a equipe está marcado para ${d.toLocaleString("pt-BR", { weekday: "long", day: "numeric", month: "long", hour: "2-digit", minute: "2-digit" })}.`;
    $("lembrete-quando").hidden = false;
  }

  async function ligar() {
    const botao = $("lembrete-ligar");
    botao.disabled = true;
    status("Ligando os avisos… O celular vai perguntar se pode mostrar notificações: toque em Permitir.");
    try {
      const permissao = await Notification.requestPermission();
      if (permissao !== "granted") throw new Error("Os avisos não foram permitidos. Você ainda pode pôr o lembrete na agenda.");
      const reg = await navigator.serviceWorker.register("sw.js");
      await navigator.serviceWorker.ready;
      const { chave } = await chamar("/api/lembretes/chave");
      const insc = await reg.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: b64(chave) });
      mostrar(await chamar("/api/paciente/lembrete", insc.toJSON()));
      status("Pronto. No dia combinado, este celular avisa você.", "success");
    } catch (erro) {
      status(erro.message || "Este celular não aceitou os avisos. Use o lembrete na agenda.", "error");
    } finally { botao.disabled = false; }
  }

  async function desligar() {
    try {
      const reg = await navigator.serviceWorker?.getRegistration?.();
      const insc = await reg?.pushManager.getSubscription();
      if (insc) await insc.unsubscribe();
      mostrar(await chamar("/api/paciente/lembrete/desativar", {}));
      status("Avisos desligados neste atendimento.");
    } catch (erro) { status(erro.message, "error"); }
  }

  async function iniciar() {
    try {
      const [estado, ep] = await Promise.all([chamar("/api/paciente/lembrete"), chamar("/api/paciente/episodio")]);
      bloco.hidden = false;
      mostrar(estado);
      if (ep.proximo_checkin) agenda(ep.proximo_checkin);
    } catch { bloco.hidden = true; }  // link vencido: a tela principal já explica
  }

  $("lembrete-ligar").addEventListener("click", ligar);
  $("lembrete-desligar").addEventListener("click", desligar);
  iniciar();
})();
