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

    if (mode === 'teto') {
      await test.step('O painel mantém os indicadores com o teto de IA atingido', async () => {
        const [indicators] = await Promise.all([
          page.waitForResponse(response => response.request().method() === 'GET' &&
            new URL(response.url()).pathname === '/api/painel'),
          page.goto(`${app}/painel.html`),
        ]);
        expect(indicators.ok()).toBe(true);
        const { custo_ia } = await indicators.json();
        expect(custo_ia).toMatchObject({
          escopo: 'instancia', estado: 'disponivel', teto_reais: '0', teto_atingido: true,
        });

        const diagnosisPath = '/api/painel/diagnostico';
        const [diagnosis] = await Promise.all([
          page.waitForResponse(response => response.request().method() === 'GET' &&
            new URL(response.url()).pathname === diagnosisPath),
          page.getByRole('tab', { name: 'Diagnóstico do território' }).click(),
        ]);
        expect(diagnosis.ok()).toBe(true);
        const numbersOnly = await diagnosis.json();
        expect(numbersOnly).toMatchObject({
          custo_ia: { teto_reais: custo_ia.teto_reais, teto_atingido: true },
          ia_disponivel: false, modo_somente_numeros: true, rascunho: null, publicado: null,
        });
        const territory = page.getByRole('tabpanel', { name: 'Diagnóstico do território' });
        await expect(territory.locator('#diag-teto-aviso')).toBeVisible();
        await expect(territory.locator('#diag-teto-aviso')).toContainText(reason);
        await expect(territory.locator('#diag-pa-meta-tabela').getByRole('row').nth(1)).toBeVisible();
        await expect(territory.getByRole('button', { name: 'Gerar diagnóstico e ações' })).toHaveCount(0);
        await expect(territory.locator('#diag-editor')).toBeHidden();
        await territory.locator('#diag-teto-aviso').scrollIntoViewIfNeeded();
        await capture(page, '08-painel-com-teto-de-ia-atingido');

        const headers = { Authorization: await diagnosis.request().headerValue('authorization') };
        const blocked = await page.request.post(`${diagnosisPath}/gerar`, { headers });
        expect(blocked.status()).toBe(503);
        expect(await blocked.json()).toMatchObject({ detail: expect.stringContaining(reason) });
        const unchanged = await page.request.get(diagnosisPath, { headers });
        await expect(unchanged).toBeOK();
        expect(await unchanged.json()).toMatchObject({
          ubs: numbersOnly.ubs,
          agregados: { acolheaps_ubs: numbersOnly.agregados.acolheaps_ubs },
          graficos: numbersOnly.graficos,
          custo_ia: { mes: { chamadas: custo_ia.mes.chamadas } },
          modo_somente_numeros: true, rascunho: null, publicado: null,
        });
      });
    }
    expect(log.errors).toEqual([]);
  });
}
