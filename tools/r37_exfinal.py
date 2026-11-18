"""Remessa 37 (8 imagens, 2026-11-15). Rode com a paleta de 120 cores:
   BEADPAL=120 python tools/r37_exfinal.py --idx 0-7 [--H 330]      folhas fonte | molde dos índices (tools/out/r37_a_b_N.png), sem gravar nada
   BEADPAL=120 python tools/r37_exfinal.py --all [--H 330]           converte TODOS, confere o que sai e grava data/final39_120.json (nomes únicos contra backups/pre-r37.js)
Tudo é gráfico de contas (rosas) de apps de gráfico Mard com o código escrito em cada conta: cópia 100% FIEL, conta por conta, NO TAMANHO ORIGINAL, pela LEI DA FIDELIDADE (nada de tirar conta solta nem
descartar peça separada, as estrelinhas das rosas são contas). É o `r36_exfinal.py` (mesmos auxiliares: r35_graf.cap_graph, r36_graf); o que cada imagem pede está em `r37_table.py`."""
import os, sys, json, glob
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('BEADPAL', '120')
import r28_exfinal as X
from r28_exfinal import r5, r6, O, np, R, F, OUT, lg, pieces, holes
F[:] = sorted(glob.glob(os.path.join(os.path.dirname(HERE), 'remessas', 'remessa 37', '*.*')))          # F é a mesma lista de r6.FILES e R.F
import g33
import loose
import tplfile
from palette import sfx


def fin(rows):
    """fecha o molde NO TAMANHO ORIGINAL: sem bordas vazias e sem contas soltas (regra 0); NÃO reduz para 1 placa (regra dele de 2026-11-13)"""
    return O.trim(rows)          # REGRA DELE (2026-11-14): fiel por completo = cada conta da imagem é uma conta do molde: NADA de tirar conta solta, ligar peça nem preencher vão (antes: loose.fix_loose)


