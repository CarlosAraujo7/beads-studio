# Tabela da remessa 38 (lida por r38_exfinal.py com exec). idx = posição na lista ordenada por nome de arquivo:
#   0 = folha do South Park (4 chibis, cada um com a PRÓPRIA grade: quadradinhos de 18,4 a 21,4 px) · 1 = Snoopy de dinossauro (gráfico de 16,7 px por conta) · 2 = Bumblebee ("Molde de Miçangas do Robô Amarelo",
#   gráfico de contas desenhado) · 3 = Bulbasaur de Natal (gráfico de 13 px por conta, fundo bege) · 4 = Megatron (foto de peça pronta).
SP = 'South Park'


def LET(code):
    """a letra do molde de uma conta do kit pelo código Pindou (C16, H7…)"""
    return next(c['letter'] for c in r5._A_COL if c['code'] == code)


def fig_grid(px, py, ox, oy, W, H):
    """a figura de uma folha: (px, py) = passo do quadradinho, (ox, oy) = a PRIMEIRA linha da grade (em pixels da imagem inteira), W x H = nº de colunas e linhas. Devolve (caixa em pixels, grade do recorte)"""
    x0, y0 = int(np.floor(ox)), int(np.floor(oy))
    x1, y1 = int(np.ceil(ox + W * px)), int(np.ceil(oy + H * py))
    return (x0, y0, x1, y1), dict(px=px, py=py, ox=ox - x0, oy=oy - y0, W=W, H=H)


def spk(nome, px, py, ox, oy, W, H):
    box, g = fig_grid(px, py, ox, oy, W, H)
    # fundo = só o branco PURO do papel (a folha não tem linhas de grade fora dos bonecos); o branco dos olhos é um cinza claríssimo (240) = conta branca H2 (o kit só tem a H1 transparente, que ele não quer: vira D8)
    return (nome, SP, dict(box=box, grid=g, thr=250, sat=8, fill=False, colmap=[((240, 240, 240), 8, 'w')], src_box=box))


SHEETB[0] = [
    spk('Eric Cartman (South Park, chibi, pixel)', 18.44, 18.44, 10.26, 59.26, 21, 22),
    spk('Kenny McCormick (South Park, chibi, pixel)', 21.4, 21.42, 418.1, 15.68, 15, 22),
    spk('Kyle Broflovski (South Park, chibi, pixel)', 20.94, 20.98, 12.96, 543.5, 19, 21),
    spk('Stan Marsh (South Park, chibi, pixel)', 20.64, 20.68, 429.06, 507.4, 15, 23),
]

# 1: Snoopy de fantasia de dinossauro: gráfico com o fundo branco e uma malha fina; o rosto do Snoopy é branco SOBRE o branco do fundo: o que o contorno fecha é conta (fill=True)
NAMES[1] = ('Snoopy de fantasia de dinossauro (pixel)', 'Snoopy')
K[1] = dict(grid=cover(16.683, 16.668, 15.93, 13.37, 735, 478), thr=240, sat=12, fill=True, colmap=[((19, 24, 42), 22, LET('H7'))])          # o preto-azulado do contorno: 1 célula saía um pouco mais clara (29,37,50) e virava H6; é o mesmo preto

