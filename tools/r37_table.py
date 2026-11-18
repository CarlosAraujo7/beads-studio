# Tabela da remessa 37 (lida por r37_exfinal.py com exec). idx = posição na lista ordenada por nome de arquivo (o número das folhas src_37_*.png).
# 0-4: 5 rosas do app 豆画 (Mard, grade 96x96, célula de 12 px, o código escrito em cada conta e a legenda de contagens); 5: rosa em chamas (拼小豆, MARD 221, 2737 contas);
# 6: rosa azul com borboleta (73x103); 7: rosa em chamas (拼豆喵酱, grade de 104 colunas).
import r35_graf as GF
import r36_graf as G36
GEN = 'Genéricos'          # onde ficaram os buquês da remessa 36: ele move se quiser

NAMES.update({
    0: ('Rosa vermelha (gráfico, versão espelhada)', GEN),
    1: ('Rosa cor-de-rosa (gráfico)', GEN),
    2: ('Rosa preta e branca (gráfico)', GEN),
    3: ('Rosa cor de pêssego (gráfico)', GEN),
    4: ('Rosa amarela (gráfico)', GEN),
    5: ('Rosa em chamas (gráfico, MARD 221)', GEN),
    6: ('Rosa azul com borboleta e chamas azuis (gráfico)', GEN),
    7: ('Rosa em chamas de caule inclinado (gráfico)', GEN),
})

# a grade de cada gráfico (só as contas, sem régua nem legenda) foi medida e conferida com a grade desenhada por cima de cada imagem (colunas e linhas alinhadas com as réguas 1..96)
def G96(px, py, ox, oy5):
    return dict(px=px, py=py, ox=ox, oy=oy5 + 5 * py, W=96, H=96)


GRID = {
    0: G96(12.026, 12.038, 11.29, 8.77),
    1: G96(12.032, 12.03, 9.77, 7.77),
    2: G96(12.03, 12.042, 11.25, 4.7),
    3: G96(12.035, 12.03, 11.25, 8.74),
    4: G96(12.03, 12.039, 11.24, 8.81),
}


def leg_chips(g, codes):
    """cor de cada ficha da legenda (8 fichas por linha, 3 linhas; a 1ª ficha começa 2,7 px à direita da borda da grade; as linhas começam 17, 56 e 94 px abaixo do fim da grade)"""
    bottom = g['oy'] + g['H'] * g['py']
    return lambda idx: GF.grid_chips(idx, codes, g['ox'] + 2.7, 144.1, 139, [bottom + 17, bottom + 56, bottom + 94], height=32, per_row=8)


def paint(rects, bgv=(236, 236, 236)):
    """pinta de fundo retângulos (x0, y0, x1, y1) da captura: texto e marca d'água sobre células VAZIAS (nunca sobre conta)"""
    def f(im):
        im = im.copy()
        for x0, y0, x1, y1 in rects: im[y0:y1, x0:x1] = bgv
        return im
    return f


def clean_rose(rects, g, flat=24):
    """a limpeza das rosas: retângulos de texto e marca d'água sobre células vazias, depois o miolo das células FORA do casco da figura (o casco usa `flat` maior: o fundo com a linha guia laranja tem max-min 15)"""
    return lambda im: G36.mask_outside(paint(rects)(im), g, dil=2, flat=flat)[0]


def rose(i, legend, rects=(), ink=None):
    g = GRID[i]; codes = [t.split(':')[0] for t in legend.split()]
    return dict(legend=legend, grid=g, ocr=False, chips_first=True, chips=leg_chips(g, codes), ink=ink or dict(mode='sat', thr=85, sat=40), clean=clean_rose(rects, g))


K.update({
    0: rose(0, 'B11:61 B15:114 B17:86 B23:112 B29:10 F2:56 F3:116 F4:143 F5:46 F7:392 F8:166 F15:152 G17:156', rects=[(20, 100, 250, 200), (680, 1020, 1030, 1135)]),
    1: rose(1, 'B11:57 B15:114 B17:86 B23:112 B29:10 E4:68 E8:171 E12:11 E17:7 E18:104 F9:38 F19:334 F21:112 F22:124 F24:85 G17:156 H8:24', rects=[(630, 680, 870, 760)]),
    2: rose(2, 'F15:3 H2:515 H3:80 H4:95 H5:121 H6:47 H7:601 H10:79 H14:3 H19:7 H22:7 M15:105', rects=[(760, 525, 1020, 610)], ink=dict(mode='lum', thr=70, sat=40, lum=215, dmin=15)),          # 1613 contas de tinta forte ou cor + 50 cinzas de código claro = os 1663 da legenda (lum de 210 a 225 dá o mesmo)
    3: rose(3, 'A23:83 B11:57 B15:114 B17:86 B23:112 B29:10 E14:26 F17:331 G1:67 G2:95 G3:67 G9:18 G15:90 G17:156 G18:16 H12:132 H13:54 H21:99', rects=[(112, 605, 420, 700)]),
    4: rose(4, 'A3:188 A4:131 A5:78 A6:9 A7:351 A8:63 A10:37 A13:35 A14:3 A20:31 A26:152 B11:57 B15:114 B17:86 B23:112 B29:10 G17:156', ink=dict(mode='wm', thr=60, sat=16, lum=225)),          # a marca d'água cinza cobre tudo: conta = miolo colorido E (mais escuro que o fundo OU tinta forte); dá EXATAMENTE as 1613 da legenda, na mesma posição das rosas 1 e 3 (lum de 215 a 228 dá o mesmo)
})


