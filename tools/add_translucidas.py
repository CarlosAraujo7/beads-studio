"""Acrescenta ao tools/data/palette.json as 24 cores TRANSLÚCIDAS da bandeja nova (pedido do dono em 2026-11-17: "comprei duas bandejas de cores, uma é nova… inclua no sistema essas cores novas e
coloque como opção de troca para as cores atuais e, nas remessas futuras, leve elas em conta quando necessário"). CLAUDE.md §7.73.
As cores vêm de tools/measure_translucidas.py (foto SEM os adesivos e com a tampa aberta, mesmo método das fotos das contas sem tampa de 2026-11-02, §7.38): o `hex_foto` é a medida crua e o `hex` é a medida com a
mesma VIVACIDADE das outras (palette.json -> vivacidade, palette_tone.tone_knee).
Regras (as mesmas do resto da paleta):
  * as 120 primeiras cores NÃO mudam nem de lugar (o índice 1..N é o que os desenhos salvos guardam): as 24 novas entram no FIM, índices 121..144, na ordem da bandeja (linha a linha);
  * cada cor nova tem uma LETRA de 1 caractere que ainda não existe (à-ö e ø do Latin-1: as 96 letras da lista SYMBOLS do make_palette.py já estão todas em uso); o código é o que está impresso no adesivo da bandeja
    (D4, D10, B9 e C12 são os 4 códigos que o kit de 120 NÃO tem; R*, Y*, Q* e P10 são da série nova);
  * `serie: "translucida"` marca a bandeja nova (o app mostra "translúcida" e o pipeline só escolhe estas cores quando elas são claramente mais parecidas que as 120: r5.near120).
uso:  python tools/add_translucidas.py            mostra a tabela (nada é gravado)
      python tools/add_translucidas.py --apply    grava o palette.json (cópia antes: tools/backups/palette-pre-translucidas.json, que nunca é sobrescrita) e depois rode python tools/sync_palette_to_app.py"""
import os, sys, json, shutil, colorsys
import numpy as np, cv2
SP = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, SP)
import palette_tone as PT
import make_palette as MP

PJ = os.path.join(SP, 'data', 'palette.json')
LETTERS = 'àáâãäåæçèéêëìíîïðñòóôõöø'          # 24 letras livres (nenhuma delas está na lista SYMBOLS do make_palette.py)
# nomes em português (o código é o que vale): o nome automático (name_of) serve de ponto de partida e é trocado aqui quando fica genérico ou confuso
NOMES = {'D10': 'Índigo escuro', 'R9': 'Roxo ametista', 'Y5': 'Ameixa', 'P10': 'Lavanda acinzentada', 'R13': 'Grafite', 'R2': 'Framboesa', 'Y1': 'Rosa chiclete', 'R11': 'Orquídea',
         'Q5': 'Azul-ardósia', 'R1': 'Vermelho tijolo', 'R3': 'Laranja tangerina', 'Y2': 'Damasco', 'B9': 'Verde-floresta', 'R10': 'Amarelo-limão', 'R4': 'Verde-lima', 'Y3': 'Verde-sálvia',
         'C12': 'Azul-noite', 'R6': 'Ciano vivo', 'R5': 'Verde-esmeralda', 'Q2': 'Verde-maçã', 'D4': 'Azul royal', 'R7': 'Azul-céu', 'R8': 'Azul-celeste', 'Y4': 'Azul-bebê'}


def h2(h): return np.array([int(h.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)], float)
def hx(t): return '#%02X%02X%02X' % tuple(int(round(min(255, max(0, v)))) for v in t)


def lab(rgb):
    return cv2.cvtColor(np.uint8([[np.clip(rgb, 0, 255)]]), cv2.COLOR_RGB2LAB)[0, 0].astype(float) * np.array([100 / 255.0, 1, 1]) - np.array([0, 128, 128])


def de2000(l1, L2):
    import r5
    return r5._de2000(l1, L2)


