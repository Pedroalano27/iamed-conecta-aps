// Servidor estático mínimo, só local (127.0.0.1), sem dependências. Alternativa a abrir o index.html direto.
// Uso: node servir.mjs  (porta padrão 8858; outra: node servir.mjs 8859)
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const raiz = path.dirname(fileURLToPath(import.meta.url));
const porta = Number(process.argv[2] || 8858);
const tipos = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".css": "text/css", ".woff2": "font/woff2", ".jpg": "image/jpeg", ".png": "image/png", ".svg": "image/svg+xml", ".mp4": "video/mp4", ".webm": "video/webm", ".pdf": "application/pdf" };

http.createServer((req, res) => {
  const rel = decodeURIComponent(new URL(req.url, "http://x").pathname);
  const arq = path.normalize(path.join(raiz, rel === "/" ? "index.html" : rel));
  if (!arq.startsWith(raiz) || !fs.existsSync(arq) || fs.statSync(arq).isDirectory()) { res.writeHead(404); return res.end("não encontrado"); }
  const tam = fs.statSync(arq).size, tipo = tipos[path.extname(arq).toLowerCase()] || "application/octet-stream";
  const faixa = req.headers.range && /bytes=(\d*)-(\d*)/.exec(req.headers.range);
  if (faixa) { // vídeo com avanço/retrocesso
    const ini = faixa[1] ? Number(faixa[1]) : 0, fim = faixa[2] ? Number(faixa[2]) : tam - 1;
    res.writeHead(206, { "Content-Type": tipo, "Content-Range": `bytes ${ini}-${fim}/${tam}`, "Accept-Ranges": "bytes", "Content-Length": fim - ini + 1 });
    return fs.createReadStream(arq, { start: ini, end: fim }).pipe(res);
  }
  res.writeHead(200, { "Content-Type": tipo, "Content-Length": tam, "Accept-Ranges": "bytes" });
  fs.createReadStream(arq).pipe(res);
}).listen(porta, "127.0.0.1", () => console.log(`AcolheAPS · pitch em http://127.0.0.1:${porta}/  (Ctrl+C para encerrar)`));
