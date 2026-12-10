"""Header navigation (dropdowns), mobile menu and the search index.
Structure comes from an audit of indiabullssecurities.com (167 sitemap URLs, homepage mega-menu, product pages)."""
import html, json
E = html.escape

# kind: 'link' (plain) or 'dd' (dropdown). cols: [(heading, [(title, path, description)])]. promo: (title, text, label, path)
MENU = [
    dict(label='Products', kind='dd', match=['/stock', '/mutual-fund', '/ipo', '/derivative-trading'], cols=[
        ('Invest', [('Stocks', '/stock', 'Invest with real-time insights'), ('Mutual funds', '/mutual-fund', 'SIPs from ₹100 a month'), ('IPO', '/ipo', 'Open and upcoming issues'),
                    ('ETFs', '/etf', 'Index and sector exposure'), ('NFOs', '/mutual-fund/nfo', 'New fund offers'), ('Bonds and G-Secs', '/bonds', 'Fixed-income instruments'),
                    ('Stock SIP', '/stock-sip', 'Invest monthly in stocks')]),
        ('Trade', [('Equity trading', '/equity-trading', 'Delivery and intraday'), ('Futures and options', '/derivative-trading', 'Option chain, OI and payoff'),
                   ('Currency', '/currency-trading', 'Currency futures and options'), ('Commodity', '/commodity-trading', 'MCX futures and options'),
                   ('Margin trading (MTF)', '/margin-trading-facility', 'Flat 14% interest'), ('IB Algo', '/ib-algo', 'No-code strategies')]),
        ('Platforms and tools', [('Mobile app', '/mobile-app', 'Trade on the go'), ('IBT ProTrade', '/ibt-protrade', 'Web terminal'), ('PIB EXE', '/power-indiabulls-exe', 'Desktop platform'),
                                 ('Charts for traders', '/charts-for-traders', 'Advanced technical charts'), ('Option chain', '/option-chain', 'Greeks, OI and premiums'),
                                 ('Option analytics', '/option-analytics', 'Combined and multi-strike OI'), ('F&O analytics', '/f&o-analytics', 'OI build-up, FII/DII data')]),
    ], promo=('Open a free Demat account', '₹11 flat per executed order across segments*, ₹0 account opening.', 'Open account', 'ONBOARD')),
    dict(label='Markets', kind='dd', match=['/stock/market-movers', '/indices'], cols=[
        ('Live markets', [('Market movers', '/stock/market-movers', 'Top gainers and losers'), ('Indices', '/indices', 'Nifty 50, sectoral and thematic'),
                          ('Stock screener', '/stock/screener', 'Filter by price, volume, fundamentals'), ('Corporate actions', '/stock/corporate-actions', 'Dividends, splits, bonus'),
                          ('News and events', '/news-and-events', 'Market news and results calendar')]),
        ('Funds and lists', [('Mutual fund screener', '/mutual-fund/screener', 'Shortlist schemes'), ('Scheme comparison', '/mutual-fund/scheme-comparison', 'Compare funds side by side'),
                             ('Stocks A to Z', '/stock/stocks-list/a', 'Every listed stock'), ('ETFs A to Z', '/etf/etf-list/a', 'Every ETF'), ('Benchmark rates', '/benchmark-rates', 'Interest rate benchmarks')]),
        ('Research', [('Research reports', '/research', 'Views from our research team'), ('Blog', '/blog', 'Guides and market explainers')]),
    ], promo=('IPOs open now', 'See open and upcoming issues with dates and price bands.', 'View IPO list', '/ipo')),
    dict(label='Calculators', kind='dd', match=['/calculators'], cols=[
        ('Invest and save', [('SIP calculator', '/calculators/sip-calculator', None), ('Step-up SIP calculator', '/calculators/step-up-sip-calculator', None), ('Lumpsum calculator', '/calculators/lumpsum-calculator', None),
                             ('SWP calculator', '/calculators/swp-calculator', None), ('FD calculator', '/calculators/fd-calculator', None), ('PPF calculator', '/calculators/ppf-calculator', None), ('NPS calculator', '/calculators/nps-calculator', None)]),
        ('Trade', [('Brokerage calculator', '/calculators/brokerage-calculator', None), ('F&O margin calculator', '/calculators/margin-calculator', None), ('Greeks calculator', '/calculators/greeks-calculator', None),
                   ('Stock average calculator', '/calculators/stock-average-calculator', None)]),
        ('Plan, loans and tax', [('Retirement calculator', '/calculators/retirement-calculator', None), ('Goal planning calculator', '/calculators/goal-planning-calculator', None), ('CAGR calculator', '/calculators/cagr-calculator', None),
                                 ('EMI calculator', '/calculators/emi-calculator', None), ('Income tax calculator', '/calculators/income-tax-calculator', None), ('HRA calculator', '/calculators/hra-calculator', None)]),
    ], promo=('All 25 calculators', 'Investing, saving, trading, loans and tax in one place.', 'See all calculators', '/calculators')),
    dict(label='Pricing', kind='link', path='/pricing', match=['/pricing']),
    dict(label='Learn', kind='dd', match=['/blog'], cols=[
        ('Learn', [('Blog', '/blog', 'Guides, strategies and explainers'), ('Research reports', '/research', 'Market and stock research'), ('Frequently asked questions', '/frequently-asked-questions', 'Accounts, trading, funds')]),
        ('By topic', [('Stock market basics', '/blog', None), ('Trading strategies', '/blog', None), ('Investment options', '/blog', None), ('Market insights', '/blog', None), ('Financial planning', '/blog', None)]),
    ], promo=('Talk to a Relationship Manager', 'Guidance on accounts, products and plans.', 'Get support', '/support')),
    dict(label='More', kind='dd', match=[], cols=[
        ('Company', [('About us', '/about-us/overview', None), ('Management team', '/about-us/management-team', None), ('Board of directors', '/about-us/board-of-directors', None), ('Partner with us', '/partner', None)]),
        ('Investors', [('Investor charter (stock broker)', '/investors/investor-charter-stock-broker', None), ('Risk disclosures', '/investors/risk-disclosures', None), ('Policies and codes', '/investors/policies-and-codes', None),
                       ('Annual reports', '/investors/annual-reports', None), ('Announcements', '/investors/announcements', None), ('Investor complaint data', '/investors/investor-complaint-data-stock-broker', None)]),
        ('Help', [('Support', '/support', None), ('Download forms', '/download-forms', None), ('Account closure', '/account-closure', None), ('Grievance redressal', '/grievance-redressal', None),
                  ('Lodge a complaint', '/complaint', None), ('Filing complaints on SCORES', '/filing-complaints-on-scores', None)]),
    ], promo=None),
]

