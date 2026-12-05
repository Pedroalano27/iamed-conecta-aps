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

test('O médico processa uma transcrição longa colada nas notas e confere a evidência final', async ({ page, baseURL }, info) => {
  test.skip(!isLocalTestServer(baseURL), 'Requer a IA determinística do servidor de teste F11.');
  const log = monitor(page);
  const { id: caseId } = await createCase(page.request);
  await loginStaff(page, 'medico');
  await page.locator(`[data-queue-link="${caseId}"]`).click();
  await page.getByRole('link', { name: 'Abrir teleconsulta e orientações' }).click();
  await expect(page).toHaveURL(new RegExp(`${app}/teleconsulta\\.html\\?id=${caseId}$`));

  const evidence = 'Passe na unidade em sete dias';
  const filler = 'Paciente: trouxe a caderneta. Médico: vamos conferir o registro desta consulta.\n';
  const transcript = `Transcrição longa de teste.\n${filler.repeat(190)}Médico: ${evidence}.`;
  expect(transcript.length).toBeGreaterThan(14500);
  expect(transcript.length).toBeLessThan(15500);
  await page.getByLabel('Notas do profissional (podem substituir a transcrição)').fill(transcript);
  const [generated] = await Promise.all([
    postResponse(page, `/api/acolhe/${caseId}/orientacoes`),
    page.getByRole('button', { name: 'Gerar rascunho de orientações' }).click(),
  ]);
  expect(generated.request().postDataJSON().notas_medico).toBe(transcript);
  expect(generated.ok()).toBe(true);
  expect((await generated.json()).itens).toContainEqual(expect.objectContaining({
    evidencia: evidence, segmento: 'n1', status: 'ok',
  }));
  await expect(page.locator('#orient-mensagem')).toContainText('Rascunho gerado e aberto para revisão');
  await expect(page.locator('#manual-painel')).toBeHidden();
  await expect(page.getByLabel('Texto final editável das orientações')).toHaveValue(new RegExp(evidence));
  const item = page.locator('#itens-orientacoes article').filter({ hasText: evidence });
  await item.getByText('Conferir trecho de origem', { exact: true }).click();
  await expect(item.locator('blockquote')).toHaveText(evidence);
  await page.screenshot({ path: info.outputPath('rascunho-da-transcricao-longa.png') });
  expect(log.errors).toEqual([]);
});

test('O retorno combinado na teleconsulta aparece no link do paciente', async ({ browser, page, baseURL }, info) => {
  const log = monitor(page);
  const { id: caseId, token_paciente: token } = await createCase(page.request);
  await loginStaff(page, 'medico');
  await page.locator(`[data-queue-link="${caseId}"]`).click();
  await page.getByRole('link', { name: 'Abrir teleconsulta e orientações' }).click();

  const { value, expectedDay } = await page.evaluate(() => {
    const date = new Date();
    date.setDate(date.getDate() + 1);
    date.setHours(14, 30, 0, 0);
    const local = new Date(date.getTime() - date.getTimezoneOffset() * 60000);
    return { value: local.toISOString().slice(0, 16), expectedDay: date.toLocaleDateString('pt-BR') };
  });
  const note = 'Nota reservada da equipe no ensaio F11.';
  const schedule = page.locator('#form-agendar');
  await schedule.getByLabel('Data e horário').fill(value);
  await schedule.getByLabel('Nota para a equipe (opcional)').fill(note);
  const [scheduled] = await Promise.all([
    postResponse(page, `/api/acolhe/${caseId}/checkin/agendar`),
    schedule.getByRole('button', { name: /Combinar check-in|Agendar retorno/ }).click(),
  ]);
  expect(scheduled.ok()).toBe(true);
  const { checkin_agendado: { quando: scheduledAt } } = await scheduled.json();
  expect(Date.parse(scheduledAt)).toBe(Date.parse(scheduled.request().postDataJSON().quando));
  await expect(page.locator('#agenda-mensagem')).toContainText(expectedDay);
  await page.screenshot({ path: info.outputPath('retorno-confirmado-pela-equipe.png') });

  const patientContext = await browser.newContext({ baseURL, serviceWorkers: 'block' });
  try {
    const patient = await patientContext.newPage();
    const patientLog = monitor(patient);
    await patient.goto(`${app}/cuidado.html#${token}`);
    const state = patient.locator('#estado-texto');
    await expect(state).toBeVisible();
    await expect(state).toContainText(expectedDay);
    await expect(patient.locator('main')).not.toContainText(note);
    await patient.screenshot({ path: info.outputPath('retorno-no-link-do-paciente.png') });
    expect(patientLog.errors).toEqual([]);
  } finally {
    await patientContext.close();
  }
  expect(log.errors).toEqual([]);
});

