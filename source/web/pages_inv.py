"""Investors (27 pages + hub), download forms, benchmark rates and partner.
Data: pages_inv_data.json (fetched from the live /api/investors and /api/downloads, with PDF sizes), text: pages_inv_content.py.
Layouts: document list (search, filter, sort, show more), data table (complaint data), info page (points, tables, steps), doc card."""
import json, os, re
import shell
from shell import *
import pages_inv_content as C

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = json.load(open(os.path.join(HERE, 'pages_inv_data.json'), encoding='utf-8'))
CATS = {c['slug']: c for c in DATA['cats']}
FORMS = DATA['forms']
META = C.META
MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
RISK = 'Investments in securities market are subject to market risks, read all the related documents carefully before investing.'

def _svg(p): return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>'
PDF = _svg('<path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5"/><path d="M9 14h6M9 17.5h4"/>')
COPY = _svg('<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V6a2 2 0 0 1 2-2h9"/>')
DLI = _svg('<path d="M12 4v11m0 0-4-4m4 4 4-4"/><path d="M5 20h14"/>')
OK = _svg('<path d="m5 12.5 4.5 4.5L19 7"/>')

def fdate(iso):
    y, m, d = iso[:10].split('-'); return f'{d} {MON[int(m) - 1]} {y}'
def fsize(b):
    return f'{round(b / 1024):,} KB' if b < 1024 * 1024 else f'{b / 1048576:.1f} MB'
def inum(n):
    s = str(int(n)); neg = s.startswith('-'); s = s.lstrip('-')
    if len(s) > 3:
        h, t = s[:-3], s[-3:]
        parts = []
        while len(h) > 2: parts.insert(0, h[-2:]); h = h[:-2]
        if h: parts.insert(0, h)
        s = ','.join(parts) + ',' + t
    return ('-' if neg else '') + s
def lc(s): return re.sub(r'\s+', ' ', s.lower()).strip()

# ------------------------------------------------------------------ shared pieces
def tag_(t): return f'<span class="ds-tag">{E(t)}</span>'

def crumbs(items):
    return '<ol class="ds-crumb" aria-label="Breadcrumb">' + ''.join(
        (f'<li><a href="{E(L(h))}">{E(t)}</a></li>' if h else f'<li aria-current="page">{E(t)}</li>') for t, h in items) + '</ol>'

def head(h1, sub, cr, tags=(), extra=''):
    tg = f'<div class="ds-tags">{"".join(tag_(t) for t in tags)}</div>' if tags else ''
    return (f'<header class="ds-hero ds-inv-hero">{crumbs(cr)}<div style="margin-top:16px"><h1 class="ds-h1">{E(h1)}</h1>'
            f'<p class="ds-p">{E(sub)}</p>{tg}{extra}</div></header>')

def bc_ld(items):
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate(items)]}

def subnav(active):
    out = '<nav class="ds-inv-side" aria-label="Investor pages">'
    opts = ''
    for g in C.GROUPS:
        out += f'<p class="ds-dh">{E(g)}</p><ul>'
        opts += f'<optgroup label="{E(g)}">'
        for s, m in META.items():
            if m['group'] != g: continue
            cur = ' aria-current="page"' if s == active else ''
            out += f'<li><a href="{E(L("/investors/" + s))}"{cur}>{E(m["nav"])}</a></li>'
            opts += f'<option value="{E(L("/investors/" + s))}"{" selected" if s == active else ""}>{E(m["nav"])}</option>'
        out += '</ul>'; opts += '</optgroup>'
    out += '</nav>'
    jump = (f'<div class="ds-inv-jump"><label for="inv-jump">Investor pages ({len(META)})</label>'
            f'<select class="ds-sel" id="inv-jump" data-inv-jump>{opts}</select></div>')
    return out, jump

def related(active):
    g = META[active]['group']
    ls = [(m['nav'], '/investors/' + s) for s, m in META.items() if m['group'] == g and s != active]
    if not ls: ls = [(m['nav'], '/investors/' + s) for s, m in list(META.items())[:5]]
    return '<p class="ds-links"><span>Also see:</span>' + ''.join(f'<a href="{E(L(p))}">{E(t)}</a>' for t, p in ls) + '</p>'

def cta_band():
    return band('Open a free Demat account', '₹11 flat per executed order across segments*, ₹0 account opening. Start online in minutes.', secondary=('See pricing', '/pricing'))

def pts(items):
    return '<div class="ds-card ds-flush"><ol class="ds-inv-pts">' + ''.join(f'<li><b>{E(a)}</b><p>{E(b)}</p></li>' for a, b in items) + '</ol></div>'

def stepper(items):
    if len(items) <= 4: return steps([(E(a), E(b)) for a, b in items])
    return pts(items)

def bullets(items, cls='ds-checks'): return f'<ul class="{cls}">' + ''.join(f'<li>{E(i)}</li>' for i in items) + '</ul>'

def card(inner, cls=''): return f'<div class="ds-card {cls}">{inner}</div>'

def defs(items):
    return '<div class="ds-card ds-flush"><dl class="ds-inv-dl">' + ''.join(f'<div><dt>{E(a)}</dt><dd>{E(b)}</dd></div>' for a, b in items) + '</dl></div>'

def kv(items, cls=''):
    return f'<div class="ds-kv {cls}">' + ''.join(f'<div class="ds-val"><span>{E(a)}</span><b>{E(b)}</b></div>' for a, b in items) + '</div>'

def ttable(cap, heads, rows, cls=''):
    return table(cap, [(h, True) for h in heads], [[E(c) for c in r] for r in rows], cls=cls)

def faq_sec(items, title='Frequently asked questions'):
    return section(title, faq([(E(q), E(a)) for q, a in items]))

def pdf_link(f, title, label=None):
    t = label or 'PDF'
    al = f'Download {title}' + (f' ({label})' if label else '') + f', PDF, {fsize(f["s"])}'
    return f'<a class="ds-inv-pdf" href="{E(f["u"])}" target="_blank" rel="noopener" aria-label="{E(al)}">{PDF}<span>{E(t)}</span></a>'

def copy_btn(url, what, icon_only=True):
    if icon_only:
        return f'<button type="button" class="ds-icon-btn ds-inv-cpi" data-copy="{E(url)}" aria-label="Copy link to {E(what)}">{COPY}</button>'
    return f'<button type="button" class="ds-btn ds-btn-s" data-copy="{E(url)}">{COPY}<span class="ds-inv-cl">Copy link</span></button>'

def doc_card(d, show_date=True):
    """One official document: icon, title, meta and actions (one card per file)."""
    out = ''
    for f in d['f']:
        meta = ' · '.join(x for x in ([f'Published {fdate(d["d"])}'] if show_date else []) + ['PDF', fsize(f['s'])])
        t = d['t'] if len(d['f']) == 1 else f'{d["t"]}: {f["n"]}'
        out += (f'<div class="ds-card ds-inv-doc"><span class="ds-ico">{PDF}</span><div><b>{E(t)}</b><small>{E(meta)}</small></div>'
                f'<div class="ds-inv-act"><a class="ds-btn ds-btn-p" href="{E(f["u"])}" target="_blank" rel="noopener" aria-label="Download {E(t)}, PDF, {fsize(f["s"])}">{DLI}Download PDF</a>{copy_btn(f["u"], t, False)}</div></div>')
    return f'<div class="ds-inv-docs">{out}</div>'

