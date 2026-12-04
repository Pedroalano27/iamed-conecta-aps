const { expect, test } = require('@playwright/test');
const { app, postResponse } = require('../acolhimento');
const { createCase, loginStaff, monitor, patientEmail, teleconsultation } = require('../teleconsulta');

function isLocalTestServer(baseURL) {
  const url = new URL(baseURL);
  return url.hostname === '127.0.0.1' && ['8830', '8838'].includes(url.port);
}

test('1. Teleconsulta da sala de espera até a orientação publicada', async ({ browser, page, baseURL }, info) => {
  const patientContext = await browser.newContext({ baseURL, serviceWorkers: 'block' });
  const nurseContext = await browser.newContext({ baseURL, serviceWorkers: 'block' });
  const patient = await patientContext.newPage();
  const nurse = await nurseContext.newPage();
  const capture = (screen, name) => screen.screenshot({ path: info.outputPath(`${name}.png`), fullPage: true });
  try {
    await teleconsultation({
      doctor: page,
      nurse,
      patient,
      baseURL,
      expectNoSmtp: isLocalTestServer(baseURL),
      step: (label, run) => test.step(label, run),
      capture,
    });
  } catch (error) {
    await Promise.allSettled([capture(page, 'falha-medico'), capture(patient, 'falha-paciente'), capture(nurse, 'falha-enfermagem')]);
    throw error;
  } finally {
    await Promise.all([patientContext.close(), nurseContext.close()]);
  }
});

test('Sem SMTP, a enfermagem pode abrir um e-mail de aviso sem informação clínica ou link pessoal', async ({ page, baseURL }, info) => {
  test.skip(!isLocalTestServer(baseURL), 'Requer o servidor de teste F11 com SMTP desativado.');
  const log = monitor(page);
  const { id: caseId } = await createCase(page.request);
  await loginStaff(page, 'enfermeiro');
  await page.locator(`[data-queue-link="${caseId}"]`).click();
  await expect(page).toHaveURL(new RegExp(`${app}/caso\\.html\\?id=${caseId}$`));

  const fallback = page.getByRole('link', { name: 'Escrever e-mail pelo meu aplicativo' });
  await expect(fallback).toBeHidden();
  log.allow(new RegExp(`^/api/acolhe/${caseId}/email-aviso$`), 503);
  const [response] = await Promise.all([
    postResponse(page, `/api/acolhe/${caseId}/email-aviso`),
    page.getByRole('button', { name: /Enviar aviso por e-mail/ }).click(),
  ]);
  expect(response.status()).toBe(503);
  const notice = page.locator('#rpc-email-mensagem');
  await expect(notice).toBeVisible();
  await expect(notice).toContainText(/envio automático de e-mail não está ligado neste servidor/i);
  await expect(fallback).toBeVisible();

  const mailto = new URL(await fallback.getAttribute('href'));
  expect(mailto.protocol).toBe('mailto:');
  expect(decodeURIComponent(mailto.pathname)).toBe(patientEmail);
  const subject = mailto.searchParams.get('subject');
  const body = mailto.searchParams.get('body');
  expect(subject).toMatch(/atendimento/i);
  expect(body).toMatch(/acolhimento pelo AcolheAPS/i);
  expect(`${subject} ${body}`).not.toMatch(/https?:|cuidado\.html|losartana|130\s*x\s*80|Paciente Sintético F11/i);
  expect(`${subject} ${body}`).not.toContain(caseId);
  await page.screenshot({ path: info.outputPath('01-aviso-com-alternativa-sem-smtp.png') });
  expect(log.errors).toEqual([]);
});
