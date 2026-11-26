"""Remessa 40 (73 imagens, 2026-11-18). Rode com a paleta de 144 cores (120 do kit + 24 translúcidas; BEADPAL=120 liga as translúcidas pela margem do r5.near120):
   BEADPAL=120 python tools/r40_exfinal.py --idx 0-5 [--H 330] [--cores]     folhas fonte | molde dos índices (tools/out/r40_a_b_N.png), sem gravar nada
   BEADPAL=120 python tools/r40_exfinal.py --all [--H 330]                    converte TODOS, confere o que sai e grava data/final42_120.json (nomes únicos contra backups/pre-r40.js)
Pedido dele (2026-11-18): "faça as conversões fielmente, onde cada conta da figura é uma conta no molde… não precisa criar versões novas de tamanhos reduzidos… as figuras são todas já com malhas… temos novas cores disponíveis também, pode usá-las também": tamanho ORIGINAL e LEI DA FIDELIDADE, sem minis. É o `r39_exfinal.py` (mesmos auxiliares, `r38_exfinal.py`); o que cada imagem pede está em `r40_table.py`."""
import os, sys, json, glob
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('BEADPAL', '120')
import r38_exfinal as X
from r38_exfinal import r5, r6, O, np, R, F, OUT, fin, plates_of, chart, cover, A, color_report, LAST, CUR, run, g33, tplfile, sfx
REM = 40
F[:] = sorted(glob.glob(os.path.join(os.path.dirname(HERE), 'remessas', 'remessa %d' % REM, '*.*')))
X.FILES38[:] = list(F)          # a lista de arquivos que o contexto das cores restaura
X.REM = REM


# ----------------------------------------------------------------------------- o `split2` do r38 com a guarda do ruído
SPLIT_MIN_CELLS = 6          # um tom de 4 a 8 de ΔE2000 do tom principal da MESMA conta do kit só vira outra conta quando tem pelo menos 6 células (o pavão da remessa 35 e as 2 cores de verde tinham dezenas); abaixo disso é ruído de JPEG ao lado de
SPLIT_CLEAR_DE = 8.0         # um contorno preto ou de um cartão: a A26 do Pingu (55 contas) virou A13 (50) e A6 (5). Tom a 8 ou mais de ΔE2000 do principal é sempre outra cor, com qualquer nº de células


def split3(sn, M, pick, colmap=(), minde=4.0, maxde=8.0, slack=5.0):
    """como o `split2` (cada tom DISTINTO do gráfico é uma conta distinta quando o kit tem outra conta parecida), mas um tom pouco diferente (ΔE2000 < 8) com poucas células (< 6) não se separa: é ruído de JPEG"""
    from collections import Counter
    ys, xs = np.nonzero(M)
    cnt = Counter(tuple(int(v) for v in sn[y, x]) for y, x in zip(ys, xs))
    letter = {c: pick(c) for c in cnt}
    lab = {c: np.array(r5.T.rgb2lab(np.array(c, float))) for c in cnt}
    de = lambda a, b: float(r5._de2000(a, np.array([b]))[0])
    owners = {}
    for c, l in letter.items(): owners.setdefault(l, []).append(c)
    forced = {c for c in cnt for (rgb, tl, lt) in colmap if sum((a - b) ** 2 for a, b in zip(c, rgb)) ** 0.5 <= tl}
    cand = [i for i, c in enumerate(r5._A_COL) if not c.get('alias') and c['code'] != 'H1']
    todo = []
    for l, cs in owners.items():
        if len(cs) < 2: continue
        cs = sorted(cs, key=lambda c: -cnt[c]); dom = cs[0]
        # o grupo de tons parecidos que formam o principal: tons dentro de minde do principal OU pequenos e pouco diferentes
        for c in cs[1:]:
            d_dom = de(lab[dom], lab[c])
            if c in forced or d_dom < minde: continue
            if d_dom < SPLIT_CLEAR_DE and cnt[c] < SPLIT_MIN_CELLS: continue
            todo.append(c)
    todo.sort(key=lambda c: -cnt[c])
    out = {}
    for c in todo:
        cur = letter[c]
        d_cur = float(r5._de2000(lab[c], r5._A_LAB[[r5._A_LET.index(cur)]])[0]); d = r5._de2000(lab[c], r5._A_LAB)
        elig = []
        for i in np.argsort(d + r5._A_EXTRA_PEN)[:8]:
            i = int(i)
            if i not in cand: continue
            lt = r5._A_LET[i]
            if lt == cur: continue
            own = [o for o in owners.get(lt, []) if o != c]
            if any(de(lab[c], lab[o]) >= minde for o in own): continue
            elig.append((float(d[i]), lt, bool(own)))
        if not elig: continue
        best = elig[0]
        for e in elig:
            if e[2] and e[0] <= best[0] + 1.0: best = e; break
        di, lt, _ = best
        if (di <= maxde and di <= d_cur + slack) or (di <= d_cur + 1.0 and cnt[c] >= 8):
            out[c] = lt; owners.setdefault(lt, []).append(c); owners[cur].remove(c)
    return out


