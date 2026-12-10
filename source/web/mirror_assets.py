"""Mirror referenced visual assets into web-pages/assets/live and rewrite HTML references."""
import concurrent.futures, hashlib, os, re, urllib.request
from html.parser import HTMLParser

HERE=os.path.dirname(os.path.abspath(__file__))
ROOT=os.path.dirname(os.path.dirname(HERE))
OUT=os.path.join(ROOT,'web-pages')
LIVE=os.path.join(OUT,'assets','live')
os.makedirs(LIVE,exist_ok=True)
UA='Mozilla/5.0 (compatible; IndiabullsAssetMirror/1.0)'

def ext(url):
    p=url.split('?',1)[0].lower()
    for e in ('.avif','.webp','.jpg','.jpeg','.png','.svg','.gif'):
        if p.endswith(e): return e
    return '.jpg'

def download(url):
    h=hashlib.sha1(url.encode()).hexdigest()
    path=os.path.join(LIVE,h+ext(url))
    if os.path.exists(path) and os.path.getsize(path)>100:
        return 'assets/live/'+os.path.basename(path)
    try:
        req=urllib.request.Request(url,headers={'User-Agent':UA})
        with urllib.request.urlopen(req,timeout=60) as r:
            data=r.read()
        if len(data)>100:
            open(path,'wb').write(data)
            return 'assets/live/'+os.path.basename(path)
    except Exception:
        pass
    return None

def collect():
    urls=set()
    for base,dirs,files in os.walk(OUT):
        if 'assets' in dirs:
            pass
        for fn in files:
            if not fn.lower().endswith('.html'): continue
            s=open(os.path.join(base,fn),encoding='utf-8',errors='ignore').read()
            urls.update(re.findall(r'(?:src|property=["\']og:image["\'][^>]*content|content)=["\'](https?://[^"\']+)',s,re.I))
    # src-only regex above can capture content wrappers inconsistently; collect every http asset URL in img/meta tags separately
    for fn in os.listdir(OUT):
        if not fn.endswith('.html'): continue
        s=open(os.path.join(OUT,fn),encoding='utf-8',errors='ignore').read()
        urls.update(re.findall(r'<img[^>]+src=["\'](https?://[^"\']+)',s,re.I))
        urls.update(re.findall(r'<meta[^>]+(?:og:image|twitter:image)[^>]+content=["\'](https?://[^"\']+)',s,re.I))
    return sorted(u for u in urls if ('indiabulls' in u.lower() or 'googleapis.com' in u.lower()) and not u.lower().endswith('.pdf'))

def main():
    urls=collect()
    print('unique visual assets',len(urls))
    mapping={}
    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
        for u,local in zip(urls,ex.map(download,urls)):
            if local: mapping[u]=local
    print('downloaded',len(mapping),'assets')
    changed=0
    for base,dirs,files in os.walk(OUT):
        for fn in files:
            if not fn.lower().endswith('.html'): continue
            f=os.path.join(base,fn)
            s=open(f,encoding='utf-8',errors='ignore').read(); orig=s
            for u,local in mapping.items():
                s=s.replace(u,local)
            if s!=orig:
                open(f,'w',encoding='utf-8').write(s); changed+=1
    json=open(os.path.join(LIVE,'manifest.json'),'w',encoding='utf-8')
    json.write(__import__('json').dumps(mapping,ensure_ascii=False,indent=1)); json.close()
    print('rewritten pages',changed)

if __name__=='__main__': main()
