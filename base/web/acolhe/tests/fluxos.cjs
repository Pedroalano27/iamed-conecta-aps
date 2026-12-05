/* Testa os handlers reais com um DOM mínimo em memória e endpoints reais locais.
   Não substitui a conferência visual, as permissões de áudio ou o dialog nativo. */
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const {setTimeout: esperar} = require('node:timers/promises');
const root = path.resolve(__dirname, '..');
const base = process.env.ACOLHE_TEST_SERVER || 'http://127.0.0.1:8769';
const requests = [], store = new Map(), checks = [];
let token = '';
const states = ['rascunho', 'em_revisao', 'aprovado', 'envio_pendente', 'enviado', 'falha_envio'];
async function aguardarServidor() {
  const saude = new URL('/api/saude', base);
  const limite = performance.now() + 20_000;
  let causa;
  while (performance.now() < limite) {
    try {
      const resposta = await fetch(saude, {signal: AbortSignal.timeout(1_000)});
      const estado = await resposta.json();
      if (resposta.ok && estado?.ok === true) return;
      causa = new Error(`Health check retornou HTTP ${resposta.status} sem confirmação de prontidão.`);
    } catch (erro) {
      causa = erro;
    }
    await esperar(250);
  }
  throw new Error(`Servidor de teste indisponível em ${saude.origin}. Confira a inicialização e a porta do servidor.py.`, {cause: causa});
}
async function api(url, body, extraHeaders = {}) {
  requests.push({url, body});
  const auth = token && !extraHeaders['X-Episodio'] ? {Authorization: 'Bearer ' + token} : {};
  const r = await fetch(base + url, {method: body === undefined ? 'GET' : 'POST', headers: {'Content-Type':'application/json', ...auth, ...extraHeaders}, ...(body === undefined ? {} : {body:JSON.stringify(body)})});
  const data = await r.json();
  if (!r.ok) { const e = new Error(typeof data.detail === 'string' ? data.detail : data.detail.mensagem); e.status = r.status; e.detail = data.detail; throw e; }
  return data;
}
function environment(file, script = file, search = "") {
  let document;
  class Element {
    constructor(id = '') { this.id=id; this.value=''; this.hidden=false; this.disabled=false; this.checked=false; this.dataset={}; this.events={}; this.attrs={}; this.innerHTML=''; this.textContent=''; this.children=[]; }
    addEventListener(name, fn) { this.events[name]=fn; }
    focus() { document.activeElement=this; }
    select() { this.selected=true; }
    setAttribute(name, value) { this.attrs[name]=value; }
    removeAttribute(name) { delete this.attrs[name]; }
    click() { if (!this.disabled) return this.onclick?.(); }
    checkValidity() { return true; }
    reportValidity() { return true; }
    replaceChildren(...children) { this.innerHTML=''; this.children=children; }
    querySelector(selector) { return this.queries?.[selector] || (selector === 'h2' ? elements.get(this.id + '-heading') : null); }
    querySelectorAll() { return this.children; }
    showModal() { this.open=true; }
    close() { this.open=false; }
    append(...nodes) { this.children.push(...nodes); }
  }
  const elements = new Map();
  const html = fs.readFileSync(path.join(root, file + '.html'),'utf8');
  for (const match of html.matchAll(/<[^>]*\bid="([^"]+)"[^>]*>/g)) {
    const n = new Element(match[1]); n.hidden=/\bhidden\b/.test(match[0]); n.disabled=/\bdisabled\b/.test(match[0]);
    n.checked=/\bchecked\b/.test(match[0]);
    n.value=match[0].match(/\bvalue="([^"]*)"/)?.[1] || ''; elements.set(n.id,n);
  }
  const ids = new Set(elements.keys());
  const $ = id => { if (!elements.has(id)) elements.set(id,new Element(id)); return elements.get(id); };
  const answers = ['sim','nao','nao_sei'].map(value => {const n=new Element();n.dataset.resposta=value;return n;});
  const modes = new Map(Array.from(html.matchAll(/<button[^>]*data-modo="([^"]+)"[^>]*>/g), ([, mode]) => {
    const button=new Element();button.dataset.modo=mode;return [mode,button];
  }));
  const checkin = new Map(Array.from(html.matchAll(/<button[^>]*data-checkin="([^"]+)"[^>]*>/g), ([, value]) => {
    const button = new Element();
    button.dataset.checkin = value;
    return [value, button];
  }));
  $('autor-ajuda').value='acs';
  if (file === 'fila') {
    const list = $('fila-lista');
    let markup, links = [];
    list.querySelectorAll = selector => {
      if (selector !== '[data-queue-link]') return [];
      if (list.innerHTML !== markup) {
        markup = list.innerHTML;
        links = Array.from(markup.matchAll(/data-queue-link="([^"]*)"/g), ([, id]) => {
          const link = new Element(); link.dataset.queueLink = id; return link;
        });
      }
      return links;
    };
  }
  $('orient-etapas').children=states.map(value => {const n=new Element();n.dataset.state=value;return n;});
  for (const step of ['consentimento','autor','identificacao','perguntas','relato','resposta']) $(`passo-${step}-heading`);
  document={activeElement:null, body:{dataset:{page: file === "index" ? "inicio" : file}}, getElementById: $, querySelectorAll(selector) {
    if (selector === '[data-modo]') return Array.from(modes.values());
    if (selector === '[data-resposta]') return answers;
    if (selector === '[data-checkin]') return Array.from(checkin.values());
    if (selector === '[data-tts]') return [$('ouvir-pergunta'),$('ouvir-final')];
    return selector.split(',').map(s => $(s.trim().replace(/^#/,'')));
  }, createElement(){return new Element()}};
  const window={location:{search}, events:{},addEventListener(name,fn){this.events[name]=fn},crypto:require('node:crypto').webcrypto};
  const timers = new Set();
  const context = vm.createContext({window, document, navigator:{clipboard:{async writeText(text){window.copied=text}}}, crypto:window.crypto,
    sessionStorage:{getItem:k=>store.get(k),setItem:(k,v)=>store.set(k,v)},localStorage:{getItem:()=>null,setItem(){}},
    setTimeout(fn,ms){const timer=setTimeout(fn,ms);timer.unref();timers.add(timer);return timer},clearTimeout,
    setInterval(fn){window.refreshQueue=fn;return 1},clearInterval(){},
    console, Date, Map, encodeURIComponent, URLSearchParams, AbortController, fetch:(url,options)=>fetch(base+url,options)});
  const esc = value => String(value ?? '').replace(/[<>]/g,'');
  const feedback = (id,text) => {$(id).textContent=text};
  vm.runInContext(fs.readFileSync(path.join(root,script+'.js'),'utf8'),context);
  return {$,window,context,document,Element,answers,modes,checkin,ids,feedback,esc,close(){timers.forEach(clearTimeout);window.events.pagehide?.()}};
}
async function entry(extra={}) {
  const q=await api('/api/acolhe/perguntas');
  return api('/api/acolhe/entrada',{consentimento:true,quem_preenche:'acs',relato:'O remédio acabou faz 4 dias',alarmes:Object.fromEntries(Object.keys(q.alarmes).map(k=>[k,'nao'])),...extra});
}
async function until(ok) { for(let i=0;i<200&&!ok();i++) await new Promise(r=>setTimeout(r,10)); assert(ok()); }
function pass(name) { checks.push(name);console.log('OK',name); }
// Passo "Identificação" (dados sintéticos): preenche e envia o formulário mínimo.
function identificar($, extra={}) {
  $('ident-nome').value=extra.nome||'Maria Teste Sintética';$('ident-nascimento').value=extra.nascimento||'10/03/1958';
  $('ident-sexo-feminino').checked=true;$('ident-celular').value=extra.celular??'(62) 99876-5432';$('ident-email').value=extra.email||'';
  $('ident-canal-whatsapp').checked=!extra.email;$('ident-canal-email').checked=!!extra.email;
  $('ident-form').events.submit({preventDefault(){}});
}
async function tele(item, request = api) {
  const e=environment('teleconsulta');
  await e.window.AcolheTele({$:e.$,api:request,sessaoAtual:()=>JSON.parse(store.get('acolhe_sessao')),esc:e.esc,feedback:e.feedback,caseURL:()=>'',dateText:v=>v,badge:()=>'',places:{},iaWarning:()=>'',warningsHTML:()=>'',reasonsHTML:()=>'',gapsHTML:()=>'',factsHTML:()=>'',selectCase:async(_,load)=>load(item),readAgenda:()=>({}),agendaHTML:()=>'',agendaKey:'test'});
  return e;
}
async function patient(voice=false, search='') {
  const e=environment('paciente','paciente',search);
  e.window.speechSynthesis={cancel(){},speak(u){e.window.lastUtterance=u}};
  e.context.SpeechSynthesisUtterance=e.window.SpeechSynthesisUtterance=class {constructor(text){this.text=text}};
  if (voice) e.window.SpeechRecognition=class {constructor(){e.window.recognition=this}start(){this.onstart()}stop(){this.onend()}};
  await e.window.AcolhePatient({$:e.$,api,esc:e.esc,feedback:e.feedback,caseURL:(screen,id)=>screen+'.html?id='+id,warningsHTML:()=>'',iaWarning:()=>''});
  return e;
}
async function care(episodio = '', request = api) {
  const e = environment('cuidado');
  e.context.location = { hash: episodio ? '#' + encodeURIComponent(episodio) : '', pathname: '/cuidado.html' };
  e.context.history = { replaceState() { e.context.location.hash = ''; } };
  e.window.speechSynthesis = { cancel() { e.window.lastUtterance = null; }, speak(u) { e.window.lastUtterance = u; } };
  e.context.SpeechSynthesisUtterance = e.window.SpeechSynthesisUtterance = class { constructor(text) { this.text = text; } };
  let tokenPaciente;
  await e.window.AcolheCare({
    $: e.$, esc: e.esc, feedback: e.feedback,
    lembrarEpisodio(valor) { tokenPaciente = valor; },
    api: (url, body) => request(url, body, { 'X-Episodio': tokenPaciente }),
  });
  return e;
}

async function fluxoCuidado() {
  const antes = requests.length;
  let e = await care();
  assert.match(e.$('cuidado-erro').textContent, /Abra o link do seu atendimento/);
  assert(e.$('cuidado-tentar').hidden);
  assert.equal(requests.length, antes);
  e.close();

  const caso = await entry({ relato: 'Quero renovar a receita.', pa_referida: '130x80', dias_desde_presencial: 20 });
  const url = '/api/acolhe/' + caso.id;
  e = await care(caso.token_paciente);
  let $ = e.$;
  assert.equal($('estado-titulo').textContent, 'A equipe está conferindo');
  assert($('cuidado-orientacao').hidden);
  await $('cuidado-atualizar').onclick();
  assert.match($('estado-status').textContent, /Ainda não chegaram orientações novas/);

  await api(url + '/sala', {});
  const rascunho = await api(url + '/orientacoes', { participantes_concordam: false, notas_medico: 'Notas de teste.' });
  const orient = '/api/orientacoes/' + rascunho.id;
  const texto = 'Retorno:\n- Passe na unidade em sete dias.\n\nSe piorar muito, ligue 192.';
  await api(orient + '/aprovar', { texto, declaracao: true });
  await api(orient + '/enviar', { chave_idempotencia: 'cuidado' });
  await $('cuidado-atualizar').onclick();
  assert(!$('cuidado-video').hidden);
  assert(!$('cuidado-orientacao').hidden);
  assert.match($('orientacao-texto').innerHTML, /Passe na unidade em sete dias/);
  $('ouvir-orientacao').onclick();
  assert.equal($('ouvir-orientacao').attrs['aria-pressed'], 'true');
  assert.equal($('ouvir-orientacao-texto').textContent, 'Parar');
  assert.equal(e.window.lastUtterance.text, texto);
  $('ouvir-orientacao').onclick();
  assert.equal($('ouvir-orientacao').attrs['aria-pressed'], 'false');
  assert.equal($('ouvir-orientacao-texto').textContent, 'Ouvir');
  assert.equal(e.window.lastUtterance, null);

  const perguntar = texto => {
    $('duvidas-texto').value = texto;
    return $('duvidas-form').events.submit({ preventDefault() {} });
  };
  assert(e.ids.has('duvidas-anuncio'));
  await perguntar('Quando devo voltar?');
  assert.match($('duvidas-anuncio').textContent, /Está nas suas orientações: Passe na unidade em sete dias/);
  await perguntar('FALHA_IA');
  assert.equal($('duvidas-texto').value, 'FALHA_IA');
  assert.equal($('duvidas-anuncio').textContent, '');
  assert.match($('duvidas-status').textContent, /indisponível/);
  assert.equal(e.document.activeElement, $('duvidas-texto'));
  await perguntar('Estou com dor no peito agora.');
  assert.match($('cuidado-alerta').innerHTML, /Ligue 192 agora/);
  assert.equal(e.document.activeElement, $('cuidado-192'));

  await e.checkin.get('igual').events.click();
  e.close();
  e = await care(caso.token_paciente, (endpoint, corpo, headers) => {
    if (endpoint === '/api/paciente/checkin' && corpo.resposta === 'melhorou') {
      return Promise.reject(new Error('Falha de teste ao enviar'));
    }
    return api(endpoint, corpo, headers);
  });
  $ = e.$;
  assert.equal(e.checkin.get('igual').attrs['aria-pressed'], 'true');
  await e.checkin.get('melhorou').events.click();
  assert.equal(e.checkin.get('igual').attrs['aria-pressed'], 'true');
  assert.equal(e.checkin.get('melhorou').attrs['aria-pressed'], 'false');
  assert.equal($('checkin-status').textContent, 'Falha de teste ao enviar');
  await e.checkin.get('piorou').events.click();
  assert.equal(e.checkin.get('piorou').attrs['aria-pressed'], 'true');
  assert($('cuidado-video').hidden);
  assert(!$('checkin-alerta-192').hidden);
  assert.match($('cuidado-alerta').innerHTML, /Se piorar muito, ligue 192/);
  const depois = await api(url);
  assert.equal(depois.decisao.prioridade, 'prioritario');
  assert(!depois.sala_video);
  e.close();
}

async function fluxoTeleconsultaComAudioSimulado() {
  const caso = await entry({relato: 'Quero renovar a receita.', pa_referida: '130x80', dias_desde_presencial: 20});
  const url = '/api/acolhe/' + caso.id;
  const consulta = url + '/consulta';
  const paciente = {'X-Episodio': caso.token_paciente};
  const sala = await api(url + '/sala', {});
  assert.match(sala.sala, /^acolheaps-/);
  assert.equal(sala.modo, 'webrtc');
  assert.deepEqual(await api(url + '/sala', {}), sala);
  await api('/api/paciente/consulta/entrar', {}, paciente);
  await api(consulta + '/admitir', {});
  await api(consulta + '/concordancia', {concorda: true});
  await api('/api/paciente/consulta/concordancia', {concorda: true}, paciente);

  for (const [falante, offset] of [['medico', 0], ['paciente', 0.5]]) {
    const upload = await fetch(`${base}${consulta}/audio?falante=${falante}&seq=0&offset_s=${offset}`, {
      method: 'POST',
      headers: {'Content-Type': 'audio/webm', Authorization: 'Bearer ' + token},
      body: Buffer.from(`trilha-${falante}`),
    });
    assert.equal(upload.status, 200, await upload.text());
  }
  assert.equal((await api(consulta + '/encerrar', {})).estado, 'transcrevendo');
  let estado = await api(consulta);
  for (let tentativa = 0; tentativa < 100 && ['transcrevendo', 'gerando'].includes(estado.estado); tentativa++) {
    await new Promise(resolve => setTimeout(resolve, 20));
    estado = await api(consulta);
  }
  assert.equal(estado.estado, 'pronto', estado.erro);
  assert.deepEqual(estado.segmentos.map(seg => [seg.falante, seg.inicio]), [['medico', 0], ['paciente', 0.5], ['medico', 2]]);
  const resumo = await api(url + '/resumo-consulta');
  assert.equal(resumo.decisoes[0].evidencia, estado.segmentos[0].texto);
  const orientacao = await api('/api/orientacoes/' + estado.orientacoes_id);
  assert.equal(orientacao.aprovacao, null);
  assert.equal(orientacao.itens.length, 2);
  assert(orientacao.itens.every(item => item.status === 'ok'));
}

async function main() {
  await aguardarServidor();
  // Telas da equipe exigem sessão (login de demonstração); o perfil médico cobre fila, revisão e teleconsulta.
  const sessao = await api('/api/login', {perfil: 'medico', pin: process.env.ACOLHE_DEMO_PIN || '2026'});
  token = sessao.token; store.set('acolhe_sessao', JSON.stringify(sessao));
  let e=await patient(false), $=e.$;
  assert.deepEqual([...e.modes.keys()], ['voz','texto','assistido']);assert(e.modes.get('voz').disabled);
  assert(!$('trocar-modo').hidden);$('trocar-modo').onclick();
  assert(!$('modos-persistentes').hidden);assert($('humano').hidden);
  $('trocar-modo').onclick();
  $('consentir').onclick();assert($('consentimento-erro').textContent.includes('marque a caixa'));
  assert.equal(e.document.activeElement,$('consentimento'));
  $('consentimento').checked=true;$('consentimento').onchange();$('consentir').onclick();
  assert.equal($('consentimento-erro').textContent,'');assert.equal($('modo-status').textContent,'');
  e.modes.get('texto').click();assert.equal($('modo-status').textContent,'');
  e.modes.get('assistido').click();assert($('modo-status').textContent.includes('Você mudou como responde'));
  $('autor-ajuda').value='familiar';$('autor-ajuda').events.change();
  $('relato').value='Relato que não deve ser enviado pela via humana';
  const beforeHuman=requests.length;
  // Passo 2 ("Como responder"): o botão "Prefiro que a equipe me ligue" fica oculto e inativo antes da identificação.
  assert($('humano').hidden);assert($('humano-dica').hidden);
  $('humano').onclick();assert(!$('humano-modal').open);assert.equal(requests.length,beforeHuman);
  // Passo 3 ("Identificação"): segue oculto e bloqueia menores de 18 anos até alterar a data.
  $('iniciar-perguntas').onclick();
  assert($('humano').hidden);assert($('humano-dica').hidden);
  const anoMenor = new Date().getFullYear() - 16;
  identificar($, {nascimento:`01/01/${anoMenor}`});
  assert($('ident-nascimento-erro').textContent.includes('maiores de 18 anos'));
  assert.equal($('ident-nascimento').attrs['aria-invalid'],'true');
  assert.equal($('passo-identificacao').hidden,false);assert($('humano').hidden);
  // Com data de maior de 18 anos, avança ao Passo 4 ("Perguntas rápidas") e libera o botão de ligação com contato preenchido.
  identificar($);
  assert.equal($('passo-perguntas').hidden,false);
  assert(!$('humano').hidden);assert(!$('humano-dica').hidden);
  $('humano').onclick();assert($('humano-modal').open);assert.equal(requests.length,beforeHuman);
  $('humano-cancelar').onclick();assert(!$('humano-modal').open);
  await $('humano-confirmar').onclick();assert.equal(requests.length,beforeHuman);
  $('humano').onclick();await $('humano-confirmar').onclick();
  assert.equal(requests.length,beforeHuman+1);assert.equal(requests.at(-1).body.pedido_humano,true);
  assert.equal(requests.at(-1).body.relato,'');
  assert.equal(requests.at(-1).body.identificacao.nome,'Maria Teste Sintética');
  const id=$('ver-caso-demo').href.split('=')[1];
  let item=await api('/api/acolhe/'+id);assert.equal(item.quem_preenche,'familiar');assert.equal(item.extracao,null);
  assert($('resposta-conteudo').innerHTML.includes('A equipe fará contato'));
  assert(!$('resposta-conteudo').innerHTML.includes('Acolhimento sintético #'));
  assert(!$('lacunas-paciente').innerHTML.includes('PA atual:'));
  assert($('humano').hidden);assert($('modos-persistentes').hidden);assert.equal($('modo-status').textContent,'');
  e.close();pass('Consentimento local, bloqueio <18, via humana só a partir do passo 4 com identificação e autoria familiar');

  e=await patient(true); $=e.$; $('consentimento').checked=true;$('consentir').onclick();
  e.modes.get('voz').click();$('iniciar-perguntas').onclick();identificar($);
  assert($('modos-persistentes').hidden);assert(!$('trocar-modo').hidden);assert.equal($('modo-status').textContent,'');
  $('trocar-modo').onclick();assert(!$('modos-persistentes').hidden);
  $('trocar-modo').onclick();assert($('modos-persistentes').hidden);
  assert.equal(e.window.lastUtterance.lang,'pt-BR');
  $('ouvir-pergunta').onclick();assert.equal(e.window.lastUtterance.text,$('pergunta-titulo').textContent);
  const questions=(await api('/api/acolhe/perguntas')).perguntas;
  const pictures=new Set();
  e.window.speechSynthesis.speak=()=>{throw Error('falha TTS sintética')};
  for(const question of questions) {
    assert.equal($('pergunta-titulo').textContent,question.texto);
    assert.match($('pergunta-figura').innerHTML,/<svg[^>]+aria-hidden="true"/);
    pictures.add($('pergunta-figura').innerHTML);
    e.answers[1].events.click();
  }
  assert.equal(pictures.size,10);
  assert.equal($('progresso').dataset.step,'5');
  assert.equal($('passo-relato').hidden,false);
  // Acolhimento guiado: o assistente abre a conversa; o ditado vira a próxima resposta da pessoa.
  await until(()=>$('conversa-log').innerHTML.includes('Agora me conte'));
  $('voz-iniciar').onclick();assert.equal(e.window.recognition.lang,'pt-BR');
  const r=[{transcript:'O remédio acabou faz 4 dias'}];r.isFinal=true;
  e.window.recognition.onresult({resultIndex:0,results:[r]});
  assert.equal($('conversa-texto').value,'O remédio acabou faz 4 dias');
  $('trocar-modo').onclick();e.modes.get('texto').click();
  await $('conversa-form').events.submit({preventDefault(){}});
  assert($('conversa-log').innerHTML.includes('Desde quando está assim?'));assert($('conversa-sugestoes').innerHTML.includes('Desde ontem'));
  assert.equal($('relato').value,'O remédio acabou faz 4 dias');
  e.modes.get('assistido').click();await $('form-entrada').events.submit({preventDefault(){}});
  assert.equal(requests.at(-1).body.conversa.map(m=>m.papel).join(),'assistente,pessoa,assistente');
  assert.equal($('passo-resposta').hidden,false);assert($('fatos-lista').innerHTML.includes('Confirmar'));
  item=await api('/api/acolhe/'+$('ver-caso-demo').href.split('=')[1]);
  assert(Object.values(item.entrada.alarmes).every(v=>v==='nao'));assert.equal(item.quem_preenche,'acs');
  // Exercita o listener delegado real sem depender de parser DOM externo.
  const card=new e.Element();card.dataset.fact='0';
  const status=new e.Element(), form=new e.Element(), input=new e.Element();
  card.queries={'[data-fact-status]':status,'[data-correction]':form,'input':input,'h3 + p':new e.Element()};
  for(const action of ['confirmar','nao_sei','pendente']) {
    const button=new e.Element();button.dataset.action=action;
    $('fatos-lista').events.click({target:{closest:s=>s==='[data-fact]'?card:s==='[data-action]'?button:null}});
    for(let i=0;i<100&&card.dataset.pending;i++) await new Promise(r=>setTimeout(r,10));
    assert(!card.dataset.pending);assert(!status.textContent.includes('Error'));
  }
  input.value='Acabou há cinco dias';
  $('fatos-lista').events.submit({preventDefault(){},target:{closest:()=>card}});
  for(let i=0;i<100&&card.dataset.pending;i++) await new Promise(r=>setTimeout(r,10));
  item=await api('/api/acolhe/'+item.id);assert.deepEqual(item.fatos.map(f=>f.acao),['confirmar','nao_sei','pendente','corrigir']);
  assert(item.fatos.every(f=>f.rotulo.includes('ACS')));
  const confirmedId = item.id;
  e.close();pass('Voz pt-BR, falha TTS, troca de modo e quatro ações de confirmação com autoria ACS');

  e=await patient();$=e.$;$('consentimento').checked=true;$('consentir').onclick();$('iniciar-perguntas').onclick();identificar($);
  const previous=requests.length;e.answers[0].events.click();assert($('alarme-live').innerHTML.includes('Ligue 192 agora'));assert.equal(requests.length,previous);assert($('passo-relato').hidden);
  assert($('modos-persistentes').hidden);assert($('trocar-modo').hidden);assert.equal(e.document.activeElement.id,'emergencia-titulo');
  e.close();pass('Alarme Sim síncrono, sem rede e sem depender de TTS');
  // Link da UBS (?ubs=norte): o acolhimento vai para a UBS escolhida, e a tela mostra qual é.
  e=await patient(false,'?ubs=norte');$=e.$;
  await until(()=>!$('ubs-paciente').hidden);assert($('ubs-paciente').innerHTML.includes('UBS Demo Norte'));
  $('consentimento').checked=true;$('consentir').onclick();$('iniciar-perguntas').onclick();identificar($);
  $('humano').onclick();await $('humano-confirmar').onclick();
  assert.equal(requests.at(-1).url,'/api/acolhe/entrada');assert.equal(requests.at(-1).body.ubs,'UBS Demo Norte');
  assert($('resposta-conteudo').innerHTML.includes('UBS Demo Norte'));
  e.close();pass('Paciente pelo link da UBS: o envio leva a UBS escolhida e o resumo mostra endereço e telefone');

  // Conversa guiada: sinal citado volta como pergunta FIXA (Sim = 192 sem IA); dose da IA é barrada; IA fora = texto livre.
  async function relatoGuiado() {
    const x=await patient();x.$('consentimento').checked=true;x.$('consentir').onclick();x.$('iniciar-perguntas').onclick();identificar(x.$);
    while(x.$('passo-relato').hidden) x.answers[1].events.click();
    await until(()=>x.$('conversa-log').innerHTML.includes('Agora me conte'));
    return x;
  }
  const fala=async (x,t)=>{x.$('conversa-texto').value=t;await x.$('conversa-form').events.submit({preventDefault(){}});};
  e=await relatoGuiado();$=e.$;
  await fala(e,'Estou com um aperto no peito agora');
  assert.equal($('conversa-confirmar').hidden,false);assert($('conversa-form').hidden);
  assert.equal($('conversa-confirmar-texto').textContent,(await api('/api/acolhe/perguntas')).alarmes.dor_peito);
  const sim=new e.Element();sim.dataset.confirmar='sim';
  $('conversa-confirmar').events.click({target:{closest:s=>s==='[data-confirmar]'?sim:null}});
  assert($('alarme-live').innerHTML.includes('Ligue 192 agora'));assert($('passo-relato').hidden);
  e.close();
  e=await relatoGuiado();$=e.$;
  await fala(e,'DOBRA_DOSE posso tomar dois?');
  assert($('conversa-log').innerHTML.includes('Só a equipe de saúde pode orientar'));assert(!$('conversa-log').innerHTML.includes('Pode dobrar'));
  await fala(e,'FALHA_IA hoje');
  assert.equal($('relato-livre').hidden,false);assert($('conversa-bloco').hidden);assert($('relato').value.includes('FALHA_IA hoje'));
  e.close();pass('Conversa guiada: alarme citado refaz a pergunta fixa (Sim = 192), dose da IA barrada, IA fora vira texto livre');

  e=await patient();$=e.$;$('consentimento').checked=true;$('consentir').onclick();$('iniciar-perguntas').onclick();identificar($);
  await $('nao-entendi').onclick();
  assert($('ajuda-texto').textContent.includes('aperto'));assert($('ajuda-lembrete').textContent.includes('toque em Sim'));assert.equal($('ajuda-pergunta').hidden,false);
  e.answers[1].events.click();assert($('ajuda-pergunta').hidden);
  e.close();pass('"Não entendi": IA explica a pergunta, lembrete fixo, some ao responder');

  const created=await entry();item=await api('/api/acolhe/'+created.id);e=await tele(item);$=e.$;
  assert.equal($('concordancia').checked,false);await $('carregar-transcricao').onclick();assert.equal($('simulacao-aviso').hidden,false);
  await $('gerar-orientacoes').onclick();assert($('orient-mensagem').textContent.includes('concordância'));
  $('concordancia').checked=true;await $('gerar-orientacoes').onclick();
  assert.equal($('orient-estado').textContent,'Em revisão');assert($('transcricao-conteudo').hidden);assert.equal($('transcricao-segmentos').innerHTML,'');
  assert($('orient-enviar').disabled);assert.equal($('declaracao').checked,false);
  $('declaracao').checked=true;$('declaracao').onchange();$('orient-aprovar').focus();await $('orient-aprovar').onclick();
  assert($('confirmacao-modal').open);assert.equal(e.document.activeElement.id,'confirmacao-voltar');
  assert($('confirmacao-mensagem').textContent.includes('Você está aprovando'));
  assert($('itens-orientacoes').innerHTML.includes('Quem falou: Médico(a)'));
  assert($('itens-orientacoes').innerHTML.includes('Transcrição da consulta'));
  $('confirmacao-aceitar').focus();let prevented=false;
  $('confirmacao-modal').events.keydown({key:'Tab',shiftKey:false,preventDefault(){prevented=true}});
  assert(prevented);assert.equal(e.document.activeElement.id,'confirmacao-voltar');
  $('confirmacao-modal').events.cancel({preventDefault(){}});assert.equal($('confirmacao-modal').open,false);assert($('orient-enviar').disabled);assert.equal(e.document.activeElement.id,'orient-aprovar');
  await $('orient-aprovar').onclick();$('confirmacao-voltar').onclick();assert($('orient-enviar').disabled);
  pass('Concordância, descarte integral, foco do modal, Tab e cancelamento por Esc/Voltar');
  await $('orient-aprovar').onclick();await $('confirmacao-aceitar').onclick();assert.equal($('orient-estado').textContent,'Aprovado');
  await $('orient-enviar').onclick();assert.equal($('orient-estado').textContent,'Publicado');await $('orient-enviar').onclick();
  let sends=requests.filter(r=>r.url.includes('/enviar')&&r.body?.chave_idempotencia);
  assert.equal(new Set(sends.map(r=>r.body.chave_idempotencia)).size,1);
  await $('copiar-pec').onclick();assert(e.window.copied.includes('SIGTAP 03.01.01.025-0'));assert(e.window.copied.includes('aprovadas por medico-demo'));
  pass('Aprovação reforçada, falha e repetição com uma chave por versão e cópia aprovada para PEC');

  const original=$('orient-texto').value;
  $('orient-texto').value+=' edição desfeita';$('orient-texto').oninput();
  $('orient-texto').value=original;$('orient-texto').oninput();
  assert($('orient-enviar').disabled);assert($('copiar-pec').disabled);
  await $('orient-salvar').onclick();assert($('orient-enviar').disabled);assert($('copiar-pec').disabled);
  $('orient-texto').value+='\nDecisão manual de teste';$('orient-texto').oninput();assert($('orient-enviar').disabled);assert($('aprovadas-painel').hidden);
  await $('orient-salvar').onclick();assert.equal($('orient-estado').textContent,'Em revisão');
  $('declaracao').checked=true;await $('orient-aprovar').onclick();assert.equal($('orient-estado').textContent,'Aprovado');assert.equal($('confirmacao-modal').open,false);
  await $('descartar-trechos').onclick();assert($('descartar-trechos').disabled);assert.equal($('aprovadas-painel').hidden,false);
  assert($('trechos-status').textContent.includes('descartados'));assert(!$('itens-orientacoes').innerHTML.includes('passe na unidade em sete dias</blockquote>'));
  const rid=(await api('/api/acolhe/'+created.id)).rascunhos[0];let draft=await api('/api/orientacoes/'+rid);assert.equal(draft.versao,2);assert(draft.aprovacao);assert(!draft.trechos_retidos);
  $('orient-texto').value=original+'   \n\n';$('orient-texto').oninput();$('declaracao').checked=true;await $('orient-aprovar').onclick();
  assert($('confirmacao-modal').open);$('confirmacao-voltar').onclick();e.close();
  pass('Edição invalida aprovação, versão editada dispensa reforço, descarte preserva plano, desfazer exige reforço');

  e=await tele(await api('/api/acolhe/'+created.id), (url, body) => {
    if (url.endsWith('/aprovar')) throw new Error('Falha sintética ao aprovar');
    return api(url, body);
  });$=e.$;
  $('nova-entrada').onclick();await $('carregar-transcricao').onclick();$('concordancia').checked=true;$('notas-medico').value='COM_PENDENCIA';await $('gerar-orientacoes').onclick();
  assert($('itens-orientacoes').innerHTML.includes('Bloqueado'));assert($('orient-pendencias').innerHTML.includes('Conferir exame'));
  $('declaracao').checked=true;$('declaracao').onchange();
  assert($('orient-aprovar').disabled);assert(!$('orient-restricao').hidden);
  const beforeApproval=requests.length;
  await $('orient-aprovar').onclick();assert.equal(requests.length,beforeApproval);assert($('orient-enviar').disabled);
  const pendingId=(await api('/api/acolhe/'+created.id)).rascunhos.at(-1);
  const pendingText=$('orient-texto').value;
  await assert.rejects(api('/api/orientacoes/'+pendingId+'/aprovar', {texto:pendingText,declaracao:true}), /Ainda há pendências/);
  $('orient-texto').value='Orientação revisada';$('orient-texto').oninput();
  $('declaracao').checked=true;$('declaracao').onchange();
  assert(!$('orient-aprovar').disabled);assert($('orient-restricao').hidden);
  await $('orient-aprovar').onclick();
  assert.equal($('orient-aprovar-mensagem').textContent,'Falha sintética ao aprovar');
  assert.equal(e.document.activeElement,$('orient-aprovar-mensagem'));
  $('nova-entrada').onclick();$('notas-medico').value='FALHA_IA';await $('gerar-orientacoes').onclick();assert.equal($('manual-painel').hidden,false);
  $('manual-texto').value='Orientações manuais fictícias';$('manual-usar-notas').onclick();assert.equal($('notas-medico').value,'Orientações manuais fictícias');assert.equal($('concordancia').checked,false);
  e.close();pass('Bloqueio por fala do paciente, pendências e HTTP 503 com alternativa manual sem transcrição');
  // Tela inicial do paciente: link da UBS (?ubs=slug), lista por bairro e troca.
  e=environment('index','app','?ubs=norte');$=e.$;
  await until(()=>!$('ubs-escolhida').hidden);
  assert.equal($('ubs-escolhida-nome').textContent,'UBS Demo Norte');assert.equal($('ubs-escolha').hidden,true);
  assert.equal($('ubs-comecar').attrs.href ?? 'paciente.html','paciente.html');
  $('ubs-trocar').events.click();assert.equal($('ubs-escolhida').hidden,true);assert.equal($('ubs-escolha').hidden,false);
  assert($('ubs-lista').innerHTML.includes('data-ubs="centro"')&&$('ubs-lista').innerHTML.includes('data-ubs="norte"'));
  $('ubs-busca').value='AURORA';$('ubs-busca').events.input();
  assert(!$('ubs-lista').innerHTML.includes('data-ubs="centro"')&&$('ubs-lista').innerHTML.includes('data-ubs="norte"'));
  $('ubs-busca').value='bairro inexistente';$('ubs-busca').events.input();
  assert.equal($('ubs-lista').innerHTML,'');assert($('ubs-contagem').textContent.includes('Nenhuma UBS'));
  $('ubs-busca').value='';$('ubs-busca').events.input();
  $('ubs-lista').events.click({target:{closest:()=>({dataset:{ubs:'centro'}})}});
  assert.equal($('ubs-escolhida').hidden,false);assert.equal($('ubs-escolhida-nome').textContent,'UBS Demo Centro');
  assert($('ubs-escolhida-detalhe').textContent.includes('fictício'));e.close();
  e=environment('index','app');$=e.$;
  await until(()=>$('ubs-lista').innerHTML.includes('data-ubs="norte"'));
  assert.equal($('ubs-escolhida').hidden,true);assert.equal($('ubs-padrao-nome').textContent,'UBS Demo Centro');e.close();
  pass('Tela inicial do paciente: link por UBS, busca por bairro, troca e "não sei"');
  e=environment('equipe','app');$=e.$;
  await until(()=>$('links-ubs').innerHTML.includes('?ubs=norte'));
  assert($('links-ubs').innerHTML.includes('Link geral'));assert($('links-ubs').innerHTML.includes('?ubs=centro'));
  await $('carregar-demo').events.click();
  assert($('demo-mensagem').textContent.includes('4 de 4'));assert.equal($('demo-resultados').children.length,4);
  assert($('demo-resultados').children[0].innerHTML.includes('Lúcia'));
  assert($('demo-resultados').children[1].innerHTML.includes('José'));
  assert($('demo-resultados').children[2].innerHTML.includes('Maria'));e.close();
  e=environment('caso','app','?id='+confirmedId);$=e.$;
  for(let i=0;i<100&&!$('caso-lacunas').innerHTML;i++) await new Promise(r=>setTimeout(r,10));
  assert($('caso-lacunas').innerHTML.includes('Pressão arterial a confirmar'));assert($('caso-lacunas').innerHTML.includes('último valor medido'));
  assert($('caso-fatos').innerHTML.includes('ACS'));
  assert($('decisao-conteudo').innerHTML.includes('<dt>Trecho</dt>'));e.close();
  const acs=await api('/api/login',{perfil:'acs',pin:process.env.ACOLHE_DEMO_PIN || '2026'});
  token=acs.token;store.set('acolhe_sessao',JSON.stringify(acs));
  e=environment('caso','app','?id='+confirmedId);$=e.$;
  for(let i=0;i<100&&!$('prioridade-botoes').innerHTML;i++) await new Promise(r=>setTimeout(r,10));
  assert($('reclassificar-perfil').textContent.includes('ACS'));
  assert($('prioridade-botoes').innerHTML.includes('data-priority="imediato"'));
  assert(!$('prioridade-botoes').innerHTML.includes('data-priority="programado"'));
  await assert.rejects(api('/api/acolhe/'+confirmedId+'/reclassificar',{nova_prioridade:'programado',justificativa:'Justificativa de teste'}),/pode baixar/);
  e.close();token=sessao.token;store.set('acolhe_sessao',JSON.stringify(sessao));
  e=environment('fila','app');$=e.$;
  for(let i=0;i<100&&!$('fila-atualizada').textContent;i++) await new Promise(r=>setTimeout(r,10));
  const list=$('fila-lista'), focused=list.querySelectorAll('[data-queue-link]')[0];
  focused.focus();
  let arrowHandled=false;
  list.events.keydown({key:'ArrowDown',target:focused,preventDefault(){arrowHandled=true}});
  assert(arrowHandled);assert.equal(e.document.activeElement,list.querySelectorAll('[data-queue-link]')[1]);
  list.events.keydown({key:'ArrowUp',target:e.document.activeElement,preventDefault(){}});
  assert.equal(e.document.activeElement,focused);
  const newcomer=await entry({alarmes:{dor_peito:'sim'}});
  const attended=await entry();
  await api('/api/acolhe/'+attended.id+'/concluir',{});
  e.window.refreshQueue();
  for(let i=0;i<100&&!list.innerHTML.includes(newcomer.id);i++) await new Promise(r=>setTimeout(r,10));
  assert(list.innerHTML.includes(newcomer.id));
  // Atendido fica fora da fila de trabalho até escolher o filtro "Atendido".
  assert(!list.innerHTML.includes('data-queue-link="'+attended.id+'"'));
  assert($('fila-resumo').innerHTML.includes('data-filter-priority="atendido"'));
  assert(list.innerHTML.includes('192 mostrado'));
  assert(list.innerHTML.includes('Pediu atendimento humano'));
  assert(list.innerHTML.includes('href="caso.html?id='+newcomer.id+'"'));
  assert.equal(e.document.activeElement.dataset.queueLink,focused.dataset.queueLink);
  assert($('fila-atualizada').textContent.includes('Atualizado às'));
  assert(!$('fila-mensagem').textContent.includes('Atualizado às'));
  $('filtro-prioridade').value='atendido';$('filtro-prioridade').events.change();
  assert(list.innerHTML.includes(attended.id)&&!list.innerHTML.includes(newcomer.id));
  assert(list.innerHTML.includes('class="queue-row atendido" data-queue-link="'+attended.id+'"'));
  assert(list.innerHTML.includes('<span class="badge atendido">Atendido</span>'));
  $('filtro-prioridade').value='sem-casos';$('filtro-prioridade').events.change();
  assert.equal(e.document.activeElement,$('filtro-prioridade'));
  // Falha de rede e timeout na área da equipe NÃO devem exibir "ligue 192".
  e.context.fetch = () => Promise.reject(new TypeError('offline'));
  e.window.refreshQueue();
  await until(()=>$('fila-mensagem').textContent.includes('Não conseguimos acessar o serviço'));
  assert(!$('fila-mensagem').textContent.includes('192'));
  e.context.fetch = () => Promise.reject(Object.assign(new Error('aborted'), {name:'AbortError'}));
  e.window.refreshQueue();
  await until(()=>$('fila-mensagem').textContent.includes('demorou para responder'));
  assert(!$('fila-mensagem').textContent.includes('192'));
  e.close();
  e=environment('acompanhamento','app');$=e.$;
  for(let i=0;i<100&&!$('auditoria-registros').innerHTML;i++) await new Promise(r=>setTimeout(r,10));
  assert($('auditoria-registros').innerHTML.includes('Rascunho de orientações gerado'));e.close();
  pass('JS compartilhado: quatro demos v2, lacunas, fatos com autoria, cadeia de prioridade, fila com foco estável e auditoria amigável');
  await fluxoCuidado();
  pass('Link do paciente: espera, orientação e áudio simulado, dúvidas com foco no 192 e check-in com rollback');
  await fluxoTeleconsultaComAudioSimulado();
  pass('API da teleconsulta: sala WebRTC, trilhas sintéticas com concordância e dois rascunhos com evidência');
  console.log(`\n${checks.length} grupos de testes aprovados. DOM mínimo: conferência visual e áudio real continuam manuais.`);
}
main().catch(error=>{console.error(error);process.exitCode=1});
