"""Blog: hub (/blog), authors (/authors + 3 author pages) and the article template (every /blog/<slug>).
Data: ../raw/blog/*.json written by fetch_blog.py (one JSON per article, index.json, authors.json, hub.json).
article(rec) takes ONE record and returns a full page, so the loop below builds every cached article.
Also writes js/blog-index.js (the hub list, generated here at import) which blog.js filters in the browser."""
import json, os, re, html as _H
from shell import *
from shell import _I

RAW = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'raw', 'blog'))
JS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'js')
IMG_BASE = 'https://storage.googleapis.com/indiabullssecurities/uploads/blogs/images/'
MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
SEARCH_LABELS = 40          # header search lists this many most recent articles

def _load(n, default):
    try: return json.load(open(os.path.join(RAW, n + '.json'), encoding='utf-8'))
    except Exception: return default

def dl(iso):
    try: y, m, d = iso.split('-'); return f'{int(d)} {MON[int(m) - 1]} {y}'
    except Exception: return ''

# ---------------------------------------------------------------- categories (case variants merged, sentence case)
ACR = {'ipo', 'etf', 'sip', 'rbi', 'fii', 'gmp', 'oi', 'kra', 'nse', 'bse', 'elss', 'ppf', 'nps', 'fpo', 'ulip', 'gst'}
CAT_FIX = {'mutual fund': 'Mutual funds', 'muhurat-trading-2026': 'Muhurat trading 2026', 'government id-related': 'Government ID-related',
           'gen z': 'Gen Z', 'investment strategy': 'Investment strategies', 'open interest': 'Open interest', 'financial planning 101': 'Financial planning 101'}
def catname(c):
    c = re.sub(r'\s+', ' ', (c or '').strip())
    if not c: return ''
    low = c.lower()
    if low in CAT_FIX: return CAT_FIX[low]
    out = []
    for i, w in enumerate(c.split(' ')):
        lw = w.lower()
        if lw in ACR or (len(w) <= 3 and w.isalpha() and w.isupper()): out.append(w.upper())
        elif i == 0: out.append(w[:1].upper() + w[1:].lower() if not w.isupper() else w[:1] + w[1:].lower())
        else: out.append(w.lower())
    return ' '.join(out)

# ---------------------------------------------------------------- data
ARTS = {}
for _f in sorted(os.listdir(RAW)) if os.path.isdir(RAW) else []:
    if _f.endswith('.json') and _f not in ('index.json', 'authors.json', 'hub.json'):
        try:
            _d = json.load(open(os.path.join(RAW, _f), encoding='utf-8'))
            if _d.get('slug') and _d.get('body'): ARTS[_d['slug']] = _d
        except Exception: pass
ORDER = sorted(ARTS, key=lambda s: (ARTS[s].get('published') or '', s), reverse=True)     # newest first
AUTHORS = _load('authors', [])
HUB = _load('hub', [])

def cats_of(d):
    out = []
    for c in (d.get('cats') or [d.get('category')]):
        n = catname(c)
        if n and n not in out: out.append(n)
    return out or ['General']
for _d in ARTS.values(): _d['_cats'] = cats_of(_d)

FILES = {}
for _s in sorted(ARTS):
    _b = ('blog-' + _s)[:72].rstrip('-'); _n = _b; _k = 2
    while _n + '.html' in FILES.values(): _n = f'{_b}-{_k}'; _k += 1
    FILES[_s] = _n + '.html'
def art_path(s): return '/blog/' + s
def art_href(s): return L(art_path(s))

CAT_COUNT = {}
for _d in ARTS.values():
    for _c in _d['_cats']: CAT_COUNT[_c] = CAT_COUNT.get(_c, 0) + 1
CATS = sorted(CAT_COUNT, key=lambda c: (-CAT_COUNT[c], c))
CHIP_CATS = [c for c in CATS if CAT_COUNT[c] >= 10 and c != 'General'][:8]
AUTH_NAMES = []
for _s in ORDER:
    _n = ARTS[_s]['author']['name']
    if _n not in AUTH_NAMES: AUTH_NAMES.append(_n)
AUTH_NAMES.sort(key=lambda n: (-sum(1 for s in ARTS if ARTS[s]['author']['name'] == n), n))
def author_rec(name):
    for a in AUTHORS:
        if a['name'] == name: return a
    return None
def author_count(name): return sum(1 for s in ARTS if ARTS[s]['author']['name'] == name)
def thumb_of(d): return d.get('thumb') or d.get('image') or ''
def desc_of(d, n=150):
    t = re.sub(r'\s+', ' ', d.get('subtitle') or d.get('desc') or d.get('lede') or '').strip()
    return t if len(t) <= n else t[:n].rsplit(' ', 1)[0].rstrip(',;:( ') + '…'

