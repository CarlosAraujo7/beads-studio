"""Remessa 40: acha, em cada imagem, as peças pequenas e soltas da máscara (restos de marca d'água) e as células da máscara que têm a cor do ANEL igual à do fundo.
  python tools/r40_isol.py [idx ...]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('BEADPAL', '120')
sys.stdout.reconfigure(encoding='utf-8')
a = sys.argv[1:]; sys.argv = sys.argv[:1]
import numpy as np
import scipy.ndimage as ndi
import r40_exfinal as X
ids = [int(v) for v in a] or [i for i in range(73) if i not in (0, 1, 2, 3, 67)]
cfg = X.build(set(ids))
for idx in ids:
    for c in [c for c in cfg if c[2] == idx and c[4] == 'graf']:
        X.LAST.clear(); rows = c[3]()
        M = X.LAST.get('M_mask')
        if M is None: continue
        lab, n = ndi.label(M, structure=np.ones((3, 3)))
        sizes = ndi.sum(M, lab, range(1, n + 1))
        big = max(sizes) if len(sizes) else 0
        small = [(int(s_), [(int(y), int(x)) for y, x in zip(*np.nonzero(lab == j))]) for j, s_ in enumerate(sizes, 1) if s_ < 12 and big >= 100]
        if small: print('%2d  %-30s peças pequenas soltas: %s' % (idx, c[0][:30], '; '.join('%d cél. em %s' % (s_, cells[:6]) for s_, cells in small)))
print('fim')
