"""Definições (por molde) do tools/mini_cdz.py: de qual arte cada mini dos Cavaleiros do Zodíaco sai e o que foi medido e decidido olhando
(eixo dos olhos, modo da grade, cor da pele, olhos, cores trocadas e retoques à mão)."""

# nome do molde GRANDE (o mini é nome + ' (mini)') -> (remessa, índice na pasta ordenada por nome de arquivo)
SRC = {
    'Seiya de Pégaso (chibi, capacete)': ('14', 18),
    'Shun de Andrômeda (chibi)': ('14', 45),
    'Shiryu de Dragão (chibi)': ('14', 38),
    'Shaka de Virgem (chibi)': ('14', 35),
    'Cavaleiro de Ouro de cabelo roxo (chibi, risada)': ('20', 1),
    'Camus de Aquário (chibi)': ('29', 0),
    'Cavaleiro de Ouro de cabelo azul (chibi, elmo largo)': ('29', 1),
    'Figura de cabelo escuro e armadura de asas cinzas (chibi)': ('29', 7),
    'Aldebaran de Touro (chibi, elmo de chifres)': ('29', 9),
    'Mu de Áries (chibi, elmo)': ('29', 12),
    'Cavaleiro de Ouro de cabelo azul-escuro (chibi, joia vermelha)': ('29', 13),
    'Shun de Andrômeda (chibi, capacete rosa, versão 2)': ('29', 15),
    'Mestre Ancião (Dohko, chibi)': ('29', 19),
    'Saga de Gêmeos (chibi)': ('29', 34),
    'Aiolos de Sagitário (chibi, asas douradas)': ('29', 35),
    'Cavaleiro de Ouro de cabelo loiro espetado (chibi)': ('29', 39),
    'Cavaleiro de Ouro loiro (chibi, joia verde no elmo)': ('29', 43),
    'Myu de Papillon (chibi)': ('29', 51),
    'Mu de Áries (chibi)': ('29', 57),
    'Ikki de Fênix (chibi, versão 2)': ('29', 60),
    'Ikki de Fênix (chibi, elmo)': ('29', 63),
    'Espectro de sapuris roxa e chifres (chibi)': ('29', 80),
    'Aiolia de Leão (chibi)': ('29', 82),
    'Aldebaran de Touro (chibi)': ('29', 83),
    'Cavaleiro de Ouro de cabelo preto comprido (chibi)': ('29', 85),
    'Saga de Gêmeos (chibi, sapuris)': ('29', 98),
    'Seiya de Sagitário (chibi, versão 2)': ('29', 105),
    'Figura de elmo vermelho alado e manto branco': ('29', 76),
    'Seiya de Pégaso (chibi, elmo, versão anterior)': ('29', 5),
    'Hyoga de Cisne (chibi, versão 2, versão anterior)': ('29', 53),
    'Cavaleiro de sapuris cinza-escura (chibi, versão anterior)': ('29', 71),
}
# nome que o CFG do r29_exfinal usa (quando difere do nome do catálogo)
R29NAME = {
    'Shun de Andrômeda (chibi, capacete rosa, versão 2)': 'Shun de Andrômeda (chibi, capacete rosa)',
    'Aiolos de Sagitário (chibi, asas douradas)': 'Seiya de Sagitário (chibi, asas douradas)',
    'Ikki de Fênix (chibi, versão 2)': 'Ikki de Fênix (chibi)',
    'Seiya de Sagitário (chibi, versão 2)': 'Seiya de Sagitário (chibi)',
    'Seiya de Pégaso (chibi, elmo, versão anterior)': 'Seiya de Pégaso (chibi, elmo)',
    'Hyoga de Cisne (chibi, versão 2, versão anterior)': 'Hyoga de Cisne (chibi)',
    'Cavaleiro de sapuris cinza-escura (chibi, versão anterior)': 'Cavaleiro de sapuris cinza-escura (chibi)',
}
BOX = {}            # caixa em pixels (x0, y0, x1, y1) nas artes das remessas 14 e 20, se precisar
MASKKW = {}         # parâmetros do fundo (illus6.build_mask) nas artes das remessas 14 e 20; padrão thr=240, seal=0

