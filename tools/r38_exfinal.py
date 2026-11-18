"""Remessa 38 (5 imagens, 2026-11-16). Rode com a paleta de 120 cores:
   BEADPAL=120 python tools/r38_exfinal.py --idx 0-4 [--H 330]      folhas fonte | molde dos índices (tools/out/r38_a_b_N.png), sem gravar nada
   BEADPAL=120 python tools/r38_exfinal.py --all [--H 330]           converte TODOS, confere o que sai e grava data/final40_120.json (nomes únicos contra backups/pre-r38.js)
Conteúdo: folha do South Park (4 chibis, cada um com a PRÓPRIA grade), Snoopy de dinossauro e Bulbasaur de Natal (gráficos de pixel art), e os 2 Transformers (Megatron em foto de peça pronta e o
Bumblebee em gráfico de contas desenhado). Tudo no TAMANHO ORIGINAL e pela LEI DA FIDELIDADE (cada conta da imagem é UMA conta do molde: nada é tirado, ligado, preenchido nem escolhido); os Transformers
ele pediu "mais ou menos no tamanho do Optimus Prime do catálogo" (39x50, 1338 contas). Os auxiliares são os do `r37_exfinal.py`/`r35_fiel.py` (copiados aqui os 2 ajustes da fidelidade)."""
import os, sys, json, glob
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('BEADPAL', '120')
import r28_exfinal as X
from r28_exfinal import r5, r6, O, np, R, F, OUT, lg, pieces, holes
REM = 38
F[:] = sorted(glob.glob(os.path.join(os.path.dirname(HERE), 'remessas', 'remessa %d' % REM, '*.*')))          # F é a mesma lista de r6.FILES e R.F
import cv2
import g33
import tplfile
from palette import sfx


# ----------------------------------------------------------------------------- LEI DA FIDELIDADE: os 3 ajustes do g33 (os mesmos do r35_fiel.py)
def fin(rows):
    """fecha o molde NO TAMANHO ORIGINAL: só a borda vazia sai; nenhuma conta é tirada, ligada ou preenchida"""
    return O.trim(rows)


def fiel_mask(bg, near=3, min_rel=0.05, ring_ok=False, legend=True, fill=True):
    """a figura = TODA peça do que não é fundo (menos o anel de moldura e a faixa/barra de título); brancos FECHADOS dentro de uma peça continuam sendo conta (branco sobre branco) quando fill"""
    H, W = bg.shape
    n, lab, cs = g33.comps(~bg)
    cand = [c for c in cs if (ring_ok or not c['ring']) and not c['bar']] or cs
    if not cand: return np.zeros((H, W), bool)
    M = np.isin(lab, [c['k'] for c in cand])
    return g33.fill_holes(M) if fill else M


def split2(sn, M, pick, colmap=(), minde=4.0, maxde=8.0, slack=5.0):
    """como o g33.split_letters (cada cor DISTINTA do gráfico é uma conta distinta quando o kit tem outra conta parecida), mas a conta vizinha vale também quando só é usada por tons iguais ao desta cor"""
    from collections import Counter
    ys, xs = np.nonzero(M)
    cnt = Counter(tuple(int(v) for v in sn[y, x]) for y, x in zip(ys, xs))
    letter = {c: pick(c) for c in cnt}
    lab = {c: np.array(r5.T.rgb2lab(np.array(c, float))) for c in cnt}
    de = lambda a, b: float(r5._de2000(a, np.array([b]))[0])
    owners = {}
    for c, l in letter.items(): owners.setdefault(l, []).append(c)
    forced = {c for c in cnt for (rgb, tl, lt) in colmap if sum((a - b) ** 2 for a, b in zip(c, rgb)) ** 0.5 <= tl}
    cand = [i for i, c in enumerate(r5._A_COL) if not c.get('alias') and c['code'] != 'H1']          # H1 = a conta transparente: nunca (regra dele)
    todo = []
    for l, cs in owners.items():
        if len(cs) < 2: continue
        cs = sorted(cs, key=lambda c: -cnt[c]); dom = cs[0]
        for c in cs[1:]:
            if c not in forced and de(lab[dom], lab[c]) >= minde: todo.append(c)
    todo.sort(key=lambda c: -cnt[c])
    out = {}
    for c in todo:
        cur = letter[c]
        d_cur = float(r5._de2000(lab[c], r5._A_LAB[[r5._A_LET.index(cur)]])[0]); d = r5._de2000(lab[c], r5._A_LAB)
        elig = []
        for i in np.argsort(d + r5._A_EXTRA_PEN)[:8]:          # as translúcidas (2026-11-17) só valem se forem claramente mais parecidas: a ordem leva a margem, a distância de cada uma continua a verdadeira
            i = int(i)
            if i not in cand: continue
            lt = r5._A_LET[i]
            if lt == cur: continue
            own = [o for o in owners.get(lt, []) if o != c]
            if any(de(lab[c], lab[o]) >= minde for o in own): continue          # a conta é de outro tom: não serve
            elig.append((float(d[i]), lt, bool(own)))
        if not elig: continue
        best = elig[0]
        for e in elig:          # a conta que um tom igual a este já usa fica com ele (o mesmo tom numa conta só)
            if e[2] and e[0] <= best[0] + 1.0: best = e; break
        di, lt, _ = best
        if (di <= maxde and di <= d_cur + slack) or (di <= d_cur + 1.0 and cnt[c] >= 8):
            out[c] = lt; owners.setdefault(lt, []).append(c); owners[cur].remove(c)
    return out


