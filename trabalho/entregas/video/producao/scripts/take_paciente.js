// Takes C01/C02: o Otávio faz o acolhimento pelo celular na instância ISOLADA com IA real (Maritaca).
// Entradas: as mesmas respostas e falas registradas no caso real (#4247efa3). A conversa é gerada ao vivo.
const fs = require('fs');
const path = require('path');
const { abrirTake, navegador, RAW } = require('./cap_lib');
const BASE = process.env.BASE || 'http://127.0.0.1:8852';
const FALAS = ['Preciso renovar a receita', 'Não estou sentindo nada', 'Medi ontem', 'Medi em casa', '140 100',
  '120 80', 'foram só uma 120 por 80', 'Tomo todos os dias', 'faz dois meses'];
const ALARMES = { risco_alto: 'sim' }; // demais: "nao" (como no registro)

(async () => {
  const b = await navegador();
  const T = await abrirTake(b, 'C01_paciente', 'celular');
  const { page } = T;
  const respostas = [];
  page.on('response', async r => {
    if (new URL(r.url()).pathname === '/api/conversa/acolhimento') { try { respostas.push(await r.json()); } catch (e) {} }
  });
  const perguntas = page.waitForResponse(r => new URL(r.url()).pathname === '/api/acolhe/perguntas');
  await page.goto(BASE + '/static/acolhe/paciente.html');
  const qs = (await (await perguntas).json()).perguntas;
  await page.locator('#consentimento').click();
  await page.locator('#consentir').click();
  await page.locator('#modo-opcoes').waitFor();
  await T.gravar();
  T.marca('modos');
  await T.esperar(900);
  for (const m of ['voz', 'assistido']) { await T.mover(page.locator(`[data-modo="${m}"]`)); await T.esperar(250); }
  await T.clicar(page.locator('[data-modo="texto"]'), 'digitar');
  await T.esperar(500);
  await T.clicar(page.locator('#iniciar-perguntas'), 'continuar');
  // identificação (fora do corte final)
  await page.locator('#ident-quem-paciente').click();
  T.marca('ident');
  await page.locator('#ident-nome').fill('Otavio');
  await page.locator('#ident-nascimento').fill('25101996');
  await page.locator('#ident-sexo-masculino').click();
  await page.locator('#ident-celular').fill('88666667777');
  await page.locator('#ident-canal-whatsapp').click();
  await page.locator('#ident-continuar').click();
  T.marca('perguntas');
  for (const q of qs) {
    await page.locator('#pergunta-titulo').filter({ hasText: q.texto }).waitFor();
    await page.locator(`[data-resposta="${ALARMES[q.id] || 'nao'}"]`).click();
  }
  await page.locator('#conversa-texto').waitFor({ state: 'visible' });
  T.marca('conversa');
  const nAssist = () => page.locator('#conversa-log .assistente, #conversa-log [data-papel="assistente"]').count();
  await T.esperar(1500);
  for (const fala of FALAS) {
    const antes = respostas.length;
    await T.digitar(page.locator('#conversa-texto'), fala, 55);
    await T.esperar(300);
    T.marca('envia:' + fala);
    await T.clicar(page.locator('#conversa-enviar'));
    await page.waitForFunction(n => window.__nResp === undefined || true, antes);
    for (let i = 0; i < 120 && respostas.length === antes; i++) await T.esperar(250);
    T.marca('resposta:' + fala);
    await T.esperar(2600);
    if (await page.locator('#form-entrada').getAttribute('data-pronto') === 'true') break;
  }
  T.marca('fim_conversa');
  const pa = page.locator('#pa');
  if (await pa.isVisible() && !(await pa.inputValue())) await pa.fill('120 80');
  await T.clicar(page.locator('#enviar-entrada'), 'enviar');
  await page.locator('#fatos-lista .fact-card').first().waitFor({ timeout: 90000 });
  T.marca('fatos');
  await T.esperar(2500);
  const cards = page.locator('#fatos-lista .fact-card');
  const n = await cards.count();
  for (let i = 0; i < n; i++) {
    await T.clicar(cards.nth(i).locator('[data-action="confirmar"]'), 'confirma' + i);
    await T.esperar(i < 3 ? 900 : 300);
  }
  await T.esperar(1500);
  T.marca('confirmados');
  await T.fechar();
  fs.writeFileSync(path.join(RAW, 'C01_paciente_respostas_ia.json'), JSON.stringify(respostas, null, 1));
  await b.close();
})();
