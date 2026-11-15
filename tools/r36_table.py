# Tabela da remessa 36 (lida por r36_exfinal.py com exec). idx = posição na lista ordenada por nome de arquivo (o número das folhas src_36_*.png).
# NAMES[idx] = (nome, série); K[idx] = parâmetros de g33.A / da leitura por legenda; MULTI[idx] = objetos de um gráfico só (uma legenda); SKIP[idx] = motivo de ficar de fora.
PAI = 'Paisagens'
UNO = 'UNO'
GEN = 'Genéricos'
ANI = 'Animais'
CHA = 'Chaves e Chapolin'
CAP = dict(fill=False, txtmode='force')          # gráfico com o CÓDIGO escrito em cada conta: célula sem código é vazio mesmo quando fechada por contas (nada de fill_holes)

NAMES.update({
    0: ('Árvore das quatro estações (gráfico)', PAI),
    1: ('Gatinho cavaleiro de armadura e espada (gráfico)', ANI),
    2: ('Carta UNO reverso com corações (gráfico)', UNO),
    5: ('Buquê de rosas azuis (gráfico)', GEN),
    6: ('Buquê de rosas amarelas com laço branco (gráfico)', GEN),
    7: ('Buquê de rosas vermelhas (gráfico)', GEN),
    8: ('Buquê de lírios brancos (gráfico)', GEN),
    9: ('Buquê de campânulas brancas com papel azul (gráfico)', GEN),
    10: ('Buquê de tulipas rosas (gráfico)', GEN),
    11: ('Buquê de margaridas (gráfico)', GEN),
    # 9 personagens do Chaves em pixel art (fundo cinza com grade): cópia fiel, conta por conta
    12: ('Chaves no barril (pixel art)', CHA),
    13: ('Chapolin Colorado (pixel art)', CHA),
    14: ('Professor Girafales (Chaves, pixel art)', CHA),
    15: ('Kiko (Chaves, pixel art)', CHA),
    16: ('Chiquinha (Chaves, pixel art)', CHA),
    17: ('Dona Clotilde (A Bruxa do 71, pixel art)', CHA),
    18: ('Senhora de touca azul e vestido azul (Chaves, pixel art)', CHA),
    19: ('Homem de boné azul, bigode e camiseta cinza (Chaves, pixel art)', CHA),
    20: ('Chaves (pixel art)', CHA),
})

# o fundo destas imagens é cinza (206 a 217) com a grade em cinza mais claro: tudo que for dessa cor é fundo, mesmo sem ligação com a borda (a mediana dos cantos cai no cinza mais claro da coluna da
# esquerda e o detector achava que o fundo já era "claro", então não inundava: os cinzas mais escuros do topo viravam conta D8)
# `thr=256`: nenhuma célula é fundo só por ser clara (o branco 255 dos olhos, camisas e sapatos é conta; só o cinza do fundo é vazio) e `fill=False`: o cinza FECHADO por contas (vão entre o braço e o
# corpo) continua vazio como na imagem, em vez de virar conta D8
GRAYBG = dict(bgcolors='auto', allcomp=True)          # allcomp: TODAS as células que não são o cinza do fundo são conta (regra dele de 2026-11-14: fiel por completo; nada de escolher a maior peça)

# dois gráficos com 4 objetos cada e UMA legenda por gráfico (comidinhas): o gráfico inteiro é lido de uma vez (as contagens da legenda fecham) e cada objeto é recortado depois (None = achado por auto_boxes)
MULTI_KW[3] = dict(CAP, legend='A3:15 A22:41 B17:2 B24:3 B32:4 F16:8 F19:33 F23:59 F25:10 G5:6 G12:20 G13:3 G14:53 H2:54 H3:26 H9:8 H12:72 H13:8 M4:46 M9:34 M12:4 M14:4',
                   grid=dict(px=24.88, py=24.87, ox=24.11, oy=73.44, W=45, H=40), ink=dict(mode='two', thr=160))
MULTI[3] = [('Bolinho cozido (dumpling) kawaii (gráfico)', GEN, None, {}), ('Omurice kawaii (gráfico)', GEN, None, {}), ('Pote com tampa kawaii (gráfico)', GEN, None, {}),
            ('Frigideira com molho de tomate kawaii (gráfico)', GEN, None, {})]
MULTI_KW[4] = dict(CAP, legend='A6:10 A16:4 A21:61 B11:7 B13:29 B14:35 B17:4 B24:5 B26:4 B27:30 B32:6 C27:14 E1:7 F13:14 F21:10 F23:14 F25:7 G5:32 G12:35 G14:59 H2:117 H3:4 H4:48 H13:3 H21:60 M4:6 M9:39 M12:4',
                   grid=dict(px=30.0, py=30.0, ox=28.93, oy=91.98, W=37, H=43), ink=dict(mode='two', thr=160))
