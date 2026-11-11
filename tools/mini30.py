"""MOLDES PEQUENOS (~30 contas de lado) E VERSÕES SEM PRETO: as abas "Pequenos" e "Sem preto" da galeria (pedidos do dono em 2026-11-09 e 2026-11-10: "não estou mais gostando de hama beads grandes…
prefiro moldes de 30x30, como o Kurama (Raposa de Nove Caudas) ou todas as Winx… converta os que existem para essas dimensões mais ou menos, numa aba nova, sem mexer nos que já estão" e
"também não estou com contas pretas, consegue criar uma aba com os moldes pequenos e versões que não usem preto?"; CLAUDE.md §7.62).

[2026-11-10, pedido dele no chat: "pode remover por completo a aba de moldes que foram feitos sem preto, não gostei deles": as versões "(sem preto)" e a aba FORAM REMOVIDAS (`revert --so sempreto --nomes`); o `gen`
 só as gera com --sempreto e NÃO se deve usar. Ficam só os minis. Os trechos abaixo sobre "sempreto" são histórico.]
Os originais NÃO mudam (LEI DO CATÁLOGO): tudo aqui são moldes NOVOS, acrescentados no FIM do templates.js, com a mesma categoria do molde de origem:
  * "mini": versão reduzida (lado maior ~30) de um molde com lado maior > 34. id "mini30-<id>", nome "<nome> (mini)".
  * "sempreto": cópia de um molde PEQUENO (um que já tem lado maior <= 34 ou um mini) que usa contas pretas, com o preto trocado por tons escuros (tools/sempreto.py).
    id "sempreto-<id do molde pequeno>", nome "<nome do molde pequeno> (sem preto)".
Moldes que já são pequenos e não usam preto (o Kurama, as Winx…) não ganham cópia: o app os mostra nas abas como estão. O app põe cada cópia na aba certa pelo PREFIXO do id.

  python tools/mini30.py gen [--filtro trecho …] [--evitar H7,H6,G8]   gera tools/data/mini30_120.json (não toca no catálogo) e imprime o resumo
  python tools/mini30.py sheets [--pares] [--tipo mini|sempreto]        folhas de conferência em tools/out/mini30_*.png (sem --pares: só as cópias, bem juntas; --pares: origem | cópia)
  python tools/mini30.py apply [--dry]                                   ACRESCENTA ao templates.js o que de mini30_120.json ainda não está lá (cópia antes: tools/backups/pre-mini30.js).
                                                                         Só rode depois de ele confirmar que terminou de gravar pelo app (a página aberta dele recusa a próxima gravação até Ctrl+F5).
  python tools/mini30.py revert --autorizado                             tira do catálogo as cópias que continuam IGUAIS às de mini30_120.json (o que ele editou fica)
  python tools/mini30.py gen --refazer + fix --autorizado --antes <json do que está no catálogo> [--copia nome.js] [--dry]
                                                                         TROCA POR CIMA as cópias minhas que a regeração mudou (só as que ele não editou); usado em 2026-11-10 duas vezes, a pedido dele (§7.62).
  data/mini30_120_v1.json = a 1ª versão (a que entrou), _v2.json = a 2ª (modo rostos + sem linhas laterais), mini30_120.json = a atual.

Método do mini (reduce_rows): janelas de 1,5 a 1,9 conta do original viram 1 conta nova; vence a cor de maior PESO na janela. O peso de cada conta do original é 1, mais 1 se ela é parte de um traço de
1 conta (cor diferente das duas vizinhas de um mesmo eixo: contorno fino, olho, brilho), mais até 0,3 nas cores escuras (o contorno preto sobrevive sem engolir o cabelo castanho).
A grade de janelas é deslocada em frações de conta (9×9 posições) e fica a posição que mais reproduz, ponderado, as contas do original (com uma multa para o "sal e pimenta"); molde simétrico usa a
grade centrada no eixo, então continua simétrico. Depois: conta isolada de cor parecida com a vizinhança vira a cor dela (ruído; detalhe de cor que contrasta, como olho, fica) e fix_loose (nunca contas soltas).
Método do sem preto: veja tools/sempreto.py."""
import os, sys, math, json, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import numpy as np
import tplfile, loose
import sempreto as SP
from layoutsim import RGB
import shrink

T_DEFAULT = 30          # lado maior do molde pequeno
SMALL_NAT = 34          # moldes com lado maior <= 34 já são "pequenos": não ganham cópia (aparecem na aba Pequenos como estão)
PREFIX = 'mini30-'            # versão reduzida de um molde grande
SUFFIX = ' (mini)'
PREFIX_NB = 'sempreto-'       # cópia de um molde pequeno com o preto trocado
SUFFIX_NB = ' (sem preto)'
DATA = os.path.join(HERE, 'data', 'mini30_120.json')
TEMPLATES = os.path.join(ROOT, 'templates.js')

LET = ['.'] + sorted(RGB)
IDX = {c: i for i, c in enumerate(LET)}
NL = len(LET)
LABA = np.zeros((NL, 3))
for _c in RGB: LABA[IDX[_c]] = shrink.LAB[_c]
DE = np.zeros((NL, NL))
for _i in range(1, NL):
    for _j in range(1, NL): DE[_i, _j] = float(np.linalg.norm(LABA[_i] - LABA[_j]))
LUM = LABA[:, 0].copy(); LUM[0] = 100.0


def to_arr(rows):
    W = max(len(r) for r in rows)
    return np.array([[IDX[c] for c in r.ljust(W, '.')] for r in rows], np.int16)


def to_rows(A):
    return [''.join(LET[v] for v in r) for r in A]


