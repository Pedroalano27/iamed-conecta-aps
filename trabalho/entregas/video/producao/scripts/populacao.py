"""População SINTÉTICA de apoio (fila e painel): casos só com formulário, sem relato (nenhuma chamada de IA).
As regras determinísticas do app decidem a prioridade. Nomes terminam em "Teste".
Uso (instância 8852 no estado "pre"): python populacao.py  -> dados/populacao.json
"""
import json, sqlite3, time, urllib.request
from pathlib import Path

PROD = Path(__file__).resolve().parent.parent
B = "http://127.0.0.1:8852"
CASOS = [  # nome, nascimento, sexo, alarmes "sim", PA, dias desde o presencial
    ("Carlos Alberto Teste", "1958-03-02", "masculino", ["dor_peito"], None, None),
    ("Rosa Maria Teste", "1949-07-19", "feminino", ["falta_ar"], "150 90", 40),
    ("João Pedro Teste", "1971-11-05", "masculino", ["palpitacao_tontura"], "170 105", 200),
    ("Lúcia Helena Teste", "1966-01-23", "feminino", [], "182 112", 90),
    ("Antônio Silva Teste", "1955-05-30", "masculino", [], "160 100", 30),
    ("Francisca Lima Teste", "1962-09-14", "feminino", ["risco_alto"], "158 98", 300),
    ("Marcos Vinícius Teste", "1980-02-11", "masculino", [], "130 80", 60),
    ("Teresa Cristina Teste", "1975-12-01", "feminino", [], "128 84", 150),
    ("José Augusto Teste", "1952-04-08", "masculino", ["risco_alto"], "138 88", 20),
    ("Benedita Souza Teste", "1947-08-27", "feminino", [], "142 90", 400),
    ("Paulo Roberto Teste", "1968-06-16", "masculino", [], "126 82", 100),
    ("Sandra Regina Teste", "1979-10-03", "feminino", [], None, None),
]


def post(path, corpo, hdr=None):
    for _ in range(20):
        req = urllib.request.Request(B + path, data=json.dumps(corpo).encode(), method="POST",
                                     headers={"Content-Type": "application/json", **(hdr or {})})
        try:
            return json.loads(urllib.request.urlopen(req, timeout=60).read())
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(int(e.headers.get("Retry-After") or 5)); continue
            raise


def main():
    alarmes = list(json.loads(urllib.request.urlopen(B + "/api/acolhe/perguntas").read())["alarmes"])
    feitos = []
    for nome, nasc, sexo, sim, pa, dias in CASOS:
        r = post("/api/acolhe/entrada", {
            "consentimento": True, "ubs": "UBS Demo Centro", "quem_preenche": "paciente",
            "alarmes": {k: ("sim" if k in sim else "nao") for k in alarmes}, "relato": "",
            "pa_referida": pa, "dias_desde_presencial": dias,
            "identificacao": {"nome": nome, "nascimento": nasc, "sexo": sexo, "canal": "email",
                              "email": nome.split()[0].lower() + "@example.invalid"}})
        feitos.append((nome, r["id"], r["prioridade"], r.get("token_paciente")))
        print(nome, r["id"], r["prioridade"])
    con = sqlite3.connect(PROD / "dados" / "acolhe_video.db")
    ids = {f[1] for f in feitos}
    regs = []
    for col, k, j in con.execute("SELECT colecao, chave, json FROM registros"):
        v = json.loads(j)
        if (col == "fila" and k in ids) or (col == "episodios" and v.get("id") in ids):
            regs.append({"colecao": col, "chave": k, "json": v})
    (PROD / "dados" / "populacao.json").write_text(json.dumps(regs, ensure_ascii=False), encoding="utf-8")
    (PROD / "dados" / "populacao_tokens.local.json").write_text(json.dumps(feitos, ensure_ascii=False), encoding="utf-8")
    print("registros da população:", len(regs))


if __name__ == "__main__":
    main()
