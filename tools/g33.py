"""Conversor de GRÁFICOS DE PIXEL ART / contas para a remessa 33 (2026-11-10): acha a FIGURA numa captura de tela inteira, sem precisar recortar à mão.
Passos: grade (autogrid sobre a imagem toda, ou a que o CFG der; `pix_grid` para pixel art sem linhas) -> cor dominante de cada célula (o número escrito na célula é minoria) -> fundo = célula CLARA e
NEUTRA (branco, cinza de papel e de grade) sem código escuro escrito, ou igual à cor da borda (fundo colorido) -> as PEÇAS do que sobra (8 vizinhas): a moldura da captura (anel) e as barras pretas do
celular (faixas finas) saem, a figura é a maior peça e entram as peças pequenas coladas nela (bandeira, panela, estrela) -> brancos FECHADOS dentro da figura voltam como conta.
Em gráfico com CÓDIGO escrito em cada célula (a conta branca H2 também tem o seu), célula clara COM código escuro é conta (a conta branca na borda da figura) e célula clara SEM código é vazio.
A cor de cada célula vira a conta mais parecida do kit (r5.near120, as guardas de sempre). Nada de retoque de rosto: cópia fiel (CLAUDE.md §4.1; tools/r33_exfinal.py)."""
import os, sys
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import cv2
import r5, r6
import autogrid as AGR
import outline as O
from PIL import Image


def _crop_file(idx, box):
    p = os.path.join(HERE, 'out', '_g33_crop_%d_%d_%d_%d_%d.png' % ((idx,) + tuple(int(v) for v in box)))
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        Image.open(r6.FILES[idx]).convert('RGB').crop(tuple(box)).save(p)
    return p


def auto_grid(idx, box=None, roi=None, pmin=6, pmax=60):
    """grade pelas linhas (autogrid.py) da imagem inteira ou da caixa box = (x0, y0, x1, y1) em pixels; a grade devolvida é a do RECORTE"""
    path = _crop_file(idx, box) if box else r6.FILES[idx]
    g = AGR.autogrid(path, roi, pmin, pmax)
    r = max(g['px'], g['py']) / min(g['px'], g['py'])
    if r > 1.15:          # as células são quase quadradas: um eixo caiu num múltiplo ou submúltiplo do passo; vale o eixo de maior pontuação e as duas buscas se refazem em volta dele
        P = float(g['px'] if g['score'][0] >= g['score'][1] else g['py']); g = AGR.autogrid(path, roi, 0.9 * P, 1.1 * P)
    return dict(px=g['px'], py=g['py'], ox=g['ox'], oy=g['oy'], W=g['W'], H=g['H']), g['score']


def _line_strength(g, centers, P, axis):
    """força da linha da grade em cada posição de `centers` (x se axis='x', y se axis='y') e em cada pixel ao longo do outro eixo: contraste da faixa de 3 px da linha contra as laterais (a 4-5 px),
    menos o mesmo contraste no ponto médio da célula (a textura da arte se anula; só a linha da grade sobra). Devolve uma matriz (len(centers), pixels do outro eixo)"""
    a = g if axis == 'x' else g.T          # a[o, c]: o = ao longo da linha, c = através dela
    n = a.shape[1]; out = np.zeros((len(centers), a.shape[0]), np.float32)
    def contrast(c):
        c = int(round(c))
        if c < 6 or c >= n - 6: return None
        mid = a[:, c - 1:c + 2].mean(axis=1); side = 0.5 * (a[:, c - 5:c - 3].mean(axis=1) + a[:, c + 4:c + 6].mean(axis=1))
        return np.abs(mid - side)
    for k, c in enumerate(centers):
        e = contrast(c); m = contrast(c + P / 2.0)
        if e is None or m is None: continue
        out[k] = np.maximum(0, e - m)
    return out


T_LINE = 20.0
LAST_Q = None


