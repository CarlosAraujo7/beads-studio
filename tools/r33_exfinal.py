"""Remessa 33 (264 imagens, 2026-11-10). Rode com a paleta de 120 cores:
   BEADPAL=120 python tools/r33_exfinal.py --idx 0-23 [--H 330]      folhas fonte | molde dos índices (tools/out/r33_a_b.png), sem gravar nada
   BEADPAL=120 python tools/r33_exfinal.py --all [--H 330]           converte TODOS, confere o que sai e grava data/final35_120.json (nomes únicos contra backups/pre-r33.js)
Quase tudo é gráfico de pixel art (captura de app "画像素" ou MARD com o CÓDIGO escrito em cada quadradinho, sprite sem grade, malha): cópia 100% FIEL, conta por conta (pedido dele, 2026-11-10:
"quando a imagem já é de pixel art, tem que fazer completamente fiel"). tools/g33.py acha a grade, o fundo e a figura; aqui ficam o nome, a categoria e os parâmetros de cada imagem.
O que passa de 50 é reduzido para 1 placa (fin: fit50 + sem conta solta) e isso NÃO é 100% fiel: o relatório lista. Sem irmão grande, sem minis, sem "(sem preto)" (CLAUDE.md §7.62)."""
import os, sys, json, glob
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('BEADPAL', '120')
import r28_exfinal as X
from r28_exfinal import r5, r6, O, np, R, F, OUT, fin, lg, pieces, holes
F[:] = sorted(glob.glob(os.path.join(os.path.dirname(HERE), 'remessas', 'remessa 33', '*.*')))          # F é a mesma lista de r6.FILES e R.F
import g33
import tplfile
from palette import sfx

# ----------------------------------------------------------------------------- o que cada imagem é
# NAMES[idx] = (nome, série/categoria); K[idx] = parâmetros de g33.A; SKIP[idx] = motivo; SHEET[idx] = ([(nome, série), ...] na ordem de leitura, parâmetros de g33.figures)
NAMES = {}
K = {}
SKIP = {}
SHEET = {}
PER = {}
SHEETB = {}          # folhas com as caixas (em pixels) escritas à mão: SHEETB[idx] = [(nome, série, (x0, y0, x1, y1), parâmetros de g33.A), ...]


LAST = {}          # dimensões brutas (antes do fit50) da última conversão: o relatório lista o que foi reduzido


def ellipse(rows):
    """as etiquetas redondas (47x46): tudo fora da elipse inscrita é do papel (régua, legenda, linhas grossas da tabela), não conta"""
    Hh, Ww = len(rows), len(rows[0])
    cx, cy = (Ww - 1) / 2.0, (Hh - 1) / 2.0; rx, ry = Ww / 2.0 + 0.6, Hh / 2.0 + 0.6
    return [''.join(c if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0 else '.' for x, c in enumerate(r)) for y, r in enumerate(rows)]


def A(idx, **kw):
    kw.setdefault('lab_tol', 'auto')          # fusão de tons por densidade, só quando a fonte é ruidosa (JPEG, imagem esticada); fonte limpa não muda
    def f():
        r5.SKIN_ON = False
        raw = g33.A(idx, **kw)
        LAST['raw'] = (len(raw[0]), len(raw)); LAST['n'] = sum(c != '.' for r in raw for c in r)          # tamanho e nº de contas ANTES de reduzir (conferência com o que o gráfico imprime)
        return fin(raw)
    return f


_FIG = {}
_TILES = {}


def T(idx, k, tkw=None, **kw):
    """o k-ésimo ladrilho de uma folha: caixa achada por g33.figures (parâmetros tkw), convertido pela PRÓPRIA grade da caixa (g33.A com box=); kw vai para g33.A"""
    def f():
        r5.SKIN_ON = False
        key = (idx, repr(sorted((tkw or {}).items())))
        if key not in _TILES: _TILES[key] = g33.tile_boxes(idx, **(tkw or {}))
        return fin(g33.A(idx, box=_TILES[key][k], **kw))
    return f