# ---- 5: rosa em chamas (拼小豆, MARD 221, 2737 contas, 33 cores; código de 3 caracteres com zero à esquerda em cada conta e a marca d'água "@ AnanDC" por cima de tudo)
LEG5 = ('H07:18 H16:356 F11:278 G08:11 F10:13 G14:41 F06:11 F07:129 G07:10 G20:9 G13:44 F08:119 F19:10 F15:83 G05:11 F13:9 A22:19 F03:27 A10:70 A24:14 A04:15 F04:107 A14:87 H01:498 '
        'A07:101 A06:172 A03:226 H02:62 A13:9 A26:18 A08:31 A15:20 A16:109')
G5 = dict(px=15.127, py=15.126, ox=13.83, oy=50.8, W=76, H=100)


def chips5(legend, left=6.0, pitch=148.2, y0=1678.0, dy=70.5):
    """a cor de cada ficha da legenda (8 por linha; a parte colorida é a da esquerda, onde está o código): faixa de 6 px logo depois da borda esquerda da ficha"""
    codes = [t.split(':')[0] for t in legend.split()]
    spec = [(c, left + pitch * (i % 8) + 6, y0 + dy * (i // 8), -3, 3) for i, c in enumerate(codes)]
    return lambda idx: G36.patch_chips(idx, spec, dy=(-9, 9))


K[5] = dict(legend=LEG5, grid=G5, ocr=True, whites=('H01', 'H02'), chips=chips5(LEG5), chips_first=False, ink=dict(mode='tmpl', sat=40, lum=160, dmin=60, dstrong=300, nthr=0.55, dil=3))          # dá EXATAMENTE as 2737 da legenda (lum de 150 a 170 e NCC de 0,5 a 0,55 dão o mesmo)


# ---- 6: rosa azul com borboleta e chamas azuis (73x103, 6 placas): a legenda é um borrão (as contagens não se leem), então cada célula vale pela própria evidência (r37_graf.free_graph)
G6 = dict(px=15.583, py=15.59, ox=19.9, oy=15.35, W=73, H=103)
K[6] = dict(grid=G6, free=dict(tmpl=dict(sat=40, lum=130, dmin=60, dstrong=250, nthr=0.55, dil=3), whites=('H01', 'H02'),
                               centers={'C02': (153, 212, 215), 'C05': (16, 142, 192), 'C06': (73, 141, 191), 'C09': (44, 64, 162), 'C11': (40, 186, 189), 'D15': (37, 27, 111), 'H07': (2, 2, 2)}, gain=1.17, refine=False, space='rgb'))


# ---- 7: rosa em chamas de caule inclinado (拼豆喵酱, grade de 104x104, célula de 11,12 px, código de 4 px = ilegível): a legenda dá 15 cores e as contagens (um borrão que fecha em ~2049)
G7 = dict(px=11.122, py=11.122, ox=10.0, oy=19.0, W=104, H=104)
LEG7 = 'A13:350 A10:296 B23:255 F3:248 A1:246 F21:115 F15:93 B26:92 F11:75 B11:75 F6:72 F8:39 F7:38 F9:32 E24:23'
CH7 = {'A13': (245, 199, 112), 'A10': (237, 127, 66), 'B23': (49, 60, 46), 'F3': (235, 81, 72), 'A1': (253, 240, 204), 'F21': (238, 186, 195), 'F15': (200, 12, 50), 'B26': (140, 122, 62), 'F11': (78, 34, 30),
       'B11': (92, 107, 52), 'F6': (134, 52, 48), 'F8': (180, 8, 49), 'F7': (147, 27, 54), 'F9': (220, 106, 127), 'E24': (220, 195, 221)}
K[7] = dict(grid=G7, free=dict(ink=dict(mode='sat', thr=73, sat=40), centers=CH7))          # pertinência: colorida (max-min > 40) OU com o código escrito (desvio >= 73): 2051 células