# EIXO DOS OLHOS na arte (x em pixels do recorte da figura), medido por `python tools/mini_cdz.py eyefit` (o espelho que mais casa a faixa dos olhos com ela mesma), e o
# MODO da grade: 'center' = eixo no meio de uma conta (vão ímpar entre os olhos), 'edge' = entre duas contas (vão par). O modo e a largura do olho saem da distância,
# em contas, do eixo ao canto de dentro e de fora de cada olho, lida na folha tools/out/cdz_eyefit.png (régua de meia em meia conta). Sem eixo (pose de lado):
# Cavaleiro de cabelo roxo rindo, Mestre Ancião e Figura de elmo vermelho.
AX = {
    'Seiya de Pégaso (chibi, capacete)': (277, 'edge'), 'Shun de Andrômeda (chibi)': (387.5, 'center'), 'Shiryu de Dragão (chibi)': (371.5, 'edge'),
    'Shaka de Virgem (chibi)': (312, 'center'), 'Camus de Aquário (chibi)': (205.5, 'edge'), 'Cavaleiro de Ouro de cabelo azul (chibi, elmo largo)': (274, 'edge'),
    'Figura de cabelo escuro e armadura de asas cinzas (chibi)': (357, 'center'), 'Aldebaran de Touro (chibi, elmo de chifres)': (213.5, 'edge'),
    'Mu de Áries (chibi, elmo)': (276, 'center'), 'Cavaleiro de Ouro de cabelo azul-escuro (chibi, joia vermelha)': (310, 'edge'),
    'Shun de Andrômeda (chibi, capacete rosa, versão 2)': (326, 'edge'), 'Saga de Gêmeos (chibi)': (276, 'edge'), 'Aiolos de Sagitário (chibi, asas douradas)': (356, 'edge'),
    'Cavaleiro de Ouro de cabelo loiro espetado (chibi)': (397, 'center'), 'Cavaleiro de Ouro loiro (chibi, joia verde no elmo)': (229, 'edge'),
    'Myu de Papillon (chibi)': (319.5, 'edge'), 'Mu de Áries (chibi)': (198.5, 'center'), 'Ikki de Fênix (chibi, versão 2)': (382.5, 'center'),
    'Ikki de Fênix (chibi, elmo)': (270, 'center'), 'Espectro de sapuris roxa e chifres (chibi)': (517.5, 'center'), 'Aiolia de Leão (chibi)': (309, 'edge'),
    'Aldebaran de Touro (chibi)': (390.5, 'edge'), 'Cavaleiro de Ouro de cabelo preto comprido (chibi)': (371.5, 'edge'), 'Saga de Gêmeos (chibi, sapuris)': (415.5, 'edge'),
    'Seiya de Sagitário (chibi, versão 2)': (378.5, 'edge'), 'Seiya de Pégaso (chibi, elmo, versão anterior)': (220.5, 'edge'),
    'Hyoga de Cisne (chibi, versão 2, versão anterior)': (400.5, 'center'), 'Cavaleiro de sapuris cinza-escura (chibi, versão anterior)': (271, 'edge'),
}

