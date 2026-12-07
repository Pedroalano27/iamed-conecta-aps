// Exploração (sem gravar): capturas de página inteira das telas da equipe, para planejar o enquadramento.
const path = require('path');
const { chromium } = require('@playwright/test');
const BASE = process.env.BASE || 'http://127.0.0.1:8852';
const OUT = path.resolve(__dirname, '../tmp/explorar');
const ID = '4247efa3';
const PERFIL = process.env.PERFIL || 'medico';
const PAGINAS = (process.env.PAGINAS || 'fila.html,caso.html?id=ID,teleconsulta.html?id=ID,acompanhamento.html,painel.html').split(',');

(async () => {
  const b = await chromium.launch();
  const page = await b.newPage({ viewport: { width: 1440, height: 810 } });
  await page.goto(BASE + '/static/acolhe/fila.html');
  await page.locator('#login-ubs').selectOption('UBS Demo Centro');
  await page.locator('#login-perfil').selectOption(PERFIL);
  await page.locator('#login-pin').fill('2026');
  await page.locator('#login-entrar').click();
  await page.waitForTimeout(1500);
  for (const p of PAGINAS) {
    await page.goto(BASE + '/static/acolhe/' + p.replace('ID', ID));
    await page.waitForTimeout(2500);
    const nome = p.split('?')[0].replace('.html', '');
    await page.screenshot({ path: path.join(OUT, `${PERFIL}_${nome}.png`), fullPage: true });
    console.log(nome, await page.evaluate(() => document.body.scrollHeight));
  }
  await b.close();
})();
