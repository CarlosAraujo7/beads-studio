# Tabela da remessa 40 (lida por r40_exfinal.py com exec). idx = posição na lista ordenada por nome de arquivo (o número das folhas src_40_*.png).
def LET(code):
    """a letra do molde de uma conta do kit pelo código Pindou (C16, H7…)"""
    return next(c['letter'] for c in r5._A_COL if c['code'] == code)


DEFAULT['lab_tol'] = 4.0
WHITEFIX = [((230, 230, 233), 14, LET('H2'))]          # o branco H2 sob a marca d'água de texto fica (229,229,230): na legenda destes gráficos não há H1 (transparente), então é H2

import r40_grid as G40


_GRID_CACHE = {}


def GR(idx, **over):
    """a grade do gráfico (sem régua nem legenda) pela régua do próprio gráfico + linhas (r40_grid.grid_for; cache em tools/out/r40_grid_cache.json: apague para refazer); `over` troca qualquer campo"""
    import json as _json
    cp = os.path.join(HERE, 'out', 'r40_grid_cache.json')
    if not _GRID_CACHE and os.path.exists(cp): _GRID_CACHE.update(_json.load(open(cp, encoding='utf-8')))
    if str(idx) not in _GRID_CACHE:
        g = G40.grid_for(idx)
        _GRID_CACHE[str(idx)] = dict(px=float(g['px']), py=float(g['py']), ox=float(g['ox']), oy=float(g['oy']), W=int(g['W'] or 0), H=int(g['H'] or 0))
        _json.dump(_GRID_CACHE, open(cp, 'w', encoding='utf-8'))
    d = dict(_GRID_CACHE[str(idx)])
    d.update(over)
    return d


def VZ(idx, rows=8, x0=830):
    """zona da marca d'água dos vitrais ('禁 转载 二创@粒粒', canto de cima à direita da captura): x >= x0 e até `rows` linhas da grade (em pixels da imagem inteira)"""
    g = GR(idx)
    return [(x0, 0, 1200, g['oy'] + rows * g['py'])]


# ---- folhas de personagens (Bloom Studio / 豆画, Mard): células de ~11,3 a 11,9 px, uma legenda só; o texto de cada conta tem 5 px (o OCR não lê): conta = célula com o código escrito (o centro difere do anel) ou escura.
# A régua de cima vai até 99 (folhas 0 e 2), 104 (folha 1) e 105 (folha 3): a figura da 5ª coluna das folhas 1 e 3 passa da coluna 99; as alturas vêm da régua da esquerda
SHEETS = {0: (99, 113), 1: (104, 112), 2: (99, 115), 3: (105, 111)}
for _i, (_w, _h) in SHEETS.items():
    K[_i] = dict(grid=(lambda i=_i, w=_w, h=_h: GR(i, W=w, H=h)), need_text='only', center_kw=dict(thr=75, thr_lo=45, dark_free=80, sat_free=40), ext=False, ruler=False, nodefault=True)
    K[_i]['mask_fn'] = (lambda M, arr, ink, i=_i, w=_w, h=_h: shadow_shell(i, GR(i, W=w, H=h), M))          # a sombra cinza por fora do contorno preto

# Conferência célula a célula contra o total do cabeçalho (4679, 4850, 4853, 4646) e a legenda: cada figura tem o contorno preto fechado, e a sombra mole que o aplicativo põe em volta dele engana o texto (a célula VAZIA entre
# contas pretas tem anel cinza com gradiente). Vãos vazios (cinza sem código, vistos um a um em zoom): folha 1 (94,27); folha 2 (107,73) = célula vazia sob o ícone do TikTok; folha 3 (56,84), (56,94), (91,12), (98,99) e
# (102,78) (esta também sob o ícone: anel cinza 172, não branco). Folha 0 (105,73): conta PRETA do contorno escondida sob o ícone do TikTok (a figura é simétrica: o espelho (105,63) é preto).
K[0]['force_fg'] = [(105, 105, 73, 73)]; K[0]['force_rgb'] = {(105, 73): (17, 17, 17)}
K[1]['force_bg'] = [(94, 94, 27, 27)]
K[2]['force_bg'] = [(107, 107, 73, 73)]
K[3]['force_bg'] = [(56, 56, 84, 84), (56, 56, 94, 94), (91, 91, 12, 12), (98, 98, 99, 99), (102, 102, 78, 78)]


