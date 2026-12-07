// Gera index.html (offline) a partir de fonte/slides.html e copia Reveal.js, fontes e ícones para vendor/.
// Uso: node build.mjs
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const raiz = path.dirname(fileURLToPath(import.meta.url));
const nm = path.join(raiz, "node_modules");
const vendor = path.join(raiz, "vendor");
fs.mkdirSync(path.join(vendor, "fonts"), { recursive: true });
fs.mkdirSync(path.join(vendor, "reveal", "plugin"), { recursive: true });

const copiar = (de, para) => fs.copyFileSync(path.join(nm, de), path.join(vendor, para));
copiar("reveal.js/dist/reveal.css", "reveal/reveal.css");
copiar("reveal.js/dist/reveal.js", "reveal/reveal.js");
copiar("reveal.js/plugin/notes/notes.js", "reveal/plugin/notes.js");
for (const peso of [400, 500, 600, 700]) copiar(`@fontsource/inter/files/inter-latin-${peso}-normal.woff2`, `fonts/inter-latin-${peso}-normal.woff2`);
for (const peso of [600, 700, 800]) copiar(`@fontsource/plus-jakarta-sans/files/plus-jakarta-sans-latin-${peso}-normal.woff2`, `fonts/plus-jakarta-sans-latin-${peso}-normal.woff2`);
copiar("@fontsource/inter/LICENSE", "fonts/LICENSE-Inter.txt");
copiar("@fontsource/plus-jakarta-sans/LICENSE", "fonts/LICENSE-PlusJakartaSans.txt");
copiar("lucide-static/LICENSE", "LICENSE-lucide.txt");
copiar("reveal.js/LICENSE", "reveal/LICENSE.txt");

const faltando = new Set();
const icone = (nome) => {
  const f = path.join(nm, "lucide-static", "icons", `${nome}.svg`);
  if (!fs.existsSync(f)) { faltando.add(nome); return ""; }
  return fs.readFileSync(f, "utf8").replace(/<!--[\s\S]*?-->/g, "").replace(/\s*class="[^"]*"/, ' class="ic" aria-hidden="true"').replace(/\n\s*/g, " ").trim();
};
const slides = fs.readFileSync(path.join(raiz, "fonte", "slides.html"), "utf8").replace(/\{\{i:([a-z0-9-]+)\}\}/g, (_, n) => icone(n));
if (faltando.size) { console.error("Ícones Lucide inexistentes:", [...faltando].join(", ")); process.exit(1); }

const html = `<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>AcolheAPS · Pitch · IA Med Challenge 2026</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="stylesheet" href="vendor/reveal/reveal.css">
<link rel="stylesheet" href="fonte/estilo.css">
</head>
<body>
<div class="reveal"><div class="slides">
${slides}
</div></div>
<script src="vendor/reveal/reveal.js"></script>
<script src="vendor/reveal/plugin/notes.js"></script>
<script src="fonte/deck.js"></script>
</body>
</html>
`;
fs.writeFileSync(path.join(raiz, "index.html"), html);
console.log("index.html gerado:", (html.length / 1024).toFixed(0), "KB");
