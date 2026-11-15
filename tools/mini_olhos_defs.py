"""Definições (por molde) do tools/mini_olhos.py: olhos naturais nos minis dos Cavaleiros do Zodíaco (2026-11-11).
O olho natural é o das Winx pequenas que ele gosta (3 contas de largura, contorno preto, brilho branco no meio, branco + íris embaixo), com a cor da íris da arte:
        olho esquerdo                olho direito
         .  K  K                      K  K  .
         K  B  K                      K  B  K        K = H7 (pálpebra e contorno), B = brilho (H2)
         .  W  I                      I  W  .        W = branco (H2), I = íris (cor da arte)
Cada molde diz onde ficam os dois olhos (linha da pálpebra e coluna esquerda de cada olho), a íris e a limpeza dos olhos velhos (contas do olho gigante viram pele ou o fundo)."""
import mini_olhos as M

K, W = 'H7', 'H2'


def winx(r, cl, cr, iris, hl=W, w=W, k=K):
    """as 7 contas coloridas de cada olho 3x3 (os cantos de cima e de baixo ficam como o molde tem)"""
    s = {}
    s.update({(r, cl + 1): k, (r, cl + 2): k, (r + 1, cl): k, (r + 1, cl + 1): hl, (r + 1, cl + 2): k, (r + 2, cl + 1): w, (r + 2, cl + 2): iris})
    s.update({(r, cr): k, (r, cr + 1): k, (r + 1, cr): k, (r + 1, cr + 1): hl, (r + 1, cr + 2): k, (r + 2, cr): iris, (r + 2, cr + 1): w})
    return s


def mk(name, win, clean, r, cl, cr, iris, **kw):
    """clean = {(linha, coluna): código} aplicado ANTES dos olhos (limpa o olho velho)"""
    ops = [('set', clean), ('set', winx(r, cl, cr, iris, **kw))]
    M.REV[name] = dict(win=win, ops=ops)


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
# 2. Shun de Andrômeda (chibi): olhos de 4 de largura (branco, cinza, preto, cinza e uma fileira de branco embaixo) -> 3x3 com íris verde-escura B15
mk('Shun de Andrômeda (chibi) (mini)', (12, 17, 4, 18),
   {(15, 6): 'H7', (16, 7): 'E11', (15, 13): 'E1', (16, 13): 'E11'},
   14, 7, 14, 'B15')

# 3. Shiryu de Dragão (chibi): olhos de fenda branca de 4 de largura -> 3x3 com íris cinza H5
mk('Shiryu de Dragão (chibi) (mini)', (12, 17, 5, 19),
   {(14, 7): 'H7', (15, 7): 'E14', (15, 17): 'E14', (14, 17): 'H7', (15, 11): 'E14', (15, 13): 'E14', (16, 7): 'E14', (16, 17): 'E14'},
   14, 8, 14, 'H5')

# 4. Ikki de Fênix (chibi, versão 2): blocos pretos de 5 de largura -> 3x3 com íris cinza H5
mk('Ikki de Fênix (chibi, versão 2) (mini)', (13, 17, 5, 18),
   {(15, 10): 'E11', (16, 10): 'E11', (16, 7): 'E11', (16, 13): 'E11', (16, 16): 'E11'},
   14, 7, 14, 'H5')

# 6. Seiya de Pégaso (chibi, capacete): os olhos estavam como pontos amarelos no meio da franja preta (linha 13) -> olhos 3x3 na beira da pele (linhas 15 a 17), íris F11
mk('Seiya de Pégaso (chibi, capacete) (mini)', (12, 18, 5, 17),
   {(13, 7): 'H7', (14, 7): 'H7', (13, 9): 'H7', (13, 13): 'H7', (13, 15): 'H7', (14, 15): 'H7', (17, 8): 'E14', (17, 9): 'E11', (17, 13): 'E11', (17, 14): 'E14'},
   15, 7, 13, 'F11')

# 8. Ikki de Fênix (chibi, elmo): blocos pretos de 4 a 5 de largura -> 3x3 com íris cinza H5
mk('Ikki de Fênix (chibi, elmo) (mini)', (13, 18, 5, 17),
   {(15, 6): 'H7', (16, 6): 'H2', (16, 7): 'H7', (16, 10): 'E11', (16, 11): 'E11', (16, 12): 'E11', (15, 10): 'H7', (15, 12): 'H7', (16, 16): 'H2', (16, 15): 'H7'},
   14, 7, 13, 'H5')

# 9. Seiya de Sagitário (chibi, versão 2): blocos pretos de 5 de largura -> 3x3 com íris F11
mk('Seiya de Sagitário (chibi, versão 2) (mini)', (13, 18, 5, 17),
   {(15, 6): 'H7', (15, 7): 'H7', (15, 8): 'H7', (15, 10): 'E11', (15, 11): 'E11', (16, 8): 'E11', (16, 13): 'E11', (16, 14): 'E11', (16, 15): 'E11', (15, 16): 'H7'},
   14, 7, 12, 'F11')

# 10. Cavaleiro de Ouro de cabelo preto comprido: blocos pretos de 5 de largura -> 3x3 com íris cinza H5
mk('Cavaleiro de Ouro de cabelo preto comprido (chibi) (mini)', (13, 18, 5, 17),
   {(14, 6): 'H7', (15, 6): 'H7', (15, 10): 'H7', (15, 11): 'E11', (16, 8): 'E11', (16, 12): 'E11', (16, 13): 'E11', (16, 14): 'E11', (14, 16): 'H7', (15, 15): 'H7', (15, 16): 'H7'},
   14, 7, 12, 'H5')

# Ficam como estão (olhos já pequenos e naturais, ou a peça grande não é olho): 1 Seiya de Pégaso (elmo, versão anterior), 5 Hyoga de Cisne (versão anterior: o azul grande é o diadema; um teste de olhos novos
# deixou o rosto mais pesado e foi descartado), 7 Shun (capacete rosa), 11 Cavaleiro de Ouro loiro espetado (um teste com pálpebra preta no cabelo amarelo ficou mais pesado e foi descartado) e 12 Cavaleiro de Ouro
# loiro de joia verde (o bloco branco é a atadura sobre o olho, como na arte).
