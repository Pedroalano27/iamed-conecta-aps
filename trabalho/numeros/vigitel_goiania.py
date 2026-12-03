"""Prevalência autorreferida de HAS em adultos de Goiânia (Vigitel 2023, peso pesorake). cidade==10 -> goiania."""
import json, zipfile
import pandas as pd
z = zipfile.ZipFile("dados/data/ms/vigitel/vigitel-2023-peso-rake.csv.zip")
df = pd.read_csv(z.open(z.namelist()[0]), sep=None, engine="python", usecols=["cidade","q6","q7","pesorake","hart","trat_med_has","med_has"])
def w(g, col): return round(100 * (g[col] * g.pesorake).sum() / g.pesorake.sum(), 1)
out = {}
for nome, g in [("goiania", df[df.cidade == 10]), ("capitais_total", df)]:
    r = {"n_entrevistas": int(len(g)), "HAS_autorreferida_%": w(g, "hart")}
    for faixa, (a, b) in {"18-44": (18, 44), "45-64": (45, 64), "65+": (65, 200)}.items():
        gg = g[(g.q6 >= a) & (g.q6 <= b)]
        r[f"HAS_%_{faixa}"] = w(gg, "hart")
    h = g[g.hart == 1]
    r["entre_hipertensos_usa_remedio_%"] = w(h, "med_has")
    out[nome] = r
print(json.dumps(out, ensure_ascii=False, indent=1))
json.dump(out, open("trabalho/numeros/vigitel_goiania.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
