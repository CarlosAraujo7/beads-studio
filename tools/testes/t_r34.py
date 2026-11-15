"""Remessa 34 no site (rode depois do add_templates): catálogo, tela Novos moldes na remessa 34 com os 12 moldes, todos nas abas Moldes E Pequenos (são moldes de verdade com no máximo 30 de lado,
não cópias "(mini)"), sem moldes de mais de 30x30, um molde novo aberto no editor com a categoria Cavaleiros do Zodíaco e sem erros de página.
Rodar: python -m http.server 8765 na raiz do projeto e  python -u tools/testes/t_r34.py"""
import asyncio, sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cdp import Browser
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out') + os.sep
URL = 'http://localhost:8765/index.html?x=r34a'


async def main():
    b = Browser(w=1280, h=900)
    await b.start()
    ok = True
    try:
        await b.goto(URL, 2.5)
        await b.js("window.__erros=[];addEventListener('error',e=>window.__erros.push(String(e.message)));addEventListener('unhandledrejection',e=>window.__erros.push('rej:'+String(e.reason)));window.confirm=()=>true")
        print('catálogo:', await b.js("TEMPLATES.length"), '| remessas:', await b.js("JSON.stringify((window.REMESSAS||[]).slice(0,2).map(r=>({n:r.n,ids:r.ids.length})))"))
        await b.js("applyTheme('light')")
        # 1) os moldes da remessa 34: quantos, tamanhos, abas
        r = json.loads(await b.js("""(()=>{const ids=new Set((((window.REMESSAS||[]).find(r=>r.n===34)||{}).ids)||[]);const all=decodeTemplates().filter(t=>!t.trashed&&ids.has(t.id));
          return JSON.stringify({n:all.length,maior:Math.max(...all.map(t=>Math.max(t.w,t.h))),menor:Math.min(...all.map(t=>Math.max(t.w,t.h))),
            copias:all.filter(t=>isCopy(t)).length,emMoldes:all.filter(t=>inPlateTab(t,'1')).length,emPequenos:all.filter(t=>inPlateTab(t,'p')).length,
            cats:[...new Set(all.map(t=>t.cat))],grupos:[...new Set(all.map(t=>t.group))],nomes:all.map(t=>t.name)})})()"""))
        print('remessa 34:', {k: v for k, v in r.items() if k != 'nomes'})
        for n in r['nomes']: print('   ', n)
        ok = ok and r['n'] == 12 and r['maior'] <= 30 and r['copias'] == 0 and r['emMoldes'] == 12 and r['emPequenos'] == 12 and r['cats'] == ['cavaleiros-do-zodiaco']
        # 2) tela Novos moldes na remessa 34
        r = json.loads(await b.js("""(async()=>{openNews&&openNews(34);await new Promise(r=>setTimeout(r,900));return JSON.stringify({batch:tplBatch,cartoes:document.querySelectorAll('#dlgTemplates .tcard').length})})()"""))
        print('novos moldes:', r); ok = ok and r['batch'] == 34 and r['cartoes'] == 12
        await b.shot(OUT + 'r34_news.png')
        # 3) um molde novo abre no editor com a categoria certa e no máximo 30x30
        r = json.loads(await b.js("""(async()=>{const ids=new Set((((window.REMESSAS||[]).find(r=>r.n===34)||{}).ids)||[]);const all=decodeTemplates().filter(t=>!t.trashed&&ids.has(t.id));const t=all.find(t=>/elmo de dragão/.test(t.name))||all[0];
          document.querySelectorAll('dialog[open]').forEach(d=>d.close());openTpl(t);await new Promise(r=>setTimeout(r,700));return JSON.stringify({nome:t.name,cat:t.cat,grupo:t.group,view:document.body.dataset.view,S:[S.w,S.h]})})()"""))
        print('abrir molde novo:', r); ok = ok and r.get('view') == 'edit' and r.get('grupo') == 'Cavaleiros do Zodíaco' and max(r['S']) <= 30
        await b.shot(OUT + 'r34_open.png')
        # 4) a aba Pequenos da categoria mostra os 12 (e a aba Moldes também)
        r = json.loads(await b.js("""(async()=>{document.querySelectorAll('dialog[open]').forEach(d=>d.close());setView('home',false);tplBatch=null;openGallery({cat:'cavaleiros-do-zodiaco'});await new Promise(r=>setTimeout(r,900));
          const ids=new Set((((window.REMESSAS||[]).find(r=>r.n===34)||{}).ids)||[]);const out={};
          for(const k of ['1','p']){setPlates(k);await new Promise(r=>setTimeout(r,700));out[k]=[...document.querySelectorAll('#dlgTemplates .tcard, #dlgTemplates .cblock .tmini')].length}
          return JSON.stringify(out)})()"""))
        print('cartões da categoria por aba:', r)
        await b.shot(OUT + 'r34_cdz.png')
        er = await b.js("JSON.stringify(window.__erros)")
        print('erros de página:', er); ok = ok and er == '[]'
        print('RESUMO:', 'OK' if ok else 'FALHA')
    finally:
        await b.close() if hasattr(b, 'close') else None
asyncio.run(main())
