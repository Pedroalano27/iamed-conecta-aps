"""Avalia STT local (faster-whisper) em áudios SINTÉTICOS (voz Microsoft Maria pt-BR) de relatos fictícios.

Uso: ml/.venv/Scripts/python.exe ml/asr/avaliar_asr.py --modelo small|medium|large-v3-turbo
Métricas (doc v2 §8.7): WER e ERROS CRÍTICOS por relato:
  - negação perdida/inventada (não, nega, nem, sem, nunca)
  - número trocado (PA, dias, doses; algarismos e extenso normalizados)
  - remédio trocado/perdido (losartana, captopril, anlodipino, enalapril, hidroclorotiazida, atenolol)
Limite: voz sintética limpa é MAIS FÁCIL que fala real (sotaque, ruído, idoso); serve de teto, não de estimativa de campo.
"""
from __future__ import annotations

import argparse
import json
import re
import time
import unicodedata
from collections import Counter
from pathlib import Path

import jiwer

RAIZ = Path(__file__).resolve().parents[2]
PASTA = RAIZ / "trabalho/audio_sintetico"
NEG = r"\b(nao|nega\w*|nem|sem|nunca|num)\b"
REMEDIOS = ["losartana", "captopril", "anlodipino", "enalapril", "hidroclorotiazida", "atenolol"]
UNID = {"zero": 0, "um": 1, "uma": 1, "dois": 2, "duas": 2, "tres": 3, "quatro": 4, "cinco": 5, "seis": 6, "sete": 7, "oito": 8,
        "nove": 9, "dez": 10, "onze": 11, "doze": 12, "treze": 13, "quatorze": 14, "catorze": 14, "quinze": 15,
        "dezesseis": 16, "dezessete": 17, "dezoito": 18, "dezenove": 19, "vinte": 20, "trinta": 30, "quarenta": 40,
        "cinquenta": 50, "sessenta": 60, "setenta": 70, "oitenta": 80, "noventa": 90, "cem": 100, "cento": 100,
        "duzentos": 200, "trezentos": 300}


def norm(t: str) -> str:
    t = unicodedata.normalize("NFKD", t.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", t)).strip()


def numeros(t: str) -> Counter:
    n = norm(t)
    out = Counter(re.findall(r"\d+", n))
    toks, i = n.split(), 0
    while i < len(toks):
        if toks[i] in UNID and toks[i] not in ("um", "uma"):
            tot, j = 0, i
            while j < len(toks) and (toks[j] in UNID or (toks[j] == "e" and j + 1 < len(toks) and toks[j + 1] in UNID)):
                tot += UNID.get(toks[j], 0); j += 1
            out[str(tot)] += 1; i = j
        else:
            i += 1
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--modelo", default="small"); a = ap.parse_args()
    import os

    import torch  # o PyTorch cu124 traz cublas/cudnn; o CTranslate2 (faster-whisper) usa as mesmas DLLs
    os.add_dll_directory(os.path.join(os.path.dirname(torch.__file__), "lib"))
    from faster_whisper import WhisperModel
    t0 = time.time()
    m = WhisperModel(a.modelo, device="cuda", compute_type="int8_float16")
    carga = time.time() - t0
    rot = json.loads((PASTA / "roteiro.json").read_text(encoding="utf-8"))
    linhas, refs, hips, dur_audio, dur_proc = [], [], [], 0.0, 0.0
    for r in rot:
        t1 = time.time()
        segs, info = m.transcribe(str(PASTA / f"{r['id']}.wav"), language="pt", beam_size=5, vad_filter=True)
        hip = " ".join(s.text for s in segs).strip()
        dur_proc += time.time() - t1; dur_audio += info.duration
        ref_n, hip_n = norm(r["texto"]), norm(hip)
        neg_ref, neg_hip = len(re.findall(NEG, ref_n)), len(re.findall(NEG, hip_n))
        num_ref, num_hip = numeros(r["texto"]), numeros(hip)
        rem_ref = {x for x in REMEDIOS if x in ref_n}; rem_hip = {x for x in REMEDIOS if x in hip_n}
        crit = {"negacao": neg_ref != neg_hip, "numero": num_ref != num_hip, "remedio": rem_ref != rem_hip}
        refs.append(ref_n); hips.append(hip_n)
        linhas.append({"id": r["id"], "wer": round(jiwer.wer(ref_n, hip_n), 3), **crit, "ref": r["texto"], "hip": hip,
                       "num_ref": dict(num_ref), "num_hip": dict(num_hip)})
    res = {"modelo": a.modelo, "n": len(rot), "WER_global": round(jiwer.wer(refs, hips), 3),
           "relatos_com_erro_de_negacao": sum(l["negacao"] for l in linhas),
           "relatos_com_erro_de_numero": sum(l["numero"] for l in linhas),
           "relatos_com_erro_de_remedio": sum(l["remedio"] for l in linhas),
           "fator_tempo_real": round(dur_proc / max(dur_audio, 1e-6), 3), "carga_s": round(carga, 1),
           "obs": "voz sintética (Microsoft Maria) — teto otimista; fala real de idoso/ruído será pior"}
    print(json.dumps(res, ensure_ascii=False, indent=1))
    for l in linhas:
        if l["negacao"] or l["numero"] or l["remedio"]:
            print(f"- {l['id']} neg={l['negacao']} num={l['numero']} rem={l['remedio']}\n   REF: {l['ref']}\n   ASR: {l['hip']}")
    (PASTA / f"asr_{a.modelo}.json").write_text(json.dumps({"resumo": res, "linhas": linhas}, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
