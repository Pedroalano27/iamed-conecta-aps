// Take C05: documentação do caso REAL do Otávio (estado "pos": transcrição, resumo e orientações geradas pela IA
// na VM, origem "ao_vivo"). O médico confere a evidência, resolve as pendências e aprova.
// A resolução segue o que o médico disse na consulta (s25-s29) e a mensagem dele ao paciente:
// "losartano de 10 miligramas" na transcrição = anlodipino 10 mg (erro de reconhecimento de fala).
const { abrirTake, navegador } = require('./cap_lib');
const BASE = process.env.BASE || 'http://127.0.0.1:8852';
const ID = '4247efa3';

const COMO_TOMAR = `

Como tomar os remédios:
- Losartana 50 mg: duas vezes ao dia, uma de manhã e uma à noite.
- Anlodipino 10 mg: uma vez ao dia, de manhã.`;
const ALERTA = `

Quando procurar ajuda:
- Ligue 192 se tiver dor no peito, falta de ar, fraqueza ou fala enrolada, ou dor de cabeça forte e repentina.`;

(async () => {
  const b = await navegador();
  const T = await abrirTake(b, 'C05_documentacao', 'desktop');
  const { page } = T;
  await page.goto(BASE + '/static/acolhe/fila.html');
  await page.locator('#login-ubs').selectOption('UBS Demo Centro');
  await page.locator('#login-perfil').selectOption('medico');
  await page.locator('#login-pin').fill('2026');
  await page.locator('#login-entrar').click();
  await page.waitForTimeout(1200);
  await page.goto(BASE + `/static/acolhe/teleconsulta.html?id=${ID}`);
  await page.locator('#orient-texto').waitFor();
  await page.waitForTimeout(1500);
  await page.evaluate(() => window.scrollTo(0, 0));
  await T.gravar();
  T.marca('processo');
  await T.mover(page.locator('#consulta-progresso-etapas'));
  await T.esperar(2500);
  // transcrição: a fala do médico com o nome trocado
  const fala = page.locator('#consulta-transcricao-lista >> text=losartano de 10 miligramas').first();
  await fala.evaluate(el => el.scrollIntoView({ block: 'center' }));
  await page.locator('#consulta-transcricao-bloco').evaluate(el => el.scrollIntoView({ block: 'start' }));
  await fala.evaluate(el => el.scrollIntoView({ block: 'center' }));
  T.marca('transcricao');
  await T.mover(fala);
  await T.esperar(3000);
  // resumo da IA ao lado: item bloqueado e evidência
  const alvo = page.locator('#itens-orientacoes article.blocked').first();
  await alvo.evaluate(el => el.scrollIntoView({ block: 'center' }));
  T.marca('item_bloqueado');
  await T.esperar(1500);
  const conferir = alvo.locator('summary').first();
  await T.clicar(conferir, 'evidencia');
  await T.esperar(3200);
  // pendências
  await page.locator('#orient-pendencias').evaluate(el => el.scrollIntoView({ block: 'start' }));
  await page.evaluate(() => window.scrollBy(0, -90));
  T.marca('pendencias');
  await T.esperar(3000);
  // o médico resolve no texto: remove os marcadores e escreve a conduta que ele disse na consulta
  const ta = page.locator('#orient-texto');
  await ta.evaluate(el => el.scrollIntoView({ block: 'center' }));
  await T.mover(ta);
  T.marca('edicao');
  const atual = await ta.inputValue();
  const semPend = atual.replace(/\n*\[PENDENTE:[^\]]*\]/g, '').trimEnd();
  await ta.fill(semPend);
  await T.esperar(700);
  // cursor depois da primeira decisão
  const pos = semPend.indexOf('\n', semPend.indexOf('O doutor vai fazer uma receita nova')) ;
  await ta.evaluate((el, p) => { el.focus(); el.setSelectionRange(p, p); el.scrollTop = 0; }, pos);
  await page.keyboard.type(COMO_TOMAR, { delay: 22 });
  await ta.evaluate(el => { el.setSelectionRange(el.value.length, el.value.length); el.scrollTop = el.scrollHeight; });
  await page.keyboard.type(ALERTA, { delay: 22 });
  T.marca('editado');
  await T.esperar(1200);
  await T.clicar(page.locator('#declaracao'), 'declaracao');
  await T.esperar(800);
  await T.clicar(page.locator('#orient-aprovar'), 'aprovar');
  const modal = page.locator('#confirmacao-aceitar');
  try { await modal.waitFor({ state: 'visible', timeout: 2500 }); T.marca('modal'); await T.esperar(1500); await T.clicar(modal, 'confirma_modal'); } catch (e) {}
  await page.locator('#aprovadas-painel').waitFor({ state: 'visible', timeout: 30000 });
  await page.locator('#aprovadas-painel').evaluate(el => el.scrollIntoView({ block: 'start' }));
  T.marca('aprovado');
  await T.esperar(2500);
  await T.clicar(page.locator('#orient-enviar'), 'publicar');
  await page.locator('#aprovadas-mensagem').filter({ hasText: 'publicada' }).waitFor({ timeout: 20000 });
  T.marca('publicado');
  await T.esperar(2500);
  // exportação SOAP para colar no prontuário (cópia manual, sem integração automática)
  await T.clicar(page.locator('#copiar-pec'), 'pec');
  await T.esperar(1500);
  const manual = page.locator('#copia-manual');
  if (await manual.isVisible()) { await manual.evaluate(el => el.scrollIntoView({ block: 'center' })); T.marca('pec_texto'); }
  await T.esperar(3500);
  await T.fechar();
  await b.close();
})();
