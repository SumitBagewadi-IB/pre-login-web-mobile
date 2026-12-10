"""Sitemap data-loop page registrations for stocks, schemes, IPOs and indices."""
import glob, json, os, re
from shell import *
from pages_c import mf_scheme, ipo_detail, index_detail

HERE=os.path.dirname(os.path.abspath(__file__))
REC=os.path.join(os.path.dirname(HERE),'raw','records')

def slug_file(prefix,slug):
    slug=re.sub(r'[^a-z0-9]+','-',slug.lower()).strip('-')
    return f'{prefix}-{slug}.html'

def stock_page(d):
    slug=d.get('slug','')
    name=d.get('name') or slug.replace('-',' ').title()
    desc=d.get('description') or f'View {name} price, fundamentals, charts, news and F&O data.'
    logo=d.get('logo','')
    logo_html=f'<img src="{E(logo)}" alt="{E(name)} logo" width="64" height="64" loading="eager">' if logo else '<span class="ds-corp-ic">'+re.sub(r'[^A-Za-z0-9]','',name)[:2].upper()+'</span>'
    head=(f'<header class="ds-hero"><ol class="ds-crumb" aria-label="Breadcrumb"><li><a href="{L("/")}">Home</a></li><li><a href="{L("/stock")}">Stocks</a></li><li aria-current="page">{E(name)}</li></ol>'
          f'<div style="margin-top:16px"><div class="ds-hd2">{logo_html}<h1 class="ds-h1">{E(name)}</h1></div><p class="ds-p">{E(desc)}</p></div></header>')
    main=(
        section('Market data', f'<div class="ds-card"><p class="ds-p">Live price, chart, fundamentals and shareholding data are not embedded in this frontend snapshot.</p></div><p class="ds-note">This is a record-ready template. Connect the stock quote, chart and fundamentals feed for live values.</p>', 'market-data')
        + section('Overview', feat_grid([('chart','Price and chart','Streaming price and historical chart.',ONBOARD,None),('doc','Fundamentals','Results, ratios and financial statements.',ONBOARD,None),('layers','Futures and options','Option chain and derivatives data.', '/derivative-trading',None)],3), 'overview')
        + section('Events and news', f'<p class="ds-p">Corporate actions and market news for {E(name)} will appear here from the live feed.</p><div class="ds-actions"><a class="ds-btn ds-btn-p" href="{ONBOARD}">Open account</a></div>')
        + section('Frequently asked questions', faq([('How do I trade this stock?',f'Open a Demat and trading account with Indiabulls Securities, complete KYC and place an order for {E(name)}.'),('Where can I see live prices?', 'Live prices require the stock market data feed. This static preview deliberately does not invent a price.')]))
    )
    stock_rail=('<aside class="ds-rail" aria-label="Open an account">'+lead_card("stock-detail","Start trading with Indiabulls","Open a free Demat account in minutes.",uid="stock-detail-rail")+'</aside>')
    body=head+f'<div class="ds-detail"><div>{main}</div>{stock_rail}</div>'
    ld=[{'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'Home','item':SITE+'/'},{'@type':'ListItem','position':2,'name':'Stocks','item':SITE+'/stock'},{'@type':'ListItem','position':3,'name':name,'item':SITE+'/stock/'+slug}]}]
    return page('stock-'+slug,f'{name}: Share Price, Fundamentals, News & F&O | Indiabulls Securities',desc,body,'/stock',ld,path='/stock/'+slug)

def safe_mf(d):
    def ensure(k,v):
        if k not in d:d[k]=v
    ensure('rank',''); ensure('rating',''); ensure('nav_date',''); ensure('nav',''); ensure('aum',''); ensure('expense',''); ensure('risk','Unknown')
    ensure('details',{}); ensure('returns',[{'period':'1 Year','ret':0,'vs':0,'rank':''},{'period':'3 Year','ret':0,'vs':0,'rank':''},{'period':'5 Year','ret':0,'vs':0,'rank':''},{'period':'Since Launch','ret':0,'vs':0,'rank':''}])
    ensure('pros',[]); ensure('cons',[]); ensure('holdings',[]); ensure('objective','Read the scheme documents for the investment objective.')
    ensure('exit',{'Exit Load':'Check the scheme documents','Tax implications':'Tax rules change. Check with your tax adviser.'})
    ensure('manager',{'name':'Fund management details','bio':'Read the scheme documents for fund-management details.'}); ensure('similar',[]); ensure('faq',[])
    for k,v in [('Min SIP Amount','₹100'),('Min Additional Inv.','₹100'),('SIP Allowed','Yes'),('Plan Type','Growth'),('Plan Option','Growth'),('ISIN','')]: d['details'].setdefault(k,v)
    d.setdefault('name',d.get('slug','Mutual fund').replace('-',' ').title()); d.setdefault('category','Mutual fund')
    d.setdefault('slug',d['name'].lower().replace(' ','-'))
    return d

def mf_wrapper(d):
    try: return mf_scheme(safe_mf(d))
    except Exception:
        name=d.get('name',d.get('slug','Mutual fund').replace('-',' ').title()); slug=d.get('slug','mutual-fund')
        body=hero('mf-detail',name,f'Mutual fund scheme detail for {name}.',None,lead=False,crumbs=[('Home','/'),('Mutual funds','/mutual-fund'),(name,None)])
        body+=section('Scheme snapshot','<div class="ds-card"><p class="ds-p">The live NAV and scheme metrics could not be embedded reliably. Connect the mutual-fund record feed for NAV, returns, holdings and expense ratio.</p></div>')
        body+=band('Start a SIP','Open a free account and invest in mutual funds.','Open free account',ONBOARD)
        return page('mf-'+slug,f'{name}: NAV, Returns & SIP | Indiabulls Securities',f'Mutual fund scheme detail for {name}.',body,'/mutual-fund')

def index_wrapper(d):
    try: return index_detail(d)
    except Exception:
        name=d.get('name',d.get('slug','Index').replace('-',' ').title()); slug=d.get('slug','index')
        body=hero('index-detail',name,f'NSE index detail for {name}.',None,lead=False,crumbs=[('Home','/'),('Indices','/indices'),(name,None)])
        body+=section('Index level','<div class="ds-card"><p class="ds-p">Live index values were not embedded in this snapshot. Connect the index market-data feed for level, ranges and change.</p></div>')
        body+=band('Invest in the index','Explore index funds and ETFs.','Explore ETFs','/etf')
        return page('index-'+slug,f'{name}: Live Level & 52-Week Range | Indiabulls Securities',f'Index detail for {name}.',body,'/indices',robots='noindex, follow, max-image-preview:large')

def ipo_wrapper(d):
    try: return ipo_detail(d)
    except Exception:
        name=d.get('compDetails',{}).get('compName',d.get('slug','IPO').replace('-',' ').title()); slug=d.get('slug','ipo')
        body=hero('ipo-detail',name+' IPO','IPO issue detail.',None,lead=False,crumbs=[('Home','/'),('IPO','/ipo'),(name+' IPO',None)])
        body+=section('IPO details','<div class="ds-card"><p class="ds-p">Price band, dates and allotment details could not be embedded reliably. Connect the IPO record feed or read the offer document.</p></div>')
        body+=band('Apply for this IPO','Open a free Demat account and apply with UPI.','Open free account',ONBOARD)
        return page('ipo-'+slug,f'{name} IPO: Price Band, Dates & Lot Size | Indiabulls Securities',f'IPO detail for {name}.',body,'/ipo')

records=glob.glob(os.path.join(REC,'*.json'))
for f in records:
    name=os.path.basename(f)
    try:d=json.load(open(f,encoding='utf-8'))
    except Exception:continue
    if name.startswith('stock-'):
        slug=d.get('slug')
        if slug and slug not in ('stocks-list',) and not slug.startswith('stocks-list-'):
            reg('/stock/'+slug,slug_file('stock',slug),lambda d=d:stock_page(d),label=None)
    elif name.startswith('mf-'):
        slug=d.get('slug')
        if slug and slug != 'hdfc-aggressive-hybrid-fund':
            reg('/mutual-fund/'+slug,slug_file('mf',slug),lambda d=d:mf_wrapper(d),label=None)
    elif name.startswith('ipo-'):
        slug=d.get('slug')
        if slug and slug != 'lalbaba-engineering-ltd':
            reg('/ipo/'+slug,slug_file('ipo',slug),lambda d=d:ipo_wrapper(d),label=None)
    elif name.startswith('index-'):
        slug=d.get('slug')
        if slug and slug != 'nifty-50':
            reg('/indices/'+slug,slug_file('index',slug),lambda d=d:index_wrapper(d),label=None)