def official(slug, show_date=True, title='Official document'):
    docs = CATS[slug]['docs']
    n = len(docs)
    return section(title if n == 1 else f'{title}s ({n})', ''.join(doc_card(d, show_date) for d in docs),
                   lede='The PDF is the official document. If this page and the PDF differ, the PDF prevails.' if n == 1 else None)

# ------------------------------------------------------------------ document list (search, filter, sort, show more)
def inv_chips(group, key, items, label, on=0):
    b = f'<div class="ds-chips ds-filter" role="group" aria-label="{E(label)}" data-chips="{group}" data-fkey="{key}">'
    for i, (v, t) in enumerate(items):
        b += f'<button type="button" data-v="{E(v)}" aria-pressed="{"true" if i == on else "false"}"{" class=on" if i == on else ""}>{E(t)}</button>'
    return b + '</div>'

def fy_of(d):
    m = re.search(r'(\d{4})\s*-\s*(\d{2,4})', d['t'])
    return f'{m.group(1)}-{m.group(2)[-2:]}' if m else d['d'][:4]

def doc_list(slug, filt=None, page=20, unit='documents', lang=False, tools=True, label='documents'):
    docs = sorted(CATS[slug]['docs'], key=lambda d: d['d'], reverse=True)
    n = len(docs); key = {'year': lambda d: d['d'][:4], 'fy': fy_of}.get(filt)
    tid = slug.split('-')[0][:6] + str(n)
    vals = sorted({key(d) for d in docs}, reverse=True) if key else []
    langs = sorted({d.get('l', 'english') for d in docs}) if lang else []
    rows = ''
    for d in docs:
        size = sum(f['s'] for f in d['f']); lg = d.get('l', 'english')
        q = lc(' '.join([d['t'], fdate(d['d']), d['d'][:4], lg if lang else '', ' '.join(f['n'] for f in d['f'])]))
        a = f' data-y="{E(key(d))}"' if key else ''
        a += f' data-l="{E(lg)}"' if lang else ''
        title = f'{E(d["t"])}' + (f'<small class="ds-inv-lang">{E(lg.capitalize())}</small>' if lang else '')
        if len(d['f']) == 1: dl = pdf_link(d['f'][0], d['t'])
        else: dl = '<div class="ds-inv-files">' + ''.join(pdf_link(f, d['t'], f['n']) for f in d['f']) + '</div>'
        rows += (f'<tr data-row data-q="{E(q)}"{a} data-sd="{d["d"].replace("-", "")}" data-ss="{size}" data-st="{E(lc(d["t"]))}">'
                 f'<th scope="row">{title}</th><td>{fdate(d["d"])}</td><td class="hm">{fsize(size)}</td><td class="ds-inv-dl">{dl}</td></tr>')
    th = lambda k, lab, cls='': f'<th scope="col"{cls} aria-sort="{"descending" if k == "d" else "none"}"><button type="button" data-sort="{k}">{lab}</button></th>'
    tbl = (f'<div class="ds-tw ds-inv-tbl"><table><caption class="ds-sr">{E(META[slug]["nav"])} documents. Sort by the column headings.</caption><thead><tr>'
           f'{th("t", "Document")}{th("d", "Date")}{th("s", "Size", " class=hm")}<th scope="col">Download</th></tr></thead><tbody>{rows}</tbody></table></div>')
    tools_html = ''
    if tools:
        tools_html = (f'<div class="ds-toolbar ds-inv-tools"><div class="ds-search">{ico("search")}<input type="search" data-q placeholder="Search {label}" aria-label="Search {label}" autocomplete="off"></div>')
        if key and len(vals) > 1:
            tools_html += inv_chips(f'{tid}-y', 'y', [('all', 'All')] + [(v, v) for v in vals], 'Filter by year' if filt == 'year' else 'Filter by financial year')
        if lang:
            tools_html += ('<div class="ds-inv-sorter"><label class="ds-inv-lbl" for="inv-lang">Language</label><select class="ds-sel" id="inv-lang" data-fsel data-fkey="l"><option value="all">All languages</option>'
                           + ''.join(f'<option value="{E(l)}">{E(l.capitalize())}</option>' for l in langs) + '</select></div>')
        tools_html += '</div>'
    foot = (f'<div class="ds-inv-foot"><p class="ds-note" data-count role="status" aria-live="polite">Showing {min(page, n)} of {n} {unit}</p>'
            f'<div class="ds-inv-more" data-morebox><button type="button" class="ds-btn ds-btn-s" data-more>Show {min(page, n)} more</button><button type="button" class="ds-link" data-all>Show all {n}</button></div></div>')
    empty = (f'<div class="ds-card ds-empty ds-inv-empty" data-empty hidden>No {label} match your search or filters.<br><button type="button" class="ds-link" data-clear>Clear filters</button></div>')
    return f'<div data-inv-list data-page="{page}" data-unit="{unit}" data-sort="d" data-dir="desc">{tools_html}{tbl}{empty}{foot}</div>'

def plain_list(slug):
    """Short list (no tools): the same table without search or filters."""
    return doc_list(slug, tools=False, page=99)

# ------------------------------------------------------------------ builders: each returns (main html, faq items or None, hero tags)
def tags_for(slug, extra=()):
    docs = CATS[slug]['docs']; n = len(docs); latest = max(d['d'] for d in docs)
    return [f'{n} document' + ('s' if n != 1 else ''), f'Latest {fdate(latest)}', 'PDF'] + list(extra)

def b_list(slug, filt, lang=False, page=20, intro=None, label='documents'):
    n = len(CATS[slug]['docs'])
    body = section(f'{META[slug]["nav"]} ({n})', doc_list(slug, filt, page, lang=lang, label=label, tools=n > 6), id='documents', lede=intro)
    return body, None, tags_for(slug)

