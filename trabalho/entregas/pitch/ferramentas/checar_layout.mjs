// Checa, nos 11 slides principais, elementos que saem da tela ou encostam na numeração/marca do canto.
import { createRequire } from "node:module";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
const raiz = path.join(path.dirname(fileURLToPath(import.meta.url)), "..");
const require = createRequire(path.join(raiz, "../../../base/web/acolhe/tests/e2e/package.json"));
const { chromium } = require("playwright");
const br = await chromium.launch({ channel: "msedge" });
const ctx = await br.newContext({ viewport: { width: 1920, height: 1080 } });
await ctx.route("**/*", (r) => (r.request().url().startsWith("file:") ? r.continue() : r.abort()));
const p = await ctx.newPage();
await p.goto(pathToFileURL(path.join(raiz, "index.html")).href);
await p.waitForFunction(() => window.Reveal && Reveal.isReady());
await p.evaluate(() => document.fonts.ready);
for (let h = 0; h < 11; h++) {
  await p.evaluate((h) => { Reveal.slide(h, 0, 99); }, h);
  await p.waitForTimeout(1200);
  const r = await p.evaluate(() => {
    const sl = Reveal.getCurrentSlide();
    const k = sl.getBoundingClientRect(); const esc = k.width / 1920;
    const rel = (e) => { const b = e.getBoundingClientRect(); return { x: (b.left - k.left) / esc, y: (b.top - k.top) / esc, r: (b.right - k.left) / esc, b: (b.bottom - k.top) / esc }; };
    const zonas = [...sl.querySelectorAll(".paginacao, .marca-canto")].filter((e) => getComputedStyle(e).display !== "none").map(rel);
    const out = [];
    for (const e of sl.querySelectorAll(".sl *")) {
      if (e.closest(".paginacao, .marca-canto, aside, .planob, .carrossel") || !e.getClientRects().length) continue;
      if (e.children.length && !["P","H2","H3","SPAN","B","DIV"].includes(e.tagName)) continue;
      const t = (e.textContent || "").trim().slice(0, 40); const b = rel(e);
      if (b.r - b.x < 2) continue;
      if (b.r > 1921 || b.b > 1081 || b.x < -1) out.push("FORA " + e.tagName + " " + t + " " + JSON.stringify(b));
      for (const z of zonas) if (b.x < z.r + 8 && b.r > z.x - 8 && b.y < z.b + 6 && b.b > z.y - 6 && !e.contains(document.querySelector(".paginacao"))) out.push("CANTO " + e.tagName + "." + e.className + " " + t);
    }
    return [sl.id, [...new Set(out)].slice(0, 8)];
  });
  console.log(r[0], r[1].length ? r[1].join("\n   ") : "ok");
}
await br.close();