def graph_extent(idx, grid, box=None, frac=0.3, pct=75, gap=3, min_q=0.6):
    """o retângulo do GRÁFICO em células (y0, y1, x0, x1; fim exclusivo) pelas LINHAS DA GRADE. Dentro da figura as linhas somem (as contas coloridas as cobrem), então a nota de cada linha (ou coluna) de células
    é um PERCENTIL ALTO das notas das células dela (basta ter fundo com linha visível em parte da fileira); fora do gráfico (legenda, rótulos, margem) a grade não aparece em fileira nenhuma.
    Devolve None se a sequência é curta demais (grade invisível)."""
    im = Image.open(r6.FILES[idx]).convert('RGB')
    if box: im = im.crop(tuple(box))
    g = np.array(im.convert('L')).astype(np.float32)
    px, py, ox, oy, W, H = grid['px'], grid['py'], grid['ox'], grid['oy'], grid['W'], grid['H']
    # linhas verticais (nos x da grade): nota por pixel de y -> por linha de células
    V = _line_strength(g, [ox + px * k for k in range(W + 1)], px, 'x')          # (W+1, altura em px)
    Hz = _line_strength(g, [oy + py * k for k in range(H + 1)], py, 'y')         # (H+1, largura em px)
    rows = np.zeros((H, W), np.float32); cols = np.zeros((H, W), np.float32)
    for j in range(H):
        a, b = int(round(oy + j * py)), int(round(oy + (j + 1) * py))
        if b <= a or a >= V.shape[1]: continue
        rows[j] = V[:W, a:min(b, V.shape[1])].mean(axis=1)               # linha vertical à esquerda de cada célula (i), média na altura da célula
    for i in range(W):
        a, b = int(round(ox + i * px)), int(round(ox + (i + 1) * px))
        if b <= a or a >= Hz.shape[1]: continue
        cols[:, i] = Hz[:H, a:min(b, Hz.shape[1])].mean(axis=1)
    per_y = np.percentile(rows, pct, axis=1); per_x = np.percentile(cols, pct, axis=0)
    out = []
    for per, n in ((per_y, H), (per_x, W)):
        thr = frac * np.percentile(per, 85)
        ok = per >= thr
        runs = []; j = 0
        while j < n:          # corridas de linhas fortes seguidas
            if ok[j]:
                k = j
                while k + 1 < n and ok[k + 1]: k += 1
                runs.append([j, k]); j = k + 1
            else: j += 1
        keep = [r for r in runs if r[1] - r[0] + 1 >= 3]          # corrida de 1-2 linhas isolada é aresta de texto ou ficha da legenda, não grade
        if not keep: return None
        best = (keep[0][0], keep[-1][1])          # da primeira à última corrida forte: a figura escura esconde as linhas no meio (buracos), mas fora do gráfico (legenda, rótulos, margem) a grade não aparece
        if best[1] - best[0] < 0.25 * n: return None
        out.append(tuple(best))
    (y0, y1), (x0, x1) = out
    strong = (rows > T_LINE) | (cols > T_LINE)
    q = float(strong[y0:y1 + 1, x0:x1 + 1].mean())          # fração das células do retângulo com linha de grade visível (grade completa ~ 0,9; só em volta da figura ~ 0,4)
    global LAST_Q
    LAST_Q = q
    if q < min_q: return None
    return (y0, y1 + 1, x0, x1 + 1)


def pix_grid(idx, lo=4, hi=40, box=None, crop=False):
    """grade de pixel art SEM linhas (passo e fase pelas transições de cor, como tools/pixsize.py): devolve (grade, scores, caixa). Sem `crop`, a grade cobre a imagem toda e `box` = (x0, y0, x1, y1) só limita a busca;
    com crop=True a imagem é recortada na caixa e a grade vale para o RECORTE (use com g33.A(..., box=caixa))"""
    from pixsize_lib import comb
    im = Image.open(r6.FILES[idx]).convert('RGB')
    if crop and box: im = im.crop(tuple(box)); box = None
    a = np.array(im).astype(float); h, w, _ = a.shape
    if box: x0, y0, x1, y1 = box
    else:
        edge = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]]); bgc = np.median(edge, axis=0)
        ys, xs = np.nonzero(np.abs(a - bgc).sum(axis=2) > 40)
        x0, x1 = np.percentile(xs, [0.3, 99.7]).astype(int); y0, y1 = np.percentile(ys, [0.3, 99.7]).astype(int)
    sub = a[y0:y1 + 1, x0:x1 + 1].mean(axis=2)
    dx = np.abs(np.diff(sub, axis=1)).sum(axis=0); dy = np.abs(np.diff(sub, axis=0)).sum(axis=1)
    bx = comb(dx, lo, hi); by = comb(dy, lo, hi)
    ox = (x0 + bx[2] + 0.5) % bx[1]; oy = (y0 + by[2] + 0.5) % by[1]
    return dict(px=round(bx[1], 3), py=round(by[1], 3), ox=round(ox, 2), oy=round(oy, 2), W=int((w - ox) / bx[1] + 0.5), H=int((h - oy) / by[1] + 0.5)), (bx[0], by[0]), (x0, y0, x1, y1)


def light_cells(arr, thr=214, sat=12):
    return (arr.min(axis=2) >= thr) & ((arr.max(axis=2) - arr.min(axis=2)) <= sat)


