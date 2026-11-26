"""As 24 contas TRANSLÚCIDAS da bandeja nova (2026-11-17, CLAUDE.md §7.73) no app: a paleta tem 144 cores (120 do kit + 24 no fim, índices 121..144), a legenda do catálogo tem as 144 letras
(também quando o templates.js ainda não as tem: o app junta a dele), um molde com uma translúcida grava e lê de volta, "Todas as cores" mostra as 24 com o reflexo de vidro (classe .tr) e a dica
"translúcida", as substitutas (⇄) e as parecidas incluem as novas com a etiqueta, "Contas por cor" mostra a etiqueta, "Imagem → contas" só usa uma translúcida onde ela é CLARAMENTE mais parecida
(azul-noite e verde-floresta sim; laranja e azul-celeste, que o kit já tem quase iguais, não) e "Refazer as cores" nunca leva uma cor do kit para uma translúcida. Sem erros de página.
Rodar: python -m http.server 8765 na raiz do projeto e  python -u tools/testes/t_translucidas.py"""
import asyncio, sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cdp import Browser
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out') + os.sep
URL = 'http://localhost:8765/index.html?x=transl'
CODES = 'D10 R9 Y5 P10 R13 R2 Y1 R11 Q5 R1 R3 Y2 B9 R10 R4 Y3 C12 R6 R5 Q2 D4 R7 R8 Y4'.split()
LETRAS = 'àáâãäåæçèéêëìíîïðñòóôõöø'


def J(v): return json.loads(v)


