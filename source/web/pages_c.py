"""Detail-page templates: mutual fund scheme, IPO, index.
Each function takes ONE record (the JSON saved by fetch_live.py) and returns a full page,
so the same template can be looped over every scheme / IPO / index in the sitemaps."""
import json, os, re
from shell import *
from data import *
from pages_a import chg, idx_strip, sip_card

RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'raw', 'web')
def load(n): return json.load(open(os.path.join(RAW, n + '.json'), encoding='utf-8'))

MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
def dl(iso):
    y, m, d = iso.split('-'); return f'{int(d):02d} {MON[int(m) - 1]} {y}'
def dls(iso):
    y, m, d = iso.split('-'); return f'{int(d)} {MON[int(m) - 1]}'
def num(x, dp=2): return inr(x, dp)
def trim(t, n=96):
    t = re.sub(r'\s+', ' ', t).strip()
    if len(t) <= n: return t
    return t[:n].rsplit(' ', 1)[0].rstrip(',;:( ') + '…'

def rail(page):
    return (f'<aside class="ds-rail" aria-label="Open an account">{lead_card(page, "Start investing with Indiabulls", "Open a free Demat account in minutes. No account opening charges.", uid=page + "-rail")}'
            '</aside>')
def mobile_lead(page):
    return f'<section class="ds-section ds-only-m">{lead_card(page, "Start investing with Indiabulls", "Open a free Demat account in minutes. No account opening charges.", uid=page + "-m")}</section>'
def detail(main, page):
    return f'<div class="ds-detail"><div>{main}</div>{rail(page)}</div>'

def kv(items, cls=''):
    return f'<div class="ds-kv {cls}">' + ''.join(f'<div><span>{k}</span><b>{v}</b></div>' for k, v in items) + '</div>'

def rng(low, high, last, lo_lab, hi_lab, label):
    pos = max(0, min(100, (last - low) / (high - low) * 100)) if high > low else 50
    return (f'<div class="ds-rng"><div class="ds-bar" role="img" aria-label="{E(label)}: {pos:.0f}% of the way from the low to the high"><i style="width:{pos:.0f}%"></i></div>'
            f'<div class="ds-rl"><span>{lo_lab}</span><span>{hi_lab}</span></div></div>')

def pp(v):
    c = 'up' if v > 0 else 'dn' if v < 0 else 'nt'
    a = '▲ ' if v > 0 else '▼ ' if v < 0 else ''
    return f'<span class="ds-chg {c}">{a}{abs(v):.2f} pp</span>'
def pct_cell(v):
    return f'{v:+.2f}%' if v else '0.00%'

DISC_MF = 'Mutual fund investments are subject to market risks. Read all scheme related documents carefully. Past performance may or may not be sustained in future and is not a guide to future returns.'

