"""Copia a paleta de tools/data/palette.json para dentro do index.html (bloco entre /*PAL-BEGIN*/ e /*PAL-END*/) e garante que o
TPL_LEGEND do templates.js tenha as letras de TODAS as cores (o app precisa delas para gravar moldes com as cores novas).

uso:  python tools/sync_palette_to_app.py                 (depois de mexer em data/palette.json; aumente o `var b` do index.html se o templates.js mudou)
      python tools/sync_palette_to_app.py --sem-legenda   (só o index.html; não toca no templates.js)

O ÍNDICE de cada cor no app (1..144) é a posição nesta lista e é o que os desenhos salvos guardam: as 24 primeiras NUNCA mudam de lugar e as 120 do kit também não; as 24 translúcidas da bandeja nova
(2026-11-17, `serie: "translucida"`) ficam no fim (121..144).

A legenda do templates.js (LEI DO CATÁLOGO, CLAUDE.md): só a linha `window.TPL_LEGEND = …` muda (acrescenta as letras que faltam); moldes, categorias, TPL_BAKED e a lista de excluídos ficam EXATAMENTE como estão
(conferido por tplfile.parse antes e depois; se algo diferir, o arquivo volta como estava). A cópia de antes é um arquivo à parte em tools/backups/ (pre-legenda.js; se já existir, pre-legenda-<hora>.js):
NÃO usa tplfile.backup, que guarda só as últimas 30 cópias e apagaria o histórico de gravações dele.
"""
import os, re, sys, json, shutil, time
SP = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(SP)
sys.path.insert(0, SP)
import palette as P
import tplfile

BEGIN, END = '/*PAL-BEGIN*/', '/*PAL-END*/'
html_path = os.path.join(ROOT, 'index.html')
html = open(html_path, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in html else '\n'

n_kit = len(P.KIT120); n_all = len(P.ALL)
rows = ',\n'.join('  [%s,%s,%s,%s]' % (json.dumps(c['code']), json.dumps(c['name'], ensure_ascii=False), json.dumps(c['hex']), json.dumps(c.get('hex_foto', c['hex']))) for c in P.ALL)
VIVID = json.load(open(os.path.join(SP, 'data', 'palette.json'), encoding='utf-8')).get('vivacidade', 1.0)
est = ', '.join(json.dumps(c['code']) for c in P.ALL if c['est'])
transl = ', '.join(json.dumps(c['code']) for c in P.EXTRA)
block = (f"{BEGIN}\n"
         f"/* Paleta Pindou: as {n_kit} cores do kit + as {n_all - n_kit} TRANSLÚCIDAS da bandeja nova (2026-11-17) — gerada por tools/sync_palette_to_app.py a partir de tools/data/palette.json.\n"
         f"   As 24 primeiras são as do kit antigo (ordem da tabela impressa); o ÍNDICE (1..{n_all}) é o que o desenho guarda: não reordene. As translúcidas ficam no fim ({n_kit + 1}..{n_all}). */\n"
         f"const DEFAULT_PALETTE = [\n{rows}\n];\n"
         f"/* cores novas cujo hex foi ESTIMADO da foto do anúncio ou das fotos das contas (marcadas com ~ em Ajustar cores) */\n"
         f"const VIVID_DEFAULT = {int(round(VIVID * 100))};   /* vivacidade padrão (%): o 3º valor de cada cor já vem com ela; o 4º é a medida crua da foto (100%) */\n"
         f"/* contas que na prática são OUTRA: só o H12, que é o mesmo creme da A1 (aparece para escolher desde 2026-11-13, mas nenhuma conversão nem o 'Refazer as cores' o escolhe; os moldes antigos que tinham H12 já foram trocados). A B12 JÁ FOI apelido da B8 (2026-11-11 a 2026-11-26: a cartela ② imprimia 'B13' no círculo verde-escuro e ele não achou a B12); o adesivo da bandeja nova provou que ela existe e voltou a ser uma conta como as outras */\n"
         f"const ALIAS_OF = {json.dumps({c['code']: c['alias'] for c in P.ALL if c.get('alias')})};\n"
         f"const EST_CODES = new Set([{est}]);\n"
         f"/* as {n_all - n_kit} contas TRANSLÚCIDAS da bandeja nova (D10 R9 Y5 P10 R13 R2 Y1 R11 Q5 R1 R3 Y2 B9 R10 R4 Y3 C12 R6 R5 Q2 D4 R7 R8 Y4): aparecem como 'translúcida' nas trocas e nas listas */\n"
         f"const TRANSL_CODES = new Set([{transl}]);\n"
         f"/* letra de cada cor (a mesma do TPL_LEGEND do templates.js): o app a junta à legenda do catálogo, para gravar moldes com as cores novas mesmo que o templates.js ainda não as tenha */\n"
         f"const PAL_LEGEND = {json.dumps(P.LEGEND, ensure_ascii=False)};\n"
         f"{END}")
block = block.replace('\n', nl)
if BEGIN in html:
    html = re.sub(re.escape(BEGIN) + r'.*?' + re.escape(END), lambda m: block, html, flags=re.S)
else:
    m = re.search(r'const DEFAULT_PALETTE = \[.*?\n\];', html, re.S)
    if not m: sys.exit('bloco DEFAULT_PALETTE não encontrado')
    html = html[:m.start()] + block + html[m.end():]
open(html_path, 'w', encoding='utf-8', newline='').write(html)
print('index.html: %d cores (%d do kit + %d translúcidas)' % (n_all, n_kit, n_all - n_kit))

if '--sem-legenda' in sys.argv:
    print('templates.js: não tocado (--sem-legenda)'); sys.exit(0)
# templates.js: legenda com as letras de todas as cores (acrescenta as que faltam; só troca a linha do TPL_LEGEND — moldes, TPL_BAKED e o resto ficam como estão)
tpath = os.path.join(ROOT, 'templates.js')
text = open(tpath, encoding='utf-8', newline='').read()
m = re.search(r'window\.TPL_LEGEND\s*=\s*(\{.*?\});', text, re.S)
legend = json.loads(m.group(1))
missing = {l: c for l, c in P.LEGEND.items() if l not in legend}
if missing:
    before = tplfile.parse(tpath)
    bdir = os.path.join(SP, 'backups'); os.makedirs(bdir, exist_ok=True)
    bk = os.path.join(bdir, 'pre-legenda.js')
    if os.path.exists(bk): bk = os.path.join(bdir, 'pre-legenda-%s.js' % time.strftime('%Y%m%d-%H%M%S'))
    shutil.copy(tpath, bk)
    legend.update(missing)
    open(tpath, 'w', encoding='utf-8', newline='').write(text[:m.start()] + 'window.TPL_LEGEND = ' + json.dumps(legend, ensure_ascii=False) + ';' + text[m.end():])
    after = tplfile.parse(tpath)
    same = all(before[k] == after[k] for k in ('items', 'removed', 'cfg', 'baked')) and after['legend'] == legend
    if not same:
        shutil.copy(bk, tpath); sys.exit('ERRO: algo além da legenda mudou no templates.js: o arquivo voltou como estava (cópia %s)' % bk)
    print('templates.js: legenda ganhou %d letras (%d moldes, excluídos, categorias e carimbo idênticos; cópia antes: %s)' % (len(missing), len(after['items']), bk))
else:
    print('templates.js: legenda já tem as %d letras' % len(P.LEGEND))