# cor da PELE na arte quando ela não é reconhecida sozinha (rosto pintado de amarelo-claro nos dourados, pele morena do Ikki e do Aldebaran): vira a conta de pele do molde
SKINRGB = {
    'Shiryu de Dragão (chibi)': (251, 221, 172), 'Cavaleiro de Ouro de cabelo preto comprido (chibi)': (252, 220, 173),
    'Cavaleiro de Ouro de cabelo loiro espetado (chibi)': (252, 228, 142), 'Cavaleiro de Ouro loiro (chibi, joia verde no elmo)': (249, 226, 137),
    'Hyoga de Cisne (chibi, versão 2, versão anterior)': (252, 226, 144), 'Aiolia de Leão (chibi)': (255, 204, 125), 'Ikki de Fênix (chibi, versão 2)': (253, 208, 149),
    'Ikki de Fênix (chibi, elmo)': (250, 196, 136), 'Aldebaran de Touro (chibi)': (255, 194, 88), 'Aldebaran de Touro (chibi, elmo de chifres)': (254, 224, 214),
}
SKINCODE = {'Ikki de Fênix (chibi, versão 2)': 'E14', 'Ikki de Fênix (chibi, elmo)': 'E14', 'Aldebaran de Touro (chibi)': 'E14'}          # pele morena: bege mais escuro

# faixa dos olhos na arte (linhas da grade com folga, de cima da pálpebra até embaixo da íris), lida nas folhas `face` e `heads`; o `eyefit` mede com ela o eixo dos olhos
EYEROWS = {
    'Seiya de Pégaso (chibi, capacete)': (13.8, 16.4), 'Shun de Andrômeda (chibi)': (14.0, 16.5), 'Shiryu de Dragão (chibi)': (14.2, 16.6), 'Camus de Aquário (chibi)': (13.0, 15.4),
    'Cavaleiro de Ouro de cabelo azul (chibi, elmo largo)': (13.0, 15.6), 'Figura de cabelo escuro e armadura de asas cinzas (chibi)': (14.4, 16.3),
    'Mu de Áries (chibi, elmo)': (13.6, 16.4), 'Cavaleiro de Ouro de cabelo azul-escuro (chibi, joia vermelha)': (14.4, 16.4),
    'Shun de Andrômeda (chibi, capacete rosa, versão 2)': (15.2, 17.6), 'Saga de Gêmeos (chibi)': (14.0, 16.6), 'Seiya de Sagitário (chibi, versão 2)': (14.0, 16.6),
    'Mu de Áries (chibi)': (12.6, 15.3),
    'Aiolos de Sagitário (chibi, asas douradas)': (14.5, 16.7), 'Cavaleiro de Ouro de cabelo loiro espetado (chibi)': (13.6, 16.0),
    'Cavaleiro de Ouro loiro (chibi, joia verde no elmo)': (14.4, 16.4), 'Myu de Papillon (chibi)': (14.6, 16.6), 'Ikki de Fênix (chibi, versão 2)': (15.0, 17.2),
    'Ikki de Fênix (chibi, elmo)': (15.5, 17.6), 'Espectro de sapuris roxa e chifres (chibi)': (16.0, 18.2), 'Aiolia de Leão (chibi)': (15.4, 17.6),
    'Aldebaran de Touro (chibi)': (15.4, 17.4), 'Cavaleiro de Ouro de cabelo preto comprido (chibi)': (14.2, 16.6), 'Saga de Gêmeos (chibi, sapuris)': (14.2, 16.8),
    'Seiya de Pégaso (chibi, elmo, versão anterior)': (15.0, 17.4), 'Hyoga de Cisne (chibi, versão 2, versão anterior)': (14.4, 16.6),
    'Cavaleiro de sapuris cinza-escura (chibi, versão anterior)': (15.4, 17.4), 'Aldebaran de Touro (chibi, elmo de chifres)': (16.6, 18.4),
    'Shaka de Virgem (chibi)': (16.3, 17.5),
}

