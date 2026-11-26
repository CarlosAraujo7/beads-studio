"""Remessa 40: confere se algum molde novo (data/final42_120.json) é IGUAL a um molde do catálogo de antes da remessa (backups/pre-r40.js) ou a outro molde da própria remessa (ponto 7 da LEI DA FIDELIDADE: repetida NÃO entra),
e se alguma IMAGEM da pasta é igual (MD5) a uma de TODAS as remessas anteriores.
  python tools/r40_dups.py [--min 0.80]
Para cada molde: o mais parecido do catálogo e da remessa (layoutsim, 0..1; >= 0.80 costuma ser o mesmo desenho: olhe os dois) e, se houver, a conta-por-conta (% de contas iguais depois de alinhar)."""
import os, sys, json, glob, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding='utf-8')
import numpy as np
import tplfile
import layoutsim as L

ROOT = os.path.dirname(HERE)
mn = float(sys.argv[sys.argv.index('--min') + 1]) if '--min' in sys.argv else 0.80

# ---- imagens: MD5 contra TODAS as remessas (a 40 inclusive: duas iguais dentro dela)
md5 = {}
for pth in sorted(glob.glob(os.path.join(ROOT, 'remessas', '*', '*.*'))):
    if os.path.isdir(pth): continue
    try: h = hashlib.md5(open(pth, 'rb').read()).hexdigest()
    except Exception: continue
    md5.setdefault(h, []).append(os.path.relpath(pth, os.path.join(ROOT, 'remessas')))
r40 = sorted(glob.glob(os.path.join(ROOT, 'remessas', 'remessa 40', '*.*')))
print('=== imagens da remessa 40 iguais (MD5) a outra imagem de qualquer remessa')
n_md5 = 0
for i, pth in enumerate(r40):
    h = hashlib.md5(open(pth, 'rb').read()).hexdigest()
    others = [o for o in md5[h] if o != os.path.relpath(pth, os.path.join(ROOT, 'remessas'))]
    if others: print('  idx %d %s = %s' % (i, os.path.basename(pth), others)); n_md5 += 1
print('  %d imagens' % n_md5)

# ---- moldes (as miniaturas do layoutsim são calculadas UMA vez por molde: 168 x 1404 comparações)
cat = tplfile.parse(os.path.join(HERE, 'backups', 'pre-r40.js'))['items']
new = json.load(open(os.path.join(HERE, 'data', 'final42_120.json'), encoding='utf-8'))
print('=== %d moldes novos contra %d do catálogo e entre si' % (len(new), len(cat)))


def pre(rows):
    sh, col = L.thumb(rows)
    return (sh > 0), col


def score_t(a, b):
    (sa, ca), (sb, cb) = a, b
    both = sa & sb; union = sa | sb
    if not union.any() or not both.any(): return 0.0
    shape = both.sum() / union.sum()
    cd = np.linalg.norm(ca[both] - cb[both], axis=1) / 441.7
    colr = 1 - float(np.clip(cd.mean() * 2.2, 0, 1))
    return float(0.65 * shape + 0.35 * colr)


tc = [pre(t['rows']) for t in cat]
tn = [pre(b[2]) for b in new]
hit = 0
for n, (name, series, rows, *_o) in enumerate(new):
    sc = max(((score_t(tn[n], tc[k]), cat[k]['name']) for k in range(len(cat))), key=lambda t: t[0])
    inner = max(((score_t(tn[n], tn[k]), new[k][0]) for k in range(len(new)) if k != n), key=lambda t: t[0])
    flag = []
    if sc[0] >= mn: flag.append('CATÁLOGO %.2f: %s' % sc)
    if inner[0] >= mn: flag.append('REMESSA %.2f: %s' % inner)
    if flag:
        hit += 1; print('  %-62s %s' % (name[:62], ' | '.join(flag)))
print('  %d com algum parecido >= %.2f' % (hit, mn))
