"""Projetos 3D da `remessa 3D 4` (2026-11-14): 10 CAIXAS ABERTAS de encaixe da MEI DIY com personagens da Sanrio, lidas dos gráficos Mard(1752) por tools/r3d4_read.py.
Cada caixa tem 5 peças planas (frente 26x15, trás 26x15, laterais 20x15 e fundo 26x20) com dentes que se intercalam e fica SEM TAMPA: as 5 peças cobrem a casca aberta de 1752 contas
exatamente uma vez (conferido pelo make_3d.check_box com 'open_top'; os 10 gráficos têm a mesma rede e a legenda de cada um soma 1752). Em oito gráficos a leitura fechou de primeira; nos outros
dois (Hello Kitty rosa pálido e branca) 28 e 4 contas foram acertadas pela própria cobertura exata (r3d4_read.repair_cover: entre dois painéis que disputam uma posição fica a célula com o código escrito).
Dados dos painéis: tools/data/r3d4_raw.json. Coordenadas: x para a direita, y para baixo, z para a frente; frente em z=19, trás em z=0, laterais em x=0 e x=25, fundo em y=14."""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__))
RAW = json.load(open(os.path.join(HERE, 'data', 'r3d4_raw.json'), encoding='utf-8'))

W, H, D = 26, 15, 20

# (índice da foto, id, nome, "quem é" e o que a caixa tem)
CAIXAS = [
    (2, 'caixa-keroppi', 'Caixa Keroppi (aberta, 5 peças)', 'o Keroppi (o sapinho verde de olhões e bochechas rosa na frente); a trás tem a espiral e as laterais, flores sobre fundo creme; o fundo é verde com bolinhas',
     'verde, marrom e creme'),
    (0, 'caixa-cinnamoroll', 'Caixa Cinnamoroll (aberta, 5 peças)', 'o Cinnamoroll (o cachorrinho branco de bochechas rosa na frente; as orelhas azuis aparecem nas laterais); a trás tem uma espiral azul e o fundo um cupcake sobre bolinhas',
     'azul-claro e branco'),
    (3, 'caixa-pochacco', 'Caixa Pochacco (aberta, 5 peças)', 'o Pochacco (o cachorrinho branco de olhos de ponto na frente; as orelhas pretas aparecem nas laterais); o fundo tem a patinha',
     'preto e branco'),
    (4, 'caixa-hangyodon', 'Caixa Hangyodon (aberta, 5 peças)', 'o Hangyodon (o homem-peixe azul de olhos esbugalhados e lábios rosa na frente; as barbatanas nas laterais); o fundo tem bolhas',
     'azul e azul-claro'),
    (6, 'caixa-kuromi', 'Caixa Kuromi (aberta, 5 peças)', 'a Kuromi (o capuz preto com a caveirinha rosa na frente; as laterais têm o rosto lilás); a trás tem estrelinhas e o fundo um cupcake',
     'cinza, preto, lilás e rosa'),
    (7, 'caixa-pompompurin', 'Caixa Pompompurin (aberta, 5 peças)', 'o Pompompurin (o cachorrinho amarelo de boina marrom na frente); as laterais têm as orelhas e o fundo um pintinho sobre marrom',
     'amarelo e marrom'),
    (1, 'caixa-hello-kitty-rosa', 'Caixa Hello Kitty (rosa, laço azul, 5 peças)', 'a Hello Kitty (o rostinho branco de laço azul sobre fundo rosa na frente); a trás tem uma espiral e o fundo um xadrez rosa com morango',
     'rosa e branco'),
    (5, 'caixa-hello-kitty-rosa-palido', 'Caixa Hello Kitty (rosa pálido, laços, 5 peças)', 'a Hello Kitty (o rostinho branco com um laço rosa e outro azul, em rosa bem claro); a trás tem uma espiral e o fundo um xadrez com morango',
     'rosa pálido e branco'),
    (8, 'caixa-hello-kitty-branca', 'Caixa Hello Kitty (branca, laço vermelho, 5 peças)', 'a Hello Kitty (o rostinho branco com bigodes e o laço vermelho na frente); as laterais têm um lacinho e o fundo um laço rosa grande',
     'branco e rosa'),
    (9, 'caixa-flores-amarelo', 'Caixa de flores (amarelo-claro, rostinho de olhos azuis, 5 peças)', 'um rostinho de olhos azuis e laço laranja sobre fundo amarelo-claro, com flores nas laterais e no fundo (o personagem não deu para identificar)',
     'amarelo-claro e azul'),
]


def caixa(idx, cid, nome, quem, cores):
    pan = RAW[str(idx)]
    pieces = [
        {'name': 'Frente', 'qty': 1, 'rows': pan['frente'], 'note': 'a parede com o rostinho (26×15)'},
        {'name': 'Trás', 'qty': 1, 'rows': pan['trás'], 'note': 'a parede de trás (26×15)'},
        {'name': 'Lateral esquerda', 'qty': 1, 'rows': pan['esquerda'], 'note': 'o lado direito dela encosta na frente (20×15)'},
        {'name': 'Lateral direita', 'qty': 1, 'rows': pan['direita'], 'note': 'o lado esquerdo dela encosta na frente (20×15)'},
        {'name': 'Fundo (base)', 'qty': 1, 'rows': pan['fundo'], 'note': 'a fileira de cima dela fica do lado da frente (26×20)'},
    ]
    parts = [{'piece': 0, 'face': 'front', 'at': [0, 0, D - 1]}, {'piece': 1, 'face': 'back', 'at': [W - 1, 0, 0]}, {'piece': 2, 'face': 'left', 'at': [0, 0, 0]},
             {'piece': 3, 'face': 'right', 'at': [W - 1, 0, D - 1]}, {'piece': 4, 'face': 'bottom', 'at': [0, H - 1, D - 1]}]
    return {
        'id': cid, 'name': nome, 'level': 'Médio', 'view': [-30, -32], 'solid': True, 'box': {'dims': [W, H, D], 'skip': [], 'open_top': True},
        'desc': f'Caixa aberta (sem tampa) de 26×15×20 contas, em {cores}, com {quem}. É feita de 5 peças planas com dentes que se intercalam: onde uma parede tem dente a vizinha tem vão (conferido: as 5 peças '
                f'cobrem as 1752 contas da casca aberta sem sobrar nem faltar). Lida de um gráfico Mard da MEI DIY com a legenda de contagens (a soma das cores bate com a impressa).',
        'pieces': pieces, 'parts': parts,
        'steps': ['Monte as 5 peças (cada uma é feita 1 vez) e passe o ferro em cada uma, dos dois lados, com papel de forno; deixe esfriar sob um peso.',
                  'Os dentes alternam de propósito: onde uma parede tem dente, a vizinha tem vão. Comece pelo fundo e erga as quatro paredes: a frente é a que tem o rostinho e as laterais encostam nela.',
                  'A caixa fica aberta em cima, sem tampa. Se alguma aresta ficar frouxa, uma gota de cola.'],
    }


R3D4 = [caixa(*c) for c in CAIXAS]
