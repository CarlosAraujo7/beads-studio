"""Remessa 40: lista, em cada imagem, as contas de cor RARA (a cor aparece em até 3 contas do molde inteiro) com os vizinhos delas: a marca d'água por cima de uma conta muda o tom e a conta cai numa cor a mais.
  python tools/r40_odd.py [idx ...]"""
import os, sys, collections, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('BEADPAL', '120')
sys.stdout.reconfigure(encoding='utf-8')
a = sys.argv[1:]; sys.argv = sys.argv[:1]
import numpy as np
import r40_exfinal as X
from r40_exfinal import r5
name = {c['letter']: c['code'] for c in r5._A_COL}
ids = [int(v) for v in a] or [i for i in range(73) if i not in (0, 1, 2, 3, 67)]
cfg = X.build(set(ids))
out = {}
for idx in ids:
    for c in [c for c in cfg if c[2] == idx and c[4] == 'graf']:
        X.LAST.clear(); rows = c[3]()
        M = X.LAST['M_mask']; ys, xs = np.nonzero(M); oy, ox = int(ys.min()), int(xs.min())
        cnt = collections.Counter(ch for r in rows for ch in r if ch != '.')
        H, W = len(rows), len(rows[0])
        odd = []
        for y in range(H):
            for x in range(W):
                ch = rows[y][x]
                if ch == '.' or cnt[ch] > 3: continue
                nb = [rows[yy][xx] for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)) if 0 <= yy < H and 0 <= xx < W and rows[yy][xx] != '.']
                same = [n for n in nb if n == ch]
                odd.append((y + oy, x + ox, name.get(ch, ch), cnt[ch], ''.join(sorted(set(name.get(n, n) + ' ' for n in nb)))))
        out[idx] = odd
        if odd: print('%2d  %s' % (idx, '; '.join('(%d,%d) %s×%d [%s]' % (r_, c_, k, n_, nb.strip()) for r_, c_, k, n_, nb in odd)))
json.dump({str(k): [list(t) for t in v] for k, v in out.items()}, open(os.path.join(HERE, 'out', 'r40_odd.json'), 'w'))
print('fim')
