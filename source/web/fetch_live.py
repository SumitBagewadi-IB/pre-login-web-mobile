"""Fetches one live example of each detail-page type from indiabullssecurities.com and saves the data as JSON in ../raw/web/.
Run: python3 fetch_live.py [mf-slug ipo-slug index-slug]. Public pages only. The same extractors scale to every scheme, IPO and index in the sitemaps."""
import json, os, re, sys, urllib.request, html as H
from html.parser import HTMLParser
RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'raw', 'web')
SITE = 'https://www.indiabullssecurities.com'

def get(path):
    rq = urllib.request.Request(SITE + path, headers={'User-Agent': 'Mozilla/5.0'})
    return urllib.request.urlopen(rq, timeout=60).read().decode('utf-8', 'replace')

class _T(HTMLParser):
    def __init__(s): super().__init__(); s.o = []; s.skip = 0
    def handle_starttag(s, t, a):
        if t in ('script', 'style', 'svg', 'noscript'): s.skip += 1
        if t in ('p', 'div', 'li', 'tr', 'h1', 'h2', 'h3', 'h4', 'section', 'br', 'td', 'th'): s.o.append('\n')
    def handle_endtag(s, t):
        if t in ('script', 'style', 'svg', 'noscript'): s.skip -= 1
    def handle_data(s, d):
        if not s.skip and d.strip(): s.o.append(d.strip() + ' ')

def lines(h):
    p = _T(); p.feed(h)
    return [l.strip() for l in re.sub(r'\n\s*\n+', '\n', ''.join(p.o)).split('\n') if l.strip()]

def flight(h):
    ch = re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)', h, flags=re.S)
    return ''.join(ch).encode().decode('unicode_escape', errors='ignore')

def jsonld_faq(h):
    out = []
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', h, flags=re.S):
        try: j = json.loads(m.group(1))
        except Exception: continue
        for x in (j if isinstance(j, list) else [j]):
            if x.get('@type') == 'FAQPage':
                out += [(q['name'], q['acceptedAnswer']['text']) for q in x['mainEntity']]
    return out

def after(L, label, n=1):
    i = L.index(label); return L[i + n]

def mf(slug):
    h = get('/mutual-fund/' + slug); L = lines(h); d = {'slug': slug}
    d['name'] = after(L, 'Mutual Funds')
    i = L.index(d['name'], L.index('Mutual Funds') + 2)
    d['category'] = re.sub(r'\s*Rank.*', '', L[i + 1]); d['rank'] = (re.search(r'Rank\s*#\s*(\d+)', L[i + 1]) or [0, None])[1]
    d['rating'] = L[i + 2].replace(' ', '')
    d['nav_date'] = re.search(r'\((\d{4}-\d{2}-\d{2})\)', ' '.join(L[i:i + 8])).group(1)
    d['nav'] = after(L, [l for l in L if l.startswith('NAV (')][0]).replace('₹', '').strip()
    aum_i = L.index('AUM'); d['aum'] = L[aum_i + 1].split('Exp.')[0].replace('₹', '').strip(); d['expense'] = re.search(r'Exp\. Ratio:\s*([\d.]+)', L[aum_i + 1]).group(1)
    d['risk'] = after(L, 'RISK LEVEL')
    # returns
    ri = L.index('Returns & Performance'); rets = []
    for l in L[ri + 1:ri + 12]:
        m = re.match(r'(1 Year|3 Year|5 Year|Since Launch)\s+(-?[\d.]+)%\s+(-?[\d.]+)\s*%\s*vs cat avg(?:\s+Rank\s*#\s*(\d+))?', l)
        if m: rets.append(dict(period=m.group(1), ret=float(m.group(2)), vs=float(m.group(3)), rank=m.group(4)))
    # the list shows the gap unsigned; the chart block below it carries the sign ("-0.08% -4.64 %")
    ci_ = L.index('Fund vs Category Average')
    for p, v in zip(('1 Year', '3 Year', '5 Year'), (L[ci_ + 2], L[ci_ + 4], L[ci_ + 6])):
        sg = float(re.findall(r'-?[\d.]+', v.replace('%', ''))[1])
        for r in rets:
            if r['period'] == p: r['vs'] = sg
    pros_txt = ' '.join(L[L.index('Pros & Cons'):L.index('Fund Details')]).lower()
    for r in rets:
        if r['period'] == 'Since Launch': r['vs'] = r['vs'] if 'outperforms category avg since launch' in pros_txt else -r['vs']
    d['returns'] = rets
    pi = L.index('Pros & Cons'); fi = L.index('Fund Details')
    blk = L[pi:fi]; ci = blk.index('Cons')
    d['pros'] = [x.replace('✔', '').strip() for x in blk[2:ci]]; d['cons'] = [x.replace('✖', '').strip() for x in blk[ci + 1:]]
    det = {}
    oi = L.index('INVESTMENT OBJECTIVE')
    for l in L[fi + 1:oi]:
        for k in ['ISIN', 'NAV Date', 'NAV', 'AUM', 'Expense Ratio', 'Risk', 'Rating', 'Min SIP Amount', 'Max SIP Amount', 'Min Additional Inv.', 'SIP Allowed', 'Plan Type', 'Plan Option', 'Is NFO', 'Fund House Incorp.']:
            if l.startswith(k + ' '): det[k] = l[len(k) + 1:].strip(); break
    d['details'] = det
    d['objective'] = L[oi + 1]
    ei = L.index('Exit Load & Tax'); mi = L.index('Fund Manager')
    ex = {}
    for l in L[ei + 1:mi]:
        for k in ['Exit Load', 'Stamp duty on investment', 'Tax implications']:
            if l.startswith(k + ' '): ex[k] = l[len(k) + 1:].strip()
    d['exit'] = ex
    ti = L.index('Top Holdings'); si = L.index('Similar Funds')
    d['manager'] = dict(name=L[mi + 1], bio=' '.join(L[mi + 2:ti]))
    rows = L[ti + 5:si]; d['holdings'] = [dict(company=rows[k], sector=rows[k + 1], value=rows[k + 2].replace('₹', ''), pct=rows[k + 3]) for k in range(0, len(rows) - 3, 4)]
    fl = flight(h); sim = []
    for m in re.finditer(r'"schName":"([^"]+)","subCategory":"([^"]*)".*?"slug":"([^"]+)"', fl):
        pass
    j = L.index('Frequently Asked Questions'); fa = L[si + 1:j]
    k = 0
    while k + 3 < len(fa):
        if fa[k + 2] == '3Y Return':
            sim.append(dict(name=fa[k], cat=fa[k + 1], r3=fa[k + 3].replace('+', '').replace(' ', ''), rating=fa[k + 4] if k + 4 < len(fa) else '')); k += 5
        else: k += 1
    d['similar'] = [s for s in sim if s['name'] != 'Based on Industry & Market Cap']
    d['faq'] = jsonld_faq(h)
    return d

