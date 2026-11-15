"""Remessa 35 no site (rode depois do add_templates): catálogo, tela Novos moldes na remessa 35 com os moldes dela, TODOS na aba Moldes (e só os de lado maior <= 34 também em Pequenos), o molde de
mais de 1 placa (o jardim Mard de 71x59) com as placas certas e aberto no editor, categorias (Disney, Toy Story, Natal, Animais…) e sem erros de página.
A regra nova dele (2026-11-13): a remessa 35 entra no TAMANHO ORIGINAL, e o que passa de 50 de lado entra com as placas necessárias (não é reduzido).
Rodar: python -m http.server 8765 na raiz do projeto e  python -u tools/testes/t_r35.py"""
import asyncio, sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cdp import Browser
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out') + os.sep
URL = 'http://localhost:8765/index.html?x=r35a'
N_ESPERADO = 40          # moldes da remessa 35 no catálogo: entraram 42 (36 imagens; as 2 capturas de Toy Story têm 4 gráficos cada) e em 2026-11-14 saíram o Papai Noel e a Merida, repetidos, a pedido dele


async def main():
    b = Browser(w=1280, h=900)
    await b.start()
    ok = True
    try:
        await b.goto(URL, 2.5)
        await b.js("window.__erros=[];addEventListener('error',e=>window.__erros.push(String(e.message)));addEventListener('unhandledrejection',e=>window.__erros.push('rej:'+String(e.reason)));window.confirm=()=>true")
        print('catálogo:', await b.js("TEMPLATES.length"), '| remessas:', await b.js("JSON.stringify((window.REMESSAS||[]).slice(0,2).map(r=>({n:r.n,ids:r.ids.length})))"))
        await b.js("applyTheme('light')")
        # 1) os moldes da remessa 35: quantos, tamanhos (no ORIGINAL, sem reduzir), abas
        r = json.loads(await b.js("""(()=>{const ids=new Set((((window.REMESSAS||[]).find(r=>r.n===35)||{}).ids)||[]);const all=decodeTemplates().filter(t=>!t.trashed&&ids.has(t.id));
          const mult=all.filter(t=>platesOf(t)>1).map(t=>({nome:t.name,w:t.w,h:t.h,placas:platesOf(t)}));
          return JSON.stringify({n:all.length,maior:Math.max(...all.map(t=>Math.max(t.w,t.h))),copias:all.filter(t=>isCopy(t)).length,emMoldes:all.filter(t=>inPlateTab(t,'1')).length,
            emPequenos:all.filter(t=>inPlateTab(t,'p')).length,pequenosNaturais:all.filter(t=>Math.max(t.w,t.h)<=34).length,mult,grupos:[...new Set(all.map(t=>t.group))],nomes:all.map(t=>t.name)})})()"""))
        print('remessa 35:', {k: v for k, v in r.items() if k != 'nomes'})
        for n in r['nomes']: print('   ', n)
        ok = ok and r['n'] == N_ESPERADO and r['copias'] == 0 and r['emMoldes'] == r['n'] and r['emPequenos'] == r['pequenosNaturais']
        ok = ok and len(r['mult']) >= 1 and all(m['placas'] == 4 for m in r['mult'] if max(m['w'], m['h']) > 50)          # o jardim de 71x59 = 4 placas
        # 2) tela Novos moldes na remessa 35 (todos os tamanhos juntos)
        r = json.loads(await b.js("""(async()=>{openNews&&openNews(35);await new Promise(r=>setTimeout(r,900));return JSON.stringify({batch:tplBatch,cartoes:document.querySelectorAll('#dlgTemplates .tcard').length})})()"""))
        print('novos moldes:', r); ok = ok and r['batch'] == 35 and r['cartoes'] == N_ESPERADO
        await b.shot(OUT + 'r35_news.png')
        # 3) o jardim de 4 placas abre no editor com o tamanho original e as placas marcadas
        r = json.loads(await b.js("""(async()=>{const ids=new Set((((window.REMESSAS||[]).find(r=>r.n===35)||{}).ids)||[]);const all=decodeTemplates().filter(t=>!t.trashed&&ids.has(t.id));const t=all.find(t=>/Mard 3003/.test(t.name));
          document.querySelectorAll('dialog[open]').forEach(d=>d.close());openTpl(t);await new Promise(r=>setTimeout(r,900));return JSON.stringify({nome:t.name,cat:t.cat,grupo:t.group,view:document.body.dataset.view,S:[S.w,S.h],placas:platesOf({w:S.w,h:S.h})})})()"""))
        print('abrir o jardim de 4 placas:', r); ok = ok and r.get('view') == 'edit' and r['S'][0] > 50 and r['placas'] == 4 and r.get('grupo') == 'Paisagens'
        await b.shot(OUT + 'r35_open.png')
        # 4) um personagem novo abre no editor (princesa) com a categoria Disney
        r = json.loads(await b.js("""(async()=>{const ids=new Set((((window.REMESSAS||[]).find(r=>r.n===35)||{}).ids)||[]);const all=decodeTemplates().filter(t=>!t.trashed&&ids.has(t.id));const t=all.find(t=>/Ariel/.test(t.name));
          document.querySelectorAll('dialog[open]').forEach(d=>d.close());openTpl(t);await new Promise(r=>setTimeout(r,700));return JSON.stringify({nome:t.name,grupo:t.group,view:document.body.dataset.view,S:[S.w,S.h]})})()"""))
        print('abrir Ariel:', r); ok = ok and r.get('view') == 'edit' and r.get('grupo') == 'Disney'
        await b.shot(OUT + 'r35_ariel.png')
        # 5) a categoria Toy Story mostra os 8 novos além dos 3 antigos
        r = json.loads(await b.js("""(async()=>{document.querySelectorAll('dialog[open]').forEach(d=>d.close());setView('home',false);tplBatch=null;openGallery({cat:'toy-story'});await new Promise(r=>setTimeout(r,900));
          setPlates('1');await new Promise(r=>setTimeout(r,700));return JSON.stringify({cartoes:document.querySelectorAll('#dlgTemplates .tcard, #dlgTemplates .cblock .tmini').length})})()"""))
        print('cartões de Toy Story na aba Moldes:', r); ok = ok and r['cartoes'] >= 11
        await b.shot(OUT + 'r35_toystory.png')
        er = await b.js("JSON.stringify(window.__erros)")
        print('erros de página:', er); ok = ok and er == '[]'
        print('RESUMO:', 'OK' if ok else 'FALHA')
    finally:
        await b.close() if hasattr(b, 'close') else None
asyncio.run(main())
