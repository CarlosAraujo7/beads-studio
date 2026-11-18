"""Paleta de cores do projeto (lida de data/palette.json; gerada por make_palette.py).

São 144 cores: as 120 do kit Pindou (índices 1..120; as 24 primeiras são as do kit antigo, na ordem da tabela impressa) + as 24 TRANSLÚCIDAS da bandeja nova (índices 121..144, `serie: "translucida"`,
acrescentadas em 2026-11-17 por add_translucidas.py; CLAUDE.md §7.73).

    import palette as P
    P.ALL        lista das 144 cores [{code, name, hex, letter, est[, serie]}] (as letras de TODAS estão no HEX_BY_LETTER, no LETTER e no LEGEND)
    P.KIT120     as 120 do kit (sem as translúcidas)
    P.EXTRA      as 24 translúcidas
    P.BASE24     as 24 primeiras
    P.MODE       '24' (padrão; o pipeline antigo, reprodutível) ou '120' — escolhido pela variável de ambiente BEADPAL
    P.PAL        [(código, '#HEX')] das cores do modo ativo (é o que img2tpl.PAL exporta): as 24 no modo 24, as 120 do kit no modo 120 (as translúcidas NÃO entram aqui: quem as escolhe é r5.near120)
    P.USE_EXTRA  True = as conversões BEADPAL=120 (r5.near120) consideram as translúcidas quando elas são CLARAMENTE mais parecidas que as 120; BEADNEW=0 desliga (reproduz as conversões de antes de 2026-11-17)
    P.EXTRA_MARGIN  quanto (ΔE2000) uma translúcida tem que ser mais parecida que a melhor das 120 para ser escolhida (padrão 4,0; BEADNEW_MARGEM=n muda)
    P.LETTER     código -> letra (das 144, para qualquer modo)
    P.HEX_BY_LETTER   letra -> 'RRGGBB' (das 144: dá para desenhar moldes de qualquer das duas paletas)
    P.LEGEND     letra -> código (o TPL_LEGEND do templates.js)

Cada linha de molde tem 1 caractere por conta: '.' = vazio, o resto é a `letter` da cor.
"""
import os, json

SP = os.path.dirname(os.path.abspath(__file__))
ALL = json.load(open(os.path.join(SP, 'data', 'palette.json'), encoding='utf-8'))['colors']
KIT120 = [c for c in ALL if not c.get('serie')]
EXTRA = [c for c in ALL if c.get('serie')]
BASE24 = ALL[:24]
MODE = os.environ.get('BEADPAL', '24')
if MODE not in ('24', '120'): raise SystemExit('BEADPAL deve ser 24 ou 120')
ACTIVE = KIT120 if MODE == '120' else BASE24
PAL = [(c['code'], c['hex']) for c in ACTIVE]
LETTER = {c['code']: c['letter'] for c in ALL}
HEX_BY_LETTER = {c['letter']: c['hex'].lstrip('#').upper() for c in ALL}
LEGEND = {c['letter']: c['code'] for c in ALL}
LETTERS24 = ''.join(c['letter'] for c in BASE24)
USE_EXTRA = os.environ.get('BEADNEW', '1') != '0'
EXTRA_MARGIN = float(os.environ.get('BEADNEW_MARGEM', '4.0'))


def sfx():
    """sufixo dos arquivos de saída: '' no modo 24 (o pipeline antigo), '_120' no modo 120 (não sobrescreve os finalN.json antigos)"""
    return '_120' if MODE == '120' else ''
