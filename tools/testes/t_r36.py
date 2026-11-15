"""Remessa 36 e remessa 3D 4 no site (rode depois do add_templates e do make_3d): catálogo (1798), tela Novos moldes na remessa 36 com os 27 moldes dela NO TAMANHO ORIGINAL (8 de mais de 1 placa),
categorias (Paisagens, Animais, UNO, Genéricos, Chaves e Chapolin), abrir um de 4 placas no editor, e as 10 caixas abertas 3D (22 projetos no total, 5 peças e 1752 contas cada uma, o visualizador
monta a caixa e a lista de peças abre no editor); sem erros de página.
Rodar: python -m http.server 8765 na raiz do projeto e  python -u tools/testes/t_r36.py"""
import asyncio, sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cdp import Browser
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out') + os.sep
URL = 'http://localhost:8765/index.html?x=r36a'
N_ESPERADO = 27
PLACAS = {'Árvore das quatro estações (gráfico)': 4, 'Gatinho cavaleiro de armadura e espada (gráfico)': 2, 'Buquê de rosas azuis (gráfico)': 4, 'Buquê de rosas amarelas com laço branco (gráfico)': 4,
          'Buquê de lírios brancos (gráfico)': 2, 'Buquê de campânulas brancas com papel azul (gráfico)': 2, 'Buquê de tulipas rosas (gráfico)': 2, 'Buquê de margaridas (gráfico)': 2}
CAIXAS = ['caixa-keroppi', 'caixa-cinnamoroll', 'caixa-pochacco', 'caixa-hangyodon', 'caixa-kuromi', 'caixa-pompompurin', 'caixa-hello-kitty-rosa', 'caixa-hello-kitty-rosa-palido',
          'caixa-hello-kitty-branca', 'caixa-flores-amarelo']