g33.split_letters = split3


# ----------------------------------------------------------------------------- leitura desta remessa: o `chart()` do r38 + as exigências dos gráficos com o código escrito em cada conta
from PIL import Image as _PIL
import r35_graf as _GF


def _ink_clip(im, grid, r, c, margin=None, thr=70.0):
    """como r35_graf._ink, mas a célula que a captura corta (coluna da borda) é recortada aos limites da imagem em vez de dar erro"""
    if margin is None: margin = _GF.cell_margin(grid)
    x0 = grid['ox'] + c * grid['px']; y0 = grid['oy'] + r * grid['py']
    H, W = im.shape[:2]
    xa, xb = max(0, int(round(x0 + margin))), min(W, int(round(x0 + grid['px'] - margin))); ya, yb = max(0, int(round(y0 + margin))), min(H, int(round(y0 + grid['py'] - margin)))
    if yb - ya < 4 or xb - xa < 4: return 0.0
    sub = im[ya:yb, xa:xb].astype(np.float32)
    q = (sub // 12).reshape(-1, 3).astype(int); keys = q[:, 0] * 10000 + q[:, 1] * 100 + q[:, 2]
    vals, cnt = np.unique(keys, return_counts=True)
    dom = sub.reshape(-1, 3)[keys == vals[np.argmax(cnt)]].mean(axis=0)
    d = np.linalg.norm(sub - dom, axis=2)
    if not (dom[0] > 150 and dom[1] < 120 and dom[2] < 120):
        d[(sub[..., 0] > 170) & (sub[..., 1] < 110) & (sub[..., 2] < 110)] = 0.0
    return float((d > thr).mean())


def ink_matrix(idx, grid, margin=None, thr=70.0):
    """fração de pixels do miolo de cada célula que se desvia da cor dominante (o código escrito): 0 = célula lisa, sem texto"""
    im = np.array(_PIL.open(F[idx]).convert('RGB')).astype(np.uint8)
    out = np.zeros((grid['H'], grid['W']))
    for r in range(grid['H']):
        for c in range(grid['W']): out[r, c] = _ink_clip(im, grid, r, c, margin, thr)
    return out


CELLS_DIR = os.path.join(HERE, 'out', 'r40_cells')


def cell_texts(idx, grid, ink_min=0.012):
    """texto (OCR, célula por célula) de cada célula com tinta; guardado em tools/out/r40_cells/<idx>_<grade>.json. Devolve {(linha, coluna): texto}"""
    import hashlib, r31_graf as G31
    key = f"{idx}|{grid['px']:.3f}|{grid['py']:.3f}|{grid['ox']:.2f}|{grid['oy']:.2f}|{grid['W']}x{grid['H']}"
    os.makedirs(CELLS_DIR, exist_ok=True)
    p = os.path.join(CELLS_DIR, f'{idx}_{hashlib.md5(key.encode()).hexdigest()[:10]}.json')
    if os.path.exists(p): return {tuple(int(v) for v in k.split(',')): t for k, t in json.load(open(p, encoding='utf-8')).items()}
    im = np.array(_PIL.open(F[idx]).convert('RGB')).astype(np.uint8)
    mo = _GF._ocr_margin(grid)
    out = {}
    for r in range(grid['H']):
        for c in range(grid['W']):
            if _ink_clip(im, grid, r, c, mo) >= ink_min:
                try: out[(r, c)] = G31.cell_text(im, grid, r, c, margin=mo)
                except Exception: out[(r, c)] = ''
    json.dump({f'{r},{c}': t for (r, c), t in out.items()}, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
    return out


import re as _re
_CODE_LIKE = _re.compile(r'^[A-Za-z0-9][0-9OoDQ€£SsBblIi|]{1,3}$')


def code_like(t, minlen=3):
    """o texto lido na célula parece um código de cor (H06, B06, C19; a OCR às vezes lê 806, H0€, Bq6)? a marca d'água e os traços dão '一', '福', '1', '11'… (`minlen` 3: os códigos dos vitrais têm 3 caracteres)"""
    t = _re.sub(r'\s+', '', t or '')
    return len(t) >= minlen and bool(_CODE_LIKE.match(t))


def text_center(idx, grid, inset=0.30, ring_in=0.13, thr=75.0, thr_lo=None, minpx=2, dark_free=0.0, sat_free=0.0):
    """a célula tem o código escrito? a cor do ANEL (a borda da célula, sem o miolo) é a da conta; o miolo (`inset` da célula de cada lado) só tem pixels bem diferentes dela (>= thr no RGB) se há texto: a sombra suave
    das folhas de personagens e o gradiente do contorno vizinho não chegam ao centro. Histerese (`thr_lo`): o texto fraco (>= thr_lo, conta pálida com texto claro) só vale DENTRO do contorno escuro fechado (dark_free:
    a conta de anel escuro é o contorno); a sombra fica fora do contorno. Devolve a matriz H x W (bool) e o desvio máximo de cada célula."""
    import scipy.ndimage as ndi
    im = np.array(_PIL.open(F[idx]).convert('RGB')).astype(np.float32)
    H, W = grid['H'], grid['W']; px, py = grid['px'], grid['py']
    strong = np.zeros((H, W), bool); weak = np.zeros((H, W), bool); dark = np.zeros((H, W), bool); dev = np.zeros((H, W), np.float32)
    ih, iw = im.shape[:2]
    for r in range(H):
        for c in range(W):
            x0 = grid['ox'] + c * px; y0 = grid['oy'] + r * py
            xa, xb, ya, yb = int(round(x0 + ring_in * px)), int(round(x0 + px - ring_in * px)), int(round(y0 + ring_in * py)), int(round(y0 + py - ring_in * py))
            xa, ya, xb, yb = max(0, xa), max(0, ya), min(iw, xb), min(ih, yb)
            if xb - xa < 4 or yb - ya < 4: continue
            sub = im[ya:yb, xa:xb]
            ci, cj = int(round(inset * px)) - (xa - int(round(x0))), int(round(inset * py)) - (ya - int(round(y0)))
            ring = np.ones(sub.shape[:2], bool)
            ring[max(0, cj):sub.shape[0] - max(0, cj), max(0, ci):sub.shape[1] - max(0, ci)] = False
            if not ring.any(): continue
            med = np.median(sub[ring].reshape(-1, 3), axis=0)
            cen = sub[~ring]
            if not len(cen): continue
            d = np.linalg.norm(cen - med, axis=1)
            dev[r, c] = float(d.max())
            strong[r, c] = int((d >= thr).sum()) >= minpx
            if thr_lo is not None: weak[r, c] = int((d >= thr_lo).sum()) >= minpx
            dark[r, c] = (dark_free > 0 and float(med.mean()) < dark_free) or (sat_free > 0 and float(med.max() - med.min()) >= sat_free)          # conta escura (o contorno preto) ou de cor viva: é conta mesmo com o texto da mesma cor; a sombra é cinza neutro
    out = strong | dark
    if thr_lo is not None:
        inside = ndi.binary_fill_holes(dark | strong) if dark.any() else np.ones((H, W), bool)          # dentro do contorno escuro fechado
        out = out | (weak & inside)
    return out, dev


def shadow_shell(idx, grid, M, lo=110, hi=235, sat=26, ring=(0.13, 0.30)):
    """as folhas de personagens têm sombra suave por fora do contorno preto: célula cinza neutra (sat < `sat`, luminosidade entre `lo` e `hi`) que encosta no lado de FORA da figura (4-vizinha de uma célula vazia ligada à borda) não é conta,
    porque o contorno de todos os personagens é preto e o cinza de verdade (H3, H4…) fica por dentro dele. Devolve a máscara sem essas células (uma camada só)."""
    import scipy.ndimage as ndi, r37_graf as G37
    rg = G37.ring_cells(idx, grid, *ring).astype(float)
    lum = rg.mean(axis=2); sa = rg.max(axis=2) - rg.min(axis=2)
    neutral = (sa < sat) & (lum >= lo) & (lum <= hi)
    outside = ndi.binary_dilation(~M, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])) & M          # as contas com uma 4-vizinha vazia
    lab, n = ndi.label(~M)          # o vazio ligado à borda da grade é o de fora (o vazio fechado dentro da figura não vale)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    ext = np.isin(lab, list(border))
    touch = ndi.binary_dilation(ext, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])) & M
    return M & ~(touch & neutral)


