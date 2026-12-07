// Exporta PNGs (1920×1080, todos os fragmentos visíveis) e o PDF de segurança.
// Usa o Playwright já instalado nos testes E2E do projeto e o Microsoft Edge do Windows.
// Uso: node exportar.mjs            (sem rede: bloqueia qualquer requisição externa)
import { createRequire } from "node:module";
import path from "node:path";
import fs from "node:fs";
import { fileURLToPath, pathToFileURL } from "node:url";

const raiz = path.dirname(fileURLToPath(import.meta.url));
const require = createRequire(path.join(raiz, "../../../base/web/acolhe/tests/e2e/package.json"));
const { chromium } = require("playwright");
const url = pathToFileURL(path.join(raiz, "index.html")).href;
const dirPng = path.join(raiz, "preview");
fs.rmSync(dirPng, { recursive: true, force: true });
fs.mkdirSync(dirPng, { recursive: true });

const br = await chromium.launch({ channel: "msedge" });
const ctx = await br.newContext({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
const externas = [];
await ctx.route("**/*", (r) => {
  const u = r.request().url();
  if (u.startsWith("file:") || u.startsWith("data:")) return r.continue();
  externas.push(u); return r.abort();
});
const p = await ctx.newPage();
const erros = [];
p.on("pageerror", (e) => erros.push(String(e)));
p.on("console", (m) => { if (m.type() === "error") erros.push(m.text()); });
await p.goto(url);
await p.waitForFunction(() => window.Reveal && Reveal.isReady());
await p.evaluate(() => document.fonts.ready);

const lista = await p.evaluate(() => Reveal.getSlides().map((s) => { const i = Reveal.getIndices(s); return { h: i.h, v: i.v || 0, id: s.id, frags: s.querySelectorAll(".fragment").length }; }));
let n = 0;
const jpgs = [];
const links = [];
for (const s of lista) {
  n++;
  await p.evaluate(({ h, v, frags }) => Reveal.slide(h, v, frags - 1), s);
  await p.waitForTimeout(1700);
  const nome = `${String(n).padStart(2, "0")}_${s.id || "slide"}.png`;
  if (s.id === "demo") {
    // Com vídeo: um quadro do meio do vídeo e a legenda do arquivo. Sem vídeo: grade do plano B.
    const info = await p.evaluate(async () => {
      const v = document.getElementById("video-demo"), sl = document.getElementById("demo-sl");
      if (!sl.classList.contains("tem-video")) { document.documentElement.classList.add("modo-grade"); return "sem vídeo"; }
      await new Promise((r) => { v.addEventListener("seeked", r, { once: true }); v.currentTime = Math.min(30, v.duration / 3); });
      const d = sl.querySelector(".play-dica"); if (d) { d.style.cssText = "left:auto; right:64px; bottom:110px; transform:none"; } if (d) d.lastChild.nodeValue = " Vídeo de demonstração · " + Math.round(v.duration) + " s · clique no vídeo para assistir no YouTube";
      return "vídeo com " + v.duration.toFixed(1) + " s";
    });
    console.log("Demonstração:", info);
    await p.waitForTimeout(600);
  }
  await p.screenshot({ path: path.join(dirPng, nome) });
  jpgs.push(await p.screenshot({ type: "jpeg", quality: 90 }));
  // Links clicáveis da página (o PDF é feito de imagens; os links são gravados por cima depois).
  links.push(await p.evaluate(() => {
    const sl = Reveal.getCurrentSlide(); const out = [];
    sl.querySelectorAll('a[href^="http"]').forEach((a) => { const r = a.getBoundingClientRect(); if (r.width > 2 && r.height > 2) out.push({ href: a.href, r: [r.left, r.top, r.right, r.bottom] }); });
    const v = sl.querySelector(".demo-video"), yt = sl.querySelector("a.yt-link");
    if (v && yt) { const r = v.getBoundingClientRect(); out.push({ href: yt.href, r: [r.left, r.top, r.right, r.bottom] }); }
    return out;
  }));
  if (s.id === "demo") await p.evaluate(() => document.documentElement.classList.remove("modo-grade"));
}
console.log("PNGs:", n);

// PDF: uma página por slide, a partir das capturas (idêntico à tela, sem depender do modo de impressão do Reveal).
const pdfPage = await ctx.newPage();
const corpo = jpgs.map((b) => `<img src="data:image/jpeg;base64,${b.toString("base64")}">`).join("");
await pdfPage.setContent(`<!DOCTYPE html><html><head><style>@page{size:1920px 1080px;margin:0}html,body{margin:0;padding:0}img{display:block;width:1920px;height:1080px;page-break-after:always;break-after:page}</style></head><body>${corpo}</body></html>`);
await pdfPage.waitForTimeout(500);
await pdfPage.pdf({ path: path.join(raiz, "AcolheAPS_pitch.pdf"), width: "1920px", height: "1080px", printBackground: true, preferCSSPageSize: true });
fs.writeFileSync(path.join(raiz, "preview", "_links_pdf.json"), JSON.stringify(links));
{ const { execFileSync } = await import("node:child_process");
  console.log(execFileSync("python", ["-I", path.join(raiz, "ferramentas", "links_pdf.py"), path.join(raiz, "AcolheAPS_pitch.pdf"), path.join(raiz, "preview", "_links_pdf.json")]).toString().trim()); }
console.log("PDF gerado");
console.log("Requisições externas bloqueadas:", externas.length ? externas : "nenhuma");
console.log("Erros no console:", erros.length ? erros : "nenhum");
await br.close();
