"""Folhas GRANDES de conferência da remessa 35: o gráfico original (recorte) ao lado do molde desenhado conta por conta (14 px por conta, cor do kit, código do kit escrito quando cabe).
   BEADPAL=120 python tools/r35_big.py 15,16,18 [--px 16] [--cols 2] [--codes]     -> tools/out/r35_big_<primeiro índice>.png
Só LÊ (não grava nada no catálogo): converte pelos mesmos parâmetros do r35_exfinal (tabela + OCR com legenda quando há)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('BEADPAL', '120')
sys.argv_saved = sys.argv; sys.argv = sys.argv[:1]
import r35_exfinal as X
sys.argv = sys.argv_saved
from PIL import Image, ImageDraw, ImageFont
import palette


def render(rows, px=14, codes=False, bg=(88, 66, 130)):
    H = len(rows); W = max(len(r) for r in rows)
    im = Image.new('RGB', (W * px + 2, H * px + 2), bg); d = ImageDraw.Draw(im)
    hexl = palette.HEX_BY_LETTER; leg = palette.LEGEND
    try: font = ImageFont.truetype('arial.ttf', max(7, px // 2 - 1))
    except Exception: font = None
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == '.': continue
            hx = hexl.get(ch, '888888'); col = tuple(int(hx[i:i + 2], 16) for i in (0, 2, 4))
            d.rectangle([x * px + 1, y * px + 1, (x + 1) * px - 1, (y + 1) * px - 1], fill=col, outline=(0, 0, 0))
            if codes and font:
                lum = 0.3 * col[0] + 0.59 * col[1] + 0.11 * col[2]
                d.text((x * px + 3, y * px + px // 4), leg.get(ch, '?'), fill=(255, 255, 255) if lum < 130 else (0, 0, 0), font=font)
    return im


def main():
    a = sys.argv[1]; sel = {int(v) for v in a.split(',')}
    px = int(sys.argv[sys.argv.index('--px') + 1]) if '--px' in sys.argv else 14
    cols = int(sys.argv[sys.argv.index('--cols') + 1]) if '--cols' in sys.argv else 2
    codes = '--codes' in sys.argv
    cfg = X.build(); one, _ = X.run(cfg, sel)
    tiles = []
    for n, g, r in one:
        mold = render(r, px, codes)
        src = X.R.source_img(X.IDX[n], X.BOX.get(n))
        s = mold.height / src.height; src = src.resize((max(1, int(src.width * s)), mold.height), Image.LANCZOS)
        t = Image.new('RGB', (src.width + mold.width + 30, mold.height + 26), (40, 40, 44)); dd = ImageDraw.Draw(t)
        dd.text((4, 4), f'{X.IDX[n]}: {n[:60]}  {len(r[0])}x{len(r)}', fill=(255, 255, 0)); t.paste(src, (4, 22)); t.paste(mold, (src.width + 18, 22))
        tiles.append(t)
    if not tiles: print('nada'); return
    first = min(sel); out = []
    for k in range(0, len(tiles), cols):
        grp = tiles[k:k + cols]; W = sum(t.width for t in grp) + 10 * (len(grp) - 1); H = max(t.height for t in grp)
        sh = Image.new('RGB', (W, H), (40, 40, 44)); x = 0
        for t in grp: sh.paste(t, (x, 0)); x += t.width + 10
        p = os.path.join(X.OUT, f'r35_big_{first}_{k // cols}.png'); sh.save(p); out.append(p)
    print('\n'.join(out))


if __name__ == '__main__':
    main()
