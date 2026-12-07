// Biblioteca de microtakes: cada take é um contexto Playwright gravado, com cursor visível e marcas de tempo.
const fs = require('fs');
const path = require('path');
const { chromium } = require('@playwright/test');

const PROD = path.resolve(__dirname, '..');
const RAW = path.join(PROD, 'takes', 'brutos');
fs.mkdirSync(RAW, { recursive: true });

const CURSOR = `
(() => {
  if (window.__cur) return;
  const c = document.createElement('div'); window.__cur = c;
  c.style.cssText = 'position:fixed;z-index:2147483647;width:30px;height:30px;margin:-15px 0 0 -15px;border-radius:50%;' +
    'background:rgba(8,116,92,.35);border:3px solid #08745c;pointer-events:none;left:-50px;top:-50px;transition:transform .15s';
  const add = () => document.body && document.body.appendChild(c);
  if (document.body) add(); else document.addEventListener('DOMContentLoaded', add);
  window.__moveCur = (x, y) => { c.style.left = x + 'px'; c.style.top = y + 'px'; };
  window.__clickCur = () => { c.style.transform = 'scale(.6)'; setTimeout(() => c.style.transform = '', 180); };
})();`;

const PERFIS = {
  celular: { viewport: { width: 412, height: 880 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true },
  desktop: { viewport: { width: 1440, height: 810 }, deviceScaleFactor: 2 },
};


// Ocultação SÓ NA EXIBIÇÃO do navegador de gravação (não altera o MVP nem os dados): contato e nascimento.
const OCULTAR = String.raw`(() => {
  const regras = [
    [/[\w.+-]+@[\w-]+(\.[\w-]+)+/g, '[e-mail oculto]'],
    [/\(?\b\d{2}\)?\s?9?\d{4,5}-?\d{4}\b/g, '[telefone oculto]'],
    [/25\/10\/1996|1996-10-25/g, '[oculto]'],
  ];
  const limpar = raiz => {
    if (!raiz || !raiz.nodeType || !raiz.isConnected) return;
    const w = document.createTreeWalker(raiz, NodeFilter.SHOW_TEXT);
    for (let n; (n = w.nextNode());) {
      let v = n.nodeValue, o = v;
      for (const [re, t] of regras) v = v.replace(re, t);
      if (v !== o) n.nodeValue = v;
    }
    raiz.querySelectorAll && raiz.querySelectorAll('input,textarea').forEach(el => {
      let v = el.value, o = v; for (const [re, t] of regras) v = v.replace(re, t); if (v !== o && el.readOnly) el.value = v;
    });
  };
  const ir = () => { limpar(document.body); new MutationObserver(ms => ms.forEach(m => { if (m.type === 'characterData') limpar(m.target.parentNode || document.body); else m.addedNodes.forEach(x => x.nodeType === 1 ? limpar(x) : x.nodeType === 3 && limpar(x.parentNode)); })).observe(document.body, { subtree: true, childList: true, characterData: true }); };
  if (document.body) ir(); else document.addEventListener('DOMContentLoaded', ir);
})();`;

async function abrirTake(browser, nome, perfil = 'desktop', extra = {}) {
  const p = PERFIS[perfil];
  const size = { width: p.viewport.width * p.deviceScaleFactor, height: p.viewport.height * p.deviceScaleFactor };
  const ctx = await browser.newContext({ ...p, ...extra, locale: 'pt-BR', timezoneId: 'America/Sao_Paulo' });
  await ctx.addInitScript(CURSOR);
  if (process.env.OCULTAR !== '0') await ctx.addInitScript(OCULTAR);
  const page = await ctx.newPage();
  // Captura por CDP screencast: quadros na resolução do aparelho (2x), com o horário de cada quadro.
  const dirQ = path.join(RAW, 'q_' + nome);
  fs.rmSync(dirQ, { recursive: true, force: true });
  fs.mkdirSync(dirQ, { recursive: true });
  const quadros = [];
  let gravando = false;
  const cdp = await ctx.newCDPSession(page);
  cdp.on('Page.screencastFrame', async f => {
    if (gravando) {
      const n = String(quadros.length).padStart(5, '0') + '.jpg';
      fs.writeFileSync(path.join(dirQ, n), Buffer.from(f.data, 'base64'));
      quadros.push({ n, t: (Date.now() - t0) / 1000 });
    }
    try { await cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }); } catch (e) {}
  });
  let t0 = Date.now();
  const marcas = [];
  const T = {
    ctx, page, nome, perfil,
    marca(rotulo) { marcas.push({ rotulo, t: (Date.now() - t0) / 1000 }); },
    async mover(loc) {
      await loc.scrollIntoViewIfNeeded();
      const b = await loc.boundingBox();
      if (!b) return;
      const x = b.x + b.width / 2, y = b.y + b.height / 2;
      await page.evaluate(([x, y]) => window.__moveCur && window.__moveCur(x, y), [x, y]);
      await page.mouse.move(x, y, { steps: 8 });
      await page.waitForTimeout(350);
    },
    async clicar(loc, rotulo) {
      await T.mover(loc);
      if (rotulo) T.marca(rotulo);
      await page.evaluate(() => window.__clickCur && window.__clickCur());
      await loc.click();
    },
    async digitar(loc, texto, atraso = 28) {
      await T.mover(loc);
      await loc.click();
      await loc.pressSequentially(texto, { delay: atraso });
    },
    async esperar(ms) { await page.waitForTimeout(ms); },
    async gravar() {
      // Começa a gravar (zera o relógio): o que veio antes é preparação e não entra no take.
      t0 = Date.now(); marcas.length = 0; gravando = true;
      await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: size.width, maxHeight: size.height, everyNthFrame: 1 });
      await page.waitForTimeout(150);
    },
    async fechar() {
      T.marca('fim');
      // Força quadros até o fim (a tela parada não emite quadros novos).
      await page.evaluate(() => window.__moveCur && window.__clickCur && 0);
      gravando = false;
      await cdp.send('Page.stopScreencast');
      await ctx.close();
      fs.writeFileSync(path.join(RAW, nome + '.json'), JSON.stringify({ nome, perfil, size, marcas, quadros }, null, 1));
      console.log('take', nome, marcas.map(m => `${m.rotulo}@${m.t.toFixed(1)}`).join(' '));
    },
  };
  return T;
}

async function navegador() { return chromium.launch(); }

module.exports = { abrirTake, navegador, PROD, RAW, OCULTAR };