test('O paciente registra a pressão e a medida crítica devolve o caso à fila prioritária', async ({ browser, page, baseURL }, info) => {
  test.skip(!isLocalTestServer(baseURL), 'A publicação de preparo usa a IA determinística do servidor de teste F11.');
  const staffContext = await browser.newContext({ baseURL, serviceWorkers: 'block' });
  try {
    const staff = await staffContext.newPage();
    const staffLog = monitor(staff);
    const { id: caseId, token_paciente: token } = await createCase(staff.request);
    const queue = await loginStaff(staff, 'medico');
    const headers = { Authorization: await queue.request().headerValue('authorization') };

    // Prepara um caso concluído para exercitar o acompanhamento pelo link pessoal.
    const draft = await staff.request.post(`/api/acolhe/${caseId}/orientacoes`, { headers, data: {
      participantes_concordam: true,
      segmentos: [
        { id: 's9', falante: 'medico', texto: 'Passe na unidade em sete dias' },
        { id: 's11', falante: 'medico', texto: 'Dor no peito, falta de ar, boca torta ou fraqueza, liga 192' },
      ],
    } });
    await expect(draft).toBeOK();
    const { id: draftId, texto_atual: text } = await draft.json();
    await expect(await staff.request.post(`/api/orientacoes/${draftId}/aprovar`, { headers, data: {
      texto: text, declaracao: true, confirmacao_reforcada: true,
    } })).toBeOK();
    await expect(await staff.request.post(`/api/orientacoes/${draftId}/enviar`, { headers, data: {
      chave_idempotencia: `pa-f11-${caseId}`,
    } })).toBeOK();

    const log = monitor(page);
    await page.goto(`${app}/cuidado.html#${token}`);
    const measurements = page.getByRole('region', { name: 'Registrar pressão arterial em casa' });
    const input = measurements.getByLabel('Pressão medida (ex.: 130x80)');
    const submit = measurements.getByRole('button', { name: 'Salvar aferição' });
    const status = measurements.getByRole('status');
    const save = async value => {
      await input.fill(value);
      const [response] = await Promise.all([postResponse(page, '/api/paciente/medicoes'), submit.click()]);
      expect(response.ok()).toBe(true);
      return (await response.json()).medicao;
    };

    expect(await save('130x80')).toMatchObject({ alerta: 'normal' });
    await expect(status).toContainText('Aferição 130x80 mmHg registrada');
    await expect(status).not.toContainText(/equipe da UBS foi avisada|192/i);
    await expect(measurements.getByRole('listitem').filter({ hasText: '130x80' })).toContainText('dentro da faixa esperada');
    await page.screenshot({ path: info.outputPath('pressao-normal.png') });
    const afterNormal = await staff.request.get('/api/acolhe/fila', { headers });
    await expect(afterNormal).toBeOK();
    expect((await afterNormal.json()).some(item => item.id === caseId)).toBe(false);

    expect(await save('185x125')).toMatchObject({ alerta: 'prioritario' });
    await expect(status).toContainText('Aferição 185x125 mmHg registrada');
    await expect(status).toContainText(/a equipe da UBS foi avisada.*ligue 192 agora/i);
    await expect(measurements.getByRole('listitem').filter({ hasText: '185x125' })).toContainText('fora da faixa segura');
    await page.screenshot({ path: info.outputPath('pressao-critica-com-alerta.png') });

    await staff.reload();
    const row = staff.locator(`[data-queue-link="${caseId}"]`);
    await expect(row).toHaveClass(/\bprioritario\b/);
    await expect(row).toContainText('Aguardando revisão');
    await staff.screenshot({ path: info.outputPath('pressao-critica-na-fila.png') });

    // A equipe gera, na ficha do caso, o resumo longitudinal para a próxima consulta.
    await staff.goto(`${app}/caso.html?id=${encodeURIComponent(caseId)}`);
    const longitudinal = staff.getByRole('region', { name: /Acompanhamento longitudinal/ });
    await expect(longitudinal).toContainText('Evolução da pressão arterial');
    const [resumo] = await Promise.all([
      staff.waitForResponse(r => r.url().includes(`/api/acolhe/${caseId}/resumo-longitudinal`)),
      longitudinal.getByRole('button', { name: /Gerar resumo para a próxima consulta/ }).click(),
    ]);
    expect(resumo.ok()).toBe(true);
    await expect(longitudinal.getByRole('heading', { name: 'Resumo para a próxima consulta' })).toBeVisible();
    await expect(longitudinal).toContainText(/Síntese (redigida pela IA|montada por regras)/);
    await staff.screenshot({ path: info.outputPath('resumo-longitudinal.png') });
    expect(log.errors).toEqual([]);
    expect(staffLog.errors).toEqual([]);
  } finally {
    await staffContext.close();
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
