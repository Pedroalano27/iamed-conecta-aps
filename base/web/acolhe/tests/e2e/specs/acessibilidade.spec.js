const { AxeBuilder } = require('@axe-core/playwright');
const { expect, test } = require('@playwright/test');
const { app, openQuestionnaire, postResponse, recordApiWrites } = require('../acolhimento');
const { createCase, loginStaff, monitor } = require('../teleconsulta');

test.use({ viewport: { width: 360, height: 740 }, hasTouch: true, isMobile: true });

async function auditScreen(page, info, screen) {
  await page.screenshot({ path: info.outputPath(`${screen}.png`) });
  const { violations } = await new AxeBuilder({ page }).withTags([
    'wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22a', 'wcag22aa',
  ]).analyze();
  const severe = violations
    .filter(({ impact }) => impact === 'serious' || impact === 'critical')
    .map(({ id, impact, nodes }) => ({ id, impact, elements: nodes.map(node => node.target) }));
  expect.soft(severe, `Violações sérias ou críticas em ${screen}`).toEqual([]);
}

test('Acessibilidade a 360 px: escolha da UBS, link da UBS, área da equipe e guia', async ({ page }, info) => {
  const log = monitor(page);
  await page.goto(`${app}/index.html`);
  await expect(page.getByRole('heading', { name: 'Qual é a sua UBS?' })).toBeVisible();
  await expect(page.getByRole('list', { name: 'Unidades de saúde' })
    .getByRole('button', { name: /^UBS Demo Norte/ })).toBeVisible();
  await auditScreen(page, info, 'inicio-escolher-ubs');

  await page.goto(`${app}/index.html?ubs=norte`);
  await expect(page.getByRole('region', { name: 'Sua UBS' })).toContainText('UBS Demo Norte');
  await auditScreen(page, info, 'inicio-ubs-norte');

  await page.goto(`${app}/equipe.html`);
  await expect(page.getByRole('heading', { level: 1, name: 'Área da equipe' })).toBeVisible();
  const northLink = page.getByRole('listitem').filter({ hasText: 'UBS Demo Norte' });
  await expect(northLink).toContainText('index.html?ubs=norte');
  await expect(northLink.getByRole('button', { name: 'Copiar link' })).toBeVisible();
  await auditScreen(page, info, 'entrada-equipe');

  // O guia usa fontes externas. A auditoria roda offline com as fontes de fallback.
  await page.route('https://fonts.googleapis.com/**', route =>
    route.fulfill({ contentType: 'text/css', body: '' }));
  await page.goto(`${app}/guia.html`);
  await expect(page.getByRole('heading', { level: 1, name: /guia para testar/i })).toBeVisible();
  await auditScreen(page, info, 'guia');
  expect(log.errors).toEqual([]);
});

test('A equipe copia um link que abre o acolhimento na UBS Norte', async ({ page, context }, info) => {
  const log = monitor(page);
  await page.goto(`${app}/equipe.html`);
  const origin = new URL(page.url()).origin;
  await context.grantPermissions(['clipboard-read', 'clipboard-write'], { origin });
  const northLink = page.getByRole('listitem').filter({ hasText: 'UBS Demo Norte' });
  await northLink.getByRole('button', { name: 'Copiar link' }).tap();
  await expect(page.getByRole('status').filter({ hasText: 'Link copiado: UBS Demo Norte.' })).toBeVisible();
  const copied = await page.evaluate(() => navigator.clipboard.readText());
  expect(copied).toBe(`${origin}${app}/index.html?ubs=norte`);
  await page.screenshot({ path: info.outputPath('link-da-ubs-copiado.png') });

  await page.goto(copied);
  await expect(page.getByRole('region', { name: 'Sua UBS' })).toContainText('UBS Demo Norte');
  expect(log.errors).toEqual([]);
});

