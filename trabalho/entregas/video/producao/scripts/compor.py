"""Compositor de cenas: fundo + camadas de takes (recorte, escala, zoom animado) + PNGs (moldura, destaques).

Uma cena é um dict:
  {"id": "C03", "dur": 11.0, "pngs_base": [moldura.png],
   "camadas": [{"src": take.mp4, "ss": 0.0, "t0": 0, "t1": 5.4,
                "crop": (x, y, w, h)  # opcional, em pixels do take
                "pos": (x, y), "larg": 420,   # posição e largura no quadro 1920x1080
                "zoom": [(t, cx, cy, z), ...]  # opcional: centro relativo (0-1) e fator, no tempo da cena
               }],
   "pngs": [{"src": callout.png, "t0": 2.0, "t1": 6.0}]}
Takes nunca são esticados: a escala é sempre uniforme.
"""
from lib_video import *


def _interp(chaves, idx):
    """Expressão FFmpeg (em t) que interpola com suavização entre (t, valor) consecutivos."""
    if len(chaves) == 1:
        return f"{chaves[0][idx]}"
    expr = f"{chaves[-1][idx]}"
    for a, b in reversed(list(zip(chaves, chaves[1:]))):
        ta, tb, va, vb = a[0], b[0], a[idx], b[idx]
        if tb <= ta:
            continue
        s = f"((t-{ta})/{tb - ta})"
        seg = f"({va}+({vb}-{va})*(3*{s}*{s}-2*{s}*{s}*{s}))"
        expr = f"if(lt(t,{ta}),{va},if(lt(t,{tb}),{seg},{expr}))"
    return expr


def compor(cena: dict) -> Path:
    dur = cena["dur"]
    entradas = ["-loop", 1, "-t", dur, "-i", fundo()]
    fc, atual, n = [], "[0:v]", 1
    for c in cena.get("camadas", []):
        t0, t1 = c.get("t0", 0), c.get("t1", dur)
        entradas += ["-ss", c.get("ss", 0), "-t", t1 - t0, "-i", c["src"]]
        f = f"[{n}:v]fps=30,setpts=PTS-STARTPTS"
        if c.get("crop"):
            x, y, w, h = c["crop"]
            f += f",crop={w}:{h}:{x}:{y}"
            cw, ch = w, h
        else:
            cw, ch = c["tam"]  # tamanho do take
        larg = c["larg"]
        alt = round(ch * larg / cw / 2) * 2
        if c.get("zoom"):
            zk = [(k[0] - t0, *k[1:]) for k in c["zoom"]]
            z = _interp(zk, 3)
            cx = _interp(zk, 1)
            cy = _interp(zk, 2)
            # escala animada e recorte fixo do tamanho final (zoom sem distorção)
            f += (f",scale=w='trunc({larg}*({z})/2)*2':h='trunc({alt}*({z})/2)*2':eval=frame:flags=bicubic,"
                  f"crop={larg}:{alt}:x='max(0,min(iw-{larg},iw*({cx})-{larg}/2))':y='max(0,min(ih-{alt},ih*({cy})-{alt}/2))'")
        else:
            f += f",scale={larg}:{alt}:flags=lanczos"
        f += f",setsar=1,setpts=PTS+{t0}/TB[c{n}]"
        fc.append(f)
        x, y = c["pos"]
        fc.append(f"{atual}[c{n}]overlay=x={x}:y={y}:eof_action=pass:enable='between(t,{t0},{t1})'[v{n}]")
        atual, n = f"[v{n}]", n + 1
    pngs = [{"src": p, "t0": 0, "t1": dur, "fade": 0} for p in cena.get("pngs_base", [])] + cena.get("pngs", [])
    for p in pngs:
        entradas += ["-loop", 1, "-t", dur, "-i", p["src"]]
        t0, t1, fd = p.get("t0", 0), p.get("t1", dur), p.get("fade", 0.3)
        f = f"[{n}:v]format=rgba"
        if fd:
            f += f",fade=in:st={t0}:d={fd}:alpha=1,fade=out:st={max(t0, t1 - fd)}:d={fd}:alpha=1"
        fc.append(f + f"[p{n}]")
        fc.append(f"{atual}[p{n}]overlay=0:0:enable='between(t,{t0},{t1})'[v{n}]")
        atual, n = f"[v{n}]", n + 1
    fc.append(f"{atual}format=yuv420p[out]")
    out = PROD / "takes" / f"{cena['id']}.mp4"
    ff(*entradas, "-filter_complex", ";".join(fc), "-map", "[out]", "-an", *ENC, "-t", dur, out)
    return out
