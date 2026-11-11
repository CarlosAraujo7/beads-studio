# Tabela da remessa 33 (lida por r33_exfinal.py com exec). idx = posição na lista ordenada por nome de arquivo (o número das folhas src_33_*.png).
# NAMES[idx] = (nome, série); K[idx] = parâmetros de g33.A; SKIP[idx] = motivo de ficar de fora; SHEETB[idx] = [(nome, série, caixa em pixels, parâmetros de g33.A), ...] (folhas com várias figuras, cada uma na PRÓPRIA grade);
# SHEET[idx] = ([nomes em ordem de leitura], parâmetros de g33.figures) (folhas com uma grade só).
# Arquivos byte a byte iguais DENTRO da pasta entram uma vez só (fica o de menor índice): 23=39, 25=26, 43=44, 60=76, 62=63, 79=95, 81=82, 97=98, 110=111, 125=126, 170=171, 180=181, 189=190, 196=197, 203=204, 209=210, 215=216, 220=221.
DIG = 'Digimon'
OP = 'One Piece'
GEN = 'Genéricos'
DS = 'Dr. Stone'
FMA = 'Fullmetal Alchemist'
HP = 'Harry Potter'
SPN = 'Supernatural'
TJ = 'Tom e Jerry'
BE = 'Bob Esponja'
DEM = 'Demon Slayer'
RE = 'Resident Evil'
DIS = 'Disney'
ANI = 'Animais'
PAI = 'Paisagens'



def ruler_i(rows):
    """as células H1 (cinza-claro) da régua de cima e da direita de uma captura"""
    H, W = len(rows), len(rows[0])
    g = [list(r) for r in rows]
    for y in range(H):
        for x in range(W):
            if g[y][x] == 'i' and (y <= 1 or x >= W - 2): g[y][x] = '.'
    return [''.join(r) for r in g]


def unring(rows):
    """a moldura de 1 célula (régua com números: as células claras com o número escrito viram H1/H2) que ficou em volta da figura: a linha e a coluna de fora saem INTEIRAS (conferido pelo tamanho impresso no cabeçalho: 24x26, 66x64 e 27x27, e o molde saía 2 maior)"""
    return O.trim([row[1:-1] for row in rows[1:-1]])


def ruler_strip(rows):
    """a régua numerada dos gráficos do app 灵感拼豆 (o cabeçalho imprime o tamanho SEM a régua): a linha de cima, a de baixo e as colunas dos lados saem quando só têm células claras e esparsas (os números 5, 10, 15… viram H1/H2/D16);
    a linha de baixo da figura (pés, base) nunca é só célula clara e esparsa, então fica. Conferido pelo tamanho e pelo nº de contas impressos"""
    LIGHT = set('iw:')
    rows = list(rows)
    for _ in range(2):
        changed = False
        for side in ('top', 'bottom', 'left', 'right'):
            if not rows or not rows[0]: break
            H, W = len(rows), len(rows[0])
            line = {'top': rows[0], 'bottom': rows[-1], 'left': ''.join(r[0] for r in rows), 'right': ''.join(r[-1] for r in rows)}[side]
            cells = [c for c in line if c != '.']
            if len(cells) <= 10 and all(c in LIGHT for c in cells) or (len(cells) >= 6 and sum(c == 'i' for c in cells) >= 0.85 * len(cells)):
                rows = {'top': rows[1:], 'bottom': rows[:-1], 'left': [r[1:] for r in rows], 'right': [r[:-1] for r in rows]}[side]; changed = True
        if not changed: break
    return O.trim(rows)


def digivice(drop, cut):
    """Digivices (257, 259, 261, 263): régua 'i' fora, a figurinha do canto superior direito ("você disse…", faixa amarela já saiu por bgcolors) deixa uns pontos colados no aro: tira as `drop` primeiras linhas e,
    nas linhas dadas em `cut` ({linha depois de tirar: coluna}), apaga da coluna em diante; no fim, só a maior peça"""
    def f(rows):
        rows = ruler_i(rows)[drop:]
        g = [list(r) for r in rows]
        for y, c0 in cut.items():
            for x in range(c0, len(g[y])): g[y][x] = '.'
        return lg(O.trim([''.join(r) for r in g]))
    return f


_YEL = [((254, 228, 90), 50)]          # a faixa amarela da figurinha

