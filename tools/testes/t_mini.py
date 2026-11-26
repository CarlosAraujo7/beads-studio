"""Aba Pequenos da galeria (2026-11-10; CLAUDE.md §7.62): conferências por JS no Chrome headless. (A aba "Sem preto" e as cópias "(sem preto)" foram REMOVIDAS no mesmo dia, a pedido do dono: o teste confere que sumiram.)
Precisa de um servidor em http://localhost:8765 cujo templates.js já tenha as cópias "mini30-…" (no catálogo de verdade, ou numa cópia de teste).
  python -u tools/testes/t_mini.py
O que confere: as 3 abas (Moldes, Pequenos, Projetos 3D) e as contagens; nenhuma cópia "sempreto-" no catálogo e nenhum resto da aba Sem preto; Moldes sem as cópias; Pequenos com os pequenos naturais
(Kurama, Winx) e os minis; tela inicial, busca e Surpreenda-me sem cópias; molde mini abre no editor e o Voltar volta para a mesma aba; selo de versões; ordem do catálogo (cópia logo depois do molde de origem)."""
import asyncio, sys, json
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t_home2 import B2
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out') + os.sep
ok_all = []


def check(name, cond, extra=''):
    ok_all.append(bool(cond))
    print(('OK   ' if cond else 'FALHA'), name, extra)