def trim(A):
    ys = np.where(A.any(axis=1))[0]; xs = np.where(A.any(axis=0))[0]
    if not len(ys): return A
    return A[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]


def strip_bug_lines(rows):
    """a versão de ANTES (data/mini30_120_v1.json) sem as linhas retas de borda do defeito das janelas fora do molde (§7.62): tira da borda a linha INTEIRA de uma só cor, a mais escura do molde
    (só nos Cavaleiros, que não têm borda cheia de verdade). A figura, os olhos e as fases da grade ficam exatamente como na versão de antes."""
    A = to_arr(rows)
    cols = [c for c in set(A.flatten().tolist()) if c != 0]
    if not cols: return rows
    dark = min(cols, key=lambda c: LUM[c]); changed = True
    while changed:
        changed = False
        for side in ('t', 'b', 'l', 'r'):
            line = {'t': A[0, :], 'b': A[-1, :], 'l': A[:, 0], 'r': A[:, -1]}[side]
            if len(line) >= 8 and (line == dark).all():
                A = {'t': A[1:], 'b': A[:-1], 'l': A[:, 1:], 'r': A[:, :-1]}[side]; changed = True; break
    return to_rows(trim(A))


def thin_mask(A):
    """1 onde a conta é parte de um traço de 1 conta: cor diferente das duas vizinhas de um mesmo eixo (contorno fino, olho, brilho)"""
    P = np.pad(A, 1, constant_values=0)
    c = P[1:-1, 1:-1]
    L, R, U, D = P[1:-1, :-2], P[1:-1, 2:], P[:-2, 1:-1], P[2:, 1:-1]
    return (((c != L) & (c != R)) | ((c != U) & (c != D))) & (c != 0)


SKIN_CODES = ('E11', 'E1', 'E14', 'E15', 'G1', 'A9', 'A12', 'F1', 'F14', 'G2', 'G3', 'G9', 'E8', 'H12', 'A1', 'G14', 'M9')      # as cores de pele do kit (as mesmas do app)
SKIN_IDX = np.array([IDX[SP.P.LETTER[c]] for c in SKIN_CODES], np.int16)


def face_features(A, ctx_min=0.28):
    """(olhos, vãos) dentro do rosto: contas que NÃO são pele nem vazio e têm pele em volta (>= ctx_min das contas de uma janela 5x5): olho, cílio, brilho, nariz, boca; e a pele
    encostada nelas (os vãos que as separam do cabelo e da sobrancelha)"""
    import cv2
    skin = np.isin(A, SKIN_IDX).astype(np.float32)
    ctx = cv2.blur(skin, (5, 5), borderType=cv2.BORDER_CONSTANT)
    emp = cv2.blur((A == 0).astype(np.float32), (3, 3), borderType=cv2.BORDER_CONSTANT)
    eye = (skin == 0) & (A != 0) & (ctx >= ctx_min) & (emp < 0.15)                  # fora o contorno da silhueta
    P = np.pad(eye, 1)
    near = P[:-2, 1:-1] | P[2:, 1:-1] | P[1:-1, :-2] | P[1:-1, 2:]
    moat = (skin > 0) & near
    return eye, moat


def separators(A):
    """1 onde a conta é um VÃO de 1 conta entre duas contas da mesma outra cor (num eixo): pele entre o olho e a sobrancelha, branco entre dois pedaços de armadura"""
    P = np.pad(A, 1, constant_values=0)
    c = P[1:-1, 1:-1]
    L, R, U, D = P[1:-1, :-2], P[1:-1, 2:], P[:-2, 1:-1], P[2:, 1:-1]
    return ((((L == R) & (c != L) & (L != 0)) | ((U == D) & (c != U) & (U != 0))) & (c != 0))


def weights(A, thin_w=1.0, dark_w=0.3, gap_w=0.0, eye_w=0.0, moat_w=0.0):
    th = thin_mask(A)
    darkb = np.where(A == 0, 0.0, np.clip((55.0 - LUM[A]) / 55.0, 0, 1))        # 1 = preto, 0 = claro
    Wt = (1.0 + thin_w * th) * (1.0 + dark_w * darkb)
    if gap_w: Wt = Wt * (1.0 + gap_w * separators(A))                            # vão entre duas contas iguais pesa mais: o olho não se funde com o cabelo ou a sobrancelha da mesma cor
    if eye_w or moat_w:
        eye, moat = face_features(A)
        Wt = Wt * (1.0 + eye_w * eye) * (1.0 + moat_w * moat)                    # o que está DENTRO do rosto (olho, cílio, brilho) e a pele que o separa do resto pesam mais
    Wt[A == 0] = 1.0
    return Wt


def small_features(A, amax=12, de_min=25.0):
    """pedaços pequenos (até amax contas, 4-conexos) de cor que CONTRASTA com a vizinhança e que não encostam no vazio nem na borda: olho, brilho, botão, pinta. -> [(cor, ys, xs)]"""
    import cv2
    H, W = A.shape; out = []
    for c in np.unique(A):
        if c == 0: continue
        n, lab = cv2.connectedComponents((A == c).astype(np.uint8), connectivity=4)
        for k in range(1, n):
            ys, xs = np.nonzero(lab == k)
            if len(ys) > amax: continue
            nb = {}; bad = False
            for y, x in zip(ys, xs):
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    yy, xx = y + dy, x + dx
                    if not (0 <= yy < H and 0 <= xx < W): bad = True; continue
                    v = int(A[yy, xx])
                    if v == c: continue
                    if v == 0: bad = True
                    nb[v] = nb.get(v, 0) + 1
            if bad or not nb: continue
            dom = max(nb.items(), key=lambda kv: kv[1])[0]
            if DE[c, dom] < de_min: continue
            out.append((int(c), ys, xs))
    return out


