// Takes C06 e C07 no celular do Otávio (cópia isolada), a partir do plano feito das orientações APROVADAS.
// C06: orientações -> tarefas -> lembrete -> pergunta ao assistente (IA real, ancorada no texto aprovado).
// C07: SIMULAÇÃO de dias seguintes: aferições sintéticas, dificuldade e "Piorei" (regras devolvem o caso à fila).
const fs = require('fs'), path = require('path');
const { abrirTake, navegador, RAW } = require('./cap_lib');
const BASE = process.env.BASE || 'http://127.0.0.1:8852';
const tok = fs.readFileSync(path.resolve(__dirname, '../dados/token_otavio.local.txt'), 'utf8').trim();
const QUAL = process.env.QUAL || 'C06';
(async () => {
  const b = await navegador();
  const T = await abrirTake(b, QUAL === 'C06' ? 'C06_plano' : 'C07_monitoramento', 'celular');
  const { page } = T;
  const respostas = [];
  page.on('response', async r => { const u = new URL(r.url()).pathname; if (u.startsWith('/api/paciente/')) { try { respostas.push({ u, j: await r.json() }); } catch (e) {} } });
  await page.goto(BASE + '/static/acolhe/cuidado.html#' + tok);
  await page.locator('#orientacao-texto').waitFor();
  await page.waitForTimeout(1500);
  await T.gravar();
  if (QUAL === 'C06') {
    T.marca('orientacoes');
    await T.esperar(2500);
    const plano = page.locator('#cuidado-plano');
    await plano.evaluate(el => el.scrollIntoView({ block: 'start' }));
    T.marca('plano');
    await T.esperar(1500);
    const cards = page.locator('#plano-tarefas-lista > *');
    await T.clicar(cards.nth(1).getByRole('button', { name: 'Feito' }), 'feito_losartana');
    await T.esperar(1200);
    await T.clicar(cards.nth(2).getByRole('button', { name: 'Feito' }), 'feito_anlodipino');
    await T.esperar(1500);
    await page.locator('#lembretes-bloco').evaluate(el => el.scrollIntoView({ block: 'center' }));
    T.marca('lembrete');
    await T.esperar(2500);
    await page.locator('#cuidado-duvidas').evaluate(el => el.scrollIntoView({ block: 'start' }));
    T.marca('duvidas');
    await T.esperar(1200);
    await T.digitar(page.locator('#duvidas-texto'), 'Quando eu tenho que voltar na UBS?', 50);
    await T.esperar(400);
    const n0 = respostas.length;
    await T.clicar(page.locator('#duvidas-enviar'), 'pergunta');
    for (let i = 0; i < 160 && !respostas.slice(n0).some(r => r.u.includes('duvida')); i++) await T.esperar(250);
    T.marca('resposta');
    await page.locator('#duvidas-log').evaluate(el => el.scrollIntoView({ block: 'end' }));
    await T.esperar(5000);
  } else {
    T.marca('inicio');
    const med = page.locator('#cuidado-medicoes');
    await med.evaluate(el => el.scrollIntoView({ block: 'start' }));
    await T.esperar(1200);
    for (const [v, o] of [['138x88', 'dia 2, manhã'], ['146x94', 'dia 4, manhã'], ['168x104', 'dia 6, com dor de cabeça leve']]) {
      await T.digitar(page.locator('#medicao-valor'), v, 70);
      await page.locator('#medicao-obs').fill(o);
      await T.clicar(page.locator('#medicao-enviar'), 'pa:' + v);
      await T.esperar(700);
      await med.evaluate(el => el.scrollIntoView({ block: 'start' }));
      await T.esperar(900);
    }
    await page.locator('#medicao-lista').evaluate(el => el.scrollIntoView({ block: 'center' }));
    T.marca('pa_registradas');
    await T.esperar(2500);
    const cards = page.locator('#plano-tarefas-lista > *');
    await cards.nth(4).evaluate(el => el.scrollIntoView({ block: 'center' }));
    await T.clicar(cards.nth(4).getByRole('button', { name: 'Tive dificuldade' }), 'dificuldade');
    await T.esperar(1800);
    await page.locator('#cuidado-checkin').evaluate(el => el.scrollIntoView({ block: 'start' }));
    T.marca('checkin');
    await T.esperar(1000);
    await T.clicar(page.getByRole('button', { name: 'Piorei' }), 'piorei');
    await T.esperar(1200);
    await page.locator('#checkin-status').evaluate(el => el.scrollIntoView({ block: 'center' }));
    T.marca('alerta');
    await T.esperar(4000);
  }
  await T.fechar();
  fs.writeFileSync(path.join(RAW, T.nome + '_api.json'), JSON.stringify(respostas, null, 1));
  await b.close();
})();
