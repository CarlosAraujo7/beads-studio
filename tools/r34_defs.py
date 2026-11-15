"""Definições (por molde) da remessa 34 (12 chibis de Cavaleiros do Zodíaco), no MESMO padrão dos minis dos Cavaleiros (tools/mini_cdz.py, CLAUDE.md §7.66): até 30x30, direto da
arte, grade alinhada ao eixo dos olhos, olhos horizontais e iguais (espelhados no eixo medido na arte, íris na cor da arte), pele lisa, contorno preto, cores quase iguais
unidas, e a linha preta embaixo dos pés fechada (ajuste que ele fez à mão nos minis do Shiryu e do Ikki, 2026-11-13).

ART: índice do arquivo na pasta `remessas/remessa 34` (ordenada por nome) -> (chave interna, nome desejado do molde).
 * A chave interna é o nome pelo qual o pipeline do mini_cdz acha as definições (mini_cdz_defs.SRC/SPEC). Nas 7 artes que são o MESMO ARQUIVO (MD5) de artes que já têm mini,
   a chave é o nome do molde grande de lá e as definições (eixo dos olhos, íris, tamanho, cores trocadas) são REAPROVEITADAS; nas outras 5 elas são medidas aqui.
 * O nome desejado passa por uniq() em r34_exfinal.py (contra tools/backups/pre-r34.js e a lista de excluídos)."""

SERIES = 'Cavaleiros do Zodíaco'

ART = {
    0: ('Cavaleiro de Ouro loiro (chibi, elmo de crista)', 'Cavaleiro de Ouro loiro (chibi, elmo de crista, versão 2)'),            # r29 idx 14 (ele excluiu o de 50 contas)
    1: ('Hyoga de Cisne (chibi, elmo azul)', 'Hyoga de Cisne (chibi, elmo azul)'),                                                  # NOVA: mesma pose do 29:53 com as cores vivas
    2: ('Cavaleiro de Ouro de cabelo loiro espetado (chibi)', 'Cavaleiro de Ouro de cabelo loiro espetado (chibi)'),                  # = r29 idx 39; mantém o nome de lá (as versões se agrupam no app). Parece o Hyoga com a armadura divina de Cisne
    3: ('Myu de Papillon (chibi)', 'Myu de Papillon (chibi, versão 2)'),                                                            # = r29 idx 51
    4: ('Shun de Andrômeda (chibi, elmo dourado)', 'Shun de Andrômeda (chibi, elmo dourado)'),                                      # NOVA: mesmo desenho do 34:10 com elmo e ombreiras de ouro
    5: ('Espectro de elmo vermelho e dragão alado (chibi)', 'Espectro de elmo vermelho e dragão alado (chibi)'),                    # NOVA
    6: ('Ikki de Fênix (chibi, versão 2)', 'Ikki de Fênix (chibi, versão 3)'),                                                      # = r14 idx 29 = r29 idx 60
    7: ('Ikki de Fênix (chibi, elmo)', 'Ikki de Fênix (chibi, elmo, versão 2)'),                                                    # = r29 idx 63
    8: ('Shiryu de Dragão (chibi, elmo de dragão)', 'Shiryu de Dragão (chibi, elmo de dragão)'),                                    # = r14 idx 33 = r29 idx 72 (ele excluiu o de 50 contas)
    9: ('Cavaleiro de Ouro de cabelo preto comprido (chibi)', 'Cavaleiro de Ouro de cabelo preto comprido (chibi, versão 2)'),      # = r29 idx 85
    10: ('Shun de Andrômeda (chibi)', 'Shun de Andrômeda (chibi)'),                                                                 # = r14 idx 45 = r29 idx 101 (nome de lá: o app agrupa as versões)
    11: ('Seiya de Sagitário (chibi, versão 2)', 'Seiya de Sagitário (chibi, versão 3)'),                                           # = r14 idx 47 = r29 idx 105
}

# de onde sai a arte das chaves NOVAS (as outras já estão em mini_cdz_defs.SRC): (remessa, índice)
SRC = {
    'Cavaleiro de Ouro loiro (chibi, elmo de crista)': ('34', 0),
    'Hyoga de Cisne (chibi, elmo azul)': ('34', 1),
    'Shun de Andrômeda (chibi, elmo dourado)': ('34', 4),
    'Espectro de elmo vermelho e dragão alado (chibi)': ('34', 5),
    'Shiryu de Dragão (chibi, elmo de dragão)': ('34', 8),
}
BOX = {}
MASKKW = {}

# medidas e decisões das 5 artes novas (preenchidas ao longo do trabalho, olhando as folhas de r34_exfinal.py):
K_LOIRO = 'Cavaleiro de Ouro loiro (chibi, elmo de crista)'
K_HYOGA = 'Hyoga de Cisne (chibi, elmo azul)'
K_SHUN = 'Shun de Andrômeda (chibi, elmo dourado)'
K_ESP = 'Espectro de elmo vermelho e dragão alado (chibi)'
K_SHIRYU = 'Shiryu de Dragão (chibi, elmo de dragão)'