def protect(O, feats, f, ox, oy, keep=None):
    """todo detalhe pequeno que contrasta tem que sobrar pelo menos 1 conta da cor dele: se nenhuma conta nova sob o detalhe tem a cor, a que cobre mais dele ganha a cor"""
    nh, nw = O.shape; prot = set() if keep is None else keep; n = 0
    for c, ys, xs in feats:
        iy = np.clip(np.floor((ys + 0.5 + oy) * f).astype(int), 0, nh - 1); ix = np.clip(np.floor((xs + 0.5 + ox) * f).astype(int), 0, nw - 1)
        cells = {}
        for a, b in zip(iy, ix): cells[(int(a), int(b))] = cells.get((int(a), int(b)), 0) + 1
        if any(O[a, b] == c for a, b in cells): prot.update((a, b) for a, b in cells if O[a, b] == c); continue
        for (a, b), _ in sorted(cells.items(), key=lambda kv: -kv[1]):
            if (a, b) in prot: continue
            O[a, b] = c; prot.add((a, b)); n += 1; break
    return n


def overlap(n, N, o, step):
    """M[i, y] = quanto da conta y do original cai na janela i (janela i = [i*step - o, (i+1)*step - o))"""
    M = np.zeros((n, N))
    for i in range(n):
        a = i * step - o; b = a + step
        for y in range(max(0, int(math.floor(a))), min(N, int(math.ceil(b)))):
            M[i, y] = max(0.0, min(y + 1, b) - max(y, a))
    return M


def down(A, Wt, Ry, Rx, empty_at=0.5):
    """cada janela vira a cor de maior peso; vazio só se passa de metade da janela (empate fica com a cor: o contorno não encolhe)"""
    area = Ry.sum(1)[:, None] * Rx.sum(1)[None, :]
    cols = [c for c in np.unique(A) if c != 0]
    if not cols: return np.zeros((Ry.shape[0], Rx.shape[0]), np.int16)
    cov = np.stack([Ry @ ((A == c) * Wt) @ Rx.T for c in cols], 0)
    emp = Ry @ (A == 0).astype(float) @ Rx.T
    best = np.argmax(cov + 1e-6 * (100 - LUM[np.array(cols)])[:, None, None], axis=0)     # empate de peso: a mais escura
    out = np.array(cols, np.int16)[best]
    out[emp > empty_at * area + 1e-9] = 0
    out[area <= 1e-9] = 0                       # janela que cai INTEIRA fora do molde (a grade desliza até uma janela): vazia. Sem isto o desempate "a mais escura" a pintava de preto e saía uma linha reta na borda (2026-11-10)
    return out


def loss(A, Wt, O, f, ox, oy):
    """peso das contas do original que a versão pequena NÃO reproduz (cada conta do original cai na conta nova que cobre o centro dela)"""
    H, W = A.shape; nh, nw = O.shape
    iy = np.clip(np.floor((np.arange(H) + 0.5 + oy) * f).astype(int), 0, nh - 1)
    ix = np.clip(np.floor((np.arange(W) + 0.5 + ox) * f).astype(int), 0, nw - 1)
    return float((Wt * (O[np.ix_(iy, ix)] != A)).sum())


def axis_of(A, span=6, min_score=0.97):
    """eixo vertical de simetria do molde (coordenada contínua em contas) e a coincidência, ou None se o molde não é (quase) simétrico"""
    H, W = A.shape; best = None
    nz = (A != 0)
    for a2 in range(W - 1 - span, W + span):
        ok = tot = 0
        for x in range(W):
            xm = a2 - x
            if xm < 0 or xm >= W: tot += int(nz[:, x].sum()); continue
            ok += int(((A[:, x] == A[:, xm]) & nz[:, x]).sum()); tot += int(nz[:, x].sum())
        sc = ok / max(tot, 1)
        if best is None or sc > best[0]: best = (sc, a2)
    return ((best[1] + 1) / 2.0, best[0]) if best and best[0] >= min_score else None


def despeckle(O, th=28.0):
    """conta isolada (nenhum dos 4 vizinhos tem a cor dela), cercada por 3 ou 4 vizinhas da MESMA outra cor e de cor parecida (ΔE <= th) = ruído: vira a cor da vizinhança.
    Detalhe que contrasta (olho, brilho, botão) e ponta de diagonal (2 e 2 vizinhos) ficam."""
    H, W = O.shape; P = np.pad(O, 1, constant_values=0); out = O.copy()
    for y in range(H):
        for x in range(W):
            c = O[y, x]
            if c == 0: continue
            nb = (P[y, x + 1], P[y + 2, x + 1], P[y + 1, x], P[y + 1, x + 2])
            if c in nb: continue
            cnt = {}
            for v in nb:
                if v != 0: cnt[v] = cnt.get(v, 0) + 1
            if not cnt: continue
            m, k = max(cnt.items(), key=lambda kv: kv[1])
            if k >= 3 and DE[c, m] <= th: out[y, x] = m
    return out


def isolated(O):
    """nº de contas sem nenhum vizinho (4) da mesma cor: o 'sal e pimenta' que a redução cria"""
    P = np.pad(O, 1, constant_values=-1)
    c = P[1:-1, 1:-1]
    same = (c == P[1:-1, :-2]) | (c == P[1:-1, 2:]) | (c == P[:-2, 1:-1]) | (c == P[2:, 1:-1])
    return int(((c != 0) & ~same).sum())