def text_cells(idx, grid, box=None, margin=0.25, dark=90, minpx=4, rel=50, light_rel=130):
    """células com texto ESCURO (o código escrito dentro, preto): pelo menos `minpx` pixels bem escuros no miolo da célula (a borda, onde passa a linha da grade e vaza a franja do contorno vizinho, fica de fora)
    e também `rel` abaixo da luminosidade típica da própria célula (um marrom escuro inteiro não é texto); os números azul-acinzentados da régua e as marcas d'água claras não contam"""
    im = Image.open(r6.FILES[idx]).convert('RGB')
    if box: im = im.crop(tuple(box))
    a = np.array(im.convert('L')).astype(np.float32)
    H, W = grid['H'], grid['W']; px, py, ox, oy = grid['px'], grid['py'], grid['ox'], grid['oy']
    out = np.zeros((H, W), bool)
    for y in range(H):
        for x in range(W):
            y0, y1 = int(round(oy + (y + margin) * py)), int(round(oy + (y + 1 - margin) * py)); x0, x1 = int(round(ox + (x + margin) * px)), int(round(ox + (x + 1 - margin) * px))
            if y0 < 0 or x0 < 0 or y1 > a.shape[0] or x1 > a.shape[1] or y1 <= y0 or x1 <= x0: continue
            blk = a[y0:y1, x0:x1]; med = float(np.median(blk))
            lim = med - light_rel if med >= 200 else min(dark, med - rel)          # o código escrito em célula clara é fino e claro (anti-serrilhado): limiar relativo à célula
            m = blk <= lim
            if int(m.sum()) < minpx: continue
            # o contorno preto da célula VIZINHA (grade com fase um pouco fora) entra na janela como uma LINHA de ponta a ponta: letra e número nunca ocupam a largura (ou a altura) toda da janela
            if bool((m.sum(axis=1) >= 0.85 * m.shape[1]).any()) or bool((m.sum(axis=0) >= 0.85 * m.shape[0]).any()): continue
            out[y, x] = True
    return out


def has_codes(arr, txt, frac=0.5):
    """o gráfico traz o código escrito nos quadradinhos? entre as células coloridas (nem claras nem pretas) a fração com texto escuro dentro: sem código, o `txt` só pegaria a franja escura do contorno vizinho"""
    a = arr.astype(float); mx = a.max(axis=2); mn = a.min(axis=2); lum = a.mean(axis=2)
    mid = (lum > 70) & (lum < 225) & ((mx - mn) > 25)
    n = int(mid.sum())
    if n < 12: return False
    return float((txt & mid).sum()) / n >= frac


def _near_white(a):
    return (a.min(axis=-1) >= 232) & ((a.max(axis=-1) - a.min(axis=-1)) <= 14)


def ruler_bounds(arr, tol=34.0, depth=6, minfrac=0.7, rare=0.03, rounds=2):
    """a RÉGUA numerada que a captura põe em volta do gráfico (células de uma cor só, lavanda ou cinza, com o número escrito) e as FICHAS DA LEGENDA que vêm logo depois dela: acha a cor da régua nas linhas
    das pontas (a cor mais comum que quase não aparece no miolo) e corta cada lado na linha de régua mais externa (até `depth` linhas para dentro), levando junto tudo que está para fora dela (a legenda).
    Devolve (y0, y1, x0, x1) em células (fim exclusivo) e a cor da régua (ou None)."""
    H, W, _ = arr.shape
    a = arr.astype(float)
    if H < 12 or W < 12: return (0, H, 0, W), None
    edge = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    edge = edge[~_near_white(edge)]
    if len(edge) < 10: return (0, H, 0, W), None
    q = Counter(tuple(int(v) // 12 * 12 + 6 for v in c) for c in edge)
    inner = a[3:H - 3, 3:W - 3].reshape(-1, 3)
    ruler = None
    for c, n in q.most_common(4):
        cc = np.array(c, float)
        share = float((np.sqrt(((inner - cc) ** 2).sum(axis=1)) <= tol).mean()) if len(inner) else 1.0
        if share < rare and n >= 0.2 * (2 * (H + W)) * 0.3: ruler = cc; break
    if ruler is None: return (0, H, 0, W), None
    y0, y1, x0, x1 = 0, H, 0, W
    def match_row(y, xa, xb):
        seg = a[y, xa:xb]; return float((np.sqrt(((seg - ruler) ** 2).sum(axis=1)) <= tol).mean()) if len(seg) else 0.0
    def match_col(x, ya, yb):
        seg = a[ya:yb, x]; return float((np.sqrt(((seg - ruler) ** 2).sum(axis=1)) <= tol).mean()) if len(seg) else 0.0
    for _ in range(rounds):
        for d in range(depth):          # em cima
            if y0 + d < y1 and match_row(y0 + d, x0, x1) >= minfrac: y0 = y0 + d + 1; break
        for d in range(depth):          # embaixo
            if y1 - 1 - d >= y0 and match_row(y1 - 1 - d, x0, x1) >= minfrac: y1 = y1 - 1 - d; break
        for d in range(depth):          # à esquerda
            if x0 + d < x1 and match_col(x0 + d, y0, y1) >= minfrac: x0 = x0 + d + 1; break
        for d in range(depth):          # à direita
            if x1 - 1 - d >= x0 and match_col(x1 - 1 - d, y0, y1) >= minfrac: x1 = x1 - 1 - d; break
    return (y0, y1, x0, x1), ruler


def rgb2lab(a):
    """sRGB (0-255, shape (..., 3)) -> Lab (D65), vetorizado"""
    a = np.asarray(a, float) / 255.0
    lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    m = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]])
    xyz = (lin @ m.T) / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16.0 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], axis=-1)


