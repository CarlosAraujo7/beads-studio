"""Olhos mais naturais em 12 minis dos Cavaleiros do Zodíaco (pedido dele no chat, 2026-11-11, com uma captura da aba Pequenos: "pegue as versões pequenas dos moldes de cdz em anexo
e tente melhorar os olhos deles, estão quase perfeitos, mas precisam de olhos mais naturais, alguns estão com olhos gigantes").
LEI DO CATÁLOGO: só os 12 moldes da captura (pelo nome), POR CIMA das linhas que estão no catálogo, e só dentro da janela do rosto de cada um (o resto não muda; `build` recusa
qualquer conta mexida fora dela). Os olhos seguem a arte (cor da íris, posição e altura medidas na ilustração, `tools/data/mini_olhos_defs.json` guarda as medidas), só menores: 2 a 3
contas de largura, como nas Winx pequenas que ele gosta.
  python tools/mini_olhos.py build [trecho ...]      monta data/mini_olhos_new.json (nome -> linhas novas) a partir do catálogo atual e guarda o SHA de cada molde em data/mini_olhos_base.json
  python tools/mini_olhos.py sheet [trecho ...]      folhas antes | depois em tools/out/mini_olhos_*.png (rosto ampliado e figura inteira)
  BEADS_ALTERAR_EXISTENTES=1 python tools/mini_olhos.py apply --autorizado [--dry]   grava (só o molde que ainda é como o build leu; de 40 em 40; UMA cópia inteira antes, nunca sobrescrita)
  BEADS_ALTERAR_EXISTENTES=1 python tools/mini_olhos.py revert --autorizado           volta (só os que ainda estão como esta ferramenta deixou)
Operações: ('set', {(linha, coluna): código}) conta a conta ('.' = vazio) e ('block', linha, coluna, [linhas de símbolos], {símbolo: código}) (' ' = não mexe)."""
import os, sys, json, shutil, hashlib, datetime
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('BEADPAL', '120')
import tplfile, loose
from palette import ALL

PATH = os.path.join(os.path.dirname(HERE), 'templates.js')
D = os.path.join(HERE, 'data')
NEW = os.path.join(D, 'mini_olhos_new.json')
BASE = os.path.join(D, 'mini_olhos_base.json')
APPLIED = os.path.join(D, 'mini_olhos_applied.json')
OUT = os.path.join(HERE, 'out')
L = {p['code']: p['letter'] for p in ALL}            # código -> letra
C = {p['letter']: p['code'] for p in ALL}            # letra -> código

REV = {}          # nome do mini no catálogo -> dict(win=(r0, r1, c0, c1) inclusivo, ops=[...])


def sha(rows): return hashlib.sha1('\n'.join(rows).encode('utf-8')).hexdigest()[:12]


def apply_ops(rows, t):
    g = [list(r) for r in rows]; H, W = len(g), len(g[0])
    def put(y, x, code):
        if code == ' ' or not (0 <= y < H and 0 <= x < W): return
        g[y][x] = '.' if code == '.' else L[code]
    for op in t['ops']:
        if op[0] == 'set':
            for (y, x), code in op[1].items(): put(y, x, code)
        elif op[0] == 'block':
            _, r0, c0, lines, leg = op
            for dy, s in enumerate(lines):
                for dx, ch in enumerate(s):
                    if ch != ' ': put(r0 + dy, c0 + dx, leg[ch])
    return [''.join(r) for r in g]


def changed_cells(a, b):
    return [(y, x) for y in range(len(a)) for x in range(len(a[0])) if a[y][x] != b[y][x]]


