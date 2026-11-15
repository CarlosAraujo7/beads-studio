"""Minis (até 30x30) dos Cavaleiros do Zodíaco refeitos DIRETO DA ARTE (pedido dele no chat, 2026-11-12: "veja os moldes somente da categoria de
cavaleiros do zodíaco na aba pequenos e melhore todos os moldes levando em conta a arte original, as cores originais e as restrições de dimensões dos moldes
seguindo até o máximo de tamanho 30x30"; antes: "os olhos ficaram muito verticais e alguns sumiram, eles precisam ser mais simétricos e homogêneos").

LEI DO CATÁLOGO: só os minis `mini30-` da categoria Cavaleiros do Zodíaco (os da aba Pequenos), POR CIMA do que está no catálogo (mesmo id, nome, categoria e posição).

Como o mini é feito (render): a arte é lida numa grade de até 28 contas + 1 de contorno de cada lado; a fase horizontal da grade é escolhida para o eixo do rosto cair
no meio de uma conta ou entre duas (rosto e elmo simétricos); cada conta pega a cor de conta mais votada entre os pixels de COR (o traço fino da arte não vota), o
traço só vira conta preta quando domina a conta, o contorno de fora é preto, e o rosto (pele lisa, olhos horizontais, iguais e espelhados, com a cor da íris da arte)
é desenhado à mão em mini_cdz_defs.py olhando a folha de leitura (`face`).

  python tools/mini_cdz.py geom                      recortes e máscaras das artes (cache em tools/out/cdz_geom) + folha das máscaras
  python tools/mini_cdz.py eyefit [trecho ...]       mede na ARTE o eixo dos olhos e desenha a faixa com régua de meia em meia conta (tools/out/cdz_eyefit.png): daí saem AX e o modo
  python tools/mini_cdz.py iris [trecho ...]         cor da íris na arte e as contas mais parecidas (daí sai o 'iris' do EYE)
  python tools/mini_cdz.py fit [trecho ...]          o maior n (contas do lado maior, sem o contorno) cujo molde final cabe em 30x30 (daí sai N)
  python tools/mini_cdz.py render [trecho ...]       folhas arte | mini de antes | mini novo em tools/out/cdz_new_*.png
  python tools/mini_cdz.py headcmp [trecho ...] [--px=16] [--rows=8,24] [--codes] [--per=5]   a conferência principal: cabeça em ARTE | automático | final na mesma grade
  python tools/mini_cdz.py face "trecho" [r0 r1 c0 c1] [px]   folha de leitura: arte na grade | molde com códigos (coordenadas ANTES do corte das bordas)
  python tools/mini_cdz.py dump "trecho" [r0 r1 [c0 c1]]      a grade com folga em códigos (para escrever um retoque à mão)
  python tools/mini_cdz.py check [trecho ...]        por molde: tamanho, cores, contas, cores RARAS (<= 3 contas: ruído ou detalhe?) e pares quase iguais
  python tools/mini_cdz.py build                     grava data/mini_cdz_new.json (nome do mini -> linhas) e data/mini_cdz_base.json (sha do que está no catálogo)
  BEADS_ALTERAR_EXISTENTES=1 python tools/mini_cdz.py apply --autorizado [--dry]    grava (só o mini que ainda é como o build leu; UMA cópia inteira antes, nunca sobrescrita)
  BEADS_ALTERAR_EXISTENTES=1 python tools/mini_cdz.py revert --autorizado ["trecho" ...] [--orig]   volta (todos, ou só os que casam; só os que ainda estão como esta
                                                     ferramenta deixou); --orig = nos 7 que tinham os olhos de 2026-11-11, volta ao mini de ANTES desses olhos
  python tools/mini_cdz.py sheet                     folhas ARTE | antes | depois de todos (tools/out/mini_cdz_antes_depois_N.png), a partir do data/mini_cdz_new.json
  ... apply --autorizado --templates=cópia.js         testa a gravação numa CÓPIA do catálogo (cópia de segurança ao lado dela; registro e remessas.js não são tocados)"""
import os, sys, json, math, glob, hashlib, shutil, datetime, colorsys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('BEADPAL', '120')
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
import tplfile, loose, illus, illus6, r5
import outline as O
from palette import ALL

ROOT = os.path.dirname(HERE)
PATH = os.path.join(ROOT, 'templates.js')
D = os.path.join(HERE, 'data'); OUT = os.path.join(HERE, 'out'); GEOM_DIR = os.path.join(OUT, 'cdz_geom')
NEW = os.path.join(D, 'mini_cdz_new.json'); BASE = os.path.join(D, 'mini_cdz_base.json'); APPLIED = os.path.join(D, 'mini_cdz_applied.json')
TEST = [False]          # --templates=cópia.js: grava numa CÓPIA do catálogo (nunca teste a trava no arquivo real)
L = {p['code']: p['letter'] for p in ALL}; C = {p['letter']: p['code'] for p in ALL}
RGB = {p['letter']: tuple(int(p['hex'].lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)) for p in ALL}
LAB = {l: illus._lab(np.array(v, np.float32)) for l, v in RGB.items()}
BLACK = L['H7']
DARKS = {l for l in RGB if LAB[l][0] < 30}
GOLDS = {L[c] for c in ('A4', 'A3', 'G5', 'G9', 'G13', 'F11', 'G6', 'G7', 'A11', 'A13', 'A5', 'A1')}
SKINS = {L[c] for c in ('E11', 'E1', 'E14', 'E15', 'G1', 'G2', 'G3', 'A12', 'F1', 'E8', 'A9')}
# olhos (pedido dele: horizontais, simétricos e homogêneos): o olho esquerdo; o direito é o espelho. K pálpebra preta, W branco, I íris (cor da arte), S pele
EYES = {'I': ['KKKK', 'WIIW', 'SIIS'],          # padrão: pálpebra de 4, íris 2x2 no meio, branco dos dois lados (cada olho é simétrico)
        'J': ['KKKK', 'WIIW'],                  # o mesmo, mais baixo (olho meio fechado, rosto baixo)
        'F': ['KKK', 'WII', 'WII'],             # rosto estreito: 3 de largura, branco do lado de fora
        'C': ['KKK', 'WII', 'SII'],
        'G': ['KK', 'II', 'II'],                # rosto muito estreito: só a íris 2x2 sob a pálpebra
        'Z': ['KKKK'], 'Y': ['KKK'],            # olho fechado
        'B': ['KKK', 'WIW'],                    # sobrancelha grossa e pupila pequena no meio do branco (Aldebaran)
        'P': ['KKK', 'WWI'],                    # o mesmo, com a pupila do lado de dentro
        'M': ['KKK', 'III', 'SIS'],             # olho todo íris (sem branco)
        'A': ['KKKK', ' WIW']}                  # sobrancelha grossa de 4 (1 a mais para fora) e pupila pequena no meio do branco


def de(a, b): return float(np.linalg.norm(LAB[a] - LAB[b]))


def mode(seq):
    """o valor mais comum; no empate, sempre o mesmo (o primeiro pela ordem das letras). NÃO use max(set(x), key=x.count): a ordem de um set de strings muda a cada
    execução do Python (hash aleatório) e o molde saía diferente de uma execução para outra"""
    cnt = {}
    for v in seq: cnt[v] = cnt.get(v, 0) + 1
    return max(sorted(cnt), key=lambda v: cnt[v])


def slug(s): return ''.join(ch for ch in s.lower() if ch.isalnum() or ch == ' ').replace(' ', '-')[:60]


def sha(rows): return hashlib.sha1('\n'.join(rows).encode('utf-8')).hexdigest()[:12]


# ------------------------------------------------------------------------------------------------------------------------------------------ arte e máscara
def rem_dir(rem):
    for d in (os.path.join(ROOT, 'remessas', 'remessa ' + rem), os.path.join(ROOT, 'remessas', 'Remessa ' + rem)):
        if os.path.isdir(d): return d
    raise SystemExit('sem a pasta da remessa ' + rem)


def art_path(big):
    import mini_cdz_defs as DF
    rem, idx = DF.SRC[big]
    return sorted(glob.glob(os.path.join(rem_dir(rem), '*')))[idx]


