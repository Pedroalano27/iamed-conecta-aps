const { expect } = require('@playwright/test');
const { postResponse } = require('./acolhimento');

const UBS = 'UBS Demo Centro';
const app = '/static/acolhe';
const patientName = 'Paciente Sintético F11';

function monitor(page, closingCall = () => false) {
  const errors = [];
  const allowed = [];
  let loginStarted = false;
  let queueProbe;
  let expectedProbeErrorUrl;
  let closedSignal;
  const match = (url, pattern) => url && pattern.test(new URL(url, page.url()).pathname);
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
    // Chromium também anuncia no console o 503 intencional do e-mail.
    if (allowed.some(({ path, status }) => match(msg.location().url, path) && msg.text().includes(`(${status}`))) return;
    errors.push({ text: msg.text(), url: msg.location().url });
  });
  page.on('response', response => {
    const url = new URL(response.url());
    const status = response.status();
    const request = response.request();
    if (status === 401 && request === queueProbe) {
      expectedProbeErrorUrl = url.href;
      return;
    }
    const patientSignal = url.origin === new URL(page.url()).origin && url.pathname === '/api/paciente/sinal';
    if (status === 409 && patientSignal && request.method() === 'GET' && closingCall() && !closedSignal) {
      // O primeiro poll após o encerramento pode receber o aviso terminal de sala fechada.
      closedSignal = response;
      return;
    }
    if (status === 401 || (status === 409 && patientSignal) ||
        (status >= 500 && !allowed.some(entry => entry.path.test(url.pathname) && entry.status === status))) {
      errors.push(`${status} ${request.method()} ${url.pathname}`);
    }
  });
  return {
    get errors() {
      // A mensagem de console pode chegar antes do evento da resposta HTTP.
      const probeIndex = errors.findIndex(error => expectedProbeErrorUrl && error.url === expectedProbeErrorUrl &&
        /^Failed to load resource:.*\b401\b/.test(error.text));
      const closedIndex = errors.findIndex(error => closedSignal && error.url === closedSignal.url() &&
        /^Failed to load resource:.*\b409\b/.test(error.text));
      return errors.filter((_, index) => index !== probeIndex && index !== closedIndex).map(error => error.text ?? error);
    },
    get closedSignal() { return closedSignal; },
    allow: (path, status) => allowed.push({ path, status }),
  };
}

async function createCase(request) {
  const questions = await request.get('/api/acolhe/perguntas');
  await expect(questions).toBeOK();
  const { alarmes } = await questions.json();
  const response = await request.post('/api/acolhe/entrada', { data: {
    consentimento: true,
    ubs: UBS,
    alarmes: Object.fromEntries(Object.keys(alarmes).map(id => [id, 'nao'])),
    pa_referida: '130x80',
    dias_desde_presencial: 30,
    relato: 'Quero renovar a receita de losartana.',
    identificacao: {
      nome: patientName,
      nascimento: '1968-05-14',
      sexo: 'nao_informado',
      email: 'acolheaps-f11@example.invalid',
      canal: 'email',
      quem_preenche: 'paciente',
    },
  } });
  await expect(response).toBeOK();
  const episode = await response.json();
  expect(episode.prioridade).toBe('programado');
  return episode.id;
}

