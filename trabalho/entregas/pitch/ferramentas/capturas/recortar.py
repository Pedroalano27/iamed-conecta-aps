"""Recorta as capturas brutas (cap/*.png) nos JPGs usados pelo pitch.
Uso: python recortar.py <pasta_cap> <pasta_saida>   (ex.: cap ../../midia/capturas)"""
import sys
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
crops = {
 'cel_entrada': ('pac_entrada.png', None),
 'cel_pergunta': ('pac_pergunta.png', None),
 'cel_192': ('pac_192.png', None),
 'cel_conversa': ('m_conversa.png', None),
 'cel_orientacao': ('pac_orientacao_lucia_full.png', (0, 0, 1170, 2532)),
 'cel_checkin': ('pac_orientacao_lucia_full.png', (0, 4300, 1170, 6832)),
 'eq_fila': ('fila.png', None),
 'eq_caso': ('caso_antonio.png', (0, 0, 2880, 1620)),
 'eq_pa': ('caso_antonio.png', (160, 1600, 2720, 2080)),
 'eq_tele': ('tele_antonio.png', None),
 'eq_bloqueado': ('tele_rascunho.png', (120, 3080, 1560, 3560)),
 'eq_pendencias': ('tele_rascunho.png', (120, 4790, 2200, 5290), 1600),
 'eq_rascunho': ('tele_rascunho.png', (120, 1960, 2760, 4400)),
 'eq_territorio': ('painel_territorio.png', (160, 560, 2720, 2160)),
 'eq_painel': ('painel.png', (160, 600, 2720, 2600)),
 'eq_auditoria': ('acomp2.png', (1700, 540, 2700, 820)),
}
for n, spec in crops.items():
    f, box = spec[0], spec[1]
    im = Image.open(f'{src}/{f}').convert('RGB')
    if box: im = im.crop(box)
    mw = spec[2] if len(spec) > 2 else (1170 if n.startswith('cel') else 2000)
    if im.size[0] > mw: im = im.resize((mw, int(im.size[1] * mw / im.size[0])), Image.LANCZOS)
    im.save(f'{out}/{n}.jpg', quality=90); print(n, im.size)