def reduce_rows(rows, T=T_DEFAULT, phases=9, thin_w=1.0, dark_w=0.3, margin=0.7, th_speck=32.0, noise_w=2.0, gap_w=0.0, eye_w=0.0, moat_w=0.0, warp=0.0, prot=False, info=None):
    """versão de ~T contas de lado (lado maior) de um molde; devolve as linhas (ainda sem fix_loose) ou None se o molde já cabe em T.
    gap_w > 0 e prot=True = modo ROSTOS (Cavaleiros do Zodíaco, pedido dele em 2026-11-10: os olhos se fundiam com o cabelo, a sobrancelha ou a armadura de mesma cor)"""
    A = to_arr(rows); H, W = A.shape; m = max(H, W)
    if m <= T: return None
    if warp > 0: return _reduce_warp(A, T, phases, thin_w, dark_w, margin, th_speck, noise_w, gap_w, eye_w, moat_w, warp, prot, info)
    Wt = weights(A, thin_w, dark_w, gap_w, eye_w, moat_w)
    feats = small_features(A) if prot else []
    f = (T - margin) / m; step = 1.0 / f
    sym = axis_of(A)
    if sym and abs(sym[0] - W / 2.0) > 1.0: sym = None             # eixo longe do centro: não é um molde simétrico inteiro
    nh = int(math.ceil(H * f + 0.5 - 1e-9))
    if sym:
        xc = sym[0]; nw = int(math.ceil(2 * max(xc, W - xc) * f - 1e-9))
        oxs = [nw * step / 2.0 - xc]                                # grade centrada no eixo: o molde simétrico continua simétrico
    else:
        nw = int(math.ceil(W * f + 0.5 - 1e-9)); sx = nw * step - W      # folga: a grade desliza de 0 a sx contas sem cortar o desenho
        oxs = [sx * a / max(1, phases - 1) for a in range(phases)]
    sy = nh * step - H
    oys = [sy * b / max(1, phases - 1) for b in range(phases)]
    Rxs = [overlap(nw, W, o, step) for o in oxs]; Rys = [overlap(nh, H, o, step) for o in oys]
    best = None
    for ia, Rx in enumerate(Rxs):
        for ib, Ry in enumerate(Rys):
            O = down(A, Wt, Ry, Rx)
            L = loss(A, Wt, O, f, oxs[ia], oys[ib]) + (noise_w * isolated(O) if noise_w else 0.0)
            if best is None or L < best[0]: best = (L, O, oxs[ia], oys[ib])
    O = despeckle(best[1], th_speck)
    if prot: info_n = protect(O, feats, f, best[2], best[3])
    if info is not None: info.update(loss=best[0] / float(Wt.sum()), sym=bool(sym))
    return to_rows(trim(O))


FACES = dict(eye_w=3.0, moat_w=2.0, gap_w=2.0, warp=1.4, prot=True)      # MODO ROSTOS dos Cavaleiros do Zodíaco (2026-11-10): ver reduce_rows(..., **FACES)
FACES_CATS_ON = ('cavaleiros-do-zodiaco',)    # categorias do modo rostos quando ligado (pedido dele: "atenção especial para os de cavaleiros do zodíaco", os olhos se fundiam com partes de mesma cor)
FACES_CATS = ()                               # DESLIGADO (2026-11-10): o modo rostos entrou a pedido dele e, no mesmo dia, ele olhou e disse "Volte as versões anteriores dos olhos"; os 47 Cavaleiros voltaram ao método
                                              # normal (já com a correção das linhas laterais). Só `gen --rostos` o liga, para comparar: NÃO o aplique no catálogo sem ele pedir de novo.
FACES_MIN = 12                                # só se o molde tem pelo menos isto de contas de rosto (olho, cílio, brilho) detectadas; sem rosto à vista (asas, corpo de lado) vale o método normal


def overlap_b(b, N):
    """M[i, y] = quanto da conta y do original cai na janela i, com as janelas dadas pelos limites b (em coordenadas do original; podem ter alturas diferentes)"""
    n = len(b) - 1
    Mx = np.zeros((n, N))
    for i in range(n):
        lo, hi = b[i], b[i + 1]
        for y in range(max(0, int(math.floor(lo))), min(N, int(math.ceil(hi)))):
            Mx[i, y] = max(0.0, min(y + 1, hi) - max(y, lo))
    return Mx


def row_importance(A, sigma=1.6):
    """0..1 por linha do original: onde há olho, cílio, brilho e o vão de pele em volta (faixa do rosto), suavizado"""
    eye, moat = face_features(A)
    cnt = (eye.sum(1) + 0.5 * moat.sum(1)).astype(float)
    r = int(math.ceil(3 * sigma)); ys = np.arange(-r, r + 1); k = np.exp(-(ys ** 2) / (2 * sigma ** 2)); k /= k.sum()
    sm = np.convolve(np.pad(cnt, r, mode='edge'), k, mode='valid')
    return np.clip(sm / sm.max(), 0, 1) if sm.max() > 0 else np.zeros(len(cnt))


