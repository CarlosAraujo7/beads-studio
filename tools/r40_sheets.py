"""Remessa 40: as folhas de personagens (idx 0 a 3) lidas inteiras (K[idx] do r40_table) e separadas em figuras (peças ligadas, com folga de 1 célula), na ordem de leitura (fileiras de cima para baixo, da esquerda para a direita).
  python tools/r40_sheets.py IDX      -> tools/out/r40_folha_IDX.png (as figuras numeradas) e a lista de caixas
  figures(idx) -> [rows, ...] (linhas de letras de cada figura, aparadas)"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.argv_save = list(sys.argv); sys.argv = sys.argv[:1]
import r40_exfinal as X
sys.argv = sys.argv_save
import numpy as np

_CACHE = {}


def sheet_rows(idx):
    if idx not in _CACHE:
        X.LAST.clear(); X.CUR[0] = f'folha {idx}'
        _CACHE[idx] = X.A40(idx, **X.K[idx])() if False else None
    return _CACHE[idx]


def figure_comps(rows, dil=1, min_cells=12, row_gap=8):
    """as figuras de uma folha (peças ligadas, com folga de `dil` células), na ordem de leitura: lista de (caixa (l0, l1, c0, c1), máscara H x W só das células da figura). As figuras são agrupadas em fileiras pelo centro vertical
    (vão maior que `row_gap` linhas = outra fileira). A caixa de uma figura pode invadir a da vizinha: o recorte usa SÓ as células da máscara dela."""
    import scipy.ndimage as ndi
    m = np.array([[c != '.' for c in r] for r in rows])
    lab, n = ndi.label(ndi.binary_dilation(m, structure=np.ones((3, 3)), iterations=dil), structure=np.ones((3, 3)))
    comps = []
    for i in range(1, n + 1):
        mk = (lab == i) & m
        ys, xs = np.nonzero(mk)
        if len(ys) >= min_cells: comps.append(((int(ys.min()), int(ys.max()), int(xs.min()), int(xs.max())), mk))
    comps.sort(key=lambda t: (t[0][0] + t[0][1]) / 2)
    rowsg = []
    for b, mk in comps:
        cy = (b[0] + b[1]) / 2
        if rowsg and cy - np.mean([(q[0][0] + q[0][1]) / 2 for q in rowsg[-1]]) <= row_gap: rowsg[-1].append((b, mk))
        else: rowsg.append([(b, mk)])
    out = []
    for g in rowsg: out += sorted(g, key=lambda t: t[0][2])
    return out


def figure_boxes(rows, dil=1, min_cells=12, row_gap=8):
    return [b for b, mk in figure_comps(rows, dil, min_cells, row_gap)]


def read_sheet(idx):
    k = dict(X.K[idx])
    g = k.pop('grid'); g = g() if callable(g) else g
    k.pop('nodefault', None); k.pop('fn', None)
    X.LAST.clear(); X.CUR[0] = f'folha {idx}'
    import r38_exfinal as X38
    with X38.near_chart_ctx():
        raw = X.chart40(idx, g, None, **k)
    return raw


def figures(idx):
    """[linhas de cada figura (só as células dela, o resto '.')], [caixas]"""
    if idx not in _CACHE: _CACHE[idx] = read_sheet(idx)
    rows = _CACHE[idx]
    figs = []; boxes = []
    for b, mk in figure_comps(rows):
        figs.append([''.join(rows[y][x] if mk[y, x] else '.' for x in range(b[2], b[3] + 1)) for y in range(b[0], b[1] + 1)]); boxes.append(b)
    return figs, boxes


if __name__ == '__main__':
    idx = int(sys.argv[1])
    HH = int(sys.argv[sys.argv.index('--H') + 1]) if '--H' in sys.argv else 170
    WW = int(sys.argv[sys.argv.index('--W') + 1]) if '--W' in sys.argv else 1900
    figs, boxes = figures(idx)
    print(idx, len(figs), 'figuras')
    for i, (f, b) in enumerate(zip(figs, boxes)): print(i, '%dx%d' % (len(f[0]), len(f)), sum(c != '.' for r in f for c in r), 'contas  caixa', b)
    import r6 as R6
    import r28_exfinal as X28
    R = X28.R
    items = [(f'{i}', None, f) for i, f in enumerate(figs)]
    per = int(sys.argv[sys.argv.index('--per') + 1]) if '--per' in sys.argv else len(items)
    for k in range(0, len(items), per):
        R.pairsheet(items[k:k + per], os.path.join(X.OUT, f'r40_folha_{idx}' + (f'_{k // per}' if per < len(items) else '') + '.png'), H=HH, W=WW)
