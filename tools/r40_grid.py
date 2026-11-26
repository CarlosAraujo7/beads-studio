"""Remessa 40: a GRADE de cada gráfico (px, py, ox, oy, W, H do gráfico PROPRIAMENTE DITO: sem régua nem legenda) a partir das linhas (autogrid) + os números da régua lidos pelo OCR.
  1. py vem da régua vertical (números 1..H em coluna: regressão linear do centro de cada número contra o valor) e as células são quadradas (px = py); o autogrid fica preso a ±3% desse passo
     (sem régua: o autogrid livre);
  2. a fase: o autogrid dá as linhas da grade; a régua diz QUAL linha é a primeira célula do gráfico (voto do desvio inteiro entre a posição de cada número e o valor dele);
  3. W e H = maior número da régua de cima e da régua da esquerda (ou o tamanho impresso no cabeçalho).
  grid_for(idx) -> dict(px, py, ox, oy, W, H, score, how) ; python tools/r40_grid.py [idx ...] imprime a de cada imagem."""
import os, sys, re, json, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import autogrid as AGR
import r40_legend as LG


def numtokens(items):
    """fichas numéricas (valor, cx, cy, altura) de cada caixa do OCR; caixa com vários números ('10 11 12') ganha centros uniformes entre o 1º e o último"""
    out = []
    for t, x0, y0, x1, y1, s in items:
        parts = t.replace('|', ' ').split()
        if not parts or not all(p.isdigit() and 1 <= len(p) <= 3 for p in parts): continue
        n = len(parts); h = y1 - y0; cy = (y0 + y1) / 2
        if n == 1:
            out.append((int(parts[0]), (x0 + x1) / 2, cy, h)); continue
        chars = sum(len(p) for p in parts)
        cw = (x1 - x0) / (chars + 1.2 * (n - 1))          # largura de um dígito, supondo ~1,2 dígito de vão entre números
        c_first = x0 + cw * len(parts[0]) / 2; c_last = x1 - cw * len(parts[-1]) / 2
        for k, p in enumerate(parts):
            out.append((int(p), c_first + (c_last - c_first) * k / (n - 1), cy, h))
    return out


def vertical_rulers(toks, min_n=8):
    """colunas de números empilhados (régua vertical): [(cx, py, [(valor, cy)...])]"""
    cols = collections.defaultdict(list)
    for v, cx, cy, h in toks: cols[int(round(cx / 12.0))].append((v, cx, cy))
    out = []
    for k, lst in cols.items():
        if len(lst) < min_n: continue
        lst.sort(key=lambda t: t[2])
        vs = np.array([t[0] for t in lst], float); ys = np.array([t[2] for t in lst], float)
        # valores monotônicos (crescentes ou decrescentes) com a posição: tira os fora da reta por RANSAC simples
        best = None
        for i in range(len(lst)):
            for j in range(i + 1, min(len(lst), i + 6)):
                if vs[j] == vs[i]: continue
                a = (ys[j] - ys[i]) / (vs[j] - vs[i]); b = ys[i] - a * vs[i]
                inl = np.abs(ys - (a * vs + b)) < 4.0
                if best is None or inl.sum() > best[0]: best = (int(inl.sum()), a, b, inl)
        if best and best[0] >= min_n:
            inl = best[3]; A = np.polyfit(vs[inl], ys[inl], 1)
            out.append((float(np.mean([t[1] for t, m in zip(lst, inl) if m])), float(abs(A[0])), float(A[1]), [(int(v), float(y)) for v, y, m in zip(vs, ys, inl) if m], float(A[0])))
    return out


def horizontal_rulers(toks, min_n=6):
    rows = collections.defaultdict(list)
    for v, cx, cy, h in toks: rows[int(round(cy / 12.0))].append((v, cx, cy))
    out = []
    for k, lst in rows.items():
        if len(lst) < min_n: continue
        lst.sort(key=lambda t: t[1])
        vs = np.array([t[0] for t in lst], float); xs = np.array([t[1] for t in lst], float)
        best = None
        for i in range(len(lst)):
            for j in range(i + 1, min(len(lst), i + 6)):
                if vs[j] == vs[i]: continue
                a = (xs[j] - xs[i]) / (vs[j] - vs[i]); b = xs[i] - a * vs[i]
                inl = np.abs(xs - (a * vs + b)) < 5.0
                if best is None or inl.sum() > best[0]: best = (int(inl.sum()), a, b, inl)
        if best and best[0] >= min_n:
            inl = best[3]; A = np.polyfit(vs[inl], xs[inl], 1)
            out.append((float(np.mean([t[2] for t, m in zip(lst, inl) if m])), float(abs(A[0])), float(A[1]), [(int(v), float(x)) for v, x, m in zip(vs, xs, inl) if m], float(A[0])))
    return out


