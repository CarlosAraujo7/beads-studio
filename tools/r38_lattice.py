"""Leitor de grade DEFORMADA (remessa 38: Bumblebee gerado por IA e Megatron em foto de peça pronta com perspectiva).
Nessas duas imagens a malha de contas NÃO é uma grade reta: o passo cresce com a altura (IA) ou a foto está em perspectiva, então a conta (c, r) não cai em (c·px, r·py).
O método (LEI DA FIDELIDADE: cada conta da imagem é UMA conta do molde, cada uma na sua célula):
  1. `bfs_lattice(pts, ...)` recebe os CENTROS de conta já detectados (picos de distância na máscara de conta, furos escuros, simetria radial...), liga cada centro aos vizinhos
     (um passo à direita/embaixo) e numera as células (c, r) por inundação; a maior componente dá a numeração.
  2. `fit_warp` ajusta um polinômio (c, r) -> (x, y) pelos centros numerados, refina com TODOS os centros dentro de `tol` px de uma célula prevista (cada célula fica com o centro mais perto)
     e devolve o polinômio: cada célula do retângulo tem uma posição prevista na imagem, mesmo onde o detector não achou a conta (o miolo cinza translúcido da foto, o preto sobre preto).
  3. `sample_cells` amostra a cor do ANEL de cada célula (raio 4,5 a 8 px: sem o furo do meio) e a fração de 'papel' do anel.
Tudo é determinístico (nenhum k-means em tempo de execução)."""
import numpy as np, cv2, collections
from scipy.spatial import cKDTree


def design(c, r, deg):
    cols = []
    for i in range(deg + 1):
        for j in range(deg + 1 - i):
            cols.append((c ** i) * (r ** j))
    return np.stack(cols, 1)


def bfs_lattice(pts, hx=(16, 30), hy=(16, 30), tolx=8.0, toly=8.0, link=34.0):
    """numera os centros: vizinho da direita = dx em `hx` e |dy| < tolx; vizinho de baixo = dy em `hy` e |dx| < toly. Devolve (lista de (índice, c, r) da maior componente, nº de conflitos)"""
    N = len(pts); t = cKDTree(pts); pairs = t.query_pairs(link, output_type='ndarray')
    nb = collections.defaultdict(list)
    for a, b in pairs:
        d = pts[b] - pts[a]
        if hx[0] < d[0] < hx[1] and abs(d[1]) < tolx: nb[a].append((b, 1, 0)); nb[b].append((a, -1, 0))
        elif hx[0] < -d[0] < hx[1] and abs(d[1]) < tolx: nb[b].append((a, 1, 0)); nb[a].append((b, -1, 0))
        elif hy[0] < d[1] < hy[1] and abs(d[0]) < toly: nb[a].append((b, 0, 1)); nb[b].append((a, 0, -1))
        elif hy[0] < -d[1] < hy[1] and abs(d[0]) < toly: nb[b].append((a, 0, 1)); nb[a].append((b, 0, -1))
    seen = set(); best = ([], 0)
    for s in range(N):
        if s in seen: continue
        comp = {s: (0, 0)}; q = [s]; seen.add(s); bad = 0
        while q:
            u = q.pop()
            for v, dc, dr in nb[u]:
                c = (comp[u][0] + dc, comp[u][1] + dr)
                if v in comp:
                    if comp[v] != c: bad += 1
                else: comp[v] = c; seen.add(v); q.append(v)
        if len(comp) > len(best[0]): best = ([(i, c[0], c[1]) for i, c in comp.items()], bad)
    return best


