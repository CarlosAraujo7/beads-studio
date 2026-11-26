"""Remessa 37: leitura de gráficos de contas SEM legenda de contagens legível (a legenda é um borrão de JPEG): `free_graph` (rosa azul com borboleta, 73x103; rosa em chamas 拼豆喵酱, 104 colunas).
Sem as contagens por código não dá para usar o húngaro com capacidades (r35_graf.cap_graph). O que vale é a evidência de cada célula, conferida olhando:
  1. QUAIS células são conta: `G36._tmpl_map` (célula colorida ou escura = conta; célula pálida só se o texto escrito casa com o código impresso; a marca d'água não casa);
  2. a COR de cada conta: a cor dominante da célula (`r6.load_cells(mode=True)`, que ignora o texto escrito) classificada na ficha mais parecida da legenda (Lab); fichas = a cor lida na legenda ou os
     centros achados por k-means nas próprias contas;
  3. contas BRANCAS (H01 transparente e H02 branca, que têm a mesma cor de preenchimento na captura): separadas pelo formato do código escrito (k-means de 2 grupos das janelas em cinza); o grupo cujas
     células ficam mais cercadas por contas é a H02 (os brilhos de dentro da figura) e o outro é a H01 (o halo): a legenda não deixa conferir a contagem de cada uma;
  4. código -> conta do kit: `r5.near120` da cor mediana do grupo (H01 vira D8 e a H02 H2 por regra)."""
import os, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image
import r36_graf as G36


