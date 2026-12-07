// Take C05s: exportação SOAP para colar no e-SUS PEC (cópia manual; o AcolheAPS não escreve no prontuário).
const { abrirTake, navegador } = require('./cap_lib');
const BASE = process.env.BASE || 'http://127.0.0.1:8852';
(async () => {
  const b = await navegador();
  const T = await abrirTake(b, 'C05s_soap', 'desktop');
  const { page } = T;
  await page.goto(BASE + '/static/acolhe/fila.html');
  await page.locator('#login-ubs').selectOption('UBS Demo Centro');
  await page.locator('#login-perfil').selectOption('medico');
  await page.locator('#login-pin').fill('2026');
  await page.locator('#login-entrar').click();
  await page.waitForTimeout(1200);
  await page.goto(BASE + '/static/acolhe/caso.html?id=4247efa3');
  await page.locator('#caso-copiar-pec').waitFor();
  await page.locator('#pec-painel').evaluate(el => el.scrollIntoView({ block: 'start' }));
  await page.evaluate(() => window.scrollBy(0, -30));
  await page.waitForTimeout(1200);
  await T.gravar();
  T.marca('pec');
  await T.esperar(1000);
  await T.clicar(page.locator('#caso-copiar-pec'), 'copiar');
  await T.esperar(1500);
  if (await page.locator('#pec-texto').isVisible()) { await page.locator('#pec-texto').evaluate(el => { el.scrollIntoView({ block: 'center' }); el.value = el.value.replace(/25\/10\/1996|1996-10-25/g, '[oculto]').replace(/[\w.+-]+@[\w-]+(\.[\w-]+)+/g, '[e-mail oculto]').replace(/\(?\b\d{2}\)?\s?9?\d{4,5}-?\d{4}\b/g, '[telefone oculto]'); el.setSelectionRange(0, 0); el.scrollTop = 0; }); T.marca('soap'); }
  await T.esperar(4000);
  await T.fechar();
  await b.close();
})();
