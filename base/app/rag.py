"""Busca em documentos de referência (protocolos, manuais) com citação de arquivo e página.

BM25 puro (sem embeddings) para rodar offline e rápido; suficiente para corpus pequeno.
Coloque PDFs/TXT/MD na pasta corpus_dir da tarefa.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from rank_bm25 import BM25Okapi

STOP = set("a o e de da do das dos em no na nos nas um uma para por com sem que se ao à as os ou é".split())


def _tok(s: str) -> list[str]:
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return [t for t in re.findall(r"[a-z0-9]+", s) if t not in STOP and len(t) > 1]


@dataclass
class Trecho:
    arquivo: str
    pagina: int
    texto: str


def _ler(p: Path) -> list[tuple[int, str]]:
    if p.suffix.lower() == ".pdf":
        from pypdf import PdfReader

        return [(i + 1, pg.extract_text() or "") for i, pg in enumerate(PdfReader(str(p)).pages)]
    return [(1, p.read_text(encoding="utf-8", errors="ignore"))]


def _fatiar(texto: str, tam: int = 900, sobra: int = 150) -> list[str]:
    texto = re.sub(r"\s+", " ", texto).strip()
    if len(texto) <= tam:
        return [texto] if texto else []
    out, i = [], 0
    while i < len(texto):
        out.append(texto[i : i + tam])
        i += tam - sobra
    return out


class Indice:
    def __init__(self, pasta: Path):
        self.trechos: list[Trecho] = []
        if pasta and pasta.exists():
            for p in sorted(pasta.rglob("*")):
                if p.suffix.lower() in {".pdf", ".txt", ".md"}:
                    for pag, txt in _ler(p):
                        for f in _fatiar(txt):
                            self.trechos.append(Trecho(p.name, pag, f))
        self.bm25 = BM25Okapi([_tok(t.texto) for t in self.trechos]) if self.trechos else None

    def buscar(self, consulta: str, k: int = 4) -> list[dict]:
        if not self.bm25:
            return []
        q = _tok(consulta)
        scores = self.bm25.get_scores(q)
        # Com corpus minúsculo o IDF do BM25 pode zerar; desempata pela sobreposição de termos.
        overlap = [len(set(q) & set(_tok(t.texto))) for t in self.trechos]
        ordem = sorted(range(len(scores)), key=lambda i: (scores[i], overlap[i]), reverse=True)
        return [
            {"arquivo": self.trechos[i].arquivo, "pagina": self.trechos[i].pagina,
             "texto": self.trechos[i].texto, "score": round(float(scores[i]), 2)}
            for i in ordem if overlap[i] > 0
        ][:k]


@lru_cache(maxsize=4)
def indice(pasta: str) -> Indice:
    return Indice(Path(pasta))