CHEV = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>'


def _href(path, L, ONBOARD):
    return ONBOARD if path == 'ONBOARD' else L(path)


def desktop_nav(active, L, ONBOARD):
    out = ''
    for i, m in enumerate(MENU):
        on = active in m['match']
        cur = ' aria-current="page"' if on else ''
        if m['kind'] == 'link':
            out += f'<div class="ds-ni"><a class="ds-nl" href="{E(L(m["path"]))}"{cur}>{m["label"]}</a></div>'
            continue
        cols = m['cols']; promo = m.get('promo')
        n = len(cols) + (1 if promo else 0)
        body = ''
        for h, items in cols:
            body += f'<div><p class="ds-dh">{h}</p>'
            for t, p, d in items:
                body += f'<a class="ds-mi" href="{E(L(p))}"><b>{E(t)}</b>{f"<small>{E(d)}</small>" if d else ""}</a>'
            body += '</div>'
        if promo:
            pt, px, pl, pp = promo
            dc = ' data-cta="menu"' if pp == 'ONBOARD' else ''
            body += (f'<div class="ds-card ds-promo"><p class="ds-dh" style="margin:0">{E(pt)}</p><p class="ds-p" style="margin-top:6px">{E(px)}</p>'
                     f'<a class="ds-btn {"ds-btn-p" if pp == "ONBOARD" else "ds-btn-s"}" href="{E(_href(pp, L, ONBOARD))}"{dc} style="margin-top:16px">{E(pl)}</a></div>')
        out += (f'<div class="ds-ni"><button type="button" class="ds-nb" aria-expanded="false" aria-controls="dd{i}"{cur}>{m["label"]}{CHEV}</button>'
                f'<div class="ds-dd" id="dd{i}" hidden><div class="ds-wrap" style="--c:{n}">{body}</div></div></div>')
    return out


def mobile_menu(active, L, ONBOARD):
    out = ''
    for m in MENU:
        if m['kind'] == 'link':
            out += f'<a class="ds-mrow" href="{E(L(m["path"]))}">{m["label"]}</a>'
            continue
        body = ''
        for h, items in m['cols']:
            body += f'<p class="ds-dh">{h}</p>' + ''.join(f'<a href="{E(L(p))}">{E(t)}</a>' for t, p, d in items)
        out += f'<details class="ds-macc"{" open" if active in m["match"] and False else ""}><summary>{m["label"]}</summary><div>{body}</div></details>'
    return out


def search_index(L, SITE, data):
    """Entries: t title, s subtitle, u url, g group, k extra keywords."""
    items = []
    for n, tk, s, p, c, v in data.GAINERS:
        items.append(dict(t=n, s=f'{tk} · NSE', u=L(f'/stock/{s}'), g='Stocks', k=tk))
    for n, s, code, *_rest in data.INDICES:
        items.append(dict(t=n, s=f'{code} · NSE index', u=L(f'/indices/{s}'), g='Indices', k=code))
    for n, s, cat, st, cl, lo, hi in data.IPOS:
        items.append(dict(t=n, s=f'{cat} IPO · ₹{lo}' + (f' – {hi}' if hi != lo else ''), u=L(f'/ipo/{s}'), g='IPOs', k='ipo'))
    items.append(dict(t='HDFC Aggressive Hybrid Fund', s='Aggressive Hybrid · Mutual fund', u=L('/mutual-fund/hdfc-aggressive-hybrid-fund'), g='Mutual funds', k='hdfc hybrid fund nav sip'))
    for t, s, d, c in data.CALCS:
        items.append(dict(t=t, s=d, u=L(f'/calculators/{s}'), g='Calculators', k=c))
    seen = set()
    for m in MENU:
        if m['kind'] == 'link':
            items.append(dict(t=m['label'], s='Brokerage and charges', u=L(m['path']), g='Pages', k='fees brokerage charges price'))
            continue
        for h, its in m['cols']:
            for t, p, d in its:
                if h in ('Invest and save', 'Trade', 'Plan, loans and tax') and m['label'] == 'Calculators': continue
                if p == '/blog' and t not in ('Blog',): continue
                key = (t, p)
                if key in seen: continue
                seen.add(key)
                items.append(dict(t=t, s=d or h, u=L(p), g='Pages', k=m['label']))
    for g, ls in data.LEARN:
        for t, p in ls:
            if p.startswith('/calculators'): continue
            items.append(dict(t=t, s=g, u=SITE + p, g='Articles', k='blog learn'))
    return items