def S(idx, k, **kw):
    """a k-ésima figura de uma folha (g33.figures, em ordem de leitura)"""
    kw.setdefault('lab_tol', 'auto')
    def f():
        r5.SKIN_ON = False
        key = (idx, repr(sorted(kw.items())))
        if key not in _FIG: _FIG[key] = g33.figures(idx, **kw)
        return fin(_FIG[key][k])
    return f


def build():
    cfg = []
    for idx in range(len(F)):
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
        n, s = NAMES.get(idx, (f'R33 imagem {idx}', 'Genéricos'))
        cfg.append((n, s, idx, A(idx, **K.get(idx, {})), 'graf'))
    return cfg


exec(open(os.path.join(HERE, 'r33_table.py'), encoding='utf-8').read())          # a tabela (NAMES, K, SKIP, SHEET): arquivo à parte, fácil de editar


BOX = {}          # nome -> caixa de origem (para a folha de conferência mostrar só o recorte)
RAW = {}          # nome -> (largura, altura) bruta antes de reduzir para 1 placa
NRAW = {}         # nome -> nº de contas antes de reduzir
IDX = {}          # nome -> índice da imagem de origem


def run(cfg, sel=None):
    one = []; sheet = []
    for n, g, idx, fn, grp in cfg:
        if sel is not None and idx not in sel: continue
        try:
            LAST.clear(); r = fn(); one.append((n, g, r)); RAW[n] = LAST.get('raw', (len(r[0]), len(r))); NRAW[n] = LAST.get('n'); IDX[n] = idx
            sheet.append((f'{idx}: {n} {len(r[0])}x{len(r)}', R.source_img(idx, BOX.get(n)), r))
        except Exception as e:
            import traceback; traceback.print_exc(); print('ERRO', idx, n, repr(e))
    return one, sheet


def uniq(items):
    base = os.path.join(HERE, 'backups', 'pre-r33-v2.js')          # = o templates.js de ANTES de a remessa 33 entrar (o pre-r33.js é o de 12:17, com as cópias sem preto)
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
    """as figuras que g33.figures acha na imagem idx (parâmetros kw), numeradas na ordem de leitura: tools/out/r33_fig_IDX.png"""
    info = {}
    figs = g33.figures(idx, info=info, **kw)
    items = [(f'{k}: {len(r[0])}x{len(r)}', None, r) for k, r in enumerate(figs)]
    R.pairsheet([(f'{idx}: {len(figs)} figuras', R.source_img(idx), [''.join('.' for _ in range(4))] * 4)] + items, os.path.join(OUT, f'r33_fig_{idx}.png'), H=170, W=1900)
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
            R.pairsheet(sheet[k:k + per], os.path.join(OUT, f'r33_{lo}_{hi}_{k // per}.png'), H=HH)
        print(len(one), 'moldes; folhas', (len(sheet) + per - 1) // per)
        if '--dump' in sys.argv:
            dp = sys.argv[sys.argv.index('--dump') + 1]
            json.dump([[n, g, r, RAW[n]] for n, g, r in one], open(dp, 'w', encoding='utf-8'), ensure_ascii=False)
    elif '--all' in sys.argv:
        one, sheet = run(cfg)
        bad = [(n, RAW[n], (len(r[0]), len(r))) for n, g, r in one if max(RAW[n]) > 50]
        print(len(one), 'moldes; reduzidos para 1 placa (bruto -> final):')
        for b in bad: print('  ', b)
        items = uniq(one)
        json.dump([[n, IDX[n], list(RAW[n]), NRAW[n], g, [len(r[0]), len(r)]] for n, g, r in one], open(os.path.join(OUT, 'r33_all_dump.json'), 'w', encoding='utf-8'), ensure_ascii=False)          # conferência com o cabeçalho impresso (OCR)
        pth = os.path.join(HERE, 'data', 'final35' + sfx() + '.json')
        json.dump(items, open(pth, 'w', encoding='utf-8'), ensure_ascii=False)
        print('gravado', pth)
