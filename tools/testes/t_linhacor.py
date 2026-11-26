"""Montar, "Linha por linha": passadas de UMA COR e começar pela BASE — pedidos do dono, 2026-11-20:
  (1) "montar por linha e com cores específicas: eu vou montando só os pretos de cada linha primeiro e, depois de passar o desenho todo, escolho outra cor e passo todas as linhas de novo"
      (de preferência com 2 linhas por vez);
  (2) "está restringindo a começar montando de cima o molde, mas eu gosto de começar e montar a partir da base do molde".
Confere com o MOUSE e o TECLADO de verdade:
  * sem cor escolhida e com o sentido de antes (de cima para baixo), nada mudou: a lista, a faixa, o resumo e os botões saem IGUAIS aos do index.html de antes (cópia em tools/backups/index-pre-linha-cor.html);
  * por padrão a montagem COMEÇA PELA BASE e SOBE: a Montar abre na linha de baixo, "Próxima linha" e a tecla → vão para cima, ← volta, ↑ ↓ andam sempre para cima e para baixo na tela;
    um desenho com progresso abre na 1ª linha que ainda falta; um desenho novo (também com a Montar aberta) abre na base; voltar do Criar sem trocar de desenho continua na mesma linha;
  * a fileira "Cor:" e os botões de baixo ficam parados em todos os estados (regra 4.11), incluindo a caixa "Montar de baixo para cima";
  * a lista de cores abre/fecha (clique, Esc, fora, Fechar), segue a ordem de "Cor por cor" e o teclado dela não troca de linha nem marca contas por trás;
  * com uma cor: a lista, o resumo e a faixa só têm as contas dela; o desenho destaca só as dela (anel nas linhas atuais, meio apagadas nas outras, resto fraco);
    Marcar, espaço, clique e arrastar só marcam as dela; as setas e "Próxima linha" pulam as linhas que não têm mais a cor (conferido contra um cálculo independente);
  * cada passada COMEÇA PELA BASE (o grupo mais baixo que ainda tem a cor), mesmo que a tela estivesse no alto; uma passada inteira (2 linhas por vez) visita os grupos de baixo para cima, todas as
    contas da cor ficam marcadas e NENHUMA outra; o botão vira "Próxima cor" e começa a passada da seguinte (mesma ordem de "Cor por cor"), de novo pela base; o quadro diz quantas linhas pular;
  * a caixa "Montar de baixo para cima": desligada, a montagem começa no alto e desce (botão, → e passadas); a escolha fica lembrada ao recarregar; nada colocado ainda = vai para o novo começo,
    com contas colocadas = fica onde está; na "Cor por cor" a caixa aparece ligada e travada;
  * número de linha digitado sem a cor, trocar 1 ↔ 2 linhas, voltar a "Todas as cores", ir a "Cor por cor" e voltar, a cor sumir do desenho, altura ímpar, sem erros.
Rodar: python -m http.server 8765 na raiz do projeto e  python -u tools/testes/t_linhacor.py  (precisa do Chrome; ver cdp.py)"""
import asyncio, sys, json, os, re, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cdp import Browser
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
OUT = os.path.join(ROOT, 'tools', 'out') + os.sep
OLD_SRC = os.path.join(ROOT, 'tools', 'backups', 'index-pre-linha-cor.html')
OLD_NAME = 'index-old-linhacor.html'
URL = 'http://localhost:8765/index.html?x=linhacor4'
URL_OLD = 'http://localhost:8765/' + OLD_NAME + '?x=1'

# cálculo INDEPENDENTE do app (grupos de linhas, contas pendentes, ordem das cores) para conferir o que a tela faz
HELP_JS = r"""window.__t={
  groups(){const h=S.h,a=[];if(S.asm.span!==2){for(let y=0;y<h;y++)a.push([y])}else{for(let y=h-1;y>=0;y-=2)a.unshift(y-1>=0?[y-1,y]:[y])}return a},
  has(rows,fc,pend){for(const y of rows)for(let x=0;x<S.w;x++){const i=y*S.w+x,v=S.grid[i];if(v&&(!fc||v===fc)&&(!pend||!S.done[i]))return true}return false},
  pending(rows,fc){let n=0;for(const y of rows)for(let x=0;x<S.w;x++){const i=y*S.w+x;if(S.grid[i]===fc&&!S.done[i])n++}return n},
  pendTops(fc){return this.groups().filter(g=>this.has(g,fc,true)).map(g=>g[0])},
  anyTops(fc){return this.groups().filter(g=>this.has(g,fc,false)).map(g=>g[0])},
  withBeads(){return this.groups().filter(g=>this.has(g,0,false)).map(g=>g[0])},
  pendAny(){return this.groups().filter(g=>this.has(g,0,true)).map(g=>g[0])},
  order(){const l=[];for(let v=1;v<=NCOL;v++)if(counts[v])l.push(v);return l.sort((a,b)=>counts[b]-counts[a]||a-b)},
  nearest(from,tops){let best=-1,bd=1e9;for(const g of tops){const d=Math.abs(g-from);if(d<bd||(d===bd&&g>best)){bd=d;best=g}}return best},
  doneBy(){const o={};for(let i=0;i<S.grid.length;i++)if(S.done[i]&&S.grid[i])o[S.grid[i]]=(o[S.grid[i]]||0)+1;return o}
}"""

RECTS = r"""(sels=>{let e=document.querySelector('#asmNav');while(e){if(e.scrollTop)e.scrollTop=0;e=e.parentElement}
  const o={};for(const s of sels){const q=document.querySelector(s);if(!q){o[s]=null;continue}const r=q.getBoundingClientRect();o[s]=[Math.round(r.x*10)/10,Math.round(r.y*10)/10,Math.round(r.width*10)/10,Math.round(r.height*10)/10]}return JSON.stringify(o)})"""
NAVSELS = ['#asmUp', '#asmNav', '#spanSeg', '#fcBtn', '#rPrev', '#rNum', '#rNext', '#rAll', '#rNext2', '#asmNav .spanrow']

