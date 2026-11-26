"""Remessa 40, folhas de personagens (0 a 3): as contas cuja cor do kit aparece em até 2 contas da folha inteira (ruído de JPEG ou detalhe de verdade): cor da célula, vizinhas e a distância (ΔE76 em Lab) à vizinha mais parecida.
  python tools/r40_rare.py IDX [max_count]"""
import os, sys, collections, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('BEADPAL', '120')
sys.stdout.reconfigure(encoding='utf-8')
a = sys.argv[1:]; sys.argv = sys.argv[:1]
import numpy as np, cv2
import r40_sheets as S
import r40_exfinal as X
import r37_graf as G37
from r40_exfinal import r5
name = {c['letter']: c['code'] for c in r5._A_COL}
idx = int(a[0]); mx = int(a[1]) if len(a) > 1 else 2
k = dict(X.K[idx]); g = k['grid']; g = g() if callable(g) else g
rows = S.read_sheet(idx)
M = X.LAST['M_mask'].copy()
ys, xs = np.nonzero(M); oy, ox = int(ys.min()), int(xs.min())
rg = np.clip(X.LAST['arr'], 0, 255).astype(np.uint8)          # a cor dominante da célula (a que o conversor usa)
lab = cv2.cvtColor(rg.reshape(-1, 1, 3), cv2.COLOR_RGB2LAB).reshape(rg.shape).astype(float)
cnt = collections.Counter(ch for r in rows for ch in r if ch != '.')
H, W = len(rows), len(rows[0])
res = []
for y in range(H):
    for x in range(W):
        ch = rows[y][x]
        if ch == '.' or cnt[ch] > mx: continue
        gy, gx = y + oy, x + ox
        nbs = []
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < H and 0 <= xx < W and rows[yy][xx] != '.' and cnt[rows[yy][xx]] > mx:
                d = float(np.linalg.norm(lab[gy, gx] - lab[gy + dy, gx + dx])); nbs.append((d, rows[yy][xx], dy, dx))
        nbs.sort()
        res.append((gy, gx, name.get(ch, ch), tuple(int(v) for v in rg[gy, gx]), nbs[0] if nbs else None))
print('folha', idx, 'letras raras (≤ %d contas):' % mx, len(res))
for gy, gx, nm, col, nb in res:
    print('  (%3d,%3d) %-4s cor %-16s  vizinha mais parecida: %s' % (gy, gx, nm, col, ('%s a ΔE %.1f' % (name.get(nb[1], nb[1]), nb[0])) if nb else '-'))