def geom(big, force=False):
    """(raw, fg): a arte recortada na caixa da figura (uint8 HxWx3) e a máscara da figura (bool). Cache em tools/out/cdz_geom."""
    import mini_cdz_defs as DF
    os.makedirs(GEOM_DIR, exist_ok=True)
    p = os.path.join(GEOM_DIR, slug(big) + '.npz')
    if os.path.exists(p) and not force:
        z = np.load(p); return z['raw'], z['fg']
    rem, idx = DF.SRC[big]
    if rem == '29':
        import r29_exfinal as Z
        ent = next(c for c in Z.CFG if c[0] == DF.R29NAME.get(big, big))
        Z.CUR[0] = '__mini__'; Z.NO_MOUTH[0] = False; Z.KW6.clear(); Z.KW6.update(size=30)
        ent[3]()
    else:
        rgb = illus._load(art_path(big), DF.BOX.get(big))
        illus6.convert6(rgb=rgb, size=30, **DF.MASKKW.get(big, dict(thr=240, seal=0.0)))
    raw = illus6.LAST_GEOM['raw'].copy(); fg = illus6.LAST_GEOM['fg'].copy()
    # só as peças grandes da figura (restos de texto e respingos saem)
    n, lab, st, _ = cv2.connectedComponentsWithStats(fg.astype(np.uint8), 8)
    if n > 2:
        big_a = st[1:, cv2.CC_STAT_AREA].max()
        keep = np.zeros(n, bool); keep[1:] = st[1:, cv2.CC_STAT_AREA] >= 0.02 * big_a
        fg = keep[lab]
    ys, xs = np.nonzero(fg)
    raw = raw[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; fg = fg[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    np.savez_compressed(p, raw=raw, fg=fg)
    return raw, fg


# ------------------------------------------------------------------------------------------------------------------------------------------ cores
def kmeans(X, K, seed=7, iters=25):
    rng = np.random.RandomState(seed)
    n = len(X)
    cen = [X[rng.randint(n)]]
    d2 = ((X - cen[0]) ** 2).sum(1)
    for _ in range(1, K):
        i = rng.choice(n, p=d2 / d2.sum()); cen.append(X[i]); d2 = np.minimum(d2, ((X - X[i]) ** 2).sum(1))
    cen = np.array(cen, np.float64)
    for _ in range(iters):
        lab = nearest(X, cen)
        for k in range(K):
            m = lab == k
            if m.any(): cen[k] = X[m].mean(0)
    return cen


def nearest(X, cen):
    out = np.empty(len(X), np.int32)
    for s in range(0, len(X), 200000):
        blk = X[s:s + 200000]
        out[s:s + 200000] = ((blk[:, None, :] - cen[None]) ** 2).sum(2).argmin(1)
    return out


_GOLD_RAMP = [(78.0, 'A4'), (60.0, 'G5'), (44.0, 'G13'), (9.0, 'F11')]


def auto_bead(rgb, Lc, skin=True):
    """conta de um centro de cor da arte: a mais parecida do kit (ΔE2000), com a rampa curta do dourado dos Cavaleiros (o kit não tem dourado escuro)"""
    h, s, v = colorsys.rgb_to_hsv(*(np.array(rgb, float) / 255.0)); h *= 360
    if (36 <= h <= 64 and s >= 0.45) or (26 <= h < 36 and s >= 0.62 and Lc >= 38):
        for lo, code in _GOLD_RAMP:
            if Lc >= lo: return L['A3'] if (code == 'A4' and s < 0.6) else L[code]
    if 36 <= h <= 64 and 0.12 <= s < 0.45 and Lc >= 70: return L['A3'] if Lc >= 84 else L['G9']
    if s < 0.10 and Lc >= 90: return L['H2']
    if Lc < 24 and 5 <= h <= 45 and s >= 0.35 and Lc >= 6: return L['G8']                                  # castanho bem escuro (cabelo): marrom-escuro, não preto
    r5.SKIN_ON = skin
    let = r5.near120(tuple(float(x) for x in rgb), dark=(Lc < 16))
    return L['H7'] if let == L['H6'] else let          # H6 e H7 são dois pretos quase iguais (ΔE 3,7): um só


# ------------------------------------------------------------------------------------------------------------------------------------------ render
DEF = dict(n=28, ax=None, mode='auto', yshift=0.0, K=16, colmap=(), tline=0.30, cov=0.36, line_L=38.0, line_C=26.0, area_k=0.42, skin=True, skin_code='E11',
           sm_de=26.0, gold=True, ops=(), blur=2, keep=(), minshare=0.0, rare_n=6, rare_thr=16.0, t1=0.07, sep_de=20.0, eye=None, merge_de=6.0)

_SHADE = {'A4': 'G13', 'A3': 'G13', 'A1': 'G9', 'G5': 'G13', 'G9': 'G13', 'A13': 'G13', 'A5': 'G13', 'A11': 'G13', 'G13': 'F11', 'G6': 'F11', 'G7': 'F11', 'H2': 'H3', 'D8': 'H3', 'H3': 'H4', 'E11': 'G3', 'E14': 'G3', 'E1': 'E8'}


def shade_of(base):
    """tom mais escuro da própria cor para a linha interna (None = região já escura: a linha não aparece)"""
    if LAB[base][0] < 38: return None
    c = C[base]
    if c in _SHADE: return L[_SHADE[c]]
    Lb = LAB[base]; tgt = np.array([Lb[0] - 28, Lb[1] * 0.95, Lb[2] * 0.95])
    cand = [(float(np.linalg.norm(v - tgt)), l) for l, v in LAB.items() if v[0] < Lb[0] - 12 and not any(p['letter'] == l and p.get('alias') for p in ALL)]
    return min(cand)[1] if cand else None


_STAGE = {}


def thin_of(dark, ppb, area_k):
    """traço FINO: o escuro da arte menos as áreas escuras grandes (cabelo, roupa preta), que são cor"""
    k = max(3, int(round(area_k * ppb))) | 1
    ar = cv2.morphologyEx(dark.astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))) > 0
    ar = cv2.dilate(ar.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    return dark & ~ar


def color_stage(big, sp):
    """a parte cara, que não depende da grade (cache em memória): o escuro da arte, os centros de cor (k-means + cores raras) e o centro de cada pixel da figura"""
    key = (big, int(sp['K']), int(sp['blur']), int(sp['rare_n']), float(sp['rare_thr']), float(sp['line_L']), float(sp['line_C']), float(sp['area_k']))
    if key in _STAGE: return _STAGE[key]
    raw, fg = geom(big)
    h, w = fg.shape
    lab0 = illus._lab(raw.astype(np.float32)); L0 = lab0[..., 0]; C0 = np.hypot(lab0[..., 1], lab0[..., 2])
    dark = fg & (L0 < sp['line_L']) & ((C0 < sp['line_C']) | (L0 < sp['line_L'] - 14))
    img = raw.copy()
    for _ in range(int(sp['blur'])): img = cv2.bilateralFilter(img, 9, 40, 9)
    fill0 = fg & ~thin_of(dark, max(w, h) / 28.0, sp['area_k'])
    labimg = illus._lab(img.astype(np.float32))
    pix = labimg[fill0].astype(np.float64)
    rng = np.random.RandomState(11)
    samp = pix if len(pix) <= 40000 else pix[rng.choice(len(pix), 40000, replace=False)]
    cen = kmeans(samp, int(sp['K']))
    for _ in range(int(sp['rare_n'])):                    # cores raras e pequenas (joia do elmo, íris) que o k-means funde com a vizinha ganham um centro próprio
        dmin = np.sqrt(((samp[:, None, :] - cen[None]) ** 2).sum(2).min(1))
        far = dmin > sp['rare_thr']
        if far.sum() < max(6, 0.0006 * len(samp)): break
        seedpt = samp[int(np.argmax(dmin))]
        close = samp[np.linalg.norm(samp - seedpt, axis=1) < sp['rare_thr'] * 0.8]
        if len(close) < 4: break
        cen = np.vstack([cen, close.mean(0)])
    lidimg = np.full((h, w), -1, np.int32)
    lidimg[fg] = nearest(labimg[fg].astype(np.float64), cen)
    lid0 = lidimg[fill0]; cols = img[fill0].astype(np.float64)
    means = []; counts = []
    for kk in range(len(cen)):
        sel = lid0 == kk
        means.append(cols[sel].mean(0) if sel.any() else np.zeros(3)); counts.append(int(sel.sum()))
    st = dict(raw=raw, fg=fg, dark=dark, cen=cen, lidimg=lidimg, means=means, counts=counts)
    _STAGE[key] = st
    return st


def fit_n(big, spec=None, lo=25, hi=33, lim=30):
    """o maior n (contas do lado maior da figura, sem o contorno) cujo molde final cabe em lim x lim"""
    best = None
    for n in range(lo, hi + 1):
        rows, info = render(big, dict(spec or {}, n=n))
        if len(rows) <= lim and len(rows[0]) <= lim: best = (n, len(rows[0]), len(rows))
    return best


def grid_geom(w, h, n, ax, mode, yshift):
    ppb = max(w, h) / float(n)
    for _ in range(60):
        cands = []
        if ax is None:
            nw = int(math.ceil(w / ppb - 1e-9)); cands.append((nw, -(nw * ppb - w) / 2.0))
        else:
            for off in (0.0, 0.5):
                if (mode == 'edge' and off) or (mode == 'center' and not off): continue
                m = int(math.ceil(ax / ppb - off - 1e-9))
                gx0 = ax - (m + off) * ppb
                cands.append((int(math.ceil((w - gx0) / ppb - 1e-9)), gx0))
        nw, gx0 = min(cands, key=lambda t: (t[0], abs(t[1])))
        gy0 = -yshift * ppb
        nh = int(math.ceil((h - gy0) / ppb - 1e-9))
        if max(nw, nh) <= n: return ppb, gx0, gy0, nw, nh
        ppb *= 1.004
    raise SystemExit('grade não coube')


def render(big, spec=None, upto='final'):
    """devolve (rows, info). info: ppb, gx0, gy0, nw, nh, raw, fg, pad (grade com 1 de folga em volta, ANTES do corte: é nela que valem as coordenadas das ops), off=(dy, dx)
    tal que a conta (r, c) da grade com folga cobre na arte x em [gx0 + (c - 1)*ppb, +ppb), y em [gy0 + (r - 1)*ppb, +ppb)"""
    import mini_cdz_defs as DF
    sp = dict(DEF); sp.update(DF.SPEC.get(big, {}))
    if spec: sp.update(spec)
    st = color_stage(big, sp)
    raw, fg, dark = st['raw'], st['fg'], st['dark']
    h, w = fg.shape
    ppb, gx0, gy0, nw, nh = grid_geom(w, h, sp['n'], sp['ax'], sp['mode'], sp['yshift'])
    cy = np.floor((np.arange(h) - gy0) / ppb).astype(int); cx = np.floor((np.arange(w) - gx0) / ppb).astype(int)
    cell = cy[:, None] * nw + cx[None, :]; ncell = nh * nw
    area = ppb * ppb
    thin = thin_of(dark, ppb, sp['area_k'])          # traço fino da arte (não vota nas cores)
    fill = fg & ~thin
    cen = st['cen']; lid = st['lidimg'][fill]
    letters = []; cinfo = []
    for kk in range(len(cen)):
        mean = st['means'][kk]
        let = None
        for ref, tol, code in list(sp['colmap']) + ([(sp['skin_rgb'], 16, sp['skin_code'])] if sp.get('skin_rgb') else []):
            if np.linalg.norm(mean - np.array(ref, float)) <= tol: let = L[code]; break
        if let is None:
            let = auto_bead(mean, float(cen[kk][0]), sp['skin'])
            if sp['skin'] and let in SKINS and cen[kk][0] >= 78: let = L[sp['skin_code']]          # pele clara: um tom só (o rosto é liso)
        letters.append(let); cinfo.append((tuple(int(round(v)) for v in mean), st['counts'][kk], C[let]))
    lets = sorted(set(letters)); li = {l: i for i, l in enumerate(lets)}
    bead_of_pix = np.array([li[l] for l in letters], np.int32)[lid]
    nB = len(lets)
    hist = np.bincount(cell[fill] * nB + bead_of_pix, minlength=ncell * nB).reshape(ncell, nB).astype(np.float64)
    n_fg = np.bincount(cell.ravel(), weights=fg.ravel().astype(np.float64), minlength=ncell)
    n_th = np.bincount(cell.ravel(), weights=thin.ravel().astype(np.float64), minlength=ncell)
    cover = (n_fg / area).reshape(nh, nw); lf = (n_th / area).reshape(nh, nw)
    win = hist.argmax(1).reshape(nh, nw); nfill = hist.sum(1).reshape(nh, nw)
    share = (hist.max(1) / np.maximum(hist.sum(1), 1)).reshape(nh, nw)
    inside = cover >= sp['cov']
    strong = inside & ((lf >= sp['tline']) | (nfill < 0.08 * area))
    soft = np.zeros_like(strong)
    if sp['t1']:
        cand = inside & (lf >= sp['t1'])
        ridge = np.zeros_like(cand)
        for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
            a = illus6._shift(lf, dy, dx); b = illus6._shift(lf, -dy, -dx)
            ridge |= (lf >= a) & (lf >= b) & ((lf > a) | (lf > b))
        soft = cand & ridge & ~strong
        soft = thin_lines(soft, lf)
        nbc = sum(illus6._shift((soft | strong).astype(np.float32), dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx)
        soft &= nbc > 0
        nl, lab_l, st_l, _ = cv2.connectedComponentsWithStats((soft | strong).astype(np.uint8), connectivity=8)      # risquinho de 1-2 contas solto some
        for i_ in range(1, nl):
            if st_l[i_][4] <= 2: soft[lab_l == i_] = False
    G = [['.'] * (nw + 2) for _ in range(nh + 2)]
    SH = np.zeros((nh + 2, nw + 2))
    for j in range(nh):
        for i in range(nw):
            if not inside[j, i]: continue
            if strong[j, i]: G[j + 1][i + 1] = BLACK; SH[j + 1, i + 1] = 1.0
            else: G[j + 1][i + 1] = lets[win[j, i]]; SH[j + 1, i + 1] = share[j, i]
    if soft.any():
        G2 = [r[:] for r in G]
        for j in range(nh):
            for i in range(nw):
                if not soft[j, i]: continue
                y, x = j + 1, i + 1
                if any(G[v][u] == '.' for v, u in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1))): continue      # borda da figura: o contorno de fora já resolve
                nbl = [G[v][u] for v in (y - 1, y, y + 1) for u in (x - 1, x, x + 1) if (v, u) != (y, x) and G[v][u] not in ('.', BLACK)
                       and not (0 <= v - 1 < nh and 0 <= u - 1 < nw and soft[v - 1, u - 1])]
                if len(nbl) < 2: continue
                base = mode(nbl)
                if all(a in GOLDS for a in nbl): sh = L['F11']                      # linha dentro do dourado: marrom, como gravação
                elif max(de(a, base) for a in nbl) > sp['sep_de']: continue        # cores diferentes dos dois lados: a própria cor separa, não precisa de linha
                else: sh = shade_of(base)
                if sh: G2[y][x] = sh; SH[y, x] = 1.0
        G = G2
    info = dict(ppb=ppb, gx0=gx0, gy0=gy0, nw=nw, nh=nh, raw=raw, fg=fg, clusters=cinfo, spec=sp)
    info['axcol'] = None if sp['ax'] is None else (sp['ax'] - gx0) / ppb + 1          # coluna (com fração) do eixo na grade com folga; a2 = 2*axcol - 1
    if upto == 'raw': return G, info
    G = smooth(G, SH, sp['sm_de'], keep={L[c] for c in sp['keep']})
    if sp['gold']: G = mode_family(G, GOLDS)
    G = lone_shade(G)
    G = holes(G)
    G = ring(G)
    G = merge_similar(G, sp['merge_de'])
    info['auto'] = [''.join(r) for r in G]
    if sp.get('eye') and info['axcol'] is not None:
        # olhos pela medida da arte: sp['eye'] = dict(style, row = linha da pálpebra, iris, iris2 = cor da fileira de baixo da íris (opcional), k0 = 1ª conta do olho a
        # partir do eixo (padrão 2), only = 'L' | 'R' (um olho só), band = pinta de pele a faixa inteira entre os cantos de fora (padrão não: o que a arte tem entre os
        # olhos, mecha ou ponta do elmo, fica), keep = códigos que a faixa não pinta, below = linhas limpas embaixo da íris (resto do olho maior da arte)
        e = sp['eye']; axc = info['axcol']
        edge = abs(axc - round(axc)) < 0.25
        c = int(round(axc)) if edge else int(math.floor(axc))
        a2 = 2 * c - 1 if edge else 2 * c
        pat = EYES[e.get('style', 'I')]; wd = len(pat[0]); k0 = e.get('k0', 2)
        cl = c - k0 - wd + 1
        skin = e.get('skin', sp['skin_code'])
        row = e['row'] if 'row' in e else int(math.floor((e['y'] - gy0) / ppb)) + 1          # 'y' = pixel da arte no meio da linha da pálpebra (vale com qualquer n)
        info['eyeinfo'] = dict(a2=a2, cl=cl, row=row, c=c, edge=edge)
        if e.get('band', False) and len(pat) > 1:
            G = apply_ops(G, [('paint', row + 1, row + len(pat) - 1, cl - e.get('margin', 0), a2 - cl + e.get('margin', 0), tuple(e.get('keep', ())), skin)])
        prot = set()
        G = stamp_eyes(G, row, cl, a2, e.get('iris', 'H7'), e.get('style', 'I'), skin, e.get('lash', 'H7'), e.get('only'), e.get('iris2'), e.get('below', 1), e.get('keep', ()), prot)
        G = unify_face_skin(G, row, len(pat), cl, a2, skin, e.get('face_also', ()), prot, tight=bool(e.get('face_also')))
        info['prot'] = prot
    if sp['skin']: G = face_specks(G, protect=info.get('prot', set()))
    G = apply_ops(G, sp['ops'])
    info['pad'] = [''.join(r) for r in G]
    rows = [''.join(r) for r in G]
    top = next(y for y in range(len(rows)) if any(c != '.' for c in rows[y])); left = next(x for x in range(len(rows[0])) if any(r[x] != '.' for r in rows))
    info['off'] = (top, left)
    rows = O.trim(rows)
    if loose.loose_count(rows): rows = O.trim(loose.fix_loose(rows))
    return rows, info


