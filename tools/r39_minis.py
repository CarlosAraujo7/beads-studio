"""Remessa 39: as versões "(mini)" para a aba Pequenos (pedido dele em 2026-11-16: "nessa quero que faça fielmente os moldes, e também faça a versão com os moldes para a aba pequenos").
Só os moldes DESTA remessa: o `mini30.py gen --filtro` não grava o JSON e o `mini30.py apply` sobrescreveria a cópia `backups/pre-mini30.js` (que o `gen --refazer` usa para recuperar originais que ele excluiu),
então estas duas funções (a redução e o `make_mini`) são as do `mini30.py`, mas a leitura e a gravação são daqui:

  python tools/r39_minis.py preview            folhas original | mini dos moldes de tools/data/final41_120.json (tools/out/r39_minis_N.png); não toca em nada
  python tools/r39_minis.py build              lê do templates.js os moldes da remessa 39 (os nomes de final41_120.json) e grava tools/data/mini39_120.json
  python tools/r39_minis.py apply [--dry] [--templates cópia.js]
                                               ACRESCENTA ao fim do templates.js os minis de mini39_120.json que ainda não estão lá (cópia antes: tools/backups/pre-r39-minis.js, que nunca é sobrescrita)

Molde com lado maior <= 34 (`mini30.SMALL_NAT`) não ganha mini: o app já o mostra na aba Pequenos como está. Os originais NÃO mudam (LEI DO CATÁLOGO): tudo aqui são moldes NOVOS, com id `mini30-<id do original>`
e nome `<nome> (mini)`, na mesma categoria do original, no FIM do arquivo."""
import os, sys, json, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
os.environ.setdefault('BEADPAL', '120')
import mini30 as M
import tplfile

SRC = os.path.join(HERE, 'data', 'final41_120.json')
OUTJ = os.path.join(HERE, 'data', 'mini39_120.json')


def slug_names():
    return [it[0] for it in json.load(open(SRC, encoding='utf-8'))]


def big(rows):
    return max(len(rows[0]), len(rows)) > M.SMALL_NAT