def write_index():
    """js/blog-index.js: compact list the hub and author pages filter in the browser."""
    authors = [n for n in AUTH_NAMES]
    items = []
    for s in ORDER:
        d = ARTS[s]; th = thumb_of(d)
        th = th[len(IMG_BASE):] if th.startswith(IMG_BASE) else th
        items.append([FILES[s], d['title'], desc_of(d, 140), [CATS.index(c) for c in d['_cats']], d.get('published') or '', d.get('read') or 0, th, authors.index(d['author']['name'])])
    payload = 'window.IB_BLOG=' + json.dumps({'c': CATS, 'a': [[n, (author_rec(n) or {}).get('slug', '')] for n in authors], 'i': items}, ensure_ascii=False, separators=(',', ':')) + ';\n'
    p = os.path.join(JS_DIR, 'blog-index.js')
    try:
        if not os.path.exists(p) or open(p, encoding='utf-8').read() != payload:
            os.makedirs(JS_DIR, exist_ok=True)
            tmp = p + '.tmp%d' % os.getpid()
            open(tmp, 'w', encoding='utf-8').write(payload); os.replace(tmp, p)
    except Exception: pass

# ---------------------------------------------------------------- small helpers
def initials(name):
    w = [x for x in re.split(r'\s+', name) if x and x[0].isalpha()]
    return (w[0][0] + (w[1][0] if len(w) > 1 else '')).upper() if w else 'IB'

def fix_inline(h):
    """Point links that stay on the site at the local page when it exists; open others in the same tab with noopener."""
    def rep(m):
        href = _H.unescape(m.group(1))
        if href.startswith(SITE): href = href[len(SITE):] or '/'
        if href.startswith('/'): new = L(href)
        elif href.startswith(('http://', 'https://', 'mailto:', 'tel:')): new = href
        else: return m.group(0)
        ext = new.startswith('http') and not new.startswith(SITE)
        return f'<a href="{E(new)}"' + (' rel="noopener"' if ext else '') + '>'
    return re.sub(r'<a href="([^"]*)">', rep, h)

def plain(h): return _H.unescape(re.sub(r'<[^>]+>', '', h or '')).strip()

def svg(path): return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{path}</svg>'
I_LINK = svg('<path d="M10 14a4.5 4.5 0 0 0 6.4 0l3-3a4.5 4.5 0 0 0-6.4-6.4l-1 1"/><path d="M14 10a4.5 4.5 0 0 0-6.4 0l-3 3a4.5 4.5 0 0 0 6.4 6.4l1-1"/>')

def card(d):
    th = thumb_of(d)
    meta = ' · '.join(x for x in [dl(d.get('published')), f'{d["read"]} min read' if d.get('read') else ''] if x)
    img = f'<img src="{E(th)}" alt="" loading="lazy" width="489" height="250">' if th else ''
    c = d['_cats'][0]
    return (f'<a class="ds-card ds-art-card" href="{E(art_href(d["slug"]))}"><span class="ds-art-th">{img}</span><span class="ds-art-ct">'
            f'<span class="ds-tag">{E(c)}</span><h3>{E(d["title"])}</h3>' + (f'<p>{E(desc_of(d, 140))}</p>' if desc_of(d, 140) else '') + f'<span class="ds-art-mt">{E(meta)}</span></span></a>')

def related(d, n=3):
    me = set(d['_cats']); tags = {t.lower() for t in d.get('tags') or []}
    tw = set(re.findall(r'[a-z]{4,}', d['title'].lower()))
    sc = []
    for s in ORDER:
        if s == d['slug']: continue
        o = ARTS[s]
        score = 3 * len(me & set(o['_cats'])) + 2 * len(tags & {t.lower() for t in o.get('tags') or []}) + len(tw & set(re.findall(r'[a-z]{4,}', o['title'].lower())))
        if o['author']['name'] == d['author']['name']: score += 0.5
        sc.append((-score, -(len(o.get('published') or '') and int((o['published'] or '0').replace('-', ''))), s))
    sc.sort()
    return [ARTS[s] for _, _, s in sc[:n]]

def tool_links(d):
    c = ' '.join(d['_cats']).lower() + ' ' + d['title'].lower()
    out = []
    if re.search(r'mutual|sip|etf|fund', c): out += [('Mutual funds', '/mutual-fund'), ('SIP calculator', '/calculators/sip-calculator')]
    if re.search(r'option|future|f&o|derivative|straddle|spread|butterfly|condor', c): out += [('Futures and options', '/derivative-trading'), ('Brokerage calculator', '/calculators/brokerage-calculator')]
    if re.search(r'ipo|gmp', c): out += [('IPO list', '/ipo')]
    out += [('Stocks', '/stock'), ('All calculators', '/calculators'), ('Pricing', '/pricing')]
    seen, res = set(), []
    for t, p in out:
        if p not in seen: seen.add(p); res.append((t, p))
    return res[:4]

DISC = ('Investments in the securities market are subject to market risks. Read all the related documents carefully before investing. Brokerage will not exceed the SEBI prescribed limit.',
        'Indiabulls Securities Limited acts as a distributor of these products. Non-broking products such as mutual funds are not exchange traded products, and all disputes with respect to the distribution activity would not have access to Exchange investor redressal or Arbitration mechanism. AMFI Registration Number ARN-160411.')