def free_graph(idx, grid, tmpl=None, centers=None, whites=None, force=None, k_extra=0, verbose=True, name='', fixcells=None, drop=None, dbg=None, ink=None, white_ocr=False, gain=1.0, refine=True, space='lab'):
    """idx = índice da imagem (r6.FILES); grid = dict(px, py, ox, oy, W, H); tmpl = parâmetros de G36._tmpl_map (sat, lum, dmin, dstrong, nthr, dil); centers = {código: (r, g, b)} das fichas coloridas
    da legenda (None = k-means de `k_extra` grupos); whites = ('H01', 'H02') quando há contas brancas com o código escrito; force = {código: código do kit}; fixcells = {(linha, coluna) 0-based: código};
    drop = células (linha, coluna) 0-based que NÃO são conta (decidido olhando). Devolve as linhas de letras do kit."""
    import r6, r5, illus, palette as PAL
    import r31_graf as G31
    im = np.array(Image.open(r6.FILES[idx]).convert('RGB'))
    H, W = grid['H'], grid['W']
    if ink is not None:          # pertinência por uma função de tinta de r36_graf.make_ink (ex.: mode='sat': colorida OU com o código escrito)
        f_ink = G36.make_ink(**ink)
        mask = np.array([[f_ink(im, grid, r, c) >= 0.01 for c in range(W)] for r in range(H)])
    else:
        mask = G36._tmpl_map(im, grid, tmpl.get('sat', 40), tmpl.get('lum', 130), tmpl.get('dmin', 60), tmpl.get('dstrong', 250), tmpl.get('nthr', 0.55), tmpl.get('dil', 3)).copy()
    for (r, c) in (drop or []): mask[r, c] = False
    arr = r6.load_cells(idx, px=grid, mode=True).astype(np.float32)
    lab_ = (lambda a: np.asarray(a, np.float32).reshape(-1, 3)) if space == 'rgb' else (lambda a: illus._lab(np.asarray(a, np.float32).reshape(-1, 1, 3)).reshape(-1, 3))          # espaço da comparação de cores (o C05 e o C06 só se separam pelo vermelho: em Lab ficam a 6,5 dos dois)
    cells = [(r, c) for r in range(H) for c in range(W) if mask[r, c]]
    code_of = {}
    white = {}
    for (r, c) in cells:
        v = arr[r, c]
        if whites and v.max() - v.min() <= 40 and v.mean() > 190: white[(r, c)] = v
    colored = [k for k in cells if k not in white]
    if centers is None:
        from scipy.cluster.vq import kmeans2
        L = lab_(np.array([arr[k] for k in colored]))
        cent, lab = kmeans2(L, k_extra, minit='++', seed=1)
        names = [f'g{i}' for i in range(k_extra)]
        cl = {n: cent[i] for i, n in enumerate(names)}
    else:
        names = [c for c in centers if c not in (whites or ())]
        # `gain`: as células da captura são mais claras que as fichas da legenda por um fator quase constante (gráfico 6: 1,17: C02 (153,212,215) na ficha e (176,242,243) nas células); a cor esperada de cada
        # código nas células é a da ficha vezes o ganho
        cl = {n: lab_(np.clip(np.array(centers[n], float) * gain, 0, 255))[0] for n in names}
    Lc = lab_(np.array([arr[k] for k in colored]))
    for i, k in enumerate(colored):
        code_of[k] = min(names, key=lambda n: float(np.linalg.norm(Lc[i] - cl[n])))
    # os centros se refazem com as próprias células (mediana), duas voltas (`refine=False` deixa os centros da legenda: o C05 e o C06 do gráfico 6 só se separam pelo vermelho, 12 células contra 98)
    for _ in range(2 if refine else 0):
        for n in names:
            pts = [Lc[i] for i, k in enumerate(colored) if code_of[k] == n]
            if pts: cl[n] = np.median(np.array(pts), axis=0)
        for i, k in enumerate(colored): code_of[k] = min(names, key=lambda n: float(np.linalg.norm(Lc[i] - cl[n])))
    if whites and white:
        h02 = None
        if white_ocr:
            import json, r35_graf as GF
            mo = GF._ocr_margin(grid)
            cdir = os.path.join(HERE, 'out', 'r37_ocr'); os.makedirs(cdir, exist_ok=True)
            cpath = os.path.join(cdir, f'{idx}_free_{grid["px"]:.2f}_{grid["ox"]:.1f}_{grid["oy"]:.1f}.json')
            if os.path.exists(cpath): texts = {tuple(int(v) for v in kk.split(',')): t for kk, t in json.load(open(cpath, encoding='utf-8')).items()}
            else:
                texts = {k: G31.cell_text(im, grid, k[0], k[1], margin=mo) for k in white}
                json.dump({f'{r},{c}': t for (r, c), t in texts.items()}, open(cpath, 'w', encoding='utf-8'), ensure_ascii=False)
            h02 = split_whites(im, grid, set(cells), list(white), texts, codes=whites, verbose=verbose, name=name)
        if h02 is None:
            # sem células lidas pelo OCR (o texto de 7 px da captura é um borrão) e sem a contagem da legenda: vale só o indício espacial que o gráfico 5 confirmou (11 de 11 H02 lidas pelo OCR
            # estão cercadas por contas; só 8% das H01): a branca CERCADA por contas (nenhum dos 8 vizinhos é vazio) é a H02 (o brilho de dentro da figura) e a que dá para o fundo é a H01 (o halo)
            beads = set(cells)

            def enclosed(q):
                r, c = q
                return all(((r + dr, c + dc) in beads) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if (dr or dc) and 0 <= r + dr < H and 0 <= c + dc < W)
            h02 = {q for q in white if enclosed(q)}
            if verbose: print(f'    AVISO {name}: H01 x H02 separadas só pelo indício espacial (cercada por contas = H02): a legenda e o código escrito não se leem; ~50 brancas podem estar trocadas')
        for k in white: code_of[k] = whites[1] if k in h02 else whites[0]
        if verbose: print(f'    brancas: {len(white)} ({whites[0]} {sum(1 for k in white if code_of[k] == whites[0])}, {whites[1]} {sum(1 for k in white if code_of[k] == whites[1])})')
    for k, v in (fixcells or {}).items(): code_of[k] = v
    cnt = collections.Counter(code_of.values())
    force = dict({'H1': 'D8', 'H01': 'D8', 'H02': 'H2'} if whites else {}, **(force or {}))
    letters = {}
    for code in cnt:
        if code in force: letters[code] = PAL.LETTER[force[code]]
        elif centers is not None and code in centers: letters[code] = r5.near120(tuple(int(v) for v in centers[code]), skin=False)          # a cor da ficha da legenda = a cor real da conta
        else:
            pts = [arr[k] for k in code_of if code_of[k] == code]
            letters[code] = r5.near120(tuple(int(v) for v in np.median(np.array(pts), axis=0)), skin=False)
    if verbose:
        print(f'  [{name}] {W}x{H} células; {len(code_of)} contas; por código: ' + ' '.join(f'{c}:{n}' for c, n in sorted(cnt.items())))
        print('    código→letra:', ' '.join(f'{c}={letters[c]}' for c in sorted(cnt)))
    if dbg is not None: dbg.update(code_of=code_of, mask=mask, arr=arr, letters=letters, cl=cl)
    return [''.join(letters[code_of[(r, c)]] if (r, c) in code_of else '.' for c in range(W)) for r in range(H)]