def cmd_preview(a):
    from PIL import Image, ImageDraw
    items = json.load(open(SRC, encoding='utf-8'))
    out = []
    for it in items:
        name, rows = it[0], it[2]
        if not big(rows): continue
        t = {'id': 'x-' + str(len(out)), 'cat': 'x', 'group': 'x', 'name': name, 'rows': rows}
        m = M.make_mini(t, M.T_DEFAULT)
        if not m: print('  sem mini:', name); continue
        out.append((name, rows, m['rows'], m))
    print(len(out), 'minis (de', len(items), 'moldes)')
    for name, rows, mr, m in out:
        print('  %-48s %2dx%-2d (%4d contas) -> mini %2dx%-2d (%3d contas)  perda %.3f%s' % (name[:48], len(rows[0]), len(rows), M.nbeads(rows), len(mr[0]), len(mr), m['beads'], m['loss'], '  simétrico' if m['sym'] else ''))

    def img(rows, k):
        w = max(len(r) for r in rows); h = len(rows)
        im = Image.new('RGB', (w, h)); px = im.load()
        for y in range(h):
            for x in range(w): px[x, y] = (196, 196, 204) if (x + y) % 2 == 0 else (214, 214, 220)
        for y, r in enumerate(rows):
            for x, c in enumerate(r):
                if c != '.' and c in M.RGB: v = M.RGB[c]; px[x, y] = (int(v[0]), int(v[1]), int(v[2]))
        return im.resize((w * k, h * k), Image.NEAREST)

    per = 4; H = 330
    os.makedirs(os.path.join(ROOT, 'tools', 'out'), exist_ok=True)
    for s in range(0, len(out), per):
        part = out[s:s + per]; W = 0; tiles = []
        for name, rows, mr, m in part:
            a1 = img(rows, max(2, H // max(len(rows), 1))); a2 = img(mr, max(2, H // max(len(rows), 1)))
            tiles.append((name, a1, a2)); W += a1.width + a2.width + 30
        sheet = Image.new('RGB', (W + 20, H + 50), (60, 60, 66)); d = ImageDraw.Draw(sheet); x = 10
        for name, a1, a2 in tiles:
            sheet.paste(a1, (x, 30)); sheet.paste(a2, (x + a1.width + 10, 30)); d.text((x, 8), name[:46], fill=(255, 255, 0)); x += a1.width + a2.width + 30
        sheet.save(os.path.join(ROOT, 'tools', 'out', f'r39_minis_{s // per}.png'))
    print('folhas:', (len(out) + per - 1) // per)


def cmd_build(a):
    d = tplfile.parse(M.TEMPLATES)
    byname = {t['name']: t for t in d['items']}
    removed = set(d.get('removed') or []); names = {t['name'] for t in d['items']}
    res = []; skipped = []
    for n in slug_names():
        t = byname.get(n)
        if not t: skipped.append((n, 'não está no catálogo (rode o add_templates antes)')); continue
        if not big(t['rows']): skipped.append((n, 'lado maior <= %d: já aparece nos Pequenos' % M.SMALL_NAT)); continue
        nm = n + M.SUFFIX
        if nm in removed: skipped.append((nm, 'ele excluiu este nome')); continue
        if nm in names: skipped.append((nm, 'já existe')); continue
        m = M.make_mini(t, M.T_DEFAULT)
        if not m: skipped.append((n, 'não saiu molde')); continue
        res.append(m)
    json.dump(res, open(OUTJ, 'w', encoding='utf-8'), ensure_ascii=False)
    print('minis gerados:', len(res), '| pulados:', len(skipped))
    for n, why in skipped: print('  pulado:', n, '-', why)
    for m in res: print('  %-52s %2dx%-2d -> %2dx%-2d  %3d contas' % (m['name'][:52], m['src_w'], m['src_h'], len(m['rows'][0]), len(m['rows']), m['beads']))
    return res


def cmd_apply(a):
    tp = a.templates or M.TEMPLATES
    items = json.load(open(OUTJ, encoding='utf-8'))
    d = tplfile.parse(tp)
    have = {t['id']: t for t in d['items']}; names = {t['name'] for t in d['items']}; removed = set(d.get('removed') or [])
    add = []; skip = []
    for m in items:
        if m['id'] in have or m['name'] in names: skip.append((m['name'], 'já está no catálogo')); continue
        if m['name'] in removed: skip.append((m['name'], 'ele excluiu este nome')); continue
        src = have.get(m['src_id'])
        if not src: skip.append((m['name'], 'o molde de origem não está no catálogo')); continue
        if M.sha(src['rows']) != m['src_sha']: skip.append((m['name'], 'o molde de origem mudou desde que gerei')); continue
        add.append({'id': m['id'], 'cat': src['cat'], 'group': src['group'], 'name': m['name'], 'rows': m['rows']})
    print(f'acrescentar: {len(add)}; pular: {len(skip)}')
    for n, why in skip: print('  pulado:', n, '-', why)
    if a.dry or not add: return
    bk = os.path.join(HERE, 'backups', 'pre-r39-minis.js')
    if not a.templates:
        if os.path.exists(bk): raise SystemExit('RECUSADO: tools/backups/pre-r39-minis.js já existe (não sobrescrevo cópias antigas)')
        shutil.copy(tp, bk)
    tplfile.write(tp, d['legend'], d['cfg'], d['items'] + add, d.get('removed'), do_backup=False)
    print('gravado:', len(d['items']) + len(add), 'moldes' + ('' if a.templates else ' (cópia antes: tools/backups/pre-r39-minis.js)'))
    if not a.templates:
        try:
            import make_remessas; make_remessas.write()
        except Exception as e: print('remessas.js não atualizado:', e)


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    sp.add_parser('preview'); sp.add_parser('build')
    p = sp.add_parser('apply'); p.add_argument('--dry', action='store_true'); p.add_argument('--templates', default=None, help='só para testar: outro templates.js (uma cópia)')
    a = ap.parse_args()
    {'preview': cmd_preview, 'build': cmd_build, 'apply': cmd_apply}[a.cmd](a)
