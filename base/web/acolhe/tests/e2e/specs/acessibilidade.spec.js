const { AxeBuilder } = require('@axe-core/playwright');
const { expect, test } = require('@playwright/test');
const { app, openQuestionnaire } = require('../acolhimento');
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

test('Acessibilidade a 360 px: início e guia', async ({ page }, info) => {
  const log = monitor(page);
  await page.goto(`${app}/index.html`);
  await expect(page.getByRole('heading', { name: 'Acolhimento na UBS' })).toBeVisible();
  await auditScreen(page, info, 'inicio');

  // O guia usa fontes externas. A auditoria roda offline com as fontes de fallback.
  await page.route('https://fonts.googleapis.com/**', route =>
    route.fulfill({ contentType: 'text/css', body: '' }));
  await page.goto(`${app}/guia.html`);
  await expect(page.getByRole('heading', { level: 1, name: /guia para testar/i })).toBeVisible();
  await auditScreen(page, info, 'guia');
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

test('A pessoa chega à entrada do paciente com Tab e foco visível a 360 px', async ({ page }, info) => {
  const log = monitor(page);
  await page.goto(`${app}/index.html`);
  const skip = page.getByRole('link', { name: 'Pular para o conteúdo' });
  const emergency = page.getByRole('link', { name: 'Ligue 192 (SAMU)' });
  const patient = page.getByRole('link', { name: /^Sou paciente/ });

  await page.keyboard.press('Tab');
  await expect(skip).toBeFocused();
  await expect(skip).toBeInViewport({ ratio: 1 });
  await page.keyboard.press('Enter');
  await page.keyboard.press('Tab');
  await expect(emergency).toBeFocused();
  await page.keyboard.press('Tab');
  await expect(patient).toBeFocused();
  const visibleOutline = await patient.evaluate(link => {
    const style = getComputedStyle(link);
    return link.matches(':focus-visible') && style.outlineStyle !== 'none' && parseFloat(style.outlineWidth) > 0;
  });
  expect(visibleOutline).toBe(true);
  await expect(patient).toBeInViewport({ ratio: 1 });
  await page.screenshot({ path: info.outputPath('entrada-paciente-com-foco.png') });

  await page.keyboard.press('Enter');
  await expect(page.getByRole('heading', { name: 'Seu acolhimento' })).toBeVisible();
  expect(log.errors).toEqual([]);
});
