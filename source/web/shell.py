"""Shared page shell and section builders for the v8 marketing pages.
Everything here emits markup that uses design-system.css (ds- classes) only."""
import html, json
E = html.escape

SITE = 'https://www.indiabullssecurities.com'
ONBOARD = 'https://stocks-onboarding.indiabullssecurities.com'
LOGIN = 'https://login.indiabullssecurities.com'
APP = 'https://indiabullssecurities.onelink.me/Kaqz/IndiabullsWeb'
LOGO = 'https://image.indiabullssecurities.com/prelogin/assets/images/ib_logo_%sbg.svg'

# pages built in this folder; every other path points at the live site
LOCAL = {
    '/': 'index.html', '/pricing': 'pricing.html', '/calculators': 'calculators.html',
    '/calculators/sip-calculator': 'sip-calculator.html', '/stock': 'stock.html',
    '/derivative-trading': 'derivative-trading.html', '/mutual-fund': 'mutual-fund.html',
    '/ipo': 'ipo.html', '/stock/market-movers': 'market-movers.html', '/indices': 'indices.html',
    '/mutual-fund/hdfc-aggressive-hybrid-fund': 'mf-hdfc-aggressive-hybrid-fund.html',
    '/ipo/lalbaba-engineering-ltd': 'ipo-lalbaba-engineering-ltd.html',
    '/indices/nifty-50': 'index-nifty-50.html',
}
# pages registered by the pages_*.py modules: path -> metadata (see reg)
REG = {}
def reg(path, file, fn, label=None, desc='', group='Pages', k=''):
    """Register one built page. path = live-site path, file = output filename (stem must equal the slug passed to page()),
    fn = zero-argument function returning the full HTML. label (optional) adds the page to header search under `group`."""
    assert path not in LOCAL, 'path registered twice: ' + path
    assert file not in LOCAL.values(), 'file registered twice: ' + file
    LOCAL[path] = file; REG[path] = dict(file=file, fn=fn, label=label, desc=desc, group=group, k=k)

def L(p):
    if p.startswith('http'): return p
    base, sep, rest = p.partition('#')
    f = LOCAL.get(base)
    return (f + sep + rest) if f else SITE + p

NAV = [('Stocks', '/stock'), ('Mutual funds', '/mutual-fund'), ('IPO', '/ipo'), ('F&O', '/derivative-trading'),
       ('Markets', '/stock/market-movers'), ('Calculators', '/calculators'), ('Pricing', '/pricing')]

