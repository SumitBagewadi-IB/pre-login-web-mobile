"""Company, legal, grievance and help pages (17 pages).
About: overview, management team, board of directors, board and committees.
Legal: terms, privacy, disclaimer, cookie policy (with a working preferences panel), IB Rewards terms.
Grievance: grievance redressal, feedback, complaint (whistleblower), SCORES guide, account closure.
Help: FAQ hub, support, human sitemap.
Text, numbers and names come from indiabullssecurities.com (see pages_corp_data.py). Forms validate in the browser only.
JS: js/corp.js. CSS: css/corp.css (classes prefixed ds-corp-)."""
import re, json, html
from shell import *
import shell
from data import SNAP
import pages_corp_data as D

JS = ('assets/corp.js',)
IMG = 'https://image.indiabullssecurities.com/prelogin/assets'
PH = '022-61446300'
PH_TEL = 'tel:02261446300'
MAIL = 'helpdesk@indiabulls.com'
GRV = 'grievances_isl@indiabulls.com'
SEBI_SCORES = 'https://scores.sebi.gov.in'
ODR = 'https://smartodr.in/login'
KB = 'https://support.indiabullssecurities.com/faq/'

# ------------------------------------------------------------------ helpers
def slug_(t): return re.sub(r'[^a-z0-9]+', '-', t.lower()).strip('-')

def mail(a): return f'<a class="ds-a" href="mailto:{a}">{a}</a>'
def tel(n, show=None):
    return f'<a class="ds-a" href="tel:{re.sub(r"[^0-9+]", "", n)}">{show or n}</a>'

def ldbc(crumbs):
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': re.sub(r'<[^>]+>', '', t), 'item': SITE + (p if p else '')}
        for i, (t, p) in enumerate(crumbs)]}

def head(h1, sub, crumbs, extra=''):
    cr = '<ol class="ds-crumb" aria-label="Breadcrumb">' + ''.join(
        (f'<li><a href="{E(L(h))}">{t}</a></li>' if h else f'<li aria-current="page">{t}</li>') for t, h in crumbs) + '</ol>'
    return (f'<header class="ds-hero">{cr}<div class="ds-corp-hd"><h1 class="ds-h1">{h1}</h1>'
            f'<p class="ds-p">{sub}</p>{extra}</div></header>')

def fixhref(h):
    """Point links to indiabullssecurities.com at the local page when it exists; open other sites with rel=noopener."""
    def f(m):
        u = m.group(1)
        mm = re.match(r'^https?://(?:www\.)?indiabullssecurities\.com(/[^"#]*)?(#.*)?$', u)
        if mm: return f'href="{E(L((mm.group(1) or "/") + (mm.group(2) or "")))}"'
        if u.startswith('/'): return f'href="{E(L(u))}"'
        if u.startswith('http'): return f'href="{u}" rel="noopener"'
        return m.group(0)
    return re.sub(r'href="([^"]+)"', f, h)

def sub_nav(cur):
    items = [('Overview', '/about-us/overview'), ('Management team', '/about-us/management-team'),
             ('Board of directors', '/about-us/board-of-directors'), ('Board and committees', '/about-us/board-and-board-committees')]
    return ('<nav class="ds-tabs ds-corp-subnav" aria-label="About us">' + ''.join(
        f'<a href="{E(L(p))}"{" aria-current=page" if p == cur else ""}>{t}</a>' for t, p in items) + '</nav>')

def kv(items, cls=''):
    return f'<div class="ds-kv {cls}">' + ''.join(f'<div><span>{k}</span><b>{v}</b></div>' for k, v in items) + '</div>'

def vstep(items):
    """Vertical stepper. items: (title, html body, tag|None)"""
    out = '<ol class="ds-corp-vs">'
    for t, b, tg in items:
        out += f'<li><div class="ds-card"><h3>{t}{(" " + tg) if tg else ""}</h3>{b}</div></li>'
    return out + '</ol>'

def gtable(caption, heads, rows, cls=''):
    """Table for text-heavy cells: every cell wraps and is left aligned. heads: list of str; rows: list of lists of html."""
    t = f'<div class="ds-tw ds-corp-tw {cls}"><table><caption class="ds-sr">{caption}</caption><thead><tr>'
    t += ''.join(f'<th scope="col">{h}</th>' for h in heads) + '</tr></thead><tbody>'
    for r in rows:
        t += '<tr>' + f'<th scope="row">{r[0]}</th>' + ''.join(f'<td>{c}</td>' for c in r[1:]) + '</tr>'
    return t + '</tbody></table></div>'

def snap_note(txt='Source: indiabullssecurities.com'):
    return f'<p class="ds-note">{txt}. Snapshot, {SNAP}.</p>'

def cta(title='Open a free Demat account', text='Trade stocks, F&amp;O, IPOs and mutual funds from one account. No account opening charges.'):
    return band(title, text, ('Open free account', ONBOARD), ('Talk to support', '/support'))

def lede(t): return f'<p class="ds-p ds-corp-lede">{t}</p>'

def ico_btn(name, label):
    return ico(name)

# ------------------------------------------------------------------ form pieces
def fld(id_, label, ph='', typ='text', req=True, rule='', pre='', auto='', inputmode='', maxlen='', msg=''):
    star = ' <span class="ds-corp-req" aria-hidden="true">*</span>' if req else ' <span class="ds-corp-opt">(optional)</span>'
    rules = ('req ' if req else '') + rule
    inp = (f'<input id="{id_}" name="{id_}" type="{typ}" placeholder="{E(ph)}" data-rule="{rules.strip()}" data-label="{E(label)}"'
           f'{" autocomplete=%s" % auto if auto else ""}{" inputmode=%s" % inputmode if inputmode else ""}{" maxlength=%s" % maxlen if maxlen else ""}'
           f'{" data-msg-req=%s" % chr(34) + E(msg) + chr(34) if msg else ""} aria-describedby="{id_}-e"{" required" if req else ""}>')
    p = f'<span class="pre">{pre}</span>' if pre else ''
    return (f'<div class="ds-corp-fld"><label for="{id_}">{label}{star}</label><div class="ds-in">{p}{inp}</div>'
            f'<p class="ds-msg" id="{id_}-e" role="alert"></p></div>')

def sel(id_, label, options, req=True, ph='Select', msg='', default=None):
    star = ' <span class="ds-corp-req" aria-hidden="true">*</span>' if req else ' <span class="ds-corp-opt">(optional)</span>'
    opts = f'<option value="">{ph}</option>' + ''.join(
        f'<option value="{E(o)}"{" selected" if o == default else ""}>{E(o)}</option>' for o in options)
    return (f'<div class="ds-corp-fld"><label for="{id_}">{label}{star}</label>'
            f'<select class="ds-sel" id="{id_}" name="{id_}" data-rule="{"req" if req else ""}" data-label="{E(label)}"'
            f'{" data-msg-req=%s" % chr(34) + E(msg) + chr(34) if msg else ""} aria-describedby="{id_}-e"{" required" if req else ""}>{opts}</select>'
            f'<p class="ds-msg" id="{id_}-e" role="alert"></p></div>')

def area(id_, label, ph='', req=True, maxlen=3000, minlen=0, rows=6, msg=''):
    star = ' <span class="ds-corp-req" aria-hidden="true">*</span>' if req else ' <span class="ds-corp-opt">(optional)</span>'
    rule = ('req ' if req else '') + (f'min:{minlen}' if minlen else '')
    return (f'<div class="ds-corp-fld"><label for="{id_}">{label}{star}</label>'
            f'<textarea class="ds-corp-ta" id="{id_}" name="{id_}" rows="{rows}" maxlength="{maxlen}" placeholder="{E(ph)}" data-rule="{rule.strip()}" data-label="{E(label)}"'
            f'{" data-msg-req=%s" % chr(34) + E(msg) + chr(34) if msg else ""} aria-describedby="{id_}-e {id_}-c"></textarea>'
            f'<div class="ds-corp-cnt"><p class="ds-msg" id="{id_}-e" role="alert"></p><p class="ds-note" id="{id_}-c" data-counter="{id_}" data-max="{maxlen}" aria-live="off">0 / {maxlen}</p></div></div>')

def check(id_, label_html, msg='Tick the box to continue.'):
    return (f'<div class="ds-corp-fld"><label class="ds-corp-chk"><input type="checkbox" id="{id_}" name="{id_}" data-rule="req" data-label="consent" data-msg-req="{E(msg)}" aria-describedby="{id_}-e">'
            f'<span class="ds-corp-box" aria-hidden="true"></span><span>{label_html}</span></label><p class="ds-msg" id="{id_}-e" role="alert"></p></div>')

def seg(group, items, label, on=0):
    """Segmented chips used as a radio choice inside a form (reads aria-pressed)."""
    return chips(group, items, label, on)

def form_wrap(fid, body, submit='Submit', success_title='Thank you', success_text='', note=''):
    return (f'<form class="ds-corp-form" id="{fid}" data-corp-form novalidate>{body}'
            f'<div class="ds-corp-act"><button class="ds-btn ds-btn-p" type="submit">{submit}</button></div>'
            f'<p class="ds-note ds-corp-formnote">{note or "This form works in your browser only. Nothing is sent from this page yet."}</p></form>'
            f'<div class="ds-corp-ok" id="{fid}-ok" role="status" tabindex="-1" hidden><span class="ds-ico">{ico("shield")}</span>'
            f'<h3>{success_title}</h3><p class="ds-p" data-ok-text>{success_text}</p>'
            f'<p><button type="button" class="ds-btn ds-btn-s" data-again="{fid}">Send another</button></p></div>')

# ------------------------------------------------------------------ people (about)
def initials(n):
    p = [w for w in re.sub(r'^(Mr|Ms|Mrs|Dr)\.\s*', '', n).split() if w]
    return (p[0][0] + p[-1][0]).upper() if len(p) > 1 else p[0][:2].upper()

DIRECTORS = [  # id, name as on live cards, name in PDF, designation, photo
    ('rkg', 'Raj Kumar Gupta', 'Mr. Raj Kumar Gupta', 'Whole-time Director', 'Rajkumar-Gupta.jpg'),
    ('ak', 'Ashu Khanna', 'Mr. Ashu Khanna', 'Whole-time Director', 'Ashu-Khanna.jpeg'),
    ('dbs', 'Divyesh B. Shah', 'Mr. Divyesh B. Shah', 'Non-Executive Director', 'DivyeshBShah.webp'),
    ('rsn', 'Mr. Rajinder Singh Nandal', 'Mr. Rajinder Singh Nandal', 'Independent Director', None),
]
MGMT = [('md', 'Mayur Dedhia', 'Chief Business Officer', 'Mayur-dedhia.jpg'), ('ps', 'Parth Shah', 'Head Trading Product', 'Parth-Shah.jpg')]
COMMITTEES = [  # title, members (PDF name, role)
    ('Audit Committee', [('Mr. Ashu Khanna', 'Chairperson'), ('Mr. Rajinder Singh Nandal', 'Member'), ('Mr. Raj Kumar Gupta', 'Member')]),
    ('Nomination and Remuneration Committee', [('Mr. Ashu Khanna', 'Chairperson'), ('Mr. Rajinder Singh Nandal', 'Member'), ('Mr. Raj Kumar Gupta', 'Member')]),
    ('Corporate Social Responsibility Committee', [('Mr. Ashu Khanna', 'Chairperson'), ('Mr. Rajinder Singh Nandal', 'Member'), ('Mr. Raj Kumar Gupta', 'Member')]),
]
BOARD_PDF = IMG + '/bod/IVL_Board&Committees.pdf'

