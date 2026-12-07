// PPTX nativo (texto editável, gráfico nativo, notas do apresentador) dos 12 slides principais.
// Uso: node gerar_pptx.mjs  →  AcolheAPS_pitch.pptx
import PptxGenJS from "pptxgenjs";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const raiz = path.dirname(fileURLToPath(import.meta.url));
const cap = (n) => path.join(raiz, "midia", "capturas", `${n}.jpg`);
// Logo oficial do kit da marca (versão para fundo escuro), na proporção original 1928×513.
const LOGO_RAZAO = 1928 / 513;
const logo = (s, x, y, h) => s.addImage({ path: path.join(raiz, "midia", "marca", "logo-horizontal-dark.png"), x, y, w: h * LOGO_RAZAO, h });
const C = { navy: "0A1929", navy2: "13283E", line: "2A4560", teal: "0D9488", turq: "5EEAD4", ink: "F1F5F9", muted: "94A3B8", muted2: "B6C2D1", amber: "F5B83D", red: "F87171", redBg: "4A1424", gray: "64748B" };
const F = { tit: "Segoe UI Black", corpo: "Segoe UI", forte: "Segoe UI Semibold" };

const pptx = new PptxGenJS();
pptx.layout = "LAYOUT_WIDE"; // 13,333 × 7,5 pol
pptx.title = "AcolheAPS · Pitch · IA Med Challenge 2026";
pptx.company = "Equipe AcolheAPS";

// notas: as mesmas do deck Reveal (extraídas da fonte)
const fonte = fs.readFileSync(path.join(raiz, "fonte", "slides.html"), "utf8");
const notas = [...fonte.matchAll(/<aside class="notes">([\s\S]*?)<\/aside>/g)].map((m) => m[1].trim());

const semPagina = new Set();
const faixa = (s, t) => s.addText(t, { x: 0.62, y: 6.2, w: 12.1, h: 0.58, fontFace: F.forte, fontSize: 16, color: C.ink, margin: 0.15, shape: pptx.ShapeType.roundRect, rectRadius: 0.08, fill: { color: "0F3B3D" }, line: { color: "2D8C80" }, valign: "middle" });
function base(titulo, kicker, tam = 34) {
  const s = pptx.addSlide();
  s.background = { color: C.navy };
  if (kicker) s.addText(kicker.toUpperCase(), { x: 0.62, y: 0.42, w: 9, h: 0.35, fontFace: F.forte, fontSize: 13, color: C.turq, charSpacing: 3, margin: 0 });
  if (titulo) s.addText(titulo, { x: 0.62, y: 0.78, w: 12.1, h: 0.85, fontFace: F.tit, fontSize: tam, color: C.ink, margin: 0, valign: "top" });
  return s;
}
const card = (s, x, y, w, h, extra = {}) => s.addShape(pptx.ShapeType.roundRect, { x, y, w, h, rectRadius: 0.12, fill: { color: C.navy2 }, line: { color: C.line, width: 0.75 }, ...extra });
const txt = (s, t, o) => s.addText(t, { fontFace: F.corpo, color: C.muted2, margin: 0, valign: "top", ...o });
const tag = (s, t, x, y, cor) => s.addText(t.toUpperCase(), { x, y, w: 1.25, h: 0.26, fontFace: F.forte, fontSize: 9, color: cor, align: "center", valign: "middle", margin: 0, charSpacing: 2, shape: pptx.ShapeType.roundRect, rectRadius: 0.05, line: { color: cor, width: 0.75 } });
const celular = (s, img, x, y, w) => { const h = w * 844 / 390; s.addShape(pptx.ShapeType.roundRect, { x: x - 0.07, y: y - 0.07, w: w + 0.14, h: h + 0.14, rectRadius: 0.25, fill: { color: "050B12" }, line: { color: "2A3B4D", width: 1 } }); s.addImage({ path: img, x, y, w, h, rounding: false, sizing: { type: "cover", w, h } }); };
const janela = (s, img, x, y, w, h) => { s.addShape(pptx.ShapeType.rect, { x, y, w, h: 0.18, fill: { color: "E7ECF1" }, line: { color: "E7ECF1" } }); s.addImage({ path: img, x, y: y + 0.18, w, h: h - 0.18, sizing: { type: "crop", x: 0, y: 0, w, h: h - 0.18 } }); };
const sizeOf = (n) => { const b = fs.readFileSync(cap(n)); let i = 2; while (i < b.length) { const m = b[i + 1], len = b.readUInt16BE(i + 2); if (m >= 0xc0 && m <= 0xc3) return { h: b.readUInt16BE(i + 5), w: b.readUInt16BE(i + 7) }; i += 2 + len; } };
const imgFit = (s, n, x, y, w) => { const { w: iw, h: ih } = sizeOf(n); s.addImage({ path: cap(n), x, y, w, h: w * ih / iw }); return w * ih / iw; };

