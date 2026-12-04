const { randomInt } = require('node:crypto');
const { mkdirSync, writeFileSync } = require('node:fs');
const path = require('node:path');
const { defineConfig } = require('@playwright/test');

const defaultUrl = 'http://127.0.0.1:8830';
const externalUrl = process.env.E2E_BASE_URL;
const baseURL = new URL(externalUrl || defaultUrl).origin;
const port = new URL(baseURL).port;
const resilience = process.env.E2E_RESILIENCIA;
if (resilience && (!['queda', 'teto'].includes(resilience) || baseURL !== defaultUrl)) {
  throw new Error('Use E2E_RESILIENCIA=queda ou teto com o servidor F11 na porta 8830.');
}
if (['8765', '8766', '8767', '8769', '8790', '8001'].includes(port)) {
  throw new Error('Use um servidor de teste da F11 ou a URL de ensaio indicada pela F10.');
}
if (externalUrl && !process.env.E2E_PIN) {
  throw new Error('Defina E2E_PIN para o servidor de ensaio.');
}
process.env.E2E_PIN ||= String(randomInt(1000, 10000));
process.env.PLAYWRIGHT_BROWSERS_PATH ||= path.join(__dirname, '.browsers');

function syntheticAudio() {
  if (process.env.E2E_AUDIO_WAV) return path.resolve(process.env.E2E_AUDIO_WAV);
  const sampleRate = 48000;
  const sampleCount = sampleRate * 2;
  const wav = Buffer.alloc(44 + sampleCount * 2);
  wav.write('RIFF', 0);
  wav.writeUInt32LE(wav.length - 8, 4);
  wav.write('WAVEfmt ', 8);
  wav.writeUInt32LE(16, 16);
  wav.writeUInt16LE(1, 20); // PCM mono de 16 bits
  wav.writeUInt16LE(1, 22);
  wav.writeUInt32LE(sampleRate, 24);
  wav.writeUInt32LE(sampleRate * 2, 28);
  wav.writeUInt16LE(2, 32);
  wav.writeUInt16LE(16, 34);
  wav.write('data', 36);
  wav.writeUInt32LE(sampleCount * 2, 40);
  for (let i = 0; i < sampleCount; i++) {
    wav.writeInt16LE(Math.round(6000 * Math.sin(2 * Math.PI * 440 * i / sampleRate)), 44 + i * 2);
  }
  const directory = path.join(__dirname, 'estado');
  mkdirSync(directory, { recursive: true });
  const file = path.join(directory, 'microfone-sintetico.wav');
  writeFileSync(file, wav);
  return file;
}

const base = path.resolve(__dirname, '../../../..');
const python = process.platform === 'win32' ? '.venv/Scripts/python.exe' : '.venv/bin/python';
const server = resilience
  ? 'web/acolhe/tests/e2e/servidor_resiliencia.py'
  : 'web/acolhe/tests/e2e/servidor_e2e.py 8830';

module.exports = defineConfig({
  testDir: './specs',
  testMatch: resilience ? '**/resiliencia.spec.js' : undefined,
  workers: 1,
  timeout: 90000,
  expect: { timeout: 10000 },
  reporter: 'list',
  use: {
    baseURL,
    serviceWorkers: 'block',
    screenshot: 'only-on-failure',
    launchOptions: {
      args: [
        '--use-fake-ui-for-media-stream',
        '--use-fake-device-for-media-stream',
        `--use-file-for-fake-audio-capture=${syntheticAudio()}`,
      ],
    },
  },
  webServer: externalUrl ? undefined : {
    command: `"${path.join(base, python)}" -B ${server}`,
    cwd: base,
    url: `${defaultUrl}/api/saude`,
    reuseExistingServer: false,
    env: {
      ACOLHE_DEMO_PIN: process.env.E2E_PIN,
      ACOLHE_PUBLIC_URL: defaultUrl,
      ACOLHE_SMTP_HOST: '',
      ACOLHE_SMTP_FROM: '',
      PYTHON_DOTENV_DISABLED: '1',
    },
  },
});