def b_complaints(slug):
    X = C.COMPLAINTS[slug]; m = META[slug]; tot = X['total']
    # transcription checks against the PDF (printed at build time if anything is off)
    for r in X['monthly']:
        if r[1] + r[2] - r[3] != r[4]: print('inv: monthly mismatch', slug, r)
    for r in X['annual']:
        if r[1] + r[2] - r[3] != r[4]: print('inv: annual mismatch', slug, r)
    if sum(r[2] for r in X['annual']) != X['annual_total'][0] or sum(r[3] for r in X['annual']) != X['annual_total'][1]: print('inv: annual total mismatch', slug)
    if sum(r[2] for r in X['rows']) != tot[2] or sum(r[4] for r in X['rows']) != tot[4]: print('inv: month total mismatch', slug)
    tiles = ''.join(f'<div class="ds-tile"><span>{E(a)}</span><b class="ds-big">{b}</b></div>' for a, b in [
        (f'Received in {X["month"].split()[0]}', inum(tot[2])), ('Resolved', inum(tot[4])), ('Pending at month end', inum(tot[5])), ('Pending over 3 months', inum(tot[6]))])
    cap = f'Complaints in {X["month"]}, by source'
    def cell(v, i=None): return f'<span class="nil">–</span>' if v is None else inum(v)
    body_rows = ''.join('<tr><th scope="row">' + E(r[0]) + '</th>' + ''.join(f'<td>{cell(v)}</td>' for v in r[1:]) + '</tr>' for r in X['rows'])
    t1 = (f'<div class="ds-tw ds-inv-ct ds-sticky1"><table><caption class="ds-sr">{E(cap)}</caption><thead><tr>' + ''.join(f'<th scope="col">{E(c)}</th>' for c in X['cols']) + '</tr></thead>'
          f'<tbody>{body_rows}</tbody><tfoot><tr><th scope="row">{E(tot[0])}</th>' + ''.join(f'<td>{cell(v)}</td>' for v in tot[1:]) + '</tr></tfoot></table></div>')
    def trend(cap_, first, rows, totrow=None, curlast=False):
        h = [first, 'Carried forward from previous ' + ('month' if first == 'Month' else 'year'), 'Received' + ('' if first == 'Month' else ' during the year'), 'Resolved' + ('' if first == 'Month' else ' during the year'), 'Pending' + ('' if first == 'Month' else ' at the end of the year')]
        b = ''.join(f'<tr{" class=cur" if curlast and i == len(rows) - 1 else ""}><th scope="row">{E(r[0])}</th>' + ''.join(f'<td>{inum(v)}</td>' for v in r[1:]) + '</tr>' for i, r in enumerate(rows))
        tf = f'<tfoot><tr><th scope="row">Grand total</th><td></td><td>{inum(totrow[0])}</td><td>{inum(totrow[1])}</td><td></td></tr></tfoot>' if totrow else ''
        return (f'<div class="ds-tw ds-inv-ct ds-sticky1"><table style="min-width:520px"><caption class="ds-sr">{E(cap_)}</caption><thead><tr>' + ''.join(f'<th scope="col">{E(c)}</th>' for c in h) + f'</tr></thead><tbody>{b}</tbody>{tf}</table></div>')
    foot = ('<ul class="ds-inv-notes">' + ''.join(f'<li>{E(x)}</li>' for x in X['foot']) + '</ul>') if X['foot'] else ''
    body = section(f'Complaints in {X["month"]}', f'<div class="ds-tiles ds-tiles-4">{tiles}</div><div style="margin-top:16px">{t1}</div>{foot}',
                   sub=f'From the investor complaint data PDF for the {X["entity"]}, for the month of {X["month"]}.', id='month')
    body += section('Month by month', trend('Trend of monthly disposal of complaints', 'Month', X['monthly'], curlast=True) + '<p class="ds-note">Latest month highlighted. Pending is the figure at the end of each month.</p>', sub='Trend of monthly disposal of complaints, April 2026 to November 2026.', id='monthly')
    body += section('Year by year', trend('Trend of annual disposal of complaints', 'Financial year', X['annual'], X['annual_total']), sub='Trend of annual disposal of complaints, FY 2017-18 to FY 2025-26.', id='annual')
    body += section('Download the data', ''.join(doc_card(d, False) for d in CATS[slug]['docs']))
    body += section('Where to complain', f'<div class="ds-inv-contacts">'
                    f'<a class="ds-card" href="mailto:grievances_isl@indiabulls.com"><span>Email</span><b>grievances_isl@indiabulls.com</b></a>'
                    f'<a class="ds-card" href="tel:02261446300"><span>Helpline</span><b>022-61446300</b></a>'
                    f'<a class="ds-card" href="https://scores.sebi.gov.in/" target="_blank" rel="noopener"><span>SEBI SCORES</span><b>scores.sebi.gov.in</b></a></div>'
                    f'<p class="ds-note">Read <a class="ds-a" href="{E(L("/investors/procedure-for-filing-a-complaint-and-finding-out-status"))}">how to file a complaint and find its status</a> and the <a class="ds-a" href="{E(L("/investors/investor-charter-stock-broker"))}">investor charter</a> for the escalation steps.</p>')
    faqs = [('What does this data show?', f'The complaints received and resolved by Indiabulls Securities as a {X["entity"]}: for {X["month"]}, month by month from April 2026, and year by year from FY 2017-18.'),
            ('Where does the data come from?', 'From the investor complaint data PDF published on the Indiabulls Securities website. The PDF is the official document.'),
            ('How do I raise a complaint?', 'Write to grievances_isl@indiabulls.com or helpdesk@indiabulls.com, call 022-61446300, or file on SEBI SCORES.')]
    return body, faqs, [f'Data for {X["month"]}', 'Source: PDF', f'{tot[2]} received, {tot[4]} resolved']

def b_advisory(slug):
    X = C.CONTENT[slug]
    body = section(X['sections'][0][0], pts(X['sections'][0][2]))
    body += section('Check the exchange norms', '<p class="ds-links"><span>Read more:</span>' + ''.join(f'<a href="{E(u)}" target="_blank" rel="noopener">{E(t)}</a>' for t, u in X['links']) + '</p>')
    body += official(slug)
    return body, X['faq'], tags_for(slug)

def b_margin(slug):
    X = C.CONTENT[slug]
    body = section(X['sections'][0][0], pts(X['sections'][0][2])) + official(slug)
    return body, X['faq'], tags_for(slug)

def b_risk(slug):
    X = C.CONTENT[slug]
    tiles = ''.join(f'<div class="ds-tile"><span>{E(b)}</span><b class="ds-big">{E(a)}</b></div>' for a, b in X['stats'])
    body = section('Risk disclosure on derivatives', f'<div class="ds-tiles ds-tiles-4">{tiles}</div>', sub='Equity futures and options, FY 2021-22.')
    body += section(X['sections'][0][0], card(bullets(X['sections'][0][2]))) + section('Source', f'<p class="ds-p">{E(X["sections"][1][2][0])}</p>')
    body += official(slug)
    return body, X['faq'], tags_for(slug)

def b_refund(slug):
    X = C.CONTENT[slug]
    body = section('Refund policy', f'<p class="ds-p">{E(X["intro"][0])}</p>' + pts(X['sections'][0][2]).replace('<div class="ds-card ds-flush">', '<div class="ds-card ds-flush" style="margin-top:16px">', 1))
    body += section(X['sections'][1][0], stepper(X['sections'][1][2]))
    body += official(slug)
    return body, X['faq'], tags_for(slug)

def b_segreg(slug):
    X = C.CONTENT[slug]
    body = section('The SEBI framework', f'<p class="ds-p">{E(X["intro"][0])}</p>')
    cols = ''.join(f'<div class="ds-card"><h3>{E(ex)} circulars ({len(ls)})</h3>{bullets(ls, "ds-list")}</div>' for ex, ls in X['circ'])
    body += section('Exchange circulars', f'<div class="ds-inv-cols" style="grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr))">{cols}</div>')
    body += section('Related', '<p class="ds-links"><span>See also:</span>' + ''.join(f'<a href="{E(u)}" target="_blank" rel="noopener">{E(t)}</a>' for t, u in X['links']) + '</p>')
    body += official(slug)
    return body, None, tags_for(slug)

def b_upi(slug):
    X = C.CONTENT[slug]
    body = section('Our registered UPI ID', f'<p class="ds-p">{E(X["intro"][0])}</p><div class="ds-card ds-inv-code" style="margin-top:16px"><code>{E(X["upi"])}</code>{copy_btn(X["upi"], "the UPI ID", False)}</div>'
                   f'<p class="ds-note">{E(X["action"])}</p>')
    body += section('Circular reference', f'<p class="ds-p">{E(X["circ"])}</p>')
    body += official(slug)
    return body, X['faq'], tags_for(slug)

