"""Pós-consulta na cópia isolada: link do paciente e plano de cuidado a partir das orientações APROVADAS.
- Link: equivalente ao botão "Gerar link para o paciente" (o token antigo da VM não é recuperável; guardado só local).
- Plano: POST /plano/gerar (usar_ia=false: extração por regras do texto aprovado) e /plano/aprovar pelo médico.
"""
import hashlib, json, secrets, sqlite3, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
import estados

D = estados.D
B = "http://127.0.0.1:8852"
ID = "4247efa3"


def api(path, corpo=None, tok=None, metodo=None):
    h = {"Content-Type": "application/json"}
    if tok: h["Authorization"] = f"Bearer {tok}"
    req = urllib.request.Request(B + path, data=None if corpo is None else json.dumps(corpo).encode(), headers=h,
                                 method=metodo or ("GET" if corpo is None else "POST"))
    return json.loads(urllib.request.urlopen(req, timeout=120).read())


def main():
    snap = D / "snap_pos_link.db"
    src = sqlite3.connect(D / "snap_pos_aprovado.db"); dst = sqlite3.connect(snap); src.backup(dst); src.close()
    token = secrets.token_urlsafe(24)
    ep = {"id": ID, "expira": (datetime.now(timezone.utc) + timedelta(days=7)).isoformat()}
    dst.execute("INSERT OR REPLACE INTO registros VALUES ('episodios', ?, ?)", (hashlib.sha256(token.encode()).hexdigest(), json.dumps(ep)))
    dst.commit(); dst.close()
    (D / "token_otavio.local.txt").write_text(token)
    estados.aplicar(snap)
    tok = api("/api/login", {"perfil": "medico", "pin": "2026", "ubs": "UBS Demo Centro"})["token"]
    g = api(f"/api/acolhe/{ID}/plano/gerar", {"usar_ia": False}, tok)
    print("plano gerado:", json.dumps(g, ensure_ascii=False)[:1500])
    a = api(f"/api/acolhe/{ID}/plano/aprovar", {}, tok)
    print("plano aprovado:", json.dumps(a, ensure_ascii=False)[:600])
    estados.salvar_atual("pos_plano")


if __name__ == "__main__":
    main()
