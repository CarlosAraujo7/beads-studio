"""Folha de conferência lida do JSON FINAL da remessa 36 (data/final38_120.json + out/r36_all_dump.json), sem reconverter nada (o OCR e o húngaro levam minutos):
   python tools/r36_view.py list                                   -> nome, tamanho, placas e nº de contas de cada molde do JSON
   python tools/r36_view.py 0,1,2 [--px 11] [--codes] [--cols 1]   -> tools/out/r36_view_<primeiro>.png (o gráfico original ao lado do molde que vai entrar no catálogo; vários moldes numa folha)"""
import os, sys, json, glob
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('BEADPAL', '120')
from PIL import Image, ImageDraw
import palette

OUT = os.path.join(HERE, 'out')
items = json.load(open(os.path.join(HERE, 'data', 'final38_120.json'), encoding='utf-8'))
dump = json.load(open(os.path.join(OUT, 'r36_all_dump.json'), encoding='utf-8'))          # [nome, idx da imagem, dims brutas, nº de contas brutas, série, dims finais]
F = sorted(glob.glob(os.path.join(os.path.dirname(HERE), 'remessas', 'remessa 36', '*.*')))


def render(rows, px=14, codes=False, bg=(88, 66, 130)):
    from r35_big import render as R35
    return R35(rows, px, codes, bg)


def plates(rows): return -(-max(len(x) for x in rows) // 50) * -(-len(rows) // 50)


if sys.argv[1] == 'list':
    for it, d in zip(items, dump):
        rows = it[2]; print('%2d  %-70s %3dx%-3d %d placa(s) %5d contas  [%s]' % (d[1], it[0][:70], len(rows[0]), len(rows), plates(rows), sum(c != '.' for r in rows for c in r), it[1]))
    print(len(items), 'moldes')
    sys.exit()

sel = {int(v) for v in sys.argv[1].split(',')}
px = int(sys.argv[sys.argv.index('--px') + 1]) if '--px' in sys.argv else 12; codes = '--codes' in sys.argv
cols = int(sys.argv[sys.argv.index('--cols') + 1]) if '--cols' in sys.argv else 1
tiles = []
for it, d in zip(items, dump):
    if d[1] not in sel: continue
    mold = render(it[2], px, codes)
    src = Image.open(F[d[1]]).convert('RGB'); s = mold.height / src.height; src = src.resize((max(1, int(src.width * s)), mold.height), Image.LANCZOS)
    t = Image.new('RGB', (src.width + mold.width + 30, mold.height + 26), (40, 40, 44)); dd = ImageDraw.Draw(t)
    dd.text((4, 4), f'{d[1]}: {it[0][:70]}  {len(it[2][0])}x{len(it[2])}  {plates(it[2])} placa(s)  {sum(c != "." for r in it[2] for c in r)} contas', fill=(255, 255, 0)); t.paste(src, (4, 22)); t.paste(mold, (src.width + 18, 22)); tiles.append(t)
if not tiles: print('nada'); sys.exit()
W = sum(t.width for t in tiles[:cols]) + 10 * (cols - 1); rows_ = [tiles[k:k + cols] for k in range(0, len(tiles), cols)]
H = sum(max(t.height for t in g) + 10 for g in rows_)
sh = Image.new('RGB', (max(sum(t.width for t in g) + 10 * (len(g) - 1) for g in rows_), H), (40, 40, 44)); y = 0
for g in rows_:
    x = 0
    for t in g: sh.paste(t, (x, y)); x += t.width + 10
    y += max(t.height for t in g) + 10
p = os.path.join(OUT, f'r36_view_{min(sel)}.png'); sh.save(p); print(p, sh.size)
