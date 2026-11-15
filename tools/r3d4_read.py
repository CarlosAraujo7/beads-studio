"""Remessa 3D 4 (2026-11-14): 10 gráficos Mard(1752) da MEI DIY = REDES de CAIXAS ABERTAS de encaixe (personagens Sanrio em contas): a mesma rede de 5 painéis em todos
(frente 26x15, trás 26x15, lateral esquerda 20x15, lateral direita 20x15 e fundo 26x20; a caixa fica sem tampa). Cada gráfico tem 70 colunas, o código escrito em cada conta e a legenda de contagens (soma 1752
em todos). Este módulo lê cada gráfico (r35_graf.cap_graph SEM OCR: o código tem 6 px; vale a cor das fichas da legenda, a tinta e as contagens impressas) e recorta os 5 painéis.
   python tools/r3d4_read.py [idx ...]    -> lê e grava tools/data/r3d4_raw.json (linhas de letras de cada painel)"""
import os, sys, glob, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('BEADPAL', '120')
import numpy as np
import r6
r6.FILES[:] = sorted(glob.glob(os.path.join(os.path.dirname(HERE), 'remessas', 'remessa 3D 4', '*.*')))
import r35_graf as GF
import r36_graf as G36

W = 70
# grade de cada gráfico (px, py, ox: da mediana das bordas ao longo das linhas finas da grade; oy = a 1ª fileira = o topo do painel de trás menos 1 fileira) e onde estão os painéis (índices de fileira, 0 = a 1ª)
GR = {  # idx: (px, py, ox, oy, fileira do meio, fileira do fundo)
    0: (15.014, 15.044, 13.2, 56.9, 17, 34), 1: (14.988, 15.02, 13.4, 56.9, 17, 33), 2: (14.982, 15.012, 14.4, 59.9, 19, 36), 3: (14.978, 15.024, 14.6, 59.9, 19, 36),
    4: (15.010, 15.022, 12.8, 58.9, 19, 36), 5: (14.988, 14.968, 13.4, 56.9, 17, 33), 6: (15.014, 15.030, 13.2, 57.9, 17, 34), 7: (14.988, 15.028, 13.4, 56.9, 17, 33),
    8: (14.988, 15.020, 13.4, 57.9, 17, 33), 9: (14.978, 15.008, 14.6, 58.9, 19, 36)}
# legenda: (código:contagem ...) e fichas: (linha de fichas y, [códigos na ordem]) em fileiras de 8 (a ficha i da fileira começa em 17,3 + 131,3 i; o código fica à esquerda e a contagem no meio: a parte livre é o final da ficha)
LEG = {
    0: ('A16:20 C6:11 C13:169 C24:608 E8:57 E18:10 H2:877', [(913.3, 'A16 C6 C13 C24 E8 E18 H2'.split())]),
    1: ('A3:3 B20:7 C3:12 C4:24 E2:774 E8:33 E12:489 E17:139 F22:10 G14:13 H2:248', [(896.7, 'A3 B20 C3 C4 E2 E8 E12 E17'.split()), (924.7, 'F22 G14 H2'.split())]),
    2: ('A2:326 A15:5 A16:10 B3:24 B10:16 B13:696 B14:64 B16:48 F22:18 G14:447 H2:98', [(945.7, 'A2 A15 A16 B3 B10 B13 B14 B16'.split()), (974.3, 'F22 G14 H2'.split())]),
    3: ('H2:1150 H5:602', [(945.7, 'H2 H5'.split())]),
    4: ('C4:462 C5:20 C13:864 C17:213 E15:22 F14:27 F22:32 H2:104 H7:8', [(945.7, 'C4 C5 C13 C17 E15 F14 F22 H2'.split()), (974.3, ['H7'])]),
    5: ('A3:3 B20:7 C14:11 E2:66 E12:35 E17:860 E18:460 E19:22 F22:10 G14:12 H2:266', [(896.7, 'A3 B20 C14 E2 E12 E17 E18 E19'.split()), (924.7, 'F22 G14 H2'.split())]),
    6: ('D19:60 D26:166 E2:1 E12:51 H2:161 H4:730 H5:134 H7:434 M11:15', [(913.3, 'D19 D26 E2 E12 H2 H4 H5 H7'.split()), (941.3, ['M11'])]),
    7: ('A22:935 E21:9 F6:229 G6:4 G8:566 G20:9', [(896.7, 'A22 E21 F6 G6 G8 G20'.split())]),
    8: ('A4:2 A16:4 E3:66 E4:8 E8:76 E18:449 F22:68 G14:22 H2:1057', [(896.7, 'A4 A16 E3 E4 E8 E18 F22 G14'.split()), (924.7, ['H2'])]),
    9: ('A10:12 A13:5 A16:1066 B13:16 C3:10 C4:475 C5:20 C13:8 D8:24 D23:12 D26:26 E2:4 E4:8 E8:9 E12:6 E17:10 E18:12 F22:29',
        [(945.3, 'A10 A13 A16 B13 C3 C4 C5 C13'.split()), (974.0, 'D8 D23 D26 E2 E4 E8 E12 E17'.split()), (1003.3, 'E18 F22'.split())]),
}
# painéis em células (linha0, linha1, coluna0, coluna1; 1 = exclusivo) em função da fileira do meio (m) e do fundo (b)
BACK_X0 = {1: 21, 5: 21}          # nas fotos 1 e 5 o painel de trás está uma coluna mais à esquerda na rede (cols 21 a 46)


def PANELS(m, b, idx=None):
    bx = BACK_X0.get(idx, 22)
    return {'trás': (1, 16, bx, bx + 26), 'esquerda': (m, m + 15, 1, 21), 'frente': (m, m + 15, 22, 48), 'direita': (m, m + 15, 49, 69), 'fundo': (b, b + 20, 22, 48)}


