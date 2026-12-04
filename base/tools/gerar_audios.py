"""Gera a voz neural das frases FIXAS do AcolheAPS (perguntas de alarme e mensagens das regras).

Roda UMA vez (e de novo só se um texto do YAML mudar). Os MP3 ficam em web/acolhe/audio/ e o app
os toca sem chamar nenhuma API: custo zero por acolhimento, funciona offline e nenhum dado de
paciente vai para o serviço de voz. Frases variáveis continuam na voz do navegador.

Uso (na pasta base/):  .venv\\Scripts\\python tools\\gerar_audios.py [--forcar]
Requer GEMINI_API_KEY no .env e `pip install lameenc` (só para gerar).
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import numpy as np
import yaml
from dotenv import load_dotenv

if __package__:
    from .limpar_audios import codificar_mp3, limpar_pcm, pcm16
else:
    from limpar_audios import codificar_mp3, limpar_pcm, pcm16

BASE = Path(__file__).resolve().parents[1]
SAIDA = BASE / "web" / "acolhe" / "audio"
MODELO = os.environ.get("TTS_MODEL", "gemini-3.8-flash-lite-tts")  # o flash-tts tem cota diária própria
VOZ = os.environ.get("TTS_VOICE", "Kore")
# Só o texto: o modelo TTS lê em voz alta qualquer instrução de estilo enviada junto (testado: +14 s por frase).
ESTILO = ""


def norm(t: str) -> str:
    return re.sub(r"\s+", " ", t).strip()


def textos() -> list[str]:
    r = yaml.safe_load((BASE / "configs/triagem_has.yaml").read_text(encoding="utf-8"))
    out = list(r["alarmes"].values())
    out += list(r.get("perguntas_prioridade", {}).values()) + list(r.get("perguntas_historico", {}).values())
    out += [r["mensagens"][k] for k in ("imediato", "prioritario", "no_dia", "programado", "pedido_humano")]
    out += list(r["barreira"]["mensagens"].values())
    return [norm(t) for t in out]


def tts(texto: str, chave: str) -> bytes:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODELO}:generateContent"
    corpo = {"contents": [{"parts": [{"text": ESTILO + texto}]}],
             "generationConfig": {"responseModalities": ["AUDIO"],
                                  "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOZ}}}}}
    req = urllib.request.Request(url, json.dumps(corpo).encode(), {"Content-Type": "application/json", "x-goog-api-key": chave})
    for tentativa in range(4):
        try:
            d = json.load(urllib.request.urlopen(req, timeout=120))
            parte = d["candidates"][0]["content"]["parts"][0]["inlineData"]
            taxa = int(re.search(r"rate=(\d+)", parte.get("mimeType", "")).group(1)) if "rate=" in parte.get("mimeType", "") else 24000
            return mp3(base64.b64decode(parte["data"]), taxa)
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 503) and tentativa < 3:
                time.sleep(30 * (tentativa + 1)); continue
            if e.code == 429:
                raise Cota(MODELO)
            raise SystemExit(f"Erro {e.code} no TTS: {e.read()[:300]!r}")


class Cota(Exception):
    """Cota do modelo TTS esgotada: guarda o que já foi gerado e para."""


def mp3(pcm: bytes, taxa: int) -> bytes:
    amostras = np.frombuffer(pcm, dtype="<i2").astype(np.float32) / 32768
    limpo, _ = limpar_pcm(amostras, taxa)
    return codificar_mp3(pcm16(limpo), taxa, 48)


def main():
    load_dotenv(BASE / ".env")
    chaves = [c for c in (os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY"),
                          os.environ.get("GEMINI_API_KEY2")) if c]  # 2ª chave: reserva quando a cota acaba
    if not chaves:
        raise SystemExit("Defina GEMINI_API_KEY no base/.env")
    SAIDA.mkdir(parents=True, exist_ok=True)
    forcar = "--forcar" in sys.argv
    manifesto = {}
    for t in textos():
        nome = hashlib.sha1(f"{MODELO}|{VOZ}|{t}".encode()).hexdigest()[:16] + ".mp3"
        if forcar or not (SAIDA / nome).exists():
            audio = None
            while chaves and audio is None:
                try:
                    audio = tts(t, chaves[0])
                except Cota:
                    chaves.pop(0)
                    if chaves:
                        print("Cota esgotada nesta chave: usando a chave reserva.")
            if audio is None:
                print(f"Cota do {MODELO} esgotada: as frases restantes usam a voz do navegador. Rode de novo amanhã.")
                break
            (SAIDA / nome).write_bytes(audio)
            print("gerado", nome, t[:60]); time.sleep(4)
        manifesto[t] = nome
    (SAIDA / "manifest.json").write_text(json.dumps(manifesto, ensure_ascii=False, indent=1), encoding="utf-8")
    for f in SAIDA.glob("*.mp3"):  # remove áudios que não estão no manifesto (texto mudou ou geração antiga)
        if f.name not in manifesto.values():
            f.unlink()
    print(f"{len(manifesto)} frases · modelo {MODELO} · voz {VOZ}")


if __name__ == "__main__":
    main()