def fit_warp(pts, nodes, deg=4, scale=30.0, margin=(3, 3, 3, 3), tol=8.0, iters=4, grow=0, limit=None):
    """polinômio (c, r) -> (x, y). `nodes` = (índice, c, r) da componente numerada. Refina com todos os centros a menos de `tol` px de uma célula prevista (cada célula fica com o centro mais perto).
    grow > 0: a cada rodada o retângulo de células candidatas cresce 1 linha/coluna em volta e os centros que caem a menos de `tol` px de uma célula nova entram (a extrapolação é feita de uma linha de cada vez,
    com o ajuste refeito, não de uma vez); para quando nada entra mais. `limit` = (c0, c1, r0, r1) máximo do crescimento. Devolve dict(cx, cy, deg, scale, c0, c1, r0, r1, resid)"""
    nodes = np.array(nodes, float)
    ids = nodes[:, 0].astype(int); cs = nodes[:, 1]; rs = nodes[:, 2]
    def fit(cc, rr, xs, ys):
        X = design(cc / scale, rr / scale, deg)
        return np.linalg.lstsq(X, xs, rcond=None)[0], np.linalg.lstsq(X, ys, rcond=None)[0]
    cx, cy = fit(cs, rs, pts[ids, 0], pts[ids, 1])
    c0, c1 = int(cs.min()), int(cs.max()); r0, r1 = int(rs.min()), int(rs.max())
    resid = None
    for it in range(iters + grow):
        e = 1 if it < grow else 0
        a0, a1, b0, b1 = c0 - e, c1 + e, r0 - e, r1 + e
        if limit: a0, a1, b0, b1 = max(a0, limit[0]), min(a1, limit[1]), max(b0, limit[2]), min(b1, limit[3])
        gc, gr = np.meshgrid(np.arange(a0, a1 + 1), np.arange(b0, b1 + 1)); gc = gc.ravel().astype(float); gr = gr.ravel().astype(float)
        X = design(gc / scale, gr / scale, deg); gx, gy = X @ cx, X @ cy
        t = cKDTree(np.stack([gx, gy], 1)); dist, ix = t.query(pts)
        best = {}
        for i in np.nonzero(dist < tol)[0]:
            k = ix[i]
            if k not in best or dist[i] < dist[best[k]]: best[k] = i
        sel = np.array(list(best.values()))
        cc = gc[[ix[i] for i in sel]]; rr = gr[[ix[i] for i in sel]]
        cx, cy = fit(cc, rr, pts[sel, 0], pts[sel, 1])
        c0, c1, r0, r1 = int(cc.min()), int(cc.max()), int(rr.min()), int(rr.max())
        X2 = design(cc / scale, rr / scale, deg)
        resid = (float((pts[sel, 0] - X2 @ cx).std()), float((pts[sel, 1] - X2 @ cy).std()), len(sel))
    assign = {(int(gc[k]), int(gr[k])): int(i) for k, i in best.items()}          # célula -> índice do centro detectado que ficou com ela (o centro REAL da conta, onde há)
    return dict(cx=cx, cy=cy, deg=deg, scale=scale, c0=c0 - margin[0], c1=c1 + margin[1], r0=r0 - margin[2], r1=r1 + margin[3], resid=resid, core=(c0, c1, r0, r1), assign=assign)


def predict(lat, c, r):
    X = design(np.atleast_1d(np.asarray(c, float)) / lat['scale'], np.atleast_1d(np.asarray(r, float)) / lat['scale'], lat['deg'])
    return X @ lat['cx'], X @ lat['cy']


def sample_cells(img, lat, ring=(4.5, 8.0), cen=3.5, paper=lambda mn, mx: (mn > 228) & ((mx - mn) < 14), roi=None, half=12):
    """por célula (c, r): posição prevista, mediana RGB do anel, fração de pixels 'papel' do anel e o mínimo do miolo. `roi` = (x0, y0, x1, y1) em pixels: só as células com o centro dentro"""
    H, W = img.shape[:2]
    yy, xx = np.mgrid[-half:half + 1, -half:half + 1]; rad = np.sqrt(xx ** 2 + yy ** 2)
    rg = (rad >= ring[0]) & (rad <= ring[1]); cn = rad <= cen
    out = {}
    for r in range(lat['r0'], lat['r1'] + 1):
        for c in range(lat['c0'], lat['c1'] + 1):
            x, y = (float(v[0]) for v in predict(lat, c, r))
            if roi is not None and not (roi[0] <= x < roi[2] and roi[1] <= y < roi[3]): continue
            xi, yi = int(round(x)), int(round(y))
            if xi - half < 0 or yi - half < 0 or xi + half + 1 > W or yi + half + 1 > H: continue
            p = img[yi - half:yi + half + 1, xi - half:xi + half + 1].astype(np.float32)
            rp = p[rg]; cp = p[cn]
            mn = rp.min(1); mx = rp.max(1)
            out[(c, r)] = dict(x=x, y=y, ring=np.median(rp, 0), cen=np.median(cp, 0), cenmin=float(cp.min()), paper=float(paper(mn, mx).mean()), ringmin=float(rp.min()))
    return out