# OLHOS (pedido dele: horizontais, simétricos e homogêneos, seguindo a arte): estilo, linha da pálpebra (grade com folga) e a cor da íris DA ARTE. As colunas saem
# sozinhas do eixo e do modo; y = pixel da arte (no recorte da figura) no meio da linha da pálpebra, para valer com qualquer tamanho de grade. Estilos (mini_cdz.EYES): 'I' = 4 de largura, íris 2x2 no meio e branco dos dois lados (olho grande da arte); 'F' = 3 de largura, íris 2x2
# do lado de dentro e branco do lado de fora; 'Y' = olho fechado; 'B' e 'P' = pupila preta pequena sob a sobrancelha (Aldebaran).
EYE = {
    'Seiya de Pégaso (chibi, capacete)': dict(style='I', y=319.6, iris='F11'),
    'Shun de Andrômeda (chibi)': dict(style='I', y=459.0, iris='H5'),          # a íris verde-escura da arte é da cor do cabelo e sumia: cinza-escuro, como no molde grande
    'Shiryu de Dragão (chibi)': dict(style='I', y=455.1, iris='H5'),
    'Shaka de Virgem (chibi)': dict(style='Z', y=447.9, iris='H7'),
    'Camus de Aquário (chibi)': dict(style='I', y=235.7, iris='C8'),
    'Cavaleiro de Ouro de cabelo azul (chibi, elmo largo)': dict(style='I', y=302.7, iris='C8'),
    'Figura de cabelo escuro e armadura de asas cinzas (chibi)': dict(style='F', y=334.0, iris='B15'),
    'Aldebaran de Touro (chibi, elmo de chifres)': dict(style='P', y=376.4, iris='H7'),
    'Mu de Áries (chibi, elmo)': dict(style='I', y=310.3, iris='C8'),
    'Cavaleiro de Ouro de cabelo azul-escuro (chibi, joia vermelha)': dict(style='I', y=340.9, iris='C9'),
    'Shun de Andrômeda (chibi, capacete rosa, versão 2)': dict(style='I', y=389.4, iris='H5'),
    'Saga de Gêmeos (chibi)': dict(style='I', y=342.8, iris='C8'),
    'Aiolos de Sagitário (chibi, asas douradas)': dict(style='I', y=343.3, iris='H5'),
    'Cavaleiro de Ouro de cabelo loiro espetado (chibi)': dict(style='F', y=423.2, iris='C7'),
    'Cavaleiro de Ouro loiro (chibi, joia verde no elmo)': dict(style='F', y=265.2, iris='C7', k0=3, only='L'),          # o outro olho está sob a atadura, como na arte
    'Myu de Papillon (chibi)': dict(style='F', y=328.0, iris='E10'),
    'Mu de Áries (chibi)': dict(style='I', y=209.1, iris='B15'),
    'Ikki de Fênix (chibi, versão 2)': dict(style='F', y=472.5, iris='H5', face_also=('A10', 'G2', 'G9', 'G5')),          # o rosto da arte é laranja-claro, da cor do elmo: vira pele só dentro do rosto
    'Ikki de Fênix (chibi, elmo)': dict(style='F', y=412.7, iris='H5'),
    'Espectro de sapuris roxa e chifres (chibi)': dict(style='F', y=587.2, iris='A13'),
    'Aiolia de Leão (chibi)': dict(style='I', y=394.1, iris='B15'),
    'Aldebaran de Touro (chibi)': dict(style='A', y=444.3, iris='H7'),
    'Cavaleiro de Ouro de cabelo preto comprido (chibi)': dict(style='I', y=455.1, iris='H5'),
    'Saga de Gêmeos (chibi, sapuris)': dict(style='I', y=453.7, iris='B8'),
    'Seiya de Sagitário (chibi, versão 2)': dict(style='I', y=455.1, iris='F11'),
    'Seiya de Pégaso (chibi, elmo, versão anterior)': dict(style='I', y=267.1, iris='F11'),
    'Hyoga de Cisne (chibi, versão 2, versão anterior)': dict(style='F', y=456.6, iris='C7'),
    'Cavaleiro de sapuris cinza-escura (chibi, versão anterior)': dict(style='I', y=307.1, iris='H4'),
}

