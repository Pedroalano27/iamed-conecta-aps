/* AcolheAPS · comportamento do deck (offline) */
(function () {
  const impressao = /print-pdf/.test(location.search);
  const video = document.getElementById("video-demo");
  const demoSl = document.getElementById("demo-sl");
  let temVideo = false, videoIniciado = false;

  if (video && !impressao) {
    // Com o vídeo presente, os fragmentos do plano B deixam de existir (o próximo clique depois do play avança de slide).
    const planoB = (ativo) => {
      demoSl.querySelectorAll(ativo ? "[data-era-frag]" : ".planob .fragment").forEach((el) => {
        if (ativo) { el.classList.add("fragment"); el.removeAttribute("data-era-frag"); }
        else { el.classList.remove("fragment"); el.setAttribute("data-era-frag", "1"); }
      });
      if (window.Reveal && Reveal.isReady()) Reveal.sync();
    };
    video.addEventListener("loadeddata", () => { temVideo = true; demoSl.classList.add("tem-video"); planoB(false); });
    video.addEventListener("error", () => { temVideo = false; demoSl.classList.remove("tem-video"); planoB(true); });
    video.addEventListener("click", () => (video.paused ? video.play() : video.pause()));
  }

  const naDemo = () => Reveal.getCurrentSlide() && Reveal.getCurrentSlide().id === "demo";
  // Um clique no slide do vídeo dá play; o seguinte avança.
  function avancar() {
    if (naDemo() && temVideo && !videoIniciado) { videoIniciado = true; video.currentTime = 0; video.play(); demoSl.classList.add("tocando"); return; }
    Reveal.next();
  }
  function voltar() { Reveal.prev(); }

  // Contadores: anima de 0 até o valor quando o fragmento aparece.
  function contar(el) {
    const alvo = parseFloat(el.dataset.conta), dec = parseInt(el.dataset.dec || "0", 10);
    const txt = el.firstChild; if (!txt || txt.nodeType !== 3) return;
    const fmt = (v) => v.toLocaleString("pt-BR", { minimumFractionDigits: dec, maximumFractionDigits: dec });
    const t0 = performance.now(), dur = 1100;
    (function passo(t) {
      const p = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - p, 3);
      txt.nodeValue = fmt(alvo * e);
      if (p < 1) requestAnimationFrame(passo);
    })(t0);
  }

  // Numeração discreta: "01 / 11" nos slides principais e "Apoio · X" nos de arguição.
  (function numerar() {
    const principais = [...document.querySelectorAll(".reveal .slides > section:not(.stack)")].filter((s) => !s.querySelector("section"));
    const total = principais.length, pad = (n) => String(n).padStart(2, "0");
    principais.forEach((s, i) => {
      const sl = s.querySelector(".sl"); if (!sl) return;
      sl.insertAdjacentHTML("beforeend", `<div class="paginacao"><b>${pad(i + 1)}</b> / ${pad(total)}</div>`);
    });
    document.querySelectorAll(".reveal section.apoio").forEach((s) => {
      const sl = s.querySelector(".sl"); if (!sl) return;
      const letra = (s.id.split("-")[1] || "").toUpperCase();
      sl.insertAdjacentHTML("beforeend", `<div class="paginacao">Apoio${letra ? " · <b>" + letra + "</b>" : " · índice"}</div>`);
    });
  })();


  // PIN da banca: a equipe digita no próprio slide 12; fica salvo só neste navegador.
  (function pinBanca() {
    const el = document.getElementById("pin-banca"); if (!el) return;
    localStorage.removeItem("acolheaps_pin_banca");
    ["keydown", "keyup", "keypress", "click"].forEach((t) => el.addEventListener(t, (e) => { e.stopPropagation(); if (t === "keydown" && e.key === "Enter") { e.preventDefault(); el.blur(); } }));
    el.addEventListener("focus", () => { if (el.textContent.trim() === "______") el.textContent = ""; });
    el.addEventListener("blur", () => { const v = el.textContent.trim(); if (v) localStorage.setItem("acolheaps_pin_banca", v); else el.textContent = "______"; });
  })();
  Reveal.initialize({
    width: 1920, height: 1080, margin: 0, minScale: 0.1, maxScale: 3,
    center: false, hash: true, controls: false, progress: true, slideNumber: false,
    transition: "fade", transitionSpeed: "default", backgroundTransition: "fade",
    pdfSeparateFragments: false, pdfMaxPagesPerSlide: 1,
    keyboard: { 69: () => { const s = document.getElementById("experimente"); if (s) { const ix = Reveal.getIndices(s); Reveal.slide(ix.h, ix.v); } }, 39: avancar, 34: avancar, 32: avancar, 78: avancar, 13: avancar, 37: voltar, 33: voltar, 80: voltar },
    plugins: [RevealNotes],
  });

  // Números que contam do zero até o valor final (só ao vivo; no PDF ficam no valor final).
  const SELETOR_NUM = ".num, .kpi .n, .custo .n, .ganho .n, .barreira .n, #hipertensao .n, .big, .tabela-erros td:not(:first-child)";
  function animarNumeros(raiz) {
    if (impressao) return;
    const alvos = raiz.matches && raiz.matches(SELETOR_NUM) ? [raiz] : [...raiz.querySelectorAll(SELETOR_NUM)];
    alvos.forEach((el) => {
      if (el.closest(".fragment:not(.visible)")) return;
      const nos = []; const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT); let n; while ((n = w.nextNode())) nos.push(n);
      nos.forEach((no) => {
        if (!no.__orig) no.__orig = no.nodeValue;
        const orig = no.__orig; const re = /\d+(?:\.\d{3})*(?:,\d+)?/g;
        if (!re.test(orig)) return;
        const t0 = performance.now(), dur = 1300;
        (function passo(t) {
          const p = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - p, 3);
          no.nodeValue = orig.replace(/\d+(?:\.\d{3})*(?:,\d+)?/g, (m) => {
            const dec = (m.split(",")[1] || "").length, v = parseFloat(m.replace(/\./g, "").replace(",", "."));
            return (v * e).toLocaleString("pt-BR", { minimumFractionDigits: dec, maximumFractionDigits: dec, useGrouping: /\./.test(m) });
          });
          if (p < 1) requestAnimationFrame(passo); else no.nodeValue = orig;
        })(t0);
      });
    });
  }
  Reveal.on("fragmentshown", (ev) => { ev.fragments.forEach(animarNumeros); });
  Reveal.on("ready", (ev) => animarNumeros(ev.currentSlide));
  Reveal.on("slidechanged", (ev) => {
    animarNumeros(ev.currentSlide);
    if (video && ev.previousSlide && ev.previousSlide.id === "demo") { video.pause(); videoIniciado = false; demoSl.classList.remove("tocando"); }
  });
  // Clique do mouse na área do slide também avança (exceto links e vídeo).
  document.addEventListener("click", (e) => {
    if (impressao || e.target.closest("a, video, button")) return;
    if (e.button === 0 && document.querySelector(".reveal").contains(e.target)) avancar();
  });
})();