async def main():
    b = Browser(w=1280, h=900)
    await b.start()
    ok = True
    def chk(nome, cond, extra=''):
        nonlocal ok
        print(('  OK   ' if cond else '  FALHA'), nome, extra)
        ok = ok and bool(cond)
    try:
        await b.goto(URL, 2.5)
        await b.js("window.__erros=[];addEventListener('error',e=>window.__erros.push(String(e.message)));addEventListener('unhandledrejection',e=>window.__erros.push('rej:'+String(e.reason)));window.confirm=()=>true")
        await b.js("applyTheme('light')")
        # 1) a paleta e a legenda
        r = J(await b.js("""JSON.stringify({n:PALETTE.length,ncol:NCOL,nkit:NKIT,tr:PALETTE.filter(p=>p.transl).length,ultimas:PALETTE.slice(-24).every(p=>p.transl),primeiras:PALETTE.slice(0,120).every(p=>!p.transl),
          codes:PALETTE.slice(-24).map(p=>p.code).join(' '),letras:Object.keys(TPL_LEGEND).length,legOk:PALETTE.every(p=>Object.values(TPL_LEGEND).includes(p.code)),
          letterByIdx:PALETTE.every((p,i)=>!!LETTER_BY_IDX[i+1]),est:PALETTE.slice(-24).every(p=>p.est),hexOk:PALETTE.slice(-24).every(p=>/^#[0-9A-F]{6}$/.test(p.hex))})"""))
        print('paleta:', {k: v for k, v in r.items() if k != 'codes'})
        chk('144 cores, 24 translúcidas no fim (índices 121..144) e as 120 do kit não são', r['n'] == 144 and r['ncol'] == 144 and r['nkit'] == 120 and r['tr'] == 24 and r['ultimas'] and r['primeiras'])
        chk('os 24 códigos são os da bandeja, na ordem das linhas', r['codes'] == ' '.join(CODES), r['codes'])
        chk('a legenda tem as 144 letras e o app sabe a letra de cada índice', r['letras'] >= 144 and r['legOk'] and r['letterByIdx'])
        chk('estimadas (~) e com hex válido', r['est'] and r['hexOk'])
        # o templates.js em disco (a legenda dele tem as 144 letras depois do sync)
        r = J(await b.js("""(async()=>{const t=await (await fetch('templates.js?x='+Date.now())).text();const m=t.match(/window\\.TPL_LEGEND\\s*=\\s*(\\{.*?\\});/s);const L=JSON.parse(m[1]);
          return JSON.stringify({n:Object.keys(L).length,novas:%s.every((c,i)=>L[%s[i]]===c)})})()""" % (json.dumps(CODES), json.dumps(list(LETRAS)))))
        chk('a legenda do templates.js tem as 144 letras e as 24 novas casam com os códigos', r['n'] == 144 and r['novas'], str(r))
        # 2) gravar e ler de volta um molde com translúcidas
        r = J(await b.js("""(()=>{const g=new Uint8Array(4);g[0]=CODE_IDX.R5;g[1]=CODE_IDX.H7;g[2]=CODE_IDX.D10;g[3]=CODE_IDX.Y4;const rows=gridToRows(2,2,g),back=rowsToGrid(rows);
          const txt=catalogueText([{id:'x',cat:'other',group:'Outros',name:'x',rows}],{},[]);
          return JSON.stringify({rows,volta:Array.from(back.g).join()===Array.from(g).join(),legendaGravada:txt.includes('"ø":"Y4"')&&txt.includes('"à":"D10"')})})()"""))
        chk('molde com translúcidas vira letras e volta igual; o texto do catálogo leva a legenda toda', r['rows'] == ['òk', 'àø'] and r['volta'] and r['legendaGravada'], str(r))
        # (desenho de teste, antes dos menus: os botões de cor só existem no editor) desenho de teste com cores do kit: Contas por cor, submenu de substitutas, etiqueta
        await b.js("""(()=>{const w=8,h=8,g=new Uint8Array(w*h);const cs=[CODE_IDX.B8,CODE_IDX.C7,CODE_IDX.D15,CODE_IDX.H7,CODE_IDX.R5];
          for(let i=0;i<g.length;i++)g[i]=cs[i%cs.length];setGrid(w,h,g,'Teste translúcidas');setView('edit')})()""", 0.8)
        # 3) "Todas as cores": 144 botões (as 120 do kit, com o B12 e o H12, + as 24 translúcidas), 24 com o reflexo (.tr), dica com "translúcida", agrupados por família
        await b.js("document.getElementById('palMore').click()", 0.6)
        r = J(await b.js("""JSON.stringify({total:document.querySelectorAll('#palBody .hexbtn').length,tr:document.querySelectorAll('#palBody .hexbtn.tr').length,
          dica:(document.querySelector('#palBody .hexbtn.tr')||{}).title,contador:document.querySelector('#palMore .palcount').textContent,
          grupos:[...document.querySelectorAll('#palBody .pgroup h4')].map(h=>h.textContent.trim().slice(0,40)),brilho:getComputedStyle(document.querySelector('#palBody .hexbtn.tr .hexfill'),'::before').content})"""))
        print('todas as cores:', {k: v for k, v in r.items() if k != 'grupos'}, r['grupos'])
        chk('menu Todas as cores: 144 botões, 24 translúcidos com reflexo e dica', r['total'] == 144 and r['tr'] == 24 and 'translúcida' in (r['dica'] or '') and r['contador'] == '144' and r['brilho'] not in ('none', 'normal'))
        await b.shot(OUT + 'transl_todas_as_cores_claro.png')
        await b.js("applyTheme('dark')", 0.4)
        await b.shot(OUT + 'transl_todas_as_cores_escuro.png')
        await b.js("applyTheme('light');document.getElementById('palMore').click()", 0.3)
        # 4) as translúcidas aparecem entre as parecidas e as substitutas
        r = J(await b.js("""JSON.stringify({d15:similarTo(CODE_IDX.D15,12).map(x=>PALETTE[x.v-1].code),h7:similarTo(CODE_IDX.H7,12).map(x=>PALETTE[x.v-1].code),
          c7:similarTo(CODE_IDX.C7,12).map(x=>PALETTE[x.v-1].code),b8:similarTo(CODE_IDX.B8,12).map(x=>PALETTE[x.v-1].code)})"""))
        print('parecidas:', r)
        chk('parecidas com o azul-marinho D15 incluem translúcidas escuras (D10 ou C12)', any(c in r['d15'] for c in ('D10', 'C12')))
        chk('parecidas com o azul C7 incluem R7 ou R8', any(c in r['c7'] for c in ('R7', 'R8')))
        r = J(await b.js("""JSON.stringify({linhas:document.querySelectorAll('#countList .crow').length,etiquetas:document.querySelectorAll('#countList .crow .trtag').length,
          r5:(()=>{const r=document.querySelector('#countList .crow[data-v=\"'+CODE_IDX.R5+'\"]');return r?r.querySelector('.nm').textContent:null})()})"""))
        chk('Contas por cor: a linha da R5 (translúcida) tem a etiqueta e as do kit não', r['linhas'] == 5 and r['etiquetas'] == 1 and 'translúcida' in (r['r5'] or ''), str(r))
        await b.js("document.querySelector('#countList .crow[data-v=\"'+CODE_IDX.D15+'\"] .swapbtn').click()", 0.5)
        r = J(await b.js("""JSON.stringify({aberto:!document.getElementById('subPop').hidden,titulo:document.getElementById('subTitle').textContent,
          linhas:[...document.querySelectorAll('#subBody .subrow')].map(x=>x.querySelector('.sw').textContent+(x.querySelector('.trtag')?'*':''))})"""))
        print('substitutas de D15:', r)
        chk('submenu das substitutas do D15 lista translúcidas com a etiqueta (*)', r['aberto'] and any(x.endswith('*') for x in r['linhas']))
        await b.shot(OUT + 'transl_substitutas_d15.png')
        await b.js("document.getElementById('subClose').click()", 0.2)
        # 6) "Refazer as cores": nenhuma cor do kit vai para uma translúcida
        r = J(await b.js("""JSON.stringify((()=>{const m=recolorPlan();const alvos=Object.entries(m).map(([a,n])=>[+a,n]);return {n:alvos.length,paraTransl:alvos.filter(([a,n])=>!PALETTE[a-1].transl&&PALETTE[n-1].transl).length,
          r5:m[CODE_IDX.R5]===CODE_IDX.R5}})())"""))
        chk('Refazer as cores: as cores do kit não viram translúcidas e a R5 que o molde já usa fica', r['n'] == 5 and r['paraTransl'] == 0 and r['r5'], str(r))
        # 7) Imagem → contas: azul-noite e verde-floresta (o kit não tem) usam translúcidas; laranja e azul-celeste (o kit tem quase iguais) ficam com o kit
        await b.js("document.getElementById('mImg')&&document.getElementById('mImg').click();if(!document.getElementById('dlgImport').open)openImport()", 0.4)
        r = J(await b.js("""(async()=>{const c=document.createElement('canvas');c.width=c.height=100;const x=c.getContext('2d');
          [[25,45,105],[20,80,62],[216,142,64],[93,173,244]].forEach((rgb,i)=>{x.fillStyle='rgb('+rgb+')';x.fillRect((i%2)*50,(i>>1)*50,50,50)});
          const blob=await new Promise(r=>c.toBlob(r,'image/png'));loadImageFile(new File([blob],'t.png',{type:'image/png'}));await new Promise(r=>setTimeout(r,900));
          document.getElementById('impBg').checked=false;document.getElementById('impDither').checked=false;document.getElementById('impPixel').checked=false;runImport();await new Promise(r=>setTimeout(r,500));
          const q={};for(const v of imp.result.grid)if(v){const k=PALETTE[v-1].code;q[k]=(q[k]||0)+1}return JSON.stringify({w:imp.result.w,h:imp.result.h,q})})()"""))
        print('importador:', r)
        q = r['q']; big = lambda c: q.get(c, 0) > 300
        chk('Imagem → contas: azul-noite → C12 e verde-floresta → B9 (translúcidas), laranja → kit (não R3) e azul-celeste → kit (não R8)', big('C12') and big('B9') and not q.get('R3') and not q.get('R8') and sum(v for k, v in q.items() if k not in ('C12', 'B9')) > 900)
        await b.js("document.getElementById('dlgImport').close()", 0.2)
        er = await b.js("JSON.stringify(window.__erros)")
        chk('sem erros de página', er == '[]', er)
        print('RESUMO:', 'OK' if ok else 'FALHA')
    finally:
        await b.close()
asyncio.run(main())