def ipo(slug):
    h = get('/ipo/' + slug); fl = flight(h)
    i = fl.index('"ipoDetailsData"'); j = fl.index('"compDetails"', i)
    # balanced-brace extraction
    k = fl.index('{', i); depth = 0
    for n in range(k, len(fl)):
        depth += (fl[n] == '{') - (fl[n] == '}')
        if depth == 0: blob = fl[k:n + 1]; break
    d = json.loads(blob)
    L = lines(h)
    # d['about'] is already in the blob (the on-page 'Highlights' text is copied from another issue, so the page text is not used)
    d['slug'] = slug
    return d

def index(slug):
    h = get('/indices/' + slug); L = lines(h); d = {'slug': slug}
    n = next(i for i, l in enumerate(L) if l.startswith('Home Indices'))
    d['name'] = L[n + 1]; d['symbol'] = L[n + 2].replace('Symbol:', '').strip()
    num = lambda t: float(re.sub(r'[^\d.\-]', '', t))
    d['ltp'] = num(L[n + 3])
    m = re.match(r'([+-]?[\d.,]+)\s*\(\s*([+-]?[\d.]+)%\s*\)', L[n + 4]); d['chg'] = num(m.group(1)); d['chg_pct'] = num(m.group(2))
    ps = L.index('Price Summary'); seq = L[ps + 1:ps + 20]
    def val(lbl):
        for x, l in enumerate(seq):
            if l.startswith(lbl):
                v = l[len(lbl):].strip() or seq[x + 1]
                return num(v) if re.search(r'\d', v) else None
    d['open'] = val('Open'); d['prev_close'] = val('Prev Close'); d['high'] = val("Today's High"); d['low'] = val("Today's Low"); d['w52_high'] = val('52W High'); d['w52_low'] = val('52W Low')
    d['as_of'] = (re.search(r'As of ([^,]+, [\d:]+ [ap]m)', ' '.join(L)) or [0, None])[1]
    d['faq'] = jsonld_faq(h)
    return d

if __name__ == '__main__':
    a = sys.argv[1:] or ['hdfc-aggressive-hybrid-fund', 'lalbaba-engineering-ltd', 'nifty-50']
    os.makedirs(RAW, exist_ok=True)
    for name, fn, s in (('mf', mf, a[0]), ('ipo', ipo, a[1]), ('index', index, a[2])):
        data = fn(s); json.dump(data, open(os.path.join(RAW, f'{name}.json'), 'w'), ensure_ascii=False, indent=1); print(name, s, 'ok')
