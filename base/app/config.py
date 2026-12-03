"""Carrega a configuração da tarefa (YAML) que define campos, instruções, corpus e regras.

Toda a lógica do app é genérica: o problema específico entra só pelo YAML em configs/.
"""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Literal

import yaml
from dotenv import load_dotenv
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")


class Campo(BaseModel):
    id: str
    rotulo: str
    descricao: str
    # "estado": presente | negado | nao_informado | contraditorio (sintomas/alarmes)
    tipo: Literal["texto", "lista", "data", "numero", "booleano", "estado"] = "texto"
    obrigatorio: bool = False


class TaskConfig(BaseModel):
    nome: str
    descricao: str = ""
    usuario: str = "profissional de saúde"
    instrucoes: str = ""
    campos: list[Campo]
    corpus_dir: str | None = None  # pasta com PDFs/TXT de referência (protocolos)
    regras: str | None = None  # arquivo YAML de regras determinísticas
    aviso: str = (
        "Protótipo em fase de prova de conceito, não validado clinicamente. "
        "Não substitui avaliação profissional. Dados sintéticos."
    )
    extras: dict = Field(default_factory=dict)

    def path(self, rel: str | None) -> Path | None:
        return (ROOT / rel) if rel else None


def env(name: str, default: str = "") -> str:
    return os.getenv(name, default)


@lru_cache(maxsize=8)
def load_task(path: str | None = None) -> TaskConfig:
    p = ROOT / (path or env("TASK_CONFIG", "configs/exemplo.yaml"))
    with open(p, encoding="utf-8") as f:
        return TaskConfig(**yaml.safe_load(f))