def committees_of(pdf_name):
    return [(t, dict(m).get(pdf_name)) for t, m in COMMITTEES if dict(m).get(pdf_name)]

def avatar(name, photo):
    ini = initials(name)
    if photo:
        return (f'<span class="ds-corp-ph"><img src="{IMG}/bod/{photo}" alt="" width="320" height="320" loading="lazy" decoding="async" data-ini="{ini}"></span>')
    return f'<span class="ds-corp-ph"><span class="lg" aria-hidden="true">{ini}</span></span>'

def person_card(pid, name, role, photo, chips_html=''):
    return (f'<li><button type="button" class="ds-card ds-corp-person" data-dlg="dlg-{pid}" aria-haspopup="dialog">'
            f'{avatar(name, photo)}<span class="ds-corp-pn">{name}</span><span class="ds-corp-pr">{role}</span>{chips_html}'
            f'<span class="ds-go">View details</span></button></li>')

def person_dialog(pid, name, role, photo, rows, note):
    return (f'<dialog class="ds-corp-dlg" id="dlg-{pid}" aria-labelledby="dlg-{pid}-t"><div class="ds-corp-dlgh">'
            f'{avatar(name, photo)}<div><h3 id="dlg-{pid}-t">{name}</h3><p class="ds-p">{role}</p></div>'
            f'<button type="button" class="ds-icon-btn" data-dlg-close aria-label="Close">{ico("x")}</button></div>'
            f'<div class="ds-corp-dlgb">{kv(rows, "ds-kv-1")}<p class="ds-note">{note}</p></div></dialog>')

def people_grid(cards, dialogs, label):
    return f'<ul class="ds-corp-people" aria-label="{label}">{cards}</ul>{dialogs}'

# ================================================================== ABOUT
OV_FACTS = [('Company', 'Indiabulls Securities Limited'), ('Formerly known as', 'Dhani Stocks Limited'),
            ('CIN', 'U74999DL2003PLC122874'), ('Incorporated', '30 Oct 2003'), ('Parent company', 'Dhani Services Limited'),
            ('Parent listed on', 'NSE, BSE (GDRs on Luxembourg Stock Exchange)')]

REGS = [  # label, detail, number
    ('SEBI stock broker', 'Registered stock broker', 'INZ000036136'),
    ('NSE member', 'Capital Market, Futures and Options, Currency Derivatives (debt market segment as per company profile)', '08756'),
    ('BSE member', 'Capital Market, Futures and Options', '907'),
    ('MCX member', 'Commodities Derivatives segment', '12835'),
    ('NCDEX member', 'Member code, as listed on the Terms and conditions page', '10'),
    ('SEBI depository participant', 'NSDL and CDSL', 'IN-DP-423-2019'),
    ('NSDL DP ID', 'Depository participant ID', 'IN302236'),
    ('CDSL DP ID', 'Depository participant ID', '12029900'),
    ('SEBI research analyst', 'BSE enlistment number 6629', 'INH000022358'),
    ('AMFI', 'Mutual fund distribution', 'ARN-160411'),
    ('APMI', 'PMS distribution', 'APRN06094'),
]
TIMELINE = [
    ('30 Oct 2003', 'Incorporated', 'Incorporated as Indiabulls Commodities Private Limited, a private limited company under the Companies Act, 1956.'),
    ('18 Feb 2009', 'Became a public company', 'Converted to a public limited company and renamed Indiabulls Commodities Limited.'),
    ('13 Feb 2019', 'Name changed', 'Name changed to Indiabulls Securities Limited.'),
    ('21 Feb 2020', 'Stock broking and depository business acquired', 'Acquired the stock broking and depository business of its holding company, Indiabulls Ventures Limited (now Dhani Services Limited), by slump sale on a going concern basis through a business transfer agreement.'),
    ('7 Aug 2020', 'Current name', 'Name changed to its current name, Indiabulls Securities Limited.'),
]

def about_overview():
    page_ = 'about-overview'
    crumbs = [('Home', '/'), ('About us', None)]
    cr = [('Home', '/'), ('About us', '/about-us/overview'), ('Overview', None)]
    h = hero(page_, 'About Indiabulls Securities',
             'Indiabulls Securities Limited (formerly Dhani Stocks Limited) is one of India’s leading capital market companies, registered with SEBI as a stock broker and a depository participant.',
             ['SEBI stock broker, registration INZ000036136', 'Depository participant with NSDL and CDSL, IN-DP-423-2019',
              'Member of NSE, BSE and MCX', 'AMFI-registered mutual fund distributor, ARN-160411'],
             lead=True, crumbs=cr)
    b = h + f'<div class="ds-section" style="margin-top:24px">{sub_nav("/about-us/overview")}</div>'
    b += trust()
    prof = ('<div class="ds-split2"><div class="ds-card ds-corp-doc">'
            '<p class="ds-p">Indiabulls Securities Limited (Formerly known as Dhani Stocks Limited / ‘The Company’) is one of India’s leading capital market company, which is registered with SEBI as a Stock Broker (SEBI registration number INZ000036136) and a Depository Participant (SEBI Registration Number IN-DP-423-2019). The Company is in the business of stock broking, commodities trading, depository service, distribution of Mutual Funds/IPOs and other investment and tax planning products.</p>'
            '<h3 class="ds-h3">Company profile</h3>'
            '<p class="ds-p">Indiabulls Securities Limited (ISL) was incorporated as ‘Indiabulls Commodities Private Limited’ on October 30, 2003 as a private limited company under the Companies Act, 1956. The name of the company was changed to ‘Indiabulls Commodities Limited’ on February 18, 2009 consequent upon its conversion to public limited company. Thereafter name of Company was further changed to ‘Indiabulls Securities Limited’ on February 13, 2019 which was then changed to its current name i.e. Indiabulls Securities Limited on August 7, 2020. The registered office of ISL is located at 1/1 E, First Floor, East Patel Nagar, New Delhi-110008, India.</p>'
            '<p class="ds-p">Indiabulls Securities Limited is a wholly owned subsidiary of Dhani Services Limited (formerly Indiabulls Ventures Limited), whose equity shares are listed on National Stock Exchange of India Ltd. (NSE), BSE Limited and its Global Depository Receipts (GDRs) are listed on the Luxembourg Stock Exchange.</p>'
            '</div>'
            f'<div class="ds-card"><h3 class="ds-corp-h3">At a glance</h3>{kv(OV_FACTS, "ds-kv-1")}</div></div>')
    b += section('Company profile', prof, id='profile')
    b += section('What we do', feat_grid([
        ('chart', 'Stock broking', 'Trade stocks, futures and options and currency derivatives on NSE and BSE.', '/stock', 'Explore stocks'),
        ('gold', 'Commodities trading', 'Trade commodity derivatives on MCX.', '/commodity-trading', 'Explore commodities'),
        ('lock', 'Depository services', 'Demat account with NSDL and CDSL as a depository participant.', '/stock', 'Open a Demat account'),
        ('pie', 'Mutual funds and IPOs', 'Distribution of mutual funds and IPOs.', '/mutual-fund', 'Explore mutual funds'),
        ('calc', 'Investment and tax planning', 'Calculators and tools for planning your investments and tax.', '/calculators', 'Open calculators'),
    ], 3), id='what-we-do', lede='From the company profile: stock broking, commodities trading, depository service, distribution of mutual funds and IPOs, and investment and tax planning products.')
    tl = vstep([(f'{t}', f'<p class="ds-p">{d}</p>', f'<span class="ds-tag">{dt}</span>') for dt, t, d in TIMELINE])
    b += section('Our history', tl, id='history', lede='Key dates from the company profile.')
    mem = ('<p class="ds-p" style="margin-bottom:16px">Initially the company had corporate membership of the derivatives segment of the Multi Commodity Exchange of India Limited (MCX), having SEBI registration number INZ000036136. Presently, the company is registered with NSE in Capital Market segment, Equity &amp; Currency Derivatives segment (Futures &amp; Options) and Debt Market Segment; with BSE in Capital Market segment and Equity Derivatives Segment (Futures &amp; Options) and with MCX in the Commodities Derivatives Segment. The company is registered with NSDL and CDSL as a Depository Participant and also registered as a Mutual Fund Distributor with AMFI.</p>'
           + gtable('Registrations and memberships of Indiabulls Securities Limited', ['Registration', 'Details', 'Number'],
                    [[l, d, f'<b>{n}</b>'] for l, d, n in REGS]) + snap_note('Source: indiabullssecurities.com footer, overview and terms pages'))
    b += section('Registrations and memberships', mem, id='registrations')
    off = ('<div class="ds-grid ds-grid-3">'
           '<div class="ds-card"><h3 class="ds-corp-h3">Registered office</h3><p class="ds-p">A-2, First Floor, Kirti Nagar, New Delhi - 110015.<br>Tel: 011-41052775<br>Fax: 011-42137986</p></div>'
           '<div class="ds-card"><h3 class="ds-corp-h3">Correspondence office</h3><p class="ds-p">Plot no. 108, 5th Floor, IT Park, Udyog Vihar, Phase - I, Gurugram - 122016, Haryana.</p></div>'
           f'<div class="ds-card"><h3 class="ds-corp-h3">Customer service</h3><p class="ds-p">Tel: {tel("022-61446300")}<br>Email: {mail(MAIL)}<br>Monday to Friday, 9 AM to 6 PM</p></div></div>'
           '<p class="ds-note">The company profile above gives the registered office as 1/1 E, First Floor, East Patel Nagar, New Delhi-110008. The site footer gives A-2, First Floor, Kirti Nagar, New Delhi - 110015.</p>')
    b += section('Offices and contact', off, id='offices')
    b += section('Explore more', feat_grid([
        ('users', 'Management team', 'Meet the leadership team.', '/about-us/management-team', 'View team'),
        ('shield', 'Board of directors', 'Directors who set strategy and policy.', '/about-us/board-of-directors', 'View board'),
        ('doc', 'Board and committees', 'Audit, nomination and CSR committee members.', '/about-us/board-and-board-committees', 'View committees'),
        ('book', 'Investor information', 'Charters, risk disclosures and policies.', '/investors/investor-charter-stock-broker', 'Open investor pages'),
        ('headset', 'Support', 'Contact channels and help topics.', '/support', 'Get support'),
        ('bell', 'Grievance redressal', 'Escalation matrix and complaint routes.', '/grievance-redressal', 'View matrix'),
    ], 3), id='explore')
    b += cta()
    ld = [ldbc(cr), {'@context': 'https://schema.org', '@type': 'Organization', 'name': 'Indiabulls Securities Limited', 'url': SITE,
                    'description': 'SEBI registered stock broker and depository participant.', 'telephone': '+91-22-61446300', 'email': MAIL}]
    return page('about-overview', 'About Indiabulls Securities | Trusted Online Stock Broker in India',
                'Indiabulls Securities Limited is a SEBI registered stock broker offering stock trading, commodities, IPOs, mutual funds, depository services and investment solutions.',
                b, '/about-us/overview', ld, scripts=JS)

def about_people(slug, h1, desc, cur, title, mdesc, body_fn):
    cr = [('Home', '/'), ('About us', '/about-us/overview'), (h1, None)]
    b = head(h1, desc, cr) + f'<div class="ds-section" style="margin-top:24px">{sub_nav(cur)}</div>' + body_fn() + cta()
    return page(slug, title, mdesc, b, cur, [ldbc(cr)], scripts=JS)