async function loginDoctor(page, caseId) {
  await page.goto(`${app}/fila.html`);
  await page.locator('#login-ubs').selectOption(UBS);
  await page.locator('#login-perfil').selectOption('medico');
  await page.locator('#login-pin').fill(process.env.E2E_PIN);
  await page.locator('#login-entrar').click();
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

async function teleconsultation({ doctor, patient, baseURL, capture, expectNoSmtp, step }) {
  const doctorLog = monitor(doctor);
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
  await step('Abrir a sala, gerar link pessoal, esperar e admitir', async () => {
    caseId = await createCase(doctor.request);
    await loginDoctor(doctor, caseId);
    await openCall(doctor, patient, baseURL, capture);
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
  const privateNote = 'Nota interna de revisão do ensaio F11.';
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
    await expect(patientPlan).toBeHidden();
    await capture(doctor, '05-dois-rascunhos');
    await capture(patient, '06-paciente-aguarda-publicacao');
    const summaryText = doctor.locator('#resumo-consulta-texto');
    await summaryText.fill(`${await summaryText.inputValue()}\n${privateNote}`);
    await doctor.locator('#resumo-consulta-salvar').click();
    await expect(doctor.locator('#resumo-consulta-meta')).toContainText('Versão 2');
  });

  await step('Bloquear aprovação com [PENDENTE] e aprovar a versão revisada', async () => {
    const approve = doctor.locator('#orient-aprovar');
    const original = await draft.inputValue();
    await draft.fill(`${original}\n[PENDENTE] Conferir a redação.`);
    await doctor.locator('#declaracao').check();
    await expect(doctor.locator('#orient-restricao')).toBeVisible();
    await expect(approve).toBeDisabled();
    await capture(doctor, '07-aprovacao-bloqueada');

    approvedText = original.replace(/^.*\[PENDENTE\].*$/gmi, '').trim() + '\nTexto conferido no ensaio F11.';
    await draft.fill(approvedText);
    await doctor.locator('#orient-salvar').click();
    await expect(doctor.locator('#orient-estado')).toHaveText(/em revisão/i);
    await doctor.locator('#declaracao').check();
    await approve.click();
    await expect(doctor.locator('#aprovadas-texto')).toHaveText(approvedText);
    const refresh = patient.waitForResponse(r => new URL(r.url()).pathname === '/api/paciente/episodio');
    await patient.locator('#cuidado-atualizar').click();
    const episode = await (await refresh).json();
    expect(episode.orientacao).toBeNull();
    await expect(patientPlan).toBeHidden();
    await capture(doctor, '08-aprovado-ainda-nao-publicado');
  });

  await step('Publicar e conferir a orientação no mesmo link', async () => {
    if (expectNoSmtp) {
      const emailPath = /^\/api\/orientacoes\/[^/]+\/email$/;
      doctorLog.allow(emailPath, 503);
      const response = doctor.waitForResponse(r => r.request().method() === 'POST' && emailPath.test(new URL(r.url()).pathname));
      await doctor.locator('#orient-email').click();
      expect((await response).status()).toBe(503);
      await expect(doctor.locator('#aprovadas-mensagem')).toContainText(/e-mail não foi enviado.*SMTP/i);
      await capture(doctor, '09-publicado-smtp-indisponivel');
    } else {
      await doctor.locator('#orient-enviar').click();
    }
    await expect(patientPlan).toBeVisible({ timeout: 20000 });
    const lines = approvedText.split('\n').map(line => line.trim()).filter(Boolean)
      .map(line => /^[-•]/.test(line) ? line.replace(/^[-•]\s*/, '') : line.replace(/:$/, ''));
    await expect(patient.locator('#orientacao-texto > *')).toHaveText(lines);
    await expect(patient.locator('main')).not.toContainText(privateNote);
    await expect(patient.getByRole('heading', { name: /Resumo da consulta|Transcrição da consulta/i })).toHaveCount(0);
    await capture(patient, '10-orientacao-publicada');
  });

  await step('Check-in Piorei devolve o caso à fila ativa do médico', async () => {
    const queueResponse = doctor.waitForResponse(response =>
      response.request().method() === 'GET' && new URL(response.url()).pathname === '/api/acolhe/fila');
    await doctor.goto(`${app}/fila.html`);
    const activeQueue = await queueResponse;
    expect(activeQueue.ok()).toBe(true);
    expect((await activeQueue.json()).some(item => item.id === caseId)).toBe(false);
    await expect(doctor.locator('#fila-atualizada')).not.toBeEmpty();
    const row = doctor.locator(`[data-queue-link="${caseId}"]`);
    await expect(row).toHaveCount(0);

    const worse = patient.getByRole('button', { name: 'Piorei', exact: true });
    const [saved] = await Promise.all([postResponse(patient, '/api/paciente/checkin'), worse.click()]);
    expect(saved.ok()).toBe(true);
    expect(saved.request().postDataJSON()).toEqual({ resposta: 'piorou' });
    await expect(worse).toHaveAttribute('aria-pressed', 'true');
    await expect(patient.locator('#checkin-status')).toContainText('voltou para a fila');
    await expect(patient.locator('#checkin-alerta-192 a')).toHaveAttribute('href', 'tel:192');
    await capture(patient, '11-paciente-informa-piora');

    await doctor.locator('#atualizar-fila').click();
    await expect(row).toHaveClass(/\bprioritario\b/);
    await expect(row).toContainText('Aguardando revisão');
    await expect(row).toContainText('Check-in: piorou');
    await capture(doctor, '12-piora-reabre-caso-na-fila');
  });

  expect(audioBeforeConsent).toEqual([]);
  if (patientLog.closedSignal) {
    expect(await patientLog.closedSignal.json()).toEqual({ detail: 'A sala de vídeo está fechada.' });
  }
  expect(doctorLog.errors, 'Erros no navegador do médico').toEqual([]);
  expect(patientLog.errors, 'Erros no navegador do paciente').toEqual([]);
}

module.exports = { createCase, loginDoctor, monitor, openCall, teleconsultation };
