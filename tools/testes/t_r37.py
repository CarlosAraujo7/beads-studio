"""Remessa 37 no site (rode depois do add_templates): catálogo (1786), tela Novos moldes na remessa 37 com os 8 moldes de rosa NO TAMANHO ORIGINAL (placas 4, 4, 4, 4, 4, 2, 6 e 4), o nº de contas de
cada um (as legendas dos gráficos), categoria Genéricos, a rosa azul de 6 placas abre no editor com 73×103; sem erros de página.
Rodar: python -m http.server 8765 na raiz do projeto e  python -u tools/testes/t_r37.py"""
import asyncio, sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cdp import Browser
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out') + os.sep
URL = 'http://localhost:8765/index.html?x=r37a'
N_ESPERADO = 8
CATALOGO = 1786
CONTAS = {'Rosa vermelha (gráfico, versão espelhada)': 1610, 'Rosa cor-de-rosa (gráfico)': 1613, 'Rosa preta e branca (gráfico)': 1663, 'Rosa cor de pêssego (gráfico)': 1613, 'Rosa amarela (gráfico)': 1613,
          'Rosa em chamas (gráfico, MARD 221)': 2737, 'Rosa azul com borboleta e chamas azuis (gráfico)': 4084, 'Rosa em chamas de caule inclinado (gráfico)': 2051}
PLACAS = {'Rosa vermelha (gráfico, versão espelhada)': 4, 'Rosa cor-de-rosa (gráfico)': 4, 'Rosa preta e branca (gráfico)': 4, 'Rosa cor de pêssego (gráfico)': 4, 'Rosa amarela (gráfico)': 4,
          'Rosa em chamas (gráfico, MARD 221)': 2, 'Rosa azul com borboleta e chamas azuis (gráfico)': 6, 'Rosa em chamas de caule inclinado (gráfico)': 4}


async def main():
    b = Browser(w=1280, h=900)
    await b.start()
    ok = True
    try:
        await b.goto(URL, 2.5)
        await b.js("window.__erros=[];addEventListener('error',e=>window.__erros.push(String(e.message)));addEventListener('unhandledrejection',e=>window.__erros.push('rej:'+String(e.reason)));window.confirm=()=>true")
        n = await b.js("TEMPLATES.length")
        print('catálogo:', n, '| remessas:', await b.js("JSON.stringify((window.REMESSAS||[]).slice(0,2).map(r=>({n:r.n,ids:r.ids.length})))"))
        ok = ok and n == CATALOGO
        await b.js("applyTheme('light')")
        # 1) os moldes da remessa 37: quantos, contas, placas, categoria, abas
        r = json.loads(await b.js("""(()=>{const ids=new Set((((window.REMESSAS||[]).find(r=>r.n===37)||{}).ids)||[]);const all=decodeTemplates().filter(t=>!t.trashed&&ids.has(t.id));
          return JSON.stringify({n:all.length,copias:all.filter(t=>isCopy(t)).length,emMoldes:all.filter(t=>inPlateTab(t,'1')).length,emPequenos:all.filter(t=>inPlateTab(t,'p')).length,
            grupos:[...new Set(all.map(t=>t.group))].sort(),det:all.map(t=>({nome:t.name,w:t.w,h:t.h,placas:platesOf(t),contas:t.beads}))})})()"""))
        print('remessa 37:', {k: v for k, v in r.items() if k != 'det'})
        ok = ok and r['n'] == N_ESPERADO and r['copias'] == 0 and r['emMoldes'] == r['n'] and r['emPequenos'] == 0 and r['grupos'] == ['Genéricos']
        for d in r['det']:
            print('   %-52s %3dx%-3d %d placa(s) %d contas' % (d['nome'][:52], d['w'], d['h'], d['placas'], d['contas']))
            ok = ok and CONTAS.get(d['nome']) == d['contas'] and PLACAS.get(d['nome']) == d['placas']
        # 2) tela Novos moldes na remessa 37
        r = json.loads(await b.js("""(async()=>{openNews&&openNews(37);await new Promise(r=>setTimeout(r,900));return JSON.stringify({batch:tplBatch,cartoes:document.querySelectorAll('#dlgTemplates .tcard').length})})()"""))
        print('novos moldes:', r); ok = ok and r['batch'] == 37 and r['cartoes'] == N_ESPERADO
        await b.shot(OUT + 'r37_news.png')
        # 3) a rosa azul de 6 placas abre no editor com o tamanho original
        r = json.loads(await b.js("""(async()=>{const ids=new Set((((window.REMESSAS||[]).find(r=>r.n===37)||{}).ids)||[]);const all=decodeTemplates().filter(t=>!t.trashed&&ids.has(t.id));const t=all.find(x=>x.name.startsWith('Rosa azul'));
          document.querySelectorAll('dialog[open]').forEach(d=>d.close());openTpl(t);await new Promise(r=>setTimeout(r,900));return JSON.stringify({nome:t.name,grupo:t.group,view:document.body.dataset.view,S:[S.w,S.h],placas:platesOf({w:S.w,h:S.h})})})()"""))
        print('abrir a rosa azul de 6 placas:', r); ok = ok and r.get('view') == 'edit' and r['S'] == [73, 103] and r['placas'] == 6 and r.get('grupo') == 'Genéricos'
        await b.shot(OUT + 'r37_rosa_azul.png')
        er = await b.js("JSON.stringify(window.__erros)")
        print('erros de página:', er); ok = ok and er == '[]'
        print('RESUMO:', 'OK' if ok else 'FALHA')
    finally:
        await b.close() if hasattr(b, 'close') else None
asyncio.run(main())
