"""Remessa 35: gráficos de contas COM o código escrito em cada célula e a legenda 'COD:n' (contagem por código) = cópia fiel, conferida pela legenda impressa (CLAUDE.md §7.37 e §7.69).
Mesmo método do `r31_graf.mard_graph` (OCR do código de cada célula + algoritmo húngaro com a CAPACIDADE de cada código = a contagem impressa), com os ajustes que estas capturas pedem:
  - a grade vem de `g33.A` (caixa em pixels, régua e legenda fora): `graph_grid()`; a imagem é lida inteira, então a caixa de um gráfico de uma captura com vários não precisa de recorte;
  - as células SEM tinta (nenhum pixel que se desvie da cor dominante: sem código escrito) são vazias e as COM tinta são conta, mesmo que o OCR não leia o código (a conta branca H2 e a
    transparente H1 têm o código escrito como todas as outras e o fundo vazio não tem nada); o OCR decide QUAL código é;
  - o modelo de cor de um código vale com 1 célula lida (os códigos raros: 1 a 4 contas);
  - códigos diferentes que caem na MESMA conta do kit se separam quando existe outra conta livre e parecida (a conta preta H7 x o marrom G8; o creme E16 x o branco H2): a conta é cópia fiel do
    gráfico e o gráfico distingue as duas cores (mesma regra do `g33.split_letters`);
  - a cor de cada código é a mediana das células atribuídas a ele: marca d'água e JPEG não mexem na conta, porque a atribuição manda no código e não a cor da célula."""
import os, sys, re, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, cv2
from PIL import Image
import r31_graf as G31
import g33


def graph_grid(idx, box=None, **kw):
    """a grade do gráfico (só as células de conta: régua, legenda e margem de fora) em coordenadas da IMAGEM INTEIRA: dict(px, py, ox, oy, W, H). Usa o próprio g33.A para achar passo, caixa e régua."""
    info = {}
    g33.A(idx, box=box, info=info, **kw)
    g = info['grid']; ext = info.get('extent'); rb = info.get('ruler')
    y0 = ext[0] if ext else 0; x0 = ext[2] if ext else 0
    h = (ext[1] - ext[0]) if ext else g['H']; w = (ext[3] - ext[2]) if ext else g['W']
    if rb:
        y0 += rb[0]; x0 += rb[2]; h = rb[1] - rb[0]; w = rb[3] - rb[2]
    bx, by = (box[0], box[1]) if box else (0, 0)
    return dict(px=g['px'], py=g['py'], ox=bx + g['ox'] + x0 * g['px'], oy=by + g['oy'] + y0 * g['py'], W=int(w), H=int(h))


def cell_margin(grid, k=0.22, hi=5.5):
    """folga (px) entre a borda da célula e o miolo onde o código está escrito: 0,22 da célula. Descoberta na remessa 35: com esta folga o nº de células com código escrito é EXATAMENTE o total da legenda
    em todos os gráficos (com 0,14 sobravam de 9 a 60 células de franja de JPEG das vizinhas, linhas guia vermelhas e pontas dos números da régua; com 0,30 o código das células menores já é cortado)"""
    return float(min(hi, max(1.6, k * min(grid['px'], grid['py']))))


def _ocr_margin(grid):
    """a folga da 1ª versão (0,14 da célula, no máximo 3,5 px): a leitura por OCR e o cache dela continuam com ela (o texto lido não depende da folga nova)"""
    return float(min(3.5, max(1.6, 0.14 * min(grid['px'], grid['py']))))