def PG(idx, window=None, **over):
    """grade da imagem inteira pelos códigos escritos nas células (r40_grid.lattice_from_text), para os gráficos sem régua"""
    import r40_grid as G
    from PIL import Image
    lt = G.lattice_from_text(idx, window)
    W0, H0 = Image.open(G.LG.files()[idx]).size
    p = float(np.mean([lt['px'], lt['py']])) if abs(lt['px'] - lt['py']) < 0.3 else None
    px = lt['px'] if p is None else p; py = lt['py'] if p is None else p
    d = dict(px=float(px), py=float(py), ox=float(lt['ox'] % px), oy=float(lt['oy'] % py))
    d['W'] = int((W0 - d['ox']) / px) + 1; d['H'] = int((H0 - d['oy']) / py) + 1
    d.update(over)
    return d


# ---- borboletas em pergaminho ("Wendy": sem régua, fundo bege com a grade em linhas brancas): a conta é a célula com o código escrito; título e legenda ficam fora da janela
PARCH = [33, 37, 40, 58, 62, 64, 66, 67, 68, 70, 71]
for _i in PARCH:
    K[_i] = dict(grid=(lambda i=_i: PG(i)), window=(60, 235, 900, 960), drop_junk_isolated=True, drop_bgcolor_junk=28.0, need_text='only', center_kw=dict(thr=75, thr_lo=45, dark_free=80, sat_free=0), ext=False, ruler=False, nodefault=True)


# ---- vitrais (粒粒皆辛苦 "拼豆版", 1200 x 2136): o código escrito em cada conta; a marca d'água '禁 转载 二创@粒粒' do canto de cima à direita cobre contas e cria células escuras falsas: ali só vale a célula com código legível (OCR)
SG = [12, 16, 20, 24, 28, 32, 36, 39, 42, 45, 48, 51]
for _i in SG:
    K[_i] = dict(grid=(lambda i=_i: GR(i)), veto_zone=VZ(_i), white_needs_ocr=True, white_dev=150.0, colmap=WHITEFIX, ext=False, ruler=False, nodefault=True)

# ---- borboletas "Wendy" com régua (40x40, 48x48 ou 32x32): grade quadrada
BUT = [13, 17, 21, 25, 29, 43, 46, 49, 52, 54, 56, 60, 69, 72]
for _i in BUT:
    _g = GR(_i); _n = max(_g['W'], _g['H'])
    K[_i] = dict(grid=(lambda i=_i, n=_n: GR(i, W=n, H=n)), ext=False, ruler=False, nodefault=True)


# ---- pandas ("Perler Beads Generator" / 灰糖图纸, captura com faixas pretas em cima e embaixo): régua dos dois lados, o código escrito em cada conta e a legenda "H7 331" no pé
PANDA = [14, 18, 22, 26, 30, 34]
for _i in PANDA:
    K[_i] = dict(grid=(lambda i=_i: GR(i)), need_text='only', center_kw=dict(thr=75, thr_lo=45, dark_free=80, sat_free=0), fill=False, white_needs_ocr=True, colmap=WHITEFIX, ext=False, ruler=False, nodefault=True)

# panda 34 (outro aplicativo: régua só à esquerda, legenda "Materials (5)" abaixo: H7 340 + B17 154 + H2 143 + B8 85 + A16 22 = 744): grade pelos códigos escritos; janela sem a legenda
K[34] = dict(grid=(lambda: PG(34)), window=(60, 250, 1170, 1530), need_text='only', center_kw=dict(thr=75, thr_lo=45, dark_free=80, sat_free=0), fill=False, white_needs_ocr=True, colmap=WHITEFIX, ext=False, ruler=False, nodefault=True)