def thin_lines(mask, lf):
    """afina as linhas para 1 conta: enquanto houver bloco 2x2 cheio, tira dele a conta de menor fração de traço"""
    m = mask.copy(); H, W = m.shape
    for _ in range(400):
        blk = m[:-1, :-1] & m[1:, :-1] & m[:-1, 1:] & m[1:, 1:]
        ys, xs = np.nonzero(blk)
        if not len(ys): break
        best = None
        for y, x in zip(ys, xs):
            for v, u in ((y, x), (y + 1, x), (y, x + 1), (y + 1, x + 1)):
                if best is None or lf[v, u] < best[0]: best = (lf[v, u], v, u)
        m[best[1], best[2]] = False
    return m


def lone_shade(G, codes=('F11', 'G8', 'G13')):
    """sombra marrom do dourado (linha interna ou tom escuro) que ficou numa conta SÓ, sem outra igual nem preta encostada: vira a cor mais comum em volta"""
    H, W = len(G), len(G[0]); fam = {L[c] for c in codes}; G2 = [r[:] for r in G]
    for y in range(H):
        for x in range(W):
            a = G[y][x]
            if a not in fam: continue
            nb = [G[v][u] for v in range(max(0, y - 1), min(H, y + 2)) for u in range(max(0, x - 1), min(W, x + 2)) if (v, u) != (y, x) and G[v][u] != '.']
            if any(b in fam or b == BLACK for b in nb) or len(nb) < 5: continue
            G2[y][x] = mode(nb)
    return G2


_DE00 = {}


def de00(a, b):
    """ΔE2000 entre duas contas (letras)"""
    k = (a, b) if a < b else (b, a)
    if k not in _DE00:
        import palette_tone as T
        la = np.array(T.rgb2lab(np.array(RGB[a], float))); lb = np.array(T.rgb2lab(np.array(RGB[b], float)))
        _DE00[k] = float(r5._de2000(la, lb[None])[0])
    return _DE00[k]


def merge_similar(G, T=6.0):
    """cores quase idênticas no mesmo molde (ΔE2000 < T; ex.: dois vermelhos F5 e F8) viram a mais usada: quem monta não precisa separar duas contas iguais"""
    if not T: return G
    while True:
        cnt = {}
        for r in G:
            for ch in r:
                if ch != '.': cnt[ch] = cnt.get(ch, 0) + 1
        ls = sorted(cnt)
        pairs = [(de00(a, b), a, b) for i, a in enumerate(ls) for b in ls[i + 1:] if de00(a, b) < T or (de00(a, b) < T + 1.5 and min(cnt[a], cnt[b]) <= 6)]          # tom parecido com meia dúzia de contas também
        if not pairs: return G
        _, a, b = min(pairs)
        lo, hi = (a, b) if cnt[a] <= cnt[b] else (b, a)
        G = [[hi if ch == lo else ch for ch in r] for r in G]


