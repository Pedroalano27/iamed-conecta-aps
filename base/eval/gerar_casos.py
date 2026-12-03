"""Gera casos SINTÉTICOS com gabarito para a tarefa ativa (para o estudante de Medicina revisar).

Uso:  python -m eval.gerar_casos 20 eval/casos_gerados.json
Gera ~30% de casos-armadilha (informação ausente, negações, contradições).
REVISAR MANUALMENTE antes de usar como gabarito.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from app.config import load_task
from app.llm import complete_json


def main(n: int, saida: str) -> None:
    task = load_task()
    campos = {c.id: {"type": ["string", "null"]} for c in task.campos}
    schema = {
        "type": "object",
        "properties": {"casos": {"type": "array", "items": {
            "type": "object",
            "properties": {
                "id": {"type": "string"},
                "tipo": {"type": "string", "enum": ["normal", "ausente", "negacao", "contradicao", "fora_do_escopo"]},
                "texto": {"type": "string"},
                "esperado": {"type": "object", "properties": campos, "required": list(campos), "additionalProperties": False},
            },
            "required": ["id", "tipo", "texto", "esperado"], "additionalProperties": False}}},
        "required": ["casos"], "additionalProperties": False,
    }
    desc = "\n".join(f"- {c.id}: {c.descricao}" for c in task.campos)
    system = ("Você cria casos clínicos/administrativos FICTÍCIOS e realistas, no jeito de escrever de profissionais "
              "do SUS (abreviações, frases curtas). Nunca use dados de pessoas reais.")
    user = (f"Tarefa: {task.nome}. {task.descricao}\nCampos:\n{desc}\n\nGere {n} casos. Cerca de 30% devem ser "
            "armadilhas: informação ausente, negação (ex.: 'nega febre'), contradição, ou pedido fora do escopo. "
            "No gabarito 'esperado', use null quando a informação NÃO está no texto.")
    data, _ = complete_json(system, user, schema)
    Path(saida).write_text(json.dumps(data["casos"], ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(data['casos'])} casos salvos em {saida}. Revise o gabarito antes de usar.")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 20, sys.argv[2] if len(sys.argv) > 2 else "eval/casos_gerados.json")