NAMES.update({
    0: ('Alegria (Divertida Mente, gráfico)', 'Divertida Mente'),
    4: ('Tanjiro Kamado (chibi, pixel)', DEM),
    5: ('Símbolo anti-possessão (Supernatural, gráfico)', SPN),
    6: ('Chibi de cabelo branco, olhos vermelhos e lança vermelha (gráfico)', GEN),
    7: ('Senku Ishigami (Dr. Stone, chibi, gráfico)', DS),
    8: ('Takeru Takaishi (Digimon, chibi, gráfico)', DIG),
    9: ('Luffy (One Piece, chibi, gráfico)', OP),
    10: ('Tripulação dos Chapéus de Palha (painel de rostos, gráfico)', OP),
    11: ('Urso marrom de orelhas redondas (gráfico)', ANI),
    12: ('Casa abacaxi do Bob Esponja (gráfico)', BE),
    13: ('Totoro (gráfico)', 'Studio Ghibli'),
    14: ('Luffy (One Piece, chibi, de chapéu, gráfico)', OP),
    15: ('Raposa ao nascer do sol (etiqueta de mala, gráfico)', ANI),
    17: ('Rapunzel (Enrolados, chibi, gráfico)', DIS),
    18: ('Personagem de cabelo ruivo e roupa preta com rifle (pixel)', GEN),
    22: ('Nezuko Kamado (chibi, pixel)', DEM),
    23: ('Edward Elric (Fullmetal Alchemist, chibi, irritado, gráfico)', FMA),
    24: ('Chibi de cabelo castanho claro, olhos verdes e uniforme escuro (gráfico)', GEN),
    25: ('Grell Sutcliff (Black Butler, chibi, serra, gráfico)', 'Black Butler'),
    27: ('Kohaku (Dr. Stone, chibi, gráfico)', DS),
    28: ('Patamon (Digimon, voando, gráfico)', DIG),
    29: ('Zoro (One Piece, chibi, gráfico)', OP),
    30: ('Tom (Tom e Jerry, em caixa azul, gráfico)', TJ),
    31: ('Lula Molusco (Bob Esponja, gráfico)', BE),
    32: ('Fúria da Luz (Como Treinar o seu Dragão, chibi, gráfico)', 'Como Treinar o seu Dragão'),
    33: ('Zoro (One Piece, chibi, kimono verde, gráfico)', OP),
    34: ('Pinguim na onda (etiqueta de mala, gráfico)', ANI),
    36: ('Sininho (Peter Pan, chibi, gráfico)', 'Peter Pan'),
    37: ('Leon S. Kennedy (Resident Evil 4, gráfico)', RE),
    38: ('Brasão da Grifinória (Hogwarts, gráfico)', HP),
    41: ('Zenitsu Agatsuma (Demon Slayer, chibi, gráfico)', DEM),
    42: ('Chibi de cabelo castanho e olhos verdes (gráfico)', GEN),
    43: ('Chibi de cabelo bege, olhos azuis e foice preta (gráfico)', GEN),
    45: ('Chibi de cabelo castanho espetado e faixa branca (gráfico)', GEN),
    46: ('MagnaAngemon (Digimon, gráfico)', DIG),
    47: ('Sanji (One Piece, chibi, gráfico)', OP),
    48: ('Jerry (Tom e Jerry, em um mirtilo, gráfico)', TJ),
    49: ('Sr. Siriguejo (Bob Esponja, gráfico)', BE),
    50: ('Gato preto (gráfico)', ANI),
    51: ('Chibi de cabelo loiro e terno preto (gráfico)', GEN),
    52: ('Coelho na nuvem (etiqueta de mala, gráfico)', ANI),
    54: ('Elsa (Frozen, chibi, gráfico)', DIS),
    55: ('Chibi de cabelo castanho claro e olhos azuis (gráfico)', GEN),
    56: ('Brasão da Lufa-Lufa (Hogwarts, gráfico)', HP),
    57: ('Criatura azul-clara de olhos quadrados (gráfico)', GEN),
    59: ('Akaza (Demon Slayer, chibi, pixel)', DEM),
    60: ('Edward Elric (Fullmetal Alchemist, retrato, gráfico)', FMA),
    61: ('Chibi de cabelo preto e olhos azuis (gráfico)', GEN),
    62: ('Chibi de cabelo loiro espetado com cone vermelho e branco (gráfico)', GEN),
    64: ('Chibi de cabelo loiro e franja sobre o olho (gráfico)', GEN),
    65: ('Seraphimon (Digimon, gráfico)', DIG),
    66: ('Chibi de cabelo laranja e olhos castanhos (gráfico)', GEN),
    67: ('Tom (Tom e Jerry, em um mirtilo, gráfico)', TJ),
    68: ('Patrick Estrela (Bob Esponja, gráfico)', BE),
    69: ('Totoro pequeno com folha (gráfico)', 'Studio Ghibli'),
    70: ('Bandeira pirata dos Chapéus de Palha (One Piece, gráfico)', OP),
    71: ('Gato na lua (etiqueta de mala, gráfico)', ANI),
    73: ('Princesa Peach (Mario, chibi, gráfico)', 'Mario'),
    74: ('Chibi de cabelo cinza-escuro e camisa listrada de vermelho e preto (gráfico)', GEN),
    75: ('Brasão da Sonserina (Hogwarts, gráfico)', HP),
    78: ('Inosuke Hashibira (Demon Slayer, chibi, gráfico)', DEM),
    79: ('Edward Elric (Fullmetal Alchemist, corpo inteiro, chibi, gráfico)', FMA),
    80: ('Chibi de chapéu azul e casaco verde (gráfico)', GEN),
    81: ('Chibi de cabelo branco espetado e olhos vermelhos (gráfico)', GEN),
    83: ('Chibi de cabelo castanho espetado e roupa bege (gráfico)', GEN),
    84: ('Angemon (Digimon, gráfico)', DIG),
    85: ('Chopper (One Piece, chibi, gráfico)', OP),
    86: ('Tom (Tom e Jerry, correndo, gráfico)', TJ),
    87: ('Bob Esponja (feliz, gráfico)', BE),
    88: ('Snoopy (gráfico)', 'Snoopy'),
    89: ('Chibi de capacete amarelo e óculos (gráfico)', GEN),
    90: ('Gato com livro (etiqueta de mala, gráfico)', ANI),
    91: ('Lírio rosa e laranja (gráfico)', GEN),
    92: ('Bela (A Bela e a Fera, chibi, gráfico)', DIS),
    93: ('Chibi de cabelo castanho preso e roupa vermelha (gráfico)', GEN),
    94: ('Brasão da Corvinal (Hogwarts, gráfico)', HP),
    96: ('Chibi de cabelo ruivo comprido e roupa azul (gráfico)', GEN),
    97: ('Chibi de cabelo creme espetado e roupa branca (gráfico)', GEN),
    99: ('Chibi de cabelo preto e enfeite verde (gráfico)', GEN),
    100: ('Agumon (Digimon, gráfico)', DIG),
    101: ('Chibi de cabelo preto comprido e óculos de proteção (gráfico)', GEN),
    102: ('Jerry (Tom e Jerry, rosto, gráfico)', TJ),
    103: ('Gary (Bob Esponja, gráfico)', BE),
    104: ('Chopper (One Piece, chibi, de chapéu vermelho, gráfico)', OP),
    105: ('Cachorro com mala (etiqueta de mala, gráfico)', ANI),
    106: ('Patinho com chapéu de flor rosa (gráfico)', ANI),
    107: ('Ariel (A Pequena Sereia, chibi, gráfico)', DIS),
    108: ('Logo da Umbrella Corporation (Resident Evil, gráfico)', RE),
    110: ('Alphonse Elric (Fullmetal Alchemist, armadura, corpo inteiro, gráfico)', FMA),
    112: ('Kyojuro Rengoku (Demon Slayer, chibi, gráfico)', DEM),
    114: ('Chibi de cabelo preto comprido e roupa branca e laranja (gráfico)', GEN),
    115: ('Chibi de óculos e cabelo castanho (gráfico)', GEN),
    116: ('Gabumon (Digimon, gráfico)', DIG),
    117: ('Chibi encapuzado de rosto azul-claro (gráfico)', GEN),
    118: ('Jerry (Tom e Jerry, gritando, gráfico)', TJ),
    119: ('Hambúrguer (gráfico)', GEN),
    120: ('Chibi de cabelo preto comprido e óculos de sol (gráfico)', GEN),
    122: ('Cinderela (chibi, gráfico)', DIS),
    123: ('Ada Wong (Resident Evil, chibi, gráfico)', RE),
    124: ('Pomo de Ouro (Harry Potter, gráfico)', HP),
    125: ('Edward Elric (Fullmetal Alchemist, capa vermelha, corpo inteiro, gráfico)', FMA),
    127: ('Chibi de cabelo castanho, olhos verdes e roupa preta (gráfico)', GEN),
    128: ('Giyu Tomioka (Demon Slayer, chibi, gráfico)', DEM),
    129: ('Nami (One Piece, chibi, biquíni, gráfico)', OP),
    130: ('Chibi de cabelo vermelho com antenas e camisa G (gráfico)', GEN),
    131: ('Biyomon (Digimon, gráfico)', DIG),
    132: ('Chibi de chapéu creme e cabelo preto (gráfico)', GEN),
    134: ('Concha branca com listras roxas (gráfico)', GEN),
    136: ('Branca de Neve (chibi, gráfico)', DIS),
    137: ('Chibi de cabelo bege e olhos azul-turquesa (gráfico)', GEN),
    138: ('Cidade à noite com lua (gráfico)', PAI),
    139: ('Roy Mustang (Fullmetal Alchemist, corpo inteiro, gráfico)', FMA),
    140: ('Símbolo anti-possessão (Supernatural, versão preta e branca, gráfico)', SPN),
    141: ('Chibi de cabelo bicolor castanho e branco (gráfico)', GEN),
    142: ('Shinobu Kocho (Demon Slayer, chibi, gráfico)', DEM),
    143: ('Chibi de gorro azul com óculos de proteção (gráfico)', GEN),
    144: ('Chibi de cabelo loiro espetado e terno (gráfico)', GEN),
    145: ('Chibi de cabelo castanho bagunçado e casaco branco (gráfico)', GEN),
    146: ('Kabuterimon (Digimon, gráfico)', DIG),
    147: ('Chibi de cabelo azul-turquesa (gráfico)', GEN),
    148: ('Água-viva rosa (gráfico)', ANI),
    151: ('Lady Dimitrescu (Resident Evil Village, chibi, gráfico)', RE),
    152: ('Edwiges sobre livros (Harry Potter, gráfico)', HP),
    153: ('Alucard (Hellsing, corpo inteiro, gráfico)', 'Hellsing'),
    154: ('Dean e Sam Winchester sob a lua (Supernatural, gráfico)', SPN),
    155: ('Muichiro Tokito (Demon Slayer, chibi, gráfico)', DEM),
    157: ('Palmon (Digimon, gráfico)', DIG),
    158: ('Brook (One Piece, chibi, gráfico)', OP),
    159: ('Algas e corais (gráfico)', PAI),
    161: ('Edwiges voando com carta (Harry Potter, gráfico)', HP),
    162: ('Alphonse Elric (Fullmetal Alchemist, cabeça com gato, gráfico)', FMA),
    163: ('Retrato masculino em preto e branco (gráfico)', GEN),
    164: ('Chibi de cabelo cinza e olhos azuis (gráfico)', GEN),
    165: ('Kaneki Ken (Tokyo Ghoul, chibi, máscara, gráfico)', 'Tokyo Ghoul'),
    166: ('Tanjiro Kamado (Demon Slayer, chibi, gráfico)', DEM),
    167: ('Chibi de cabelo preto e roupa vinho (gráfico)', GEN),
    168: ('Chapéu Seletor (Harry Potter, gráfico)', HP),
    170: ('Chibi de capuz cinza e cabelo verde (gráfico)', GEN),
    172: ('Chibi de cabelo castanho longo e roupa laranja (gráfico)', GEN),
    173: ('Gomamon (Digimon, gráfico)', DIG),
    174: ('Baleia azul (gráfico)', ANI),
    175: ('Concha rosa (gráfico)', GEN),
    177: ('Chibi de cabelo loiro e roupa preta (gráfico)', GEN),
    178: ('Painel de rostos chibi (gráfico)', GEN),
    179: ('Chibi de cabelo castanho, olhos verdes e roupa azul (gráfico)', GEN),
    180: ('Chibi chorando de cabelo preto e chapéu cinza (gráfico)', GEN),
    182: ('Chibi de cabelo bicolor cinza e preto (gráfico)', GEN),
    183: ('Patamon (Digimon, de frente, gráfico)', DIG),
    184: ('Thousand Sunny (One Piece, gráfico)', OP),
    185: ('Bolha azul de contorno preto (gráfico 10x10)', GEN),
    186: ('Ursinho rosa (gráfico)', ANI),
    188: ('Chibi de cabelo castanho espetado e jaqueta vermelha (gráfico)', GEN),
    189: ('Chibi de cabelo vermelho deitado com contorno verde (gráfico)', GEN),
    191: ('Chibi de chapéu de cogumelo marrom e faixa branca (gráfico)', GEN),
    192: ('Gatomon (Digimon, gráfico)', DIG),
    193: ('Thousand Sunny (One Piece, céu azul, gráfico)', OP),
    195: ('Retrato de dois homens de terno (mosaico, gráfico)', GEN),
    196: ('Chibi de cabelo preto comprido com corações (gráfico)', GEN),
    198: ('Chibi de cabelo laranja e tapa-olho (gráfico)', GEN),
    200: ('Thousand Sunny (One Piece, velas brancas, gráfico)', OP),
    202: ('Moldura do Impala com Dean e Sam (Supernatural, gráfico)', SPN),
    203: ('Chibi de capuz de gato cinza e cabelo verde (gráfico)', GEN),
    205: ('Chibi de cabelo loiro e vestido azul (gráfico)', GEN),
    207: ('Going Merry (One Piece, gráfico)', OP),
    208: ('Plataforma 9 e 3/4 (Harry Potter, gráfico)', HP),
    209: ('Chibi de cabelo loiro-claro e óculos laranja (gráfico)', GEN),
    211: ('Chibi de cabelo loiro com maria-chiquinhas roxas (gráfico)', GEN),
    214: ('Bruxa voando sobre a mansão (Halloween, gráfico)', 'Halloween'),
    215: ('Chibi de cabelo prateado e olhos azuis com contorno azul (gráfico)', GEN),
    217: ('Chibi de chapéu de abóbora e óculos (Halloween, gráfico)', 'Halloween'),
    219: ('Emblema das casas de Hogwarts (losango, gráfico)', HP),
    220: ('Chibi de cabelo preto com pontas laranja e olhos vermelhos (gráfico)', GEN),
    222: ('Chibi de cabelo preto longo e enfeite de borboleta (gráfico)', GEN),
    223: ('Koushiro Izumi (Digimon, gráfico)', DIG),
    224: ('Harry e Edwiges na janela (Harry Potter, gráfico)', HP),
    226: ('Chibi de cabelo branco, bigode e suéter azul (gráfico)', GEN),
    227: ('Sora Takenouchi (Digimon, gráfico)', DIG),
    228: ('Moldura de vassoura com três chibis (Harry Potter, gráfico)', HP),
    230: ('Velho careca de barba branca (gráfico)', GEN),
    231: ('Yamato Ishida (Digimon, gráfico)', DIG),
    232: ('Harry Potter (chibi, com vassoura, gráfico)', HP),
    234: ('Chibi de cabelo rosa e camisa listrada (gráfico)', GEN),
    235: ('Taichi Yagami (Digimon, gráfico)', DIG),
    237: ('Chibi de cabelo preto e chifres verde-água (gráfico)', GEN),
    238: ('Jou Kido (Digimon, gráfico)', DIG),
    239: ('Cidade na noite estrelada (gráfico)', PAI),
    240: ('Chibi de cabelo loiro longo e chapéu de gato (gráfico)', GEN),
    241: ('Hikari Yagami (Digimon, gráfico)', DIG),
    243: ('Takeru Takaishi (Digimon, gráfico)', DIG),
    244: ('Alice (Alice no País das Maravilhas, chibi, gráfico)', DIS),
    245: ('Mimi Tachikawa (Digimon, gráfico)', DIG),
    246: ('Chibi de cabelo castanho ondulado e fones brancos (gráfico)', GEN),
    247: ('Gatomon e Hikari Yagami (Digimon, gráfico)', DIG),
    248: ('Chibi de cabelo loiro e máscara verde (gráfico)', GEN),
    249: ('Patamon e Takeru Takaishi (Digimon, gráfico)', DIG),
    250: ('Chibi de cabelo rosa e coroa de flor (gráfico)', GEN),
    251: ('Jou Kido e Gomamon (Digimon, gráfico)', DIG),
    252: ('Chibi com cabeça de maçã verde (gráfico)', GEN),
    253: ('Mimi Tachikawa e Palmon (Digimon, gráfico)', DIG),
    254: ('Chibi de cabelo loiro cacheado e faixa tricolor (gráfico)', GEN),
    256: ('Chibi de chapéu tricórnio azul e casaco vermelho (gráfico)', GEN),
    257: ('Digivice rosa (Digimon, gráfico)', DIG),
    258: ('Chibi de cabelo prateado, cicatriz em X e terno (gráfico)', GEN),
    259: ('Digivice azul (Digimon, gráfico)', DIG),
    260: ('Chibi de cabelo loiro e roupa cinza (gráfico)', GEN),
    261: ('Digivice verde (Digimon, gráfico)', DIG),
    262: ('Senku Ishigami (Dr. Stone, chibi, cabelo verde-água, gráfico)', DS),
    263: ('Digivice laranja com coração (Digimon, gráfico)', DIG),
})