test('Quem não encontra o bairro pode começar sem usar a UBS salva', async ({ page }, info) => {
  const log = monitor(page);
  await page.goto(`${app}/index.html?ubs=norte`);
  const chosen = page.getByRole('region', { name: 'Sua UBS' });
  await expect(chosen).toContainText('UBS Demo Norte');
  await chosen.getByRole('button', { name: 'Não é a sua UBS? Trocar' }).tap();

  const search = page.getByRole('searchbox', { name: /procure pelo seu bairro/i });
  await search.fill('Bairro Sintético Sem Correspondência');
  await expect(page.getByRole('status')).toContainText('Nenhuma UBS com esse bairro');
  await expect(page.getByRole('list', { name: 'Unidades de saúde' }).getByRole('button')).toHaveCount(0);
  await page.getByText('Não sei qual é a minha UBS', { exact: true }).tap();
  const startWithoutUnit = page.getByRole('link', { name: 'Começar sem escolher a UBS' });
  await expect(startWithoutUnit).toBeVisible();
  await startWithoutUnit.scrollIntoViewIfNeeded();
  await page.screenshot({ path: info.outputPath('acolhimento-sem-escolher-ubs.png') });
  await startWithoutUnit.tap();

  await expect(page.getByRole('heading', { name: 'Seu acolhimento' })).toBeVisible();
  expect(await page.evaluate(() => localStorage.getItem('acolhe_ubs'))).toBeNull();
  expect(log.errors).toEqual([]);
});

test('Acessibilidade a 360 px: pergunta do acolhimento e Meu atendimento', async ({ page }, info) => {
  const log = monitor(page);
  const [question] = await openQuestionnaire(page);
  await expect(page.locator('#pergunta-titulo')).toHaveText(question.texto);
  await auditScreen(page, info, 'acolhimento-pergunta');

  const { token_paciente: token } = await createCase(page.request);
  await page.goto(`${app}/cuidado.html#${encodeURIComponent(token)}`);
  const status = page.getByRole('heading', { name: 'A equipe está conferindo' });
  await expect(status).toBeVisible();
  await auditScreen(page, info, 'meu-atendimento');
  expect(log.errors).toEqual([]);
});

test('Acessibilidade a 360 px: fila, caso, teleconsulta e painel da equipe', async ({ page }, info) => {
  const log = monitor(page);
  const { id, ubs } = await createCase(page.request);
  await loginStaff(page, 'medico', ubs);
  const row = page.locator(`[data-queue-link="${id}"]`);
  await expect(row).toBeVisible();
  await auditScreen(page, info, 'fila');

  await row.click();
  await expect(page.locator('#caso-conteudo')).toBeVisible();
  await auditScreen(page, info, 'caso');

  await page.goto(`${app}/teleconsulta.html?id=${encodeURIComponent(id)}`);
  await expect(page.locator('#video-abrir')).toBeVisible();
  await auditScreen(page, info, 'teleconsulta');

  await page.goto(`${app}/painel.html`);
  await expect(page.locator('#painel-conteudo')).toBeVisible();
  await expect(page.locator('#painel-periodo')).toContainText(ubs);
  await auditScreen(page, info, 'painel');
  expect(log.errors).toEqual([]);
});