def disclaimer():
    return ('<section class="ds-art-disc ds-section"><div class="ds-card"><h2>Disclaimer</h2>' +
            ''.join(f'<p>{E(p)}</p>' for p in DISC) +
            '<p>This article is for education and is not investment advice or a recommendation to buy or sell any security. The authors named here are not SEBI-registered Research Analysts.</p></div></section>')

# ---------------------------------------------------------------- article body
KEY = re.compile(r'^(key (takeaways?|points|highlights)|at a glance|quick summary|the takeaway|in short|tl;?dr)', re.I)
def render_list(kind, items):
    cls = 'ds-art-ol' if kind == 'ol' else 'ds-list'
    return f'<{kind} class="{cls}">' + ''.join(f'<li>{fix_inline(i)}</li>' for i in items) + f'</{kind}>'

def render_table(b):
    head, rows = b.get('head'), b.get('rows') or []
    cap = 'Table'
    t = f'<div class="ds-tw"><table><caption class="ds-sr">{cap}</caption>'
    if head: t += '<thead><tr>' + ''.join(f'<th scope="col">{fix_inline(h)}</th>' for h in head) + '</tr></thead>'
    t += '<tbody>'
    for r in rows:
        t += '<tr>' + (f'<th scope="row">{fix_inline(r[0])}</th>' if head else f'<td>{fix_inline(r[0])}</td>') + ''.join(f'<td>{fix_inline(c)}</td>' for c in r[1:]) + '</tr>'
    return t + '</tbody></table></div>'

def render_block(b, title='', boxed=False):
    t = b.get('t')
    try:
        if t == 'p': return f'<p>{fix_inline(b["x"])}</p>'
        if t in ('ul', 'ol'): return render_list(t, b['items'])
        if t == 'h3': return f'<h3 class="ds-h3" id="{E(b["id"])}" data-toc="3">{b["x"]}</h3>'
        if t == 'table': return render_table(b)
        if t == 'kv':
            kv = '<div class="ds-kv">' + ''.join(f'<div><span>{E(a)}</span><b>{E(c)}</b></div>' for a, c in b['items']) + '</div>'
            return kv if boxed else f'<div class="ds-card ds-art-kv">{kv}</div>'
        if t == 'grid':
            use = '<div class="ds-card"><h3>When to use it</h3><ul class="ds-checks">' + ''.join(f'<li>{E(x)}</li>' for x in b['use']) + '</ul></div>' if b.get('use') else ''
            avoid = '<div class="ds-card"><h3>When to avoid it</h3><ul class="ds-list">' + ''.join(f'<li>{E(x)}</li>' for x in b['avoid']) + '</ul></div>' if b.get('avoid') else ''
            extra = ''.join(f'<div><span>{lab}</span><b>{E(b[k])}</b></div>' for k, lab in (('iv', 'Implied volatility'), ('dte', 'Days to expiry')) if b.get(k))
            return (f'<div class="ds-prc ds-art-grid">{use}{avoid}</div>' + (f'<div class="ds-card ds-art-kv"><div class="ds-kv ds-art-kv1">{extra}</div></div>' if extra else ''))
        if t == 'sim':
            return (f'<div class="ds-card ds-art-sim" data-sim="{E(json.dumps({"slug": b["slug"], "vals": b["vals"]}))}"><p class="ds-p">Payoff simulator needs JavaScript. '
                    'The example in this article uses the figures shown in the tables.</p></div>')
        if t == 'img': return f'<figure class="ds-art-img"><img src="{E(b["src"])}" alt="{E(b.get("alt") or "")}" loading="lazy"></figure>'
        if t == 'quote': return f'<blockquote class="ds-art-quote"><p>{fix_inline(b["x"])}</p></blockquote>'
        if t == 'also':
            x = re.sub(r'^(<b>)?\s*(also read|read also|related|read more|you may also like)\s*[:\-]\s*(</b>)?\s*', '', fix_inline(b['x']), flags=re.I)
            return f'<div class="ds-art-also"><b>Also read</b><p>{x}</p></div>'
        if t == 'embed':
            src = b['src']
            return f'<div class="ds-art-embed"><iframe src="{E(src)}" title="Video: {E(title)}" loading="lazy" allowfullscreen></iframe></div>' if src.startswith('https://') else ''
    except Exception: pass
    return ''

def split_sections(blocks):
    """-> (intro blocks, [(h2 block, [blocks])]). A block list that starts with h3 or has no h2 is all intro."""
    intro, secs = [], []
    for b in blocks:
        if b['t'] == 'h2': secs.append((b, []))
        elif secs: secs[-1][1].append(b)
        else: intro.append(b)
    return intro, secs

def toc_items(intro, secs):
    items = [(h['id'], h['x'], 2) for h, _ in secs]
    if len(items) < 2:
        items = [(b['id'], b['x'], 3) for b in intro + [x for _, bs in secs for x in bs] if b['t'] == 'h3']
    return items if len(items) >= 2 else []

