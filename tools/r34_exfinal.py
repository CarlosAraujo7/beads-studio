"""Remessa 34 (12 chibis de Cavaleiros do Zodíaco), no MESMO padrão dos minis dos Cavaleiros (tools/mini_cdz.py, CLAUDE.md §7.66): até 30x30, direto da arte, olhos horizontais e
espelhados no eixo medido na arte, pele lisa, contorno preto, cores quase iguais unidas. Reaproveita o pipeline do mini_cdz (render, eyes, smooth...) SEM alterá-lo: este arquivo
só registra as artes novas nas tabelas dele (tools/r34_defs.py) e acrescenta a regra da linha preta embaixo dos pés.

  python tools/r34_exfinal.py geom                       recortes e máscaras das 12 artes (tools/out/cdz_geom + folha r34_geom.png)
  python tools/r34_exfinal.py heads [trecho ...]         arte na grade, só a cabeça (para ler as linhas dos olhos)      -> tools/out/r34_heads_N.png
  python tools/r34_exfinal.py eyefit [trecho ...]        eixo dos olhos medido na arte (precisa de EYEROWS)              -> tools/out/cdz_eyefit.png
  python tools/r34_exfinal.py iris [trecho ...]          cor da íris na arte e as contas mais parecidas
  python tools/r34_exfinal.py fit [trecho ...]           o maior n que cabe em 30x30
  python tools/r34_exfinal.py headcmp [trecho ...] [--px=16] [--rows=8,24] [--codes] [--tag=34]   cabeça em ARTE | automático | final
  python tools/r34_exfinal.py face "trecho" [r0 r1 c0 c1] [px]   folha de leitura (arte na grade | molde com códigos)
  python tools/r34_exfinal.py dump "trecho" [r0 r1 [c0 c1]]      a grade com folga em códigos (para escrever retoques)
  python tools/r34_exfinal.py check [trecho ...]         tamanho, cores, contas, cores raras e pares quase iguais
  python tools/r34_exfinal.py repro                      as 7 artes que já têm mini: o render daqui (sem a linha dos pés) tem que ser IGUAL ao mini gravado (cópia de antes da gravação dele)
  python tools/r34_exfinal.py all [--per=6]              folhas arte | molde no tamanho do app (tools/out/r34_moldes_N.png)
  python tools/r34_exfinal.py build                      grava data/final36_120.json (nome único, série, linhas) para o add_templates.py
Nada aqui toca o templates.js (quem acrescenta é o add_templates.py, depois que ele confirmar que terminou de gravar: LEI DO CATÁLOGO)."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('BEADPAL', '120')
import numpy as np
from PIL import Image, ImageDraw
import mini_cdz as M
import mini_cdz_defs as DF
import r34_defs as D
import tplfile, loose

ROOT = os.path.dirname(HERE)
OUTJ = os.path.join(HERE, 'data', 'final36_120.json')
OUT = M.OUT
PRE = os.path.join(HERE, 'backups', 'pre-r34.js')          # o catálogo de ANTES da remessa (nomes únicos contra ele; contra o templates.js atual todos viram "versão 2")

# ------------------------------------------------------------------------------------------------------------------------------------------ registro nas tabelas do mini_cdz
DF.SRC.update(D.SRC); DF.BOX.update(D.BOX); DF.MASKKW.update(D.MASKKW); DF.EYEROWS.update(D.EYEROWS)
# funções que as definições chamam pelo nome (r34_defs.py só guarda dados): ('fn', 'nome') -> ('fn', função)
FN = {
    # vermelho do Espectro: tira o salpicado F5/G8 (maioria 3x3 dentro da família do vermelho; o preto e o rosto não entram)
    'redfam': lambda G: M.mode_family(G, {M.L[c] for c in ('F5', 'G8', 'F8')}, iters=2, need=5),
}
for _k, _sp in D.SPEC.items():
    _sp = dict(_sp)
    if 'ops' in _sp: _sp['ops'] = [(o[0], FN[o[1]]) if o[0] == 'fn' and isinstance(o[1], str) else o for o in _sp['ops']]
    DF.SPEC.setdefault(_k, {}).update(_sp)
    if 'eye' in _sp: DF.EYE[_k] = _sp['eye']
KEYS = [D.ART[i][0] for i in sorted(D.ART)]
M.catalog_minis = lambda: [(k, {'name': k, 'rows': ['.']}) for k in KEYS]

# ------------------------------------------------------------------------------------------------------------------------------------------ linha preta embaixo dos pés
BASE_RING = [True]
_ring0 = M.ring


def ring34(G):
    """o contorno de fora do mini_cdz (preto fora da figura, menos onde a borda já é escura) + a LINHA PRETA FECHADA EMBAIXO DOS PÉS. Nos minis do Shiryu e do Ikki o contorno de baixo
    ficava aberto sob as contas escuras da sola (o contorno só nasce sob conta que NÃO é escura) e ele fechou à mão (2026-11-13: (29,7) e (29,8) no Shiryu; (29,9), (29,13) e (29,15) no
    Ikki): sempre sob as contas do CORPO da última linha, no pé inteiro. Aqui: nas colunas cuja conta mais baixa do corpo (antes do contorno) está na última linha do corpo e é
    escura, a conta de baixo vira preta. Mão, franja e ponta de capa mais acima não entram (a regra anterior, com a linha de cima também, pegava as franjas roxas do Ikki)."""
    H, W = len(G), len(G[0]); low0 = {}
    for x in range(W):
        ys = [y for y in range(H) if G[y][x] != '.']
        if ys: low0[x] = max(ys)
    G = _ring0(G)
    if not BASE_RING[0] or not low0: return G
    ymax = max(low0.values()); G2 = [r[:] for r in G]
    for x, y in low0.items():
        if y == ymax and y + 1 < H and G[y][x] in M.DARKS and G[y + 1][x] == '.': G2[y + 1][x] = M.BLACK
    return G2


M.ring = ring34


# ------------------------------------------------------------------------------------------------------------------------------------------ nomes
def with_version(name, k):
    return name[:-1] + ', versão %d)' % k if name.endswith(')') else name + ' (versão %d)' % k


def uniq(names):
    d = tplfile.parse(PRE if os.path.exists(PRE) else os.path.join(ROOT, 'templates.js'))
    taken = {t['name'] for t in d['items']} | set(d.get('removed') or [])
    out = []; seen = set()
    for n0 in names:
        n = n0; k = 2
        while n in taken or n in seen: n = with_version(n0, k); k += 1
        if n != n0: print(f'  nome ajustado: {n0} -> {n}')
        seen.add(n); out.append(n)
    return out


# ------------------------------------------------------------------------------------------------------------------------------------------ comandos
def pick(qs): return [k for k in KEYS if not qs or any(q.lower() in k.lower() for q in qs)]


def cmd_geom(qs, force=False):
    pans = []
    for k in pick(qs):
        raw, fg = M.geom(k, force=force)
        m = raw.copy(); m[~fg] = (255, 0, 255)
        im = Image.fromarray(m); im = im.resize((max(1, int(im.width * 300 / im.height)), 300), Image.LANCZOS)
        pans.append(M.panel(k[:44] + ' %dx%d' % (raw.shape[1], raw.shape[0]), im)); print(k, raw.shape)
    for s in range(0, len(pans), 6): print(M.sheet(pans[s:s + 6], 3, os.path.join(OUT, 'r34_geom_%d.png' % (s // 6 + 1))))


def cmd_heads(qs, r0=6, r1=26, px=15):
    pans = []
    for k in pick(qs):
        rows, info = M.render(k)
        pans.append(M.panel(k[:44], M.art_grid(info, r0, min(r1, len(info['pad'])), 2, min(len(info['pad'][0]), 29), px)))
    for s in range(0, len(pans), 4): print(M.sheet(pans[s:s + 4], 2, os.path.join(OUT, 'r34_heads_%d.png' % (s // 4 + 1))))


def cmd_eyefit(qs):
    pans = []
    for k in pick(qs):
        if k not in DF.EYEROWS: print('sem EYEROWS:', k); continue
        r0, r1 = DF.EYEROWS[k]
        f = M.eye_fit(k, r0, r1, DF.SPEC.get(k, {}).get('skin_rgb'))
        if f is None: print('!! sem pele:', k); continue
        raw, fg = M.geom(k); ppb = f['ppb']
        y0 = max(0, int(f.get('y0', 0) - 0.6 * ppb)); y1 = min(raw.shape[0], int(f.get('y1', raw.shape[0]) + 0.6 * ppb))
        x0 = int(max(0, f['ax'] - 6.5 * ppb)); x1 = int(min(raw.shape[1], f['ax'] + 6.5 * ppb))
        im = raw[y0:y1, x0:x1].copy(); ax_ = int(round(f['ax'])) - x0
        im[:, max(0, ax_ - 1):ax_ + 1] = (0, 170, 0)
        pim = Image.fromarray(im); sc_ = 2.2 * 18 / ppb; pim = pim.resize((int(pim.width * sc_), int(pim.height * sc_)), Image.LANCZOS)
        dr = ImageDraw.Draw(pim)
        for k2 in range(-12, 13):              # régua: linha a cada MEIA conta a partir do eixo (inteiras azuis com o número, meias cinza)
            xx = (ax_ + k2 * ppb / 2.0) * sc_
            if not (0 <= xx < pim.width) or k2 == 0: continue
            if k2 % 2 == 0: dr.line((xx, 0, xx, pim.height), fill=(0, 60, 255), width=1); dr.text((xx + 2, 1), str(abs(k2) // 2), fill=(0, 0, 160), font=M.font(11))
            else:
                for yy in range(0, pim.height, 6): dr.line((xx, yy, xx, yy + 2), fill=(120, 120, 120), width=1)
        pans.append(M.panel(k[:44], pim))
        cur = DF.SPEC.get(k, {})
        print("    %-64s ax %.1f (era %s)  d_in %s  d_out %s  -> %s   nota %.3f" % (repr(k) + ':', f['ax'], cur.get('ax'), '%.2f' % f['d_in'] if f['d_in'] is not None else '-',
                                                                              '%.2f' % f['d_out'] if f['d_out'] is not None else '-', f['mode'], f['note']))
    print(M.sheet(pans, 3, os.path.join(OUT, 'cdz_eyefit.png')))


def cmd_repro():
    """as artes que são o mesmo arquivo de minis que já existem: o render daqui, SEM a linha dos pés, tem que dar o mesmo mini que está gravado (cópia de antes da gravação dele)"""
    A = tplfile.parse(os.path.join(HERE, 'backups', 'templates-20261113-115438.js')); ia = {t['name']: t for t in A['items']}
    BASE_RING[0] = False
    for i in sorted(D.ART):
        k = D.ART[i][0]; mn = k + ' (mini)'
        if mn not in ia: print('%2d  (sem mini no catálogo)  %s' % (i, k)); continue
        rows, info = M.render(k)
        print('%2d  %-70s %s' % (i, k[:70], 'IGUAL ao mini gravado' if rows == ia[mn]['rows'] else 'DIFERENTE (%dx%d contra %dx%d)' % (len(rows[0]), len(rows), len(ia[mn]['rows'][0]), len(ia[mn]['rows']))))
    BASE_RING[0] = True


def build_all():
    out = {}
    for k in KEYS:
        rows, info = M.render(k)
        if len(rows) > 30 or len(rows[0]) > 30: raise SystemExit(f'{k}: {len(rows[0])}x{len(rows)} passa de 30')
        if loose.loose_count(rows): raise SystemExit(f'{k}: conta solta')
        out[k] = rows
    return out


def cmd_all(per=6, scale=9):
    new = build_all(); pans = []
    for k in KEYS:
        raw, fg = M.geom(k); a = M.art_image(dict(raw=raw, fg=fg), 30 * scale); pn = M.draw(new[k], scale)
        im = Image.new('RGB', (a.width + pn.width + 14, 30 * scale + 2), (255, 255, 255)); im.paste(a, (0, 0)); im.paste(pn, (a.width + 14, 0))
        pans.append(M.panel('%s   %dx%d' % (k[:56], len(new[k][0]), len(new[k])), im))
    for s in range(0, len(pans), per): print(M.sheet(pans[s:s + per], 3, os.path.join(OUT, 'r34_moldes_%d.png' % (s // per + 1))))


def cmd_build():
    new = build_all()
    finals = uniq([D.ART[i][1] for i in sorted(D.ART)])
    items = []
    for (i, (k, want)), fin in zip(sorted(D.ART.items()), finals):
        rows = new[k]
        items.append([fin, D.SERIES, rows]); print(f'- {i:2d} {fin}: {len(rows[0])}x{len(rows)}, {sum(c != "." for r in rows for c in r)} contas')
    json.dump(items, open(OUTJ, 'w', encoding='utf-8'), ensure_ascii=False)
    print(len(items), 'moldes em', OUTJ)


if __name__ == '__main__':
    a = sys.argv[1:]; pos = [x for x in a[1:] if not x.startswith('--')]
    cmd = a[0] if a else 'all'
    opt = lambda k, d: next((x.split('=', 1)[1] for x in a if x.startswith('--' + k + '=')), d)
    if cmd == 'geom': cmd_geom(pos, force='--force' in a)
    elif cmd == 'heads': cmd_heads(pos)
    elif cmd == 'eyefit': cmd_eyefit(pos)
    elif cmd == 'iris': M.cmd_iris(pos)
    elif cmd == 'fit':
        for k in pick(pos):
            f = M.fit_n(k)
            print("    %r: %d,   # %dx%d" % (k, f[0], f[1], f[2]))
    elif cmd == 'headcmp':
        rr = [int(v) for v in opt('rows', '8,24').split(',')]
        M.cmd_headcmp(pos, int(opt('px', 16)), rr[0], rr[1], '--codes' in a, int(opt('per', 5)), opt('tag', '34'))
    elif cmd == 'face':
        nums = [int(x) for x in pos[1:]]
        M.cmd_face(pos[0], tuple(nums[:4]) if len(nums) >= 4 else None, nums[4] if len(nums) >= 5 else 30, 'auto' if '--auto' in a else 'pad')
    elif cmd == 'dump':
        nums = [int(x) for x in pos[1:]]
        M.cmd_dump(pos[0], *(nums[:4] if len(nums) >= 4 else nums[:2]))
    elif cmd == 'check': M.cmd_check(pos)
    elif cmd == 'repro': cmd_repro()
    elif cmd == 'all': cmd_all(int(opt('per', 6)))
    elif cmd == 'build': cmd_build()
    else: raise SystemExit('comando desconhecido: ' + cmd)