# ====================================================================== MUTUAL FUND SCHEME
def mf_scheme(d=None):
    d = d or load('mf')
    name, cat = d['name'], d['category']
    nav, nd = d['nav'], dl(d['nav_date'])
    det = d['details']
    house = name.split(' ')[0]
    r = {x['period']: x for x in d['returns']}
    r5 = r['5 Year']
    hold = d['holdings']
    top_sum = sum(float(h['pct']) for h in hold)
    faqs = [
        (f'What is the latest NAV of {name}?', f'The latest NAV of {name} is ₹{nav} as of {nd}.'),
        (f'What is the minimum SIP amount for {name}?', f'You can start a SIP from {det["Min SIP Amount"]} a month. Additional investments start from {det["Min Additional Inv."]}.'),
        (f'What are the returns of {name}?', f'This {cat} fund has returned {pct_cell(r["1 Year"]["ret"])} in 1 year, {pct_cell(r["3 Year"]["ret"])} a year over 3 years and {pct_cell(r["5 Year"]["ret"])} a year over 5 years. Since launch it has returned {pct_cell(r["Since Launch"]["ret"])} a year. Past performance is not a guide to future returns.'),
        (f'What is the expense ratio of {name}?', f'The expense ratio is {d["expense"]}% for the {det["Plan Type"]} plan. It is deducted from the fund’s assets every day, so it is already reflected in the NAV.'),
        (f'Who manages {name}?', f'{d["manager"]["name"]} is the fund manager.'),
        (f'What is the risk level of {name}?', f'The scheme is marked {d["risk"]} risk. As an {cat.lower()} fund it holds mostly equity along with debt, so its value can swing sharply in the short term.'),
        (f'What is the exit load and tax on {name}?', [f'Exit load: {"none" if d["exit"].get("Exit Load") in ("--", None) else d["exit"]["Exit Load"]}.', d['exit'].get('Tax implications', '') + ' Tax rules change, so check with your tax adviser.']),
        ('How can I invest in this fund with Indiabulls Securities?', 'Open a free Demat account, complete your KYC, then start a SIP or invest a lump sum from the Indiabulls Securities app or web platform. Indiabulls Securities distributes mutual funds as an AMFI-registered distributor.'),
        ('When is the NAV updated?', 'Mutual fund NAVs are declared for each business day, usually by late evening. The NAV shown here is the latest one available.'),
    ]
    tags = (f'<div class="ds-tags"><span class="ds-tag">{cat}</span><span class="ds-tag">{det["Plan Type"]} plan · {det["Plan Option"]}</span>'
            f'<span class="ds-tag">{d["risk"]} risk</span><span class="ds-tag">Rating {d["rating"]}</span>'
            + (f'<span class="ds-tag">Rank #{d["rank"]} in category</span>' if d.get('rank') else '') + '</div>')
    head = (f'<header class="ds-hero"><ol class="ds-crumb" aria-label="Breadcrumb"><li><a href="{L("/")}">Home</a></li><li><a href="{L("/mutual-fund")}">Mutual funds</a></li><li aria-current="page">{E(name)}</li></ol>'
            f'<div style="margin-top:16px"><h1 class="ds-h1">{E(name)}</h1>{tags}'
            f'<div class="ds-quote"><span class="ds-big">₹{nav}</span><small>NAV as of {nd}</small></div></div></header>')

    keys = kv([('AUM (fund size)', f'₹{d["aum"]}'), ('Expense ratio', f'{d["expense"]}%'), ('Min SIP', det['Min SIP Amount']), ('Min additional investment', det['Min Additional Inv.']),
               ('Risk level', d['risk']), ('Exit load', 'None' if d['exit'].get('Exit Load') in ('--', None) else d['exit']['Exit Load'])])
    main = section('Fund snapshot', f'<div class="ds-card">{keys}</div><p class="ds-note">Fund data as of {nd}. Source: Indiabulls Securities mutual fund page, {SNAP}.</p>', id='snapshot')

    rows = ''.join(f'<tr><th scope="row">{x["period"]}</th><td>{pct_cell(x["ret"])}</td><td>{pp(x["vs"])}</td><td>{("#" + x["rank"]) if x["rank"] else "–"}</td></tr>' for x in d['returns'])
    ret = (f'<div class="ds-tw"><table><caption class="ds-sr">Returns of {E(name)} compared with its category average</caption><thead><tr><th scope="col">Period</th><th scope="col">Fund return</th><th scope="col">Vs category average</th><th scope="col">Category rank</th></tr></thead><tbody>{rows}</tbody></table></div>'
           f'<p class="ds-note">Returns for 1, 3 and 5 years are annualised. “Vs category average” is the fund return minus the category average, in percentage points. {DISC_MF}</p>')
    main += section('Returns', ret, id='returns')

    main += mobile_lead('mf-scheme')

    # pros and cons
    pc = ('<div class="ds-prc"><div class="ds-card"><h3>Pros</h3>' + checks(d['pros']) + '</div>'
          '<div class="ds-card"><h3>Cons</h3><ul class="ds-list">' + ''.join(f'<li>{E(c)}</li>' for c in d['cons']) + '</ul></div></div>'
          '<p class="ds-note">Generated from the fund’s returns, costs and rank. It is a data summary, not advice.</p>')
    main += section('Pros and cons', pc, id='proscons')

    # SIP planner
    sip = sip_card('mf-sip', rate=8.5)
    main += section('Plan a SIP', f'<p class="ds-p" style="margin-bottom:16px">Start from {det["Min SIP Amount"]} a month. The return rate below is pre-set near this fund’s 5-year return of {r5["ret"]:.2f}% a year. Change it to see other cases. Estimates only.</p>{sip}', id='sip')

    # holdings
    mx = max(float(h['pct']) for h in hold)
    hr = ''.join(f'<tr><th scope="row">{E(h["company"])}</th><td class="l hm">{E(h["sector"])}</td><td class="hm">{num(float(h["value"]))}</td>'
                 f'<td><div style="display:flex;align-items:center;gap:8px;justify-content:flex-end">{h["pct"]}%<div class="ds-bar" style="width:56px" aria-hidden="true"><i style="width:{float(h["pct"]) / mx * 100:.0f}%"></i></div></div></td></tr>' for h in hold)
    ht = (f'<div class="ds-tw"><table><caption class="ds-sr">Top {len(hold)} holdings of {E(name)}</caption><thead><tr><th scope="col">Company</th><th scope="col" class="l hm">Sector</th><th scope="col" class="hm">Value (₹ Cr)</th><th scope="col">% of assets</th></tr></thead><tbody>{hr}</tbody></table></div>'
          f'<p class="ds-note">The top {len(hold)} holdings make up {top_sum:.2f}% of the fund. Holdings change as the fund manager rebalances.</p>')
    main += section('Top holdings', ht, id='holdings')

    # about the fund
    ex = d['exit']
    info = ('<ul class="ds-lines">' +
            f'<li><span>Investment objective</span><b style="font-weight:500;max-width:60ch">{E(d["objective"])}.</b></li>'
            f'<li><span>Fund manager</span><b>{E(d["manager"]["name"])}</b></li>'
            f'<li><span>Plan and option</span><b>{det["Plan Type"]} · {det["Plan Option"]}</b></li>'
            f'<li><span>ISIN</span><b>{det["ISIN"]}</b></li>'
            f'<li><span>SIP allowed</span><b>{det["SIP Allowed"]}</b></li>'
            f'<li><span>Exit load</span><b>{"None" if ex.get("Exit Load") in ("--", None) else E(ex["Exit Load"])}</b></li>'
            f'<li><span>Stamp duty on investment</span><b>{E(ex.get("Stamp duty on investment", "–"))}</b></li></ul>')
    main += section('About the fund', f'<div class="ds-card">{info}</div><p class="ds-note">{E(ex.get("Tax implications", ""))} Tax rules change. Check with your tax adviser.</p>', id='about')
    main += section('Fund manager', f'<div class="ds-card"><h3 style="margin:0 0 8px;font-size:var(--fs-md);line-height:24px;font-weight:600">{E(d["manager"]["name"])}</h3><p class="ds-p">{E(d["manager"]["bio"])}</p></div>')

    # similar funds
    sim = ''.join(f'<a class="ds-card ds-feat" href="{SITE}/mutual-fund/{re.sub(r"[^a-z0-9]+", "-", s["name"].lower()).strip("-")}" rel="noopener"><h3>{E(s["name"])}</h3><p>{E(s["cat"])}</p>'
                  f'<span class="ds-big" style="font-size:var(--fs-lg);line-height:24px">{s["r3"]}</span><p style="margin-top:0">3-year return a year</p><span class="ds-go">View fund</span></a>' for s in d['similar'])
    if sim: main += section('Similar funds from the same fund house', f'<div class="ds-grid ds-grid-3">{sim}</div><p class="ds-note">Different category. Compare before you choose.</p>')

    main += band('Start a SIP with Indiabulls Securities', f'Open a free Demat account, then begin from {det["Min SIP Amount"]} a month.', ('Open free account', ONBOARD), ('Download app', APP))
    main += section('Frequently asked questions', faq(faqs))
    main += section('Learn more', f'<p class="ds-links"><a href="{SITE}/blog">What is a mutual fund?</a><a href="{SITE}/blog">SIP vs lump sum</a><a href="{SITE}/blog">How to read mutual fund returns</a><a href="{SITE}/mutual-fund">Browse all mutual funds</a></p>' +
                    f'<p class="ds-fine" style="margin-top:12px">{DISC_MF}</p>')
    body = head + detail(main, 'mf-scheme')
    ld = [faq_ld(faqs), {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE + '/'}, {'@type': 'ListItem', 'position': 2, 'name': 'Mutual funds', 'item': SITE + '/mutual-fund'},
        {'@type': 'ListItem', 'position': 3, 'name': name, 'item': f'{SITE}/mutual-fund/{d["slug"]}'}]}]
    return page('mf-' + d['slug'], f'{name}: NAV, Returns, Holdings & SIP | Indiabulls Securities',
                f'{name} NAV ₹{nav}, {pct_cell(r5["ret"])} 5-year return, expense ratio {d["expense"]}%, top holdings and SIP from {det["Min SIP Amount"]}. Invest with Indiabulls Securities.',
                body, '/mutual-fund', ld, mob=('Start a SIP', 'Open account'))