def noise_level(arr, mask=None):
    """ruído de cor da fonte: mediana, entre as células (da figura, se mask), do MENOR ΔE (Lab) para uma das 4 vizinhas. Fonte limpa (render do app, cores exatas): ~0; JPEG ou imagem esticada: 2-6"""
    lab = rgb2lab(arr); H, W, _ = lab.shape
    best = np.full((H, W), 1e9)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        a = lab[max(0, dy):H + min(0, dy), max(0, dx):W + min(0, dx)]; b = lab[max(0, -dy):H + min(0, -dy), max(0, -dx):W + min(0, -dx)]
        d = np.sqrt(((a - b) ** 2).sum(-1))
        sl = (slice(max(0, dy), H + min(0, dy)), slice(max(0, dx), W + min(0, dx)))
        best[sl] = np.minimum(best[sl], d)
    vals = best[mask] if mask is not None and mask.any() else best.reshape(-1)
    return float(np.median(vals)), float(np.percentile(vals, 60))


def snap_lab(arr, tol=8.0, step=2, maxn=2200):
    """funde as cores parecidas (ruído de JPEG / imagem esticada) por DENSIDADE: as cores dentro de `tol` (ΔE Lab) da mais cercada de vizinhas viram UMA só (a média ponderada do grupo); depois o grupo seguinte, e assim por diante.
    Não encadeia (cada cor é comparada com o centro do grupo, não com a vizinha) e nunca junta cores a mais de `tol` do centro."""
    H, W, _ = arr.shape
    while True:
        q = (np.round(arr / step) * step).astype(int).reshape(-1, 3)
        keys, inv, cnt = np.unique(q, axis=0, return_inverse=True, return_counts=True)
        if len(keys) <= maxn: break
        step *= 2
    lab = rgb2lab(keys)
    d = np.sqrt(((lab[:, None, :] - lab[None, :, :]) ** 2).sum(-1))
    within = d <= tol
    dens = (within * cnt[None, :]).sum(1)
    order = np.lexsort((-cnt, -dens))
    assigned = -np.ones(len(keys), int); ng = 0
    for i in order:
        if assigned[i] >= 0: continue
        m = within[i] & (assigned < 0)
        assigned[m] = ng; ng += 1
    cols = np.zeros((ng, 3))
    for g in range(ng):
        m = assigned == g; cols[g] = (keys[m] * cnt[m][:, None]).sum(0) / cnt[m].sum()
    return cols[assigned[inv.reshape(-1)]].reshape(H, W, 3)


def comps(fg):
    n, lab, st, cen = cv2.connectedComponentsWithStats(fg.astype(np.uint8), connectivity=8)
    H, W = fg.shape; out = []
    for k in range(1, n):
        x, y, w, h, a = [int(v) for v in st[k]]
        fill = a / float(w * h); ratio = min(w, h) / float(max(w, h))
        ring = (w >= 0.5 * W or h >= 0.5 * H) and fill < 0.25 and a >= 8
        bar = ratio < 0.15 and max(w, h) >= 0.5 * max(W, H)
        out.append(dict(k=k, a=a, box=(x, y, w, h), ring=ring, bar=bar, cen=(float(cen[k][0]), float(cen[k][1]))))
    return n, lab, out


def prep(idx, grid=None, box=None, roi=None, pmin=6, pmax=60, maxcells=9000, txtmode=True, dist=8, info=None, light_rel=130, lab_tol=0, ring=None):
    """arr (cor dominante por célula), txt (código escuro escrito), sn (cores fundidas) da imagem (ou da caixa `box` em pixels); autogrid se não há grade"""
    if grid is None: grid, score = auto_grid(idx, box, roi, pmin, pmax)
    else: score = None
    if grid['W'] * grid['H'] > maxcells: raise ValueError('grade grande: %dx%d células (passo %s): pixel art sem linhas? use pix_grid' % (grid['W'], grid['H'], grid['px']))
    arr = r6.load_cells(idx, px=grid, crop_img=tuple(box) if box else None, mode=True, ring=ring)          # ring=(r0, r1): mediana do ANEL da célula (a borda, sem o código escrito no centro): para células escuras com código preto
    txt = text_cells(idx, grid, box, light_rel=light_rel) if txtmode else None
    sn = r6.snap(arr, dist)
    if lab_tol:          # fusão por densidade em Lab: o ruído de JPEG de uma imagem esticada (cada tom de bege vira uma conta diferente) volta a ser UMA cor ('auto' = pelo ruído medido na fonte)
        if lab_tol == 'auto':
            n1, n2 = noise_level(arr, ~light_cells(arr))
            tol = 0.0 if n2 < 2.0 else min(9.0, 2.2 * n2)
            if info is not None: info['noise'] = (round(n1, 2), round(n2, 2))
        else: tol = float(lab_tol)
        if tol > 0: sn = snap_lab(sn, tol)
        if info is not None: info['lab_tol'] = round(tol, 2)
    if info is not None: info.update(grid=grid, score=score, cells=(arr.shape[1], arr.shape[0]))
    return arr, txt, sn


