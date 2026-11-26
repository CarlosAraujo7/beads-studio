"""Remessa 40 no site (rode depois do add_templates dela): catálogo (1403 (o catálogo dele de 2026-11-19 13:03) + 164 = 1567), tela Novos moldes na remessa 40 (164 moldes NO TAMANHO ORIGINAL: as placas de cada um e o nº de contas),
as categorias novas (Shin-chan, Pingu, Animal Crossing, Borboletas, Plantas) com os moldes certos e o ícone-miniatura, o vitral de 2 placas (Totoro, 45×74) e um de 1 placa (Pingu em chamas, 48×47) abrem no editor,
nenhuma versão "(mini)" nasceu desta remessa; sem erros de página. Os nomes, tamanhos e contas saem de tools/data/final42_120.json, então o teste vale enquanto esses moldes estiverem no catálogo.
Rodar: python -m http.server 8765 na raiz do projeto e  python -u tools/testes/t_r40.py"""
import asyncio, sys, json, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cdp import Browser
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out') + os.sep
DATA = os.path.join(HERE, '..', 'data')
URL = 'http://localhost:8765/index.html?x=r40a'
CATALOGO = 1567


def esperado(path):
    out = {}; series = {}
    for it in json.load(open(os.path.join(DATA, path), encoding='utf-8')):
        rows = it[2]; w = max(len(r) for r in rows); h = len(rows)
        out[it[0]] = dict(w=w, h=h, contas=sum(c != '.' for r in rows for c in r), placas=-(-w // 50) * -(-h // 50))
        series[it[0]] = it[1]
    return out, series


E40, SERIES = esperado('final42_120.json')


async def main():
    b = Browser(w=1280, h=900)
    await b.start()
    ok = True
    try:
        await b.goto(URL, 2.5)
        await b.js("window.__erros=[];addEventListener('error',e=>window.__erros.push(String(e.message)));addEventListener('unhandledrejection',e=>window.__erros.push('rej:'+String(e.reason)));window.confirm=()=>true")
        n = await b.js("TEMPLATES.length")
        print('catálogo:', n, '(esperado %d)' % CATALOGO)
        ok = ok and n == CATALOGO
        await b.js("applyTheme('light')")
        # 1) os 164 moldes da remessa 40: tamanho, placas e contas iguais ao JSON; nenhum é cópia "(mini)"
        r = json.loads(await b.js("""(()=>{const ids=new Set((((window.REMESSAS||[]).find(r=>r.n===40)||{}).ids)||[]);const all=decodeTemplates().filter(t=>!t.trashed&&ids.has(t.id));
          return JSON.stringify({n:all.length,copias:all.filter(t=>isCopy(t)).length,emMoldes:all.filter(t=>inPlateTab(t,'1')).length,det:all.map(t=>({nome:t.name,w:t.w,h:t.h,placas:platesOf(t),contas:t.beads,grupo:t.group}))})})()"""))
        print('remessa 40:', {k: v for k, v in r.items() if k != 'det'}, '(esperado %d)' % len(E40))
        ok = ok and r['n'] == len(E40) and r['copias'] == 0 and r['emMoldes'] == r['n']
        ruins = 0; multi = 0
        for d in r['det']:
            e = E40.get(d['nome'])
            bom = bool(e) and (e['w'], e['h'], e['contas'], e['placas']) == (d['w'], d['h'], d['contas'], d['placas']) and d['grupo'] == SERIES[d['nome']]
            if not bom: ruins += 1; print('   <<< DIFERE do JSON:', d, e, SERIES.get(d['nome']))
            if d['placas'] > 1: multi += 1
        print('   moldes com tamanho, placas, contas e categoria iguais ao JSON: %d de %d; de mais de 1 placa: %d' % (r['n'] - ruins, r['n'], multi))
        ok = ok and ruins == 0 and multi == sum(1 for v in E40.values() if v['placas'] > 1)
        # 2) as categorias novas: os moldes certos, a categoria na lista e o ícone-miniatura (um molde dela)
        por_serie = collections.defaultdict(list)
        for nome, s in SERIES.items(): por_serie[s].append(nome)
        for ident, nome in (('shin-chan', 'Shin-chan'), ('pingu', 'Pingu'), ('animal-crossing', 'Animal Crossing'), ('borboletas', 'Borboletas'), ('plantas', 'Plantas')):
            r = json.loads(await b.js("""(()=>{const all=decodeTemplates().filter(t=>!t.trashed&&!isCopy(t));const sp=all.filter(t=>t.cat===%s);const c=catList().find(c=>c.id===%s);
              return JSON.stringify({n:sp.length,nomes:sp.map(t=>t.name),cat:c?c.name:null,pick:(typeof CAT_MINI_PICK!=='undefined'&&CAT_MINI_PICK[%s])?CAT_MINI_PICK[%s][0]:null})})()""" % (json.dumps(ident), json.dumps(ident), json.dumps(ident), json.dumps(ident))))
            esp = por_serie[nome]
            print('%s: %d moldes (esperado %d), categoria %r, ícone %r' % (ident, r['n'], len(esp), r['cat'], r['pick']))
            ok = ok and r['n'] == len(esp) and r['cat'] == nome and r['pick'] in r['nomes'] and sorted(r['nomes']) == sorted(esp)
        # 3) a tela Novos moldes na remessa 40 mostra os 164 e não leva a barra lateral
        r = json.loads(await b.js("""(async()=>{document.querySelectorAll('dialog[open]').forEach(d=>d.close());await new Promise(r=>setTimeout(r,400));openNews&&openNews(40);await new Promise(r=>setTimeout(r,1200));return JSON.stringify({batch:tplBatch,cartoes:document.querySelectorAll('#dlgTemplates .tcard').length})})()"""))          # espera o fechar do diálogo anterior: o evento 'close' zera tplBatch (assíncrono)
        print('novos moldes 40:', r); ok = ok and r['batch'] == 40 and r['cartoes'] == len(E40)
        await b.shot(OUT + 'r40_news.png')
        # 4) abrir no editor um vitral de 2 placas (Totoro 45x74) e um de 1 placa (Pingu em chamas 48x47)
        for nome, wh, placas in (('Totoro (Meu Amigo Totoro, vitral, gráfico)', [45, 74], 2), ('Pingu em chamas (gráfico)', [48, 47], 1)):
            r = json.loads(await b.js("""(async()=>{const t=decodeTemplates().find(x=>!x.trashed&&x.name===%s);if(!t)return JSON.stringify({erro:'molde não achado'});
              document.querySelectorAll('dialog[open]').forEach(d=>d.close());openTpl(t);await new Promise(r=>setTimeout(r,900));return JSON.stringify({nome:t.name,grupo:t.group,view:document.body.dataset.view,S:[S.w,S.h],placas:platesOf({w:S.w,h:S.h})})})()""" % json.dumps(nome, ensure_ascii=False)))
            print('abrir', nome, ':', r); ok = ok and r.get('view') == 'edit' and r.get('S') == wh and r.get('placas') == placas
            await b.shot(OUT + 'r40_%s.png' % ('totoro' if placas == 2 else 'pingu'))
        er = await b.js("JSON.stringify(window.__erros)")
        print('erros de página:', er); ok = ok and er == '[]'
        print('RESUMO:', 'OK' if ok else 'FALHA')
    finally:
        await b.close() if hasattr(b, 'close') else None
asyncio.run(main())