# ---------------------------------------------------------------------------------------------------------------- parâmetros de g33.A por imagem
_CHK = dict(sat=40, frame=2)          # fundo xadrez azulado de "transparente" e moldura tracejada (gráficos 豆沙包 do Digimon)
K.update({
    0: dict(post=lambda r: r[:26]),                               # a legenda de cores (fichas redondas) embaixo do gráfico
    9: dict(post=lg), 29: dict(post=lg), 117: dict(post=lg), 147: dict(post=lg), 158: dict(post=lg),       # caixas cinzas de marca d'água do app (peça solta)
    168: dict(post=lg), 57: dict(post=lg),
    22: dict(txtmode=False, post=lg),
    28: dict(post=lambda r: [''.join('.' if (y < 3 and 5 <= x <= 15) else c for x, c in enumerate(row)) for y, row in enumerate(r)]),          # a dica (tooltip) do app cobre a ponta de cima: a barra cinza (linhas 0-2) sai
    38: dict(frame=3), 56: dict(frame=3), 75: dict(frame=3), 94: dict(frame=3),
    46: dict(frame=3), 116: dict(frame=3), 146: dict(frame=3),
    54: dict(near=8), 73: dict(near=8),
    185: dict(grid=dict(px=48.1, py=48.0, ox=239.0, oy=136.0, W=10, H=10), ext=False, ruler=False, plate=False),
    # etiquetas de mala redondas (gráfico MARD 47x46): a grade vem da GEOMETRIA do anel preto (47 colunas e 46 linhas entre as bordas do círculo), não do detector de linhas (a linha da grade some sob o anel e sob o céu escuro)
    15: dict(grid=dict(px=23.45, py=24.22, ox=57.0, oy=245.0, W=47, H=46), ext=False, ruler=False, thr=185, post=ellipse),
    34: dict(grid=dict(px=23.51, py=24.89, ox=56.0, oy=177.0, W=47, H=46), ext=False, ruler=False, thr=185, post=ellipse),
    52: dict(grid=dict(px=23.40, py=23.41, ox=58.0, oy=295.0, W=47, H=46), ext=False, ruler=False, thr=185, post=ellipse),
    71: dict(grid=dict(px=23.19, py=23.67, ox=63.0, oy=165.0, W=47, H=46), ext=False, ruler=False, thr=185, post=ellipse),
    90: dict(grid=dict(px=23.23, py=25.30, ox=62.0, oy=198.0, W=47, H=46), ext=False, ruler=False, thr=185, post=ellipse),
    105: dict(grid=dict(px=23.45, py=23.93, ox=57.0, oy=170.0, W=47, H=46), ext=False, ruler=False, thr=185, post=ellipse),          # etiquetas redondas: linhas grossas da grade (cinza) viravam contas fora do círculo
    8: dict(sat=30),                                                                      # marca d'água azul-clara sobre o fundo
    202: dict(ring_ok=True, fill=False, ext='force'),
    228: dict(ring_ok=True, fill=False, txtmode=False, thr=225, sat=18),
    214: dict(ext='force'), 224: dict(ext='force'),
    148: dict(post=unring), 196: dict(post=unring), 119: dict(post=unring),
    12: dict(post=ruler_strip), 31: dict(post=ruler_strip), 49: dict(pmin=15, pmax=40, post=ruler_strip), 68: dict(post=ruler_strip), 134: dict(post=ruler_strip), 159: dict(post=ruler_strip), 175: dict(post=ruler_strip),
    87: dict(post=lambda r: ruler_strip(r[3:])),          # o ícone do app acima da régua (3 linhas) e a régua; o cabeçalho imprime 31x34          # a régua de 1 célula em volta (o cabeçalho imprime 24x26, 66x64 e 27x27 e o molde saía 2 maiores)
    84: dict(sat=22, thr=200, ext='force'),                       # o papel azulado do gráfico (sat 13) e as asas brancas: sem isso as asas viram fundo
    103: dict(grid=dict(px=33.792, py=33.794, ox=58.29, oy=143.5, W=32, H=26), ext=False, ruler=False),          # o detector de linhas achava o dobro do passo (17x19): o gráfico é 32x26 (impresso)
    60: dict(extra_bg=[((1, 66, 126), 30)]),                       # o fundo azul do editor
    50: dict(pmin=17, pmax=18.5, post=lg),
    251: dict(near=8, sat=30), 253: dict(near=8, sat=30), 247: dict(sat=30, near=12), 249: dict(sat=30),
    257: dict(pmin=18, pmax=60, thr=200, ext='force', bgcolors=_YEL, post=digivice(2, {0: 26})),
    259: dict(pmin=18, pmax=60, thr=200, ext='force', bgcolors=_YEL, post=digivice(1, {0: 28})),
    261: dict(pmin=18, pmax=60, thr=200, ext='force', bgcolors=_YEL, post=digivice(2, {0: 28, 1: 29})),
    263: dict(pmin=18, pmax=60, thr=200, ext='force', bgcolors=_YEL, post=digivice(2, {0: 28})),
    262: dict(thr=200, ext='force', post=lg),                       # Senku: o fundo cinza-claro das réguas
    151: dict(post=lambda r: [''.join('w' if (16 <= y <= 21 and 13 <= x <= 25 and c == '.') else c for x, c in enumerate(row)) for y, row in enumerate(r)]),          # o rosto branco (H2 sobre H2) que o fundo comeu: volta como conta
    140: dict(txtmode=False, ext='force'),
    223: _CHK, 227: _CHK, 231: _CHK, 235: _CHK, 238: _CHK, 241: _CHK, 243: _CHK, 245: _CHK,
})

