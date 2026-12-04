const { expect, test } = require('@playwright/test');
const { setTimeout: wait } = require('node:timers/promises');
const { createCase, loginDoctor, monitor, openCall } = require('../teleconsulta');

const measurementMs = 60000;

function instrumentPeer({ audioOnly }) {
  if (audioOnly) {
    const media = navigator.mediaDevices;
    const getUserMedia = media.getUserMedia.bind(media);
    media.getUserMedia = constraints => constraints.video
      ? Promise.reject(new DOMException('Câmera ausente no ensaio', 'NotFoundError'))
      : getUserMedia(constraints);
  }
  window.e2ePeers = [];
  const Peer = window.RTCPeerConnection;
  window.RTCPeerConnection = class extends Peer {
    constructor(...args) {
      super(...args);
      window.e2ePeers.push(this);
    }
  };
}

async function sample(page) {
  return page.evaluate(async () => {
    const connection = window.e2ePeers.find(peer => peer.connectionState === 'connected');
    if (!connection) throw new Error('Nenhuma conexão WebRTC ativa para medir.');
    const totals = { sent: 0, received: 0, videoSent: 0, videoReceived: 0 };
    const stats = await connection.getStats();
    for (const report of stats.values()) {
      if (report.type === 'outbound-rtp') {
        const bytes = report.bytesSent || 0;
        totals.sent += bytes;
        if (report.kind === 'video') totals.videoSent += bytes;
      } else if (report.type === 'inbound-rtp') {
        const bytes = report.bytesReceived || 0;
        totals.received += bytes;
        if (report.kind === 'video') totals.videoReceived += bytes;
      }
    }
    return { ...totals, at: performance.now() };
  });
}

for (const audioOnly of [false, true]) {
  const mode = audioOnly ? 'só áudio nos dois lados' : 'vídeo 640×480';
  test(`V4. Consumo do paciente em ${mode}`, async ({ browser, page, baseURL }, info) => {
    test.skip(process.env.E2E_MEDIR_CONSUMO !== '1' || new URL(baseURL).port !== '8830',
      'A medição V4 roda sob demanda no servidor de teste da F11.');
    test.setTimeout(120000);
    const patientContext = await browser.newContext({ baseURL, serviceWorkers: 'block' });
    const patient = await patientContext.newPage();
    const doctorLog = monitor(page);
    const patientLog = monitor(patient);
    try {
      await page.addInitScript(instrumentPeer, { audioOnly });
      await patient.addInitScript(instrumentPeer, { audioOnly });
      const { id: caseId } = await createCase(page.request);
      await loginDoctor(page, caseId);
      await openCall(page, patient, baseURL, (screen, name) =>
        screen.screenshot({ path: info.outputPath(`${name}.png`) }));
      if (!audioOnly) {
        await expect.poll(() => patient.evaluate(() => {
          const video = window.e2ePeers.flatMap(peer => peer.getSenders())
            .find(sender => sender.track?.kind === 'video');
          const { width, height } = video?.track.getSettings() || {};
          return [width, height];
        })).toEqual([640, 480]);
      }
      const start = await sample(patient);
      await wait(measurementMs);
      const end = await sample(patient);
      const sampleMinutes = (end.at - start.at) / 60000;
      const bytesPerMinute = key => Math.round((end[key] - start[key]) / sampleMinutes);
      const sent = bytesPerMinute('sent');
      const received = bytesPerMinute('received');
      const video = bytesPerMinute('videoSent') + bytesPerMinute('videoReceived');
      expect(sent).toBeGreaterThan(0);
      expect(received).toBeGreaterThan(0);
      if (audioOnly) expect(video).toBe(0);
      else expect(video).toBeGreaterThan(0);
      const report = { mode, sentBytesPerMinute: sent, receivedBytesPerMinute: received,
        estimatedMBFor20Minutes: Math.round((sent + received) * 20 / 10000) / 100,
        sampleSeconds: Math.round(sampleMinutes * 60) };
      await info.attach('consumo-paciente', { body: JSON.stringify(report, null, 2), contentType: 'application/json' });
      console.log(JSON.stringify(report));
      await patient.screenshot({ path: info.outputPath('03-paciente-em-chamada.png') });
      await page.locator('#video-encerrar').click();
      await expect(page.locator('#video-abrir')).toBeVisible();
      expect(doctorLog.errors).toEqual([]);
      expect(patientLog.errors).toEqual([]);
    } finally {
      await patientContext.close();
    }
  });
}