def background(arr, txt=None, thr=214, sat=12, bgtol=26, extra_bg=(), flood=True, bgcolors=()):
    H, W, _ = arr.shape
    bg = light_cells(arr, thr, sat)
    if txt is not None: bg = bg & ~txt
    ref = np.median(np.array([arr[0, 0], arr[0, W - 1], arr[H - 1, 0], arr[H - 1, W - 1]]), axis=0)
    if flood and not (ref.min() >= thr and ref.max() - ref.min() <= sat): bg |= r6.flood_bg(arr, bgtol, None, None)       # fundo colorido (cinza, azul…): inundação a partir da borda
    for rf, tl in extra_bg: bg |= r6.flood_bg(arr, tl, None, rf)
    for rf, tl in bgcolors: bg |= (np.sqrt(((arr.astype(float) - np.array(rf, float)) ** 2).sum(axis=2)) <= tl)       # toda célula desta cor é fundo (mesmo sem ligação com a borda)
    return bg


def fill_holes(M):
    """brancos FECHADOS dentro de M: o que não alcança a borda da grade passando só por células fora de M é conta"""
    H, W = M.shape; out = ~M
    reach = np.zeros_like(out)
    st = [(yy, xx) for yy in range(H) for xx in range(W) if (yy in (0, H - 1) or xx in (0, W - 1)) and out[yy, xx]]
    for q in st: reach[q] = True
    while st:
        yy, xx = st.pop()
        for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (yy + da, xx + db)
            if 0 <= q[0] < H and 0 <= q[1] < W and out[q] and not reach[q]: reach[q] = True; st.append(q)
    return M | (out & ~reach)


def legend_rows(cand, main):
    """as AMOSTRAS DA LEGENDA (fileira de quadradinhos coloridos embaixo do gráfico): peças pequenas (até 14 contas, 5 de lado) alinhadas na mesma faixa de altura, 4 ou mais, espalhadas na horizontal"""
    small = [c for c in cand if c['k'] != main['k'] and c['a'] <= 14 and max(c['box'][2], c['box'][3]) <= 5]
    small.sort(key=lambda c: c['cen'][1]); out = set(); i = 0
    while i < len(small):
        grp = [small[i]]; j = i + 1
        while j < len(small) and abs(small[j]['cen'][1] - np.mean([g['cen'][1] for g in grp])) <= 2.0: grp.append(small[j]); j += 1
        xs = [g['cen'][0] for g in grp]
        if len(grp) >= 4 and (max(xs) - min(xs)) >= 8: out |= {g['k'] for g in grp}
        i = j
    return out


def figure_mask(bg, near=3, min_rel=0.05, ring_ok=False, legend=True, fill=True):
    """a figura: maior peça do que não é fundo (sem anel de moldura nem faixa preta), mais as peças pequenas coladas nela (menos as amostras da legenda)"""
    H, W = bg.shape
    n, lab, cs = comps(~bg)
    cand = [c for c in cs if (ring_ok or not c['ring']) and not c['bar']] or cs
    if not cand: return np.zeros((H, W), bool)
    main = max(cand, key=lambda c: c['a'])
    keep = {main['k']}
    leg = legend_rows(cand, main) if legend else set()
    reach = cv2.dilate((lab == main['k']).astype(np.uint8), np.ones((2 * int(near) + 1, 2 * int(near) + 1), np.uint8)).astype(bool)          # até `near` células de distância da peça principal
    for c in cand:
        if c['k'] == main['k'] or c['k'] in leg or c['a'] < max(6, min_rel * main['a']): continue
        cx, cy, cw, ch = c['box']
        if max(cw, ch) >= 3 * min(cw, ch) and c['a'] >= 0.6 * cw * ch: continue         # barra alongada e cheia (legenda, marca d'água, faixa de título): não é peça do desenho
        if (reach & (lab == c['k'])).any(): keep.add(c['k'])
    M = np.isin(lab, list(keep))
    return fill_holes(M) if fill else M


def peel_frame(M, layers=3, frac=0.7):
    """tira a MOLDURA que a captura desenha em volta do gráfico e que encostou na figura (a figura ficou ligada a ela): enquanto a linha ou a coluna de uma ponta da caixa de M tem >= frac de contas,
    ela sai (no máximo `layers` vezes por lado)"""
    M = M.copy()
    for _ in range(layers):
        if not M.any(): break
        ys, xs = np.nonzero(M); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max(); done = True
        for side in 'tblr':
            if side == 't': line = M[y0, x0:x1 + 1]
            elif side == 'b': line = M[y1, x0:x1 + 1]
            elif side == 'l': line = M[y0:y1 + 1, x0]
            else: line = M[y0:y1 + 1, x1]
            if len(line) >= 6 and line.mean() >= frac:
                if side == 't': M[y0, :] = False
                elif side == 'b': M[y1, :] = False
                elif side == 'l': M[:, x0] = False
                else: M[:, x1] = False
                done = False
        if done: break
    return M