def toc_html(items, heading=True, card=False):
    if not items: return ''
    lis = ''.join(f'<li class="h{lv}"><a href="#{E(i)}">{E(plain(x))}</a></li>' for i, x, lv in items)
    return f'<nav class="{"ds-card " if card else ""}ds-art-toc" aria-label="On this page">' + ('<h2>On this page</h2>' if heading else '') + f'<ol>{lis}</ol></nav>'

def render_body(d):
    intro, secs = split_sections(d['body'])
    parts = [''.join(render_block(b, d['title']) for b in intro)]
    n = len(secs)
    cta_at = (n // 3) if n >= 3 else -1
    cta = ('<section class="ds-section"><div class="ds-card ds-art-cta"><div><h2>Ready to put this into practice?</h2><p>Open a free Demat account and invest or trade at ₹11 flat per executed order*. No account opening charges.</p></div>'
           f'<div class="ds-actions"><a class="ds-btn ds-btn-p" href="{ONBOARD}" data-cta="article">Open free account</a><a class="ds-btn ds-btn-s" href="{APP}" rel="noopener">Download app</a></div></div></section>')
    for i, (h, bs) in enumerate(secs):
        sid = E(h['id'])
        if KEY.match(plain(h['x'])) and bs and bs[0]['t'] in ('ul', 'ol', 'p', 'kv'):
            k = 0
            while k < len(bs) and k < 4 and bs[k]['t'] in ('p', 'ul', 'ol', 'kv'): k += 1
            box = ''.join(render_block(b, boxed=True) for b in bs[:k]); rest = ''.join(render_block(b) for b in bs[k:])
            parts.append(f'<section class="ds-section" id="{sid}" data-toc="2"><div class="ds-card ds-art-key"><h2>{h["x"]}</h2>{box}</div>{rest}</section>')
        else:
            parts.append(f'<section class="ds-section"><h2 class="ds-h2" id="{sid}" data-toc="2">{h["x"]}</h2>' + ''.join(render_block(b) for b in bs) + '</section>')
        if i == cta_at: parts.append(cta)
    if cta_at < 0: parts.append(cta)
    return ''.join(parts), toc_items(intro, secs)

# ---------------------------------------------------------------- article page
def rail(page, toc):
    return (f'<aside class="ds-rail ds-art-rail" aria-label="Contents and account opening">' + toc +
            lead_card(page, 'Start investing with Indiabulls', 'Open a free Demat account in minutes. No account opening charges.', uid=page + '-rail') + '</aside>')

def mobile_lead(page):
    return f'<section class="ds-section ds-only-m">{lead_card(page, "Start investing with Indiabulls", "Open a free Demat account in minutes. No account opening charges.", uid=page + "-m")}</section>'

def share_row(canon, title):
    q = lambda s: _H.escape(__import__('urllib.parse').parse.quote(s, safe=''))
    u, t = q(canon), q(title)
    def a(label, href, ic): return f'<a class="ds-icon-btn" href="{href}" target="_blank" rel="noopener" aria-label="Share on {label}">{ico(ic)}</a>'
    return (f'<div class="ds-art-share" role="group" aria-label="Share this article" data-share data-url="{E(canon)}" data-title="{E(title)}"><span>Share</span>'
            + a('WhatsApp', f'https://wa.me/?text={t}%20{u}', 'wa') + a('X', f'https://twitter.com/intent/tweet?text={t}&amp;url={u}', 'x')
            + a('LinkedIn', f'https://www.linkedin.com/sharing/share-offsite/?url={u}', 'in') + a('Facebook', f'https://www.facebook.com/sharer/sharer.php?u={u}', 'fb')
            + f'<button type="button" class="ds-icon-btn" data-copy aria-label="Copy link" title="Copy link">{I_LINK}</button>'
            + '<button type="button" class="ds-btn ds-btn-s ds-btn-sm" data-native hidden>Share</button><p class="ds-art-copied" role="status" aria-live="polite"></p></div>')

def faq_pairs(d):
    out = []
    for q, a in d.get('faq') or []:
        q = re.sub(r'^\s*(?:Q\.?\s*)?\d+[.)]\s*', '', q or '').strip()
        a = (a or '').strip()
        if q and a: out.append((E(q), [E(x.strip()) for x in re.split(r'\n+', a) if x.strip()] or [E(a)]))
    return out

def article(d):
    slug = d['slug']; title = d['title']; page_slug = FILES[slug][:-5]
    path = art_path(slug); canon = SITE + path
    cat = d['_cats'][0]
    body_html, toc = render_body(d)
    au = d['author']; arec = author_rec(au['name']); a_href = L('/blog/author/' + au['slug']) if au.get('slug') and arec else ''
    by = (f'<div class="ds-art-by"><span class="ds-art-av" aria-hidden="true">{initials(au["name"])}</span><div><span>Written by</span><b>' +
          (f'<a href="{E(a_href)}">{E(au["name"])}</a>' if a_href else E(au['name'])) + '</b></div></div>')
    meta = by
    if d.get('read'): meta += f'<span>{d["read"]} min read</span>'
    if d.get('published'): meta += f'<span>Published <time datetime="{E(d["published"])}">{dl(d["published"])}</time></span>'
    if d.get('updated') and d['updated'] != d.get('published'): meta += f'<span>Updated <time datetime="{E(d["updated"])}">{dl(d["updated"])}</time></span>'
    crumbs = (f'<ol class="ds-crumb" aria-label="Breadcrumb"><li><a href="{L("/")}">Home</a></li><li><a href="{L("/blog")}">Blog</a></li>'
              f'<li aria-current="page">{E(title if len(title) <= 48 else title[:45].rsplit(" ", 1)[0] + "…")}</li></ol>')
    head = (f'<header class="ds-art-head">{crumbs}<div style="margin-top:16px"><a class="ds-tag on" href="{L("/blog")}?cat={E(__import__("urllib.parse").parse.quote(cat))}" >{E(cat)}</a>'
            f'<h1 class="ds-h1">{E(title)}</h1><div class="ds-art-meta">{meta}</div>{share_row(canon, title)}</div></header>')
    fig = (f'<figure class="ds-art-fig"><img src="{E(d["image"])}" alt="{E(d.get("image_alt") or title)}" fetchpriority="high"></figure>' if d.get('image') else '')
    tocm = (f'<details class="ds-acc ds-art-tocm ds-only-m"><summary>On this page <small>{len(toc)} sections</small></summary>{toc_html(toc, False)}</details>' if toc else '')
    lede = d.get('lede') or (d.get('desc') if d.get('desc') and d['desc'] != title else '')
    lede_h = f'<p class="ds-art-lede">{E(lede)}</p>' if lede else ''

    main = f'{fig}{tocm}{lede_h}<div class="ds-art-body" id="art-body">{body_html}</div>'
    main += mobile_lead(page_slug)
    fq = faq_pairs(d)
    if fq: main += section('Frequently asked questions', faq(fq), id='faq')
    if d.get('tags'):
        main += '<div class="ds-art-tags" aria-label="Tags">' + ''.join(f'<a href="{L("/blog")}?q={E(__import__("urllib.parse").parse.quote(t))}">#{E(t)}</a>' for t in d['tags'][:8]) + '</div>'
    # author card
    bio = (arec or {}).get('bio') or []
    ab = (f'<div class="ds-card"><div class="ds-art-ab"><span class="ds-art-av" aria-hidden="true">{initials(au["name"])}</span><div>'
          f'<h3>' + (f'<a href="{E(a_href)}">{E(au["name"])}</a>' if a_href else E(au['name'])) + '</h3>'
          f'<small>{E((arec or {}).get("title") or "Indiabulls Securities Limited")}</small>'
          f'<p>{E(bio[0]) if bio else "Articles from the Indiabulls Securities team: plain-language guides on stocks, F&amp;O, IPOs, mutual funds and personal finance."}</p>' +
          (f'<a class="ds-link ds-arrow" href="{E(a_href)}">All {author_count(au["name"])} articles by {E(au["name"].split()[0])}</a>' if a_href else f'<a class="ds-link ds-arrow" href="{L("/blog")}">More articles</a>') +
          '</div></div></div>')
    main += section('About the author', ab, id='author')
    rel = related(d)
    if rel: main += section('Related articles', '<div class="ds-grid ds-grid-3 ds-art-rel">' + ''.join(card(r) for r in rel) + f'</div><p style="margin:12px 0 0"><a class="ds-link ds-arrow" href="{L("/blog")}">See all articles</a></p>', id='related')
    tl = tool_links(d)
    main += section('Next steps', '<p class="ds-links">' + ''.join(f'<a href="{E(L(p))}">{t}</a>' for t, p in tl) + '</p>')
    detail = f'<div class="ds-detail"><div>{main}{band("Open your free Demat account", "Invest in stocks, F&amp;O, IPOs and mutual funds from one account at ₹11 flat per executed order*.", ("Open free account", ONBOARD), ("Download app", APP))}{disclaimer()}</div>{rail(page_slug, toc_html(toc, True, True))}</div>'
    body = '<div class="ds-art-prog" aria-hidden="true"><i></i></div>' + head + detail
    ld = [{'@context': 'https://schema.org', '@type': 'Article', 'headline': title[:110], 'description': desc_of(d, 300) or title,
           'image': [d['image']] if d.get('image') else [], 'datePublished': d.get('published') or None, 'dateModified': d.get('updated') or d.get('published') or None,
           'mainEntityOfPage': {'@type': 'WebPage', '@id': canon}, 'url': canon, 'articleSection': cat,
           'author': ({'@type': 'Person', 'name': au['name'], 'url': f'{SITE}/blog/author/{au["slug"]}'} if au.get('slug') else {'@type': 'Organization', 'name': 'Indiabulls Securities Limited', 'url': SITE}),
           'publisher': {'@type': 'Organization', 'name': 'Indiabulls Securities Limited', 'url': SITE, 'logo': {'@type': 'ImageObject', 'url': LOGO % 'light'}}},
          {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
              {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE + '/'}, {'@type': 'ListItem', 'position': 2, 'name': 'Blog', 'item': SITE + '/blog'},
              {'@type': 'ListItem', 'position': 3, 'name': title, 'item': canon}]}]
    ld[0] = {k: v for k, v in ld[0].items() if v not in (None, [], '')}
    if fq: ld.append(faq_ld([(plain(q), ' '.join(a)) for q, a in fq]))
    return page(page_slug, f'{title} | Indiabulls Securities', desc_of(d, 158) or title, body, '/blog', ld, og_title=title, scripts=('assets/blog.js',), path=path)

