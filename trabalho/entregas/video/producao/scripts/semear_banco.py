"""Cria o banco ISOLADO de gravação a partir da exportação somente leitura da VM.

Uso: python semear_banco.py  ->  producao/dados/acolhe_video.db (sobrescreve)
A VM nunca é tocada aqui: lemos apenas dados/otavio_vm_export.json.
"""
import json, sqlite3, sys
from pathlib import Path

PROD = Path(__file__).resolve().parent.parent
src = PROD / "dados" / "otavio_vm_export.json"
dst = PROD / "dados" / "acolhe_video.db"
regs = json.loads(src.read_text(encoding="utf-8"))
if dst.exists():
    dst.unlink()
con = sqlite3.connect(dst)
con.execute("CREATE TABLE registros (colecao TEXT NOT NULL, chave TEXT NOT NULL, json TEXT NOT NULL, PRIMARY KEY (colecao, chave))")
con.executemany("INSERT INTO registros VALUES (?,?,?)",
                [(r["colecao"], r["chave"], json.dumps(r["json"], separators=(",", ":"))) for r in regs])
con.commit()
print("banco de gravação:", dst, "registros:", len(regs))
