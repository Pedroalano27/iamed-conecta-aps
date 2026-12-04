const { expect, test } = require('@playwright/test');
const { app, confirmAlarm, openQuestionnaire, postResponse } = require('../acolhimento');
const { monitor } = require('../teleconsulta');

const profile = process.env.E2E_RESILIENCIA;
const failures = {
  queda: 'Provedor sintético fora do ar',
  teto: 'Teto mensal de IA atingido',
};

for (const [mode, reason] of Object.entries(failures)) {
  test(`M4. ${mode}: 192 preservado e acolhimento disponível para revisão manual`, async ({ browser, page, baseURL }, info) => {
    test.skip(profile !== mode, `Requer servidor local com E2E_RESILIENCIA=${mode}.`);
    const capture = (screen, name) => screen.screenshot({ path: info.outputPath(`${name}.png`) });
    const alarmContext = await browser.newContext({ baseURL, serviceWorkers: 'block' });
    try {
      const alarmPage = await alarmContext.newPage();
      const alarmLog = monitor(alarmPage);
      await confirmAlarm(alarmPage, capture);
      expect(alarmLog.errors).toEqual([]);
    } finally {
      await alarmContext.close();
    }

    const log = monitor(page);
    const questions = await openQuestionnaire(page);
    const chatPath = '/api/conversa/acolhimento';
    log.allow(/^\/api\/conversa\/acolhimento$/, 503);
    const greeting = postResponse(page, chatPath);
    for (const question of questions) {
      await expect(page.locator('#pergunta-titulo')).toHaveText(question.texto);
      await page.locator('[data-resposta="nao"]').click();
    }
    expect((await greeting).ok()).toBe(true);
    const report = 'Quero conversar com a equipe sobre a renovação da receita.';
    await page.locator('#conversa-texto').fill(report);
    const [chat] = await Promise.all([
      postResponse(page, chatPath),
      page.locator('#conversa-enviar').click(),
    ]);
    expect(chat.status()).toBe(503);
    expect((await chat.json()).detail).toContain(reason);
    await expect(page.locator('#conversa-bloco')).toBeHidden();
    await expect(page.locator('#relato')).toBeVisible();
    await expect(page.locator('#relato-dica')).toContainText(/escreva do seu jeito/i);
    await expect(page.locator('#relato')).toHaveValue(report);
    await capture(page, '04-alternativa-em-texto');

    await page.locator('#pa').fill('130x80');
    await page.locator('#dias').fill('30');
    const [registered] = await Promise.all([
      postResponse(page, '/api/acolhe/entrada'),
      page.locator('#enviar-entrada').click(),
    ]);
    expect(registered.ok()).toBe(true);
    const episode = await registered.json();
    expect(episode.prioridade).toBe('prioritario');
    expect(episode.erro_ia).toContain(reason);
    await expect(page.locator('#meu-cuidado')).toHaveAttribute('href', /^cuidado\.html#[\w-]{40,80}$/);
    await capture(page, '05-acolhimento-registrado');

    await page.goto(`${app}/fila.html`);
    await page.locator('#login-ubs').selectOption('UBS Demo Centro');
    await page.locator('#login-perfil').selectOption('enfermeiro');
    await page.locator('#login-pin').fill(process.env.E2E_PIN);
    await page.locator('#login-entrar').click();
    const row = page.locator(`[data-queue-link="${episode.id}"]`);
    await expect(row).toContainText('Aguardando revisão');
    await expect(row).toContainText('IA não leu');
    await capture(page, '06-fila-revisao-manual');
    await row.click();
    await expect(page.locator('#relato-mascarado')).toContainText(report);
    await expect(page.locator('#tarefas-acs')).toContainText('Ler o relato hoje');
    await capture(page, '07-relato-e-tarefa-da-enfermagem');
    expect(log.errors).toEqual([]);
  });
}