def chart40(idx, grid, box=None, need_text=None, ink_thr=0.01, ink_margin=None, bg_fn=None, mask_fn=None, veto_zone=None, center_kw=None, window=None, drop_junk_isolated=False, drop_bgcolor_junk=0.0, white_needs_ocr=False, white_dev=None, light_rescue=None, fill_needs_dev=None, **kw):
    """`chart()` do r38 com 3 ganchos: need_text (a célula só é conta se tem o código escrito: tinta >= ink_thr; o preto da marca d'água e os traços grossos que cobrem células vazias não têm código), bg_fn(arr) -> bool (H, W)
    das células que são fundo (fundo colorido que o limiar de claro não pega, como o pergaminho) e mask_fn(M, arr, ink) -> M (retoque da máscara da figura). Devolve as linhas aparadas como o chart()."""
    if need_text is None and bg_fn is None and mask_fn is None and veto_zone is None and window is None and not drop_junk_isolated and not drop_bgcolor_junk and not white_needs_ocr and white_dev is None and light_rescue is None and fill_needs_dev is None: return chart(idx, grid, box, **kw)
    X0 = X          # o g33.prep/background do chart() são chamados lá; aqui se refaz o miolo do chart() com os ganchos
    info = {}
    thr = kw.get('thr', 214); sat = kw.get('sat', 12); bgcolors = kw.get('bgcolors', ()); flood = kw.get('flood', True); fill = kw.get('fill', True); colmap = kw.get('colmap', ()); lab_tol = kw.get('lab_tol', 'auto')
    dist = kw.get('dist', 8); extra_bg = kw.get('extra_bg', ()); ring_ok = kw.get('ring_ok', False); force_bg = kw.get('force_bg'); force_fg = kw.get('force_fg'); txtmode = kw.get('txtmode', False); ring = kw.get('ring'); drop_boxes = kw.get('drop_boxes'); post = kw.get('post')
    arr, txt, sn = g33.prep(idx, grid, box, None, 6, 60, 20000, txtmode, dist, info, 130, lab_tol, ring)
    force_rgb = kw.get('force_rgb')          # {(linha, coluna): (R, G, B)}: a cor de uma conta que a marca d'água cobre (o contorno preto escondido sob o ícone do TikTok): vale a conta do lado oposto da figura simétrica
    if force_rgb:
        for (fr, fc), v in force_rgb.items(): sn[fr, fc] = v; arr[fr, fc] = v
    force_like = kw.get('force_like')          # [((linha, coluna), (linha_ref, coluna_ref)), ...]: a conta cobre uma marca d'água (o texto dela pinta a célula de cinza ou de marrom) e é do mesmo tom do fundo de contas: a cor dela passa a ser a da célula de referência
    if force_like:
        for (fr, fc), (rr, rc) in force_like: sn[fr, fc] = sn[rr, rc]; arr[fr, fc] = arr[rr, rc]
    if txt is not None and txtmode != 'force' and not g33.has_codes(arr, txt): txt = None
    ink = ink_matrix(idx, grid, ink_margin) if (need_text is not None and need_text not in ('center', 'only')) or mask_fn is not None else None
    bg = g33.background(arr, txt, thr, sat, extra_bg=extra_bg, flood=flood, bgcolors=bgcolors)
    if bg_fn is not None: bg = bg | bg_fn(arr)
    if light_rescue is not None:          # célula CLARA (a cor do anel não passa por conta colorida) com texto escrito (desvio central >= thr) é conta: a conta pálida/branca com código escrito; a célula vazia não tem texto
        _tc, _dv = text_center(idx, grid, **light_rescue)
        bg = bg & ~_tc
        LAST['dev'] = _dv
    removed = 0
    if veto_zone:          # retângulos em PIXELS (x0, y0, x1, y1) onde a captura tem marca d'água por cima das contas: ali a célula só é conta se o OCR lê um código nela
        tx = cell_texts(idx, grid)
        for r in range(grid['H']):
            for c in range(grid['W']):
                cx = grid['ox'] + (c + 0.5) * grid['px']; cy = grid['oy'] + (r + 0.5) * grid['py']
                if any(x0 <= cx <= x1 and y0 <= cy <= y1 for x0, y0, x1, y1 in veto_zone) and not bg[r, c] and not code_like(tx.get((r, c), '')): bg[r, c] = True; removed += 1
    if need_text in ('center', 'only'):
        tc, dev = text_center(idx, grid, **(center_kw or {}))
        no_text = ~tc
        if need_text == 'only': bg = no_text.copy(); removed += int(no_text.sum())          # 'only': a conta é a célula com texto (ou escura); a cor de fundo não decide nada
        else:
            removed += int((no_text & ~bg).sum()); bg = bg | no_text
        LAST['dev'] = dev; LAST['tc'] = tc
    elif need_text is not None:
        no_text = ink < ink_thr
        removed += int((no_text & ~bg).sum()); bg = bg | no_text
    if window is not None:          # (x0, y0, x1, y1) em PIXELS da imagem: o que está fora é título, legenda ou margem (centro da célula fora da janela = fundo)
        wx0, wy0, wx1, wy1 = window
        for r in range(grid['H']):
            for c in range(grid['W']):
                cx = grid['ox'] + (c + 0.5) * grid['px']; cy = grid['oy'] + (r + 0.5) * grid['py']
                if not (wx0 <= cx <= wx1 and wy0 <= cy <= wy1): bg[r, c] = True
    if force_bg:
        for y0, y1, x0, x1 in force_bg: bg[y0:y1 + 1, x0:x1 + 1] = True
    if force_fg:
        for y0, y1, x0, x1 in force_fg: bg[y0:y1 + 1, x0:x1 + 1] = False
    M = g33.figure_mask(bg, 3, 0.05, ring_ok, False, fill)
    if fill_needs_dev is not None:          # as células que o fechamento de buracos devolveu (fundo cercado por contas) só ficam se têm texto: a conta pálida/branca tem; o vão vazio entre as folhas não
        _tc, _dv = text_center(idx, grid, thr=75, thr_lo=None)
        filled = M & bg
        drop = filled & (_dv < fill_needs_dev)
        LAST['dropped_fill'] = [(int(r), int(c)) for r, c in zip(*np.nonzero(drop))]
        M = M & ~drop
        LAST['dev'] = _dv
    if mask_fn is not None: M = mask_fn(M, arr, ink)
    if white_needs_ocr:          # conta BRANCA (anel claro e sem cor) só vale se o OCR lê um código nela (H2): o traço da marca d'água por cima de uma célula vazia branca parecia texto
        import r37_graf as G37
        tx = cell_texts(idx, grid)
        rg = G37.ring_cells(idx, grid, 0.13, 0.30).astype(float)
        white = (rg.min(axis=2) >= 200) & ((rg.max(axis=2) - rg.min(axis=2)) <= 25)
        def white_ok(t):          # o OCR lê 'H2' como 'H2', 'HZ', 'H?', '82', '#2', '2', 'n2' (a letra vira outra coisa ou some); número puro só vale se termina em 2 ('2', '82'): '25' e '30' são números da régua; '一', '1' são traços da marca d'água
            t = _re.sub(r'[^A-Za-z0-9]', '', t or '')
            if not t or len(t) > 3: return False
            if t.isdigit(): return t.endswith('2')
            return code_like(t, 2) or t.endswith('2')
        if white_dev is not None: _tc, _dv = text_center(idx, grid, thr=75, thr_lo=None)          # modo 'dev': a branca sem código legível vale se o texto dela é forte (desvio central >= white_dev): conta de verdade tem 190 a 280; o traço da marca d'água, 80 a 90
        drop = [(int(r), int(c)) for r, c in zip(*np.nonzero(M & white)) if not (white_ok(tx.get((int(r), int(c)), '')) or (white_dev is not None and _dv[int(r), int(c)] >= white_dev) or (white_dev is not None and code_like(tx.get((int(r), int(c)), ''), 2)))]
        for r, c in drop: M[r, c] = False
        LAST['dropped_white'] = drop
    if drop_bgcolor_junk:          # conta cujo OCR não lê código e cuja cor é a do fundo (pergaminho): é a linha branca da grade ou resto de marca d'água, não conta
        import scipy.ndimage as ndi, r37_graf as G37
        tx = cell_texts(idx, grid)
        rg = G37.ring_cells(idx, grid, 0.13, 0.30).astype(float)
        far = ~ndi.binary_dilation(M, iterations=2)
        if window is not None:
            inw = np.array([[window[0] <= grid['ox'] + (c + 0.5) * grid['px'] <= window[2] and window[1] <= grid['oy'] + (r + 0.5) * grid['py'] <= window[3] for c in range(grid['W'])] for r in range(grid['H'])])
            far = far & inw
        bgc = np.median(rg[far].reshape(-1, 3), axis=0)
        dist = np.linalg.norm(rg - bgc, axis=2)
        drop = [(int(r), int(c)) for r, c in zip(*np.nonzero(M & (dist < drop_bgcolor_junk))) if not code_like(tx.get((int(r), int(c)), ''), 2)]
        for r, c in drop: M[r, c] = False
        LAST['dropped_bgcolor'] = drop
    if drop_junk_isolated:          # conta SOZINHA (nenhuma das 8 vizinhas é conta) em que o OCR não lê código nenhum = resto de marca d'água ou da linha da grade, não conta
        import scipy.ndimage as ndi
        tx = cell_texts(idx, grid)
        nb = ndi.convolve(M.astype(int), np.ones((3, 3), int), mode='constant') - M.astype(int)
        dropped = [(int(r), int(c)) for r, c in zip(*np.nonzero(M & (nb == 0))) if not code_like(tx.get((int(r), int(c)), ''), 2)]
        for r, c in dropped: M[r, c] = False
        LAST['dropped_isolated'] = dropped
    if force_bg:
        for y0, y1, x0, x1 in force_bg: M[y0:y1 + 1, x0:x1 + 1] = False
    if force_fg:
        for y0, y1, x0, x1 in force_fg: M[y0:y1 + 1, x0:x1 + 1] = True
    if drop_boxes:
        for y0, y1, x0, x1 in drop_boxes: M[y0:y1 + 1, x0:x1 + 1] = False
    rows = g33.render(sn, M, colmap, False, post, False)
    LAST['raw'] = (len(rows[0]), len(rows)); LAST['n'] = sum(c != '.' for r in rows for c in r)
    LAST['grid'] = info.get('grid'); LAST['noise'] = info.get('noise'); LAST['lab_tol'] = info.get('lab_tol')
    LAST['filled'] = int((M & bg).sum()); LAST['nonbg'] = int((~bg).sum()); LAST['M'] = int(M.sum()); LAST['arr'] = arr; LAST['M_mask'] = M; LAST['bg'] = bg; LAST['ink'] = ink
    LAST['removed_no_text'] = removed
    LAST['left'] = [(int(y), int(x)) for y, x in zip(*np.nonzero(~bg & ~M))]
    LAST['enclosed_bg'] = int((g33.fill_holes(M) & ~M).sum())
    LAST['colors'] = color_report(rows, arr, M)
    LAST['sn'] = sn
    return rows


