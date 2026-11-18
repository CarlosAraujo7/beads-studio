"""Remessa 39 (24 imagens, 2026-11-16). Rode com a paleta de 120 cores:
   BEADPAL=120 python tools/r39_exfinal.py --idx 0-5 [--H 330] [--cores]     folhas fonte | molde dos índices (tools/out/r39_a_b_N.png), sem gravar nada
   BEADPAL=120 python tools/r39_exfinal.py --all [--H 330]                    converte TODOS, confere o que sai e grava data/final41_120.json (nomes únicos contra backups/pre-r38.js + os da remessa 38)
Pedido dele: "nessa quero que faça fielmente os moldes, e também faça a versão com os moldes para a aba pequenos": tamanho ORIGINAL e LEI DA FIDELIDADE (cada conta da imagem é UMA conta do molde) e, depois,
as versões "(mini)" pelo `mini30.py` (só as destes moldes). São 24 gráficos de pixel art / contas (Eeveelutions, super-heróis chibi, Tom e Jerry…). É o `r38_exfinal.py` (mesmos auxiliares); o que cada
imagem pede está em `r39_table.py`."""
import os, sys, json, glob
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('BEADPAL', '120')
import r38_exfinal as X
from r38_exfinal import r5, r6, O, np, R, F, OUT, fin, plates_of, chart, cover, A, color_report, LAST, CUR, run, g33, tplfile, sfx
REM = 39
F[:] = sorted(glob.glob(os.path.join(os.path.dirname(HERE), 'remessas', 'remessa %d' % REM, '*.*')))
X.FILES38[:] = list(F)          # a lista de arquivos que o contexto das cores restaura
X.REM = REM

NAMES = {}
K = {}
SKIP = {}
SHEETB = {}
X.NAMES, X.K, X.SKIP, X.SHEETB = NAMES, K, SKIP, SHEETB
DEFAULT = dict(ext=True, ruler=True, thr=214, sat=12, fill=True)


def build():
    cfg = []
    for idx in range(len(F)):
        if idx in SKIP: continue
        if idx in SHEETB:
            for n, sr, kw in SHEETB[idx]:
                kw2 = {k: v for k, v in kw.items() if k not in ('fn', 'src_box')}
                cfg.append((n, sr, idx, kw['fn'] if 'fn' in kw else A(idx, **dict(DEFAULT, **kw2)), 'folha', kw.get('src_box')))
            continue
        n, s = NAMES.get(idx, (f'R39 imagem {idx}', 'Genéricos'))
        k = K.get(idx, {})
        k2 = {a: b for a, b in k.items() if a not in ('fn', 'src_box', 'nodefault')}
        kw = k2 if k.get('nodefault') else dict(DEFAULT, **k2)
        cfg.append((n, s, idx, k['fn'] if 'fn' in k else A(idx, **kw), 'graf', k.get('src_box')))
    return cfg


exec(open(os.path.join(HERE, 'r39_table.py'), encoding='utf-8').read())


def uniq(items):
    """nomes únicos contra o catálogo de ANTES das remessas 38 e 39 (backups/pre-r38.js) e contra os da remessa 38 (data/final40_120.json), que entram antes"""
    base = os.path.join(HERE, 'backups', 'pre-r38.js')
    d = tplfile.parse(base if os.path.exists(base) else os.path.join(os.path.dirname(HERE), 'templates.js'))
    taken = {t['name'] for t in d['items']} | set(d.get('removed') or [])
    p38 = os.path.join(HERE, 'data', 'final40' + sfx() + '.json')
    if os.path.exists(p38): taken |= {it[0] for it in json.load(open(p38, encoding='utf-8'))}
    out = []; seen = set()
    for it in items:
        n = it[0]; k = 2
        while n in taken or n in seen:
            n = (it[0][:-1] + f', versão {k})') if it[0].endswith(')') else (it[0] + f' (versão {k})'); k += 1
        if n != it[0]: print(f'  nome ajustado: {it[0]} -> {n}')
        seen.add(n); out.append([n] + list(it[1:]))
    return out


RAW, NRAW, IDX, INFO = X.RAW, X.NRAW, X.IDX, X.INFO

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
            R.pairsheet(sheet[k:k + per], os.path.join(OUT, f'r39_{lo}_{hi}_{k // per}.png'), H=HH)
        print(len(one), 'moldes; folhas', (len(sheet) + per - 1) // per)
        for n, g, r in one:
            i = INFO.get(n, {})
            print('  %-58s %dx%d  %d placa(s)  %d contas | grade %s | recorte %s régua %s | branco fechado preenchido %s | fora(não fundo) %s | fundo fechado vazio %s' % (n[:58], len(r[0]), len(r), plates_of(r), sum(c != '.' for row in r for c in row), i.get('grid') and (round(float(i['grid']['px']), 2), i['grid']['W'], i['grid']['H']), i.get('extent'), i.get('ruler'), i.get('filled'), len(i.get('left') or []), i.get('enclosed_bg')))
            if '--snaps' in sys.argv:
                for c_, d_ in (i.get('snaps') or [])[:int(sys.argv[sys.argv.index('--snaps') + 1])]: print('        cor %s -> %s' % (c_, {k: v for k, v in d_.items()}))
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
        json.dump([[n0, IDX[n0], list(RAW[n0]), NRAW[n0], g0, [len(r0[0]), len(r0)]] for (n0, g0, r0) in one], open(os.path.join(OUT, 'r39_all_dump.json'), 'w', encoding='utf-8'), ensure_ascii=False)
        pth = os.path.join(HERE, 'data', 'final41' + sfx() + '.json')
        json.dump(out, open(pth, 'w', encoding='utf-8'), ensure_ascii=False)
        print('gravado', pth)
