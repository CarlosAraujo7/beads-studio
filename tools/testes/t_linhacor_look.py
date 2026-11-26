"""Capturas da Montar "Linha por linha com uma cor" para OLHAR (pedido do dono, 2026-11-20: "montar por linha e com cores específicas").
Grava em tools/out/: linhacor_look_<cena>.png (tela inteira) e linhacor_look_<cena>_zoom.png (recorte ampliado em volta das linhas atuais).
Cenas: pixel e contas (2 linhas por vez, a cor mais numerosa, com as 2 primeiras linhas marcadas), escuro, lista de cores (claro e escuro), 1 linha por vez e o celular (390 px).
Rodar: python -m http.server 8765 na raiz do projeto e  python -u tools/testes/t_linhacor_look.py"""
import asyncio, sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cdp import Browser
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out') + os.sep
URL = 'http://localhost:8765/index.html?x=linhacorlook'


def crop(path, box, k=2):
    img = Image.open(path)
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    c = img.crop((max(0, x0), max(0, y0), min(img.width, x1), min(img.height, y1)))
    c.resize((c.width * k, c.height * k), Image.NEAREST).save(path.replace('.png', '_zoom.png'))


async def main():
    b = Browser(port=9349, w=1280, h=900)
    await b.start()
    try:
        await b.goto(URL, 2.5)
        await b.js("window.__erros=[];addEventListener('error',e=>window.__erros.push(String(e.message)));window.confirm=()=>true;applyTheme('light')")
        r = await b.js("""(async()=>{const t=decodeTemplates().filter(t=>!t.trashed&&t.w<=50&&t.h<=50&&t.grid.filter(Boolean).length>=300).map(t=>[new Set(t.grid.filter(Boolean)).size,t]).sort((a,b)=>b[0]-a[0])[0][1];openTpl(t);await new Promise(r=>setTimeout(r,500));
            setMode('assemble');await new Promise(r=>setTimeout(r,400));S.done.fill(0);asmChanged();return t.name+' '+t.w+'x'+t.h})()""")
        print('molde:', r)
        # a Montar recém-aberta: começa na linha de BASE (a de baixo), com a caixa "Montar de baixo para cima" no cabeçalho do painel
        await b.js("setAsmSpan(2);S.done.fill(0);asmChanged();S.style='pixel';$$('#styleSeg button').forEach(x=>x.classList.toggle('on',x.dataset.style===S.style));zoomAt(18);S.asm.fresh=true;setMode('create');setMode('assemble');requestDraw();scrollToRow()", 1.2)
        p = OUT + 'linhacor_look_base.png'
        await b.shot(p)
        box = json.loads(await b.js("JSON.stringify((()=>{const rc=cv.getBoundingClientRect(),cs=S.zoom,y=S.asm.row;return [rc.left,rc.top+RULER+(y-6)*cs,rc.left+Math.min(rc.width,700),rc.top+RULER+(y+rowSpanLen(y)+2)*cs]})())"))
        crop(p, box)
        print('abre na linha', await b.js("S.asm.row+1"), 'de', await b.js("S.h"), '| sentido de baixo para cima:', await b.js("S.asm.up"))
        top = "(()=>{const o=[];for(let v=1;v<=NCOL;v++)if(counts[v])o.push(v);return o.sort((a,b)=>counts[b]-counts[a])[0]})()"
        # um pouco de progresso: as 3 primeiras linhas da cor já colocadas, para ver o "meio apagado / cheio"
        # (a montagem começa pela BASE e sobe: as 4 linhas mais baixas com a cor já estão colocadas e a passada está no grupo seguinte, mais acima)
        prep = f"""(()=>{{const c={top};S.done.fill(0);const tops=[];for(let y=S.h-1;y>=0;y--)for(let x=0;x<S.w;x++)if(S.grid[y*S.w+x]===c&&tops.indexOf(y)<0)tops.push(y);
          for(const y of tops.slice(0,4))for(let x=0;x<S.w;x++)if(S.grid[y*S.w+x]===c)S.done[y*S.w+x]=1;asmChanged();setAsmSpan(2);setFcol(c);
          renderAssemble();requestDraw();return c}})()"""
        for style in ('pixel', 'bead'):
            tag = 'pixel' if style == 'pixel' else 'contas'
            await b.js(f"S.style='{style}';$$('#styleSeg button').forEach(x=>x.classList.toggle('on',x.dataset.style===S.style));zoomAt(18)", 0.4)
            await b.js(prep, 0.6)
            await b.js("scrollToRow()", 1.0)
            p = OUT + f'linhacor_look_{tag}.png'
            await b.shot(p)
            box = json.loads(await b.js("JSON.stringify((()=>{const rc=cv.getBoundingClientRect(),cs=S.zoom,y=S.asm.row;return [rc.left,rc.top+RULER+(y-5)*cs,rc.left+Math.min(rc.width,700),rc.top+RULER+(y+rowSpanLen(y)+5)*cs]})())"))
            crop(p, box)
            if style == 'pixel':
                await b.js("applyTheme('dark')", 0.7)
                p = OUT + 'linhacor_look_escuro.png'
                await b.shot(p)
                crop(p, box)
                await b.js("document.querySelector('#fcBtn').click()", 0.5)
                await b.shot(OUT + 'linhacor_look_lista_escuro.png')
                await b.js("closeFcPop();applyTheme('light')", 0.5)
                await b.js("document.querySelector('#fcBtn').click()", 0.5)
                await b.shot(OUT + 'linhacor_look_lista.png')
                await b.js("closeFcPop()", 0.3)
        # 1 linha por vez
        await b.js("setAsmSpan(1)", 0.6)
        await b.shot(OUT + 'linhacor_look_1linha.png')
        # celular
        await b.viewport(390, 844, 2, mobile=True)
        await b.goto(URL, 2.5)
        await b.js("window.__erros=[];addEventListener('error',e=>window.__erros.push(String(e.message)));window.confirm=()=>true;applyTheme('light')")
        await b.js("""(async()=>{const t=decodeTemplates().filter(t=>!t.trashed&&t.w<=50&&t.h<=50&&t.grid.filter(Boolean).length>=300).map(t=>[new Set(t.grid.filter(Boolean)).size,t]).sort((a,b)=>b[0]-a[0])[0][1];openTpl(t);await new Promise(r=>setTimeout(r,500));
            setMode('assemble');await new Promise(r=>setTimeout(r,400));S.done.fill(0);asmChanged()})()""")
        await b.js(prep, 0.8)
        await b.js("(()=>{const n=document.querySelector('#asmNav');n.scrollIntoView({block:'start'})})()", 0.6)
        await b.shot(OUT + 'linhacor_look_celular.png')
        await b.js("document.querySelector('#fcBtn').click()", 0.6)
        await b.shot(OUT + 'linhacor_look_celular_lista.png')
        print('largura da página (sem rolagem lateral):', await b.js("document.documentElement.scrollWidth+' x '+innerWidth"))
        print('erros de página:', await b.js("JSON.stringify(window.__erros)"))
    finally:
        await b.close()

asyncio.run(main())