# vitral 28: a célula (10, 40) é traço da marca d'água (texto '5S', desvio 73 numa célula clara): não é conta (o total impresso, 2750, fecha sem ela)
K[28]['force_bg'] = [(10, 10, 40, 40)]


# ---- plantas e figuras de 豆画/Mard(N) (cartão com a grade de 5 em 5 em laranja, código escrito em cada conta; N do cabeçalho = total de contas)
PLANT = [5, 6, 7, 8, 9, 10, 11]
for _i in PLANT:
    K[_i] = dict(grid=(lambda i=_i: GR(i)), need_text='only', center_kw=dict(thr=75, thr_lo=45, dark_free=80, sat_free=0), fill=False, white_needs_ocr=True, white_dev=150.0, colmap=WHITEFIX, ext=False, ruler=False, nodefault=True)
for _i in (6, 7, 8):
    K[_i] = dict(grid=(lambda i=_i: GR(i)), need_text='only', center_kw=dict(thr=75, thr_lo=45, dark_free=80, sat_free=0), fill=False, ext=False, ruler=False, nodefault=True)
for _i in (6, 7, 8):
    K[_i] = dict(grid=(lambda i=_i: GR(i)), ext=False, ruler=False, nodefault=True)
for _i in (6, 7, 8):
    K[_i] = dict(grid=(lambda i=_i: GR(i)), fill_needs_dev=50, ext=False, ruler=False, nodefault=True)

# 9 e 10 (Judy e Nick, Zootopia; cabeçalho 215 e 213): a marca d'água '敲极爱黄酥' cobre as últimas linhas e o texto dela parece código nas células VAZIAS (judy: linha 22, colunas 11 a 16 = 6; nick: linhas 20 e 21, colunas 12 a 18 = 11)
K[9]['force_bg'] = [(22, 22, 11, 16)]
K[10]['force_bg'] = [(20, 21, 12, 18)]

# 69 (borboleta lavanda, Total: 298): a marca d'água 'Wendy' cobre a célula (11, 14); o espelho dela, (11, 18), é vazio: a borboleta é simétrica
K[69]['force_bg'] = [(11, 11, 14, 14)]

# ---- cartões com a grade inteira cheia de contas (iBeads, 画像素, "MARD 色号"): conta = célula com o código escrito; o fundo (H2 branco, B20 verde, P4 rosa…) também é de contas
OTHERS = [4, 15, 19, 23, 27, 35, 38, 41, 44, 47, 50, 53, 55, 57]
for _i in OTHERS:
    K[_i] = dict(grid=(lambda i=_i: GR(i)), need_text='only', center_kw=dict(thr=75, thr_lo=45, dark_free=80, sat_free=0), fill=False, white_needs_ocr=True, white_dev=150.0, colmap=WHITEFIX, ext=False, ruler=False, nodefault=True)

# 35: a última linha do cartão é a legenda em chinês ("图纸请勿二次上传/未授权商用", 8 células com texto que não é conta) e (8, 25) é traço da marca d'água
K[35]['force_bg'] = [(33, 33, 0, 25), (8, 8, 25, 25), (20, 20, 0, 0)]

# 47: (25, 8) é um branco com texto 'I9' (resto de marca d'água); 55 e 57: a marca d'água do cartão (número em cinza por cima) dá texto forte em células vazias brancas: aqui o branco só vale com o código H2 lido pelo OCR
K[47]['force_bg'] = [(25, 25, 8, 8)]
for _i in (55, 57): K[_i]['white_dev'] = None
K[55]['white_dev'] = 150.0; K[55]['drop_junk_isolated'] = True

# 55: o carimbo vermelho "ci薯片吗" (anotação por cima da imagem) cai em células VAZIAS fora do círculo (linhas 0 a 2): não são contas
K[55]['force_bg'] = [(0, 1, 5, 13), (0, 2, 32, 40), (2, 2, 14, 14)]
K[57]['force_bg'] = [(3, 3, 17, 17), (23, 23, 20, 20)]          # dois brancos com texto '2' isolados: resto da marca d'água