def drop_gray_pieces(M, arr, max_area=60):
    """as CAIXAS CINZAS de marca d'água que o app põe por cima do gráfico (texto cinza em retângulo): peças soltas (menos a maior), pequenas e só de cinza, saem"""
    n, lab = cv2.connectedComponents(M.astype(np.uint8), connectivity=8)
    if n <= 2: return M
    sizes = [(int((lab == k).sum()), k) for k in range(1, n)]; main = max(sizes)[1]
    M = M.copy()
    for a, k in sizes:
        if k == main or a > max_area: continue
        px = arr[lab == k].astype(float); sat = float((px.max(axis=1) - px.min(axis=1)).mean()); lum = float(px.mean())
        if sat < 30 and 70 < lum < 225: M[lab == k] = False
    return M


def remove_plate(M, arr, plate_dist=3):
    """gráfico com um fundo BRANCO preenchido de H2 (o código escrito em todas as células, o retângulo inteiro é "conta"): o branco ligado à borda da caixa da figura sai, MENOS quando ele é só um contorno fino
    (até plate_dist-1 contas de espessura: o contorno branco de adesivo/chaveiro que o desenho tem de propósito)"""
    if not M.any(): return M
    ys, xs = np.nonzero(M); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    sub = M[y0:y1, x0:x1]
    white = (arr[y0:y1, x0:x1].min(axis=2) >= 244) & ((arr[y0:y1, x0:x1].max(axis=2) - arr[y0:y1, x0:x1].min(axis=2)) <= 8) & sub
    n, lab = cv2.connectedComponents(white.astype(np.uint8), connectivity=4)
    border = set(lab[0, :].tolist()) | set(lab[-1, :].tolist()) | set(lab[:, 0].tolist()) | set(lab[:, -1].tolist()); border.discard(0)
    outer = np.isin(lab, list(border)) & white
    if not outer.any(): return M
    pad = np.pad(outer.astype(np.uint8), 1)
    dist = cv2.distanceTransform(pad, cv2.DIST_L1, 3)[1:-1, 1:-1]
    if dist.max() < plate_dist: return M
    M = M.copy(); M[y0:y1, x0:x1] &= ~outer
    return M


def _segs(rows):
    H = len(rows); out = []; y = 0
    while y < H:
        if rows[y].strip('.'):
            y0 = y
            while y < H and rows[y].strip('.'): y += 1
            out.append((y0, y))
        else: y += 1
    return out


def _span(rows, seg):
    cols = [x for yy in range(seg[0], seg[1]) for x, c in enumerate(rows[yy]) if c != '.']
    return (max(cols) - min(cols) + 1) if cols else 0


def trim_strips(rows, wfrac=0.4, hmax=5, minmain=8):
    """tira as TIRAS de legenda / cabeçalho / rótulo que ficaram coladas no gráfico, separadas dele por uma linha (ou coluna) vazia: faixa de até `hmax` contas que ocupa >= `wfrac` da largura (ou da altura)"""
    rows = O.trim(rows)
    for _ in range(6):
        changed = False
        for tr in (False, True):
            r = [''.join(c) for c in zip(*rows)] if tr else rows
            sg = _segs(r)
            if len(sg) >= 2:
                W = len(r[0])
                last, first = sg[-1], sg[0]
                if last[1] - last[0] <= hmax and _span(r, last) >= wfrac * W and (last[0] - first[0]) >= minmain:
                    r = r[:last[0]]; changed = True
                else:
                    sg = _segs(r)
                    first = sg[0]; last = sg[-1]
                    if len(sg) >= 2 and first[1] - first[0] <= hmax and _span(r, first) >= wfrac * W and (last[1] - first[1]) >= minmain:
                        r = r[first[1]:]; changed = True
            rows = [''.join(c) for c in zip(*r)] if tr else r
            rows = O.trim(rows)
        if not changed: break
    return rows


def split_letters(sn, M, pick, colmap=(), minde=4.0, maxde=8.0, slack=5.0):
    """cada cor DISTINTA do gráfico é uma conta distinta no original (o código escrito em cada célula): duas cores bem diferentes (ΔE2000 >= minde) não podem cair na MESMA conta do kit quando existe outra conta
    parecida e livre (marrom muito escuro × preto, cinza claro × branco): a menos frequente do grupo vai para a conta livre mais próxima (ΔE <= maxde e no máximo `slack` pior que a escolha original).
    Devolve um dict cor (r, g, b) -> letra, só com os desvios da escolha padrão."""
    from collections import Counter
    ys, xs = np.nonzero(M)
    cnt = Counter(tuple(int(v) for v in sn[y, x]) for y, x in zip(ys, xs))
    letter = {c: pick(c) for c in cnt}
    lab = {c: np.array(r5.T.rgb2lab(np.array(c, float))) for c in cnt}
    byl = {}
    for c, l in letter.items(): byl.setdefault(l, []).append(c)
    used = set(letter.values())
    forced = {c for c in cnt for (rgb, tl, lt) in colmap if sum((a - b) ** 2 for a, b in zip(c, rgb)) ** 0.5 <= tl}
    cand = [i for i, c in enumerate(r5._A_COL) if not c.get('alias') and c['code'] != 'H1']          # H1 = a conta transparente: nunca entra num rosto ou branco (regra dele)
    out = {}
    todo = []
    for l, cs in byl.items():
        if len(cs) < 2: continue
        cs.sort(key=lambda c: -cnt[c]); dom = cs[0]
        for c in cs[1:]:
            if c in forced: continue
            if float(r5._de2000(lab[dom], np.array([lab[c]]))[0]) >= minde: todo.append(c)
    todo.sort(key=lambda c: -cnt[c])
    for c in todo:
        d_cur = float(r5._de2000(lab[c], r5._A_LAB[[r5._A_LET.index(letter[c])]])[0])
        d = r5._de2000(lab[c], r5._A_LAB)
        best = None
        for i in np.argsort(d + r5._A_EXTRA_PEN):          # as translúcidas (2026-11-17) só valem se forem claramente mais parecidas: a ordem leva a margem, a distância de cada uma continua a verdadeira
            i = int(i)
            if i not in cand: continue
            lt = r5._A_LET[i]
            if lt in used: continue
            if d[i] <= maxde and d[i] <= d_cur + slack: best = lt
            break          # só a conta livre MAIS PRÓXIMA conta (as seguintes são piores)
        if best:
            out[c] = best; used.add(best)
    return out


