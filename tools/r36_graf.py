"""Remessa 36: ajudas para ler os gráficos de contas (extensões do r35_graf, sem alterá-lo).
  - `hull_cells()` / `mask_outside()`: as capturas trazem, por cima da grade VAZIA, o que não é conta (linhas guia TRACEJADAS em diagonal, losangos rosa, marca d'água de texto, estrelinhas de app) e a leitura
    pela TINTA (célula com algo escrito = conta) conta isso como conta. Conta de verdade fica sempre junto da figura: o "casco" = as células de cor (não é fundo claro) engordadas em `dil` células;
    `mask_outside` pinta de fundo o miolo de toda célula FORA do casco (nada de conta lá) e deixa o resto como está;
  - `row_chips()`: a cor de cada ficha da LEGENDA quando as fichas estão numa fileira de passo regular (a conta da legenda tem a cor da conta no gráfico);
  - `ink_report()`: quantas células têm tinta (dentro e fora do casco) contra o total da legenda: se bate, a grade, a margem e a limpeza estão certas;
  - `overlay()`: a grade da leitura desenhada em cima da imagem (para conferir olhando)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, cv2
from PIL import Image
import r35_graf as GF


def cell_boxes(grid, margin=0.0):
    px, py, ox, oy, W, H = (grid[k] for k in ('px', 'py', 'ox', 'oy', 'W', 'H'))
    for r in range(H):
        for c in range(W):
            x0 = ox + c * px; y0 = oy + r * py
            yield r, c, int(round(y0 + margin)), int(round(y0 + py - margin)), int(round(x0 + margin)), int(round(x0 + px - margin))


def hull_cells(im, grid, dil=2, close=0, light=225, flat=14, extra_bg=None):
    """matriz H×W (bool): True nas células do casco. Célula de cor = a mediana do miolo não é fundo claro e liso (todos os canais >= `light` e max-min <= `flat`); o casco é isso engordado em `dil` células
    (e fechado em `close`, para entrar o branco do meio da figura)"""
    H, W = grid['H'], grid['W']
    col = np.zeros((H, W), bool)
    for r, c, ya, yb, xa, xb in cell_boxes(grid, margin=0.28 * min(grid['px'], grid['py'])):
        if yb <= ya or xb <= xa: continue
        v = np.median(im[ya:yb, xa:xb].reshape(-1, 3), axis=0)
        bg = (v.min() >= light and v.max() - v.min() <= flat)
        if extra_bg is not None and extra_bg(v): bg = True
        col[r, c] = not bg
    m = col.astype(np.uint8)
    k = np.ones((3, 3), np.uint8)
    if close: m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((2 * close + 1, 2 * close + 1), np.uint8))
    if dil: m = cv2.dilate(m, k, iterations=dil)
    return m.astype(bool), col


def mask_outside(im, grid, dil=2, close=0, margin=1.0, **kw):
    """pinta de fundo o miolo (menos `margin` px da borda) das células FORA do casco; devolve (imagem nova, matriz do casco)"""
    hull, col = hull_cells(im, grid, dil=dil, close=close, **kw)
    out = im.copy()
    bgv = np.median(im[(im.min(axis=2) >= 235)].reshape(-1, 3), axis=0).astype(np.uint8)
    for r, c, ya, yb, xa, xb in cell_boxes(grid, margin=margin):
        if hull[r, c] or yb <= ya or xb <= xa: continue
        out[ya:yb, xa:xb] = bgv
    return out, hull


def diag_lines(im, thr=175, sat=40, min_len=90, gap=18, slope_tol=0.25):
    """segmentos longos e DIAGONAIS (inclinação perto de ±1) feitos de pixels cinza-escuros finos (as linhas guia tracejadas das capturas Mard221); [(x1, y1, x2, y2)]"""
    a = im.astype(np.int16)
    gray = a.mean(axis=2); s = a.max(axis=2) - a.min(axis=2)
    m = ((gray < thr) & (s < sat)).astype(np.uint8) * 255
    thick = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))          # tira o que é grosso (régua azul, linhas pretas da grade, texto em bloco): fica o traço fino
    m = cv2.bitwise_and(m, cv2.bitwise_not(cv2.dilate(thick, np.ones((3, 3), np.uint8))))
    ls = cv2.HoughLinesP(m, 1, np.pi / 180, threshold=40, minLineLength=min_len, maxLineGap=gap)
    out = []
    if ls is None: return out
    for x1, y1, x2, y2 in np.asarray(ls).reshape(-1, 4):
        dx, dy = x2 - x1, y2 - y1
        if dx == 0: continue
        if abs(abs(dy / dx) - 1.0) <= slope_tol: out.append((int(x1), int(y1), int(x2), int(y2)))
    return out


def clean_diag(im, width=5, **kw):
    """repinta as linhas diagonais tracejadas SÓ onde o fundo em volta é claro (fora das contas coloridas): cada linha achada é estendida pela imagem inteira e os pixels cinza-escuros finos sobre ela, com
    fundo claro por perto, viram o fundo (cv2.inpaint). Onde a linha passa por cima de uma conta de cor nada muda."""
    h, w = im.shape[:2]
    ls = diag_lines(im, **kw)
    mask = np.zeros((h, w), np.uint8)
    for x1, y1, x2, y2 in ls:
        k = (y2 - y1) / (x2 - x1); b = y1 - k * x1
        cv2.line(mask, (0, int(round(b))), (w - 1, int(round(k * (w - 1) + b))), 255, width)
    a = im.astype(np.int16); gray = a.mean(axis=2); s = a.max(axis=2) - a.min(axis=2)
    dark = ((gray < 215) & (s < 40)).astype(np.uint8) * 255
    light = ((a.min(axis=2) >= 225) & (s <= 14)).astype(np.uint8)
    lightfrac = cv2.blur(light.astype(np.float32), (7, 7))          # fração de fundo claro na vizinhança
    m = cv2.bitwise_and(mask, dark)
    m[lightfrac < 0.55] = 0
    m = cv2.dilate(m, np.ones((3, 3), np.uint8))
    m[lightfrac < 0.45] = 0
    return cv2.inpaint(im, m, 3, cv2.INPAINT_TELEA)


def clean_all(im, grid, dil=2, close=0, diag=False):
    """a limpeza das capturas Mard221 (buquês): o miolo das células FORA do casco da figura é apagado (linha guia tracejada, marca d'água, losango, estrela de app). `diag=True` repinta antes as linhas
    diagonais, mas ISSO TAMBÉM APAGA o texto das contas brancas por onde a linha passa (o código fica por baixo do traço), e a conta sem tinta some do molde: não use; dentro do casco a linha só
    atrapalha as células vazias coladas na figura, e essas saem pela vizinhança (`nb_w` do cap_graph)"""
    im2 = clean_diag(im) if diag else im
    out, _ = mask_outside(im2, grid, dil=dil, close=close)
    return out


def patch_chips(idx, spec, dx=(-14, 14), dy=(-12, -8)):
    """cor de cada ficha da legenda: spec = [(código, cx, cy)] (centro da ficha na imagem inteira); mediana de uma faixa acima do código escrito. spec item com 5 números (código, cx, cy, dx0, dx1)
    usa essa faixa em x relativa ao centro"""
    import r6
    im = np.array(Image.open(r6.FILES[idx]).convert('RGB')).astype(np.float32)
    out = {}
    for it in spec:
        code, cx, cy = it[:3]
        a, b = (it[3], it[4]) if len(it) > 3 else dx
        sub = im[int(cy + dy[0]):int(cy + dy[1]) + 1, int(cx + a):int(cx + b) + 1].reshape(-1, 3)
        out[code] = tuple(int(round(v)) for v in np.median(sub, axis=0))
    return out


def line_mask(im, width=5, **kw):
    """máscara (bool) dos pixels sobre as linhas diagonais tracejadas (achadas por diag_lines NA IMAGEM ORIGINAL, estendidas pela imagem inteira): a tinta não conta esses pixels, então uma célula vazia
    só atravessada pela linha fica sem tinta e uma conta branca atravessada pela linha ainda tem as outras letras do código"""
    h, w = im.shape[:2]; m = np.zeros((h, w), np.uint8)
    for x1, y1, x2, y2 in diag_lines(im, **kw):
        k = (y2 - y1) / (x2 - x1); b = y1 - k * x1
        cv2.line(m, (0, int(round(b))), (w - 1, int(round(k * (w - 1) + b))), 255, width)
    return m > 0


def _ink_masked(im, grid, r, c, margin=None, thr=70.0, mask=None):
    """GF._ink com os pixels de `mask` (linhas guia) fora da conta"""
    if margin is None: margin = GF.cell_margin(grid)
    x0 = grid['ox'] + c * grid['px']; y0 = grid['oy'] + r * grid['py']
    xa, xb = int(round(x0 + margin)), int(round(x0 + grid['px'] - margin)); ya, yb = int(round(y0 + margin)), int(round(y0 + grid['py'] - margin))
    if yb <= ya or xb <= xa: return 0.0
    sub = im[ya:yb, xa:xb].astype(np.float32)
    q = (sub // 12).reshape(-1, 3).astype(int); keys = q[:, 0] * 10000 + q[:, 1] * 100 + q[:, 2]
    vals, cnt = np.unique(keys, return_counts=True)
    dom = sub.reshape(-1, 3)[keys == vals[np.argmax(cnt)]].mean(axis=0)
    d = np.linalg.norm(sub - dom, axis=2)
    if not (dom[0] > 150 and dom[1] < 120 and dom[2] < 120):
        d[(sub[..., 0] > 170) & (sub[..., 1] < 110) & (sub[..., 2] < 110)] = 0.0
    if mask is not None: d[mask[ya:yb, xa:xb]] = 0.0
    return float((d > thr).mean())


_HULL = {}


def _hull_map(im, grid, thr, sat, lum, dil, base):
    """(remessa 37) matriz H×W (bool): conta = célula CONFIANTE (miolo colorido: max-min > sat; ou escuro: luminosidade < lum) OU célula com tinta (código escrito, desvio >= thr) que está a até `dil` células de uma
    confiante. O fundo em volta, com a marca d'água e as linhas guia por cima, fica de fora; as contas brancas (H01/H02, só o código escrito) ficam porque a figura as cerca"""
    import scipy.ndimage as ndi
    key = (id(im), hash(im[::97, ::89].tobytes()), grid['px'], grid['py'], grid['ox'], grid['oy'], grid['W'], grid['H'], thr, sat, lum, dil)
    if key in _HULL: return _HULL[key]
    H, W = grid['H'], grid['W']; px, py = grid['px'], grid['py']; m2 = 0.28 * min(px, py)
    conf = np.zeros((H, W), bool); txt = np.zeros((H, W), bool)
    for r in range(H):
        for c in range(W):
            x0 = grid['ox'] + c * px; y0 = grid['oy'] + r * py
            ya, yb, xa, xb = int(round(y0 + m2)), int(round(y0 + py - m2)), int(round(x0 + m2)), int(round(x0 + px - m2))
            if yb <= ya or xb <= xa or ya < 0 or xa < 0 or yb > im.shape[0] or xb > im.shape[1]: continue
            v = np.median(im[ya:yb, xa:xb].reshape(-1, 3), axis=0)
            conf[r, c] = (v.max() - v.min() > sat) or (v.mean() < lum)
            txt[r, c] = base(im, grid, r, c, None, thr) >= 0.01
    hull = ndi.binary_dilation(conf, structure=np.ones((3, 3)), iterations=dil)
    res = (conf | txt) & hull
    _HULL.clear(); _HULL[key] = res
    return res


_TMPL = {}


def _tmpl_map(im, grid, sat, lum, dmin, dstrong, nthr, dil, n=13):
    """(remessa 37) a rosa em chamas 拼小豆: conta = (a) célula CONFIANTE (miolo colorido: max-min > sat; ou escuro: luminosidade < lum; o código escrito escurece o miolo das contas brancas até ~150, por isso `lum`
    é baixo) OU (b) célula pálida com o código escrito: correlação (NCC) da janela n×n em cinza com o MODELO do código impresso >= nthr. O modelo é a mediana das janelas das células não confiantes de tinta
    muito forte (desvio >= dstrong, dentro do casco). A marca d'água ('@ AnanDC' em cinza) atravessa células vazias e dá desvio de 130 a 240, mas não parece com o 'H01' impresso (NCC perto de 0); o código
    impresso, mesmo meio coberto por um traço da marca d'água, dá NCC de 0,56 a 0,95. Só vale perto da figura (a até `dil` células de uma confiante)."""
    import scipy.ndimage as ndi
    key = (id(im), hash(im[::97, ::89].tobytes()), grid['px'], grid['py'], grid['ox'], grid['oy'], grid['W'], grid['H'], sat, lum, dmin, dstrong, nthr, dil)
    if key in _TMPL: return _TMPL[key]
    H, W = grid['H'], grid['W']; px, py = grid['px'], grid['py']; m2 = 0.28 * min(px, py); mg = GF.cell_margin(grid)
    gray = (im[..., 0] * 0.299 + im[..., 1] * 0.587 + im[..., 2] * 0.114).astype(np.float64)
    conf = np.zeros((H, W), bool); D = np.zeros((H, W))
    for r in range(H):
        for c in range(W):
            x0 = grid['ox'] + c * px; y0 = grid['oy'] + r * py
            ya, yb, xa, xb = int(round(y0 + m2)), int(round(y0 + py - m2)), int(round(x0 + m2)), int(round(x0 + px - m2))
            if yb <= ya or xb <= xa or ya < 0 or xa < 0 or yb > im.shape[0] or xb > im.shape[1]: continue
            v = np.median(im[ya:yb, xa:xb].reshape(-1, 3), axis=0)
            conf[r, c] = (v.max() - v.min() > sat) or (v.mean() < lum)
            ya, yb, xa, xb = int(round(y0 + mg)), int(round(y0 + py - mg)), int(round(x0 + mg)), int(round(x0 + px - mg))
            s_ = im[ya:yb, xa:xb].astype(np.float32)
            q = (s_ // 12).reshape(-1, 3).astype(int); keys = q[:, 0] * 10000 + q[:, 1] * 100 + q[:, 2]
            vals, cnt = np.unique(keys, return_counts=True)
            dom = s_.reshape(-1, 3)[keys == vals[np.argmax(cnt)]].mean(axis=0)
            D[r, c] = float(np.linalg.norm(s_ - dom, axis=2).max())
    hull = ndi.binary_dilation(conf, structure=np.ones((3, 3)), iterations=dil)

    def crop(r, c, dx=0, dy=0):
        cx = grid['ox'] + (c + 0.5) * px + dx; cy = grid['oy'] + (r + 0.5) * py + dy
        x0 = int(round(cx - n / 2)); y0 = int(round(cy - n / 2))
        return gray[y0:y0 + n, x0:x0 + n]

    def norm(a):
        a = a - a.mean(); s_ = np.linalg.norm(a); return a / s_ if s_ > 0 else a
    h1 = ndi.binary_dilation(conf, structure=np.ones((3, 3)), iterations=1)
    cells = [(r, c) for r in range(H) for c in range(W) if (not conf[r, c]) and h1[r, c] and D[r, c] >= dstrong and 0 <= (grid['oy'] + r * py) and crop(r, c).shape == (n, n)]
    res = conf.copy()
    if cells:
        T = norm(np.median(np.stack([crop(r, c) for r, c in cells]), axis=0))
        for r in range(H):
            for c in range(W):
                if conf[r, c] or not hull[r, c] or D[r, c] < dmin: continue
                best = -1.0
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        a = crop(r, c, dx, dy)
                        if a.shape == (n, n): best = max(best, float((norm(a) * T).sum()))
                if best >= nthr: res[r, c] = True
    _TMPL.clear(); _TMPL[key] = res
    return res


def make_ink(mode='single', thr=70.0, light=225, flat=14, mask=None, sat=40, lum=215, dmin=15.0, dil=1, dstrong=300.0, nthr=0.55):
    """a função de tinta do r35_graf.cap_graph, com o limiar escolhido por gráfico.
    'single' = fração do miolo que se desvia da cor dominante em mais de `thr` (RGB euclidiano); thr alto (130 a 160) ignora marca d'água cinza-clara e linhas guia (a marca d'água não é escura).
    'two'    = célula de COR (a mediana do miolo não é fundo claro e liso) é conta (tinta 1,0): marca d'água fina não muda a cor dominante; célula CLARA só é conta se tem tinta escura (>= thr):
               o código escrito num branco H2/H12 é escuro e a marca d'água e a linha guia não
    'tmpl'   = (remessa 37) conta = célula confiante (colorida ou escura) OU célula pálida cujo texto casa (NCC) com o código impresso: separa o 'H01' impresso do traço da marca d'água (rosa em chamas 拼小豆)
    'hull'   = (remessa 37) conta = célula colorida ou escura (confiante) ou com tinta (desvio >= thr) a até `dil` células de uma confiante: a marca d'água fora da figura não conta (a rosa em chamas 拼小豆)
    'wm'     = (remessa 37) conta só se colorida E (mais escura que o fundo OU com tinta >= thr): a marca d'água clara por cima de tudo
    'lum'    = (remessa 37) como 'sat', mais: miolo mais escuro que o fundo (luminosidade < `lum`) com tinta mínima `dmin` também é conta (conta cinza com o código claro quase sem contraste)
    'sat'    = (remessa 37) célula de COR SATURADA (max-min do miolo > `sat`) é conta; a célula pouco saturada (conta pálida, branca, cinza ou preta, e o fundo com o tom das linhas guia laranja) só é conta se tem tinta
               (o código escrito, desvio >= thr da cor dominante): o fundo cinza com a linha guia laranja por perto tinha max-min 15 e passava por conta no modo 'two'"""
    base = (lambda im, grid, r, c, margin=None, thr=70.0: _ink_masked(im, grid, r, c, margin, thr, mask)) if mask is not None else GF._ink

    def f(im, grid, r, c, margin=None, thr_=None):
        if margin is None: margin = GF.cell_margin(grid)
        if mode == 'single': return base(im, grid, r, c, margin, thr)
        if mode == 'tmpl':          # (remessa 37) ver _tmpl_map
            m = _tmpl_map(im, grid, sat, lum, dmin, dstrong, nthr, dil)
            return 1.0 if (0 <= r < m.shape[0] and 0 <= c < m.shape[1] and m[r, c]) else 0.0
        if mode == 'hull':          # (remessa 37) ver _hull_map
            m = _hull_map(im, grid, thr, sat, lum, dil, base)
            return 1.0 if (0 <= r < m.shape[0] and 0 <= c < m.shape[1] and m[r, c]) else 0.0
        x0 = grid['ox'] + c * grid['px']; y0 = grid['oy'] + r * grid['py']
        m2 = 0.28 * min(grid['px'], grid['py'])
        ya, yb, xa, xb = int(round(y0 + m2)), int(round(y0 + grid['py'] - m2)), int(round(x0 + m2)), int(round(x0 + grid['px'] - m2))
        if yb <= ya or xb <= xa: return 0.0
        v = np.median(im[ya:yb, xa:xb].reshape(-1, 3), axis=0)
        if mode == 'sat':
            if v.max() - v.min() > sat: return 1.0
            return base(im, grid, r, c, margin, thr)
        if mode == 'wm':          # marca d'água cinza por cima de tudo (a rosa amarela): conta = miolo colorido (max-min > `sat`) e, ao mesmo tempo, mais escuro que o fundo (lum) ou com tinta forte (>= thr); nunca só pela tinta
            return 1.0 if (v.max() - v.min() > sat and (v.mean() < lum or base(im, grid, r, c, margin, thr) >= 0.01)) else 0.0
        if mode == 'lum':          # 'sat' + conta cinza ou pálida mais ESCURA que o fundo (luminosidade do miolo < `lum`) com um mínimo de tinta (>= dmin): o código escrito claro sobre cinza médio quase não contrasta
            if v.max() - v.min() > sat: return 1.0
            if v.mean() < lum and base(im, grid, r, c, margin, dmin) >= 0.01: return 1.0
            return base(im, grid, r, c, margin, thr)
        if not (v.min() >= light and v.max() - v.min() <= flat): return 1.0
        return base(im, grid, r, c, margin, thr)
    return f


class ink_mode:
    """with ink_mode(dict(mode='two', thr=160)): ... = durante o bloco o r35_graf usa essa função de tinta (spec None = não mexe)"""
    def __init__(self, spec): self.spec = spec

    def __enter__(self):
        self.old = GF._ink
        if self.spec: GF._ink = make_ink(**self.spec)
        return self

    def __exit__(self, *a):
        GF._ink = self.old


def row_chips(idx, x0, pitch, y, n, dx=(-5, 5), dy=(-9, -6)):
    """cor de n fichas de legenda numa fileira (centro da 1ª ficha em x0, passo `pitch`, centro em y): a mediana de uma faixa acima do código escrito na ficha"""
    import r6
    im = np.array(Image.open(r6.FILES[idx]).convert('RGB')).astype(np.float32)
    out = []
    for i in range(n):
        cx = x0 + i * pitch
        sub = im[int(y + dy[0]):int(y + dy[1]) + 1, int(cx + dx[0]):int(cx + dx[1]) + 1].reshape(-1, 3)
        out.append(tuple(int(round(v)) for v in np.median(sub, axis=0)))
    return out


def ink_report(idx, grid, total, margin=None, hull=None, thr=70.0):
    """nº de células com tinta (código escrito), dentro e fora do casco, contra o total da legenda"""
    import r6
    im = np.array(Image.open(r6.FILES[idx]).convert('RGB')).astype(np.uint8)
    mg = margin if margin else GF.cell_margin(grid)
    ink = np.zeros((grid['H'], grid['W']))
    for r in range(grid['H']):
        for c in range(grid['W']): ink[r, c] = GF._ink(im, grid, r, c, mg, thr)
    on = ink >= 0.01
    res = dict(total=total, ink=int(on.sum()), margin=round(float(mg), 2))
    if hull is not None: res.update(inside=int((on & hull).sum()), outside=int((on & ~hull).sum()))
    return res, ink


def overlay(im, grid, path, scale=1.0):
    """a grade (px, py, ox, oy, W, H) desenhada sobre a imagem"""
    from PIL import ImageDraw
    pil = Image.fromarray(im.copy()); d = ImageDraw.Draw(pil)
    px, py, ox, oy, W, H = (grid[k] for k in ('px', 'py', 'ox', 'oy', 'W', 'H'))
    for c in range(W + 1): d.line([(ox + c * px, oy), (ox + c * px, oy + H * py)], fill=(255, 0, 0), width=1)
    for r in range(H + 1): d.line([(ox, oy + r * py), (ox + W * px, oy + r * py)], fill=(255, 0, 0), width=1)
    if scale != 1.0: pil = pil.resize((int(pil.width * scale), int(pil.height * scale)))
    pil.save(path)
