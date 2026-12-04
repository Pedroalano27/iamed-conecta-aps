const { expect, test } = require('@playwright/test');
const { app, openQuestionnaire, postResponse, recordApiWrites } = require('../acolhimento');
const { monitor } = require('../teleconsulta');

const center = 'UBS Demo Centro';
const north = 'UBS Demo Norte';
const queuePath = '/api/acolhe/fila';

async function createQueueCase(request, ubs, pressure = '130x80') {
  const questions = await request.get('/api/acolhe/perguntas');
  await expect(questions).toBeOK();
  const { alarmes } = await questions.json();
  const creation = await request.post('/api/acolhe/entrada', { data: {
    ubs,
    consentimento: true,
    alarmes: Object.fromEntries(Object.keys(alarmes).map(id => [id, 'nao'])),
    pa_referida: pressure,
    dias_desde_presencial: 30,
  } });
  await expect(creation).toBeOK();
  const episode = await creation.json();
  expect(episode.ubs).toBe(ubs);
  return episode.id;
}

function getResponse(page, path) {
  return page.waitForResponse(response => response.request().method() === 'GET' &&
    new URL(response.url()).pathname === path);
}

async function enterQueue(page, ubs) {
  await page.goto(`${app}/fila.html`);
  await page.locator('#login-ubs').selectOption(ubs);
  await page.locator('#login-perfil').selectOption('enfermeiro');
  await page.locator('#login-pin').fill(process.env.E2E_PIN);
  const [response] = await Promise.all([getResponse(page, queuePath), page.locator('#login-entrar').click()]);
  expect(response.ok()).toBe(true);
  return response;
}

test('5. A fila e a revisão respeitam a UBS da sessão', async ({ page }, info) => {
  const log = monitor(page);
  const localId = await createQueueCase(page.request, center);
  const otherId = await createQueueCase(page.request, north);
  const queue = await enterQueue(page, center);
  await expect(page.locator(`[data-queue-link="${localId}"]`)).toBeVisible();
  await expect(page.locator(`[data-queue-link="${otherId}"]`)).toHaveCount(0);
  await page.screenshot({ path: info.outputPath('01-fila-ubs-centro.png') });

  const headers = { Authorization: await queue.request().headerValue('authorization') };
  const requestedNorth = await page.request.get(queuePath, { headers, params: { ubs: north } });
  await expect(requestedNorth).toBeOK();
  const rows = await requestedNorth.json();
  expect(rows.map(row => row.id)).toContain(localId);
  expect(rows.map(row => row.id)).not.toContain(otherId);
  expect([...new Set(rows.map(row => row.ubs))]).toEqual([center]);

  const otherCase = await page.request.get(`/api/acolhe/${otherId}`, { headers, params: { ubs: north } });
  expect(otherCase.status()).toBe(404);
  expect(log.errors).toEqual([]);
});

test('6. Os números do painel correspondem à fila da enfermagem', async ({ page }, info) => {
  const log = monitor(page);
  const scheduledId = await createQueueCase(page.request, center);
  const priorityId = await createQueueCase(page.request, center, '181x121');
  const queueResponse = await enterQueue(page, center);
  const queue = await queueResponse.json();
  const pending = queue.filter(row => row.status === 'aguardando_revisao');
  expect(pending).toEqual(expect.arrayContaining([
    expect.objectContaining({ id: scheduledId, prioridade: 'programado' }),
    expect.objectContaining({ id: priorityId, prioridade: 'prioritario' }),
  ]));
  await expect(page.locator(`[data-queue-link="${scheduledId}"]`)).toBeVisible();
  await expect(page.locator(`[data-queue-link="${priorityId}"]`)).toBeVisible();
  await page.screenshot({ path: info.outputPath('01-fila-enfermagem.png') });

  const [panel] = await Promise.all([getResponse(page, '/api/painel'), page.goto(`${app}/painel.html`)]);
  expect(panel.ok()).toBe(true);
  await expect(page.locator('#painel-conteudo')).toBeVisible();
  await expect(page.locator('#painel-periodo')).toContainText(center);
  const metric = (section, label) => page.locator(`#painel-${section} .painel-numero`)
    .filter({ has: page.getByText(label, { exact: true }) }).locator('strong');
  await expect(metric('acesso', 'acolhimentos digitais')).toHaveText(String(queue.length));
  await expect(metric('equipe', 'aguardando revisão agora')).toHaveText(String(pending.length));
  for (const priority of ['programado', 'prioritario']) {
    const count = pending.filter(row => row.prioridade === priority).length;
    const link = page.locator(`#painel-espera a[href="fila.html?prioridade=${priority}"]`);
    await expect(link).toHaveText(`${count} ${count === 1 ? 'caso' : 'casos'} · ver na fila`);
  }
  await page.locator('#painel-equipe').scrollIntoViewIfNeeded();
  await page.screenshot({ path: info.outputPath('02-totais-painel.png') });
  expect(log.errors).toEqual([]);
});

test('O pedido de ligação chega à enfermagem sem passar pela conversa com IA', async ({ page }, info) => {
  const log = monitor(page);
  const writes = recordApiWrites(page);
  const phone = '00900000000';
  const [firstQuestion] = await openQuestionnaire(page, undefined, { phone });
  await expect(page.locator('#pergunta-titulo')).toHaveText(firstQuestion.texto);
  await page.locator('[data-resposta="nao"]').click();
  await page.getByRole('button', { name: 'Opções e ajuda' }).click();
  const callback = page.getByRole('button', { name: 'Prefiro que a equipe me ligue' });
  const dialog = page.getByRole('dialog', { name: 'Prefere que a equipe ligue para você?' });
  await callback.click();
  await expect(dialog).toBeVisible();
  await page.screenshot({ path: info.outputPath('01-confirmar-pedido-de-ligacao.png') });
  await dialog.getByRole('button', { name: 'Voltar', exact: true }).click();
  await expect(dialog).toBeHidden();
  await expect(callback).toBeFocused();
  expect(writes).toEqual([]);

  await callback.click();
  const [saved] = await Promise.all([
    postResponse(page, '/api/acolhe/entrada'),
    dialog.getByRole('button', { name: 'Sim, quero que me liguem' }).click(),
  ]);
  expect(saved.ok()).toBe(true);
  const payload = saved.request().postDataJSON();
  expect(payload).toMatchObject({
    pedido_humano: true,
    alarmes: { [firstQuestion.id]: 'nao' },
    relato: '', conversa: [],
  });
  expect(payload.identificacao.celular.replace(/\D/g, '')).toBe(phone);
  const episode = await saved.json();
  await expect(page.locator('#resposta-conteudo')).toContainText('Seu pedido de atendimento humano foi registrado');
  await expect(page.locator('#meu-cuidado')).toBeVisible();
  expect(writes).toEqual(['/api/acolhe/entrada']);
  await page.screenshot({ path: info.outputPath('02-pedido-de-ligacao-registrado.png') });

  await enterQueue(page, episode.ubs);
  const row = page.locator(`[data-queue-link="${episode.id}"]`);
  await expect(row).toContainText('Pediu atendimento humano');
  await row.click();
  const task = page.locator('#tarefas-acs li').filter({ hasText: 'Pediu atendimento humano: ligar e fazer o acolhimento' });
  await expect(task).toContainText('Para: Enfermagem');
  await task.scrollIntoViewIfNeeded();
  await page.screenshot({ path: info.outputPath('03-tarefa-de-ligacao-na-ubs.png') });
  expect(log.errors).toEqual([]);
});