def b_bank(slug):
    X = C.CONTENT[slug]
    rows = ''
    for no, bank, ifsc, rem in X['bank']:
        rows += (f'<tr><th scope="row">{E(bank)}</th><td><span class="ds-inv-code" style="flex-wrap:nowrap;justify-content:flex-end;gap:8px"><span>{E(no)}</span>{copy_btn(no, "account number " + no)}</span></td>'
                 f'<td class="l">Indiabulls Securities Ltd - USCNBA</td><td>{E(ifsc)}</td><td class="l">{E(rem) or "–"}</td></tr>')
    tbl = ('<div class="ds-tw ds-sticky1 ds-inv-rates"><table><caption class="ds-sr">Upstreaming client nodal bank accounts</caption><thead><tr><th scope="col">Bank</th><th scope="col">Account number</th><th scope="col" class="l">Account name</th><th scope="col">IFSC code</th><th scope="col" class="l">Remarks</th></tr></thead>'
           f'<tbody>{rows}</tbody></table></div>')
    body = section('Why only these accounts', ''.join(f'<p class="ds-p">{E(p)}</p>' for p in X['intro']))
    body += section(f'USCNBA accounts ({len(X["bank"])})', tbl + '<p class="ds-note">Use only these accounts to pay money into your trading account. Check any account before you pay on the exchange website under "Know/Locate your stock broker".</p>')
    body += official(slug)
    return body, X['faq'], tags_for(slug)

def b_dos(slug):
    X = C.CONTENT[slug]
    body = section("Do's and don'ts", f'<div class="ds-inv-cols"><div class="ds-card"><h3>Do ({len(X["dos"])})</h3>{bullets(X["dos"])}</div><div class="ds-card"><h3>Don\'t ({len(X["donts"])})</h3>{bullets(X["donts"], "ds-inv-no")}</div></div>')
    body += section('Looking to become an authorised person?', f'<p class="ds-p">Read how the programme works, who can apply and the documents you need.</p><p style="margin:12px 0 0"><a class="ds-link ds-arrow" href="{E(L("/partner"))}">Partner with us</a></p>')
    body += official(slug)
    return body, X['faq'], tags_for(slug)

def b_complaint_proc(slug):
    X = C.CONTENT[slug]
    body = section('Where to complain', '<div class="ds-inv-contacts">' + ''.join(f'<a class="ds-card" href="{E(h)}"><span>{E(a)}</span><b>{E(b)}</b></a>' for a, b, h in X['contacts']) + '</div>',
                   sub='Indiabulls Securities Limited has dedicated email IDs and a helpline to address client complaints in a timely way.')
    body += section(X['sections'][0][0], stepper(X['sections'][0][2]))
    body += section(X['sections'][1][0], f'<p class="ds-p">{E(X["sections"][1][2][0])}</p>')
    body += section('Not satisfied with the reply?', f'<p class="ds-p">The investor charter explains how to escalate to the stock exchange, SEBI SCORES and the SMARTODR online dispute resolution platform.</p><p style="margin:12px 0 0"><a class="ds-link ds-arrow" href="{E(L("/investors/investor-charter-stock-broker"))}">Read the investor charter</a></p>')
    body += official(slug)
    return body, X['faq'], tags_for(slug)

def b_open(slug):
    X = C.CONTENT[slug]
    body = section('Open an account online', f'<p class="ds-p">{E(X["intro"][0])}</p><p style="margin:12px 0 0"><a class="ds-btn ds-btn-p" href="{ONBOARD}" data-cta="body">Open account</a></p>')
    body += section(X['sections'][0][0], stepper(X['sections'][0][2]))
    body += official(slug)
    return body, X['faq'], tags_for(slug)

def b_charter_sb(slug):
    X = C.CONTENT[slug]
    body = section('Vision and mission', f'<div class="ds-inv-cols"><div class="ds-card"><h3>Vision</h3><p class="ds-p">{E(X["vision"])}</p></div><div class="ds-card"><h3>Mission</h3>{bullets(X["mission"])}</div></div>')
    body += section('Services you can expect', card(bullets(X['services'], 'ds-checks ds-inv-more-list c2')))
    body += section(f'Your rights ({len(X["rights"])})', card(bullets(X['rights'], 'ds-checks ds-inv-more-list c2')))
    body += section('Timelines for stock broker activities', ttable('Timelines for stock broker activities', ['Activity', 'Expected timeline'], X['timelines']))
    body += section("Dos and don'ts for investors", f'<div class="ds-inv-cols"><div class="ds-card"><h3>Do ({len(X["dos"])})</h3>{bullets(X["dos"])}</div><div class="ds-card"><h3>Don\'t ({len(X["donts"])})</h3>{bullets(X["donts"], "ds-inv-no")}</div></div>')
    body += section('Grievance redressal', defs(X['escalation']) + f'<h3 class="ds-inv-sechead">Online dispute resolution steps</h3>' + pts(X['odr']))
    body += section('If a stock broker defaults', card(bullets(X['default'])), sub='Steps the stock exchange takes for investors.')
    body += official(slug)
    return body, X['faq'], tags_for(slug)

def b_charter_dp(slug):
    X = C.CONTENT[slug]
    body = section('Vision and mission', f'<div class="ds-inv-cols"><div class="ds-card"><h3>Vision</h3><p class="ds-p">{E(X["vision"])}</p></div><div class="ds-card"><h3>Mission</h3>{bullets(X["mission"])}</div></div>')
    body += section('What a depository does', f'<p class="ds-p">{E(X["about"])}</p>')
    body += section('Processing timelines for basic services', ttable('Processing timelines for basic services', ['Activity', 'Expected timeline'], X['timelines']) + f'<p class="ds-note">{E(X["after"])}</p>')
    body += section('Other services', card(bullets(X['services'], 'ds-list')))
    body += section('Grievance redressal', defs(X['escalation']))
    body += section('If a participant ends its participation', f'<p class="ds-p">{E(X["special"])}</p>')
    body += official(slug)
    return body, X['faq'], tags_for(slug)

def b_gtt(slug):
    X = C.CONTENT[slug]
    body = section('At a glance', card(kv(X['facts'], 'ds-kv-5')) , lede=X['intro'][0])
    body += section('How it works', f'<p class="ds-p">{E(X["overview"])}</p>')
    body += section('Key terms', defs(X['defs']))
    body += section('Execution policy and risks', pts(X['risks']))
    body += section('Disclaimer', f'<p class="ds-p">{E(X["disclaimer"])}</p>')
    body += official(slug)
    return body, X['faq'], tags_for(slug)

def b_sip(slug):
    X = C.CONTENT[slug]
    body = section('At a glance', card(kv(X['facts'], 'ds-kv-5')), lede=X['intro'][0])
    body += section('How it works', f'<p class="ds-p">{E(X["overview"])}</p>')
    body += section('When your order is placed', defs(X['timing']))
    body += section('Important points', pts([(f'Point {i + 1}', t) for i, t in enumerate(X['points'])]).replace('<b>Point ', '<b class="ds-sr">Point ') if False else
                    '<div class="ds-card ds-flush"><ol class="ds-inv-pts">' + ''.join(f'<li><p style="margin:0">{E(t)}</p></li>' for t in X['points']) + '</ol></div>')
    body += section('Key terms', defs(X['defs']))
    body += section('Disclaimer', f'<p class="ds-p">{E(X["disclaimer"])}</p>')
    body += official(slug)
    return body, X['faq'], tags_for(slug)

def b_faqs(slug):
    X = C.CONTENT[slug]
    body = official(slug)
    topics = faq([(E(t), [E(q) for q in qs]) for t, qs in X['topics']])
    body += section(f'Topics covered ({sum(len(q) for _, q in X["topics"])} questions)', topics, lede='The answers are in the PDF. Open a topic to see the questions it answers.')
    return body, X['faq'], tags_for(slug)