// 1 · Abertura
{
  const s = base(null, null);
  logo(s, 0.62, 0.45, 0.78);
  s.addText("IA MED CHALLENGE 2026 · TRILHA 1 · CONECTA APS", { x: 7.6, y: 0.62, w: 5.1, h: 0.4, fontFace: F.forte, fontSize: 12, color: C.turq, align: "right", margin: 0, charSpacing: 2 });
  s.addText([{ text: "Inteligência que aproxima.\n", options: { color: C.ink } }, { text: "Cuidado que continua.", options: { color: C.turq } }], { x: 0.62, y: 1.75, w: 6.2, h: 2.2, fontFace: F.tit, fontSize: 40, margin: 0, valign: "top" });
  txt(s, "Plataforma modular de IA, telemedicina e continuidade do cuidado na Atenção Primária à Saúde.", { x: 0.62, y: 4.0, w: 5.6, h: 1.0, fontSize: 17 });
  const eq = [["Pedro Alano Portela", "Ciência da Computação"], ["João Pedro de Godoy Pitaluga", "Medicina, UNIFIMES — Campus Trindade"], ["Bruno Massahiro Watanabe", "Ciência da Computação"], ["Eduardo Civitate Peuvrie Sigilião", "Ciência da Computação"]];
  eq.forEach(([n, p], i) => s.addText([{ text: n, options: { bold: true, color: C.ink, fontSize: 13, breakLine: true } }, { text: p, options: { color: C.muted, fontSize: 11 } }], { x: 0.62 + (i % 2) * 2.5, y: 5.15 + Math.floor(i / 2) * 0.82, w: 2.45, h: 0.78, fontFace: F.corpo, margin: 0, valign: "top" }));
  s.addShape(pptx.ShapeType.roundRect, { x: 6.55, y: 1.85, w: 6.15, h: 3.95, rectRadius: 0.1, fill: { color: "050B12" }, line: { color: "2A3B4D" } });
  s.addImage({ path: cap("eq_fila"), x: 6.7, y: 2.0, w: 5.85, h: 3.65, sizing: { type: "cover", w: 5.85, h: 3.65 } });
  s.addShape(pptx.ShapeType.rect, { x: 6.2, y: 5.8, w: 6.85, h: 0.16, fill: { color: "22364B" }, line: { color: "22364B" } });
  celular(s, cap("cel_entrada"), 5.55, 2.45, 1.75);
  txt(s, "Capturas reais do protótipo, com dados sintéticos", { x: 5.9, y: 7.05, w: 5.2, h: 0.3, fontSize: 10, color: C.muted, align: "right" });
}
// 2 · O problema (três indicadores, produtividade como evidência externa)
{
  const s = base("Filas cheias. Equipes sobrecarregadas.", "O problema");
  const c = [["ACESSO", null, "80% a 85%", C.turq, "dos problemas de saúde mais frequentes e relevantes da população podem ser resolvidos por uma Atenção Primária resolutiva", "ANS, Nota Técnica da Consulta Pública 66, item 5.1.1, p. 8 · cita Starfield, Mendes e Almeida et al."],
    ["SOBRECARGA", "Evidência externa", "49,2%", C.amber, "do tempo de trabalho ambulatorial vai para prontuário eletrônico e atividades de escritório; só 27% é contato clínico direto", "Sinsky et al., Annals of Internal Medicine, 2016 · 57 médicos nos EUA"],
    ["IA NA DOCUMENTAÇÃO", "Evidência externa", "−9,5%", C.amber, "no tempo de documentação com uma das ferramentas de IA, em ensaio randomizado com 238 médicos de 14 especialidades. A outra não teve redução significativa.", "Lukac et al., NEJM AI, 2025 · PMID 41497288"]];
  c.forEach(([r, tg, n, cor, l, f], i) => { const x = 0.62 + i * 4.1; card(s, x, 1.65, 3.9, 3.95); s.addText(r, { x: x + 0.25, y: 1.78, w: 3.4, h: 0.3, fontFace: F.forte, fontSize: 11, color: C.muted2, charSpacing: 2, margin: 0 }); if (tg) tag(s, tg, x + 0.25, 2.12, C.muted2);
    s.addText(n, { x: x + 0.25, y: 2.45, w: 3.5, h: 0.85, fontFace: F.tit, fontSize: 40, color: cor, margin: 0 }); txt(s, l, { x: x + 0.25, y: 3.35, w: 3.45, h: 1.5, fontSize: 12.5 }); txt(s, f, { x: x + 0.25, y: 4.95, w: 3.45, h: 0.5, fontSize: 8.5, color: C.muted }); });
  txt(s, "Os ganhos de produtividade (49,2% e −9,5%) vêm da literatura externa; não foram medidos pelo AcolheAPS.", { x: 0.62, y: 5.68, w: 12.1, h: 0.3, fontSize: 10, color: C.muted });
  s.addText([{ text: "Nossa métrica prioritária de impacto profissional: " }, { text: "tempo de trabalho por atendimento.", options: { color: C.turq } }], { x: 0.62, y: 6.2, w: 12.1, h: 0.58, fontFace: F.forte, fontSize: 16, color: C.ink, margin: 0.15, shape: pptx.ShapeType.roundRect, rectRadius: 0.08, fill: { color: "0F3B3D" }, line: { color: "2D8C80" }, valign: "middle" });
}
// 3 · Hipertensão (rascunho + motivos + evidência externa de telemonitoramento)
{
  const s = base("Hipertensão é comum. Acompanhar é o difícil.", "O problema");
  const itens = [["24%", "dos adultos de Goiânia relatam diagnóstico médico de hipertensão", "Vigitel 2023, tabela 45", C.ink],
    ["34,5 mi", "de brasileiros de 30 a 79 anos com hipertensão não controlada", "OMS, perfil Brasil 2025 · estimativa 2024", C.turq]];
  itens.forEach(([n, l, f, cor], i) => { const x = 0.62 + i * 6.15; card(s, x, 1.7, 5.95, 2.4); s.addText(n, { x: x + 0.35, y: 1.82, w: 5.2, h: 0.95, fontFace: F.tit, fontSize: 50, color: cor, margin: 0 }); txt(s, l, { x: x + 0.35, y: 2.85, w: 5.2, h: 0.7, fontSize: 15 }); txt(s, f, { x: x + 0.35, y: 3.65, w: 5.2, h: 0.3, fontSize: 10, color: C.muted }); });
  card(s, 0.62, 4.3, 5.95, 1.6);
  s.addText("POR QUE COMEÇAR POR ELA", { x: 0.85, y: 4.42, w: 5.4, h: 0.3, fontFace: F.forte, fontSize: 10, color: C.muted, charSpacing: 2, margin: 0 });
  [["prevalência", 1.45], ["risco cardiovascular", 2.1], ["acompanhamento contínuo", 2.35]].reduce((acc, [t, w]) => { let { x, y } = acc; if (x + w > 6.4) { x = 0.85; y += 0.5; } s.addText(t, { x, y, w, h: 0.4, fontFace: F.forte, fontSize: 12, color: C.ink, align: "center", valign: "middle", margin: 0, shape: pptx.ShapeType.roundRect, rectRadius: 0.2, fill: { color: "0E2A33" }, line: { color: "2D8C80" } }); return { x: x + w + 0.15, y }; }, { x: 0.85, y: 4.85 });
  s.addText([{ text: "EVIDÊNCIA EXTERNA   ", options: { fontSize: 9, color: C.muted, bold: true } }, { text: "−3,69 mmHg\n", options: { fontSize: 20, color: C.muted2, bold: true } }, { text: "de redução adicional média na pressão sistólica com telemonitoramento, frente ao cuidado habitual (Grover et al., 2025). Não é efeito medido do AcolheAPS.", options: { fontSize: 10.5, color: C.muted2 } }], { x: 6.77, y: 4.3, w: 5.95, h: 1.6, fontFace: F.corpo, margin: 0.15, valign: "middle", shape: pptx.ShapeType.roundRect, rectRadius: 0.08, line: { color: C.gray, dashType: "dash" } });
  faixa(s, "Hipertensão: nossa primeira linha de cuidado, não o limite da plataforma.");
}
// 4 · Equidade (igual ao rascunho)
{
  const s = base("Chegar a quem tem mais barreiras.", "Equidade");
  card(s, 0.62, 2.2, 5.2, 1.75);
  txt(s, "Consulta médica nos últimos 12 meses", { x: 0.85, y: 2.36, w: 4.8, h: 0.3, fontSize: 13 });
  [["Rural", 68.6, C.amber], ["Urbana", 77.5, "7C8BA6"]].forEach(([r, v, cor], i) => { const y = 2.8 + i * 0.4; txt(s, r, { x: 0.85, y, w: 0.9, h: 0.25, fontSize: 12 }); s.addShape(pptx.ShapeType.rect, { x: 1.75, y: y + 0.04, w: 3.0 * v / 100, h: 0.17, fill: { color: cor }, line: { color: cor } }); s.addText(String(v).replace(".", ",") + "%", { x: 4.85, y, w: 0.8, h: 0.25, fontFace: F.forte, fontSize: 12, color: C.ink, margin: 0 }); });
  txt(s, "PNS 2019", { x: 0.85, y: 3.6, w: 3, h: 0.25, fontSize: 9, color: C.muted });
  card(s, 0.62, 4.1, 5.2, 1.1);
  s.addText("81%", { x: 0.85, y: 4.18, w: 1.3, h: 0.6, fontFace: F.tit, fontSize: 28, color: C.turq, margin: 0 }); txt(s, "dos idosos usuários de internet acessam só pelo celular, sem usar computador", { x: 2.15, y: 4.2, w: 3.55, h: 0.6, fontSize: 11.5 });
  txt(s, "TIC Domicílios 2025 (Cetic.br), tabela C16A", { x: 0.85, y: 4.85, w: 4.8, h: 0.25, fontSize: 9, color: C.muted });
  txt(s, "O que o AcolheAPS já oferece", { x: 6.2, y: 1.75, w: 6, h: 0.35, fontSize: 14, fontFace: F.forte });
  ["Navegador, sem instalar app", "Relato por voz", "Orientações lidas em voz alta", "Conversa guiada, uma pergunta por vez", "Modo assistido por ACS ou familiar", "Teleconsulta pelo link", "Pedido de atendimento humano", "Via presencial sempre aberta"].forEach((t, i) => { const x = 6.2 + (i % 2) * 3.3, y = 2.2 + Math.floor(i / 2) * 0.78; card(s, x, y, 3.15, 0.66); s.addText(t, { x: x + 0.18, y, w: 2.85, h: 0.66, fontFace: F.forte, fontSize: 12.5, color: C.ink, valign: "middle", margin: 0 }); });
  s.addText([{ text: "Do celular do paciente aos " }, { text: "pontos de atendimento assistido", options: { color: C.turq } }, { text: " em comunidades remotas.   " }, { text: "Potencial, ainda não testado em campo.", options: { fontFace: F.corpo, fontSize: 11, color: C.muted2 } }], { x: 0.62, y: 6.2, w: 12.1, h: 0.58, fontFace: F.forte, fontSize: 15, color: C.ink, margin: 0.15, shape: pptx.ShapeType.roundRect, rectRadius: 0.08, fill: { color: "0F3B3D" }, line: { color: "2D8C80" }, valign: "middle" });
}
// 5 · Jornada (rascunho + resumo pré-consulta, plano de cuidado, resumo longitudinal e gestão)
{
  const s = base("O AcolheAPS não termina quando a teleconsulta acaba.", "A jornada");
  const et = [["1  Pré-consulta", ["Perguntas de alarme", "Conversa guiada por IA e voz", "Extração estruturada com evidências", "Resumo clínico pré-consulta", "Priorização e encaminhamento por regras"], ["cel_pergunta", "cel_conversa"]],
    ["2  Teleconsulta", ["Atendimento integrado pelo navegador", "Transcrição local com concordância dos participantes", "Rascunho de documentação SOAP", "Revisão e aprovação profissional"], ["eq_tele"]],
    ["3  Pós-consulta", ["Plano de cuidado e orientações aprovadas", "Assistente de IA para dúvidas", "Lembretes, aferições e sinais de alerta", "Check-in; piorou, volta à fila", "Resumo longitudinal para a próxima consulta"], ["cel_orientacao", "cel_checkin"]]];
  et.forEach(([t, li, imgs], i) => { const x = 0.62 + i * 4.1; card(s, x, 1.65, 3.9, 4.4); s.addText(t, { x: x + 0.22, y: 1.75, w: 3.5, h: 0.45, fontFace: F.tit, fontSize: 18, color: C.ink, margin: 0 });
    if (imgs.length === 2) { celular(s, cap(imgs[0]), x + 0.55, 2.37, 0.95); celular(s, cap(imgs[1]), x + 2.2, 2.37, 0.95); } else janela(s, cap(imgs[0]), x + 0.2, 2.45, 3.5, 2.0);
    txt(s, li.map((l) => ({ text: l, options: { bullet: { code: "25CB" }, breakLine: true } })), { x: x + 0.22, y: 4.5, w: 3.55, h: 1.5, fontSize: 10.5 }); });
  s.addText([{ text: "Gestão inteligente da UBS     ", options: { color: C.amber } }, { text: "Acompanhamento por exceção  ·  Indicadores  ·  Diagnóstico territorial assistido por IA", options: { color: C.ink } }], { x: 0.62, y: 6.2, w: 12.1, h: 0.5, fontFace: F.forte, fontSize: 14, margin: 0.15, valign: "middle", shape: pptx.ShapeType.roundRect, rectRadius: 0.08, fill: { color: "2A2716" }, line: { color: "6B5626" } });
}
// 6 · IA (rascunho + fine-tuning do BERTimbau + pós-consulta e gestão + mensagem real de emergência)
{
  const s = base("Cada etapa tem um dono. A decisão é humana.", "IA com segurança por arquitetura");
  txt(s, "RELATO SINTÉTICO   \"Sou a Maria, 67 anos. O remédio da pressão acabou faz 4 dias, não consegui voltar no posto.\"", { x: 0.62, y: 1.68, w: 12.1, h: 0.45, fontSize: 13, color: C.ink, valign: "middle", margin: 0.12, fill: { color: "10302F" } });
  const p = [["Mascaramento", "BERTimbau ajustado pela equipe (fine-tuning) + regex, antes do envio ao LLM externo", "\"Sou a [NOME], 67 anos…\""], ["Extração", "Maritaca Sabiá S5 · campos com evidência", "Motivo: sem remédio\nevidência: \"acabou faz 4 dias\""], ["Verificação", "a evidência precisa existir no relato", "Trecho encontrado ✓\nsem trecho, o campo cai"], ["Regras", "determinísticas, revisadas pela Medicina", "Divididas em Imediato, Prioritário, No dia e Programado"], ["Revisão", "profissional confere e decide", "Só o profissional baixa uma prioridade"]];
  p.forEach(([t, q, ex], i) => { const x = 0.62 + i * 2.45; card(s, x, 2.28, 2.3, 2.3, i === 0 ? { line: { color: C.amber, width: 1 } } : {}); s.addText(t, { x: x + 0.15, y: 2.4, w: 2.0, h: 0.4, fontFace: F.tit, fontSize: 15, color: i === 1 ? C.amber : C.ink, margin: 0 }); txt(s, q, { x: x + 0.15, y: 2.82, w: 2.0, h: 0.7, fontSize: 10, color: i === 0 ? C.amber : C.muted }); txt(s, ex, { x: x + 0.15, y: 3.55, w: 2.0, h: 0.9, fontSize: 10.5, color: C.turq, margin: 0.06, fill: { color: "071320" } }); if (i < 4) s.addShape(pptx.ShapeType.line, { x: x + 2.3, y: 3.0, w: 0.15, h: 0, line: { color: C.turq, width: 2, endArrowType: "triangle" } }); });
  s.addText("Alarme confirmado no formulário → \"Ligue 192 agora\", sem LLM no caminho", { x: 0.62, y: 4.75, w: 5.95, h: 0.72, fontFace: F.forte, fontSize: 12, color: C.ink, margin: 0.15, valign: "middle", shape: pptx.ShapeType.roundRect, rectRadius: 0.08, fill: { color: C.redBg }, line: { color: C.red } });
  s.addText("Na consulta: faster-whisper local → rascunhos SOAP e orientações verificados → aprovação médica", { x: 6.77, y: 4.75, w: 5.95, h: 0.72, fontFace: F.forte, fontSize: 12, color: C.ink, margin: 0.15, valign: "middle", shape: pptx.ShapeType.roundRect, rectRadius: 0.08, fill: { color: C.navy2 }, line: { color: C.line } });
  s.addText([{ text: "Pós-consulta e gestão: ", options: { bold: true, color: C.ink } }, { text: "assistente sobre orientações aprovadas, resumo longitudinal e diagnóstico territorial sobre dados agregados, com aprovação do gestor." }], { x: 0.62, y: 5.62, w: 12.1, h: 0.5, fontFace: F.corpo, fontSize: 12.5, color: C.muted2, margin: 0 });
  s.addText([{ text: "A IA organiza.   ", options: { color: C.ink } }, { text: "As regras priorizam.   ", options: { color: C.amber } }, { text: "O profissional decide.", options: { color: C.turq } }], { x: 0.62, y: 6.25, w: 12.1, h: 0.6, fontFace: F.tit, fontSize: 26, margin: 0 });
}
// 7 · Demonstração (título do rascunho + vídeo embutido; plano B no apoio K)
{
  const s = base("Demonstração de início ao fim.", "A jornada");
  const video = path.join(raiz, "midia", "video", "demo_acolheaps.mp4");
  const capa = path.join(raiz, "midia", "video", "capa_demo.png");
  const w = 9.6, h = w * 9 / 16, x = (13.333 - w) / 2;
  s.addText("▶ Assistir no YouTube", { x: 9.7, y: 0.85, w: 3.0, h: 0.45, fontFace: F.forte, fontSize: 14, color: C.turq, align: "right", margin: 0, hyperlink: { url: "https://www.youtube.com/watch?v=xdOg59z_jMg", tooltip: "Demonstração do AcolheAPS no YouTube" } });
  if (fs.existsSync(video)) s.addMedia({ type: "video", path: video, cover: fs.existsSync(capa) ? "data:image/png;base64," + fs.readFileSync(capa).toString("base64") : undefined, x, y: 1.6, w, h });
}
// 8 · Resultados (rascunho + métrica corrigida, 25/40 × 39/40 e destino específico 85%)
{
  const s = base("Mais concordância. Zero emergências perdidas no teste.", "Resultados em bancada · medido", 32);
  card(s, 0.62, 1.7, 6.6, 4.8);
  s.addText("Prioridade e grupo de encaminhamento", { x: 0.85, y: 1.82, w: 4.2, h: 0.35, fontFace: F.tit, fontSize: 15, color: C.ink, margin: 0 });
  txt(s, "Holdout 2 · 40 casos sintéticos · gabarito revisado pela Medicina", { x: 0.85, y: 2.2, w: 4.0, h: 0.5, fontSize: 10.5, color: C.muted });
  s.addText("+35 p.p.", { x: 4.9, y: 1.8, w: 2.15, h: 0.55, fontFace: F.tit, fontSize: 28, color: C.turq, align: "right", margin: 0 });
  txt(s, "sobre o formulário", { x: 4.9, y: 2.33, w: 2.15, h: 0.3, fontSize: 10.5, align: "right" });
  s.addChart(pptx.ChartType.bar, [{ name: "Prioridade e grupo de encaminhamento", labels: ["AcolheAPS + Maritaca (39/40)", "Palavras-chave (25/40)", "Só formulário (25/40)"], values: [97.5, 62.5, 62.5] }], {
    x: 0.75, y: 2.75, w: 6.35, h: 2.1, barDir: "bar", chartColors: [C.turq, C.gray, C.gray], varyColors: true, valAxisMinVal: 0, valAxisMaxVal: 100, valAxisMajorUnit: 25,
    valAxisLabelColor: C.muted, catAxisLabelColor: C.ink, catAxisLabelFontSize: 11, valAxisLabelFontSize: 9, valGridLine: { color: "22364B", size: 0.5 }, catGridLine: { style: "none" },
    showValue: true, dataLabelFormatCode: '0.0"%"', dataLabelColor: C.ink, dataLabelFontSize: 13, dataLabelFontBold: true, barGapWidthPct: 45, showLegend: false, plotArea: { fill: { color: C.navy2 } } });
  const linhas = [["No mesmo conjunto", "Emergências perdidas", "Subtriagens"], ["Só formulário", "7", "14"], ["Palavras-chave", "6", "11"], ["AcolheAPS + Maritaca", "0", "0"]];
  s.addTable(linhas.map((r, i) => r.map((c, j) => ({ text: c, options: { color: i === 3 ? (j ? C.turq : C.ink) : i === 0 ? C.muted : C.muted2, bold: i === 3 || i === 0, fontSize: i === 0 ? 10 : 12, align: j ? "right" : "left" } }))), { x: 0.85, y: 4.95, w: 6.15, colW: [3.0, 1.75, 1.4], rowH: 0.34, fontFace: F.corpo, border: { type: "solid", color: "22364B", pt: 0.5 } });
  const k = [["98,5%", "recall de nomes no mascaramento (NER)", "BERTimbau com fine-tuning · regex sozinho: 0%"], ["94,7%", "recall dos itens esperados nas orientações", "8 consultas sintéticas · Gemini"], ["8/8", "prioridade certa com conversa guiada (só formulário: 3/8)", "exploratório · 8 personas · Maritaca"], ["4 de 20", "pacientes sinalizados por exceção, com as 4 exceções detectadas", "coorte sintética · teste automatizado"]];
  k.forEach(([n, l, f], i) => { const x = 7.45 + (i % 2) * 2.68, y = 1.7 + Math.floor(i / 2) * 1.5; card(s, x, y, 2.55, 1.4); s.addText(n, { x: x + 0.15, y: y + 0.08, w: 2.3, h: 0.48, fontFace: F.tit, fontSize: 22, color: i < 2 ? C.turq : C.ink, margin: 0 }); txt(s, l, { x: x + 0.15, y: y + 0.56, w: 2.3, h: 0.5, fontSize: 10 }); txt(s, f, { x: x + 0.15, y: y + 1.06, w: 2.3, h: 0.3, fontSize: 8, color: C.muted }); });
  card(s, 7.45, 4.72, 5.23, 1.0);
  s.addText("85%", { x: 7.62, y: 4.8, w: 1.3, h: 0.8, fontFace: F.tit, fontSize: 28, color: C.ink, margin: 0, valign: "middle" });
  txt(s, "de concordância no destino específico (34/40), no mesmo holdout", { x: 8.95, y: 4.88, w: 3.6, h: 0.7, fontSize: 11.5, valign: "middle" });
  s.addText("Testes com dados sintéticos. Protótipo não validado clinicamente.", { x: 1.6, y: 6.72, w: 10.1, h: 0.35, fontFace: F.forte, fontSize: 12, color: C.amber, align: "center", margin: 0 });
}
// 9 · Segurança (rascunho + falha fechada, consentimento, autenticação demonstrativa)
{
  const s = base("Quatro camadas de proteção.", "Segurança");
  const cam = [["Clínica", ["192 por alarme, sem IA", "Prioridade por regras", "Só o humano baixa prioridade"]], ["Dados", ["Nome mascarado antes do LLM externo", "Falha fechada: se o mascaramento obrigatório falhar, o texto não é enviado ao LLM externo", "Áudio não é guardado", "Cada UBS vê só os seus casos"]], ["Documentação", ["Transcrição só com a concordância dos dois participantes", "Evidências, números e medicamentos conferidos com a fala", "[PENDENTE] trava a aprovação", "Orientações geradas por IA só após aprovação profissional"]], ["Governança", ["Auditoria com hash encadeado", "RIPD preliminar", "IA fora do ar: revisão manual", "Login demonstrativo; autenticação institucional no piloto"]]];
  cam.forEach(([t, li], i) => { const x = 0.62 + (i % 2) * 3.55, y = 1.65 + Math.floor(i / 2) * 2.6; card(s, x, y, 3.4, 2.3); s.addText(t, { x: x + 0.2, y: y + 0.1, w: 3, h: 0.42, fontFace: F.tit, fontSize: 16, color: C.turq, margin: 0 }); txt(s, li.join("\n"), { x: x + 0.2, y: y + 0.55, w: 3.1, h: 1.72, fontSize: 9.5, lineSpacingMultiple: 1.05 }); });
  s.addText("Paciente\ne profissional", { x: 2.9, y: 3.55, w: 2.2, h: 1.0, fontFace: F.forte, fontSize: 13, color: C.ink, align: "center", valign: "middle", margin: 0, shape: pptx.ShapeType.ellipse, fill: { color: "0F3B3D" }, line: { color: C.turq, width: 1.5 } });
  imgFit(s, "eq_bloqueado", 7.95, 1.7, 4.75);
  celular(s, cap("cel_192"), 8.05, 3.5, 1.25);
  imgFit(s, "eq_auditoria", 9.6, 3.5, 3.1);
  txt(s, "Capturas reais: item bloqueado por número que não está na fala, 192 sem IA e auditoria verificada.\n\nAs orientações fixas de emergência não esperam aprovação. Sem certificação: a conformidade com a LGPD será avaliada no piloto, com o encarregado do município.", { x: 9.6, y: 4.5, w: 3.1, h: 2.2, fontSize: 10.5, color: C.muted });
}
// 10 · Viabilidade (rascunho + carga, infraestrutura e operação)
{
  const s = base("Centavos por atendimento. Feito para crescer.", "Viabilidade e escala");
  [0, 1, 2].forEach((i) => card(s, 0.62 + i * 4.1, 1.7, 3.9, 4.3));
  s.addText("Custo de IA", { x: 0.85, y: 1.8, w: 3.4, h: 0.35, fontFace: F.forte, fontSize: 14, color: C.muted2, margin: 0 });
  [["MEDIDO", "R$ 0,017", "por acolhimento", C.turq, 2.2], ["MEDIDO", "R$ 0,013", "por teleconsulta", C.turq, 3.15]].forEach(([t, n, l, cor, y]) => { tag(s, t, 0.85, y, cor); s.addText(n, { x: 0.85, y: y + 0.28, w: 3.4, h: 0.5, fontFace: F.tit, fontSize: 26, color: cor, margin: 0 }); txt(s, l, { x: 0.85, y: y + 0.75, w: 3.45, h: 0.25, fontSize: 10.5 }); });
  tag(s, "PROJEÇÃO", 0.85, 4.1, C.amber); s.addText("R$ 31,36", { x: 0.85, y: 4.38, w: 3.4, h: 0.5, fontFace: F.tit, fontSize: 26, color: C.amber, margin: 0 });
  txt(s, "por UBS/mês, só IA (1.600 acolhimentos + 320 teleconsultas). Não é o custo operacional completo.", { x: 0.85, y: 4.88, w: 3.45, h: 0.6, fontSize: 10 });
  txt(s, "Referência de VM: US$ 47,39/mês (4 vCPU, 8 GB)", { x: 0.85, y: 5.55, w: 3.5, h: 0.3, fontSize: 9, color: C.muted });
  s.addText("Implantação", { x: 4.95, y: 1.8, w: 3.4, h: 0.35, fontFace: F.forte, fontSize: 14, color: C.muted2, margin: 0 });
  tag(s, "MEDIDO", 4.95, 2.2, C.turq);
  s.addText("120", { x: 4.95, y: 2.48, w: 3.4, h: 0.65, fontFace: F.tit, fontSize: 38, color: C.ink, margin: 0 });
  txt(s, "pacientes simultâneos sem erros", { x: 4.95, y: 3.15, w: 3.4, h: 0.3, fontSize: 12, color: C.ink });
  txt(s, "Teste local, com IA simulada e sem vídeo.", { x: 4.95, y: 3.5, w: 3.45, h: 0.3, fontSize: 10, color: C.muted });
  txt(s, ["Docker", "Multi-UBS", "Provedores de IA intercambiáveis", "Exportação SOAP e FHIR", "Integração oficial e-SUS · futuro"].map((t, i) => ({ text: t, options: { bullet: { code: "25AA" }, breakLine: true, color: i === 4 ? C.muted : C.ink } })), { x: 4.95, y: 4.0, w: 3.45, h: 1.6, fontSize: 11.5, color: C.ink });
  s.addText("Plataforma modular", { x: 9.05, y: 1.8, w: 3.4, h: 0.35, fontFace: F.forte, fontSize: 14, color: C.muted2, margin: 0 });
  [["Base reutilizável", "acolhimento, IA, teleconsulta, pós-consulta, auditoria", 2.25], ["Camada clínica configurável", "perguntas, regras e textos por linha de cuidado", 3.3]].forEach(([t, l, y]) => { s.addText(t, { x: 9.05, y, w: 3.45, h: 0.5, fontFace: F.forte, fontSize: 13, color: C.ink, margin: 0.1, valign: "middle", shape: pptx.ShapeType.roundRect, rectRadius: 0.06, fill: { color: "0F3B3D" }, line: { color: "2D8C80" } }); txt(s, l, { x: 9.1, y: y + 0.55, w: 3.4, h: 0.4, fontSize: 9.5, color: C.muted }); });
  [["Hipertensão · hoje", true], ["Diabetes · futuro"], ["Pré-natal · futuro"], ["Outras · futuro"]].forEach(([t, at], i) => s.addText(t, { x: 9.05 + (i % 2) * 1.75, y: 4.45 + Math.floor(i / 2) * 0.6, w: 1.68, h: 0.5, fontFace: F.forte, fontSize: 10.5, color: at ? "04211F" : C.muted2, align: "center", valign: "middle", margin: 0, shape: pptx.ShapeType.roundRect, rectRadius: 0.06, fill: at ? { color: C.turq } : undefined, line: { color: at ? C.turq : C.gray, dashType: at ? "solid" : "dash" } }));
  s.addText([{ text: "Operação e manutenção     ", options: { color: C.turq, bold: true } }, { text: "Município ", options: { color: C.ink, bold: true } }, { text: "opera com painel e teto de gasto     " }, { text: "Suporte técnico ", options: { color: C.ink, bold: true } }, { text: "mantém com testes automatizados     " }, { text: "Novas linhas ", options: { color: C.ink, bold: true } }, { text: "exigem adaptação e validação clínica" }], { x: 0.62, y: 6.13, w: 12.1, h: 0.55, fontFace: F.corpo, fontSize: 11, color: C.muted2, margin: 0.15, valign: "middle", shape: pptx.ShapeType.roundRect, rectRadius: 0.08, fill: { color: "0F2438" }, line: { color: C.line } });
}
// 11 · Conclusão (mais acesso, mais tempo para quem cuida)
{
  const s = base("Mais acesso para o paciente. Mais tempo para quem cuida.", "Conclusão", 28);
  [["O que já temos", C.turq, ["Jornada integrada e funcional, do acolhimento ao pós-consulta", "Inteligência artificial avaliada experimentalmente", "Segurança por arquitetura", "Baixo custo de IA por atendimento"]], ["Nosso próximo passo", C.amber, ["Validação clínica e adequação institucional", "Operação em sombra e piloto na APS", "Expansão progressiva para outras UBS e linhas de cuidado"]]].forEach(([t, cor, itens], i) => { const x = 0.62 + i * 6.15; card(s, x, 1.55, 5.95, 2.45); s.addText(t, { x: x + 0.25, y: 1.68, w: 5.4, h: 0.42, fontFace: F.tit, fontSize: 16, color: cor, margin: 0 }); s.addText(itens.map(l => ({ text: l, options: { bullet: true, breakLine: true } })), { x: x + 0.25, y: 2.2, w: 5.5, h: 1.7, fontFace: F.corpo, fontSize: 13, color: C.muted2, margin: 0, valign: "top", paraSpaceAfter: 5 }); });
  txt(s, "MÉTRICAS DE SUCESSO DO PILOTO", { x: 0.62, y: 4.2, w: 12, h: 0.3, fontFace: F.forte, fontSize: 10, color: C.muted, charSpacing: 2 });
  [["Acesso: ", "tempo até o primeiro contato"], ["Produtividade: ", "minutos de trabalho profissional por atendimento"], ["Segurança: ", "subtriagens e eventos adversos"], ["Continuidade: ", "acompanhamento, aferições e indicador C5"]].forEach(([b, l], i) => s.addText([{ text: b, options: { bold: true, color: C.turq } }, { text: l }], { x: 0.62 + (i % 2) * 6.15, y: 4.55 + Math.floor(i / 2) * 0.55, w: 5.95, h: 0.45, fontFace: F.corpo, fontSize: 11.5, color: C.muted2, margin: 0.12, valign: "middle", shape: pptx.ShapeType.roundRect, rectRadius: 0.06, fill: { color: "0E2A33" }, line: { color: "2D8C80" } }));
  logo(s, 0.62, 5.95, 0.72);
  s.addText([{ text: "A IA organiza.   ", options: { color: C.ink } }, { text: "O profissional decide.   ", options: { color: C.amber } }, { text: "O cuidado continua.", options: { color: C.turq } }], { x: 4.0, y: 6.05, w: 8.7, h: 0.55, fontFace: F.tit, fontSize: 22, align: "right", margin: 0 });
}
// 12 · Experimente (QR da tela do paciente e da tela do médico)
{
  const s = base(null, null);
  logo(s, 0.62, 0.55, 0.75);
  s.addText([{ text: "Não é apenas uma ideia.\n", options: { color: C.ink } }, { text: "Experimente.", options: { color: C.turq } }], { x: 0.62, y: 1.6, w: 5.6, h: 1.5, fontFace: F.tit, fontSize: 32, margin: 0, valign: "top" });
  txt(s, [{ text: "Aponte a câmera do celular. Abre no navegador, " }, { text: "sem instalar nada.", options: { bold: true, color: C.ink } }], { x: 0.62, y: 3.25, w: 5.4, h: 0.7, fontSize: 14 });
  s.addText("35.247.246.81.sslip.io", { x: 0.62, y: 4.05, w: 5.4, h: 0.5, fontFace: F.tit, fontSize: 19, color: C.turq, margin: 0, hyperlink: { url: "https://35.247.246.81.sslip.io", tooltip: "Ambiente de demonstração do AcolheAPS" } });
  txt(s, "Protótipo não validado clinicamente. Use apenas dados sintéticos.", { x: 0.62, y: 4.75, w: 5.4, h: 0.5, fontSize: 11, color: C.amber });
  [["paciente", "Tela do paciente", "acolhimento pelo celular", "https://35.247.246.81.sslip.io/static/acolhe/paciente.html"], ["equipe", "Tela do médico", "fila, revisão e teleconsulta", "https://35.247.246.81.sslip.io/static/acolhe/equipe.html"]].forEach(([n, t, l, u], i) => { const x = 6.55 + i * 3.17;
    s.addShape(pptx.ShapeType.roundRect, { x, y: 0.75, w: 2.95, h: 2.95, rectRadius: 0.12, fill: { color: "FFFFFF" }, line: { color: C.turq, width: 1.25 } });
    s.addImage({ path: path.join(raiz, "midia", "marca", "qr_" + n + ".png"), x: x + 0.1, y: 0.85, w: 2.75, h: 2.75, hyperlink: { url: u } });
    s.addText(t, { x, y: 3.82, w: 2.95, h: 0.4, fontFace: F.tit, fontSize: 16, color: C.ink, align: "center", margin: 0, hyperlink: { url: u } });
    txt(s, l, { x, y: 4.22, w: 2.95, h: 0.3, fontSize: 11, align: "center" }); });
  s.addText([{ text: "PIN da banca: ", options: { color: C.amber } }, { text: "125540", options: { color: C.ink, bold: true } }], { x: 9.82, y: 4.6, w: 2.85, h: 0.45, fontFace: F.forte, fontSize: 14, align: "center", valign: "middle", margin: 0, shape: pptx.ShapeType.roundRect, rectRadius: 0.08, fill: { color: "2A2716" }, line: { color: "6B5626" } });
  s.addText([{ text: "A IA organiza.   ", options: { color: C.ink } }, { text: "O profissional decide.   ", options: { color: C.amber } }, { text: "O cuidado continua.", options: { color: C.turq } }], { x: 0.62, y: 6.15, w: 12.1, h: 0.6, fontFace: F.tit, fontSize: 26, margin: 0 });
}

// numeração "NN / 12"
pptx._slides.forEach((s, i) => {
  
  s.addText([{ text: String(i + 1).padStart(2, "0"), options: { color: C.turq, bold: true } }, { text: " / 12", options: { color: C.muted } }], { x: 11.4, y: 7.05, w: 1.3, h: 0.3, fontFace: F.forte, fontSize: 10, align: "right", margin: 0, charSpacing: 2 });
});
pptx._slides.forEach((s, i) => { if (notas[i]) s.addNotes(notas[i]); });
await pptx.writeFile({ fileName: path.join(raiz, "AcolheAPS_pitch.pptx") });
console.log("PPTX gerado com", pptx._slides.length, "slides");