def split_whites(im, grid, beads, whites, texts, codes=('H01', 'H02'), n=13, verbose=True, name='', want02=None):
    """(remessa 37) separa as contas BRANCAS H01 (transparente) e H02 (branca): na captura as duas têm o mesmo preenchimento e só o código escrito muda (o último caractere, 1 ou 2). Dois indícios independentes:
      (a) o formato do último caractere: janela n×n em cinza ao redor da célula, região das linhas 3 a 9 e colunas 8 a 12 (o 'H0' fica à esquerda); modelos = médias das células que o OCR leu com certeza
          como 'H01' e como 'H02' (`texts`); escore = (janela - ponto médio dos modelos) · (modelo H02 - modelo H01), no melhor deslocamento de ±1 px; escore > 0 = parece 'H02'
          (leave-one-out nas células lidas pelo OCR: 120 de 123 no gráfico 5);
      (b) a H02 é o brilho de DENTRO da figura: a conta fica cercada por contas (nenhum dos 8 vizinhos é vazio); nas células lidas pelo OCR, 11 de 11 H02 e só 9 de 112 H01 estão cercadas.
    H02 = (a) e (b). No gráfico 5 isso dá EXATAMENTE as 62 da legenda. `beads` = conjunto (linha, coluna) de todas as contas; `whites` = células brancas a separar; devolve o conjunto das H02 (None se faltam células lidas)."""
    import r31_graf as G31
    gray = (im[..., 0] * 0.299 + im[..., 1] * 0.587 + im[..., 2] * 0.114).astype(float)
    H, W = grid['H'], grid['W']

    def crop(q, dx=0, dy=0):
        cx = grid['ox'] + (q[1] + 0.5) * grid['px'] + dx; cy = grid['oy'] + (q[0] + 0.5) * grid['py'] + dy
        x0 = int(round(cx - n / 2)); y0 = int(round(cy - n / 2)); return gray[y0:y0 + n, x0:x0 + n]

    def region(q, dx=0, dy=0):
        a = crop(q, dx, dy)
        return (255.0 - a)[3:10, 8:13] if a.shape == (n, n) else None
    c01, c02 = G31.canon(codes[0]), G31.canon(codes[1])
    lab01 = [q for q in whites if G31.canon(texts.get(q, '')) == c01 and region(q) is not None]
    lab02 = [q for q in whites if G31.canon(texts.get(q, '')) == c02 and region(q) is not None]
    if verbose: print(f'    brancas {name}: {len(whites)}; lidas pelo OCR: {codes[0]} {len(lab01)}, {codes[1]} {len(lab02)}')
    if len(lab01) < 8 or len(lab02) < 3: return None
    R01 = np.mean([region(q) for q in lab01], axis=0); R02 = np.mean([region(q) for q in lab02], axis=0)

    def score(q, M1, M2):
        w = M2 - M1; mid = (M1 + M2) / 2; best = None
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                f = region(q, dx, dy)
                if f is None: continue
                cs = float((f * M2).sum() / (np.linalg.norm(f) * np.linalg.norm(M2) + 1e-9))
                if best is None or cs > best[0]: best = (cs, f)
        return float(((best[1] - mid) * w).sum()) if best else 0.0
    ok = 0
    for q in lab01: ok += score(q, np.mean([region(p) for p in lab01 if p != q], axis=0), R02) < 0
    for q in lab02: ok += score(q, R01, np.mean([region(p) for p in lab02 if p != q], axis=0)) > 0
    if verbose: print(f'    leave-one-out nas células lidas: {ok} de {len(lab01) + len(lab02)}')

    def enclosed(q):
        r, c = q
        return all(((r + dr, c + dc) in beads) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if (dr or dc) and 0 <= r + dr < H and 0 <= c + dc < W)
    sc = {q: score(q, R01, R02) for q in whites}
    h02 = {q for q in whites if enclosed(q) and sc[q] > 0}
    if verbose: print(f'    {codes[1]} = cercada por contas e escore > 0: {len(h02)} (escore > 0 em {sum(1 for v in sc.values() if v > 0)}; cercadas {sum(1 for q in whites if enclosed(q))})')
    if want02 is not None and len(h02) != want02:          # a contagem impressa na legenda decide o empate: ficam as `want02` de maior escore (primeiro as cercadas, depois as demais)
        rank = sorted(whites, key=lambda q: (enclosed(q) and sc[q] > 0, enclosed(q), sc[q]), reverse=True)
        if verbose: print(f'    {codes[1]}: {len(h02)} pelo critério, {want02} na legenda: ficam as {want02} de maior escore')
        h02 = set(rank[:want02])
    return h02


