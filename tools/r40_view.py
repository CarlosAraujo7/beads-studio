"""Remessa 40: mosaicos de conferência lidos do JSON FINAL (data/final42_120.json), sem reconverter nada: todos os moldes que vão para o catálogo, na escala do app, com o nome, o tamanho e o nº de contas.
   python tools/r40_view.py list                  -> nome, tamanho, placas e nº de contas de cada molde
   python tools/r40_view.py mosaic [--px 7] [--per 30]   -> tools/out/remessa40_moldes_N.png"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('BEADPAL', '120')
sys.stdout.reconfigure(encoding='utf-8')
from PIL import Image, ImageDraw
import palette

OUT = os.path.join(HERE, 'out')
items = json.load(open(os.path.join(HERE, 'data', 'final42_120.json'), encoding='utf-8'))


def plates(rows): return -(-max(len(x) for x in rows) // 50) * -(-len(rows) // 50)


if sys.argv[1] == 'list':
    for i, it in enumerate(items):
        rows = it[2]; print('%3d  %-74s %3dx%-3d %d placa(s) %5d contas  [%s]' % (i, it[0][:74], len(rows[0]), len(rows), plates(rows), sum(c != '.' for r in rows for c in r), it[1]))
    print(len(items), 'moldes,', sum(plates(it[2]) > 1 for it in items), 'de mais de 1 placa')
    sys.exit()

px = int(sys.argv[sys.argv.index('--px') + 1]) if '--px' in sys.argv else 7
per = int(sys.argv[sys.argv.index('--per') + 1]) if '--per' in sys.argv else 30
HEX = {c['letter']: c['hex'] for c in palette.ALL}


def render(rows, px, bg=(88, 66, 130)):
    h, w = len(rows), max(len(r) for r in rows)
    im = Image.new('RGB', (w * px, h * px), bg); d = ImageDraw.Draw(im)
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c == '.' or c not in HEX: continue
            hx = HEX[c].lstrip('#'); col = tuple(int(hx[i:i + 2], 16) for i in (0, 2, 4))
            d.rectangle((x * px, y * px, (x + 1) * px - 1, (y + 1) * px - 1), fill=col)
    return im


def mosaic(its, path, width=2400):
    tiles = []
    for n, it in enumerate(its):
        m = render(it[2], px if max(len(it[2][0]), len(it[2])) <= 40 else max(3, px - 3))
        lab = '%s %dx%d %dc' % (it[0][:34], len(it[2][0]), len(it[2]), sum(c != '.' for r in it[2] for c in r))
        t = Image.new('RGB', (max(m.width, 190) + 8, m.height + 16), (40, 40, 44)); ImageDraw.Draw(t).text((3, 2), lab, fill=(255, 255, 0)); t.paste(m, (4, 14)); tiles.append(t)
    x = y = rowh = 0; pos = []
    for t in tiles:
        if x + t.width > width: x = 0; y += rowh + 4; rowh = 0
        pos.append((x, y)); x += t.width + 4; rowh = max(rowh, t.height)
    sheet = Image.new('RGB', (width, y + rowh + 4), (40, 40, 44))
    for t, p in zip(tiles, pos): sheet.paste(t, p)
    sheet.save(path); return sheet.size


for k in range(0, len(items), per):
    p = os.path.join(OUT, 'remessa40_moldes_%d.png' % (k // per + 1))
    print(p, mosaic(items[k:k + per], p))