def enclosed_paper(cells, is_paper):
    """células de papel (is_paper(v) verdadeiro) que NÃO alcançam a borda do retângulo passando só por células de papel (4 vizinhas): são as contas BRANCAS (branco sobre o branco do papel)"""
    keys = list(cells)
    cs = [k[0] for k in keys]; rs = [k[1] for k in keys]
    c0, c1, r0, r1 = min(cs), max(cs), min(rs), max(rs)
    pap = {k for k in keys if is_paper(cells[k])}
    out = set(); q = []
    for k in pap:
        if k[0] in (c0, c1) or k[1] in (r0, r1): out.add(k); q.append(k)
    while q:
        c, r = q.pop()
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (c + d[0], r + d[1])
            if n in pap and n not in out: out.add(n); q.append(n)
    return pap - out, out


# ----------------------------------------------------------------------------------------------------------------------------------------------- detectores de centro de conta
def dog_holes(gray, s1=2.0, s2=5.5, thr=14.0, size=9):
    """furos escuros (mancha mais escura que a vizinhança): picos de G(s2) - G(s1). Devolve (n, 2) em (x, y)"""
    from scipy import ndimage as ndi
    g = gray.astype(np.float32)
    dog = cv2.GaussianBlur(g, (0, 0), s2) - cv2.GaussianBlur(g, (0, 0), s1)
    ys, xs = np.nonzero((dog == ndi.maximum_filter(dog, size=size)) & (dog > thr))
    return np.stack([xs, ys], 1).astype(float)


def radial_peaks(gray, radii=(3, 4, 6, 7, 8), pct_mag=70, pct_acc=85, clahe=None, size=11, blur=1.0):
    """simetria radial: cada pixel de borda vota no ponto a `r` px dele (nos dois sentidos, ao longo do gradiente); os picos são centros de anel/furo, claros ou escuros.
    clahe=(clip, tile): realça o contraste local antes (acha os anéis fracos da conta translúcida)"""
    from scipy import ndimage as ndi
    g = gray.astype(np.uint8)
    if clahe: g = cv2.createCLAHE(clipLimit=clahe[0], tileGridSize=(clahe[1], clahe[1])).apply(g)
    g = cv2.GaussianBlur(g.astype(np.float32), (0, 0), blur)
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3)
    mag = np.hypot(gx, gy); H, W = g.shape
    ys, xs = np.nonzero(mag > np.percentile(mag, pct_mag))
    ux = gx[ys, xs] / mag[ys, xs]; uy = gy[ys, xs] / mag[ys, xs]; w = mag[ys, xs] ** 0.5
    acc = np.zeros((H, W), np.float32)
    for r in radii:
        for sg in (1, -1):
            vx = np.round(xs + sg * r * ux).astype(int); vy = np.round(ys + sg * r * uy).astype(int)
            ok = (vx >= 0) & (vx < W) & (vy >= 0) & (vy < H)
            np.add.at(acc, (vy[ok], vx[ok]), w[ok])
    acc = cv2.GaussianBlur(acc, (0, 0), 1.8)
    yy, xx = np.nonzero((acc == ndi.maximum_filter(acc, size=size)) & (acc > np.percentile(acc, pct_acc)))
    return np.stack([xx, yy], 1).astype(float)