def name2(hexc):
    """rótulo em português a partir do hex (o mesmo do build_bead_palette2.name2: ciano separado do verde-água, amarelo vivo = "Amarelo", rosa choque e coral à parte)"""
    r, g, b = [v / 255 for v in h2(hexc)]
    h, s, v = colorsys.rgb_to_hsv(r, g, b); h *= 360
    L, a_, b_ = lab(h2(hexc)); C = (a_ ** 2 + b_ ** 2) ** .5
    if 182 <= h < 206 and s >= 0.25 and L >= 50 and not (h >= 203 and L >= 78): return 'Ciano claro' if L >= 78 else 'Ciano'
    if 325 <= h < 352 and s >= 0.45 and 45 <= L < 75: return 'Rosa choque'
    if (h >= 350 or h < 20) and s >= 0.45 and 55 <= L < 72: return 'Coral'
    if 158 <= h < 182 and s >= 0.45 and L >= 50 and L < 85: return 'Turquesa'
    if 44 <= h < 70 and s >= 0.7 and L >= 70: return 'Amarelo'
    if L < 28 and C > 40 and 235 <= h < 300: return 'Azul-marinho'
    return MP.name_of(hexc)


def main():
    apply = '--apply' in sys.argv
    meas = json.load(open(os.path.join(SP, 'data', 'beads_translucidas.json'), encoding='utf-8'))
    d = json.load(open(PJ, encoding='utf-8')); cols = d['colors']; viv = d.get('vivacidade', 0.7)
    have = {c['code'] for c in cols}; letters = {c['letter'] for c in cols}
    codes = meas['ordem']
    assert len(codes) == 24 and len(LETTERS) == 24 and len(set(LETTERS)) == 24 and not (set(LETTERS) & letters), 'letras em conflito'
    if have & set(codes):
        if apply: raise SystemExit('RECUSADO: o palette.json já tem códigos da bandeja nova (%s)' % sorted(have & set(codes)))
        print('(aviso) o palette.json já tem estes códigos:', sorted(have & set(codes)))
    base = [c for c in cols if not c.get('serie')]
    base_lab = np.array([lab(h2(c['hex'])) for c in base])
    seen = {c['name'] for c in base}
    new = []
    print('%-4s %-3s %-9s %-9s  %-26s %-5s mais parecida das %d: (ΔE2000)' % ('cód', 'let', 'hex_foto', 'hex', 'nome', 'L', len(base)))
    for code, ch in zip(codes, LETTERS):
        raw = np.array(meas['rgb']['sem'][code], float)
        hex_foto = hx(raw); hexv = hx(PT.tone_knee(raw, viv))
        nm = NOMES.get(code) or name2(hexv)
        if nm in seen: nm = '%s (%s)' % (nm, code)
        seen.add(nm)
        de = np.ravel(de2000(lab(h2(hexv)), base_lab)); j = int(np.argmin(de))
        print('%-4s %-3s %-9s %-9s  %-26s %5.1f %s %s (%.1f)' % (code, ch, hex_foto, hexv, nm, lab(h2(hexv))[0], base[j]['code'], base[j]['hex'], de[j]))
        new.append(dict(code=code, name=nm, hex=hexv, letter=ch, est=True, hex_foto=hex_foto, serie='translucida'))
    if apply:
        bk = os.path.join(SP, 'backups', 'palette-pre-translucidas.json')
        if os.path.exists(bk): raise SystemExit('RECUSADO: %s já existe (não sobrescrevo cópias antigas)' % bk)
        shutil.copy(PJ, bk)
        d['colors'] = cols + new
        d['fonte'] = d.get('fonte', '') + ' + 24 translúcidas da bandeja nova (2026-11-17, tools/measure_translucidas.py; §7.73)'
        json.dump(d, open(PJ, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        print('palette.json gravado: %d cores (cópia antes: %s); rode python tools/sync_palette_to_app.py' % (len(d['colors']), bk))


if __name__ == '__main__':
    main()
