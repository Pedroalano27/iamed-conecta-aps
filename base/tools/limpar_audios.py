"""Remove o ruído final dos MP3 da pasta de áudios do AcolheAPS.

Rode com Python que tenha PyAV e NumPy. Use --aplicar para gravar e
--python-encoder CAMINHO se o lameenc estiver em outro ambiente Python.
"""
from __future__ import annotations

import argparse
import subprocess
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np

BASE = Path(__file__).resolve().parents[1]


def limpar_pcm(amostras: np.ndarray, taxa: int) -> tuple[np.ndarray, int]:
    """Suaviza o PCM mono normalizado e retorna a duração do ruído em amostras."""
    janela = round(taxa * 0.020)
    inicio = max(0, len(amostras) // janela - 74) * janela
    cauda = amostras[inicio:]
    quadros = np.pad(cauda, (0, -len(cauda) % janela)).reshape(-1, janela)
    rms = np.sqrt(np.mean(quadros**2, axis=1))
    ativos = np.flatnonzero(rms >= 10 ** (-52 / 20))
    pausas = np.flatnonzero(np.diff(ativos) >= 5)  # 80 ms ou mais abaixo de -52 dBFS

    corte = len(amostras)
    ruido = 0
    if pausas.size:
        i = pausas[-1]
        fim_fala, inicio_ruido, fim_ruido = ativos[i] + 1, ativos[i + 1], ativos[-1] + 1
        trecho = quadros[inicio_ruido:fim_ruido]
        # A rajada observada é curta, forte (-15 dBFS) e varia mais que a voz
        # entre amostras vizinhas. A pausa protege consoantes dentro da fala.
        rms_diferenca = np.sqrt(np.mean(np.diff(trecho, axis=1)**2, axis=1))
        energia = rms[inicio_ruido:fim_ruido]
        janelas_ruidosas = (energia >= 10 ** (-15 / 20)) & (rms_diferenca > 0.55 * energia)
        if len(trecho) <= 18 and np.count_nonzero(janelas_ruidosas) >= 2:
            corte = inicio + min(inicio_ruido * janela, fim_fala * janela + round(taxa * 0.150))
            ruido = min(len(amostras), inicio + fim_ruido * janela) - (inicio + inicio_ruido * janela)

    limpo = amostras[:corte].copy()
    entrada = min(len(limpo), round(taxa * 0.010))
    saida = min(len(limpo) - entrada, round(taxa * 0.060))
    limpo[:entrada] *= np.linspace(0, 1, entrada)
    limpo[len(limpo) - saida:] *= np.linspace(1, 0, saida)
    return limpo, ruido


def pcm16(amostras: np.ndarray) -> bytes:
    return np.clip(np.rint(amostras * 32768), -32768, 32767).astype("<i2").tobytes()


def codificar_mp3(pcm: bytes, taxa: int, bitrate: int) -> bytes:
    import lameenc

    enc = lameenc.Encoder()
    enc.set_in_sample_rate(taxa)
    enc.set_out_sample_rate(taxa)
    enc.set_channels(1)
    enc.set_bit_rate(bitrate)
    enc.set_quality(2)
    return enc.encode(pcm) + enc.flush()


def decodificar_mp3(origem: str | BytesIO) -> tuple[np.ndarray, int, int]:
    import av

    with av.open(origem) as container:
        stream = container.streams.audio[0]
        if stream.channels != 1 or not stream.bit_rate:
            raise ValueError("O MP3 precisa ser mono e ter bitrate definido.")
        amostras = np.concatenate([frame.to_ndarray().ravel() for frame in container.decode(stream)])
        return amostras, stream.rate, stream.bit_rate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pasta", type=Path, nargs="?", default=BASE / "web" / "acolhe" / "audio")
    parser.add_argument("--aplicar", action="store_true", help="Substitui os MP3 com ruído detectado.")
    parser.add_argument("--python-encoder", type=Path, help="Python com lameenc para a recodificação.")
    args = parser.parse_args()
    alteracoes = {}
    for arquivo in sorted(args.pasta.glob("*.mp3")):
        original, taxa, bitrate = decodificar_mp3(str(arquivo))
        limpo, ruido = limpar_pcm(original, taxa)
        if not ruido:
            print(f"{arquivo.name}: nenhuma rajada final detectada")
            continue

        duracao = len(limpo)
        if args.aplicar:
            if args.python_encoder:
                mp3 = subprocess.run(
                    [str(args.python_encoder.resolve()), "-B", "-c",
                     "import sys; from tools.limpar_audios import codificar_mp3; "
                     "sys.stdout.buffer.write(codificar_mp3(sys.stdin.buffer.read(), "
                     "int(sys.argv[1]), int(sys.argv[2])))",
                     str(taxa), str(bitrate // 1000)],
                    cwd=BASE, input=pcm16(limpo), stdout=subprocess.PIPE, check=True,
                ).stdout
            else:
                mp3 = codificar_mp3(pcm16(limpo), taxa, bitrate // 1000)
            recodificado, nova_taxa, novo_bitrate = decodificar_mp3(BytesIO(mp3))
            if (nova_taxa, novo_bitrate) != (taxa, bitrate):
                raise SystemExit(f"{arquivo.name}: taxa ou bitrate alterado na recodificação")
            duracao = len(recodificado)
            alteracoes[arquivo] = mp3

        if not 0.70 * len(original) <= duracao < len(original):
            raise SystemExit(f"{arquivo.name}: duração fora do intervalo esperado; revisar o corte")
        print(f"{arquivo.name}: {len(original) / taxa:.3f} s → {duracao / taxa:.3f} s | "
              f"ruído ≈ {ruido * 1000 / taxa:.0f} ms")

    for arquivo, mp3 in alteracoes.items():
        temporario = NamedTemporaryFile(dir=arquivo.parent, delete=False)
        caminho = Path(temporario.name)
        try:
            with temporario:
                temporario.write(mp3)
            caminho.replace(arquivo)
        finally:
            caminho.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
