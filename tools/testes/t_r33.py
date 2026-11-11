"""Remessa 33 no site (rode depois do add_templates): catálogo, tela Novos moldes na remessa 33, um molde novo aberto no editor com a categoria certa,
as 3 categorias novas com ícone (miniatura de um molde dela) e sem erros de página.
Rodar: python -m http.server 8765 na raiz do projeto e  python -u tools/testes/t_r33.py"""
import asyncio, sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cdp import Browser
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out') + os.sep
URL = 'http://localhost:8765/index.html?x=r33a'
NOVAS = ['supernatural', 'monster-high', 'snoopy']
NOMES = {'supernatural': 'Supernatural', 'monster-high': 'Monster High', 'snoopy': 'Snoopy'}


async def main():
    b = Browser(w=1280, h=900)
    await b.start()
    ok = True
    try:
        await b.goto(URL, 2.5)
        await b.js("window.__erros=[];addEventListener('error',e=>window.__erros.push(String(e.message)));addEventListener('unhandledrejection',e=>window.__erros.push('rej:'+String(e.reason)));window.confirm=()=>true")
        print('catálogo:', await b.js("TEMPLATES.length"), '| remessas:', await b.js("JSON.stringify((window.REMESSAS||[]).slice(0,2).map(r=>({n:r.n,ids:r.ids.length})))"))
        await b.js("applyTheme('light')")
        r = json.loads(await b.js("""(async()=>{openNews&&openNews();await new Promise(r=>setTimeout(r,900));return JSON.stringify({batch:tplBatch,cartoes:document.querySelectorAll('#dlgTemplates .tcard').length})})()"""))
        print('novos moldes:', r); ok = ok and r['batch'] == 33 and r['cartoes'] > 0
        await b.shot(OUT + 'r33_news.png')
        # molde da remessa 33 de uma das categorias novas (ele apaga moldes no app: em 2026-11-11 sumiram os 6 de Monster High, então não dá para citar um pelo nome)
        r = json.loads(await b.js("""(async()=>{const ids=new Set((((window.REMESSAS||[]).find(r=>r.n===33)||{}).ids)||[]);const NOV=%s;const all=decodeTemplates().filter(t=>!t.trashed);const t=all.find(t=>ids.has(t.id)&&NOV.includes(t.cat))||all.find(t=>ids.has(t.id));if(!t)return JSON.stringify({erro:'molde não achado'});openTpl(t);await new Promise(r=>setTimeout(r,700));return JSON.stringify({nome:t.name,cat:t.cat,grupo:t.group,view:document.body.dataset.view,S:[S.w,S.h]})})()""" % json.dumps(NOVAS)))
        print('abrir molde novo:', r); ok = ok and 'erro' not in r and r.get('view') == 'edit' and (r.get('cat') not in NOMES or r.get('grupo') == NOMES[r['cat']])
        await b.shot(OUT + 'r33_open.png')
        r = json.loads(await b.js("""(()=>{const cats=catList(loadCatCfg());const by=new Map(cats.map(c=>[c.id,c]));return JSON.stringify(%s.map(id=>{const c=by.get(id);const n=decodeTemplates().filter(t=>!t.trashed&&t.cat===id).length;return {id,existe:!!c,nome:c&&c.name,n,icone:typeof CAT_MINI_PICK!=='undefined'&&!!CAT_MINI_PICK[id]&&decodeTemplates().some(t=>t.cat===id&&(t.origName||t.name)===CAT_MINI_PICK[id][0])}}))})()""" % json.dumps(NOVAS)))
        for c in r: print('  categoria', c, '' if c['n'] > 0 else '(vazia: ele apagou todos os moldes dela; não conta)')
        ok = ok and any(c['n'] > 0 for c in r) and all(c['existe'] and c['icone'] for c in r if c['n'] > 0)
        await b.js("(async()=>{document.querySelectorAll('dialog[open]').forEach(d=>d.close());setView('home',false);openGallery({cat:'digimon'})})()", 1.2)
        n = await b.js("document.querySelectorAll('#dlgTemplates .tcard, #dlgTemplates .cblock .mini, #dlgTemplates .cblock canvas').length")
        print('galeria Digimon: elementos', n); ok = ok and n > 0
        await b.shot(OUT + 'r33_digimon.png')
        er = await b.js("JSON.stringify(window.__erros)")
        print('erros de página:', er); ok = ok and er == '[]'
        print('RESUMO:', 'OK' if ok else 'FALHA')
    finally:
        await b.close() if hasattr(b, 'close') else None
asyncio.run(main())