# ---------------------------------------------------------------- hub
def topics_section():
    groups = []
    for g in HUB:
        ls = ''.join(f'<a href="{E(L(h))}">{E(t[:1].upper() + t[1:])}</a>' for t, h in g['links'])
        groups.append((g['title'], f'<p class="ds-links">{ls}</p>'))
    if not groups: return ''
    return section('Popular topics', tabs('blog-topics', [g for g, _ in groups], [p for _, p in groups], 'Popular topics'),
                   lede='Hand-picked guides, grouped by what you want to learn.', id='topics')

def hub_faq():
    return [
        ('Who writes the articles on the Indiabulls Securities blog?', 'The articles are written by the Indiabulls Securities team: Gagan Prabhakar, Sumit Bagewadi, Rohan Deshmukh and our editorial team. Each author page lists their articles.'),
        ('Is the blog investment advice?', 'No. The articles are for education. The authors are not SEBI-registered Research Analysts and do not recommend individual securities. Check your own goals and risk before you invest.'),
        ('How do I find an article on a topic?', 'Type a word in the search box, tap a topic chip, or pick a topic from the list. You can also sort by newest, oldest or quickest read.'),
        ('Can I share an article?', 'Yes. Every article has share buttons for WhatsApp, X, LinkedIn and Facebook, and a button that copies the link.'),
        ('Where can I start if I am new to investing?', 'Choose the Beginners guide or Stock market basics topic. Then open a free Demat account when you are ready to invest.'),
    ]