_I = {
 'chart': '<path d="M3 20h18"/><path d="M6 16V9m5 7V5m5 11v-6m5 6V8"/>',
 'basket': '<path d="M5 9h14l-1.5 10h-11z"/><path d="M9 9l3-5 3 5"/>',
 'repeat': '<path d="M17 2l3 3-3 3"/><path d="M4 11V9a4 4 0 0 1 4-4h12"/><path d="M7 22l-3-3 3-3"/><path d="M20 13v2a4 4 0 0 1-4 4H4"/>',
 'rocket': '<path d="M5 15c-1.5 1-2 4-2 6 2 0 5-.5 6-2"/><path d="M9 15l-3-3c2-6 7-9 15-9 0 8-3 13-9 15z"/><circle cx="15" cy="9" r="1.5"/>',
 'shield': '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="m9 12 2 2 4-4"/>',
 'trend': '<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>',
 'layers': '<path d="M12 3 3 8l9 5 9-5z"/><path d="m3 13 9 5 9-5"/>',
 'bolt': '<path d="M13 3 5 14h6l-1 7 8-11h-6z"/>',
 'users': '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.5-3.5 3-5.5 6.5-5.5s6 2 6.5 5.5"/><path d="M16 5a3.5 3.5 0 0 1 0 6.5M18 14.8c2 .6 3.2 2.3 3.5 5.2"/>',
 'headset': '<path d="M4 14v-2a8 8 0 0 1 16 0v2"/><rect x="3" y="14" width="4" height="6" rx="1.5"/><rect x="17" y="14" width="4" height="6" rx="1.5"/><path d="M19 20c0 1.5-2 2-5 2"/>',
 'search': '<circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/>',
 'menu': '<path d="M4 7h16M4 12h16M4 17h16"/>',
 'sun': '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.5 1.5M17.5 17.5 19 19M5 19l1.5-1.5M17.5 6.5 19 5"/>',
 'moon': '<path d="M20 14.5A8 8 0 0 1 9.5 4 8 8 0 1 0 20 14.5z"/>',
 'calc': '<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M8 7h8M8 12h2m4 0h2M8 16h2m4 0h2"/>',
 'book': '<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M4 19V5"/>',
 'pie': '<path d="M12 3v9h9"/><path d="M20.5 15A9 9 0 1 1 9 3.5"/>',
 'lock': '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
 'wallet': '<path d="M3 7a2 2 0 0 1 2-2h13v4"/><rect x="3" y="7" width="18" height="13" rx="2"/><path d="M16 14h2"/>',
 'percent': '<path d="M19 5 5 19"/><circle cx="7" cy="7" r="2.5"/><circle cx="17" cy="17" r="2.5"/>',
 'bell': '<path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10 21a2 2 0 0 0 4 0"/>',
 'cpu': '<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>',
 'phone': '<rect x="7" y="2" width="10" height="20" rx="2"/><path d="M11 18h2"/>',
 'monitor': '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 21h8M12 16v5"/>',
 'gold': '<path d="M3 17l3-6h12l3 6z"/><path d="M8 11l1.5-4h5L16 11"/>',
 'gift': '<rect x="3" y="8" width="18" height="4" rx="1"/><path d="M12 8v13M5 12v8h14v-8M8 8a2.5 2.5 0 1 1 4-2 2.5 2.5 0 1 1 4 2"/>',
 'target': '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
 'swap': '<path d="M7 4 3 8l4 4M3 8h14M17 20l4-4-4-4M21 16H7"/>',
 'clock': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
 'doc': '<path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5M9 13h6M9 17h6"/>',
 'yt': '<path d="M3 8c0-1.7 1.3-3 3-3h12c1.7 0 3 1.3 3 3v8c0 1.7-1.3 3-3 3H6c-1.7 0-3-1.3-3-3z"/><path d="m10 9 5 3-5 3z"/>',
 'ig': '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><path d="M17.5 6.5h.01"/>',
 'x': '<path d="M4 4l16 16M20 4 4 20"/>',
 'in': '<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 10v7M8 7v.01M12 17v-7m0 3a3 3 0 0 1 6 0v4"/>',
 'fb': '<path d="M15 3h-2.5A3.5 3.5 0 0 0 9 6.5V9H6v4h3v8h4v-8h3l1-4h-4V6.5c0-.3.2-.5.5-.5H15z"/>',
 'wa': '<path d="M3 21l1.5-4.5A8.5 8.5 0 1 1 8 19.5z"/><path d="M9 9c0 3 3 6 6 6l1.5-1.5-2.5-1-1 1c-1-.5-2-1.500-2.500-2.500l1-1-1-2.500z"/>',
}
def ico(n, cls=''):
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"{(" class=%s" % chr(34)+cls+chr(34)) if cls else ""}>{_I[n]}</svg>'

def icobox(n): return f'<span class="ds-ico">{ico(n)}</span>'

# ---------------------------------------------------------------- sections
def section(title, body, sub=None, id=None, lede=None):
    a = f' id="{id}"' if id else ''
    s = f'<section class="ds-section"{a}><h2 class="ds-h2">{title}</h2>'
    if sub: s += f'<p class="ds-sub">{sub}</p>'
    if lede: s += f'<p class="ds-p ds-lede">{lede}</p>'
    return s + body + '</section>'

def feat_grid(items, cols=3):
    """items: (icon, title, text, href|None, link label)"""
    out = f'<div class="ds-grid ds-grid-{cols}">'
    for ic, t, tx, href, lab in items:
        inner = (icobox(ic) if ic else '') + f'<h3>{t}</h3><p>{tx}</p>'
        if href:
            out += f'<a class="ds-card ds-feat" href="{E(L(href))}">{inner}<span class="ds-go">{lab or "Explore more"}</span></a>'
        else:
            out += f'<div class="ds-card ds-feat">{inner}</div>'
    return out + '</div>'

def steps(items):
    return f'<ol class="ds-steps" style="--n:{len(items)}">' + ''.join(f'<li><b>{t}</b><p>{d}</p></li>' for t, d in items) + '</ol>'

def checks(items): return '<ul class="ds-checks">' + ''.join(f'<li>{i}</li>' for i in items) + '</ul>'