STATE = r"""(()=>{const fc=asmFc(),g=S.asm.row,rows=groupRows(g),q=s=>document.querySelector(s);
  return JSON.stringify({fc,fcol:S.asm.fcol,row:g,span:S.asm.span,rows,from:S.asm.from,view:S.asm.view,up:S.asm.up,fresh:S.asm.fresh,
    pendHere:fc?__t.pending(rows,fc):-1,
    btn:(q('#fcBtn')||{}).innerText||null,btnExp:(q('#fcBtn')||{}).getAttribute?q('#fcBtn').getAttribute('aria-expanded'):null,
    all:q('#rAll')?q('#rAll').textContent.trim():null,next2:q('#rNext2')?q('#rNext2').textContent.trim():null,next2Dis:q('#rNext2')?q('#rNext2').disabled:null,next2Prim:q('#rNext2')?q('#rNext2').classList.contains('primary'):null,
    next2Title:q('#rNext2')?q('#rNext2').title:null,prevTitle:q('#rPrev')?q('#rPrev').title:null,downTitle:q('#rNext')?q('#rNext').title:null,
    prevDis:q('#rPrev')?q('#rPrev').disabled:null,nextDis:q('#rNext')?q('#rNext').disabled:null,
    chk:q('#asmUp')?q('#asmUp').checked:null,chkDis:q('#asmUp')?q('#asmUp').disabled:null,ls:localStorage.getItem('beadstudio.asmdir'),
    last:!!q('.alertbox.good'),
    runs:[...document.querySelectorAll('#runs .run')].map(r=>r.querySelector('.sw').textContent.trim()),
    tk:[...document.querySelectorAll('.take .tk')].map(r=>r.innerText.replace(/\s+/g,' ').trim()),
    pass:q('.fcpass')?q('.fcpass').innerText.replace(/\s+/g,' '):null,
    popHidden:q('#fcPop').hidden,hint:q('#hint').textContent,done:doneTotal,doneBy:__t.doneBy()})})()"""

# o que o painel mostra a cada passo, para comparar com o index.html de antes (o texto das dicas mudou; a lista, a faixa, o resumo e o estado dos botões não)
PANEL = r"""JSON.stringify({row:S.asm.row,runs:(document.querySelector('#runs')||{}).innerHTML,take:(document.querySelector('.take')||{}).innerHTML||'',
  note:(document.querySelector('#asmBody .note')||{}).innerHTML,alert:(document.querySelector('.alertbox')||{}).textContent||'',strip:document.querySelector('#rowStrip').toDataURL(),
  nav:['#rPrev','#rNext','#rNext2','#rAll'].map(s=>{const q=document.querySelector(s);return q?[q.disabled,q.classList.contains('primary'),q.textContent.trim().replace(/\s+/g,' ')]:null}),
  num:(document.querySelector('#rNum')||{}).value,mid:(document.querySelector('.rownav .mid')||{}).textContent})"""


