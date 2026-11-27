"""ALPHONSE ELRIC (Fullmetal Alchemist, armadura, corpo inteiro, gráfico) REFEITO NO TAMANHO ORIGINAL (2026-11-26; pedido dele: "só sinto que a parte no topo superior ficou meio cortada, dá uma olhada no
original e ajusta… pode ficar do tamanho maior que 1 placa").
   BEADPAL=120 python tools/alphonse_fiel.py            lê a imagem (remessa 33, idx 110) pelos CÓDIGOS impressos e grava tools/data/alphonse_corpo_inteiro_fiel.json + tools/out/alphonse_fiel.png (só leitura do catálogo)
O que estava errado no molde do catálogo (44×50, 1373 contas): a captura (Mard221, 56×67 células, 'Total 1546') tem a figura em 51×58 (1545 contas lidas por cor) e o `fit50` da remessa 33 a reduziu para 1 placa
tirando 7 colunas e 8 linhas, entre elas as do topo (o arco da arma e o alto do elmo). Agora o tamanho é o ORIGINAL (51×58 = 4 placas) e cada conta é a conta do código escrito nela (LEI DA FIDELIDADE):
  - leitura por OCR + húngaro com a CAPACIDADE de cada código = a legenda impressa (r35_graf.cap_graph): as 13 contagens saem IGUAIS à legenda (soma 1546), nenhuma célula em que o OCR leu um código e a atribuição pôs outro;
  - a conta do kit de cada código é a que a conversão por cor da remessa 33 (2026-11-10, a que ele aprovou, SEM as translúcidas que só entraram em 2026-11-17) já usava, aplicada POR CÓDIGO; o que muda em relação
    àquela conversão no tamanho original: as 110 contas H5 que viravam preto H7 (o H5 do gráfico é cinza escuro e o kit tem H5 e H7 separados), 5 contas soltas de ruído de cor (H7→H6, H3→H4 ×2, H5→H4 ×2) e a conta H1
    (transparente → D8) que a conversão por cor tomava por papel. As 13 contas H6 do gráfico (cinza quase preto, (46,43,46) = a cor do H7 do kit) ficam H7 como antes: o `cap_graph` as separava do H7 e as mandava para a
    translúcida R13 (Grafite), que o molde antigo não tinha;
  - o `fin` só apara a borda vazia (nada é reduzido, ligado nem preenchido)."""
import os, sys, json, glob, collections
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
os.environ.setdefault('BEADPAL', '120')
import r37_exfinal as X
import palette as P
import r36_graf as G36, r37_graf as G37, r35_graf as GF
from r28_exfinal import r5

IDX = 110
NOME = 'Alphonse Elric (Fullmetal Alchemist, armadura, corpo inteiro, gráfico)'
SRC = sorted(glob.glob(os.path.join(ROOT, 'remessas', 'remessa 33', '*.*')))[IDX]          # photo_007(8).webp, 1200×1562
OUT_JSON = os.path.join(HERE, 'data', 'alphonse_corpo_inteiro_fiel.json')
OUT_PNG = os.path.join(HERE, 'out', 'alphonse_fiel.png')

LEG = 'C19:201 C23:93 G14:8 G17:10 H1:1 H3:72 H5:338 H6:13 H7:416 H20:346 H22:2 M3:7 M15:39'          # a legenda impressa (soma 1546 = "所需豆子数量: 1546")
GRID = dict(px=20.304, py=20.313, ox=30.134, oy=85.46, W=56, H=67)          # as 56 colunas × 67 linhas do gráfico, na imagem inteira (a régua e a legenda ficam de fora)
FICHAS = [(10, 42), (44, 78), (80, 113), (114, 147), (151, 183), (186, 218), (221, 253), (257, 288), (292, 323), (327, 359), (362, 394), (397, 429), (432, 464)]          # x das 13 fichas da legenda (y 1476..1522); G14 e G17 são coladas
CY = 1476 + 23
# a conta do kit de cada código do gráfico (a que a conversão por cor já usava; um código = uma conta, e códigos distintos que o kit separa não se juntam: H3 e H20 ficam H3 e H4, H5 e H7 ficam H5 e H7;
# o kit não separa o H6 e o G17 do gráfico do H7: cinza quase preto e marrom escuro caem no preto H7, como no molde que já estava no catálogo)
TAB = {'C19': 'H6', 'C23': 'C14', 'G14': 'G17', 'G17': 'H7', 'H1': 'D8', 'H3': 'H3', 'H5': 'H5', 'H6': 'H7', 'H7': 'H7', 'H20': 'H4', 'H22': 'D8', 'M3': 'H4', 'M15': 'H4'}


def ler():
    X.F[:] = [SRC]
    codes = [t.split(':')[0] for t in LEG.split()]
    chips = G36.patch_chips(0, [(codes[i], (a + b) / 2.0, CY) for i, (a, b) in enumerate(FICHAS)], dx=(-10, 10), dy=(-12, -8))
    r5.SKIN_ON = False
    dbg = {}
    with G36.ink_mode(dict(mode='single', thr=140)), G37.plain_nearest():
        GF.cap_graph(0, GRID, LEG, name=NOME, chips=chips, fix=None, force={'H1': 'D8', 'H01': 'D8'}, ocr=True, chips_first=False, dbg=dbg, chips_final=True)
    return {k: c for k, c in dbg['got'].items()}


def montar(got):
    c2l = {c['code']: c['letter'] for c in P.ALL}
    grid = [['.'] * GRID['W'] for _ in range(GRID['H'])]
    for (r, c), code in got.items(): grid[r][c] = c2l[TAB[code]]
    rows = [''.join(r) for r in grid]
    ys = [y for y, r in enumerate(rows) if r.strip('.')]; xs = [x for r in rows for x, ch in enumerate(r) if ch != '.']
    return [r[min(xs):max(xs) + 1] for r in rows[min(ys):max(ys) + 1]], (min(ys), min(xs))


def conferir(got, rows):
    want = {t.split(':')[0]: int(t.split(':')[1]) for t in LEG.split()}
    have = collections.Counter(got.values())
    assert dict(have) == want, ('contagens por código diferentes da legenda', dict(have), want)
    n = sum(ch != '.' for r in rows for ch in r)
    assert n == sum(want.values()) == 1546, n
    assert len({len(r) for r in rows}) == 1
    return n


def folha(rows, path, sc=11):
    rgb = {c['letter']: tuple(int(c['hex'].lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)) for c in P.ALL}
    im = Image.new('RGB', (len(rows[0]) * sc, len(rows) * sc), (98, 70, 140)); d = ImageDraw.Draw(im)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != '.': d.rectangle((x * sc, y * sc, x * sc + sc - 1, y * sc + sc - 1), fill=rgb[ch])
    im.save(path)


if __name__ == '__main__':
    got = ler()
    rows, off = montar(got)
    n = conferir(got, rows)
    print('%s: %dx%d, %d contas (= legenda), deslocamento da caixa (linha, coluna) %s; placas %d' % (NOME, len(rows[0]), len(rows), n, off, -(-len(rows[0]) // 50) * -(-len(rows) // 50)))
    json.dump({'nome': NOME, 'rows': rows, 'tab': TAB, 'legenda': LEG}, open(OUT_JSON, 'w', encoding='utf-8'), ensure_ascii=False)
    os.makedirs(os.path.dirname(OUT_PNG), exist_ok=True); folha(rows, OUT_PNG)
    print('gravado', OUT_JSON, 'e', OUT_PNG)
