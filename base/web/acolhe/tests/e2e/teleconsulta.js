const { createHash } = require('node:crypto');
const { expect } = require('@playwright/test');
const { postResponse } = require('./acolhimento');

const UBS = 'UBS Demo Centro';
const app = '/static/acolhe';
const patientName = 'Paciente Sintético F11';
const patientEmail = 'acolheaps-f11@example.invalid';
const followUpAdvice = /marque (?:também )?uma consulta presencial na sua UBS/i;
const patientEpisodePath = '/api/paciente/episodio';
const patientQuestionPath = '/api/paciente/duvida';
const patientRatingPath = '/api/paciente/avaliacao';

function orientationHash(text) {
  const normalized = text.normalize('NFC').replace(/\s+/g, ' ').trim();
  return createHash('sha256').update(normalized, 'utf8').digest('hex');
}

async function expectPatientEpisode(response, orientation, ...privateTexts) {
  expect(response.ok()).toBe(true);
  expect(response.headers()['cache-control']).toMatch(/\bno-store\b/i);
  const episode = await response.json();
  expect(episode.orientacao).toEqual(orientation);
  for (const key of ['resumo_medico', 'segmentos', 'orientacoes_id', 'rascunho']) {
    expect(episode).not.toHaveProperty(key);
    expect(episode.consulta).not.toHaveProperty(key);
  }
  const publicData = JSON.stringify(episode);
  for (const text of privateTexts) expect(publicData).not.toContain(text);
}

function monitor(page, closingCall = () => false) {
  const errors = [];
  const allowed = [];
  const expectedConsole = [];
  let loginStarted = false;
  let queueProbe;
  let closedSignal;
  page.on('request', request => {
    const url = new URL(request.url());
    const pageUrl = new URL(page.url());
    if (url.origin !== pageUrl.origin) return;
    if (request.method() === 'POST' && url.pathname === '/api/login') loginStarted = true;
    if (!loginStarted && !queueProbe && pageUrl.pathname === `${app}/fila.html` &&
        request.method() === 'GET' && url.pathname === '/api/acolhe/fila' && !url.search &&
        !request.headers().authorization) {
      queueProbe = request;
    }
  });
  page.on('pageerror', error => errors.push(error.message));
  page.on('console', msg => {
    if (msg.type() !== 'error') return;
    errors.push({ text: msg.text(), url: msg.location().url });
  });
  page.on('response', response => {
    const url = new URL(response.url());
    const status = response.status();
    const request = response.request();
    if (status === 401 && request === queueProbe) {
      expectedConsole.push(response);
      return;
    }
    const patientSignal = url.origin === new URL(page.url()).origin && url.pathname === '/api/paciente/sinal';
    if (status === 409 && patientSignal && request.method() === 'GET' && closingCall() && !closedSignal) {
      // O primeiro poll após o encerramento pode receber o aviso terminal de sala fechada.
      // Leia o corpo antes que uma navegação descarte a resposta do Chromium.
      closedSignal = response.json().then(body => ({ body }), error => ({ error }));
      expectedConsole.push(response);
      return;
    }
    const expectedPost = allowed.find(entry => !entry.seen && request.method() === 'POST' &&
      url.origin === new URL(page.url()).origin && entry.path.test(url.pathname) && entry.status === status);
    if (expectedPost) {
      expectedPost.seen = true;
      expectedConsole.push(response);
      return;
    }
    if (status === 401 || (status === 409 && patientSignal) || status >= 500) {
      errors.push(`${status} ${request.method()} ${url.pathname}`);
    }
  });
  return {
    get errors() {
      // A mensagem de console pode chegar antes do evento da resposta HTTP.
      const matched = new Set();
      for (const response of expectedConsole) {
        const message = new RegExp(`^Failed to load resource:.*\\b${response.status()}\\b`);
        const index = errors.findIndex((error, i) => !matched.has(i) && error.url === response.url() && message.test(error.text));
        if (index !== -1) matched.add(index);
      }
      return errors.filter((_, index) => !matched.has(index)).map(error => error.text ?? error);
    },
    get closedSignal() { return closedSignal; },
    allow: (path, status) => allowed.push({ path, status }),
  };
}

async function createCase(request, { daysSinceVisit = 30 } = {}) {
  const questions = await request.get('/api/acolhe/perguntas');
  await expect(questions).toBeOK();
  const { alarmes } = await questions.json();
  const response = await request.post('/api/acolhe/entrada', { data: {
    consentimento: true,
    ubs: UBS,
    alarmes: Object.fromEntries(Object.keys(alarmes).map(id => [id, 'nao'])),
    pa_referida: '130x80',
    dias_desde_presencial: daysSinceVisit,
    relato: 'Quero renovar a receita de losartana.',
    identificacao: {
      nome: patientName,
      nascimento: '1968-05-14',
      sexo: 'nao_informado',
      email: patientEmail,
      canal: 'email',
      quem_preenche: 'paciente',
    },
  } });
  await expect(response).toBeOK();
  const episode = await response.json();
  expect(episode.prioridade).toBe('programado');
  return episode;
}

async function loginStaff(page, profile, ubs = UBS) {
  await page.goto(`${app}/fila.html`);
  await page.locator('#login-ubs').selectOption(ubs);
  await page.locator('#login-perfil').selectOption(profile);
  await page.locator('#login-pin').fill(process.env.E2E_PIN);
  const [queue] = await Promise.all([
    page.waitForResponse(async response => response.request().method() === 'GET' &&
      new URL(response.url()).pathname === '/api/acolhe/fila' &&
      Boolean(await response.request().headerValue('authorization'))),
    page.locator('#login-entrar').click(),
  ]);
  expect(queue.ok()).toBe(true);
  return queue;
}

