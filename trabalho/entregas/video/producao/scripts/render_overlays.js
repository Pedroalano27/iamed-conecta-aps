// Renderiza camadas gráficas (PNG 1920x1080 transparentes) a partir de HTML, com a fonte e as cores do app.
// Uso: node render_overlays.js <spec.json>    spec = [{ "arquivo": "x.png", "html": "<div>...</div>" }, ...]
const fs = require('fs');
const path = require('path');
const { chromium } = require('@playwright/test');

const WEB = path.resolve(__dirname, '../../../../../../wt_video/base/web/acolhe').replace(/\\/g, '/');
const CSS = `
@font-face{font-family:"Atk";src:url("file:///${WEB}/fonts/AtkinsonHyperlegibleNext-Regular.woff2");font-weight:400}
@font-face{font-family:"Atk";src:url("file:///${WEB}/fonts/AtkinsonHyperlegibleNext-Bold.woff2");font-weight:700}
html,body{margin:0;width:1920px;height:1080px;background:transparent;font-family:"Atk",sans-serif;overflow:hidden}
*{box-sizing:border-box}
.abs{position:absolute}
.hdr{left:56px;top:26px;display:flex;align-items:center;gap:18px}
.hdr .n{font-size:22px;font-weight:700;color:#9fd9c9;letter-spacing:.06em}
.hdr .t{font-size:38px;font-weight:700;color:#fff}
.logo{right:56px;top:30px;height:46px}
.foot{left:56px;bottom:16px;font-size:17px;color:#b9cad6}
.orig{right:56px;bottom:12px;font-size:17px;color:#fff;padding:5px 12px;border-radius:6px;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.28)}
.tag{display:inline-flex;align-items:center;gap:8px;font-size:22px;font-weight:700;padding:7px 14px;border-radius:999px;white-space:nowrap}
.ia{background:#0b6b57;color:#fff;border:2px solid #6fe0c3}
.regra{background:#f2b84b;color:#3a2700;border:2px solid #ffe3a3}
.humano{background:#fff;color:#033b61;border:2px solid #033b61}
.real{background:#033b61;color:#fff;border:2px solid #9fc3dd}
.sim{background:#5b3a8a;color:#fff;border:2px solid #cdb6f0}
.lbl{font-size:22px;font-weight:700;color:#fff;background:rgba(3,59,97,.92);padding:6px 14px;border-radius:6px}
.card{background:#fff;border-radius:14px;box-shadow:0 12px 40px rgba(0,0,0,.35);padding:22px 26px;color:#202827}
.card h3{margin:0 0 8px;font-size:24px;color:#033b61}
.card p{margin:0;font-size:22px;line-height:1.35}
.arrow{font-size:46px;color:#9fd9c9;font-weight:700}
.cap{left:50%;transform:translateX(-50%);bottom:52px;max-width:1840px;white-space:nowrap;text-align:center;font-size:31px;line-height:1.3;color:#fff;
     background:rgba(2,20,33,.86);padding:10px 26px;border-radius:10px}
.box{border:4px solid #6fe0c3;border-radius:10px;box-shadow:0 0 0 9999px rgba(2,20,33,.0)}
`;

(async () => {
  const spec = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  for (const item of spec) {
    await page.setContent(`<!doctype html><html><head><meta charset="utf-8"><style>${CSS}</style></head><body>${item.html}</body></html>`);
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(60);
    fs.mkdirSync(path.dirname(item.arquivo), { recursive: true });
    await page.screenshot({ path: item.arquivo, omitBackground: true });
  }
  await browser.close();
  console.log('overlays:', spec.length);
})();