def about_management():
    def body():
        cards = ''.join(person_card(pid, n, r, ph) for pid, n, r, ph in MGMT)
        dlgs = ''.join(person_dialog(pid, n, r, ph, [('Role', r), ('Company', 'Indiabulls Securities Limited')],
                       'A longer biography is not published on the live site yet.') for pid, n, r, ph in MGMT)
        s = section('Leadership team', people_grid(cards, dlgs, 'Management team') +
                    '<p class="ds-note">Select a card to see details. Names and roles are as published on indiabullssecurities.com. ' + SNAP + '.</p>', id='team',
                    lede='From our strong, active and independent board members to our experienced senior management team. Meet the members of the team and find out more.')
        s += section('Governance', feat_grid([
            ('shield', 'Board of directors', 'The four directors who guide strategy, policy and value.', '/about-us/board-of-directors', 'Meet the board'),
            ('doc', 'Board and committees', 'Who sits on the audit, nomination and CSR committees.', '/about-us/board-and-board-committees', 'View committees'),
            ('bell', 'Grievance redressal', 'Escalation matrix with named contacts.', '/grievance-redressal', 'View matrix'),
        ], 3), id='governance')
        return s
    return about_people('about-management-team', 'Management team',
                        'Indiabulls Securities Limited has benefited from a superior leadership team, from our strong, active and independent board members to our experienced senior management team. Meet the members of the team and find out more.',
                        '/about-us/management-team', 'Indiabulls Securities Management Team',
                        'Meet the management team of Indiabulls Securities, leading the company across its trading and investment business.', body)

def about_board():
    def body():
        cards = ''
        dlgs = ''
        for pid, n, pdf, role, ph in DIRECTORS:
            cm = committees_of(pdf)
            ch = '<span class="ds-corp-chips">' + ''.join(f'<span class="ds-tag{" on" if r == "Chairperson" else ""}">{t.split(" Committee")[0].replace("Corporate Social Responsibility", "CSR").replace("Nomination and Remuneration", "NRC")}{" · Chair" if r == "Chairperson" else ""}</span>' for t, r in cm) + '</span>' if cm else ''
            cards += person_card(pid, n, role, ph, ch)
            rows = [('Designation', role)]
            rows.append(('Board committees', '<br>'.join(f'{t} ({r})' for t, r in cm) if cm else 'None listed'))
            if pid == 'ak': rows.append(('Investor escalation', f'Whole Time Director, {tel("0124-6685811")}<br>{mail("ISL_regulatory@indiabulls.com")}'))
            dlgs += person_dialog(pid, n, role, ph, rows, 'A longer biography is not published on the live site yet. Committee membership is from the Board and committees document.')
        s = section('Directors', people_grid(cards, dlgs, 'Board of directors') +
                    '<p class="ds-note">Select a card to see designation and committee roles. NRC is the Nomination and Remuneration Committee; CSR is the Corporate Social Responsibility Committee. ' + SNAP + '.</p>', id='directors',
                    lede='The Board of Directors and its committees primarily focus on the strategy, policy and value of the organisation.')
        rows = [[pdf, role] for _, _, pdf, role, _ in DIRECTORS]
        s += section('Board at a glance', gtable('Board of directors of Indiabulls Securities Limited', ['Name of director', 'Designation'], rows) +
                     f'<p style="margin:12px 0 0"><a class="ds-link ds-arrow" href="{E(L("/about-us/board-and-board-committees"))}">See committee composition</a></p>', id='glance')
        return s
    return about_people('about-board-of-directors', 'Board of directors',
                        'Check out Indiabulls Securities Board of Directors and committee details. The board primarily focuses on strategy, policy and value of the organisation.',
                        '/about-us/board-of-directors', 'Indiabulls Securities Board of Directors',
                        'Meet the Board of Directors of Indiabulls Securities, who set the strategy, policy and direction of the organisation.', body)

def about_committees():
    def body():
        s = section('Board of directors', gtable('Board of directors', ['Name of director', 'Designation'], [[p, r] for _, _, p, r, _ in DIRECTORS]), id='board')
        mat = ''
        heads = ['Director'] + [t.replace(' Committee', '') for t, _ in COMMITTEES]
        rows = []
        for _, _, pdf, _, _ in DIRECTORS:
            cells = []
            for t, m in COMMITTEES:
                r = dict(m).get(pdf)
                cells.append(f'<span class="ds-tag{" on" if r == "Chairperson" else ""}">{r}</span>' if r else '<span class="ds-corp-dash" aria-label="Not a member">–</span>')
            rows.append([pdf] + cells)
        s += section('Committee membership at a glance', gtable('Membership of each director in the board committees', heads, rows, 'ds-corp-mat'), id='matrix',
                     lede='Chairperson or member of each committee. A dash means the director is not listed for that committee.')
        cards = '<div class="ds-grid ds-grid-3">'
        for t, m in COMMITTEES:
            cards += (f'<div class="ds-card ds-flush ds-corp-cm"><h3 class="ds-corp-h3 ds-corp-pad">{t}</h3>' +
                      gtable(t, ['Name of member', 'Chairperson / member'], [[n, r] for n, r in m]) + '</div>')
        cards += '</div>'
        s += section('Composition of committees', cards, id='committees')
        s += section('Download', f'<div class="ds-card ds-corp-pdf"><span class="ds-ico">{ico("doc")}</span><div><h3 class="ds-corp-h3">Board and committees document</h3>'
                     f'<p class="ds-p">The source document, published as a PDF by Indiabulls Securities.</p></div>'
                     f'<a class="ds-btn ds-btn-s" href="{E(BOARD_PDF)}" rel="noopener">Open PDF</a></div>' + snap_note('Source: IVL Board &amp; Committees document'), id='download')
        return s
    return about_people('about-board-committees', 'Board and board committees',
                        'Details of the Board of Directors and the committees of the board of Indiabulls Securities Limited: audit, nomination and remuneration, and corporate social responsibility.',
                        '/about-us/board-and-board-committees', 'Board & Board Committees | Indiabulls Securities',
                        'Details of the Board of Directors and board committees of Indiabulls Securities Limited.', body)

# ================================================================== LEGAL
RELATED_LEGAL = [
    ('/terms-and-conditions', 'Terms and conditions', 'Terms for using Indiabulls Securities services and platforms.'),
    ('/privacy-policy', 'Privacy policy', 'How your personal information is collected, used and protected.'),
    ('/disclaimer', 'Disclaimer', 'Disclaimer for the website, research and services.'),
    ('/cookie-policy', 'Cookie policy', 'How we use cookies, and how to manage them.'),
    ('/ib-rewards-terms-and-conditions', 'IB Rewards terms', 'Terms of the Indiabulls Securities Rewards programme.'),
    ('/grievance-redressal', 'Grievance redressal', 'Escalation matrix and how to complain.'),
]

def render_blocks(blocks):
    out = ''; ul = False
    for k, t in blocks:
        t = fixhref(t)
        if k != 'li' and ul: out += '</ul>'; ul = False
        if k == 'li':
            if not ul: out += '<ul class="ds-list">'; ul = True
            out += f'<li>{t}</li>'
        elif k == 'h3': out += f'<h3 class="ds-h3">{t}</h3>'
        elif k == 'sub': out += f'<p class="ds-p ds-corp-sub">{t}</p>'
        else: out += f'<p class="ds-p">{t}</p>'
    return out + ('</ul>' if ul else '')

def legal_page(slug, key, h1, sub, title, mdesc, active_path, pre_sections=None, extra_html='', related_skip=None, top_note=''):
    d = D.LEGAL[key]
    cr = [('Home', '/'), (h1, None)]
    toc = []   # (id, title)
    secs = ''
    if pre_sections:
        for sid, st, sb in pre_sections:
            toc.append((sid, st))
            secs += legal_sec(sid, st, sb)
    if d['intro']:
        secs += f'<div class="ds-section ds-corp-intro">{render_blocks(d["intro"])}</div>'
    for s in d['sections']:
        sid = 's-' + s['id']
        toc.append((sid, s['title']))
        secs += legal_sec(sid, s['title'], render_blocks(s['blocks']))
    tl = ''.join(f'<li><a href="#{i}">{E(t)}</a></li>' for i, t in toc)
    tocd = (f'<details class="ds-acc ds-corp-tocm"><summary>On this page <small>{len(toc)} sections</small></summary><div class="ds-body"><ol>{tl}</ol></div></details>'
            f'<aside class="ds-corp-toc" aria-label="On this page"><p class="ds-dh">On this page</p><ol>{tl}</ol></aside>')
    tools = (f'<div class="ds-corp-tools"><span class="ds-tag" title="The live page does not publish an effective date">Page snapshot, {SNAP}</span>'
             f'<button type="button" class="ds-btn ds-btn-s" data-print>{ico("doc")}Print this page</button>'
             f'<button type="button" class="ds-btn ds-btn-s" data-copy-url>Copy link</button></div>')
    rel = [r for r in RELATED_LEGAL if r[0] != active_path and r[0] != related_skip]
    b = head(h1, sub, cr, tools) + top_note
    b += f'<div class="ds-corp-legal"><div class="ds-corp-tocwrap">{tocd}</div><article class="ds-corp-doc">{extra_html}{secs}</article></div>'
    b += section('Related policies and pages', feat_grid([('doc', t, x, p, 'Read more') for p, t, x in rel[:6]], 3), id='related')
    b += cta()
    b += f'<button type="button" class="ds-corp-top" id="{slug}-top" data-top aria-label="Back to top" hidden><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 19V5M5 12l7-7 7 7"/></svg></button>'
    return page(slug, title, mdesc, b, active_path, [ldbc(cr)], scripts=JS)

def legal_sec(sid, title, body):
    return (f'<section class="ds-section" id="{sid}"><h2 class="ds-h2">{E(title)}'
            f'<button type="button" class="ds-corp-anc" data-anchor="{sid}" aria-label="Copy link to {E(title)}">{ico("swap")}</button></h2>{body}</section>')

def terms():
    return legal_page('terms-and-conditions', 'terms-and-conditions', 'Terms and conditions',
                      'The terms for using Indiabulls Securities services and platforms. Investment in securities markets is subject to market risks. Read all related documents carefully before investing.',
                      'Terms & Condition | Indiabulls Securities', 'Read the terms and conditions for using Indiabulls Securities services and platforms.', '/terms-and-conditions')

def privacy():
    return legal_page('privacy-policy', 'privacy-policy', 'Privacy policy',
                      'How Indiabulls Securities collects, uses, stores and protects your personal information on the website and mobile app.',
                      'Privacy Policy | Indiabulls Securities', 'Read how Indiabulls Securities collects, uses and protects your personal information.', '/privacy-policy')

def disclaimer():
    return legal_page('disclaimer', 'disclaimer', 'Disclaimer',
                      'The disclaimer for the Indiabulls Securities website, research and services. Read it with the terms and conditions.',
                      'Disclaimer | Indiabulls Securities', 'Read the disclaimer for the Indiabulls Securities website, research and services.', '/disclaimer')

def rewards():
    return legal_page('ib-rewards-terms', 'ib-rewards-terms-and-conditions', 'Indiabulls Securities Rewards terms and conditions',
                      'The terms of the Indiabulls Securities (formerly Dhani) Rewards programme: who can take part, how free stocks are credited, and what the offer does not cover.',
                      'IB Rewards Terms & Conditions', 'Read the terms and conditions of the IB Rewards programme from Indiabulls Securities.', '/ib-rewards-terms-and-conditions')