def grid_chips(idx, codes, x0, pitch, width, ys, height=30, per_row=8):
    """cor de cada ficha da LEGENDA quando elas formam uma grade regular (o jardim Mard: 8 fichas por linha): `codes` na ordem em que estão impressos, a primeira ficha começa em x0, o passo é `pitch`,
    cada ficha tem `width` de largura e a linha r começa em ys[r]. A cor é a mediana da faixa da direita da ficha (o código escrito fica à esquerda e a contagem no meio): dict código -> (r, g, b)"""
    import r6
    im = np.array(Image.open(r6.FILES[idx]).convert('RGB')).astype(np.float32)
    out = {}
    for i, code in enumerate(codes):
        r, k = divmod(i, per_row)
        xa = x0 + k * pitch; xb = xa + width; ya = ys[r]
        sub = im[int(ya + 8):int(ya + height - 8), int(xb - 11):int(xb - 4)].reshape(-1, 3)
        out[code] = tuple(int(round(v)) for v in np.median(sub, axis=0))
    return out


def _ink(im, grid, r, c, margin=None, thr=70.0):
    """fração de pixels do miolo da célula que se desvia da cor dominante (o código escrito): 0 = célula lisa, sem nada escrito. Pixel vermelho vivo numa célula que não é vermelha (a linha guia de 5 em 5) não conta."""
    if margin is None: margin = cell_margin(grid)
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
    return float((d > thr).mean())