# ----------------------------------------------------------------------------------------------------------------------------------------------- numeração local (placa feita de várias placas, com emendas)
def _affine(nodes_c, nodes_r, xs, ys, w=None):
    """(c, r) -> (x, y) afim por mínimos quadrados (ponderado). Devolve (ax, ay) com x = ax[0] + ax[1] c + ax[2] r"""
    A = np.stack([np.ones_like(nodes_c), nodes_c, nodes_r], 1).astype(float)
    if w is not None: A = A * w[:, None]; xs = xs * w; ys = ys * w
    return np.linalg.lstsq(A, xs, rcond=None)[0], np.linalg.lstsq(A, ys, rcond=None)[0]


def grow_lattice(pts, seeds, rad=46.0, tol=0.30, min_nodes=4, max_rounds=60):
    """numera os centros por CRESCIMENTO LOCAL: cada ponto novo ganha o índice (c, r) que uma regressão afim das contas já numeradas a menos de `rad` px dele manda (índice fracionário a menos de `tol` de um inteiro e a
    célula ainda livre). Não supõe que a grade seja global (a placa da foto é feita de várias placas, com emendas e passo diferente em cada uma). `seeds` = [(índice do ponto, c, r)] já confiáveis.
    Devolve dict índice -> (c, r) e dict (c, r) -> índice"""
    from scipy.spatial import cKDTree
    tree = cKDTree(pts)
    cell = {}; node = {}
    for i, c, r in seeds:
        i = int(i); c = int(c); r = int(r)
        if (c, r) in cell: continue
        cell[(c, r)] = i; node[i] = (c, r)
    for _ in range(max_rounds):
        added = 0
        order = [i for i in range(len(pts)) if i not in node]
        for i in order:
            nb = [j for j in tree.query_ball_point(pts[i], rad) if j in node]
            if len(nb) < min_nodes: continue
            cs = np.array([node[j][0] for j in nb], float); rs = np.array([node[j][1] for j in nb], float)
            if np.ptp(cs) < 2 or np.ptp(rs) < 2: continue
            d = np.linalg.norm(pts[nb] - pts[i], axis=1); w = 1.0 / (1.0 + (d / (rad * 0.5)) ** 2)
            ax, ay = _affine(cs, rs, pts[nb, 0], pts[nb, 1], w)
            M = np.array([[ax[1], ax[2]], [ay[1], ay[2]]])
            if abs(np.linalg.det(M)) < 1e-6 or abs(np.linalg.cond(M)) > 4.0: continue          # base da grade quase degenerada: a extrapolação foge
            c, r = np.linalg.solve(M, np.array([pts[i, 0] - ax[0], pts[i, 1] - ay[0]]))
            ci, ri = int(round(c)), int(round(r))
            if abs(c - ci) > tol or abs(r - ri) > tol or (ci, ri) in cell: continue
            if not (cs.min() - 1.6 <= c <= cs.max() + 1.6 and rs.min() - 1.6 <= r <= rs.max() + 1.6): continue          # só a vizinhança imediata do que já está numerado
            cell[(ci, ri)] = i; node[i] = (ci, ri); added += 1
        if not added: break
    return node, cell


def local_predict(pts, cell, c, r, rad=52.0, min_nodes=4):
    """posição (x, y) da célula (c, r): o ponto detectado, se há; senão a regressão afim das contas numeradas a menos de `rad` px (centro previsto pelos vizinhos mais próximos em índice)"""
    if (c, r) in cell: return tuple(pts[cell[(c, r)]]), True
    keys = np.array(list(cell.keys()), float)
    dd = np.hypot(keys[:, 0] - c, keys[:, 1] - r)
    sel = np.nonzero(dd <= 3.2)[0]
    if len(sel) < min_nodes: sel = np.argsort(dd)[:max(min_nodes, 8)]
    ids = [cell[tuple(int(v) for v in keys[k])] for k in sel]
    cs = keys[sel, 0]; rs = keys[sel, 1]
    if np.ptp(cs) < 1 or np.ptp(rs) < 1: sel = np.argsort(dd)[:12]; ids = [cell[tuple(int(v) for v in keys[k])] for k in sel]; cs = keys[sel, 0]; rs = keys[sel, 1]
    w = 1.0 / (1.0 + (dd[sel] / 2.0) ** 2)
    ax, ay = _affine(cs, rs, pts[ids, 0], pts[ids, 1], w)
    return (ax[0] + ax[1] * c + ax[2] * r, ay[0] + ay[1] * c + ay[2] * r), False


