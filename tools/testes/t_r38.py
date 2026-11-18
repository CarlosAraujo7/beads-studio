"""Remessas 38 e 39 no site (rode depois do add_templates das duas e do r39_minis.py apply): catálogo (1773 (o catálogo dele de 2026-11-17 01:28) + 8 + 23 + 11 minis = 1815), tela Novos moldes na remessa 38 (8 moldes) e na 39 (23 moldes) NO TAMANHO
ORIGINAL (as placas de cada um, o nº de contas), a categoria nova South Park com os 4 moldes, as 11 versões "(mini)" na aba Pequenos (e fora da tela Novos moldes), o molde de 4 placas (Glaceon) abre no editor
com 68×53 e o Megatron com 42×49; sem erros de página. Os nomes, tamanhos e contas saem dos JSONs de tools/data (final40_120.json e final41_120.json), então o teste vale enquanto esses moldes estiverem no catálogo.
Rodar: python -m http.server 8765 na raiz do projeto e  python -u tools/testes/t_r38.py"""
import asyncio, sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cdp import Browser
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out') + os.sep
DATA = os.path.join(HERE, '..', 'data')
URL = 'http://localhost:8765/index.html?x=r38a'
CATALOGO = 1815


def esperado(path):
    out = {}
    for it in json.load(open(os.path.join(DATA, path), encoding='utf-8')):
        rows = it[2]; w = max(len(r) for r in rows); h = len(rows)
        out[it[0]] = dict(w=w, h=h, contas=sum(c != '.' for r in rows for c in r), placas=-(-w // 50) * -(-h // 50), mini=max(w, h) > 34)
    return out


E38 = esperado('final40_120.json'); E39 = esperado('final41_120.json')
N_MINIS = sum(1 for v in E39.values() if v['mini'])


async def lote(b, n, esp, nome):
    r = json.loads(await b.js("""(()=>{const ids=new Set((((window.REMESSAS||[]).find(r=>r.n===%d)||{}).ids)||[]);const all=decodeTemplates().filter(t=>!t.trashed&&ids.has(t.id));
      return JSON.stringify({n:all.length,copias:all.filter(t=>isCopy(t)).length,emMoldes:all.filter(t=>inPlateTab(t,'1')).length,det:all.map(t=>({nome:t.name,w:t.w,h:t.h,placas:platesOf(t),contas:t.beads,grupo:t.group}))})})()""" % n))
    print('remessa %d (%s):' % (n, nome), {k: v for k, v in r.items() if k != 'det'})
    ok = r['n'] == len(esp) and r['copias'] == 0 and r['emMoldes'] == r['n']
    for d in r['det']:
        e = esp.get(d['nome'])
        bom = bool(e) and (e['w'], e['h'], e['contas'], e['placas']) == (d['w'], d['h'], d['contas'], d['placas'])
        print('   %-52s %3dx%-3d %d placa(s) %4d contas  [%s] %s' % (d['nome'][:52], d['w'], d['h'], d['placas'], d['contas'], d['grupo'], '' if bom else '  <<< DIFERE do JSON'))
        ok = ok and bom
    return ok, r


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
        # 1) os moldes das duas remessas
        o1, r38 = await lote(b, 38, E38, 'South Park, Snoopy, Bulbasaur e os 2 Transformers'); ok = ok and o1
        o2, r39 = await lote(b, 39, E39, 'Eeveelutions, chibis de heróis, Tom e Jerry, rosa…'); ok = ok and o2
        # 2) a categoria South Park (4 moldes) e o ícone dela
        r = json.loads(await b.js("""(()=>{const all=decodeTemplates().filter(t=>!t.trashed&&!isCopy(t));const sp=all.filter(t=>t.cat==='south-park');const c=catList().find(c=>c.id==='south-park');
          return JSON.stringify({n:sp.length,nomes:sp.map(t=>t.name),cat:c?c.name:null,pick:(typeof CAT_MINI_PICK!=='undefined'&&CAT_MINI_PICK['south-park'])?CAT_MINI_PICK['south-park'][0]:null})})()"""))
        print('South Park:', r)
        ok = ok and r['n'] == 4 and r['cat'] == 'South Park' and r['pick'] and r['pick'] in r['nomes']
        # 3) as versões (mini) da remessa 39: estão no catálogo, na aba Pequenos, fora de Moldes e fora da tela Novos moldes
        nomes_mini = [n_ + ' (mini)' for n_, v in E39.items() if v['mini']]
        r = json.loads(await b.js("""(()=>{const want=%s;const all=decodeTemplates().filter(t=>!t.trashed);const m=all.filter(t=>want.includes(t.name));
          return JSON.stringify({n:m.length,ids:m.every(t=>t.id.startsWith('mini30-')),pequenos:m.filter(t=>inPlateTab(t,'p')).length,emMoldes:m.filter(t=>inPlateTab(t,'1')).length,copias:m.filter(t=>isCopy(t)).length,
            lado:Math.max(...m.map(t=>Math.max(t.w,t.h))),cats:[...new Set(m.map(t=>t.group))].sort(),
            naRemessa:(window.REMESSAS||[]).some(r=>(r.ids||[]).some(id=>m.some(t=>t.id===id)))})})()""" % json.dumps(nomes_mini, ensure_ascii=False)))
        print('minis da remessa 39:', r, '(esperado %d)' % N_MINIS)
        ok = ok and r['n'] == N_MINIS and r['ids'] and r['pequenos'] == N_MINIS and r['emMoldes'] == 0 and r['copias'] == N_MINIS and r['lado'] <= 30 and not r['naRemessa']
        # 4) tela Novos moldes nas duas remessas
        for rem, esp in ((38, E38), (39, E39)):
            r = json.loads(await b.js("""(async()=>{document.querySelectorAll('dialog[open]').forEach(d=>d.close());await new Promise(r=>setTimeout(r,400));openNews&&openNews(%d);await new Promise(r=>setTimeout(r,900));return JSON.stringify({batch:tplBatch,cartoes:document.querySelectorAll('#dlgTemplates .tcard').length})})()""" % rem))          # espera o fechar do diálogo anterior: o evento 'close' zera tplBatch (assíncrono) e vence um openNews imediato
            print('novos moldes %d:' % rem, r); ok = ok and r['batch'] == rem and r['cartoes'] == len(esp)
            await b.shot(OUT + 'r%d_news.png' % rem)
        # 5) abrir no editor o molde de 4 placas (Glaceon) e o Megatron
        for nome, wh, placas in (('Glaceon (gráfico)', [68, 53], 4), ('Megatron (Transformers, chibi, foto de peça pronta)', [42, 49], 1)):
            r = json.loads(await b.js("""(async()=>{const t=decodeTemplates().find(x=>!x.trashed&&x.name===%s);if(!t)return JSON.stringify({erro:'molde não achado'});
              document.querySelectorAll('dialog[open]').forEach(d=>d.close());openTpl(t);await new Promise(r=>setTimeout(r,900));return JSON.stringify({nome:t.name,grupo:t.group,view:document.body.dataset.view,S:[S.w,S.h],placas:platesOf({w:S.w,h:S.h})})})()""" % json.dumps(nome, ensure_ascii=False)))
            print('abrir', nome, ':', r); ok = ok and r.get('view') == 'edit' and r.get('S') == wh and r.get('placas') == placas
            await b.shot(OUT + 'r38_%s.png' % ('glaceon' if placas == 4 else 'megatron'))
        er = await b.js("JSON.stringify(window.__erros)")
        print('erros de página:', er); ok = ok and er == '[]'
        print('RESUMO:', 'OK' if ok else 'FALHA')
    finally:
        await b.close() if hasattr(b, 'close') else None
asyncio.run(main())