def A40(idx, grid=None, box=None, **kw):
    """como o `A()` do r38, com chart40"""
    def f():
        r5.SKIN_ON = False
        with X.near_chart_ctx():
            g = grid
            if g is None:
                g, sc = g33.auto_grid(idx, box)
                LAST['auto_score'] = sc
            elif callable(g): g = g()
            raw = chart40(idx, g, box, **kw)
        return fin(raw)
    return f


# ----------------------------------------------------------------------------- folhas de personagens (idx 0 a 3): a folha inteira é lida UMA vez e cada figura (peça ligada, na ordem de leitura) vira um molde
_SHEET = {}


def sheet_components(rows, dil=1, min_cells=12, row_gap=8):
    """as figuras de uma folha: lista de (caixa (linha0, linha1, coluna0, coluna1), máscara H x W só das células da figura) na ordem de leitura (fileiras de cima para baixo, da esquerda para a direita).
    A caixa de uma figura pode invadir a da vizinha: o recorte usa SÓ as células da máscara dela."""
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


def sheet_read(idx):
    """a folha inteira (cache): linhas, máscara e cores da leitura; `figs` = as figuras"""
    if idx not in _SHEET:
        k = dict(K[idx]); g = k.pop('grid'); g = g() if callable(g) else g
        for a in ('nodefault', 'fn', 'src_box'): k.pop(a, None)
        LAST.clear(); CUR[0] = f'folha {idx}'
        with X.near_chart_ctx():
            rows = chart40(idx, g, None, **k)
        M = LAST['M_mask'].copy(); arr = LAST['arr'].copy()
        ys, xs = np.nonzero(M)
        _SHEET[idx] = dict(rows=rows, M=M, arr=arr, grid=g, off=(int(ys.min()), int(xs.min())), figs=sheet_components(rows), n=LAST['n'])
    return _SHEET[idx]