# TAMANHO: n = contas do lado maior da figura (sem o contorno preto de fora). `python tools/mini_cdz.py fit` acha o maior n cujo molde final cabe em 30x30
# (o padrão é 28; as pontas finas e o contorno fazem o molde final ter de 28 a 30).
N = {
    'Shiryu de Dragão (chibi)': 30, 'Shaka de Virgem (chibi)': 29, 'Figura de cabelo escuro e armadura de asas cinzas (chibi)': 30,
    'Cavaleiro de Ouro de cabelo azul-escuro (chibi, joia vermelha)': 29, 'Shun de Andrômeda (chibi, capacete rosa, versão 2)': 29, 'Mestre Ancião (Dohko, chibi)': 30,
    'Aiolos de Sagitário (chibi, asas douradas)': 29, 'Myu de Papillon (chibi)': 30, 'Espectro de sapuris roxa e chifres (chibi)': 30, 'Aiolia de Leão (chibi)': 29,
    'Cavaleiro de Ouro de cabelo preto comprido (chibi)': 30, 'Saga de Gêmeos (chibi, sapuris)': 29, 'Figura de elmo vermelho alado e manto branco': 29,
}

SPEC = {}
for _n, (_a, _m) in AX.items(): SPEC.setdefault(_n, {}).update(ax=_a, mode=_m)
for _n, _v in N.items(): SPEC.setdefault(_n, {})['n'] = _v
for _n, _c in SKINRGB.items(): SPEC.setdefault(_n, {})['skin_rgb'] = _c
for _n, _c in SKINCODE.items(): SPEC.setdefault(_n, {})['skin_code'] = _c
for _n, _e in EYE.items(): SPEC.setdefault(_n, {})['eye'] = dict(_e)


def S(name, **kw):
    assert name in SRC, name
    SPEC.setdefault(name, {}).update(kw)


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------
# CORES TROCADAS e RETOQUES À MÃO (coordenadas da grade COM FOLGA, as da folha `python tools/mini_cdz.py face "nome"`)
S('Cavaleiro de Ouro de cabelo roxo (chibi, risada)', colmap=[((250, 232, 191), 16, 'E11'), ((243, 194, 161), 14, 'E11'), ((251, 243, 106), 14, 'A4'), ((249, 245, 154), 14, 'A4')])
S('Mestre Ancião (Dohko, chibi)', skin=False, colmap=[((228, 165, 98), 18, 'G9'), ((238, 204, 161), 18, 'G1'), ((198, 119, 61), 18, 'G13')])
S('Cavaleiro de Ouro de cabelo azul-escuro (chibi, joia vermelha)', colmap=[((20, 2, 174), 22, 'C9')])
S('Myu de Papillon (chibi)', colmap=[((246, 229, 222), 14, 'E11')])          # a pele (rosada quase branca) caía no branco

K = 'H7'
# Cavaleiro de cabelo roxo rindo: a arte tem os olhos FECHADOS em "> <" (rindo) e a boca aberta; a cabeça é inclinada na arte, mas no molde os dois olhos ficam na
# mesma altura (pedido dele: simétricos). A sombra do nariz (G3) e o risco do elmo na testa viram pele.
S('Cavaleiro de Ouro de cabelo roxo (chibi, risada)', ops=[
    ('map', 11, 18, 9, 20, {'G3': 'E11'}), ('set', {(12, 17): 'E11', (12, 18): 'E11'}),
    ('set', {(13, 10): K, (13, 11): K, (14, 12): K, (15, 10): K, (15, 11): K, (13, 17): K, (13, 18): K, (14, 16): K, (15, 17): K, (15, 18): K}),
])
# Mestre Ancião (rosto de lado, pele lilás): olhos semicerrados = 2 contas pretas cada, sob a sobrancelha roxa, como na arte; o risco preto solto entre eles sai
S('Mestre Ancião (Dohko, chibi)', ops=[
    ('set', {(9, 19): 'D6', (9, 17): 'D6', (10, 16): 'D6', (10, 19): 'D6'}),
    ('set', {(10, 14): K, (10, 15): K, (10, 20): K, (10, 21): K, (9, 14): 'D7', (9, 15): 'D7', (9, 16): 'D7', (9, 20): 'D7', (9, 21): 'D7', (9, 22): 'D7'}),
])
S('Mu de Áries (chibi)', ops=[('set', {(11, 11): 'F7', (11, 13): 'F7'})])                                  # as duas pintas da testa
S('Cavaleiro de sapuris cinza-escura (chibi, versão anterior)', ops=[('set', {(10, 13): 'C8', (10, 14): 'C8'})])      # a joia azul do elmo
S('Ikki de Fênix (chibi, versão 2)', ops=[('set', {(15, 11): 'D2'})])                                        # ponta do elmo entre os olhos, igual dos dois lados


