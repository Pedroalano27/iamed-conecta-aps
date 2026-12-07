// Take C03a: caso SEPARADO e fictício de alarme (dor no peito) -> "Ligue 192 agora". Só regras, sem IA.
// Instância temporária em memória: BASE=http://127.0.0.1:8853
const { abrirTake, navegador } = require('./cap_lib');
const BASE = process.env.BASE || 'http://127.0.0.1:8853';

(async () => {
  const b = await navegador();
  const T = await abrirTake(b, 'C03a_emergencia', 'celular');
  const { page } = T;
  const perguntas = page.waitForResponse(r => new URL(r.url()).pathname === '/api/acolhe/perguntas');
  await page.goto(BASE + '/static/acolhe/paciente.html');
  const qs = (await (await perguntas).json()).perguntas;
  for (const s of ['#consentimento', '#consentir', '#iniciar-perguntas', '#ident-quem-paciente']) await page.locator(s).click();
  await page.locator('#ident-nome').fill('Paciente Fictício Alarme');
  await page.locator('#ident-nascimento').fill('02031961');
  await page.locator('#ident-sexo-nao_informado').click();
  await page.locator('#ident-email').fill('alarme@example.invalid');
  await page.locator('#ident-canal-email').click();
  await page.locator('#ident-continuar').click();
  const i = qs.findIndex(q => q.id === 'dor_peito');
  for (const q of qs.slice(0, i)) {
    await page.locator('#pergunta-titulo').filter({ hasText: q.texto }).waitFor();
    await page.locator('[data-resposta="nao"]').click();
  }
  await page.locator('#pergunta-titulo').filter({ hasText: qs[i].texto }).waitFor();
  await T.gravar();
  T.marca('pergunta');
  await T.esperar(1200);
  await T.clicar(page.locator('[data-resposta="sim"]'), 'sim');
  await page.getByRole('heading', { name: 'Ligue 192 agora' }).waitFor();
  T.marca('192');
  await T.esperar(3500);
  await T.fechar();
  await b.close();
})();
