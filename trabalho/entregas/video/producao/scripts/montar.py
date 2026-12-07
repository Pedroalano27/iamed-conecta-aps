"""Montagem final: concatena as cenas, mistura a narração, queima as legendas e gera o SRT.

Narração: cada cena começa em ini+0,3 s; a frase final (C09) começa em 112,4 s, sobre o fim da C08, para caber
inteira antes de 118 s. Legendas: uma linha (até ~78 caracteres), abaixo da área de conteúdo (y > 962).
Saída: producao/AcolheAPS_Demonstracao_Final.mp4 e .srt
"""
import re
from lib_video import *

ROT = json.loads((PROD / "roteiro.json").read_text(encoding="utf-8"))
DUR = json.loads((PROD / "audio/duracoes.json").read_text(encoding="utf-8"))
TOTAL = ROT["duracao_total"]
OUT = PROD / "AcolheAPS_Demonstracao_Final.mp4"
INICIO_FALA = {"C09": 112.4}


def pedacos(txt, lim=78):
    """Quebra em frases e, se preciso, em vírgulas/ponto e vírgula, sem passar de lim caracteres."""
    frases = re.split(r"(?<=[.;?!])\s+", txt.strip())
    out = []
    for f in frases:
        if len(f) <= lim:
            out.append(f); continue
        partes, atual = re.split(r"(?<=,)\s+", f), ""
        for p in partes:
            if atual and len(atual) + 1 + len(p) > lim:
                out.append(atual); atual = p
            else:
                atual = f"{atual} {p}".strip()
        out.append(atual)
    return out


def ts(t):
    h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}"


def main():
    # 1) vídeo: concatenação das cenas
    lista = TMP / "final_lista.txt"
    lista.write_text("".join(f"file '{(PROD / 'takes' / (c['id'] + '.mp4')).as_posix()}'\n" for c in ROT["cenas"]))
    for c in ROT["cenas"]:
        d = duracao(PROD / "takes" / f"{c['id']}.mp4")
        assert abs(d - (c["fim"] - c["ini"])) < 0.05, (c["id"], d)
    # 2) legendas temporizadas pela narração
    caps, srt, spec = [], [], []
    for c in ROT["cenas"]:
        t0 = INICIO_FALA.get(c["id"], c["ini"] + 0.3)
        dur = DUR[c["id"]]["dur"]
        ps = pedacos(c["narracao"])
        tot = sum(len(p) for p in ps)
        t = t0
        for p in ps:
            d = dur * len(p) / tot
            fim = min(t + d, TOTAL - 0.05)
            i = len(caps)
            png = TMP / f"cap_{i:02d}.png"
            spec.append({"arquivo": str(png), "html": f'<div class="abs cap">{p}</div>'})
            caps.append((png, round(t, 3), round(fim, 3)))
            srt.append(f"{i + 1}\n{ts(t)} --> {ts(fim)}\n{p}\n")
            t += d
    overlays(spec, "legendas")
    (PROD / "AcolheAPS_Demonstracao_Final.srt").write_text("\n".join(srt), encoding="utf-8")
    # 3) narração
    ent = ["-f", "concat", "-safe", 0, "-i", lista]
    fa = []
    for i, c in enumerate(ROT["cenas"]):
        ent += ["-i", PROD / "audio" / f"{c['id']}.wav"]
        ms = int(round(INICIO_FALA.get(c["id"], c["ini"] + 0.3) * 1000))
        fa.append(f"[{i + 1}:a]adelay={ms}|{ms}[a{i}]")
    n = len(ROT["cenas"])
    fa.append("".join(f"[a{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0:duration=longest,"
              f"apad=whole_dur={TOTAL},atrim=0:{TOTAL},alimiter=limit=0.89[aout]")
    # 4) legendas sobre o vídeo
    fv, atual, k = [], "[0:v]", n + 1
    for png, a, b in caps:
        ent += ["-loop", 1, "-t", TOTAL, "-i", png]
        fv.append(f"{atual}[{k}:v]overlay=0:0:enable='between(t,{a},{b})'[v{k}]")
        atual, k = f"[v{k}]", k + 1
    fv.append(f"{atual}scale=in_range=auto:out_range=tv:out_color_matrix=bt709:flags=lanczos,format=yuv420p[vout]")
    ff(*ent, "-filter_complex", ";".join(fa + fv), "-map", "[vout]", "-map", "[aout]",
       *ENC, "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-ar", 48000, "-movflags", "+faststart", "-t", TOTAL, OUT)
    print("final", round(duracao(OUT), 3), "s ·", len(caps), "legendas")


if __name__ == "__main__":
    main()