def cap_graph(idx, grid, legend, name='', chips=None, fix=None, verbose=True, dbg=None, iters=4, ink_on=0.01, ink_off=0.01, split=True, force=None, ocr=True, chips_first=False, margin=None, nb_w=0.0, hole_n=0, chips_final=False):
    """gráfico com código em cada célula e legenda 'COD:n COD:n …'. Devolve as linhas de letras do kit (sem recortar nada). Cada célula é um dos códigos da legenda ou VAZIA; atribuição de custo
    mínimo (húngaro) com a capacidade de cada código = a contagem impressa e a de vazio = o resto da grade.
    `nb_w` (remessa 36; 0 = como antes): quando há mais células com tinta do que contas na legenda (marca d'água e linha guia que contam como tinta), quem sai é decidido pela vizinhança: soltar uma célula
    com tinta custa `nb_w` por vizinha (de 8) que também tem tinta, então as isoladas (linha guia, marca d'água) saem primeiro e o branco do meio da figura, que tem as 8 vizinhas, fica.
    `hole_n` (remessa 36; 0 = como antes): célula SEM tinta com `hole_n` ou mais das 4 vizinhas de lado COM tinta é conta (a conta branca cujo código a linha guia tracejada apagou): ganha tinta 1,0."""
    import r6, illus, r5
    from scipy.optimize import linear_sum_assignment
    im = np.array(Image.open(r6.FILES[idx]).convert('RGB')).astype(np.uint8)
    arr = r6.load_cells(idx, px=grid, mode=True)
    H, W, _ = arr.shape
    want = collections.OrderedDict((c, int(n)) for c, n in (t.split(':') for t in legend.split()))
    lex = list(want); total = sum(want.values()); ncell = H * W
    canon_lex = collections.defaultdict(list)
    for c in lex: canon_lex[G31.canon(c)].append(c)
    keys = [(r, c) for r in range(H) for c in range(W)]
    mg = margin if margin else cell_margin(grid)
    ink = {k: _ink(im, grid, k[0], k[1], mg) for k in keys}          # tinta = código escrito = conta; sem tinta = vazio
    if hole_n:
        on_ = {k for k in keys if ink[k] >= ink_on}
        for k in [k for k in keys if k not in on_ and sum(((k[0] + dr, k[1] + dc) in on_) for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1))) >= hole_n]: ink[k] = 1.0
    nbc = {k: sum(1 for dr in (-1, 0, 1) for dc in (-1, 0, 1) if (dr or dc) and ink.get((k[0] + dr, k[1] + dc), 0.0) >= ink_on) for k in keys} if nb_w else None
    # o OCR é a parte cara (minutos por gráfico): o texto de cada célula fica em cache, por imagem + grade + folga do OCR + limite de tinta do OCR
    import json, hashlib
    mo = _ocr_margin(grid)
    ck = f"{idx}|{grid['px']:.3f}|{grid['py']:.3f}|{grid['ox']:.2f}|{grid['oy']:.2f}|{W}x{H}|{mo:.2f}|0.012"
    cdir = os.path.join(HERE, 'out', 'r35_ocr'); os.makedirs(cdir, exist_ok=True)
    cpath = os.path.join(cdir, f'{idx}_{hashlib.md5(ck.encode()).hexdigest()[:12]}.json')
    if not ocr:          # texto pequeno demais para o OCR (células de 16 px: o código tem 7 px de altura): vale a cor das fichas da legenda, a tinta (conta x vazio) e as contagens impressas
        texts = {k: '' for k in keys}
    elif os.path.exists(cpath):
        raw = json.load(open(cpath, encoding='utf-8')); texts = {tuple(int(v) for v in kk.split(',')): t for kk, t in raw.items()}
    else:
        ink_o = {k: _ink(im, grid, k[0], k[1], mo) for k in keys}
        texts = {k: (G31.cell_text(im, grid, k[0], k[1], margin=mo) if ink_o[k] >= 0.012 else '') for k in keys}
        json.dump({f'{r},{c}': t for (r, c), t in texts.items()}, open(cpath, 'w', encoding='utf-8'), ensure_ascii=False)

    def match(t):
        ct = G31.canon(t)
        if ct in canon_lex and len(canon_lex[ct]) == 1: return canon_lex[ct][0]
        return None
    prov = {k: match(t) for k, t in texts.items()}
    lab = illus._lab(arr.astype(np.float32)).reshape(-1, 3)
    model = {}
    for code in lex:
        pts = [lab[i] for i, k in enumerate(keys) if prov[k] == code]
        if len(pts) >= 1: model[code] = np.median(np.array(pts), axis=0)
    chips = chips or {}
    for code in lex:
        if code in chips and (chips_first or code not in model): model[code] = illus._lab(np.array(chips[code], np.float32).reshape(1, 1, 3)).reshape(3)
    miss = [c for c in lex if c not in model]
    lightc = [i for i, k in enumerate(keys) if ink[k] < ink_off and arr[k].min() >= 190]
    model['.'] = np.median(lab[lightc], axis=0) if lightc else illus._lab(np.array([255, 255, 255], np.float32).reshape(1, 1, 3)).reshape(3)
    cap = dict(want); cap['.'] = ncell - total
    if cap['.'] < 0: print('  AVISO: a legenda soma mais contas do que a grade tem'); cap['.'] = 0
    names = [c for c in lex if c in model] + ['.']
    assign = None; D = None
    for it in range(iters):
        cols = []
        for c in names: cols += [c] * cap[c]
        D = np.stack([np.linalg.norm(lab - model[c], axis=1) for c in names], axis=1)
        Dc = D.copy()
        for i, k in enumerate(keys):
            pk = prov[k]
            if pk in names:
                Dc[i, :] += 5.0; Dc[i, names.index(pk)] -= 12.0
            if ink[k] >= ink_on: Dc[i, names.index('.')] += 40.0 + (nb_w * nbc[k] if nb_w else 0.0)          # tem código escrito: é conta
            elif ink[k] < ink_off:
                for j, c in enumerate(names):
                    if c != '.': Dc[i, j] += 40.0                          # nada escrito: é vazio
        if len(cols) < ncell: cols += ['.'] * (ncell - len(cols))
        elif len(cols) > ncell: cols = cols[:ncell]
        cost = np.stack([Dc[:, names.index(c)] for c in cols], axis=1)
        ri, cj_ = linear_sum_assignment(cost)
        assign = {keys[i]: cols[j] for i, j in zip(ri, cj_)}
        for c in names:
            pts = [lab[i] for i, k in enumerate(keys) if assign[k] == c]
            if pts and c != '.': model[c] = np.median(np.array(pts), axis=0)
    if chips_final:          # (remessa 37) a conta do kit de cada código vem da cor da FICHA da legenda (a cor real da conta, sem a tela da captura: o branco da conta H02 numa captura é 246 e virava D8), não da mediana das células
        for code in lex:
            if code in chips: model[code] = illus._lab(np.array(chips[code], np.float32).reshape(1, 1, 3)).reshape(3)
    got = {k: v for k, v in assign.items() if v != '.'}
    for (lin, col), code in (fix or {}).items():
        if code == '.': got.pop((lin, col), None)
        else: got[(lin, col)] = code
    cnt = collections.Counter(got.values())
    diff = [f'{c}:{cnt.get(c, 0)}/{n}' for c, n in want.items() if cnt.get(c, 0) != n]
    sus = [(k, prov[k], got.get(k, '.'), texts[k]) for k in keys if prov[k] is not None and prov[k] != got.get(k, '.')]
    inkbad = [k for k in keys if (ink[k] >= ink_on) != (k in got)]
    if verbose:
        print(f'  [{name}] {W}x{H} células; {len(got)} contas (legenda {total}); OCR certo em {sum(1 for v in prov.values() if v)} células; {len(sus)} onde o OCR leu um código e a atribuição pôs outro; '
              f'{len(inkbad)} células em que tinta e conta não coincidem; contagens ' + ('IGUAIS à legenda' if not diff else 'DIFERENTES (obtido/legenda): ' + ' '.join(diff)) + (f'; sem modelo de cor: {miss}' if miss else ''))
    letters = {code: r5.near120(G31._lab2rgb(model[code]), skin=False) for code in lex if code in model}
    import palette as PAL
    forced = {c: PAL.LETTER[k] for c, k in (force or {}).items() if c in letters}          # código do gráfico -> conta do kit decidida por regra (H1 -> D8); não entra na separação abaixo
    letters.update(forced)
    if split and letters:          # códigos distintos na mesma conta do kit: o menos frequente vai para a conta livre mais próxima (ΔE ≤ 8 e no máximo 5 pior), se a cor dele é de fato outra
        used = set(letters.values())
        byl = collections.defaultdict(list)
        for c, l in letters.items(): byl[l].append(c)
        cand = [i for i, c in enumerate(r5._A_COL) if not c.get('alias') and c['code'] != 'H1']
        labk = {c: np.array(r5.T.rgb2lab(np.array(G31._lab2rgb(model[c]), float))) for c in letters}
        todo = []
        for l, cs in byl.items():
            if len(cs) < 2: continue
            cs.sort(key=lambda c: -cnt.get(c, 0)); dom = cs[0]
            for c in cs[1:]:
                if c in forced: continue
                if float(r5._de2000(labk[dom], np.array([labk[c]]))[0]) >= 4.0: todo.append(c)
        todo.sort(key=lambda c: -cnt.get(c, 0))
        for c in todo:
            d_cur = float(r5._de2000(labk[c], r5._A_LAB[[r5._A_LET.index(letters[c])]])[0]); d = r5._de2000(labk[c], r5._A_LAB)
            for i in np.argsort(d + r5._A_EXTRA_PEN):          # as translúcidas (2026-11-17) só valem se forem claramente mais parecidas: a ordem leva a margem, a distância de cada uma continua a verdadeira
                i = int(i)
                if i not in cand: continue
                lt = r5._A_LET[i]
                if lt in used: continue
                if d[i] <= 8.0 and d[i] <= d_cur + 5.0:
                    letters[c] = lt; used.add(lt)
                break
    if dbg is not None: dbg.update(got=got, sus=sus, texts=texts, prov=prov, model=model, want=want, diff=diff, letters=letters, ink=ink, miss=miss)
    if verbose: print('    código→letra:', ' '.join(f'{c}={letters[c]}' for c in lex if c in letters))
    return [''.join(letters[got[(r, c)]] if (r, c) in got and got[(r, c)] in letters else '.' for c in range(W)) for r in range(H)]
