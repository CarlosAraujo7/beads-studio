"""Remessa 40: confere, imagem por imagem, o nº de contas lido contra o total impresso na própria imagem (cabeçalho Mard(N), "Total: N", "共N颗", soma da legenda).
  python tools/r40_check.py [idx ...]      (sem argumentos: todas as imagens que não são folhas de figuras)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('BEADPAL', '120')
sys.stdout.reconfigure(encoding='utf-8')
a = sys.argv[1:]; sys.argv = sys.argv[:1]
import r40_exfinal as X
import r40_legend as LG
ids = [int(v) for v in a] or [i for i in range(73) if i not in (0, 1, 2, 3, 67)]
cfg = X.build(set(ids))
bad = 0
for idx in ids:
    for c in [c for c in cfg if c[2] == idx and c[4] == 'graf']:
        X.LAST.clear()
        rows = c[3]()
        n = X.LAST.get('n')
        tot = LG.header_total(idx); how = 'cabeçalho'
        if tot is None:          # sem total no cabeçalho: a soma da legenda (as fichas que o OCR lê), em cada estilo de legenda
            from PIL import Image
            Hh = Image.open(LG.files()[idx]).size[1]
            best = None
            for st in ('right', 'par', 'below'):
                for ymin in (0.55, 0.7, 0.8):
                    try: lg = LG.read_legend(idx, st, y_min=int(Hh * ymin))
                    except Exception: continue
                    if lg['entries'] and (best is None or abs(lg['sum'] - n) < abs(best[0] - n)): best = (lg['sum'], st, ymin, len(lg['entries']))
            if best and best[0] == n: tot = best[0]; how = 'legenda(%s)' % best[1]
            elif best: how = 'legenda %d fichas soma %d' % (best[3], best[0])
        flag = '' if (tot is not None and n == tot) else ('   <<< ' + ('sem total impresso (%s)' % how if tot is None else 'DIFERE %+d' % (n - tot)))
        if flag and tot is not None: bad += 1
        print('%2d  %-48s %3dx%-3d  lido %5s  impresso %5s %s%s' % (idx, c[0][:48], len(rows[0]), len(rows), n, tot, how if tot is not None else '', flag))
print('divergentes:', bad)