async function loginDoctor(page, caseId) {
  await loginStaff(page, 'medico');
  await expect(page.locator(`[data-queue-link="${caseId}"]`)).toBeVisible();
  await page.goto(`${app}/teleconsulta.html?id=${encodeURIComponent(caseId)}`);
  await expect(page.locator('#video-abrir')).toBeVisible();
}

async function openCall(doctor, patient, baseURL, capture) {
  await doctor.locator('#video-abrir').click();
  await doctor.locator('#video-compartilhar').click();
  const link = doctor.locator('#video-link-paciente');
  await expect(link).toHaveValue(/\/static\/acolhe\/cuidado\.html#[\w-]{40,80}$/);
  const patientUrl = new URL(await link.inputValue());
  expect(patientUrl.origin).toBe(new URL(baseURL).origin);
  await patient.goto(patientUrl.href);
  await patient.locator('#video-entrar').click();
  await expect(patient.locator('#video-espera-box')).toBeVisible();
  await expect(patient.locator('video.vc-remote')).toHaveCount(0);
  await expect(doctor.locator('#consulta-espera-box')).toBeVisible();
  await capture(patient, '01-paciente-na-espera');
  await capture(doctor, '02-medico-pode-admitir');
  await doctor.locator('#consulta-admitir').click();
  await expect(patient.locator('#video-espera-box')).toBeHidden();
  for (const page of [doctor, patient]) {
    await expect.poll(() => page.locator('video.vc-remote').evaluate(video =>
      video.srcObject?.getAudioTracks().some(track => track.readyState === 'live' && !track.muted),
    ), { timeout: 20000 }).toBe(true);
  }
  return patientUrl;
}

async function assertEvidence(panel) {
  const evidence = panel.locator('details').filter({ has: panel.page().locator('blockquote') }).first();
  await evidence.locator('summary').click();
  const quote = (await evidence.locator('blockquote').innerText()).trim();
  expect(quote.length).toBeGreaterThan(0);
  const jump = evidence.getByRole('button', { name: 'Ver na transcrição' });
  const segment = await jump.getAttribute('data-ir-trecho');
  expect(segment).toMatch(/^s\d+$/);
  await jump.click();
  const source = panel.page().locator(`#seg-${segment}`);
  await expect(source).toBeFocused();
  expect((await source.innerText()).toLocaleLowerCase('pt-BR')).toContain(quote.toLocaleLowerCase('pt-BR'));
}

async function openCompletedRecord(page, caseId, approvedText) {
  await expect(page.locator('#fila-atualizada')).not.toBeEmpty();
  await expect(page.locator(`[data-queue-link="${caseId}"]`)).toHaveCount(0);
  await page.getByRole('link', { name: 'Acompanhamento', exact: true }).click();
  const caseLink = page.locator(`[data-followup-case="${caseId}"]`);
  await expect(page.locator('article').filter({ has: caseLink })).toContainText('Atendimento concluído');
  await caseLink.click();
  const record = page.getByRole('region', { name: 'Registro da teleconsulta e orientações enviadas' });
  await expect(record.getByText(approvedText, { exact: true })).toBeVisible();
  return record;
}

async function teleconsultation({ doctor, nurse, patient, baseURL, capture, fixtureServer, step }) {
  const doctorLog = monitor(doctor);
  const nurseLog = monitor(nurse);
  let closingCall = false;
  const patientLog = monitor(patient, () => closingCall);
  const audioBeforeConsent = [];
  const trackUploads = new Set();
  let secondConsentRequested = false;
  patient.on('request', request => {
    if (request.method() === 'POST' && new URL(request.url()).pathname === '/api/paciente/consulta/concordancia' &&
        request.postDataJSON()?.concorda === true) {
      secondConsentRequested = true;
    }
  });
  doctor.on('request', request => {
    const url = new URL(request.url());
    if (!url.pathname.endsWith('/consulta/audio')) return;
    if (!secondConsentRequested) audioBeforeConsent.push(url.searchParams.get('falante'));
  });
  doctor.on('response', response => {
    const url = new URL(response.url());
    if (response.ok() && url.pathname.endsWith('/consulta/audio')) trackUploads.add(url.searchParams.get('falante'));
  });

  let caseId;
  let intakeToken;
  const patientUrl = await step('Abrir a sala, gerar link pessoal, esperar e admitir', async () => {
    ({ id: caseId, token_paciente: intakeToken } = await createCase(doctor.request, { daysSinceVisit: 180 }));
    await loginDoctor(doctor, caseId);
    await expect(doctor.locator('#tele-resumo')).toContainText(/orientar acompanhamento presencial posterior/i);
    const generatedLink = await openCall(doctor, patient, baseURL, capture);
    expect(generatedLink.hash).not.toBe(`#${intakeToken}`);
    return generatedLink;
  });

  await step('Gravar as duas trilhas após dupla concordância', async () => {
    const doctorBadge = doctor.locator('#video-transcricao-badge');
    const patientBadge = patient.locator('#video-transcricao-badge');
    await expect(doctorBadge).toBeHidden();
    await expect(patientBadge).toBeHidden();
    await doctor.locator('#consulta-concordar-sim').click();
    await expect(doctor.locator('#consulta-concordancia-medico')).toContainText('concordou');
    await expect(doctorBadge).toBeHidden();
    await expect(patientBadge).toBeHidden();
    expect(audioBeforeConsent).toEqual([]);
    await patient.locator('#video-concordar-sim').click();
    await expect(doctorBadge).toBeVisible();
    await expect(patientBadge).toBeVisible();
    await expect.poll(() => [...trackUploads].sort(), { timeout: 20000 }).toEqual(['medico', 'paciente']);
    await capture(doctor, '03-gravando-duas-trilhas');
    await capture(patient, '04-paciente-transcricao-ligada');
  });

  const draft = doctor.locator('#orient-texto');
  const patientPlan = patient.locator('#cuidado-orientacao');
  const patientQuestions = patient.locator('#cuidado-duvidas');
  const patientHeaders = { 'X-Episodio': patientUrl.hash.slice(1) };
  const privateNote = 'Nota interna de revisão do ensaio F11.';
  const reviewedNote = 'Texto conferido no ensaio F11.';
  const finalEdit = 'Segunda revisão concluída no ensaio F11.';
  let savedSummary;
  let approvedText;
  await step('Encerrar e conferir as evidências dos dois rascunhos', async () => {
    const closePath = `/api/acolhe/${caseId}/consulta/encerrar`;
    doctor.on('request', request => {
      if (request.method() === 'POST' && new URL(request.url()).pathname === closePath) closingCall = true;
    });
    const [closed] = await Promise.all([postResponse(doctor, closePath), doctor.locator('#consulta-encerrar').click()]);
    expect(closed.status()).toBe(202);
    await expect(patient.locator('#cuidado-pos-consulta')).toBeVisible();
    const summary = doctor.locator('#resumo-consulta-painel');
    const plan = doctor.locator('#rascunho-painel');
    await expect(summary).toBeVisible({ timeout: 45000 });
    await expect(plan).toBeVisible({ timeout: 45000 });
    await assertEvidence(summary);
    await assertEvidence(plan.locator('#itens-orientacoes'));
    await expect(draft).toHaveValue(followUpAdvice);
    await expect(patientPlan).toBeHidden();
    await expect(patientQuestions).toBeHidden();
    await capture(doctor, '05-dois-rascunhos');
    await capture(patient, '06-paciente-aguarda-publicacao');
    const summaryText = doctor.locator('#resumo-consulta-texto');
    savedSummary = `${await summaryText.inputValue()}\n${privateNote}`;
    await summaryText.fill(savedSummary);
    await doctor.locator('#resumo-consulta-salvar').click();
    await expect(doctor.locator('#resumo-consulta-meta')).toContainText('Versão 2');
    const episode = await patient.request.get(patientEpisodePath, { headers: patientHeaders });
    await expectPatientEpisode(episode, null, privateNote);
  });

  const initialApproval = await step('Bloquear aprovação com [PENDENTE] e aprovar a versão revisada', async () => {
    const approve = doctor.locator('#orient-aprovar');
    const save = doctor.locator('#orient-salvar');
    const original = await draft.inputValue();
    const pendingText = `${original}\n[PENDENTE] Conferir a redação.`;
    await draft.fill(pendingText);
    await doctor.locator('#declaracao').check();
    await expect(doctor.locator('#orient-restricao')).toBeVisible();
    await expect(approve).toBeDisabled();
    await capture(doctor, '07-aprovacao-bloqueada');

    const pendingDraft = await step('Recusar a aprovação do rascunho com pendência também na API', async () => {
      const [saved] = await Promise.all([
        doctor.waitForResponse(response => response.request().method() === 'POST' &&
          /^\/api\/orientacoes\/[^/]+\/salvar$/.test(new URL(response.url()).pathname)),
        save.click(),
      ]);
      expect(saved.ok()).toBe(true);
      const { id, versao, texto_atual, aprovacao } = await saved.json();
      expect(texto_atual).toBe(pendingText);
      expect(aprovacao).toBeNull();
      const headers = { Authorization: await saved.request().headerValue('authorization') };
      const blocked = await doctor.request.post(`/api/orientacoes/${id}/aprovar`, {
        headers, data: { texto: pendingText, declaracao: true },
      });
      expect(blocked.status()).toBe(400);
      expect(await blocked.json()).toMatchObject({ detail: expect.stringMatching(/ainda há pendências no texto/i) });
      return { id, versao };
    });

    approvedText = original.replace(/^.*\[PENDENTE\].*$/gmi, '').trim() + `\n${reviewedNote}`;
    await draft.fill(approvedText);
    const draftPath = `/api/orientacoes/${pendingDraft.id}`;
    const [saved] = await Promise.all([postResponse(doctor, `${draftPath}/salvar`), save.click()]);
    expect(saved.ok()).toBe(true);
    expect(await saved.json()).toMatchObject({ versao: pendingDraft.versao + 1, texto_atual: approvedText });
    await expect(doctor.locator('#orient-estado')).toHaveText(/em revisão/i);
    await doctor.locator('#declaracao').check();
    const [approved] = await Promise.all([
      postResponse(doctor, `${draftPath}/aprovar`),
      approve.click(),
    ]);
    expect(approved.ok()).toBe(true);
    const { id, aprovacao } = await approved.json();
    expect(aprovacao).toMatchObject({ versao: pendingDraft.versao + 1, hash: orientationHash(approvedText) });
    const headers = { Authorization: await approved.request().headerValue('authorization') };
    await expect(doctor.locator('#aprovadas-texto')).toHaveText(approvedText);
    const [episode] = await Promise.all([
      patient.waitForResponse(response => new URL(response.url()).pathname === patientEpisodePath),
      patient.locator('#cuidado-atualizar').click(),
    ]);
    await expectPatientEpisode(episode, null, privateNote, reviewedNote);
    const question = await patient.request.post(patientQuestionPath, {
      headers: patientHeaders, data: { pergunta: 'Quando devo voltar à unidade?' },
    });
    expect(question.status()).toBe(409);
    expect(await question.json()).toMatchObject({ detail: expect.stringMatching(/orientações.*ainda não chegaram/i) });
    await expect(patientPlan).toBeHidden();
    await expect(patientQuestions).toBeHidden();
    await capture(doctor, '08-aprovado-ainda-nao-publicado');
    return { id, headers, ...aprovacao };
  });

  const finalApproval = await step('Editar após aprovar e exigir nova aprovação para publicar', async () => {
    const path = `/api/orientacoes/${initialApproval.id}`;
    const approvalPanel = doctor.locator('#aprovadas-painel');
    approvedText += `\n${finalEdit}`;
    await draft.fill(approvedText);
    await expect(approvalPanel).toBeHidden();
    await expect(doctor.locator('#declaracao')).not.toBeChecked();
    const [saved] = await Promise.all([postResponse(doctor, `${path}/salvar`), doctor.locator('#orient-salvar').click()]);
    expect(saved.ok()).toBe(true);
    expect(await saved.json()).toMatchObject({
      estado: 'em_revisao', versao: initialApproval.versao + 1, aprovacao: null, texto_atual: approvedText,
    });
    await expect(doctor.locator('#orient-mensagem')).toContainText('É necessária nova aprovação');
    await expect(doctor.locator('#orient-enviar')).toBeDisabled();
    await capture(doctor, '08-edicao-exige-nova-aprovacao');

    const blocked = await doctor.request.post(`${path}/enviar`, {
      headers: initialApproval.headers, data: { chave_idempotencia: 'publicacao-sem-reaprovar-f11' },
    });
    expect(blocked.status()).toBe(409);
    expect(await blocked.json()).toMatchObject({ detail: 'Só a versão aprovada pode ser enviada.' });
    const episode = await patient.request.get(patientEpisodePath, { headers: patientHeaders });
    await expectPatientEpisode(episode, null, privateNote, reviewedNote, finalEdit);

    await doctor.locator('#declaracao').check();
    const [approved] = await Promise.all([
      postResponse(doctor, `${path}/aprovar`), doctor.locator('#orient-aprovar').click(),
    ]);
    expect(approved.ok()).toBe(true);
    const { aprovacao } = await approved.json();
    expect(aprovacao).toMatchObject({ versao: initialApproval.versao + 1, hash: orientationHash(approvedText) });
    expect(aprovacao.hash).not.toBe(initialApproval.hash);
    await expect(approvalPanel.locator('#aprovadas-texto')).toHaveText(approvedText);
    return aprovacao;
  });

  await step('Abrir o link em uma sessão nova antes da publicação', async () => {
    const freshContext = await patient.context().browser().newContext({ baseURL, serviceWorkers: 'block' });
    try {
      const reopened = await freshContext.newPage();
      const log = monitor(reopened);
      const [episode] = await Promise.all([
        reopened.waitForResponse(response => response.request().method() === 'GET' &&
          new URL(response.url()).pathname === patientEpisodePath),
        reopened.goto(patientUrl.href),
      ]);
      await expectPatientEpisode(episode, null, privateNote, reviewedNote, finalEdit);
      await expect(reopened.locator('#cuidado-estado')).toBeVisible();
      await expect(reopened.locator('#cuidado-orientacao')).toBeHidden();
      await expect(reopened.locator('#cuidado-duvidas')).toBeHidden();
      await expect(reopened.locator('main')).not.toContainText(reviewedNote);
      await expect(reopened.locator('main')).not.toContainText(finalEdit);
      await capture(reopened, '08-link-reaberto-sem-orientacao');
      expect(log.errors).toEqual([]);
    } finally {
      await freshContext.close();
    }
  });

  const sendPath = `/api/orientacoes/${initialApproval.id}/enviar`;
  const emailPath = `/api/orientacoes/${initialApproval.id}/email`;
  const expectEmailBlocked = async versao => {
    const response = await doctor.request.post(emailPath, {
      headers: initialApproval.headers, data: { versao },
    });
    expect(response.status()).toBe(409);
    expect(await response.json()).toEqual({ detail: 'Publique esta versão das orientações antes de enviar o e-mail.' });
  };
  await step('Restringir a leitura dos rascunhos e a publicação ao médico da UBS do caso', async () => {
    const records = [
      { path: `/api/orientacoes/${initialApproval.id}`, field: 'texto_atual', text: approvedText },
      { path: `/api/acolhe/${caseId}/resumo-consulta`, field: 'texto_final', text: savedSummary },
    ];
    const restrictedRoutes = records.map(({ path }) => ({ method: 'GET', path }));
    restrictedRoutes.push({ method: 'POST', path: sendPath, data: { chave_idempotencia: 'publicacao-sem-permissao-f11' } });
    for (const { path, field, text } of records) {
      const staffResponse = await doctor.request.get(path, { headers: initialApproval.headers });
      await expect(staffResponse).toBeOK();
      expect(await staffResponse.json()).toMatchObject({ [field]: text });
    }
    for (const { method, path, data } of restrictedRoutes) {
      const patientResponse = await patient.request.fetch(path, { method, data, headers: patientHeaders });
      expect(patientResponse.status()).toBe(401);
      expect(await patientResponse.json()).toEqual({ detail: 'Entre com o perfil da equipe para ver esta tela.' });
    }

    const restrictedSessions = [
      { perfil: 'enfermeiro', ubs: UBS, status: 403, detail: 'Só o(a) médico(a) gera e aprova orientações.' },
      { perfil: 'medico', ubs: 'UBS Demo Norte', status: 404, detail: 'Caso não encontrado.' },
    ];
    for (const { perfil, ubs, status, detail } of restrictedSessions) {
      const login = await doctor.request.post('/api/login', { data: { perfil, ubs, pin: process.env.E2E_PIN } });
      await expect(login).toBeOK();
      const session = await login.json();
      expect(session).toMatchObject({ perfil, ubs });
      const headers = { Authorization: `Bearer ${session.token}` };
      for (const { method, path, data } of restrictedRoutes) {
        const response = await doctor.request.fetch(path, { method, data, headers, params: { ubs: UBS } });
        expect(response.status(), `${perfil} da ${ubs} em ${method} ${path}`).toBe(status);
        expect(await response.json()).toEqual({ detail });
      }
    }

    const episode = await patient.request.get(patientEpisodePath, { headers: patientHeaders });
    await expectPatientEpisode(episode, null, privateNote, reviewedNote, finalEdit);
    await expect(patientPlan).toBeHidden();
  });

  const rateOrientation = facilidade => patient.request.post(patientRatingPath, {
    headers: patientHeaders, data: { momento: 'orientacao', facilidade },
  });
  await step('Recusar avaliação de orientação aprovada que ainda não foi publicada', async () => {
    const blocked = await rateOrientation('facil');
    expect(blocked.status()).toBe(409);
    expect(await blocked.json()).toMatchObject({ detail: 'As orientações da consulta ainda não chegaram.' });
    const episode = await patient.request.get(patientEpisodePath, { headers: patientHeaders });
    await expect(episode).toBeOK();
    expect(await episode.json()).toMatchObject({ avaliacoes_respondidas: [] });
  });

  let failedSendKey;
  if (fixtureServer) {
    await step('Recusar e-mail para a versão aprovada antes de publicar', async () => {
      await expectEmailBlocked(finalApproval.versao);
    });
    failedSendKey = await step('Manter a orientação privada quando a primeira publicação falha', async () => {
      await doctor.route(url => url.pathname === sendPath, async route => {
        const data = route.request().postDataJSON();
        const response = await route.fetch({ postData: { ...data, simular_falha: true } });
        await route.fulfill({ response });
      }, { times: 1 });
      const publishButton = doctor.getByRole('button', { name: 'Publicar no Meu atendimento', exact: true });
      const [failed] = await Promise.all([postResponse(doctor, sendPath), publishButton.click()]);
      expect(failed.ok()).toBe(true);
      expect(await failed.json()).toMatchObject({ estado: 'falha_envio', versao: finalApproval.versao });
      const { chave_idempotencia } = failed.request().postDataJSON();
      expect(chave_idempotencia).toEqual(expect.any(String));
      await expect(doctor.locator('#aprovadas-mensagem')).toContainText('Falha ao publicar');
      await expect(publishButton).toBeEnabled();

      const queue = await doctor.request.get('/api/acolhe/fila', { headers: initialApproval.headers });
      await expect(queue).toBeOK();
      expect(await queue.json()).toContainEqual(expect.objectContaining({ id: caseId }));
      const episode = await patient.request.get(patientEpisodePath, { headers: patientHeaders });
      await expectPatientEpisode(episode, null, privateNote, reviewedNote, finalEdit);
      await expect(patientPlan).toBeHidden();
      await expect(patientQuestions).toBeHidden();
      await capture(doctor, '08-falha-publicacao-permite-tentar-novamente');
      return chave_idempotencia;
    });
  }

  const publication = await step('Publicar e conferir a orientação no mesmo link', async () => {
    const publishPath = /^\/api\/orientacoes\/([^/]+)\/enviar$/;
    const emailRoute = /^\/api\/orientacoes\/[^/]+\/email$/;
    const waitForPost = path => doctor.waitForResponse(response => response.request().method() === 'POST' &&
      path.test(new URL(response.url()).pathname));
    if (fixtureServer) doctorLog.allow(emailRoute, 503);
    const [published, emailResponse] = await Promise.all([
      waitForPost(publishPath),
      fixtureServer ? waitForPost(emailRoute) : null,
      doctor.locator(fixtureServer ? '#orient-email' : '#orient-enviar').click(),
    ]);
    expect(published.ok()).toBe(true);
    if (fixtureServer) {
      expect(published.request().postDataJSON()).toEqual({
        chave_idempotencia: failedSendKey, simular_falha: false,
      });
    }
    const receipt = await published.json();
    const { estado, versao } = receipt;
    expect(estado).toBe('enviado');
    expect(versao).toBe(finalApproval.versao);
    expect(receipt.quando).toEqual(expect.any(String));
    const [, draftId] = new URL(published.url()).pathname.match(publishPath);
    expect(draftId).toBe(initialApproval.id);
    if (emailResponse) {
      expect(emailResponse.status()).toBe(503);
      expect(new URL(emailResponse.url()).pathname).toBe(emailPath);
      expect(emailResponse.request().postDataJSON()).toEqual({ versao });
      await expect(doctor.locator('#aprovadas-mensagem')).toContainText(
        /orientações já estão no link do paciente.*e-mail não foi enviado.*SMTP/i,
      );
      await capture(doctor, '09-publicado-smtp-indisponivel');
    }
    await expect(patientPlan).toBeVisible({ timeout: 20000 });
    await expect(patientQuestions).toBeVisible();
    const announcement = patient.getByRole('status').and(patient.locator('#cuidado-pos-consulta'));
    await expect(announcement).toBeVisible();
    await expect(announcement).toHaveText('As orientações da sua consulta chegaram logo abaixo.');
    await expect(announcement).toHaveAttribute('aria-live', 'polite');
    await expect(patientPlan.getByRole('heading', { name: 'Orientações da sua consulta' })).toBeFocused();
    const lines = approvedText.split('\n').map(line => line.trim()).filter(Boolean)
      .map(line => /^[-•]/.test(line) ? line.replace(/^[-•]\s*/, '') : line.replace(/:$/, ''));
    await expect(patient.locator('#orientacao-texto > *')).toHaveText(lines);
    await expect(patientPlan).toContainText(followUpAdvice);
    await expect(patient.locator('main')).not.toContainText(privateNote);
    await expect(patient.getByRole('heading', { name: /Resumo da consulta|Transcrição da consulta/i })).toHaveCount(0);
    await capture(patient, '10-orientacao-publicada');

    return { path: new URL(published.url()).pathname, data: published.request().postDataJSON(), receipt };
  });

  if (fixtureServer) {
    await step('Recusar e-mail para a versão anterior à publicada', async () => {
      await expectEmailBlocked(initialApproval.versao);
    });
  }

  await step('Abrir o link original do acolhimento em uma sessão nova após a publicação', async () => {
    const freshContext = await patient.context().browser().newContext({ baseURL, serviceWorkers: 'block' });
    try {
      const reopened = await freshContext.newPage();
      const log = monitor(reopened);
      const originalUrl = new URL(`${app}/cuidado.html#${intakeToken}`, baseURL);
      const [episode] = await Promise.all([
        reopened.waitForResponse(response => response.request().method() === 'GET' &&
          new URL(response.url()).pathname === patientEpisodePath),
        reopened.goto(originalUrl.href),
      ]);
      expect(await episode.request().headerValue('x-episodio')).toBe(intakeToken);
      originalUrl.hash = '';
      await expect(reopened).toHaveURL(originalUrl.href);
      await expectPatientEpisode(episode, { texto: approvedText, quando: publication.receipt.quando }, privateNote);
      await expect(reopened.locator('#cuidado-orientacao')).toBeVisible();
      await expect(reopened.locator('#orientacao-texto')).toContainText(finalEdit);
      await expect(reopened.locator('main')).not.toContainText(privateNote);
      await capture(reopened, '10-link-original-com-orientacao');
      expect(log.errors).toEqual([]);
    } finally {
      await freshContext.close();
    }
  });

  await step('Contar apenas a primeira avaliação da orientação publicada', async () => {
    const readRatings = async () => {
      const response = await doctor.request.get('/api/painel', { headers: initialApproval.headers });
      await expect(response).toBeOK();
      return (await response.json()).adesao.facilidade_paciente;
    };
    const before = await readRatings();
    const rating = await rateOrientation('facil');
    await expect(rating).toBeOK();
    expect(await rating.json()).toEqual({ ok: true });
    const after = await readRatings();
    expect(after.orientacao.respostas).toBe(before.orientacao.respostas + 1);
    expect(after.acolhimento).toEqual(before.acolhimento);
    await expect(await rateOrientation('dificil')).toBeOK();
    expect(await readRatings()).toEqual(after);

    const episode = await patient.request.get(patientEpisodePath, { headers: patientHeaders });
    await expect(episode).toBeOK();
    expect(await episode.json()).toMatchObject({
      orientacao: { texto: approvedText, quando: publication.receipt.quando },
      avaliacoes_respondidas: ['orientacao'],
    });
  });

  const alarmQuestion = 'Estou com falta de ar agora, o que faço?';
  if (fixtureServer) {
    const chat = patientQuestions.getByRole('region', { name: 'Dúvidas sobre as orientações' });
    await step('Tirar uma dúvida e conferir a fonte na orientação publicada', async () => {
      const question = 'Quando devo voltar à UBS?';
      const excerpt = 'Passe na unidade em sete dias';
      const [reply] = await Promise.all([
        postResponse(patient, patientQuestionPath),
        patientQuestions.getByRole('button', { name: question, exact: true }).click(),
      ]);
      expect(reply.request().postDataJSON()).toEqual({ pergunta: question, historico: [] });
      expect(reply.ok()).toBe(true);
      const { resposta, trecho } = await reply.json();
      expect(resposta).toBe('Volte à unidade em sete dias.');
      expect(trecho).toBe(excerpt);
      await expect(patientPlan).toContainText(excerpt);
      await expect(chat.getByText(resposta, { exact: true })).toBeVisible();
      await expect(chat.getByText(`Está nas suas orientações: “${excerpt}”`, { exact: true })).toBeVisible();
      await expect(patientQuestions.locator('#duvidas-anuncio')).toContainText(`Está nas suas orientações: ${excerpt}`);
      await capture(patient, '10-duvida-com-trecho-da-orientacao');
    });

    await step('Encaminhar à UBS quando a resposta não tem fonte na orientação', async () => {
      const question = 'O estacionamento da UBS fica aberto aos domingos?';
      await patientQuestions.getByLabel('Ou escreva outra dúvida').fill(question);
      const [reply] = await Promise.all([
        postResponse(patient, patientQuestionPath),
        patientQuestions.getByRole('button', { name: 'Perguntar', exact: true }).click(),
      ]);
      expect(reply.request().postDataJSON().pergunta).toBe(question);
      expect(reply.ok()).toBe(true);
      const result = await reply.json();
      expect(result).toMatchObject({ trecho: null, fora_do_texto: true, bloqueada: 'sem_trecho', alarme: false });
      expect(result.resposta).toContain('Pergunte à equipe da UBS.');
      const fallback = chat.locator('.chat-assistente').filter({ hasText: result.resposta });
      await expect(fallback).toBeVisible();
      await expect(fallback.getByText(/Está nas suas orientações/)).toHaveCount(0);
      await expect(chat).not.toContainText('O estacionamento da UBS abre aos domingos.');
      await expect(patientQuestions.locator('#duvidas-anuncio')).toHaveText(`Assistente da UBS: ${result.resposta}`);
      await capture(patient, '10-duvida-fora-da-orientacao');
    });

    await step('Ao relatar um alarme atual no tira-dúvidas, receber o atalho para o 192', async () => {
      const heading = patient.getByRole('heading', { name: 'Ligue 192 agora', exact: true });
      await expect(heading).toBeHidden();
      const input = patientQuestions.getByLabel('Ou escreva outra dúvida');
      await input.fill(alarmQuestion);
      const [reply] = await Promise.all([postResponse(patient, patientQuestionPath), input.press('Enter')]);
      expect(reply.request().postDataJSON().pergunta).toBe(alarmQuestion);
      expect(reply.ok()).toBe(true);
      const result = await reply.json();
      expect(result).toMatchObject({ origem: 'regra', alarme: true, trecho: null });
      expect(result.resposta).toMatch(/ligue 192 agora/i);
      await expect(heading).toBeVisible();
      await expect(heading).toBeFocused();
      await expect(patient.locator('#cuidado-alerta').getByRole('link', { name: 'Ligar para 192' }))
        .toHaveAttribute('href', 'tel:192');
      await expect(chat.getByText(result.resposta, { exact: true })).toBeVisible();
      await expect(patientQuestions.locator('#duvidas-anuncio')).toHaveText(`Assistente da UBS: ${result.resposta}`);
      await capture(patient, '10-alarme-no-tira-duvidas');
    });
  }

  await step('Consultar o registro concluído e verificar que a sala não reabre', async () => {
    const queueResponse = doctor.waitForResponse(response =>
      response.request().method() === 'GET' && new URL(response.url()).pathname === '/api/acolhe/fila');
    await doctor.goto(`${app}/fila.html`);
    const activeQueue = await queueResponse;
    expect(activeQueue.ok()).toBe(true);
    expect((await activeQueue.json()).some(item => item.id === caseId)).toBe(false);
    const nurseQueue = await loginStaff(nurse, 'enfermeiro');
    expect((await nurseQueue.json()).some(item => item.id === caseId)).toBe(false);

    const nurseRecord = await openCompletedRecord(nurse, caseId, approvedText);
    await expect(nurseRecord).not.toContainText(privateNote);
    await capture(nurse, '11-registro-concluido-enfermagem');
    const doctorRecord = await openCompletedRecord(doctor, caseId, approvedText);
    await expect(doctorRecord.getByText(savedSummary, { exact: true })).toBeVisible();
    await doctor.getByRole('link', { name: 'Ver registro da teleconsulta' }).click();
    await expect(doctor.locator('#video-status')).toContainText('Teleconsulta concluída');
    await expect(doctor.locator('#video-abrir')).toBeHidden();
    await expect(doctor.locator('#video-abrir-jitsi')).toBeHidden();
    await expect(doctor.locator('#resumo-consulta-texto')).toHaveValue(savedSummary);
    await expect(doctor.locator('#aprovadas-texto')).toHaveText(approvedText);
    await capture(doctor, '12-registro-concluido-medico');

    const headers = { Authorization: await activeQueue.request().headerValue('authorization') };
    const blocked = await doctor.request.post(`/api/acolhe/${caseId}/sala`, { headers });
    expect(blocked.status()).toBe(409);
    expect(await blocked.json()).toMatchObject({ detail: expect.stringMatching(/atendimento já foi concluído/i) });

    await step('Conferir a revisão e o descarte de áudio na auditoria sem conteúdo clínico', async () => {
      const audit = await doctor.request.get('/api/auditoria', { headers });
      await expect(audit).toBeOK();
      const { registros } = await audit.json();
      const events = registros.filter(({ dados }) =>
        dados.id === caseId || dados.episodio === caseId || dados.rascunho === initialApproval.id);
      for (const speaker of ['medico', 'paciente']) {
        expect(events).toContainEqual(expect.objectContaining({
          evento: 'transcricao_local',
          dados: expect.objectContaining({ falante: speaker, audio_descartado: true, segmentos: expect.any(Number) }),
        }));
      }
      expect(events).toContainEqual(expect.objectContaining({ evento: 'resumo_consulta_salvo' }));
      expect(events.filter(({ evento }) => evento === 'aprovacao_invalidada')).toEqual([
        expect.objectContaining({ dados: expect.objectContaining({ rascunho: initialApproval.id, versao: initialApproval.versao }) }),
      ]);
      expect(events.filter(({ evento }) => ['orientacao_publicada', 'orientacao_vista'].includes(evento))
        .map(({ evento, dados }) => [evento, dados.versao])).toEqual([
        ['orientacao_publicada', finalApproval.versao],
        ['orientacao_vista', finalApproval.versao],
      ]);
      const auditText = JSON.stringify(events);
      for (const privateValue of [
        patientName, patientEmail, intakeToken, patientHeaders['X-Episodio'], privateNote, reviewedNote, finalEdit,
      ]) {
        expect(auditText).not.toContain(privateValue);
      }
      expect(auditText).not.toMatch(/losartana|passe na unidade em sete dias/i);
      if (fixtureServer) {
        expect(events.map(event => event.evento)).not.toContain('orientacao_email_enviado');
        expect(events).toContainEqual(expect.objectContaining({
          evento: 'duvida_paciente',
          dados: expect.objectContaining({ versao: finalApproval.versao, origem: 'regra', alarme: true }),
        }));
        expect(auditText).not.toContain(alarmQuestion);
      }
    });
  });

  await step('Check-in Piorei devolve o caso à fila ativa do médico', async () => {
    const worse = patient.getByRole('button', { name: 'Piorei', exact: true });
    const [saved] = await Promise.all([postResponse(patient, '/api/paciente/checkin'), worse.click()]);
    expect(saved.ok()).toBe(true);
    expect(saved.request().postDataJSON()).toEqual({ resposta: 'piorou' });
    await expect(worse).toHaveAttribute('aria-pressed', 'true');
    await expect(patient.locator('#checkin-status')).toContainText('voltou para a fila');
    await expect(patient.locator('#checkin-alerta-192 a')).toHaveAttribute('href', 'tel:192');
    await capture(patient, '13-paciente-informa-piora');

    await patient.reload();
    await expect(worse).toHaveAttribute('aria-pressed', 'true');
    await expect(patient.locator('#checkin-status')).toContainText('“Piorei”');
    await expect(patient.locator('#orientacao-texto')).toContainText(finalEdit);
    await expect(patient.locator('#checkin-alerta-192 a')).toBeVisible();
    await capture(patient, '13b-piora-e-orientacao-apos-recarregar');

    await doctor.goto(`${app}/fila.html`);
    const row = doctor.locator(`[data-queue-link="${caseId}"]`);
    await expect(row).toHaveClass(/\bprioritario\b/);
    await expect(row).toContainText('Aguardando revisão');
    await expect(row).toContainText('Check-in: piorou');
    await capture(doctor, '14-piora-reabre-caso-na-fila');

    const [repeated] = await Promise.all([postResponse(patient, '/api/paciente/checkin'), worse.click()]);
    expect(repeated.ok()).toBe(true);
    await expect(patient.locator('#checkin-status')).toContainText('voltou para a fila');
    await row.click();
    const tasks = doctor.locator('#tarefas-acs li').filter({ hasText: 'Check-in: piorou.' });
    await expect(tasks).toHaveCount(1);
    await expect(tasks).toContainText('Para: Enfermagem');
    await tasks.scrollIntoViewIfNeeded();
    await capture(doctor, '15-tarefa-unica-apos-nova-resposta');
  });

  await step('Repetir o envio anterior sem retirar da fila o caso reaberto por piora', async () => {
    const retry = await doctor.request.post(publication.path, {
      headers: initialApproval.headers, data: publication.data,
    });
    await expect(retry).toBeOK();
    expect(await retry.json()).toEqual(publication.receipt);
    const episode = await patient.request.get(patientEpisodePath, { headers: patientHeaders });
    await expectPatientEpisode(episode, { texto: approvedText, quando: publication.receipt.quando }, privateNote);

    const audit = await doctor.request.get('/api/auditoria', { headers: initialApproval.headers });
    await expect(audit).toBeOK();
    const { registros } = await audit.json();
    const draftEvents = registros.filter(({ dados }) => dados.rascunho === initialApproval.id);
    expect(draftEvents.filter(({ evento }) => evento === 'orientacao_publicada')).toEqual([
      expect.objectContaining({
        dados: expect.objectContaining({ versao: finalApproval.versao, hash: finalApproval.hash.slice(0, 16) }),
      }),
    ]);
    const sendEvents = draftEvents.filter(({ evento }) => evento.startsWith('envio_') || evento === 'orientacao_publicada');
    const expectedOrder = [
      ...(fixtureServer ? ['envio_tentativa', 'envio_falha'] : []),
      'envio_tentativa', 'envio_sucesso', 'orientacao_publicada',
    ];
    expect(sendEvents.map(({ evento, dados }) => [evento, dados.versao]))
      .toEqual(expectedOrder.map(event => [event, finalApproval.versao]));

    await doctor.goto(`${app}/fila.html`);
    const row = doctor.locator(`[data-queue-link="${caseId}"]`);
    await expect(row).toHaveClass(/\bprioritario\b/);
    await expect(row).toContainText('Check-in: piorou');
    await capture(doctor, '16-fila-preserva-piora-apos-reenvio');
  });

  expect(audioBeforeConsent).toEqual([]);
  if (patientLog.closedSignal) {
    const { body, error } = await patientLog.closedSignal;
    if (error) throw error;
    expect(body).toEqual({ detail: 'A sala de vídeo está fechada.' });
  }
  expect(doctorLog.errors, 'Erros no navegador do médico').toEqual([]);
  expect(nurseLog.errors, 'Erros no navegador da enfermagem').toEqual([]);
  expect(patientLog.errors, 'Erros no navegador do paciente').toEqual([]);
}

module.exports = { createCase, loginDoctor, loginStaff, monitor, openCall, patientEmail, teleconsultation };