# 3: Bulbasaur de Natal: fundo BEGE (as células bege = sem conta; as 4 marcas de centro da placa, um bege mais amarelado, também); o branco é conta (olhos, unhas)
NAMES[3] = ('Bulbasaur de Natal (gráfico)', 'Pokémon')
K[3] = dict(grid=dict(px=13.04, py=13.02, ox=-0.94, oy=-0.52, W=42, H=55), thr=256, bgcolors=[((229, 228, 179), 24)], flood=False, fill=False, lab_tol=3.5,
         colmap=[((38, 115, 132), 20, LET('C16'))])          # o azul-petróleo escuro do contorno e das manchas (172 células) não tem conta parecida no kit (a mais próxima é a C11, a MESMA do corpo: o contorno da cabeça e as manchas sumiam); C16 (azul) foi a que mais se parece e mantém o contraste (testei H5 cinza, C16 e C8 lado a lado)


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
# 2: Bumblebee ("Molde de Miçangas do Robô Amarelo"): gráfico de contas redondas GERADO POR IA (reticulado irregular: o passo cresce de ~21 a ~24 px de cima para baixo; a legenda "≈ 448 / 521 / 126…" soma
# 1333 mas NÃO bate com as contas desenhadas, ver o relatório). Cada conta é um círculo de ~22 px com furo: os centros saem da máscara de "não é papel" (pico da transformada de distância), a numeração (c, r)
# da inundação pelos vizinhos e o polinômio de 4º grau (r38_lattice.py) dá a posição de TODA célula, achada ou não; o anel de cada célula dá a cor; célula de papel FECHADA por contas = conta branca
# (branco sobre o papel branco); célula de papel ligada à borda = vazio.
BB_ROI = (62, 62, 1172, 1172)          # a figura (sem a régua e sem a moldura do papel)
BB_LEGEND = (991, 0, 1235, 308)        # o quadro "Cores utilizadas" (a borda de baixo está em y=306 e a da esquerda em x=991: o canto arredondado cobre um pedaço da conta azul-escura do ombro, que continua sendo conta)
NAMES[2] = ('Bumblebee (Transformers, chibi, gráfico)', 'Transformers')
BB = {}


def cells_to_rows(arr, M, colmap=(), lab_tol=4.0, dist=8):
    """as células -> molde: cores fundidas (ruído de ±3 de tom do anel), a conta do kit de cada cor por g33.render (split_letters: um tom distinto da imagem que o kit separa não se junta)"""
    sn = g33.snap_lab(r6.snap(arr, dist), lab_tol) if lab_tol else r6.snap(arr, dist)
    rows = g33.render(sn, M, colmap, False, None, False)
    ys_, xs_ = np.nonzero(M)
    LAST['raw'] = (len(rows[0]), len(rows)); LAST['n'] = sum(c != '.' for r_ in rows for c in r_)
    LAST['grid'] = None; LAST['M'] = int(M.sum()); LAST['nonbg'] = int(M.sum()); LAST['filled'] = 0; LAST['left'] = []; LAST['enclosed_bg'] = 0
    LAST['colors'] = color_report(rows, arr, M)
    return rows