def A(name, *ops, **kw):
    """acrescenta ops (sem apagar as que o molde já tem) e outros parâmetros"""
    assert name in SRC, name
    sp = SPEC.setdefault(name, {})
    sp['ops'] = list(sp.get('ops', ())) + list(ops)
    for k, v in kw.items():
        if k == 'colmap': sp['colmap'] = list(sp.get('colmap', ())) + list(v)
        else: sp[k] = v


def M_(mp): return ('map', 0, 99, 0, 99, mp)          # troca de código no molde inteiro


# CORES RARAS (1 a 3 contas de uma cor só no molde inteiro; `scratchpad/cdz_rare.py` lista): o que é RUÍDO vira a cor vizinha, para ele não precisar de 1 conta de uma
# cor a mais; o que é DETALHE DA ARTE fica: joia vermelha do Shaka (3) e do dragão do Shiryu (2), faceta clara da joia do Aiolia (2), fivela vermelha do Hyoga (2),
# punho roxo do Myu (3), pintas da testa do Mu (2) e joia azul do Cavaleiro de sapuris cinza (2).
A('Seiya de Pégaso (chibi, capacete)', M_({'G3': 'E11'}))
A('Shun de Andrômeda (chibi)', M_({'D7': 'D6'}))
A('Shiryu de Dragão (chibi)', M_({'F11': 'A3', 'G3': 'E11', 'H3': 'E11', 'C11': 'C10'}))
A('Aldebaran de Touro (chibi, elmo de chifres)', M_({'H4': 'H7'}))
A('Mu de Áries (chibi, elmo)', M_({'H4': 'D9'}))
A('Cavaleiro de Ouro de cabelo azul-escuro (chibi, joia vermelha)', M_({'C8': 'C9'}))
A('Shun de Andrômeda (chibi, capacete rosa, versão 2)', M_({'D8': 'D9'}))
A('Mestre Ancião (Dohko, chibi)', M_({'D15': 'D7', 'M9': 'G13'}))
A('Cavaleiro de Ouro loiro (chibi, joia verde no elmo)', M_({'H4': 'H7'}))
A('Mu de Áries (chibi)', M_({'G14': 'E11'}))
A('Ikki de Fênix (chibi, elmo)', M_({'D15': 'E14'}))
A('Espectro de sapuris roxa e chifres (chibi)', M_({'H4': 'H7'}))
A('Cavaleiro de Ouro de cabelo preto comprido (chibi)', M_({'G7': 'E11'}))
A('Saga de Gêmeos (chibi, sapuris)', M_({'D15': 'H7'}))
A('Figura de elmo vermelho alado e manto branco', M_({'H4': 'H3', 'D2': 'D9', 'F11': 'F5'}))
A('Hyoga de Cisne (chibi, versão 2, versão anterior)', M_({'H3': 'H2'}))
# Seiya de elmo: o vermelho-escuro da roupa (137,45,30) caía no marrom F11 e a cintura virava uma mancha marrom: é vermelho (F5), como na arte
A('Seiya de Pégaso (chibi, elmo, versão anterior)', M_({'G3': 'H7', 'G5': 'A4', 'G17': 'G7', 'G2': 'E11'}), colmap=[((137, 45, 30), 16, 'F5')])
