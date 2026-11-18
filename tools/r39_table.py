# Tabela da remessa 39 (lida por r39_exfinal.py com exec). idx = posição na lista ordenada por nome de arquivo (o número das folhas src_39_*.png).
# 24 gráficos: Eeveelutions (0 Umbreon, 1 Glaceon, 4 Jolteon, 6 Flareon, 8 Vaporeon, 9 Espeon, 13 Leafeon, 16 Eevee, 17 Sylveon), super-heróis chibi (3, 5, 7, 10, 14, 15, 18, 19, 20, 21, 23), Tom e Jerry (11),
# a rosa colorida (2), um personagem roxo de Divertida Mente (12) e o velho de chapéu (22).
def LET(code):
    """a letra do molde de uma conta do kit pelo código Pindou (C16, H7…)"""
    return next(c['letter'] for c in r5._A_COL if c['code'] == code)


POK = 'Pokémon'
MAR = 'Marvel'
DC = 'DC Comics'

DEFAULT['lab_tol'] = 4.0          # tons a ΔE <= 4 (ruído de JPEG) viram um só: (17,39,66) e (15,41,74) do Umbreon caíam em contas diferentes (H7 e D15) por 1 de ΔE

NAMES.update({
    0: ('Umbreon (gráfico)', POK),
    1: ('Glaceon (gráfico)', POK),
    2: ('Rosa colorida (gráfico)', 'Genéricos'),
    3: ('Mulher-Maravilha (chibi, gráfico)', DC),
    4: ('Jolteon (gráfico)', POK),
    5: ('Daredevil (chibi, gráfico)', MAR),
    6: ('Flareon (gráfico)', POK),
    7: ('Daredevil (chibi, traje vermelho, gráfico)', MAR),
    8: ('Vaporeon (gráfico)', POK),
    9: ('Espeon (gráfico)', POK),
    10: ('Wolverine (chibi, gráfico)', MAR),
    11: ('Tom e Jerry (reis, gráfico)', 'Tom e Jerry'),
    12: ('Personagem roxo de Divertida Mente (gráfico)', 'Divertida Mente'),
    13: ('Leafeon (gráfico)', POK),
    14: ('John Constantine (chibi, gráfico)', DC),
    15: ('Magneto (chibi, fundo verde, gráfico)', MAR),
    16: ('Eevee (gráfico)', POK),
    17: ('Sylveon (gráfico)', POK),
    18: ('Magneto (chibi, gráfico)', MAR),
    19: ('Batman (chibi, gráfico)', DC),
    20: ('Superman (chibi, gráfico)', DC),
    21: ('Cyclops (chibi, gráfico)', MAR),
    22: ('Velho de chapéu de palha e jaqueta azul (gráfico)', 'Genéricos'),
    23: ('Shazam (chibi, gráfico)', DC),
})


# ---- 2: rosa colorida (千岛 "拼豆图纸 一键生成", 38 × 50, Mard-221, 864 contas): o código escrito em cada conta e a legenda de contagens ficam no pé da captura -> a leitura por legenda (r35_graf.cap_graph via
# r37_exfinal.A_raw): cada célula COM tinta é uma conta, as contagens por código saem EXATAS (a soma da legenda = 864 = o total do cabeçalho); a cor de cada código é a da ficha da legenda
LEG2 = ('A01:83 A17:17 B11:7 B17:31 B21:15 B25:57 C10:8 C14:26 C23:98 C24:17 D02:9 D09:35 D24:15 E12:66 F16:50 F22:82 F23:23 F24:95 F25:11 G15:56 H02:18 M03:42 M05:3')
G2 = dict(px=17.553, py=17.519, ox=25.43, oy=110.76, W=38, H=50)


# as 18 H02 (conta branca com o código escrito), conferidas olhando a captura ampliada (linha, coluna a partir de 1). A pertinência (quais células são conta) NÃO sai da tinta: a linha da grade que entra no miolo de
# 27 células vazias contava como tinta e a atribuição trocava as brancas de lugar (2 H02 ficavam vazias e 2 células vazias levavam o H02). Conta = célula com o ANEL colorido (mínimo < 240: 855 células) mais as 18 H02
# (nove delas já têm o anel colorido pelo texto) = EXATAMENTE as 864 da legenda e do cabeçalho "38 × 50, Mard-221, 864颗"
TRUE_H02 = {(27, 21), (27, 22), (28, 20), (28, 21), (29, 20), (30, 20), (31, 20), (32, 20), (32, 21), (33, 20), (35, 18), (36, 16), (36, 17), (36, 18), (37, 15), (37, 17), (37, 18), (38, 18)}


