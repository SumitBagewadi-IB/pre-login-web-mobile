"""Builds the marketing pages into ../../web-pages/ (pages, assets).
Run:  cd source/web && python3 build.py
New pages: add a pages_<name>.py module that calls shell.reg(...) at import time and list the module in boot.MODULES."""
import os, shutil, sys, glob, importlib, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import boot, shell, menu, data, pages_a, pages_b, pages_c
OUT = os.path.normpath(os.path.join(HERE, '..', '..', 'web-pages'))
os.makedirs(OUT + '/assets', exist_ok=True)
PAGES = {'index.html': pages_a.home, 'pricing.html': pages_a.pricing, 'calculators.html': pages_a.calculators, 'sip-calculator.html': pages_a.sip,
         'stock.html': pages_b.stock, 'derivative-trading.html': pages_b.fno, 'mutual-fund.html': pages_b.mf, 'ipo.html': pages_b.ipo,
         'market-movers.html': pages_b.movers, 'indices.html': pages_b.indices,
         'mf-hdfc-aggressive-hybrid-fund.html': pages_c.mf_scheme, 'ipo-lalbaba-engineering-ltd.html': pages_c.ipo_detail, 'index-nifty-50.html': pages_c.index_detail}
for r in shell.REG.values(): PAGES[r['file']] = r['fn']
total = 0
for name, fn in PAGES.items():
    h = fn()
    open(f'{OUT}/{name}', 'w', encoding='utf-8').write(h); total += len(h)
print(len(PAGES), 'pages,', round(total / 1024), 'KB')
# CSS: the canonical design system, then one partial per module (source/web/css/*.css)
css = open(os.path.join(HERE, '..', '..', 'design-system', 'design-system.css'), encoding='utf-8').read()
for f in sorted(glob.glob(os.path.join(HERE, 'css', '*.css'))):
    css += f'\n/* ---- {os.path.basename(f)} ---- */\n' + open(f, encoding='utf-8').read()
open(OUT + '/assets/design-system.css', 'w', encoding='utf-8').write(css)
shutil.copy(os.path.join(HERE, 'site.js'), OUT + '/assets/site.js')
for f in glob.glob(os.path.join(HERE, 'js', '*.js')): shutil.copy(f, OUT + '/assets/' + os.path.basename(f))
idx = menu.search_index(shell.L, shell.SITE, data)
have = {i['u'] for i in idx}
for p, r in shell.REG.items():
    if r['label'] and shell.L(p) not in have: idx.append(dict(t=r['label'], s=r['desc'], u=shell.L(p), g=r['group'], k=r['k']))
open(OUT + '/assets/search-index.js', 'w', encoding='utf-8').write('window.IB_INDEX=' + json.dumps(idx, ensure_ascii=False, separators=(',', ':')) + ';')
print('search index:', len(idx), 'entries; written to', OUT)