def b_buyback(slug):
    X = C.CONTENT[slug]
    body = section('The offer at a glance', f'<p class="ds-p">{E(X["intro"][0])}</p><div class="ds-card" style="margin-top:16px">{kv(X["facts"])}</div><p class="ds-note">{E(X["note"])}</p>')
    body += official(slug, title='Letter of offer')
    body += section('Later notices', f'<p class="ds-p">Closure notices, the certificate of extinguishment and related filings are on the announcements page.</p><p style="margin:12px 0 0"><a class="ds-link ds-arrow" href="{E(L("/investors/announcements"))}">View announcements</a></p>')
    return body, X['faq'], tags_for(slug)

def b_member(slug):
    X = C.CONTENT[slug]
    ent = ''.join(f'<div class="ds-card"><h3>{E(t)}</h3><div class="ds-kv" style="grid-template-columns:minmax(0,1fr)">' + ''.join(f'<div class="ds-val"><span>{E(a)}</span><b>{E(b)}</b></div>' for a, b in kv_) + '</div></div>' for t, kv_ in X['entities'])
    body = section('Trading member and depository participant', f'<div class="ds-inv-cols">{ent}</div>')
    body += section('Offices and contact', defs(X['offices']))
    rows = ''.join(f'<tr><th scope="row">{E(n)}</th><td class="l">{E(d)}</td><td><a class="ds-a" href="tel:{re.sub(r"[^0-9]", "", ph)}">{E(ph)}</a></td><td><a class="ds-a" href="tel:+91{mob}">{mob}</a></td>'
                   f'<td class="l"><a class="ds-a" href="mailto:{E(e1)}">{E(e1)}</a><br><a class="ds-a" href="mailto:{E(e2)}">{E(e2)}</a></td></tr>' for n, d, ph, mob, e1, e2 in X['kmp'])
    kt = ('<div class="ds-tw ds-sticky1 ds-inv-rates"><table><caption class="ds-sr">Key managerial personnel and compliance officers</caption><thead><tr><th scope="col">Name</th><th scope="col" class="l">Designation</th><th scope="col">Contact number</th><th scope="col">Mobile number</th><th scope="col" class="l">Email ID</th></tr></thead>'
          f'<tbody>{rows}</tbody></table></div>')
    body += section('Key managerial personnel and compliance officers', kt, sub='Names and contact details of all key managerial personnel, including the compliance officers.')
    body += section(f'Documents ({len(CATS[slug]["docs"])})', plain_list(slug))
    return body, X['faq'], tags_for(slug)

def b_policies(slug):
    X = C.CONTENT[slug]
    body = section(f'Policies ({len(CATS[slug]["docs"])})', ''.join(doc_card(d) for d in sorted(CATS[slug]['docs'], key=lambda d: d['t'])))
    body += section('About these policies', defs(X['about']))
    return body, None, tags_for(slug)

# ------------------------------------------------------------------ page assembly
BUILD = {
 'announcements': lambda s: b_list(s, 'year', intro='Newest first. Search the titles or filter by year. Some older filings are in the name of Indiabulls Ventures Limited.', label='announcements'),
 'notices': lambda s: b_list(s, 'year', label='notices', intro='AGM notices and other notices, with the PDF for each year.'),
 'annual-reports': lambda s: b_list(s, 'fy', label='annual reports', page=12),
 'annual-return': lambda s: b_list(s, 'year', label='documents', page=12),
 'balance-sheet': lambda s: b_list(s, 'year', label='balance sheets', intro='Balance sheets of group companies for FY18 and FY19.'),
 'financials': lambda s: b_list(s, 'year', label='results', intro='Each row has the quarterly result. Some rows also have an earnings update.'),
 'important-guidelines': lambda s: b_list(s, None, lang=True, label='guidelines', intro='Policies, rights and obligations, account forms and guidelines. Pick a language to see its documents.'),
 'member-detail': b_member, 'policies-and-codes': b_policies,
 'investor-complaint-data-stock-broker': b_complaints, 'investor-complaint-data-depository-participant': b_complaints,
 'advisory-for-investors': b_advisory, 'investor-awareness-regarding-revised-guidelines-on-margin-collection': b_margin, 'risk-disclosures': b_risk,
 'refund-and-cancellation': b_refund, 'segregation-and-monitoring-of-collateral-at-client-level': b_segreg, 'valid-upi-handles-for-fundtransfer': b_upi,
 'details-of-client-bank-account': b_bank, 'dos-and-donts-for-authorised-person-ap': b_dos, 'procedure-for-filing-a-complaint-and-finding-out-status': b_complaint_proc,
 'procedure-for-opening-an-account': b_open, 'investor-charter-stock-broker': b_charter_sb, 'investor-charter-for-depository-depository-participants': b_charter_dp,
 'gtt-risk-management-policy-terms-of-use': b_gtt, 'stock-sip-terms-of-use': b_sip, 'frequently-asked-questions-faqs': b_faqs, 'buy-back': b_buyback,
}

def pname(slug): return 'investors-' + slug

def inv_page(slug):
    m = META[slug]; main, faqs, tags = BUILD[slug](slug)
    if faqs: main += faq_sec(faqs)
    main += related_sec(slug)
    main += cta_band()
    main += f'<p class="ds-note">{RISK} Source documents are published by Indiabulls Securities Limited.</p>'
    side, jump = subnav(slug)
    cr = [('Home', '/'), ('Investors', '/investors'), (m['nav'], None)]
    body = head(m['h1'], m['sub'], cr, tags) + f'<div class="ds-inv-lay">{jump}{side}<div class="ds-inv-main">{main}</div></div><div class="ds-inv-toast" id="inv-live" role="status" aria-live="polite"></div>'
    ld = [bc_ld([('Home', SITE), ('Investors', SITE + '/investors'), (m['nav'], SITE + '/investors/' + slug)])]
    if faqs: ld.append(faq_ld(faqs))
    return page(pname(slug), f'{m["h1"]} | Indiabulls Securities', m['desc'], body, 'investors', jsonld=ld, scripts=('assets/inv.js',), path='/investors/' + slug)

def related_sec(slug):
    return f'<section class="ds-section">{related(slug)}</section>'

# ------------------------------------------------------------------ hub
def hub():
    body = head('Investor information', 'Every disclosure, policy, charter and document for investors of Indiabulls Securities Limited, in one place.',
                [('Home', '/'), ('Investors', None)], [f'{len(META)} pages', 'Updated from the live documents'])
    main = ''
    for g in C.GROUPS:
        items = []
        for s, m in META.items():
            if m['group'] != g: continue
            n = len(CATS[s]['docs'])
            items.append((m['icon'], E(m['nav']), E(m['desc']) + f' ({n} document{"s" if n != 1 else ""}).' if s not in C.COMPLAINTS else E(m['desc']), '/investors/' + s, 'Open'))
        main += section(g, feat_grid(items, 3))
    side, jump = subnav('')
    main += cta_band()
    body += f'<div class="ds-inv-lay">{jump}{side}<div class="ds-inv-main">{main}</div></div>'
    ld = [bc_ld([('Home', SITE), ('Investors', SITE + '/investors')])]
    return page('investors', 'Investor information | Indiabulls Securities', 'Investor disclosures, charters, policies, complaint data, notices and documents for Indiabulls Securities Limited.', body, 'investors', jsonld=ld, scripts=('assets/inv.js',), path='/investors')

for s, m in META.items():
    reg('/investors/' + s, pname(s) + '.html', (lambda s=s: inv_page(s)), label=m['nav'], desc=m['desc'], group='Investors', k='investors ' + m['group'].lower() + ' ' + m['h1'].lower())
