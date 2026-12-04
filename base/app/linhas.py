"""Registro explícito das linhas de cuidado disponíveis no backend."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from types import ModuleType

from . import triagem
from .config import ROOT, env


LINHA_PADRAO = "has"


@dataclass(frozen=True)
class LinhaDeCuidado:
    id: str
    modulo: ModuleType
    pasta_configs: Path = ROOT / "configs"

    @property
    def caminho_extracao(self) -> Path:
        return self.pasta_configs / f"acolhe_{self.id}.yaml"

    def carregar_regras(self) -> dict:
        return triagem.carregar_regras(self.pasta_configs / f"triagem_{self.id}.yaml")


REGISTRO = {LINHA_PADRAO: LinhaDeCuidado(LINHA_PADRAO, triagem)}


def obter_linha(id_linha: str) -> LinhaDeCuidado:
    try:
        return REGISTRO[id_linha]
    except KeyError:
        raise ValueError(f"Linha de cuidado desconhecida: {id_linha!r}.") from None


def carregar_linha_ativa() -> LinhaDeCuidado:
    return obter_linha(env("ACOLHE_LINHA", LINHA_PADRAO))