g33.figure_mask = fiel_mask
g33.split_letters = split2


def plates_of(rows):
    return -(-max(len(x) for x in rows) // 50) * -(-len(rows) // 50)


# ----------------------------------------------------------------------------- leitura de gráficos de células quadradas
LAST = {}          # dimensões brutas e conferência da última conversão
CUR = ['']


def cover(px, py, ox, oy, W, H):
    """grade que COBRE o recorte (primeira linha em (-passo, 0]): (px, py, ox, oy) dá qualquer linha da grade; o recorte tem W x H pixels"""
    ox0 = ox - np.ceil(ox / px) * px if ox > 0 else ox
    oy0 = oy - np.ceil(oy / py) * py if oy > 0 else oy
    if ox0 <= -px: ox0 += px
    if oy0 <= -py: oy0 += py
    return dict(px=px, py=py, ox=float(ox0), oy=float(oy0), W=int(np.ceil((W - ox0) / px)), H=int(np.ceil((H - oy0) / py)))


def chart(idx, grid, box=None, thr=214, sat=12, bgcolors=(), flood=True, fill=True, ext=False, ruler=False, colmap=(), lab_tol='auto', dist=8, extra_bg=(), ring_ok=False, crop=None, drop_boxes=None, post=None, force_bg=None, force_fg=None, txtmode=False, ring=None):
    """g33.A SEM as limpezas (LEI DA FIDELIDADE): cor dominante de cada célula da grade dada (`grid` = dict px, py, ox, oy, W, H do RECORTE `box`), fundo = o que a regra manda, figura = toda peça que não é fundo.
    force_bg / force_fg = [(linha0, linha1, coluna0, coluna1)] em células do recorte (inclusive): o que a leitura automática não separa (branco sobre branco)"""
    info = {}
    arr, txt, sn = g33.prep(idx, grid, box, None, 6, 60, 20000, txtmode, dist, info, 130, lab_tol, ring)
    off = (0, 0)
    if crop is None and ext:          # só o retângulo do gráfico (pelas linhas da grade): legenda, rótulos e margem ficam fora; ext='force' vale mesmo com a grade fraca; ext=(y0, y1, x0, x1) = retângulo dado
        crop = tuple(ext) if isinstance(ext, (tuple, list)) else g33.graph_extent(idx, info['grid'], box, min_q=(0.0 if ext == 'force' else 0.6))
        info['extent'] = crop
    if crop:
        arr = arr[crop[0]:crop[1], crop[2]:crop[3]]; sn = sn[crop[0]:crop[1], crop[2]:crop[3]]; off = (crop[0], crop[2])
        if txt is not None: txt = txt[crop[0]:crop[1], crop[2]:crop[3]]
    if ruler:          # a régua numerada (e a legenda de fichas depois dela) fica fora: as células coloridas das bordas
        rb, rc = g33.ruler_bounds(arr)
        if rb != (0, arr.shape[0], 0, arr.shape[1]):
            arr = arr[rb[0]:rb[1], rb[2]:rb[3]]; sn = sn[rb[0]:rb[1], rb[2]:rb[3]]; off = (off[0] + rb[0], off[1] + rb[2])
            if txt is not None: txt = txt[rb[0]:rb[1], rb[2]:rb[3]]
            info['ruler'] = rb
    LAST['extent'] = info.get('extent'); LAST['ruler'] = info.get('ruler')
    if txt is not None and txtmode != 'force' and not g33.has_codes(arr, txt): txt = None          # sem código escrito nas células: o texto não conta
    bg = g33.background(arr, txt, thr, sat, extra_bg=extra_bg, flood=flood, bgcolors=bgcolors)
    if force_bg:
        for y0, y1, x0, x1 in force_bg: bg[y0:y1 + 1, x0:x1 + 1] = True
    if force_fg:
        for y0, y1, x0, x1 in force_fg: bg[y0:y1 + 1, x0:x1 + 1] = False
    M = g33.figure_mask(bg, 3, 0.05, ring_ok, False, fill)
    if force_bg:
        for y0, y1, x0, x1 in force_bg: M[y0:y1 + 1, x0:x1 + 1] = False
    if force_fg:
        for y0, y1, x0, x1 in force_fg: M[y0:y1 + 1, x0:x1 + 1] = True
    if drop_boxes:
        for y0, y1, x0, x1 in drop_boxes: M[y0:y1 + 1, x0:x1 + 1] = False
    rows_full = [''.join('X' if M[y, x] else '.' for x in range(M.shape[1])) for y in range(M.shape[0])]
    rows = g33.render(sn, M, colmap, False, post, False)
    LAST['raw'] = (len(rows[0]), len(rows)); LAST['n'] = sum(c != '.' for r in rows for c in r)
    LAST['grid'] = info.get('grid'); LAST['noise'] = info.get('noise'); LAST['lab_tol'] = info.get('lab_tol')
    LAST['filled'] = int((M & bg).sum())          # brancos fechados que viraram conta (branco sobre branco)
    LAST['nonbg'] = int((~bg).sum()); LAST['M'] = int(M.sum()); LAST['arr'] = arr; LAST['M_mask'] = M; LAST['bg'] = bg
    left = ~bg & ~M          # o que NÃO é fundo e ficou de fora (anel de moldura, faixa de título): tem que ser conferido
    LAST['left'] = [(int(y) + off[0], int(x) + off[1]) for y, x in zip(*np.nonzero(left))]
    LAST['enclosed_bg'] = int((g33.fill_holes(M) & ~M).sum())          # fundo FECHADO por contas que ficou vazio (vão de verdade da figura): tem que ser conferido
    LAST['colors'] = color_report(rows, arr, M)
    LAST['sn'] = sn; LAST['rows_full_offset'] = None
    ys_, xs_ = np.nonzero(M)
    if len(ys_):
        y0_, x0_ = ys_.min(), xs_.min(); snaps = {}
        for y_, x_ in zip(ys_, xs_): snaps.setdefault(tuple(int(v) for v in sn[y_, x_]), {}).setdefault(rows[y_ - y0_][x_ - x0_], 0); snaps[tuple(int(v) for v in sn[y_, x_])][rows[y_ - y0_][x_ - x0_]] += 1
        LAST['snaps'] = sorted(((c_, d_) for c_, d_ in snaps.items()), key=lambda t: -sum(t[1].values()))
    return rows


def color_report(rows, arr, M):
    """por letra do molde: (letra, código, hex do kit, nº de contas, cor média da imagem, ΔE2000 da média ao kit, maior ΔE entre um tom (>= 3 células) da imagem e a média do grupo = tons juntados)"""
    ys, xs = np.nonzero(M)
    if not len(ys): return []
    y0, x0 = ys.min(), xs.min()
    groups = {}
    for y, x in zip(ys, xs):
        groups.setdefault(rows[y - y0][x - x0], []).append(arr[y, x])
    out = []
    for ch, cols in groups.items():
        cols = np.array(cols, float); mean = cols.mean(axis=0)
        i = r5._A_LET.index(ch); c = r5._A_COL[i]
        lm = np.array(r5.T.rgb2lab(mean)); de = float(r5._de2000(lm, r5._A_LAB[[i]])[0])
        q = (cols // 12).astype(int); keys, inv, cnt = np.unique(q, axis=0, return_inverse=True, return_counts=True)
        spread = 0.0
        for k in range(len(keys)):
            if cnt[k] < 3: continue
            m = cols[inv.reshape(-1) == k].mean(axis=0)
            spread = max(spread, float(r5._de2000(np.array(r5.T.rgb2lab(m)), np.array([lm]))[0]))
        tones = []
        for k in range(len(keys)):
            if cnt[k] < 3: continue
            m = cols[inv.reshape(-1) == k].mean(axis=0)
            tones.append((tuple(int(v) for v in m), int(cnt[k]), round(float(r5._de2000(np.array(r5.T.rgb2lab(m)), r5._A_LAB[[i]])[0]), 1)))
        tones.sort(key=lambda t: -t[1])
        out.append((ch, c['code'], c['hex'], len(cols), tuple(int(v) for v in mean), round(de, 1), round(spread, 1), tones))
    out.sort(key=lambda t: -t[3])
    return out


FILES38 = list(F)


class near_chart_ctx:
    """durante o bloco `r5.near120` é `r37_graf.near_chart` (a conta do kit MAIS PARECIDA em ΔE2000, sem as travas das ilustrações; cinza de verdade só vira cinza; H1 vira D8): a cor de cada conta de
    um gráfico é a da imagem. A leitura das células continua a de sempre (cor dominante)."""
    def __enter__(self):
        import r37_graf as G
        F[:] = FILES38          # o import de r37_graf puxa módulos que mexem na lista de arquivos: volta a dos desta remessa
        if G._NEAR120 is None: G._NEAR120 = r5.near120
        self.old = r5.near120; r5.near120 = G.near_chart
        return self

    def __exit__(self, *a):
        r5.near120 = self.old


def A(idx, grid=None, box=None, **kw):
    """leitura de uma figura (ou do gráfico) com a grade dada ou medida; devolve o molde aparado"""
    def f():
        r5.SKIN_ON = False
        with near_chart_ctx():
            g = grid
            if g is None:
                g, sc = g33.auto_grid(idx, box)
                LAST['auto_score'] = sc
            raw = chart(idx, g, box, **kw)
        return fin(raw)
    return f


# ----------------------------------------------------------------------------- o que cada imagem é
NAMES = {}          # idx -> (nome, série)
K = {}              # idx -> parâmetros de A
SKIP = {}
SHEETB = {}         # folhas: idx -> [(nome, série, parâmetros de A), ...]
POST = {}
exec(open(os.path.join(HERE, 'r38_table.py'), encoding='utf-8').read())          # a tabela (NAMES, K, SKIP, SHEETB, os moldes lidos à mão dos Transformers): arquivo à parte


def build():
    cfg = []
    for idx in range(len(F)):
        if idx in SKIP: continue
        if idx in SHEETB:
            for n, sr, kw in SHEETB[idx]:
                kw2 = {k: v for k, v in kw.items() if k not in ('fn', 'src_box')}
                cfg.append((n, sr, idx, kw['fn'] if 'fn' in kw else A(idx, **kw2), 'folha', kw.get('src_box')))
            continue
        n, s = NAMES.get(idx, (f'R38 imagem {idx}', 'Genéricos'))
        k = K.get(idx, {})
        k2 = {a: b for a, b in k.items() if a not in ('fn', 'src_box')}
        cfg.append((n, s, idx, k['fn'] if 'fn' in k else A(idx, **k2), 'graf', k.get('src_box')))
    return cfg


RAW = {}
NRAW = {}
IDX = {}
INFO = {}


def run(cfg, sel=None):
    one = []; sheet = []
    for n, g, idx, fn, grp, sbox in cfg:
        if sel is not None and idx not in sel: continue
        try:
            LAST.clear(); CUR[0] = n; r = fn(); one.append((n, g, r)); RAW[n] = LAST.get('raw', (len(r[0]), len(r))); NRAW[n] = LAST.get('n'); IDX[n] = idx
            INFO[n] = {k: v for k, v in LAST.items() if k in ('grid', 'noise', 'lab_tol', 'filled', 'nonbg', 'M', 'left', 'enclosed_bg', 'colors', 'extent', 'ruler', 'auto_score', 'snaps')}
            sheet.append((f'{idx}: {n} {len(r[0])}x{len(r)} ({plates_of(r)} placa{"s" if plates_of(r) > 1 else ""})', R.source_img(idx, sbox), r))
        except Exception as e:
            import traceback; traceback.print_exc(); print('ERRO', idx, n, repr(e))
    return one, sheet


def uniq(items):
    base = os.path.join(HERE, 'backups', 'pre-r38.js')          # = o templates.js de ANTES de a remessa 38 entrar (contra o atual, os próprios moldes da remessa já existem e todos virariam "versão 2")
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


if __name__ == '__main__':
    cfg = build()
    HH = int(sys.argv[sys.argv.index('--H') + 1]) if '--H' in sys.argv else 330
    if '--idx' in sys.argv:
        a = sys.argv[sys.argv.index('--idx') + 1]
        sel = set()
        for part in a.split(','):
            lo, hi = (int(v) for v in part.split('-')) if '-' in part else (int(part), int(part))
            sel |= set(range(lo, hi + 1))
        lo, hi = min(sel), max(sel)
        one, sheet = run(cfg, sel)
        per = 10 if HH <= 260 else 6 if HH <= 340 else 3
        for k in range(0, len(sheet), per):
            R.pairsheet(sheet[k:k + per], os.path.join(OUT, f'r38_{lo}_{hi}_{k // per}.png'), H=HH)
        print(len(one), 'moldes; folhas', (len(sheet) + per - 1) // per)
        for n, g, r in one:
            i = INFO.get(n, {})
            print('  %-64s %dx%d  %d placa(s)  %d contas | grade %s | preenchidos(branco fechado) %s | fora(não fundo) %s | fundo fechado vazio %s' % (n[:64], len(r[0]), len(r), plates_of(r), sum(c != '.' for row in r for c in row), i.get('grid') and (round(float(i['grid']['px']), 2), i['grid']['W'], i['grid']['H']), i.get('filled'), len(i.get('left') or []), i.get('enclosed_bg')))
            if '--cores' in sys.argv:
                for ch, code, hx, cnt, mean, de, spread, tones in (i.get('colors') or []):
                    print('        %s %-4s %s  %4d contas  imagem~%s  ΔE(média→kit) %.1f  tons juntados até ΔE %.1f%s' % (ch, code, hx, cnt, mean, de, spread, '   <<< CONFERIR' if (de > 10 or spread > 7) else ''))
                    if spread > 7 and '--tons' in sys.argv: print('            tons:', tones[:8])
        if '--dump' in sys.argv:
            dp = sys.argv[sys.argv.index('--dump') + 1]
            json.dump([[n, g, r, RAW[n]] for n, g, r in one], open(dp, 'w', encoding='utf-8'), ensure_ascii=False)
    elif '--all' in sys.argv:
        one, sheet = run(cfg)
        multi = [(n, (len(r[0]), len(r)), plates_of(r)) for n, g, r in one if plates_of(r) > 1]
        print(len(one), 'moldes (tamanho ORIGINAL, nada reduzido); de mais de 1 placa:')
        for m in multi: print('  ', m)
        items = uniq(one)
        out = []
        for it in items:
            r = it[2]; p = plates_of(r)
            out.append(it + [{'plates': p}] if p > 1 else it)
        json.dump([[n0, IDX[n0], list(RAW[n0]), NRAW[n0], g0, [len(r0[0]), len(r0)]] for (n0, g0, r0) in one], open(os.path.join(OUT, 'r38_all_dump.json'), 'w', encoding='utf-8'), ensure_ascii=False)
        pth = os.path.join(HERE, 'data', 'final40' + sfx() + '.json')
        json.dump(out, open(pth, 'w', encoding='utf-8'), ensure_ascii=False)
        print('gravado', pth)