# ====================================================================== IPO DETAIL
def ipo_detail(d=None):
    d = d or load('ipo')
    c, i = d['compDetails'], d['ipoDetails']
    name = c['compName']
    lo, hi, lot = i['lowLt'], i['uppLt'], i['lotSize']
    ini = ''.join(w[0] for w in name.split()[:2]).upper()
    fin = d['financials']
    lots = d.get('ipoLotSize') or []
    faqs = [
        (f'What is the price band of the {name} IPO?', f'The price band is ₹{lo} to ₹{hi} per share. The issue opens on {dl(i["startDt"])} and closes on {dl(i["endDt"])}.'),
        (f'What is the lot size of the {name} IPO?', f'One lot is {lot} shares. At the upper price band of ₹{hi}, the minimum application is ₹{num(lot * hi, 0)}.'),
        (f'When will the {name} IPO list?', f'The tentative listing date is {dl(i["listedDt"])}. Allotment is expected on {dl(i["allotDt"])}, refunds start on {dl(i["initiationOfRefunds"])} and shares are credited on {dl(i["creditOfShares"])}.'),
        (f'How big is the {name} IPO?', f'The issue size is ₹{i["issueSize"]} crore.'),
        ('How do I apply for this IPO?', 'Log in to your Indiabulls Securities account, open the IPO section, choose this issue, enter your lots and approve the UPI mandate. You need a Demat account and PAN.'),
        ('How is IPO allotment decided?', 'If retail applications exceed the shares on offer, the registrar runs a computerised lottery. Applying for more lots does not improve your odds once an issue is heavily oversubscribed.'),
        ("What happens if I don't get an allotment?", 'The amount blocked in your bank account through UPI or ASBA is released after allotment. You are not charged.'),
    ]
    crumbs = (f'<ol class="ds-crumb" aria-label="Breadcrumb"><li><a href="{L("/")}">Home</a></li><li><a href="{L("/ipo")}">IPO</a></li><li aria-current="page">{E(name)}</li></ol>')
    head = (f'<header class="ds-hero">{crumbs}<div style="margin-top:16px">'
            f'<div class="ds-hd2"><span class="lg" aria-hidden="true">{ini}</span><h1 class="ds-h1">{E(name)} IPO</h1></div>'
            f'<div class="ds-tags"><span class="ds-tag">{i["compCategory"]}</span><span class="ds-tag" id="ipo-status" data-open="{i["startDt"]}" data-close="{i["endDt"]}" data-list="{i["listedDt"]}">–</span><span class="ds-tag">ISIN {c["isin"]}</span></div>'
            f'<div class="ds-quote"><span class="ds-big">₹{lo} – ₹{hi}</span><small>Price band per share · Lot size {lot} shares</small></div></div></header>')

    keys = kv([('Opens', dl(i['startDt'])), ('Closes', dl(i['endDt'])), ('Listing', dl(i['listedDt'])), ('Issue size', f'₹{i["issueSize"]} Cr'), ('Lot size', f'{lot} shares'),
               ('Minimum amount', f'₹{num(lot * hi, 0)}')])
    main = section('IPO details', f'<div class="ds-card">{keys}</div><p class="ds-note">Minimum amount is one lot at the upper price band. Source: Indiabulls Securities IPO page, {SNAP}. Dates can change. Check the offer document.</p>', id='details')

    steps_ = [('Issue opens', dl(i['startDt'])), ('Issue closes', dl(i['endDt'])), ('Allotment', dl(i['allotDt'])), ('Refunds start', dl(i['initiationOfRefunds'])), ('Shares credited', dl(i['creditOfShares'])), ('Listing', dl(i['listedDt']))]
    main += section('Schedule', '<div class="ds-card"><ul class="ds-lines">' + ''.join(f'<li><span>{a}</span><b>{b}</b></li>' for a, b in steps_) + '</ul></div><p class="ds-note">Tentative dates from the offer document. Funds are unblocked or debited as per the schedule.</p>', id='schedule')
    main += mobile_lead('ipo-detail')

    if lots:
        lr = ''.join(f'<tr><th scope="row">{E(x["application"])}</th><td>{x["lots"]}</td><td>{num(x["shares"], 0)}</td><td>₹{num(x["amt"], 0)}</td></tr>' for x in lots)
        main += section('How much do I need to apply?', f'<div class="ds-tw"><table><caption class="ds-sr">Application size by investor category</caption><thead><tr><th scope="col">Application</th><th scope="col">Lots</th><th scope="col">Shares</th><th scope="col">Amount at ₹{hi}</th></tr></thead><tbody>{lr}</tbody></table></div>'
                        '<p class="ds-note">Retail investors can apply up to ₹2,00,000 per PAN. S-HNI and B-HNI are the small and big non-institutional categories.</p>', id='apply-size')

    main += section(f'About {E(name)}', f'<div class="ds-card"><p class="ds-p">{E(d["about"])}</p></div><p class="ds-note">Company description from the offer document, as published on the Indiabulls Securities IPO page.</p>', id='about')

    def fin_tbl(rows):
        rows = sorted(rows, key=lambda x: x['year'])
        out = ''
        for k, x in enumerate(rows):
            g = ''
            if k and rows[k - 1]['totalRevenue']:
                g = f'{(x["totalRevenue"] / rows[k - 1]["totalRevenue"] - 1) * 100:+.1f}%'
            m = x['totalProfit'] / x['totalRevenue'] * 100 if x['totalRevenue'] else 0
            out += f'<tr><th scope="row">FY{x["year"]}</th><td>{num(x["totalRevenue"])}</td><td>{num(x["totalProfit"])}</td><td class="hm">{num(x["totalAssets"])}</td><td class="hm">{m:.1f}%</td><td class="hm">{g or "–"}</td></tr>'
        return (f'<div class="ds-tw"><table><caption class="ds-sr">Financials in ₹ crore</caption><thead><tr><th scope="col">Year</th><th scope="col">Revenue</th><th scope="col">Profit</th><th scope="col" class="hm">Total assets</th><th scope="col" class="hm">Profit margin</th><th scope="col" class="hm">Revenue growth</th></tr></thead><tbody>{out}</tbody></table></div>')
    panels = [fin_tbl(fin['consolidated']), fin_tbl(fin['standalone'])]
    main += section('Financials', tabs('fin', ['Consolidated', 'Standalone'], panels, 'Financial statements') +
                    '<p class="ds-note">All values in ₹ crore. Profit margin and revenue growth are worked out from the figures shown. Past results do not indicate future performance.</p>', id='financials')

    main += section('Strengths', '<div class="ds-card">' + checks([E(re.sub(r'\s+', ' ', s['desc'])) for s in d['strength']]) + '</div><p class="ds-note">As stated by the company in the offer document.</p>', id='strengths')
    rk = '<div class="ds-faq">' + ''.join(f'<details class="ds-acc"><summary>{E(trim(x["desc"], 90))}</summary><div class="ds-body"><p>{E(re.sub(chr(13) + "?" + chr(10), " ", x["desc"]))}</p></div></details>' for x in d['risks']) + '</div>'
    main += section(f'Key risks ({len(d["risks"])})', rk + '<p class="ds-note">Summary of risk factors from the offer document. Read the full red herring prospectus before you apply.</p>', id='risks')

    sub = ('<div class="ds-card"><p class="ds-p"><strong>Subscription data is not available yet.</strong> Subscription figures for each category are published once the issue is open. Check back from '
           f'{dl(i["startDt"])}.</p></div><p class="ds-note">Grey market premium is not shown. It is unofficial and not a guide to listing gains.</p>')
    main += section('Subscription status', sub, id='subscription')

    others = [x for x in IPOS if x[1] != d['slug']][:3]
    oc = ''.join(f'<a class="ds-card ds-feat" href="{L("/ipo/" + s)}"><h3>{E(n)}</h3><p>{cat} · ₹{lo2}' + (f' – ₹{hi2}' if hi2 != lo2 else '') + f' · Closes {dls(cl)}</p><span class="ds-go">View IPO</span></a>' for n, s, cat, st, cl, lo2, hi2 in others)
    main += section('More IPOs', f'<div class="ds-grid ds-grid-3">{oc}</div><p style="margin:12px 0 0"><a class="ds-link ds-arrow" href="{L("/ipo")}">See all IPOs</a></p>')
    main += band('Apply for this IPO in minutes', 'Open a free Demat account today and apply with UPI. No cheque needed.', ('Open free account', ONBOARD), ('Download app', APP))
    main += section('Frequently asked questions', faq(faqs))
    main += section('Before you apply', f'<p class="ds-fine">Investments in the securities market are subject to market risks. This page is for information and is not investment advice. Read the red herring prospectus before you apply. Applying does not guarantee allotment or listing gains.</p>')
    body = head + detail(main, 'ipo-detail')
    ld = [faq_ld(faqs), {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE + '/'}, {'@type': 'ListItem', 'position': 2, 'name': 'IPO', 'item': SITE + '/ipo'},
        {'@type': 'ListItem', 'position': 3, 'name': f'{name} IPO', 'item': f'{SITE}/ipo/{d["slug"]}'}]}]
    return page('ipo-' + d['slug'], f'{name} IPO: Price Band, Dates, Lot Size & Financials | Indiabulls Securities',
                f'{name} IPO opens {dl(i["startDt"])}, price band ₹{lo}–₹{hi}, lot size {lot}, issue size ₹{i["issueSize"]} Cr. See schedule, financials and risks. Apply with UPI.',
                body, '/ipo', ld, mob=('Apply for this IPO', 'Open account'))