def sheet_figure(idx, j):
    """as linhas da figura `j` da folha `idx` (só as células dela)"""
    S = sheet_read(idx)
    b, mk = S['figs'][j]
    rows = S['rows']
    fig = [''.join(rows[y][x] if mk[y, x] else '.' for x in range(b[2], b[3] + 1)) for y in range(b[0], b[1] + 1)]
    oy, ox = S['off']
    Mfull = np.zeros_like(S['M']); Mfull[oy:oy + mk.shape[0], ox:ox + mk.shape[1]] = mk
    LAST.clear()
    LAST['raw'] = (len(fig[0]), len(fig)); LAST['n'] = sum(c != '.' for r in fig for c in r)
    LAST['grid'] = S['grid']; LAST['colors'] = color_report(fig, S['arr'], Mfull); LAST['M_mask'] = Mfull; LAST['arr'] = S['arr']
    return fin(fig)


def sheet_srcbox(idx, j, margin=1):
    """o recorte da imagem em volta da figura (pixels), para as folhas fonte | molde"""
    S = sheet_read(idx); g = S['grid']; b, mk = S['figs'][j]; oy, ox = S['off']
    c0, c1, r0, r1 = b[2] + ox, b[3] + ox, b[0] + oy, b[1] + oy
    return (int(max(0, g['ox'] + (c0 - margin) * g['px'])), int(max(0, g['oy'] + (r0 - margin) * g['py'])), int(g['ox'] + (c1 + 1 + margin) * g['px']), int(g['oy'] + (r1 + 1 + margin) * g['py']))


