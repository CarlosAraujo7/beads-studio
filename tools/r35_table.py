# Tabela da remessa 35 (lida por r35_exfinal.py com exec). idx = posição na lista ordenada por nome de arquivo (o número das folhas src_35_*.png).
# NAMES[idx] = (nome, série); K[idx] = parâmetros de g33.A; SKIP[idx] = motivo de ficar de fora; SHEETB[idx] = [(nome, série, caixa em pixels, parâmetros de g33.A), ...] (folhas com várias figuras, cada uma na PRÓPRIA grade);
# SHEET[idx] = ([nomes em ordem de leitura], parâmetros de g33.figures) (folhas com uma grade só). POST[nome] = função rows -> rows depois da conversão.
DIS = 'Disney'
TS = 'Toy Story'
ANI = 'Animais'
NAT = 'Natal'
PAI = 'Paisagens'
GEN = 'Genéricos'

NAMES.update({
    2: ('Jardim japonês com patinho e cerejeira (Mard 3003, gráfico)', PAI),
    3: ('Hibisco azul (flor, gráfico)', GEN),
    4: ('Flor de lótus rosa (gráfico)', GEN),
    5: ('Unicórnio de crina e cauda arco-íris (gráfico)', ANI),
    6: ('Pavão (gráfico)', ANI),
    7: ('Ganso de faixa azul (gráfico)', ANI),
    8: ('Rena Rudolph filhote (gráfico)', NAT),
    9: ('Borboleta azul (gráfico)', ANI),
    10: ('Tubarão-baleia azul (gráfico)', ANI),
    11: ('Papai Noel (gráfico)', NAT),
    12: ('Pinguim de gorro de Natal (gráfico)', NAT),
    13: ('Urso polar de cachecol (gráfico)', NAT),
    14: ('Rena Rudolph de gorro de Natal (gráfico)', NAT),
    15: ('Aurora (A Bela Adormecida, chibi, gráfico)', DIS),
    16: ('Cinderela (chibi, gráfico)', DIS),
    17: ('Ovo (gráfico)', GEN),
    18: ('Branca de Neve (chibi, gráfico)', DIS),
    19: ('Pintinho saindo do ovo (gráfico)', ANI),
    20: ('Rapunzel (Enrolados, chibi, gráfico)', DIS),
    21: ('Pintinho (gráfico)', ANI),
    22: ('Bela (A Bela e a Fera, chibi, gráfico)', DIS),
    23: ('Galinha pequena (gráfico)', ANI),
    24: ('Tiana (A Princesa e o Sapo, chibi, gráfico)', DIS),
    25: ('Galinha (gráfico)', ANI),
    26: ('Merida (Valente, chibi, gráfico)', DIS),
    27: ('Frango assado (gráfico)', GEN),
    28: ('Ariel (A Pequena Sereia, chibi, gráfico)', DIS),
    29: ('Elsa (Frozen, chibi, gráfico)', DIS),
    30: ('Anna (Frozen, chibi, gráfico)', DIS),
    31: ('Jasmine (Aladdin, chibi, gráfico)', DIS),
    32: ('Moana (chibi, gráfico)', DIS),
    33: ('Raya (Raya e o Último Dragão, chibi, gráfico)', DIS),
    34: ('Mulan (chibi, gráfico)', DIS),
    35: ('Pocahontas (chibi, gráfico)', DIS),
})

import palette as P

# duas capturas com 4 gráficos cada (cada gráfico tem a PRÓPRIA grade, régua e legenda com a contagem de contas por código): uma caixa em pixels por gráfico (a régua fica dentro, g33 a tira; a legenda fica fora)
CAP = dict(fill=False, txtmode='force')          # gráfico com o CÓDIGO escrito em cada conta: célula sem código é vazio mesmo quando fechada por contas (nada de fill_holes) e célula clara COM código é conta
# cada gráfico traz a LEGENDA com a contagem de contas por código: `legend` liga a leitura por OCR + húngaro (r35_graf.cap_graph), que fecha exatamente as contagens impressas
SHEETB.update({
    0: [('Woody (Toy Story, chibi, gráfico)', TS, (15, 0, 585, 655), dict(CAP, legend='A5:2 A6:11 C8:12 E11:24 E12:4 E16:51 G8:37 G20:59 H2:4 H5:4 H7:136')),
        ('Buzz Lightyear (Toy Story, chibi, gráfico)', TS, (645, 0, 1155, 655), dict(CAP, legend='B2:10 C4:1 D6:23 D7:12 E11:27 E12:4 E16:85 F5:3 H2:27 H4:6 H5:2 H7:113')),
        ('Betty (Toy Story, chibi, gráfico)', TS, (0, 792, 603, 1468), dict(CAP, legend='A2:5 A4:57 A6:5 C3:31 C4:9 D9:1 E3:26 E5:12 E11:22 E12:4 E16:57 F21:5 H2:4 H7:125')),
        ('Jessie (Toy Story, chibi, gráfico)', TS, (603, 825, 1175, 1468), dict(CAP, legend='A4:1 A6:6 C8:5 E11:22 E12:4 E16:63 F5:22 F8:87 G8:12 H2:16 H4:5 H7:149', chips={'E12': (233, 166, 194)}))],          # as 4 contas E12 (rosa das bochechas) o OCR não leu: a cor da ficha da legenda
    1: [('Hamm (Toy Story, chibi, gráfico)', TS, (22, 0, 578, 700), dict(CAP, legend='A8:2 E11:176 F12:4 F14:38 H2:3 H5:16 H7:140')),
        ('Lotso (Toy Story 3, chibi, gráfico)', TS, (612, 0, 1190, 690), dict(CAP, legend='E5:119 E11:91 E13:21 F4:4 H5:11 H7:133')),
        ('Alienígena (Toy Story, chibi, gráfico)', TS, (8, 825, 592, 1458), dict(CAP, legend='B1:92 B14:33 C8:15 C20:5 D3:12 D14:7 E12:4 H2:21 H7:95')),
        ('Rex (Toy Story, chibi, gráfico)', TS, (608, 825, 1192, 1470), dict(CAP, legend='A2:22 B5:118 B8:20 E12:4 H2:32 H5:2 H7:121'))],
})