def render(sn, M, colmap=(), despeckle=False, post=None, strips=True, split=True):
    H, W, _ = sn.shape
    over = split_letters(sn, M, r6.mapc, colmap) if split and M.any() else {}

    def pick(c):
        for (rgb, tl, letter) in colmap:
            if sum((a - b) ** 2 for a, b in zip(c, rgb)) ** 0.5 <= tl: return letter
        k = tuple(int(v) for v in c)
        if k in over: return over[k]
        return r6.mapc(c)
    rows = O.trim([''.join(pick(sn[y, x]) if M[y, x] else '.' for x in range(W)) for y in range(H)])
    if strips: rows = trim_strips(rows)
    if despeckle and r5._PAL120_MODE == '120': rows = r5.despeckle120(rows)
    if post: rows = post(rows)
    return O.trim(rows)


def A(idx, grid=None, box=None, crop=None, thr=214, sat=12, txtmode=True, colmap=(), extra_bg=(), despeckle=False, drop_boxes=None, ring_ok=False, near=3, min_rel=0.05, plate=None, plate_dist=3,
      roi=None, pmin=6, pmax=60, maxcells=9000, dist=8, post=None, info=None, frame=0, legend=True, dropgray=False, flood=True, bgcolors=(), close=0, strips=True, fill=True, pix=None, ext=True, ruler=True, light_rel=130, lab_tol=0, ring=None):
    """figura de um gráfico (captura inteira ou a caixa `box` em pixels); devolve as linhas (sem fit50: o `fin` do chamador faz).
    txtmode: célula clara COM código escuro escrito é conta (H2); False = só célula não clara é conta (gráfico sem texto, ou com um fundo branco todo preenchido de H2)
    plate=None: tira sozinho o fundo branco de H2 preenchido (False desliga; um número = espessura mínima em contas).
    crop = (y0, y1, x0, x1) em células; drop_boxes = [(y0, y1, x0, x1)] em células (inclusivo): tira da figura; extra_bg = [(rgb, tol)]: mais cores de fundo"""
    if grid is None and pix:
        grid = pix_grid(idx, pix[0], pix[1], box, crop=bool(box))[0]
    if info is None: info = {}
    arr, txt, sn = prep(idx, grid, box, roi, pmin, pmax, maxcells, txtmode, dist, info, light_rel, lab_tol, ring)
    if crop is None and ext:          # só o retângulo do gráfico (pelas linhas da grade): legenda, rótulos e margem ficam fora; ext='force' vale mesmo com a grade fraca; ext=(y0, y1, x0, x1) = retângulo dado
        crop = tuple(ext) if isinstance(ext, (tuple, list)) else graph_extent(idx, info['grid'], box, min_q=(0.0 if ext == 'force' else 0.6))
        info['extent'] = crop
    if crop:
        arr = arr[crop[0]:crop[1], crop[2]:crop[3]]; sn = sn[crop[0]:crop[1], crop[2]:crop[3]]
        if txt is not None: txt = txt[crop[0]:crop[1], crop[2]:crop[3]]
    if ruler:          # a régua numerada (e a legenda de fichas depois dela) fica fora
        rb, rc = ruler_bounds(arr)
        if rb != (0, arr.shape[0], 0, arr.shape[1]):
            arr = arr[rb[0]:rb[1], rb[2]:rb[3]]; sn = sn[rb[0]:rb[1], rb[2]:rb[3]]
            if txt is not None: txt = txt[rb[0]:rb[1], rb[2]:rb[3]]
            info['ruler'] = rb
    if txt is not None and txtmode != 'force' and not has_codes(arr, txt): txt = None          # sem código escrito nas células: o texto não conta
    bg = background(arr, txt, thr, sat, extra_bg=extra_bg, flood=flood, bgcolors=bgcolors)
    if close: bg = ~cv2.morphologyEx((~bg).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((close, close), np.uint8)).astype(bool)          # fecha vãos de 1-2 contas no contorno (branco sobre branco)
    M = figure_mask(bg, near, min_rel, ring_ok, legend, fill)
    if frame: M = fill_holes(peel_frame(M, int(frame)))
    if dropgray: M = drop_gray_pieces(M, arr)
    if plate is None or plate: M = remove_plate(M, arr, plate_dist if plate in (None, True) else int(plate))
    if drop_boxes:
        for y0, y1, x0, x1 in drop_boxes: M[y0:y1 + 1, x0:x1 + 1] = False
    if info is not None: info['text_ratio'] = round(float((txt & M).sum()) / max(1, int(M.sum())), 2) if txt is not None else None
    return render(sn, M, colmap, despeckle, post, strips)