# ---- cookie policy: preferences panel and demo banner
COOKIE_CATS = [
    ('essential', 'Essential cookies', 'Keep the site working: sign-in, security and load balancing. They cannot be turned off.', True),
    ('analytics', 'Analytics cookies', 'Track visits to our and partner sites so we can measure and improve performance, for example with Google Analytics.', False),
    ('functional', 'Functionality or preference cookies', 'Remember what you entered or chose, such as your theme and settings, to give you a better experience.', False),
    ('targeting', 'Targeting or advertising cookies', 'Placed by advertising platforms or by us to show relevant ads and measure how well campaigns work.', False),
]

def cookie_panel():
    rows = ''
    for k, t, d, on in COOKIE_CATS:
        rows += (f'<div class="ds-corp-pref"><div><h3 class="ds-corp-h3">{t}</h3><p class="ds-p">{d}</p></div>'
                 f'<label class="ds-corp-sw"><input type="checkbox" role="switch" id="ck-{k}" data-ck="{k}"{" checked disabled" if on else ""} aria-label="{t}">'
                 f'<span class="ds-corp-trk" aria-hidden="true"></span><span class="ds-corp-st" data-st-for="ck-{k}">{"Always on" if on else "Off"}</span></label></div>')
    body = (f'<div class="ds-card ds-corp-prefs" id="cookie-prefs">{rows}'
            '<div class="ds-corp-act"><button type="button" class="ds-btn ds-btn-p" data-ck-save>Save preferences</button>'
            '<button type="button" class="ds-btn ds-btn-s" data-ck-all>Accept all</button>'
            '<button type="button" class="ds-btn ds-btn-s" data-ck-none>Reject non-essential</button></div>'
            '<p class="ds-msg ok" id="ck-msg" role="status" aria-live="polite"></p>'
            '<p class="ds-note">Your choice is stored in this browser only (localStorage, key ib-cookie-prefs). This demo page records your choice but sets no cookies. '
            '<button type="button" class="ds-corp-lnk" data-ck-reset>Reset and show the banner again</button></p></div>')
    return legal_sec('cookie-choices', 'Your cookie choices', body)

def cookie_banner():
    return ('<div class="ds-corp-banner" id="ck-banner" role="region" aria-label="Cookie consent" hidden><div class="ds-wrap">'
            '<p><b>We use cookies.</b> Essential cookies keep the site working. You choose whether we may also use analytics, preference and advertising cookies. '
            '<a href="#cookie-choices" data-ck-manage>Manage preferences</a></p>'
            '<div class="ds-corp-bact"><button type="button" class="ds-btn ds-btn-s" data-ck-none>Reject non-essential</button>'
            '<button type="button" class="ds-btn ds-btn-p" data-ck-all>Accept all</button></div></div></div>')

def cookie():
    h = legal_page('cookie-policy', 'cookie-policy', 'Cookie policy',
                   'How Indiabulls Securities uses cookies and pixels, and how you can manage your preferences.',
                   'Cookie Policy | Indiabulls Securities', 'Learn how Indiabulls Securities uses cookies and how you can manage your preferences.', '/cookie-policy',
                   pre_sections=[('cookie-choices', 'Your cookie choices', None)])
    # swap the placeholder section for the live panel, and add the demo banner (this page only)
    h = re.sub(r'<section class="ds-section" id="cookie-choices">.*?</section>', lambda m: cookie_panel(), h, count=1, flags=re.S)
    return h.replace('<div class="ds-mob" id="mob"', cookie_banner() + '<div class="ds-mob" id="mob"', 1)

# ================================================================== GRIEVANCE
ESC = [  # level, title, person, address, phone, emails
    ('Customer Care', 'Ms. Diksha Singh', 'One International Centre (formerly IFC), Tower 1, 4th Floor, Plot No. 612-613, Elphinstone Mills Compound, Senapati Bapat Marg, Mumbai, Maharashtra',
     '022-61446300', [('For queries/support', MAIL), ('For grievances', GRV)]),
    ('Head of Customer Care', 'Mr. Hitesh Gohil', 'One International Centre (formerly IFC), Tower 1, 4th Floor, Plot No. 612-613, Elphinstone Mills Compound, Senapati Bapat Marg, Mumbai, Maharashtra',
     '022-61446363', [('', 'ISLheadcustomercare@indiabulls.com')]),
    ('Compliance Officer (Trading)', 'Ms. Sangeeta Dahiya', 'Plot No. 108, 5th Floor, IT Park, Udyog Vihar, Phase-I, Gurugram - 122016, Haryana',
     '022-61446310', [('', 'complianceofficer@indiabulls.com')]),
    ('Compliance Officer (DP)', 'Mr. Akshay Kumar Tiwary', 'Plot No. 108, 5th Floor, IT Park, Udyog Vihar, Phase-I, Gurugram - 122016, Haryana',
     '022-61446320', [('', 'complianceofficer_dp@indiabulls.com')]),
    ('Whole Time Director', 'Mr. Ashu Khanna', 'Plot No. 108, 5th Floor, IT Park, Udyog Vihar, Phase-I, Gurugram - 122016, Haryana',
     '0124-6685811', [('', 'ISL_regulatory@indiabulls.com')]),
]
SEBI_OFFICES = [
    ('Office of Investor Assistance and Education, SEBI Bhavan', 'Plot No.C4-A, ‘G’ Block, Bandra Kurla Complex, Bandra (E), Mumbai 400 021', '022-26449188 / 26449199', '<a class="ds-a" href="https://scores.sebi.gov.in" rel="noopener">scores.sebi.gov.in</a>'),
    ('SEBI, Northern Regional Office, NBCC Complex', 'Office Tower-1, 8th Floor, Plate B, East Kidwai Nagar, New Delhi - 110023', '011-69012998', mail('sebinro@sebi.gov.in')),
    ('SEBI, Eastern Regional Office, L&amp;T Chambers', '3rd Floor, 16, Camac Street, Kolkata - 700 016', '033-23023000', mail('sebiero@sebi.gov.in')),
    ('SEBI, Southern Regional Office', '3rd Floor, D Monte Bldg, No. 32, D’ Monte Colony, TTK Road, Alwarpet, Chennai 600 018', '044-24995676/5525/7385/7480', mail('sebisro@sebi.gov.in')),
    ('SEBI, Ahmedabad Regional Office', 'Unit No: 002, Ground Floor, SAKAR I, Near Gandhigram Railway Station, Opp. Nehru Bridge Ashram Road, Ahmedabad - 380 009', '079-26583633-35', mail('sebiaro@sebi.gov.in')),
]
SEBI_TYPES = [
    ('Listed companies', ['Refund/ Allotment/Bonus/Dividend', 'Rights/Redemption/Interest?', 'Prelisting offer documents (shares)', 'Prelisting offer documents', 'Delisting of Securities', 'Buyback of Securities', 'Takeover and Restructuring', 'Corporate Governance and Listing Conditions']),
    ('Brokers and stock exchanges', ['Stock brokers', 'Sub brokers', 'Portfolio managers', 'Stock exchanges']),
    ('Information to SEBI', ['Price Manipulation', 'Insider trading']),
    ('Other entities', ['Collective Investment Schemes', 'Debenture Trustees', 'Merchant Bankers', 'Bankers to Issue', 'Credit Rating Agencies', 'Custodian of Securities', 'Foreign Institutional Investors', 'Underwriters', 'Venture Capital Funds', 'KYC Registration Agency(KRA)', 'Alternative Investment Fund']),
]
EXCH = [
    ('NSE', '<a class="ds-a" href="https://investorhelpline.nseindia.com/NICEPLUS/" rel="noopener">investorhelpline.nseindia.com/NICEPLUS</a>', mail('ignse@nse.co.in')),
    ('BSE', '<a class="ds-a" href="https://bsecrs.bseindia.com/ecomplaint/frmInvestorHome.aspx" rel="noopener">bsecrs.bseindia.com/ecomplaint</a>', mail('is@bseindia.com')),
    ('MCX', '–', mail('grievance@mcxindia.com')),
    ('NSDL (depository)', '<a class="ds-a" href="https://www.epass.nsdl.com/" rel="noopener">epass.nsdl.com</a>', mail('relations@nsdl.com')),
    ('CDSL (depository)', '<a class="ds-a" href="https://www.cdslindia.com/eservices/footer/grievances" rel="noopener">cdslindia.com/eservices/footer/grievances</a>', mail('complaints@cdslindia.com')),
]
GRV_FAQ = [
    ('Where do I send my complaint first?', f'Write to the Grievance Cell at {GRV} (for securities and commodities). If you are not satisfied with the response, escalate through the matrix on this page and then approach SEBI or other regulatory bodies.'),
    ('What if I am not satisfied with the response?', 'You may approach SEBI or other regulatory bodies. You can file complaints online at scores.sebi.gov.in, with the exchange (NSE, BSE or MCX) or with the depository (NSDL or CDSL).'),
    ('When is the grievance team available?', 'Working hours are Monday to Friday, 9:00 AM to 6:00 PM, excluding trading holidays.'),
    ('Should I quote a reference number?', 'Yes. Please quote your Service Ticket or Complaint Ref No. while raising your complaint at the SEBI SCORES, exchange or depository portal.'),
    ('Can I use online dispute resolution?', 'Yes. The securities market resolution route through the ODR portal is smartodr.in. See also the SCORES guide on this site.'),
]