def refine_cap_whites(idx, grid, dbg, whites, want=None, verbose=True, name=''):
    """depois de cap_graph (com dbg): refaz as linhas separando as brancas H01/H02 por `split_whites` (o húngaro enche as cápsulas das duas com brancas quaisquer, porque as duas têm a mesma cor)"""
    import r6
    im = np.array(Image.open(r6.FILES[idx]).convert('RGB'))
    got = dict(dbg['got']); letters = dbg['letters']
    wc = [q for q, code in got.items() if code in whites]
    h02 = split_whites(im, grid, set(got), wc, dbg['texts'], codes=whites, verbose=verbose, name=name, want02=(want or {}).get(whites[1]))
    if h02 is None: return None
    for q in wc: got[q] = whites[1] if q in h02 else whites[0]
    if verbose:
        n1 = sum(1 for q in wc if got[q] == whites[0]); n2 = len(wc) - n1
        print(f'    {whites[0]} {n1}{"/" + str(want[whites[0]]) if want else ""} {whites[1]} {n2}{"/" + str(want[whites[1]]) if want else ""}')
    H, W = grid['H'], grid['W']
    return [''.join(letters[got[(r, c)]] if (r, c) in got and got[(r, c)] in letters else '.' for c in range(W)) for r in range(H)]


_PLAIN = {}


def near_plain(rgb, allowed=None, dark=False, skin=None):
    """(remessa 37) a conta do kit MAIS PARECIDA (ΔE2000), sem as travas das ilustrações do `r5.near120` (quase preto -> H7, vermelho escuro -> F8, pele, amarelo vivo): nos gráficos a cor de cada código é a
    da legenda e a LEI DA FIDELIDADE manda a conta do kit mais próxima. A regra do preto mandava o vinho escuro do gráfico (78,34,30) para o H7 quando o G8 do kit (85,43,36) está a ΔE 2,8, e o tijolo
    (134,52,48) para o F8 vivo (ΔE 14,5) quando o F11 do kit está a 5,7. Fica o que não é regra de cor: contas alias (hoje só o H12; o B12 deixou de ser alias em 2026-11-26) nunca são escolhidas, cinza de verdade (croma < 7) só vira cinza
    e o H1 transparente vira D8 (pedido dele)."""
    import r5
    k = tuple(int(round(v / 2.0)) for v in rgb)
    if k in _PLAIN: return _PLAIN[k]
    l = np.array(r5.T.rgb2lab(np.array(rgb, float)))
    d = r5._de2000(l, r5._A_LAB) - r5._A_BASE * 1.0 + r5._A_EXTRA_PEN          # + a margem das translúcidas (2026-11-17): só entram quando são CLARAMENTE mais parecidas que as 120
    d = np.where(r5._A_ALIAS, 1e9, d)
    if np.hypot(l[1], l[2]) < 7: d = np.where(r5._A_NEUTRAL, d, 1e9)
    out = r5._A_LET[int(np.argmin(d))]; out = r5._REDIRECT_LET.get(out, out)
    _PLAIN[k] = out
    return out


