const { chromium } = require('C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA MED/base/web/acolhe/tests/e2e/node_modules/playwright');
const casos = require(process.env.CASOS || './casos_pitch.json');
const B = 'http://127.0.0.1:8855/static/acolhe';
const OUT = (process.env.CAP_OUT || __dirname + '/cap') + '/';
(async () => {
  const br = await chromium.launch({ channel: 'msedge' });
  const ctx = await br.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2 });
  const p = await ctx.newPage();
  await p.goto(`${B}/fila.html`);
  await p.locator('#login-perfil').selectOption('medico').catch(()=>{});
  await p.locator('#login-pin').fill('2026');
  await p.locator('#login-entrar').click();
  await p.waitForTimeout(1500);
  await p.screenshot({ path: OUT + 'fila.png' });
  for (const [n, url] of [['caso_antonio', `caso.html?id=${casos.antonio.id}`], ['caso_maria', `caso.html?id=${casos.maria.id}`],
      ['caso_lucia', `caso.html?id=${casos.lucia.id}`], ['acomp', 'acompanhamento.html'], ['painel', 'painel.html'], ['equipe', 'equipe.html']]) {
    await p.goto(`${B}/${url}`); await p.waitForTimeout(1500);
    await p.screenshot({ path: OUT + n + '.png', fullPage: true });
  }
  const m = await br.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true });
  const q = await m.newPage();
  await q.goto(`${B}/paciente.html`); await q.waitForTimeout(1000);
  await q.screenshot({ path: OUT + 'pac_entrada.png' });
  await q.goto(`${B}/cuidado.html#${casos.antonio.token}`); await q.waitForTimeout(1500);
  await q.screenshot({ path: OUT + 'pac_cuidado_antonio.png', fullPage: true });
  await q.goto(`${B}/cuidado.html#${casos.maria.token}`); await q.waitForTimeout(1500);
  await q.screenshot({ path: OUT + 'pac_cuidado_maria.png', fullPage: true });
  await br.close();
})();
