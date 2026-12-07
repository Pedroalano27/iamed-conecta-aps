"""Utilitários comuns da produção (FFmpeg do imageio-ffmpeg, overlays em HTML, caminhos)."""
import json, os, re, subprocess
from pathlib import Path

import imageio_ffmpeg

PROD = Path(__file__).resolve().parent.parent
FF = imageio_ffmpeg.get_ffmpeg_exe()
DL = Path("C:/Users/pedro/Downloads")
CONSULTA = DL / "Consulta Simulada.mp4"
ZAP = DL / "WhatsApp Video 2026-12-05 at 02.08.38.mp4"
WT = PROD.parents[4] / "wt_video"
E2E = WT / "base/web/acolhe/tests/e2e"
MARCA = WT / "base/web/acolhe/marca"
TMP = PROD / "tmp"
TMP.mkdir(exist_ok=True)
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "30", "-g", "30"]


def ff(*args):
    cmd = [FF, "-v", "error", "-y", *map(str, args)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-3000:])


def duracao(p) -> float:
    err = subprocess.run([FF, "-hide_banner", "-i", str(p)], capture_output=True, text=True).stderr
    h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", err).groups()
    return int(h) * 3600 + int(m) * 60 + float(s)


def overlays(spec: list[dict], nome: str):
    """spec: [{arquivo, html}] -> PNGs transparentes 1920x1080."""
    p = TMP / f"spec_{nome}.json"
    p.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
    env = {**os.environ, "NODE_PATH": str(E2E / "node_modules"), "PLAYWRIGHT_BROWSERS_PATH": str(E2E / ".browsers")}
    r = subprocess.run(["node", str(PROD / "scripts/render_overlays.js"), str(p)], capture_output=True, text=True, env=env)
    if r.returncode:
        raise RuntimeError(r.stderr[-3000:])


def logo_url(nome="logo-horizontal-dark.png"):
    import base64
    return "data:image/png;base64," + base64.b64encode((MARCA / nome).read_bytes()).decode()


AVISO = "Protótipo não validado clinicamente · dados sintéticos"


def moldura(num: str, titulo: str, origem: str = "", extra: str = "") -> str:
    """Cabeçalho, logo, aviso e selo de origem: a moldura comum das cenas."""
    o = f'<div class="abs orig">{origem}</div>' if origem else ""
    return (f'<div class="abs hdr"><span class="n">{num}</span><span class="t">{titulo}</span></div>'
            f'<img class="abs logo" src="{logo_url()}"><div class="abs foot">{AVISO}</div>{o}{extra}')


FUNDO_HTML = ('<div class="abs" style="inset:0;background:radial-gradient(1400px 900px at 30% 20%,#0a4f7c 0%,#033b61 45%,#021c30 100%)"></div>')


def fundo():
    p = TMP / "fundo.png"
    if not p.exists():
        overlays([{"arquivo": str(p), "html": FUNDO_HTML}], "fundo")
    return p


def take_mp4(nome: str) -> Path:
    """Converte os quadros do screencast (tempo variável) em MP4 30 FPS constante, segurando o último quadro até 'fim'."""
    raw = PROD / "takes/brutos"
    meta = json.loads((raw / f"{nome}.json").read_text(encoding="utf-8"))
    q = meta["quadros"]
    fim = next(m["t"] for m in meta["marcas"] if m["rotulo"] == "fim")
    linhas = []
    for i, f in enumerate(q):
        t1 = q[i + 1]["t"] if i + 1 < len(q) else fim
        linhas.append(f"file '{(raw / ('q_' + nome) / f['n']).as_posix()}'\nduration {max(t1 - f['t'], 0.001):.4f}\n")
    linhas.append(f"file '{(raw / ('q_' + nome) / q[-1]['n']).as_posix()}'\n")
    lst = TMP / f"q_{nome}.txt"
    lst.write_text("".join(linhas), encoding="utf-8")
    out = raw / f"{nome}.mp4"
    w, h = meta["size"]["width"], meta["size"]["height"]
    # O primeiro quadro chega alguns ms depois do início: começa nele (tpad clona para trás).
    ff("-f", "concat", "-safe", 0, "-i", lst, "-vf",
       f"tpad=start_duration={q[0]['t']:.3f}:start_mode=clone,fps=30,scale={w}:{h}:flags=lanczos,format=yuv420p",
       *ENC, "-t", f"{fim:.3f}", out)
    return out


def celular_html(x, y, w, h, rotulo=""):
    """Moldura de celular (bezel escuro, cantos arredondados) em volta da tela em (x, y, w, h)."""
    b = 16
    r = (f'<div class="abs lbl" style="left:{x}px;top:{y - b - 46}px">{rotulo}</div>' if rotulo else "")
    return (f'<div class="abs" style="left:{x - b}px;top:{y - b}px;width:{w + 2 * b}px;height:{h + 2 * b}px;'
            f'border:{b}px solid #0d1418;border-radius:46px;box-shadow:0 24px 60px rgba(0,0,0,.45),0 0 0 2px #34444d"></div>{r}')


def tela_html(x, y, w, h, rotulo=""):
    """Moldura discreta para tela do computador."""
    r = (f'<div class="abs lbl" style="left:{x}px;top:{y - 46}px">{rotulo}</div>' if rotulo else "")
    return (f'<div class="abs" style="left:{x - 6}px;top:{y - 6}px;width:{w + 12}px;height:{h + 12}px;'
            f'border:6px solid #0d1418;border-radius:12px;box-shadow:0 24px 60px rgba(0,0,0,.45)"></div>{r}')
