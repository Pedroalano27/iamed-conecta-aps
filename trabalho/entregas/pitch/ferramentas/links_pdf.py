# Grava links clicáveis por cima das páginas-imagem do PDF (coordenadas medidas no navegador, 1920x1080).
import sys, json, pymupdf
pdf, js = sys.argv[1], sys.argv[2]
links = json.load(open(js, encoding="utf-8"))
d = pymupdf.open(pdf); total = 0
for i, pg in enumerate(d):
    if i >= len(links): break
    k = pg.rect.width / 1920
    for l in links[i]:
        x0, y0, x1, y1 = l["r"]
        pg.insert_link({"kind": pymupdf.LINK_URI, "from": pymupdf.Rect(x0 * k, y0 * k, x1 * k, y1 * k), "uri": l["href"]}); total += 1
d.saveIncr() if False else d.save(pdf + ".tmp"); d.close()
import os; os.replace(pdf + ".tmp", pdf)
print("Links gravados no PDF:", total)
