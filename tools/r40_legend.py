"""Remessa 40: leitura AUTOMÁTICA da legenda dos gráficos (código, contagem e cor de cada ficha) a partir do OCR da imagem inteira, mais o cabeçalho (total de contas, tamanho).
O OCR (RapidOCR, detecção + reconhecimento) roda uma vez por imagem e fica em tools/out/r40_ocr/<idx>.json ([[texto, x0, y0, x1, y1, score], ...]); aqui só se lê esse cache.
  read_legend(idx, style)  -> dict(entries=[dict(code, n, box, rgb)], sum=<soma>, total=<total impresso ou None>, issues=[...])
Estilos de legenda (cada aplicativo desenha a sua):
  'par'   "A05 (121)" (uma caixa) ou "A12" + "(113)" (duas caixas na mesma fileira): vitrais, folhas de personagens, plantas, "我嘞个豆"
  'below' ficha grande com o código e a contagem ABAIXO (borboletas "Wendy", "MARD 色号"): código = caixa alta, contagem = caixa logo abaixo, mesma coluna
  'right' "H7 331": código e contagem lado a lado (pandas, ibeads)
Os códigos saem normalizados (A05 -> A5, HO6 -> H6). A cor da ficha vem de faixas logo acima e abaixo do texto do código (dentro da ficha). O que o OCR lê torto aparece em `issues` e vai para a tabela (r40_table.py)."""
import os, sys, re, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image

OCR_DIR = os.path.join(HERE, 'out', 'r40_ocr')
ROOT = os.path.dirname(HERE)
LETTERS = 'ABCDEFGHMPQRYWXZNK'
_FIX = {'O': '0', 'o': '0', 'D': '0', 'I': '1', 'l': '1', '|': '1', 'S': '5', 'B': '8', 'Z': '2', 'G': '6', 'T': '1'}


def files():
    import glob
    return sorted(glob.glob(os.path.join(ROOT, 'remessas', 'remessa 40', '*.*')))


def ocr_boxes(idx, strips=True):
    """caixas do OCR da imagem inteira + as das faixas de cima e de baixo (texto pequeno: cabeçalho, legenda), sem repetir a mesma caixa"""
    base = _ocr_whole(idx)
    if not strips: return base
    out = list(base)
    for nm in ('top', 'bot'):
        p = os.path.join(OCR_DIR, f'{idx}_{nm}.json')
        if not os.path.exists(p): continue
        for t, x0, y0, x1, y1, s in json.load(open(p, encoding='utf-8')):
            dup = False
            for u, a0, b0, a1, b1, _ in base:
                ix = min(x1, a1) - max(x0, a0); iy = min(y1, b1) - max(y0, b0)
                if ix > 0 and iy > 0 and ix * iy > 0.5 * min((x1 - x0) * (y1 - y0), (a1 - a0) * (b1 - b0)): dup = True; break
            if not dup: out.append([t, x0, y0, x1, y1, s])
    return out


