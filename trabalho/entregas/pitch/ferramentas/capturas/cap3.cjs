const { chromium } = require('C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA MED/base/web/acolhe/tests/e2e/node_modules/playwright');
const casos = require(process.env.CASOS || './casos_pitch.json');
const OUT = (process.env.CAP_OUT || __dirname + '/cap') + '/';
const shot = async (pg, n, full = false) => { await pg.waitForTimeout(700); await pg.screenshot({ path: OUT + n + '.png', fullPage: full }); console.log('ok', n); };
async function abrirPerguntas(q, B) {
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
  const M = 'http://127.0.0.1:8856/static/acolhe';
  try {
    const q = await (await br.newContext(mob)).newPage();
    await abrirPerguntas(q, M);
    await shot(q, 'pac_pergunta');
    for (let i = 0; i < 12; i++) {
      if (await q.locator('#passo-relato').isVisible()) break;
      await q.locator('[data-resposta="nao"]').click(); await q.waitForTimeout(300);
    }
    await q.waitForTimeout(2500);
    await shot(q, 'm_relato');
    if (await q.locator('#conversa-texto').isVisible()) {
      for (const fala of ['O remédio da pressão acabou faz 4 dias e não consegui voltar no posto.', 'Medi ontem e deu 150 por 95. Estou com um pouco de dor de cabeça.']) {
        await q.locator('#conversa-texto').fill(fala); await q.locator('#conversa-enviar').click(); await q.waitForTimeout(3000);
      }
      await shot(q, 'm_conversa');
    }
    await shot(q, 'm_conversa_full', true);
    // tenta concluir
    for (const sel of ['#conversa-confirmar button', '#conversa-escrever']) { if (await q.locator(sel).first().isVisible().catch(()=>false)) { await q.locator(sel).first().click(); await q.waitForTimeout(1500); break; } }
    if (await q.locator('#enviar-entrada').isVisible().catch(()=>false)) { await q.locator('#enviar-entrada').click(); await q.waitForTimeout(4000); }
    await shot(q, 'm_resposta');
    await shot(q, 'm_resposta_full', true);
  } catch (e) { console.log('mock falhou', e.message); }

  const B = 'http://127.0.0.1:8855/static/acolhe';
  const ctx = await br.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2 });
  const p = await ctx.newPage();
  await p.goto(`${B}/fila.html`);
  await p.locator('#login-perfil').selectOption('medico').catch(()=>{});
  await p.locator('#login-pin').fill('2026'); await p.locator('#login-entrar').click(); await p.waitForTimeout(1500);
  try {
    await p.goto(`${B}/teleconsulta.html?id=${casos.antonio.id}`); await p.waitForTimeout(1500);
    await shot(p, 'tele_antonio');
  } catch (e) { console.log('tele antonio', e.message); }
  try {
    await p.goto(`${B}/teleconsulta.html?id=${casos.lucia.id}`); await p.waitForTimeout(2000);
    const d = p.locator('#orient-texto');
    const t = (await d.inputValue()).split('\n').filter(l => !/PENDENTE/i.test(l)).join('\n');
    await d.fill(t); await p.locator('#orient-salvar').click(); await p.waitForTimeout(1500);
    await p.locator('#declaracao').check(); await p.waitForTimeout(300);
    await p.locator('#orient-aprovar').click(); await p.waitForTimeout(2000);
    await shot(p, 'tele_aprovado', true);
    await p.locator('#orient-enviar').click().catch(e => console.log('enviar', e.message)); await p.waitForTimeout(2000);
    // confirmação reforçada, se houver
    const conf = p.getByRole('button', { name: /confirmar|publicar/i });
    if (await conf.count()) { await conf.last().click().catch(()=>{}); await p.waitForTimeout(2000); }
    await shot(p, 'tele_publicado', true);
  } catch (e) { console.log('aprovar falhou', e.message); }
  const q2 = await (await br.newContext(mob)).newPage();
  await q2.goto(`${B}/cuidado.html#${casos.lucia.token}`); await q2.waitForTimeout(2000);
  await shot(q2, 'pac_orientacao_lucia'); await shot(q2, 'pac_orientacao_lucia_full', true);
  await br.close();
})();
