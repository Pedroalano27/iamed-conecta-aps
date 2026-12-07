"""Estados de gravação derivados do caso REAL do Otávio (#4247efa3), só na cópia isolada.

Nada é inventado: só se recua o andamento do mesmo registro para mostrar cada etapa como ela aconteceu.
  pre  -> como o caso chegou à fila: aguardando revisão, sem teleconsulta (consulta/rascunho removidos).
  pos  -> logo após a teleconsulta: transcrição, resumo e orientações da IA em revisão (antes de concluir).
Uso: python estados.py pre|pos   -> dados/snap_<estado>.db ; restaurar com aplicar(estado)
"""
import copy, json, sqlite3, subprocess, sys, time, urllib.request
from pathlib import Path

PROD = Path(__file__).resolve().parent.parent
D = PROD / "dados"


def montar(estado: str) -> Path:
    regs = json.loads((D / "otavio_vm_export.json").read_text(encoding="utf-8"))
    pop = D / "populacao.json"  # casos sintéticos de apoio (fila e painel), sem IA
    if pop.exists():
        regs += json.loads(pop.read_text(encoding="utf-8"))
    out = []
    for r in regs:
        r = copy.deepcopy(r)
        j = r["json"]
        if r["colecao"] == "fila" and r["chave"] == "4247efa3":
            j.pop("atendido_em", None)
            if estado == "pre":
                j["status"] = "aguardando_revisao"
                for k in ("consulta", "rascunhos", "_visto_paciente"):
                    j.pop(k, None)
            elif estado == "pos":
                j["status"] = "revisado"
        if estado == "pre" and r["colecao"] == "rascunhos":
            continue
        out.append(r)
    p = D / f"snap_{estado}.db"
    p.unlink(missing_ok=True)
    con = sqlite3.connect(p)
    con.execute("CREATE TABLE registros (colecao TEXT NOT NULL, chave TEXT NOT NULL, json TEXT NOT NULL, PRIMARY KEY (colecao, chave))")
    con.executemany("INSERT INTO registros VALUES (?,?,?)",
                    [(r["colecao"], r["chave"], json.dumps(r["json"], separators=(",", ":"))) for r in out])
    con.commit(); con.close()
    return p


def aplicar(snap: Path):
    """Pede ao supervisor da instância 8852 para reiniciar com este banco."""
    import shutil
    shutil.copy(snap, D / "restaurar.db")
    subprocess.run(["powershell", "-NoProfile", "-Command",
                    "Stop-Process -Id (Get-NetTCPConnection -LocalPort 8852 -State Listen).OwningProcess -Force -Confirm:$false"], check=True)
    for _ in range(60):
        time.sleep(1)
        try:
            if urllib.request.urlopen("http://127.0.0.1:8852/api/saude", timeout=2).status == 200 and not (D / "restaurar.db").exists():
                return
        except Exception:
            pass
    raise SystemExit("instância não voltou")


def salvar_atual(nome: str):
    s = sqlite3.connect(D / "acolhe_video.db"); d = sqlite3.connect(D / f"snap_{nome}.db"); s.backup(d); d.close(); s.close()


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd in ("pre", "pos"):
        aplicar(montar(cmd)); print("estado aplicado:", cmd)
    elif cmd == "salvar":
        salvar_atual(sys.argv[2]); print("salvo:", sys.argv[2])
    elif cmd == "restaurar":
        aplicar(D / f"snap_{sys.argv[2]}.db"); print("restaurado:", sys.argv[2])
