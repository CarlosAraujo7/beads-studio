"""TROCA A B12 POR UMA VERDE QUE EXISTE, molde por molde (2026-11-11, pedido do dono no chat: "não existe a cor B12 nas paletas que usamos atualmente, já passei olhando todas e não existe";
escolha dele entre as 3 opções que mostrei: "Por molde, a mais parecida" e "tirar a B12 da lista de cores do app").
Em cada molde que usa a B12 ela vira a mais parecida (ΔE2000 ao hex da B12) entre B8, B11 e B15 QUE O MOLDE JÁ USA (não cria cor nova); se não usa nenhuma das três, vira a B8 (a mais parecida no geral).
A troca é de LETRA (o desenho não muda: onde havia conta continua havendo). **Mexe em vários moldes do catálogo: só com --autorizado** (e BEADS_ALTERAR_EXISTENTES=1 no comando, porque ELE pediu no chat).
Máximo 40 por gravação (trava do tplfile); cópia do catálogo antes em tools/backups/pre-b12.js (nunca sobrescreve outra); registro em data/b12_applied.json; `--revert` devolve (só o molde que
ainda é exatamente o que esta ferramenta gravou).
uso:  python tools/b12_apply.py [--dry] [--revert] [--autorizado] [--templates ARQ]"""
import os, sys, json, hashlib, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import numpy as np
import tplfile, palette as P, r5
import img2tpl as T

T_PATH = os.path.join(ROOT, 'templates.js')
APPLIED = os.path.join(HERE, 'data', 'b12_applied.json')
SNAP = os.path.join(HERE, 'backups', 'pre-b12.js')
LOTE = tplfile.MAX_POR_VEZ
CODES = {c['code']: c for c in P.ALL}
L = {k: c['letter'] for k, c in CODES.items()}
CAND = ('B8', 'B11', 'B15')


def sha(rows): return hashlib.sha1('\n'.join(rows).encode('utf-8')).hexdigest()


def order():
    """B8, B11, B15 da mais para a menos parecida com a B12 (ΔE2000 pelos hex da paleta)"""
    lab = lambda k: np.array(T.rgb2lab(np.array([int(CODES[k]['hex'][i:i + 2], 16) for i in (1, 3, 5)], float)))
    b = lab('B12')
    return sorted(CAND, key=lambda k: float(r5._de2000(b, np.array([lab(k)]))[0]))


def alvo(rows, ordem):
    usadas = {k for k in ordem if any(L[k] in r for r in rows)}
    for k in ordem:
        if k in usadas: return k
    return ordem[0]


def main():
    a = sys.argv[1:]
    real = '--templates' not in a
    path = T_PATH if real else a[a.index('--templates') + 1]
    dry = '--dry' in a; revert = '--revert' in a
    if real and not dry and '--autorizado' not in a:
        print('RECUSADO: mexe em vários moldes do catálogo; só com --autorizado e só porque o dono pediu (CLAUDE.md 4.9).'); sys.exit(1)
    ordem = order()
    applied_p = APPLIED if real else APPLIED + '.teste'
    applied = json.load(open(applied_p, encoding='utf-8')) if os.path.exists(applied_p) else {}
    d = tplfile.parse(path); items = list(d['items']); pos = {t['id']: k for k, t in enumerate(items)}
    orig = {t['id']: t['rows'] for t in tplfile.parse(SNAP)['items']} if (revert and os.path.exists(SNAP)) else {}
    todo = []; por = {}
    for t in items:
        if revert:
            done = applied.get(t['id'])
            if done and sha(t['rows']) == done['sha'] and t['id'] in orig: todo.append((t, list(orig[t['id']]), None))
        elif any(L['B12'] in r for r in t['rows']):
            k = alvo(t['rows'], ordem); por[k] = por.get(k, 0) + 1
            todo.append((t, [r.replace(L['B12'], L[k]) for r in t['rows']], k))
    print('ordem de parecença com a B12:', ' > '.join(ordem))
    print('moldes a %s: %d' % ('devolver' if revert else 'trocar a B12', len(todo)), '' if revert else '| por destino: ' + ', '.join('%s %d' % kv for kv in sorted(por.items())))
    if dry or not todo: print('(--dry: nada gravado)' if dry else 'nada a fazer'); return
    if real and not revert:
        if os.path.exists(SNAP): print('RECUSADO: já existe', SNAP, '(não sobrescrevo a cópia de antes; renomeie ou apague de propósito)'); sys.exit(1)
        shutil.copy(path, SNAP); print('cópia do catálogo antes:', SNAP)
    for b0 in range(0, len(todo), LOTE):
        lote = todo[b0:b0 + LOTE]; allow = set(); reg = {}
        for t, rows, k in lote:
            items[pos[t['id']]] = dict(t, rows=rows); allow.add(t['id']); reg[t['id']] = None if revert else dict(sha=sha(rows), para=k)
        tplfile.write(path, d['legend'], d['cfg'], items, d.get('removed'), allow=allow, do_backup=False)
        for k, v in reg.items():
            if v is None: applied.pop(k, None)
            else: applied[k] = v
        json.dump(applied, open(applied_p, 'w', encoding='utf-8'), ensure_ascii=False)
        d = tplfile.parse(path); items = list(d['items']); pos = {t['id']: k for k, t in enumerate(items)}
        print('lote %d: %d moldes' % (b0 // LOTE + 1, len(lote)))
    print('ok')


if __name__ == '__main__':
    main()
