"""Sondas operacionais da pilha online, sem chamar a IA."""

import argparse
import json
import os
from urllib.request import ProxyHandler, Request, build_opener


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--porta-app", type=int, default=8080)
    args = parser.parse_args()

    ner = Request(
        os.getenv("PII_NER_URL", "http://127.0.0.1:8766/entidades"),
        data=json.dumps({"texto": "Meu nome é Maria da Silva e moro na Rua das Flores."}).encode(),
        headers={"Content-Type": "application/json"},
    )
    asr = os.getenv("ASR_URL", "http://127.0.0.1:8767").rstrip("/")
    checks = [
        ("API", f"http://127.0.0.1:{args.porta_app}/api/saude", lambda r: r.get("ok") is True),
        ("NER", ner, lambda r: {e["tipo"] for e in r["entidades"]} >= {"NOME", "ENDERECO"}),
        ("ASR em CPU", f"{asr}/saude", lambda r: r.get("ok") is True and r.get("dispositivo") == "cpu"),
    ]
    opener = build_opener(ProxyHandler({}))
    failed = False
    for name, request, check in checks:
        try:
            with opener.open(request, timeout=10) as response:
                ok = check(json.load(response))
        except (AttributeError, KeyError, OSError, TypeError, ValueError):
            ok = False
        print(f"{name}: {'OK' if ok else 'FALHA'}")
        failed |= not ok
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
