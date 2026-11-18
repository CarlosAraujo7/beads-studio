"""Conferência conta por conta dos moldes lidos de grade deformada (remessa 38): desenha o molde (a cor do KIT de cada conta) nas MESMAS posições da imagem ao lado do recorte da imagem.
   BEADPAL=120 python tools/r38_check.py bb|mg [x0,y0,x1,y1 ...]     -> tools/out/r38_chk_<bb|mg>_N.png (sem caixa: a figura inteira)"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('BEADPAL', '120')
import numpy as np, cv2
import r38_exfinal as X
from r38_exfinal import r5, OUT


def hexof(letter):
    for c in r5._A_COL:
        if c['letter'] == letter: return c['hex']
    return '#ff00ff'


def positions(which):
    """(imagem BGR, {(c, r): (x, y)} do molde cortado, origem (c0, r0), raio da conta em px)"""
    if which == 'bb':
        import r38_lattice as LT
        BB = X.BB; lat = BB['lat']; c0, r0 = BB['origin']
        return cv2.cvtColor(BB['img'], cv2.COLOR_RGB2BGR), (lambda c, r: tuple(float(v[0]) for v in LT.predict(lat, c, r))), (c0, r0), 10.0
    MG = X.MGC; c0, r0 = MG['origin']; cells = MG['cells']
    return cv2.cvtColor(MG['img'], cv2.COLOR_RGB2BGR), (lambda c, r: (cells[(c, r)]['x'], cells[(c, r)]['y'])), (c0, r0), 7.0


def run(which):
    cfg = X.build()
    idx = 2 if which == 'bb' else 4
    one, sheet = X.run(cfg, {idx})
    return one[0][2]


if __name__ == '__main__':
    which = sys.argv[1] if len(sys.argv) > 1 else 'bb'
    rows = run(which)
    img, pos, (c0, r0), rad = positions(which)
    H, W = img.shape[:2]
    out = np.full((H, W, 3), 255, np.uint8)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == '.': continue
            c, r = x + c0, y + r0
            px, py = pos(c, r)
            hx = hexof(ch).lstrip('#'); rgb = tuple(int(hx[i:i + 2], 16) for i in (4, 2, 0))
            cv2.circle(out, (int(round(px)), int(round(py))), int(rad), rgb, -1)
            cv2.circle(out, (int(round(px)), int(round(py))), int(rad), (120, 120, 120), 1)
    boxes = [tuple(int(v) for v in a.split(',')) for a in sys.argv[2:]] or ([(55, 55, 1190, 1190)] if which == 'bb' else [(20, 100, 725, 850)])
    for i, (x0, y0, x1, y1) in enumerate(boxes):
        a_ = img[y0:y1, x0:x1]; b_ = out[y0:y1, x0:x1]
        s = 1.0 if (x1 - x0) > 900 else min(2.0, 750.0 / max(1, (x1 - x0)))
        if which == 'bb' and (x1 - x0) > 900: s = 0.7
        a_ = cv2.resize(a_, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC); b_ = cv2.resize(b_, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_NEAREST)
        cv2.imwrite(os.path.join(OUT, f'r38_chk_{which}_{i}.png'), np.concatenate([a_, b_], 1))
    print('ok', len(rows[0]), len(rows))