def chips_for(idx):
    spec = []
    for y, codes in LEG[idx][1]:
        for k, c in enumerate(codes):
            if c.startswith('H2'): continue          # a conta branca não tem ficha colorida na legenda
            spec.append((c, 17.3 + 131.3 * k + 100, y))
    ch = G36.patch_chips(idx, spec, dx=(-10, 10), dy=(-4, 4))
    for c in [c for _, cs in LEG[idx][1] for c in cs if c == 'H2']: ch[c] = (255, 255, 255)
    return ch


def read(idx, verbose=True):
    px, py, ox, oy, m, b = GR[idx]
    H = b + 20 + 1
    grid = dict(px=px, py=py, ox=ox, oy=oy, W=W, H=H)
    legend = LEG[idx][0]
    spec = dict(mode='two', thr=160)
    dbg = {}
    with G36.ink_mode(spec):
        rows = GF.cap_graph(idx, grid, legend, name=f'3D4 foto {idx}', chips=chips_for(idx), ocr=False, chips_first=True, force={'H1': 'D8'}, verbose=verbose, dbg=dbg)
    return grid, rows, dbg


W3, H3, D3 = 26, 15, 20          # a caixa: frente/trás 26x15, laterais 20x15, fundo 26x20
FACE = {'trás': 'back', 'frente': 'front', 'esquerda': 'left', 'direita': 'right', 'fundo': 'bottom'}


def cell_of(face, cx, cy, W=W3, H=H3, D=D3):
    """a célula (x, y, z) do espaço onde a conta (cx, cy) de um painel cai (o mesmo mapeamento do app e do boxsolve)"""
    return {'front': (cx, cy, D - 1), 'back': (W - 1 - cx, cy, 0), 'left': (0, cy, cx), 'right': (W - 1, cy, D - 1 - cx), 'top': (cx, 0, cy), 'bottom': (cx, H - 1, D - 1 - cy)}[face]


def repair_cover(idx, rows, grid, dbg, verbose=True):
    """a CAIXA ABERTA tem exatamente 1752 contas e cada posição da casca é coberta UMA vez só: o miolo de cada painel é todo de contas (nenhum furo) e, nas arestas, onde um painel tem dente o vizinho
    tem vão. Com isso um erro de leitura (conta onde não há, vão onde há) aparece como posição coberta duas vezes ou nenhuma; aqui ele é corrigido pela EVIDÊNCIA da própria imagem (a conta tem o
    código escrito; o vão não): entre os painéis que disputam a posição, fica a célula com mais tinta; posição sem nenhuma conta ganha uma na célula mais escrita. A letra de uma conta nova é a
    do código mais parecido com a cor da célula."""
    from PIL import Image
    import illus
    im = np.array(Image.open(r6.FILES[idx]).convert('RGB')).astype(np.uint8)
    pans = PANELS(GR[idx][4], GR[idx][5], idx)
    cand = {}          # posição da casca -> [(painel, cx, cy, linha, coluna)]
    for n, (y0, y1, x0, x1) in pans.items():
        for cy in range(y1 - y0):
            for cx in range(x1 - x0):
                cand.setdefault(cell_of(FACE[n], cx, cy), []).append((n, cx, cy, y0 + cy, x0 + cx))
    grid_rows = [list(r) for r in rows]
    arr = r6.load_cells(idx, px=grid, mode=True); lab = illus._lab(arr.astype(np.float32))
    import r5
    model = dbg['model']; letters = dbg['letters']
    codes = [c for c in letters if c in model]
    def letter_for(r, c):
        d = [(float(np.linalg.norm(lab[r, c] - model[k])), k) for k in codes]
        return letters[min(d)[1]]
    changes = []
    for pos, L in cand.items():
        have = [t for t in L if grid_rows[t[3]][t[4]] != '.']
        if len(have) == 1: continue
        ev = [(GF._ink(im, grid, t[3], t[4], None, 70.0), t) for t in L]
        keep = max(ev, key=lambda e: e[0])[1]
        for t in L:
            now = grid_rows[t[3]][t[4]] != '.'
            if t is keep and not now:
                grid_rows[t[3]][t[4]] = letter_for(t[3], t[4]); changes.append(('+', t[0], t[1], t[2], grid_rows[t[3]][t[4]]))
            elif t is not keep and now:
                grid_rows[t[3]][t[4]] = '.'; changes.append(('-', t[0], t[1], t[2]))
    if verbose: print(f'  foto {idx}: reparo pela cobertura exata: {len(changes)} alterações', changes if changes else '')
    return [''.join(r) for r in grid_rows], changes


if __name__ == '__main__':
    sel = [int(a) for a in sys.argv[1:]] or list(range(10))
    out = {}
    pth = os.path.join(HERE, 'data', 'r3d4_raw.json')
    if os.path.exists(pth): out = json.load(open(pth, encoding='utf-8'))
    for idx in sel:
        grid, rows, dbg = read(idx)
        rows, _ch = repair_cover(idx, rows, grid, dbg)
        pan = {}
        tot = 0
        for n, (y0, y1, x0, x1) in PANELS(GR[idx][4], GR[idx][5], idx).items():
            sub = [r[x0:x1] for r in rows[y0:y1]]
            pan[n] = sub; tot += sum(c != '.' for r in sub for c in r)
        allb = sum(c != '.' for r in rows for c in r)
        print(f'  foto {idx}: contas nos 5 painéis {tot} (no gráfico inteiro {allb}); painéis', {n: (len(p[0]), len(p)) for n, p in pan.items()})
        out[str(idx)] = pan
    json.dump(out, open(pth, 'w', encoding='utf-8'), ensure_ascii=False)
    print('gravado', pth)
