"""Tira do catálogo os moldes que ELE mandou tirar, pelo NOME EXATO (LEI DO CATÁLOGO: apagar molde só com o pedido ou o OK dele no chat, citando o molde).
Primeiro uso (2026-11-14): "Papai Noel (gráfico)" e "Merida (Valente, chibi, gráfico)", da remessa 35, que são o MESMO desenho de moldes mais antigos (ponto 7 da LEI DA FIDELIDADE: repetida não entra);
ele respondeu "Sim, tirar" à pergunta que citava os dois.

Como o app faz ao excluir: o molde sai e o NOME vai para a lista de excluídos (TPL_REMOVED), para nenhuma ferramenta recolocá-lo. A organização (TPL_CATS_CFG, inclusive a "Minha ordem": o app também
deixa ali o id de molde excluído, sem efeito) não é tocada. Cópia inteira ANTES (--copia, nome novo, nunca sobrescreve; o `tplfile.backup` guarda só 30 e apagaria o histórico de gravações dele).
Grava no máximo 40 por vez (trava do tplfile) e atualiza o remessas.js (a tela Novos moldes).

uso:  BEADS_ALTERAR_EXISTENTES=1 python tools/remove_molds.py --autorizado --copia pre-nome.js "Nome exato 1" "Nome exato 2" [--templates cópia.js]
      (sem --autorizado só mostra o que tiraria; com --templates trabalha numa cópia de teste e não mexe em backups nem em remessas.js)"""
import os, sys, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tplfile

ROOT = os.path.dirname(HERE)


def arg(nome, padrao=None):
    return sys.argv[sys.argv.index(nome) + 1] if nome in sys.argv else padrao


def main():
    flags_com_valor = {'--copia', '--templates'}
    nomes = []; skip = False
    for i, a in enumerate(sys.argv[1:], 1):
        if skip: skip = False; continue
        if a in flags_com_valor: skip = True; continue
        if a.startswith('--'): continue
        nomes.append(a)
    if not nomes: raise SystemExit('faltou o nome exato de pelo menos um molde')
    teste = arg('--templates')
    path = os.path.abspath(teste) if teste else os.path.join(ROOT, 'templates.js')
    d = tplfile.parse(path)
    alvo = []
    for n in nomes:
        achados = [t for t in d['items'] if t['name'] == n]
        if len(achados) != 1: raise SystemExit('RECUSADO: "%s" aparece %d vezes no catálogo (preciso de exatamente 1; use o nome exato)' % (n, len(achados)))
        alvo.append(achados[0])
    print('moldes a tirar (%d de %d no catálogo):' % (len(alvo), len(d['items'])))
    for t in alvo: print('   - %s | %s | cat %s | %dx%d | %d contas' % (t['id'], t['name'], t.get('cat'), len(t['rows'][0]), len(t['rows']), sum(c != '.' for r in t['rows'] for c in r)))
    if '--autorizado' not in sys.argv:
        print('(só mostrando: rode com --autorizado e BEADS_ALTERAR_EXISTENTES=1 para tirar)'); return
    if os.environ.get('BEADS_ALTERAR_EXISTENTES') != '1': raise SystemExit('falta BEADS_ALTERAR_EXISTENTES=1')
    if not teste:
        cp = arg('--copia')
        if not cp: raise SystemExit('faltou --copia nome.js (a cópia inteira de antes, com um nome novo)')
        bk = os.path.join(HERE, 'backups', cp)
        if os.path.exists(bk): raise SystemExit('a cópia %s já existe (use outro nome; não sobrescrevo cópias)' % bk)
        shutil.copy(path, bk); print('cópia inteira em', bk)
    ids = [t['id'] for t in alvo]
    for k in range(0, len(ids), tplfile.MAX_POR_VEZ):
        lote = set(ids[k:k + tplfile.MAX_POR_VEZ])
        d = tplfile.parse(path)
        gone = [t for t in d['items'] if t['id'] in lote]
        items = [t for t in d['items'] if t['id'] not in lote]
        removed = list(d.get('removed') or [])
        for t in gone:
            if t['name'] not in removed: removed.append(t['name'])
        tplfile.write(path, d['legend'], d['cfg'], items, removed, do_backup=False, allow=lote)
        print('lote gravado:', len(gone), 'tirados | restam', len(items))
    if not teste:
        import make_remessas; make_remessas.write(); print('remessas.js atualizado')


if __name__ == '__main__':
    main()