def clear_list(cells):
    """esvazia exatamente estas contas (linha, coluna) do molde bruto (antes do corte das bordas): as células do vão que o fill_holes enchia, achadas por diferença entre fill=True e fill=False"""
    cs = set(cells)
    def f(rows):
        return [''.join('.' if (y, x) in cs else ch for x, ch in enumerate(row)) for y, row in enumerate(rows)]
    return f


def clear_cells(y0, y1, x0, x1):
    """esvazia o retângulo de contas (linha y0..y1, coluna x0..x1, inclusive; coordenadas do molde antes do corte das bordas): vão entre as patas que o fill_holes enchia de branco"""
    def f(rows):
        return [''.join('.' if (y0 <= y <= y1 and x0 <= x <= x1) else ch for x, ch in enumerate(row)) for y, row in enumerate(rows)]
    return f


GARDEN_CODES = 'B9 B11 B23 B25 B27 C1 C19 C22 C25 F16 F22 F24 G4 G14 G18 H4 H5 H11 H12 H13 H20 M2 M4 M5 M6 M9 M12 M15'.split()


K.update({
    # rena filhote: o vão branco FECHADO entre as patas de trás (6 células: 2 linhas de 2 e 2 linhas de 1; as patas são marrons, então o branco entre elas é o fundo e não conta)
    8: dict(post=clear_list([(24, 11), (24, 12), (25, 11), (25, 12), (26, 12), (27, 12)])),
    # Mard(3003): 73x61, o código escrito em cada conta; a legenda traz as 28 contagens (somam 3003). A grade das contas (sem as réguas, o título nem a legenda) foi medida e conferida com a grade desenhada por cima
    # da imagem (colunas 1 a 73 e linhas 1 a 61 alinhadas com as réguas): o detector achava 74x79 com a legenda e a régua dentro
    2: dict(CAP, legend='B9:210 B11:92 B23:25 B25:63 B27:182 C1:74 C19:50 C22:204 C25:46 F16:11 F22:81 F24:76 G4:66 G14:35 G18:58 H4:86 H5:45 H11:241 H12:29 H13:36 H20:141 M2:202 M4:136 M5:52 M6:145 M9:12 M12:378 M15:227',
            grid=dict(px=16.09, py=16.48, ox=11.28, oy=58.15, W=73, H=61),
            # o código tem 7 px de altura e as 28 cores são parecidas entre si: o OCR só leu 269 células; vale a COR DAS FICHAS da legenda (8 por linha, 4 linhas, lidas na faixa da direita de cada ficha),
            # a tinta (célula com código escrito = conta) e as contagens impressas
            chips=lambda idx: __import__('r35_graf').grid_chips(idx, GARDEN_CODES, 16, 146.9, 141, [1091, 1125, 1160, 1195]), ocr=False, chips_first=True,
            capkw=dict(margin=3.8, ink_on=0.01, ink_off=0.01)),          # com a folga de 3,8 px a tinta marca 3003±3 células (a legenda diz 3003): o que tem código escrito é conta, o resto é vazio
    # ganso: o céu azul-claro (a conta C13) que ficou FECHADO entre os pés é fundo vazio (o fill_holes o enchia de conta); o C13 só aparece nesse vão, conferido nas linhas
    7: dict(post=lambda rows: [r.replace(P.LETTER['C13'], '.') for r in rows]),
    # borboleta: 15x13 com o código em cada célula; as 42 células H1 (conta transparente) viram D8 (regra dele, nunca H1) e as 2 H2 (reflexos das asas) ficam brancas
    9: dict(CAP, legend='C3:12 C7:12 D3:22 H1:42 H2:2 H7:41'),
    17: dict(CAP, legend='A1:192 G16:96 G7:58 H2:8'),
    19: dict(CAP, legend='A3:232 A1:103 G7:62 G16:58 G6:34 A7:10 H2:9 H7:4'),
    21: dict(CAP, legend='A22:216 A20:85 G6:75 G13:12 A7:6 H7:4', chips={'G13': (178, 112, 76)}),          # as 12 contas G13 (marrom) o OCR não leu nenhuma: a cor da ficha da legenda
    23: dict(CAP, legend='A21:221 F6:95 A13:87 F5:19 A7:6 H7:4'),
    25: dict(CAP, legend='A21:235 F6:137 A13:113 F5:21 H7:4 A7:4'),
    27: dict(CAP, legend='F11:150 A6:147 A10:135 F13:103 F15:51 A1:35'),
})