def _reduce_warp(A, T, phases, thin_w, dark_w, margin, th_speck, noise_w, gap_w, eye_w, moat_w, warp, prot, info):
    """igual a reduce_rows, mas as janelas na faixa dos olhos são mais BAIXAS (mais linhas novas para o rosto) e as outras um pouco mais altas: o olho ganha cílio, branco e pupila separados,
    em vez de uma faixa preta só. A largura continua uniforme."""
    H, W = A.shape; m = max(H, W)
    Wt = weights(A, thin_w, dark_w, gap_w, eye_w, moat_w)
    imp = row_importance(A)
    Ucum = np.concatenate([[0.0], np.cumsum(1.0 + warp * imp)])        # u(y): posição "esticada" nos limites das linhas do original
    Uc = (Ucum[:-1] + Ucum[1:]) / 2.0
    f = (T - margin) / m; step = 1.0 / f
    f_u = f * H / Ucum[-1]; step_u = 1.0 / f_u                          # o número de janelas na vertical é o mesmo do modo normal
    nh = int(math.ceil(Ucum[-1] * f_u + 0.5 - 1e-9))
    sym = axis_of(A)
    if sym and abs(sym[0] - W / 2.0) > 1.0: sym = None
    if sym:
        xc = sym[0]; nw = int(math.ceil(2 * max(xc, W - xc) * f - 1e-9)); oxs = [nw * step / 2.0 - xc]
    else:
        nw = int(math.ceil(W * f + 0.5 - 1e-9)); sx = nw * step - W
        oxs = [sx * a / max(1, phases - 1) for a in range(phases)]
    sy_u = nh * step_u - Ucum[-1]
    Rxs = [overlap(nw, W, o, step) for o in oxs]
    Rys = []
    for b in range(phases):
        ou = sy_u * b / max(1, phases - 1)
        Rys.append((overlap_b(np.interp(np.arange(nh + 1) * step_u - ou, Ucum, np.arange(H + 1.0)), H), ou))
    best = None
    for ia, Rx in enumerate(Rxs):
        ix = np.clip(np.floor((np.arange(W) + 0.5 + oxs[ia]) * f).astype(int), 0, nw - 1)
        for Ry, ou in Rys:
            O = down(A, Wt, Ry, Rx)
            iy = np.clip(np.floor((Uc + ou) / step_u).astype(int), 0, nh - 1)
            L = float((Wt * (O[np.ix_(iy, ix)] != A)).sum()) + (noise_w * isolated(O) if noise_w else 0.0)
            if best is None or L < best[0]: best = (L, O, iy, ix)
    L, O, iy, ix = best
    O = despeckle(O, th_speck)
    if prot:                                                            # detalhe pequeno que contrasta (olho, brilho) tem que sobrar pelo menos 1 conta da cor dele
        used = set()
        for c, ys, xs in small_features(A):
            cells = {}
            for a, b2 in zip(iy[ys], ix[xs]): cells[(int(a), int(b2))] = cells.get((int(a), int(b2)), 0) + 1
            if any(O[a, b2] == c for a, b2 in cells): used.update((a, b2) for a, b2 in cells if O[a, b2] == c); continue
            for (a, b2), _ in sorted(cells.items(), key=lambda kv: -kv[1]):
                if (a, b2) in used: continue
                O[a, b2] = c; used.add((a, b2)); break
    if info is not None: info.update(loss=L / float(Wt.sum()), sym=bool(sym))
    return to_rows(trim(O))


def sha(rows):
    import hashlib
    return hashlib.sha1('\n'.join(rows).encode('utf-8')).hexdigest()[:12]


def nbeads(rows):
    return sum(c != '.' for r in rows for c in r)


def make_mini(t, T=T_DEFAULT):
    """t = molde do catálogo ({'id','cat','group','name','rows'}) -> dict do mini ou None"""
    info = {}; kw = {}
    if t['cat'] in FACES_CATS and int(face_features(to_arr(t['rows']))[0].sum()) >= FACES_MIN: kw = FACES
    r = reduce_rows(t['rows'], T, info=info, **kw)
    if r is None: return None
    r = loose.fix_loose(r)
    if not r or not nbeads(r): return None
    return {'kind': 'mini', 'rostos': bool(kw), 'id': PREFIX + t['id'], 'cat': t['cat'], 'group': t['group'], 'name': t['name'] + SUFFIX, 'src_id': t['id'], 'src_name': t['name'],
            'src_w': len(t['rows'][0]), 'src_h': len(t['rows']), 'src_sha': sha(t['rows']), 'rows': r, 'beads_src': nbeads(t['rows']), 'beads': nbeads(r), 'loss': round(info['loss'], 4), 'sym': info['sym']}


def make_nb(t, rows=None):
    """t = molde pequeno ({'id','cat','group','name','rows'}; para um mini, passe as linhas do mini) -> dict da versão sem preto ou None se o molde não usa preto"""
    rows = rows if rows is not None else t['rows']
    if not SP.has_black(rows): return None
    new, info = SP.noblack_rows(rows)
    new = loose.fix_loose(new)
    if not new or not nbeads(new): return None
    return {'kind': 'sempreto', 'id': PREFIX_NB + t['id'], 'cat': t['cat'], 'group': t['group'], 'name': t['name'] + SUFFIX_NB, 'src_id': t['id'], 'src_name': t['name'],
            'src_w': len(rows[0]), 'src_h': len(rows), 'src_sha': sha(rows), 'rows': new, 'beads_src': nbeads(rows), 'beads': nbeads(new), 'pretas': info['n_pretas'], 'O': info['O'], 'M': info['M']}


def is_copy_id(i):
    return i.startswith(PREFIX) or i.startswith(PREFIX_NB)


