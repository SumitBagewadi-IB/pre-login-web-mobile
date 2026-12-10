"""Fetches the Indiabulls Securities blog articles and saves each one as JSON in ../raw/blog/<slug>.json
plus ../raw/blog/index.json (one summary row per article, newest first).

Run:   python3 fetch_blog.py                      # slugs from ../raw/blog/slugs.txt (or --sitemap FILE)
       python3 fetch_blog.py --sitemap blogs.xml  # read slugs from a sitemap
       python3 fetch_blog.py --html-dir DIR       # keep / reuse the downloaded HTML in DIR (re-parse offline, no network if the file exists)
       python3 fetch_blog.py slug1 slug2          # only these slugs
Public pages only, at most 6 curls in parallel. The article page is server rendered, so the body is parsed from the HTML
(`div.blog-content`); title, dates, author and FAQ come from the page and its JSON-LD. Odd HTML never raises: a bad article
is logged and skipped.

Also writes ../raw/blog/authors.json (the 3 author pages) and hub.json (the live hub's topic link lists).
The public JSON list behind the live hub (/api/blog) adds the thumbnail, the category list and 11 articles missing from the sitemap;
its bodyText is the fallback when a page cannot be parsed.

Record shape (one JSON per article):
  slug, title, desc, category (first), cats[], read (minutes), published, updated (ISO date), author {name, slug, role}, image, thumb,
  image_alt, lede, tags[], faq [[q, a]], body: list of blocks
  block = {t:'h2'|'h3', x, id} | {t:'p', x} | {t:'ul'|'ol', items:[html]} | {t:'table', head:[html], rows:[[html]]} |
          {t:'img', src, alt} | {t:'quote', x} | {t:'also', x} | {t:'embed', src} |
          {t:'kv', items:[[label, value]]} | {t:'grid', use[], avoid[], iv, dte} | {t:'sim', slug, vals{}}   (the strategy widgets of the F&O articles)   (x / items hold sanitised inline html)"""
import json, os, re, subprocess, sys, urllib.parse, html as H
from html.parser import HTMLParser
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.normpath(os.path.join(HERE, '..', 'raw', 'blog'))
SITE = 'https://www.indiabullssecurities.com'
VOID = {'br', 'img', 'hr', 'input', 'meta', 'link', 'source', 'col', 'wbr'}
INLINE_OK = {'b': 'b', 'strong': 'b', 'i': 'i', 'em': 'i', 'sup': 'sup', 'sub': 'sub', 'a': 'a', 'br': 'br'}


# ------------------------------------------------------------------ tiny DOM
class Node:
    __slots__ = ('tag', 'attrs', 'kids', 'parent')
    def __init__(s, tag, attrs=None, parent=None):
        s.tag, s.attrs, s.kids, s.parent = tag, dict(attrs or []), [], parent

class Tree(HTMLParser):
    def __init__(s):
        super().__init__(convert_charrefs=True)
        s.root = Node('#root'); s.cur = s.root
    def handle_starttag(s, tag, attrs):
        n = Node(tag, attrs, s.cur); s.cur.kids.append(n)
        if tag not in VOID: s.cur = n
    def handle_startendtag(s, tag, attrs):
        s.cur.kids.append(Node(tag, attrs, s.cur))
    def handle_endtag(s, tag):
        n = s.cur
        while n is not None and n.tag != tag: n = n.parent
        if n is not None and n.parent is not None: s.cur = n.parent      # unmatched end tags are ignored
    def handle_data(s, d): s.cur.kids.append(d)

def parse(markup):
    t = Tree()
    try: t.feed(markup); t.close()
    except Exception: pass
    return t.root

def walk(n):
    yield n
    for k in n.kids:
        if isinstance(k, Node): yield from walk(k)

def text(n):
    if isinstance(n, str): return n
    if n.tag in ('script', 'style', 'svg'): return ''
    return ''.join(text(k) for k in n.kids)

def clean(s):
    return re.sub(r'\s+', ' ', (s or '').replace('\xa0', ' ').replace('​', '')).strip()

def esc(s): return H.escape(s, quote=False)

