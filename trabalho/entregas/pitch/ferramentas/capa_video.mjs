// Gera midia/video/capa_demo.png: um quadro limpo do vídeo (sem a dica), usado como capa no PPTX.
import { createRequire } from "node:module";
import path from "node:path";
import fs from "node:fs";
import { fileURLToPath, pathToFileURL } from "node:url";
const raiz = path.join(path.dirname(fileURLToPath(import.meta.url)), "..");
const require = createRequire(path.join(raiz, "../../../base/web/acolhe/tests/e2e/package.json"));
const { chromium } = require("playwright");
const br = await chromium.launch({ channel: "msedge" });
const p = await br.newPage({ viewport: { width: 1920, height: 1080 } });
const html = path.join(raiz, "midia/video/_capa_tmp.html");
fs.writeFileSync(html, `<body style="margin:0;background:#000"><video id="v" muted preload="auto" style="width:1920px;height:1080px;object-fit:contain" src="demo_acolheaps.mp4"></video></body>`);
await p.goto(pathToFileURL(html).href);
await p.evaluate(() => new Promise((ok) => { const v = document.getElementById("v"); const ir = () => { v.onseeked = ok; v.currentTime = 30; }; if (v.readyState >= 2) ir(); else v.onloadeddata = ir; }));
await p.waitForTimeout(400);
await p.screenshot({ path: path.join(raiz, "midia/video/capa_demo.png") });
await br.close();
fs.rmSync(html);
console.log("capa ok");