def figures(idx, grid=None, box=None, min_cells=25, rowh=None, thr=214, sat=12, txtmode=True, colmap=(), extra_bg=(), ring_ok=True, post=None, info=None, maxcells=9000, dist=8, merge=0, bgcolors=(), flood=True, pix=None, pmin=6, pmax=60, close=0, max_cells=None, keep=None, max_w=0, split=0, lab_tol=0, ring=None):
    """TODAS as figuras de uma folha (cada peça com pelo menos min_cells contas), em ordem de leitura (faixas de altura rowh em células; sem rowh, por y do centro): lista de linhas.
    merge = distância em células para juntar peças próximas na mesma figura (olho, mão, estrela separados do corpo)"""
    if grid is None and pix: grid = pix_grid(idx, pix[0], pix[1], box)[0]
    arr, txt, sn = prep(idx, grid, box, None, pmin, pmax, maxcells, txtmode, dist, info, 130, lab_tol, ring)
    if txt is not None and txtmode != 'force' and not has_codes(arr, txt): txt = None
    bg = background(arr, txt, thr, sat, extra_bg=extra_bg, flood=flood, bgcolors=bgcolors)
    if close: bg = ~cv2.morphologyEx((~bg).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((close, close), np.uint8)).astype(bool)
    if keep:          # (y0, y1, x0, x1) em células: só o que está dentro vale (fora: fundo)
        kk = np.ones_like(bg); kk[keep[0]:keep[1], keep[2]:keep[3]] = False; bg = bg | kk
    fg = ~bg
    if merge: grp = cv2.dilate(fg.astype(np.uint8), np.ones((2 * merge + 1, 2 * merge + 1), np.uint8)).astype(bool)
    else: grp = fg
    n, lab, cs = comps(grp)
    out = []
    for c in cs:
        if c['ring'] and not ring_ok: continue
        if c['bar']: continue
        M = (lab == c['k']) & fg
        if int(M.sum()) < min_cells or (max_cells and int(M.sum()) > max_cells) or (max_w and c['box'][2] > max_w): continue
        out.append((c, fill_holes(M)))
    if split:          # figuras largas demais (dois sprites encostados): corta nas colunas mais vazias, uma por sprite
        parts = []
        for c, M in out:
            x, y, w, h = c['box']
            n = int(round(w / float(split)))
            if n < 2 or w < 1.6 * split: parts.append((c, M)); continue
            cuts = [x]
            for k in range(1, n):
                guess = x + int(round(k * w / float(n))); lo, hi = max(x + 2, guess - 3), min(x + w - 2, guess + 4)
                cols = [(int(M[:, cc].sum()), abs(cc - guess), cc) for cc in range(lo, hi)]
                cuts.append(min(cols)[2])
            cuts.append(x + w)
            for a, b in zip(cuts[:-1], cuts[1:]):
                M2 = np.zeros_like(M); M2[:, a:b] = M[:, a:b]
                if int(M2.sum()) < min_cells: continue
                ys, xs = np.nonzero(M2); c2 = dict(c); c2['box'] = (int(xs.min()), int(ys.min()), int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)); c2['cen'] = (float(xs.mean()), float(ys.mean()))
                parts.append((c2, M2))
        out = parts
    if rowh: out.sort(key=lambda t: (int(t[0]['cen'][1] // rowh), t[0]['cen'][0]))
    else: out.sort(key=lambda t: (t[0]['cen'][1], t[0]['cen'][0]))
    res = [render(sn, M, colmap, False, post) for c, M in out]
    if info is not None: info['boxes'] = [c['box'] for c, M in out]
    return res


def tile_boxes(idx, pad=1.0, **kw):
    """caixas EM PIXELS (x0, y0, x1, y1) de cada figura de uma folha, na ordem de leitura de `figures` (cada ladrilho colado na folha tem a PRÓPRIA grade: converter cada um pela caixa dá a grade certa)"""
    info = {}
    figures(idx, info=info, **kw)
    g = info['grid']; im = Image.open(r6.FILES[idx]); W, H = im.size
    out = []
    for (x, y, w, h) in info['boxes']:
        x0 = max(0, int(round(g['ox'] + (x - pad) * g['px']))); y0 = max(0, int(round(g['oy'] + (y - pad) * g['py'])))
        x1 = min(W, int(round(g['ox'] + (x + w + pad) * g['px']))); y1 = min(H, int(round(g['oy'] + (y + h + pad) * g['py'])))
        out.append((x0, y0, x1, y1))
    return out