def cmd_gen(a):
    global FACES_CATS
    if a.rostos: FACES_CATS = FACES_CATS_ON
    if a.evitar: SP.set_black(a.evitar.split(','))
    d = tplfile.parse(TEMPLATES)
    removed = set(d.get('removed') or []); names = {t['name'] for t in d['items']}; ids = {t['id'] for t in d['items']}
    skipped = []; minis = []; nbs = []
    base = [t for t in d['items'] if not is_copy_id(t['id'])]
    if a.refazer:                                      # mini que ele guardou depois de excluir o original (Akame, versão 2): o original vem da cópia de segurança de antes de acrescentar os minis
        bk = os.path.join(HERE, 'backups', 'pre-mini30.js')
        if os.path.exists(bk):
            orig = {t['id']: t for t in tplfile.parse(bk)['items']}; have_src = {t['id'] for t in base}
            for t in d['items']:
                if t['id'].startswith(PREFIX) and t['id'][len(PREFIX):] not in have_src and t['id'][len(PREFIX):] in orig:
                    base.append(orig[t['id'][len(PREFIX):]]); have_src.add(t['id'][len(PREFIX):])
    if a.filtro: base = [t for t in base if any(f.lower() in t['name'].lower() for f in a.filtro)]

    def free(nm, i):
        if nm in removed: skipped.append((nm, 'nome da cópia foi excluído por ele')); return False
        if a.refazer and i in ids: return True                    # a cópia já está no catálogo: gera de novo (o `fix` troca só as que ele não editou)
        if nm in names or i in ids: skipped.append((nm, 'nome da cópia já existe')); return False
        return True

    v1 = {m['id']: m for m in json.load(open(a.como_v1, encoding='utf-8'))} if a.como_v1 else {}
    n_v1 = 0
    small = []                                         # (molde pequeno, linhas) de onde saem as versões sem preto
    for k, t in enumerate(base):
        m = max(len(t['rows'][0]), len(t['rows']))
        if m <= SMALL_NAT:
            small.append((t, t['rows']))
            continue
        if t['name'].endswith(SUFFIX) or t['name'].endswith(SUFFIX_NB) or not free(t['name'] + SUFFIX, PREFIX + t['id']): continue
        mi = make_mini(t, a.T)
        if not mi: skipped.append((t['name'], 'não saiu molde')); continue
        if v1 and t['cat'] in FACES_CATS_ON and mi['id'] in v1:      # Cavaleiros: "Volte as versões anteriores dos olhos" (2026-11-10): a versão de antes, só sem a linha lateral
            old = loose.fix_loose(strip_bug_lines(v1[mi['id']]['rows']))
            if old and old != mi['rows']: mi['rows'] = old; mi['beads'] = nbeads(old); mi['como_v1'] = True; n_v1 += 1
        minis.append(mi); small.append((mi, mi['rows']))
        if (k + 1) % 200 == 0: print(f'  mini {k + 1}/{len(base)}', flush=True)
    for t, rows in (small if a.sempreto else []):        # versões "(sem preto)": REMOVIDAS em 2026-11-10 a pedido dele ("não gostei deles"); só com --sempreto (e os nomes delas estão na lista de excluídos)
        if not free(t['name'] + SUFFIX_NB, PREFIX_NB + t['id']): continue
        nb = make_nb(t, rows)
        if nb: nbs.append(nb)
    res = minis + nbs
    os.makedirs(os.path.dirname(DATA), exist_ok=True)
    if not a.filtro: json.dump(res, open(DATA, 'w', encoding='utf-8'), ensure_ascii=False)
    sizes = [max(len(m['rows'][0]), len(m['rows'])) for m in minis]
    print(f'catálogo: {len(d["items"])} moldes; minis gerados: {len(minis)}; versões sem preto: {len(nbs)}; pulados: {len(skipped)}' + (f'; Cavaleiros tirados da v1 (sem a linha lateral) porque a regeração difere dela: {n_v1}' if v1 else ''))
    for n, why in skipped[:12]: print('  pulado:', n, '-', why)
    if sizes: print(f'minis: lado maior mín {min(sizes)}, mediana {int(np.median(sizes))}, máx {max(sizes)}; contas: mediana {int(np.median([m["beads"] for m in minis]))}; simétricos: {sum(m["sym"] for m in minis)}')
    if nbs:
        from collections import Counter
        co = Counter(m['O'] for m in nbs); cm = Counter(m['M'] for m in nbs)
        print('sem preto: cor de contorno', dict(co.most_common()), '| cor de massa', dict(cm.most_common()))
    return res