# ====================================================================== INDEX DETAIL
def index_detail(d=None):
    d = d or load('index')
    name, sym = d['name'], d['symbol']
    ltp, ch, pct = d['ltp'], d['chg'], d['chg_pct']
    asof = d['as_of']
    off_hi = (ltp / d['w52_high'] - 1) * 100
    off_lo = (ltp / d['w52_low'] - 1) * 100
    faqs = [
        (f'What is the current level of {name}?', f'As of {asof}, {name} ({sym}) is at {num(ltp)} on NSE, {"up" if ch >= 0 else "down"} {num(abs(ch))} points ({abs(pct):.2f}%) from the previous close of {num(d["prev_close"])}.'),
        (f'What are the 52-week high and low of {name}?', f'{name} has touched a 52-week high of {num(d["w52_high"])} and a 52-week low of {num(d["w52_low"])}.'),
        (f'What is {name}?', f'{name} is an NSE index that tracks the combined price movement of a basket of stocks, so you can see how a market or sector is doing in one number. It is weighted by free-float market capitalisation.'),
        (f'Can I invest directly in {name}?', 'Not directly. You can invest through index funds and ETFs that track it, or trade its futures and options on the exchange.'),
        ('What are the market hours for the Indian stock exchanges?', 'The Indian equity markets (NSE and BSE) are open from 9:15 AM to 3:30 PM, Monday to Friday, excluding exchange-declared holidays.'),
        ('What are the charges for trading with Indiabulls Securities?', 'We charge a flat brokerage of ₹11 per executed order across all segments. Statutory charges like STT, exchange transaction charges and GST are applicable as per SEBI guidelines.'),
    ]
    head = (f'<header class="ds-hero"><ol class="ds-crumb" aria-label="Breadcrumb"><li><a href="{L("/")}">Home</a></li><li><a href="{L("/indices")}">Indices</a></li><li aria-current="page">{E(name)}</li></ol>'
            f'<div style="margin-top:16px"><h1 class="ds-h1">{E(name)}</h1>'
            f'<div class="ds-tags"><span class="ds-tag">Symbol: {sym}</span><span class="ds-tag">NSE index</span></div>'
            f'<div class="ds-quote"><span class="ds-big">{num(ltp)}</span>{chg(pct)}<small>{"+" if ch >= 0 else "-"}{num(abs(ch))} points · {asof}</small></div></div></header>')

    keys = kv([('Open', num(d['open'])), ('Previous close', num(d['prev_close'])), ("Today's high", num(d['high'])), ("Today's low", num(d['low'])),
               ('52-week high', num(d['w52_high'])), ('52-week low', num(d['w52_low']))])
    rngs = ('<div class="ds-rows" style="margin-top:24px">'
            f'<div><div class="t"><span>Day range</span><b>{num(d["low"])} – {num(d["high"])}</b></div>{rng(d["low"], d["high"], ltp, num(d["low"]), num(d["high"]), "Day range")}</div>'
            f'<div><div class="t"><span>52-week range</span><b>{num(d["w52_low"])} – {num(d["w52_high"])}</b></div>{rng(d["w52_low"], d["w52_high"], ltp, num(d["w52_low"]), num(d["w52_high"]), "52-week range")}</div></div>')
    main = section('Price summary', f'<div class="ds-card">{keys}{rngs}</div><p class="ds-note">As of {asof}. NSE data, delayed. Source: Indiabulls Securities index page, {SNAP}. Volume and traded value are not published for this index.</p>', id='summary')
    main += mobile_lead('index-detail')

    near = (f'<div class="ds-card"><ul class="ds-lines"><li><span>Distance from 52-week high</span><b>{off_hi:+.2f}%</b></li><li><span>Distance from 52-week low</span><b>{off_lo:+.2f}%</b></li>'
            f'<li><span>Day change</span><b>{"+" if ch >= 0 else "-"}{num(abs(ch))} points ({pct:+.2f}%)</b></li><li><span>Day high minus day low</span><b>{num(d["high"] - d["low"])} points</b></li></ul></div>'
            '<p class="ds-note">Worked out from the prices above.</p>')
    main += section(f'Where {E(name)} stands', near, id='position')

    main += section(f'Invest in {E(name)}', feat_grid([
        ('layers', 'Index funds and ETFs', f'Own the whole index in a single, low-cost investment.', '/etf', 'Explore ETFs'),
        ('repeat', 'Index SIP', 'Start a monthly SIP in an index fund from ₹100.', '/mutual-fund', 'Explore mutual funds'),
        ('chart', 'Futures and options', 'Trade or hedge your view at ₹11 flat per executed order*.', '/derivative-trading', 'Explore F&O')], 3), id='invest')

    others = [x for x in INDICES if x[1] != d['slug']][:6]
    oc = '<div class="ds-scroll">' + ''.join(f'<a class="ds-idx" href="{L("/indices/" + s)}"><span>{n}</span><b>{inr(last, 2)}</b>{chg(p)}</a>' for n, s, code, last, dd, p, o, h, l, pc, cat in others) + '</div>'
    main += section('Other indices', oc + f'<p class="ds-note">Snapshot, {SNAP}. <a class="ds-a" href="{L("/indices")}">See all indices</a></p>')
    main += band(f'Trade the {name} your way', 'Open a free Demat account and invest in index funds, ETFs, futures or options.', ('Open free account', ONBOARD), ('Download app', APP))
    main += section('Frequently asked questions', faq(faqs))
    main += section('Learn more', f'<p class="ds-links"><a href="{SITE}/blog/sensex-vs-nifty-50">Sensex vs Nifty 50 explained</a><a href="{SITE}/blog">What is an index fund?</a><a href="{SITE}/blog">How is an index calculated?</a></p>'
                    '<p class="ds-fine" style="margin-top:12px">Investments in the securities market are subject to market risks. Index levels are for information and are not investment advice.</p>')
    body = head + detail(main, 'index-detail')
    ld = [faq_ld(faqs), {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE + '/'}, {'@type': 'ListItem', 'position': 2, 'name': 'Indices', 'item': SITE + '/indices'},
        {'@type': 'ListItem', 'position': 3, 'name': name, 'item': f'{SITE}/indices/{d["slug"]}'}]}]
    return page('index-' + d['slug'], f'{name} Today: Live Level, Day Range & 52-Week High/Low | Indiabulls Securities',
                f'{name} ({sym}) at {num(ltp)}, {pct:+.2f}% today. See open, high, low, previous close and 52-week range, and invest through index funds, ETFs or F&O.',
                body, '/stock/market-movers', ld, robots='noindex, follow, max-image-preview:large')
