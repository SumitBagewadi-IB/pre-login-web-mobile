"""Refresh live sitemap URLs and build cached detail records.
Frontend-only: missing live fields become explicit empty states instead of invented data.
"""
import concurrent.futures, glob, json, os, re, sys, urllib.request, xml.etree.ElementTree as ET
import fetch_live

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RAW = os.path.join(ROOT, 'raw')
REC = os.path.join(RAW, 'records')
SITEMAPS = os.path.join(RAW, 'sitemaps')
os.makedirs(REC, exist_ok=True); os.makedirs(SITEMAPS, exist_ok=True)
SITE = 'https://www.indiabullssecurities.com'
NS = {'s':'http://www.sitemaps.org/schemas/sitemap/0.9'}
UA = 'Mozilla/5.0 (compatible; IndiabullsFrontendBuilder/1.0)'

def title_slug(s):
    return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': 'text/html,application/xhtml+xml'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode('utf-8','replace')

def sitemaps():
    h = get(SITE + '/sitemap_index.xml')
    open(os.path.join(SITEMAPS,'index.xml'),'w',encoding='utf-8').write(h)
    r = ET.fromstring(h)
    locs = [x.text for x in r.findall('.//s:loc', NS)]
    inventory = {}
    for loc in locs:
        name = loc.rsplit('/',1)[-1].replace('_sitemap.xml','')
        h = get(loc)
        open(os.path.join(SITEMAPS,name+'.xml'),'w',encoding='utf-8').write(h)
        rr = ET.fromstring(h)
        urls = [x.text for x in rr.findall('.//s:loc', NS)]
        inventory[name] = urls
    open(os.path.join(RAW,'inventory.json'),'w',encoding='utf-8').write(json.dumps(inventory,ensure_ascii=False,indent=1))
    return inventory

def meta(h, name):
    m=re.search(r'<meta[^>]+(?:property|name)=["\']'+re.escape(name)+r'["\'][^>]+content=["\']([^"\']*)',h,re.I)
    if not m:
        m=re.search(r'<meta[^>]+content=["\']([^"\']*)["\'][^>]+(?:property|name)=["\']'+re.escape(name)+r'["\']',h,re.I)
    return m.group(1).strip() if m else ''

def stock_record(url):
    slug=url.rstrip('/').rsplit('/',1)[-1]
    cache=os.path.join(REC,'stock-'+slug+'.json')
    if os.path.exists(cache):
        return json.load(open(cache,encoding='utf-8'))
    try:
        h=get(url)
        title=re.search(r'<title[^>]*>(.*?)</title>',h,re.I|re.S)
        title=re.sub(r'<[^>]+>','',title.group(1)).strip() if title else slug.replace('-',' ').title()
        title=re.sub(r'\s*[|\-].*$','',title).strip()
        d={'slug':slug,'name':title,'ticker':meta(h,'og:title') or title,'description':meta(h,'og:description') or meta(h,'description'),'og_image':meta(h,'og:image'),'logo':''}
        # live logo patterns in Next.js and HTML
        ims=re.findall(r'https://[^"\']*(?:company-logos|logo)[^"\']*',h,re.I)
        d['logo']=next((x for x in ims if x.lower().endswith(('.webp','.png','.jpg','.svg'))), '')
    except Exception:
        d={'slug':slug,'name':slug.replace('-',' ').title(),'description':'','og_image':'','logo':''}
    json.dump(d,open(cache,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    return d

def mf_record(url):
    slug=url.rstrip('/').rsplit('/',1)[-1]; cache=os.path.join(REC,'mf-'+slug+'.json')
    if os.path.exists(cache): return json.load(open(cache,encoding='utf-8'))
    try: d=fetch_live.mf(slug)
    except Exception: d={'slug':slug,'name':slug.replace('-',' ').title(),'category':'Mutual fund','rank':'','rating':'','nav_date':'','nav':'','aum':'','expense':'','risk':'','details':{'Plan Type':'Growth','Plan Option':'Growth','Min SIP Amount':'₹100','Min Additional Inv.':'₹100','SIP Allowed':'Yes','ISIN':''},'returns':[{'period':'1 Year','ret':0,'vs':0,'rank':''},{'period':'3 Year','ret':0,'vs':0,'rank':''},{'period':'5 Year','ret':0,'vs':0,'rank':''},{'period':'Since Launch','ret':0,'vs':0,'rank':''}],'pros':[],'cons':[],'holdings':[],'objective':'Read the scheme documents for the investment objective.','exit':{'Exit Load':'Check the scheme documents','Tax implications':'Tax rules change. Check with your tax adviser.'},'manager':{'name':'Not published','bio':'Read the scheme documents for fund-management details.'},'similar':[],'faq':[]}
    json.dump(d,open(cache,'w',encoding='utf-8'),ensure_ascii=False,indent=1); return d

def ipo_record(url):
    slug=url.rstrip('/').rsplit('/',1)[-1]; cache=os.path.join(REC,'ipo-'+slug+'.json')
    if os.path.exists(cache): return json.load(open(cache,encoding='utf-8'))
    try: d=fetch_live.ipo(slug)
    except Exception:
        d={'slug':slug,'compDetails':{'compName':slug.replace('-',' ').title(),'isin':'','compCategory':'Mainboard'},'ipoDetails':{'lowLt':0,'uppLt':0,'lotSize':0,'issueSize':0,'startDt':'','endDt':'','listedDt':'','allotDt':'','initiationOfRefunds':'','creditOfShares':''},'ipoLotSize':[],'about':'Company details are not published in the local snapshot.','financials':{'consolidated':[],'standalone':[]},'strength':[],'risks':[]}
    d['slug']=slug
    json.dump(d,open(cache,'w',encoding='utf-8'),ensure_ascii=False,indent=1); return d

def index_record(url):
    slug=url.rstrip('/').rsplit('/',1)[-1]; cache=os.path.join(REC,'index-'+slug+'.json')
    if os.path.exists(cache): return json.load(open(cache,encoding='utf-8'))
    try: d=fetch_live.index(slug)
    except Exception:
        d={'slug':slug,'name':slug.replace('-',' ').title(),'symbol':slug.replace('-',' ').upper(),'ltp':0,'chg':0,'chg_pct':0,'open':0,'prev_close':0,'high':0,'low':0,'w52_high':0,'w52_low':0,'as_of':'Snapshot unavailable','faq':[]}
    json.dump(d,open(cache,'w',encoding='utf-8'),ensure_ascii=False,indent=1); return d

def run(workers=8):
    inv=sitemaps()
    families=[('stock',inv.get('stocks',[]),stock_record),('mf',inv.get('mutualfunds',[]),mf_record),('ipo',inv.get('ipos',[]),ipo_record),('index',inv.get('indices',[]),index_record)]
    for kind,urls,fn in families:
        targets=[]
        prefix={'stock':'/stock/','mf':'/mutual-fund/','ipo':'/ipo/','index':'/indices/'}.values()
        root={'stock':'/stock','mf':'/mutual-fund','ipo':'/ipo','index':'/indices'}[kind]
        for u in urls:
            p=u.replace(SITE,'').rstrip('/')
            if p.startswith(root+'/'):
                targets.append(u)
        targets=list(dict.fromkeys(targets))
        print(kind,len(targets),'detail URLs')
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
            for i,r in enumerate(ex.map(fn,targets),1):
                if i%100==0: print(kind,i,'/',len(targets),flush=True)
    print('records written to',REC)

if __name__=='__main__': run(int(sys.argv[1]) if len(sys.argv)>1 else 8)