# ------------------------------------------------------------------ inline html (sanitised)
def inline(n, out=None):
    """Returns sanitised inline html for a node (or the children of it)."""
    if isinstance(n, str): return esc(n.replace('\xa0', ' '))
    if n.tag in ('script', 'style', 'svg', 'img', 'iframe', 'noscript'): return ''
    inner = ''.join(inline(k) for k in n.kids)
    t = INLINE_OK.get(n.tag)
    if t == 'br': return ' '
    if not t:
        return inner
    if not clean(inner): return ''
    if t == 'a':
        href = (n.attrs.get('href') or '').strip()
        if not href or href.startswith(('javascript:', '#')): return inner
        return f'<a href="{H.escape(href)}">{inner}</a>'
    return f'<{t}>{inner}</{t}>'

def tidy(h):
    h = re.sub(r'\s+', ' ', h)
    h = re.sub(r'<(b|i)>\s*</\1>', '', h)
    h = re.sub(r'</b>\s*<b>', ' ', h) if False else h
    return h.strip()

BULLET = re.compile(r'^\s*(?:[•●▪◦‣⁃\-–—\*·]|(\d{1,2})[.)]|\(?([a-z])[.)])\s+')
def bullet_of(n):
    """('ul'|'ol', html without the marker) when a paragraph is a hand-typed list line, else None."""
    t = clean(text(n))
    m = BULLET.match(t)
    if not m or len(t) < 3: return None
    kind = 'ol' if (m.group(1) or m.group(2)) else 'ul'
    orig = tidy(inline(n))
    h = orig
    h = re.sub(r'^(?:<[^>]+>)*\s*(?:[•●▪◦‣⁃\-–—\*·]|\d{1,2}[.)]|\(?[a-z][.)])\s*', '', h, count=1)
    h = re.sub(r'^(?:\s*(?:<(?:b|i)>\s*</(?:b|i)>))+', '', h)
    return kind, h.strip(), orig

def count_words(blocks):
    def flat(b):
        out = [b.get('x', '')]
        for i in b.get('items', []) + b.get('rows', []):
            out.append(' '.join(i) if isinstance(i, list) else str(i))
        out += b.get('use', []) + b.get('avoid', []) + [b.get('iv', ''), b.get('dte', '')]
        return ' '.join(str(o) for o in out)
    return len(re.sub(r'<[^>]+>', ' ', ' '.join(flat(b) for b in blocks)).split())