EYEROWS = {           # faixa dos olhos na arte (linhas da grade com folga, lidas em `heads`/`faces`) -> eyefit mede o eixo
    K_LOIRO: (14.8, 17.4), K_HYOGA: (14.2, 16.9), K_SHUN: (14.0, 16.5), K_ESP: (14.3, 17.3), K_SHIRYU: (17.4, 18.8),
}
SPEC = {              # nome -> dict(ax, mode, n, eye=dict(style, y, iris), skin_rgb, skin_code, colmap, ops)
    # eixo e modo lidos na régua de meia em meia conta (cantos de dentro e de fora de cada olho: 1,1 a 5,0 contas do eixo = 'edge', olho de 4 de largura)
    K_LOIRO: dict(n=29, ax=242.0, mode='edge', eye=dict(style='I', y=310.0, iris='B7')),          # íris verde-azulada da arte (65,110,109 com o escuro da pupila; ~60,150,150 na parte clara): B7 é a turquesa de matiz mais perto
    K_HYOGA: dict(n=28, ax=302.0, mode='edge', skin_rgb=(254, 219, 135), eye=dict(style='I', y=341.0, iris='C7'),
                  ops=[('map', 0, 99, 0, 99, {'H4': 'H7'})]),          # 1 conta cinza solta na bota (cor rara: ruído) vira o contorno
    # o MESMO rosto do 34:10 (mesma largura de caixa, 732): eixo e olho do mini dele (mini_cdz_defs: 387.5, 'center', y 459.0, íris H5); a caixa daqui começa 2 px mais à esquerda (ponta do elmo)
    # a calça rosa-clara (250,225,236) caía no branco (croma < 7 só vira cinza/branco): E2, como na calça do Shun de elmo prateado; F2 e D5 de 1 conta são ruído das correntes e da bota
    K_SHUN: dict(n=28, ax=385.5, mode='center', eye=dict(style='I', y=460.0, iris='H5'), colmap=[((250, 225, 236), 10, 'E2')], ops=[('map', 0, 99, 0, 99, {'F2': 'G5', 'D5': 'A4'})]),
    # Espectro de elmo vermelho: o "rosto" é uma máscara azul-marinho com duas LENTES vermelhas (os olhos). Desenhado simétrico em torno do eixo (a2 = 29: coluna c <-> 29 - c): moldura preta
    # (a viseira), lente de 3x2 com o brilho rosa no canto de fora, ponte preta de 2 contas entre as lentes e o rosto cinza-azulado de 4 de largura embaixo (a arte: 122,128,168 -> H4)
    # sem as linhas finas de dentro (t1=0: a gravação do elmo e as nervuras das asas viravam risco/ruído) e o manto azul-marinho (63,62,87) em H5 (o preto fica só no contorno: o kit só tem H5
    # entre o preto e o cinza, e H6 é igual ao preto)
    K_ESP: dict(n=29, ax=334.0, mode='edge', skin=False, t1=0, colmap=[((63, 62, 87), 22, 'H5'), ((103, 106, 140), 22, 'H5')], ops=[
        ('fn', 'redfam'),
        ('block', 14, 10, ['KKKKKKKKKK', 'KPRRKKRRPK', 'KRRRKKRRRK', ' KKffffKK ', '  KffffK  '], {'K': 'H7', 'P': 'E8', 'R': 'F5', 'f': 'H4'}),
        ('map', 0, 99, 0, 99, {'M12': 'H7'}),          # 1 conta rosa-acinzentada na ponta da asa: ruído
    ]),
    # olhos FECHADOS (a arte tem os cílios em linha curva, de 1,15 a 4,0 contas do eixo = 3 contas de largura): 'Y' = KKK
    K_SHIRYU: dict(n=29, ax=348.0, mode='edge', skin_rgb=(252, 216, 140), eye=dict(style='Y', y=525.0, iris='H7'), ops=[
        # as duas lentes vermelhas do elmo de dragão (3 contas cada, na linha 10; a arte é simétrica e a votação deixava a direita com 1 conta: a2 = 25, coluna c <-> 25 - c)
        ('set', {(10, 8): 'F5', (10, 9): 'F5', (10, 10): 'F5', (10, 15): 'F5', (10, 16): 'F5', (10, 17): 'F5'}),
        # a testa acima dos cílios (a arte tem pele alaranjada entre a borda preta do elmo e o cílio; a votação punha preto e o olho se perdia na faixa preta)
        ('set', {(17, 9): 'E11', (17, 10): 'E11', (17, 11): 'E11', (17, 14): 'E11', (17, 15): 'E11', (17, 16): 'E11'}),
        # a mecha preta do meio (2 contas, simétrica) termina na linha 17: na 18 os dois cílios ficavam ligados por ela numa barra preta de 8 e o olho fechado sumia
        ('set', {(18, 12): 'E11', (18, 13): 'E11'}),
    ]),
}
