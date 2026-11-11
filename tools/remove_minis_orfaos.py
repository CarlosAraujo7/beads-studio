"""Tira da aba "Pequenos" os minis "(mini)" dos moldes que ELE apagou numa gravação (pedido dele no chat, 2026-11-11: "acabei de apagar muitos moldes no catalogo, na aba Moldes,
quero que os mesmos que apaguei agora, você retire da aba Pequenos"). É uma exceção à LEI DO CATÁLOGO que ele mesmo pediu, com o conjunto definido por ele.

Apagar o molde grande NÃO leva o mini junto (decisão de 2026-11-10, CLAUDE.md §7.62: ele pode querer ficar só com os pequenos), então esta ferramenta SÓ roda quando ele pede.
Os pequenos NATURAIS (lado maior <= 34) aparecem na aba Pequenos por si mesmos, não têm mini, e somem sozinhos quando ele os apaga.

--antes = a cópia de segurança que o app fez ANTES da gravação dele (tools/backups/templates-AAAAMMDD-HHMMSS.js; a data/hora do nome é a da gravação).
Mini alvo = `mini30-<id>` de todo molde que está em --antes e não está mais no catálogo. Minis de moldes que ele apagou em gravações ANTERIORES não entram (ele os manteve de propósito).
Mini que ELE mexeu nessa mesma gravação (desenho, nome ou categoria diferentes de --antes) é pulado e avisado: é trabalho dele.
Os nomes vão para a lista de excluídos (como faz o app), para o `mini30.py` nunca os recolocar. Grava de 40 em 40 (trava do tplfile), SEM o `tplfile.backup` (que guarda só as
últimas 30 e apagaria o histórico de gravações dele) e com UMA cópia inteira antes (--copia; padrão pre-remove-minis-orfaos.js; nunca sobrescreve outra).

uso:  BEADS_ALTERAR_EXISTENTES=1 python tools/remove_minis_orfaos.py --antes tools/backups/templates-AAAAMMDD-HHMMSS.js --autorizado [--copia nome.js] [--templates cópia.js]
      (sem --autorizado só mostra o que faria; com --templates trabalha numa cópia de teste e não mexe em backups nem em remessas.js)"""
import os, sys, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tplfile

ROOT = os.path.dirname(HERE)


def arg(nome, padrao=None):
    return sys.argv[sys.argv.index(nome) + 1] if nome in sys.argv else padrao


def main():
    antes_p = arg('--antes')
    if not antes_p: raise SystemExit('faltou --antes <cópia de segurança de antes da gravação dele>')
    teste = arg('--templates')
    path = os.path.abspath(teste) if teste else os.path.join(ROOT, 'templates.js')
    antes = tplfile.parse(antes_p)
    d = tplfile.parse(path)
    ant = {t['id']: t for t in antes['items']}
    cur = {t['id']: t for t in d['items']}
    sumiram = [i for i in ant if i not in cur]
    print('antes (%s): %d moldes | agora: %d | sumiram na gravação dele: %d' % (os.path.basename(antes_p), len(ant), len(cur), len(sumiram)))
    alvo, mexidos = [], []
    for i in sumiram:
        m = cur.get('mini30-' + i)
        if m is None: continue
        a = ant.get(m['id'])
        if a is not None and any(a[k] != m[k] for k in ('rows', 'name', 'cat')): mexidos.append(m); continue
        alvo.append(m)
    pequenos = [i for i in sumiram if 'mini30-' + i not in cur and max(len(ant[i]['rows'][0]), len(ant[i]['rows'])) <= 34]
    print('  sem mini e já pequenos (lado maior <= 34): %d (somem da aba Pequenos sozinhos)' % len(pequenos))
    print('  sem mini e maiores que 34: %d (não tinham mini)' % (len(sumiram) - len(pequenos) - len(alvo) - len(mexidos)))
    print('  minis a tirar: %d' % len(alvo))
    for m in alvo: print('    -', m['id'], '|', m['name'], '|', len(m['rows'][0]), 'x', len(m['rows']))
    for m in mexidos: print('    PULADO (ele mexeu neste mini na mesma gravação):', m['id'], '|', m['name'])
    if '--autorizado' not in sys.argv:
        print('(só mostrando: rode com --autorizado e BEADS_ALTERAR_EXISTENTES=1 para tirar)'); return
    if os.environ.get('BEADS_ALTERAR_EXISTENTES') != '1': raise SystemExit('falta BEADS_ALTERAR_EXISTENTES=1')
    if not alvo: print('nada a tirar'); return
    if not teste:
        bk = os.path.join(HERE, 'backups', arg('--copia', 'pre-remove-minis-orfaos.js'))
        if os.path.exists(bk): raise SystemExit('a cópia %s já existe (use --copia com outro nome; não sobrescrevo cópias)' % bk)
        shutil.copy(path, bk); print('cópia inteira em', bk)
    ids = [m['id'] for m in alvo]
    for k in range(0, len(ids), tplfile.MAX_POR_VEZ):
        lote = set(ids[k:k + tplfile.MAX_POR_VEZ])
        d = tplfile.parse(path)
        gone = [t for t in d['items'] if t['id'] in lote]
        items = [t for t in d['items'] if t['id'] not in lote]
        removed = list(d.get('removed') or [])
        for t in gone:
            if t['name'] not in removed: removed.append(t['name'])
        tplfile.write(path, d['legend'], d['cfg'], items, removed, do_backup=False, allow=lote)
        print('lote gravado:', len(gone), 'minis tirados | restam', len(items))
    if not teste:
        import make_remessas; make_remessas.write(); print('remessas.js atualizado')


if __name__ == '__main__':
    main()
