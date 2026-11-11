"""[REMOVIDO em 2026-11-10: o dono mandou apagar a aba e as cópias "(sem preto)" ("não gostei deles"); este módulo ficou só como histórico, NÃO o use para gerar moldes.]
VERSÕES SEM PRETO dos moldes pequenos (pedido do dono, 2026-11-10: "também não estou com contas pretas, consegue criar uma aba com os moldes pequenos e versões que não usem preto?").

Cada conta preta (H7, H6 e, por causa do nome "Preto avermelhado" na lista do app, também a G8) vira um TOM ESCURO da vizinhança, como no "contorno seletivo" da pixel art:
  * a cor de cada conta preta é escolhida entre as cores escuras do kit que NÃO são pretas (D15 azul-marinho, B15 verde escuro, F11 vermelho escuro, F7 vinho, H5 cinza escuro…);
  * o alvo é a cor média das contas vizinhas (que não são pretas), escurecida: contorno de laranja vira marrom-avermelhado, de azul vira azul escuro, de pele vira marrom,
    de branco ou cinza vira cinza escuro; massa preta (cabelo, roupa) usa a vizinhança mais larga e um alvo mais escuro;
  * duas contas pretas vizinhas ganham a mesma cor quando o contexto é parecido (um filtro de maioria tira o "pisca-pisca" de cores no contorno);
  * a cor nova nunca é a de uma conta vizinha que não era preta (o contorno não se funde com a sombra do lado).
As cores que o molde já tem (inclusive azul-marinho, marrom, cinza) ficam como estão. O desenho (forma) não muda: só a cor das contas que eram pretas.

  from sempreto import noblack_rows;  novo, info = noblack_rows(linhas)      # info = {'n_pretas', 'cores': {codigo: contas}}
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import palette as P
from layoutsim import RGB
import shrink

BLACK_CODES = ('H7', 'H6', 'G8')            # as contas "pretas" do kit (G8 se chama "Preto avermelhado" na lista de cores do app)
LET = ['.'] + sorted(RGB)
IDX = {c: i for i, c in enumerate(LET)}
NL = len(LET)
LABA = np.zeros((NL, 3))
for _c in RGB: LABA[IDX[_c]] = shrink.LAB[_c]
CODE_OF = {l: c for c, l in P.LETTER.items()}
BLACK_IDX = [IDX[P.LETTER[c]] for c in BLACK_CODES]


def set_black(codes):
    """troca as cores tratadas como pretas (as de substituição saem da lista de candidatas se estiverem nela)"""
    global BLACK_CODES, BLACK_IDX, CAND, MASS_ORDER
    BLACK_CODES = tuple(codes); BLACK_IDX = [IDX[P.LETTER[c]] for c in BLACK_CODES]
    CAND = [i for i in CAND if i not in BLACK_IDX]; MASS_ORDER = [i for i in MASS_ORDER if i not in BLACK_IDX]
# cores escuras do kit que servem de contorno no lugar do preto (escolhidas olhando as folhas): azul-marinho, verde escuro, vermelho escuro (marrom-avermelhado), vinho, cinza escuro e verde-oliva
SUBST_CODES = ('D15', 'B15', 'F11', 'F7', 'H5', 'B11')
CAND = [IDX[P.LETTER[c]] for c in SUBST_CODES]
MASS_ORDER = [IDX[P.LETTER[c]] for c in ('D15', 'H5', 'F11', 'B15', 'F7')]      # massa preta (cabelo, roupa, capa): azul-marinho ("preto azulado")


def to_arr(rows):
    W = max(len(r) for r in rows)
    return np.array([[IDX[c] for c in r.ljust(W, '.')] for r in rows], np.int16)


def to_rows(A):
    return [''.join(LET[v] for v in r) for r in A]


def has_black(rows):
    bl = {LET[i] for i in BLACK_IDX}
    return any(c in bl for r in rows for c in r)


def _blur_sums(vals, mask, sigma):
    """soma gaussiana (vizinhança de raio ~3 sigma) de vals*mask e de mask; vals: HxWx3, mask: HxW"""
    H, W = mask.shape; r = max(1, int(math.ceil(3 * sigma)))
    ys = np.arange(-r, r + 1); k = np.exp(-(ys ** 2) / (2 * sigma ** 2)); k /= k.sum()
    def conv(a):
        P1 = np.pad(a, ((r, r), (0, 0)), mode='constant'); out = np.zeros_like(a)
        for i, w in enumerate(k): out += w * P1[i:i + H]
        P2 = np.pad(out, ((0, 0), (r, r)), mode='constant'); out2 = np.zeros_like(a)
        for i, w in enumerate(k): out2 += w * P2[:, i:i + W]
        return out2
    m = mask.astype(float)
    return np.stack([conv(vals[:, :, c] * m) for c in range(3)], -1), conv(m)


def context(A, isb, sigmas=(0.9, 1.8, 3.5, 7.0)):
    """cor média (Lab) das contas vizinhas que não são pretas nem vazias, por conta preta; alarga a vizinhança onde não há ninguém (miolo de massa preta)"""
    H, W = A.shape
    lab = LABA[A]
    ok = (~isb) & (A != 0)
    ctx = np.zeros((H, W, 3)); wsum = np.zeros((H, W)); got = np.zeros((H, W), bool)
    for s in sigmas:
        sm, den = _blur_sums(lab, ok, s)
        take = (~got) & (den > 0.06)
        ctx[take] = sm[take] / den[take][:, None]; wsum[take] = den[take]; got |= take
    return ctx, got


kappa = 0.85


def shade_target(ctx, lt, kappa):
    """alvo (Lab) de um tom escuro da cor de contexto: mesma família de cor, bem mais escura; amarelo e verde-oliva escurecem para MARROM (um amarelo escuro de verdade é marrom, não oliva)"""
    L, a, b = ctx
    C = math.hypot(a, b)
    if C < 8.0: return np.array([lt, 0.0, 0.0])
    h = math.degrees(math.atan2(b, a)) % 360.0
    if 55.0 <= h <= 130.0: h = 40.0; C *= 0.8
    return np.array([lt, kappa * C * math.cos(math.radians(h)), kappa * C * math.sin(math.radians(h))])


def _hue_shares(A, isb):
    """fração das contas coloridas (não pretas) que são de cor QUENTE (vermelho, laranja, amarelo vivo) e de cor FRIA (verde-azulado, azul, roxo); pastel e cinza não contam"""
    lab = LABA[A]; ok = (~isb) & (A != 0)
    C = np.hypot(lab[:, :, 1], lab[:, :, 2]); h = np.degrees(np.arctan2(lab[:, :, 2], lab[:, :, 1])) % 360.0
    sat = ok & (C > 30)
    warm = sat & ((h <= 110) | (h >= 330)); cool = sat & (h >= 150) & (h <= 300)
    n = max(1, int((A != 0).sum()))                                     # sobre TODAS as contas (as pretas também): um Batman quase todo preto com cinto amarelo não é "quente"
    return warm.sum() / n, cool.sum() / n


def noblack_rows(rows, wl=1.6, kappa=0.85, l_target=26.0, contrast_pen=0.8, merge_w=6.0):
    """cada conta preta vira a cor de CONTORNO O (contornos finos, olhos, detalhes: a escura que melhor combina com a vizinhança, sem se fundir com a vizinha) e, nas massas pretas grossas
    (cabelo, roupa, capa: regiões de 3 contas de largura ou mais), a cor de MASSA M (azul-marinho, ou a mesma O se o molde é de cores quentes). No máximo 2 cores novas por molde."""
    import cv2
    A = to_arr(rows); H, W = A.shape
    isb = np.isin(A, BLACK_IDX)
    info = {'n_pretas': int(isb.sum()), 'cores': {}, 'O': None, 'M': None}
    if not isb.any(): return list(rows), info
    ctx, got = context(A, isb)
    mass = isb & cv2.morphologyEx(isb.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(bool)
    thin = isb & ~mass
    P1 = np.pad(A, 1, constant_values=0)
    nb4 = [P1[0:H, 1:W + 1], P1[2:H + 2, 1:W + 1], P1[1:H + 1, 0:W], P1[1:H + 1, 2:W + 2]]
    cand = np.array(CAND); LC = LABA[cand]

    def adjacency(mask):
        """quantas vezes cada cor candidata aparece ao lado (4) das contas da máscara: a cor nova não deve se fundir com elas"""
        cnt = np.zeros(len(cand))
        ys, xs = np.nonzero(mask)
        for y, x in zip(ys, xs):
            for nb in nb4:
                v = int(nb[y, x])
                if v in cand: cnt[list(cand).index(v)] += 1
        return cnt

    # contorno O: a candidata de menor custo somado sobre as contas finas
    ys, xs = np.nonzero(thin if thin.any() else isb)
    total = np.zeros(len(cand))
    for y, x in zip(ys, xs):
        tgt = shade_target(ctx[y, x], l_target, kappa) if got[y, x] else np.array([l_target, 0.0, 0.0])
        d = np.sqrt((wl * (LC[:, 0] - tgt[0])) ** 2 + (LC[:, 1] - tgt[1]) ** 2 + (LC[:, 2] - tgt[2]) ** 2)
        if got[y, x]: d = d + contrast_pen * np.maximum(0.0, LC[:, 0] - (ctx[y, x][0] - 12.0))
        total += d
    total += merge_w * adjacency(thin if thin.any() else isb)
    O = int(np.argmin(total))
    # massa M: quente -> a mesma do contorno; senão azul-marinho (preto azulado), cinza ou marrom se a primeira esbarra numa vizinha da mesma cor
    M = O
    if mass.any():
        warm, cool = _hue_shares(A, isb)
        if not (warm >= 0.15 and warm >= 2.0 * cool): M = list(cand).index(MASS_ORDER[0])
    B = A.copy()
    B[thin] = cand[O]; B[mass] = cand[M]
    for v in B[isb]:
        k = CODE_OF[LET[v]]; info['cores'][k] = info['cores'].get(k, 0) + 1
    info['O'] = CODE_OF[LET[cand[O]]]; info['M'] = CODE_OF[LET[cand[M]]]
    return to_rows(B), info
