const { test } = require('@playwright/test');
const { teleconsultation } = require('../teleconsulta');

test('1. Teleconsulta da sala de espera até a orientação publicada', async ({ browser, page, baseURL }, info) => {
  const patientContext = await browser.newContext({ baseURL, serviceWorkers: 'block' });
  const patient = await patientContext.newPage();
  const capture = (screen, name) => screen.screenshot({ path: info.outputPath(`${name}.png`), fullPage: true });
  try {
    await teleconsultation({
      doctor: page,
      patient,
      baseURL,
      expectNoSmtp: new URL(baseURL).port === '8830',
      step: (label, run) => test.step(label, run),
      capture,
    });
  } catch (error) {
    await Promise.allSettled([capture(page, 'falha-medico'), capture(patient, 'falha-paciente')]);
    throw error;
  } finally {
    await patientContext.close();
  }
});
