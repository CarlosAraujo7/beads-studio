"""Remessa 40: confere, imagem por imagem, a contagem POR COR do molde contra a legenda impressa (cada ficha: código e quantidade). Mapeia a cor de cada ficha para a conta do kit como o conversor faz (near_chart) e compara com o que o molde tem.
Diferença numa cor = conta lida com a cor errada (a marca d'água por cima da conta muda o tom) OU dois códigos da legenda que caem na mesma conta do kit (aí a soma dos dois é que vale).
  python tools/r40_legcheck.py [idx ...]"""
import os, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('BEADPAL', '120')
sys.stdout.reconfigure(encoding='utf-8')
a = sys.argv[1:]; sys.argv = sys.argv[:1]
from PIL import Image
import r40_exfinal as X
import r40_legend as LG
import r38_exfinal as X38
from r40_exfinal import r5
name = {c['letter']: c['code'] for c in r5._A_COL}
ids = [int(v) for v in a] or [i for i in range(73) if i not in (0, 1, 2, 3, 67)]
cfg = X.build(set(ids))
for idx in ids:
    for c in [c for c in cfg if c[2] == idx and c[4] == 'graf']:
        X.LAST.clear(); rows = c[3]()
        n = X.LAST.get('n')
        got = collections.Counter(name.get(ch, ch) for r in rows for ch in r if ch != '.')
        H = Image.open(LG.files()[idx]).size[1]
        best = None
        for st in ('right', 'par', 'below'):
            for ymin in (0.45, 0.55, 0.7, 0.8):
                try: lg = LG.read_legend(idx, st, y_min=int(H * ymin))
                except Exception: continue
                if lg['entries'] and (best is None or abs(lg['sum'] - n) < abs(best[0]['sum'] - n)): best = (lg, st, ymin)
        if not best: print('%2d  sem legenda lida' % idx); continue
        lg, st, ymin = best
        exp = collections.Counter(); by = collections.defaultdict(list)
        with X38.near_chart_ctx():
            for e in lg['entries']:
                L = r5.near120(e['rgb']); exp[name.get(L, L)] += e['n']; by[name.get(L, L)].append('%s:%d' % (e['code'], e['n']))
        diffs = [(k, got.get(k, 0), exp.get(k, 0)) for k in sorted(set(got) | set(exp)) if got.get(k, 0) != exp.get(k, 0)]
        ok = (lg['sum'] == n)
        print('%2d  lido %5d  legenda %5d (%d fichas, %s)%s' % (idx, n, lg['sum'], len(lg['entries']), st, '' if ok else '   <<< a soma da legenda lida não fecha: confira à mão'))
        for k, g_, e_ in diffs: print('        %-4s molde %4d  legenda %4d  (%+d)   fichas: %s' % (k, g_, e_, g_ - e_, ' '.join(by.get(k, []))))