def grievance():
    cr = [('Home', '/'), ('Grievance redressal', None)]
    quick = ('<div class="ds-corp-quick">'
             f'<a class="ds-btn ds-btn-p" href="mailto:{GRV}">Email the Grievance Cell</a>'
             f'<a class="ds-btn ds-btn-s" href="{E(L("/grievance-redressal/feedback-and-suggestions"))}">Send feedback</a>'
             f'<a class="ds-btn ds-btn-s" href="{E(L("/filing-complaints-on-scores"))}">File on SCORES</a></div>')
    b = head('Grievance redressal',
             'If you haven’t found the solution to your problem up to your satisfaction, you can contact our Grievance Cell. If you are still not satisfied, escalate step by step, then approach SEBI or other regulatory bodies.', cr, quick)
    # start here
    b += section('Start here', f'<div class="ds-card ds-corp-start"><span class="ds-ico">{ico("bell")}</span><div><h3 class="ds-corp-h3">Grievance Cell</h3>'
                 f'<p class="ds-p">If you haven’t found the solution to your problem up to your satisfaction, you can contact our Grievance Cell through e-mail at: {mail(GRV)} (For Securities &amp; Commodities).</p>'
                 '<p class="ds-p" style="margin-top:8px">If not satisfied with the response provided by us, you may approach SEBI or other regulatory bodies.</p>'
                 '<p class="ds-note">Working hours: Monday to Friday (9:00 AM to 6:00 PM), excluding trading holidays.</p></div></div>', id='start')
    # escalation stepper
    items = []
    for i, (role, who, addr, ph, em) in enumerate(ESC):
        ems = '<br>'.join((f'{l}: ' if l else '') + mail(e) for l, e in em)
        body = (f'<p class="ds-p"><b>{who}</b></p><ul class="ds-corp-meta"><li><span>Phone</span>{tel(ph)}</li><li><span>Email</span><div>{ems}</div></li></ul>')
        items.append((role, body, None))
    items.append(('SEBI, exchange or depository', '<p class="ds-p">If a response does not address your complaint to your satisfaction, lodge it with SEBI at <a class="ds-a" href="https://scores.sebi.gov.in/" rel="noopener">scores.sebi.gov.in</a>, or with the exchange or depository (see below). Quote your Service Ticket or Complaint Ref No.</p>', None))
    b += section('Escalation matrix', vstep(items) + '<p class="ds-note">Investor grievances escalation matrix, Indiabulls Securities. Contact numbers apply in working hours.</p>', id='escalation',
                 lede='Move to the next level only if the earlier level has not resolved your complaint to your satisfaction.')
    rows = []
    for role, who, addr, ph, em in ESC:
        ems = '<br>'.join((f'{l}: ' if l else '') + mail(e) for l, e in em)
        rows.append([f'{role}<small>{who}</small>', tel(ph), ems, addr])
    t = gtable('Investor grievance escalation contacts', ['Details of', 'Contact no.*', 'Email ID', 'Address'], rows, 'ds-corp-ct')
    b += section('Contact table', t + '<p class="ds-note">* Working hours: Monday to Friday (9:00 AM to 6:00 PM), excluding trading holidays. Source: Investor Grievance Redressal Mechanism document, ' + SNAP + '.</p>', id='contacts')
    # compliance officers
    b += section('Compliance officers', '<div class="ds-grid ds-grid-2">'
                 f'<div class="ds-card"><h3 class="ds-corp-h3">Compliance Officer for Broking</h3>{kv([("Name", "Ms. Sangeeta Dahiya"), ("Phone", tel("022-61446310")), ("Email", mail("complianceofficer@indiabulls.com"))], "ds-kv-1")}</div>'
                 f'<div class="ds-card"><h3 class="ds-corp-h3">Compliance Officer for Depository Operations</h3>{kv([("Name", "Mr. Akshay Kumar Tiwary"), ("Phone", tel("022-61446320")), ("Email", mail("complianceofficer_dp@indiabulls.com"))], "ds-kv-1")}</div></div>', id='compliance')
    # exchange / depository
    b += section('Exchange and depository complaints', gtable('Exchange and depository grievance channels', ['Body', 'Portal', 'Email'], [[n, p, e] for n, p, e in EXCH]) +
                 '<p class="ds-note">In absence of response or complaint not addressed to your satisfaction, you may lodge a complaint with SEBI at scores.sebi.gov.in or with the exchange or depository. Please quote your Service Ticket/Complaint Ref No. while raising your complaint.</p>', id='exchanges')
    # SEBI
    types = '<div class="ds-grid ds-grid-4">' + ''.join(
        f'<div class="ds-card"><h3 class="ds-corp-h3">{t}</h3><ul class="ds-list">' + ''.join(f'<li>{x}</li>' for x in ls) + '</ul></div>' for t, ls in SEBI_TYPES) + '</div>'
    b += section('Grievances you can take to SEBI', '<p class="ds-p" style="margin-bottom:16px">In case you have grievances against a listed company or intermediary registered with SEBI, you should first approach the concerned company or intermediary against whom you have grievance. If you are not satisfied with their response, you may approach SEBI or other regulatory bodies. You can approach SEBI for the following types of grievances:</p>' + types, id='sebi-types')
    offs = gtable('SEBI offices', ['Office', 'Address', 'Phone', 'Email or website'], [[o, f'{a}', p, e] for o, a, p, e in SEBI_OFFICES], 'ds-corp-ct')
    b += section('File with SEBI', '<p class="ds-p" style="margin-bottom:16px">You can file your complaints online at <a class="ds-a" href="http://scores.gov.in" rel="noopener">scores.gov.in</a> or alternately send your complaints to the Office of Investor Assistance and Education of SEBI at Mumbai or Regional Offices at the following addresses:</p>' + offs +
                 f'<div class="ds-corp-quick" style="margin-top:20px"><a class="ds-btn ds-btn-s" href="{SEBI_SCORES}" rel="noopener">SEBI SCORES portal</a><a class="ds-btn ds-btn-s" href="{ODR}" rel="noopener">Resolve through ODR portal</a>'
                 f'<a class="ds-btn ds-btn-s" href="{E(L("/filing-complaints-on-scores"))}">How to file on SCORES</a></div>'
                 '<p class="ds-note">Securities market approach for resolution through the Online Dispute Resolution (ODR) portal: smartodr.in/login. The live page also carries a “View SEBI Circular” item.</p>', id='sebi')
    b += section('More ways to reach us', feat_grid([
        ('doc', 'Feedback and suggestions', 'Send feedback or a query to our team.', '/grievance-redressal/feedback-and-suggestions', 'Share feedback'),
        ('users', 'Whistleblower report', 'Report a concern confidentially.', '/complaint', 'Lodge a report'),
        ('shield', 'Investor complaint data', 'Complaint data for stock broker and depository participant.', '/investors/investor-complaint-data-stock-broker', 'View data'),
        ('book', 'Procedure for filing a complaint', 'How to file and find out the status of a complaint.', '/investors/procedure-for-filing-a-complaint-and-finding-out-status', 'Read the procedure'),
    ], 4), id='more')
    b += section('Frequently asked questions', faq(GRV_FAQ), id='faq')
    b += cta('Need help with your account?', 'Our support team is available Monday to Friday, 9 AM to 6 PM.')
    ld = [ldbc(cr), faq_ld(GRV_FAQ)]
    return page('grievance-redressal', 'Grievance Redressal | Indiabulls Securities',
                'Raise and track grievances with Indiabulls Securities. Understand the grievance redressal process and escalation matrix.', b, '/grievance-redressal', ld, scripts=JS)

# ---- feedback
FB_CATS = ['Account opening and KYC', 'Trading platforms and mobile app', 'Funds, payments and withdrawals', 'Charges and pricing', 'Statements and reports', 'Mutual funds and IPOs', 'Customer support', 'Website content', 'Other']

def feedback():
    cr = [('Home', '/'), ('Grievance redressal', '/grievance-redressal'), ('Feedback and suggestions', None)]
    form = ('<div class="ds-corp-fld"><span class="ds-corp-lab" id="fb-type-l">I want to share</span>' + chips('fb-type', [('Feedback', 'Feedback'), ('Query', 'Query')], 'Type of message') + '</div>'
            '<div class="ds-corp-g2">' + fld('fb-name', 'Name', 'Your name', auto='name', msg='Enter your name.') +
            fld('fb-email', 'Email', 'you@example.com', 'email', rule='email', auto='email', msg='Enter your email address.') + '</div>'
            '<div class="ds-corp-g2">' + fld('fb-mob', 'Mobile number', '10-digit mobile number', 'tel', rule='mobile', pre='+91', auto='tel-national', inputmode='numeric', msg='Enter your mobile number.') +
            sel('fb-cat', 'Category', FB_CATS, msg='Select a category.', ph='Select a category') + '</div>' +
            area('fb-msg', 'Your feedback or query', 'Write your feedback', maxlen=3000, minlen=10, rows=6, msg='Write your feedback or query.') +
            check('fb-consent', 'By sharing my contact details, I agree that Indiabulls and/or its group entities may contact me for product updates, surveys, or services.', 'Please agree to continue.'))
    f = form_wrap('fb-form', form, 'Submit', 'Thank you for your feedback', 'We have noted your message. All feedback received is responded to in a timely manner.')
    side = ('<div class="ds-card"><h3 class="ds-corp-h3">Other ways to reach us</h3>'
            f'{kv([("Customer service", tel("022-61446300")), ("Email", mail(MAIL)), ("Grievances", mail(GRV)), ("Hours", "Monday to Friday, 9 AM to 6 PM")], "ds-kv-1")}'
            f'<p class="ds-p" style="margin-top:16px">Have a complaint rather than feedback? Use the <a class="ds-a" href="{E(L("/grievance-redressal"))}">escalation matrix</a>.</p></div>')
    b = head('Feedback and suggestions',
             'Send us your valuable comments and suggestions as well as any queries about our products and services that you may have. All feedback received are fully responded in a timely manner.', cr)
    b += section('Share your feedback', f'<div class="ds-split2 ds-corp-fb"><div class="ds-card">{f}</div>{side}</div>', id='form')
    b += section('What happens next', steps([('You send it', 'Choose Feedback or Query, pick a category and write your message.'),
                                            ('We read it', 'Your message reaches the team for the category you picked.'),
                                            ('We reply', 'We respond using the email or mobile number you shared.')]), id='next')
    b += cta()
    return page('feedback-and-suggestions', 'Feedback and Suggestions | Indiabulls Securities',
                'Feel free to share your valuable feedback and suggestions with us. This will help us improve our services and develop a valuable product for you.', b, '/grievance-redressal', [ldbc(cr)], scripts=JS)

# ---- complaint / whistleblower
STATES = ['Andhra Pradesh', 'Arunachal Pradesh', 'Assam', 'Bihar', 'Chhattisgarh', 'Goa', 'Gujarat', 'Haryana', 'Himachal Pradesh', 'Jharkhand', 'Karnataka', 'Kerala', 'Madhya Pradesh', 'Maharashtra', 'Manipur', 'Meghalaya', 'Mizoram', 'Nagaland', 'Odisha', 'Punjab', 'Rajasthan', 'Sikkim', 'Tamil Nadu', 'Telangana', 'Tripura', 'Uttar Pradesh', 'Uttarakhand', 'West Bengal', 'Andaman and Nicobar Islands', 'Chandigarh', 'Dadra and Nagar Haveli and Daman and Diu', 'Delhi', 'Jammu and Kashmir', 'Ladakh', 'Lakshadweep', 'Puducherry']