def hub():
    n = len(ORDER)
    first = [ARTS[s] for s in ORDER[:12]]
    chips = '<div class="ds-chips ds-filter ds-hub-chips" id="hub-chips" role="group" aria-label="Filter by topic"><button type="button" data-v="" aria-pressed="true" class="on">All</button>' + \
        ''.join(f'<button type="button" data-v="{E(c)}" aria-pressed="false">{E(c)}</button>' for c in CHIP_CATS) + '</div>'
    opts = '<option value="">All topics</option>' + ''.join(f'<option value="{E(c)}">{E(c)} ({CAT_COUNT[c]})</option>' for c in CATS)
    aopts = '<option value="">All authors</option>' + ''.join(f'<option value="{E(a)}">{E(a)} ({author_count(a)})</option>' for a in AUTH_NAMES)
    tool = (f'<form class="ds-search" role="search" onsubmit="return false">{ico("search")}<input id="hub-q" type="search" placeholder="Search articles by title or topic" aria-label="Search articles" autocomplete="off"></form>'
            f'<div class="ds-hub-sel"><div><label for="hub-cat">Topic</label><select class="ds-sel" id="hub-cat">{opts}</select></div>'
            f'<div><label for="hub-author">Author</label><select class="ds-sel" id="hub-author">{aopts}</select></div>'
            '<div><label for="hub-sort">Sort by</label><select class="ds-sel" id="hub-sort"><option value="new">Newest first</option><option value="old">Oldest first</option><option value="quick">Quickest read</option></select></div></div>')
    listing = (f'<div data-hub data-page="12"><div class="ds-hub-bar">{tool}</div>{chips}'
               f'<p class="ds-hub-state" id="hub-state"><span id="hub-count" role="status" aria-live="polite">{n} articles</span><button type="button" id="hub-clear" hidden>Clear filters</button></p>'
               f'<div class="ds-grid ds-grid-3 ds-hub-grid" id="hub-grid">' + ''.join(card(d) for d in first) + '</div>'
               f'<div class="ds-hub-more" id="hub-more"><button type="button" class="ds-btn ds-btn-s" id="hub-morebtn">Load more articles</button><p id="hub-morenote">Showing 12 of {n}</p></div>'
               '<noscript><details class="ds-hub-nojs" open><summary>All articles</summary><ul>' +
               ''.join(f'<li><a href="{E(art_href(s))}">{E(ARTS[s]["title"])}</a></li>' for s in ORDER) + '</ul></details></noscript></div>')
    cr = [('Home', '/'), ('Blog', None)]
    head = hero('blog', 'Stock market blog', 'Articles that simplify trading strategies for smarter, more confident trades. Guides on stocks, F&amp;O, IPOs, mutual funds and personal finance.',
                [f'{n} plain-language guides, free to read', 'Written by the Indiabulls Securities team', 'Search by topic, author or length'], lead=True, crumbs=cr)
    main = head
    main += section('All articles', listing, id='articles', sub='Search, filter by topic or author, and sort. New articles are added every week.')
    main += topics_section()
    ac = ''.join(
        f'<a class="ds-card ds-art-card ds-art-au" href="{E(L("/blog/author/" + a["slug"]))}"><span class="ds-art-av" aria-hidden="true">{initials(a["name"])}</span><h3>{E(a["name"])}</h3>'
        f'<span class="ds-art-role">{E(a["role"])}</span><span class="ds-art-mt">{author_count(a["name"])} articles</span><span class="ds-go">View articles</span></a>' for a in AUTHORS)
    if ac: main += section('Meet the authors', f'<div class="ds-grid ds-grid-3">{ac}</div><p style="margin:12px 0 0"><a class="ds-link ds-arrow" href="{L("/authors")}">All authors</a></p>', id='authors')
    main += band('Turn what you read into action', 'Open a free Demat account and start with stocks, mutual funds, IPOs or F&amp;O. No account opening charges.', ('Open free account', ONBOARD), ('Download app', APP))
    fq = hub_faq()
    main += section('Frequently asked questions', faq(fq), id='faq')
    main += disclaimer()
    ld = [faq_ld(fq), {'@context': 'https://schema.org', '@type': 'Blog', 'name': 'Indiabulls Securities blog', 'url': SITE + '/blog', 'publisher': {'@type': 'Organization', 'name': 'Indiabulls Securities Limited', 'url': SITE}},
          {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE + '/'}, {'@type': 'ListItem', 'position': 2, 'name': 'Blog', 'item': SITE + '/blog'}]}]
    return page('blog', 'Stock Market Blog: Trading & Investing Insights | Indiabulls Securities',
                'Read guides on stocks, F&O strategies, IPOs, mutual funds and personal finance from the Indiabulls Securities team. Search and filter all articles.',
                main, '/blog', ld, scripts=('assets/blog-index.js', 'assets/blog.js'), mob=('Free account opening', 'Open account'))

