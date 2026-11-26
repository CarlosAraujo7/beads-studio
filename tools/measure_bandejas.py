"""Confere as bandejas NOVAS que o dono comprou (fotos em paleta 120/, enviadas em 2026-11-26: "comprei novas bandejas de cores, veja em anexo quais cores ainda não tem no sistema e adicione").
São 4 bandejas de 4 colunas x 6 linhas, cada uma fotografada duas vezes: COM os adesivos hexagonais (foto-bandeja-XXX-rotulos.jpg: é onde se leem os códigos) e ABERTA, sem adesivo por cima das contas
(foto-bandeja-XXX-aberta.jpg: é onde se mede a cor, mesmo método de measure_beads2.py / measure_translucidas.py, CLAUDE.md §7.38):
  * D05 (D05 E09 E15 E11 / E10 E06 F14 E14 / F04 F12 F09 F01 / F06 F03 F02 A14 / G17 F11 G14 M06 / H06 M12 M09 M05)
  * B12 (B12 C11 C10 C02 / D03 C07 C06 C13 / D15 D21 D18 D19 / E07 D13 E03 E08 / F08 F13 A10 A13 / G08 G13 G09 A11)
  * B17 (B17 B14 B18 A03 / B07 B19 B10 B20 / C16 D02 D11 D16 / D14 D20 D12 D08 / E13 E05 E12 E01 / F07 F10 G03 G02)
  * H01 (a bandeja de 24 do kit antigo, que já estava na paleta: H01 B08 B05 B03 / H02 C08 C05 C03 / H03 D07 D06 D09 / H04 F05 E04 E02 / H05 G07 G05 G01 / H07 A07 A06 A04)
Serve para (1) conferir que o código que está lido em cada compartimento bate com a cor que a paleta já tem para esse código (ΔE2000 entre a medida de agora e o `hex_foto` do palette.json: se um código
estivesse trocado, ou fosse uma cor nova, a diferença apareceria) e (2) medir cores que ainda não estejam na paleta.
uso:  python tools/measure_bandejas.py [--check]     (--check grava tools/out/bandejas_check_<bandeja>.png com os círculos de amostragem sobre a foto: confira SEMPRE)"""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
import palette_tone as PT

TRAYS = {
    'D05': dict(file='foto-bandeja-D05-aberta.jpg',
                codes='D05 E09 E15 E11  E10 E06 F14 E14  F04 F12 F09 F01  F06 F03 F02 A14  G17 F11 G14 M06  H06 M12 M09 M05'.split(),
                anchors=[(140, 350), (695, 345), (140, 1262), (690, 1240)]),
    'B12': dict(file='foto-bandeja-B12-aberta.jpg',
                codes='B12 C11 C10 C02  D03 C07 C06 C13  D15 D21 D18 D19  E07 D13 E03 E08  F08 F13 A10 A13  G08 G13 G09 A11'.split(),
                anchors=[(200, 325), (710, 330), (205, 1190), (710, 1195)]),
    'B17': dict(file='foto-bandeja-B17-aberta.jpg',
                codes='B17 B14 B18 A03  B07 B19 B10 B20  C16 D02 D11 D16  D14 D20 D12 D08  E13 E05 E12 E01  F07 F10 G03 G02'.split(),
                anchors=[(195, 220), (712, 215), (195, 1105), (710, 1095)]),
    'H01': dict(file='foto-bandeja-H01-aberta.jpg',
                codes='H01 B08 B05 B03  H02 C08 C05 C03  H03 D07 D06 D09  H04 F05 E04 E02  H05 G07 G05 G01  H07 A07 A06 A04'.split(),
                anchors=[(180, 290), (668, 295), (180, 1115), (665, 1100)]),
}
COLS, ROWS, DISK = 4, 6, 42
LO, HI = 50, 85


def norm(code):
    """D05 -> D5 (a paleta guarda o código sem o zero à esquerda)"""
    return code[0] + str(int(code[1:]))


def centers(anchors):
    tl, tr, bl, br = [np.array(q, float) for q in anchors]
    return [(1 - c / (COLS - 1.0)) * (1 - r / (ROWS - 1.0)) * tl + (c / (COLS - 1.0)) * (1 - r / (ROWS - 1.0)) * tr + (1 - c / (COLS - 1.0)) * (r / (ROWS - 1.0)) * bl + (c / (COLS - 1.0)) * (r / (ROWS - 1.0)) * br
            for r in range(ROWS) for c in range(COLS)]


def bead_color(rgb, c, rad=DISK, lo=LO, hi=HI):
    h, w, _ = rgb.shape
    x0, y0 = max(0, int(c[0] - rad)), max(0, int(c[1] - rad)); x1, y1 = min(w, int(c[0] + rad) + 1), min(h, int(c[1] + rad) + 1)
    sub = rgb[y0:y1, x0:x1].reshape(-1, 3).astype(np.float32)
    yy, xx = np.mgrid[y0:y1, x0:x1]; d2 = ((xx - c[0]) ** 2 + (yy - c[1]) ** 2).reshape(-1)
    sub = sub[d2 <= rad * rad]
    lum = sub @ np.array([0.299, 0.587, 0.114], np.float32)
    keep = (lum >= np.percentile(lum, lo)) & (lum <= np.percentile(lum, hi))
    return np.median(sub[keep], axis=0)


def hexs(c): return '#%02X%02X%02X' % tuple(int(round(v)) for v in c)


def de2000(a, b):
    import r5
    return float(r5._de2000(PT.rgb2lab(a), PT.rgb2lab(b)[None, :])[0])


def measure(key):
    p = TRAYS[key]; rgb = np.array(Image.open(os.path.join(ROOT, 'paleta 120', p['file'])).convert('RGB'))
    return [(code, bead_color(rgb, c), c) for code, c in zip(p['codes'], centers(p['anchors']))], rgb


def check_image(key, res, rgb):
    im = Image.fromarray(rgb); d = ImageDraw.Draw(im)
    for code, col, c in res:
        d.ellipse([c[0] - DISK, c[1] - DISK, c[0] + DISK, c[1] + DISK], outline=(255, 255, 255), width=2)
        d.rectangle([c[0] - 20, c[1] - 9, c[0] + 20, c[1] + 9], fill=tuple(int(v) for v in col)); d.text((c[0] - 14, c[1] - 6), code, fill=(255, 255, 255))
    im.save(os.path.join(OUT, 'bandejas_check_%s.png' % key))


if __name__ == '__main__':
    pal = {c['code']: c for c in json.load(open(os.path.join(HERE, 'data', 'palette.json'), encoding='utf-8'))['colors']}
    out = {}
    for key in TRAYS:
        res, rgb = measure(key)
        if '--check' in sys.argv: check_image(key, res, rgb)
        print('bandeja', key)
        for code, col, c in res:
            p = pal.get(norm(code))
            if p is None:
                print('  %-4s %s   NÃO ESTÁ NA PALETA' % (code, hexs(col))); out[code] = None; continue
            ref = p.get('hex_foto') or p['hex']
            d = de2000(col, PT.hex2rgb(ref)); out[code] = round(d, 1)
            print('  %-4s medida %s  paleta(hex_foto) %s  ΔE %5.1f %s%s' % (code, hexs(col), ref, d, '  <-- confira' if d > 9 else '', '  [apelido de %s]' % p['alias'] if p.get('alias') else ''))
    ds = [v for v in out.values() if v is not None]
    print('ΔE médio %.1f, mediana %.1f, máximo %.1f (%d cores)' % (np.mean(ds), np.median(ds), np.max(ds), len(ds)))
