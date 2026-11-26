import asyncio, json, sys
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cdp import Browser
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out') + os.sep
URL = 'http://localhost:8765/index.html?x=alias9'


async def main():
    b = Browser(w=1280, h=800)
    await b.start()
    try:
        await b.goto(URL, 2.5)
        await b.js("window.__erros=[];addEventListener('error',e=>window.__erros.push(String(e.message)))")
        print('ALIAS_OF:', await b.js("JSON.stringify(ALIAS_OF)"), '| H12 idx', await b.js("CODE_IDX.H12"), '| A1 idx', await b.js("CODE_IDX.A1"))
        cont = await b.js("document.querySelector('#palMore .palcount').textContent")
        print('contador "Todas as cores":', cont)
        assert cont == '144', 'o contador de Todas as cores tem que ser 144 (as 120 do kit + 24 translúcidas, com o B12 e o H12)'
        print('molde:', await b.js("""(async()=>{const all=decodeTemplates();const t=all.find(t=>/^Kirby/.test(t.name)&&t.w<=50&&t.h<=50);openTpl(t);await new Promise(r=>setTimeout(r,500));return t.name+' '+t.w+'x'+t.h})()"""))
        # 1) menu Todas as cores: COM H12 (voltou em 2026-11-13, pedido dele) e COM B12 (voltou em 2026-11-26: o adesivo da bandeja nova provou que existe)
        r = await b.js("""(async()=>{document.getElementById('palMore').click();await new Promise(r=>setTimeout(r,300));
          const bt=[...document.querySelectorAll('#palBody .hexbtn')];const cods=bt.map(x=>PALETTE[x.dataset.i-1].code);
          const q=document.getElementById('palSearch');q.value='H12';q.dispatchEvent(new Event('input',{bubbles:true}));await new Promise(r=>setTimeout(r,150));
          const vis=[...document.querySelectorAll('#palBody .hexbtn')].filter(x=>!x.hidden).map(x=>PALETTE[x.dataset.i-1].code);
          q.value='';q.dispatchEvent(new Event('input',{bubbles:true}));
          return JSON.stringify({n:bt.length,temH12:cods.includes('H12'),temB12:cods.includes('B12'),temA1:cods.includes('A1'),buscaH12:vis,vazio:!document.getElementById('palEmpty').hidden})})()""")
        print('menu:', r)
        rm = json.loads(r); assert rm['temH12'] and 'H12' in rm['buscaH12'] and rm['temB12'] and rm['n'] == 144, 'o H12 e o B12 tem que aparecer em Todas as cores (144 botoes)'
        # 2) parecidas com A1 e com H12
        r = await b.js("""JSON.stringify({deA1:similarTo(CODE_IDX.A1,10).map(x=>PALETTE[x.v-1].code),deH12:similarTo(CODE_IDX.H12,6).map(x=>PALETTE[x.v-1].code)})""")
        print('similarTo:', r)
        await b.js("closePalPop()")
        # 3) Ajustes: trocar/por
        r = await b.js("""(async()=>{document.querySelector('#tabsCreate button[data-tab=project]').click();await new Promise(r=>setTimeout(r,200));
          const f=[...document.getElementById('repFrom').options].map(o=>o.textContent),t=[...document.getElementById('repTo').options].map(o=>o.textContent);
          return JSON.stringify({de:f.length,para:t.length,deH12:f.find(x=>x.startsWith('H12')),paraH12:t.find(x=>x.startsWith('H12'))||null,deB12:f.find(x=>x.startsWith('B12'))||null,paraB12:t.find(x=>x.startsWith('B12'))||null})})()""")
        print('trocar/por:', r)
        rt = json.loads(r); assert rt['paraH12'] and '= A1' in rt['paraH12'] and rt['para'] == rt['de'] == 144, 'o H12 tem que ser destino da troca, com a nota (= A1), e as duas listas tem as 144 cores'
        assert rt['deB12'] and rt['paraB12'] and '(=' not in rt['deB12'] and '(=' not in rt['paraB12'], 'o B12 tem que estar nas duas listas, sem nota de apelido'
        # 4) desenho com contas H12 (como num desenho salvo antigo): linha da lista avisa
        r = await b.js("""(async()=>{document.querySelector('#tabsCreate button[data-tab=counts]').click();
          const h=CODE_IDX.H12;let k=0;for(let i=0;i<S.grid.length&&k<5;i++)if(S.grid[i]){S.grid[i]=h;k++}
          recount();renderCounts();await new Promise(r=>setTimeout(r,200));
          const row=document.querySelector('#countList .crow[data-v="'+h+'"]');
          return JSON.stringify({linha:row?row.innerText.replace(/\\s+/g,' '):null})})()""")
        print('lista:', r)
        await b.shot(OUT + 'alias_ui_lista.png')
        # 5) Ajustar cores
        r = await b.js("""(async()=>{openColors();await new Promise(r=>setTimeout(r,300));const box=document.getElementById('colList');
          const row=[...box.children].find(x=>/H12/.test(x.innerText));return JSON.stringify({h12:row?row.innerText.replace(/\\s+/g,' '):null,n:box.children.length})})()""")
        print('ajustar cores:', r)
        await b.shot(OUT + 'alias_ui_ajustar.png')
        # 6) B12 (2026-11-11 a 2026-11-26 foi apelido da B8; o adesivo da bandeja nova provou que existe): conta NORMAL, sem texto de apelido, nao e "a mesma conta" da B8,
        #    aparece como parecida da B8 e o importador de imagem pode escolhe-la (so o H12 fica fora)
        r = await b.js("""(async()=>{document.querySelector('#tabsCreate button[data-tab=counts]').click();
          const q=CODE_IDX.B12;let k=0;for(let i=0;i<S.grid.length&&k<5;i++)if(S.grid[i]&&S.grid[i]!==CODE_IDX.H12){S.grid[i]=q;k++}
          recount();renderCounts();await new Promise(r=>setTimeout(r,200));
          const row=document.querySelector('#countList .crow[data-v="'+q+'"]');
          openColors();await new Promise(r=>setTimeout(r,300));const lin=[...document.getElementById('colList').children].find(x=>/B12/.test(x.innerText));
          return JSON.stringify({aliasB12:ALIAS_OF.B12||null,linha:row?row.innerText.replace(/\\s+/g,' '):null,ajustar:lin?lin.innerText.replace(/\\s+/g,' '):null,dica:lin&&lin.querySelector('[title^="Esse c"]')?true:false,
            aliasCodes:ALIAS_CODES,noPickB12:noPick('B12'),mesma:sameBead(CODE_IDX.B12,CODE_IDX.B8),deB8:similarTo(CODE_IDX.B8,200).map(x=>PALETTE[x.v-1].code),deB12:similarTo(CODE_IDX.B12,200).map(x=>PALETTE[x.v-1].code),
            h1:CODE_IDX.H1,d8:CODE_IDX.D8})})()""")
        print('B12:', r)
        rr = json.loads(r)
        assert rr['aliasB12'] is None and rr['linha'] and 'não existe' not in rr['linha'] and 'mesma conta' not in rr['linha'] and not rr['dica'] and 'B12' not in rr['aliasCodes'], 'B12 tem que ser uma conta normal'
        assert rr['noPickB12'] is False and rr['mesma'] is False, 'B12 nao pode ser tratada como a mesma conta da B8'
        assert 'B12' in rr['deB8'] and 'B8' in rr['deB12'] and 'B12' not in rr['deB12'], 'B12 e B8 tem que poder ser substitutas uma da outra (nenhuma das duas fica fora da lista de parecidas)'
        print('erros de página:', await b.js("JSON.stringify(window.__erros)"))
    finally:
        await b.close()

asyncio.run(main())