def cmd_sheets(a):
    from PIL import Image, ImageDraw
    allitems = json.load(open(DATA, encoding='utf-8'))
    items = [m for m in allitems if not a.tipo or m['kind'] == a.tipo]
    cat = {t['id']: t for t in tplfile.parse(TEMPLATES)['items']}
    byid = {m['id']: m for m in allitems}
    os.makedirs(os.path.join(ROOT, 'tools', 'out'), exist_ok=True)

    def img(rows, k):
        w = max(len(r) for r in rows); h = len(rows)
        im = Image.new('RGB', (w, h)); px = im.load()
        for y in range(h):
            for x in range(w): px[x, y] = (196, 196, 204) if (x + y) % 2 == 0 else (214, 214, 220)
        for y, r in enumerate(rows):
            for x, c in enumerate(r):
                if c != '.' and c in RGB: v = RGB[c]; px[x, y] = (int(v[0]), int(v[1]), int(v[2]))
        return im.resize((w * k, h * k), Image.NEAREST)

    if a.pares: per, cols, H = 24, 4, 150
    else: per, cols, H = 96, 12, 120
    tag = (a.tipo or 'todos') + ('_pares' if a.pares else '')
    for s in range(0, len(items), per):
        part = items[s:s + per]; cells = []
        for m in part:
            mi = img(m['rows'], max(2, H // max(len(m['rows'][0]), len(m['rows']))))
            if a.pares:
                src = byid.get(m['src_id']) or cat.get(m['src_id'])
                oi = img(src['rows'], max(2, H // max(len(src['rows'][0]), len(src['rows'])))) if src else None
                cells.append((m, oi, mi, (oi.width + 8 if oi else 0) + mi.width))
            else: cells.append((m, None, mi, mi.width))
        cw = max(c[3] for c in cells) + 12; ch = H + 14
        rows_n = (len(cells) + cols - 1) // cols
        sheet = Image.new('RGB', (cw * cols + 8, ch * rows_n + 8), (30, 30, 34)); dr = ImageDraw.Draw(sheet)
        for i, (m, oi, mi, w) in enumerate(cells):
            x = 8 + (i % cols) * cw; y = 8 + (i // cols) * ch
            dr.text((x, y), f"{s + i + 1}. {m['src_name'][:30]}", fill=(235, 235, 235))
            if oi: sheet.paste(oi, (x, y + 12)); sheet.paste(mi, (x + oi.width + 8, y + 12))
            else: sheet.paste(mi, (x, y + 12))
        sheet.save(os.path.join(ROOT, 'tools', 'out', f"mini30_{tag}_{s // per + 1:02d}.png"))
    print(f'folhas em tools/out/mini30_{tag}_*.png')


def cmd_apply(a):
    tp = a.templates or TEMPLATES
    items = json.load(open(DATA, encoding='utf-8'))
    d = tplfile.parse(tp)
    have = {t['id']: t for t in d['items']}; names = {t['name'] for t in d['items']}; removed = set(d.get('removed') or [])
    jid = {m['id']: m for m in items}
    add = []; skip = []
    for m in items:
        if m['id'] in have or m['name'] in names: skip.append((m['name'], 'já está no catálogo')); continue
        if m['name'] in removed: skip.append((m['name'], 'ele excluiu este nome')); continue
        src = have.get(m['src_id']) or jid.get(m['src_id'])                    # a versão sem preto de um mini usa o mini que entra junto
        if not src: skip.append((m['name'], 'o molde de origem não está mais no catálogo')); continue
        if sha(src['rows']) != m['src_sha']: skip.append((m['name'], 'o molde de origem mudou desde que gerei')); continue
        root = have.get(m['src_id']) or have.get(jid[m['src_id']]['src_id'])   # categoria do molde que existe no catálogo (o original, ou o original do mini)
        if not root: skip.append((m['name'], 'o original não está mais no catálogo')); continue
        add.append({'id': m['id'], 'cat': root['cat'], 'group': root['group'], 'name': m['name'], 'rows': m['rows']})
    print(f'acrescentar: {len(add)}; pular: {len(skip)}')
    for n, why in skip[:10]: print('  pulado:', n, '-', why)
    if a.dry or not add: return
    import shutil
    if not a.templates: shutil.copy(tp, os.path.join(HERE, 'backups', 'pre-mini30.js'))          # a cópia de antes é só uma; o tplfile.write não faz outra (ele apagaria as mais antigas do histórico)
    tplfile.write(tp, d['legend'], d['cfg'], d['items'] + add, d.get('removed'), do_backup=False)
    print('gravado:', len(d['items']) + len(add), 'moldes' + ('' if a.templates else ' (cópia antes: tools/backups/pre-mini30.js)'))
    if not a.templates:
        try:
            import make_remessas; make_remessas.write()
        except Exception as e: print('remessas.js não atualizado:', e)


def cmd_fix(a):
    """Troca POR CIMA as cópias que já estão no catálogo e que a regeração (`gen --refazer`) mudou. Pedido dele no chat (2026-11-10): olhos dos Cavaleiros fundidos com partes de mesma cor e
    linhas retas laterais (o bug das janelas fora do molde). Só troca a cópia que continua IGUAL à versão anterior (data/mini30_120_v1.json, a que entrou em 2026-11-10): o que ele editou fica.
    Cópia que passou a existir (ex.: versão sem preto de um mini que agora tem preto) entra no fim; nome que ele excluiu não volta.
    2ª vez no mesmo dia (2026-11-10, ele olhou os rostos novos e pediu "Volte as versões anteriores dos olhos"): `--antes data/mini30_120_v2.json` (o que estava no catálogo depois da 1ª troca)
    e `--copia pre-mini30-olhos.js`; a cópia de segurança NUNCA sobrescreve outra (a 1ª, pre-mini30-fix.js, é o caminho de volta da 1ª troca)."""
    if not a.autorizado: raise SystemExit('RECUSADO: só com --autorizado (o dono pediu estes ajustes no chat; CLAUDE.md §7.62).')
    tp = a.templates or TEMPLATES
    bk = os.path.join(HERE, 'backups', a.copia)
    if not a.dry and not a.templates and os.path.exists(bk): raise SystemExit(f'RECUSADO: a cópia tools/backups/{a.copia} já existe (não sobrescrevo cópias antigas): use --copia outro-nome.js')
    old = {m['id']: m for m in json.load(open(a.antes, encoding='utf-8'))}
    new = {m['id']: m for m in json.load(open(DATA, encoding='utf-8'))}
    d = tplfile.parse(tp)
    have = {t['id']: t for t in d['items']}; removed = set(d.get('removed') or [])
    troca = [i for i in new if i in have and i in old and have[i]['rows'] == old[i]['rows'] and new[i]['rows'] != old[i]['rows']]
    editados = [i for i in new if i in have and i in old and have[i]['rows'] != old[i]['rows'] and new[i]['rows'] != old[i]['rows']]
    novos = []
    for i, m in new.items():
        if i in have or i in old or m['name'] in removed: continue
        root = have.get(m['src_id']) or have.get(new.get(m['src_id'], {}).get('src_id'))
        if root: novos.append({'id': i, 'cat': root['cat'], 'group': root['group'], 'name': m['name'], 'rows': m['rows']})
    print(f'trocar: {len(troca)} (mini {sum(1 for i in troca if new[i]["kind"] == "mini")}, sem preto {sum(1 for i in troca if new[i]["kind"] == "sempreto")}); '
          f'ele editou, ficam como estão: {len(editados)}; cópias novas: {len(novos)}')
    if a.dry or not (troca or novos): return
    import shutil
    if not a.templates: shutil.copy(tp, bk)
    os.environ['BEADS_ALTERAR_EXISTENTES'] = '1'
    items = d['items']; pos = {t['id']: k for k, t in enumerate(items)}
    for k in range(0, len(troca), 40):                         # a trava do tplfile deixa mudar no máximo 40 moldes por gravação
        lot = troca[k:k + 40]
        for i in lot: items[pos[i]] = dict(items[pos[i]], rows=new[i]['rows'])
        tplfile.write(tp, d['legend'], d['cfg'], items, d.get('removed'), do_backup=False, allow=set(lot))
    if novos: tplfile.write(tp, d['legend'], d['cfg'], items + novos, d.get('removed'), do_backup=False)
    print('gravado:', len(items) + len(novos), 'moldes' + ('' if a.templates else f' (cópia antes: tools/backups/{a.copia})'))


def cmd_revert(a):
    """Tira do catálogo as cópias que continuam IGUAIS às do JSON (o que ele editou fica). `--so sempreto|mini` limita a um tipo; `--nomes` põe os nomes das cópias tiradas na lista de excluídos (como o app faz),
    para o `gen`/`apply` nunca as recolocarem. Usado em 2026-11-10 (pedido dele: "pode remover por completo a aba de moldes que foram feitos sem preto, não gostei deles"):
    `revert --autorizado --so sempreto --nomes --copia pre-remove-sempreto.js`."""
    if not a.autorizado: raise SystemExit('RECUSADO: só com --autorizado (o dono pediu para desfazer os moldes pequenos e sem preto).')
    os.environ['BEADS_ALTERAR_EXISTENTES'] = '1'
    tp = a.templates or TEMPLATES
    items = {m['id']: m for m in json.load(open(DATA, encoding='utf-8')) if not a.so or m['kind'] == a.so}
    import shutil
    bk = os.path.join(HERE, 'backups', a.copia)
    if not a.templates:
        if os.path.exists(bk): raise SystemExit(f'RECUSADO: a cópia tools/backups/{a.copia} já existe (não sobrescrevo cópias antigas): use --copia outro-nome.js')
        shutil.copy(tp, bk)
    d = tplfile.parse(tp)
    gone = [t for t in d['items'] if t['id'] in items and t['rows'] == items[t['id']]['rows']]
    print(f'a tirar: {len(gone)} (os que ele editou ficam)')
    left = [t for t in d['items']]
    removed = list(d.get('removed') or [])
    for k in range(0, len(gone), 40):
        lot = gone[k:k + 40]; ids = {t['id'] for t in lot}
        left = [t for t in left if t['id'] not in ids]
        if a.nomes:
            for t in lot:
                if t['name'] not in removed: removed.append(t['name'])
        tplfile.write(tp, d['legend'], d['cfg'], left, removed, do_backup=False, allow=ids)
    print('pronto:', len(left), 'moldes' + (f'; excluídos agora: {len(removed)}' if a.nomes else '') + ('' if a.templates else f' (cópia antes: tools/backups/{a.copia})'))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    g = sp.add_parser('gen'); g.add_argument('--T', type=int, default=T_DEFAULT); g.add_argument('--filtro', nargs='*'); g.add_argument('--refazer', action='store_true', help='gera de novo também as cópias que já estão no catálogo (para o `fix`)'); g.add_argument('--evitar', default=None, help='códigos das contas "pretas" a evitar (padrão H7,H6,G8)'); g.add_argument('--sempreto', action='store_true', help='gera também as versões "(sem preto)" (REMOVIDAS por ele em 2026-11-10: não gostou; os nomes estão na lista de excluídos)'); g.add_argument('--rostos', action='store_true', help='liga o modo rostos dos Cavaleiros (REJEITADO por ele em 2026-11-10; só para comparar)'); g.add_argument('--como-v1', default=None, help='JSON da versão de antes (data/mini30_120_v1.json): nos Cavaleiros, onde a regeração difere dela, vale a v1 sem a linha lateral')
    s = sp.add_parser('sheets'); s.add_argument('--pares', action='store_true'); s.add_argument('--tipo', choices=['mini', 'sempreto'], default=None)
    p = sp.add_parser('apply'); p.add_argument('--dry', action='store_true'); p.add_argument('--templates', default=None, help='só para testar: outro templates.js (uma cópia)')
    x = sp.add_parser('fix'); x.add_argument('--autorizado', action='store_true'); x.add_argument('--dry', action='store_true'); x.add_argument('--templates', default=None, help='só para testar: outro templates.js (uma cópia)'); x.add_argument('--antes', default=os.path.join(HERE, 'data', 'mini30_120_v1.json'), help='o JSON com o que está no catálogo agora (a versão que vai sair): só as cópias ainda iguais a ele são trocadas'); x.add_argument('--copia', default='pre-mini30-fix.js', help='nome da cópia de segurança em tools/backups (nunca sobrescreve uma que já existe)')
    r = sp.add_parser('revert'); r.add_argument('--autorizado', action='store_true'); r.add_argument('--templates', default=None, help='só para testar: outro templates.js (uma cópia)')
    r.add_argument('--so', choices=['mini', 'sempreto'], default=None, help='tira só este tipo de cópia'); r.add_argument('--nomes', action='store_true', help='põe os nomes das cópias tiradas na lista de excluídos')
    r.add_argument('--copia', default='pre-mini30-revert.js', help='nome da cópia de segurança em tools/backups (nunca sobrescreve uma que já existe)')
    a = ap.parse_args()
    {'gen': cmd_gen, 'sheets': cmd_sheets, 'apply': cmd_apply, 'fix': cmd_fix, 'revert': cmd_revert}[a.cmd](a)