def bb_fn():
    import r38_lattice as LT
    BB.clear(); F[:] = FILES38
    img = cv2.imdecode(np.fromfile(F[2], dtype=np.uint8), cv2.IMREAD_COLOR)[..., ::-1]
    r_, g_, b_ = (img[..., i].astype(int) for i in range(3))
    mx, mn = np.maximum(np.maximum(r_, g_), b_), np.minimum(np.minimum(r_, g_), b_)
    bead = ((mn < 212) | ((mx - mn) > 25))
    bead[:, :BB_ROI[0] - 20] = False; bead[:BB_ROI[1] - 2] = False; bead[BB_LEGEND[1]:BB_LEGEND[3], BB_LEGEND[0]:] = False
    bead = cv2.morphologyEx(bead.astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    dt = cv2.GaussianBlur(cv2.distanceTransform(bead, cv2.DIST_L2, 5), (0, 0), 1.5)
    from scipy import ndimage as ndi
    ys, xs = np.nonzero((dt == ndi.maximum_filter(dt, size=17)) & (dt > 6.0))
    pts = np.stack([xs, ys], 1).astype(float)
    nodes, bad = LT.bfs_lattice(pts, hx=(16, 30), hy=(16, 30), tolx=8.0, toly=8.0)
    lat = LT.fit_warp(pts, nodes, deg=4, margin=(3, 3, 3, 3), tol=8.0, iters=4)
    cells = LT.sample_cells(img, lat, roi=BB_ROI)
    cells = {k: v for k, v in cells.items() if not (BB_LEGEND[0] <= v['x'] < BB_LEGEND[2] and BB_LEGEND[1] <= v['y'] < BB_LEGEND[3])}
    is_paper = lambda v: v['paper'] >= 0.5
    encl, outside = LT.enclosed_paper(cells, is_paper)
    beads = {k for k, v in cells.items() if not is_paper(v)}
    keys = sorted(beads | encl, key=lambda k: (k[1], k[0]))
    c0 = min(k[0] for k in keys); c1 = max(k[0] for k in keys); r0 = min(k[1] for k in keys); r1 = max(k[1] for k in keys)
    H_, W_ = r1 - r0 + 1, c1 - c0 + 1
    arr = np.full((H_, W_, 3), 255.0); M = np.zeros((H_, W_), bool)
    nwhite = ndark = 0
    for (c, r) in keys:
        M[r - r0, c - c0] = True
        if (c, r) in encl: arr[r - r0, c - c0] = (255, 255, 255); continue
        ring = cells[(c, r)]['ring']; ch = float(ring.max() - ring.min()); lum = float(ring.mean())
        if ring.min() >= 226 and ch <= 40: arr[r - r0, c - c0] = (255, 255, 255); nwhite += 1; BB.setdefault('white2', []).append((c, r))          # conta BRANCA cujo anel pegou o tom da vizinha (amarelo, bege): é o branco da legenda
        elif ch < 16 and 20 <= lum < 85: arr[r - r0, c - c0] = (60, 60, 60); ndark += 1          # o "Cinza Escuro" da legenda: quase preto na imagem (lum 20 a 85, neutro), a conta H5 do kit para não virar a mesma do preto (o que fica entre 3 e 20 de luz é o mesmo preto, só mais sombreado)
        else: arr[r - r0, c - c0] = ring
    BB['white2'] = BB.get('white2', []); BB.update(img=img, lat=lat, cells=cells, encl=encl, beads=beads, origin=(c0, r0), arr=arr, M=M, nodes=len(nodes), bad=bad, npts=len(pts))
    print('  Bumblebee: %d centros, %d numerados (%d conflitos), polinômio ±%.2f/%.2f px com %d centros; grade %dx%d; contas %d (coloridas/pretas %d + brancas %d; mais %d brancas de anel tingido e %d cinza escuro)' % (len(pts), len(nodes), bad, lat['resid'][0], lat['resid'][1], lat['resid'][2], W_, H_, int(M.sum()), len(beads), len(encl), nwhite, ndark))
    with near_chart_ctx():
        r5.SKIN_ON = False
        rows = cells_to_rows(arr, M, colmap=[((60, 60, 60), 8, LET('H5'))], lab_tol=4.0)
    return fin(rows)


K[2] = dict(fn=bb_fn)


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
# 4: Megatron (foto de peça pronta sobre a placa transparente, em perspectiva; contas translúcidas, brilho e sombra): NÃO é cópia exata (CLAUDE.md §4.4), é a leitura da foto pela grade deformada.
# Os centros vêm de 3 detectores (simetria radial, furos escuros e simetria radial sobre a imagem com contraste local, que acha as contas translúcidas); a numeração (c, r) é a da inundação pelos vizinhos
# e o polinômio de 4º grau (crescendo uma linha de cada vez até os pés) dá a posição de TODA célula. A célula é conta se o anel é escuro (relativo à luz da placa naquele ponto) ou se o furo é bem mais
# escuro que o anel (conta clara); a cor da conta é uma de 5 classes de cinza (preto, cinza escuro translúcido, cinza, cinza claro, branco) ou a cor medida (olhos, logo, quadradinhos).
NAMES[4] = ('Megatron (Transformers, chibi, foto de peça pronta)', 'Transformers')
MGC = {}
MG_CENTERS = None          # centros das classes de cinza em (brilho do anel, p90, p20), normalizados pela luz da placa; fixados depois de olhar a leitura


def mg_cells():
    """grade deformada e características de cada célula da foto (sem decidir classe)"""
    import r38_lattice as LT
    from scipy.spatial import cKDTree
    MGC.clear(); F[:] = FILES38
    img = cv2.imdecode(np.fromfile(F[4], dtype=np.uint8), cv2.IMREAD_COLOR)[..., ::-1].copy()
    g8 = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY); gray = g8.astype(np.float32)
    inroi = lambda p: (p[:, 0] > 15) & (p[:, 0] < 725) & (p[:, 1] > 100) & (p[:, 1] < 850)
    rad = LT.radial_peaks(g8); holes = LT.dog_holes(g8)
    rad = rad[inroi(rad)]; holes = holes[inroi(holes)]
    d, _ = cKDTree(rad).query(holes)
    pts = np.concatenate([rad, holes[d > 5.0]])
    nodes, bad = LT.bfs_lattice(pts, hx=(11, 19), hy=(10, 17), tolx=5.0, toly=5.0, link=22.0)
    rad2 = LT.radial_peaks(g8, radii=(3, 4, 6, 7), pct_mag=55, pct_acc=80, clahe=(4.0, 24)); rad2 = rad2[inroi(rad2)]
    d2, _ = cKDTree(pts).query(rad2)
    pts2 = np.concatenate([pts, rad2[d2 > 3.5]])
    lat = LT.fit_staged(pts2, nodes, limit=(-22, 35, -6, 64))
    half = 11
    yy, xx = np.mgrid[-half:half + 1, -half:half + 1]; rr = np.sqrt(xx ** 2 + yy ** 2)
    ann = (rr >= 4.2) & (rr <= 6.8); ann2 = (rr >= 3.0) & (rr <= 7.6); cen = rr <= 2.2
    H, W = gray.shape
    cells = {}
    for r in range(lat['r0'], lat['r1'] + 1):
        for c in range(lat['c0'], lat['c1'] + 1):
            x, y = (float(v[0]) for v in LT.predict(lat, c, r))
            if (c, r) in lat['assign']: x, y = pts2[lat['assign'][(c, r)]]
            if not (25 < x < 710 and 105 < y < 845): continue
            best = None
            for oy in range(-2, 3):
                for ox in range(-2, 3):
                    xi, yi = int(round(x)) + ox, int(round(y)) + oy
                    if xi - half < 0 or yi - half < 0 or xi + half + 1 > W or yi + half + 1 > H: continue
                    p = gray[yi - half:yi + half + 1, xi - half:xi + half + 1]
                    con = float(np.median(p[ann]) - p[cen].mean())
                    if best is None or con > best[0]: best = (con, xi, yi)
            if best is None: continue
            con, xi, yi = best
            x0i, y0i = int(round(x)), int(round(y))
            if x0i - half < 0 or y0i - half < 0 or x0i + half + 1 > W or y0i + half + 1 > H: continue
            p0 = gray[y0i - half:y0i + half + 1, x0i - half:x0i + half + 1]; cen0 = float(p0[cen].mean()); con0 = float(np.median(p0[ann]) - cen0)          # contraste no centro DETECTADO (sem procurar o desvio de maior contraste: a placa tem vãos escuros entre os pinos)
            prgb = img[yi - half:yi + half + 1, xi - half:xi + half + 1].astype(np.float32); pl = prgb[ann2].mean(1)
            cells[(c, r)] = dict(x=xi, y=yi, con=con, con0=con0, cen0=cen0, ring=float(np.median(prgb[ann].mean(1))), p90=float(np.percentile(pl, 90)), p20=float(np.percentile(pl, 20)), p97=float(np.percentile(pl, 97)),
                                 med=np.median(prgb[ann], 0), assigned=(c, r) in lat['assign'])
    # a luz da placa em cada ponto: polinômio de 2º grau pelo anel das células que estão longe de qualquer conta (as que o furo ou o anel escuro denunciam)
    sure = {k for k, v in cells.items() if v['con'] > 40 or v['ring'] < 95}
    board = [k for k in cells if not any(((k[0] + a, k[1] + b) in sure) for a in range(-2, 3) for b in range(-2, 3))]
    bx = np.array([cells[k]['x'] for k in board], float); by = np.array([cells[k]['y'] for k in board], float); bl = np.array([cells[k]['ring'] for k in board], float)
    basis = lambda x, y: np.stack([np.ones_like(x), (x - 360) / 360., (y - 480) / 380., ((x - 360) / 360.) ** 2, ((x - 360) / 360.) * ((y - 480) / 380.), ((y - 480) / 380.) ** 2], 1)
    m = np.ones(len(bl), bool)
    for _ in range(4):
        cf = np.linalg.lstsq(basis(bx[m], by[m]), bl[m], rcond=None)[0]
        res_ = bl - basis(bx, by) @ cf; thr = np.percentile(np.abs(res_[m]), 90); m = np.abs(res_) <= thr
    for k, v in cells.items():
        il = float((basis(np.array([v['x']], float), np.array([v['y']], float)) @ cf)[0]); v['il'] = il
        v['nring'] = v['ring'] / il; v['np90'] = v['p90'] / il; v['np20'] = v['p20'] / il; v['ncen'] = v['cen0'] / il
    MGC.update(img=img, gray=gray, lat=lat, cells=cells, pts=pts2, nodes=len(nodes), bad=bad, npts=len(pts2), board=len(board), illum=cf)
    return cells