def _ocr_whole(idx):
    p = os.path.join(OCR_DIR, f'{idx}.json')
    if os.path.exists(p): return json.load(open(p, encoding='utf-8'))
    import logging; logging.disable(logging.CRITICAL)
    from rapidocr import RapidOCR
    r = RapidOCR()(np.array(Image.open(files()[idx]).convert('RGB')))
    items = []
    if r.txts:
        for t, b, s in zip(r.txts, r.boxes, r.scores):
            b = np.array(b); items.append([t, int(b[:, 0].min()), int(b[:, 1].min()), int(b[:, 0].max()), int(b[:, 1].max()), round(float(s), 2)])
    os.makedirs(OCR_DIR, exist_ok=True)
    json.dump(items, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
    return items


def norm_code(t):
    """'A05' -> 'A5'; 'HO6' -> 'H6'; None se não parece um código Mard (1 ou 2 letras + 1 ou 2 dígitos, 1 a 40)"""
    t = re.sub(r'[^A-Za-z0-9|]', '', t)
    m = re.match(r'^([A-Za-z])(.{1,3})$', t)
    if not m: return None
    letter = m.group(1).upper()
    if letter not in LETTERS: return None
    rest = ''.join(_FIX.get(ch, ch) for ch in m.group(2))
    if not rest.isdigit(): return None
    n = int(rest)
    if n < 1 or n > 40: return None
    return f'{letter}{n}'


def _num(t):
    t = re.sub(r'[()（）\s]', '', t).replace('t', '1').replace('O', '0').replace('o', '0').replace('l', '1').replace('I', '1').replace('S', '5').replace('B', '8')
    return int(t) if re.fullmatch(r'\d{1,4}', t) else None


def header_total(idx):
    """o total de contas impresso no cabeçalho ou no rodapé (Mard(4679), 共650颗, Total: 757, 2973 颗, 641 颗...)"""
    items = ocr_boxes(idx)
    txt = ' || '.join(t for t, *_ in items)
    for pt in (r'Mard\s*\(\s*(\d{3,5})\s*\)', r'共\s*(\d{2,5})\s*[颗期]', r'Total\s*[:：]?\s*(\d{2,5})', r'[口日□]\s*(\d{3,5})\s*[颗期频顿]?', r'(\d{3,5})\s*[颗期频顿]'):
        m = re.search(pt, txt)
        if m: return int(m.group(1))
    return None


def header_size(idx):
    txt = ' || '.join(t for t, *_ in ocr_boxes(idx))
    m = re.search(r'(\d{2,3})\s*[x×X]\s*(\d{2,3})', txt)
    return (int(m.group(1)), int(m.group(2))) if m else None


def chip_rgb(im, box, up=6, dn=6, gap=3):
    """cor da ficha: faixas de `up` px acima e `dn` px abaixo da caixa do texto do código (dentro da ficha), largura da caixa; mediana"""
    x0, y0, x1, y1 = (int(round(v)) for v in box)
    H, W, _ = im.shape
    pa = im[max(0, y0 - gap - up):max(0, y0 - gap), max(0, x0):min(W, x1)].reshape(-1, 3)
    pb = im[min(H, y1 + gap):min(H, y1 + gap + dn), max(0, x0):min(W, x1)].reshape(-1, 3)
    pts = np.concatenate([p for p in (pa, pb) if len(p)]) if (len(pa) or len(pb)) else im[y0:y1, x0:x1].reshape(-1, 3)
    return tuple(int(v) for v in np.median(pts, axis=0))


def read_legend(idx, style='par', y_min=0, y_max=None, min_h=0, max_h=999, dx_count=140, verbose=False):
    items = ocr_boxes(idx)
    im = np.array(Image.open(files()[idx]).convert('RGB'))
    H = im.shape[0]
    y_max = y_max or H + 1
    issues = []
    entries = []
    boxes = [(t.strip(), x0, y0, x1, y1) for t, x0, y0, x1, y1, s in items if y0 >= y_min and y1 <= y_max]
    if style == 'par':
        # uma caixa "A05 (121)" ou "A05 (121) B06 (138)" (várias fichas coladas) ou duas caixas "A12" "(113)"
        pend = []
        for t, x0, y0, x1, y1 in boxes:
            h = y1 - y0
            if h < min_h or h > max_h: continue
            parts = re.findall(r'([A-Za-z0O|][A-Za-z0-9O|]{1,3})\s*[（(\[]?\s*([0-9tOolIS]{1,4})\s*[）)\]]?', t)
            m_full = re.fullmatch(r'\s*([A-Za-z][A-Za-z0-9|]{1,3})\s*[（(\[]\s*([0-9tOolIS]{1,4})\s*[）)\],]?\s*', t.replace('、', ' '))
            if m_full:
                c = norm_code(m_full.group(1)); n = _num(m_full.group(2))
                if c and n is not None: entries.append(dict(code=c, n=n, box=(x0, y0, x1, y1), raw=t)); continue
            pend.append((t, x0, y0, x1, y1))
        # duas caixas: código sozinho seguido de "(N)" à direita, na mesma fileira
        codes = [(norm_code(t), x0, y0, x1, y1, t) for t, x0, y0, x1, y1 in pend if norm_code(t) and not re.search(r'\d{3,}', t)]
        nums = [(_num(t), x0, y0, x1, y1, t) for t, x0, y0, x1, y1 in pend if re.fullmatch(r'\s*[（(\[]?\s*[0-9tOolIS]{1,4}\s*[）)\],]?\s*', t) and not norm_code(t) and _num(t) is not None]
        for c, x0, y0, x1, y1, t in codes:
            best = None
            for n, nx0, ny0, nx1, ny1, nt in nums:
                if abs((ny0 + ny1) / 2 - (y0 + y1) / 2) < 0.7 * (y1 - y0 + 4) and 0 <= nx0 - x1 < dx_count:
                    d = nx0 - x1
                    if best is None or d < best[0]: best = (d, n, nt)
            if best: entries.append(dict(code=c, n=best[1], box=(x0, y0, x1, y1), raw=t + ' ' + best[2]))
    elif style == 'below':
        codes = [(norm_code(t), x0, y0, x1, y1, t) for t, x0, y0, x1, y1 in boxes if norm_code(t) and min_h <= (y1 - y0) <= max_h and not re.search(r'\d{3,}', t)]
        nums = [(_num(t), x0, y0, x1, y1, t) for t, x0, y0, x1, y1 in boxes if re.fullmatch(r'\s*[（(]?\s*[0-9tOolIS]{1,4}\s*[）)]?\s*', t) and not norm_code(t) and _num(t) is not None]
        for c, x0, y0, x1, y1, t in codes:
            best = None
            cx = (x0 + x1) / 2
            for n, nx0, ny0, nx1, ny1, nt in nums:
                ncx = (nx0 + nx1) / 2
                if 0 < ny0 - y1 < 140 and abs(ncx - cx) < 0.75 * (x1 - x0 + 30):
                    d = ny0 - y1
                    if best is None or d < best[0]: best = (d, n, nt)
            if best: entries.append(dict(code=c, n=best[1], box=(x0, y0, x1, y1), raw=t + ' ' + best[2]))
    elif style == 'right':
        pend = []
        for t, x0, y0, x1, y1 in boxes:
            h = y1 - y0
            if h < min_h or h > max_h: continue
            m = re.fullmatch(r'\s*([A-Za-z][A-Za-z0-9|]{1,3})\s+([0-9tOolIS]{1,4})\s*', t)
            if m and norm_code(m.group(1)) and _num(m.group(2)) is not None:
                entries.append(dict(code=norm_code(m.group(1)), n=_num(m.group(2)), box=(x0, y0, x0 + (x1 - x0) * len(m.group(1)) / (len(t)), y1), raw=t)); continue
            pend.append((t, x0, y0, x1, y1))
        codes = [(norm_code(t), x0, y0, x1, y1, t) for t, x0, y0, x1, y1 in pend if norm_code(t) and not re.search(r'\d{3,}', t)]
        nums = [(_num(t), x0, y0, x1, y1, t) for t, x0, y0, x1, y1 in pend if re.fullmatch(r'\s*[（(]?\s*[0-9tOolIS]{1,4}\s*[）)]?\s*', t) and not norm_code(t) and _num(t) is not None]
        for c, x0, y0, x1, y1, t in codes:
            best = None
            for n, nx0, ny0, nx1, ny1, nt in nums:
                if abs((ny0 + ny1) / 2 - (y0 + y1) / 2) < 0.8 * (y1 - y0 + 4) and 0 <= nx0 - x1 < dx_count:
                    d = nx0 - x1
                    if best is None or d < best[0]: best = (d, n, nt)
            if best: entries.append(dict(code=c, n=best[1], box=(x0, y0, x1, y1), raw=t + ' ' + best[2]))
    for e in entries: e['rgb'] = chip_rgb(im, e['box'])
    # duplicatas de código (a mesma ficha lida duas vezes) -> fica a de maior contagem?  avisa
    seen = {}
    for e in entries:
        if e['code'] in seen: issues.append(f"código repetido {e['code']}: {seen[e['code']]['n']} e {e['n']}")
        seen[e['code']] = e
    tot = header_total(idx); s = sum(e['n'] for e in entries)
    if tot is not None and s != tot: issues.append(f'soma {s} != total impresso {tot} (dif {tot - s})')
    return dict(entries=entries, sum=s, total=tot, issues=issues)


if __name__ == '__main__':
    idx = int(sys.argv[1]); style = sys.argv[2] if len(sys.argv) > 2 else 'par'
    kw = {}
    for a in sys.argv[3:]:
        k, v = a.split('='); kw[k] = int(v)
    r = read_legend(idx, style, **kw)
    print(idx, style, len(r['entries']), 'fichas; soma', r['sum'], 'total impresso', r['total'], r['issues'])
    print(' '.join(f"{e['code']}:{e['n']}" for e in r['entries']))