MULTI[4] = [('Sanduíche kawaii (gráfico)', GEN, None, {}), ('Hambúrguer kawaii (gráfico)', GEN, None, {}), ('Xícara de matcha kawaii (gráfico)', GEN, None, {}), ('Garrafa kawaii (gráfico)', GEN, None, {})]

K.update({i: dict(GRAYBG) for i in range(12, 21)})
K[18] = dict(GRAYBG, post=lambda rows: rows[:-1])
K[19] = dict(GRAYBG, post=lambda rows: rows[:-1])          # idem: a borda do papel embaixo da captura          # a borda do papel embaixo da captura (cinza claro e branco) caiu numa linha a mais

import r36_graf as G36

# gráficos de texto pequeno demais para o OCR (células de 15 a 17 px, código de 5 a 7 px): vale a COR DAS FICHAS da legenda (a conta da legenda tem a cor da conta no gráfico), a tinta (célula com código
# escrito = conta) e as contagens impressas (húngaro com a capacidade de cada código); onde o OCR não entra, `ocr=False` e `chips_first=True`
def chips_row(x0, pitch, y, codes, dx=(-5, 5), dy=(-9, -6)):
    return lambda idx: G36.patch_chips(idx, [(c, x0 + i * pitch, y) for i, c in enumerate(codes)], dx=dx, dy=dy)


GRID = {
    1: dict(px=16.21, py=16.23, ox=15.45, oy=25.48, W=72, H=72),
    5: dict(px=16.66, py=16.66, ox=15.88, oy=75.97, W=70, H=70),
    8: dict(px=14.79, py=14.8, ox=22.04, oy=65.81, W=78, H=75),
    9: dict(px=13.61, py=13.61, ox=20.48, oy=65.16, W=85, H=86),
    10: dict(px=16.4, py=16.4, ox=25.47, oy=69.84, W=70, H=69),
    11: dict(px=15.55, py=15.55, ox=23.78, oy=66.39, W=74, H=69),
}
NOOCR = dict(CAP, ocr=False, chips_first=True)

K.update({
    # gato cavaleiro 72x72 (1331 contas, 16 cores): marca d'água azul, losangos e linhas guia rosa por cima da grade vazia; a tinta 'single' com limiar 160 não conta o que é claro (conta 1330 de 1331)
    1: dict(NOOCR, legend='H7:460 H17:190 A23:95 G14:88 G17:83 H3:80 H18:78 G9:56 G15:55 G16:50 H4:45 H5:24 F20:14 E19:6 F1:6 E18:1', grid=GRID[1], ink=dict(mode='single', thr=160),
            chips=lambda idx: G36.patch_chips(idx, [('H7', 54, 1276), ('H17', 182, 1276), ('A23', 289, 1276), ('G14', 393, 1276), ('G17', 498, 1276), ('H3', 598, 1276), ('H18', 699, 1276), ('G9', 799, 1276),
                                                    ('G15', 898, 1276), ('G16', 1002, 1276), ('H4', 1104, 1276, -31, -24), ('H5', 69, 1320), ('F20', 169, 1320), ('E19', 268, 1320), ('F1', 352, 1320),
                                                    ('E18', 447, 1320)], dx=(-14, 14), dy=(-12, -8))),          # a ficha do H4 (a 11ª) está coberta pelo logo da rede social: vale a ponta esquerda dela
    # buquê de rosas azuis 70x70 (2287 contas, 12 cores): as 2287 células de COR são exatamente as contas
    5: dict(NOOCR, legend='B9:150 B11:20 B17:118 B23:146 B25:182 C5:138 C6:69 C7:113 C8:103 C20:86 C24:427 D3:735', grid=GRID[5], ink=dict(mode='two', thr=190),
            chips=lambda idx: G36.patch_chips(idx, [(c, 20 + 146.2 * i + 118, 1282.5) for i, c in enumerate(['B9', 'B11', 'B17', 'B23', 'B25', 'C5', 'C6', 'C7'])] +
                                              [(c, 20 + 146.2 * i + 118, 1321) for i, c in enumerate(['C8', 'C20', 'C24', 'D3'])], dx=(-12, 12), dy=(-6, 6))),
    # os 4 buquês "Mard221" (78 a 85 colunas, código de 5 px): linhas guia tracejadas em diagonal e marca d'água por cima da grade vazia saem antes de ler (clean_all)
    8: dict(NOOCR, legend='H12:416 M3:203 B31:189 B27:178 B11:152 B32:112 A1:107 B25:90 B13:76 A24:49 B23:44 B17:16 A3:6 A8:4 B26:4 G13:3', grid=GRID[8], ink=dict(mode='two', thr=160, lines=True), capkw=dict(nb_w=3.0, hole_n=4),
            clean=lambda im: G36.clean_all(im, GRID[8]), chips=chips_row(19.4, 25.6, 1211.8, 'H12 M3 B31 B27 B11 B32 A1 B25 B13 A24 B23 B17 A3 A8 B26 G13'.split())),
    9: dict(NOOCR, legend='C3:444 H2:271 B11:256 C26:185 H12:76 C4:66 B17:65 C10:56 B10:28 A17:25 C22:20 M2:16 C14:12 C18:4', grid=GRID[9], ink=dict(mode='two', thr=160, lines=True), capkw=dict(nb_w=3.0, hole_n=4),
            clean=lambda im: G36.clean_all(im, GRID[9]), chips=chips_row(18.2, 23.5, 1268.2, 'C3 H2 B11 C26 H12 C4 B17 C10 B10 A17 C22 M2 C14 C18'.split())),
    10: dict(NOOCR, legend='E1:373 F9:181 B11:165 F22:163 F19:142 B17:107 E15:97 M3:76 F14:60 G15:54 A11:41 A23:33 E8:13 F24:11 B24:8', grid=GRID[10], ink=dict(mode='two', thr=160, lines=True), capkw=dict(nb_w=3.0, hole_n=4),
             clean=lambda im: G36.clean_all(im, GRID[10]), chips=chips_row(22.0, 28.4, 1241.2, 'E1 F9 B11 F22 F19 B17 E15 M3 F14 G15 A11 A23 E8 F24 B24'.split())),
    11: dict(NOOCR, legend='H21:262 B11:188 A22:144 M2:130 B24:127 B32:110 G19:93 A17:75 A26:67 A1:53 B13:41 B27:14 M5:6', grid=GRID[11], ink=dict(mode='two', thr=160, lines=True), capkw=dict(nb_w=3.0, hole_n=4),
             clean=lambda im: G36.clean_all(im, GRID[11]), chips=chips_row(21.0, 26.9, 1177.0, 'H21 B11 A22 M2 B24 B32 G19 A17 A26 A1 B13 B27 M5'.split())),
})