for (const direct of [false, true]) {
  const arrival = direct ? 'pelo link da UBS' : 'pela busca do bairro';
  test(`Acolhimento ${arrival} com teclado e foco visível a 360 px`, async ({ page }, info) => {
    const log = monitor(page);
    await page.goto(`${app}/index.html${direct ? '?ubs=norte' : ''}`);
    const skip = page.getByRole('link', { name: 'Pular para o conteúdo' });
    const emergency = page.getByRole('link', { name: 'Ligue 192 (SAMU)' });
    const search = page.getByRole('searchbox', { name: /procure pelo seu bairro/i });
    const units = page.getByRole('list', { name: 'Unidades de saúde' });
    const north = units.getByRole('button', { name: /^UBS Demo Norte/ });
    const chosen = page.getByRole('region', { name: 'Sua UBS' });
    const start = chosen.getByRole('link', { name: /^Começar meu acolhimento/ });

    await expect(direct ? start : north).toBeVisible();
    await page.keyboard.press('Tab');
    await expect(skip).toBeFocused();
    await expect(skip).toBeInViewport({ ratio: 1 });
    await page.keyboard.press('Enter');
    await page.keyboard.press('Tab');
    await expect(emergency).toBeFocused();
    await page.keyboard.press('Tab');

    if (!direct) {
      await expect(search).toBeFocused();
      await expect(search).toHaveCSS('outline-style', 'solid');
      await expect(search).toBeInViewport({ ratio: 1 });
      await page.keyboard.type('Vila Aurora');
      await expect(units.getByRole('button')).toHaveCount(1);
      await expect(north).toBeVisible();
      await page.screenshot({ path: info.outputPath('bairro-encontrado-pelo-teclado.png') });
      await page.keyboard.press('Tab');
      await expect(north).toBeFocused();
      await page.keyboard.press('Enter');
      await expect(chosen.getByRole('heading', { name: 'Sua UBS' })).toBeFocused();
      await page.keyboard.press('Tab');
    }

    await expect(chosen).toContainText('UBS Demo Norte');
    await expect(start).toBeFocused();
    await expect(start).toHaveCSS('outline-style', 'solid');
    await expect(start).toBeInViewport({ ratio: 1 });
    await page.screenshot({ path: info.outputPath('entrada-paciente-com-foco.png') });
    await page.keyboard.press('Enter');
    await expect(page.getByRole('heading', { name: 'Seu acolhimento' })).toBeVisible();
    await expect(page.locator('#ubs-paciente')).toContainText('UBS Demo Norte');
    expect(log.errors).toEqual([]);
  });
}

test('O alarme move o foco para o 192 e permite registrar a resposta pelo teclado', async ({ page }, info) => {
  const log = monitor(page);
  const writes = recordApiWrites(page);
  const questions = await openQuestionnaire(page);
  const chestPain = questions.findIndex(question => question.id === 'dor_peito');
  expect(chestPain).toBeGreaterThanOrEqual(0);

  for (const question of questions.slice(0, chestPain + 1)) {
    const title = page.locator('#pergunta-titulo');
    await expect(title).toHaveText(question.texto);
    await expect(title).toBeFocused();
    await page.keyboard.press('Tab');
    await expect(page.getByRole('button', { name: 'Ouvir a pergunta' })).toBeFocused();
    await page.keyboard.press('Tab');
    await expect(page.getByRole('button', { name: 'Sim', exact: true })).toBeFocused();
    if (question.id !== 'dor_peito') {
      await page.keyboard.press('Tab');
      await expect(page.getByRole('button', { name: 'Não', exact: true })).toBeFocused();
    }
    await page.keyboard.press('Enter');
  }

  await expect(page.getByRole('heading', { name: 'Ligue 192 agora' })).toBeFocused();
  await page.keyboard.press('Tab');
  const call = page.getByRole('link', { name: 'Ligar para 192' });
  await expect(call).toBeFocused();
  await expect(call).toHaveAttribute('href', 'tel:192');
  await expect(call).toHaveCSS('outline-style', 'solid');
  await expect(call).toBeInViewport({ ratio: 1 });
  expect(writes).toEqual([]);
  await page.screenshot({ path: info.outputPath('alarme-192-com-foco.png') });

  await page.keyboard.press('Tab');
  await expect(page.getByRole('button', { name: 'Enviar estas respostas agora' })).toBeFocused();
  const [response] = await Promise.all([
    postResponse(page, '/api/acolhe/entrada'),
    page.keyboard.press('Enter'),
  ]);
  expect(response.ok()).toBe(true);
  expect(await response.json()).toMatchObject({ prioridade: 'imediato', ligar_192: true });
  await expect(page.locator('#meu-cuidado')).toBeVisible();
  await page.screenshot({ path: info.outputPath('alarme-registrado-pelo-teclado.png') });
  expect(writes).toEqual(['/api/acolhe/entrada']);
  expect(log.errors).toEqual([]);
});
