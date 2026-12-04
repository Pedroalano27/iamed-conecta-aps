"""Estado do AcolheAPS em SQLite. Um processo da API é responsável pelas escritas."""
from contextlib import closing
import json
import sqlite3


BANCO_PADRAO = "data/acolhe.db"


class BancoIndisponivel(RuntimeError):
    pass


class Banco:
    def __init__(self, caminho):
        self.con = sqlite3.connect(caminho, check_same_thread=False, timeout=2)
        try:
            self.con.execute("PRAGMA secure_delete = ON")
            self.con.execute("""CREATE TABLE IF NOT EXISTS registros (
                colecao TEXT NOT NULL, chave TEXT NOT NULL, json TEXT NOT NULL,
                PRIMARY KEY (colecao, chave)
            )""")
        except sqlite3.Error:
            self.con.close()
            raise

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.con.close()

    def verificar_leitura(self) -> bool:
        try:
            with closing(self.con.execute("SELECT 1 FROM registros LIMIT 1")) as cursor:
                cursor.fetchone()
        except sqlite3.Error:
            return False
        return True

    def carregar(self):
        with self.con:
            self.con.execute("BEGIN")
            self.versao = self.con.execute("PRAGMA data_version").fetchone()[0]
            with closing(self.con.execute("SELECT colecao, chave, json FROM registros")) as linhas:
                return {(colecao, chave): json.loads(valor) for colecao, chave, valor in linhas}

    def salvar(self, alterados, removidos):
        try:
            with self.con:
                self.con.execute("BEGIN IMMEDIATE")
                if self.con.execute("PRAGMA data_version").fetchone()[0] != self.versao:
                    raise BancoIndisponivel("O banco do AcolheAPS foi alterado por outro processo.")
                self.con.executemany("DELETE FROM registros WHERE colecao=? AND chave=?", removidos)
                self.con.executemany("""INSERT INTO registros VALUES (?, ?, ?)
                    ON CONFLICT (colecao, chave) DO UPDATE SET json=excluded.json""",
                    ((colecao, chave, json.dumps(valor, separators=(",", ":")))
                     for (colecao, chave), valor in alterados.items()))
        except sqlite3.Error as erro:
            raise BancoIndisponivel("Não foi possível gravar o banco do AcolheAPS.") from erro