def build(qs):
    d = tplfile.parse(PATH); by = {t['name']: t for t in d['items']}
    new = json.load(open(NEW, encoding='utf-8')) if os.path.exists(NEW) and qs else {}
    base = json.load(open(BASE, encoding='utf-8')) if os.path.exists(BASE) and qs else {}
    for n, t in REV.items():
        if qs and not any(q.lower() in n.lower() for q in qs): continue
        if n not in by: print('NÃO ESTÁ NO CATÁLOGO:', n); continue
        cur = by[n]['rows']
        rows = apply_ops(cur, t)
        ch = changed_cells(cur, rows)
        r0, r1, c0, c1 = t['win']
        fora = [(y, x) for y, x in ch if not (r0 <= y <= r1 and c0 <= x <= c1)]
        if fora: raise SystemExit(f'{n}: contas mexidas FORA da janela {t["win"]}: {fora[:6]}')
        if len(cur) != len(rows) or len(cur[0]) != len(rows[0]): raise SystemExit(f'{n}: o tamanho mudou')
        l0, l1 = loose.loose_count(cur), loose.loose_count(rows)
        if l1 > l0: raise SystemExit(f'{n}: o conserto criou conta solta ({l0} -> {l1})')
        new[n] = rows; base[n] = sha(cur)
        print(f'- {n}: {len(cur[0])}x{len(cur)}, {len(ch)} contas mudaram (janela linhas {r0}-{r1}, colunas {c0}-{c1})')
    for n in list(new):
        if n not in REV: del new[n]; base.pop(n, None)
    json.dump(new, open(NEW, 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump(base, open(BASE, 'w', encoding='utf-8'), ensure_ascii=False)
    print(len(new), 'moldes em', NEW)


def apply(revert=False, dry=False):
    new = json.load(open(NEW, encoding='utf-8')); base = json.load(open(BASE, encoding='utf-8'))
    applied = json.load(open(APPLIED, encoding='utf-8')) if os.path.exists(APPLIED) else {}
    d = tplfile.parse(PATH); by = {t['name']: t for t in d['items']}
    todo = []
    if revert:
        for n, v in applied.items():
            if n in by and sha(by[n]['rows']) == sha(v['new']): todo.append((n, v['new'], v['old']))
            else: print('fica (mudou depois ou saiu):', n)
    else:
        for n, rows in new.items():
            if n not in by: print('NÃO ESTÁ NO CATÁLOGO:', n); continue
            cur = by[n]['rows']
            if sha(cur) != base.get(n): print('PULEI (o molde mudou depois do build):', n); continue
            if rows != cur: todo.append((n, cur, rows))
    print(('reverter' if revert else 'gravar'), len(todo), 'moldes')
    if dry or not todo: return
    if '--autorizado' not in sys.argv: raise SystemExit('falta --autorizado')
    if os.environ.get('BEADS_ALTERAR_EXISTENTES') != '1': raise SystemExit('falta BEADS_ALTERAR_EXISTENTES=1')
    bk = os.path.join(HERE, 'backups', 'pre-mini-olhos.js' if not revert else 'pre-mini-olhos-revert.js')
    if os.path.exists(bk):
        root, ext = os.path.splitext(bk); bk = root + datetime.datetime.now().strftime('-%Y%m%d-%H%M%S') + ext
    shutil.copy(PATH, bk); print('cópia inteira em', bk)
    for k in range(0, len(todo), tplfile.MAX_POR_VEZ):
        lote = {n: (o, nr) for n, o, nr in todo[k:k + tplfile.MAX_POR_VEZ]}
        d = tplfile.parse(PATH); allow = set()
        for t in d['items']:
            if t['name'] in lote and t['rows'] == lote[t['name']][0]:
                t['rows'] = lote[t['name']][1]; allow.add(t['id'])
        tplfile.write(PATH, d['legend'], d['cfg'], d['items'], d.get('removed'), do_backup=False, allow=allow)
        print('lote gravado:', len(allow))
    for n, o, nr in todo:
        if revert: applied.pop(n, None)
        else: applied[n] = {'old': applied.get(n, {}).get('old', o), 'new': nr}
    json.dump(applied, open(APPLIED, 'w', encoding='utf-8'), ensure_ascii=False)
    try:
        import make_remessas; make_remessas.write()
    except Exception as e:
        print('remessas.js não atualizado:', e)


def sheet(qs):
    """folhas antes | depois (rosto ampliado com régua e figura inteira)"""
    from PIL import Image, ImageDraw, ImageFont
    from flat import L2HEX
    new = json.load(open(NEW, encoding='utf-8'))
    d = tplfile.parse(PATH); by = {t['name']: t for t in d['items']}
    os.makedirs(OUT, exist_ok=True)

    def draw(rows, scale, crop=None, grid=True):
        H, W = len(rows), len(rows[0]); r0, r1, c0, c1 = crop or (0, H, 0, W); rul = 20
        im = Image.new('RGB', ((c1 - c0) * scale + rul, (r1 - r0) * scale + rul), (255, 255, 255)); dr = ImageDraw.Draw(im)
        try: f = ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf', 10)
        except Exception: f = ImageFont.load_default()
        for j in range(r0, r1):
            for i in range(c0, c1):
                ch = rows[j][i]; x = rul + (i - c0) * scale; y = rul + (j - r0) * scale
                col = ((226, 228, 232) if (i + j) % 2 == 0 else (238, 239, 242)) if ch == '.' else L2HEX[ch]
                dr.rectangle((x, y, x + scale - 1, y + scale - 1), fill=col)
        if grid:
            for i in range(c0, c1 + 1): dr.line((rul + (i - c0) * scale, rul, rul + (i - c0) * scale, im.height), fill=(205, 205, 212))
            for j in range(r0, r1 + 1): dr.line((rul, rul + (j - r0) * scale, im.width, rul + (j - r0) * scale), fill=(205, 205, 212))
            for i in range(c0, c1): dr.text((rul + (i - c0) * scale + 2, 4), str(i), fill=(0, 0, 0), font=f)
            for j in range(r0, r1): dr.text((1, rul + (j - r0) * scale + scale // 2 - 5), str(j), fill=(0, 0, 0), font=f)
        return im

    names = [n for n in new if not qs or any(q.lower() in n.lower() for q in qs)]
    panels = []
    for n in names:
        a = by[n]['rows']; b = new[n]; r0, r1, c0, c1 = REV[n]['win']
        crop = (max(0, r0 - 3), min(len(a), r1 + 4), 0, len(a[0]))
        pa = draw(a, 30, crop); pb = draw(b, 30, crop)
        W = pa.width + pb.width + 30
        # figura inteira (escala de miniatura, parecida com a do app) antes | depois
        fa = draw(a, 9, grid=False); fb = draw(b, 9, grid=False)
        H = max(pa.height, fa.height) + 24
        im = Image.new('RGB', (max(W, fa.width + fb.width + 30), pa.height + fa.height + 50), (255, 255, 255)); dr = ImageDraw.Draw(im)
        try: f = ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf', 14)
        except Exception: f = ImageFont.load_default()
        dr.text((6, 2), n.replace(' (mini)', '') + '   ANTES | DEPOIS', fill=(0, 0, 0), font=f)
        im.paste(pa, (0, 22)); im.paste(pb, (pa.width + 30, 22))
        im.paste(fa, (0, pa.height + 40)); im.paste(fb, (fa.width + 30, pa.height + 40))
        panels.append((n, im))
    for n, im in panels:
        p = os.path.join(OUT, 'mini_olhos_' + ''.join(ch for ch in n.lower() if ch.isalnum())[:40] + '.png')
        im.save(p); print(p, im.size)


if __name__ == '__main__':
    import mini_olhos_defs          # noqa: F401  (preenche o REV do módulo mini_olhos, que é outro objeto que o deste __main__)
    import mini_olhos as _m
    REV.update(_m.REV)
    a = sys.argv[1:]
    if not a or a[0] == 'build': build([x for x in a[1:] if not x.startswith('--')])
    elif a[0] == 'sheet': sheet([x for x in a[1:] if not x.startswith('--')])
    elif a[0] == 'apply': apply(dry='--dry' in a)
    elif a[0] == 'revert': apply(revert=True, dry='--dry' in a)
