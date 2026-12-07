const { chromium } = require('C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA MED/base/web/acolhe/tests/e2e/node_modules/playwright');
const casos = require(process.env.CASOS || './casos_pitch.json');
const B = 'http://127.0.0.1:8855/static/acolhe';
const OUT = (process.env.CAP_OUT || __dirname + '/cap') + '/';
const shot = async (pg, n, full = false) => { await pg.waitForTimeout(700); await pg.screenshot({ path: OUT + n + '.png', fullPage: full }); console.log('ok', n); };
async function abrirPerguntas(q) {
  await q.goto(`${B}/paciente.html`);
  await q.locator('#consentimento').check(); await q.locator('#consentir').click();
  await q.locator('#iniciar-perguntas').click();
  await q.locator('#ident-quem-paciente').click();
  await q.locator('#ident-nome').fill('Antônio Exemplo');
  await q.locator('#ident-nascimento').fill('10031968');
  await q.locator('#ident-sexo-masculino').click();
  await q.locator('#ident-email').fill('antonio@example.invalid');
  await q.locator('#ident-canal-email').click();
  await q.locator('#ident-continuar').click();
  await q.locator('#pergunta-titulo').waitFor();
}
(async () => {
  const br = await chromium.launch({ channel: 'msedge' });
  const mob = { viewport: { width: 390, height: 844 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true };
  // 1. Alarme
  try {
    const q = await (await br.newContext(mob)).newPage();
    await abrirPerguntas(q);
    for (let i = 0; i < 10; i++) {
      const t = await q.locator('#pergunta-titulo').textContent();
      if (/peito/i.test(t)) { await shot(q, 'pac_pergunta_peito'); await q.locator('[data-resposta="sim"]').click(); break; }
      await q.locator('[data-resposta="nao"]').click(); await q.waitForTimeout(300);
    }
    await shot(q, 'pac_192');
  } catch (e) { console.log('alarme falhou', e.message); }
  // 2. Conversa e fatos
  try {
    const q = await (await br.newContext(mob)).newPage();
    await abrirPerguntas(q);
    for (let i = 0; i < 12; i++) {
      if (await q.locator('#passo-relato').isVisible()) break;
      await q.locator('[data-resposta="nao"]').click(); await q.waitForTimeout(300);
    }
    await shot(q, 'pac_relato');
    const relato = 'Tenho 58 anos. Estou bem, a pressão está controlada, medi ontem no posto e deu 130 por 80. Preciso renovar a receita da losartana.';
    if (await q.locator('#conversa-texto').isVisible()) {
      await q.locator('#conversa-texto').fill(relato); await q.locator('#conversa-enviar').click();
      await q.waitForTimeout(4000); await shot(q, 'pac_conversa');
    }
    await shot(q, 'pac_conversa_full', true);
  } catch (e) { console.log('conversa falhou', e.message); }
  // 3. Equipe: teleconsulta da Lúcia
  const ctx = await br.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2 });
  const p = await ctx.newPage();
  await p.goto(`${B}/fila.html`);
  await p.locator('#login-perfil').selectOption('medico').catch(()=>{});
  await p.locator('#login-pin').fill('2026'); await p.locator('#login-entrar').click(); await p.waitForTimeout(1500);
  try {
    await p.goto(`${B}/teleconsulta.html?id=${casos.lucia.id}`); await p.waitForTimeout(1500);
    await shot(p, 'tele_inicio', true);
    await p.locator('details.demo-fallback summary').click();
    await p.locator('#carregar-transcricao').click(); await p.waitForTimeout(500);
    await p.locator('#concordancia').check();
    await p.locator('#gerar-orientacoes').click(); await p.waitForTimeout(6000);
    await shot(p, 'tele_rascunho', true);
  } catch (e) { console.log('tele falhou', e.message); }
  try {
    await p.goto(`${B}/painel.html`); await p.waitForTimeout(1200);
    await p.locator('#diag-aba-territorio').click(); await p.waitForTimeout(1200);
    await shot(p, 'painel_territorio', true);
    await p.goto(`${B}/acompanhamento.html`); await p.waitForTimeout(1500);
    await shot(p, 'acomp2', true);
  } catch (e) { console.log('painel falhou', e.message); }
  await br.close();
})();
