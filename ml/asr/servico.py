"""Serviço local de transcrição (faster-whisper na GPU). Só escuta em 127.0.0.1; o áudio fica só em memória.

Uso: ml/.venv/Scripts/python.exe ml/asr/servico.py [--modelo large-v3-turbo] [--porta 8767]
POST /transcrever  corpo = áudio (webm/opus, wav, ogg...)  ->  {"segmentos": [{"inicio", "fim", "texto"}], "duracao", "segundos"}
GET  /saude  -> {"ok": true, "modelo": ...}

Nada é gravado em disco nem em log (LGPD): o áudio é decodificado da memória e descartado ao fim da requisição.
"""
from __future__ import annotations

import argparse
import io
import json
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# Remédios e termos da linha de cuidado: ajudam o modelo a escrever certo (ex.: "captopril", não "captuprio").
# Só nomes de remédio (grafia). Sintomas e valores de PA ficam FORA: em silêncio/ruído o Whisper pode "ouvir" o que
# está no prompt, e um "dor no peito" inventado é risco clínico (revisão cruzada final 03/12).
VOCABULARIO = ("Consulta na Unidade Básica de Saúde, a UBS. Losartana, captopril, anlodipino, enalapril, "
               "hidroclorotiazida, atenolol.")
PAUSA_S = 1.0  # pausa entre palavras que separa duas falas (numa trilha só de uma pessoa, a outra fala no meio)


def dividir_por_pausa(seg, pausa: float = PAUSA_S):
    """O Whisper junta falas separadas por silêncio num segmento só; corta onde há pausa longa entre palavras."""
    palavras = [w for w in (getattr(seg, "words", None) or []) if w.word.strip()]
    if not palavras:
        yield seg.start, seg.end, seg.text.strip()
        return
    atual = [palavras[0]]
    for w in palavras[1:]:
        if w.start - atual[-1].end >= pausa:
            yield atual[0].start, atual[-1].end, "".join(x.word for x in atual).strip()
            atual = [w]
        else:
            atual.append(w)
    yield atual[0].start, atual[-1].end, "".join(x.word for x in atual).strip()
LIMITE_BYTES = 60 * 1024 * 1024  # ~1 h de opus; acima disso recusa


def carregar(nome: str):
    try:  # o CTranslate2 usa as DLLs do CUDA que vêm com o PyTorch (cublas64_12.dll)
        import torch
        os.add_dll_directory(os.path.join(os.path.dirname(torch.__file__), "lib"))
    except Exception:
        pass
    from faster_whisper import WhisperModel
    try:
        return WhisperModel(nome, device="cuda", compute_type="int8_float16"), "cuda"
    except Exception as e:  # sem GPU: segue na CPU (mais lento, mesmo resultado)
        print(f"GPU indisponível ({e}); usando CPU", flush=True)
        return WhisperModel("small" if nome == "large-v3-turbo" else nome, device="cpu", compute_type="int8"), "cpu"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modelo", default="large-v3-turbo")
    ap.add_argument("--porta", type=int, default=8767)
    a = ap.parse_args()
    modelo, dispositivo = carregar(a.modelo)
    trava = threading.Lock()  # uma transcrição por vez na GPU de 6 GB

    class H(BaseHTTPRequestHandler):
        def _json(self, code, obj):
            body = json.dumps(obj, ensure_ascii=False).encode()
            self.send_response(code); self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)

        def do_GET(self):
            if self.path == "/saude":
                return self._json(200, {"ok": True, "modelo": a.modelo, "dispositivo": dispositivo})
            self._json(404, {"erro": "não encontrado"})

        def do_POST(self):
            if self.path != "/transcrever":
                return self._json(404, {"erro": "não encontrado"})
            n = int(self.headers.get("Content-Length", 0))
            if n <= 0 or n > LIMITE_BYTES:
                return self._json(413 if n else 400, {"erro": "áudio vazio ou grande demais"})
            audio = io.BytesIO(self.rfile.read(n))
            t0 = time.time()
            try:
                with trava:
                    segs, info = modelo.transcribe(audio, language="pt", beam_size=5, vad_filter=True,
                                                   initial_prompt=VOCABULARIO, condition_on_previous_text=False,
                                                   word_timestamps=True)
                    saida = [{"inicio": round(i, 2), "fim": round(f, 2), "texto": t}
                             for s in segs for i, f, t in dividir_por_pausa(s) if t]
            except Exception as e:
                return self._json(422, {"erro": f"não foi possível ler o áudio ({type(e).__name__})"})
            finally:
                audio.close()
            self._json(200, {"segmentos": saida, "duracao": round(info.duration, 1), "segundos": round(time.time() - t0, 1)})

        def log_message(self, *args):  # não registra nada da requisição em log (LGPD)
            pass

    print(f"ASR local em http://127.0.0.1:{a.porta} ({a.modelo}, {dispositivo})", flush=True)
    ThreadingHTTPServer(("127.0.0.1", a.porta), H).serve_forever()


if __name__ == "__main__":
    main()