# a grade de cada gráfico (só as contas, sem régua, título nem legenda) foi medida e conferida com a grade desenhada por cima de cada imagem (colunas e linhas alinhadas com as réguas)
K.update({
    # carta de Uno: 33x50 células de 32 px, o código escrito em cada conta; as 726 contas H01 (a "transparente" do app = H1) viram D8, a regra dele; o texto delas é claro sobre cinza (fraco): a tinta 'two'
    # conta como conta toda célula de COR e só olha o texto escuro nas células claras (as 457 H2)
    2: dict(CAP, legend='H01:726 H2:457 F7:206 F8:37 F15:36 F5:12 F4:6', grid=dict(px=32.26, py=32.24, ox=56.88, oy=99.1, W=33, H=50), ink=dict(mode='two', thr=160)),
    # rosas amarelas 57x65 (2473 contas, 12 cores; os códigos vêm com 2 dígitos: H07, B12…)
    6: dict(CAP, legend='A01:150 A03:236 A05:114 B08:160 B12:219 C27:140 G05:378 G13:128 H02:160 H04:46 H07:619 H12:123', grid=dict(px=19.82, py=19.82, ox=34.35, oy=113.4, W=57, H=65)),
    # árvore das 4 estações 55x76 (3648 contas, 32 cores): a tinta 'single' com limiar alto não conta a marca d'água cinza-clara; o OCR + as contagens da legenda decidem o resto
    0: dict(CAP, legend='A6:70 A7:81 A16:515 A17:89 A22:271 A25:80 B1:19 B11:30 B17:33 B29:48 B32:143 C3:489 C6:97 C27:73 C28:334 D11:92 E1:30 E11:79 E15:42 F11:62 F13:83 F14:6 F24:20 G8:152 G12:54 G14:174 G17:74 G19:12 H2:262 H4:13 M8:17 M12:104',
            grid=dict(px=18.87, py=18.86, ox=20.17, oy=48.87, W=55, H=76), ink=dict(mode='single', thr=130),
            chips=lambda idx: __import__('r36_graf').patch_chips(idx, [('B29', 414, 1531), ('G19', 157, 1587)], dx=(-12, 12), dy=(-15, -9))),          # o OCR não leu nenhuma célula B29 nem G19: a cor da ficha da legenda
    # rosas vermelhas 40x40 (719 contas, 20 cores)
    7: dict(CAP, legend='B11:23 B15:1 B23:60 B32:3 F6:75 F7:3 F8:43 F11:146 F15:4 H2:10 H3:1 H4:13 H6:4 H16:2 H19:125 M7:3 P9:1 R1:116 R12:81 F1:5', grid=dict(px=27.81, py=27.83, ox=42.98, oy=96.65, W=40, H=40)),
})
