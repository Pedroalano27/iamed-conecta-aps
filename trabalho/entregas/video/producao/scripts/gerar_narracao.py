"""Gera a narração (edge-tts) por cena, normaliza e mede durações.

Uso: <venv_av>/python gerar_narracao.py [--cena C05]
Saída: producao/audio/Cxx.wav (48 kHz estéreo, -16 LUFS) e producao/audio/duracoes.json
Ajusta a velocidade só se passar da janela (+0%, +4%, +8%); o ideal é enxugar o texto.
"""
import argparse, asyncio, json, re, subprocess, sys
from pathlib import Path

import edge_tts
import imageio_ffmpeg

PROD = Path(__file__).resolve().parent.parent
FF = imageio_ffmpeg.get_ffmpeg_exe()
AUD = PROD / "audio"
AUD.mkdir(exist_ok=True)


def duracao(p: Path) -> float:
    err = subprocess.run([FF, "-hide_banner", "-i", str(p)], capture_output=True, text=True).stderr
    h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", err).groups()
    return int(h) * 3600 + int(m) * 60 + float(s)


async def tts(texto, voz, rate, saida):
    await edge_tts.Communicate(texto, voz, rate=rate).save(str(saida))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cena")
    a = ap.parse_args()
    rot = json.loads((PROD / "roteiro.json").read_text(encoding="utf-8"))
    durs_p = AUD / "duracoes.json"
    durs = json.loads(durs_p.read_text(encoding="utf-8")) if durs_p.exists() else {}
    for c in rot["cenas"]:
        if a.cena and c["id"] != a.cena:
            continue
        janela = c["fim"] - c["ini"] - 0.6
        for rate in ("+0%", "+4%", "+8%"):
            mp3 = AUD / f"{c['id']}_bruto.mp3"
            asyncio.run(tts(c["narracao"], rot["voz"], rate, mp3))
            wav = AUD / f"{c['id']}.wav"
            subprocess.run([FF, "-v", "error", "-y", "-i", str(mp3), "-af",
                            "silenceremove=start_periods=1:start_threshold=-50dB,areverse,"
                            "silenceremove=start_periods=1:start_threshold=-50dB,areverse,"
                            "loudnorm=I=-16:TP=-1.5:LRA=9", "-ar", "48000", "-ac", "2", str(wav)], check=True)
            d = duracao(wav)
            if d <= janela:
                break
        durs[c["id"]] = {"dur": round(d, 2), "janela": round(janela, 2), "rate": rate, "cabe": d <= janela}
        print(c["id"], durs[c["id"]])
    durs_p.write_text(json.dumps(durs, indent=1), encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