def rose_fn():
    import r35_graf as GF
    import r36_graf as G36
    import r37_graf as G37
    F[:] = X.FILES38          # (os imports mexem na lista de arquivos: volta a desta remessa)
    codes = [t.split(':')[0] for t in LEG2.split()]
    spec = []
    for i, c in enumerate(codes):
        row, k = (0, i) if i < 14 else (1, i - 14)
        spec.append((c, 22.3 + 49.3 * k, 1054 if row == 0 else 1120, -2, 2))          # a faixa da ficha onde só tem a cor (a esquerda do quadradinho, o código fica no meio)
    chips = G36.patch_chips(2, spec, dy=(-9, 9))
    ring = G37.ring_cells(2, G2).astype(int)
    mask = ring.min(axis=2) < 240
    for r, c in TRUE_H02: mask[r - 1, c - 1] = True
    assert int(mask.sum()) == 864, int(mask.sum())
    old = GF._ink
    GF._ink = lambda im, grid, r, c, margin=None, thr=70.0: 1.0 if mask[r, c] else 0.0          # tinta = conta, exatamente as 864 células
    try:
        with G37.plain_nearest():
            raw = GF.cap_graph(2, G2, LEG2, name=CUR[0], chips=chips, chips_first=True, chips_final=True, ocr=True, force={'H1': 'D8', 'H01': 'D8', 'B25': 'B8', 'B21': 'B15'})          # B25 (verde-acinzentado) caía no B11 (oliva) = o mesmo do código B11: o B8 mantém os dois tons separados; B21 (azul-petróleo escuro das folhas) ia para o cinza H5 (empate de 0,6 de ΔE com a B15 verde-escura: a B15 tem a cor, o H5 não)
    finally:
        GF._ink = old
    LAST['raw'] = (len(raw[0]), len(raw)); LAST['n'] = sum(c != '.' for r in raw for c in r)
    return fin(raw)


K[2] = dict(fn=rose_fn, nodefault=True)
NAMES[12] = ('Medo (Divertida Mente, gráfico)', 'Divertida Mente')          # o personagem roxo e magro de gravata-borboleta vermelha e camisa branca é o Medo


# ---- 11: Tom e Jerry de reis: duas figuras na mesma captura (47 x 34, código escrito em cada célula: "H1" = vazio, "H21"/"H22" = branco/cinza claro): o branco fechado pelo contorno é conta (conferido: a largura do
# texto separa "H1" de "H21": as 160 células de texto largo são exatamente as que viram conta e as 651 de texto estreito ficam vazias). Cada personagem vira um molde (como as folhas de várias figuras)
_TJ = {}


def _cols_empty_runs(rows):
    W = len(rows[0]); empty = [all(r[x] == '.' for r in rows) for x in range(W)]
    runs = []; x = 0
    while x < W:
        if empty[x]:
            y = x
            while y + 1 < W and empty[y + 1]: y += 1
            runs.append((x, y)); x = y + 1
        else: x += 1
    return runs


def tj_part(k):
    def f():
        if 'rows' not in _TJ:
            _TJ['rows'] = A(11, **DEFAULT)()
            _TJ['n'] = LAST.get('n')
        rows = _TJ['rows']
        runs = [r for r in _cols_empty_runs(rows) if r[0] > 0 and r[1] < len(rows[0]) - 1]
        a, b = max(runs, key=lambda r: r[1] - r[0])          # o maior vão vazio entre as duas figuras
        part = [r[:a] for r in rows] if k == 0 else [r[b + 1:] for r in rows]
        part = O.trim(part)
        LAST['raw'] = (len(part[0]), len(part)); LAST['n'] = sum(c != '.' for r in part for c in r)
        return part
    return f


SHEETB[11] = [
    ('Tom (Tom e Jerry, rei, gráfico)', 'Tom e Jerry', dict(fn=tj_part(0))),
    ('Jerry (Tom e Jerry, rei, gráfico)', 'Tom e Jerry', dict(fn=tj_part(1))),
]


# ---- 16: Eevee em ponto-cruz (birdie stitching, 37 x 47 pontos): a tabela de cores (a "chave") fica à direita do gráfico e não é desenho: a caixa pega só o gráfico
K[16] = dict(box=(0, 0, 398, 506), ext=False, ruler=False)

# ---- 19: Batman: o capuz é cinza escuro (66,66,66) e o contorno é preto; o kit só tem o H7 para os dois (o mais parecido de cada um) e o capuz virava a mesma conta do contorno: o capuz vai para o H5
K[19] = dict(colmap=[((66, 66, 66), 14, LET('H5'))])

# ---- 22: velho de chapéu em fundo de xadrez "transparente" (quadradinhos brancos 255 e cinza 200 do tamanho das contas): os dois são fundo. A barba é cinza-lilás (195,195,207), com croma, e não é fundo.
# O quadradinho branco entre as botas é do xadrez (um vão de fundo da figura): fica vazio, nada é preenchido (LEI DA FIDELIDADE)
K[22] = dict(thr=190, sat=7, fill=False)


# ---- REPETIDAS (ponto 7 da LEI DA FIDELIDADE: molde igual a um que já está no catálogo NÃO entra; conferido em 2026-11-17 célula por célula contra o catálogo inteiro):
#   3  = Mulher-Maravilha (chibi, gráfico): o MESMO desenho de "Mulher-Maravilha (chibi, pixel)" (345 contas, 1 só de forma diferente; mudam só as letras de cor: o ouro, o azul-marinho do saiote e as luvas)
#   20 = Superman (chibi, gráfico): o MESMO desenho de "Superman (chibi)" (417 contas, 0 de forma diferente; mudam só letras de cor quase iguais)
# (o Wolverine, o Cyclops, o John Constantine e os outros chibis usam o mesmo molde de corpo da série, mas são desenhos e cores DIFERENTES dos do catálogo: entram)
SKIP[3] = 'igual a "Mulher-Maravilha (chibi, pixel)"'
SKIP[20] = 'igual a "Superman (chibi)"'
