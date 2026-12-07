const fs = require('fs'), path = require('path');
const { chromium } = require('@playwright/test');
(async () => {
  const tok = fs.readFileSync(path.resolve(__dirname, '../dados/token_otavio.local.txt'), 'utf8').trim();
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 412, height: 880 }, isMobile: true, hasTouch: true });
  await p.goto('http://127.0.0.1:8852/static/acolhe/cuidado.html#' + tok);
  await p.waitForTimeout(3000);
  await p.screenshot({ path: path.resolve(__dirname, '../tmp/explorar/cel_cuidado.png'), fullPage: true });
  console.log(await p.evaluate(() => document.body.scrollHeight));
  console.log((await p.evaluate(() => [...document.querySelectorAll('[id]')].map(e => e.id).join(' '))).slice(0, 3000));
  await b.close();
})();