async def main():
    b = B2(w=1280, h=900, port=9360)
    await b.start()
    try:
        await b.send('Log.enable')
        await b.goto('http://localhost:8765/index.html?x=mini', 4.5)
        await b.js("window.confirm=()=>true;try{localStorage.setItem('beadstudio.plates','1')}catch(e){}")
        r = json.loads(await b.js("""JSON.stringify({n:window.TEMPLATES.length, minis:window.TEMPLATES.filter(t=>t.id.startsWith('mini30-')).length,
          nb:window.TEMPLATES.filter(t=>t.id.startsWith('sempreto-')).length, nm:window.TEMPLATES.filter(t=>!t.id.startsWith('mini30-')&&!t.id.startsWith('sempreto-')).length})"""))
        print('   catálogo:', r)
        check('o catálogo de teste tem minis e nenhuma versão "(sem preto)"', r['minis'] > 100 and r['nb'] == 0, str(r))
        nm = r['nm']
        resto = await b.js("(typeof isNoBlack)+'|'+(typeof hasBlack)+'|'+(typeof BLACK_IDX)+'|'+JSON.stringify(PLATE_TABS)")
        check('o código da aba Sem preto saiu do app', resto == 'undefined|undefined|undefined|["1","p","d"]', str(resto))

        # ---- tela inicial: nada de cópias
        h = json.loads(await b.js("""JSON.stringify({desc:document.getElementById('hTplsD').textContent,
          nov:[...document.querySelectorAll('#homeNewRow .tile')].map(e=>e.dataset.id),
          vit:[...document.querySelectorAll('#homeTrack .hm')].length})"""))
        digits = int(''.join(c for c in h['desc'].split(' moldes')[0] if c.isdigit()) or 0)
        check('tela inicial conta só os moldes de verdade', digits == nm, f"{h['desc']} (esperado {nm})")
        check('Novidades sem cópias', h['nov'] and not any(i.startswith('mini30-') for i in h['nov']), str(h['nov'][:3]))
        await b.js("""(()=>{const i=document.getElementById('homeSearch');i.value='kurama';i.dispatchEvent(new Event('input',{bubbles:true}));return 1})()""")
        await asyncio.sleep(0.6)
        res = json.loads(await b.js("JSON.stringify([...document.querySelectorAll('#homeFoundGrid .tile')].map(e=>e.dataset.id))"))
        check('busca da tela inicial sem cópias', res and not any(i.startswith('mini30-') for i in res), str(res))
        await b.js("(()=>{const i=document.getElementById('homeSearch');i.value='';i.dispatchEvent(new Event('input',{bubbles:true}))})()", 0.4)
        pool = await b.js("homePool(decodeTemplates().filter(t=>!t.trashed)).every(t=>!isCopy(t))")
        check('Surpreenda-me e molde do dia só sorteiam moldes de verdade', pool)

        # ---- galeria: abas
        await b.js("openGallery()", 1.2)
        tabs = json.loads(await b.js("JSON.stringify([...document.querySelectorAll('#tplPlates .ptab')].map(e=>({k:e.dataset.p,t:e.querySelector('span:not(.plate-grid)').textContent,n:+e.querySelector('small').textContent.replace(/\\D/g,'')})))"))
        print('   abas:', tabs)
        labels = [t['t'] for t in tabs]
        check('as 3 abas (sem a Sem preto)', labels == ['Moldes', 'Pequenos', 'Projetos 3D'], str(labels))
        cnt = {t['k']: t['n'] for t in tabs}
        check('aba Moldes conta só os moldes de verdade', cnt['1'] == nm, f"{cnt['1']} (esperado {nm})")
        check('Pequenos tem centenas de moldes', cnt['p'] > 500, str(cnt))
        names1 = json.loads(await b.js("JSON.stringify(tplShownIds.filter(i=>i.startsWith('mini30-')).length)"))
        check('aba Moldes não mostra cópias', names1 == 0, str(names1))

        # ---- Pequenos
        await b.js("setPlates('p')", 1.2)
        d = json.loads(await b.js("""JSON.stringify((()=>{const all=decodeTemplates(),by=new Map(all.map(t=>[t.id,t]));const ids=tplShownIds,ts=ids.map(i=>by.get(i));
          return {n:ids.length,mini:ts.filter(isMini).length,
            grandeNatural:ts.filter(t=>!isMini(t)&&Math.max(t.w,t.h)>SMALL_NAT).length,
            maxMini:Math.max(...ts.filter(isMini).map(t=>Math.max(t.w,t.h))),
            kurama:ts.some(t=>t.name==='Kurama (Raposa de Nove Caudas)'),winx:ts.filter(t=>t.cat==='winx-club').length}})())"""))
        print('   Pequenos:', d)
        check('Pequenos: minis e pequenos naturais, sem molde grande', d['mini'] > 150 and d['grandeNatural'] == 0, str(d))          # ele apagou 332 minis em 2026-11-19 (restam 194): o limite era 300
        check('Pequenos: os minis têm até ~30 contas de lado', d['maxMini'] <= 31, str(d['maxMini']))
        check('Pequenos mostra o Kurama (Raposa de Nove Caudas) e as Winx', d['kurama'] and d['winx'] >= 9, str(d))

        # ---- a aba salva (beadstudio.plates = 's') de quem usava a Sem preto volta para Moldes
        await b.js("try{localStorage.setItem('beadstudio.plates','s')}catch(e){}")
        await b.goto('http://localhost:8765/index.html?x=mini2', 3.5)
        await b.js("openGallery()", 1.2)
        ab = await b.js("tplPlates")
        check('aba antiga "s" guardada no navegador cai em Moldes', ab == '1', str(ab))

        # ---- abrir um mini pela galeria e o Voltar volta para a aba Pequenos
        await b.js("setPlates('p')", 1.0)
        mid = await b.js("tplShownIds.find(i=>i.startsWith('mini30-'))")
        await b.js(f"document.querySelector('[data-id=\"{mid}\"] .tmain, .mini[data-id=\"{mid}\"]').click()", 1.0)
        v = json.loads(await b.js("JSON.stringify({view:document.body.dataset.view,tpl:S.tpl&&S.tpl.id,w:S.w,h:S.h,name:document.getElementById('projName')?document.getElementById('projName').textContent:''})"))
        check('mini abre no editor, com até ~30 contas', v['view'] == 'edit' and v['tpl'] == mid and max(v['w'], v['h']) <= 31, str(v))
        await b.js("document.getElementById('btnBack').click()", 1.2)
        v = json.loads(await b.js("JSON.stringify({view:document.body.dataset.view,open:document.getElementById('dlgTemplates').open,tab:tplPlates})"))
        check('Voltar traz a galeria na aba Pequenos', v['open'] and v['tab'] == 'p', str(v))

        # ---- selo de versões: na aba Pequenos o mini compara com o grande (e o diálogo mostra os dois); na aba Moldes não há selo por causa de cópias
        await b.js("setTplView('list')", 1.2)
        vb = json.loads(await b.js("""JSON.stringify((()=>{const m=[...document.querySelectorAll('.tcard[data-id^="mini30-"]')];return {minis:m.length,comSelo:m.filter(e=>e.querySelector('.tver')).length}})())"""))
        print('   selos nos minis da aba Pequenos (Lista):', vb)
        check('Pequenos: os minis têm o selo de versões (o molde grande de origem)', vb['minis'] > 100 and vb['comSelo'] >= vb['minis'] * 0.9, str(vb))
        # escolhe um mini cujo molde grande ainda existe (ele pode ter excluído o original e guardado só o mini)
        await b.js("""(()=>{const ok=new Set(decodeTemplates().filter(t=>!t.trashed).map(t=>t.id));
          const el=[...document.querySelectorAll('.tcard[data-id^="mini30-"]')].find(e=>e.querySelector('.tver')&&ok.has(e.dataset.id.slice(7)));el.querySelector('.tver').click()})()""", 0.8)
        dv = json.loads(await b.js("JSON.stringify({open:document.getElementById('dlgVersions').open,cards:[...document.querySelectorAll('#verGrid .vcard b')].map(e=>e.textContent)})"))
        check('o selo abre as versões: o molde grande e o mini lado a lado', dv['open'] and len(dv['cards']) >= 2 and any(c.endswith('(mini)') for c in dv['cards']) and any(not c.endswith('(mini)') for c in dv['cards']), str(dv))
        await b.js("document.getElementById('dlgVersions').close()", 0.3)
        await b.js("setPlates('1')", 1.0)
        vb2 = json.loads(await b.js("JSON.stringify({selos:[...document.querySelectorAll('.tcard')].filter(e=>e.querySelector('.tver')).length})"))
        sem = json.loads(await b.js("""JSON.stringify((()=>{const m=new Map();decodeTemplates().filter(t=>!t.trashed&&!isCopy(t)).forEach(t=>{const k=baseName(t.name);m.set(k,(m.get(k)||0)+1)});let n=0;m.forEach(v=>{if(v>1)n+=v});return {esperado:n}})())"""))
        check('aba Moldes: selos de versão só por versões reais (sem contar as cópias)', vb2['selos'] <= sem['esperado'], f"{vb2} {sem}")

        # ---- ordem do catálogo na aba Pequenos: dentro de cada categoria a cópia vem na ordem do molde de que saiu
        await b.js("setPlates('p')", 1.0)
        o = json.loads(await b.js("""JSON.stringify((()=>{const all=decodeTemplates(),ix=new Map(all.map((t,i)=>[t.id,i])),by=new Map(all.map(t=>[t.id,t]));
          const k=t=>{if(!isCopy(t))return ix.get(t.id);const r=t.id.replace(/^mini30-/,'');return (ix.has(r)?ix.get(r):ix.get(t.id))+.5};
          const last={};let bad=0,n=0;tplShownIds.forEach(id=>{const t=by.get(id),c=t.cat;n++;const v=k(t);if(last[c]!=null&&v<last[c])bad++;last[c]=v});return {n,bad}})())"""))
        check('aba Pequenos: ordem do catálogo (cópia na ordem do molde de origem, dentro de cada categoria)', o['n'] > 500 and o['bad'] == 0, str(o))

        # ---- erros de página
        p = b.problems()
        check('sem erros de página', not [x for x in p if 'favicon' not in x], str(p[:4]))
        await b.shot(OUT + 'mini_pequenos.png')
    finally:
        await b.close() if hasattr(b, 'close') else None
        try: b.proc.terminate()
        except Exception: pass
    print('RESUMO:', sum(ok_all), '/', len(ok_all))


asyncio.run(main())