# ---------------------------------------------------------------- authors
def authors():
    cards = ''.join(
        f'<a class="ds-card ds-art-card ds-art-au" href="{E(L("/blog/author/" + a["slug"]))}"><span class="ds-art-av" aria-hidden="true">{initials(a["name"])}</span><h3>{E(a["name"])}</h3>'
        f'<span class="ds-art-role">{E(a["role"])}</span><p class="ds-art-bio1">{E(a["bio"][0] if a["bio"] else a.get("desc", ""))}</p>'
        f'<span class="ds-art-mt" style="margin-top:12px">{author_count(a["name"])} articles</span><span class="ds-go">View articles</span></a>' for a in AUTHORS)
    cr = [('Home', '/'), ('Authors', None)]
    head = hero('authors', 'Our authors', 'The people behind the Indiabulls Securities blog. They write about how products and platforms work, how orders and accounts run, and what first-time investors should know.',
                ['Platform, product and marketing specialists at Indiabulls Securities', 'Explainers only: no tips or recommendations on individual securities', 'Every author page lists all their articles'], lead=True, crumbs=cr)
    main = head + section('Authors', f'<div class="ds-grid ds-grid-3">{cards}</div><p class="ds-note">Articles without a named author are published by the Indiabulls Securities team. The authors are not SEBI-registered Research Analysts and do not publish views or recommendations on individual securities.</p>', id='authors-list')
    main += topics_section()
    main += section('Browse every article', f'<p class="ds-p" style="margin-bottom:16px">Search all {len(ORDER)} guides by topic, author or length.</p><a class="ds-btn ds-btn-p" href="{L("/blog")}">Go to the blog</a>')
    main += band('Start investing with Indiabulls', 'Open a free Demat account in minutes. No account opening charges.', ('Open free account', ONBOARD), ('Download app', APP))
    main += disclaimer()
    ld = [{'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE + '/'}, {'@type': 'ListItem', 'position': 2, 'name': 'Authors', 'item': SITE + '/authors'}]}]
    return page('authors', 'Our Authors | Indiabulls Securities', 'Meet the Indiabulls Securities blog authors: Gagan Prabhakar, Sumit Bagewadi and Rohan Deshmukh. Read their guides on investing, platforms and trading.', main, '/blog', ld)

def author_page(a):
    slug = a['slug']; page_slug = 'author-' + slug; name = a['name']; cnt = author_count(name)
    cr = [('Home', '/'), ('Authors', '/authors'), (name, None)]
    cr_h = '<ol class="ds-crumb" aria-label="Breadcrumb">' + ''.join((f'<li><a href="{E(L(h))}">{t}</a></li>' if h else f'<li aria-current="page">{E(t)}</li>') for t, h in cr) + '</ol>'
    ln = f'<div class="ds-actions"><a class="ds-btn ds-btn-s" href="{E(a["linkedin"])}" rel="noopener me" target="_blank">LinkedIn</a></div>' if a.get('linkedin') else ''
    bio = ''.join(f'<p>{E(p)}</p>' for p in a.get('bio') or [a.get('desc', '')])
    head = (f'<header class="ds-hero">{cr_h}<div style="margin-top:16px"><div class="ds-art-ah"><span class="ds-art-av lg" aria-hidden="true">{initials(name)}</span><div><h1 class="ds-h1">{E(name)}</h1>'
            f'<p class="ds-art-role">{E(a.get("title") or a["role"])}</p>{ln}</div></div><div class="ds-art-bio">{bio}</div></div></header>')
    tool = (f'<form class="ds-search" role="search" onsubmit="return false">{ico("search")}<input id="hub-q" type="search" placeholder="Search {E(name.split()[0])}’s articles" aria-label="Search articles by {E(name)}" autocomplete="off"></form>')
    first = [ARTS[s] for s in ORDER if ARTS[s]['author']['name'] == name][:12]
    listing = (f'<div data-hub data-nourl data-page="12" data-author="{E(name)}"><div class="ds-hub-bar">{tool}'
               '<div class="ds-hub-sel"><div><label for="hub-sort">Sort by</label><select class="ds-sel" id="hub-sort"><option value="new">Newest first</option><option value="old">Oldest first</option><option value="quick">Quickest read</option></select></div></div></div>'
               f'<p class="ds-hub-state" id="hub-state"><span id="hub-count" role="status" aria-live="polite">{cnt} articles</span><button type="button" id="hub-clear" hidden>Clear search</button></p>'
               '<div class="ds-grid ds-grid-3 ds-hub-grid" id="hub-grid">' + ''.join(card(d) for d in first) + '</div>'
               f'<div class="ds-hub-more" id="hub-more"><button type="button" class="ds-btn ds-btn-s" id="hub-morebtn">Load more articles</button><p id="hub-morenote">Showing {min(12, cnt)} of {cnt}</p></div>'
               '<noscript><details class="ds-hub-nojs" open><summary>All articles</summary><ul>' +
               ''.join(f'<li><a href="{E(art_href(s))}">{E(ARTS[s]["title"])}</a></li>' for s in ORDER if ARTS[s]['author']['name'] == name) + '</ul></details></noscript></div>')
    main = head + section(f'Articles by {E(name)} ({cnt})', listing, id='articles')
    main += section('Read more', f'<p class="ds-links"><a href="{L("/authors")}">All authors</a><a href="{L("/blog")}">Blog home</a></p>')
    main += band('Start investing with Indiabulls', 'Open a free Demat account in minutes. No account opening charges.', ('Open free account', ONBOARD), ('Download app', APP))
    main += disclaimer()
    canon = f'{SITE}/blog/author/{slug}'
    ld = [{'@context': 'https://schema.org', '@type': 'ProfilePage', 'url': canon, 'mainEntity': {'@type': 'Person', 'name': name, 'jobTitle': a['role'], 'url': canon, 'description': a.get('desc', ''),
           'worksFor': {'@type': 'Organization', 'name': 'Indiabulls Securities Limited', 'url': SITE}, **({'sameAs': [a['linkedin']]} if a.get('linkedin') else {})}},
          {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE + '/'}, {'@type': 'ListItem', 'position': 2, 'name': 'Authors', 'item': SITE + '/authors'}, {'@type': 'ListItem', 'position': 3, 'name': name, 'item': canon}]}]
    return page(page_slug, f'{name}, {a["role"].split(",")[0]} | Indiabulls Securities', a.get('desc') or f'Articles by {name} on the Indiabulls Securities blog.', main, '/blog', ld,
                scripts=('assets/blog-index.js', 'assets/blog.js'), path=f'/blog/author/{slug}')

