"""o pente de bordas do pixsize.py, importável (o pixsize.py roda main() ao importar)"""
import numpy as np


def comb(d, lo, hi):
    L = len(d); best = None
    for s in np.arange(lo, hi, 0.02):
        n = int(L / s)
        if n < 4: break
        for o in np.arange(0, s, 0.2):
            ks = np.arange(n)
            on = np.round(o + ks * s).astype(int); mid = np.round(o + (ks + 0.5) * s).astype(int)
            ok = (on < L) & (mid < L)
            sc = d[on[ok]].mean() - d[mid[ok]].mean()
            if best is None or sc > best[0]: best = (sc, s, o)
    return best
