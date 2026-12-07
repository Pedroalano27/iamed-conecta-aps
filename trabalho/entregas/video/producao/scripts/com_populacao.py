"""Acrescenta a população sintética (dados/populacao.json) a um snapshot e aplica: python com_populacao.py <snap>"""
import json, shutil, sqlite3, sys
from estados import D, aplicar
src = D / f"snap_{sys.argv[1]}.db"; dst = D / f"snap_{sys.argv[1]}_pop.db"
shutil.copy(src, dst)
con = sqlite3.connect(dst)
regs = json.loads((D / "populacao.json").read_text(encoding="utf-8"))
con.executemany("INSERT OR IGNORE INTO registros VALUES (?,?,?)", [(r["colecao"], r["chave"], json.dumps(r["json"])) for r in regs])
con.commit(); con.close()
aplicar(dst); print("aplicado", dst.name, len(regs))
