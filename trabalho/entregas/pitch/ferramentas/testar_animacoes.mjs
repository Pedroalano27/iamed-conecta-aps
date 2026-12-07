// Navega pelo deck ao vivo e confere: sem erros, números voltam ao valor final, tecla E vai ao slide 12.
import { createRequire } from "node:module";
import path from "node:path"; import { fileURLToPath, pathToFileURL } from "node:url";
const raiz = path.resolve(path.dirname(fileURLToPath(import.meta.url)), ".."); const { chromium } = createRequire(path.join(raiz, "../../../base/web/acolhe/tests/e2e/package.json"))("playwright");
const b = await chromium.launch({ channel: "msedge" }); const pg = await b.newPage({ viewport: { width: 1600, height: 900 } });
const erros = []; pg.on("pageerror", (e) => erros.push(e.message)); pg.on("console", (m) => m.type() === "error" && erros.push(m.text()));
await pg.goto(pathToFileURL(path.join(raiz, "index.html")).href + "#/resultados"); await pg.waitForTimeout(800);
for (let i = 0; i < 6; i++) { await pg.keyboard.press("ArrowRight"); await pg.waitForTimeout(250); }
await pg.waitForTimeout(150);
const meio = await pg.$eval("#resultados .kpi .n", (e) => e.textContent);
await pg.waitForTimeout(1600);
const fim = await pg.$$eval("#resultados .kpi .n, #resultados td", (es) => es.map((e) => e.textContent.trim()).join(" | "));
await pg.screenshot({ path: path.join(raiz, "preview", "_ao_vivo_resultados.png") });
await pg.keyboard.press("e"); await pg.waitForTimeout(600);
const s12 = await pg.evaluate(() => Reveal.getCurrentSlide().id);
console.log({ durante: meio, final: fim, teclaE: s12, erros });
await b.close();