def nb8(G, y, x):
    H, W = len(G), len(G[0])
    return [G[v][u] for v in range(max(0, y - 1), min(H, y + 2)) for u in range(max(0, x - 1), min(W, x + 2)) if (v, u) != (y, x) and G[v][u] != '.']


def smooth(G, SH, sm_de, keep=(), iters=3):
    """tira o salpicado: conta sem vizinha da mesma cor vira a cor parecida mais comum em volta; conta isolada de cor bem diferente só fica se a arte a sustenta (a cor domina a conta)"""
    H, W = len(G), len(G[0])
    for _ in range(iters):
        G2 = [r[:] for r in G]; ch = 0
        for y in range(H):
            for x in range(W):
                a = G[y][x]
                if a == '.' or a in keep: continue
                nb = nb8(G, y, x)
                if not nb: continue
                same = nb.count(a)
                if same >= 2: continue
                cnt = {}
                for b in nb:
                    if b != a: cnt[b] = cnt.get(b, 0) + 1
                if not cnt: continue
                sim = {b: c for b, c in cnt.items() if de(a, b) < sm_de}
                if sim:
                    b = max(sim, key=sim.get)
                    if sim[b] >= (2 if same == 0 else 4): G2[y][x] = b; ch += 1; continue
                if same == 0 and (a == BLACK or SH[y, x] < 0.62):
                    b = max(cnt, key=cnt.get)
                    if cnt[b] >= 3: G2[y][x] = b; ch += 1
        G = G2
        if not ch: break
    return G


def mode_family(G, fam, iters=2, need=5):
    H, W = len(G), len(G[0])
    for _ in range(iters):
        G2 = [r[:] for r in G]
        for y in range(H):
            for x in range(W):
                if G[y][x] not in fam: continue
                cnt = {}
                for v in range(max(0, y - 1), min(H, y + 2)):
                    for u in range(max(0, x - 1), min(W, x + 2)):
                        c = G[v][u]
                        if c in fam: cnt[c] = cnt.get(c, 0) + 1
                b = max(cnt, key=cnt.get)
                if b != G[y][x] and cnt[b] >= need: G2[y][x] = b
        G = G2
    return G


def holes(G, maxsize=2):
    """vão de fundo fechado dentro da figura com até maxsize contas vira preto (fresta entre braço e corpo)"""
    H, W = len(G), len(G[0]); seen = [[False] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if G[y][x] != '.' or seen[y][x]: continue
            comp = [(y, x)]; seen[y][x] = True; border = False; q = [(y, x)]
            while q:
                v, u = q.pop()
                for vv, uu in ((v - 1, u), (v + 1, u), (v, u - 1), (v, u + 1)):
                    if not (0 <= vv < H and 0 <= uu < W): border = True; continue
                    if G[vv][uu] == '.' and not seen[vv][uu]: seen[vv][uu] = True; comp.append((vv, uu)); q.append((vv, uu))
            if not border and len(comp) <= maxsize:
                for v, u in comp: G[v][u] = BLACK
    return G


def ring(G):
    """contorno de fora preto (menos onde a borda já é escura)"""
    H, W = len(G), len(G[0]); G2 = [r[:] for r in G]
    for y in range(H):
        for x in range(W):
            if G[y][x] != '.': continue
            nb = [G[v][u] for v, u in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)) if 0 <= v < H and 0 <= u < W and G[v][u] != '.']
            if nb and not all(b in DARKS for b in nb): G2[y][x] = BLACK
    return G2


def stamp_eyes(G, r, cl, a2, iris, style='I', skin='E11', lash='H7', only=None, iris2=None, below=1, keep=(), prot=None):
    """carimba os dois olhos (o direito é o espelho do esquerdo em torno de a2/2); only = 'L' | 'R' carimba um só; iris2 = cor da última fileira da íris;
    below = quantas linhas embaixo do olho são limpas (resto do olho da arte, que é mais alto que o modelo): embaixo da íris tudo que não é pele vira pele, embaixo do
    branco só o que é escuro; as contas dos códigos de keep ficam. prot (set) recebe as contas carimbadas, que as limpezas seguintes não tocam"""
    H, W = len(G), len(G[0]); pat = EYES[style]
    if prot is None: prot = set()
    def put(y, x, code):
        if 0 <= y < H and 0 <= x < W and G[y][x] != '.': G[y][x] = L[code]; prot.add((y, x))
    irows = [dy for dy, ln in enumerate(pat) if 'I' in ln]
    last = max(irows) if irows else None
    for side in ('L', 'R'):
        if only and side != only: continue
        for dy, ln in enumerate(pat):
            for dx, ch in enumerate(ln):
                if ch == ' ': continue
                x = cl + dx if side == 'L' else a2 - (cl + dx)
                code = {'K': lash, 'W': 'H2', 'I': (iris2 if (iris2 and dy == last and len(irows) > 1) else iris), 'S': skin}[ch]
                put(r + dy, x, code)
        if last is not None and below:
            for dx, ch in enumerate(pat[last]):
                x = cl + dx if side == 'L' else a2 - (cl + dx)
                for d in range(1, below + 1):
                    y = r + last + d
                    if not (0 <= y < H and 0 <= x < W) or G[y][x] == '.' or G[y][x] in SKINS or C[G[y][x]] in keep: continue
                    if ch == 'I' or LAB[G[y][x]][0] < 50: G[y][x] = L[skin]
    return G


def unify_face_skin(G, r, hgt, cl, a2, skin, also=(), prot=(), tight=False):
    """rosto liso: os tons de pele (e os códigos de `also`: cor do rosto que não é conta de pele, ex.: pele laranja da arte) ligados à pele de baixo dos olhos, dentro da
    caixa do rosto, viram a conta de pele do molde. tight = caixa justa (só entre os cantos de fora dos olhos e para baixo), para a cor de `also` do elmo não entrar"""
    H, W = len(G), len(G[0]); ok = set(SKINS) | {L[c] for c in also}
    if tight: y0, y1, x0, x1 = max(0, r), min(H - 1, r + hgt + 6), max(0, cl), min(W - 1, a2 - cl)
    else: y0, y1, x0, x1 = max(0, r - 3), min(H - 1, r + hgt + 8), max(0, cl - 3), min(W - 1, a2 - cl + 3)
    seen = set(); q = [(y, x) for y in range(r + 1, min(H, r + hgt + 2)) for x in range(max(0, cl), min(W, a2 - cl + 1)) if G[y][x] in ok and (y, x) not in prot]
    seen.update(q)
    while q:
        y, x = q.pop()
        for v in (y - 1, y, y + 1):
            for u in (x - 1, x, x + 1):
                if (v, u) in seen or not (y0 <= v <= y1 and x0 <= u <= x1) or G[v][u] not in ok or (v, u) in prot: continue
                seen.add((v, u)); q.append((v, u))
    for y, x in seen: G[y][x] = L[skin]
    return G


def face_specks(G, need=6, need_dark=5, protect=(), iters=2):
    """resto de traço na pele: conta que não é pele cercada de pele (>= need das 8 vizinhas; >= need_dark se for escura: nariz, boca, cílio, sobrancelha solta)
    vira a pele em volta. As contas de `protect` (olhos carimbados) não mudam"""
    H, W = len(G), len(G[0])
    for _ in range(iters):
        G2 = [r[:] for r in G]; ch = 0
        for y in range(1, H - 1):
            for x in range(1, W - 1):
                a = G[y][x]
                if a == '.' or a in SKINS or (y, x) in protect: continue
                nb = [G[v][u] for v in (y - 1, y, y + 1) for u in (x - 1, x, x + 1) if (v, u) != (y, x)]
                sk = [b for b in nb if b in SKINS]
                if len(sk) >= (need_dark if LAB[a][0] < 50 else need): G2[y][x] = mode(sk); ch += 1
        G = G2
        if not ch: break
    return G


def apply_ops(G, ops):
    """ops na grade COM FOLGA (antes do corte): ('set', {(l, c): código}); ('block', l, c, [linhas], {símbolo: código}) (' ' não mexe, '.' esvazia);
    ('map', l0, l1, c0, c1, {código: código}) (inclusivo); ('fill', l0, l1, c0, c1, código) (só onde há conta); ('sym', l0, l1, a2, 'L'|'R') espelha as linhas l0..l1 em torno do
    eixo a2/2 copiando o lado esquerdo ('L') ou direito para o outro; ('fn', f) f(G) -> G"""
    H, W = len(G), len(G[0])
    def put(y, x, code):
        if code == ' ' or not (0 <= y < H and 0 <= x < W): return
        G[y][x] = '.' if code == '.' else L[code]
    for op in ops:
        if op[0] == 'set':
            for (y, x), code in op[1].items(): put(y, x, code)
        elif op[0] == 'block':
            _, r0, c0, lines, leg = op
            for dy, s in enumerate(lines):
                for dx, ch in enumerate(s):
                    if ch != ' ': put(r0 + dy, c0 + dx, leg.get(ch, ch) if ch != '.' else '.')
        elif op[0] == 'map':
            _, r0, r1, c0, c1, mp = op
            for y in range(max(0, r0), min(H, r1 + 1)):
                for x in range(max(0, c0), min(W, c1 + 1)):
                    if G[y][x] != '.' and C[G[y][x]] in mp: put(y, x, mp[C[G[y][x]]])
        elif op[0] == 'fill':
            _, r0, r1, c0, c1, code = op
            for y in range(max(0, r0), min(H, r1 + 1)):
                for x in range(max(0, c0), min(W, c1 + 1)):
                    if G[y][x] != '.': put(y, x, code)
        elif op[0] == 'paint':                 # ('paint', l0, l1, c0, c1, (códigos que ficam), código): no retângulo, toda conta que NÃO é dos códigos que ficam vira o código (limpa o rosto)
            _, r0, r1, c0, c1, keep, code = op
            for y in range(max(0, r0), min(H, r1 + 1)):
                for x in range(max(0, c0), min(W, c1 + 1)):
                    if G[y][x] != '.' and C[G[y][x]] not in keep: put(y, x, code)
        elif op[0] == 'eyes':                  # ('eyes', linha da pálpebra, coluna esquerda do olho esquerdo, a2 = soma das colunas espelhadas, íris[, estilo[, pele[, pálpebra[, only]]]])
            _, r, cl, a2, iris = op[:5]; style = op[5] if len(op) > 5 else 'I'; skin = op[6] if len(op) > 6 else 'E11'; lash = op[7] if len(op) > 7 else 'H7'
            G = stamp_eyes(G, r, cl, a2, iris, style, skin, lash, op[8] if len(op) > 8 else None, None, 0)
        elif op[0] == 'sym':
            _, r0, r1, a2, side = op
            for y in range(max(0, r0), min(H, r1 + 1)):
                for x in range(W):
                    m = a2 - x
                    if not (0 <= m < W) or m == x: continue
                    if (side == 'L' and x < m) or (side == 'R' and x > m): G[y][m] = G[y][x]
        elif op[0] == 'fn': G = op[1](G)
    return G