if '/investors' not in shell.LOCAL:
    reg('/investors', 'investors.html', hub, label='Investor information', desc='All investor disclosures, charters and documents', group='Investors', k='investors disclosures')

# ------------------------------------------------------------------ download forms
ACR = {'CDSL', 'NSDL', 'RRF', 'DRF', 'KYC', 'PAN', 'ECS', 'ECN', 'BSDA', 'SEBI', 'NRI', 'RI', 'FATCA', 'CRS', 'CKYC', 'ISL', 'DIS', 'F&O', 'AP', 'MF', 'SMS', 'UPI'}
def tidy(t):
    t = t.strip()
    letters = [c for c in t if c.isalpha()]
    if letters and sum(c.isupper() for c in letters) / len(letters) > .7:
        ws = []
        for i, w in enumerate(t.split(' ')):
            core = re.sub(r'[^A-Za-z&]', '', w)
            ws.append(w if core in ACR else (w.lower() if i else w.lower().capitalize()))
        t = ' '.join(ws)
        t = t.replace('[rrf]', '[RRF]').replace('[drf]', '[DRF]')
    return t[:1].upper() + t[1:]

def download_forms():
    n = len(FORMS); prods = [('all', 'All forms'), ('Securities', 'Securities'), ('Mutual Funds', 'Mutual funds')]
    counts = {p: sum(1 for f in FORMS if f['p'] == p) for p in ('Securities', 'Mutual Funds')}
    rows = ''
    for i, f in enumerate(FORMS):
        title = tidy(f['t']); sub = f['s'].strip()
        show_sub = sub and lc(sub) != lc(title) and lc(sub) != lc(f['t'])
        det = ''
        if f['det']:
            paras = [p.strip() for p in f['det'].split('\n') if p.strip()]
            det = '<details class="ds-inv-how"><summary>How to submit</summary><div>' + ''.join(f'<p>{E(p)}</p>' for p in paras) + '</div></details>'
        files = ''
        for fl in f['f']:
            lab = fl['n'].strip(); same = lc(lab) == lc(f['t']) or lc(lab) in ('electronic form', 'form')
            ltxt = 'Download PDF' if (len(f['f']) == 1) else lab
            al = f'Download {lab} for {title}, PDF, {fsize(fl["s"])}'
            files += (f'<div class="ds-inv-file"><a class="ds-inv-pdf" href="{E(fl["u"])}" target="_blank" rel="noopener" aria-label="{E(al)}">{PDF}<span>{E(ltxt)}</span><small>{fsize(fl["s"])}</small></a>'
                      f'{copy_btn(fl["u"], lab + " for " + title)}</div>')
        q = lc(' '.join([title, f['t'], sub, f['p'], f['det'][:400], ' '.join(x['n'] for x in f['f'])]))
        rows += (f'<div class="ds-inv-frm" data-row data-q="{E(q)}" data-p="{E(f["p"])}" data-sn="{E(lc(title))}" data-si="{i:04d}">'
                 f'<div class="ds-inv-frm-m"><b>{E(title)}</b>{f"<small>{E(sub)}</small>" if show_sub else ""}{tag_("Mutual funds" if f["p"] == "Mutual Funds" else f["p"])}{det}</div><div class="ds-inv-frm-a">{files}</div></div>')
    tools = (f'<div class="ds-toolbar ds-inv-tools"><div class="ds-search">{ico("search")}<input type="search" data-q placeholder="Search forms" aria-label="Search forms" autocomplete="off"></div>'
             + inv_chips('frm-p', 'p', prods, 'Filter by product')
             + '<div class="ds-inv-sorter"><label class="ds-inv-lbl" for="inv-sort">Sort</label><select class="ds-sel" id="inv-sort" data-sortsel><option value="i:asc">Default order</option><option value="n:asc">A to Z</option><option value="n:desc">Z to A</option></select></div></div>')
    foot = (f'<div class="ds-inv-foot"><p class="ds-note" data-count role="status" aria-live="polite">Showing {min(20, n)} of {n} forms</p>'
            f'<div class="ds-inv-more" data-morebox><button type="button" class="ds-btn ds-btn-s" data-more>Show 20 more</button><button type="button" class="ds-link" data-all>Show all {n}</button></div></div>')
    lst = (f'<div data-inv-list data-page="20" data-unit="forms" data-sort="i" data-dir="asc" data-num-i="1">{tools}<div class="ds-card ds-flush ds-inv-frms">{rows}</div>'
           f'<div class="ds-card ds-empty ds-inv-empty" data-empty hidden>No forms match your search.<br><button type="button" class="ds-link" data-clear>Clear filters</button></div>{foot}</div>')
    body = head('Download forms', 'Customers can now easily download important documents and forms.', [('Home', '/'), ('Download forms', None)],
                [f'{n} forms', f'Securities {counts["Securities"]}', f'Mutual funds {counts["Mutual Funds"]}', 'PDF'])
    body += section(f'Forms ({n})', lst, id='forms', lede='Pick a product, search by name, then download the PDF or copy its link. Some forms have instructions on where to send them.')
    body += section('Where to send physical forms', card(kv([('Securities forms', 'Account Opening Department, Indiabulls Securities Limited, Plot no. 108, 5th Floor, IT Park, Udyog Vihar, Phase I, Gurugram 122016, Haryana'),
                                                              ('Depository forms', 'Depository Division, at the same address'), ('Questions', 'helpdesk@indiabulls.com or 022-61446300')], '')),
                    sub='As given in the instructions on the individual forms. Always check the "How to submit" note on the form you need.')
    faqs = [('How do I download a form?', 'Choose Securities or Mutual funds, find the form and select Download PDF. You can also copy the link to share it.'),
            ('Do I need to sign the form?', 'Most forms must be duly signed and filled in, and sent with the supporting documents listed in the form instructions.'),
            ('Where do I send the signed form?', 'The instructions on each form give the address. Most Securities forms go to the Account Opening Department at Plot no. 108, 5th Floor, IT Park, Udyog Vihar, Phase I, Gurugram 122016, Haryana.'),
            ('Can I close my account with a form?', 'Yes. Search for "closing your account" to find the Account Closure Form and its instructions.')]
    body += faq_sec(faqs)
    body += section('Related', '<p class="ds-links"><span>Also see:</span>' + ''.join(f'<a href="{E(L(p))}">{t}</a>' for t, p in [('Account closure', '/account-closure'), ('Support', '/support'), ('Investor charter', '/investors/investor-charter-stock-broker'), ('Procedure for opening an account', '/investors/procedure-for-opening-an-account')]) + '</p>')
    body += cta_band()
    body += f'<p class="ds-note">{RISK}</p><div class="ds-inv-toast" id="inv-live" role="status" aria-live="polite"></div>'
    ld = [bc_ld([('Home', SITE), ('Download forms', SITE + '/download-forms')]), faq_ld(faqs)]
    return page('download-forms', 'Download forms | Indiabulls Securities', 'Download account, KYC, demat and mutual fund forms from Indiabulls Securities. Search, filter by product and copy the link.', body, 'download-forms', jsonld=ld, scripts=('assets/inv.js',), path='/download-forms')
reg('/download-forms', 'download-forms.html', download_forms, label='Download forms', desc='Account, KYC, demat and mutual fund forms', group='Pages', k='forms kyc closure nomination pdf')