def faq(items):
    out = '<div class="ds-faq">'
    for q, a in items:
        paras = a if isinstance(a, list) else [a]
        out += f'<details class="ds-acc"><summary>{q}</summary><div class="ds-body">' + ''.join(f'<p>{p}</p>' for p in paras) + '</div></details>'
    return out + '</div>'

def faq_ld(items):
    def plain(a):
        import re
        return re.sub(r'<[^>]+>', '', ' '.join(a) if isinstance(a, list) else a)
    return {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': plain(a)}} for q, a in items]}

def band(title, text, primary=('Open free account', ONBOARD), secondary=None):
    s = f'<a class="ds-btn ds-btn-i" href="{E(L(primary[1]))}" data-cta="band">{primary[0]}</a>'
    if secondary: s += f'<a class="ds-btn ds-btn-o" href="{E(L(secondary[1]))}">{secondary[0]}</a>'
    return (f'<section class="ds-section"><div class="ds-band"><div><h2>{title}</h2><p>{text}</p></div>'
            f'<div class="ds-actions" style="margin:0">{s}</div></div></section>')

def blogs(items, more=('See more articles', '/blog')):
    body = '<div class="ds-grid ds-grid-3">' + ''.join(
        f'<a class="ds-card ds-feat" href="{E(L(h))}"><h3>{t}</h3><span class="ds-go">Read more</span></a>' for t, h in items) + '</div>'
    body += f'<p style="margin:12px 0 0"><a class="ds-link ds-arrow" href="{E(L(more[1]))}">{more[0]}</a></p>'
    return body

def table(caption, heads, rows, cls='', foot=''):
    """heads: list of (label, left?) ; rows: list of lists of cell html (first cell = th scope=row)."""
    t = f'<div class="ds-tw {cls}"><table><caption class="ds-sr">{caption}</caption><thead><tr>'
    lefts = []
    for i, h in enumerate(heads):
        lab, left = (h if isinstance(h, tuple) else (h, i == 0))
        lefts.append(left)
        t += f'<th scope="col"{" class=l" if left and i else ""}>{lab}</th>'
    t += '</tr></thead><tbody>'
    for r in rows:
        t += '<tr>' + f'<th scope="row">{r[0]}</th>' + ''.join(
            f'<td{" class=l" if lefts[j + 1] else ""}>{c}</td>' for j, c in enumerate(r[1:])) + '</tr>'
    return t + '</tbody></table>' + foot + '</div>'

def tabs(prefix, labels, panels, label='Views'):
    """labels: list of str; panels: list of html. Switches views, so it uses underline tabs."""
    b = f'<div class="ds-tabs" role="tablist" aria-label="{E(label)}" data-tabs="{prefix}">'
    for i, l in enumerate(labels):
        b += f'<button role="tab" id="{prefix}-t{i}" aria-controls="{prefix}-p{i}" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}">{l}</button>'
    b += '</div>'
    for i, p in enumerate(panels):
        b += f'<div role="tabpanel" id="{prefix}-p{i}" aria-labelledby="{prefix}-t{i}"{"" if i == 0 else " hidden"} style="margin-top:20px">{p}</div>'
    return b

def chips(group, items, label, on=0):
    """items: (value, text) ; used for filters"""
    b = f'<div class="ds-chips ds-filter" role="group" aria-label="{E(label)}" data-chips="{group}">'
    for i, (v, t) in enumerate(items):
        b += f'<button type="button" data-v="{E(v)}" aria-pressed="{"true" if i == on else "false"}"{" class=on" if i == on else ""}>{t}</button>'
    return b + '</div>'

def fld(id_, label, val, unit_pre='', unit_post='', mn=0, mx=100, step=1, lo='', hi=''):
    pre = f'<span>{unit_pre}</span>' if unit_pre else ''
    post = f'<b>{unit_post}</b>' if unit_post else ''
    return (f'<div class="ds-fld"><div class="ds-fh"><label for="{id_}">{label}</label>'
            f'<div class="ds-in">{pre}<input id="{id_}" type="text" inputmode="decimal" value="{val}" data-num autocomplete="off">{post}</div></div>'
            f'<input class="ds-range" type="range" min="{mn}" max="{mx}" step="{step}" value="{val}" data-for="{id_}" aria-label="{E(label)} slider">'
            f'<div class="ds-rl"><span>{lo}</span><span>{hi}</span></div></div>')

def tag(txt='Sample'): return f'<span class="ds-tag" title="Sample data. Connect your market data feed.">{txt}</span>'

# ---------------------------------------------------------------- hero + lead
def lead_card(page, title='Open a free Demat account', sub='Join 9 lakh customers. No account opening charges.', uid=None):
    u = uid or page
    return f'''<div class="ds-card ds-lead" data-lead-card>
<h2>{title}</h2><p class="ds-sub">{sub}</p>
<form data-lead="{page}" novalidate>
<label for="mob-{u}">Mobile number</label>
<div class="ds-row2"><div class="ds-in"><span class="pre">+91</span><input id="mob-{u}" name="mobile" type="tel" inputmode="numeric" autocomplete="tel-national" placeholder="10-digit mobile number" aria-describedby="msg-{u}" required></div>
<button class="ds-btn ds-btn-p ds-btn-block" type="submit">Get started</button></div>
<p class="ds-msg" id="msg-{u}" role="status" aria-live="polite"></p>
<p class="ds-fine">By continuing you agree to the <a href="{SITE}/terms-and-conditions" rel="noopener">Terms</a> and <a href="{SITE}/privacy-policy" rel="noopener">Privacy policy</a>, and to be contacted about opening your account.</p>
</form></div>'''

def hero(page, h1, sub, points, lead=True, extra='', actions=True, crumbs=None):
    cr = ''
    if crumbs:
        cr = '<ol class="ds-crumb" aria-label="Breadcrumb">' + ''.join(
            (f'<li><a href="{E(L(h))}">{t}</a></li>' if h else f'<li aria-current="page">{t}</li>') for t, h in crumbs) + '</ol>'
    act = ''
    if actions:
        act = (f'<div class="ds-actions"><a class="ds-btn ds-btn-p" href="{ONBOARD}" data-cta="hero">Open account</a>'
               f'<a class="ds-btn ds-btn-s" href="{APP}" rel="noopener">Download app</a></div>')
    right = lead_card(page) if lead else extra
    g = f'<div class="ds-hero-g" style="{"margin-top:16px" if cr else ""}">' if right else f'<div style="{"margin-top:16px" if cr else ""}">'
    r = f'<div>{right}</div>' if right else ''
    return (f'<header class="ds-hero">{cr}{g}<div>'
            f'<h1 class="ds-h1">{h1}</h1><p class="ds-p">{sub}</p>{checks(points) if points else ""}{act if not lead else ""}</div>'
            f'{r}</div></header>')

def trust(items=None, reg=True):
    items = items or [('9 lakh+', 'Customers'), ('₹11', 'Flat per executed order*'), ('14%', 'Flat MTF interest'), ('₹0', 'Account opening charges')]
    s = '<section class="ds-section"><div class="ds-card"><div class="ds-trust">' + ''.join(f'<div><b>{v}</b><span>{l}</span></div>' for v, l in items) + '</div>'
    if reg:
        s += ('<p class="ds-reg">SEBI-registered stock broker (INZ000036136) and depository participant (IN-DP-423-2019). Member of NSE, BSE and MCX. '
              '*Applicable in all segments of NSE (CM, FO, CD), BSE (CM, FO) and MCX.</p>')
    return s + '</div></section>'

# ---------------------------------------------------------------- learn tabs
def learn(groups):
    labs = [g for g, _ in groups]
    panels = []
    for g, items in groups:
        ls = ''.join(f'<a href="{E(SITE + h)}">{t}</a>' for t, h in items)
        panels.append(f'<p class="ds-links">{ls}</p>')
    return section('Learn before you invest', tabs('learn', labs, panels, 'Learning topics') +
                   f'<p style="margin:8px 0 0"><a class="ds-link ds-arrow" href="{SITE}/blog">View all articles</a></p>',
                   lede='Plain-language guides from the Indiabulls research and support team.')

# ---------------------------------------------------------------- shell
FOOT_COLS = [
    ('Products', [('Stocks', '/stock'), ('Mutual funds', '/mutual-fund'), ('IPO', '/ipo'), ('Futures and options', '/derivative-trading'),
                  ('ETFs', '/etf'), ('Stock SIP', '/stock-sip'), ('MTF', '/margin-trading-facility')]),
    ('Markets', [('Market movers', '/stock/market-movers'), ('Indices', '/indices'), ('Stock screener', '/stock/screener'),
                 ('Corporate actions', '/stock/corporate-actions'), ('News and events', '/news-and-events')]),
    ('Tools', [('Calculators', '/calculators'), ('SIP calculator', '/calculators/sip-calculator'), ('Brokerage calculator', '/calculators/brokerage-calculator'),
               ('Option chain', '/option-chain'), ('Charts for traders', '/charts-for-traders'), ('IB Algo', '/ib-algo')]),
    ('Company', [('About us', '/about-us/overview'), ('Pricing', '/pricing'), ('Partner with us', '/partner'), ('Blog', '/blog'),
                 ('Support', '/support'), ('Download forms', '/download-forms')]),
]
SOC = [('yt', 'YouTube', 'https://www.youtube.com/@Indiabullssec'), ('ig', 'Instagram', 'https://www.instagram.com/indiabullssec/'),
       ('x', 'X', 'https://x.com/Indiabullssec'), ('in', 'LinkedIn', 'https://www.linkedin.com/company/indiabullssec'),
       ('fb', 'Facebook', 'https://www.facebook.com/indiabullssec'), ('wa', 'WhatsApp channel', 'https://www.whatsapp.com/channel/0029Vao60mKK5cDGCf3zJz0m')]

def footer():
    cols = ''.join(f'<div><h3>{h}</h3><ul>' + ''.join(f'<li><a href="{E(L(p))}">{t}</a></li>' for t, p in ls) + '</ul></div>' for h, ls in FOOT_COLS)
    soc = ''.join(f'<a class="ds-icon-btn" href="{u}" rel="noopener" aria-label="{n}">{ico(i)}</a>' for i, n, u in SOC)
    az = ''.join(f'<a href="{SITE}/stock/stocks-list/{c}">{c.upper()}</a>' for c in 'abcdefghijklmnopqrstuvwxyz')
    return f'''<footer class="ds-ftr"><div class="ds-wrap">
<div class="ds-fcols"><div class="brand"><a class="ds-logo" href="index.html" aria-label="Indiabulls Securities home"><img class="l" src="{LOGO % 'light'}" alt="Indiabulls Securities" width="150" height="26"><img class="d" src="{LOGO % 'dark'}" alt="" width="150" height="26"></a>
<p>Trade stocks, F&amp;O, IPOs and mutual funds from one account, at ₹11 flat per executed order*.</p>
<div class="ds-actions"><a class="ds-btn ds-btn-p" href="{ONBOARD}" data-cta="footer">Open account</a><a class="ds-btn ds-btn-s" href="{APP}" rel="noopener">Download app</a></div>
<div class="ds-soc">{soc}</div></div>{cols}</div>
<div class="ds-legal">
<details><summary>Stocks A to Z</summary><div class="ds-letters">{az}<a href="{SITE}/stock/stocks-list/others">Others</a></div></details>
<details><summary>Attention investors</summary><ul>
<li>Update your mobile number and email ID with your stock broker and depository participant to receive transaction information from the exchange and NSDL/CDSL.</li>
<li>KYC is a one-time exercise while dealing in securities markets, through any SEBI-registered intermediary.</li>
<li>No cheque is needed to subscribe to an IPO. Authorise your bank in the application form (ASBA/UPI).</li>
<li>Old DIS booklets are not accepted from 07-01-2016. Submit a requisition slip for a new DIS booklet.</li></ul></details>
<p><b>Risk disclosure.</b> Investments in the securities market are subject to market risks. Read all related documents carefully before investing. Brokerage will not exceed the SEBI-prescribed limit. Mutual fund investments are subject to market risks; past performance is not a guide to future returns.</p>
<p>Indiabulls Securities Limited (formerly Dhani Stocks Limited) · CIN U74999DL2003PLC122874 · SEBI Stock Broker INZ000036136 · NSE 08756 (CM, F&amp;O, CD) · BSE 907 (CM, F&amp;O) · MCX 12835 · SEBI DP IN-DP-423-2019 (NSDL IN302236, CDSL 12029900) · SEBI Research Analyst INH000022358 (BSE enlistment 6629) · AMFI ARN-160411 (mutual fund distribution) · APMI APRN06094 (PMS distribution).</p>
<p>Registered office: A-2, First Floor, Kirti Nagar, New Delhi 110015. Tel 011-41052775. Correspondence office: Plot no. 108, 5th Floor, IT Park, Udyog Vihar, Phase I, Gurugram 122016, Haryana. Email <a href="mailto:helpdesk@indiabulls.com">helpdesk@indiabulls.com</a> · Customer service <a href="tel:02261446300">022-61446300</a>.</p>
<p>*Applicable in all segments of NSE (CM, FO, CD), BSE (CM, FO) and MCX. © 2026 Indiabulls Securities. <a href="{SITE}/terms-and-conditions">Terms</a> · <a href="{SITE}/privacy-policy">Privacy</a> · <a href="{SITE}/disclaimer">Disclaimer</a> · <a href="{SITE}/grievance-redressal">Grievance redressal</a></p>
</div></div></footer>'''

def header(active):
    import menu as M
    nav = M.desktop_nav(active, L, ONBOARD)
    mm = M.mobile_menu(active, L, ONBOARD)
    return f'''<header class="ds-hdr"><div class="ds-wrap">
<a class="ds-logo" href="index.html" aria-label="Indiabulls Securities home"><img class="l" src="{LOGO % 'light'}" alt="Indiabulls Securities" width="150" height="26"><img class="d" src="{LOGO % 'dark'}" alt="" width="150" height="26"></a>
<nav class="ds-nav" aria-label="Main">{nav}</nav><span class="ds-sp"></span>
<div class="ds-sh" id="sh"><button type="button" class="ds-icon-btn ds-sbtn" id="sbtn" aria-label="Search" aria-expanded="false" aria-controls="sp">{ico('search')}</button>
<div class="ds-spanel" id="sp"><div class="ds-search ds-sbox">{ico('search')}<input id="q" type="search" placeholder="Search stocks" aria-label="Search stocks, IPOs, calculators and pages" autocomplete="off" role="combobox" aria-expanded="false" aria-controls="sm" aria-autocomplete="list"><kbd id="kbd">⌘K</kbd></div>
<div class="ds-smenu" id="sm" role="listbox" aria-label="Search results" hidden></div></div></div>
<button type="button" class="ds-icon-btn ds-themebtn" data-theme-toggle aria-label="Switch theme">{ico('moon')}</button>
<a class="ds-btn ds-btn-s ds-btn-sm ds-login" href="{LOGIN}" rel="noopener">Login</a>
<a class="ds-btn ds-btn-p ds-btn-sm" href="{ONBOARD}" data-cta="header">Open account</a>
<button type="button" class="ds-icon-btn ds-menubtn" id="menubtn" aria-label="Menu" aria-expanded="false" aria-controls="menu">{ico('menu')}</button>
</div><nav class="ds-menu" id="menu" aria-label="Menu" hidden>{mm}<a class="ds-mrow" href="{LOGIN}" rel="noopener">Login</a><button type="button" class="ds-mrow" data-theme-toggle><span>Switch theme</span></button></nav></header>'''

def page(slug, title, desc, body, active, jsonld=None, og_title=None, mob=('Free account opening', 'Open account'), scripts=(), path=None, robots='index, follow, max-image-preview:large'):
    ld = ''
    for j in (jsonld or []):
        ld += f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>\n'
    canon = SITE + ('/' if slug == 'index' else '/' + (path or {v: k for k, v in LOCAL.items()}[slug + '.html']).lstrip('/'))
    extra = ''.join(f'<script src="{E(x)}" defer></script>\n' for x in scripts)
    return f'''<!DOCTYPE html>
<html lang="en-IN" data-theme="light">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="website"><meta property="og:title" content="{E(og_title or title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{canon}">
<meta name="theme-color" content="#0B7A3B">
<link rel="preconnect" href="https://image.indiabullssecurities.com">
<link rel="stylesheet" href="assets/design-system.css">
<script>try{{var t=localStorage.getItem('ib-theme')||(matchMedia('(prefers-color-scheme:dark)').matches?'dark':'light');document.documentElement.setAttribute('data-theme',t)}}catch(e){{}}</script>
<script>window.IB={{onboard:"{ONBOARD}",leadEndpoint:"",page:"{slug}"}};</script>
{ld}</head>
<body class="ds-page">
<a class="ds-skip" href="#main">Skip to content</a>
{header(active)}
<main id="main"><div class="ds-wrap">
{body}
</div></main>
{footer()}
<div class="ds-mob" id="mob" aria-hidden="true"><p><b>{mob[0]}</b>₹11 flat per executed order*</p><a class="ds-btn ds-btn-p" href="{ONBOARD}" data-cta="sticky" tabindex="-1">{mob[1]}</a></div>
<script src="assets/search-index.js" defer></script>
<script src="assets/site.js" defer></script>
{extra}</body></html>'''
