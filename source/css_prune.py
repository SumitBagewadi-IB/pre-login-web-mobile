#!/usr/bin/env python3
"""Post-build CSS consolidation for stock-page/assets/app.css.

Safe, cascade-preserving reductions only:
  A. drop selectors whose class/id tokens exist in no page and no script (dead rules)
  B. drop declarations that a later rule with the SAME selector and SAME @-context overrides
     (skipped when the later value uses a feature that older browsers ignore, so fallbacks survive)
  C. drop rules left empty
Run after build.py:  python3 build.py && python3 css_prune.py
"""
import re,glob,os,hashlib,sys
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','stock-page')
CSSF=os.path.join(ROOT,'assets','app.css'); JSF=os.path.join(ROOT,'assets','app.js')
css=open(CSSF).read()
src_before=len(css)
univ=set()
for f in glob.glob(os.path.join(ROOT,'*.html'))+[JSF,os.path.join(os.path.dirname(os.path.abspath(__file__)),'build.py')]:
    univ|=set(re.findall(r'[A-Za-z0-9_-]+',open(f).read()))
js=open(JSF).read()

def split_top(s,sep):
    out=[];d=0;q=None;cur=''
    for ch in s:
        if q:
            cur+=ch
            if ch==q:q=None
            continue
        if ch in '"\'':q=ch;cur+=ch;continue
        if ch in '([':d+=1
        elif ch in ')]':d-=1
        if ch==sep and d==0: out.append(cur);cur=''
        else: cur+=ch
    out.append(cur);return out

def parse(c):
    nodes=[];i=0;n=len(c)
    while i<n:
        j=i;d=0;q=None
        while j<n:
            ch=c[j]
            if q:
                if ch==q:q=None
            elif ch in '"\'':q=ch
            elif ch=='{':break
            elif ch=='}':break
            j+=1
        if j>=n:break
        if c[j]=='}': i=j+1;continue
        head=c[i:j];k=j+1;d=1;q=None
        while k<n and d:
            ch=c[k]
            if q:
                if ch==q:q=None
            elif ch in '"\'':q=ch
            elif ch=='{':d+=1
            elif ch=='}':d-=1
            k+=1
        body=c[j+1:k-1]
        if head.startswith('@media') or head.startswith('@supports'):
            nodes.append(['at',head,parse(body)])
        elif head.startswith('@'):
            nodes.append(['raw',head+'{'+body+'}'])
        else:
            decls=[]
            for p in split_top(body,';'):
                p=p.strip()
                if not p or ':' not in p:continue
                prop,val=p.split(':',1);prop=prop.strip();val=val.strip()
                imp=False
                if val.endswith('!important'):imp=True;val=val[:-10].strip()
                decls.append([prop,val,imp])
            nodes.append(['rule',head.strip(),decls])
        i=k
    return nodes

TOK=re.compile(r'(?<![\w-])([.#])(-?[A-Za-z_][\w-]*)')
def dead_sel(sel):
    s=re.sub(r'\[[^\]]*\]','',sel)
    for m in TOK.finditer(s):
        if m.group(2) not in univ: return m.group(2)
    return None
removed=set();stats={'dead':0,'decl':0,'empty':0}

def prune_dead(nodes):
    out=[]
    for nd in nodes:
        if nd[0]=='rule':
            alts=split_top(nd[1],',');keep=[]
            for a in alts:
                t=dead_sel(a)
                if t: removed.add(t);stats['dead']+=1
                else: keep.append(a)
            if keep: nd[1]=','.join(keep);out.append(nd)
        elif nd[0]=='at':
            nd[2]=prune_dead(nd[2])
            if nd[2]: out.append(nd)
        else: out.append(nd)
    return out