# ------------------------------------------------------------------ benchmark rates
RATES = [('IFLR', '13.90%', 13.90, '2018-08-01', '60 days from the date of first disbursal')]
def benchmark():
    rows = ''
    for nm, txt, num, eff, cool in RATES:
        q = lc(f'{nm} {txt} {fdate(eff)} {cool}')
        rows += (f'<tr data-row data-q="{E(q)}" data-sn="{E(lc(nm))}" data-sv="{num}" data-sd="{eff.replace("-", "")}"><th scope="row">{E(nm)}</th><td><span class="ds-inv-rate">{txt}</span></td><td>{fdate(eff)}</td><td class="l">{E(cool)}</td></tr>')
    th = lambda k, lab, ex='': f'<th scope="col"{ex} aria-sort="none"><button type="button" data-sort="{k}">{lab}</button></th>'
    tbl = (f'<div class="ds-tw ds-inv-tbl ds-inv-rates"><table><caption class="ds-sr">Benchmark rates</caption><thead><tr>{th("n", "Rate")}{th("v", "Value")}{th("d", "Effective from")}<th scope="col" class="l">Cooling period</th></tr></thead><tbody>{rows}</tbody></table></div>')
    tools = (f'<div class="ds-toolbar ds-inv-tools"><div class="ds-search">{ico("search")}<input type="search" data-q placeholder="Search rates" aria-label="Search rates" autocomplete="off"></div></div>')
    lst = (f'<div data-inv-list data-page="50" data-unit="rates" data-num-n="0" data-num-v="1">{tools}{tbl}<div class="ds-card ds-empty ds-inv-empty" data-empty hidden>No rates match your search.<br><button type="button" class="ds-link" data-clear>Clear search</button></div>'
           f'<div class="ds-inv-foot"><p class="ds-note" data-count role="status" aria-live="polite">Showing 1 of 1 rates</p><div class="ds-inv-more" data-morebox hidden><button type="button" class="ds-btn ds-btn-s" data-more>Show more</button></div></div></div>')
    stmt = 'IFLR - With effect from 1st August 2018 onwards, IFLR is 13.90% with cooling period of 60 days from the date of first disbursal.'
    body = head('Benchmark rates', 'The benchmark rates that apply to Indiabulls Securities products, with the date each took effect.', [('Home', '/'), ('Benchmark rates', None)], ['1 rate', 'As on 1 Aug 2018 onwards'])
    cur = (f'<div class="ds-card"><div class="ds-kv"><div class="ds-val"><span>IFLR</span><b class="ds-big">13.90%</b></div><div class="ds-val"><span>Effective from</span><b>01 Aug 2018</b></div><div class="ds-val"><span>Cooling period</span><b>60 days from first disbursal</b></div></div>'
           f'<div class="ds-actions" style="margin-top:16px"><button type="button" class="ds-btn ds-btn-s" data-copy="{E(stmt)}">{COPY}<span class="ds-inv-cl">Copy rate statement</span></button></div></div>')
    body += section('Current rate', cur, sub='As stated on the Indiabulls Securities website. "As on" is the effective date, 1 August 2018 onwards.')
    body += section('All benchmark rates (1)', lst, id='rates', lede=stmt)
    body += section('Good to know', card(bullets(['The effective date is the date the rate took effect. The rate applies from then until the page is revised.', 'No later revision is shown on the live page. This page will list every new rate as soon as it is published.', 'For MTF interest, brokerage and other charges, see the pricing page.'], 'ds-list')))
    faqs = [('What is the current IFLR?', 'IFLR is 13.90%, with effect from 1st August 2018 onwards.'),
            ('What is the cooling period?', 'The cooling period is 60 days from the date of first disbursal.'),
            ('Where can I see brokerage and other charges?', 'On the pricing page, which lists brokerage, statutory charges and the flat 14% interest on the Margin Trading Facility.')]
    body += faq_sec(faqs)
    body += section('Related', '<p class="ds-links"><span>Also see:</span>' + ''.join(f'<a href="{E(L(p))}">{t}</a>' for t, p in [('Pricing', '/pricing'), ('Margin Trading Facility', '/margin-trading-facility'), ('Terms and conditions', '/terms-and-conditions'), ('Investor information', '/investors')]) + '</p>')
    body += cta_band() + f'<p class="ds-note">{RISK}</p><div class="ds-inv-toast" id="inv-live" role="status" aria-live="polite"></div>'
    ld = [bc_ld([('Home', SITE), ('Benchmark rates', SITE + '/benchmark-rates')]), faq_ld(faqs)]
    return page('benchmark-rates', 'Benchmark rates | Indiabulls Securities', 'Benchmark rates of Indiabulls Securities, with effective dates. IFLR is 13.90% with effect from 1 August 2018.', body, 'benchmark-rates', jsonld=ld, scripts=('assets/inv.js',), path='/benchmark-rates')
reg('/benchmark-rates', 'benchmark-rates.html', benchmark, label='Benchmark rates', desc='IFLR and other benchmark rates', group='Pages', k='iflr interest rate lending')

