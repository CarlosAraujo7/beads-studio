"""Remessa 32 (6 imagens, 2026-11-07). Rode com a paleta de 120 cores:  BEADPAL=120 python tools/r32_exfinal.py [filtro...] [--H 520]
   -> data/final34_120.json (nomes únicos contra tools/backups/pre-r32.js, o catálogo de ANTES da remessa). Tudo em 1 placa.
As 6 são pixel art em papel quadriculado: molde 100% FIEL à imagem (regra do topo do CLAUDE.md: segue o desenho, olhos e boca como estão; nada de retoque de rosto).
A grade sai sozinha pelo exact6 (grid2.detect); só sai a marca d'água (coraçãozinho/logo "Artsy", peça separada) ficando a maior peça (lg).
Reaproveita os auxiliares do r28_exfinal.py (que importa o r26): a lista de arquivos é trocada aqui."""
import os, sys, json, glob
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('BEADPAL', '120')
import r28_exfinal as X
from r28_exfinal import r5, R, G, F, OUT, lg, sfx
import tplfile
F[:] = sorted(glob.glob(os.path.join(os.path.dirname(HERE), 'remessas', 'remessa 32', '*.*')))          # F é a mesma lista de r6.FILES e R.F

W = 'Winx'
from palette import ALL as _ALL
_L = {p['code']: p['letter'] for p in _ALL}
# limite do kit: o cabelo cáqui-oliva da Darcy (135,116,53) caía no verde-oliva B11 (ele já reprovou B11 em cabelo): vira o cáqui M9, e a sombra (53,44,11) o marrom G8 em vez de preto;
# a roupa verde-petróleo da Icy (45,107,120) caía no cinza H5 (o kit não tem petróleo escuro): vira o ciano C11, a sombra (30,72,88) fica H6
DARCY = [((135, 116, 53), 12, _L['M9']), ((53, 44, 11), 12, _L['G8'])]
ICY = [((45, 107, 120), 12, _L['C11'])]
CFG = [
 ('Flora (Winx, pixel)', W, 0, G(0, post=lg), 'graf'),
 ('Musa (Winx, pixel)', W, 1, G(1, post=lg), 'graf'),
 ('Aisha (Winx, pixel)', W, 2, G(2, post=lg), 'graf'),
 ('Stormy (Winx, Trix, pixel)', W, 3, G(3, post=lg), 'graf'),
 ('Darcy (Winx, Trix, pixel)', W, 4, G(4, post=lg, colmap=DARCY), 'graf'),
 ('Icy (Winx, Trix, pixel)', W, 5, G(5, post=lg, colmap=ICY), 'graf'),
]


def uniq(data):
    """nome que já existe no catálogo de ANTES da remessa (ou que ele excluiu) ganha ", versão N" """
    d = tplfile.parse(os.path.join(HERE, 'backups', 'pre-r32.js'))
    taken = {t['name'] for t in d['items']} | set(d.get('removed') or [])
    out = []
    for n, g, rows, *rest in data:
        nn = n; k = 2
        while nn in taken: nn = n[:-1] + f', versão {k})' if n.endswith(')') else f'{n} (versão {k})'; k += 1
        taken.add(nn); out.append([nn, g, rows] + list(rest))
    return out


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    HH = 300
    if '--H' in sys.argv: HH = int(sys.argv[sys.argv.index('--H') + 1]); args = [a for a in args if a != str(HH)]
    one, sheet = [], []
    for n, g, idx, fn, grp in CFG:
        if args and not any(a.lower() in n.lower() for a in args): continue
        r5.SKIN_ON = False
        r = fn(); one.append((n, g, r)); sheet.append((f'{idx}: {n} {len(r[0])}x{len(r)}', R.source_img(idx), r))
    for f in os.listdir(OUT):
        if f.startswith('r32_') and f.endswith('.png'): os.remove(os.path.join(OUT, f))
    per = 6 if HH <= 340 else 3
    for k in range(0, len(sheet), per):
        R.pairsheet(sheet[k:k + per], os.path.join(OUT, f'r32_{k // per}.png'), H=HH)
    if not args:
        pth = os.path.join(HERE, 'data', 'final34' + sfx() + '.json')
        json.dump(uniq([list(x) for x in one]), open(pth, 'w', encoding='utf-8'), ensure_ascii=False)
        print('gravado', pth)
    print(len(one), 'moldes')