class LocalLattice:
    """grade LOCAL (LOESS): posição de cada célula = regressão afim ponderada dos nós numerados (por inundação de vizinhos) a menos de `reach` células, depois de tirar os nós que a vizinhança não confirma
    (leave-one-out > `loo` px: emenda de placa, ligação errada). Serve a fotos de placas feitas de várias placas, onde um polinômio global erra 5 px nas pontas."""
    def __init__(self, pts, nodes, reach=3.0, loo=3.5, min_nodes=5):
        self.pts = pts; self.reach = reach; self.min_nodes = min_nodes
        arr = np.array(nodes, float)
        self.ids = arr[:, 0].astype(int); self.c = arr[:, 1]; self.r = arr[:, 2]
        self.xy = pts[self.ids]
        keep = np.ones(len(self.ids), bool)
        for _ in range(2):
            bad = []
            for k in range(len(self.ids)):
                if not keep[k]: continue
                p = self._fit(self.c[k], self.r[k], exclude=k, keep=keep)
                if p is not None and np.hypot(p[0] - self.xy[k, 0], p[1] - self.xy[k, 1]) > loo: bad.append(k)          # sem vizinhos suficientes: o nó fica (não há como julgar)
            if not bad: break
            keep[bad] = False
        self.keep = keep; self.dropped = int((~keep).sum())

    def _fit(self, c, r, exclude=None, keep=None):
        keep = self.keep if keep is None else keep
        dd = np.hypot(self.c - c, self.r - r)
        m = (dd <= self.reach) & keep
        if exclude is not None: m[exclude] = False
        if m.sum() < self.min_nodes:
            return None
        cs = self.c[m]; rs = self.r[m]
        if np.ptp(cs) < 2 or np.ptp(rs) < 2: return None
        w = 1.0 / (1.0 + (dd[m] / 1.6) ** 2)
        ax, ay = _affine(cs - c, rs - r, self.xy[m, 0], self.xy[m, 1], w)
        return float(ax[0]), float(ay[0])

    def predict(self, c, r):
        p = self._fit(c, r)
        if p is not None: return p, True
        # fora do alcance dos nós: aumenta o alcance
        old = self.reach
        try:
            for rc in (4.0, 5.5, 8.0):
                self.reach = rc; p = self._fit(c, r)
                if p is not None: return p, False
        finally: self.reach = old
        return None, False


def fit_staged(pts, nodes, stages=((3, 4.5, 2, 0), (4, 5.5, 2, 8), (5, 6.5, 2, 8), (6, 7.0, 3, 8)), limit=None, margin=(1, 1, 1, 1)):
    """ajuste em ESTÁGIOS: grau e tolerância crescem (a numeração por vizinhos sozinha erra em ~10% dos nós e um polinômio de grau alto cru erra 5 px nas pontas; cada estágio parte das células que o
    anterior atribuiu, então o polinômio mais flexível só é ajustado em cima de nós consistentes). Devolve o mesmo dict de fit_warp (com `assign`: célula -> índice do centro detectado)"""
    lat = fit_warp(pts, nodes, deg=stages[0][0], margin=margin, tol=stages[0][1], iters=stages[0][2], grow=stages[0][3], limit=limit)
    for deg, tol, it, grow in stages[1:]:
        nodes2 = [(i, c, r) for (c, r), i in lat['assign'].items()]
        lat = fit_warp(pts, nodes2, deg=deg, margin=margin, tol=tol, iters=it, grow=grow, limit=limit)
    return lat