# ---------------------------------------------------------------- register
write_index()
def _safe(fn, *a):
    """A broken record must never stop the build: fall back to a plain page that links to the live article."""
    def run():
        try: return fn(*a)
        except Exception as e:
            d = a[0] if a and isinstance(a[0], dict) else {}
            s = d.get('slug', 'blog')
            body = (f'<header class="ds-hero"><h1 class="ds-h1">{E(d.get("title", "Article"))}</h1><p class="ds-p">This article is on the Indiabulls Securities website.</p>'
                    f'<div class="ds-actions"><a class="ds-btn ds-btn-p" href="{SITE}/blog/{E(s)}">Read the article</a></div></header>')
            return page(FILES.get(s, 'blog.html')[:-5], E(d.get('title', 'Article')) + ' | Indiabulls Securities', 'Read this article on the Indiabulls Securities blog.', body, '/blog', path=art_path(s))
    return run

reg('/blog', 'blog.html', hub, label='Blog', desc='Guides, strategies and explainers', group='Pages', k='articles learn guides')
reg('/authors', 'authors.html', authors)
for _a in AUTHORS:
    reg('/blog/author/' + _a['slug'], 'author-' + _a['slug'] + '.html', (lambda a=_a: author_page(a)))
for _i, _s in enumerate(ORDER):
    _d = ARTS[_s]
    _lab = _d['title'] if _i < SEARCH_LABELS else None
    reg(art_path(_s), FILES[_s], _safe(article, _d), label=_lab, desc=f'{_d["_cats"][0]} · {dl(_d.get("published"))}', group='Articles', k=' '.join(_d['_cats']).lower() + ' blog')