NAMES = {}
K = {}
SKIP = {}
SHEETB = {}
EXCLUDE = {}          # nome do molde -> por que NÃO entra (repetida: ponto 7 da LEI DA FIDELIDADE); o molde é convertido e conferido, só não vai para o JSON
X.NAMES, X.K, X.SKIP, X.SHEETB = NAMES, K, SKIP, SHEETB
DEFAULT = dict(ext=True, ruler=True, thr=214, sat=12, fill=True)


def build(sel=None):
    """a lista de conversões [(nome, série, idx, fn, grupo, caixa da fonte)]; `sel` = só estes índices (as folhas de personagens custam ~10 s cada para ler)"""
    cfg = []
    for idx in range(len(F)):
        if idx in SKIP or (sel is not None and idx not in sel): continue
        if idx in SHEET_NAMES:
            S = sheet_read(idx)
            if len(S['figs']) != len(SHEET_NAMES[idx]): raise SystemExit(f'folha {idx}: {len(S["figs"])} figuras lidas e {len(SHEET_NAMES[idx])} nomes')
            for j, (n, sr) in enumerate(SHEET_NAMES[idx]):
                cfg.append((n, sr, idx, (lambda i=idx, jj=j: sheet_figure(i, jj)), 'folha', sheet_srcbox(idx, j)))
            continue
        n, s = NAMES.get(idx, (f'R40 imagem {idx}', 'Genéricos'))
        k = K.get(idx, {})
        k2 = {a: b for a, b in k.items() if a not in ('fn', 'src_box', 'nodefault')}
        kw = k2 if k.get('nodefault') else dict(DEFAULT, **k2)
        cfg.append((n, s, idx, k['fn'] if 'fn' in k else A40(idx, **kw), 'graf', k.get('src_box')))
    return cfg


