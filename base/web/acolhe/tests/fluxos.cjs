/* Testa os handlers reais com um DOM mínimo em memória e endpoints reais locais.
   Não substitui a conferência visual, as permissões de áudio ou o dialog nativo. */
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const root = path.resolve(__dirname, '..');
const base = process.env.ACOLHE_TEST_SERVER || 'http://127.0.0.1:8769';
const requests = [], store = new Map(), checks = [];
let token = '';
const states = ['rascunho', 'em_revisao', 'aprovado', 'envio_pendente', 'enviado', 'falha_envio'];
async function api(url, body) {
  requests.push({url, body});
  const r = await fetch(base + url, {method: body === undefined ? 'GET' : 'POST', headers: {'Content-Type':'application/json', ...(token ? {Authorization: 'Bearer ' + token} : {})}, ...(body === undefined ? {} : {body:JSON.stringify(body)})});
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
    n.value=match[0].match(/\bvalue="([^"]*)"/)?.[1] || ''; elements.set(n.id,n);
  }
  const $ = id => { if (!elements.has(id)) elements.set(id,new Element(id)); return elements.get(id); };
  const answers = ['sim','nao','nao_sei'].map(value => {const n=new Element();n.dataset.resposta=value;return n;});
  const modes = new Map(['voz','texto','assistido'].map(v => [v,{ remove(){modes.delete(v)} }]));
  $('modo').value='texto'; $('autor-ajuda').value='acs';
  $('modo').querySelector = selector => modes.get(selector.match(/value="(.*?)"/)[1]);
  $('orient-etapas').children=states.map(value => {const n=new Element();n.dataset.state=value;return n;});
  for (const step of ['consentimento','autor','perguntas','relato','resposta']) $(`passo-${step}-heading`);
  document={activeElement:null, body:{dataset:{page: file === "index" ? "inicio" : file}}, getElementById: $, querySelectorAll(selector) {
    if (selector === '[data-resposta]') return answers;
    if (selector === '[data-tts]') return [$('ouvir-pergunta'),$('ouvir-final')];
    return selector.split(',').map(s => $(s.trim().replace(/^#/,'')));
  }, createElement(){return new Element()}};
  const window={location:{search}, events:{},addEventListener(name,fn){this.events[name]=fn},crypto:require('node:crypto').webcrypto};
  const timers = new Set();
  const context = vm.createContext({window, document, navigator:{clipboard:{async writeText(text){window.copied=text}}}, crypto:window.crypto,
    sessionStorage:{getItem:k=>store.get(k),setItem:(k,v)=>store.set(k,v)},localStorage:{getItem:()=>null,setItem(){}},
    setTimeout(fn,ms){const timer=setTimeout(fn,ms);timer.unref();timers.add(timer);return timer},clearTimeout,
    console, Date, Map, encodeURIComponent, URLSearchParams, AbortController, fetch:(url,options)=>fetch(base+url,options)});
  const esc = value => String(value ?? '').replace(/[<>]/g,'');
  const feedback = (id,text) => {$(id).textContent=text};
  vm.runInContext(fs.readFileSync(path.join(root,script+'.js'),'utf8'),context);
  return {$,window,context,document,Element,answers,modes,feedback,esc,close(){timers.forEach(clearTimeout);window.events.pagehide?.()}};
}
async function entry(extra={}) {
  const q=await api('/api/acolhe/perguntas');
  return api('/api/acolhe/entrada',{consentimento:true,quem_preenche:'acs',relato:'O remédio acabou faz 4 dias',alarmes:Object.fromEntries(Object.keys(q.alarmes).map(k=>[k,'nao'])),...extra});
}
function pass(name) { checks.push(name);console.log('OK',name); }
async function tele(item) {
  const e=environment('teleconsulta');
  await e.window.AcolheTele({$:e.$,api,esc:e.esc,feedback:e.feedback,caseURL:()=>'',dateText:v=>v,badge:()=>'',places:{},iaWarning:()=>'',warningsHTML:()=>'',reasonsHTML:()=>'',gapsHTML:()=>'',factsHTML:()=>'',selectCase:async(_,load)=>load(item),readAgenda:()=>({}),agendaHTML:()=>'',agendaKey:'test'});
  return e;
}
async function patient(voice=false) {
  const e=environment('paciente');
  e.window.speechSynthesis={cancel(){},speak(u){e.window.lastUtterance=u}};
  e.context.SpeechSynthesisUtterance=e.window.SpeechSynthesisUtterance=class {constructor(text){this.text=text}};
  if (voice) e.window.SpeechRecognition=class {constructor(){e.window.recognition=this}start(){this.onstart()}stop(){this.onend()}};
  await e.window.AcolhePatient({$:e.$,api,esc:e.esc,feedback:e.feedback,caseURL:()=>'',warningsHTML:()=>'',iaWarning:()=>''});
  return e;
}
async function main() {
  // Telas da equipe exigem sessão (login de demonstração); o perfil médico cobre fila, revisão e teleconsulta.
  const sessao = await api('/api/login', {perfil: 'medico', pin: process.env.ACOLHE_DEMO_PIN || '2026'});
  token = sessao.token; store.set('acolhe_sessao', JSON.stringify(sessao));
  let e=await patient(false), $=e.$;
  assert(!e.modes.has('voz')); $('consentimento').checked=true; $('consentir').onclick();
  $('modo').value='assistido'; $('autor-ajuda').value='familiar'; $('modo').events.change();
  await $('humano').onclick();
  const id=$('resposta-conteudo').innerHTML.match(/#([a-f0-9]{8})/)[1];
  let item=await api('/api/acolhe/'+id); assert.equal(item.quem_preenche,'familiar');assert.equal(item.extracao,null);
  assert($('resposta-conteudo').innerHTML.includes('A equipe fará contato'));
  e.close();pass('Ausência de STT e via humana sem relato, preservando autoria familiar');

  e=await patient(true); $=e.$; $('consentimento').checked=true;$('consentir').onclick();
  $('modo').value='voz';$('modo').events.change();$('iniciar-perguntas').onclick();
  assert.equal(e.window.lastUtterance.lang,'pt-BR');
  const n=(await api('/api/acolhe/perguntas')).alarmes;
  e.window.speechSynthesis.speak=()=>{throw Error('falha TTS sintética')};
  for(const _ of Object.keys(n)) e.answers[1].events.click();
  $('voz-iniciar').onclick();assert.equal(e.window.recognition.lang,'pt-BR');
  const r=[{transcript:'O remédio acabou faz 4 dias'}];r.isFinal=true;
  e.window.recognition.onresult({resultIndex:0,results:[r]});
  $('modo').value='texto';$('modo').events.change(); assert.equal($('relato').value,'O remédio acabou faz 4 dias');
  $('modo').value='assistido';$('modo').events.change();await $('form-entrada').events.submit({preventDefault(){}});
  assert.equal($('passo-resposta').hidden,false);assert($('fatos-lista').innerHTML.includes('Confirmar'));
  item=await api('/api/acolhe/'+$('resposta-conteudo').innerHTML.match(/#([a-f0-9]{8})/)[1]);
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

  e=await patient();$=e.$;$('consentimento').checked=true;$('consentir').onclick();$('iniciar-perguntas').onclick();
  const previous=requests.length;e.answers[0].events.click();assert($('alarme-live').innerHTML.includes('Ligue 192 agora'));assert.equal(requests.length,previous);assert($('passo-relato').hidden);
  e.close();pass('Alarme Sim síncrono, sem rede e sem depender de TTS');

  const created=await entry();item=await api('/api/acolhe/'+created.id);e=await tele(item);$=e.$;
  assert.equal($('concordancia').checked,false);await $('carregar-transcricao').onclick();assert.equal($('simulacao-aviso').hidden,false);
  await $('gerar-orientacoes').onclick();assert($('orient-mensagem').textContent.includes('concordância'));
  $('concordancia').checked=true;await $('gerar-orientacoes').onclick();
  assert.equal($('orient-estado').textContent,'Em revisão');assert($('transcricao-conteudo').hidden);assert.equal($('transcricao-segmentos').innerHTML,'');
  assert($('orient-enviar').disabled);assert.equal($('declaracao').checked,false);
  $('declaracao').checked=true;$('declaracao').onchange();$('orient-aprovar').focus();await $('orient-aprovar').onclick();
  assert($('confirmacao-modal').open);assert.equal(e.document.activeElement.id,'confirmacao-voltar');
  $('confirmacao-aceitar').focus();let prevented=false;
  $('confirmacao-modal').events.keydown({key:'Tab',shiftKey:false,preventDefault(){prevented=true}});
  assert(prevented);assert.equal(e.document.activeElement.id,'confirmacao-voltar');
  $('confirmacao-modal').events.cancel({preventDefault(){}});assert.equal($('confirmacao-modal').open,false);assert($('orient-enviar').disabled);
  await $('orient-aprovar').onclick();$('confirmacao-voltar').onclick();assert($('orient-enviar').disabled);
  pass('Concordância, descarte integral, foco do modal, Tab e cancelamento por Esc/Voltar');
  await $('orient-aprovar').onclick();await $('confirmacao-aceitar').onclick();assert.equal($('orient-estado').textContent,'Aprovado');
  await $('orient-falha').onclick();assert.equal($('orient-estado').textContent,'Falha de envio');
  await $('orient-enviar').onclick();assert.equal($('orient-estado').textContent,'Enviado');await $('orient-enviar').onclick();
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

  e=await tele(await api('/api/acolhe/'+created.id));$=e.$;
  $('nova-entrada').onclick();await $('carregar-transcricao').onclick();$('concordancia').checked=true;$('notas-medico').value='COM_PENDENCIA';await $('gerar-orientacoes').onclick();
  assert($('itens-orientacoes').innerHTML.includes('Bloqueado'));assert($('orient-pendencias').innerHTML.includes('Conferir exame'));
  $('declaracao').checked=true;await $('orient-aprovar').onclick();assert($('orient-mensagem').textContent.includes('Ainda há pendências'));assert($('orient-enviar').disabled);
  $('nova-entrada').onclick();$('notas-medico').value='FALHA_IA';await $('gerar-orientacoes').onclick();assert.equal($('manual-painel').hidden,false);
  $('manual-texto').value='Orientações manuais fictícias';$('manual-usar-notas').onclick();assert.equal($('notas-medico').value,'Orientações manuais fictícias');assert.equal($('concordancia').checked,false);
  e.close();pass('Bloqueio por fala do paciente, pendências e HTTP 503 com alternativa manual sem transcrição');
  e=environment('index','app');$=e.$;
  await $('carregar-demo').events.click();
  assert($('demo-mensagem').textContent.includes('3 de 3'));assert.equal($('demo-resultados').children.length,3);
  assert($('demo-resultados').children[0].innerHTML.includes('Lúcia'));
  assert($('demo-resultados').children[1].innerHTML.includes('José'));
  assert($('demo-resultados').children[2].innerHTML.includes('Maria'));e.close();
  e=environment('caso','app','?id='+confirmedId);$=e.$;
  for(let i=0;i<100&&!$('caso-lacunas').innerHTML;i++) await new Promise(r=>setTimeout(r,10));
  assert($('caso-lacunas').innerHTML.includes('PA atual: não informada'));
  assert($('caso-fatos').innerHTML.includes('ACS'));
  assert($('decisao-conteudo').innerHTML.includes('→ Trecho'));e.close();
  e=environment('acompanhamento','app');$=e.$;
  for(let i=0;i<100&&!$('auditoria-registros').innerHTML;i++) await new Promise(r=>setTimeout(r,10));
  assert($('auditoria-registros').innerHTML.includes('Rascunho de orientações gerado'));e.close();
  pass('JS compartilhado: três demos v2, lacunas, fatos com autoria, cadeia de prioridade e auditoria amigável');
  console.log(`\n${checks.length} grupos de testes de handlers aprovados. DOM mínimo: conferência visual e áudio real continuam manuais.`);
}
main().catch(error=>{console.error(error);process.exitCode=1});