# ------------------------------------------------------------------ partner
def partner():
    pf = '''<div class="ds-card ds-lead" data-lead-card id="enquiry"><div data-form-head><h2>Register as a partner</h2><p class="ds-sub">Share your details and our team will reach out to you.</p></div>
<form class="ds-inv-form" data-inv-form data-done="pe-ok" novalidate>
<div><label for="pe-name">Full name</label><div class="ds-in"><input id="pe-name" name="fullname" type="text" autocomplete="name" placeholder="Your full name" aria-describedby="pe-name-e" required></div><p class="ds-inv-fe" id="pe-name-e" aria-live="polite"></p></div>
<div><label for="pe-mob">Mobile number</label><div class="ds-in"><span class="pre">+91</span><input id="pe-mob" name="mobile" type="tel" inputmode="numeric" autocomplete="tel-national" placeholder="10-digit mobile number" aria-describedby="pe-mob-e" required></div><p class="ds-inv-fe" id="pe-mob-e" aria-live="polite"></p></div>
<div><label for="pe-mail">Email ID</label><div class="ds-in"><input id="pe-mail" name="email" type="email" autocomplete="email" placeholder="name@example.com" aria-describedby="pe-mail-e" required></div><p class="ds-inv-fe" id="pe-mail-e" aria-live="polite"></p></div>
<button class="ds-btn ds-btn-p ds-btn-block" type="submit">Register now</button>
<p class="ds-fine" style="margin:0">By sharing my contact details, I agree that Indiabulls and/or its group entities may contact me regarding the partner programme.</p>
</form>
<div class="ds-inv-ok" id="pe-ok" hidden><span class="ds-ico">''' + OK + '''</span><h2>Thanks, <span data-ok-name></span></h2><p>We have your details. Our partner team will contact you on <b data-ok-mob></b>.</p>
<p class="ds-fine" data-ok-preview>This is a preview form. Your details are not sent anywhere until the enquiry service is connected.</p></div></div>'''
    hero_ = (f'<header class="ds-hero">{crumbs([("Home", "/"), ("Partner", None)])}<div class="ds-hero-g" style="margin-top:16px"><div><h1 class="ds-h1">Become an Authorised Person (AP) with Indiabulls Securities</h1>'
             f'<p class="ds-p">Partner with a recognised brokerage house to onboard and service clients under a SEBI-compliant Authorised Person framework.</p>'
             + checks(['Association with a recognised brokerage brand', 'Digital onboarding and account opening', 'Dedicated partner and operational support', 'Transparent, disclosure-based commercial terms'])
             + f'<div class="ds-actions"><a class="ds-btn ds-btn-p" href="#enquiry" data-focus="#pe-name">Register as a partner</a><a class="ds-btn ds-btn-s" href="#steps">How it works</a></div></div><div>{pf}</div></div></header>')
    body = hero_
    body += trust([('6', 'Product areas for your clients'), ('4', 'Steps to get started'), ('9 lakh+', 'Customers with Indiabulls Securities'), ('₹11', 'Flat per executed order*')], reg=False)
    body += section('A structured partnership opportunity',
                    '<p class="ds-p">Indiabulls Securities Limited offers eligible individuals and entities the opportunity to associate as an Authorised Person (AP), as permitted under SEBI and stock exchange regulations.</p>'
                    '<p class="ds-p">This association allows you to focus on client acquisition and servicing while operating within an established and regulated brokerage ecosystem.</p>')
    body += section('Understanding the Authorised Person model',
                    '<div class="ds-inv-split"><div class="ds-card"><h3>An AP is registered with stock exchanges through a trading member and is permitted to</h3>'
                    + bullets(['Introduce clients to the trading member, that is Indiabulls Securities Limited', 'Assist in account opening and post-onboarding support', 'Act as a business associate under prescribed regulatory guidelines', 'Use secure systems with standard data-protection measures'])
                    + f'</div><div class="ds-card"><h3>What an AP cannot do</h3><div class="ds-inv-notcard"><span class="ds-ico">{ico("shield")}</span><p>Authorised Persons are not permitted to execute trades or provide investment advice unless separately registered.</p></div>'
                    f'<p class="ds-p" style="margin-top:16px">Read the <a class="ds-a" href="{E(L("/investors/dos-and-donts-for-authorised-person-ap"))}">do\'s and don\'ts for authorised persons</a> before you apply.</p></div></div>')
    body += section('Why choose this association', feat_grid([
        ('shield', 'A recognised brokerage brand', 'Associate with a recognised brokerage brand.', None, None),
        ('layers', 'Multiple market segments and products', 'Access to multiple market segments and products.', None, None),
        ('phone', 'Digital onboarding', 'Digital onboarding and account opening processes.', None, None),
        ('headset', 'Dedicated support', 'Dedicated partner and operational support.', None, None),
        ('doc', 'Transparent terms', 'Transparent and disclosure-based commercial terms.', None, None)], 3))
    body += section('Products available for clients', '<ul class="ds-inv-chiplist">' + ''.join(f'<li>{E(x)}</li>' for x in ['Equity (cash segment)', 'Futures and options', 'Currency and commodity derivatives', 'Mutual funds', 'IPO applications', 'Demat and trading accounts']) + '</ul>'
                    '<p class="ds-note">As an Authorised Person, you may assist eligible clients in accessing these. Product availability is subject to regulatory approvals and client eligibility.</p>')
    body += section('Who can apply', '<div class="ds-inv-split"><div class="ds-card"><h3>Applicants must be or have</h3>' + bullets([
        'An individual, partnership firm or LLP, or company', 'The prescribed educational qualifications', 'A financial professional, distributor or entrepreneur', 'Valid NISM certification (where applicable)', 'Eligibility as per SEBI and exchange norms', 'A clean regulatory and financial background'])
        + '</div><div class="ds-card"><h3>Documents checklist</h3>' + bullets(['PAN card', 'Valid address proof (office and residential)', 'Educational qualification certificates (minimum Xth pass)', 'NISM certification', 'Bank account details', 'Office address proof (if applicable)'])
        + '<p class="ds-note">Additional documents may be required as per exchange guidelines.</p></div></div>')
    body += section('Revenue and commercial terms', '<div class="ds-card"><h3>A transparent commercial structure</h3>' + bullets(['Revenue sharing is disclosed upfront', 'Payouts are linked to brokerage generated from client activity', 'No assurance or guarantee of income or business volume'])
                    + '<p class="ds-note">Earnings depend on market conditions, client participation and regulatory factors.</p></div>')
    body += section('Compliance and regulatory framework', '<div class="ds-card">' + bullets(['Authorised persons operate strictly under SEBI and exchange regulations', 'No guaranteed returns, performance claims or income assurance', 'All branding and communication must follow prescribed guidelines', RISK]) + '</div>')
    body += section('How to get started', steps([
        ('Submit the offline request', 'Submit the request as per the exchange in which you intend to get registered.'),
        ('Complete documentation and verification', 'Follow the documentation and verification guidelines prescribed by the exchange.'),
        ('Obtain exchange approval', 'Obtain approval from the respective exchange or exchanges.'),
        ('Start onboarding and servicing clients', 'Begin onboarding and servicing your clients.')]), id='steps', sub='A simple onboarding process')
    faqs = [('Who is an Authorised Person?', 'An Authorised Person is registered with stock exchanges through a trading member. They introduce clients to the trading member, assist in account opening and post-onboarding support, and act as a business associate under prescribed regulatory guidelines.'),
            ('Can an Authorised Person trade or give investment advice?', 'No. Authorised Persons are not permitted to execute trades or provide investment advice unless separately registered.'),
            ('Who can apply?', 'An individual, partnership firm or LLP, or company with the prescribed educational qualifications, valid NISM certification where applicable, eligibility as per SEBI and exchange norms and a clean regulatory and financial background.'),
            ('Which documents do I need?', 'PAN card, valid address proof (office and residential), educational qualification certificates (minimum Xth pass), NISM certification, bank account details and office address proof if applicable. More may be required as per exchange guidelines.'),
            ('How is the partner paid?', 'Revenue sharing is disclosed upfront and payouts are linked to the brokerage generated from client activity. There is no assurance or guarantee of income or business volume.'),
            ('How do I get started?', 'Submit the offline request as per the exchange you want to be registered with, complete documentation and verification, obtain exchange approval, then start onboarding and servicing clients.')]
    body += faq_sec(faqs)
    body += section('Related', '<p class="ds-links"><span>Also see:</span>' + ''.join(f'<a href="{E(L(p))}">{t}</a>' for t, p in [("Do's and don'ts for authorised persons", '/investors/dos-and-donts-for-authorised-person-ap'), ('List of authorised persons', '/investors/member-detail'), ('Investor charter', '/investors/investor-charter-stock-broker'), ('Pricing', '/pricing')]) + '</p>')
    body += ('<section class="ds-section"><div class="ds-band"><div><h2>Ready to partner with Indiabulls Securities?</h2><p>Share your details and our team will reach out to you.</p></div>'
             '<div class="ds-actions" style="margin:0"><a class="ds-btn ds-btn-i" href="#enquiry" data-cta="band" data-focus="#pe-name">Register as a partner</a></div></div></section>')
    body += f'<p class="ds-note">{RISK} Product availability is subject to regulatory approvals and client eligibility.</p>'
    ld = [bc_ld([('Home', SITE), ('Partner', SITE + '/partner')]), faq_ld(faqs)]
    return page('partner', 'Become an Authorised Person (AP) | Indiabulls Securities', 'Partner with Indiabulls Securities as an Authorised Person (AP): who can apply, documents, commercial terms and how to get started. Register your interest.', body, 'partner', jsonld=ld, scripts=('assets/inv.js',), path='/partner', mob=('Become a partner', 'Register'))
reg('/partner', 'partner.html', partner, label='Partner with us (Authorised Person)', desc='Become an Authorised Person with Indiabulls Securities', group='Company', k='authorised person ap partner franchise sub broker')
