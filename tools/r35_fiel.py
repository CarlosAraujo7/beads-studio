"""Remessa 35 REFEITA pela LEI DA FIDELIDADE (2026-11-14; pedido dele: "revise toda a remessa 35 com essas novas regras de cada conta da imagem é uma conta do molde").
   BEADPAL=120 python tools/r35_fiel.py              converte os 42 sem limpar nada, compara com o catálogo e confere conta por conta contra a imagem (só leitura)
   BEADPAL=120 python tools/r35_fiel.py --grava      grava data/final37_fiel_120.json = SÓ os moldes que mudam, com o nome que têm no catálogo (para `add_templates.py --replace --autorizado`)
O `r35_exfinal.py` + `r35_table.py` continuam sendo o histórico; aqui as mesmas leituras, mas:
  - `fin()` só apara a borda vazia (nada de `loose.fix_loose`: o jardim ganhava uma conta de ligação que a imagem não tem);
  - a figura é TODA peça que não é fundo (o `g33.figure_mask` descartava peça de menos de 6 contas e a que ficava a mais de 3 células da principal: as faíscas amarelas do pinguim e do urso polar);
  - tons DISTINTOS da imagem que o kit separa não se juntam: o `g33.split_letters` só separava quando a conta vizinha estava livre; agora também quando ela é usada por um tom igual ao deste (o pavão: dois
    verdes viravam a mesma B8);
  - leituras corrigidas olhando a imagem: Hamm (11,11) = H5 e (18,8) = H7 (a marca d'água clareava a conta preta e as duas estavam trocadas; as contagens por código continuam iguais à legenda)."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('BEADPAL', '120')
import numpy as np
import r35_exfinal as X
import g33, tplfile
from palette import sfx
r5, r6, O = X.r5, X.r6, X.O

ROOT = os.path.dirname(HERE)


# ----------------------------------------------------------------------------- 1) o que muda em relação ao r35_exfinal
def fin(rows):
    return O.trim(rows)          # LEI DA FIDELIDADE: só a borda vazia sai; nenhuma conta é tirada, ligada ou preenchida


def fiel_mask(bg, near=3, min_rel=0.05, ring_ok=False, legend=True, fill=True):
    """a figura = TODA peça do que não é fundo (menos o anel de moldura, a faixa/barra de título e as fichas da legenda); brancos FECHADOS dentro de uma peça continuam sendo conta (branco sobre branco)"""
    H, W = bg.shape
    n, lab, cs = g33.comps(~bg)
    cand = [c for c in cs if (ring_ok or not c['ring']) and not c['bar']] or cs
    if not cand: return np.zeros((H, W), bool)
    # (as fichas da legenda já ficam fora do retângulo do gráfico: `legend_rows` tratava como "legenda" os olhos, o nariz e uma faísca do urso polar, que estavam na mesma altura)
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
        for i in np.argsort(d)[:8]:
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
        # separa quando a conta é boa (regra do g33: até ΔE 8) OU quase tão boa quanto a atual (até 1 de ΔE pior) para um tom que aparece em pelo menos 8 células: o kit não tem um verde
        # médio e os dois verdes do pavão (ΔE 15 entre eles) viravam a mesma B8, embora a B15 fique tão perto do verde escuro quanto ela
        if (di <= maxde and di <= d_cur + slack) or (di <= d_cur + 1.0 and cnt[c] >= 8):
            out[c] = lt; owners.setdefault(lt, []).append(c); owners[cur].remove(c)
    return out


X.fin = fin
g33.figure_mask = fiel_mask
g33.split_letters = split2
X.PER['Hamm (Toy Story, chibi, gráfico)'] = dict(fixc={(11, 11): 'H5', (18, 8): 'H7'})


def main():
    cfg = X.build()
    one, sheet = X.run(cfg)
    items = X.uniq(one)
    d = tplfile.parse(os.path.join(ROOT, 'templates.js'))
    by = {t['name']: t for t in d['items']}
    muda = []
    print('\n%-62s %-9s %-9s %6s %6s  %s' % ('molde', 'catálogo', 'novo', 'contas', 'antes', 'células diferentes'))
    for (n0, g0, r0), it in zip(one, items):
        nome = it[0]; t = by.get(nome)
        if t is None: print('  (não está no catálogo)', nome); continue
        old = t['rows']
        nb = sum(c != '.' for r in r0 for c in r); ob = sum(c != '.' for r in old for c in r)
        if len(old) == len(r0) and len(old[0]) == len(r0[0]):
            nd = sum(1 for y in range(len(r0)) for x in range(len(r0[0])) if r0[y][x] != old[y][x])
        else: nd = 'dim'
        print('%-62s %-9s %-9s %6d %6d  %s' % (nome[:62], '%dx%d' % (len(old[0]), len(old)), '%dx%d' % (len(r0[0]), len(r0)), nb, ob, nd))
        if nd != 0: muda.append((nome, g0, r0, nd, nb, ob))
    print('\nmoldes que mudam:', len(muda))
    if '--grava' in sys.argv:
        out = []
        orig = {it[0]: it[2] for it in json.load(open(os.path.join(HERE, 'data', 'final37' + sfx() + '.json'), encoding='utf-8'))}          # o que eu tinha acrescentado
        bpath = os.path.join(HERE, 'backups', 'pre-r35-fiel.js')          # o catálogo de ANTES desta revisão (depois de uma troca minha, o atual já não é o que eu tinha acrescentado)
        base = {t['name']: t['rows'] for t in tplfile.parse(bpath)['items']} if os.path.exists(bpath) else {k: v['rows'] for k, v in by.items()}
        for nome, g0, r0, nd, nb, ob in muda:
            if base[nome] != orig.get(nome):          # o desenho já não é o que eu acrescentei: ele ajustou no app (LEI DO CATÁLOGO: não se sobrescreve)
                print('  NÃO TROCO (ele editou no app):', nome); continue
            p = X.plates_of(r0)
            out.append([nome, g0, r0] + ([{'plates': p}] if p > 1 else []))
        pth = os.path.join(HERE, 'data', 'final37_fiel' + sfx() + '.json')
        json.dump(out, open(pth, 'w', encoding='utf-8'), ensure_ascii=False)
        print('gravado', pth, len(out), 'moldes')
    return one, items, muda, sheet


if __name__ == '__main__':
    main()
