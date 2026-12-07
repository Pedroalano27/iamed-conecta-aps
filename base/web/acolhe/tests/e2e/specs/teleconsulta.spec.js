const { expect, test } = require('@playwright/test');
const { app, postResponse } = require('../acolhimento');
const { createCase, loginDoctor, loginStaff, monitor, openCall, patientEmail, teleconsultation } = require('../teleconsulta');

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
      fixtureServer: isLocalTestServer(baseURL),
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

test('O paciente retira a concordância e continua na chamada sem gravar', async ({ browser, page: doctor, baseURL }, info) => {
  test.skip(!isLocalTestServer(baseURL), 'Requer a mídia sintética do servidor de teste F11.');
  const doctorLog = monitor(doctor);
  const patientContext = await browser.newContext({ baseURL, serviceWorkers: 'block' });
  try {
    const patient = await patientContext.newPage();
    let closing = false;
    const patientLog = monitor(patient, () => closing);
    const capture = (page, name) => page.screenshot({ path: info.outputPath(`revogacao-${name}.png`) });
    const { id: caseId } = await createCase(doctor.request);
    const consultationPath = `/api/acolhe/${caseId}/consulta`;
    const audioPath = `${consultationPath}/audio`;
    const closePath = `${consultationPath}/encerrar`;
    doctor.on('request', request => {
      if (request.method() === 'POST' && new URL(request.url()).pathname === closePath) closing = true;
    });
    await loginDoctor(doctor, caseId);
    await openCall(doctor, patient, baseURL, capture);

    const audioUploaded = speaker => doctor.waitForResponse(response => {
      const url = new URL(response.url());
      return response.ok() && response.request().method() === 'POST' &&
        url.pathname === audioPath && url.searchParams.get('falante') === speaker;
    });
    await doctor.locator('#consulta-concordar-sim').click();
    const [doctorUpload] = await Promise.all([
      audioUploaded('medico'),
      audioUploaded('paciente'),
      patient.locator('#video-concordar-sim').click(),
    ]);
    const doctorBadge = doctor.locator('#video-transcricao-badge');
    const patientBadge = patient.locator('#video-transcricao-badge');
    await expect(doctorBadge).toBeVisible();
    await expect(patientBadge).toBeVisible();

    const revoke = patient.locator('#video-concordar-nao');
    const [revoked] = await Promise.all([
      postResponse(patient, '/api/paciente/consulta/concordancia'),
      revoke.click(),
    ]);
    expect(revoked.ok()).toBe(true);
    expect(revoked.request().postDataJSON()).toEqual({ concorda: false });
    expect(await revoked.json()).toMatchObject({
      concordancia_paciente: false, transcricao_ligada: false, sala_espera: 'admitido',
    });
    await expect(revoke).toHaveAttribute('aria-pressed', 'true');
    await expect(patient.locator('#video-concordancia-status')).toContainText('sem gravar o áudio');
    await expect(patientBadge).toBeHidden();
    await expect(doctorBadge).toBeHidden();
    await expect(doctor.locator('#consulta-gravacao-tempo')).toBeHidden();
    for (const page of [doctor, patient]) {
      await expect.poll(() => page.locator('video.vc-remote').evaluate(video =>
        video.srcObject?.getAudioTracks().some(track => track.readyState === 'live' && !track.muted),
      )).toBe(true);
    }
    await capture(patient, 'chamada-sem-transcricao');

    const headers = { Authorization: await doctorUpload.request().headerValue('authorization') };
    const rejected = await doctor.request.post(`${audioPath}?falante=medico&seq=1`, {
      headers: { ...headers, 'Content-Type': 'audio/webm' },
      data: Buffer.from('trilha-sintetica-pos-revogacao'),
    });
    expect(rejected.status()).toBe(409);
    expect(await rejected.json()).toMatchObject({ detail: expect.stringContaining('concordarem') });

    const [closed] = await Promise.all([
      postResponse(doctor, closePath),
      doctor.locator('#consulta-encerrar').click(),
    ]);
    expect(closed.status()).toBe(202);
    expect(await closed.json()).toMatchObject({
      estado: 'erro', erro: expect.stringContaining('a consulta não foi transcrita'),
    });
    await expect(doctor.locator('#consulta-progresso-texto')).toContainText('Siga com notas manuais');
    await doctor.locator('#consulta-resumo-manual').click();
    await expect(doctor.locator('#resumo-consulta-texto')).toBeFocused();
    await expect(patient.locator('#cuidado-pos-consulta')).toBeVisible();
    await capture(doctor, 'resumo-manual-apos-encerrar');

    const audit = await doctor.request.get('/api/auditoria', { headers });
    await expect(audit).toBeOK();
    const events = (await audit.json()).registros.filter(({ dados }) => dados.id === caseId);
    expect(events).toContainEqual(expect.objectContaining({
      evento: 'consulta_encerrada',
      dados: expect.objectContaining({ transcrever: false, motivo: 'sem_concordancia' }),
    }));
    expect(events.map(({ evento }) => evento)).not.toContain('transcricao_local');
    expect(doctorLog.errors).toEqual([]);
    expect(patientLog.errors).toEqual([]);
  } finally {
    await patientContext.close();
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

  const { value, expectedInstant, expectedDay } = await page.evaluate(() => {
    const date = new Date();
    date.setDate(date.getDate() + 1);
    date.setHours(14, 30, 0, 0);
    const local = new Date(date.getTime() - date.getTimezoneOffset() * 60000);
    return {
      value: local.toISOString().slice(0, 16),
      expectedInstant: date.getTime(),
      expectedDay: date.toLocaleDateString('pt-BR'),
    };
  });
  const note = 'Nota reservada da equipe no ensaio F11.';
  const schedule = page.locator('#form-agendar');
  const dateInput = schedule.locator('#checkin-data');
  const save = schedule.locator('#agendar-enviar');
  await expect(page.locator('#agendar-titulo')).toHaveText('Agendar retorno');
  await expect(dateInput).toHaveAccessibleName('Data e horário do retorno');
  await expect(save).toHaveAccessibleName('Agendar retorno');
  await dateInput.fill(value);
  await schedule.getByLabel('Nota para a equipe (opcional)').fill(note);
  const [scheduled] = await Promise.all([
    postResponse(page, `/api/acolhe/${caseId}/checkin/agendar`),
    save.click(),
  ]);
  expect(scheduled.ok()).toBe(true);
  expect(Date.parse(scheduled.request().postDataJSON().quando)).toBe(expectedInstant);
  const { checkin_agendado: { quando: scheduledAt } } = await scheduled.json();
  expect(Date.parse(scheduledAt)).toBe(expectedInstant);
  const confirmation = page.locator('#agenda-mensagem');
  await expect(confirmation).toContainText(/^Retorno agendado para /);
  await expect(confirmation).toContainText(expectedDay);
  await expect(confirmation).toContainText('14:30');
  await page.screenshot({ path: info.outputPath('retorno-confirmado-pela-equipe.png') });

  const patientContext = await browser.newContext({ baseURL, serviceWorkers: 'block' });
  let patientMessage;
  try {
    const patient = await patientContext.newPage();
    const patientLog = monitor(patient);
    const [response] = await Promise.all([
      patient.waitForResponse(response => new URL(response.url()).pathname === '/api/paciente/episodio'),
      patient.goto(`${app}/cuidado.html#${token}`),
    ]);
    expect(response.ok()).toBe(true);
    const episode = await response.json();
    expect(Date.parse(episode.proximo_checkin)).toBe(expectedInstant);
    expect(JSON.stringify(episode)).not.toContain(note);
    const state = patient.locator('#estado-texto');
    await expect(state).toBeVisible();
    await expect(state).toContainText(expectedDay);
    patientMessage = await state.innerText();
    await expect(patient.locator('main')).not.toContainText(note);
    await patient.screenshot({ path: info.outputPath('retorno-no-link-do-paciente.png') });
    expect(patientLog.errors).toEqual([]);
  } finally {
    await patientContext.close();
  }
  expect(log.errors).toEqual([]);

  const oldCopy = `A equipe combinou de saber como você está em ${expectedDay}.`;
  test.fail(patientMessage.includes(oldCopy), 'F11-02: o link do paciente ainda exibe a frase anterior para o retorno.');
  expect(patientMessage).toContain(`Seu retorno com a equipe está marcado para ${expectedDay}`);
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

    const [reopened] = await Promise.all([
      page.waitForResponse(response => response.request().method() === 'GET' &&
        new URL(response.url()).pathname === '/api/paciente/episodio'),
      page.reload(),
    ]);
    expect(reopened.ok()).toBe(true);
    expect((await reopened.json()).medicoes).toEqual([
      expect.objectContaining({ valor: '130x80', alerta: 'normal' }),
      expect.objectContaining({ valor: '185x125', alerta: 'prioritario' }),
    ]);
    await expect(measurements.getByRole('listitem')).toHaveText([
      /185x125.*fora da faixa segura/,
      /130x80.*dentro da faixa esperada/,
    ]);
    await measurements.scrollIntoViewIfNeeded();
    await page.screenshot({ path: info.outputPath('historico-de-pressao-apos-recarregar.png') });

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
