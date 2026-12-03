"""Serviço local de NER de dados pessoais (BERTimbau fine-tuned no AnonyMED-BR). Só escuta em 127.0.0.1.

Uso: ml/.venv/Scripts/python.exe ml/ner_pii/servico.py [--modelo ml/runs/bertimbau/modelo] [--porta 8766]
POST /entidades {"texto": "..."} -> {"entidades": [{"inicio", "fim", "tipo", "score"}]}
"""
from __future__ import annotations

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from transformers import pipeline
from transformers.utils import logging

logging.set_verbosity_error()
RAIZ = Path(__file__).resolve().parents[2]
TIPOS = {"NOME", "CONTATO", "ID", "ENDERECO"}  # o que identifica a pessoa; data/idade/cidade ficam (contexto clínico)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modelo", default=str(RAIZ / "ml/runs/bertimbau/modelo"))
    ap.add_argument("--porta", type=int, default=8766)
    a = ap.parse_args()
    ner = pipeline("token-classification", model=a.modelo, aggregation_strategy="first")

    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            n = int(self.headers.get("Content-Length", 0))
            texto = json.loads(self.rfile.read(n) or b"{}").get("texto", "")
            ents = [{"inicio": int(e["start"]), "fim": int(e["end"]), "tipo": e["entity_group"], "score": round(float(e["score"]), 3)}
                    for e in ner(texto) if e["entity_group"] in TIPOS]
            body = json.dumps({"entidades": ents}).encode()
            self.send_response(200); self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)

        def log_message(self, *args):  # não registra textos em log (LGPD)
            pass

    print(f"NER PII em http://127.0.0.1:{a.porta} ({a.modelo})", flush=True)
    ThreadingHTTPServer(("127.0.0.1", a.porta), H).serve_forever()


if __name__ == "__main__":
    main()