def mg_isbead(v):
    return v['nring'] < 0.62 or v['con'] > 40


def mg_beads(cells):
    """conta = anel escuro (relativo à luz da placa) OU conta clara (furo bem mais escuro que o anel). A placa também tem pinos e vãos escuros entre eles, que o furo confunde com conta clara: uma 'conta clara'
    só vale se o furo é nítido NO CENTRO detectado (contraste > 60) ou se pelo menos 2 das 4 vizinhas já são contas (as brancas de furo claro, com o pino à mostra, ficam no meio de outras contas;
    o resto da placa que encosta no contorno tem só 1 vizinha conta)"""
    dark = {k for k, v in cells.items() if v['nring'] < 0.62}
    seeds = dark | {k for k, v in cells.items() if v['con'] > 40 and v['con0'] > 60}
    cand = {k for k, v in cells.items() if v['con'] > 40 and k not in seeds}
    acc = set(seeds); changed = True
    while changed:
        changed = False
        for k in list(cand):
            n = sum(((k[0] + a, k[1] + b) in acc) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if n >= 2: acc.add(k); cand.discard(k); changed = True
    # conta de brilho fraco (clara na sombra: o furo quase não aparece) CERCADA de contas: o anel tem uma parte escura (np20 < 0,45: a placa tem 0,6 a 1,0) e 3 ou 4 das 4 vizinhas de lado já são contas;
    # um vão de 1 célula cercado por contas não existe numa peça de contas (a placa que encosta no contorno tem no máximo 2 vizinhas conta)
    for _ in range(2):
        add = {k for k, v in cells.items() if k not in acc and v['np20'] < 0.45 and v['nring'] >= 0.55 and sum(((k[0] + a, k[1] + b) in acc) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) >= 3}
        if not add: break
        acc |= add; cand -= add
    return acc, cand


MG_GRAYS = [('K', 'H7'), ('D', 'H5'), ('M', 'H4'), ('L', 'H3'), ('W', 'H2')]          # as classes de cinza da peça: preto, cinza escuro (translúcido), cinza, cinza claro, branco
MG_CUT = dict(light=0.62, white_p97=230.0, dark_np20=0.34, chroma=30, warm_chroma=52, warm_lum=205, gray_chroma=36)
# Como a foto separa os cinzas (conferido nas tabelas de brilho de cada região): preto = anel escuro E o 20º percentil bem escuro (a conta preta reflete luz no alto e a mediana do anel sobe a 0,4-0,6, mas o 20º
# percentil fica em 0,2-0,33); cinza escuro translúcido (pés, peito) = anel escuro com o 20º percentil acima de 0,34; cinza claro = anel claro (>= 0,62 da luz da placa); branco = anel claro E o reflexo (97º
# percentil) acima de 230 (o branco e o cinza claro têm o MESMO brilho médio do anel, 0,75-0,9: só o brilho do reflexo os separa). Cinza médio (H4) não aparece como classe própria: a faixa de 0,55 a 0,72 é a
# transição de sombra do cinza claro, não uma conta de outra cor.


def mg_class(v, cut=None):
    """classe de uma conta da foto: 'C' = colorida; senão preto/cinza escuro/cinza claro/branco (regras acima)"""
    cut = cut or MG_CUT
    inn = v.get('inner')
    ring = v['med_in'] if inn else v['med']
    chroma = float(ring.max() - ring.min())
    n = v['nring_in'] if inn else v['nring']; p97 = v['p97_in'] if inn else v['p97']; np20 = v['np20_in'] if inn else v['np20']
    if chroma > cut['chroma']:
        if chroma <= cut['warm_chroma'] and float(ring.mean()) >= cut['warm_lum'] and p97 >= cut['white_p97']: return 'W'          # a conta BRANCA ao lado dos olhos vermelhos, tingida de rosa pela luz dos olhos
        if chroma <= cut['gray_chroma'] and float(ring.mean()) >= 150: return 'L'          # cinza claro com um tom quente da luz das contas vermelhas vizinhas
        return 'C'
    if n >= cut['light']: return 'W' if p97 >= cut['white_p97'] else 'L'
    return 'D' if np20 >= cut['dark_np20'] else 'K'


def mg_smooth(cls, beads, rounds=2, need=6):
    """tira o sal-e-pimenta entre preto e cinza escuro (a luz da foto muda o brilho de uma conta de uma vez): uma conta K ou D cuja classe difere da de pelo menos `need` das vizinhas que são K ou D e essas
    vizinhas têm a mesma classe vira a classe delas; claro, branco e colorida nunca mudam"""
    cls = dict(cls)
    for _ in range(rounds):
        new = dict(cls)
        for k in beads:
            if cls[k] not in ('K', 'D'): continue
            nb = [cls[(k[0] + a, k[1] + b)] for a in (-1, 0, 1) for b in (-1, 0, 1) if (a or b) and (k[0] + a, k[1] + b) in beads]
            nb = [c for c in nb if c in ('K', 'D')]
            if len(nb) < need: continue
            top = max(set(nb), key=nb.count)
            if top != cls[k] and nb.count(top) >= need: new[k] = top
        cls = new
    return cls


def mg_patch(cells, k, half=8):
    v = cells[k]; g = MGC['gray']; xi, yi = int(round(v['x'])), int(round(v['y']))
    if xi - half < 0 or yi - half < 0 or xi + half + 1 > g.shape[1] or yi + half + 1 > g.shape[0]: return None
    return g[yi - half:yi + half + 1, xi - half:xi + half + 1] / max(v['il'], 1.0)


def mg_board_filter(cells, beads, thr=0.13):
    """tira da lista de contas as células que são PLACA: a placa tem um pino em cada célula e o mesmo desenho em toda parte; o modelo é a mediana do recorte (17x17, normalizado pela luz da placa) das células longe de
    qualquer conta, e uma célula 'conta' cujo recorte é igual ao modelo (distância média absoluta < thr; as da placa dão 0,066 de mediana e 0,111 no percentil 99, as contas 0,2 a 0,5) é só placa com brilho no pino"""
    bset = set(beads)
    far = lambda k: not any((k[0] + a, k[1] + b) in bset for a in range(-3, 4) for b in range(-3, 4))
    P = [mg_patch(cells, k) for k in cells if k not in bset and far(k)]
    P = [p_ for p_ in P if p_ is not None]
    T = np.median(np.stack(P), axis=0)
    dist = {}
    for k in beads:
        p_ = mg_patch(cells, k)
        if p_ is not None: dist[k] = float(np.mean(np.abs(p_ - T)))
    cells_removed = {k for k, d in dist.items() if d < thr}
    for k, d in dist.items(): cells[k]['dboard'] = d
    return set(beads) - cells_removed, cells_removed, len(P)


def mg_inner_features(cells, beads, half=11):
    """a conta da BORDA da figura tem o anel de amostragem contaminado pela placa clara (a posição da célula tem ±2 px): preto do contorno lia como claro/branco. Para as contas com vizinha de lado que não é
    conta, o brilho (mediana do anel, percentil 20 e 97) vem só da METADE do anel voltada para dentro da figura"""
    g = MGC['gray']; img = MGC['img']
    yy, xx = np.mgrid[-half:half + 1, -half:half + 1]; rr = np.sqrt(xx ** 2 + yy ** 2)
    ann = (rr >= 3.0) & (rr <= 7.6); ann2 = (rr >= 4.2) & (rr <= 6.8)
    n = 0
    for k in beads:
        out = [(a, b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (k[0] + a, k[1] + b) not in beads]
        if not out: continue
        v = cells[k]
        o = np.array([0.0, 0.0])
        for a, b in out:
            q = cells.get((k[0] + a, k[1] + b))
            if q is not None: o += np.array([q['x'] - v['x'], q['y'] - v['y']])
            else: o += np.array([a * 15.0, b * 15.0])
        if np.hypot(*o) < 1e-6: continue
        o /= np.hypot(*o)
        xi, yi = int(round(v['x'])), int(round(v['y']))
        if xi - half < 0 or yi - half < 0 or xi + half + 1 > g.shape[1] or yi + half + 1 > g.shape[0]: continue
        pg = g[yi - half:yi + half + 1, xi - half:xi + half + 1]; pc = img[yi - half:yi + half + 1, xi - half:xi + half + 1].astype(np.float32)
        side = (xx * o[0] + yy * o[1]) < 0.0          # a metade do anel voltada para dentro
        m1 = ann & side; m2 = ann2 & side
        if m1.sum() < 20 or m2.sum() < 12: continue
        l = pg[m1]
        v['nring_in'] = float(np.median(pg[m2])) / v['il']; v['np20_in'] = float(np.percentile(l, 20)) / v['il']; v['p97_in'] = float(np.percentile(l, 97)); v['med_in'] = np.median(pc[m2], 0)
        v['inner'] = True; n += 1
    return n


def mg_outside_light(cells, beads, cls, nmin=0.88):
    """conta CLARA (ou branca) do lado de FORA de uma conta preta do contorno, com brilho de placa (anel >= `nmin` da luz da placa): é a placa. Roda em rodadas (tirar uma expõe a seguinte). Uma conta clara
    de fora do preto com brilho de conta (< nmin) fica (pontas dos pés, cantos): só o brilho de placa a denuncia"""
    beads = set(beads); removed = []
    for _ in range(4):
        cur = []
        for k in list(beads):
            if cls[k] not in ('L', 'W') or cells[k]['nring'] < nmin: continue
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                o = (k[0] + a, k[1] + b); q = (k[0] - a, k[1] - b)
                if o not in beads and q in beads and cls[q] == 'K': cur.append(k); break
        if not cur: break
        for k in cur: beads.discard(k)
        removed += cur
    return beads, removed


def mg_color_letters(cells, keys, de_max=9.0):
    """a conta do kit de cada conta COLORIDA: as cores da foto que ficam a menos de `de_max` (ΔE2000) da média do grupo são o MESMO tom (a luz muda de uma conta para outra: o roxo do logo caía em D6 e D18 conforme a
    célula) e o grupo todo ganha a conta do kit da cor média (a mais parecida, sem as travas das ilustrações)"""
    groups = []
    for k in sorted(keys, key=lambda k: (k[1], k[0])):
        rgb = np.clip(cells[k]['med'], 0, 255); lab = np.array(r5.T.rgb2lab(rgb))
        for g in groups:
            if float(r5._de2000(lab, np.array([g['lab']]))[0]) <= de_max:
                g['keys'].append(k); g['sum'] += rgb; g['lab'] = np.array(r5.T.rgb2lab(g['sum'] / len(g['keys']))); break
        else: groups.append(dict(keys=[k], sum=rgb.copy(), lab=lab))
    out = {}
    with near_chart_ctx():
        r5.SKIN_ON = False
        for g in groups:
            mean = tuple(int(x) for x in np.clip(g['sum'] / len(g['keys']), 0, 255)); ch = r6.mapc(mean)
            for k in g['keys']: out[k] = ch
    return out


def mg_fn():
    cells = mg_cells()
    beads, fake = mg_beads(cells)
    beads, board_rm, nboard = mg_board_filter(cells, beads)
    ninner = mg_inner_features(cells, beads)
    fake = fake | board_rm
    MGC['beads'] = beads; MGC['fake'] = fake
    cls = {k: mg_class(cells[k]) for k in beads}
    beads, out_rm = mg_outside_light(cells, beads, cls)
    cls = {k: cls[k] for k in beads}
    iso = [k for k in beads if cls[k] in ('L', 'W') and sum(((k[0] + a, k[1] + b) in beads) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b) < 3]
    for k in iso: beads.discard(k); cls.pop(k)          # conta clara solta no meio da placa (menos de 3 vizinhas conta): placa com brilho
    pen = [k for k in beads if cls[k] in ('L', 'W') and cells[k]['nring'] >= 0.9 and sum(((k[0] + a, k[1] + b) not in beads) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) >= 2]
    for k in pen: beads.discard(k); cls.pop(k)          # ponta de 1 conta clara com brilho de placa (anel >= 0,9 da luz da placa) para fora do contorno: placa
    out_rm = out_rm + iso + pen
    cls = mg_smooth(cls, beads)
    # o contorno de fora da peça é PRETO (as contas de cinza escuro translúcido só aparecem por dentro, nos pés e no peito): uma conta 'cinza escuro' com vizinha de lado que não é conta é o preto do contorno com
    # um brilho de reflexo (o 20º percentil sobe a 0,35); e uma 'cinza escuro' com reflexo alto (p97 >= 200) cercada de claras (3 das 4 vizinhas) é uma conta CLARA na sombra
    n4 = lambda k: [(k[0] + a, k[1] + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    fix = {}
    for k in beads:
        if cls[k] != 'D': continue
        nbs = n4(k)
        if any(q not in beads for q in nbs): fix[k] = 'K'
        elif cells[k]['p97'] >= 200 and sum(1 for q in nbs if cls.get(q) in ('L', 'W')) >= 3: fix[k] = 'L'
    cls.update(fix)
    MGC['cls'] = cls
    keys = sorted(beads, key=lambda k: (k[1], k[0]))
    c0 = min(k[0] for k in keys); c1 = max(k[0] for k in keys); r0 = min(k[1] for k in keys); r1 = max(k[1] for k in keys)
    H_, W_ = r1 - r0 + 1, c1 - c0 + 1
    gray_let = {n: LET(code) for n, code in MG_GRAYS}
    col_let = mg_color_letters(cells, [k for k in beads if cls[k] == 'C'])
    rows = [['.'] * W_ for _ in range(H_)]
    ncol = 0
    with near_chart_ctx():
        r5.SKIN_ON = False
        for (c, r) in keys:
            v = cells[(c, r)]; k = cls[(c, r)]
            if k == 'C':
                ch = col_let[(c, r)]; ncol += 1
            else: ch = gray_let[k]
            rows[r - r0][c - c0] = ch
    rows = [''.join(r) for r in rows]
    cnt = {}
    for k_ in cls.values(): cnt[k_] = cnt.get(k_, 0) + 1
    LAST['raw'] = (len(rows[0]), len(rows)); LAST['n'] = sum(ch != '.' for r_ in rows for ch in r_)
    LAST['grid'] = None; LAST['M'] = len(keys); LAST['nonbg'] = len(keys); LAST['filled'] = 0; LAST['left'] = []; LAST['enclosed_bg'] = 0; LAST['colors'] = []
    MGC['origin'] = (c0, r0)
    print('  Megatron: %d pontos, %d numerados, polinômio ±%.2f/%.2f px; %d contas (%d recusadas = placa, %d pelo modelo da placa de %d células; %d de borda lidas só pelo lado de dentro, %d claras de fora do contorno preto com brilho de placa; %d cinza escuro do contorno viraram preto/claro): classes %s' % (MGC['npts'], MGC['nodes'], MGC['lat']['resid'][0], MGC['lat']['resid'][1], len(beads), len(fake), len(board_rm), nboard, ninner, len(out_rm), len(fix), cnt))
    return fin(rows)


K[4] = dict(fn=mg_fn)