def find_axis(big, top=0.62):
    """eixo de simetria da CABEÇA na arte (x em pixels do recorte) e a nota (0 = espelho perfeito): menor diferença entre a imagem e o espelho dela na parte de cima da figura"""
    raw, fg = geom(big)
    h, w = fg.shape; sc = 240.0 / w
    W = 240; H = int(round(h * sc))
    img = cv2.resize(raw, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32); m = cv2.resize(fg.astype(np.uint8), (W, H), interpolation=cv2.INTER_AREA) > 0
    img[~m] = 255
    img = img[:int(H * top)]; m = m[:int(H * top)]
    best = None
    for a in range(int(W * 0.3), int(W * 0.7)):
        Dm = min(a, W - a)
        l = img[:, a - Dm:a][:, ::-1]; r = img[:, a:a + Dm]; ml = m[:, a - Dm:a][:, ::-1]; mr = m[:, a:a + Dm]
        u = ml | mr
        if u.sum() < 0.5 * m.sum(): continue
        d = float(np.abs(l - r).sum(2)[u].mean()) / 3.0 + 60.0 * (1.0 - u.sum() / float(m.sum()))
        if best is None or d < best[0]: best = (d, a)
    # refino em meio pixel
    return best[1] / sc, best[0]


def face_mask(big):
    """máscara da PELE do rosto na arte (maior mancha da cor de pele na parte de cima da figura) e a cor de pele usada"""
    import mini_cdz_defs as DF
    raw, fg = geom(big)
    sp = dict(DEF); sp.update(DF.SPEC.get(big, {}))
    img = raw.copy()
    for _ in range(2): img = cv2.bilateralFilter(img, 9, 40, 9)
    ref = sp.get('skin_rgb')
    if ref is None:
        lab = illus._lab(img[fg].astype(np.float32)); rng = np.random.RandomState(11)
        samp = lab if len(lab) <= 40000 else lab[rng.choice(len(lab), 40000, replace=False)]
        cen = kmeans(samp.astype(np.float64), 16); lid = nearest(samp.astype(np.float64), cen); cols = img[fg].astype(np.float64)
        colsamp = cols if len(lab) <= 40000 else cols[np.random.RandomState(11).choice(len(lab), 40000, replace=False)]
        best = None
        for k in range(len(cen)):
            m = lid == k
            if not m.any(): continue
            mean = colsamp[m].mean(0); let = auto_bead(mean, float(cen[k][0]), True)
            if let in SKINS and cen[k][0] >= 78 and (best is None or m.sum() > best[0]): best = (m.sum(), mean)
        if best is None: return None, None
        ref = best[1]
    d = np.linalg.norm(img.astype(np.float32) - np.array(ref, np.float32), axis=2)
    S = fg & (d <= 26)
    S[int(S.shape[0] * 0.85):] = False
    k = max(3, int(0.012 * S.shape[1])) | 1
    S2 = cv2.morphologyEx(S.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((k, k), np.uint8))
    n, lab_, st, _ = cv2.connectedComponentsWithStats(S2, 8)
    if n < 2: return None, ref
    i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    return (lab_ == i) & S, ref


def face_axis(big):
    """eixo do ROSTO (x em pixels): o espelho que mais casa a mancha de pele do rosto com ela mesma (bochechas, queixo e os vãos dos olhos)"""
    S, ref = face_mask(big)
    if S is None: return None
    ys, xs = np.nonzero(S); x0, x1 = xs.min(), xs.max()
    Sf = S.astype(np.float32); best = None
    for a2 in range(int(2 * (x0 + 0.3 * (x1 - x0))), int(2 * (x0 + 0.7 * (x1 - x0)))):       # a2 = 2 * eixo
        a = a2 / 2.0
        Dm = int(min(a - x0, x1 - a)) + 1
        li = np.clip(np.round(a - 0.5 - np.arange(Dm)).astype(int), 0, S.shape[1] - 1); ri = np.clip(np.round(a + 0.5 + np.arange(Dm)).astype(int) - (0 if a2 % 2 else 0), 0, S.shape[1] - 1)
        l = Sf[:, li]; r = Sf[:, ri]
        inter = float(np.minimum(l, r).sum()); tot = float(Sf.sum()) / 2.0
        sc = inter / max(tot, 1.0)
        if best is None or sc > best[0]: best = (sc, a)
    return best[1], best[0]


def eye_fit(big, r0, r1, skin_ref=None, ax0=None, span=6.0):
    """mede os OLHOS na arte: r0..r1 = linhas (da grade com folga, com fração) da faixa dos olhos. Devolve dict(ax = eixo dos olhos em pixels, d_in, d_out = distância
    do eixo ao canto de dentro e de fora do olho, em contas, mode = 'center' | 'edge', band = imagem da faixa com o eixo e os cantos marcados)"""
    import mini_cdz_defs as DF
    raw, fg = geom(big)
    sp = dict(DEF); sp.update(DF.SPEC.get(big, {}))
    h, w = fg.shape
    ppb, gx0, gy0, nw, nh = grid_geom(w, h, sp['n'], sp['ax'], sp['mode'], sp['yshift'])
    y0 = int(round(gy0 + (r0 - 1) * ppb)); y1 = int(round(gy0 + (r1 - 1) * ppb))
    if skin_ref is None:
        S, skin_ref = face_mask(big)
    if skin_ref is None: return None
    band = raw[max(0, y0):y1].astype(np.float32)
    N = np.clip(np.linalg.norm(band - np.array(skin_ref, np.float32), axis=2) / 70.0, 0, 1)
    a0 = sp['ax'] if ax0 is None else ax0
    D = int(span * ppb)
    best = None
    for a2 in range(int(2 * (a0 - 1.3 * ppb)), int(2 * (a0 + 1.3 * ppb)) + 1):
        a = a2 / 2.0
        li = np.round(a - 0.5 - np.arange(D)).astype(int); ri = np.round(a + 0.5 + np.arange(D)).astype(int)
        ok = (li >= 0) & (ri < w)
        if ok.sum() < 0.7 * D: continue
        d = float(np.abs(N[:, li[ok]] - N[:, ri[ok]]).mean())
        if best is None or d < best[0]: best = (d, a)
    a = best[1]
    li = np.clip(np.round(a - 0.5 - np.arange(D)).astype(int), 0, w - 1); ri = np.clip(np.round(a + 0.5 + np.arange(D)).astype(int), 0, w - 1)
    P = (N[:, li] + N[:, ri]).mean(0) / 2.0
    P = np.convolve(P, np.ones(5) / 5.0, mode='same')
    # olho = maior trecho contínuo com P alto que começa a menos de 3,2 contas do eixo
    thr = 0.42
    runs = []; st = None
    for i, v in enumerate(P):
        if v > thr and st is None: st = i
        if (v <= thr or i == len(P) - 1) and st is not None:
            runs.append((st, i)); st = None
    cand = [(e - b, b, e) for b, e in runs if b / ppb < 3.4 and (e - b) / ppb > 1.2 and e / ppb > 2.0]
    if not cand: return dict(ax=a, d_in=None, d_out=None, mode=None, P=P, ppb=ppb, note=best[0])
    _, b, e = max(cand)
    d_in, d_out = b / ppb, e / ppb
    frac = d_in - math.floor(d_in)
    mode = 'center' if 0.25 <= frac < 0.75 else 'edge'
    return dict(ax=a, d_in=d_in, d_out=d_out, mode=mode, ppb=ppb, note=best[0], y0=y0, y1=y1)


# ------------------------------------------------------------------------------------------------------------------------------------------ folhas
def font(sz):
    try: return ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf', sz)
    except Exception: return ImageFont.load_default()


