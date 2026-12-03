"""Números de Goiânia/GO para o slide do problema (dados públicos DATASUS, só agregados).
Fonte: SIH/SUS RD-GO (internações) e SIM DO-GO (óbitos), arquivos do servidor da equipe.
CIDs ICSAP ligados à hipertensão conforme Portaria SAS/MS 221/2008 (grupos 9 a 12).
"""
import glob, json, re
import pandas as pd

GOIANIA = "520870"
GRUPOS = {
    "hipertensao (I10-I11)": r"^I1[01]",
    "angina (I20)": r"^I20",
    "insuf_cardiaca (I50, J81)": r"^(I50|J81)",
    "cerebrovascular (I63-I67, I69, G45-G46)": r"^(I6[3-7]|I69|G4[56])",
}
HAS_AMPLO = r"^I1[0-5]"  # doenças hipertensivas I10-I15 (não-ICSAP inteiro, referência)

cols = ["ano_cmpt", "munic_res", "diag_princ", "val_tot", "morte", "idade", "cod_idade"]
sih = pd.concat([pd.read_parquet(f, columns=cols) for f in sorted(glob.glob("dados/data_parquet/datasus/sih_rd_go/*.parquet"))])
sih["diag"] = sih["diag_princ"].astype(str).str.strip().str.upper()
sih["ano"] = sih["ano_cmpt"].astype(int)
sih["val"] = pd.to_numeric(sih["val_tot"], errors="coerce")
sih["morte"] = pd.to_numeric(sih["morte"], errors="coerce")

def resumo(df, escopo):
    out = {}
    for ano, g in df.groupby("ano"):
        r = {"total_internacoes": int(len(g))}
        mask_all = pd.Series(False, index=g.index)
        for nome, rx in GRUPOS.items():
            m = g["diag"].str.match(rx)
            mask_all |= m
            r[nome] = {"n": int(m.sum()), "valor_R$": round(float(g.loc[m, "val"].sum()), 2), "obitos_hosp": int(g.loc[m, "morte"].sum())}
        r["SOMA_grupos_ICSAP_cardiovasc"] = {"n": int(mask_all.sum()), "valor_R$": round(float(g.loc[mask_all, "val"].sum()), 2),
                                            "obitos_hosp": int(g.loc[mask_all, "morte"].sum()),
                                            "pct_do_total": round(100 * mask_all.mean(), 2)}
        mh = g["diag"].str.match(HAS_AMPLO)
        r["doencas_hipertensivas I10-I15"] = int(mh.sum())
        out[int(ano)] = r
    return {escopo: out}

res = {}
res.update(resumo(sih[sih["munic_res"].astype(str).str[:6] == GOIANIA], "goiania_residentes"))
res.update(resumo(sih, "goias_todas"))

# SIM
sim = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob("dados/data_parquet/datasus/sim_do_go/*.parquet"))])
sim.columns = [c.lower() for c in sim.columns]
sim["cb"] = sim["causabas"].astype(str).str.upper()
sim["ano"] = sim["dtobito"].astype(str).str[-4:]
simg = sim[sim["codmunres"].astype(str).str[:6] == GOIANIA]
obit = {}
for ano, g in simg.groupby("ano"):
    obit[ano] = {"total_obitos": int(len(g)),
                 "doencas_hipertensivas I10-I15": int(g["cb"].str.match(r"^I1[0-5]").sum()),
                 "cerebrovasculares I60-I69": int(g["cb"].str.match(r"^I6").sum()),
                 "isquemicas I20-I25": int(g["cb"].str.match(r"^I2[0-5]").sum()),
                 "circulatorio I00-I99": int(g["cb"].str.match(r"^I").sum())}
res["obitos_goiania_residentes_SIM"] = obit
res["_notas"] = {"competencias_SIH": f"{sih['ano'].min()}-{sih['ano'].max()} (2026 parcial até set)",
                 "SIM": "2025-2026 podem ser preliminares",
                 "criterio_municipio": "munic_res/codmunres = 520870 (residentes em Goiânia)"}
print(json.dumps(res, ensure_ascii=False, indent=1))
json.dump(res, open("trabalho/numeros/numeros_goiania.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
