"""Mede a cor das 24 contas TRANSLÚCIDAS da bandeja nova (fotos em paleta 120/, enviadas pelo dono em 2026-11-17: "comprei duas bandejas de cores, uma é nova e a outra já temos").
A bandeja é de 4 colunas x 6 linhas (as do kit de 120 eram 6 x 4), com os códigos impressos em adesivos hexagonais: D10 R9 Y5 P10 / R13 R2 Y1 R11 / Q5 R1 R3 Y2 / B9 R10 R4 Y3 / C12 R6 R5 Q2 / D4 R7 R8 Y4.
Fotos (a bandeja antiga, que já está na paleta, aparece em duas delas e serve para CALIBRAR a foto nova contra as fotos de 2026-11-02, §7.38):
  * sem         = foto-translucidas-sem-rotulo.jpg   a bandeja nova SEM os adesivos, de frente (janela circular no meio de cada compartimento)
  * rot         = foto-translucidas-rotulos.jpg      a bandeja nova COM os adesivos por cima do centro (anel em volta do adesivo); o fim da foto traz 8 compartimentos da bandeja antiga
  * rot_antiga  = (mesma foto) H1 B8 B5 B3 / H2 C8 C5 C3 da bandeja antiga, na mesma luz da bandeja nova
  * antiga      = foto-kit-24-antigo-rotulado.jpg    a bandeja antiga inteira (24 cores, com adesivos), tirada na mesma sessão
Mesmo método de measure_beads2.py (CLAUDE.md §7.38): mediana da faixa de luminância LO..HI percentis da janela (o piso é furo e sombra entre as contas, o topo é brilho do plástico).
uso:  python tools/measure_translucidas.py [--check] [--out]     (--check grava tools/out/transl_check_<foto>.png com os círculos; --out grava tools/data/beads_translucidas.json)
É estimativa de FOTO de celular, e de conta TRANSLÚCIDA (a cor muda com a luz que passa por trás e com a pilha de contas)."""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)

CODES = 'D10 R9 Y5 P10  R13 R2 Y1 R11  Q5 R1 R3 Y2  B9 R10 R4 Y3  C12 R6 R5 Q2  D4 R7 R8 Y4'.split()
OLD = 'H1 B8 B5 B3  H2 C8 C5 C3  H3 D7 D6 D9  H4 F5 E4 E2  H5 G7 G5 G1  H7 A7 A6 A4'.split()
# centros dos compartimentos dos cantos (TL, TR, BL, BR) NA FOTO (899x1599), lidos nas fotos com régua; o resto vem por interpolação bilinear (a bandeja tem uns 3° de giro e pouca perspectiva)
PHOTOS = {
    'sem': dict(file='foto-translucidas-sem-rotulo.jpg', cols=4, rows=6, codes=CODES, anchors=[(145, 196), (695, 228), (148, 1117), (696, 1100)], disk=62, ring=None),
    'rot': dict(file='foto-translucidas-rotulos.jpg', cols=4, rows=6, codes=CODES, anchors=[(150, 252), (685, 278), (150, 1120), (672, 1119)], disk=None, ring=(44, 70)),
    'rot_antiga': dict(file='foto-translucidas-rotulos.jpg', cols=4, rows=2, codes=OLD[:8], anchors=[(145, 1305), (667, 1302), (145, 1470), (667, 1465)], disk=None, ring=(44, 70)),
    'antiga': dict(file='foto-kit-24-antigo-rotulado.jpg', cols=4, rows=6, codes=OLD, anchors=[(195, 312), (743, 322), (187, 1222), (730, 1210)], disk=None, ring=(44, 70)),
}
LO, HI = 50, 85


def centers(p):
    tl, tr, bl, br = [np.array(q, float) for q in p['anchors']]; C, R = p['cols'], p['rows']
    return [(1 - c / (C - 1.0)) * (1 - r / (R - 1.0)) * tl + (c / (C - 1.0)) * (1 - r / (R - 1.0)) * tr + (1 - c / (C - 1.0)) * (r / (R - 1.0)) * bl + (c / (C - 1.0)) * (r / (R - 1.0)) * br
            for r in range(R) for c in range(C)]


def sample(rgb, c, disk=None, ring=None):
    """pixels da janela: círculo de raio `disk` ou anel (r_in, r_out)"""
    h, w, _ = rgb.shape; rad = disk if disk else ring[1]
    x0, y0 = max(0, int(c[0] - rad)), max(0, int(c[1] - rad)); x1, y1 = min(w, int(c[0] + rad) + 1), min(h, int(c[1] + rad) + 1)
    sub = rgb[y0:y1, x0:x1].reshape(-1, 3).astype(np.float32)
    yy, xx = np.mgrid[y0:y1, x0:x1]; d2 = ((xx - c[0]) ** 2 + (yy - c[1]) ** 2).reshape(-1)
    inside = d2 <= rad * rad
    if ring: inside &= d2 >= ring[0] ** 2
    return sub[inside]


def bead_color(sub, lo=LO, hi=HI):
    lum = sub @ np.array([0.299, 0.587, 0.114], np.float32)
    keep = (lum >= np.percentile(lum, lo)) & (lum <= np.percentile(lum, hi))
    return np.median(sub[keep], axis=0)


def load(key):
    return np.array(Image.open(os.path.join(ROOT, 'paleta 120', PHOTOS[key]['file'])).convert('RGB'))


def measure(key, lo=LO, hi=HI):
    p = PHOTOS[key]; rgb = load(key)
    return [(code, bead_color(sample(rgb, c, p['disk'], p['ring']), lo, hi), c) for code, c in zip(p['codes'], centers(p))], rgb


def check_image(key, res, rgb):
    p = PHOTOS[key]; im = Image.fromarray(rgb); d = ImageDraw.Draw(im)
    for code, col, c in res:
        for r in ([p['disk']] if p['disk'] else list(p['ring'])):
            d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], outline=(255, 255, 255), width=2)
        d.rectangle([c[0] - 18, c[1] - 9, c[0] + 18, c[1] + 9], fill=tuple(int(v) for v in col)); d.text((c[0] - 12, c[1] - 6), code, fill=(255, 255, 255))
    im.save(os.path.join(OUT, 'transl_check_%s.png' % key))


def hexs(c): return '#%02X%02X%02X' % tuple(int(round(v)) for v in c)


if __name__ == '__main__':
    allres = {}
    for key in PHOTOS:
        res, rgb = measure(key)
        if '--check' in sys.argv: check_image(key, res, rgb)
        allres[key] = {code: [int(round(v)) for v in col] for code, col, c in res}
    for key in ('sem', 'rot'):
        print(key); [print('  %-4s %s' % (code, hexs(allres[key][code]))) for code in CODES]
    if '--out' in sys.argv:
        json.dump({'ordem': CODES, 'fotos': {k: PHOTOS[k]['file'] for k in PHOTOS}, 'rgb': allres}, open(os.path.join(HERE, 'data', 'beads_translucidas.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('gravado tools/data/beads_translucidas.json')