# ---------------------------------------------------------------------------------------------------------------- fora
SKIP.update({
    113: 'estrela de listras pretas e brancas mais finas que a célula do gráfico (grade de ~7 px): a leitura deforma a estrela',
    187: 'gráfico de 27x30 contas com coruja branca sobre fundo branco (o texto das células não separa o branco do papel): sairia só a carta',
    2: 'montagem das 6 etiquetas redondas (os gráficos de cada uma estão nas imagens 15, 34, 52, 71, 90 e 105)',
    3: 'logo "Hama Beats Ideias" (ilustração com texto, não é gráfico de contas)',
    19: 'cartaz decorado de Harry Potter (pergaminho, vassoura, cartas) com texto e papel de fundo',
    21: 'projeto 3D da Anya (página de peças e passo a passo, não é molde plano)',
    40: 'projeto 3D da Anya (página de peças e passo a passo, não é molde plano)',
    58: 'projeto 3D do Mimikyu (página de peças e passo a passo, não é molde plano)',
    77: 'projeto 3D do Mimikyu (página de peças e passo a passo, não é molde plano)',
    109: 'painel de 99x100 contas com itens minúsculos sobre toalha xadrez: não cabe em 1 placa',
    133: 'folha de adesivos de Tom e Jerry (ilustração, não é gráfico de contas)',
    149: 'colagem de 12 retratos de princesas (pixel art sem grade, fundos coloridos)',
    150: 'foto de 8 chaveiros de princesas prontos, sem gráfico',
    156: 'foto de peças prontas (Hello Kitty de Toy Story), sem gráfico',
    169: 'recortes de vídeo com dois chibis colados por cima (fundo fotográfico)',
    176: 'foto de uma peça pronta (Hello Kitty sobre um golfinho): não ficou reconhecível',
    201: 'folha de 8 pôsteres de filme em miniatura (retratos fotográficos de poucas contas)',
    213: 'gráfico de 77x129 contas (Thousand Sunny enorme): precisaria de 3 placas',
    225: 'gráfico de 107x105 contas (chibi com cajado): precisaria de 4 placas',
    229: 'ícone minúsculo de tesoura e blocos (20x3 contas)',
    233: 'gráfico de 116x133 contas (personagem com espada enorme): precisaria de 6 placas',
    236: 'folha de 6 chibis em captura minúscula (cada um com poucas contas e muito ruído)',
    242: 'folha de 12 chibis em captura minúscula (cada um com poucas contas e muito ruído)',
    # duplicatas byte a byte dentro da pasta (entra a de menor índice)
    26: 'igual à 25', 39: 'igual à 23', 44: 'igual à 43', 63: 'igual à 62', 76: 'igual à 60', 82: 'igual à 81', 95: 'igual à 79', 98: 'igual à 97', 111: 'igual à 110',
    126: 'igual à 125', 171: 'igual à 170', 181: 'igual à 180', 190: 'igual à 189', 197: 'igual à 196', 204: 'igual à 203', 210: 'igual à 209', 216: 'igual à 215', 221: 'igual à 220',
})