def plates_of(rows):
    return -(-max(len(x) for x in rows) // 50) * -(-len(rows) // 50)


# ----------------------------------------------------------------------------- o que cada imagem é
# NAMES[idx] = (nome, série/categoria); K[idx] = parâmetros de g33.A; SKIP[idx] = motivo; SHEET[idx] = ([(nome, série), ...] na ordem de leitura, parâmetros de g33.figures)
NAMES = {}
K = {}
SKIP = {}
SHEET = {}
PER = {}
SHEETB = {}          # folhas com as caixas (em pixels) escritas à mão: SHEETB[idx] = [(nome, série, (x0, y0, x1, y1), parâmetros de g33.A), ...]
POST = {}            # nome -> função rows -> rows aplicada depois de g33.A (tirar régua, retocar à mão o que a conferência pedir)
MULTI = {}           # idx -> [(nome, série, caixa em células (linha0, linha1, coluna0, coluna1, inclusive), parâmetros extras), ...]: objetos de um gráfico só lido de uma vez (Q)

LAST = {}          # dimensões brutas da última conversão: o relatório confere com o cabeçalho impresso, quando há
CUR = ['']         # nome do molde em conversão (para as mensagens do OCR)
CLEANED = {}


class cleaned:
    """durante o `with`, a imagem idx de r6.FILES é uma cópia LIMPA (clean(imagem RGB) -> imagem RGB): g33, r6.load_cells e o r35_graf leem a limpa; ao sair volta a original"""
    def __init__(self, idx, clean):
        self.idx, self.clean = idx, clean

    def __enter__(self):
        from PIL import Image
        if self.clean is None: return self
        self.old = F[self.idx]
        d = os.path.join(OUT, 'r37_clean'); os.makedirs(d, exist_ok=True)
        p = os.path.join(d, f'{self.idx}.png')
        im = np.array(Image.open(self.old).convert('RGB'))
        Image.fromarray(self.clean(im)).save(p)
        F[self.idx] = p
        return self

    def __exit__(self, *a):
        if self.clean is not None: F[self.idx] = self.old


def pix_all(idx, bgcolors=(), thr=256, **_ignorados):
    """pixel art: TODAS as células que não são fundo viram conta, sem escolher a 'maior peça' nem descartar o que está solto (a bola do Kiko, o buquê do Girafales…): o g33.figure_mask tirava peças separadas"""
    info = {}
    arr, txt, sn = g33.prep(idx, None, None, None, 6, 60, 9000, False, 8, info, 130, 'auto')
    if bgcolors == 'auto':          # os cinzas do fundo = as cores que mais aparecem na BORDA da grade (a grade tem 2 ou 3 tons de cinza e cada imagem tem os seus; só as colunas da ESQUERDA e da DIREITA: embaixo a borda do papel da captura é um cinza mais escuro que se confunde com o cinza-claro das contas)
        H, W, _ = arr.shape
        ring = [arr[y, x] for y in range(H) for x in (0, W - 1) if 190 <= arr[y, x].min() <= 240 and arr[y, x].max() - arr[y, x].min() <= 12]          # só cinza claro e liso: o preto, o branco e as cores da figura que encostam na borda não são fundo
        from collections import Counter
        cnt = Counter(tuple((np.array(c) // 6).astype(int)) for c in ring)
        bgcolors = []
        for k, n in cnt.most_common():
            if n < 0.04 * len(ring): break
            sel = np.array([c for c in ring if tuple((np.array(c) // 6).astype(int)) == k])
            bgcolors.append((tuple(np.median(sel, axis=0)), 12))
    bg = g33.background(arr, None, thr, 12, flood=False, bgcolors=bgcolors)
    return g33.render(sn, ~bg, (), False, None, False)


def A_raw(idx, post=None, legend=None, chips=None, fixc=None, force=None, grid=None, ocr=True, chips_first=False, capkw=None, clean=None, ink=None, allcomp=False, free=None, whites=None, **kw):
    """g33.A (cor dominante de cada célula) ou, com `legend` ('COD:n …', a legenda impressa no gráfico), a leitura por OCR + húngaro de r35_graf.cap_graph, que fecha EXATAMENTE as contagens da legenda;
    `force` = {código do gráfico: código do kit} (H1 do gráfico, a conta transparente, é sempre D8); `grid` = a grade das contas dada à mão (dict px, py, ox, oy, W, H na imagem INTEIRA) quando o g33 não a acha;
    devolve as linhas BRUTAS (sem aparar nem ligar contas soltas)"""
    kw.setdefault('lab_tol', 'auto')          # fusão de tons por densidade, só quando a fonte é ruidosa (JPEG, imagem esticada); fonte limpa não muda
    def f():
        r5.SKIN_ON = False
        import r36_graf as G36
        spec = dict(ink) if ink else None
        if spec and spec.pop('lines', False):          # a máscara das linhas guia tracejadas sai da imagem ORIGINAL (a limpeza fora do casco apaga os pedaços delas)
            from PIL import Image
            spec['mask'] = G36.line_mask(np.array(Image.open(F[idx]).convert('RGB')))
        import r37_graf as G37p
        with cleaned(idx, clean), G36.ink_mode(spec), G37p.plain_nearest():          # a conta do kit mais parecida (sem as travas das ilustrações)
            if free is not None:          # (remessa 37) gráfico sem legenda de contagens legível: r37_graf.free_graph (cada célula pela própria cor e pelo formato do código)
                import r37_graf as G37
                raw = G37.free_graph(idx, grid, name=CUR[0], **free)
            elif legend:
                import r35_graf as GF
                if grid is None:
                    gk = {k: v for k, v in kw.items() if k not in ('box', 'lab_tol')}
                    g = GF.graph_grid(idx, kw.get('box'), **gk)
                else: g = grid
                ch = chips(idx) if callable(chips) else chips          # chips pode ser uma função (imagem -> {código: RGB}) que lê as fichas da legenda
                dbg = {} if whites else None
                raw = GF.cap_graph(idx, g, legend, name=CUR[0], chips=ch, fix=fixc, force=dict({'H1': 'D8', 'H01': 'D8'}, **(force or {})), ocr=ocr, chips_first=chips_first, dbg=dbg, chips_final=bool(ch), **(capkw or {}))
                if whites:          # (remessa 37) contas brancas H01 x H02: formato do último caractere + cercada por contas (r37_graf.split_whites)
                    import r37_graf as G37
                    r2 = G37.refine_cap_whites(idx, g, dbg, whites, want=dbg['want'], name=CUR[0])
                    if r2 is not None: raw = r2
            elif allcomp:
                raw = pix_all(idx, **kw)
            else:
                raw = g33.A(idx, **kw)
        if post: raw = post(raw)
        return raw
    return f


def A(idx, **kw):
    raw_f = A_raw(idx, **kw)
    def f():
        raw = raw_f()
        LAST['raw'] = (len(raw[0]), len(raw)); LAST['n'] = sum(c != '.' for r in raw for c in r)
        return fin(raw)
    return f


_Q = {}


def auto_boxes(rows, dil=1, min_cells=12):
    """os objetos de um gráfico lido inteiro: peças ligadas (com folga de `dil` células), na ordem de leitura (faixas de 12 linhas, da esquerda para a direita); cada uma = (linha0, linha1, coluna0, coluna1)"""
    import scipy.ndimage as ndi
    m = np.array([[c != '.' for c in r] for r in rows])
    lab, n = ndi.label(ndi.binary_dilation(m, structure=np.ones((3, 3)), iterations=dil), structure=np.ones((3, 3)))
    out = []
    for i in range(1, n + 1):
        ys, xs = np.nonzero((lab == i) & m)
        if len(ys) >= min_cells: out.append((int(ys.min()), int(ys.max()), int(xs.min()), int(xs.max())))
    out.sort(key=lambda b: (b[0] // 12, b[2]))
    return out


def Q(idx, k, boxes, **kw):
    """o k-ésimo objeto de um gráfico com VÁRIOS objetos e UMA legenda: o gráfico inteiro é lido uma vez só (as contagens da legenda fecham) e cada objeto é recortado por `boxes[k]` = (linha0, linha1,
    coluna0, coluna1) em células do gráfico inteiro, inclusive; `boxes[k]` None = o k-ésimo objeto achado por auto_boxes"""
    raw_f = A_raw(idx, **kw)
    def f():
        if idx not in _Q: _Q[idx] = raw_f()
        b = boxes[k] if boxes[k] is not None else auto_boxes(_Q[idx])[k]
        y0, y1, x0, x1 = b
        sub = [row[x0:x1 + 1] for row in _Q[idx][y0:y1 + 1]]
        LAST['raw'] = (len(sub[0]), len(sub)); LAST['n'] = sum(c != '.' for r in sub for c in r)
        return fin(sub)
    return f


_FIG = {}
_TILES = {}


def T(idx, k, tkw=None, post=None, **kw):
    """o k-ésimo ladrilho de uma folha: caixa achada por g33.figures (parâmetros tkw), convertido pela PRÓPRIA grade da caixa (g33.A com box=); kw vai para g33.A"""
    def f():
        r5.SKIN_ON = False
        key = (idx, repr(sorted((tkw or {}).items())))
        if key not in _TILES: _TILES[key] = g33.tile_boxes(idx, **(tkw or {}))
        raw = g33.A(idx, box=_TILES[key][k], **kw)
        if post: raw = post(raw)
        LAST['raw'] = (len(raw[0]), len(raw)); LAST['n'] = sum(c != '.' for r in raw for c in r)
        return fin(raw)
    return f


def S(idx, k, **kw):
    """a k-ésima figura de uma folha (g33.figures, em ordem de leitura)"""
    kw.setdefault('lab_tol', 'auto')
    def f():
        r5.SKIN_ON = False
        key = (idx, repr(sorted(kw.items())))
        if key not in _FIG: _FIG[key] = g33.figures(idx, **kw)
        raw = _FIG[key][k]
        LAST['raw'] = (len(raw[0]), len(raw)); LAST['n'] = sum(c != '.' for r in raw for c in r)
        return fin(raw)
    return f


def build():
    cfg = []
    for idx in range(len(F)):
        if idx in MULTI:
            for k, (n, sr, bx, kw) in enumerate(MULTI[idx]):
                allkw = dict(MULTI_KW.get(idx, {}), **kw)
                cfg.append((n, sr, idx, Q(idx, k, [b[2] for b in MULTI[idx]], **allkw), 'folha'))
            continue
        if idx in SHEETB:
            for n, sr, bx, kw in SHEETB[idx]:
                cfg.append((n, sr, idx, A(idx, box=bx, **dict(kw, **PER.get(n, {}))), 'folha')); BOX[n] = bx
            continue
        if idx in SKIP: continue
        if idx in SHEET:
            nomes, kw = SHEET[idx][:2]
            ak = SHEET[idx][2] if len(SHEET[idx]) > 2 else None          # 3º item: parâmetros de g33.A por ladrilho (modo ladrilhos)
            for k, (n, s) in enumerate(nomes):
                if not n: continue
                if ak is not None: cfg.append((n, s, idx, T(idx, k, kw, **(ak.get(k, ak.get('all', {})) if isinstance(ak, dict) else {})), 'folha'))
                else: cfg.append((n, s, idx, S(idx, k, **kw), 'folha'))
            continue
        n, s = NAMES.get(idx, (f'R37 imagem {idx}', 'Genéricos'))
        cfg.append((n, s, idx, A(idx, **K.get(idx, {})), 'graf'))
    return cfg


MULTI_KW = {}          # idx -> parâmetros de A_raw comuns a todos os objetos do gráfico (legenda, grade, chips…)
exec(open(os.path.join(HERE, 'r37_table.py'), encoding='utf-8').read())          # a tabela (NAMES, K, SKIP, SHEET, MULTI): arquivo à parte, fácil de editar


BOX = {}          # nome -> caixa de origem (para a folha de conferência mostrar só o recorte)
RAW = {}          # nome -> (largura, altura) bruta
NRAW = {}         # nome -> nº de contas
IDX = {}          # nome -> índice da imagem de origem


def run(cfg, sel=None):
    one = []; sheet = []
    for n, g, idx, fn, grp in cfg:
        if sel is not None and idx not in sel: continue
        try:
            LAST.clear(); CUR[0] = n; r = fn(); one.append((n, g, r)); RAW[n] = LAST.get('raw', (len(r[0]), len(r))); NRAW[n] = LAST.get('n'); IDX[n] = idx
            sheet.append((f'{idx}: {n} {len(r[0])}x{len(r)} ({plates_of(r)} placa{"s" if plates_of(r) > 1 else ""})', R.source_img(idx, BOX.get(n)), r))
        except Exception as e:
            import traceback; traceback.print_exc(); print('ERRO', idx, n, repr(e))
    return one, sheet


def uniq(items):
    base = os.path.join(HERE, 'backups', 'pre-r37.js')          # = o templates.js de ANTES de a remessa 37 entrar (contra o atual, os próprios moldes da remessa já existem e todos virariam "versão 2")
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


def fig_preview(idx, kw):
    """as figuras que g33.figures acha na imagem idx (parâmetros kw), numeradas na ordem de leitura: tools/out/r37_fig_IDX.png"""
    info = {}
    figs = g33.figures(idx, info=info, **kw)
    items = [(f'{k}: {len(r[0])}x{len(r)}', None, r) for k, r in enumerate(figs)]
    R.pairsheet([(f'{idx}: {len(figs)} figuras', R.source_img(idx), [''.join('.' for _ in range(4))] * 4)] + items, os.path.join(OUT, f'r37_fig_{idx}.png'), H=170, W=1900)
    print(idx, len(figs), 'figuras; caixas (x, y, w, h em células):', info.get('boxes'))


if __name__ == '__main__':
    if '--fig' in sys.argv:
        i = sys.argv.index('--fig'); idx = int(sys.argv[i + 1]); kw = {}
        for a in sys.argv[i + 2:]:
            if '=' in a:
                k, v = a.split('=', 1); kw[k] = eval(v)
        fig_preview(idx, kw); sys.exit()
    cfg = build()
    HH = int(sys.argv[sys.argv.index('--H') + 1]) if '--H' in sys.argv else 330
    if '--idx' in sys.argv:
        a = sys.argv[sys.argv.index('--idx') + 1]
        sel = set()
        for part in a.split(','):
            lo, hi = (int(v) for v in part.split('-')) if '-' in part else (int(part), int(part))
            sel |= set(range(lo, hi + 1))
        lo, hi = min(sel), max(sel)
        if ',' in a: lo = hi = 'sel'
        one, sheet = run(cfg, sel)
        per = 10 if HH <= 260 else 6 if HH <= 340 else 3
        for k in range(0, len(sheet), per):
            R.pairsheet(sheet[k:k + per], os.path.join(OUT, f'r37_{lo}_{hi}_{k // per}.png'), H=HH)
        print(len(one), 'moldes; folhas', (len(sheet) + per - 1) // per)
        for n, g, r in one: print('  %-70s %dx%d  %d placa(s)  %d contas' % (n[:70], len(r[0]), len(r), plates_of(r), sum(c != '.' for row in r for c in row)))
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
        json.dump([[n0, IDX[n0], list(RAW[n0]), NRAW[n0], g0, [len(r0[0]), len(r0)]] for (n0, g0, r0) in one], open(os.path.join(OUT, 'r37_all_dump.json'), 'w', encoding='utf-8'), ensure_ascii=False)
        pth = os.path.join(HERE, 'data', 'final39' + sfx() + '.json')
        json.dump(out, open(pth, 'w', encoding='utf-8'), ensure_ascii=False)
        print('gravado', pth)
