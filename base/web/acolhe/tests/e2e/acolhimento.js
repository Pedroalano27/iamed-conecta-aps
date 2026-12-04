const { expect } = require('@playwright/test');

const app = '/static/acolhe';

async function openQuestionnaire(page, press = selector => page.locator(selector).click(), { phone, ubs } = {}) {
  const questionsResponse = page.waitForResponse(response =>
    new URL(response.url()).pathname === '/api/acolhe/perguntas');
  if (ubs) {
    await page.goto(`${app}/index.html?ubs=${encodeURIComponent(ubs)}`);
    await page.getByRole('link', { name: /^Começar meu acolhimento/ }).click();
  } else {
    await page.goto(`${app}/paciente.html`);
  }
  const questions = await (await questionsResponse).json();
  await press('#consentimento');
  await press('#consentir');
  await press('#iniciar-perguntas');
  await press('#ident-quem-paciente');
  await page.locator('#ident-nome').fill('Pessoa Sintética F11');
  await page.locator('#ident-nascimento').fill('14051968');
  await press('#ident-sexo-nao_informado');
  await page.locator('#ident-email').fill('acolhe-f11@example.invalid');
  if (phone) await page.locator('#ident-celular').fill(phone);
  await press('#ident-canal-email');
  await press('#ident-continuar');
  await expect(page.locator('#pergunta-titulo')).toBeVisible();
  return questions.perguntas;
}

function recordApiWrites(page) {
  const writes = [];
  page.on('request', request => {
    const path = new URL(request.url()).pathname;
    if (path.startsWith('/api/') && !['GET', 'HEAD'].includes(request.method())) writes.push(path);
  });
  return writes;
}

function postResponse(page, path) {
  return page.waitForResponse(response => response.request().method() === 'POST' &&
    new URL(response.url()).pathname === path);
}

async function confirmAlarm(page, capture, { mobile = false } = {}) {
  const writes = recordApiWrites(page);
  const press = selector => mobile ? page.locator(selector).tap() : page.locator(selector).click();
  const questions = await openQuestionnaire(page, press);
  const chestPain = questions.findIndex(question => question.id === 'dor_peito');
  expect(chestPain).toBeGreaterThanOrEqual(0);
  expect(questions[chestPain].nivel).toBe('imediato');
  for (const question of questions.slice(0, chestPain)) {
    await expect(page.locator('#pergunta-titulo')).toHaveText(question.texto);
    await press('[data-resposta="nao"]');
  }
  await expect(page.locator('#pergunta-titulo')).toHaveText(questions[chestPain].texto);
  await capture(page, '01-pergunta-dor-no-peito');
  await press('[data-resposta="sim"]');

  const title = page.getByRole('heading', { name: 'Ligue 192 agora' });
  const call = page.getByRole('link', { name: 'Ligar para 192' });
  await expect(title).toBeVisible();
  await expect(call).toHaveAttribute('href', 'tel:192');
  await expect(page.locator('#passo-relato')).toBeHidden();
  expect(writes, 'O alerta vem antes de qualquer envio à API').toEqual([]);
  if (mobile) await expect(call).toBeInViewport({ ratio: 1 });
  await capture(page, '02-ligue-192');

  const [registered] = await Promise.all([
    postResponse(page, '/api/acolhe/entrada'),
    press('#enviar-alarme'),
  ]);
  expect(registered.ok()).toBe(true);
  expect(registered.request().postDataJSON()).toMatchObject({ alarmes: { dor_peito: 'sim' }, relato: '', conversa: [] });
  expect(await registered.json()).toMatchObject({ prioridade: 'imediato', ligar_192: true, erro_ia: null });
  await expect(page.locator('#meu-cuidado')).toBeVisible();
  expect(writes, 'Só o envio do formulário é esperado, com o relato vazio').toEqual(['/api/acolhe/entrada']);
  await capture(page, '03-alarme-registrado');
}

module.exports = { app, confirmAlarm, openQuestionnaire, postResponse, recordApiWrites };