# ---------------------------------------------------------------------------------------------------------------- folhas com várias figuras: caixas em pixels lidas à mão (cada ladrilho tem a própria grade)
_B1 = dict(near=1)
PER = {          # parâmetros por figura (nome) que vencem os da folha
    'Gatinho branco de laço rosa (gráfico)': dict(close=3, thr=195),
    'Copo de suco rosa com morango (gráfico)': dict(close=3, thr=195),
    'Taichi Yagami (Digimon, gráfico, versão 2)': dict(post=lg, thr=200),          # o canto da moldura do gráfico ficou colado
}
SHEETB.update({
    16: [(n, GEN, b, _B1) for n, b in [
        ('Laço rosa (gráfico)', (35, 40, 239, 224)), ('Cogumelo vermelho de bolinhas (gráfico)', (273, 23, 460, 232)), ('Carta de amor rosa (gráfico)', (485, 58, 697, 233)),
        ('Gatinho branco de laço rosa (gráfico)', (52, 251, 247, 461)), ('Flor rosa (gráfico)', (273, 242, 451, 461)), ('Ursinho marrom de laço rosa (gráfico)', (502, 251, 689, 461)),
        ('Copo de suco rosa com morango (gráfico)', (44, 470, 230, 689)), ('Câmera rosa (gráfico)', (256, 488, 477, 672)), ('Cupcake rosa com cereja (gráfico)', (502, 470, 689, 689)),
        ('Estrela amarela sorridente (gráfico)', (27, 698, 230, 891)), ('Coração rosa (gráfico)', (264, 716, 460, 900)), ('Arco-íris com nuvens (gráfico)', (477, 716, 714, 891))]],
    20: [('Alphonse Elric (Fullmetal Alchemist, chibi, armadura, gráfico)', FMA, (94, 763, 620, 1395), _B1), ('Edward Elric (Fullmetal Alchemist, chibi, gráfico)', FMA, (599, 784, 1105, 1395), _B1)],
    35: [(n, 'Tartarugas Ninja', b, _B1) for n, b in [
        ('Leonardo (Tartarugas Ninja, chibi, gráfico)', (62, 17, 269, 252)), ('Michelangelo (Tartarugas Ninja, chibi, gráfico)', (287, 17, 494, 252)),
        ('Donatello (Tartarugas Ninja, chibi, gráfico)', (62, 270, 269, 504)), ('Raphael (Tartarugas Ninja, chibi, gráfico)', (287, 270, 494, 504))]],
    53: [(n, 'Hello Kitty', b, _B1) for n, b in [
        ('Hello Kitty bronzeada (biquíni amarelo, gráfico)', (15, 194, 377, 602)), ('Hello Kitty bronzeada (biquíni vermelho de bolinhas, gráfico)', (408, 194, 770, 602)),
        ('Hello Kitty bronzeada (biquíni azul, gráfico)', (801, 194, 1163, 602)),
        ('Óculos de coração preto e vermelho (gráfico)', (46, 618, 314, 744)), ('Óculos de coração vermelho (gráfico)', (440, 618, 707, 744)), ('Óculos de coração azul-claro (gráfico)', (833, 618, 1100, 744)),
        ('Hello Kitty bronzeada (biquíni listrado, gráfico)', (15, 807, 377, 1216)), ('Hello Kitty bronzeada (biquíni xadrez azul, gráfico)', (408, 807, 770, 1216)),
        ('Hello Kitty bronzeada (biquíni amarelo e laço laranja, gráfico)', (801, 807, 1163, 1216)),
        ('Óculos de coração amarelo e rosa (gráfico)', (46, 1232, 314, 1357)), ('Óculos de coração azul e cinza (gráfico)', (440, 1232, 707, 1357)), ('Óculos de coração laranja (gráfico)', (817, 1232, 1084, 1357))]],
    72: [(n, 'My Little Pony', b, _B1) for n, b in [
        ('Rainbow Dash (My Little Pony, gráfico)', (59, 102, 544, 574)), ('Rarity (My Little Pony, gráfico)', (544, 102, 1028, 598)),
        ('Fluttershy (My Little Pony, gráfico)', (59, 692, 544, 1164)), ('Pinkie Pie (My Little Pony, gráfico)', (544, 692, 1028, 1164)),
        ('Applejack (My Little Pony, gráfico)', (58, 1262, 536, 1752)), ('Twilight Sparkle (My Little Pony, gráfico)', (536, 1262, 1006, 1752))]],
    121: [(n, 'Winx Club', b, _B1) for n, b in [
        ('Flora (Winx Club, chibi, asas, gráfico)', (10, 94, 477, 548)), ('Stella (Winx Club, chibi, asas, gráfico)', (605, 78, 1072, 532)),
        ('Aisha (Winx Club, chibi, asas, gráfico)', (10, 743, 477, 1164)), ('Tecna (Winx Club, chibi, asas, gráfico)', (670, 710, 1056, 1196)),
        ('Bloom (Winx Club, chibi, asas, gráfico)', (26, 1310, 525, 1764)), ('Musa (Winx Club, chibi, asas, gráfico)', (621, 1326, 1008, 1747))]],
    135: [(n, 'Monster High', b, _B1) for n, b in [
        ('Draculaura (Monster High, chibi, gráfico)', (0, 0, 345, 440)), ('Chibi de cabelo azul e verde (Monster High, gráfico)', (340, 0, 736, 440)),
        ('Cleo de Nile (Monster High, chibi, gráfico)', (0, 440, 290, 875)), ('Clawdeen Wolf (Monster High, chibi, gráfico)', (285, 445, 736, 875)),
        ('Frankie Stein (Monster High, chibi, gráfico)', (0, 878, 312, 1308)), ('Lagoona Blue (Monster High, chibi, gráfico)', (305, 885, 736, 1308))]],
    255: [(n, DIG, b, dict(maxcells=20000)) for n, b in [
        ('Botamon (Digimon, gráfico)', (5, 5, 385, 350)), ('Koromon (Digimon, gráfico)', (400, 5, 795, 400)), ('Agumon (Digimon, gráfico, versão 2)', (810, 5, 1195, 405)),
        ('Greymon (Digimon, gráfico)', (5, 440, 445, 845)), ('MetalGreymon (Digimon, gráfico)', (450, 438, 810, 845)), ('SkullGreymon (Digimon, gráfico)', (815, 440, 1195, 845)),
        ('WarGreymon (Digimon, gráfico)', (5, 885, 445, 1250)), ('Digimon de armadura preta com detalhes vermelhos (gráfico)', (450, 890, 935, 1260)), ('Taichi Yagami (Digimon, gráfico, versão 2)', (940, 890, 1195, 1240))]],
})