_NEAR120 = None


def near_chart(rgb, allowed=None, dark=False, skin=None):
    """(remessa 37) `r5.near120` (com as travas que ele aprovou: vermelho vivo -> F5, vermelho escuro e saturado -> F8, quase preto -> H7) CORRIGIDO onde a trava escolhe uma conta muito pior que a mais parecida:
    se a conta da trava está a mais de 6 ΔE2000 além da conta mais próxima (`near_plain`), vale a mais próxima. Pega o vinho escuro (78,34,30) que a trava do preto mandava para o H7 quando o G8 do kit está a
    ΔE 2,8 e o tijolo (134,52,48) que a trava do vermelho escuro mandava para o F8 vivo (ΔE 14,5) quando o F11 do kit está a 5,7; o carmim (166,20,40), em que as duas escolhas ficam a menos de 6, continua
    como estava (o F5 ou o F8, não o marrom)."""
    import r5
    g = _NEAR120(rgb, allowed=allowed, dark=dark, skin=skin)
    p = near_plain(rgb)
    if g == p: return g
    l = np.array(r5.T.rgb2lab(np.array(rgb, float)))
    dg = float(r5._de2000(l, r5._A_LAB[[r5._A_LET.index(g)]])[0]); dp = float(r5._de2000(l, r5._A_LAB[[r5._A_LET.index(p)]])[0])
    return p if dg - dp > 6.0 else g


def ring_cells(idx, grid, m1=0.14, m2=0.32):
    """(remessa 37) a cor de preenchimento de cada célula pelo ANEL de fora do miolo (de `m1` a `m2` da célula, a partir da borda), mediana: o código escrito fica no centro e a cor MAIS COMUM (`mode=True` do
    r6.load_cells) de uma conta pálida com o código em negrito é a do próprio texto (a H8 do gráfico 1 virava um cinza escuro (83,82,80), o húngaro a punha no G17 e saía uma conta PRETA nas pétalas)."""
    import r6
    im = np.array(Image.open(r6.FILES[idx]).convert('RGB'))
    H, W = grid['H'], grid['W']; px, py = grid['px'], grid['py']
    out = np.zeros((H, W, 3), np.uint8)
    for r in range(H):
        for c in range(W):
            x0 = grid['ox'] + c * px; y0 = grid['oy'] + r * py
            xa, xb, ya, yb = int(round(x0 + m1 * px)), int(round(x0 + px - m1 * px)), int(round(y0 + m1 * py)), int(round(y0 + py - m1 * py))
            if yb <= ya or xb <= xa or ya < 0 or xa < 0 or yb > im.shape[0] or xb > im.shape[1]:
                continue
            sub = im[ya:yb, xa:xb]
            msk = np.ones(sub.shape[:2], bool)
            xi, xj, yi, yj = int(round(x0 + m2 * px)) - xa, int(round(x0 + px - m2 * px)) - xa, int(round(y0 + m2 * py)) - ya, int(round(y0 + py - m2 * py)) - ya
            if xj > xi and yj > yi: msk[max(0, yi):max(0, yj), max(0, xi):max(0, xj)] = False
            out[r, c] = np.median(sub[msk].reshape(-1, 3), axis=0) if msk.any() else np.median(sub.reshape(-1, 3), axis=0)
    return out


class plain_nearest:
    """with plain_nearest(): ... = durante o bloco (1) `r5.near120` é `near_chart` e (2) `r6.load_cells(idx, px=grade, mode=True)` devolve a cor do ANEL de cada célula (`ring_cells`)"""
    def __enter__(self):
        import r5, r6
        global _NEAR120
        self.old = r5.near120; self.old_load = r6.load_cells
        if _NEAR120 is None: _NEAR120 = self.old
        r5.near120 = near_chart
        orig = self.old_load

        def load(idx, px=None, mode=False, **kw):
            if isinstance(px, dict) and mode and 'W' in px and 'H' in px and 'px' in px: return ring_cells(idx, px)
            return orig(idx, px=px, mode=mode, **kw)
        r6.load_cells = load
        return self

    def __exit__(self, *a):
        import r5, r6
        r5.near120 = self.old; r6.load_cells = self.old_load
