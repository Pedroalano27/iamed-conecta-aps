const { expect, test } = require('@playwright/test');
const { app, openQuestionnaire } = require('../acolhimento');
const { monitor } = require('../teleconsulta');

test('Duas perguntas em áudio tocam até o fim sem pico nos últimos 100 ms', async ({ page }, info) => {
  const log = monitor(page);
  await page.addInitScript(() => {
    window.endedAudio = [];
    window.Audio = new Proxy(window.Audio, {
      construct(Audio, args) {
        const audio = new Audio(...args);
        audio.addEventListener('ended', () => window.endedAudio.push(audio.currentSrc), { once: true });
        return audio;
      },
    });
  });

  const manifestPath = `${app}/audio/manifest.json`;
  const [manifestResponse, questions] = await Promise.all([
    page.waitForResponse(response => new URL(response.url()).pathname === manifestPath),
    openQuestionnaire(page),
  ]);
  expect(manifestResponse.ok()).toBe(true);
  const manifest = await manifestResponse.json();
  const metrics = [];

  for (const question of questions.slice(0, 2)) {
    await test.step(`Ouvir: ${question.texto}`, async () => {
      await expect(page.locator('#pergunta-titulo')).toHaveText(question.texto);
      const file = manifest[question.texto.replace(/\s+/g, ' ').trim()];
      expect(file, 'A pergunta tem um MP3 pré-gerado').toMatch(/^[\da-f]+\.mp3$/);
      const audioUrl = new URL(file, manifestResponse.url()).href;

      const play = page.locator('#ouvir-pergunta');
      await expect(play).toHaveAccessibleName('Ouvir a pergunta');
      await play.click();
      await expect(play).toHaveAttribute('aria-pressed', 'true');
      await page.screenshot({ path: info.outputPath(`reproduzindo-${question.id}.png`) });
      await expect.poll(() => page.evaluate(() => window.endedAudio)).toContain(audioUrl);
      await expect(play).toHaveAttribute('aria-pressed', 'false');

      const { peak, tailPeak } = await page.evaluate(async url => {
        const response = await fetch(url);
        if (!response.ok) throw new Error(`Falha ao ler o áudio: HTTP ${response.status}`);
        const decoder = new OfflineAudioContext(1, 1, 48000);
        const audio = await decoder.decodeAudioData(await response.arrayBuffer());
        const tailStart = audio.length - Math.round(0.1 * audio.sampleRate);
        if (tailStart <= 0) throw new Error('Áudio curto demais para medir a cauda de 100 ms');

        let peak = 0;
        let tailPeak = 0;
        for (let channel = 0; channel < audio.numberOfChannels; channel++) {
          const samples = audio.getChannelData(channel);
          for (let i = 0; i < samples.length; i++) {
            const amplitude = Math.abs(samples[i]);
            peak = Math.max(peak, amplitude);
            if (i >= tailStart) tailPeak = Math.max(tailPeak, amplitude);
          }
        }
        return { peak, tailPeak };
      }, audioUrl);
      metrics.push({ file, peak, tailPeak });
      expect(peak, `${file} tem áudio audível`).toBeGreaterThan(0.1);
      expect(tailPeak, `${file}: pico nos últimos 100 ms (limite de −34 dBFS)`).toBeLessThan(0.02);
    });
    if (metrics.length === 1) await page.locator('[data-resposta="nao"]').click();
  }

  expect(metrics).toHaveLength(2);
  expect(metrics[0].file).not.toBe(metrics[1].file);
  await info.attach('Picos de amplitude', { body: JSON.stringify(metrics, null, 2), contentType: 'application/json' });
  expect(log.errors).toEqual([]);
});