def complaint():
    cr = [('Home', '/'), ('Whistleblower and complaints', None)]
    form = ('<div class="ds-corp-g2">' + fld('wb-first', 'First name', '', auto='given-name', msg='Enter your first name.') + fld('wb-last', 'Last name', '', auto='family-name', msg='Enter your last name.') + '</div>'
            '<div class="ds-corp-g2">' + fld('wb-email', 'Email address', 'yourname@indiabulls.com or @dhani.com', 'email', rule='email', auto='email', msg='Enter your email address.') +
            fld('wb-phone', 'Phone number', 'Enter 10-digit mobile number', 'tel', rule='mobile', pre='+91', auto='tel-national', inputmode='numeric', msg='Enter your phone number.') + '</div>'
            '<div class="ds-corp-g3">' + sel('wb-country', 'Country', ['India'], default='India', msg='Select your country.') + sel('wb-state', 'State', STATES, ph='Select State', msg='Select your state.') +
            fld('wb-city', 'City', 'City', auto='address-level2', msg='Enter your city.') + '</div>' +
            area('wb-desc', 'Please describe your issue or question below.', '', maxlen=3000, minlen=10, rows=7, msg='Describe your issue or question.') +
            check('wb-consent', 'I have read the policy &amp; hereby confirm that I am an employee of Dhani.', 'Please confirm to continue.'))
    f = form_wrap('wb-form', form, 'Lodge report', 'Your report is ready', 'Your report has been recorded in this browser. A confidential channel keeps the complainant’s identity protected.',
                  'This form works in your browser only. Nothing is sent from this page yet. * denotes required content.')
    b = head('Whistleblower and complaints',
             'A secure and confidential reporting system that lets stakeholders give suggestions on any practice, procedure or product and report any behaviour which is violative of the company’s policies.', cr)
    b += section('Whistleblower', '<div class="ds-split2"><div class="ds-card ds-corp-doc">'
                 '<p class="ds-p">Feedback from stakeholders helps organizations increase their efficiency and effectiveness. Likewise many a fraud can be averted and reputations protected if timely information is received and acted upon. A secure and confidential reporting system enables stakeholders to easily give their suggestions to the management on any practice, procedure or product and report any behaviour which is violative of the organization’s policies.</p>'
                 '<p class="ds-p">The whistleblower page will help complainant to raise complaint and not only acts as an effective internal control and early warning system to detect and check malpractices but also helps us to create a non-threatening environment in which anyone who perceives any activity detrimental to its interests feels free to report it.</p>'
                 '<p class="ds-p">It helps stakeholders interact with the designated authority of their organization in a simple and secure manner while maintaining complete confidentiality. To communicate concerns simply click on Lodge Report and enter the organization code communicated by the organization. In order to lodge complaint, please go to “Lodge Complaint option”.</p></div>'
                 '<div class="ds-card"><h3 class="ds-corp-h3">Are you an investor with a complaint?</h3><p class="ds-p">The report form below is for Dhani employees. If you are a customer or investor, use the grievance route.</p>'
                 f'<p style="margin:12px 0 0"><a class="ds-link ds-arrow" href="{E(L("/grievance-redressal"))}">Grievance redressal</a></p>'
                 f'<p style="margin:0"><a class="ds-link ds-arrow" href="{E(L("/filing-complaints-on-scores"))}">File on SCORES</a></p></div></div>', id='whistleblower')
    b += section('Lodge a report', f'<div class="ds-card ds-corp-wide">{f}</div><p class="ds-note">** Kindly refer the Whistle Blower Policy under the Group Sites section.</p>', id='lodge')
    b += section('How a complaint is handled', steps([
        ('Contact the Grievance Cell', f'Email {GRV} (securities and commodities). Working hours are Monday to Friday, 9 AM to 6 PM, excluding trading holidays.'),
        ('Escalate if unresolved', 'Move up the matrix: Customer Care, Head of Customer Care, Compliance Officer, then the Whole Time Director.'),
        ('Approach the regulator', 'Still not satisfied? File on SEBI SCORES, with the exchange, or with the depository. Quote your Service Ticket or Complaint Ref No.'),
    ]) + f'<p style="margin:12px 0 0"><a class="ds-link ds-arrow" href="{E(L("/investors/procedure-for-filing-a-complaint-and-finding-out-status"))}">Procedure for filing a complaint and finding out status</a></p>', id='status',
        lede='Where to look for the status of an investor complaint.')
    b += cta()
    return page('complaint', 'Investor Complaints | Indiabulls Securities',
                'File a complaint or view investor complaint data for Indiabulls Securities. Access the complaint process and status.', b, '/complaint', [ldbc(cr)], scripts=JS)

# ---- SCORES guide
SC_FAQ = [
    ('What is SCORES?', 'SCORES is SEBI’s online portal for investor complaints. You can register on it and file complaints against listed companies and SEBI-registered intermediaries.'),
    ('What do I need to file a complaint?', 'Mandatory details for filing complaints on SCORES: name, PAN, address, mobile number and email ID.'),
    ('What are the benefits?', 'Effective communication and speedy redressal of grievances.'),
    ('Should I contact Indiabulls Securities first?', 'Yes. Approach the intermediary against whom you have a grievance first. If you are not satisfied with the response, you may approach SEBI or other regulatory bodies.'),
    ('What is the SMARTODR portal?', 'It is the online dispute resolution portal for the securities market at smartodr.in. The live page asks you to register on SCORES or SMARTODR before filing.'),
]
def scores():
    cr = [('Home', '/'), ('Filing complaints on SCORES', None)]
    b = head('Filing of complaints through SEBI’s online portal ‘SCORES’ and ‘SMARTODR’ portal: easy and quick',
             'Register on the SCORES or SMARTODR portal, keep your details ready, and file your complaint online.', cr,
             f'<div class="ds-corp-quick"><a class="ds-btn ds-btn-p" href="{SEBI_SCORES}" rel="noopener">Open SCORES</a><a class="ds-btn ds-btn-s" href="{ODR}" rel="noopener">Open SMARTODR</a></div>')
    st = steps([('Register on SCORES / SMARTODR portal', 'Create your account on the SEBI SCORES portal or on the SMARTODR portal.'),
                ('Keep the mandatory details ready', 'Name, PAN, address, mobile number and email ID are mandatory for filing a complaint on SCORES.'),
                ('File your complaint', 'Describe your complaint against the intermediary or company, and quote your Service Ticket or Complaint Ref No.'),
                ('Follow it up', 'Use the portal to communicate and follow the status of your complaint until it is resolved.')])
    b += section('Step by step', st + '<p class="ds-note">Steps 1 and 2 are from the live page. Steps 3 and 4 are drafted from the escalation guidance on the grievance page.</p>', id='steps')
    chk = ''.join(f'<li><label class="ds-corp-chk"><input type="checkbox" data-chk="sc"><span class="ds-corp-box" aria-hidden="true"></span><span>{t}</span></label></li>' for t in
                  ['Name', 'PAN', 'Address', 'Mobile number', 'Email ID', 'Service Ticket or Complaint Ref No. from the intermediary'])
    b += section('Before you file', f'<div class="ds-card"><ul class="ds-corp-cl">{chk}</ul><p class="ds-corp-prog" id="sc-prog" role="status" aria-live="polite">0 of 6 ready</p>'
                 '<div class="ds-bar" aria-hidden="true"><i id="sc-bar" style="width:0"></i></div></div>', id='ready',
                 lede='Tick what you have. This list is only for you and is not saved.')
    b += section('Benefits', feat_grid([('bolt', 'Effective communication', 'Talk to the regulator and the intermediary through one portal.', None, None),
                                         ('trend', 'Speedy redressal of grievances', 'A single place to file and follow your complaint.', None, None)], 2), id='benefits')
    b += section('Links', '<div class="ds-grid ds-grid-2">'
                 f'<a class="ds-card ds-feat" href="{SEBI_SCORES}" rel="noopener"><h3>SEBI SCORES</h3><p>scores.sebi.gov.in</p><span class="ds-go">Open portal</span></a>'
                 f'<a class="ds-card ds-feat" href="{ODR}" rel="noopener"><h3>SMARTODR portal</h3><p>smartodr.in/login</p><span class="ds-go">Open portal</span></a></div>', id='links')
    b += section('Other routes', feat_grid([('bell', 'Grievance redressal', 'Our escalation matrix, step by step.', '/grievance-redressal', 'View matrix'),
                                             ('book', 'Procedure for filing a complaint', 'How to file and find out the status.', '/investors/procedure-for-filing-a-complaint-and-finding-out-status', 'Read more'),
                                             ('doc', 'Investor complaint data', 'Stock broker and depository participant data.', '/investors/investor-complaint-data-stock-broker', 'View data')], 3), id='routes')
    b += section('Frequently asked questions', faq(SC_FAQ), id='faq')
    b += cta()
    return page('filing-complaints-on-scores', 'Filing Complaints on SCORES',
                'Learn how to file investor complaints on SEBI’s SCORES platform, with step-by-step guidance from Indiabulls Securities.', b, '/filing-complaints-on-scores', [ldbc(cr), faq_ld(SC_FAQ)], scripts=JS)

# ---- account closure
AC_FAQ = [
    ('Where is the Close Account option?', 'As per SEBI guidelines, the Close Account option is available in the mobile app under Profile, then Account Details.'),
    ('How long does account closure take?', 'The request is reviewed by the team and cross-referenced with internal policies and SEBI guidelines. This could take 24-72 hours.'),
    ('What happens to my accounts?', 'When you opt for account closure, the trading account and all of your Demat accounts are permanently closed.'),
    ('Why would my request be rejected?', 'The request is rejected if there is any debit balance, open positions or holdings in the Demat account.'),
    ('Can I trade again after closing?', 'If you wish to trade through Indiabulls Securities in the future, you will have to do a fresh KYC and a new trading and Demat account will be opened.'),
    ('Can I submit the request twice?', 'No. While a request is being reviewed, a second request shows an error message.'),
]
def closure():
    cr = [('Home', '/'), ('Account closure', None)]
    b = head('Account closure for Indiabulls Securities',
             'Close or delete your trading and Demat account from the mobile app. As per SEBI guidelines, the Close Account option is in Profile, under Account Details.', cr,
             f'<div class="ds-corp-quick"><a class="ds-btn ds-btn-p" href="{E(L("/download-forms"))}">Download forms</a><a class="ds-btn ds-btn-s" href="{E(L("/support"))}">Talk to support</a></div>')
    shots = [IMG + '/account-closure/image1.png', IMG + '/account-closure/img2.jpg', IMG + '/account-closure/img3.jpg', IMG + '/account-closure/img4.jpg']
    def shot(i, alt): return f'<img class="ds-corp-shot" src="{shots[i]}" alt="{alt}" width="300" height="400" loading="lazy" decoding="async">'
    stp = vstep([
        ('Open Close Account in the app', '<p class="ds-p">As per SEBI guidelines, the Close Account option is available in the mobile app in the Profile &gt; Account Details section.</p>' + shot(0, 'App screen showing the Close Account option under Profile, Account Details'), None),
        ('Check the confirmation page', '<p class="ds-p">Upon clicking on the Close Account option, a confirmation page will come which will show a list of all the Demat accounts that will be closed. You can also fill the reason for closing the account, but this is optional.</p>' + shot(1, 'Confirmation screen listing the Demat accounts to be closed'), None),
        ('Confirm and close account', '<p class="ds-p">Once you click the Confirm &amp; Close Account button, a request for account closure will be submitted and a success message will be shown to you.</p>' + shot(2, 'Success message after the account closure request'), None),
        ('Wait for the review', '<p class="ds-p">The request is reviewed by the team and cross-referenced with all the internal policies (below) and SEBI guidelines. The trading account and all the linked Demat accounts will be closed if all the policies and guidelines are passed. This could take <b>24-72 hours</b>. In the meantime, if you try to request account closure again, an error message will be shown.</p>' + shot(3, 'Screen showing a pending account closure request'), None),
    ])
    b += section('How to close your account', stp, id='process', lede='Four steps in the Indiabulls Securities mobile app.')
    chk = ''.join(f'<li><label class="ds-corp-chk"><input type="checkbox" data-chk="ac"><span class="ds-corp-box" aria-hidden="true"></span><span>{t}</span></label></li>' for t in
                  ['I have no debit balance in my account', 'I have no open positions', 'I have no holdings in my Demat account', 'I understand my trading account and all linked Demat accounts will be permanently closed',
                   'I understand I must complete a fresh KYC to open a new account later'])
    b += section('Before you apply', f'<div class="ds-split2"><div class="ds-card"><ul class="ds-corp-cl">{chk}</ul><p class="ds-corp-prog" id="ac-prog" role="status" aria-live="polite">0 of 5 confirmed</p>'
                 '<div class="ds-bar" aria-hidden="true"><i id="ac-bar" style="width:0"></i></div></div>'
                 '<div class="ds-card"><h3 class="ds-corp-h3">Guidelines for account closure</h3><ul class="ds-list">'
                 '<li>When you opt for account closure, the trading account and all of the Demat accounts will be permanently closed.</li>'
                 '<li>If you wish to trade through Indiabulls Securities again in the future, you will have to do a fresh KYC, and a new trading and Demat account will be opened.</li>'
                 '<li>An account closure request will be rejected if there is any debit balance, open positions or holdings in the Demat account.</li></ul></div></div>', id='requirements',
                 lede='Tick each item that applies to you. The list is a self-check and is not saved.')
    b += section('Forms and downloads', feat_grid([
        ('doc', 'Download forms', 'KYC, PAN, FATCA, nominee and other account forms from the forms library.', '/download-forms', 'Open forms library'),
        ('users', 'Account deletion', 'Request deletion of your account data, from the live site.', '/account-deletion', 'Open account deletion'),
        ('headset', 'Support', 'Ask a question about closing your account.', '/support', 'Contact support'),
    ], 3), id='forms')
    b += section('Frequently asked questions', faq(AC_FAQ), id='faq')
    b += band('Not ready to close?', 'Pause trading, review your charges, or ask support. Plans start at ₹0 account opening.', ('See pricing', '/pricing'), ('Talk to support', '/support'))
    return page('account-closure', 'Account Closure - Close Your Account',
                'Learn how to close your Indiabulls Securities trading and demat account, including the process and the forms required.', b, '/account-closure', [ldbc(cr), faq_ld(AC_FAQ)], scripts=JS)