# ---------------------------------------------------------------------------------------------------------------- folhas de uma grade só (g33.figures)
_G = dict(px=10.915, py=10.914, ox=5.24, oy=5.22, W=123, H=109)          # as folhas de sprites do Digimon (199, 206, 212, 218) têm a mesma grade
_DG = dict(grid=_G, sat=60, thr=170, min_cells=20, rowh=24, ring_ok=False, maxcells=30000, txtmode=False)


def _dig(folha, ncols, nrows_names, first=None):
    """nomes genéricos dos sprites de uma folha do Digimon: linha L, nº K"""
    out = []
    if first: out.append(first)
    for L in range(1, nrows_names + 1):
        for k in range(1, ncols + 1): out.append(('Digimon (pixel, folha %s, linha %d, nº %d)' % (folha, L, k), DIG))
    return out


_d199 = _dig('A', 6, 3)
_d199[0:6] = [('Botamon (Digimon, pixel)', DIG), ('Koromon (Digimon, pixel)', DIG), ('Agumon (Digimon, pixel)', DIG), ('Greymon (Digimon, pixel)', DIG), ('MetalGreymon (Digimon, pixel)', DIG), ('WarGreymon (Digimon, pixel)', DIG)]
SHEET.update({
    1: (list(zip(['Luffy (One Piece, chibi, pixel)', 'Zoro (One Piece, chibi, pixel)', 'Sanji (One Piece, chibi, pixel)', 'Chibi de capacete amarelo e óculos (One Piece, pixel)',
                  'Chopper (One Piece, chibi, pixel)', 'Bandeira pirata dos Chapéus de Palha (One Piece, pixel)', 'Nico Robin (One Piece, chibi, pixel)', 'Nami (One Piece, chibi, pixel)',
                  'Chibi de chapéu azul e óculos (One Piece, pixel)'], [OP] * 9)),
        dict(pix=(6, 24), bgcolors=[((236, 230, 218), 34)], flood=False, txtmode=False, rowh=15, min_cells=60, ring_ok=False, maxcells=30000)),
    194: ([('Albert Wesker (Resident Evil, chibi, jaleco branco, gráfico)', RE), ('Albert Wesker (Resident Evil, chibi, casaco preto, gráfico)', RE)],
          dict(maxcells=20000, min_cells=300, rowh=200, ring_ok=False)),
    199: (_d199, dict(_DG, keep=(28, 99, 2, 121), max_w=40, split=16)),
    206: (_dig('B', 6, 3), dict(_DG, keep=(28, 99, 2, 121), max_w=40, split=16)),
    212: (_dig('C', 6, 3, first=('Digimon grande (pixel, folha C, topo)', DIG)), dict(_DG, keep=(1, 99, 2, 121), max_w=40, split=16)),
    218: (list(zip(['Taichi Yagami (Digimon, chibi, óculos de proteção, pixel)', 'Chibi de cabelo azul e camisa amarela (Digimon, pixel)', 'Chibi de cabelo castanho-avermelhado e roupa laranja (Digimon, pixel)',
                    'Chibi de cabelo loiro e roupa verde (Digimon, pixel)', 'Chibi de cabelo azul-escuro e camisa listrada (Digimon, pixel)', 'Chibi de chapéu rosa e roupa vermelha (Digimon, pixel)',
                    'Chibi de chapéu verde e roupa verde (Digimon, pixel)', 'Chibi de cabelo castanho e roupa amarela (Digimon, pixel)'], [DIG] * 8)),
          dict(_DG, keep=(1, 99, 2, 121), max_w=40)),
})

SHEETB.update({
    160: [('Leon S. Kennedy (Resident Evil 4, pixel)', RE, (500, 290, 940, 1090), dict(pix=(8, 40), txtmode=False, ext=False, ruler=False, plate=False, thr=225, sat=18))],
})