# 41: o logotipo/anotação do canto de cima à esquerda ("炸毛小黑 阿宁不慌呀") cobre células vazias (linhas 0 a 7, colunas 0 a 12): não são contas (legenda: 1051)
K[41]['force_bg'] = [(0, 7, 0, 12)]

# 27 (画像素: árvore de Natal com a bola de fuligem; 58 x 60 células de 19,6 px, grade escura de 5 em 5; legenda por fichas com a contagem embaixo: soma 792): fundo branco; conta = célula colorida ou com texto; a régua azul e a legenda ficam fora da janela
K[27] = dict(grid=(lambda: PG(27, ox=30.4, oy=19.4)), window=(40, 70, 1170, 1250), fill=True, white_needs_ocr=False, ext=False, ruler=False, nodefault=True)

# ---- hambúrgueres do Pingu (768 x 768, pixel art sobre grade cinza SEM código nem legenda): célula colorida = conta; o branco fechado dentro da figura (olhos) também
BURGER = [59, 61, 63, 65]
for _i in BURGER:
    K[_i] = dict(grid=(lambda i=_i: GR(i, W=47, H=47)), ext=False, ruler=False, nodefault=True)

# 31: pão pequeno num gráfico 30 x 29 quase vazio (58 contas: legenda 5+2+9+12+6+7+9+8); a grade tem moldura azul e régua; conta = célula colorida ou com o código escrito
K[31] = dict(grid=(lambda: GR(31, W=30, H=29)), need_text='only', center_kw=dict(thr=75, thr_lo=45, dark_free=80, sat_free=0), fill=False, ext=False, ruler=False, nodefault=True)

# vitral 32: o cabeçalho da captura está cortado e a régua da esquerda lida só até 65; a captura tem 49 x 70 (a régua de baixo mostra 69 e 70) e a legenda soma ~3413 (49 colunas x 70 linhas = 3430 células)
K[32] = dict(grid=(lambda: GR(32, W=49, H=70)), veto_zone=VZ(32), white_needs_ocr=True, white_dev=150.0, colmap=WHITEFIX, ext=False, ruler=False, nodefault=True)

# 67 = a mesma borboleta verde da 29 (repetida dentro da remessa; ponto 7 da LEI DA FIDELIDADE: imagem igual NÃO entra)
SKIP[67] = 'igual à 29'


# 23 (Pingu sobre fundo verde, 40 x 40 = 1600 contas: o fundo B20 TAMBÉM é de contas; legenda B20 1216 + H7 219 + H2 97 + A26 55 + A5 9 + F5 4) e 50 (Pingu e a maçã sobre fundo rosa P4, 34 x 34 = 1156): a marca d'água
# ('别管我了', 'Dr.Pokemon_') por cima do FUNDO pinta 16 e 10 células de cinza ou marrom: são contas do fundo (isoladas, a mais de 3 células da figura; a contagem do fundo e a do H7 só fecham com a legenda assim)
_REF23 = (0, 0)
K[23]['force_like'] = [(c, _REF23) for c in [(10, 26), (11, 26), (12, 26), (10, 29), (10, 30), (11, 28), (11, 30), (12, 28), (12, 30), (13, 30), (11, 32), (11, 33), (12, 33), (11, 35), (11, 37), (15, 4), (32, 21), (32, 38)]]
# 50: as contas que o traço da marca d'água escureceu (vistas uma a uma em zoom, o código escrito na célula decide; as contagens da legenda fecham: P4 509, R1 240, G6 23, A5 11, F23 7):
K[50]['force_like'] = ([(c, _REF23) for c in [(4, 18), (31, 18), (32, 17), (32, 19), (33, 18), (33, 19), (31, 21), (32, 21), (31, 25), (32, 23), (29, 26), (31, 15), (32, 15)]]          # P4 (o fundo)
                       + [((11, 17), (16, 16)), ((12, 26), (16, 16)), ((21, 18), (16, 16))]          # R1
                       + [((29, 9), (27, 9)), ((30, 10), (27, 9))]          # G6
                       + [((13, 10), (14, 9))]          # A5
                       + [((13, 27), (15, 29))])          # F23