# ================================================================== FAQ HUB
def faq_cats():
    cats = []
    for x in D.FAQ:
        if x['cat'] not in cats: cats.append(x['cat'])
    return cats

def faq_hub():
    cr = [('Home', '/'), ('Frequently asked questions', None)]
    n = len(D.FAQ)
    cats = faq_cats()
    ch = chips('fq-cat', [('all', f'All ({n})')] + [(slug_(c), f'{c} ({sum(1 for x in D.FAQ if x["cat"] == c)})') for c in cats], 'FAQ categories')
    items = ''
    for i, x in enumerate(D.FAQ, 1):
        items += (f'<details class="ds-acc" id="faq-{i}" data-cat="{slug_(x["cat"])}">'
                  f'<summary><span class="ds-corp-q"><span>{E(x["q"])}</span><small>{E(x["cat"])}</small></span></summary>'
                  f'<div class="ds-body ds-corp-ans">{fixhref(x["a"])}<p class="ds-corp-ql"><button type="button" class="ds-corp-lnk" data-copy-faq="faq-{i}">Copy link to this question</button></p></div></details>')
    toolbar = (f'<div class="ds-toolbar"><div class="ds-search"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg>'
               f'<input id="fq-q" type="search" placeholder="Search {n} questions" aria-label="Search frequently asked questions" autocomplete="off"></div>'
               f'<p class="ds-note ds-corp-count" id="fq-count" role="status" aria-live="polite" style="margin:0">Showing {min(12, n)} of {n} questions</p></div>')
    empty = (f'<div class="ds-card ds-corp-empty" id="fq-empty" hidden><h3 class="ds-corp-h3">No questions match “<span id="fq-term"></span>”</h3>'
             f'<p class="ds-p">Try fewer or different words, or pick another category. You can also ask us directly.</p>'
             f'<div class="ds-corp-quick"><button type="button" class="ds-btn ds-btn-s" id="fq-clear">Clear search</button><a class="ds-btn ds-btn-p" href="{E(L("/support"))}">Contact support</a></div></div>')
    hub = (f'{toolbar}<div class="ds-corp-chiprow">{ch}</div><div class="ds-faq ds-corp-faqlist" id="fq-list">{items}</div>{empty}'
           f'<p class="ds-corp-more"><button type="button" class="ds-btn ds-btn-s" id="fq-more" hidden>Show all questions</button></p>')
    b = head('Frequently asked questions', 'Get all the information and answers related to account opening, login troubles, trading terminals, funds, KYC and more.', cr)
    b += section('Search all questions', hub, id='hub')
    b += section('Still need help?', feat_grid([
        ('headset', 'Contact support', f'Call {PH} or email {MAIL}, Monday to Friday, 9 AM to 6 PM.', '/support', 'Open support'),
        ('book', 'Knowledge base', 'Searchable help articles with screenshots.', KB, 'Open knowledge base'),
        ('doc', 'Download forms', 'KYC, PAN, FATCA and nominee forms.', '/download-forms', 'Open forms'),
        ('bell', 'Grievance redressal', 'Escalate an unresolved complaint.', '/grievance-redressal', 'View matrix'),
    ], 4), id='help')
    b += cta()
    ld = [ldbc(cr), {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': x['q'], 'acceptedAnswer': {'@type': 'Answer', 'text': x['t']}} for x in D.FAQ]}]
    return page('frequently-asked-questions', 'Indiabulls Securities FAQs: Answers to Your Trading Queries',
                'Find answers to frequently asked questions about Indiabulls Securities services, account setup, trading, demat, and login issues for a seamless investing experience.',
                b, '/frequently-asked-questions', ld, scripts=JS)

# ================================================================== SUPPORT
SUP_FAQ = [
    ('Can I speak to a real agent directly?', 'Yes.'),
    ('How to connect with the Call and Trade team?', 'Dial 022-71907190 for ‘Dial N Trade assistance.’'),
    ('How to share feedback with the Indiabulls Securities Limited team?', f'Use the feedback option in the app (side menu), or email your feedback to {MAIL}.'),
    ('What is the email address to contact Customer Service?', f'{MAIL}. They respond quickly, but response times may increase during high volume periods.'),
    ('Are there any charges to call customer care?', 'There are no charges from Indiabulls Securities Limited. However, your mobile service provider’s standard call charges will apply. Calls are available Monday to Friday (except trading holidays).'),
    ('How to reach the Indiabulls Securities Limited support team?', f'You can contact the support team via email at {MAIL} or by phone on {PH}.'),
]
TOPICS = [
    ('Trading issues', 'Order stuck, margin mismatch, execution delay', 'chart', 'technical-assistance'),
    ('Account help', 'Password reset, nominee update, login issues', 'users', 'trouble-logging-in'),
    ('Fund issues', 'UPI failure, delayed fund credit, withdrawal problems', 'wallet', 'withdrawal-of-funds'),
    ('Statements', 'P&amp;L, contract notes, reports', 'doc', 'all'),
    ('Compliance', 'KYC revalidation, Aadhaar-PAN linking, FATCA declaration', 'shield', 'kyc-support-guide'),
]

def support():
    cr = [('Home', '/'), ('Support', None)]
    h = head('Expert support, always by your side', 'Fast, reliable assistance and resources for smooth trading and account management.', cr,
             f'<div class="ds-corp-quick"><a class="ds-btn ds-btn-p" href="{PH_TEL}">Call {PH}</a><a class="ds-btn ds-btn-s" href="#ticket">Raise a ticket</a>'
             f'<a class="ds-btn ds-btn-s" href="{E(L("/frequently-asked-questions"))}">Browse FAQs</a></div>')
    b = h
    ch = [('Email', '9 AM – 6 PM', MAIL, 'mail', f'mailto:{MAIL}', 'Email us', MAIL), ('Phone', '9 AM – 6 PM', f'Toll-free: {PH}', 'phone', PH_TEL, 'Call now', PH),
          ('Ticket', '24x7', 'Get status via email', 'bell', '#ticket', 'Raise a ticket', None)]
    cards = ''
    for t, hrs, v, ic, href, lab, cp in ch:
        ic_ = {'mail': 'doc'}.get(ic, ic)
        cards += (f'<div class="ds-card ds-corp-chan"><span class="ds-ico">{ico(ic_)}</span><div class="ds-corp-chh"><h3>{t}</h3><span class="ds-tag">{hrs}</span></div>'
                  f'<p class="ds-p">{v}</p><div class="ds-corp-chb"><a class="ds-btn ds-btn-s" href="{href}">{lab}</a>'
                  + (f'<button type="button" class="ds-btn ds-btn-s" data-copy="{cp}" aria-label="Copy {cp}">Copy</button>' if cp else '') + '</div></div>')
    b += section('Support channels', f'<div class="ds-grid ds-grid-3">{cards}</div>'
                 + gtable('Support hours', ['Channel', 'Days', 'Hours'], [['Email', 'Monday to Friday', '9 AM – 6 PM'], ['Phone', 'Monday to Friday', '9 AM – 6 PM'], ['Ticket', 'Every day', '24x7, status by email']], 'ds-corp-hrs')
                 + '<p class="ds-note">Phone support is available Monday to Friday, except trading holidays. Source: indiabullssecurities.com/support.</p>', id='channels')
    tp = '<div class="ds-grid ds-grid-3">' + ''.join(
        f'<a class="ds-card ds-feat" href="{E(L("/frequently-asked-questions"))}#c={c}">{icobox(ic)}<h3>{t}</h3><p>{d}</p><span class="ds-go">See answers</span></a>' for t, d, ic, c in TOPICS) + '</div>'
    b += section('Key support topics', tp, id='topics', lede='Clear answers, zero confusion. Each topic opens the matching help category.')
    esc = vstep([('Customer Care', f'<p class="ds-p">Ms. Diksha Singh, {tel("022-61446300")}, {mail(MAIL)}</p>', None),
                 ('Head of Customer Care', f'<p class="ds-p">Mr. Hitesh Gohil, {tel("022-61446363")}, {mail("ISLheadcustomercare@indiabulls.com")}</p>', None),
                 ('Grievance Cell and compliance', f'<p class="ds-p">{mail(GRV)}. Compliance officers and the Whole Time Director are listed in the full matrix.</p>', None)])
    b += section('Not resolved? Escalate', esc + f'<p style="margin:12px 0 0"><a class="ds-link ds-arrow" href="{E(L("/grievance-redressal"))}">Full escalation matrix</a></p>', id='escalate')
    b += section('Our support philosophy: investors first', '<p class="ds-p" style="margin-bottom:16px">In a fast-paced market, every second matters. We offer responsive, reliable and secure help through:</p>' + feat_grid([
        ('monitor', 'Platform walkthroughs', 'Help finding your way around web, EXE and app.', None, None),
        ('wallet', 'Payment or withdrawal issues', 'Help when a payment or withdrawal does not go through.', None, None),
        ('doc', 'KYC and document updates', 'Help with KYC and document changes.', None, None),
        ('swap', 'Trade reconciliation', 'Help matching trades with your records.', None, None),
        ('book', 'Tax statements and contract notes', 'Help with statements and contract notes.', None, None),
        ('bolt', 'Technical glitches (web, EXE or app)', 'Help when a platform misbehaves.', None, None),
    ], 3), id='philosophy')
    b += section('Self-help resources', feat_grid([
        ('book', 'Knowledge base', 'Searchable help articles with screenshots.', KB, 'Open knowledge base'),
        ('yt', 'Video guides', 'Step-by-step tutorials on the Indiabulls Securities YouTube channel.', 'https://www.youtube.com/@Indiabullssec', 'Watch videos'),
        ('doc', 'Download center', 'KYC, PAN, FATCA, nominee forms.', '/download-forms', 'Open forms'),
        ('search', 'Smart search', 'Find help instantly with keyword lookup.', '/frequently-asked-questions', 'Search FAQs'),
    ], 4), id='self-help', lede='Access guides, forms and tutorials instantly.')
    form = ('<div class="ds-corp-g2">' + fld('tk-name', 'Name', 'Your name', auto='name', msg='Enter your name.') + fld('tk-email', 'Email', 'you@example.com', 'email', rule='email', auto='email', msg='Enter your email address.') + '</div>'
            '<div class="ds-corp-g2">' + fld('tk-mob', 'Mobile number', '10-digit mobile number', 'tel', rule='mobile', pre='+91', auto='tel-national', inputmode='numeric', msg='Enter your mobile number.') +
            sel('tk-topic', 'Topic', ['Trading issues', 'Account help', 'Fund issues', 'Statements', 'Compliance', 'Other'], msg='Select a topic.', ph='Select a topic') + '</div>' +
            fld('tk-ref', 'Client ID or order number', 'If you have one', req=False, maxlen=40) +
            area('tk-msg', 'How can we help?', 'Describe the problem in a few lines', maxlen=1000, minlen=10, rows=5, msg='Tell us how we can help.') +
            check('tk-consent', 'I agree that Indiabulls Securities may contact me about this request.', 'Please agree to continue.'))
    f = form_wrap('tk-form', form, 'Submit request', 'Request noted', 'We will send updates on your request by email. Tickets are open 24x7; phone support runs Monday to Friday, 9 AM to 6 PM.')
    b += section('Raise a ticket', f'<div class="ds-split2"><div class="ds-card">{f}</div>'
                 f'<div class="ds-card"><h3 class="ds-corp-h3">Tickets: 24x7</h3><p class="ds-p">Send the details once and get status updates by email. Add your client ID or order number to speed things up.</p>'
                 f'{kv([("Phone", tel("022-61446300")), ("Dial N Trade", tel("022-71907190")), ("Email", mail(MAIL))], "ds-kv-1")}</div></div>', id='ticket')
    addr = ('<div class="ds-grid ds-grid-3">'
            '<div class="ds-card"><h3 class="ds-corp-h3">Customer care, Mumbai</h3><p class="ds-p">One International Centre (formerly IFC), Tower 1, 4th Floor, Plot No. 612-613, Elphinstone Mills Compound, Senapati Bapat Marg, Mumbai, Maharashtra</p></div>'
            '<div class="ds-card"><h3 class="ds-corp-h3">Correspondence office, Gurugram</h3><p class="ds-p">Plot no. 108, 5th Floor, IT Park, Udyog Vihar, Phase - I, Gurugram - 122016, Haryana.</p></div>'
            '<div class="ds-card"><h3 class="ds-corp-h3">Registered office, New Delhi</h3><p class="ds-p">A-2, First Floor, Kirti Nagar, New Delhi - 110015.<br>Tel: 011-41052775<br>Fax: 011-42137986</p></div></div>')
    b += section('Offices', addr, id='offices')
    b += section('Frequently asked questions', faq(SUP_FAQ) + f'<p style="margin:12px 0 0"><a class="ds-link ds-arrow" href="{E(L("/frequently-asked-questions"))}">All {len(D.FAQ)} help questions</a></p>', id='faq')
    b += cta('Ready to start trading?', 'Open a free Demat account. Our team is here to help you at every step.')
    return page('support', 'Customer Support & Help | Indiabulls Securities',
                'Get help with your Indiabulls Securities account, trading and payments. Find answers and reach customer support.', b, '/support', [ldbc(cr), faq_ld(SUP_FAQ)], scripts=JS)

# ================================================================== SITEMAP
GROUP_OF = [('/blog/', 'Blog articles'), ('/calculators/', 'Calculators'), ('/investors/', 'Investor Relations'), ('/stock/', 'Stocks'), ('/mutual-fund/', 'Popular Mutual Funds'),
            ('/indices/', 'Market Indices'), ('/ipo/', 'IPOs'), ('/etf/', 'Markets & Trading'), ('/about-us/', 'Company')]
EXTRA_COMPANY = [('Partner with us', '/partner'), ('Authors', '/authors'), ('Sitemap', '/sitemap')]
SM_ICON = {'Markets & Trading': 'chart', 'Products & Platforms': 'monitor', 'Tools & Screeners': 'search', 'Calculators': 'calc', 'Company': 'users', 'Support & Help': 'headset',
           'Legal & Policies': 'doc', 'Investor Relations': 'book', 'Download Our App': 'phone', 'Stocks': 'trend', 'Market Indices': 'pie', 'Popular Mutual Funds': 'layers'}

def pretty(p):
    s = p.rstrip('/').split('/')[-1].replace('-', ' ').replace('&amp;', '&')
    return s[:1].upper() + s[1:]

def sitemap():
    import menu as M
    cr = [('Home', '/'), ('Sitemap', None)]
    groups = [dict(title=g['title'], hub=g['hub'], links=[tuple(x) for x in g['links']]) for g in D.SITEMAP]
    gm = {g['title']: g for g in groups}
    gm['Company']['links'] += [x for x in EXTRA_COMPANY]
    def path_of(h):
        return re.sub(r'^https?://(?:www\.)?indiabullssecurities\.com', '', h) or '/'
    seen = {path_of(h) for g in groups for _, h in g['links']} | {g['hub'] for g in groups if g['hub']}
    # pages in the menu and pages built here (all modules) that the live sitemap does not list
    cand = []
    for m in M.MENU:
        if m['kind'] == 'link': cand.append((m['label'], m['path']))
        else:
            for _, its in m['cols']:
                for t, p, d in its: cand.append((t, p))
    for p, r in shell.REG.items(): cand.append((r['label'] or pretty(p), p))
    for p in shell.LOCAL: cand.append((None, p))
    extra = {}
    for t, p in cand:
        if p in seen or p in ('/',) or p.startswith('/#'): continue
        seen.add(p)
        gname = next((g for pre, g in GROUP_OF if p.startswith(pre)), 'More pages')
        reg_ = shell.REG.get(p)
        lab = t or (reg_['label'] if reg_ and reg_['label'] else pretty(p))
        extra.setdefault(gname, []).append((lab, p))
    for gname, ls in extra.items():
        if gname in gm: gm[gname]['links'] += ls
        else:
            ng = dict(title=gname, hub='/blog' if gname == 'Blog articles' else None, links=ls); groups.append(ng); gm[gname] = ng
    total = sum(len(g['links']) for g in groups)
    built = sum(1 for g in groups for _, h in g['links'] if shell.LOCAL.get(path_of(h)))
    big = lambda g: len(g['links']) > 12
    ids = {g['title']: 'sm-' + slug_(g['title']) for g in groups}
    jump = chips('sm-grp', [('all', 'All groups')] + [(ids[g['title']], g['title']) for g in groups], 'Sitemap groups')
    toolbar = (f'<div class="ds-toolbar"><div class="ds-search"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg>'
               f'<input id="sm-q" type="search" placeholder="Find a page in the sitemap" aria-label="Find a page in the sitemap" autocomplete="off"></div>'
               f'<p class="ds-note" id="sm-count" role="status" aria-live="polite" style="margin:0">{total} pages</p></div>')
    body = ''
    for g in groups:
        def li(lab, h):
            href = L(h) if h.startswith('/') else h
            ext = ' rel="noopener"' if href.startswith('http') else ''
            return f'<li data-t="{E(lab.lower())}"><a href="{E(href)}"{ext}>{E(lab, quote=False)}</a></li>'
        lis = ''.join(li(l, h) for l, h in g['links'])
        hub = f'<a class="ds-link ds-arrow" href="{E(L(g["hub"]))}">View all</a>' if g['hub'] else ''
        ic = icobox(SM_ICON.get(g['title'], 'layers'))
        inner = f'<ul class="ds-corp-sml{" ds-corp-smc" if big(g) else ""}">{lis}</ul>'
        if len(g['links']) > 40:
            inner = (f'<details class="ds-corp-more-d"><summary class="ds-link">Show all {len(g["links"])} links</summary>{inner}</details>')
        body += (f'<section class="ds-card ds-corp-smg{" ds-corp-smw" if big(g) else ""}" id="{ids[g["title"]]}" data-group="{ids[g["title"]]}"><div class="ds-corp-smh">{ic}<h3>{E(g["title"], quote=False)}</h3>'
                 f'<span class="ds-tag">{len(g["links"])}</span></div>{inner}{hub}</section>')
    body = (f'{toolbar}<div class="ds-corp-chiprow">{jump}</div><div class="ds-corp-smgrid" id="sm-grid">{body}</div>'
            '<div class="ds-card ds-corp-empty" id="sm-empty" hidden><h3 class="ds-corp-h3">No pages match your search</h3><p class="ds-p">Try a shorter word, or clear the search.</p></div>')
    h = head('Sitemap', f'Browse every page on Indiabulls Securities: trading segments, calculators, products, investor relations, legal policies and support, all in one place. {total} links in {len(groups)} groups.', cr)
    b = h + section('All pages', body, id='all') + (f'<p class="ds-note">Built from this site’s page list and the live sitemap, {SNAP}. {built} pages are on this site; the rest open on indiabullssecurities.com.</p>')
    b += cta()
    return page('sitemap', 'Sitemap | Indiabulls Securities', 'Browse every page on Indiabulls Securities: trading segments, calculators, products, investor relations, legal policies and support, all in one place.',
                b, '/sitemap', [ldbc(cr)], scripts=JS)

# ================================================================== registration
reg('/about-us/overview', 'about-overview.html', about_overview, 'About us', 'Company overview, registrations and offices', 'Company')
reg('/about-us/management-team', 'about-management-team.html', about_management, 'Management team', 'Leadership team of Indiabulls Securities', 'Company')
reg('/about-us/board-of-directors', 'about-board-of-directors.html', about_board, 'Board of directors', 'Directors and their committee roles', 'Company')
reg('/about-us/board-and-board-committees', 'about-board-committees.html', about_committees, 'Board and board committees', 'Audit, nomination and CSR committees', 'Company')
reg('/terms-and-conditions', 'terms-and-conditions.html', terms, 'Terms and conditions', 'Terms for using our services', 'Pages', 'legal tnc')
reg('/privacy-policy', 'privacy-policy.html', privacy, 'Privacy policy', 'How we handle your personal information', 'Pages', 'legal data')
reg('/disclaimer', 'disclaimer.html', disclaimer, 'Disclaimer', 'Website, research and services disclaimer', 'Pages', 'legal')
reg('/cookie-policy', 'cookie-policy.html', cookie, 'Cookie policy', 'Cookies and your preferences', 'Pages', 'legal cookies consent')
reg('/ib-rewards-terms-and-conditions', 'ib-rewards-terms.html', rewards, 'IB Rewards terms and conditions', 'Rewards programme terms', 'Pages', 'legal referral free stock')
reg('/grievance-redressal', 'grievance-redressal.html', grievance, 'Grievance redressal', 'Escalation matrix and complaint routes', 'Investors', 'complaint escalation sebi')
reg('/grievance-redressal/feedback-and-suggestions', 'feedback-and-suggestions.html', feedback, 'Feedback and suggestions', 'Share feedback or a query', 'Pages', 'contact')
reg('/complaint', 'complaint.html', complaint, 'Whistleblower and complaints', 'Lodge a confidential report', 'Investors', 'whistleblower complaint')
reg('/filing-complaints-on-scores', 'filing-complaints-on-scores.html', scores, 'Filing complaints on SCORES', 'Step-by-step SEBI SCORES guide', 'Investors', 'sebi scores odr complaint')
reg('/account-closure', 'account-closure.html', closure, 'Account closure', 'How to close your account', 'Pages', 'close delete demat account')
reg('/frequently-asked-questions', 'frequently-asked-questions.html', faq_hub, 'Frequently asked questions', 'Search all help questions', 'Pages', 'faq help kyc login')
reg('/support', 'support.html', support, 'Support', 'Contact channels, hours and help topics', 'Pages', 'help contact customer care ticket')
reg('/sitemap', 'sitemap.html', sitemap, 'Sitemap', 'Every page on the site', 'Pages', 'all pages links')
