"""Confere a API Maritaca com uma única chamada e conteúdo sintético."""
import sys
from pathlib import Path
from time import monotonic

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.config import env  # noqa: E402
from app.llm import LLMIndisponivel, MARITACA_MODELO_PADRAO, _maritaca_json  # noqa: E402


def main() -> int:
    esquema = {
        "type": "object",
        "properties": {"ok": {"type": "boolean", "enum": [True]}},
        "required": ["ok"],
        "additionalProperties": False,
    }
    inicio = monotonic()
    try:
        _maritaca_json("Confirme em JSON.", 'Responda {"ok": true}.', esquema, tentativas=1)
    except LLMIndisponivel as erro:
        print(erro)
        return 1
    modelo = env("MARITACA_MODEL") or MARITACA_MODELO_PADRAO
    print(f"ok {modelo} {monotonic() - inicio:.2f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