from r40_names_sheets import SHEET_NAMES


exec(open(os.path.join(HERE, 'r40_table.py'), encoding='utf-8').read())


def uniq(items):
    """nomes únicos contra o catálogo de ANTES da remessa 40 (backups/pre-r40.js: o estado de 1404 moldes que ele gravou em 2026-11-19 00:16) e contra a lista de excluídos dele"""
    base = os.path.join(HERE, 'backups', 'pre-r40.js')
    d = tplfile.parse(base if os.path.exists(base) else os.path.join(os.path.dirname(HERE), 'templates.js'))
    taken = {t['name'] for t in d['items']} | set(d.get('removed') or [])
    out = []; seen = set()
    for it in items:
        n = it[0]; k = 2
        while n in taken or n in seen:
            n = (it[0][:-1] + f', versão {k})') if it[0].endswith(')') else (it[0] + f' (versão {k})'); k += 1
        if n != it[0]: print(f'  nome ajustado: {it[0]} -> {n}')
        seen.add(n); out.append([n] + list(it[1:]))
    return out


RAW, NRAW, IDX, INFO = X.RAW, X.NRAW, X.IDX, X.INFO

if __name__ == '__main__':
    HH = int(sys.argv[sys.argv.index('--H') + 1]) if '--H' in sys.argv else 330
    sel = None
    if '--idx' in sys.argv:
        a = sys.argv[sys.argv.index('--idx') + 1]
        sel = set()
        for part in a.split(','):
            lo, hi = (int(v) for v in part.split('-')) if '-' in part else (int(part), int(part))
            sel |= set(range(lo, hi + 1))
    cfg = build(sel)
    if '--idx' in sys.argv:
        lo, hi = min(sel), max(sel)
        one, sheet = run(cfg, sel)
        per = 10 if HH <= 260 else 6 if HH <= 340 else 3
        for k in range(0, len(sheet), per):
            R.pairsheet(sheet[k:k + per], os.path.join(OUT, f'r40_{lo}_{hi}_{k // per}.png'), H=HH)
        print(len(one), 'moldes; folhas', (len(sheet) + per - 1) // per)
        for n, g, r in one:
            i = INFO.get(n, {})
            print('  %-58s %dx%d  %d placa(s)  %d contas | grade %s | recorte %s regua %s | branco fechado preenchido %s | fora(nao fundo) %s | fundo fechado vazio %s' % (n[:58], len(r[0]), len(r), plates_of(r), sum(c != '.' for row in r for c in row), i.get('grid') and (round(float(i['grid']['px']), 2), i['grid']['W'], i['grid']['H']), i.get('extent'), i.get('ruler'), i.get('filled'), len(i.get('left') or []), i.get('enclosed_bg')))
            if '--snaps' in sys.argv:
                for c_, d_ in (i.get('snaps') or [])[:int(sys.argv[sys.argv.index('--snaps') + 1])]: print('        cor %s -> %s' % (c_, {k: v for k, v in d_.items()}))
            if '--cores' in sys.argv:
                for ch, code, hx, cnt, mean, de, spread, tones in (i.get('colors') or []):
                    print('        %s %-4s %s  %4d contas  imagem~%s  dE(media->kit) %.1f  tons juntados ate dE %.1f%s' % (ch, code, hx, cnt, mean, de, spread, '   <<< CONFERIR' if (de > 10 or spread > 7) else ''))
                    if spread > 7 and '--tons' in sys.argv: print('            tons:', tones[:8])
        if '--dump' in sys.argv:
            dp = sys.argv[sys.argv.index('--dump') + 1]
            json.dump([[n, g, r, RAW[n]] for n, g, r in one], open(dp, 'w', encoding='utf-8'), ensure_ascii=False)
    elif '--all' in sys.argv:
        one, sheet = run(cfg)
        for n, why in EXCLUDE.items():
            if any(t[0] == n for t in one): print('  NAO ENTRA:', n, '->', why)
        one = [t for t in one if t[0] not in EXCLUDE]
        multi = [(n, (len(r[0]), len(r)), plates_of(r)) for n, g, r in one if plates_of(r) > 1]
        print(len(one), 'moldes (tamanho ORIGINAL, nada reduzido); de mais de 1 placa:')
        for m in multi: print('  ', m)
        items = uniq(one)
        out = []
        for it in items:
            r = it[2]; p = plates_of(r)
            out.append(it + [{'plates': p}] if p > 1 else it)
        json.dump([[n0, IDX[n0], list(RAW[n0]), NRAW[n0], g0, [len(r0[0]), len(r0)]] for (n0, g0, r0) in one], open(os.path.join(OUT, 'r40_all_dump.json'), 'w', encoding='utf-8'), ensure_ascii=False)
        pth = os.path.join(HERE, 'data', 'final42' + sfx() + '.json')
        json.dump(out, open(pth, 'w', encoding='utf-8'), ensure_ascii=False)
        print('gravado', pth)
