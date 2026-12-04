"""Valida a compactação, a estrutura do arquivo e o SQLite num backup da pilha."""

import argparse
import gzip
import shutil
import sqlite3
import tarfile
import tempfile
import zlib
from contextlib import closing
from pathlib import Path


def validar(arquivo):
    # A leitura até o fim valida o CRC, mesmo depois do marcador de fim do tar.
    with gzip.open(arquivo, "rb") as compactado:
        while compactado.read(1024 * 1024):
            pass

    with tempfile.TemporaryDirectory() as pasta, tarfile.open(arquivo, "r:gz") as tar:
        banco = Path(pasta) / "acolhe.db"
        nomes = {banco.name, f"{banco.name}-wal", f"{banco.name}-journal"}
        vistos = set()
        for membro in tar:
            nome = membro.name.removeprefix("./").rstrip("/")
            if nome in vistos:
                raise ValueError("membro duplicado")
            vistos.add(nome)
            if nome == "." and membro.isdir():
                continue
            # O volume guarda apenas arquivos regulares diretamente em /state.
            if (
                not membro.isfile()
                or nome in {"", ".", ".."}
                or any(separador in nome for separador in ("/", "\\", ":"))
                or nome != membro.name.removeprefix("./")
            ):
                raise ValueError("membro fora do formato do volume")
            if nome not in nomes:
                continue
            destino = banco.with_name(nome)
            with tar.extractfile(membro) as origem, destino.open("xb") as copia:
                shutil.copyfileobj(origem, copia)

        with banco.open("rb") as copia:
            if copia.read(16) != b"SQLite format 3\x00":
                raise ValueError("cabeçalho SQLite inválido")
        # A pasta temporária é gravável para o SQLite recuperar o WAL/journal.
        with closing(sqlite3.connect(banco)) as conexao:
            if conexao.execute("PRAGMA integrity_check(1)").fetchone() != ("ok",):
                raise ValueError("integridade SQLite inválida")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arquivo")
    args = parser.parse_args()
    try:
        validar(args.arquivo)
    except (EOFError, OSError, sqlite3.Error, tarfile.TarError, ValueError, zlib.error):
        parser.exit(1, "Backup inválido: falha na compactação, na estrutura ou no SQLite.\n")
    print("Backup OK: compactação, estrutura e integridade do SQLite conferidas.")


if __name__ == "__main__":
    main()