def draw(rows, scale, grid=False, rul=False, codes=False, crop=None):
    H, W = len(rows), len(rows[0]); r0, r1, c0, c1 = crop or (0, H, 0, W); r0 = max(0, r0); c0 = max(0, c0); r1 = min(H, r1); c1 = min(W, c1)
    R = 22 if rul else 0
    im = Image.new('RGB', ((c1 - c0) * scale + R, (r1 - r0) * scale + R), (255, 255, 255)); d = ImageDraw.Draw(im); f = font(max(8, min(11, scale // 2))); fc = font(max(8, scale // 2 - 2))
    for j in range(r0, r1):
        for i in range(c0, c1):
            ch = rows[j][i]; x = R + (i - c0) * scale; y = R + (j - r0) * scale
            col = ((226, 228, 232) if (i + j) % 2 == 0 else (238, 239, 242)) if ch == '.' else RGB[ch]
            d.rectangle((x, y, x + scale - 1, y + scale - 1), fill=col)
            if codes and ch != '.':
                lum = 0.3 * col[0] + 0.59 * col[1] + 0.11 * col[2]
                d.text((x + 2, y + scale // 2 - 6), C[ch], fill=(255, 255, 255) if lum < 130 else (0, 0, 0), font=fc)
    if grid:
        for i in range(c0, c1 + 1): d.line((R + (i - c0) * scale, R, R + (i - c0) * scale, im.height), fill=(150, 150, 160) if i % 5 == 0 else (205, 205, 212))
        for j in range(r0, r1 + 1): d.line((R, R + (j - r0) * scale, im.width, R + (j - r0) * scale), fill=(150, 150, 160) if j % 5 == 0 else (205, 205, 212))
    if rul:
        for i in range(c0, c1): d.text((R + (i - c0) * scale + 2, 5), str(i), fill=(0, 0, 0), font=f)
        for j in range(r0, r1): d.text((1, R + (j - r0) * scale + scale // 2 - 6), str(j), fill=(0, 0, 0), font=f)
    return im


def art_image(info, height=None, white=True):
    raw = info['raw'].copy()
    if white: raw[~info['fg']] = 255
    im = Image.fromarray(raw)
    if height: im = im.resize((max(1, int(im.width * height / im.height)), height), Image.LANCZOS)
    return im


def art_grid(info, r0, r1, c0, c1, px):
    """a arte recortada nas contas (r0..r1-1, c0..c1-1) da grade COM FOLGA, com a grade e a régua"""
    ppb, gx0, gy0 = info['ppb'], info['gx0'], info['gy0']; raw = info['raw']; H, W = raw.shape[:2]
    x0 = gx0 + (c0 - 1) * ppb; y0 = gy0 + (r0 - 1) * ppb; x1 = gx0 + (c1 - 1) * ppb; y1 = gy0 + (r1 - 1) * ppb
    tw, th = (c1 - c0) * px, (r1 - r0) * px
    out = Image.new('RGB', (tw, th), (255, 255, 255))
    xi0, yi0, xi1, yi1 = int(max(0, math.floor(x0))), int(max(0, math.floor(y0))), int(min(W, math.ceil(x1))), int(min(H, math.ceil(y1)))
    if xi1 > xi0 and yi1 > yi0:
        s = px / ppb
        im = Image.fromarray(raw[yi0:yi1, xi0:xi1]).resize((max(1, int(round((xi1 - xi0) * s))), max(1, int(round((yi1 - yi0) * s)))), Image.LANCZOS)
        out.paste(im, (int(round((xi0 - x0) * s)), int(round((yi0 - y0) * s))))
    R = 22
    full = Image.new('RGB', (tw + R, th + R), (255, 255, 255)); full.paste(out, (R, R)); d = ImageDraw.Draw(full); f = font(10)
    for i in range(c0, c1 + 1):
        x = R + (i - c0) * px; d.line((x, R, x, full.height), fill=(220, 0, 220) if i % 5 == 0 else (160, 110, 160))
        if i < c1: d.text((x + 2, 5), str(i), fill=(0, 0, 0), font=f)
    for j in range(r0, r1 + 1):
        y = R + (j - r0) * px; d.line((R, y, full.width, y), fill=(220, 0, 220) if j % 5 == 0 else (160, 110, 160))
        if j < r1: d.text((1, y + px // 2 - 6), str(j), fill=(0, 0, 0), font=f)
    return full


def panel(title, im, pad=6):
    out = Image.new('RGB', (max(im.width, 8 * len(title)) + 2 * pad, im.height + 22 + pad), (255, 255, 255)); ImageDraw.Draw(out).text((pad, 3), title, fill=(0, 0, 0), font=font(13)); out.paste(im, (pad, 22))
    return out


def sheet(pans, cols, path):
    rws = [pans[i:i + cols] for i in range(0, len(pans), cols)]
    Wt = max(sum(p.width for p in r) for r in rws); Ht = sum(max(p.height for p in r) for r in rws)
    out = Image.new('RGB', (Wt, Ht), (255, 255, 255)); y = 0
    for r in rws:
        x = 0
        for p in r: out.paste(p, (x, y)); x += p.width
        y += max(p.height for p in r)
    out.save(path); return path, out.size


def catalog_minis():
    """os minis de Cavaleiros do catálogo, na ordem: [(nome grande, t do mini)]"""
    d = tplfile.parse(PATH)
    return [(t['name'][:-len(' (mini)')], t) for t in d['items'] if t.get('cat') == 'cavaleiros-do-zodiaco' and t['id'].startswith('mini30-') and t['name'].endswith(' (mini)')]


def before_rows():
    """nome do mini -> linhas de ANTES dos olhos de 2026-11-11 (a cópia pre-mini-olhos.js), para comparar"""
    p = os.path.join(HERE, 'backups', 'pre-mini-olhos.js')
    return {t['name']: t['rows'] for t in tplfile.parse(p)['items'] if t['id'].startswith('mini30-')} if os.path.exists(p) else {}


def cmd_render(qs, tag=''):
    os.makedirs(OUT, exist_ok=True)
    pre = before_rows(); pans = []
    for big, t in catalog_minis():
        if qs and not any(q.lower() in big.lower() for q in qs): continue
        rows, info = render(big)
        old = pre.get(t['name'], t['rows'])
        a = art_image(info, 270)
        po = draw(old, 9); pn = draw(rows, 9)
        im = Image.new('RGB', (a.width + po.width + pn.width + 24, 272), (255, 255, 255)); im.paste(a, (0, 0)); im.paste(po, (a.width + 12, 0)); im.paste(pn, (a.width + po.width + 24, 0))
        ncol = len({c for r in rows for c in r if c != '.'})
        pans.append(panel(f'{big[:52]}  antes {len(old[0])}x{len(old)} | novo {len(rows[0])}x{len(rows)} ({ncol} cores)', im))
        print(f'{big}: {len(rows[0])}x{len(rows)}, {ncol} cores, soltas {loose.loose_count(rows)}')
    for s in range(0, len(pans), 8):
        print(sheet(pans[s:s + 8], 2, os.path.join(OUT, 'cdz_new%s_%d.png' % (tag, s // 8 + 1))))


def cmd_face(q, reg=None, px=30, which='pad'):
    big, t = next((b, t) for b, t in catalog_minis() if q.lower() == b.lower()) if any(q.lower() == b.lower() for b, t in catalog_minis()) else next((b, t) for b, t in catalog_minis() if q.lower() in b.lower())
    rows, info = render(big)
    P = info[which]; H, W = len(P), len(P[0])
    r0, r1, c0, c1 = reg or (0, H, 0, W); r1 = min(r1, H); c1 = min(c1, W)
    a = art_grid(info, r0, r1, c0, c1, px); m = draw(P, px, grid=True, rul=True, codes=True, crop=(r0, r1, c0, c1))
    p = os.path.join(OUT, 'cdz_face_%s.png' % slug(big)[:40])
    if info['axcol'] is not None: print('   eixo na coluna %.2f -> a2 = %d' % (info['axcol'], round(2 * info['axcol'] - 1)), info.get('eyeinfo', ''))
    print(big, 'grade com folga', W, 'x', H, 'off', info['off'], 'ppb %.2f' % info['ppb'], sheet([panel('ARTE na grade (coordenadas da grade com folga)', a), panel('molde (' + which + ')', m)], 2, p))
    tot = sum(c[1] for c in info['clusters'])
    print('   ' + '  '.join('%s %.0f%%>%s' % (','.join(map(str, c[0])), 100.0 * c[1] / tot, c[2]) for c in sorted(info['clusters'], key=lambda c: -c[1])))


def cmd_sheet(per=8, cols=2, scale=9):
    new = json.load(open(NEW, encoding='utf-8'))
    applied = json.load(open(APPLIED, encoding='utf-8')) if os.path.exists(APPLIED) else {}
    pans = []
    for big, t in catalog_minis():
        n = t['name']
        if n not in new: continue
        old = applied[n]['old'] if n in applied else t['rows']
        raw, fg = geom(big); a = art_image(dict(raw=raw, fg=fg), 30 * scale)
        po = draw(old, scale); pn = draw(new[n], scale)
        im = Image.new('RGB', (a.width + po.width + pn.width + 28, 30 * scale + 2), (255, 255, 255)); im.paste(a, (0, 0)); im.paste(po, (a.width + 14, 0)); im.paste(pn, (a.width + po.width + 28, 0))
        pans.append(panel('%s   arte | antes %dx%d | agora %dx%d' % (big[:50], len(old[0]), len(old), len(new[n][0]), len(new[n])), im))
    for k in range(0, len(pans), per):
        print(sheet(pans[k:k + per], cols, os.path.join(OUT, 'mini_cdz_antes_depois_%d.png' % (k // per + 1))))


def _pick(qs):
    return [(b, t) for b, t in catalog_minis() if not qs or any(q.lower() in b.lower() for q in qs)]


def cmd_headcmp(qs, px=16, r0=8, r1=24, codes=False, per=5, tag=''):
    """a conferência principal: por molde, a cabeça em 3 painéis na MESMA grade (com folga): ARTE | conversão automática (antes dos olhos e retoques) | final"""
    pans = []
    for big, t in _pick(qs):
        rows, info = render(big)
        P = info['pad']; W = len(P[0]); H = len(P); c0, c1 = 1, min(W - 1, 29)
        parts = [art_grid(info, r0, min(r1, H), c0, c1, px), draw(info['auto'], px, grid=True, rul=True, crop=(r0, min(r1, H), c0, c1)),
                 draw(P, px, grid=True, rul=True, codes=codes, crop=(r0, min(r1, H), c0, c1))]
        im = Image.new('RGB', (sum(q.width for q in parts) + 8 * (len(parts) - 1), max(q.height for q in parts)), (255, 255, 255)); x = 0
        for q in parts: im.paste(q, (x, 0)); x += q.width + 8
        e = info.get('eyeinfo')
        pans.append(panel('%s %s   [arte | automático | final]' % (big[:50], ('a2=%d cl=%d l=%d' % (e['a2'], e['cl'], e['row'])) if e else ''), im))
    for k in range(0, len(pans), per):
        print(sheet(pans[k:k + per], 1, os.path.join(OUT, 'cdz_headcmp%s_%d.png' % (tag, k // per + 1))))


def cmd_iris(qs):
    """cor da ÍRIS na arte (grupos de cor dos pixels coloridos sob a pálpebra dos dois olhos) e as contas do kit mais parecidas (ΔE2000): é de onde sai o 'iris' do EYE"""
    import mini_cdz_defs as DF
    import palette_tone as T
    pal = [(p_['code'], np.array(T.rgb2lab(np.array(RGB[p_['letter']], float)))) for p_ in ALL if not p_.get('alias') and p_['code'] != 'H1']
    PL = np.array([l for c, l in pal])
    def near(rgb, n=4):
        d = r5._de2000(np.array(T.rgb2lab(np.array(rgb, float))), PL); o = np.argsort(d)[:n]
        return ' '.join('%s(%.0f)' % (pal[i][0], d[i]) for i in o)
    for big, t in _pick(qs):
        if big not in DF.EYE: continue
        rows, info = render(big); e = info.get('eyeinfo')
        if not e: continue
        st = DF.EYE[big]; wd = len(EYES[st['style']][0]); ppb, gx0, gy0 = info['ppb'], info['gx0'], info['gy0']; raw = info['raw']; px = []
        for side in (0, 1):
            c0 = e['cl'] if side == 0 else e['a2'] - (e['cl'] + wd - 1)
            x0 = int(gx0 + (c0 - 1 + 0.6) * ppb); x1 = int(gx0 + (c0 - 1 + wd - 0.6) * ppb); y0 = int(gy0 + (e['row'] - 1 + 0.9) * ppb); y1 = int(gy0 + (e['row'] - 1 + 3.2) * ppb)
            px.append(raw[max(0, y0):y1, max(0, x0):x1].reshape(-1, 3))
        px = np.concatenate(px).astype(np.float32); lab = illus._lab(px); Lc = lab[:, 0]; Cc = np.hypot(lab[:, 1], lab[:, 2])
        keep = ~((Lc > 84) & (Cc < 14)) & (Lc > 20)                      # fora o branco do olho e o traço preto
        sk = DF.SPEC.get(big, {}).get('skin_rgb')
        keep &= (np.linalg.norm(px - np.array(sk, np.float32), axis=1) > 40) if sk is not None else ~((Lc > 80) & (lab[:, 1] > 2) & (lab[:, 2] > 5) & (Cc < 30))
        q = px[keep]
        if len(q) < 30: print('%-62s poucos pixels' % big[:62]); continue
        ql = illus._lab(q).astype(np.float64); cen = kmeans(ql, 3); lid = nearest(ql, cen); out = []
        for k in np.argsort(-np.bincount(lid, minlength=3)):
            m = lid == k
            if m.sum() >= 0.12 * len(q):
                rgb = tuple(int(v) for v in q[m].mean(0)); out.append('%s %2.0f%% -> %s' % (rgb, 100.0 * m.sum() / len(q), near(rgb)))
        print('%-62s agora %-4s | ' % (big[:62], st['iris']) + '  ||  '.join(out))


def cmd_check(qs, lim=3):
    """por molde: tamanho, nº de cores e de contas, cores RARAS (<= lim contas no molde inteiro: ruído ou detalhe?) com a posição na grade com folga, e pares de
    cores quase iguais (ΔE2000 < 7) que sobraram"""
    rare_tot = 0
    for big, t in _pick(qs):
        rows, info = render(big); P = info['pad']; H, W = len(P), len(P[0]); cnt = {}
        for r in P:
            for ch in r:
                if ch != '.': cnt[ch] = cnt.get(ch, 0) + 1
        ls = sorted(cnt, key=lambda l: -cnt[l])
        print('%-58s %dx%d  %2d cores  %4d contas | %s' % (big[:58], len(rows[0]), len(rows), len(ls), sum(cnt.values()), ' '.join('%s:%d' % (C[l], cnt[l]) for l in ls)))
        prs = [(a, b) for i, a in enumerate(ls) for b in ls[i + 1:] if de00(a, b) < 7]
        if prs: print('      quase iguais: ' + '  '.join('%s~%s (%.1f)' % (C[a], C[b], de00(a, b)) for a, b in prs))
        for l in [l for l in ls if cnt[l] <= lim]:
            pos = [(y, x) for y in range(H) for x in range(W) if P[y][x] == l]; nbs = {}
            for y, x in pos:
                for v in (y - 1, y, y + 1):
                    for u in (x - 1, x, x + 1):
                        if (v, u) != (y, x) and 0 <= v < H and 0 <= u < W and P[v][u] not in ('.', l): nbs[C[P[v][u]]] = nbs.get(C[P[v][u]], 0) + 1
            print('      rara: %s x%d em %s [vizinhas: %s]' % (C[l], cnt[l], pos, ' '.join('%s:%d' % kv for kv in sorted(nbs.items(), key=lambda kv: -kv[1])[:4]))); rare_tot += 1
    print('cores raras:', rare_tot)


def cmd_dump(q, r0=0, r1=99, c0=0, c1=99):
    """a grade COM FOLGA em códigos (para escrever um retoque à mão)"""
    big = next((b for b, t in catalog_minis() if b.lower() == q.lower()), None) or next(b for b, t in catalog_minis() if q.lower() in b.lower())
    rows, info = render(big); P = info['pad']; H, W = len(P), len(P[0]); r1 = min(r1, H); c1 = min(c1, W)
    print(big, 'grade', W, 'x', H, 'final', len(rows[0]), 'x', len(rows), 'olhos', info.get('eyeinfo'), 'eixo na coluna', info.get('axcol'))
    print('     ' + ''.join('%-4d' % c for c in range(c0, c1)))
    for r in range(r0, r1): print('%3d  ' % r + ''.join('%-4s' % ('.' if P[r][c] == '.' else C[P[r][c]]) for c in range(c0, c1)))


def cmd_build():
    new = {}; base = {}
    for big, t in catalog_minis():
        rows, info = render(big)
        if len(rows) > 30 or len(rows[0]) > 30: raise SystemExit(f'{big}: {len(rows[0])}x{len(rows)} passa de 30')
        if loose.loose_count(rows): raise SystemExit(f'{big}: conta solta')
        new[t['name']] = rows; base[t['name']] = sha(t['rows'])
        print(f'- {t["name"]}: {len(t["rows"][0])}x{len(t["rows"])} -> {len(rows[0])}x{len(rows)}')
    json.dump(new, open(NEW, 'w', encoding='utf-8'), ensure_ascii=False); json.dump(base, open(BASE, 'w', encoding='utf-8'), ensure_ascii=False)
    print(len(new), 'minis em', NEW)


def cmd_apply(revert=False, dry=False, qs=()):
    new = json.load(open(NEW, encoding='utf-8')); base = json.load(open(BASE, encoding='utf-8'))
    applied = json.load(open(APPLIED, encoding='utf-8')) if os.path.exists(APPLIED) else {}
    d = tplfile.parse(PATH); by = {t['name']: t for t in d['items']}
    po = os.path.join(D, 'mini_olhos_applied.json')
    olhos = json.load(open(po, encoding='utf-8')) if os.path.exists(po) else {}
    todo = []
    if revert:
        for n, v in applied.items():
            if qs and not any(q.lower() in n.lower() for q in qs): continue
            old = v['old']
            if '--orig' in sys.argv and n in olhos: old = olhos[n]['old']          # antes dos olhos de 2026-11-11 (tools/mini_olhos.py), que ele também reprovou
            if n in by and sha(by[n]['rows']) == sha(v['new']): todo.append((n, v['new'], old))
            else: print('fica (mudou depois ou saiu):', n)
    else:
        for n, rows in new.items():
            if n not in by: print('NÃO ESTÁ NO CATÁLOGO:', n); continue
            t = by[n]
            if not (t['id'].startswith('mini30-') and t.get('cat') == 'cavaleiros-do-zodiaco'): print('PULEI (não é mini de Cavaleiros):', n); continue
            if rows == t['rows']: continue                                      # já está gravado
            if sha(t['rows']) != base.get(n): print('PULEI (o molde mudou depois do build):', n); continue
            todo.append((n, t['rows'], rows))
    print(('reverter' if revert else 'gravar'), len(todo), 'minis')
    if dry or not todo: return
    if '--autorizado' not in sys.argv: raise SystemExit('falta --autorizado')
    if os.environ.get('BEADS_ALTERAR_EXISTENTES') != '1': raise SystemExit('falta BEADS_ALTERAR_EXISTENTES=1')
    bk = os.path.join(HERE, 'backups' if not TEST[0] else os.path.dirname(PATH), 'pre-mini-cdz.js' if not revert else 'pre-mini-cdz-revert.js')
    if TEST[0]: bk = os.path.join(os.path.dirname(PATH), 'teste-' + os.path.basename(bk))
    if os.path.exists(bk):
        root, ext = os.path.splitext(bk); bk = root + datetime.datetime.now().strftime('-%Y%m%d-%H%M%S') + ext
    shutil.copy(PATH, bk); print('cópia inteira em', bk)
    for k in range(0, len(todo), tplfile.MAX_POR_VEZ):
        lote = {n: (o, nr) for n, o, nr in todo[k:k + tplfile.MAX_POR_VEZ]}
        d = tplfile.parse(PATH); allow = set()
        for t in d['items']:
            if t['name'] in lote and t['rows'] == lote[t['name']][0]:
                t['rows'] = lote[t['name']][1]; allow.add(t['id'])
        tplfile.write(PATH, d['legend'], d['cfg'], d['items'], d.get('removed'), do_backup=False, allow=allow)
        print('lote gravado:', len(allow))
    for n, o, nr in todo:
        if revert: applied.pop(n, None)
        else: applied[n] = {'old': applied.get(n, {}).get('old', o), 'new': nr}
    if TEST[0]: print('TESTE numa cópia: registro e remessas.js não tocados'); return
    json.dump(applied, open(APPLIED, 'w', encoding='utf-8'), ensure_ascii=False)
    try:
        import make_remessas; make_remessas.write()
    except Exception as e:
        print('remessas.js não atualizado:', e)


if __name__ == '__main__':
    a = sys.argv[1:]; pos = [x for x in a[1:] if not x.startswith('--')]
    cmd = a[0] if a else 'render'
    _tp = next((x.split('=', 1)[1] for x in a if x.startswith('--templates=')), None)
    if _tp: PATH = os.path.abspath(_tp); TEST[0] = True
    if cmd == 'geom':
        pans = []
        for big, t in catalog_minis():
            if pos and not any(q.lower() in big.lower() for q in pos): continue
            raw, fg = geom(big, force='--force' in a)
            m = raw.copy(); m[~fg] = (255, 0, 255)
            im = Image.fromarray(m); im = im.resize((max(1, int(im.width * 200 / im.height)), 200), Image.LANCZOS)
            pans.append(panel(big[:30] + ' %dx%d' % (raw.shape[1], raw.shape[0]), im)); print(big, raw.shape)
        print(sheet(pans, 7, os.path.join(OUT, 'cdz_geom.png')))
    elif cmd == 'axis':                         # magenta = eixo da cabeça (find_axis); verde = eixo do rosto (face_axis, pela pele); azul tracejado = o que está no SPEC
        pans = []
        import mini_cdz_defs as DF
        for big, t in catalog_minis():
            if pos and not any(q.lower() in big.lower() for q in pos): continue
            ax, sc = find_axis(big); fa = face_axis(big)
            raw, fg = geom(big); im = raw.copy(); im[~fg] = 255
            S, ref = face_mask(big)
            if S is not None: im[S] = (0.55 * im[S] + 0.45 * np.array((0, 200, 0))).astype(np.uint8)
            sp = DF.SPEC.get(big, {})
            x = int(round(ax)); im[:, max(0, x - 1):x + 1] = (255, 0, 255)
            if fa: x3 = int(round(fa[0])); im[:, max(0, x3 - 1):x3 + 1] = (0, 90, 0)
            if sp.get('ax') is not None:
                x2 = int(round(sp['ax'])); im[::3, max(0, x2 - 1):x2 + 1] = (0, 100, 255)
            ys, xs = (np.nonzero(S) if S is not None else (np.array([0, raw.shape[0] // 2]), np.array([0, raw.shape[1] - 1])))
            y0 = max(0, ys.min() - 40); y1 = min(raw.shape[0], ys.max() + 40); x0 = max(0, xs.min() - 60); x1 = min(raw.shape[1], xs.max() + 60)
            im = Image.fromarray(im[y0:y1, x0:x1]); im = im.resize((max(1, int(im.width * 170 / im.height)), 170), Image.LANCZOS)
            ppb = max(raw.shape[:2]) / 28.0
            pans.append(panel('%s' % big[:30], im))
            print("    '%s': cabeça %.0f, rosto %s (nota %s), diferença %s contas" % (big, ax, '%.1f' % fa[0] if fa else '-', '%.2f' % fa[1] if fa else '-', '%.2f' % ((fa[0] - ax) / ppb) if fa else '-'))
        print(sheet(pans, 6, os.path.join(OUT, 'cdz_axis.png')))
    elif cmd == 'render':
        tag = next((x.split('=', 1)[1] for x in a if x.startswith('--tag=')), '')
        cmd_render(pos, tag)
    elif cmd == 'face':
        nums = [int(x) for x in pos[1:]]
        cmd_face(pos[0], tuple(nums[:4]) if len(nums) >= 4 else None, nums[4] if len(nums) >= 5 else 30, 'auto' if '--auto' in a else 'pad')
    elif cmd == 'eyefit':                      # mede os olhos dos moldes com EYEROWS e desenha a faixa com o eixo (verde) e os cantos (vermelho)
        import mini_cdz_defs as DF
        pans = []
        for big, t in catalog_minis():
            if big not in DF.EYEROWS or (pos and not any(q.lower() in big.lower() for q in pos)): continue
            r0, r1 = DF.EYEROWS[big]
            f = eye_fit(big, r0, r1, DF.SPEC.get(big, {}).get('skin_rgb'))
            if f is None: print('!! sem pele:', big); continue
            raw, fg = geom(big); ppb = f['ppb']
            y0 = max(0, int(f.get('y0', 0) - 0.6 * ppb)); y1 = min(raw.shape[0], int(f.get('y1', raw.shape[0]) + 0.6 * ppb))
            x0 = int(max(0, f['ax'] - 6.5 * ppb)); x1 = int(min(raw.shape[1], f['ax'] + 6.5 * ppb))
            im = raw[y0:y1, x0:x1].copy(); ax_ = int(round(f['ax'])) - x0
            im[:, max(0, ax_ - 1):ax_ + 1] = (0, 170, 0)
            pim = Image.fromarray(im); sc_ = 2.2 * 18 / ppb; pim = pim.resize((int(pim.width * sc_), int(pim.height * sc_)), Image.LANCZOS)
            dr = ImageDraw.Draw(pim)
            for k2 in range(-12, 13):              # régua: linha a cada MEIA conta a partir do eixo (inteiras azuis com o número, meias cinza)
                xx = (ax_ + k2 * ppb / 2.0) * sc_
                if not (0 <= xx < pim.width) or k2 == 0: continue
                if k2 % 2 == 0:
                    dr.line((xx, 0, xx, pim.height), fill=(0, 60, 255), width=1); dr.text((xx + 2, 1), str(abs(k2) // 2), fill=(0, 0, 160), font=font(11))
                else:
                    for yy in range(0, pim.height, 6): dr.line((xx, yy, xx, yy + 2), fill=(120, 120, 120), width=1)
            lab = '%s' % big[:44]
            pans.append(panel(lab, pim))
            cur = DF.SPEC.get(big, {})
            print("    %-64s ax %.1f (era %s)  d_in %s  d_out %s  -> %s   nota %.3f" % (repr(big) + ':', f['ax'], cur.get('ax'), '%.2f' % f['d_in'] if f['d_in'] is not None else '-', '%.2f' % f['d_out'] if f['d_out'] is not None else '-', f['mode'], f['note']))
        print(sheet(pans, 3, os.path.join(OUT, 'cdz_eyefit.png')))
    elif cmd == 'heads':                       # arte na grade, só a cabeça, vários por folha (para ler as linhas dos olhos)
        pans = []
        for big, t in catalog_minis():
            if pos and not any(q.lower() in big.lower() for q in pos): continue
            rows, info = render(big)
            pans.append(panel(big[:40], art_grid(info, 8, 24, 2, min(len(info['pad'][0]), 29), 15)))
        for k in range(0, len(pans), 8): print(sheet(pans[k:k + 8], 4, os.path.join(OUT, 'cdz_heads_%d.png' % (k // 8 + 1))))
    elif cmd == 'fit':                         # maior n que cabe em 30x30, por molde (para pôr em mini_cdz_defs.N)
        for big, t in catalog_minis():
            if pos and not any(q.lower() in big.lower() for q in pos): continue
            f = fit_n(big)
            print("    %r: %d,   # %dx%d" % (big, f[0], f[1], f[2]))
    elif cmd == 'eyey':                        # converte a linha dos olhos (row, na grade de agora) em pixel da arte (y), para o molde poder mudar de n
        import mini_cdz_defs as DF
        for big, t in catalog_minis():
            e = DF.SPEC.get(big, {}).get('eye')
            if not e or 'row' not in e: continue
            rows, info = render(big)
            print("    %r: %.1f," % (big, info['gy0'] + (e['row'] - 1 + 0.5) * info['ppb']))
    elif cmd == 'faces':                       # folha de leitura da cabeça de todos (ou dos que casam): linhas 0..rmax
        rmax = int(next((x.split('=', 1)[1] for x in a if x.startswith('--rows=')), 23)); px = int(next((x.split('=', 1)[1] for x in a if x.startswith('--px=')), 24))
        for big, t in catalog_minis():
            if pos and not any(q.lower() in big.lower() for q in pos): continue
            cmd_face(big, (0, rmax, 0, 30), px, 'auto' if '--auto' in a else 'pad')
    elif cmd == 'sheet': cmd_sheet()
    elif cmd == 'headcmp':
        opt = lambda k, d: next((x.split('=', 1)[1] for x in a if x.startswith('--' + k + '=')), d)
        rr = [int(v) for v in opt('rows', '8,24').split(',')]
        cmd_headcmp(pos, int(opt('px', 16)), rr[0], rr[1], '--codes' in a, int(opt('per', 5)), opt('tag', ''))
    elif cmd == 'iris': cmd_iris(pos)
    elif cmd == 'check': cmd_check(pos)
    elif cmd == 'dump':
        nums = [int(x) for x in pos[1:]]
        cmd_dump(pos[0], *(nums[:4] if len(nums) >= 4 else nums[:2]))
    elif cmd == 'build': cmd_build()
    elif cmd == 'apply': cmd_apply(dry='--dry' in a)
    elif cmd == 'revert': cmd_apply(revert=True, dry='--dry' in a, qs=pos)