def slugify(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')[:60] or 'section'

# ------------------------------------------------------------------ body -> blocks
def img_block(n):
    src = (n.attrs.get('src') or n.attrs.get('data-src') or '').strip()
    if not src or src.startswith('data:'): return None
    if src.startswith('//'): src = 'https:' + src
    elif src.startswith('/'): src = SITE + src
    return {'t': 'img', 'src': src, 'alt': clean(n.attrs.get('alt', ''))}

def table_block(n):
    rows = []; head = None
    for tr in [x for x in walk(n) if isinstance(x, Node) and x.tag == 'tr']:
        cells = [c for c in tr.kids if isinstance(c, Node) and c.tag in ('td', 'th')]
        if not cells: continue
        vals = [tidy(inline(c)) for c in cells]
        in_head = any(a.tag == 'thead' for a in _anc(tr))
        allth = all(c.tag == 'th' for c in cells)
        allb = all(re.fullmatch(r'\s*<b>.*</b>\s*', v or '') for v in vals) and all(vals)
        if head is None and not rows and (in_head or allth or allb):
            head = [re.sub(r'</?b>', '', v) for v in vals]
        else:
            rows.append(vals)
    if not rows and not head: return None
    ncol = max([len(r) for r in rows] + [len(head or [])])
    pad = lambda r: r + [''] * (ncol - len(r))
    return {'t': 'table', 'head': pad(head) if head else None, 'rows': [pad(r) for r in rows]}

def _anc(n):
    while n.parent is not None:
        n = n.parent; yield n

class Blocks:
    def __init__(s): s.out = []; s.lst = None
    def flush(s):
        if s.lst:
            kind, items, orig = s.lst
            # one hand-typed line is not a list (e.g. a numbered question): keep it as a paragraph with its marker
            s.out.append({'t': 'p', 'x': orig[0]} if len(items) == 1 and orig[0] else {'t': kind, 'items': items})
            s.lst = None
    def add(s, b):
        if b: s.flush(); s.out.append(b)
    def item(s, kind, h, orig=''):
        if not clean(re.sub(r'<[^>]+>', '', h)): return
        if s.lst and s.lst[0] != kind: s.flush()
        if not s.lst: s.lst = (kind, [], [])
        s.lst[1].append(h); s.lst[2].append(orig)

def convert(container):
    B = Blocks()
    def para(n, h=None):
        h = tidy(inline(n)) if h is None else h
        plain = clean(re.sub(r'<[^>]+>', '', h))
        if not plain: return
        if re.match(r'^(also read|read also|related|read more|you may also like)\s*[:\-]', plain, re.I):
            B.add({'t': 'also', 'x': h}); return
        B.add({'t': 'p', 'x': h})
    def widget(n):
        """The live site hydrates data-* attributes into tables, tiles and a payoff simulator. Rebuild them as blocks."""
        a = n.attrs
        if not a: return False
        def js(k):
            try: return json.loads(urllib.parse.unquote(a[k]))
            except Exception: return None
        if any(k.startswith('data-aag-') for k in a):
            items = [[lab, clean(a['data-aag-' + k])] for k, lab in (('maxprofit', 'Max profit'), ('maxloss', 'Max loss'), ('breakeven', 'Breakeven'), ('type', 'Type')) if clean(a.get('data-aag-' + k, ''))]
            if items: B.add({'t': 'kv', 'items': items})
            return True
        for k in ('data-setup-rows', 'data-trade-legs'):
            if k in a:
                rows = js(k) or []
                rows = [[clean(str(r.get(x, ''))) for x in ('action', 'type', 'strike', 'expiry', 'qty')] for r in rows if isinstance(r, dict)]
                if rows: B.add({'t': 'table', 'head': ['Action', 'Type', 'Strike', 'Expiry', 'Quantity'], 'rows': rows})
                return True
        if 'data-trade-scenarios' in a:
            rows = [[clean(str(r.get(x, ''))) for x in ('price', 'pnl', 'description')] for r in (js('data-trade-scenarios') or []) if isinstance(r, dict)]
            if rows: B.add({'t': 'table', 'head': ['Price at expiry', 'Profit or loss', 'What happens'], 'rows': rows})
            return True
        if any(k.startswith('data-grid-') for k in a):
            sp = lambda k: [clean(x) for x in a.get(k, '').split('|') if clean(x)]
            B.add({'t': 'grid', 'use': sp('data-grid-use'), 'avoid': sp('data-grid-avoid'), 'iv': clean(a.get('data-grid-iv', '')), 'dte': clean(a.get('data-grid-dte', ''))})
            return True
        if 'data-sim-values' in a:
            v = js('data-sim-values')
            if isinstance(v, dict): B.add({'t': 'sim', 'slug': a.get('data-sim-slug', ''), 'vals': v})
            return True
        cl = a.get('class') or ''
        if 'ib-banner' in cl: return True
        return False
    def visit(n):
        if isinstance(n, str):
            t = clean(n)
            if t: B.add({'t': 'p', 'x': esc(t)})
            return
        tg = n.tag
        if widget(n): return
        if tg in ('script', 'style', 'svg', 'noscript', 'button', 'form', 'input', 'link', 'meta'): return
        if tg in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6'):
            h = tidy(inline(n)); h = re.sub(r'</?(?:b|i|a)[^>]*>', '', h)
            plain = clean(re.sub(r'<[^>]+>', '', h))
            if plain: B.add({'t': 'h2' if tg in ('h1', 'h2') else 'h3', 'x': h, 'id': slugify(H.unescape(plain))})
        elif tg == 'p':
            imgs = [k for k in walk(n) if isinstance(k, Node) and k.tag == 'img']
            plain = clean(text(n))
            if imgs and not plain:
                for i in imgs: B.add(img_block(i))
                return
            sp = [k for k in n.kids if isinstance(k, Node)]
            if len(sp) == 1 and sp[0].tag == 'span' and re.search(r'font-size:\s*1\.[3-9]em', sp[0].attrs.get('style', '')) and re.search(r'font-weight:\s*(700|bold)', sp[0].attrs.get('style', '')) and len(plain) < 140:
                B.add({'t': 'h2', 'x': esc(plain), 'id': slugify(plain)}); return
            b = bullet_of(n)
            if b: B.item(*b); return
            if imgs:
                para(n)
                for i in imgs: B.add(img_block(i))
                return
            para(n)
        elif tg in ('ul', 'ol'):
            items = []
            for li in [k for k in n.kids if isinstance(k, Node) and k.tag == 'li']:
                h = tidy(inline(li))
                if clean(re.sub(r'<[^>]+>', '', h)): items.append(h)
            if items: B.add({'t': tg, 'items': items})
        elif tg == 'table':
            B.add(table_block(n))
        elif tg == 'img':
            B.add(img_block(n))
        elif tg == 'blockquote':
            h = tidy(inline(n))
            if clean(re.sub(r'<[^>]+>', '', h)): B.add({'t': 'quote', 'x': h})
        elif tg == 'iframe':
            src = (n.attrs.get('src') or '').strip()
            if src: B.add({'t': 'embed', 'src': src})
        elif tg in ('br', 'hr'): B.flush()
        elif tg in ('div', 'section', 'article', 'figure', 'span', 'center', 'main', 'body', 'html', 'figcaption', 'li', 'a', 'b', 'strong', 'i', 'em', 'u', 'font', 'pre', 'tbody', 'thead', 'tr', 'td', 'th'):
            # a span/a/b holding only inline text is a paragraph; anything with block children is walked
            blocky = any(isinstance(k, Node) and k.tag in ('p', 'div', 'h1', 'h2', 'h3', 'h4', 'ul', 'ol', 'table', 'img', 'blockquote', 'section', 'figure') for k in n.kids)
            if blocky or tg in ('div', 'section', 'article', 'figure', 'center', 'main', 'body', 'html', 'tbody', 'thead', 'tr'):
                for k in n.kids: visit(k)
            else:
                b = bullet_of(n)
                if b: B.item(*b)
                else: para(n)
        else:
            for k in n.kids: visit(k)
    for k in container.kids: visit(k)
    B.flush()
    return B.out

# ------------------------------------------------------------------ page -> record
def find(n, pred):
    for x in walk(n):
        if isinstance(x, Node) and pred(x): return x
    return None

def has_cls(x, c): return c in (x.attrs.get('class') or '').split()

def ld_all(h):
    out = []
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', h, flags=re.S):
        try: j = json.loads(m.group(1))
        except Exception: continue
        out += j if isinstance(j, list) else [j]
    return out

def iso(s): return (s or '')[:10]

def parse_article(slug, h):
    """Returns the record dict, or raises ValueError when the page has no article body."""
    m = re.search(r'<main[^>]*>(.*)</main>', h, flags=re.S)
    root = parse(re.sub(r'<svg.*?</svg>', '', m.group(1) if m else h, flags=re.S))
    ld = ld_all(h)
    art = next((x for x in ld if x.get('@type') in ('Article', 'BlogPosting', 'NewsArticle')), {})
    faq_ld = next((x for x in ld if x.get('@type') == 'FAQPage'), {})
    body = find(root, lambda x: has_cls(x, 'blog-content'))
    if body is None: raise ValueError('no .blog-content')
    h1 = find(root, lambda x: x.tag == 'h1')
    title = clean(text(h1)) if h1 else clean(art.get('headline', ''))
    # category chip sits right before the h1
    cat = ''
    if h1 and h1.parent:
        sib = h1.parent.kids; i = sib.index(h1)
        for k in reversed(sib[:i]):
            if isinstance(k, Node) and k.tag == 'span' and clean(text(k)): cat = clean(text(k)); break
    # meta line: read time and dates
    read = 0
    mm = re.search(r'(\d+)\s*(?:<!--\s*-->)?\s*min read', h)
    if mm: read = int(mm.group(1))
    # author
    author = {'name': 'Indiabulls Securities Team', 'slug': '', 'role': ''}
    a = find(root, lambda x: x.tag == 'a' and '/blog/author/' in (x.attrs.get('href') or ''))
    if a:
        author = {'name': clean(text(a)), 'slug': a.attrs['href'].rstrip('/').split('/')[-1], 'role': ''}
    else:
        wb = find(root, lambda x: x.tag == 'span' and clean(text(x)) == 'Written by')
        if wb and wb.parent:
            nm = [k for k in wb.parent.kids if isinstance(k, Node) and k is not wb]
            if nm and clean(text(nm[0])): author['name'] = clean(text(nm[0]))
    # hero image: the first img before the body container
    hero = ''; hero_alt = ''
    for x in walk(root):
        if x is body: break
        if isinstance(x, Node) and x.tag == 'img' and '/uploads/blogs/' in (x.attrs.get('src') or ''):
            hero, hero_alt = x.attrs['src'], clean(x.attrs.get('alt', '')); break
    if not hero and art.get('image'):
        hero = art['image'][0] if isinstance(art['image'], list) else art['image']
    # lede: italic standfirst paragraph right before the body
    lede = ''
    for x in walk(root):
        if x is body: break
        if isinstance(x, Node) and x.tag == 'p' and has_cls(x, 'italic'): lede = clean(text(x))
    # FAQ: JSON-LD first, DOM fallback
    faq = []
    for q in faq_ld.get('mainEntity', []) if faq_ld else []:
        try: faq.append([clean(q['name']), clean(q['acceptedAnswer']['text'])])
        except Exception: pass
    if not faq:
        for hq in [x for x in walk(root) if isinstance(x, Node) and x.tag == 'h3' and (x.attrs.get('id') or '').startswith('blog-faq-question')]:
            i = hq.attrs['id'].split('-')[-1]
            p = find(root, lambda x: x.attrs.get('id') == f'blog-faq-panel-{i}')
            if p: faq.append([clean(text(hq)), clean(text(p))])
    tags = []
    for x in walk(root):
        if isinstance(x, Node) and x.tag == 'span' and has_cls(x, 'rounded-md') and clean(text(x)).startswith('#'):
            tags.append(clean(text(x))[1:].strip())
    blocks = convert(body)
    # drop a duplicate H1/leading heading equal to the title
    while blocks and blocks[0]['t'] in ('h2', 'h3') and clean(re.sub(r'<[^>]+>', '', blocks[0]['x'])) == title: blocks.pop(0)
    # ensure unique heading ids
    seen = {}
    for b in blocks:
        if b['t'] in ('h2', 'h3'):
            k = b['id']; seen[k] = seen.get(k, 0) + 1
            if seen[k] > 1: b['id'] = f'{k}-{seen[k]}'
    words = count_words(blocks)
    if not blocks or words < 30: raise ValueError(f'body too short ({words} words)')
    pub = iso(art.get('datePublished')); upd = iso(art.get('dateModified'))
    if not pub:
        t = find(root, lambda x: x.tag == 'time')
        pub = iso(t.attrs.get('datetime') or t.attrs.get('dateTime')) if t else ''
    return dict(slug=slug, title=title, desc=clean(art.get('description', '')) or lede, category=cat, read=read or max(1, round(words / 200)),
                published=pub, updated=upd if upd != pub else '', author=author, image=hero, image_alt=hero_alt, lede=lede, tags=tags, faq=faq,
                words=words, body=blocks)

# ------------------------------------------------------------------ fetching
def curl(url):
    r = subprocess.run(['curl', '-s', '-L', '-A', 'Mozilla/5.0', '--retry', '2', '--max-time', '60', '-w', '\n%{http_code}', url], capture_output=True)
    out = r.stdout.decode('utf-8', 'replace')
    body, _, code = out.rpartition('\n')
    return body if code.strip() == '200' else ''

def api_list(html_dir=None):
    """slug -> row of the public list behind the live hub (thumbnail, categories, date, author, bodyText)."""
    rows = []; page = 1; pages = 1
    while page <= pages and page < 20:
        f = os.path.join(html_dir, f'api-{page}.json') if html_dir else None
        raw = open(f, encoding='utf-8').read() if f and os.path.exists(f) else curl(f'{SITE}/api/blog?page={page}&limit=100')
        try: j = json.loads(raw)
        except Exception: break
        if f and not os.path.exists(f): open(f, 'w', encoding='utf-8').write(raw)
        rows += j.get('data', []); pages = j.get('pagination', {}).get('totalPages', 1); page += 1
    return {r['slugname']: r for r in rows if r.get('slugname')}

def merge_api(rec, a):
    if not a: return rec
    cats = a.get('category') or []
    if isinstance(cats, str):
        try: cats = json.loads(cats)
        except Exception: cats = [cats]
    cats = [clean(c) for c in cats if clean(c)]
    rec['cats'] = cats or ([rec['category']] if rec['category'] else [])
    if cats: rec['category'] = cats[0]
    rec['thumb'] = a.get('thumbnailImage') or ''
    if clean(a.get('subtitle', '')): rec['subtitle'] = clean(a['subtitle'])
    if clean(a.get('author', '')) and rec['author']['name'] == 'Indiabulls Securities Team':
        rec['author'] = {'name': clean(a['author']), 'slug': slugify(a['author']), 'role': ''}
    if not rec['published']: rec['published'] = iso(a.get('date'))
    return rec

def from_api(slug, a):
    """Fallback record built from the API row only (page missing or unparsable)."""
    root = parse('<div>' + (a.get('bodyText') or '') + '</div>')
    blocks = convert(root)
    words = count_words(blocks)
    if words < 30: raise ValueError('api body too short')
    seen = {}
    for b in blocks:
        if b['t'] in ('h2', 'h3'):
            k = b['id']; seen[k] = seen.get(k, 0) + 1
            if seen[k] > 1: b['id'] = f'{k}-{seen[k]}'
    nm = clean(a.get('author', '')) or 'Indiabulls Securities Team'
    faq = []
    try:
        for q in json.loads(a.get('faq') or '[]'): faq.append([clean(q.get('question', q.get('q', ''))), clean(q.get('answer', q.get('a', '')))])
    except Exception: pass
    return dict(slug=slug, title=clean(a.get('title', slug)), desc=clean(a.get('subtitle', '')), category='', published=iso(a.get('date')), updated='',
                read=max(1, round(words / 200)), author={'name': nm, 'slug': slugify(nm) if clean(a.get('author', '')) else '', 'role': ''}, image=a.get('image', ''),
                image_alt='', lede='', tags=[], faq=[f for f in faq if f[0] and f[1]], words=words, body=blocks)

def work(slug, html_dir=None, api=None):
    f = os.path.join(html_dir, slug + '.html') if html_dir else None
    h = open(f, encoding='utf-8').read() if f and os.path.exists(f) and os.path.getsize(f) > 2000 else ''
    if not h:
        h = curl(f'{SITE}/blog/{slug}')
        if f and h: open(f, 'w', encoding='utf-8').write(h)
    a = (api or {}).get(slug)
    rec = None; err = ''
    if h:
        try: rec = parse_article(slug, h)
        except Exception as e: err = f'{type(e).__name__}: {e}'
    if rec is None and a:
        try: rec = from_api(slug, a); err = ''
        except Exception as e: err += f' / api {e}'
    if rec is None: return slug, None, err or 'download failed'
    try: return slug, merge_api(rec, a), ''
    except Exception as e: return slug, rec, ''

# ------------------------------------------------------------------ authors and hub topic lists
def fetch_authors(html_dir=None):
    def get(path, name):
        f = os.path.join(html_dir, name + '.html') if html_dir else None
        if f and os.path.exists(f) and os.path.getsize(f) > 2000: return open(f, encoding='utf-8').read()
        h = curl(SITE + path)
        if f and h: open(f, 'w', encoding='utf-8').write(h)
        return h
    out = []
    ah = get('/authors', 'authors')
    root = parse(re.sub(r'<svg.*?</svg>', '', ah, flags=re.S))
    for a in [x for x in walk(root) if isinstance(x, Node) and x.tag == 'a' and (x.attrs.get('href') or '').startswith('/blog/author/')]:
        slug = a.attrs['href'].rstrip('/').split('/')[-1]
        h2 = find(a, lambda x: x.tag == 'h2')
        ps = [x for x in a.kids if isinstance(x, Node)]
        paras = [x for x in walk(a) if isinstance(x, Node) and x.tag == 'p']
        role = clean(text(paras[0])) if paras else ''
        out.append(dict(slug=slug, name=clean(text(h2)) if h2 else slug, role=role, title='', bio=[], linkedin='', desc=''))
    for rec in out:
        h = get('/blog/author/' + rec['slug'], 'author-' + rec['slug'])
        if not h: continue
        r = parse(re.sub(r'<svg.*?</svg>', '', h, flags=re.S))
        t = find(r, lambda x: x.tag == 'h1')
        if t:
            sib = t.parent.kids; i = sib.index(t)
            nxt = [k for k in sib[i + 1:] if isinstance(k, Node) and k.tag == 'p']
            if nxt: rec['title'] = clean(text(nxt[0]))
        ln = find(r, lambda x: x.tag == 'a' and 'linkedin.com/in/' in (x.attrs.get('href') or ''))
        if ln: rec['linkedin'] = ln.attrs['href']
        bio = find(r, lambda x: x.tag == 'div' and has_cls(x, 'space-y-4') and has_cls(x, 'text-center'))
        if bio: rec['bio'] = [clean(text(p)) for p in bio.kids if isinstance(p, Node) and p.tag == 'p' and clean(text(p))]
        for l in ld_all(h):
            if l.get('@type') == 'ProfilePage': rec['desc'] = clean(l.get('mainEntity', {}).get('description', ''))
    return out

def fetch_hub(html_dir=None):
    """The live hub footer 'Popular topics': [{title, links:[[label, path]]}]."""
    f = os.path.join(html_dir, 'hub.html') if html_dir else None
    h = open(f, encoding='utf-8').read() if f and os.path.exists(f) and os.path.getsize(f) > 2000 else curl(SITE + '/blog')
    if f and h and not os.path.exists(f): open(f, 'w', encoding='utf-8').write(h)
    root = parse(re.sub(r'<svg.*?</svg>', '', h, flags=re.S))
    groups = []
    for b in [x for x in walk(root) if isinstance(x, Node) and x.tag == 'button' and (x.attrs.get('id') or '').startswith('footer-topics-tab-')]:
        key = b.attrs['id'].replace('footer-topics-tab-', '')
        panel = find(root, lambda x: x.attrs.get('id') == f'footer-topics-panel-{key}')
        links = []
        if panel:
            for a in [x for x in walk(panel) if isinstance(x, Node) and x.tag == 'a' and x.attrs.get('href')]:
                lab = clean(text(a))
                if lab and a.attrs['href'] != '/blog': links.append([lab, a.attrs['href']])
        if links: groups.append(dict(title=clean(text(b)), links=links))
    return groups

def slugs_from_sitemap(p):
    s = open(p, encoding='utf-8').read()
    out = []
    for u in re.findall(r'<loc>([^<]+)</loc>', s):
        m = re.search(r'/blog/([^/]+)$', u)
        if m and m.group(1) != 'author' and '/blog/author/' not in u and m.group(1) not in out: out.append(m.group(1))
    return out

def main(argv):
    html_dir = sitemap = None; slugs = []
    i = 0
    while i < len(argv):
        if argv[i] == '--html-dir': html_dir = argv[i + 1]; i += 2
        elif argv[i] == '--sitemap': sitemap = argv[i + 1]; i += 2
        else: slugs.append(argv[i]); i += 1
    os.makedirs(RAW, exist_ok=True)
    if html_dir: os.makedirs(html_dir, exist_ok=True)
    if sitemap: slugs = slugs or slugs_from_sitemap(sitemap)
    api = api_list(html_dir)
    if not slugs and os.path.exists(os.path.join(RAW, 'slugs.txt')): slugs = open(os.path.join(RAW, 'slugs.txt')).read().split()
    if sitemap or not slugs: slugs += [s for s in api if s not in slugs]       # the hub list has articles the sitemap lacks
    if not slugs: sys.exit('no slugs: pass --sitemap FILE, slugs, or create raw/blog/slugs.txt')
    open(os.path.join(RAW, 'slugs.txt'), 'w').write('\n'.join(slugs) + '\n')
    ok = bad = 0
    with ThreadPoolExecutor(max_workers=6) as ex:
        for slug, rec, err in ex.map(lambda s: work(s, html_dir, api), slugs):
            if rec:
                json.dump(rec, open(os.path.join(RAW, slug + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); ok += 1
            else:
                bad += 1; print('SKIP', slug, err, file=sys.stderr)
    for name, fn in (('authors', fetch_authors), ('hub', fetch_hub)):
        try:
            v = fn(html_dir)
            if v: json.dump(v, open(os.path.join(RAW, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        except Exception as e: print('SKIP', name, e, file=sys.stderr)
    # index of everything cached (newest first)
    rows = []
    for f in os.listdir(RAW):
        if f.endswith('.json') and f not in ('index.json', 'authors.json', 'hub.json'):
            try: d = json.load(open(os.path.join(RAW, f), encoding='utf-8'))
            except Exception: continue
            rows.append({k: d.get(k) for k in ('slug', 'title', 'desc', 'subtitle', 'category', 'cats', 'read', 'published', 'updated', 'image', 'thumb')} | {'author': d['author']['name'], 'author_slug': d['author']['slug']})
    rows.sort(key=lambda r: (r['published'] or '', r['slug']), reverse=True)
    json.dump(rows, open(os.path.join(RAW, 'index.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(f'{ok} parsed, {bad} skipped, index: {len(rows)} articles -> {RAW}')

if __name__ == '__main__':
    main(sys.argv[1:])
