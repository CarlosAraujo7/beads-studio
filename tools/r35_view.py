"""Folha de conferência lida do JSON FINAL da remessa 35 (data/final37_120.json + out/r35_all_dump.json), sem reconverter nada (o OCR e o húngaro levam minutos):
   python tools/r35_view.py 2 [--px 11] [--codes]      -> tools/out/r35_view_<idx>.png (o gráfico original ao lado do molde que vai entrar no catálogo)
   python tools/r35_view.py list                        -> lista nome, tamanho, placas e nº de contas de cada molde do JSON"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('BEADPAL', '120')
from PIL import Image, ImageDraw
import palette
from r35_big import render
import glob

OUT = os.path.join(HERE, 'out')
items = json.load(open(os.path.join(HERE, 'data', 'final37_120.json'), encoding='utf-8'))
dump = json.load(open(os.path.join(OUT, 'r35_all_dump.json'), encoding='utf-8'))          # [nome, idx da imagem, dims brutas, nº de contas brutas, série, dims finais]
F = sorted(glob.glob(os.path.join(os.path.dirname(HERE), 'remessas', 'remessa 35', '*.*')))


def plates(rows): return -(-max(len(x) for x in rows) // 50) * -(-len(rows) // 50)


if sys.argv[1] == 'list':
    for it, d in zip(items, dump):
        rows = it[2]; print('%2d  %-70s %3dx%-3d %d placa(s) %5d contas  [%s]' % (d[1], it[0][:70], len(rows[0]), len(rows), plates(rows), sum(c != '.' for r in rows for c in r), it[1]))
    print(len(items), 'moldes')
    sys.exit()

idx = int(sys.argv[1]); px = int(sys.argv[sys.argv.index('--px') + 1]) if '--px' in sys.argv else 12; codes = '--codes' in sys.argv
tiles = []
for it, d in zip(items, dump):
    if d[1] != idx: continue
    mold = render(it[2], px, codes)
    src = Image.open(F[idx]).convert('RGB'); s = mold.height / src.height; src = src.resize((max(1, int(src.width * s)), mold.height), Image.LANCZOS)
    t = Image.new('RGB', (src.width + mold.width + 30, mold.height + 26), (40, 40, 44)); dd = ImageDraw.Draw(t)
    dd.text((4, 4), f'{idx}: {it[0][:70]}  {len(it[2][0])}x{len(it[2])}  {plates(it[2])} placa(s)', fill=(255, 255, 0)); t.paste(src, (4, 22)); t.paste(mold, (src.width + 18, 22)); tiles.append(t)
if not tiles: print('nada para o índice', idx); sys.exit()
p = os.path.join(OUT, f'r35_view_{idx}.png'); tiles[0].save(p); print(p, tiles[0].size)