async def main():
    b = Browser(w=1280, h=900)
    await b.start()
    ok = True
    try:
        await b.goto(URL, 2.5)
        await b.js("window.__erros=[];addEventListener('error',e=>window.__erros.push(String(e.message)));addEventListener('unhandledrejection',e=>window.__erros.push('rej:'+String(e.reason)));window.confirm=()=>true")
        n = await b.js("TEMPLATES.length")
        print('catálogo:', n, '| remessas:', await b.js("JSON.stringify((window.REMESSAS||[]).slice(0,2).map(r=>({n:r.n,ids:r.ids.length})))"))
        ok = ok and n == 1798
        await b.js("applyTheme('light')")
        # 1) os moldes da remessa 36: quantos, tamanhos originais, placas, abas
        r = json.loads(await b.js("""(()=>{const ids=new Set((((window.REMESSAS||[]).find(r=>r.n===36)||{}).ids)||[]);const all=decodeTemplates().filter(t=>!t.trashed&&ids.has(t.id));
          const mult=all.filter(t=>platesOf(t)>1).map(t=>({nome:t.name,w:t.w,h:t.h,placas:platesOf(t)}));
          return JSON.stringify({n:all.length,copias:all.filter(t=>isCopy(t)).length,emMoldes:all.filter(t=>inPlateTab(t,'1')).length,emPequenos:all.filter(t=>inPlateTab(t,'p')).length,
            pequenosNaturais:all.filter(t=>Math.max(t.w,t.h)<=34).length,mult,grupos:[...new Set(all.map(t=>t.group))].sort(),nomes:all.map(t=>t.name)})})()"""))
        print('remessa 36:', {k: v for k, v in r.items() if k != 'nomes'})
        ok = ok and r['n'] == N_ESPERADO and r['copias'] == 0 and r['emMoldes'] == r['n'] and r['emPequenos'] == r['pequenosNaturais']
        mult = {m['nome']: m['placas'] for m in r['mult']}
        print('   de mais de 1 placa:', mult); ok = ok and mult == PLACAS
        ok = ok and r['grupos'] == sorted(['Paisagens', 'Animais', 'UNO', 'Genéricos', 'Chaves e Chapolin'])
        # 2) tela Novos moldes na remessa 36
        r = json.loads(await b.js("""(async()=>{openNews&&openNews(36);await new Promise(r=>setTimeout(r,900));return JSON.stringify({batch:tplBatch,cartoes:document.querySelectorAll('#dlgTemplates .tcard').length})})()"""))
        print('novos moldes:', r); ok = ok and r['batch'] == 36 and r['cartoes'] == N_ESPERADO
        await b.shot(OUT + 'r36_news.png')
        # 3) a árvore de 4 placas abre no editor com o tamanho original
        r = json.loads(await b.js("""(async()=>{const ids=new Set((((window.REMESSAS||[]).find(r=>r.n===36)||{}).ids)||[]);const all=decodeTemplates().filter(t=>!t.trashed&&ids.has(t.id));const t=all.find(t=>/quatro estações/.test(t.name));
          document.querySelectorAll('dialog[open]').forEach(d=>d.close());openTpl(t);await new Promise(r=>setTimeout(r,900));return JSON.stringify({nome:t.name,grupo:t.group,view:document.body.dataset.view,S:[S.w,S.h],placas:platesOf({w:S.w,h:S.h})})})()"""))
        print('abrir a árvore de 4 placas:', r); ok = ok and r.get('view') == 'edit' and r['S'] == [55, 74] and r['placas'] == 4 and r.get('grupo') == 'Paisagens'
        await b.shot(OUT + 'r36_arvore.png')
        # 4) a carta UNO e a categoria Chaves e Chapolin
        r = json.loads(await b.js("""(()=>{const all=decodeTemplates().filter(t=>!t.trashed);return JSON.stringify({uno:all.filter(t=>t.group==='UNO').map(t=>t.name),chaves:all.filter(t=>t.group==='Chaves e Chapolin').length})})()"""))
        print('UNO e Chaves:', r); ok = ok and len(r['uno']) == 2 and r['chaves'] == 15
        # 5) os projetos 3D: 22, as 10 caixas novas com 5 peças e 1752 contas
        r = json.loads(await b.js("""(()=>{const P=PROJ3D();const novos=%s.map(id=>P.find(p=>p.id===id));
          return JSON.stringify({total:P.length,achados:novos.filter(Boolean).length,detalhe:novos.filter(Boolean).map(p=>({id:p.id,pecas:p.pieces.length,partes:p.parts.length,contas:projStats(p).total,tam:asmInfo(p).size,solid:!!p.solid}))})})()""" % json.dumps(CAIXAS)))
        print('projetos 3D:', r['total'], '| caixas novas achadas:', r['achados'])
        ok = ok and r['total'] == 22 and r['achados'] == 10 and all(d['pecas'] == 5 and d['partes'] == 5 and d['contas'] == 1752 and d['tam'] == [26, 15, 20] and d['solid'] for d in r['detalhe'])
        # 6) a aba Projetos 3D da galeria mostra os 22 cartões
        r = json.loads(await b.js("""(async()=>{document.querySelectorAll('dialog[open]').forEach(d=>d.close());setView('home',false);tplBatch=null;openGallery();await new Promise(r=>setTimeout(r,900));
          setPlates('d');await new Promise(r=>setTimeout(r,1200));return JSON.stringify({cartoes:document.querySelectorAll('#tplProjects .pj-card').length,total:document.querySelector('#tplTotal').textContent})})()"""))
        print('aba Projetos 3D:', r); ok = ok and r['cartoes'] == 22
        await b.shot(OUT + 'r36_3d_galeria.png')
        # 7) abre uma caixa: meta com 26×15×20, 5 peças na lista, o visualizador monta 5 planos
        for cid in ('caixa-keroppi', 'caixa-hello-kitty-rosa-palido'):
            r = json.loads(await b.js("""(async()=>{openProject3D('%s');await new Promise(r=>setTimeout(r,1500));return JSON.stringify({titulo:document.querySelector('#pjTitle').textContent,meta:document.querySelector('#pjMeta').textContent,
              pecas:document.querySelectorAll('#pjPieces .pj-piece').length,planos:document.querySelectorAll('#pjStage .box3d canvas.face').length,passos:document.querySelectorAll('#pjSteps li').length})})()""" % cid))
            print('abrir', cid, ':', r)
            ok = ok and '26×15×20' in r['meta'] and '1752' in r['meta'].replace('.', '')
            ok = ok and r['pecas'] == 5 and r['planos'] == 5 and r['passos'] == 3
            await b.shot(OUT + f'r36_3d_{cid}.png')
        # 8) separar as peças (vista explodida) e abrir uma peça no editor
        r = json.loads(await b.js("""(async()=>{const ex=document.querySelector('#pjEx');ex.value=60;ex.dispatchEvent(new Event('input'));document.querySelector('#pjAuto').checked=false;document.querySelector('#pjAuto').dispatchEvent(new Event('change'));
          await new Promise(r=>setTimeout(r,500));document.querySelector('#pjPieces .pj-piece button').click();await new Promise(r=>setTimeout(r,900));
          return JSON.stringify({view:document.body.dataset.view,S:[S.w,S.h],nome:document.querySelector('#projName').value})})()"""))
        print('peça aberta no editor:', r); ok = ok and r.get('view') == 'edit' and r['S'] == [26, 15]
        await b.shot(OUT + 'r36_3d_peca.png')
        er = await b.js("JSON.stringify(window.__erros)")
        print('erros de página:', er); ok = ok and er == '[]'
        print('RESUMO:', 'OK' if ok else 'FALHA')
    finally:
        await b.close() if hasattr(b, 'close') else None
asyncio.run(main())
