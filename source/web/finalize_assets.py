import concurrent.futures, hashlib, json, os, re, urllib.request
from pathlib import Path

ROOT=Path('/Users/sumit.bagewadi/Documents/pre-login web v1/Indiabulls-Stock-Page-FINAL')
OUT=ROOT/'web-pages'; LIVE=OUT/'assets'/'live'; LIVE.mkdir(parents=True,exist_ok=True)
UA='Mozilla/5.0 (compatible; IndiabullsAssetFinalizer/1.0)'

def ext(u):
 p=u.split('?',1)[0].lower()
 for e in ('.avif','.webp','.jpg','.jpeg','.png','.svg','.gif'):
  if p.endswith(e):return e
 return '.jpg'

def download(u):
 h=hashlib.sha1(u.encode()).hexdigest(); p=LIVE/(h+ext(u))
 if p.exists() and p.stat().st_size>100:return u,'assets/live/'+p.name
 try:
  req=urllib.request.Request(u,headers={'User-Agent':UA})
  with urllib.request.urlopen(req,timeout=60) as r:data=r.read()
  if len(data)>100:
   p.write_bytes(data);return u,'assets/live/'+p.name
 except Exception:return u,None
 return u,None

urls=set()
for f in OUT.rglob('*.html'):
 s=f.read_text(encoding='utf-8',errors='ignore')
 urls.update(re.findall(r'(?:src|content)=["\'](https://[^"\']+)',s,re.I))
urls={u for u in urls if any(x in u for x in ('storage.googleapis.com','image.indiabullssecurities.com','image.ibullssecurities.com'))}
print('remaining asset URLs',len(urls))
mapping={}
with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
 for u,l in ex.map(download,sorted(urls)):
  if l:mapping[u]=l
print('mapped',len(mapping))
changed=0
for f in OUT.rglob('*.html'):
 s=f.read_text(encoding='utf-8',errors='ignore'); orig=s
 for u,l in mapping.items():s=s.replace(u,l)
 if s!=orig:f.write_text(s,encoding='utf-8');changed+=1
(LIVE/'manifest.json').write_text(json.dumps(mapping,ensure_ascii=False,indent=1),encoding='utf-8')
print('rewritten pages',changed)