# fusão do ruído de JPEG por densidade em Lab (g33.snap_lab): a cor de uma mesma conta da legenda cai em duas contas vizinhas do kit quando fica na fronteira entre elas (as folhas tinham ~35 contas assim cada uma, e a A26 do Pingu 23 virou A13 e A6)
LAB_TOL = float(os.environ.get('R40_LABTOL', '4.0'))
for _k in K.values(): _k.setdefault('lab_tol', LAB_TOL)


# ---- o nome e a série de cada gráfico (o que a imagem mostra; os incertos são CHUTE e o relatório diz quais)
_NM = {
    4: ('Rosa preta (gráfico)', 'Plantas'),
    5: ('Copo-de-leite em vaso (gráfico)', 'Plantas'),
    6: ('Caladium em vaso cinza (gráfico)', 'Plantas'),
    7: ('Suculenta verde em vaso bege (gráfico)', 'Plantas'),
    8: ('Suculenta rosada em vaso de terracota (gráfico)', 'Plantas'),
    9: ('Judy Hopps (Zootopia, chibi, gráfico)', 'Zootopia'),
    10: ('Nick Wilde (Zootopia, chibi, gráfico)', 'Zootopia'),
    11: ('Carinha pastel redonda de borda arco-íris (gráfico)', 'Genéricos'),
    12: ('Totoro (Meu Amigo Totoro, vitral, gráfico)', 'Studio Ghibli'),
    13: ('Borboleta azul-turquesa e marrom (gráfico)', 'Borboletas'),
    14: ('Panda deitado sobre folha (gráfico)', 'Animais'),
    15: ('Pingu (foto de documento, gráfico)', 'Pingu'),
    16: ('Kiki (O Serviço de Entregas da Kiki, vitral, gráfico)', 'Studio Ghibli'),
    17: ('Borboleta azul-celeste (gráfico)', 'Borboletas'),
    18: ('Panda comendo bambu (gráfico)', 'Animais'),
    19: ('Pingu em chamas (gráfico)', 'Pingu'),
    20: ('Chihiro (A Viagem de Chihiro, vitral, gráfico)', 'Studio Ghibli'),
    21: ('Borboleta azul e cinza (gráfico)', 'Borboletas'),
    22: ('Panda com bambu (gráfico)', 'Animais'),
    23: ('Pingu de luvas (gráfico)', 'Pingu'),
    24: ('Kodama (Princesa Mononoke, vitral, gráfico)', 'Studio Ghibli'),
    25: ('Borboleta amarela e preta (gráfico)', 'Borboletas'),
    26: ('Panda sentado de costas (gráfico)', 'Animais'),
    27: ('Árvore de Natal com a bolinha de fuligem (gráfico)', 'Studio Ghibli'),
    28: ('Sem-Rosto (A Viagem de Chihiro, vitral, gráfico)', 'Studio Ghibli'),
    29: ('Borboleta verde e preta (gráfico)', 'Borboletas'),
    30: ('Panda deitado (gráfico)', 'Animais'),
    31: ('Pãozinho (gráfico)', 'Genéricos'),
    32: ('Calcifer (O Castelo Animado, vitral, gráfico)', 'Studio Ghibli'),
    33: ('Borboleta vermelha (gráfico)', 'Borboletas'),
    34: ('Panda na cesta de bambu (gráfico)', 'Animais'),
    35: ('Pingu com bastão (gráfico)', 'Pingu'),
    36: ('Fuligens (Meu Amigo Totoro, vitral, gráfico)', 'Studio Ghibli'),
    37: ('Borboleta preta e verde-água (gráfico)', 'Borboletas'),
    38: ('Pingu de pés vermelhos (gráfico)', 'Pingu'),
    39: ('San e Moro (Princesa Mononoke, vitral, gráfico)', 'Studio Ghibli'),
    40: ('Borboleta azul Morpho (gráfico)', 'Borboletas'),
    41: ('Pingu de fantasia vermelha (gráfico)', 'Pingu'),
    42: ('Jiji (O Serviço de Entregas da Kiki, vitral, gráfico)', 'Studio Ghibli'),
    43: ('Borboleta laranja e azul (gráfico)', 'Borboletas'),
    44: ('Pingu com panela (gráfico)', 'Pingu'),
    45: ('Haku (A Viagem de Chihiro, vitral, gráfico)', 'Studio Ghibli'),
    46: ('Borboleta preta e verde-clara (gráfico)', 'Borboletas'),
    47: ('Pingu sobre uma torta de morango (gráfico)', 'Pingu'),
    48: ('Ponyo (vitral, gráfico)', 'Studio Ghibli'),
    49: ('Borboleta verde-clara (gráfico)', 'Borboletas'),
    50: ('Pingu e a maçã (gráfico)', 'Pingu'),
    51: ('Castelo no Céu (vitral, gráfico)', 'Studio Ghibli'),
    52: ('Borboleta azul e verde-água (gráfico)', 'Borboletas'),
    53: ('Pingu com rosquinha (gráfico)', 'Pingu'),
    54: ('Borboleta rosa e lilás (gráfico)', 'Borboletas'),
    55: ('Pingu e o ursinho (medalhão, gráfico)', 'Pingu'),
    56: ('Borboleta creme e rosa (gráfico)', 'Borboletas'),
    57: ('Pingu com buquê de flores (gráfico)', 'Pingu'),
    58: ('Borboleta preta de manchas azuis e roxas (gráfico)', 'Borboletas'),
    59: ('Hambúrguer do Pingu (gráfico)', 'Pingu'),
    60: ('Borboleta azul-ciano e marrom (gráfico)', 'Borboletas'),
    61: ('Hambúrguer-urso do Pingu (gráfico)', 'Pingu'),
    62: ('Borboleta Papilio helenus (gráfico)', 'Borboletas'),
    63: ('Hambúrguer do Pingu com cone (gráfico)', 'Pingu'),
    64: ('Borboleta de asas azuis e verdes (gráfico)', 'Borboletas'),
    65: ('Hambúrguer de alface e Pingu (gráfico)', 'Pingu'),
    66: ('Borboleta verde-escura (gráfico)', 'Borboletas'),
    68: ('Borboleta creme e marrom (gráfico)', 'Borboletas'),
    69: ('Borboleta lavanda (gráfico)', 'Borboletas'),
    70: ('Borboleta pavão (gráfico)', 'Borboletas'),
    71: ('Borboleta preta de manchas azuis (gráfico)', 'Borboletas'),
    72: ('Borboleta rabo-de-andorinha amarela e preta (gráfico)', 'Borboletas'),
}
NAMES.update(_NM)


# ---- repetidas (ponto 7 da LEI DA FIDELIDADE: molde igual a um que já está no catálogo, ou a outro da própria remessa, NÃO entra; o relatório diz "não coloquei X: igual a Y")
EXCLUDE['Bob Esponja (chibi, folha)'] = 'o mesmo desenho do "Bob Esponja (pixel)" do catálogo (mesma pose e tamanho 15x16; muda só o sombreado: 38% das contas iguais)'
EXCLUDE['Gary (Bob Esponja, chibi)'] = 'o mesmo desenho do "Gary (pixel)" do catálogo (mesma pose e tamanho 16x15; 60% das contas iguais)'
EXCLUDE['Seu Sirigueijo (Bob Esponja, chibi)'] = 'o mesmo desenho do "Sr. Sirigueijo (pixel)" do catálogo (mesma pose e tamanho 21x20; 42% das contas iguais)'
EXCLUDE['Tico (Tico e Teco, chibi, folha 4)'] = 'o mesmo desenho do "Tico (Tico e Teco, chibi)" da folha 3 desta remessa (13x17; 63% das contas iguais)'