def grid_for(idx, verbose=False, py_hint=None):
    items = LG.ocr_boxes(idx)
    toks = numtokens(items)
    vr = vertical_rulers(toks); hr = horizontal_rulers(toks)
    pys = [r[1] for r in vr]; pxs = [r[1] for r in hr]
    est = None
    if pys: est = float(np.median(pys))
    elif pxs: est = float(np.median(pxs))
    if py_hint: est = py_hint
    path = LG.files()[idx]
    if est:
        g = AGR.autogrid(path, None, 0.97 * est, 1.03 * est)
        how = 'régua+autogrid'
    else:
        g = AGR.autogrid(path, None, 8, 60); how = 'autogrid livre'
    px, py, ox0, oy0 = g['px'], g['py'], g['ox'], g['oy']
    if abs(px / py - 1) > 0.02:
        P = float(px if g['score'][0] >= g['score'][1] else py)
        g = AGR.autogrid(path, None, 0.97 * P, 1.03 * P); px, py, ox0, oy0 = g['px'], g['py'], g['ox'], g['oy']; how += '+refeito'
    # quais linhas da grade são a 1ª coluna e a 1ª linha do gráfico: voto do desvio inteiro
    c_votes = collections.Counter(); r_votes = collections.Counter(); W = H = None
    for cy, step, b, pts, a in hr:
        rev = a < 0
        mx = max(v for v, x in pts)
        for v, x in pts:
            c = (x - ox0) / px - 0.5
            c_votes[(round(c - ((mx - v) if rev else (v - 1))), rev)] += 1
        W = max(W or 0, mx)
    for cx, step, b, pts, a in vr:
        rev = a < 0
        mx = max(v for v, y in pts)
        for v, y in pts:
            r = (y - oy0) / py - 0.5
            r_votes[(round(r - ((mx - v) if rev else (v - 1))), rev)] += 1
        H = max(H or 0, mx)
    c0 = r0 = None
    if c_votes: (c0, _), nvote = c_votes.most_common(1)[0]
    if r_votes: (r0, _), nvote2 = r_votes.most_common(1)[0]
    sz = LG.header_size(idx)
    ox1 = float(ox0 + (c0 or 0) * px); oy1 = float(oy0 + (r0 or 0) * py); how2 = ''
    # a FASE pelo texto: o centro de cada código escrito é o centro de uma célula; as linhas que o autogrid acha podem ser as linhas grossas de 5 em 5 (laranja) ou a régua e dar fase errada (planta 7: meia célula)
    try:
        lt = lattice_from_text(idx, None, lo=0.97 * px, hi=1.03 * px, step=0.01) if px > 15 else None
    except Exception:
        lt = None
    if lt is not None and min(lt['coh']) >= 0.85 and lt['n'] >= 100:
        for nm, o_old, p_old, o_txt in (('x', ox1, px, lt['ox']), ('y', oy1, py, lt['oy'])):
            pp = lt['px'] if nm == 'x' else lt['py']
            base = o_txt % pp
            o_new = base + round((o_old - base) / pp) * pp
            if abs(o_new - o_old) > 1.5:
                how2 += f' fase {nm} {o_old:.1f}->{o_new:.1f}'
                if nm == 'x': ox1 = float(o_new)
                else: oy1 = float(o_new)
    res = dict(px=float(px), py=float(py), ox=ox1, oy=oy1, W=W, H=H, score=[round(float(s), 1) for s in g['score']], how=how + how2, c0=c0, r0=r0,
               rulers=(len(vr), len(hr)), size_header=sz, cvotes=c_votes.most_common(3), rvotes=r_votes.most_common(3))
    return res


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    ids = [int(a) for a in sys.argv[1:]] or range(73)
    for i in ids:
        try:
            g = grid_for(i)
            print(i, 'px %.2f py %.2f ox %.1f oy %.1f  W %s H %s  c0 %s r0 %s  score %s  %s rulers %s hdr %s  votes c %s r %s' % (g['px'], g['py'], g['ox'], g['oy'], g['W'], g['H'], g['c0'], g['r0'], g['score'], g['how'], g['rulers'], g['size_header'], g['cvotes'][:2], g['rvotes'][:2]))
        except Exception as e:
            import traceback; traceback.print_exc(); print(i, 'ERRO', repr(e)[:120])


def code_tokens(idx, window=None):
    """centros (x, y) de cada código lido pelo OCR (caixas com vários códigos: centros uniformes entre o 1º e o último)"""
    out = []
    for t, x0, y0, x1, y1, s in LG.ocr_boxes(idx):
        parts = t.split()
        if not parts: continue
        parts = [p for p in parts if LG.norm_code(p)]
        if not parts: continue
        n = len(parts); cy = (y0 + y1) / 2; chars = sum(len(p) for p in parts)
        cw = (x1 - x0) / (chars + 1.0 * (n - 1))
        if n == 1: xs = [(x0 + x1) / 2]
        else:
            c_first = x0 + cw * len(parts[0]) / 2; c_last = x1 - cw * len(parts[-1]) / 2
            xs = [c_first + (c_last - c_first) * k / (n - 1) for k in range(n)]
        for x in xs:
            if window is None or (window[0] <= x <= window[2] and window[1] <= cy <= window[3]): out.append((x, cy))
    return out


def lattice_from_text(idx, window=None, lo=16.0, hi=34.0, step=0.02):
    """grade pelos centros dos códigos escritos nas células (periodograma: |Σ exp(2πi x/p)| é máximo no passo certo); devolve px, py, ox, oy (qualquer linha da grade) e a coerência de cada eixo"""
    pts = np.array(code_tokens(idx, window))
    if len(pts) < 12: return None
    res = {}
    for ax, name in ((0, 'x'), (1, 'y')):
        v = pts[:, ax]
        best = None
        for p in np.arange(lo, hi, step):
            z = np.exp(2j * np.pi * v / p).sum()
            sc = abs(z) / len(v)
            if best is None or sc > best[0]: best = (sc, p, (np.angle(z) / (2 * np.pi)) * p)
        res[name] = best
    px = res['x'][1]; py = res['y'][1]
    # o centro da célula c está em  ox + (c + 0.5) px  ->  ox = fase - 0.5 px
    return dict(px=px, py=py, ox=(res['x'][2] - 0.5 * px) % px, oy=(res['y'][2] - 0.5 * py) % py, coh=(round(res['x'][0], 3), round(res['y'][0], 3)), n=len(pts))