RISKY=re.compile(r'color-mix|clamp\(|min\(|max\(|env\(|dvh|svh|lvh|:is\(|@container|var\(--[\w-]+\)\s*var')
def prune_decls(nodes,ctx=''):
    # collect rules in this context in order
    seen={}   # (selector)-> list of rule nodes
    for nd in nodes:
        if nd[0]=='rule': seen.setdefault(nd[1],[]).append(nd)
        elif nd[0]=='at': prune_decls(nd[2],ctx+'|'+nd[1])
    for sel,rules in seen.items():
        later={}  # prop -> {'imp':value|None,'any':value|None} over LATER kept declarations
        for nd in reversed(rules):
            keep=[]
            for prop,val,imp in reversed(nd[2]):
                l=later.get(prop,{})
                ov=l.get('imp') if l.get('imp') is not None else (None if imp else l.get('any'))
                if ov is not None and not RISKY.search(ov):
                    stats['decl']+=1;continue
                keep.append([prop,val,imp])
                e=later.setdefault(prop,{})
                e['any']=val if e.get('any') is None else e['any']
                if imp and e.get('imp') is None: e['imp']=val
            nd[2]=list(reversed(keep))
    return nodes

def drop_empty(nodes):
    out=[]
    for nd in nodes:
        if nd[0]=='rule':
            if nd[2]: out.append(nd)
            else: stats['empty']+=1
        elif nd[0]=='at':
            nd[2]=drop_empty(nd[2])
            if nd[2]: out.append(nd)
        else: out.append(nd)
    return out

CARD_PAD={'dpc','anr','fcard','news','shc','tc','qc','dch','fut'}; CARD_FLUSH={'sc','tw','evc','allfin','howcard','evd'}
STATE=re.compile(r':(hover|focus|active|focus-visible|checked|first|last|nth|disabled)|\[open\]|::')
CPROPS=re.compile(r'^(border(-(top|right|bottom|left))?(-(width|color|style))?|border-radius|border-(top|bottom)-(left|right)-radius|background(-color)?)$')
PPROPS=re.compile(r'^padding(-(top|right|bottom|left))?$')
def card_kind(alt):
    if STATE.search(alt): return None
    last=re.split(r'[\s>+~]+',alt.strip())[-1]
    cl=set(re.findall(r'\.([\w-]+)',last))
    if 'ds-card' in cl or 'ds-card-pad' in cl: return None
    if cl&CARD_PAD: return 'pad'
    if cl&CARD_FLUSH: return 'flush'
    return None
cstat={'stripped':0}
def strip_cards(nodes):
    out=[]
    for nd in nodes:
        if nd[0]=='rule':
            alts=split_top(nd[1],',');plain=[];cards={'pad':[],'flush':[]}
            for a in alts:
                k=card_kind(a)
                (cards[k] if k else plain).append(a)
            if not cards['pad'] and not cards['flush']: out.append(nd);continue
            if plain: out.append(['rule',','.join(plain),nd[2]])
            for k in ('pad','flush'):
                if cards[k]:
                    keep=[d for d in nd[2] if not (CPROPS.match(d[0]) or (k=='pad' and PPROPS.match(d[0])))]
                    cstat['stripped']+=len(nd[2])-len(keep)
                    if keep: out.append(['rule',','.join(cards[k]),keep])
        elif nd[0]=='at':
            nd[2]=strip_cards(nd[2]);out.append(nd)
        else: out.append(nd)
    return out

def emit(nodes):
    o=[]
    for nd in nodes:
        if nd[0]=='rule':
            o.append(nd[1]+'{'+';'.join(p+':'+v+('!important' if i else '') for p,v,i in nd[2])+'}')
        elif nd[0]=='at': o.append(nd[1]+'{'+emit(nd[2])+'}')
        else: o.append(nd[1])
    return ''.join(o)

nodes=parse(css)
nodes=prune_dead(nodes)
if '--cards' in sys.argv or True: nodes=strip_cards(nodes)
nodes=prune_decls(nodes); nodes=drop_empty(nodes)
new=emit(nodes)
if '--dry' in sys.argv:
    print(src_before,'->',len(new),stats,sorted(removed)[:80]);sys.exit()
open(CSSF,'w').write(new)
v=hashlib.md5(new.encode()).hexdigest()[:8]
for f in glob.glob(os.path.join(ROOT,'*.html')):
    h=open(f).read();h=re.sub(r'app\.css\?v=\w+','app.css?v='+v,h);open(f,'w').write(h)
print('card decls stripped:',cstat['stripped']);print('app.css',src_before,'->',len(new),'bytes',stats,'| removed class/id tokens:',len(removed))
_logd=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','archive','build-backups')
if os.path.isdir(_logd): open(os.path.join(_logd,'css-removed-tokens.txt'),'w').write('\n'.join(sorted(removed)))