async def main():
    b = Browser(port=9347, w=1280, h=900)
    await b.start()
    ok = True
    def check(cond, msg):
        nonlocal ok
        ok = ok and bool(cond); print('OK   ' if cond else 'FALHA', msg)
    async def st(): return json.loads(await b.js(STATE))
    async def mouse(x, y, t='left_click'):
        for tp in ('mouseMoved', 'mousePressed', 'mouseReleased'):
            await b.send('Input.dispatchMouseEvent', type=tp, x=x, y=y, button='left' if tp != 'mouseMoved' else 'none', buttons=1 if tp == 'mousePressed' else 0, clickCount=1 if tp != 'mouseMoved' else 0)
            await asyncio.sleep(0.04)
        await asyncio.sleep(0.25)
    async def center(sel):
        return json.loads(await b.js(f"JSON.stringify((()=>{{const r=document.querySelector(\"{sel}\").getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]}})())"))
    async def click(sel):
        await mouse(*(await center(sel)))
    async def key(k, code, vk):
        await b.send('Input.dispatchKeyEvent', type='keyDown', key=k, code=code, windowsVirtualKeyCode=vk)
        await b.send('Input.dispatchKeyEvent', type='keyUp', key=k, code=code, windowsVirtualKeyCode=vk)
        await asyncio.sleep(0.3)
    async def space(): await key(' ', 'Space', 32)
    async def down(): await key('ArrowDown', 'ArrowDown', 40)
    async def up(): await key('ArrowUp', 'ArrowUp', 38)
    async def right(): await key('ArrowRight', 'ArrowRight', 39)
    async def left(): await key('ArrowLeft', 'ArrowLeft', 37)
    async def esc(): await key('Escape', 'Escape', 27)
    async def rects(): return json.loads(await b.js(RECTS + '(%s)' % json.dumps(NAVSELS)))
    async def bead_xy(i):      # posição (px da janela) da conta i na placa, rolando a tela se preciso; None se não estiver à vista
        await b.js(f"(()=>{{const i={i},cs=S.zoom,y=(i/S.w|0),x=mx(i%S.w),T=stage.scrollTop,L=stage.scrollLeft;const ty=RULER+y*cs,tx=RULER+x*cs;if(ty<T+30||ty>T+stage.clientHeight-60)stage.scrollTop=ty-stage.clientHeight/2;if(tx<L+30||tx>L+stage.clientWidth-60)stage.scrollLeft=tx-stage.clientWidth/2}})()")
        await asyncio.sleep(0.35)
        p = json.loads(await b.js(f"JSON.stringify((()=>{{const i={i},cs=S.zoom,rc=cv.getBoundingClientRect(),x=rc.left+RULER+mx(i%S.w)*cs+cs/2,y=rc.top+RULER+(i/S.w|0)*cs+cs/2;return [x,y,(document.elementFromPoint(x,y)||{{}}).id]}})())"))
        return p if p[2] == 'cv' else None
    async def panel_top():      # o painel da Montar rolado até o alto (a caixa de sentido fica no cabeçalho)
        await b.js("(()=>{let e=document.querySelector('#asmUp');while(e){if(e.scrollTop)e.scrollTop=0;e=e.parentElement}})()", 0.15)
    errs0 = "window.__erros=[];addEventListener('error',e=>window.__erros.push(String(e.message)));window.confirm=()=>true"
    pick = """(async()=>{const t=decodeTemplates().filter(t=>!t.trashed&&t.w<=50&&t.h<=50&&t.grid.filter(Boolean).length>=300).map(t=>[new Set(t.grid.filter(Boolean)).size,t]).sort((a,b)=>b[0]-a[0])[0][1];openTpl(t);await new Promise(r=>setTimeout(r,500));
        setMode('assemble');await new Promise(r=>setTimeout(r,400));S.done.fill(0);asmChanged();zoomAt(14);return t.id+'|'+t.name+' '+t.w+'x'+t.h+' cores:'+usedColors})()"""
    async def fresh_page(span=2):
        await b.goto(URL, 2.5)
        await b.js(errs0); await b.js(HELP_JS)
        r = await b.js(pick)
        await b.js(f"setAsmSpan({span})", 0.4)
        return r
    try:
        # ---------- 0. sem cor e no sentido de antes (de cima para baixo): o painel é IGUAL ao do index.html de antes ----------
        shutil.copy(OLD_SRC, os.path.join(ROOT, OLD_NAME))
        info = None
        panels = {}
        for tag, url in (('velha', URL_OLD), ('nova', URL)):
            await b.goto(url, 2.5)
            await b.js(errs0)
            r = await b.js(pick)
            if info is None: info = r
            if tag == 'nova': await b.js("S.asm.up=false;renderAssemble()", 0.2)      # o sentido de antes: "Próxima linha" desce
            seq = []
            for span in (2, 1):
                await b.js(f"setAsmSpan({span});S.asm.row=nextGroup(1,-1);renderAssemble()", 0.2)
                for k in range(8):
                    seq.append(json.loads(await b.js(PANEL)))
                    await b.js("(()=>{const n=document.querySelector('#rNext2');if(n&&!n.disabled)n.click()})()", 0.08)
                await b.js("document.querySelector('#rAll').click()", 0.1)   # marcar a linha: lista e faixa mudam
                seq.append(json.loads(await b.js(PANEL)))
                await b.js("document.querySelector('#rAll').click()", 0.1)
            panels[tag] = seq
        print('molde:', info)
        same = all(a == c for a, c in zip(panels['velha'], panels['nova']))
        check(len(panels['velha']) == len(panels['nova']) >= 16 and same, f'sem cor e de cima para baixo: a lista, a faixa, o resumo e o estado dos botões de {len(panels["nova"])} passos saem IGUAIS aos do index.html de antes')

        # ---------- 1. a montagem COMEÇA PELA BASE e SOBE ----------
        await b.goto(URL, 2.5)
        await b.js(errs0); await b.js(HELP_JS)
        await b.js(pick)
        H = await b.js("S.h")
        wb = json.loads(await b.js("JSON.stringify(__t.withBeads())"))      # (1 linha por vez) as linhas que têm contas, de cima para baixo
        sa = await st()
        check(sa['up'] and sa['chk'] and not sa['chkDis'] and sa['ls'] is None, 'padrão: "Montar de baixo para cima" ligada (nada gravado ainda no navegador)')
        check(sa['span'] == 1 and sa['row'] == wb[-1], f'a Montar abre na linha de BASE (a de baixo: linha {sa["row"] + 1} de {H}), não no alto')
        check(sa['nextDis'] is True and sa['prevDis'] is False and 'acima' in sa['next2Title'] and 'acima' in sa['prevTitle'].lower() and 'abaixo' in sa['downTitle'].lower(), f'na base: "descer" desligado, "subir" ligado e o botão principal diz que vai para cima ({sa["next2Title"]!r})')
        await b.js("setAsmSpan(2)", 0.4)
        wb2 = json.loads(await b.js("JSON.stringify(__t.withBeads())"))
        s1 = await st()
        check(s1['row'] == wb2[-1] and len(s1['rows']) == (2 if wb2[-1] + 1 < H else 1), f'com 2 linhas por vez continua na base (o par de baixo: linhas {s1["rows"][0] + 1}-{s1["rows"][-1] + 1})')
        base2 = s1['row']
        above = [t for t in wb2 if t < base2]
        check(len(above) >= 4, f'o molde tem {len(above)} grupos acima da base (para testar o caminho)')
        await click('#rNext2')
        s = await st(); r_up = s['row']
        check(r_up == max(above) and s['next2'].startswith('Próximas 2 linhas'), f'"Próximas 2 linhas" vai para o grupo de CIMA (a montagem sobe): linha {r_up + 1}')
        await click('#rNext')
        check((await st())['row'] == base2, 'o botão de baixo desce de volta à base')
        await up()
        check((await st())['row'] == r_up, '↑ (teclado) sobe')
        await down()
        check((await st())['row'] == base2, '↓ (teclado) desce')
        await right()
        check((await st())['row'] == r_up, '→ (teclado) segue o sentido da montagem: sobe')
        await left()
        check((await st())['row'] == base2, '← (teclado) volta: desce')
        # o fim da montagem que sobe é o ALTO do desenho: o botão principal desliga e a mensagem de "última linha" aparece lá
        await b.js(f"S.asm.row={wb2[0]};renderAssemble();requestDraw()", 0.3)
        sT = await st()
        check(sT['next2Dis'] is True and sT['prevDis'] is True and sT['nextDis'] is False, 'no alto: o botão principal e o "subir" desligam, o "descer" continua ligado')
        await space()
        sT2 = await st()
        check(sT2['last'], 'marcando o grupo do alto aparece "Última(s) linha(s) concluída(s)" (o fim da montagem que sobe)')
        await space()
        await b.js(f"S.asm.row={base2};renderAssemble();requestDraw()", 0.3)
        await b.shot(OUT + 'linhacor_base.png')

        # progresso: a Montar abre na 1ª linha que ainda falta; desenho todo colocado: abre na base; voltar do Criar sem trocar de desenho continua na mesma linha
        await b.js("setAsmSpan(1)", 0.3)
        prog = json.loads(await b.js("""JSON.stringify((()=>{const wb=__t.withBeads(),k=wb.length;
          for(const y of wb.slice(-3))for(let x=0;x<S.w;x++)if(S.grid[y*S.w+x])S.done[y*S.w+x]=1;recount();
          setMode('create');S.asm.fresh=true;setMode('assemble');const a=S.asm.row;
          S.asm.row=wb[Math.max(0,k-8)];setMode('create');setMode('assemble');const b=S.asm.row;
          S.done.fill(1);recount();setMode('create');S.asm.fresh=true;setMode('assemble');const c=S.asm.row;
          S.done.fill(0);recount();return {a,expA:wb[k-4],b,expB:wb[Math.max(0,k-8)],c,expC:wb[k-1]}})())"""))
        check(prog['a'] == prog['expA'], f'desenho com as 3 linhas de baixo colocadas: a Montar abre na 1ª que falta (linha {prog["a"] + 1}), não na base nem no alto')
        check(prog['b'] == prog['expB'], 'ir ao Criar e voltar sem trocar de desenho continua na mesma linha')
        check(prog['c'] == prog['expC'], 'desenho todo colocado: abre na linha de base')
        await b.js("asmChanged();setAsmSpan(2)", 0.3)

        # ---------- 2. a fileira "Cor:" e a lista ----------
        await b.js("S.asm.row=__t.withBeads().slice(-1)[0];renderAssemble()", 0.3)
        s0 = await st()
        check(s0['fc'] == 0 and s0['btn'].startswith('Todas as cores') and s0['btnExp'] == 'false' and s0['span'] == 2, f'começa em "Todas as cores" ({s0["btn"]!r})')
        base = await rects()
        order = json.loads(await b.js("JSON.stringify(__t.order())"))
        await click('#fcBtn')
        s1 = await st()
        rows_n = await b.js("document.querySelectorAll('#fcBody .subrow').length")
        pop_order = json.loads(await b.js("JSON.stringify([...document.querySelectorAll('#fcBody .subrow')].slice(1).map(r=>CODE_IDX[r.querySelector('.sw').textContent.trim()]))"))
        first_cur = await b.js("document.querySelector('#fcBody .subrow').classList.contains('cur')")
        check(not s1['popHidden'] and s1['btnExp'] == 'true' and rows_n == len(order) + 1 and first_cur, f'clique no botão abre a lista: {rows_n - 1} cores + "Todas as cores" em uso')
        check(pop_order == order, 'a lista segue a ordem de "Cor por cor" (da cor com mais contas para a com menos)')
        await b.shot(OUT + 'linhacor_lista.png')
        d0 = await st()
        await down()
        d1 = await st()
        check(d1['row'] == d0['row'] and not d1['popHidden'] and d1['done'] == 0, 'com a lista aberta, a seta ↓ só anda na lista (não troca de linha nem marca contas por trás)')
        await space()      # espaço no item em foco escolhe a cor: é a lista que age, não o "marcar linha" por trás
        d2 = await st()
        check(d2['popHidden'] and d2['fc'] > 0 and d2['done'] == 0, 'espaço num item da lista escolhe a cor (e não marca nenhuma conta por trás)')
        await b.js("setFcol(0);S.asm.row=__t.withBeads().slice(-1)[0];renderAssemble()", 0.3)
        await click('#fcBtn')
        await esc()
        check((await st())['popHidden'], 'Esc fecha a lista')
        await space()   # o foco volta ao botão: espaço tem que MARCAR a linha (e não reabrir a lista)
        s2 = await st()
        check(s2['popHidden'] and s2['done'] > 0, 'depois do Esc, a barra de espaço marca a linha (e não reabre a lista)')
        await space()
        check((await st())['done'] == 0, 'espaço de novo desmarca')
        await click('#fcBtn'); await mouse(640, 300)   # clique fora (no desenho vazio/placa) fecha
        check((await st())['popHidden'], 'clicar fora fecha a lista')
        await click('#fcBtn'); await click('#fcClose')
        check((await st())['popHidden'], '"Fechar" fecha a lista')

        # ---------- 3. escolher a 1ª cor (a com mais contas): a passada COMEÇA PELA BASE, mesmo que a tela esteja no alto ----------
        C1 = order[0]
        code1 = await b.js(f"PALETTE[{C1}-1].code")
        tops_c1 = json.loads(await b.js(f"JSON.stringify(__t.pendTops({C1}))"))
        await b.js(f"S.asm.row={wb2[0]};renderAssemble();requestDraw()", 0.3)      # a tela está no ALTO do desenho
        await click('#fcBtn')
        await mouse(*(await center('#fcBody .subrow:nth-child(2)')))
        s3 = await st()
        expect_first = max(tops_c1)
        check(s3['fc'] == C1 and s3['popHidden'] and code1 in s3['btn'] and 'faltam' in s3['btn'], f'escolher {code1} na lista (mouse): a passada começa ({s3["btn"]!r})')
        check(len(tops_c1) >= 4 and s3['row'] == expect_first and s3['row'] != min(tops_c1) and s3['pendHere'] > 0, f'a passada começa pela BASE: vai para o grupo mais baixo com {code1} (linha {s3["row"] + 1}), não o mais perto de onde a tela estava (no alto)')
        check(s3['runs'] and all(r == code1 for r in s3['runs']) and len(s3['tk']) == 1 and code1 in s3['tk'][0], f'a lista de contas e o resumo só têm {code1}: {s3["runs"]}')
        check(s3['pass'] and f'Passada {code1}' in s3['pass'] and s3['hint'].find('Passada de uma cor') >= 0, 'o quadro "Passada" e a dica de baixo aparecem')
        await b.js("scrollToRow()", 0.5)
        await b.shot(OUT + 'linhacor_passada.png')
        # o desenho: o que a camada destaca
        vis = json.loads(await b.js(f"""JSON.stringify((()=>{{const g=S.asm.row,len=rowSpanLen(g),r={{}};
          for(let i=0;i<S.grid.length;i++){{const v=S.grid[i];if(!v||S.done[i])continue;const y=(i/S.w|0),x=i%S.w,inG=y>=g&&y<g+len,k=(v==={C1}?'C':'O')+(inG?'G':'F');if(!r[k])r[k]=cellVis(i,x,y,v).join(',')}}
          return r}})())"""))
        check(vis.get('CG') == '1,1' and vis.get('CF') == '0.62,0' and vis.get('OG') == '0.3,0' and vis.get('OF') == '0.16,0', f'destaque no desenho: a cor nas linhas atuais = {vis.get("CG")}, a cor nas outras = {vis.get("CF")}, outras cores nas linhas atuais = {vis.get("OG")}, o resto = {vis.get("OF")}')

        # ---------- 4. marcar só a cor: espaço, clique e arrastar ----------
        await space()
        s4 = await st()
        by = s4['doneBy']
        check(s4['done'] == s3['pendHere'] and list(by.keys()) == [str(C1)] and s4['pendHere'] == 0, f'espaço marcou só as {s3["pendHere"]} contas {code1} das linhas atuais (nenhuma outra cor)')
        check(s4['all'].startswith('Desmarcar') and code1 in s4['all'], f'o botão vira "{s4["all"]}"')
        await space()
        check((await st())['done'] == 0, 'espaço de novo desmarca só as dela')
        # clique de verdade numa conta de OUTRA cor nas linhas atuais: não marca; numa da cor: marca
        tg = json.loads(await b.js(f"""JSON.stringify((()=>{{const g=S.asm.row,len=rowSpanLen(g);let o=-1,c=-1;for(let y=g;y<g+len;y++)for(let x=0;x<S.w;x++){{const i=y*S.w+x,v=S.grid[i];if(v&&v!=={C1}&&o<0)o=i;if(v==={C1}&&c<0)c=i}}return [o,c]}})())"""))
        other, mine = tg
        po = await bead_xy(other) if other >= 0 else None
        if po:
            await mouse(po[0], po[1])
            check((await b.js(f"S.done[{other}]")) == 0 and (await st())['done'] == 0, 'clique numa conta de outra cor: não marca')
        else:
            print('PULA  clique em outra cor (conta fora da vista)')
        pm = await bead_xy(mine)
        if pm:
            await mouse(pm[0], pm[1])
            check((await b.js(f"S.done[{mine}]")) == 1, f'clique numa conta {code1}: marca')
            await mouse(pm[0], pm[1])
            check((await b.js(f"S.done[{mine}]")) == 0, 'clique de novo desmarca')
        else:
            print('PULA  clique na cor (conta fora da vista)')
        # arrastar por uma linha com outras cores no meio: só as da cor
        dr = json.loads(await b.js(f"""JSON.stringify((()=>{{for(const g of __t.pendTops({C1})){{const rows=groupRows(g);for(const y of rows){{let a=-1,z=-1,mid=false;for(let x=0;x<S.w;x++){{const v=S.grid[y*S.w+x];if(v==={C1}){{if(a<0)a=x;else if(mid){{z=x}}}}else if(v&&a>=0)mid=true}}if(a>=0&&z>=0)return [g,y,a,z]}}}}return null}})())"""))
        if dr:
            await b.js(f"S.asm.row={dr[0]};renderAssemble();requestDraw();scrollToRow()", 0.5)
            a = await bead_xy(dr[1] * await b.js("S.w") + dr[2])
            z = await bead_xy(dr[1] * await b.js("S.w") + dr[3])
            if a and z:
                await b.send('Input.dispatchMouseEvent', type='mouseMoved', x=a[0], y=a[1], button='none', buttons=0)
                await b.send('Input.dispatchMouseEvent', type='mousePressed', x=a[0], y=a[1], button='left', buttons=1, clickCount=1)
                steps = 24
                for k in range(1, steps + 1):
                    await b.send('Input.dispatchMouseEvent', type='mouseMoved', x=a[0] + (z[0] - a[0]) * k / steps, y=a[1] + (z[1] - a[1]) * k / steps, button='left', buttons=1)
                await b.send('Input.dispatchMouseEvent', type='mouseReleased', x=z[0], y=z[1], button='left', buttons=0, clickCount=1)
                await asyncio.sleep(0.3)
                sd = await st()
                exp = await b.js(f"(()=>{{let n=0;const y={dr[1]};for(let x={dr[2]};x<={dr[3]};x++)if(S.grid[y*S.w+x]==={C1})n++;return n}})()")
                check(list(sd['doneBy'].keys()) == [str(C1)] and sd['done'] == exp, f'arrastar por uma linha com outras cores no meio marcou só as {exp} contas {code1} do trecho (nenhuma outra)')
            else:
                print('PULA  arrastar (contas fora da vista)')
            await b.js("S.done.fill(0);asmChanged()", 0.3)
        else:
            print('PULA  arrastar (nenhuma linha com a cor dos dois lados de outra)')
        # a faixa do painel: clique numa conta de outra cor não marca
        await b.js(f"S.asm.row=__t.nearest(0,__t.pendTops({C1}));renderAssemble();requestDraw()", 0.3)
        fx = json.loads(await b.js(f"""JSON.stringify((()=>{{const g=S.asm.row,cvs=document.querySelector('#rowStrip'),rc=cvs.getBoundingClientRect(),cell=rc.width/S.w;let o=null;
          rowSpanLen(g);const rows=groupRows(g);for(let k=0;k<rows.length&&!o;k++)for(let x=0;x<S.w;x++){{const i=rows[k]*S.w+x,v=S.grid[i];if(v&&v!=={C1}){{o=[rc.left+(mx(x)+.5)*cell,rc.top+2+k*22+13,i];break}}}}return o}})())"""))
        if fx:
            await mouse(fx[0], fx[1])
            check((await b.js(f"S.done[{fx[2]}]")) == 0, 'clique na faixa do painel numa conta de outra cor: não marca')
        await b.js("S.done.fill(0);asmChanged()", 0.3)

        # ---------- 5. navegar só pelos grupos que ainda têm a cor (2 linhas por vez; a montagem sobe) ----------
        tops = json.loads(await b.js(f"JSON.stringify(__t.pendTops({C1}))"))
        tops_up = sorted(tops, reverse=True)      # da base para o alto
        allg = json.loads(await b.js("JSON.stringify(__t.groups().map(g=>g[0]))"))
        gaps = [t for t in allg if t not in tops]
        check(len(tops) >= 4 and len(gaps) >= 1, f'o molde tem {len(tops)} grupos com {code1} e {len(gaps)} sem (para testar o pulo)')
        await b.js(f"S.asm.row={tops_up[0]};S.asm.from=-1;renderAssemble();requestDraw()", 0.3)
        sb = await st()
        check(sb['nextDis'] is True and sb['prevDis'] is False, 'no grupo mais baixo da cor, "descer" não tem para onde ir e "subir" tem')
        await click('#rNext2')
        s5 = await st()
        check(s5['row'] == tops_up[1], f'"Próximas 2 linhas" vai para o próximo grupo de CIMA com {code1} (linha {s5["row"] + 1}; esperado {tops_up[1] + 1})')
        await click('#rNext')
        check((await st())['row'] == tops_up[0], 'o botão de baixo volta ao anterior com a cor')
        await up()
        check((await st())['row'] == tops_up[1], '↑ (teclado) vai ao próximo grupo de cima com a cor')
        await down()
        check((await st())['row'] == tops_up[0], '↓ (teclado) volta')
        await right()
        check((await st())['row'] == tops_up[1], '→ (teclado) segue o sentido da montagem (sobe) pulando as linhas sem a cor')
        await left()
        check((await st())['row'] == tops_up[0], '← (teclado) volta')

        # ---------- 6. a passada inteira (de baixo para cima) ----------
        seq = []
        await b.js("S.done.fill(0);asmChanged();S.asm.from=-1", 0.3)
        await b.js(f"setFcol({C1})", 0.3)      # a passada começa pela base
        hops = []
        for k in range(60):
            sk = await st()
            seq.append(sk['row'])
            if sk['pass']:
                m = re.search(r'pule (\d+) linha', sk['pass'])
                hops.append(int(m.group(1)) if m else 0)
            await space()
            if (await st())['next2Dis'] or (await st())['next2'].startswith('Próxima cor'): break
            await click('#rNext2')
        s6 = await st()
        expect_seq = sorted(json.loads(await b.js(f"JSON.stringify(__t.anyTops({C1}))")), reverse=True)
        check(seq == expect_seq, f'a passada visitou os {len(seq)} grupos que têm {code1}, DE BAIXO PARA CIMA e sem parar em nenhum que não tem ({seq[:6]}…)')
        check(list(s6['doneBy'].keys()) == [str(C1)] and s6['done'] == (await b.js(f"counts[{C1}]")), f'no fim todas as {s6["done"]} contas {code1} estão marcadas e nenhuma outra cor')
        check(s6['next2'].startswith('Próxima cor') and s6['next2Prim'] and not s6['next2Dis'] and s6['prevDis'] and s6['nextDis'], f'passada pronta: o botão vira "{s6["next2"]}" (destacado) e as setas de linha desligam')
        check('completa' in s6['btn'] and 'estão colocadas' in s6['pass'], 'o botão da cor diz "completa" e o quadro avisa que a passada acabou')
        # a dica de pular linhas: conferida contra o cálculo (só aparece quando o grupo seguinte não é o vizinho)
        glen = {g[0]: len(g) for g in json.loads(await b.js("JSON.stringify(__t.groups())"))}
        exp_hops = [0] + [max(0, a - (c + glen[c])) for a, c in zip(expect_seq, expect_seq[1:])]
        check(hops == exp_hops, f'o quadro diz quantas linhas pular em cada passo (esperado {exp_hops[:8]}…, lido {hops[:8]}…)')
        await b.shot(OUT + 'linhacor_fim.png')

        # ---------- 7. a próxima cor: de novo pela base ----------
        exp_next = json.loads(await b.js(f"JSON.stringify((()=>{{const o=__t.order(),k=o.indexOf({C1});for(let j=1;j<=o.length;j++){{const c=o[(k+j)%o.length];if(c!=={C1}&&counts[c]-(__t.doneBy()[c]||0)>0)return c}}return 0}})())"))
        last_row = s6['row']
        await click('#rNext2')
        s7 = await st()
        code2 = await b.js(f"PALETTE[{exp_next}-1].code")
        tops2 = json.loads(await b.js(f"JSON.stringify(__t.pendTops({exp_next}))"))
        check(s7['fc'] == exp_next and code2 in s7['btn'], f'"Próxima cor" começa a passada da seguinte da lista ({code2})')
        check(s7['row'] == max(tops2) and s7['pendHere'] > 0, f'e começa de novo pela BASE: o grupo mais baixo com {code2} (linha {s7["row"] + 1}); a passada anterior tinha terminado no alto (linha {last_row + 1})')
        check(s7['from'] == -1 and 'pule' not in (s7['pass'] or ''), 'a passada nova começa sem dica de pulo (não vem de nenhuma linha dela)')
        check(all(r == code2 for r in s7['runs']), f'a lista só tem {code2}: {s7["runs"]}')
        await b.shot(OUT + 'linhacor_segunda.png')
        # as contas da 1ª passada continuam marcadas
        check((await st())['doneBy'].get(str(C1)) == (await b.js(f"counts[{C1}]")), f'as contas {code1} da passada anterior continuam marcadas')
        # a dica de pulo na 2ª passada (grupos não vizinhos)
        await space()
        await click('#rNext2' if not (await st())['next2Dis'] else '#rNext')
        s8 = await st()
        fa = s7['row']
        expect_gap = await b.js(f"(()=>{{const gs=__t.groups(),f={fa},g={s8['row']};const fl=gs.find(x=>x[0]===f).length;return g>f?g-(f+fl):f-(g+gs.find(x=>x[0]===g).length)}})()")
        m = re.search(r'pule (\d+) linha', s8['pass'] or '')
        check((int(m.group(1)) if m else 0) == max(0, expect_gap), f'2ª passada: a dica de pulo bate com o cálculo ({max(0, expect_gap)} linhas entre os grupos {fa + 1} e {s8["row"] + 1})')

        # ---------- 8. número de linha digitado, 1 <-> 2 linhas ----------
        none_g = await b.js(f"(()=>{{const c={exp_next};const gs=__t.groups().map(g=>g[0]);return gs.find(g=>!__t.has(groupRows(g),c,false))}})()")
        if none_g is not None:
            await b.js(f"(()=>{{const i=document.querySelector('#rNum');i.value={none_g}+1;i.dispatchEvent(new Event('change'))}})()", 0.4)
            s9 = await st()
            exp_t = await b.js(f"__t.nearest({none_g},__t.anyTops({exp_next}))")
            check(s9['row'] == exp_t, f'número de linha digitado sem {code2} (linha {none_g + 1}): vai para a mais perto que tem ({s9["row"] + 1})')
        await click("#spanSeg button[data-n='1']")
        s10 = await st()
        has_fc = await b.js(f"__t.has(groupRows(S.asm.row),{exp_next},false)")
        check(s10['span'] == 1 and len(s10['rows']) == 1 and has_fc and s10['fc'] == exp_next and s10['from'] == -1, 'trocar para 1 linha por vez: a passada continua e o grupo tem a cor')
        await click('#rNext2')
        s11 = await st()
        t1 = await b.js(f"__t.pendTops({exp_next})")
        check(len(s11['rows']) == 1 and s11['row'] in t1, '1 linha por vez: o botão vai para uma linha que ainda tem a cor')
        await click("#spanSeg button[data-n='2']")

        # ---------- 9. lugares fixos ----------
        states = []
        async def snap(label):
            r = await rects(); states.append((label, r))
        await snap('passada 2')
        await b.js(f"setFcol({order[-1]})", 0.3); await snap('cor com poucas contas')
        longest = await b.js("(()=>{let b=0,n=0;for(let v=1;v<=NCOL;v++)if(counts[v]&&PALETTE[v-1].name.length>n){n=PALETTE[v-1].name.length;b=v}return b})()")
        await b.js(f"setFcol({longest})", 0.3); await snap('nome mais comprido')
        await b.js(f"setFcol({C1})", 0.3); await snap('1ª cor, passada pronta')
        await b.js("setFcol(0)", 0.3); await snap('todas as cores')
        await b.js("setAsmSpan(1)", 0.3); await snap('1 linha, todas')
        await b.js(f"setFcol({C1})", 0.3); await snap('1 linha, 1ª cor')
        await b.js("setAsmSpan(2);setAsmMirror(false)", 0.3); await snap('sem espelho')
        await b.js("setAsmMirror(true)", 0.3); await snap('com espelho')
        await b.js("setAsmDir(false)", 0.3); await snap('de cima para baixo')
        await b.js("setAsmDir(true)", 0.3); await snap('de baixo para cima')
        await click('#fcBtn'); await snap('lista aberta'); await esc()
        moved = [(l, s, r[s], states[0][1][s]) for l, r in states for s in NAVSELS if r[s] != states[0][1][s]]
        base_all = base
        moved_vs_base = [(s, base[s], states[0][1][s]) for s in NAVSELS if s != '#asmNav .spanrow' and base[s] != states[0][1][s]]
        check(not moved, f'a caixa de sentido, a fileira "Cor:" e os botões ficam parados em {len(states)} estados' + (f': {moved[:3]}' if moved else ''))
        check(not moved_vs_base, 'e no mesmo lugar de quando está em "Todas as cores"' + (f': {moved_vs_base}' if moved_vs_base else ''))
        # o texto mais comprido ("Desmarcar B19 das 2 linhas") cabe no botão (nada passa da borda)
        long3 = await b.js("(()=>{for(let v=1;v<=NCOL;v++)if(counts[v]&&PALETTE[v-1].code.length>=3)return v;return 0})()")
        if long3:
            await b.js(f"S.done.fill(0);asmChanged();setAsmSpan(2);setFcol({long3})", 0.4)
            await space()
            ov = json.loads(await b.js("JSON.stringify(['#rAll','#rNext2','#fcBtn'].map(s=>{const q=document.querySelector(s);return [s,q.textContent.trim().replace(/\\s+/g,' '),q.scrollWidth-q.clientWidth]}))"))
            check(all(o[2] <= 1 for o in ov if o[0] != '#fcBtn'), f'os rótulos mais compridos cabem nos botões: {[(o[1], o[2]) for o in ov]}')
            await snap('rótulo comprido'); moved2 = [s for s in NAVSELS if states[-1][1][s] != states[0][1][s]]
            check(not moved2, 'e nada se mexe com o rótulo comprido' + (f': {moved2}' if moved2 else ''))
            await b.js("S.done.fill(0);asmChanged()", 0.3)
        else:
            print('PULA  rótulo comprido (o molde não tem cor de 3 caracteres)')

        # ---------- 10. voltar a todas, Cor por cor e voltar, cor que some ----------
        await b.js("setAsmSpan(2);S.done.fill(0);asmChanged();S.asm.row=__t.withBeads().slice(-1)[0];renderAssemble()", 0.4)
        await click('#fcBtn')
        await b.js("document.querySelector('#fcBody').scrollTop=0", 0.2)
        await mouse(*(await center('#fcBody .subrow:nth-child(3)')))
        sc = await st()
        await click('#fcBtn')      # a lista abre rolada até a cor em uso, mas "Todas as cores" fica sempre à vista (primeira linha fixa)
        vis_all = await b.js("(()=>{const bd=document.querySelector('#fcBody'),a=document.querySelector('#fcBody .subrow'),rb=bd.getBoundingClientRect(),ra=a.getBoundingClientRect();return ra.top>=rb.top-1&&ra.bottom<=rb.bottom+1})()")
        await b.js("document.querySelector('#fcBody').scrollTop=999", 0.2)
        vis_all2 = await b.js("(()=>{const bd=document.querySelector('#fcBody'),a=document.querySelector('#fcBody .subrow'),rb=bd.getBoundingClientRect(),ra=a.getBoundingClientRect();return ra.top>=rb.top-1&&ra.bottom<=rb.bottom+1})()")
        check(vis_all and vis_all2, '"Todas as cores" fica sempre à vista na lista (primeira linha fixa), com a lista rolada até o fim')
        await mouse(*(await center('#fcBody .subrow:nth-child(1)')))
        sa = await st()
        check(sc['fc'] > 0 and sa['fc'] == 0 and sa['btn'].startswith('Todas as cores') and len(set(sa['runs'])) >= 1, 'escolher "Todas as cores" na lista volta ao normal')
        wbs = json.loads(await b.js("JSON.stringify(__t.withBeads())"))
        cur = (await st())['row']
        up_g = [t for t in wbs if t < cur]
        await click('#rNext2')
        check((await st())['row'] == (max(up_g) if up_g else cur), 'sem cor, "Próximas 2 linhas" vai para o grupo de cima com contas (a montagem sobe)')
        await b.js(f"setFcol({C1})", 0.3)
        await click("#asmSeg button[data-view='color']")
        check(await b.js("!document.querySelector('#fcBtn')&&S.asm.fcol===%d" % C1), '"Cor por cor" não tem a fileira "Cor:", mas a passada fica guardada')
        await click("#asmSeg button[data-view='row']")
        s12 = await st()
        check(s12['fc'] == C1 and s12['btn'] and code1 in s12['btn'], 'voltando à "Linha por linha", a passada continua')
        # "Ver na Linha por linha" (da Cor por cor, com a base por montar) mostra a linha de base com TODAS as cores: a passada é zerada
        await b.js(f"S.done.fill(0);asmChanged();setFcol({C1});S.asm.view='color';S.asm.color=0;renderAssemble()", 0.4)
        await click('#cSkip')
        s14 = await st()
        base_y = await b.js("cgBase().y")
        check(s14['view'] == 'row' and s14['fc'] == 0 and base_y in s14['rows'], f'"Ver na Linha por linha" (base por montar): sem passada e na linha de base (linha {base_y + 1}, grupo {s14["rows"]})')
        await b.js(f"setFcol({C1})", 0.3)
        # a cor some do desenho (trocada no Criar): cai em "Todas as cores"
        await b.js(f"(()=>{{setMode('create');replaceColor({C1},{order[1]});setMode('assemble')}})()", 0.6)
        s13 = await st()
        check(s13['fc'] == 0 and s13['fcol'] == 0 and s13['btn'].startswith('Todas as cores'), 'a cor da passada sumiu do desenho: volta sozinha a "Todas as cores"')
        # molde de altura ÍMPAR: o par de cima fica com a linha de cima sozinha (os pares contam de baixo para cima), a Montar abre no par de baixo e a passada visita os grupos certos
        r0 = await b.js("(()=>{setAsmSpan(2);setGrid(19,21,Array.from({length:19*21},(_,i)=>{const x=i%19,y=(i/19)|0;return ((x*7+y*13)%11===0)?0:1+(((x>>2)+(y>>2))%5)}),'teste ímpar');const r0=S.asm.row;setMode('assemble');S.asm.view='row';setAsmSpan(2);renderAssemble();return r0})()", 0.7)
        grp = json.loads(await b.js("JSON.stringify(__t.groups())"))
        app_grp = json.loads(await b.js("JSON.stringify(groupsAll().map(g=>groupRows(g)))"))
        check(grp[0] == [0] and all(len(g) == 2 for g in grp[1:]) and app_grp == grp, f'altura ímpar (21 linhas): a linha de cima fica sozinha e os grupos do app são os do cálculo independente ({len(grp)} grupos)')
        check(r0 == grp[-1][0] and (await st())['row'] == grp[-1][0], f'desenho novo com a Montar aberta: começa pelo par de baixo (linha {r0 + 1})')
        co = json.loads(await b.js("JSON.stringify(__t.order())"))
        for c in co[:2]:
            await b.js(f"S.done.fill(0);asmChanged();setFcol({c})", 0.3)
            tops_all = json.loads(await b.js(f"JSON.stringify(__t.anyTops({c}))"))
            seq = []
            for k in range(40):      # marca o grupo e vai para o que ainda falta: sobe e, se sobrar algo embaixo, desce
                sk = await st(); seq.append(sk['row'])
                await space()
                sn = await st()
                if sn['next2'].startswith('Próxima cor'): break
                if not sn['next2Dis']: await click('#rNext2')
                elif not sn['nextDis']: await click('#rNext')
                else: break
            sf = await st()
            tot = await b.js(f"counts[{c}]")
            check(seq == sorted(tops_all, reverse=True) and sf['doneBy'].get(str(c)) == tot and list(sf['doneBy'].keys()) == [str(c)], f'altura ímpar, cor {c}: a passada visitou {len(seq)} grupos de baixo para cima, cada um uma vez (começou na linha {seq[0] + 1}), e marcou só as {tot} contas dela')
        # o molde todo marcado: sem erro
        await b.js("S.done.fill(1);asmChanged()", 0.5)
        errs = await b.js("JSON.stringify(window.__erros)")
        check(errs == '[]', f'erros de página (até aqui): {errs}')

        # ---------- 11. o sentido da montagem: a caixa "Montar de baixo para cima" ----------
        await fresh_page(2)
        wb2 = json.loads(await b.js("JSON.stringify(__t.withBeads())"))
        s = await st()
        check(s['up'] and s['chk'] and not s['chkDis'] and s['row'] == wb2[-1], f'recomeço (2 linhas): a caixa está ligada e a Montar abre no par de baixo (linha {s["row"] + 1})')
        lbl = await b.js("document.querySelector('#asmUpLbl').textContent.trim()")
        check('de baixo para cima' in lbl, f'a caixa se chama {lbl!r}')
        await panel_top()
        await click('#asmUp')      # desliga (mouse de verdade)
        s = await st()
        check(not s['up'] and not s['chk'] and s['ls'] == '0', 'clicar na caixa desliga o sentido de baixo para cima e grava a escolha no navegador')
        check(s['row'] == wb2[0] and s['done'] == 0, f'nada colocado ainda: a Montar foi para o começo do novo sentido, o ALTO (linha {s["row"] + 1})')
        check('abaixo' in s['next2Title'] and s['prevDis'] is True, f'o botão principal agora diz que desce ({s["next2Title"]!r}) e "subir" não tem para onde ir')
        foco = await b.js("document.activeElement===document.querySelector('#asmUp')")
        check(not foco, 'a caixa não fica com o foco (senão a barra de espaço e as setas mexeriam nela em vez de marcar e trocar de linha)')
        below = [t for t in wb2 if t > s['row']]
        await click('#rNext2')
        check((await st())['row'] == min(below), 'com o sentido de cima para baixo, "Próximas 2 linhas" desce')
        await right()
        check((await st())['row'] == sorted(below)[1], '→ também desce')
        await left()
        check((await st())['row'] == min(below), '← volta (sobe)')
        await down(); await up()
        check((await st())['row'] == min(below), '↑ ↓ continuam andando para cima e para baixo na tela')
        # uma passada de cima para baixo começa pelo alto
        C = json.loads(await b.js("JSON.stringify(__t.order())"))[0]
        tc = json.loads(await b.js(f"JSON.stringify(__t.pendTops({C}))"))
        await b.js(f"setFcol({C})", 0.3)
        check((await st())['row'] == min(tc), f'de cima para baixo, a passada começa pelo grupo mais alto com a cor (linha {min(tc) + 1})')
        await b.js("setFcol(0)", 0.2)
        # recarregar: a escolha continua
        await b.goto(URL, 2.5); await b.js(errs0); await b.js(HELP_JS)
        await b.js(pick)
        await b.js("setAsmSpan(2)", 0.4)
        wb2 = json.loads(await b.js("JSON.stringify(__t.withBeads())"))
        s = await st()
        check(not s['up'] and not s['chk'] and s['ls'] == '0' and s['row'] == wb2[0], 'recarregando a página a escolha continua (de cima para baixo) e a Montar abre no alto')
        # com contas colocadas, ligar de novo NÃO muda de linha
        await b.js(f"S.asm.row={wb2[3]};renderAssemble()", 0.3)
        await space()
        before = (await st())
        await panel_top()
        await click('#asmUp')
        s = await st()
        check(s['up'] and s['chk'] and s['ls'] == '1' and s['row'] == before['row'] and s['done'] == before['done'] and s['done'] > 0, 'com contas já colocadas, trocar o sentido fica onde você está (e grava a escolha)')
        await b.js("S.done.fill(0);asmChanged()", 0.3)
        # Cor por cor: a caixa aparece ligada e travada, mesmo com o sentido de cima para baixo na Linha por linha
        await b.js("setAsmDir(false)", 0.3)
        await click("#asmSeg button[data-view='color']")
        s = await st()
        check(s['view'] == 'color' and s['chk'] and s['chkDis'], 'Cor por cor: a caixa aparece ligada e travada (ela sempre começa pela linha de base e sobe)')
        await click("#asmSeg button[data-view='row']")
        s = await st()
        check(s['view'] == 'row' and not s['chk'] and not s['chkDis'] and not s['up'], 'de volta à Linha por linha: a caixa mostra a sua escolha (desligada) e destravada')
        await b.js("setAsmDir(true)", 0.3)
        await b.js("document.querySelector('#asmUp').scrollIntoView({block:'center'})", 0.3)
        await b.shot(OUT + 'linhacor_sentido.png')
        errs = await b.js("JSON.stringify(window.__erros)")
        check(errs == '[]', f'erros de página: {errs}')
        print('RESUMO:', 'OK' if ok else 'FALHA')
    finally:
        try: os.remove(os.path.join(ROOT, OLD_NAME))
        except OSError: pass
        await b.close()

asyncio.run(main())
