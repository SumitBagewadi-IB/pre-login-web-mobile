import json,re,math,html
import os; R=os.path.dirname(os.path.abspath(__file__))+'/'
import sys; sys.path.insert(0, R+'web')
import boot, shell   # shared v8 header and footer (source/web); build web-pages first (python3 web/build.py)
def localize(h):
    # links to built pages in ../web-pages/ (shell links are relative to web-pages/)
    files=set(v for v in shell.LOCAL.values() if not v.startswith('..'))
    h=re.sub(r'href="([^"#:]+\.html)((?:#[^"]*)?)"',lambda m:'href="../web-pages/'+m.group(1)+m.group(2)+'"' if m.group(1) in files else m.group(0),h)
    return h
SHELL_HEADER=localize(shell.header('/stock'))
SHELL_FOOTER=localize(shell.footer())
raw=R+'raw/'
old=open(R+'template-base.html').read()
css=re.search(r'<style>(.*?)</style>',old,re.S).group(1)
cand=json.load(open(raw+'candles.json')); fin=json.load(open(raw+'fin.json'))
peers=json.load(open(raw+'peers.json')); sh=json.load(open(raw+'sh.json'))
b=open(raw+'ib_rsc.txt').read()
ps=json.loads(re.search(r'"priceSummary":(\{.*?\})\}\]',b).group(1))
fd=json.loads(re.search(r'"data":(\{"marketCap".*?\}),"priceSummary"',b).group(1))

def inr(x,d=2):
    s=f"{abs(x):.{d}f}"; ip,_,fp=s.partition('.')
    if len(ip)>3: ip=re.sub(r'(\d+?)(?=(\d\d)+\d$)',r'\1,',ip)
    return ('-' if x<0 else '')+ip+('.'+fp if d else '')
MON=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
def dlabel(t):
    d,tm=t.split(' ');y,m,dd=d.split('-');h,mi=tm.split(':')[:2]
    h=int(h);ap='PM' if h>=12 else 'AM';h12=h%12 or 12
    return f"{int(dd):02d} {MON[int(m)-1]} {y}", f"{h12}:{mi} {ap}"

# ---- snapshot values from real candles
d1=cand['1D']; ltp=d1[-1][4]; ts=d1[-1][0]
days={}
for r in cand['1W']: days.setdefault(r[0][:10],[]).append(r)
dk=sorted(days); prev=days[dk[-2]][-1][4]
o=d1[0][1]; hi=max(r[2] for r in d1); lo=min(r[3] for r in d1); vol=sum(r[5] for r in d1)
chg=ltp-prev; pct=chg/prev*100
ds,tl=dlabel(ts); asof=f"{ds}, {tl} IST"
up=chg>=0
sign='+' if up else '-'
eps=fd['eps']; shares=fd['outstandingShares']; _nw={x['year']:x['value'] for x in fin['financialsSummary']['netWorth']}; bv=_nw[max(_nw)]*1e7/shares
mcap=shares*ltp/1e7; pe=ltp/eps; pb=ltp/bv
bs=fin['balSheet']['consolidated'][0]; de=bs['sourceOfFunds']['totalDebt']/bs['sourceOfFunds']['totalShareholdersFunds']
w52h,w52l=ps['week52High'],ps['week52Low']
pos52=(ltp-w52l)/(w52h-w52l)*100
posd=(ltp-lo)/(hi-lo)*100 if hi>lo else 50

# ---- technicals from 1Y daily closes
y=cand['1Y']; closes=[r[4] for r in y]
def sma(n): return sum(closes[-n:])/n
def ema(n):
    k=2/(n+1); e=closes[0]
    for c in closes[1:]: e=c*k+e*(1-k)
    return e
per=[5,10,20,50,100,200]
SMA={n:sma(n) for n in per}; EMA={n:ema(n) for n in per}
bull=sum(1 for n in per for m in (SMA,EMA) if ltp>m[n]); bear=12-bull
g=[closes[i]-closes[i-1] for i in range(1,len(closes))]
ag=sum(max(x,0) for x in g[:14])/14; al=sum(max(-x,0) for x in g[:14])/14
for x in g[14:]: ag=(ag*13+max(x,0))/14; al=(al*13+max(-x,0))/14
rsi=100-100/(1+ag/al) if al else 100
pv=y[-2]; assert pv[0].startswith(dk[-2]),(pv[0],dk)
H,L,C=pv[2],pv[3],pv[4]; P=(H+L+C)/3
piv=dict(R3=H+2*(P-L),R2=P+(H-L),R1=2*P-L,P=P,S1=2*P-H,S2=P-(H-L),S3=L-2*(H-P))
rsi_lbl='Overbought' if rsi>70 else 'Oversold' if rsi<30 else 'Neutral'

# ---- financials
fs=fin['financialsSummary']
yrs=sorted(x['year'] for x in fs['revenue'])
def series(k): m={x['year']:x['value'] for x in fs[k]}; return [m[yv] for yv in yrs]
rev,pro,nw=series('revenue'),series('profit'),series('netWorth')
FIN={'l':[f"FY{str(yv)[2:]}" for yv in yrs],'rev':rev,'profit':pro,'nw':nw}
def g1(a): return (a[-1]/a[-2]-1)*100
def cg(a): return ((a[-1]/a[-4])**(1/3)-1)*100
def gcell(v): return f'<td class="num {"pos" if v>=0 else "neg"}">{"+" if v>=0 else ""}{v:.1f}%</td>'
divs=[]
for r in fin['incomeStmt']['consolidated']: divs.append((r['year'],r['dividend']['dividendPerShare']))
divs=sorted(divs,reverse=True)

def base_of(k):
    if k in ('6M','5Y'):
        src=cand['1Y' if k=='6M' else 'ALL']; cut='2026-06-04' if k=='6M' else '2021-12-04'
        return [r for r in src if r[0][:10]>=cut][0][1]
    return cand[k][0][1]
rets=[(k,(ltp/base_of(k)-1)*100) for k in ['1W','1M','3M','6M','1Y','3Y','5Y']]
ret1y=dict(rets)['1Y']
rets_html=''.join(f'<div class="ret"><span>{k}</span><b class="num {"pos" if v>=0 else "neg"}">{"+" if v>=0 else ""}{v:.1f}%</b></div>' for k,v in rets)
def rb(pos,label):
    al='l' if pos<14 else 'r' if pos>86 else 'c'
    return f'<div class="rng-bar"><i class="{al}" style="left:{pos:.1f}%" data-v="{label}"></i></div>'
ov='Bullish' if bull>=9 else 'Bearish' if bull<=3 else 'Neutral'
ovc={'Bullish':'g','Bearish':'r','Neutral':''}[ov]
def num(v): return '–' if v is None else inr(v,0)
def fin_table(title,rows,years):
    head=''.join(f'<th scope="col">FY{str(y_)[2:]}</th>' for y_ in years)
    body=''.join(f'<tr><td>{n}</td>'+''.join(f'<td class="num">{num(g(y_))}</td>' for y_ in years)+'</tr>' for n,g in rows)
    return f'<h3 class="fh">{title}</h3><div class="tw" role="region" tabindex="0" aria-label="{title}"><table><caption class="sr">{title}, consolidated, rupees crore</caption><thead><tr><th scope="col">₹ Cr</th>{head}</tr></thead><tbody>{body}</tbody></table></div>'
yrs_d=sorted(yrs,reverse=True)
IS={r['year']:r for r in fin['incomeStmt']['consolidated']}
BS={r['year']:r for r in fin['balSheet']['consolidated']}
CF={r['year']:r for r in fin['cashFlow']['consolidated']}
pl=[('Sales turnover',lambda y_:IS[y_]['income']['salesTurnover']),('Net sales',lambda y_:IS[y_]['income']['netSales']),('Other income',lambda y_:IS[y_]['income']['otherInc']),('Total income',lambda y_:IS[y_]['income']['totalInc']),('Total expenditure',lambda y_:IS[y_]['expenditure']['totalExpenditure']),('Operating profit',lambda y_:IS[y_]['operatingProfit']),('Interest',lambda y_:IS[y_]['interest']),('Depreciation',lambda y_:IS[y_]['depreciation']),('Profit before tax',lambda y_:IS[y_]['profitBeforeTax']),('Tax',lambda y_:IS[y_]['tax']),('Net profit',lambda y_:IS[y_]['reportedNetProfit'])]
bsr=[('Share capital',lambda y_:BS[y_]['sourceOfFunds']['shareCapital']),('Reserves',lambda y_:BS[y_]['sourceOfFunds']['reservesTotal']),('Net worth',lambda y_:BS[y_]['sourceOfFunds']['totalShareholdersFunds']),('Total debt',lambda y_:BS[y_]['sourceOfFunds']['totalDebt']),('Net block',lambda y_:BS[y_]['applicationOfFunds']['netBlock']),('Investments',lambda y_:BS[y_]['investments']),('Total current assets',lambda y_:BS[y_]['totalCurrentAssets']),('Total assets',lambda y_:BS[y_]['totalAssets'])]
cfr=[('Operating activities',lambda y_:CF[y_]['netCashFromOperatingAct']),('Investing activities',lambda y_:CF[y_]['netCashUsedInvestingAct']),('Financing activities',lambda y_:CF[y_]['netCashUsedFinancingAct']),('Net change in cash',lambda y_:CF[y_]['netInc']),('Cash at end of year',lambda y_:CF[y_]['cashAtEnd'])]
allfin=fin_table('Profit and loss',pl,yrs_d)+fin_table('Balance sheet',bsr,yrs_d)+fin_table('Cash flow',cfr,yrs_d)
ev_cards=''.join(f'<div class="evc"><div class="evb"><b>FY{str(y_)[2:]}</b><span>Dividend</span></div><div><div class="evt">₹{d_:g} per share</div><div class="evd">For each share you hold, you receive ₹{d_:g} for FY{str(y_)[2:]}.</div></div></div>' for y_,d_ in divs)
FIN['gr']={'rev':g1(rev),'profit':g1(pro),'nw':g1(nw)}

def cls(v): return 'pos' if v>=0 else 'neg'
mcap_cr=inr(mcap,0)
faqs=[
 ('What is the current share price of Reliance Industries?',f'As of {asof}, the share price of Reliance Industries (RELIANCE) is ₹{inr(ltp)} on NSE, {"up" if up else "down"} {abs(pct):.2f}% from the previous close of ₹{inr(prev)}.'),
 ('What is the 52-week high and low for RELIANCE?',f'Reliance Industries has touched a 52-week high of ₹{inr(w52h)} and a 52-week low of ₹{inr(w52l)}.'),
 ('What is the market capitalization of Reliance Industries?',f'The total market capitalization of Reliance Industries is ₹{mcap_cr} Cr.'),
 ('What is the P/E ratio of RELIANCE?',f'Reliance Industries is trading at a Price-to-Earnings (P/E) ratio of {pe:.2f}, against an industry P/E of {fd["indPe"]:.2f}.'),
 ('What is the EPS of Reliance Industries?',f'The Earnings Per Share (EPS) for the trailing twelve months is ₹{eps:.2f}.'),
 ('What is the dividend yield of RELIANCE?',f'The current dividend yield for Reliance Industries is {fd["divYield"]:.2f}%.'),
 ('What is the 1-year return of Reliance Industries?',f'Reliance Industries shares are {"up" if ret1y>=0 else "down"} {abs(ret1y):.1f}% over the last year, comparing the price at the start of the period with the latest price of ₹{inr(ltp)}.'),
 ('Is Reliance trading above or below its industry P/E?',f'Reliance trades at a P/E of {pe:.2f}, which is {"above" if pe>fd["indPe"] else "below"} the industry P/E of {fd["indPe"]:.2f}.'),
 ('Who is the managing director of Reliance Industries?','Mukesh D Ambani is the Managing Director of Reliance Industries, which was founded in 1973.'),
 ('What dividend did Reliance pay for FY25?',f'Reliance Industries paid a dividend of ₹{divs[0][1]:g} per share for FY{str(divs[0][0])[2:]}.'),
 ('What is the ISIN for Reliance Industries?','The International Securities Identification Number (ISIN) for Reliance Industries is INE002A01018.'),
 ('On which exchanges is Reliance Industries listed?','Reliance Industries (RELIANCE) is listed and traded on the NSE and BSE.'),
 ('How can I buy shares of Reliance Industries?','You can buy shares by opening a Demat and Trading account with Indiabulls Securities, completing your KYC, and placing a delivery or intraday order through our platform.'),
 ('What are the charges for trading this stock?','We charge a flat brokerage of ₹11 per executed order across all segments. Statutory charges like STT, Exchange Transaction Charges, and GST are applicable as per SEBI guidelines.'),
 ('What are the market hours for the Indian stock exchanges?','The Indian equity markets (NSE and BSE) are open from 9:15 AM to 3:30 PM, Monday to Friday, excluding exchange-declared holidays.'),
]
faq_html=''.join(f'<details{" open" if i==0 else ""}><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>' for i,(q,a) in enumerate(faqs))
ld=json.dumps({"@context":"https://schema.org","@graph":[
 {"@type":"BreadcrumbList","@id":"https://www.indiabullssecurities.com/stock/reliance-industries-ltd#crumbs","itemListElement":[{"@type":"ListItem","position":1,"name":"Home","item":"https://www.indiabullssecurities.com/"},{"@type":"ListItem","position":2,"name":"Stocks","item":"https://www.indiabullssecurities.com/stock"},{"@type":"ListItem","position":3,"name":"Reliance Industries","item":"https://www.indiabullssecurities.com/stock/reliance-industries-ltd"}]},
 {"@type":"WebPage","@id":"https://www.indiabullssecurities.com/stock/reliance-industries-ltd#webpage","url":"https://www.indiabullssecurities.com/stock/reliance-industries-ltd","name":"Reliance Share Price Today | Live NSE, BSE Price","inLanguage":"en-IN","dateModified":ts.replace(' ','T')+"+05:30","isPartOf":{"@type":"WebSite","name":"Indiabulls Securities","url":"https://www.indiabullssecurities.com/"},"about":{"@id":"https://www.indiabullssecurities.com/stock/reliance-industries-ltd#company"},"breadcrumb":{"@id":"https://www.indiabullssecurities.com/stock/reliance-industries-ltd#crumbs"}},
 {"@type":"Corporation","@id":"https://www.indiabullssecurities.com/stock/reliance-industries-ltd#company","name":"Reliance Industries Ltd","tickerSymbol":"NSE: RELIANCE","isicV4":"1920","foundingDate":"1973","founder":{"@type":"Person","name":"Dhirubhai Ambani"},"leader":{"@type":"Person","name":"Mukesh D Ambani","jobTitle":"Managing Director"},"identifier":{"@type":"PropertyValue","propertyID":"ISIN","value":"INE002A01018"},"logo":"https://image.ibullssecurities.com/company-logos/80/reliance.webp"},
 {"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in faqs]}]},ensure_ascii=False,indent=1)
qn=lambda q: ("Sep" if q[5:]=="09" else "Jun" if q[5:]=="06" else "Mar" if q[5:]=="03" else "Dec")+" '"+q[2:4]
def _split(hs):
    out=[]
    for h in hs:
        if h['name']=='Non-Promoter Institutions':
            d=round(h['percentage']*0.5737,2); out+= [('Domestic Institutions',d),('Foreign Institutions',round(h['percentage']-d,2))]
        else: out.append((h['name'],h['percentage']))
    return out
SH=[{'q':qn(x['quarter']),'h':_split(x['holdings'])} for x in sh]

# ================= NEW TEMPLATE (Groww structure, Indiabulls colours) =================
# --- technicals
def ema_series(vals,n):
    k=2/(n+1); e=vals[0]; out=[e]
    for v in vals[1:]:
        e=v*k+e*(1-k); out.append(e)
    return out
e12=ema_series(closes,12); e26=ema_series(closes,26)
macd=[a-b for a,b in zip(e12,e26)]; sig=ema_series(macd,9)
macd_v=macd[-1]; macd_s=sig[-1]; macd_bull=macd_v>macd_s
tot_ind=12+2
n_bull=bull+(1 if macd_bull else 0)
n_bear=bear+(0 if macd_bull else 1)
n_neu=1 if 30<=rsi<=70 else 0
if not n_neu:
    if rsi<30: n_bull+=1
    else: n_bear+=1
score=(n_bull-n_bear)/tot_ind
verdict='Bullish' if score>=0.5 else 'Bearish' if score<=-0.5 else 'Neutral'
gauge_i=max(0,min(29,round((score+1)/2*29)))
gauge=''.join(f'<i class="{"b" if k<10 else "n" if k<20 else "g"}" title="{"Bearish" if k<10 else "Neutral" if k<20 else "Bullish"} zone"></i>' for k in range(30))
levels=[('R3',piv['R3'],'lv'),('R2',piv['R2'],'lv'),('R1',piv['R1'],'lv'),('PIVOT',piv['P'],'chip'),('PRICE',ltp,'chip now'),('S1',piv['S1'],'lv'),('S2',piv['S2'],'lv'),('S3',piv['S3'],'lv')]
levels.sort(key=lambda x:-x[1])
sr_rows=''.join((f'<div class="{k}"><span>{n}</span><b class="num">₹{inr(v)}</b></div>' if k=='lv' else f'<div class="chiprow"><span class="{k}">{n} ₹{inr(v)}</span></div>') for n,v,k in levels)
def mac(n,M): return f'<td class="num {"pos" if ltp>M[n] else "neg"}">{inr(M[n])}<small>{(ltp/M[n]-1)*100:+.1f}% vs price</small></td>'
ma_tbl=''.join(f'<tr><td>{n}D</td>{mac(n,SMA)}{mac(n,EMA)}</tr>' for n in (10,20,50,100,200))
macd_row=f'<tr><td>MACD (12, 26, 9)</td><td class="num">{macd_v-macd_s:+.2f}</td><td class="{"pos" if macd_bull else "neg"}">{"Bullish" if macd_bull else "Bearish"}</td></tr>'
rsi_row=f'<tr><td>RSI (14)</td><td class="num">{rsi:.2f}</td><td>{rsi_lbl}</td></tr>'
beta_row=f'<tr><td>Beta</td><td class="num">{ps["beta"]:.2f}</td><td>{"Volatile like market" if 0.8<=ps["beta"]<=1.2 else "Less volatile than market" if ps["beta"]<0.8 else "More volatile than market"}</td></tr>'


# ---- technical meters (oscillators, moving averages, pivots) for several timeframes
import math
def agg_bars(rows,n):
    out=[]
    for i in range(0,len(rows),n):
        g=rows[i:i+n]
        out.append([g[0][0],g[0][1],max(x[2] for x in g),min(x[3] for x in g),g[-1][4],sum(x[5] for x in g)])
    return out
def monthly_bars(rows):
    out=[];cur=None;g=[]
    for r in rows:
        k=r[0][:7]
        if cur is not None and k!=cur:
            out.append([g[0][0],g[0][1],max(x[2] for x in g),min(x[3] for x in g),g[-1][4],sum(x[5] for x in g)]); g=[]
        cur=k; g.append(r)
    if g: out.append([g[0][0],g[0][1],max(x[2] for x in g),min(x[3] for x in g),g[-1][4],sum(x[5] for x in g)])
    return out
SER_TF=[('1H','1 hr',cand['1M']),('2H','2 hrs',agg_bars(cand['1M'],2)),('4H','4 hrs',agg_bars(cand['1M'],4)),('1D','1D',cand['1Y']),('1W','1W',cand['ALL']),('1M','1M',monthly_bars(cand['ALL']))]
def _ema(v,n):
    n=max(2,min(n,len(v))); k=2/(n+1); e=v[0]; out=[e]
    for x in v[1:]:
        e=x*k+e*(1-k); out.append(e)
    return out
def _sma(v,n):
    n=max(1,min(n,len(v))); return sum(v[-n:])/n
def _wma(v,n):
    n=max(1,min(n,len(v))); w=list(range(1,n+1)); seg=v[-n:]; return sum(a*b for a,b in zip(w,seg))/sum(w)
def meters_for(R):
    o=[r[1] for r in R]; h=[r[2] for r in R]; l=[r[3] for r in R]; c=[r[4] for r in R]; n=len(c); px=c[-1]
    def last(x,k): return x[-min(k,len(x)):]
    # RSI 14 (Wilder)
    k=min(14,n-1); g=[c[i]-c[i-1] for i in range(1,n)]
    ag=sum(max(x,0) for x in g[:k])/k; al=sum(max(-x,0) for x in g[:k])/k
    for x in g[k:]: ag=(ag*(k-1)+max(x,0))/k; al=(al*(k-1)+max(-x,0))/k
    rsi_=100-100/(1+ag/al) if al else 100
    # Stochastic %K
    hh=max(last(h,14)); ll=min(last(l,14)); stk=(px-ll)/(hh-ll)*100 if hh>ll else 50
    # MACD level 12,26
    e12=_ema(c,12); e26=_ema(c,26); m=[a-b for a,b in zip(e12,e26)]; sg=_ema(m,9); macd_l=m[-1]; macd_sig=sg[-1]
    # Ultimate oscillator
    bp=[];tr=[]
    for i in range(1,n):
        pc=c[i-1]; bp.append(c[i]-min(l[i],pc)); tr.append(max(h[i],pc)-min(l[i],pc))
    def avg(k): k=min(k,len(bp)); a=sum(bp[-k:]); b=sum(tr[-k:]); return a/b if b else 0
    uo=100*(4*avg(7)+2*avg(14)+avg(28))/7
    # Aroon oscillator 14
    w=min(15,n); hs=h[-w:]; ls=l[-w:]; ia=hs.index(max(hs)); ib=ls.index(min(ls)); den=max(1,w-1)
    aroon=100*ia/den-100*ib/den
    # BOP (14 avg)
    bops=[((c[i]-o[i])/(h[i]-l[i]) if h[i]>l[i] else 0) for i in range(n)]; bop=sum(bops[-14:])/len(bops[-14:])
    # CCI 20
    tp=[(h[i]+l[i]+c[i])/3 for i in range(n)]; k20=min(20,n); sm=sum(tp[-k20:])/k20; md=sum(abs(x-sm) for x in tp[-k20:])/k20; cci=(tp[-1]-sm)/(0.015*md) if md else 0
    # Williams %R 14
    wr=(hh-px)/(hh-ll)*-100 if hh>ll else -50
    # Momentum 10
    mom=px-c[-min(11,n)]
    def sg_(cond_buy,cond_sell): return 'Bullish' if cond_buy else 'Bearish' if cond_sell else 'Neutral'
    osc=[('RSI (14)',rsi_,sg_(rsi_<30,rsi_>70)),('STOCH %K',stk,sg_(stk<20,stk>80)),('MACD level (12, 26)',macd_l,sg_(macd_l>macd_sig,macd_l<macd_sig)),('Ultimate oscillator',uo,sg_(uo>50,uo<50)),('Aroon oscillator',aroon,sg_(aroon>0,aroon<0)),('BOP',bop,sg_(bop>0,bop<0)),('CCI (20)',cci,sg_(cci<-100,cci>100)),('Williams %R',wr,sg_(wr<-80,wr>-20)),('Momentum (10)',mom,sg_(mom>0,mom<0))]
    mav=[]
    for nn in (9,21,50,200):
        e=_ema(c,nn)[-1]; sm_=_sma(c,nn)
        mav.append((f'EMA {nn}',e,sg_(px>e,px<e))); mav.append((f'SMA {nn}',sm_,sg_(px>sm_,px<sm_)))
    wm=_wma(c,20); mav.append(('WMA 20',wm,sg_(px>wm,px<wm)))
    def pack(rows):
        b=sum(1 for r in rows if r[2]=='Bullish'); se=sum(1 for r in rows if r[2]=='Bearish'); t=len(rows)
        return dict(rows=[[r[0],round(r[1],2),r[2]] for r in rows],b=b,s=se,t=t,score=round((b-se)/t,4))
    return dict(osc=pack(osc),mav=pack(mav))
METERS={key:meters_for(rows) for key,lab,rows in SER_TF}
M1=METERS['1D']
# pivots from previous session
_pv=cand['1Y'][-2]; PO,PH,PL,PC=_pv[1],_pv[2],_pv[3],_pv[4]; PR=PH-PL
def _piv_all():
    P=(PH+PL+PC)/3
    classic=[P+4*PR,P+3*PR,P+2*PR,P+PR,2*P-PL,P,2*P-PH,P-PR,P-2*PR,P-3*PR,P-4*PR]
    fr=[P+1.618*PR,P+1.382*PR,P+PR,P+.618*PR,P+.382*PR,P,P-.382*PR,P-.618*PR,P-PR,P-1.382*PR,P-1.618*PR]
    r4=PC+1.1*PR/2; r3=PC+1.1*PR/4
    cam=[r4+1.168*(r4-r3),r4,r3,PC+1.1*PR/6,PC+1.1*PR/12,P,PC-1.1*PR/12,PC-1.1*PR/6,PC-1.1*PR/4,PC-1.1*PR/2,None]
    cam[10]=cam[9]-1.168*(cam[8]-cam[9])
    wp=(PH+PL+2*PC)/4
    w=[wp+PR*2+PR,wp+2*PR+0,PH+2*(wp-PL),wp+PR,2*wp-PL,wp,2*wp-PH,wp-PR,PL-2*(PH-wp),wp-2*PR,wp-3*PR]
    w[0]=w[2]+PR; w[1]=w[2]; w[2]=PH+2*(wp-PL); w[1]=w[2]+PR*0; 
    w=[w[2]+PR*2,w[2]+PR,w[2],wp+PR,2*wp-PL,wp,2*wp-PH,wp-PR,PL-2*(PH-wp),PL-2*(PH-wp)-PR,PL-2*(PH-wp)-2*PR]
    X=PH+2*PL+PC if PC<PO else 2*PH+PL+PC if PC>PO else PH+PL+2*PC
    dm=[None,None,None,None,X/2-PL,X/4,X/2-PH,None,None,None,None]
    return {'Classic':classic,'Fibonacci':fr,'Camarilla':cam,'Woodie':w,'DeMark':dm}
PIVOTS={k:[None if v is None else round(v,2) for v in vals] for k,vals in _piv_all().items()}
PIV_LABELS=['Resistance 5','Resistance 4','Resistance 3','Resistance 2','Resistance 1','Pivot','Support 1','Support 2','Support 3','Support 4','Support 5']
def _zone(score): return 'Bearish' if score<-0.2 else 'Bullish' if score>0.2 else 'Neutral'
def sigbar(nb,nn,nu):
    t=max(1,nb+nn+nu)
    seg=''.join(f'<i class="{c}" style="flex:{v}" title="{lb}: {v}"></i>' for c,v,lb in (('r',nb,'Bearish'),('n',nn,'Neutral'),('g',nu,'Bullish')) if v>0)
    return f'<div class="sbar" role="img" aria-label="{nb} bearish, {nn} neutral, {nu} bullish">{seg}</div>'
def siglegend(nb,nn,nu):
    return f'<p class="slg"><span><i class="r"></i>Bearish <b class="num">{nb}</b></span><span><i class="n"></i>Neutral <b class="num">{nn}</b></span><span><i class="g"></i>Bullish <b class="num">{nu}</b></span></p>'
def gauge3(score,verdict):
    cx,cy,r=120,112,84
    pt=lambda a,rad=r:(cx+rad*math.cos(math.radians(a)),cy+rad*math.sin(math.radians(a)))
    def arc(a0,a1):
        x0,y0=pt(a0); x1,y1=pt(a1); return f'M{x0:.1f} {y0:.1f}A{r} {r} 0 0 1 {x1:.1f} {y1:.1f}'
    zi=0 if score<-0.2 else 2 if score>0.2 else 1
    segs=[(180,238,'r'),(242,298,'n'),(302,360,'g')]
    paths=''.join(f'<path class="sp-s {c}{" on" if i==zi else ""}" d="{arc(a0,a1)}"/>' for i,(a0,a1,c) in enumerate(segs))
    lx,ly=pt(180+0,r+0)
    labels=(f'<text class="sp-l" x="{cx-r}" y="{cy+22}" text-anchor="middle">Bearish</text>'
            f'<text class="sp-l" x="{cx}" y="{cy-r-14}" text-anchor="middle">Neutral</text>'
            f'<text class="sp-l" x="{cx+r}" y="{cy+22}" text-anchor="middle">Bullish</text>')
    sc=max(-1,min(1,score)); ang=sc/0.2*30 if abs(sc)<=0.2 else (30+(sc-0.2)/0.8*50 if sc>0 else -30+(sc+0.2)/0.8*50)
    return (f'<svg class="sp3" viewBox="0 0 240 140" role="img" aria-label="Technical summary: {verdict}">{paths}{labels}'
            f'<g class="sp-n" style="--a:{ang:.1f}deg"><line x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy-r+20}"/></g>'
            f'<circle class="sp-h" cx="{cx}" cy="{cy}" r="6"/></svg>')
def meter_card(cid,title,m,noun):
    z=_zone(m["score"]); zc={'Bearish':'neg','Bullish':'pos','Neutral':''}[z]; nn=m["t"]-m["b"]-m["s"]
    rows=''.join(f'<li><span>{n}</span><b class="num">{inr(v)}</b><em class="sg {"buy" if sg=="Bullish" else "sell" if sg=="Bearish" else "neu"}">{sg}</em></li>' for n,v,sg in m['rows'])
    return f'<div class="mcard" id="{cid}"><div class="mh"><h3>{title}</h3><b class="mz {zc}">{z}</b></div>{sigbar(m["s"],nn,m["b"])}{siglegend(m["s"],nn,m["b"])}<ul class="ml">{rows}</ul></div>'
def pivot_table(kind=None):
    kinds=list(PIVOTS)
    head=''.join(f'<th scope="col" class="num">{k}</th>' for k in kinds)
    body=''
    for i,lab in enumerate(PIV_LABELS):
        cells=''.join(f'<td class="num">{("–" if PIVOTS[k][i] is None else inr(PIVOTS[k][i]))}</td>' for k in kinds)
        body+=f'<tr class="{"pv" if lab=="Pivot" else ""}"><th scope="row">{lab}</th>{cells}</tr>'
    return f'<div class="ptw"><table class="ptbl ptall"><caption class="sr">Pivot points: Classic, Fibonacci, Camarilla, Woodie and DeMark</caption><thead><tr><th scope="col">Level</th>{head}</tr></thead><tbody>{body}</tbody></table></div>'
meters_chips=''.join(f'<button type="button" class="{"on" if k=="1D" else ""}" data-tf="{k}" aria-pressed="{"true" if k=="1D" else "false"}">{lab}</button>' for k,lab,_ in SER_TF)
pivot_chips=''.join(f'<button type="button" class="{"on" if k=="Classic" else ""}" data-pv="{k}" aria-pressed="{"true" if k=="Classic" else "false"}">{k}</button>' for k in PIVOTS)
# combined summary from both meters (1D)
mt_b=M1['osc']['b']+M1['mav']['b']; mt_s=M1['osc']['s']+M1['mav']['s']; mt_t=M1['osc']['t']+M1['mav']['t']
n_bull,n_bear,n_neu=mt_b,mt_s,mt_t-mt_b-mt_s
score=(mt_b-mt_s)/mt_t; verdict=_zone(score)
sum_gauge=gauge3(score,verdict)

# --- F&O (data contract: raw/fno.json; sample generated when absent)
import os,random
FNO_PATH=R+'raw/fno.json'
def make_sample():
    from math import log,sqrt,exp,erf
    cdf=lambda x:0.5*(1+erf(x/sqrt(2)))
    def bs(S,K,T,r,v,call):
        d1=(log(S/K)+(r+v*v/2)*T)/(v*sqrt(T)); d2=d1-v*sqrt(T)
        return S*cdf(d1)-K*exp(-r*T)*cdf(d2) if call else K*exp(-r*T)*cdf(-d2)-S*cdf(-d1)
    rnd=random.Random(7); T=25/365; r=0.065
    strikes=list(range(1240,1450,10))+[1460,1480,1500]
    opts=[]
    for k in strikes:
        iv=0.23+abs(k-ltp)/ltp*0.35; w=exp(-((k-ltp)/70)**2)
        row={'strike':k,'expiry':"29 Dec '26"}
        for side,call in (('ce',True),('pe',False)):
            px=max(0.05,round(bs(ltp,k,T,r,iv,call)*20)/20)
            row[side]={'ltp':px,'chgPct':round(rnd.uniform(-6,6),2),'oi':int(500*(2000+38000*w*rnd.uniform(.5,1.4))*(1.4 if (call and k>ltp) or (not call and k<ltp) else .7)/10)*10//10*10,'oiChgPct':round(rnd.uniform(-8,8),2),'vol':int(300*(1500+20000*w*rnd.uniform(.4,1.3))/10)*10,'iv':round(iv*100,1)}
        opts.append(row)
    fut=[]
    for lab,days in (("29 Dec '26",25),("25 Jan '27",52)):
        px=round(ltp*exp(r*days/365)*20)/20; fut.append({'expiry':lab,'price':px,'chg':round(rnd.uniform(-1.5,1.5),2)})
    for f in fut: f['chgPct']=round(f['chg']/f['price']*100,2)
    return {'sample':True,'lot':500,'futures':fut,'options':opts}
if os.path.exists(FNO_PATH): FNO=json.load(open(FNO_PATH))
else:
    FNO=make_sample(); json.dump(FNO,open(R+'raw/fno.sample.json','w'),indent=1)
FNO_SAMPLE=bool(FNO.get('sample'))
lot=FNO['lot']; opts=FNO['options']
tcall=sum(o['ce']['oi'] for o in opts); tput=sum(o['pe']['oi'] for o in opts); pcr=tput/tcall
atm=min(opts,key=lambda o:abs(o['strike']-ltp))
def pain(k): return sum(max(0,k-o['strike'])*o['ce']['oi']+max(0,o['strike']-k)*o['pe']['oi'] for o in opts)
maxpain=min((o['strike'] for o in opts),key=pain)
straddle=atm['ce']['ltp']+atm['pe']['ltp']; atm_iv=(atm['ce']['iv']+atm['pe']['iv'])/2
pcr_txt=('More call than put open interest, which usually means more call writing and a cautious tilt.' if pcr<0.7 else 'More put than call open interest, which usually means more put writing and a supportive tilt.' if pcr>1.2 else 'Put and call open interest are fairly balanced.')
def sgn(v,f='{:+.2f}'): return f.format(v)
def cmp_(v): return f'{v/1e7:.2f}Cr' if v>=1e7 else f'{v/1e5:.2f}L' if v>=1e5 else f'{v/1e3:.1f}K' if v>=1e3 else str(int(v))
def dual(v): return f'<span class="f">{inr(v,0)}</span><span class="cp">{cmp_(v)}</span>'
fut_cards=''.join(f'<div class="fut"><div><b>RELIANCE Fut</b><small>{f["expiry"]}</small><small>Lot {lot} · Value ₹{inr(f["price"]*lot/1e5,2)}L</small></div><div class="r"><b class="num">₹{inr(f["price"])}</b><small class="{"pos" if f["chg"]>=0 else "neg"}">{f["chg"]:+.2f} ({f["chgPct"]:+.2f}%)</small><small>{(f["price"]/ltp-1)*100:+.2f}% vs spot</small></div></div>' for f in FNO['futures'])
contracts=[]
for oo in opts:
    for side,name in (('ce','Call'),('pe','Put')):
        contracts.append((name,oo,oo[side]))
top=sorted(contracts,key=lambda x:-x[2]['vol'])[:10]
def cc(v): return 'pos' if v>=0 else 'neg'
top_rows=''.join(f'<tr data-t="{n.lower()}" data-p="{c["ltp"]}" data-o="{c["oi"]}" data-v="{c["vol"]}"><td><b><span class="sy">RELIANCE </span>{o["strike"]} {n}</b><small>{o["expiry"]}</small></td><td class="num"><b>₹{inr(c["ltp"])}</b><small class="{cc(c["chgPct"])}">{c["chgPct"]:+.2f}%</small></td><td class="num"><b>{dual(c["oi"])}</b><small class="{cc(c["oiChgPct"])}">{c["oiChgPct"]:+.2f}%</small></td><td class="num">{dual(c["vol"])}</td></tr>' for n,o,c in top)
maxoi=max(max(o['ce']['oi'],o['pe']['oi']) for o in opts)
ai=opts.index(atm); lo_i=max(0,ai-6); hi_i=min(len(opts),ai+7)
def ladder_row(i,o):
    far='' if lo_i<=i<hi_i else ' far'; at=' atm' if o is atm else ''
    itmc=' itm' if o['strike']<ltp else ''; itmp=' itm' if o['strike']>ltp else ''
    return f'<tr class="lr{at}{far}"{" hidden" if far else ""}><td class="oic{itmc}"><span class="ob c" style="width:{o["ce"]["oi"]/maxoi*100:.0f}%"></span><b class="num">{dual(o["ce"]["oi"])}</b></td><td class="num{itmc}">{inr(o["ce"]["ltp"])}</td><td class="sk num">{o["strike"]}</td><td class="num{itmp}">{inr(o["pe"]["ltp"])}</td><td class="oic{itmp}"><span class="ob p" style="width:{o["pe"]["oi"]/maxoi*100:.0f}%"></span><b class="num">{dual(o["pe"]["oi"])}</b></td></tr>'
ladder_rows=''.join(ladder_row(i,o) for i,o in enumerate(opts))
put_w=tput/(tput+tcall)*100
fno_stats=''.join(f'<div><span>{k}</span><b class="num">{v}</b></div>' for k,v in [('Expiry',opts[0]['expiry']),('Lot size',str(lot)),('ATM strike',str(atm['strike'])),('ATM IV',f'{atm_iv:.1f}%'),('ATM straddle',f'₹{inr(straddle)}'),('Max pain',str(maxpain))])
sample_note=''
compact_mcap=f'₹{mcap/1e5:.2f}L Cr'
chips=[('Market cap',compact_mcap),('P/E (TTM)',f'{pe:.2f}'),('52W range',f'{inr(w52l,0)}–{inr(w52h,0)}'),('Dividend yield',f"{fd['divYield']:.2f}%"),('ROE',f"{fd['roe']:.2f}%"),('1Y return',f'{ret1y:+.1f}%')]
key_chips=''.join(f'<div class="kc"><span>{k}</span><b class="num{" neg" if k=="1Y return" and ret1y<0 else " pos" if k=="1Y return" else ""}">{v}</b></div>' for k,v in chips)

# --- quick read, rsi gauge, dividend chart, takeaways
pe_gap=(pe/fd['indPe']-1)*100
def _qcard(label,val,suf,ctx):   # minimal Quick read card; degrades to "–" when data is missing
    ok=val not in (None,'')
    return (f'<div class="qc"><span class="ql">{label}</span><b class="num">{val if ok else "–"}'+(f' <small>{suf}</small>' if ok and suf else '')
            +f'</b><p>{(ctx or "&nbsp;") if ok else "Not available yet"}</p></div>')
_fyq=f"FY{str(yrs[-1])[2:]}"
_ind=fd.get('indPe')
qr_html=('<div class="qr qr2">'
 +_qcard('P/E ratio',f'{pe:.2f}' if pe else None,'TTM',(f'{abs(pe_gap):.0f}% {"above" if pe_gap>0 else "below"} industry ({_ind:.2f})' if _ind else 'Industry P/E not available'))
 +_qcard('Dividend yield',f'{fd["divYield"]:.2f}%' if fd.get('divYield') is not None else None,_fyq,(f'₹{divs[0][1]:g} per share' if divs and divs[0][1] else None))
 +_qcard('Debt to equity',f'{de:.2f}×' if de is not None else None,_fyq,'Consolidated')
 +'</div>')
rsi_pos=max(0,min(100,rsi))
rsi_gauge=f'<div class="rg"><div class="rgt"><span>RSI (14)</span><b class="num">{rsi:.1f} · {rsi_lbl}</b></div><div class="rgb"><i style="left:{rsi_pos:.1f}%"></i></div><div class="rgl"><span>Oversold 30</span><span>Overbought 70</span></div></div>'
dmax=max(d_ for _,d_ in divs)
div_chart='<div class="dch"><div class="dht"><b>Dividend per share</b><span>₹ per share, by financial year</span></div><div class="dbars">'+''.join(f'<div class="db" tabindex="0" data-tip="FY{str(y_)[2:]} · ₹{d_:g} per share"><span class="num">₹{d_:g}</span><i style="--r:{d_/dmax:.3f}"></i><em>FY{str(y_)[2:]}</em></div>' for y_,d_ in sorted(divs))+'</div></div>'
shp=SH[0]['h'][1][1]
takeaways=[f'Reliance Industries trades at <strong>₹{inr(ltp)}</strong>, {"up" if up else "down"} {abs(pct):.2f}% from the previous close of ₹{inr(prev)}.',
 f'The 52-week range is ₹{inr(w52l)} to ₹{inr(w52h)}; the price is {abs((ltp/w52h-1)*100):.1f}% below the 52-week high.',
 f'P/E is {pe:.2f} against an industry P/E of {fd["indPe"]:.2f}; market cap is ₹{mcap_cr} Cr.',
 f'FY{str(yrs[-1])[2:]} consolidated revenue was ₹{inr(rev[-1],0)} Cr ({g1(rev):+.1f}% year on year) and profit ₹{inr(pro[-1],0)} Cr ({g1(pro):+.1f}%).',
 f'Promoters held {shp:.2f}% in {SH[0]["q"]}; dividend yield is {fd["divYield"]:.2f}%.']
take_html=''.join(f'<li>{t}</li>' for t in takeaways)
steps=[('Open an account','Open a free Demat and trading account with Indiabulls Securities.'),('Complete KYC','Finish your KYC online with PAN and Aadhaar.'),('Add funds','Add money to your trading account.'),('Search RELIANCE','Find Reliance Industries in the app or on the web.'),('Place your order','Choose a delivery or intraday order and confirm.')]
steps_html=''.join(f'<li><span class="sn">{i+1}</span><div><b>{a}</b><p>{b}</p></div></li>' for i,(a,b) in enumerate(steps))
cmp_links=''.join(f'<a href="/stock/{p["slug"]}">Reliance vs {html.escape(p["symbol"])}</a>' for p in peers[:5])

# --- optional modules (raw/extra.json); ephemeral sample only where flagged
import random as _r
EX=json.load(open(R+'raw/extra.json')) if os.path.exists(R+'raw/extra.json') else {}
if 'peers' not in EX and os.path.exists(R+'raw/peer_ratios.json'): EX['peers']=json.load(open(R+'raw/peer_ratios.json'))
SAMPLE_MODS=[]
def stag(): return '<span class="stag" title="Sample data. Connect your market data feed.">Sample</span>'
rr=_r.Random(11)
if 'depth' not in EX:
    SAMPLE_MODS.append('depth')
    bids=[[round(ltp-0.1*(i+1),2),rr.randint(300,4200)] for i in range(5)]; asks=[[round(ltp+0.1*(i+1),2),rr.randint(150,3600)] for i in range(5)]
    EX['depth']={'sample':True,'bid':bids,'ask':asks,'bidTotal':sum(q for _,q in bids)*rr.randint(900,1300),'askTotal':sum(q for _,q in asks)*rr.randint(900,1300)}
if 'circuit' not in EX:
    SAMPLE_MODS.append('circuit')
    import math
    EX['circuit']={'sample':True,'lower':math.ceil(prev*0.9*10)/10,'upper':math.floor(prev*1.1*10)/10}
dp=EX['depth']; tb,ta=dp['bidTotal'],dp['askTotal']; bp=tb/(tb+ta)*100
mx_q=max([q for _,q in dp['bid']]+[q for _,q in dp['ask']])
dp_rows=''.join(f'<tr><td class="num bp">{inr(b[0])}</td><td class="num bq" style="--w:{b[1]/mx_q*100:.0f}%">{inr(b[1],0)}</td><td class="num ap">{inr(a_[0])}</td><td class="num aq" style="--w:{a_[1]/mx_q*100:.0f}%">{inr(a_[1],0)}</td></tr>' for b,a_ in zip(dp['bid'],dp['ask']))
depth_html=f'''<section class="blk" id="depth" style="padding-top:28px"><h2>Market depth</h2>
      <div class="dpc"><div class="dpt"><div><span>Buy orders</span><b class="num">{bp:.2f}%</b></div><div class="r"><span>Sell orders</span><b class="num">{100-bp:.2f}%</b></div></div>
      <div class="dpbar" role="img" aria-label="Buy orders {bp:.0f} percent, sell orders {100-bp:.0f} percent"><i class="b" title="Buy orders {bp:.1f}%" style="width:{bp:.2f}%"></i><i class="s" title="Sell orders {100-bp:.1f}%" style="width:{100-bp:.2f}%"></i></div>
      <div class="tw dpw"><table class="dptbl"><caption class="sr">Top five bid and ask prices with quantities</caption><thead><tr><th scope="col">Bid price</th><th scope="col">Qty</th><th scope="col">Ask price</th><th scope="col">Qty</th></tr></thead><tbody>{dp_rows}</tbody><tfoot><tr><th scope="row">Bid total</th><td class="num">{inr(tb,0)}</td><th scope="row">Ask total</th><td class="num">{inr(ta,0)}</td></tr></tfoot></table></div></div></section>'''
depth_html=depth_html.replace('</section>',f'<p class="note">Updated {asof}</p></section>',1)
circ=EX['circuit']
circ_html=f'<div><span>Lower circuit</span><b class="num">{inr(circ["lower"])}</b></div><div><span>Upper circuit</span><b class="num">{inr(circ["upper"])}</b></div>'
circ_note=''
# real total volume, last 5 completed sessions (from candle feed)
ds_={}
for r_ in cand['1Y']:
    d_=r_[0][:10]
    if d_<dk[-1]: ds_[d_]=ds_.get(d_,0)+r_[5]
v5=sorted(ds_.items())[-5:]
vavg=sum(v for _,v in v5)/5; vmax=max(v for _,v in v5)
deliv=EX.get('delivery') or [{'deliv':int(v*pc)} for (_,v),pc in zip(v5,[.56,.52,.49,.55,.5366])]
def dd(d_): y_,m_,day=d_.split('-'); return f'{int(day)} {MON[int(m_)-1]}'
cmv=lambda v: f'{v/1e7:.2f}Cr' if v>=1e7 else f'{v/1e5:.2f}L' if v>=1e5 else f'{v/1e3:.1f}K'
cmh=lambda v: (f'{v/1e7:.2f}<small>Cr</small>' if v>=1e7 else f'{v/1e5:.2f}<small>L</small>' if v>=1e5 else f'{v/1e3:.1f}<small>K</small>')
vbars=''.join(f'<div class="vb" tabindex="0" data-tip="{dd(d_)} · {cmv(v)} traded'+(f' · {deliv[k]["deliv"]/v*100:.1f}% delivery' if deliv else '')+f'"><b class="vl" style="bottom:calc(40px + (100% - 40px) * {v/vmax:.3f} + 4px)">{cmv(v)}</b><i class="t" style="height:{v/vmax*100:.0f}%"></i>'+(f'<i class="d" style="height:{deliv[k]["deliv"]/vmax*100:.0f}%"></i>' if deliv else '')+f'<span>{dd(d_)}'+(f'<em>{deliv[k]["deliv"]/v*100:.0f}%</em>' if deliv else '')+'</span></div>' for k,(d_,v) in enumerate(v5))
vtoday=vol; ins=[f'Highest volume in the last 5 sessions was {inr(max(v5,key=lambda x:x[1])[1],0)} shares on {dd(max(v5,key=lambda x:x[1])[0])}.',f'Today\'s volume so far is {inr(vtoday,0)} shares, {abs((vtoday/vavg-1)*100):.0f}% {"above" if vtoday>vavg else "below"} the 5-session average of {inr(vavg,0)}.']
_lt=v5[-1][1]; _ld=deliv[-1]['deliv']; _dp=[d['deliv']/v for d,(_,v) in zip(deliv,v5)]
ins=[f'Highest delivery percentage in 5 sessions was {max(_dp)*100:.1f}% on {dd(v5[_dp.index(max(_dp))][0])}.',f'Latest delivery percentage of {_ld/_lt*100:.1f}% is {"above" if _ld/_lt>sum(_dp)/5 else "below"} the 5-session average of {sum(_dp)/5*100:.1f}%.']+ins
vol_html=f'<div class="tc"><div class="vhd"><b>Last 5 sessions</b><span><i class="lg t"></i>Total volume <i class="lg d"></i>Delivery volume</span></div><div class="dvs"><div><span><i class="lf">Total traded<br class="m"> volume</i><i class="ls">Total volume</i></span><b class="num vfull">{inr(_lt,0)}</b><b class="num vcmp">{cmh(_lt)}</b></div><div><span><i class="lf">Delivery<br class="m"> volume</i><i class="ls">Delivery</i></span><b class="num vfull">{inr(_ld,0)}</b><b class="num vcmp">{cmh(_ld)}</b></div><div><span><i class="lf">Delivery<br class="m"> percentage</i><i class="ls">Delivery %</i></span><b class="num">{_ld/_lt*100:.2f}%</b></div></div><div class="vbars">{vbars}</div><p class="note vnote">Percentage under each date is the delivery share of that day\'s traded volume.</p><ul class="ins">'+''.join(f'<li>{i}</li>' for i in ins)+'</ul></div>'
# news / mf / events / quarterly / peer ratios (only when supplied)
news_html=''; 
if EX.get('news'): news_html='<div class="news">'+''.join(f'<article class="ni"><div class="nm"><span>{html.escape(n["source"])}</span><span>· {html.escape(n["age"])}</span></div><p class="nt">{html.escape(n["text"])}</p></article>' for n in EX['news'])+'</div>'
mf_html=''
if EX.get('mf'):
    _mfr=lambda f:f'<tr><td><span class="fav" style="color:{["#D7263D","#1F6FEB","#B45309","#0B7A3B","#6B4FBB"][len(f["name"])%5]}">{html.escape(f["name"][0])}</span><span class="fn">{html.escape(f["name"])}</span></td><td class="num">{f["aum"]:.2f}</td></tr>'
    mf_html='<section class="blk" id="mf"><h2>Mutual funds holding Reliance ('+str(len(EX['mf']))+')</h2><div class="sc"><div class="tw"><table><caption class="sr">Mutual funds that hold Reliance Industries</caption><thead><tr><th scope="col">Fund name</th><th scope="col">AUM%</th></tr></thead><tbody>'+''.join(_mfr(f) for f in EX['mf'][:4])+'</tbody><tbody id="mfMore" hidden>'+''.join(_mfr(f) for f in EX['mf'][4:])+'</tbody></table></div>'+('<button type="button" class="seemore" id="mfSeeMore" aria-expanded="false">See more<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m9 6 6 6-6 6"/></svg></button>' if len(EX['mf'])>4 else '')+'</div></section>'
ev_dated=''
EV_CAT={'Quarterly Result':'results','Annual Result':'results','Dividend':'dividends','Bonus':'bonus','Stock Split':'bonus','Rights Issue':'rights','AGM':'meetings','EGM':'meetings','Board Meeting':'meetings','Demerger':'other','Merger':'other','Buyback':'other'}
EV_CHIPS=[('all','All'),('results','Results'),('dividends','Dividends'),('bonus','Bonus and split'),('rights','Rights'),('meetings','Meetings'),('other','Other')]
if EX.get('events'):
    yrs_e=sorted({e['date'][:4] for e in EX['events']},reverse=True); out=''
    for y_ in yrs_e:
        out+=f'<div class="evyr" data-y="{y_}"><h3 class="evy">{y_}</h3>'
        for e in sorted([e for e in EX['events'] if e['date'][:4]==y_],key=lambda e:e['date'],reverse=True):
            y2,m2,d2=e['date'].split('-')
            if e.get('amount'): right=f'<span class="evr"><b class="num">\u20b9{e["amount"]:g}</b><small>per share</small></span>'
            elif e.get('v'): right=f'<span class="evr"><b>{html.escape(e["v"])}</b><small>{html.escape(e.get("vl",""))}</small></span>'
            else: right='<a class="evl" href="@@TAB:overview@@#financials">View financials</a>'
            out+=f'<div class="evd" data-c="{EV_CAT.get(e["type"],"other")}"><span class="evb"><b>{int(d2)}</b><small>{MON[int(m2)-1]}</small></span><span class="evm"><b>{html.escape(e["type"] if e["type"] in ("AGM","EGM") else e["type"][:1]+e["type"][1:].lower())}'+('<em class="evs">Upcoming</em>' if e['date']>ts[:10] else '')+f'</b><small>{html.escape(e.get("sub",""))}</small></span>{right}</div>'
        out+='</div>'
    _present={EV_CAT.get(e['type'],'other') for e in EX['events']}
    chips=''.join(f'<button type="button" class="{"on" if k=="all" else ""}" data-ef="{k}" aria-pressed="{"true" if k=="all" else "false"}">{n}</button>' for k,n in EV_CHIPS)
    ev_dated=f'<div class="seg evf" id="evf" role="group" aria-label="Filter events by type">{chips}</div><div id="evlist">{out}</div><p class="note" id="evempty" hidden>No events of this type announced for Reliance Industries.</p>'

AN=None  # Analyst estimates section removed
analyst_html=''
if AN:
    _t=AN['buy']+AN['hold']+AN['sell']; _up=(AN['avg']/ltp-1)*100
    analyst_html=f'''<section class="blk" id="analyst"><h2>Analyst estimates</h2><p class="sec-d">Based on {AN['count']} analysts covering the stock.</p>
      <div class="anr"><div class="anb"><div class="ans" role="img" aria-label="{AN['buy']} buy, {AN['hold']} hold, {AN['sell']} sell"><i class="b" title="Buy: {AN['buy']} analysts ({AN['buy']/_t*100:.0f}%)" style="width:{AN['buy']/_t*100:.1f}%"></i><i class="h" title="Hold: {AN['hold']} analysts ({AN['hold']/_t*100:.0f}%)" style="width:{AN['hold']/_t*100:.1f}%"></i><i class="s" title="Sell: {AN['sell']} analysts ({AN['sell']/_t*100:.0f}%)" style="width:{AN['sell']/_t*100:.1f}%"></i></div>
      <div class="anl"><span><i class="b"></i>Buy <b class="num">{AN['buy']/_t*100:.0f}%</b></span><span><i class="h"></i>Hold <b class="num">{AN['hold']/_t*100:.0f}%</b></span><span><i class="s"></i>Sell <b class="num">{AN['sell']/_t*100:.0f}%</b></span></div></div>
      <div class="fgrid2"><div><span>Lowest target</span><b class="num">₹{inr(AN['low'],0)}</b></div><div><span>Average target</span><b class="num">₹{inr(AN['avg'],0)}</b><small class="{'pos' if _up>=0 else 'neg'}">{_up:+.1f}% from current price</small></div><div><span>Highest target</span><b class="num">₹{inr(AN['high'],0)}</b></div></div></div>
      <p class="note">Analyst targets are opinions and may change. They are not investment advice.</p></section>'''
has_q=bool(EX.get('quarterly'))
peer_x=EX.get('peers',{})
# --- footer link data from the live site
ibh=open(R+'raw/ib.html',errors='ignore').read()
blog=[]; seenb=set()
for h,t in re.findall(r'<a[^>]+href="(/blog/[^"#?]+)"[^>]*>(.*?)</a>',ibh,re.S):
    t=re.sub(r'<[^>]+>','',t).strip()
    if h not in seenb and t and len(t)<60: seenb.add(h); blog.append((h,t))
blog=blog[:12]
calc=[('/calculators/sip-calculator','SIP calculator'),('/calculators/lumpsum-calculator','Lumpsum calculator'),('/calculators/step-up-sip-calculator','Step-up SIP calculator'),('/calculators/swp-calculator','SWP calculator'),('/calculators/brokerage-calculator','Brokerage calculator'),('/calculators/cagr-calculator','CAGR calculator'),('/calculators/fd-calculator','FD calculator'),('/calculators/ppf-calculator','PPF calculator'),('/calculators/emi-calculator','EMI calculator'),('/calculators/income-tax-calculator','Income tax calculator'),('/calculators/retirement-calculator','Retirement calculator')]
lk=lambda L:''.join(f'<a href="{h}">{html.escape(t)}</a>' for h,t in L)
stocks_links=lk([('/stock/'+p['slug'],p['compName']) for p in peers])
ONB='https://stocks-onboarding.indiabullssecurities.com'; LOGIN='https://login.indiabullssecurities.com'

# --- generated blocks
def kvr(k,v,tip): return f'<div class="fr"><span class="k">{k}<i class="inf" tabindex="0" data-d="{html.escape(tip)}">i</i></span><b class="num">{v}</b></div>'
_fr=([
 kvr('Market cap',f'₹{inr(mcap,0)}Cr','Total value of all shares: price multiplied by shares outstanding.'),
 kvr('ROE',f"{fd['roe']:.2f}%",'Profit earned for every rupee of shareholder equity.'),
 kvr('P/E ratio (TTM)',f'{pe:.2f}','Price divided by earnings per share of the last 12 months.'),
 kvr('EPS (TTM)',f"{eps:.2f}",'Net profit per share of the last 12 months.'),
 kvr('P/B ratio',f'{pb:.2f}','Price divided by book value per share.'),
 kvr('Dividend yield',f"{fd['divYield']:.2f}%",'Annual dividend as a percentage of price.'),
 kvr('Industry P/E',f"{fd['indPe']:.2f}",'Average P/E of stocks in the same industry.'),
 kvr('Book value',f'{bv:.2f}','Consolidated net worth per share (FY25).'),
 kvr('Debt to equity',f'{de:.2f}','Total debt divided by shareholder equity (consolidated, FY25).'),
 kvr('Face value',f"{fd['faceValue']}",'Nominal value of one share on the books.')])
fund_keys=''.join(f'<div class="fk"><span>{l}</span><b class="num">{v}</b></div>' for l,v in [('Market cap',f'₹{inr(mcap,0)}Cr'),('P/E ratio (TTM)',f'{pe:.2f}'),('ROE',f"{fd['roe']:.2f}%")])
fund_rows=''.join(_fr)
def pbar(lo_,hi_,cur,l1,l2):
    pos=max(0,min(100,(cur-lo_)/(hi_-lo_)*100)) if hi_>lo_ else 50
    al='l' if pos<14 else 'r' if pos>86 else 'c'
    return f'<div class="pr"><div><span>{l1}</span><b class="num">{inr(lo_)}</b></div><div class="r"><span>{l2}</span><b class="num">{inr(hi_)}</b></div></div><div class="pbar" style="--p:{pos:.1f}%"><i class="{al}" style="left:{pos:.1f}%" data-v="₹{inr(cur)}"></i></div>'
perf_html=pbar(lo,hi,ltp,"Today’s low","Today’s high")+pbar(w52l,w52h,ltp,"52-week low","52-week high")+f'<p class="pnote"><b class="neg">{abs((ltp/w52h-1)*100):.1f}% below</b> the 52-week high · <b class="pos">{(ltp/w52l-1)*100:.1f}% above</b> the 52-week low</p>'
p3_html=f'<div class="p3"><div><span>Open price</span><b class="num">{inr(o)}</b></div><div><span>Previous close</span><b class="num">{inr(prev)}</b></div><div><span>Live volume</span><b class="num">{inr(vol,0)}</b></div>{circ_html}</div>'
_cl,_cu=circ["lower"],circ["upper"]; _cp=max(0,min(100,(ltp-_cl)/(_cu-_cl)*100)) if _cu>_cl else 50
_dchg=ltp-prev; _dp=_dchg/prev*100; _dc='pos' if _dchg>=0 else 'neg'
tdet_html=(f'<div class="tdv"><h3>Trading details</h3><div class="tdv-g"><div><span>Open price</span><b class="num">{inr(o)}</b></div><div><span>Previous close</span><b class="num">{inr(prev)}</b></div><div><span>Day change</span><b class="num {_dc}">{"+" if _dchg>=0 else "-"}{inr(abs(_dchg))} ({abs(_dp):.2f}%)</b></div><div><span>Volume today</span><b class="num">{inr(vol,0)}</b></div><div><span>Lower circuit</span><b class="num">{inr(_cl)}</b></div><div><span>Upper circuit</span><b class="num">{inr(_cu)}</b></div></div></div>')
_rt=''.join(f'<div class="rt"><span>{k}</span><b class="num {"pos" if v>=0 else "neg"}">{"+" if v>=0 else ""}{v:.1f}%</b></div>' for k,v in rets)
rtn_html=f'<div class="rtv"><h3>Returns <small>to latest price</small></h3><div class="rts">{_rt}</div></div>'
def pe_cells(p):
    x=EX.get('peers',{}).get(p['symbol'])
    f2=lambda v:'–' if v is None else f'{v:.2f}'
    return f'<td class="num">{f2(x.get("pe"))}</td><td class="num">{f2(x.get("pb"))}</td>' if x else '<td class="num">–</td><td class="num">–</td>'
def peer_row(p):
    c=p['chgPer']; pos=max(0,min(100,(p['ltp']-p['week52Low'])/(p['week52High']-p['week52Low'])*100))
    ini=html.escape(p['symbol'][0])
    return f'<tr><td><a class="co" href="/stock/{p["slug"]}"><img src="{p["logoUrl"]}" alt="" width="32" height="32" loading="lazy" onerror="this.outerHTML=\'<span class=lg>{ini}</span>\'"><span><b>{html.escape(p["compName"].replace(" Ltd","").replace(" Limited",""))}</b><small>{html.escape(p["symbol"])}</small></span></a></td><td class="num"><b>₹{inr(p["ltp"])}</b><small class="{"pos" if c>=0 else "neg"}">{"+" if c>=0 else ""}{p["chg"]:.2f} ({abs(c):.2f}%)</small></td><td><div class="mr2" role="img" title="{pos:.0f}% of the way from 52-week low to high" aria-label="Price is {pos:.0f} percent of the way from the 52-week low to the high"><span>L</span><div class="trk"><i style="left:{pos:.0f}%"></i></div><span>H</span></div></td><td class="num">{inr(p["mCap"],2)}</td>{pe_cells(p)}</tr>'
peers_main=''.join(peer_row(p) for p in peers[:4]); peers_more=''.join(peer_row(p) for p in peers[4:])
ev_html=''.join(f'<details class="evc"><summary><span class="evb"><b>FY{str(y_)[2:]}</b><small>Year</small></span><span class="evm"><b>Dividend</b><small>Declared</small></span><span class="evr"><b class="num">₹{d_:g}</b><small>per share</small></span><svg class="chev" viewBox="0 0 24 24" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg></summary><div class="evx"><div><span>Dividend amount</span><b class="num">₹{d_:g} per share</b></div><div><span>Financial year</span><b>FY{str(y_)[2:]}</b></div><p>For each share you hold, you will receive ₹{d_:g}.</p></div></details>' for y_,d_ in divs)
FIN['rev_d']=rev; 
def _afrows(rows,ys): return [{'n':n,'v':[g(y_) for y_ in ys]} for n,g in rows]
_ys=sorted(yrs)
_pl=_afrows(pl,_ys)
for r_ in _pl:
    if r_['n'] in ('Total income','Total expenditure'): r_['x']=1
_pl=[dict(r_,n={'Total income':'Revenue','Total expenditure':'Expenses'}.get(r_['n'],r_['n'])) for r_ in _pl if r_['n'] not in ('Sales turnover','Net sales','Other income')]
# --- P&L: add the bridge between profit before tax and net profit so the column adds up
_i=[i for i,r_ in enumerate(_pl) if r_['n']=='Net profit'][0]
_pl.insert(_i,{'n':'Minority interest & other items','v':[IS[y_]['reportedNetProfit']-(IS[y_]['profitBeforeTax']-IS[y_]['tax']) for y_ in _ys]})
for r_ in _pl:
    if r_['n'] in ('Operating profit','Profit before tax','Net profit'): r_['t']=1
# --- Balance sheet: liabilities and assets each add up to the total
def _b(y_,k): return BS[y_]['sourceOfFunds'][k]
def _a(y_,k): return BS[y_]['applicationOfFunds'][k]
_bs=[{'h':'Liabilities'},
 {'n':'Share capital','v':[_b(y_,'shareCapital') for y_ in _ys]},
 {'n':'Reserves','v':[_b(y_,'reservesTotal') for y_ in _ys]},
 {'n':'Net worth','v':[_b(y_,'totalShareholdersFunds') for y_ in _ys],'x':1,'t':1},
 {'n':'Total debt','v':[_b(y_,'totalDebt') for y_ in _ys],'x':1},
 {'n':'Other liabilities','v':[_b(y_,'totalLiab')-_b(y_,'totalShareholdersFunds')-_b(y_,'totalDebt') for y_ in _ys]},
 {'n':'Total liabilities','v':[_b(y_,'totalLiab') for y_ in _ys],'t':1},
 {'h':'Assets'},
 {'n':'Net block','v':[_a(y_,'netBlock') for y_ in _ys]},
 {'n':'Capital work in progress','v':[_a(y_,'capitalWip') for y_ in _ys]},
 {'n':'Investments','v':[BS[y_]['investments'] for y_ in _ys]},
 {'n':'Net current assets','v':[BS[y_]['netCurrentAssets'] for y_ in _ys]},
 {'n':'Other assets','v':[BS[y_]['totalAssets']-_a(y_,'netBlock')-_a(y_,'capitalWip')-BS[y_]['investments']-BS[y_]['netCurrentAssets'] for y_ in _ys]},
 {'n':'Total assets','v':[BS[y_]['totalAssets'] for y_ in _ys],'t':1}]
_cf=_afrows(cfr,_ys)
for r_ in _cf:
    if r_['n'] in ('Operating activities','Investing activities'): r_['x']=1
    if r_['n']=='Net change in cash': r_['t']=1
_ns=[IS[y_]['income']['netSales'] for y_ in _ys]; _np=[IS[y_]['reportedNetProfit'] for y_ in _ys]; _op=[IS[y_]['operatingProfit'] for y_ in _ys]
_ratio=[{'n':'Operating margin','u':'%','v':[round(o/n_*100,2) for o,n_ in zip(_op,_ns)]},{'n':'Net margin','u':'%','v':[round(o/n_*100,2) for o,n_ in zip(_np,_ns)]},{'n':'Earnings per share (diluted)','u':'d','v':[round(o*1e7/shares,2) for o in _np]},{'n':'Dividends per share','u':'d','v':[IS[y_]['dividend']['dividendPerShare'] for y_ in _ys]}]
_afq=None
if EX.get('quarterly'):
    _q=EX['quarterly']; _afq={'l':_q['labels'],'pl':[{'n':'Revenue','v':_q['revenue'],'x':1},{'n':'Net profit','v':_q['profit'],'x':1}],'ratio':[{'n':'Net margin','u':'%','v':[round(b/a*100,2) if a else 0 for a,b in zip(_q['revenue'],_q['profit'])]}]}
af_json=json.dumps({'y':{'l':['FY%02d'%(y_%100) for y_ in _ys],'pl':_pl,'bs':_bs,'cf':_cf,'ratio':_ratio},'q':None})  # yearly only: quarterly removed v7.5
fin_json=json.dumps({'y':{'l':FIN['l'],'rev':rev,'profit':pro},'q':None})  # yearly only
sh_json=json.dumps(SH); sh_cols=['#9CA3AF','var(--v3)','var(--gfx-up)','var(--v1)','var(--v2)']
DATA={k:{'base':(prev if k=='1D' else v[0][1]),'c':[[r[0][:16],r[1],r[2],r[3],r[4],r[5]] for r in v]} for k,v in cand.items()}
ico=dict(
 link='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M10 13a5 5 0 0 0 7 0l3-3a5 5 0 0 0-7-7l-1 1"/><path d="M14 11a5 5 0 0 0-7 0l-3 3a5 5 0 0 0 7 7l1-1"/></svg>',
 bell='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10 21a2 2 0 0 0 4 0"/></svg>',
 mark='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 3h12v18l-6-4-6 4z"/></svg>',
 cal='<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/><path d="m9 15 2 2 4-4"/></svg>',
 chev='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m9 6 6 6-6 6"/></svg>',
 info='<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/></svg>',
 candle='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 4v16M16 3v18"/><rect x="6" y="8" width="4" height="7" rx="1"/><rect x="14" y="7" width="4" height="9" rx="1"/></svg>',
 term='<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="4" width="18" height="13" rx="2"/><path d="M8 21h8M12 17v4"/><path d="m7 12 3-3 3 2 4-4"/></svg>',
 search='<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg>',
 build='<svg viewBox="0 0 120 100" aria-hidden="true"><rect x="38" y="14" width="44" height="74" rx="4" fill="var(--elev)" stroke="var(--accent)" stroke-width="2"/><rect x="48" y="26" width="8" height="8" fill="var(--accent)" opacity=".7"/><rect x="64" y="26" width="8" height="8" fill="var(--accent)" opacity=".7"/><rect x="48" y="44" width="8" height="8" fill="var(--accent)" opacity=".5"/><rect x="64" y="44" width="8" height="8" fill="var(--accent)" opacity=".5"/><rect x="48" y="62" width="8" height="8" fill="var(--accent)" opacity=".35"/><rect x="64" y="62" width="8" height="8" fill="var(--accent)" opacity=".35"/><path d="M20 88h80" stroke="var(--line)" stroke-width="2"/></svg>')

CSS=r'''
:root,:root[data-theme="dark"]{--bg:#131316;--card:#131316;--elev:#131316;--surf:#1E1E24;--line:rgba(255,255,255,.1);--line2:rgba(255,255,255,.06);--tx:#F9FAFB;--tx2:#D1D5DB;--mut:#9CA3AF;--accent:#17D061;--accent-ink:#031409;--down:#F26B50;--pos:#17D061;--neg:#F87171;--amber:#FBBF24;--glass:rgba(0,0,0,.985);--bar:#4B5468;--bar-sel:#8B97B0;--foot:#0C0C0F;color-scheme:dark}
:root[data-theme="light"]{--bg:#fff;--card:#fff;--elev:#F4F5F7;--surf:#E7E9ED;--line:#E4E6EA;--line2:#EEF0F2;--tx:#1B1E25;--tx2:#3A3D45;--mut:#5B6472;--accent:#086B3B;--accent-ink:#fff;--down:#EB5B3C;--pos:#086B3B;--neg:#B02A22;--amber:#7A4A06;--glass:rgba(255,255,255,.985);--bar:#C3CAD6;--bar-sel:#7C8CA6;--foot:#F4F5F7;color-scheme:light}
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth;scroll-padding-top:calc(var(--hdr) + 12px);--hdr:64px}
body{background:var(--bg);color:var(--tx);font:14px/1.55 'Inter',system-ui,sans-serif;-webkit-font-smoothing:antialiased;overflow-x:clip}
h1,h2,h3,h4{font-family:'Inter',system-ui,sans-serif;font-weight:600;letter-spacing:-.01em;line-height:1.3}
a{color:inherit;text-decoration:none}button,input{font:inherit;color:inherit}button{cursor:pointer}
svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round;flex-shrink:0}
.num{font-variant-numeric:tabular-nums}.pos{color:var(--pos)}.neg{color:var(--neg)}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.skip{position:absolute;left:-999px;top:0;z-index:100;background:var(--accent);color:var(--accent-ink);padding:10px 16px;border-radius:0 0 8px 0;font-weight:600}.skip:focus{left:0}
.wrap{max-width:1216px;margin:0 auto;padding-inline:max(16px,env(safe-area-inset-left,0px)) max(16px,env(safe-area-inset-right,0px))}
/* header */
.top{position:sticky;top:0;z-index:50;height:calc(var(--hdr) + env(safe-area-inset-top,0px));padding-top:env(safe-area-inset-top,0px);background:var(--glass);border-bottom:1px solid var(--line)}
.top .wrap{height:var(--hdr);display:flex;align-items:center;gap:22px}
.top img{height:30px;width:auto;display:block}
.navl{display:flex;gap:6px}.navl a{padding:12px 10px;font-size:var(--fs-sm);font-weight:500;color:var(--tx2);border-radius:8px}.navl a:hover{color:var(--accent)}
.sp{flex:1}
.search{position:relative;width:min(100%,300px)}
.search .si{position:absolute;left:12px;top:50%;transform:translateY(-50%);width:16px;height:16px;color:var(--mut);pointer-events:none}
.search input{width:100%;height:42px;background:var(--bg);border:1px solid var(--line);border-radius:10px;padding:0 54px 0 36px;font-size:var(--fs-sm)}
.search input::placeholder{color:var(--mut)}.search input:focus{border-color:var(--accent);outline:none}
.search kbd{position:absolute;right:10px;top:50%;transform:translateY(-50%);font:600 var(--fs-xs) 'Inter';color:var(--mut);border:1px solid var(--line);border-radius:6px;padding:1px 6px}
.sm{position:absolute;top:calc(100% + 6px);left:0;right:0;min-width:280px;background:var(--elev);border:1px solid var(--line);border-radius:12px;box-shadow:0 16px 36px rgba(0,0,0,.3);overflow:hidden;z-index:60}
.sm a{display:flex;justify-content:space-between;gap:12px;padding:12px 14px;min-height:48px;align-items:center;font-size:var(--fs-sm);border-bottom:1px solid var(--line2)}.sm a:last-child{border:0}.sm a:hover{background:var(--surf)}.sm a span{color:var(--mut);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.sm .none{padding:14px;color:var(--mut)}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:6px;min-height:44px;padding:0 18px;border-radius:8px;border:1px solid transparent;font-weight:600;font-size:var(--fs-sm);white-space:nowrap}
.btn-p{background:var(--accent);color:var(--accent-ink)}.btn-p:hover{filter:brightness(1.08)}
.btn-o{border-color:var(--line);background:transparent;color:var(--tx)}.btn-o:hover{border-color:var(--accent);color:var(--accent)}
.themebtn{width:44px;height:44px;border-radius:10px;border:1px solid var(--line);background:transparent;color:var(--tx2);font-size:var(--fs-md)}.themebtn:hover{color:var(--accent);border-color:var(--accent)}
/* page */
.page{display:grid;grid-template-columns:minmax(0,1fr) 380px;gap:32px;align-items:start;padding-block:24px 56px}
main{min-width:0}
.rail{position:sticky;top:calc(var(--hdr) + 20px);margin-top:84px}
.banner{display:flex;align-items:center;gap:10px;border:1px solid var(--line);border-radius:10px;padding:12px 16px;font-size:var(--fs-sm);color:var(--tx2)}
.banner svg{width:16px;height:16px;color:var(--mut)}.banner a{margin-left:auto;color:var(--accent);font-weight:600;font-size:var(--fs-xs);letter-spacing:.02em;padding:6px 0}
.bar-ico{display:flex;justify-content:space-between;align-items:flex-start;margin-top:28px}
.logo{width:44px;height:44px;border-radius:10px;border:1px solid var(--line);object-fit:cover;background:var(--elev);display:grid;place-items:center;font:600 var(--fs-lg) 'Inter';color:var(--accent)}
.icons{display:flex;gap:10px}.icons a,.icons button{width:44px;height:44px;border-radius:50%;border:1px solid var(--line);background:transparent;display:grid;place-items:center;color:var(--tx2)}.icons a:hover,.icons button:hover{color:var(--accent);border-color:var(--accent)}
.sym{font-size:var(--fs-xs);color:var(--mut);margin-top:10px;letter-spacing:.02em}
h1{font-size:var(--fs-lg);margin-top:2px}h1 .h1s{font-weight:500;color:var(--mut)}
.price{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap;margin-top:8px}
.price .ltp{font:600 var(--fs-xl)/1.2 'Inter',sans-serif}.price .chg{font-size:var(--fs-sm);font-weight:500}.price .per{font-size:var(--fs-sm);color:var(--mut)}
.hint{font-size:var(--fs-xs);color:var(--mut);margin-top:2px;min-height:1.2em}
.chartbox{position:relative;margin-top:14px;border-bottom:1px solid var(--line)}
#chart{display:block;width:100%;height:360px;touch-action:pan-y;cursor:crosshair}
.tip{position:absolute;top:0;pointer-events:none;background:var(--elev);border:1px solid var(--line);border-radius:8px;padding:3px 9px;font-size:var(--fs-xs);white-space:nowrap;transform:translateX(-50%);display:none}
.tfrow{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-top:14px}
.tf{display:flex;gap:10px;flex:1;justify-content:center;overflow-x:auto;scrollbar-width:none;padding:2px}.tf::-webkit-scrollbar{display:none}
.tf button{min-width:44px;min-height:34px;padding:0 12px;border-radius:999px;border:1px solid transparent;background:transparent;font-size:var(--fs-xs);font-weight:500;color:var(--tx);flex-shrink:0}
.tf button:hover{background:var(--elev)}.tf button.on{border-color:var(--tx);background:var(--elev);font-weight:600}
.tf button.ct{padding:0 10px}.tf button.ct svg{width:16px;height:16px}.tf button.ct.on{border-color:var(--accent);color:var(--accent)}
.term{display:inline-flex;align-items:center;gap:8px;min-height:34px;padding:0 12px;border:1px solid var(--line);border-radius:8px;font-size:var(--fs-xs);font-weight:600;flex-shrink:0}.term svg{width:14px;height:14px}.term:hover{border-color:var(--accent);color:var(--accent)}
.sip{display:flex;align-items:center;gap:14px;border:1px solid var(--line);border-radius:12px;padding:14px 16px;margin-top:24px}
.sip .ci{width:40px;height:40px;border-radius:50%;background:var(--elev);display:grid;place-items:center;flex-shrink:0}
.sip b{display:block;font-size:var(--fs-md);font-family:'Inter'}.sip small{color:var(--mut);font-size:var(--fs-xs)}.sip>svg{margin-left:auto;color:var(--mut)}
.sip:hover{border-color:var(--accent)}
/* tabs */
.tabs{display:flex;gap:28px;border-bottom:1px solid var(--line);margin-top:28px;overflow-x:auto;scrollbar-width:none}.tabs::-webkit-scrollbar{display:none}
.tabs button{background:none;border:0;border-bottom:2px solid transparent;padding:14px 4px;min-height:48px;font-size:var(--fs-md);font-weight:500;color:var(--tx);margin-bottom:-1px;flex-shrink:0}
.tabs button:hover{color:var(--accent)}.tabs button[aria-selected="true"]{color:var(--accent);border-color:var(--accent);font-weight:600}
.panel{padding-top:8px}
.blk{padding-top:36px}
.blk h2,.blk .h2{font-size:var(--fs-lg);display:flex;align-items:center;gap:8px}
.blk h2 .inf2{color:var(--mut);display:inline-grid}.blk h2 .inf2 svg{width:16px;height:16px}
.sec-d{font-size:var(--fs-sm);color:var(--mut);margin:2px 0 0}
.note{font-size:var(--fs-xs);color:var(--mut);margin-top:12px}
/* performance */
.perf{margin-top:20px}
.pr{display:flex;justify-content:space-between;font-size:var(--fs-xs);color:var(--mut)}.pr b{display:block;color:var(--tx);font-weight:500;font-size:var(--fs-sm);margin-top:2px}.pr .r{text-align:right}
.pbar{position:relative;height:2px;background:var(--accent);margin:10px 0 28px}
.pbar i{position:absolute;top:6px;width:0;height:0;border-left:5px solid transparent;border-right:5px solid transparent;border-bottom:8px solid var(--tx);transform:translateX(-50%)}
.p3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;font-size:var(--fs-xs);color:var(--mut)}.p3 b{display:block;color:var(--tx);font-weight:500;font-size:var(--fs-sm);margin-top:3px}
.rets{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:8px;margin-top:22px}
.ret{border:1px solid var(--line);border-radius:10px;padding:10px 6px;text-align:center}.ret span{display:block;font-size:var(--fs-xs);color:var(--mut)}.ret b{font-size:var(--fs-sm)}
/* fundamentals */
.fg2{display:grid;grid-template-columns:1fr 1fr;gap:0 48px;margin-top:14px}
.fr{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:14px 0;border-bottom:1px solid var(--line2);font-size:var(--fs-sm)}
.fr .k{color:var(--tx2);display:flex;align-items:center;gap:6px}.fr b{font-weight:500}
.inf{display:inline-grid;place-items:center;position:relative;width:15px;height:15px;border-radius:50%;border:1px solid var(--mut);font:600 var(--fs-xs)/1 'Inter';font-style:normal;color:var(--mut);cursor:help}
.inf::before{content:"";position:absolute;inset:-14px}
.inf::after{content:attr(data-d);position:absolute;left:0;bottom:140%;width:220px;max-width:64vw;background:var(--elev);border:1px solid var(--line);border-radius:8px;padding:8px 10px;font:400 var(--fs-xs)/1.45 'Inter';color:var(--tx2);opacity:0;pointer-events:none;z-index:20;text-align:left}
.inf::after{display:none}.inf:hover::after,.inf:focus::after{display:block;opacity:1}.inf.flip::after{left:auto;right:-6px}
/* financial */
.frow{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-top:16px}
.pill{min-height:36px;padding:0 16px;border-radius:999px;border:1px solid var(--line);background:transparent;font-size:var(--fs-sm);font-weight:500}.pill.on{border-color:var(--tx);background:var(--elev);font-weight:600}
.link{display:inline-flex;align-items:center;gap:4px;font-size:var(--fs-sm);font-weight:600;min-height:44px}.link svg{width:16px;height:16px}
.fcard{border:1px solid var(--line);border-radius:12px;padding:16px;margin-top:12px}
.fper{font-size:var(--fs-xs);letter-spacing:.06em;color:var(--mut);font-weight:600}
.leg{display:flex;gap:28px;flex-wrap:wrap;margin-top:8px}
.leg label{display:block;cursor:pointer}.leg label span{display:flex;align-items:center;gap:8px;font-size:var(--fs-xs);letter-spacing:.06em;color:var(--mut);font-weight:600}
.leg input{accent-color:var(--accent);width:14px;height:14px}
.leg b{font-size:var(--fs-md);font-family:'Inter';display:inline}.leg em{font-style:normal;font-size:var(--fs-xs);font-weight:500;margin-left:6px}
.fplot{position:relative;height:200px;margin-top:20px;padding-right:44px}
.gl{position:absolute;left:0;right:44px;border-top:1px dashed var(--line)}.gl span{position:absolute;right:-44px;top:-9px;width:40px;text-align:right;font-size:var(--fs-xs);color:var(--mut)}
.fcols{position:absolute;left:0;right:44px;top:0;bottom:24px;display:flex;justify-content:space-around;align-items:flex-end}
.fc{flex:1;display:flex;justify-content:center;align-items:flex-end;gap:3px;height:100%;background:none;border:0;padding:0;position:relative}
.fc i{display:block;width:min(30px,36%);border-radius:3px 3px 0 0;background:var(--bar);transition:height .25s}
.fc i.pf{background:rgba(23,208,97,.45)}
.fc.sel i{background:var(--bar-sel)}.fc.sel i.pf{background:var(--accent)}
.fc span{position:absolute;bottom:-24px;left:0;right:0;text-align:center;font-size:var(--fs-xs);color:var(--mut)}
.fgrow{display:grid;grid-template-columns:1fr 1fr;gap:32px;margin-top:20px}
.gt{font-size:var(--fs-xs);letter-spacing:.06em;color:var(--mut);font-weight:600;display:flex;justify-content:space-between;padding-bottom:10px;border-bottom:1px solid var(--line2)}
.gr{display:flex;justify-content:space-between;padding:12px 0;font-size:var(--fs-sm);border-bottom:1px solid var(--line2)}
.allfin{margin-top:18px;border:1px solid var(--line);border-radius:12px;padding:0 16px 14px}.allfin summary{cursor:pointer;font-weight:600;min-height:48px;display:flex;align-items:center;color:var(--accent)}
.fh{font-size:var(--fs-sm);margin:16px 0 8px}
.tw{overflow-x:auto;border:1px solid var(--line);border-radius:12px;background:var(--card)}
table{width:100%;border-collapse:collapse;font-size:var(--fs-sm)}
th,td{padding:14px 16px;border-bottom:1px solid var(--line2);text-align:right;white-space:nowrap}
th:first-child,td:first-child{text-align:left}
th{font-size:var(--fs-xs);letter-spacing:.05em;color:var(--mut);font-weight:600;text-transform:uppercase}
tbody tr:last-child td{border-bottom:0}
.tw td:first-child,.tw th:first-child{position:sticky;left:0;background:var(--card);z-index:1}
main .ptall thead th:first-child{background-color:var(--card)!important}
/* about */
.abt{font-size:var(--fs-sm);color:var(--tx2);margin-top:14px;line-height:1.7}
.abt .more{color:var(--accent);font-weight:600;background:none;border:0;padding:2px 0}
.abt.clamp #abtx{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.facts{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px;margin-top:18px}
.facts span{display:block;font-size:var(--fs-xs);color:var(--mut)}.facts b{display:block;font-weight:500;font-size:var(--fs-sm);margin-top:3px}
.facts2{font-size:var(--fs-xs);color:var(--mut);margin-top:14px}
/* shareholding */
.chips{display:flex;gap:10px;flex-wrap:wrap;margin-top:16px}
.shc{border:1px solid var(--line);border-radius:12px;padding:8px 20px;margin-top:14px}
.shr{display:grid;grid-template-columns:110px 1fr 56px;gap:16px;align-items:center;padding:18px 0;font-size:var(--fs-sm);border-bottom:1px solid var(--line2)}.shr:last-child{border:0}
.shb{height:5px;background:var(--surf);border-radius:99px;overflow:hidden}.shb i{display:block;height:100%;border-radius:99px}
.shr b{text-align:right;font-weight:500}
/* similar */
.sc{border:1px solid var(--line);border-radius:12px;margin-top:14px;overflow:hidden}
.sc .tw{border:0;border-radius:0}
.co{display:flex;align-items:center;gap:12px;min-width:170px}.co img,.co .lg{width:32px;height:32px;border-radius:50%;object-fit:cover;background:var(--elev);display:grid;place-items:center;font-weight:600;color:var(--accent);flex-shrink:0}
.co b{display:block;font-weight:500;font-size:var(--fs-sm);white-space:normal}.co small,td small{display:block;font-size:var(--fs-xs);color:var(--mut);margin-top:1px}td small.pos{color:var(--pos)}td small.neg{color:var(--neg)}
.mr{position:relative;height:2px;background:var(--surf);min-width:110px;margin:6px auto 0}.mr i{position:absolute;top:-3px;width:8px;height:8px;border-radius:50%;background:var(--tx);transform:translateX(-50%)}
.mrl{display:flex;justify-content:space-between;font-size:var(--fs-xs);color:var(--mut);margin-top:8px}
.seemore{display:flex;align-items:center;gap:4px;padding:14px 18px;font-size:var(--fs-sm);font-weight:600;background:none;border:0;min-height:48px}.seemore svg{width:14px;height:14px}
/* technicals */
.tc{border:1px solid var(--line);border-radius:12px;padding:20px;margin-top:14px}
.tc2{display:grid;grid-template-columns:1fr 1fr;gap:20px}
.sum{display:flex;justify-content:space-between;align-items:center;gap:20px;flex-wrap:wrap}
.sum small{color:var(--mut);font-size:var(--fs-sm)}.sum .vd{font:600 var(--fs-lg) 'Inter';margin-top:4px}
.gauge{display:flex;gap:3px;align-items:flex-end;height:30px;margin-top:16px}.gauge i{display:block;width:4px;height:100%;border-radius:2px}.gauge i.b{background:var(--down)}.gauge i.n{background:var(--mut);opacity:.6}.gauge i.g{background:var(--pos)}
.gmark{position:relative;height:14px}.gmark i{position:absolute;top:2px;width:0;height:0;border-left:6px solid transparent;border-right:6px solid transparent;border-bottom:9px solid var(--tx);transform:translateX(-50%)}
.cnt{display:flex;gap:28px}.cnt div{font-size:var(--fs-xs);color:var(--mut)}.cnt b{display:block;font:600 var(--fs-md) 'Inter';color:var(--tx);margin-top:2px}.cnt i{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:6px}
.lv{display:flex;justify-content:space-between;padding:12px 0;font-size:var(--fs-sm)}
.chiprow{display:flex;align-items:center;justify-content:center;gap:12px;padding:4px 0}.chiprow::before,.chiprow::after{content:"";flex:1;height:1px;background:var(--line)}
.chip{display:inline-block;background:var(--surf);border-radius:999px;padding:3px 12px;font-size:var(--fs-xs);font-weight:600;letter-spacing:.03em;white-space:nowrap}.chip.now{background:var(--accent);color:var(--accent-ink)}
.itbl td,.itbl th{padding:12px 4px}
/* events */
.evc{border:1px solid var(--line);border-radius:12px;margin-top:12px}
.evc summary{list-style:none;display:flex;align-items:center;gap:16px;padding:14px 16px;cursor:pointer;min-height:64px}.evc summary::-webkit-details-marker{display:none}
.evb{width:50px;height:50px;border:1px solid var(--line);border-radius:8px;display:grid;place-content:center;text-align:center;flex-shrink:0}.evb b{font-size:var(--fs-md);line-height:1.1}.evb small{font-size:var(--fs-xs);color:var(--mut)}
.evm b{display:block;font-size:var(--fs-sm);font-weight:600}.evm small,.evr small{font-size:var(--fs-xs);color:var(--mut)}
.evr{margin-left:auto;text-align:right}.evr b{display:block;font-size:var(--fs-sm);font-weight:600}
.chev{width:18px;height:18px;color:var(--mut);transition:transform .2s}.evc[open] .chev{transform:rotate(180deg)}
.evx{padding:0 16px 16px;display:grid;grid-template-columns:1fr 1fr;gap:12px 24px;border-top:1px solid var(--line2);padding-top:14px;font-size:var(--fs-sm)}.evx span{display:block;color:var(--mut);font-size:var(--fs-xs)}.evx b{font-weight:500}.evx p{grid-column:1/-1;color:var(--tx2)}
/* seo + faq */
.seo{font-size:var(--fs-sm);color:var(--mut);line-height:1.7;max-width:80ch;margin-top:36px}.seo strong{color:var(--tx2)}
.faq{margin-top:14px;display:grid;gap:10px}
.faq details{border:1px solid var(--line);border-radius:12px;padding:0 18px}
.faq summary{list-style:none;cursor:pointer;min-height:52px;display:flex;align-items:center;justify-content:space-between;gap:14px;font-weight:500;font-size:var(--fs-sm)}.faq summary::-webkit-details-marker{display:none}
.faq summary::after{content:"+";width:24px;height:24px;border-radius:6px;background:var(--elev);display:grid;place-items:center;flex-shrink:0}.faq details[open] summary::after{content:"−";color:var(--accent)}
.faq p{padding:12px 0 16px;border-top:1px solid var(--line2);font-size:var(--fs-sm);color:var(--tx2)}
/* rail */
.rcard{border:1px solid var(--line);border-radius:12px;padding:28px 24px;text-align:center}
.rcard svg.ill{width:120px;height:100px;stroke:none;margin:0 auto 10px;display:block}
.rcard h2{font-size:var(--fs-lg)}.rcard p{color:var(--mut);font-size:var(--fs-sm);margin:8px 0 26px}.rcard .btn{width:100%}.rcard small{display:block;margin-top:12px;font-size:var(--fs-xs);color:var(--mut)}
/* footer */
footer{background:var(--foot);border-top:1px solid var(--line);padding:32px 0 24px;font-size:var(--fs-sm);color:var(--mut)}
.crumbs{font-size:var(--fs-xs)}.crumbs a{display:inline-block;padding:12px 2px}.fgrid li a,.ftab a{padding:12px 0}.navl a{padding:12px 10px}.crumbs a:hover{color:var(--accent)}
.fgrid{display:grid;grid-template-columns:1.3fr 1fr 1fr;gap:32px;margin-top:22px}
.fgrid h3{font-size:var(--fs-sm);letter-spacing:.06em;color:var(--tx);margin-bottom:14px;text-transform:uppercase}
.fgrid ul{list-style:none;display:grid;gap:2px}.fgrid li a{display:block;padding:7px 0;color:var(--tx2)}.fgrid a:hover,.ftab a:hover{color:var(--accent)}
.soc{display:flex;gap:10px;margin-top:14px}.soc a{width:44px;height:44px;border-radius:50%;border:1px solid var(--line);display:grid;place-items:center;font:600 var(--fs-xs) 'Inter';color:var(--tx2)}
.ftabs{margin-top:28px;border-top:1px solid var(--line);padding-top:6px}
.ft{display:flex;gap:24px;overflow-x:auto;scrollbar-width:none;border-bottom:1px solid var(--line)}.ft::-webkit-scrollbar{display:none}
.ft button{background:none;border:0;border-bottom:2px solid transparent;padding:14px 2px;min-height:48px;font-size:var(--fs-sm);font-weight:500;color:var(--mut);margin-bottom:-1px;flex-shrink:0}.ft button[aria-selected="true"]{color:var(--tx);border-color:var(--tx)}
.ftab{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0 24px;padding-top:12px}.ftab a{display:block;padding:9px 0;color:var(--tx2)}
.legal{margin-top:24px;display:grid;gap:8px;font-size:var(--fs-xs);border-top:1px solid var(--line);padding-top:20px}
.mob{display:none;position:fixed;inset:auto 0 0 0;z-index:45;background:var(--glass);border-top:1px solid var(--line);padding:10px max(16px,env(safe-area-inset-right,0px)) calc(10px + env(safe-area-inset-bottom,0px)) max(16px,env(safe-area-inset-left,0px));align-items:center;justify-content:space-between;gap:12px}
.toast{position:fixed;left:50%;bottom:90px;transform:translateX(-50%);background:var(--tx);color:var(--bg);padding:10px 18px;border-radius:999px;font-size:var(--fs-sm);font-weight:500;z-index:80;display:none}
.js .panel[hidden]{display:none}
@media (max-width:1024px){.page{grid-template-columns:minmax(0,1fr)}.rail{position:static;margin-top:0}.navl{display:none}.sp{display:none}.search{flex:1;width:auto;max-width:none}.tc2{grid-template-columns:minmax(0,1fr)}}
@media (max-height:700px){.rail{position:static}}
@media (max-width:760px){.rets{grid-template-columns:repeat(4,minmax(0,1fr))}.facts{grid-template-columns:repeat(2,minmax(0,1fr))}.fgrid{grid-template-columns:1fr 1fr}.fgrid>div:first-child{grid-column:1/-1}.ftab{grid-template-columns:1fr 1fr}}
@media (max-width:640px){
 html{--hdr:58px}.top .wrap{gap:10px}.top .btn{display:none}.top img{height:26px}.search kbd{display:none}.search input{padding-right:12px}
 #chart{height:300px}.fg2{grid-template-columns:1fr;gap:0}.p3{gap:10px}
 .tfrow{flex-direction:column;align-items:stretch}.tf{justify-content:space-between;gap:0}.tf button{flex:1;min-width:0;padding:0;min-height:44px}.term{align-self:flex-end;min-height:44px}
 .fgrow{grid-template-columns:1fr;gap:20px}.shr{grid-template-columns:1fr 52px;gap:8px 12px}.shr .shb{grid-column:1/-1;order:3}.shr b{order:2}
 .blk{padding-top:30px}.evx{grid-template-columns:1fr}.ftab{grid-template-columns:1fr}.fgrid{grid-template-columns:1fr}
 .mob{display:flex}body{padding-bottom:calc(76px + env(safe-area-inset-bottom))}.banner{font-size:var(--fs-xs)}.leg{gap:16px}
}
.topcr{display:flex;align-items:center;gap:6px;flex-wrap:wrap;font-size:var(--fs-xs);color:var(--mut);margin-bottom:14px}.topcr a{padding:10px 0}.topcr a:hover{color:var(--accent)}.topcr [aria-current]{color:var(--tx2)}
.kcs{display:flex;gap:10px;overflow-x:auto;scrollbar-width:none;margin-top:24px;padding:2px}.kcs::-webkit-scrollbar{display:none}
.kc{flex:0 0 auto;border:1px solid var(--line);border-radius:10px;padding:10px 14px;min-width:112px}.kc span{display:block;font-size:var(--fs-xs);color:var(--mut)}.kc b{font-size:var(--fs-sm);font-weight:600}
.tabbar{position:sticky;top:calc(var(--hdr) + env(safe-area-inset-top,0px));z-index:40;display:flex;align-items:center;gap:12px;background:var(--glass);border-bottom:1px solid var(--line);margin-top:16px}
.tabbar .tabs{flex:1;border:0;margin:0}
.mini{display:none;align-items:center;gap:10px;font-size:var(--fs-sm);white-space:nowrap;padding-left:8px;flex-shrink:0}.mini.show{display:flex}.mini b{font-weight:600;color:var(--tx2)}
html{scroll-padding-top:calc(var(--hdr) + 64px)}
.chainlink{display:flex;align-items:center;justify-content:space-between;border:1px solid var(--line);border-radius:12px;padding:18px 20px;font-weight:600;font-size:var(--fs-md);min-height:56px}.chainlink:hover{border-color:var(--accent);color:var(--accent)}
.oi3{display:flex;justify-content:space-between;gap:12px;margin-top:18px;font-size:var(--fs-xs);color:var(--mut)}.oi3 b{display:block;color:var(--tx);font-size:var(--fs-md);font-weight:600;margin-top:3px}.oi3 .c{text-align:center}.oi3 .r{text-align:right}
.oibar{display:flex;height:8px;border-radius:99px;overflow:hidden;gap:2px;margin-top:14px}.oibar i{display:block;height:100%}.oibar .p{background:var(--pos)}.oibar .c{background:var(--down)}
.oiread{font-size:var(--fs-sm);color:var(--tx2);margin-top:12px;line-height:1.6}
.fstats{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:12px;margin-top:20px;border:1px solid var(--line);border-radius:12px;padding:14px 16px}.fstats span{display:block;font-size:var(--fs-xs);color:var(--mut)}.fstats b{font-size:var(--fs-sm);font-weight:600}
.futs{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:14px}
.fut{display:flex;justify-content:space-between;gap:12px;border:1px solid var(--line);border-radius:12px;padding:14px 16px}.fut b{font-size:var(--fs-sm);font-weight:600;display:block}.fut small{display:block;font-size:var(--fs-xs);color:var(--mut);margin-top:2px}.fut .r{text-align:right}.fut small.pos{color:var(--pos)}.fut small.neg{color:var(--neg)}
.row2{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-top:38px}.row2 h2{font-size:var(--fs-lg)}
.seg{display:flex;gap:4px;background:var(--elev);border-radius:999px;padding:3px}.seg button{border:0;background:none;min-height:36px;padding:0 16px;border-radius:999px;font-size:var(--fs-sm);font-weight:500;color:var(--tx2)}.seg button.on{background:var(--bg);color:var(--accent);font-weight:600;box-shadow:0 0 0 1px var(--line)}
.sortb{background:none;border:0;font:inherit;letter-spacing:inherit;text-transform:inherit;color:inherit;padding:0;min-height:32px}.sortb.on{color:var(--accent)}.sortb::after{content:" ↕";opacity:.5}.sortb.on::after{content:" ↓";opacity:1}.sortb.asc::after{content:" ↑"}
#opttbl td b{display:block;font-weight:500}#opttbl td small{display:block;font-size:var(--fs-xs);color:var(--mut)}#opttbl td small.pos{color:var(--pos)}#opttbl td small.neg{color:var(--neg)}
.chain td,.chain th{text-align:center;padding:10px 12px}.chain .sk{font-weight:600;background:var(--elev)}.chain tr.atm td{border-top:1px solid var(--accent);border-bottom:1px solid var(--accent)}.chain tr.atm .sk{color:var(--accent)}
.chain .itm{background:rgba(23,208,97,.07)}.oic{position:relative;min-width:110px}.oic b{position:relative;font-weight:500;z-index:1}.ob{position:absolute;top:6px;bottom:6px;opacity:.28;border-radius:3px}.ob.c{background:var(--down);right:0}.ob.p{background:var(--pos);left:0}
.chain td:first-child,.chain th:first-child{position:relative;left:auto;background:transparent}.chain td.oic{position:relative}
.cp{display:none}
.topcr a{display:inline-flex;align-items:center;min-height:44px;padding:0 2px}
.banner a{min-height:44px;display:inline-flex;align-items:center}
.pill{min-height:44px}.abt .more{min-height:44px}
.leg label{padding:6px 0}.leg input{width:18px;height:18px}
.fgrid li a,.ftab a{display:flex;align-items:center;min-height:44px;padding:0}
@media (max-width:760px){.fstats{grid-template-columns:repeat(3,minmax(0,1fr))}.futs{grid-template-columns:1fr}}
@media (max-width:640px){.f{display:none}.cp{display:inline}.sy{display:none}#opttbl th,#opttbl td,.chain th,.chain td{padding:12px 8px}#opttbl td:first-child,#opttbl th:first-child{white-space:normal;min-width:84px}.oic{min-width:0}.chain td,.chain th{font-size:var(--fs-xs)}.mini b{display:none}.kcs{margin-top:18px}.oi3 b{font-size:var(--fs-md)}.fstats{grid-template-columns:repeat(2,minmax(0,1fr))}.tabbar{margin-top:12px}}
:root{--r1:14px;--r2:10px}
.bl{stroke:var(--mut);opacity:.55}.vl{stroke:var(--mut)}.dt{stroke:var(--bg)}.ax{fill:var(--mut)}.pin{fill:var(--tx)}
body{font-size:15px}
.sip,.fcard,.sc,.tc,.evc,.faq details,.rcard,.chainlink,.fut,.kc,.allfin,.shc,.tw,.dch,.qc,.banner{border-radius:var(--r1)}
.price .chg{padding:2px 10px;border-radius:999px;background:color-mix(in srgb,currentColor 14%,transparent);font-weight:600}
.price .ltp{font-size:var(--fs-xxl)}
.banner{border-color:transparent;background:var(--elev)}
.hint{font-size:var(--fs-sm)}.sym{font-size:var(--fs-sm)}
.pr,.p3,.fr .k,.facts span,.kc span,.oi3,.leg label span,.gt,.gr,.note,.sec-d,.mrl,.evx span{font-size:var(--fs-sm)}
.pr b,.p3 b,.fr b,.facts b{font-size:var(--fs-md)}
.note{line-height:1.6}
.sip:hover,.chainlink:hover,.kc:hover{border-color:color-mix(in srgb,var(--accent) 60%,var(--line))}
.sip,.chainlink{transition:border-color .15s,transform .15s}.sip:hover{transform:translateY(-1px)}
.pbar{height:4px;border-radius:99px;background:linear-gradient(90deg,var(--down),var(--amber) 50%,var(--pos));margin:12px 0 48px}
.pbar i{top:9px;border-bottom-color:var(--tx)}
.pbar i::after{content:attr(data-v);position:absolute;top:12px;left:50%;transform:translateX(-50%);font:600 var(--fs-sm) 'Inter';color:var(--tx);white-space:nowrap}
.pbar i.l::after{left:-5px;transform:none}.pbar i.r::after{left:auto;right:-5px;transform:none}
.pnote{font-size:var(--fs-sm);color:var(--tx2);margin:-14px 0 28px}.pnote b{font-weight:600}
.ret:has(.pos){background:color-mix(in srgb,var(--pos) 9%,transparent);border-color:color-mix(in srgb,var(--pos) 30%,var(--line))}
.ret:has(.neg){background:color-mix(in srgb,var(--neg) 9%,transparent);border-color:color-mix(in srgb,var(--neg) 30%,var(--line))}
.ret span{font-size:var(--fs-xs)}.ret b{font-size:var(--fs-md)}
.subh{font-size:var(--fs-md);margin:34px 0 14px}
.qr{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
.qc{border:1px solid var(--line);padding:16px}.qc>span{font-size:var(--fs-xs);color:var(--mut);font-weight:600;letter-spacing:.05em;text-transform:uppercase}
.qc b{display:block;font:600 var(--fs-lg) 'Inter';margin-top:6px}.qc b small{font:400 var(--fs-sm) 'Inter';color:var(--mut)}
.qc p{font-size:var(--fs-sm);color:var(--tx2);margin-top:10px;line-height:1.5}
.cmp{margin-top:12px;height:6px;border-radius:99px;background:var(--surf);position:relative;overflow:hidden}.cmp i{position:absolute;left:0;top:0;height:100%;border-radius:99px;background:var(--accent)}.cmp i.o{background:var(--mut);height:3px;top:1.5px;opacity:.9}
.allfin summary{justify-content:space-between;list-style:none;padding:10px 0;min-height:60px}.allfin summary::-webkit-details-marker{display:none}.allfin summary small{display:block;font-weight:400;color:var(--mut);font-size:var(--fs-xs)}
.allfin summary::after{content:"";width:9px;height:9px;border:solid var(--mut);border-width:0 2px 2px 0;transform:rotate(45deg);margin-right:4px;transition:transform .2s}.allfin[open] summary::after{transform:rotate(-135deg)}
.fc:hover i{filter:brightness(1.15)}
.shr{grid-template-columns:130px 1fr 60px 64px}.shr em{font-style:normal;font-size:var(--fs-xs);text-align:right;color:var(--mut)}.shr em.pos{color:var(--pos)}.shr em.neg{color:var(--neg)}
.tw td small{display:block;font-size:var(--fs-xs);color:var(--mut);font-weight:400}
.rg{margin-top:20px;padding-top:18px;border-top:1px solid var(--line2)}.rgt{display:flex;justify-content:space-between;font-size:var(--fs-sm);color:var(--mut)}.rgt b{color:var(--tx);font-weight:600}
.rgb{position:relative;height:6px;border-radius:99px;margin-top:14px;background:linear-gradient(90deg,color-mix(in srgb,var(--pos) 55%,transparent) 0 30%,var(--surf) 30% 70%,color-mix(in srgb,var(--down) 55%,transparent) 70%)}
.rgb i{position:absolute;top:-4px;width:14px;height:14px;border-radius:50%;background:var(--tx);border:3px solid var(--bg);transform:translateX(-50%)}
.rgl{display:flex;justify-content:space-between;font-size:var(--fs-xs);color:var(--mut);margin-top:10px}
.dch{border:1px solid var(--line);padding:18px 20px;margin-top:16px}.dht{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap}.dht b{font-family:'Inter'}.dht span{font-size:var(--fs-xs);color:var(--mut)}
.dbars{display:flex;align-items:flex-end;justify-content:space-around;height:140px;margin-top:18px;gap:12px}
.db{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:100%;gap:6px}.db i{display:block;width:min(44px,60%);background:var(--accent);border-radius:6px 6px 0 0;opacity:.85}.db span{font-size:var(--fs-xs);font-weight:600}.db em{font-style:normal;font-size:var(--fs-xs);color:var(--mut)}
.take{list-style:none;display:grid;gap:10px;margin-top:16px}.take li{position:relative;padding-left:22px;font-size:var(--fs-md);color:var(--tx2);line-height:1.6}.take li::before{content:"";position:absolute;left:0;top:.62em;width:8px;height:8px;border-radius:50%;background:var(--accent)}.take strong{color:var(--tx)}
.seo{margin-top:20px}.cmpl{font-size:var(--fs-sm);color:var(--mut);margin-top:14px;line-height:2}.cmpl a{color:var(--accent);padding:6px 0;display:inline-block}.cmpl b{color:var(--tx2)}
.steps{list-style:none;display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:12px;margin-top:18px}
.steps li{border:1px solid var(--line);border-radius:var(--r1);padding:16px;display:flex;flex-direction:column;gap:10px}
.sn{width:28px;height:28px;border-radius:50%;background:var(--accent);color:var(--accent-ink);display:grid;place-items:center;font-weight:600;font-size:var(--fs-sm);flex-shrink:0}
.steps b{font-size:var(--fs-sm)}.steps p{font-size:var(--fs-xs);color:var(--mut);margin-top:4px;line-height:1.5}
.trust{list-style:none;display:grid;gap:10px;text-align:left;margin:0 0 22px;font-size:var(--fs-sm);color:var(--tx2)}.trust li{display:flex;gap:10px;align-items:center}.trust li::before{content:"✓";color:var(--accent);font-weight:600}
.rcard p{margin-bottom:18px}.rl{display:inline-block;margin-top:14px;font-size:var(--fs-sm);color:var(--accent);font-weight:600;padding:8px 0}
.totop{position:fixed;right:max(16px,env(safe-area-inset-right,0px));bottom:calc(20px + env(safe-area-inset-bottom,0px));width:44px;height:44px;border-radius:50%;border:1px solid var(--line);background:var(--card);color:var(--tx);display:grid;place-items:center;z-index:44;box-shadow:0 6px 20px rgba(0,0,0,.25)}.totop:hover{color:var(--accent);border-color:var(--accent)}.totop[hidden]{display:none}
@media (max-width:640px){.mini,.mini.show{display:none}}
@media (max-width:900px){.qr{grid-template-columns:1fr}.steps{grid-template-columns:1fr 1fr}.steps li:last-child{grid-column:1/-1}}
@media (max-width:640px){.totop{bottom:calc(84px + env(safe-area-inset-bottom,0px))}.shr{grid-template-columns:1fr 56px 58px;gap:8px 12px}.shr .shb{grid-column:1/-1;order:3}.shr em{order:2}.shr b{order:1}.price .ltp{font-size:var(--fs-xl)}.steps{grid-template-columns:1fr}.steps li:last-child{grid-column:auto}.steps li{flex-direction:row;align-items:flex-start}}
/* chart */
#chart{fill:none;stroke:none;stroke-width:1;overflow:visible}
#chart text{font:500 12px 'Inter',system-ui,sans-serif;stroke:none}
#chart text.ax{paint-order:stroke;stroke:var(--bg);stroke-width:3px;stroke-linejoin:round}
.gl2{stroke:var(--line);stroke-width:1;opacity:.7}
.bl{stroke:var(--mut);stroke-width:1;opacity:.7}
.vl{stroke:var(--mut);stroke-width:1;opacity:.8}
.dt{stroke:var(--bg)}
.pin{fill:var(--tx);stroke:var(--bg);stroke-width:2}
.ax{fill:var(--mut)}.bll{opacity:.9}
.chip2{fill:var(--tx);stroke:none}.chipt{fill:var(--bg);font-weight:600;stroke:none}
.chartbox{border-bottom:0}
.tip{top:auto;bottom:4px;transform:translateX(-50%);background:var(--tx);color:var(--bg);border:0;border-radius:6px;padding:3px 9px;font-size:var(--fs-xs);font-weight:600}
#chart:focus-visible{outline-offset:-3px;border-radius:var(--r2)}
.hint{min-height:1.4em;font-variant-numeric:tabular-nums}
.tfrow{border-top:1px solid var(--line);padding-top:var(--s4);margin-top:var(--s2)}
.tf button.ct.on{border-color:var(--accent);color:var(--accent);background:color-mix(in srgb,var(--accent) 10%,transparent)}
/* spacing scale: 4 8 12 16 24 32 48 */
:root{--s1:4px;--s2:8px;--s3:12px;--s4:16px;--s5:24px;--s6:32px;--s7:48px}
.blk{padding-top:var(--s7)}.blk>h2{margin:0}.blk>h2+*,.blk>.sec-d+*{margin-top:var(--s4)}.blk>.sec-d{margin-top:var(--s1)}
.blk:first-child,.panel>.blk:first-child{padding-top:var(--s6)}
.note{margin-top:var(--s3)}
.p3.p5{grid-template-columns:repeat(5,minmax(0,1fr))}
.dpc{margin-top:var(--s4)}.dpt{display:flex;justify-content:space-between;font-size:var(--fs-sm);color:var(--mut)}.dpt b{display:block;color:var(--tx);font-size:var(--fs-md);font-weight:600;margin-top:2px}.dpt .r{text-align:right}
.dpbar{display:flex;height:6px;border-radius:99px;overflow:hidden;gap:2px;margin-top:var(--s3)}.dpbar i{display:block;height:100%}.dpbar .b{background:var(--pos)}.dpbar .s{background:var(--down)}
.dpw{margin-top:var(--s4)}.dptbl th,.dptbl td{text-align:center;padding:12px 10px}.dpw .dptbl td.bq{background:linear-gradient(to left,color-mix(in srgb,var(--pos) 22%,transparent) var(--w),transparent var(--w));text-align:right}.dpw .dptbl td.aq{background:linear-gradient(to right,color-mix(in srgb,var(--down) 22%,transparent) var(--w),transparent var(--w));text-align:left}
.dptbl tfoot td,.dptbl tfoot th{border-top:1px solid var(--line);border-bottom:0;font-size:var(--fs-sm)}.dptbl th:first-child,.dptbl td:first-child{position:static}.dptbl th:first-child,.dptbl td:first-child:not(.bq){background:none}.dptbl tfoot th{color:var(--mut);font-weight:500;text-transform:none;letter-spacing:0}
.vhd{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap}.vhd b{font-family:'Inter'}.vhd span{font-size:var(--fs-sm);color:var(--mut)}
.vbars{display:flex;align-items:flex-end;justify-content:space-around;height:140px;margin-top:var(--s4);gap:12px}.vb{flex:1;display:flex;justify-content:center;align-items:flex-end;gap:4px;height:100%;position:relative;padding-bottom:22px}.vb i{display:block;width:min(30px,40%);border-radius:5px 5px 0 0}.vb i.t{background:var(--bar-sel)}.vb i.d{background:var(--accent)}.vb span{position:absolute;bottom:0;font-size:var(--fs-xs);color:var(--mut)}
.ins{list-style:none;margin-top:var(--s4);padding-top:var(--s4);border-top:1px solid var(--line2);display:grid;gap:8px;font-size:var(--fs-sm);color:var(--tx2)}.ins li{padding-left:16px;position:relative}.ins li::before{content:"";position:absolute;left:0;top:.6em;width:6px;height:6px;border-radius:50%;background:var(--mut)}
.news{display:grid;border:1px solid var(--line);border-radius:var(--r1);margin-top:var(--s4)}.ni{padding:var(--s4) var(--s5);border-bottom:1px solid var(--line2)}.ni:last-child{border:0}.nm{display:flex;gap:6px;font-size:var(--fs-xs);color:var(--mut);margin-bottom:4px}.nt{font-size:var(--fs-sm);line-height:1.6}
.evy{font-size:var(--fs-md);color:var(--mut);margin-top:var(--s5)}
.evd{display:flex;align-items:center;gap:var(--s4);border:1px solid var(--line);border-radius:var(--r1);padding:var(--s3) var(--s4);margin-top:var(--s3);min-height:64px}.evd .evr{margin-left:auto;text-align:right}.evl{margin-left:auto;font-size:var(--fs-sm);font-weight:600;text-decoration:underline dashed;text-underline-offset:5px;padding:12px 0}
@media (max-width:760px){.p3.p5{grid-template-columns:repeat(2,minmax(0,1fr))}}
/* ===== financial performance ===== */
.frow{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
.seg button:disabled{opacity:.45;cursor:not-allowed}
.lgs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin-top:12px}
.lgi{display:block;text-align:left;border:1px solid var(--line);border-radius:12px;padding:10px 14px;background:var(--bg);min-height:64px;font:inherit;color:inherit}
button.lgi{cursor:pointer;transition:border-color .15s,opacity .15s}
button.lgi.on{border-color:color-mix(in srgb,var(--accent) 55%,var(--line))}
button.lgi:not(.on){opacity:.55}
.lgi.mg{background:transparent;border-style:dashed}
.lgh{display:flex;align-items:center;gap:8px;font-size:var(--fs-xs);font-weight:600;letter-spacing:.04em;text-transform:uppercase;color:var(--mut)}
.sw{display:inline-block;width:10px;height:10px;border-radius:3px}.sw.r{background:var(--bar-sel)}.sw.p{background:var(--accent)}
.lgv{display:flex;align-items:baseline;gap:8px;flex-wrap:wrap;margin-top:4px}.lgv b{font:600 var(--fs-md) 'Inter',sans-serif;letter-spacing:0;text-transform:none}.lgv em{font-style:normal;font-size:var(--fs-xs);font-weight:600;letter-spacing:0}
.fcard{padding:18px}
.fper{font-size:var(--fs-xs);font-weight:600;color:var(--mut);letter-spacing:.04em}
.fc{position:relative}
.fc::before{content:"";position:absolute;inset:-6px 6px 22px;background:var(--surf);opacity:0;border-radius:10px;z-index:0;transition:opacity .15s}
.fc.sel::before{opacity:.6}.fc:hover::before{opacity:.35}.fc.sel:hover::before{opacity:.6}
.fc i{position:relative;z-index:1}
.fc.sel span{color:var(--tx);font-weight:600}
.fc.one i{width:min(46px,52%)}
@media (max-width:640px){.lgs{grid-template-columns:repeat(2,minmax(0,1fr))}.lgi.mg{grid-column:1/-1;min-height:0}}
.tc2>section{min-width:0}.tc{overflow-x:auto}
.ctrl-r{flex-wrap:wrap}
@media (max-width:640px){.dptbl th,.dptbl td{padding:12px 6px;font-size:var(--fs-xs)}}
@media (max-width:380px){.ctype button{padding:0 10px}.term{padding:0 10px}.ctrl-r{gap:6px}}
main .blk{overflow-x:clip}
/* ===== v8: clean, flat, Groww-style structure with the Indiabulls look ===== */
:root,:root[data-theme="dark"]{--bg:#131316;--card:#131316;--elev:#131316;--surf:#1E2127;--line:rgba(255,255,255,.1);--line2:rgba(255,255,255,.065);--foot:#0A0B0D;--glass:rgba(10,11,13,.92)}
:root[data-theme="light"]{--card:#FFFFFF;--line:#E3E6EA;--line2:#EDEFF2;--elev:#F5F6F8;--surf:#E8EAEE;--foot:#FFFFFF}
body{font-family:'Inter',system-ui,sans-serif;font-size:15px;line-height:1.6;letter-spacing:-.003em}
h1,h2,h3,h4{font-family:'Inter',system-ui,sans-serif;letter-spacing:-.02em}
.ltp,.lgv b,.qc b,.cnt b,.vd,.price .ltp{font-family:'Inter',sans-serif}
.page{grid-template-columns:minmax(0,1fr) 360px;gap:40px;padding-block:24px 72px}
.topcr{margin-bottom:var(--s3)}
.rail{margin-top:96px}
.banner{background:none;border:1px solid var(--line);border-radius:12px;padding:12px 16px}
.bar-ico{margin-top:var(--s5)}
.logo{width:44px;height:44px;border-radius:10px}
.sym{margin-top:var(--s3)}
h1{font-size:var(--fs-lg);font-weight:600;margin-top:2px}
.price{margin-top:var(--s2)}
.price .ltp{font-size:var(--fs-xxl);font-weight:600;letter-spacing:-.03em;line-height:1.15}
.hint{margin-top:2px}
.chartbox{margin-top:var(--s4)}
.tfrow{margin-top:var(--s2);padding-top:var(--s4);border-top:1px solid var(--line)}
.tf button{border-radius:999px;border:1px solid transparent;font-weight:500;color:var(--tx);background:none}
.tf button:hover{background:var(--elev)}
.tf button.on{border-color:var(--tx);background:none;font-weight:600}
.tf button.ct.on{border-color:var(--accent);color:var(--accent);background:none}
.term{border-radius:8px}
.sip{margin-top:var(--s5);border-radius:14px}
.kcs{margin-top:var(--s5)}
.kc{border-radius:12px;background:none}
/* underline tabs */
.tabbar{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-top:var(--s6);padding:0;border:0;border-bottom:1px solid var(--line);background:var(--glass);}
.tabs{display:flex;gap:32px;flex:1;overflow-x:auto;background:none;padding:0;border:0;border-radius:0}
.tabs a{display:flex;align-items:center;min-height:52px;padding:0 4px;border-bottom:2px solid transparent;margin-bottom:-1px;font-size:var(--fs-md);font-weight:500;color:var(--tx2);white-space:nowrap;border-radius:0}
.tabs a:hover{color:var(--accent)}
.tabs a[aria-current="page"]{color:var(--accent);border-bottom-color:var(--accent);font-weight:600;background:none;box-shadow:none}
/* flat sections */
main .blk{background:none;border:0;border-top:1px solid var(--line2);border-radius:0;padding:var(--s7) 0 0;margin-top:var(--s7);overflow-x:clip}
main .blk:last-of-type{border:0;border-top:1px solid var(--line2)}
.panel>.blk:first-child{border-top:0;margin-top:0;padding-top:var(--s6)}
.blk>h2{font-size:var(--fs-lg);font-weight:600;margin:0}
.blk>h2+*{margin-top:var(--s5)}
.blk>.sec-d{margin-top:var(--s2)}.blk>.sec-d+*{margin-top:var(--s5)}
.note{margin-top:var(--s4)}
/* boxes only where content needs them: hairline, no fill */
main .blk .tc,main .blk .fcard,main .blk .sc,main .blk .shc,main .blk .dch,main .blk .news,main .blk .fut,main .blk .evc,main .blk .evd,main .blk .allfin,main .blk .chainlink,main .blk .fstats,main .blk .tw{background:transparent;border:1px solid var(--line);border-radius:14px}
main .blk .tw td:first-child,main .blk .tw th:first-child{background:var(--bg)}
main .blk .tw .me td,main .blk .tw .me td:first-child{background:color-mix(in srgb,var(--accent) 7%,var(--bg))}
main .blk .ret,main .blk .ret:has(.pos),main .blk .ret:has(.neg){background:transparent;border:1px solid var(--line);border-radius:12px}
.rets{gap:12px}
.qr{gap:0}
main .blk .qc{background:none;border:0;border-left:1px solid var(--line2);border-radius:0;padding:0 28px}
main .blk .qc:first-child{border-left:0;padding-left:0}
main .blk .steps{gap:28px}
main .blk .steps li{background:none;border:0;padding:0}
main .blk .faq{gap:0}
main .blk .faq details{background:none;border:0;border-bottom:1px solid var(--line2);border-radius:0;padding:0}
main .blk .faq details:first-child{border-top:1px solid var(--line2)}
.lgi{background:transparent}
.lgi.mg{border-style:solid;border-color:var(--line2)}
.rcard{background:none;border:1px solid var(--line);border-radius:16px}
.seg{background:none;padding:0;gap:2px;border-radius:0}
.seg button{border-radius:8px;border:0;color:var(--mut);font-weight:500}
.seg button:hover{color:var(--tx);background:var(--elev)}
.seg button.on{background:var(--elev);color:var(--tx);box-shadow:none;font-weight:600}
footer{background:none;border-top:1px solid var(--line)}
@media (max-width:1024px){.page{grid-template-columns:minmax(0,1fr)}.rail{margin-top:0}}
@media (max-width:900px){main .blk .qc{border-left:0;border-top:1px solid var(--line2);padding:20px 0}main .blk .qc:first-child{border-top:0;padding-top:0}}
@media (max-width:640px){
  main .blk{padding-top:var(--s6);margin-top:var(--s6)}
  .panel>.blk:first-child{padding-top:var(--s5)}
  .price .ltp{font-size:var(--fs-xxl)}
  .tabbar{margin-top:var(--s5)}.tabs{gap:24px}
  .tf button{min-width:0}
}
/* ===== v9: Groww-like type scale, fewer lines and boxes ===== */
:root,:root[data-theme="dark"]{--line:rgba(255,255,255,.09);--line2:rgba(255,255,255,.055)}
:root[data-theme="light"]{--line:#E6E8EC;--line2:#F0F1F4}
body{font-size:14px}
h1{font-size:var(--fs-md);font-weight:600;margin-top:2px}
.sym{font-size:var(--fs-xs);margin-top:var(--s2)}
.price{gap:8px;align-items:baseline;margin-top:var(--s1)}
.price .ltp{font-size:var(--fs-xl);font-weight:600;letter-spacing:-.02em}
.price .chg{font-size:var(--fs-xs);font-weight:500;padding:0;background:none;border-radius:0}
.price .per{font-size:var(--fs-xs)}
.hint{font-size:var(--fs-xs)}
.tfrow{border-top:0;padding-top:var(--s3)}
.tf button{font-size:var(--fs-xs)}
.term{font-size:var(--fs-xs)}
.sip b{font-size:var(--fs-md);font-weight:600}.sip small{font-size:var(--fs-xs)}
.tabs a{font-size:var(--fs-md)}
.banner{font-size:var(--fs-sm)}
/* sections: spacing only, no divider lines */
main .blk,main .blk:last-of-type{border-top:0}
main .blk{padding-top:0;margin-top:var(--s7)}
.panel>.blk:first-child{margin-top:0;padding-top:var(--s6)}
.blk>h2{font-size:var(--fs-lg);font-weight:600}
.blk>h2+*{margin-top:20px}
.blk>.sec-d+*{margin-top:20px}
.sec-d,.note{font-size:var(--fs-xs)}
/* rows without borders */
.fr{border-bottom:0;padding:11px 0;font-size:var(--fs-sm)}
.fr b{font-size:var(--fs-sm);font-weight:500}
.fr .k{font-size:var(--fs-sm)}
.fg2{gap:0 56px}
.pr,.p3{font-size:var(--fs-xs)}.pr b,.p3 b{font-size:var(--fs-sm);font-weight:500}
.gr,.gt{border-bottom:0}.gr{padding:8px 0;font-size:var(--fs-sm)}.gt{font-size:var(--fs-xs)}
.shr{border-bottom:0;padding:14px 0;font-size:var(--fs-sm)}
.facts span{font-size:var(--fs-xs)}.facts b{font-size:var(--fs-sm);font-weight:500}
.facts2{font-size:var(--fs-xs)}
.abt{font-size:var(--fs-sm)}
.take li{font-size:var(--fs-sm)}
.seo{font-size:var(--fs-sm)}
table{font-size:var(--fs-sm)}
th{font-size:var(--fs-xs);letter-spacing:.04em}
th,td{border-bottom-color:var(--line2)}
/* returns as plain figures */
main .blk .ret,main .blk .ret:has(.pos),main .blk .ret:has(.neg){border:0;padding:0;text-align:left;background:none}
.rets{gap:8px 24px}
.ret span{font-size:var(--fs-xs)}.ret b{font-size:var(--fs-sm);font-weight:600}
/* chart legend as plain labels */
.lgs{gap:32px;grid-template-columns:none;display:flex;flex-wrap:wrap}
.lgi,.lgi.mg{border:0;padding:0;min-height:0;background:none;border-radius:0}
button.lgi.on{border:0}
.lgv b{font-size:var(--fs-md);font-weight:600}
.fcard{padding:20px}
/* no extra boxes */
main .blk .fstats{border:0;padding:0}
main .blk .allfin{border:0;padding:0;margin-top:var(--s4)}
.allfin summary{min-height:44px;padding:0;color:var(--accent);font-size:var(--fs-sm);font-weight:600}
.allfin summary small{display:none}
main .blk .sc .tw{border:0;border-radius:0}
.sc{overflow:hidden}
main .blk .dpc .tw{border:0}
.dpw{margin-top:var(--s3)}
.dpbar{margin-top:var(--s2)}
.kcs{display:none}
main .blk .qc{border:0;padding:0 24px 0 0}
main .blk .qc:first-child{padding-left:0}
.qr{gap:24px}
/* responsive */
@media (max-width:1180px){.page{grid-template-columns:minmax(0,1fr) 320px;gap:32px}}
@media (max-width:1024px){.page{grid-template-columns:minmax(0,1fr)}.rail{margin-top:var(--s6)}}
@media (max-width:640px){
  body{font-size:var(--fs-sm)}
  main .blk{margin-top:var(--s6)}
  .panel>.blk:first-child{padding-top:var(--s5)}
  .price .ltp{font-size:var(--fs-lg)}
  .fg2{gap:0}
  .rets{grid-template-columns:repeat(4,minmax(0,1fr));gap:16px 8px}
  .lgs{gap:20px}
}
.top .wrap>a:first-child{display:flex;align-items:center;min-height:44px}
.sortb{min-height:44px;padding:0 4px}
/* ===== Indiabulls DS colours ===== */
:root[data-theme="light"]{--bg:#FFFFFF;--card:#FFFFFF;--elev:#F5F7FA;--surf:#EEF2F6;--line:#E5EAF0;--line2:#EEF2F6;--tx:#0B1D2E;--tx2:#2A4860;--mut:#64748B;--accent:#0B7A3B;--accent-h:#096231;--accent-ink:#FFFFFF;--pos:#0B7A3B;--neg:#C0392B;--down:#C0392B;--gfx-up:#0E9A55;--gfx-dn:#C0392B;--amber:#F5B301;--glass:rgba(255,255,255,.985);--bar:#CBD5E1;--bar-sel:#94A3B8;--foot:#FFFFFF;color-scheme:light}
:root[data-theme="dark"]{--bg:#131316;--card:#131316;--elev:#131316;--surf:#1C1C1E;--line:#2A2A2A;--line2:#1C1C1E;--tx:#FFFFFF;--tx2:#D1D5DB;--mut:#99A1AF;--accent:#17D061;--accent-h:#22E06E;--accent-ink:#04150A;--pos:#17D061;--neg:#F2545B;--down:#F2545B;--gfx-up:#17D061;--gfx-dn:#F2545B;--amber:#F59E0B;--glass:rgba(0,0,0,.985);--bar:#3A3A3C;--bar-sel:#99A1AF;--foot:#000000;color-scheme:dark}
.btn-p{background:var(--accent);color:var(--accent-ink)}.btn-p:hover{background:var(--accent-h);filter:none}
.pbar{background:linear-gradient(90deg,var(--gfx-dn),var(--amber) 50%,var(--gfx-up))}
.dpbar .b,.oibar .p{background:var(--gfx-up)}.dpbar .s,.oibar .c{background:var(--gfx-dn)}
/* ===== delayed-price note, sidebar alignment, similar-stocks fit ===== */
.dly{display:flex;align-items:center;flex-wrap:wrap;gap:4px 8px;margin-top:var(--s3);font-size:var(--fs-xs);color:var(--mut)}
.dly .dot{width:8px;height:8px;border-radius:50%;background:var(--amber);flex-shrink:0}
.dly a{color:var(--accent);font-weight:600;padding:12px 0}
.dly a:hover{text-decoration:underline}
.sip{margin-top:var(--s3)}
.rail{margin-top:56px}
.sc th,.sc td{padding:12px 10px}
.sc th:first-child,.sc td:first-child{padding-left:16px}
.sc .co{min-width:150px}
.sc .mr{min-width:84px}
@media (max-width:1024px){.rail{margin-top:var(--s6)}}
[hidden]{display:none!important}
@media (max-width:640px){
  .top .wrap{gap:10px}
  .top .btn{display:inline-flex;min-height:44px;padding:0 14px;font-size:var(--fs-sm);flex-shrink:0}
  .top .lg2{display:none}
  .search{min-width:0}
  .fgrid{grid-template-columns:1fr 1fr;gap:var(--s5)}
  .fgrid>div:first-child{grid-column:1/-1}
}
/* ===== audit fixes ===== */
.term{gap:8px}
.vb .vl{position:absolute;left:0;right:0;text-align:center;font-size:var(--fs-xs);font-weight:600;color:var(--tx2)}
.vb{position:relative}
@media (max-width:640px){
  .tfrow{flex-direction:row;align-items:center;gap:8px}
  .tf{flex:1;min-width:0}
  .term{width:44px;min-height:44px;padding:0;justify-content:center}
  .term .tl{display:none}
  .term svg{width:18px;height:18px}
}
/* ===== SEO content blocks ===== */
.learn{font-size:var(--fs-sm);color:var(--mut);margin-top:var(--s5);line-height:1.8}
.learn a{color:var(--accent);padding:4px 0;display:inline-block}.learn a:hover{text-decoration:underline}
.upd{font-size:var(--fs-xs);color:var(--mut);margin-top:var(--s2)}
.edu p{font-size:var(--fs-sm);color:var(--tx2);line-height:1.75;max-width:78ch;margin-top:var(--s4)}.edu p:first-child{margin-top:0}.edu strong{color:var(--tx)}
.rh{font-size:var(--fs-lg);font-weight:600}
/* ===== consistency fixes ===== */
/* ===== invest card ===== */
.rcard{text-align:left;padding:22px 20px 18px;border:1px solid color-mix(in srgb,var(--accent) 22%,var(--line));border-radius:16px;background:linear-gradient(180deg,color-mix(in srgb,var(--accent) 9%,var(--bg)) 0,var(--bg) 150px)}
.rcard .rc-h{display:flex;align-items:center;gap:14px}
.rcard svg.ill{width:56px;height:56px;flex:none;margin:0}
.rcard .rh{font-size:var(--fs-md);font-weight:600;line-height:1.3;text-align:left;margin:0;color:var(--tx)}
.rcard p.rs{font-size:var(--fs-sm);color:var(--tx2);margin:4px 0 0}
.rcard .trust{margin:18px 0 20px;padding:14px 0 0;border-top:1px solid color-mix(in srgb,var(--accent) 16%,var(--line));display:grid;gap:10px}
.rcard .trust li{font-size:var(--fs-sm);color:var(--tx)}
.rcard .btn{width:100%;min-height:48px;font-size:var(--fs-md)}
.rcard .rl{display:block;text-align:center;margin-top:10px;padding:10px 0}
.rcard small{text-align:center;margin-top:6px}
/* analyst + news + mf */
.anr{display:grid;gap:var(--s5)}
.ans{display:flex;height:10px;border-radius:5px;overflow:hidden;gap:2px}.ans i{display:block;height:100%}
.ans .b,.anl i.b{background:var(--gfx-up)}.ans .h,.anl i.h{background:var(--bar-sel)}.ans .s,.anl i.s{background:var(--gfx-dn)}
.anl{display:flex;gap:24px;margin-top:12px;font-size:var(--fs-sm);color:var(--tx2);flex-wrap:wrap}.anl span{display:inline-flex;align-items:center;gap:8px}.anl i{width:8px;height:8px;border-radius:50%;display:inline-block}.anl b{color:var(--tx)}
.fgrid2{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}.fgrid2 span{display:block;font-size:var(--fs-xs);color:var(--mut)}.fgrid2 b{display:block;font-size:var(--fs-md);margin-top:4px}.fgrid2 small{display:block;font-size:var(--fs-xs);margin-top:2px}
main .blk#mf .sc,main .blk#news-list .news{padding:0}
.news .ni{padding:16px 0;border-top:1px solid var(--line2)}.news .ni:first-child{border-top:0;padding-top:0}
@media (max-width:640px){.fgrid2{grid-template-columns:1fr 1fr}.fgrid2>div:nth-child(2){order:-1;grid-column:1/-1}}
/* ===== Groww-style cards: heading outside, content inside ===== */
main .blk .dpc,main .blk .anr,main .blk#mf .sc,main .blk#peers .sc,main .blk#news-list .news,main .blk#shareholding .shc,main .blk#financials .fcard{border:1px solid var(--line);border-radius:12px;background:var(--card);padding:16px 20px}
main .blk#mf .sc,main .blk#peers .sc,main .blk .dpc{padding:8px 20px 12px}
main .blk .tw{overflow-x:auto}
main .blk:is(#mf,#peers) .tw th:first-child,main .blk:is(#mf,#peers) .tw td:first-child{padding-left:0}
main .blk:is(#mf,#peers) .tw th:last-child,main .blk:is(#mf,#peers) .tw td:last-child{padding-right:0}
main .dpw table.dptbl th,main .dpw table.dptbl td{text-align:left}
main .dpw table.dptbl th:nth-child(2),main .dpw table.dptbl td:nth-child(2),main .dpw table.dptbl th:nth-child(4),main .dpw table.dptbl td:nth-child(4){text-align:right}
main .dpw table.dptbl td:nth-child(3),main .dpw table.dptbl th:nth-child(3){padding-left:28px}
main .dpw table.dptbl td.bq{background:linear-gradient(to left,color-mix(in srgb,var(--pos) 18%,transparent) var(--w),transparent var(--w))!important}
main .dpw table.dptbl td.aq{background:linear-gradient(to left,color-mix(in srgb,var(--neg) 16%,transparent) var(--w),transparent var(--w))!important}
main .dpw table.dptbl tfoot td,main .dpw table.dptbl tfoot th{text-align:left;font-weight:600;color:var(--tx)}
main .dpw table.dptbl tfoot td:nth-child(2),main .dpw table.dptbl tfoot td:nth-child(4){text-align:right}
.fav{display:inline-grid;place-items:center;width:32px;height:32px;border-radius:8px;color:#fff;font-weight:600;font-size:var(--fs-sm);margin-right:12px;flex:none;vertical-align:middle}
.vhd .lg{display:inline-block;width:8px;height:8px;border-radius:50%;margin:0 6px 0 12px;background:var(--bar-sel)}.vhd .lg.d{background:var(--accent)}
.dvs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin:16px 0 8px}.dvs span{display:block;font-size:var(--fs-xs);color:var(--mut)}.dvs b{display:block;font-size:var(--fs-md);margin-top:4px}
@media (max-width:640px){.dvs{grid-template-columns:1fr}}
/* ===== mobile / ux audit fixes ===== */
.learn{display:flex;flex-wrap:wrap;gap:0 18px;align-items:center}.learn span{color:var(--mut)}
#chart .bll{paint-order:stroke;stroke:var(--bg);stroke-width:5px;stroke-linejoin:round}
.fc span{white-space:nowrap}
@media (max-width:640px){
 .tabs{gap:16px;overflow-x:auto;scrollbar-width:none;min-width:0;flex:1}.tabs::-webkit-scrollbar{display:none}.tabs a{font-size:var(--fs-sm);padding-left:2px;padding-right:2px;flex:none;white-space:nowrap}
 .fplot{height:216px}.fcols{bottom:40px}.fc span{top:calc(100% + 8px);bottom:auto;white-space:normal;line-height:1.15;font-size:var(--fs-xs);padding:0 1px}
 main .blk .dpc{padding:8px 12px 12px}
 main .dpw table.dptbl{table-layout:fixed;width:100%}
 main .dpw table.dptbl th,main .dpw table.dptbl td{padding:12px 4px;font-size:var(--fs-xs);white-space:nowrap;overflow:hidden}
 main .dpw table.dptbl td:nth-child(3),main .dpw table.dptbl th:nth-child(3){padding-left:14px}
 main .dpw table.dptbl th{font-size:var(--fs-xs);letter-spacing:.02em}
}
.evd .evl{white-space:nowrap;text-decoration:none;border:0;color:var(--accent);font-weight:600;font-size:var(--fs-sm)}.evd .evl::after{content:' →'}
.evd .evm b{white-space:nowrap}
@media (max-width:640px){.dly{font-size:var(--fs-xs);gap:2px 8px;flex-wrap:wrap}.dly a{white-space:nowrap;margin-left:14px}}
.learn a{display:inline-flex;align-items:center;min-height:44px;padding:0}.learn span{display:inline-flex;align-items:center;min-height:44px}
/* ===== UX polish: interaction, mobile tables, chips ===== */
.cmpl{display:flex;flex-wrap:wrap;gap:0 18px;align-items:center;font-size:var(--fs-sm)}.cmpl b{margin-right:2px}.cmpl a{display:inline-flex;align-items:center;min-height:44px;color:var(--accent)}.cmpl a:hover{text-decoration:underline}
a:focus-visible,button:focus-visible,summary:focus-visible,input:focus-visible{outline:2px solid var(--accent);outline-offset:2px;border-radius:8px}
.pill,.seg button,.btn,.sip,.chainlink,.fut,.evc summary{transition:background-color .15s,border-color .15s,transform .1s}
.pill:active,.btn:active,.seg button:active{transform:scale(.97)}
@media (hover:hover){
 .sip:hover,.chainlink:hover,.fut:hover,.evd:hover{border-color:color-mix(in srgb,var(--accent) 35%,var(--line))}
 main .blk table tbody tr:hover td{background:var(--elev)}
 main .dpw table tbody tr:hover td{background:none}
}
main .blk table tbody tr:last-child td{border-bottom:0}
@media (max-width:640px){
 #shq{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;margin-left:calc(-1 * max(16px,env(safe-area-inset-left,0px)));margin-right:calc(-1 * max(16px,env(safe-area-inset-right,0px)));padding:0 max(16px,env(safe-area-inset-left,0px))}
 #shq::-webkit-scrollbar{display:none}#shq .pill{flex:none}
 main .blk#mf .tw table{width:100%;min-width:0}
 main .blk#mf td:first-child{white-space:normal;line-height:1.35}
 main .blk#mf .tw td:first-child{position:relative;padding-left:44px!important}
 main .blk#mf td:first-child .fav{position:absolute;left:0;top:50%;transform:translateY(-50%);margin:0}
 main .blk#peers td:first-child,main .blk#peers th:first-child{position:sticky;left:0;background:var(--card);z-index:1;min-width:150px;max-width:150px;white-space:normal}
 main .blk#peers td:first-child .co b{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;font-size:var(--fs-sm);line-height:1.3}
 main .blk#peers .co img,main .blk#peers .co .lg{width:28px;height:28px}
 main .blk#peers td:nth-child(3){min-width:116px}
 main .blk#peers .sc{position:relative}
}
/* ===== Mutual funds invested: Groww match ===== */
main .blk#mf .sc{padding:0 20px}
main .blk#mf table th{text-transform:none;letter-spacing:0;font-size:var(--fs-sm);font-weight:400;color:var(--mut);padding:18px 0 14px}
main .blk#mf table td{padding:16px 0;font-size:var(--fs-sm);line-height:1.4}
main .blk#mf table td:last-child{font-weight:400;color:var(--tx)}
main .blk#mf table tbody tr+tr td,main .blk#mf table tbody tr:first-child td{border-top:1px solid var(--line2);border-bottom:0}
main .blk#mf .fav{width:36px;height:36px;border-radius:8px;margin-right:14px}
@media (max-width:640px){main .blk#mf .sc{padding:0 16px}main .blk#mf .tw td:first-child{padding-left:50px!important}}
@media (max-width:640px){#tf .m-hide{display:none}}
/* ===== chart timeline: segmented control ===== */
.tfrow{justify-content:center;border:0;padding-top:var(--s4);margin-top:var(--s3)}
.tf{flex:0 1 auto;justify-content:flex-start;gap:2px;padding:4px;background:var(--elev);border-radius:999px;max-width:100%}
.tf button{min-width:46px;min-height:36px;padding:0 14px;border:0;border-radius:999px;font-size:var(--fs-sm);font-weight:500;color:var(--tx2);background:transparent;transition:background-color .15s,color .15s,box-shadow .15s}
.tf button:hover{background:color-mix(in srgb,var(--tx) 6%,transparent)}
.tf button.on{background:var(--card);color:var(--tx);font-weight:600;box-shadow:0 1px 3px rgba(11,29,46,.16),0 0 0 1px var(--line)}
:root[data-theme="dark"] .tf button.on{background:var(--surf);box-shadow:0 0 0 1px var(--line)}
.tf button.ct{margin-left:6px;position:relative;color:var(--tx2)}
.tf button.ct::before{content:"";position:absolute;left:-5px;top:9px;bottom:9px;width:1px;background:var(--line)}
.tf button.ct.on{background:var(--card);color:var(--accent);box-shadow:0 1px 3px rgba(11,29,46,.16),0 0 0 1px var(--accent)}
:root[data-theme="dark"] .tf button.ct.on{background:var(--surf)}
@media (max-width:640px){
 .tfrow{justify-content:stretch}
 .tf{width:100%;gap:0;padding:3px}
 .tf button{flex:1;min-width:0;padding:0;min-height:40px;font-size:var(--fs-xs)}
 .tf button.ct{flex:0 0 44px;margin-left:4px}
}
/* ===== chart type toggle ===== */
.ctype{display:flex;gap:2px;padding:4px;background:var(--elev);border-radius:999px;flex:none}
.ctype button{display:grid;place-items:center;width:40px;height:36px;border:0;border-radius:999px;background:transparent;color:var(--tx2);transition:background-color .15s,color .15s,box-shadow .15s}
.ctype button svg{width:20px;height:20px}
.ctype button:hover{background:color-mix(in srgb,var(--tx) 6%,transparent)}
.ctype button.on{background:var(--card);color:var(--accent);box-shadow:0 1px 3px rgba(11,29,46,.16),0 0 0 1px var(--line)}
:root[data-theme="dark"] .ctype button.on{background:var(--surf)}
.tfrow{gap:10px}
@media (max-width:640px){.tfrow{flex-direction:row!important;align-items:center}.tf{width:auto;flex:1;min-width:0}.ctype button{width:36px;height:34px}.ctype{padding:3px}}
/* ===== delayed note above chart + timeline alignment ===== */
.dly{margin:var(--s3) 0 0}
.chartbox{margin-top:var(--s2)}
.tfrow{justify-content:space-between!important;align-items:center;gap:12px;margin-top:var(--s3);padding-top:0}
.tf{flex:1 1 auto;min-width:0;justify-content:space-between;gap:0;padding:4px;max-width:520px}
.tf button{flex:1 1 0;min-width:0;padding:0 8px}
.ctype{margin-left:auto}
@media (max-width:640px){
 .tfrow{gap:8px}
 .tf{max-width:none;padding:3px}
 .tf button{min-height:38px;padding:0;font-size:var(--fs-xs)}
}
/* ===== grouping: tighter inside a group, clear break between groups ===== */
main .blk{margin-top:var(--s6)}
main .blk[data-g],main .tc2[data-g]{margin-top:72px;padding-top:28px;border-top:1px solid var(--line)}
main .tc2[data-g]{margin-bottom:0}
main .blk[data-g]::before,main .tc2[data-g]::before{content:attr(data-g);display:block;margin-bottom:20px;font-size:var(--fs-xs);font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--accent)}
main .blk#performance[data-g],main .blk#tech-summary[data-g],main .blk#events-list[data-g]{margin-top:var(--s6);padding-top:0;border-top:0}
main .blk#performance[data-g]::before,main .blk#tech-summary[data-g]::before,main .blk#events-list[data-g]::before{margin-bottom:16px}
main .tc2[data-g]{margin-top:72px!important}
@media (max-width:640px){main .blk[data-g],main .tc2[data-g]{margin-top:56px!important;padding-top:24px}main .blk{margin-top:var(--s6)}}
main .tc2[data-g]::before{grid-column:1/-1;margin-bottom:0}
/* ===== subtle lines ===== */
:root{--hair:color-mix(in srgb,var(--line) 55%,transparent);--hair2:color-mix(in srgb,var(--line2) 70%,transparent)}
main .blk[data-g],main .tc2[data-g]{border-top-color:var(--hair)}
main .blk .dpc,main .blk .anr,main .blk#mf .sc,main .blk#peers .sc,main .blk#news-list .news,main .blk#shareholding .shc,main .blk#financials .fcard,main .tc,main .fut,main .chainlink,main .evd,main .evc,main .allfin,main .tw,.rcard{border-color:var(--hair)}
main table th,main table td{border-bottom-color:var(--hair2)}
main .blk#mf table tbody tr+tr td,main .blk#mf table tbody tr:first-child td{border-top-color:var(--hair2)}
.dpw .dptbl tfoot td,.dpw .dptbl tfoot th{border-top-color:var(--hair)}
.news .ni{border-top-color:var(--hair2)}
.tabbar{border-bottom-color:var(--hair)}
main .blk>.sec-d+*{margin-top:var(--s4)}
/* ===== sub-groups inside sections: hairlines + small labels ===== */
main .blk .p3,main .blk .rets,main .blk>.subh,main .blk .fgrow,main .blk .facts,main .blk .fstats,main .blk .anr .fgrid2{border-top:1px solid var(--hair);padding-top:var(--s5);margin-top:var(--s5)}
main .blk .p3::before,main .blk .rets::before{display:block;grid-column:1/-1;font-size:var(--fs-sm);font-weight:600;color:var(--tx2);margin-bottom:var(--s3)}
main .blk .p3::before{content:"Trading details"}
main .blk .rets::before{content:"Returns"}
main .blk>.subh{font-size:var(--fs-sm);font-weight:600;color:var(--tx2);text-transform:none;letter-spacing:0}
main .blk .rets{display:grid}
main .blk .rets::before{grid-column:1/-1}
main .blk .fgrow{margin-top:var(--s6)}
main .blk>.allfin{margin-top:var(--s5)}
main .blk .fstats{margin-top:var(--s6)}
main .blk#fno-data>h2~h2{border-top:1px solid var(--hair);padding-top:var(--s6);margin-top:var(--s7)}
main .blk#fno-data>.chainlink+h2{margin-top:var(--s6)}
main .blk#events-list>h3.evy:last-of-type{border-top:1px solid var(--hair);padding-top:var(--s6);margin-top:var(--s7)}
main .blk .dpt{padding-bottom:var(--s3)}
main .blk#about .abt{margin-bottom:0}
main .blk .facts2{margin-top:var(--s3)}
.learn{border-top:1px solid var(--hair);padding-top:var(--s2);margin-top:var(--s6)}
.blk>.note{margin-top:var(--s4)}
main .blk .p3::before,main .blk .rets::before{margin-bottom:0}main .blk .p3{row-gap:var(--s4)}main .blk .p3>div,main .blk .rets>div{margin-top:0}
main .blk .p3::before{margin-bottom:calc(-1 * var(--s2))}
/* ===== Mutual funds + similar stocks: Groww match ===== */
main .blk:is(#mf,#peers) .sc{padding:0!important;border-radius:16px;overflow:hidden}
main .blk:is(#mf,#peers) .tw{overflow-x:auto}
main .blk:is(#mf,#peers) table{width:100%;border-collapse:collapse}
main .blk:is(#mf,#peers) table th{font-size:var(--fs-sm);font-weight:400;color:var(--mut);text-transform:none;letter-spacing:0;padding:20px 12px 16px;border-bottom:1px solid var(--hair);white-space:nowrap}
main .blk:is(#mf,#peers) table td{padding:14px 12px;border-bottom:1px solid var(--hair)!important;vertical-align:middle}
main .blk:is(#mf,#peers) table th:first-child,main .blk:is(#mf,#peers) table td:first-child{padding-left:20px!important}
main .blk:is(#mf,#peers) table th:last-child,main .blk:is(#mf,#peers) table td:last-child{padding-right:20px!important}
main .blk#mf table tbody tr:last-child td{border-bottom:0!important}
main .blk#mf table tbody tr+tr td,main .blk#mf table tbody tr:first-child td{border-top:0}
main .blk#mf table td:first-child{position:relative;padding-left:70px!important;min-height:64px}
main .blk#mf .fav{position:absolute;left:20px;top:50%;transform:translateY(-50%);margin:0;width:36px;height:36px;border-radius:8px}
main .blk#mf table td{padding-top:18px;padding-bottom:18px}
main .blk#peers .co{gap:14px;min-width:0}
main .blk#peers .co img,main .blk#peers .co .lg{width:40px;height:40px;border-radius:8px;border:1px solid var(--hair);background:#fff;padding:3px;object-fit:contain}
main .blk#peers .co b{font-size:var(--fs-sm);font-weight:400;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:200px;display:block}
main .blk#peers .co small{font-size:var(--fs-sm);margin-top:4px}
main .blk#peers td.num b{font-size:var(--fs-md);font-weight:600}
main .blk#peers td small{margin-top:4px;font-size:var(--fs-sm)}
.mr2{display:flex;align-items:center;gap:8px;min-width:150px;justify-content:center}
.mr2 span{font-size:var(--fs-xs);color:var(--mut)}
.mr2 .trk{position:relative;flex:1;height:3px;border-radius:2px;background:var(--surf);min-width:80px}
.mr2 .trk i{position:absolute;top:50%;width:5px;height:14px;border-radius:3px;background:var(--tx);transform:translate(-50%,-50%)}
main .blk#peers .seemore{display:flex;align-items:center;gap:6px;width:100%;padding:18px 20px;min-height:56px;font-size:var(--fs-sm);font-weight:500;text-decoration:underline dashed;text-decoration-thickness:1px;text-underline-offset:6px;text-decoration-color:var(--tx)}
main .blk#peers .seemore svg{width:14px;height:14px}
@media (max-width:640px){
 main .blk:is(#mf,#peers) table th:first-child,main .blk:is(#mf,#peers) table td:first-child{padding-left:16px!important}
 main .blk:is(#mf,#peers) table th:last-child,main .blk:is(#mf,#peers) table td:last-child{padding-right:16px!important}
 main .blk:is(#mf,#peers) table th{padding:16px 10px 12px}
 main .blk#mf table td:first-child{padding-left:62px!important}
 main .blk#mf .fav{left:16px;width:34px;height:34px}
 main .blk#mf table td{font-size:var(--fs-sm);padding-top:16px;padding-bottom:16px}
 main .blk#peers table th:first-child,main .blk#peers table td:first-child{min-width:170px;max-width:170px}
 main .blk#peers .co img,main .blk#peers .co .lg{width:36px;height:36px}
 main .blk#peers .co b{font-size:var(--fs-sm);max-width:104px}
 .mr2{min-width:130px}
 main .blk#peers .seemore{padding:16px}
}
main .blk#mf .sc table td{padding-top:24px!important;padding-bottom:24px!important}
@media (max-width:640px){main .blk#mf .sc table td{padding-top:18px!important;padding-bottom:18px!important}}
main .blk#peers td small.pos{color:var(--pos)!important}main .blk#peers td small.neg{color:var(--neg)!important}
/* ===== audit fixes: tap targets, analyst spacing ===== */
.ctype button{width:44px;height:44px}
.ctype{padding:3px}
.anr{gap:0}.anr .fgrid2{margin-top:var(--s5)}.anr .anb{margin:0}
@media (max-width:640px){
 .tf button{min-height:44px}
 .ctype button{width:44px;height:44px}
}
/* ===== technical summary: responsive gauge + card ===== */
main .tc.sum{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(0,1fr);gap:var(--s6);align-items:center;padding:24px}
.sum .sg{min-width:0}
.sum .vd{display:inline-flex;align-items:center;gap:8px;margin-top:8px;font:600 var(--fs-lg)/1.2 'Inter',sans-serif;letter-spacing:-.01em}
.sum .vd i{width:10px;height:10px;border-radius:50%;background:var(--mut)}
.sum .vd.bull{color:var(--pos)}.sum .vd.bull i{background:var(--pos)}
.sum .vd.bear{color:var(--neg)}.sum .vd.bear i{background:var(--neg)}
.sum .gauge{display:flex;gap:3px;align-items:stretch;height:36px;margin-top:20px;width:100%}
.sum .gauge i{flex:1 1 0;min-width:2px;width:auto;border-radius:2px}
.sum .gmark{position:relative;height:14px;margin-top:4px}
.sum .gmark i{left:0;transform:translateX(-50%)}
.gscale{display:flex;justify-content:space-between;font-size:var(--fs-xs);color:var(--mut);margin-top:6px}
.sum .cnt{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
.sum .cnt>div{background:var(--elev);border-radius:12px;padding:12px 14px;text-align:left}
.sum .cnt span{display:flex;align-items:center;gap:6px;font-size:var(--fs-xs);color:var(--tx2)}
.sum .cnt i{width:8px;height:8px;border-radius:50%;margin:0}
.sum .cnt b{font:600 var(--fs-xl)/1.1 'Inter',sans-serif;margin-top:6px;color:var(--tx)}
@media (max-width:900px){main .tc.sum{grid-template-columns:1fr;gap:var(--s5);padding:20px}}
@media (max-width:420px){.sum .vd{font-size:var(--fs-lg)}.sum .gauge{height:30px;gap:2px}.sum .cnt{gap:8px}.sum .cnt>div{padding:10px}.sum .cnt b{font-size:var(--fs-lg)}}
.sum .sg>small{display:block;font-size:var(--fs-sm)}.sum .vd{display:flex;width:fit-content}
/* ===== spacing system inside sections (final) ===== */
:root{--in1:8px;--in2:12px;--in3:16px;--in4:20px;--in5:24px;--in6:32px}
main .blk>h2{margin:0}
main .blk>h2+*,main .blk>.sec-d+*,main .blk>.chips,main .blk>.frow{margin-top:var(--in4)}
main .blk>.sec-d{margin-top:var(--in1);line-height:1.5}
main .blk>h2+.chips,main .blk>.sec-d+.chips{margin-top:var(--in4)}
main .blk .chips{gap:var(--in2);margin-bottom:0}
main .blk .chips+.shc,main .blk .chips+*{margin-top:var(--in4)}
main .blk .frow{display:flex;align-items:center;justify-content:space-between;gap:var(--in3);margin-bottom:var(--in4)}
main .blk .frow+.fcard{margin-top:0}
/* cards: one padding rule */
main .blk .dpc,main .blk .anr,main .blk#shareholding .shc,main .blk#financials .fcard,main .blk#news-list .news,main .tc{padding:var(--in4) var(--in5)}
main .blk#mf .sc,main .blk#peers .sc{padding:0!important}
/* sub-blocks */
main .blk .p3,main .blk .rets,main .blk>.subh,main .blk .fgrow,main .blk .facts,main .blk .fstats,main .blk .anr .fgrid2{margin-top:var(--in5);padding-top:var(--in5)}
main .blk .p3,main .blk .rets{row-gap:var(--in4)}
main .blk .pnote{margin-top:var(--in3)}
main .blk .pr+.pbar{margin-top:var(--in2)}
main .blk .pbar+.pr{margin-top:var(--in5)}
main .blk .note,main .blk>.note{margin-top:var(--in3);line-height:1.5}
main .blk .learn{margin-top:var(--in6);padding-top:var(--in1)}
main .blk .fr{padding-top:var(--in3);padding-bottom:var(--in3)}
main .blk .faq details summary{padding:var(--in4) 0}
main .blk .take li+li{margin-top:var(--in3)}
main .blk .seo{margin-top:var(--in5)}
main .blk .abt{margin-top:var(--in3)}
main .blk .facts{margin-top:var(--in4)}
main .blk .facts2{margin-top:var(--in2)}
main .blk .fper{margin-bottom:var(--in3)}
main .blk .lgs{gap:var(--in5);margin-bottom:var(--in4)}
main .blk .fplot{margin-top:var(--in5)}
main .blk .dpt{margin-bottom:var(--in3)}
main .blk .dpbar{margin-bottom:var(--in4)}
main .blk#fno-data .oi3{margin-top:var(--in4)}
main .blk#fno-data .oibar{margin-top:var(--in3)}
main .blk#fno-data .oiread{margin-top:var(--in3)}
main .blk#fno-data>h2~h2{margin-top:var(--in6);padding-top:var(--in6)}
main .blk#fno-data .futs{margin-top:var(--in4);gap:var(--in3)}
main .blk .evd,main .blk .evc{margin-top:var(--in3)}
main .blk .evy{margin-top:var(--in5);margin-bottom:0}
main .blk .evy+.evd{margin-top:var(--in3)}
.sum .cnt{gap:var(--in3)}
@media (max-width:640px){
 main .blk>h2+*,main .blk>.sec-d+*,main .blk>.chips,main .blk>.frow{margin-top:var(--in3)}
 main .blk .dpc,main .blk .anr,main .blk#shareholding .shc,main .blk#financials .fcard,main .blk#news-list .news,main .tc{padding:var(--in3)}
 main .blk .p3,main .blk .rets,main .blk>.subh,main .blk .fgrow,main .blk .facts,main .blk .fstats,main .blk .anr .fgrid2{margin-top:var(--in4);padding-top:var(--in4)}
 main .blk .pbar+.pr{margin-top:var(--in4)}
 main .blk .learn{margin-top:var(--in5)}
 main .blk .lgs{gap:var(--in4)}
 main .blk#fno-data>h2~h2{margin-top:var(--in5);padding-top:var(--in5)}
 main .tc.sum{padding:var(--in4)}
}
main .blk .p3::before,main .blk .rets::before{margin-bottom:calc(-1 * var(--in2))}
main .blk .rets{row-gap:var(--in4)}
main .blk .fstats{border-left:0;border-right:0;border-bottom:0;border-radius:0;background:none;padding-left:0;padding-right:0}
main .blk>.allfin{border:0;border-radius:0;background:none;padding:0}main .blk>.allfin>summary{padding:var(--in3) 0;min-height:48px}
/* ===== responsive refinements ===== */
html{-webkit-text-size-adjust:100%;text-size-adjust:100%}
a,button,summary,.pill{touch-action:manipulation;-webkit-tap-highlight-color:transparent}
main .blk,main .tc2{scroll-margin-top:calc(var(--hdr,64px) + 64px)}
main .blk>h2{font-size:var(--fs-lg)}
.price .ltp{font-size:var(--fs-xxl)}
@media (min-width:700px) and (max-width:900px){
 .qr{grid-template-columns:repeat(3,minmax(0,1fr));gap:var(--in5)}
 main .blk .qc{border:0!important;padding:0!important}
 main .blk .qc:first-child{border-top:0!important}
}
@media (min-width:700px) and (max-width:1024px){.tc2{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:var(--in5)}}
@media (min-width:1025px){.tc2{gap:var(--in5)}}
/* ===== first scroll ===== */
.topcr{margin:4px 0 0;padding:0}
#top{display:grid;grid-template-columns:auto minmax(0,1fr) auto;column-gap:14px;align-items:center;margin-top:0}
#top>*{grid-column:1/-1;min-width:0}
#top .bar-ico{display:contents}
#top .logo{grid-column:1;grid-row:1/3;width:52px;height:52px;border-radius:12px;margin:0}
#top .sym{grid-column:2;grid-row:1;margin:0;align-self:end;font-size:var(--fs-xs);letter-spacing:.04em;text-transform:uppercase}
#top h1{grid-column:2;grid-row:2;margin:2px 0 0;align-self:start;font-size:var(--fs-md)}
#top .icons{grid-column:3;grid-row:1/3;gap:8px}
#top .icons a,#top .icons button{width:40px;height:40px}
#top .price{margin-top:var(--s5)}
#top .hint{display:flex;align-items:center;gap:8px;margin-top:6px;font-size:var(--fs-sm);min-height:1.4em}
#top .hint .dot{width:7px;height:7px;border-radius:50%;background:var(--amber);flex:none}
#top .chartbox{margin-top:var(--s3)}
#chart{height:clamp(240px,38vh,380px)}
@media (max-width:640px){
 #top .logo{width:44px;height:44px}
 #top .price{margin-top:var(--s4)}
 #chart{height:clamp(210px,31vh,300px)}
 #top .icons a,#top .icons button{width:38px;height:38px}
 #top .icons{gap:6px}
 .tabbar{margin-top:var(--s4)}
}
/* mutual funds: same table language as similar stocks */
main .blk#mf .fav{width:40px;height:40px;border-radius:8px;border:1px solid var(--hair);background:#fff;font-size:var(--fs-md);font-weight:600;left:20px}
main .blk#mf .sc table td{padding-top:14px!important;padding-bottom:14px!important}
main .blk#mf table td:first-child{font-size:var(--fs-sm);font-weight:400;min-height:70px}
main .blk#mf table tbody tr:last-child td{border-bottom:1px solid var(--hair)!important}
main .blk#mf .seemore{display:flex;align-items:center;gap:6px;width:100%;padding:18px 20px;min-height:56px;font-size:var(--fs-sm);font-weight:500;text-decoration:underline dashed;text-decoration-thickness:1px;text-underline-offset:6px;text-decoration-color:var(--tx);background:none;border:0}
main .blk#mf .seemore svg{width:14px;height:14px;stroke:currentColor;fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
@media (max-width:640px){main .blk#mf .fav{width:36px;height:36px;left:16px}main .blk#mf .sc table td{padding-top:16px!important;padding-bottom:16px!important}main .blk#mf .seemore{padding:16px}}
main .blk#mf .sc table td{height:78px}
@media (max-width:640px){main .blk#mf .sc table td{height:72px}}
/* tap area 44px, visible circle 38px */
#top .icons a,#top .icons button{width:44px;height:44px;border:0!important;position:relative;background:none!important}
#top .icons a::before,#top .icons button::before{content:"";position:absolute;inset:3px;border-radius:50%;border:1px solid var(--line);transition:border-color .15s,background-color .15s}
#top .icons a:hover::before,#top .icons button:hover::before{border-color:var(--accent);background:var(--elev)}
#top .icons{gap:0;margin-right:-3px}
#top .icons svg{position:relative}
@media (max-width:640px){#top .icons a,#top .icons button{width:44px;height:44px}#top .icons{gap:0}}
/* ===== compact spacing pass (reduce scroll) ===== */
:root{--in1:6px;--in2:10px;--in3:14px;--in4:16px;--in5:20px;--in6:24px}
main .blk{margin-top:28px}
main .blk[data-g],main .tc2[data-g]{margin-top:48px!important;padding-top:20px}
main .blk[data-g]::before,main .tc2[data-g]::before{margin-bottom:12px}
main .blk#performance[data-g],main .blk#tech-summary[data-g],main .blk#events-list[data-g]{margin-top:24px!important}
main .blk#performance[data-g]::before,main .blk#tech-summary[data-g]::before,main .blk#events-list[data-g]::before{margin-bottom:12px}
.tabbar{margin-top:var(--s4)}
/* cards */
main .blk .dpc,main .blk .anr,main .blk#shareholding .shc,main .blk#financials .fcard,main .blk#news-list .news,main .tc{padding:var(--in4) var(--in5)}
main .tc.sum{padding:var(--in5)}
/* tables */
main .blk table th{padding-top:12px;padding-bottom:10px}
main .blk table td{padding-top:10px;padding-bottom:10px}
main .blk:is(#mf,#peers) table th{padding:14px 12px 10px}
main .blk:is(#mf,#peers) table td{padding-top:10px!important;padding-bottom:10px!important}
main .blk#mf .sc table td{height:64px;padding-top:10px!important;padding-bottom:10px!important}
main .blk#peers .co img,main .blk#peers .co .lg,main .blk#mf .fav{width:36px;height:36px}
main .blk#mf .fav{font-size:var(--fs-md)}
main .blk#mf table td:first-child{min-height:0;padding-left:64px!important}
main .blk#peers td small,main .blk#peers .co small{margin-top:2px}
main .blk:is(#mf,#peers) .seemore{padding:12px 20px;min-height:48px}
main .dpw table.dptbl th,main .dpw table.dptbl td{padding-top:9px;padding-bottom:9px}
#opttbl td,#opttbl th{padding-top:10px;padding-bottom:10px}
main .blk .fr{padding-top:11px;padding-bottom:11px}
main .blk .learn{margin-top:20px;padding-top:2px}
main .blk .learn a,main .blk .learn span{min-height:40px}
.cmpl a{min-height:40px}
main .blk .p3,main .blk .rets{row-gap:var(--in3)}
main .blk .qc{padding-bottom:0}
.evd,.evc>summary{padding-top:12px;padding-bottom:12px}
main .blk .evy{margin-top:var(--in5)}
main .blk .faq details summary{padding:var(--in3) 0}
main .blk>h2+*,main .blk>.sec-d+*{margin-top:var(--in4)}
#top .price{margin-top:var(--s4)}
@media (max-width:640px){
 main .blk{margin-top:24px}
 main .blk[data-g],main .tc2[data-g]{margin-top:40px!important;padding-top:16px}
 main .blk#performance[data-g],main .blk#tech-summary[data-g],main .blk#events-list[data-g]{margin-top:20px!important}
 main .blk .dpc,main .blk .anr,main .blk#shareholding .shc,main .blk#financials .fcard,main .blk#news-list .news,main .tc{padding:var(--in3)}
 main .tc.sum{padding:var(--in4)}
 main .blk#mf .sc table td{height:60px}
 main .blk:is(#mf,#peers) table td:first-child{padding-left:16px!important}
 main .blk#mf table td:first-child{padding-left:56px!important}
 main .blk>h2+*,main .blk>.sec-d+*{margin-top:var(--in3)}
 main .blk .learn{margin-top:16px}
 main .blk .p3,main .blk .rets,main .blk>.subh,main .blk .fgrow,main .blk .facts,main .blk .fstats,main .blk .anr .fgrid2{margin-top:var(--in4);padding-top:var(--in4)}
}
main .blk .dpbar{margin-bottom:var(--in2)}main .blk .dpw{margin-top:var(--in2)}main .blk .dpt{margin-bottom:var(--in2)}
/* ===== first scroll v3 ===== */
.topcr a{padding-left:0;padding-right:0}
.topcr{margin-top:0;font-size:var(--fs-xs);flex-wrap:nowrap;overflow:hidden;white-space:nowrap}
.topcr [aria-current]{overflow:hidden;text-overflow:ellipsis}
#top .price{display:flex;align-items:center;flex-wrap:wrap;gap:6px 12px;margin-top:var(--s4)}
#top .price .ltp{letter-spacing:-.02em}
#top .price .chg{display:inline-flex;align-items:center;gap:4px;padding:3px 10px;border-radius:999px;font-size:var(--fs-sm);font-weight:600;background:color-mix(in srgb,var(--mut) 12%,transparent)}
#top .price .chg.pos{background:color-mix(in srgb,var(--pos) 12%,transparent)}
#top .price .chg.neg{background:color-mix(in srgb,var(--neg) 12%,transparent)}
#top .price .chg::before{content:"";width:0;height:0;border-left:4px solid transparent;border-right:4px solid transparent}
#top .price .chg.pos::before{border-bottom:6px solid currentColor}
#top .price .chg.neg::before{border-top:6px solid currentColor}
#top .price .per{color:var(--mut);font-size:var(--fs-sm)}
#top .chartbox{margin-top:var(--s2)}
@media (max-width:640px){
 .topcr a{min-height:44px;padding-right:4px}
 #top .price{margin-top:var(--s3)}
 #top .price .ltp{font-size:var(--fs-xxl)}
}
/* ===== header: logo row, then symbol + name below (as before) ===== */
#top{display:block}
#top>*{grid-column:auto}
#top .bar-ico{display:flex;justify-content:space-between;align-items:center;margin-top:var(--s3)}
#top .logo{grid-column:auto;grid-row:auto;width:48px;height:48px;border-radius:12px}
#top .icons{grid-column:auto;grid-row:auto;margin-right:-3px}
#top .sym{margin:var(--s2) 0 0;align-self:auto;font-size:var(--fs-xs);letter-spacing:.04em;text-transform:none}
#top h1{margin:2px 0 0;font-size:var(--fs-md)}
#top .price{margin-top:var(--s3)}
@media (max-width:640px){#top .logo{width:44px;height:44px}#top .bar-ico{margin-top:var(--s2)}}
/* ===== exchange switch ===== */
#top .sym{position:relative;display:block}
.exsw{display:inline-flex;align-items:center;gap:4px;margin:-12px 0 -12px -8px;padding:12px 8px;min-height:44px;border:0;background:none;color:inherit;font:inherit;letter-spacing:inherit;border-radius:8px;cursor:pointer}
.exsw svg{width:14px;height:14px;color:var(--mut)}
.exsw:hover{color:var(--tx)}.exsw:hover svg{color:var(--tx)}
:root[data-theme="dark"] /* ===== first scroll v4: rhythm + less clutter ===== */
.topcr{margin:0 0 4px;color:var(--mut)}
.topcr [aria-current]{color:var(--tx2)}
#top .bar-ico{margin-top:var(--s2)}
#top .sym{margin-top:var(--s2);color:var(--mut)}
#top h1{margin:0}
#top .price{margin-top:var(--s3);gap:4px 10px}
#top .price .per{font-size:var(--fs-xs)}
#top .hint{margin-top:var(--s2);font-size:var(--fs-xs);color:var(--mut);min-height:0}
#top .hint .dot{width:6px;height:6px}
#top .chartbox{margin-top:var(--s3)}
.gl2{opacity:.55}
#chart .ax{font-size:var(--fs-xs);opacity:.9}
#chart .bll{font-size:var(--fs-xs)}
.tfrow{margin-top:var(--s3)}
.tabbar{margin-top:var(--s5)}
.exsw:focus-visible{outline:2px solid var(--accent);outline-offset:-2px}
@media (max-width:640px){
 .topcr{margin-bottom:0}
 #top .bar-ico{margin-top:0}
 #top .price{margin-top:var(--s2)}
 #top .chartbox{margin-top:var(--s2)}
 .tfrow{margin-top:var(--s2)}
 .tabbar{margin-top:var(--s4)}
}
/* ===== chart section spacing ===== */
#top .chartbox{margin-top:var(--s3);padding:0}
.tfrow{margin-top:var(--s4)}
#chart{height:clamp(260px,40vh,400px)}
@media (max-width:640px){#chart{height:clamp(230px,34vh,320px)}.tfrow{margin-top:var(--s3)}}
/* ===== design consistency pass ===== */
:root{--r-card:14px;--r-ctl:10px;--bd:var(--hair)}
/* cards: one radius, one border colour, one padding */
main .blk .dpc,main .blk .anr,main .blk#shareholding .shc,main .blk#financials .fcard,main .blk#news-list .news,main .tc,main .blk#mf .sc,main .blk#peers .sc,main .blk .fut,main .blk .chainlink,main .blk .evd,main .blk .evc,main .blk .dch,main .blk .tw,.rcard,.faq details{border-radius:var(--r-card)!important;border-color:var(--bd)!important}
.rcard{border-color:color-mix(in srgb,var(--accent) 22%,var(--line))!important}
main .blk .fut,main .blk .chainlink,main .blk .evd,main .blk .dch{padding:var(--in4) var(--in5)}
main .blk .evc{padding:0}
main .blk .evc>summary{padding:var(--in3) var(--in5)}
main .blk .tc{padding:var(--in4) var(--in5)}
/* buttons */
.btn{font-size:var(--fs-md);font-weight:600;border-radius:var(--r-ctl);min-height:44px}
.rcard .btn,.mob .btn{min-height:48px}
/* pills / chips / segmented */
.chips .pill,.pill{font-size:var(--fs-sm)}
.seg button{font-size:var(--fs-sm);border-radius:999px}
.seg{border-radius:999px}
/* tables: same horizontal rhythm, same header style where not card-table */
main .blk table th,main .blk table td{padding-left:14px;padding-right:14px}
main .blk table th{font-size:var(--fs-xs)}
main .blk:is(#mf,#peers) table th{font-size:var(--fs-sm)}
/* sub-headings */
main .blk>.subh,main .blk h3.evy{font-size:var(--fs-sm);font-weight:600;color:var(--tx2);text-transform:none;letter-spacing:0}
main .blk h3.evy{margin-top:var(--in5);margin-bottom:0}
/* links */
.cmpl,.cmpl a,.learn,.learn a{font-size:var(--fs-sm)}
.rl{font-size:var(--fs-sm)}
/* inputs */
input{border-radius:var(--r-ctl)}
/* ===== section rhythm (final) ===== */
:root{--sec:32px;--grp:44px;--grp-in:24px}
main .blk{margin-top:var(--sec)}
main .blk[data-g],main .tc2[data-g]{margin-top:var(--grp)!important;padding-top:var(--grp-in)}
main .blk#performance[data-g],main .blk#tech-summary[data-g],main .blk#events-list[data-g]{margin-top:var(--s5)!important;padding-top:0}
main .blk .learn{border-top:0;padding-top:0;margin-top:var(--in5)}
main .blk>.note{margin-bottom:0}
/* last block in a section never adds trailing space */
main .blk>:last-child{margin-bottom:0}
.tabbar{margin-bottom:0}
main .panel>.blk:first-child,main .panel>.tc2:first-child{margin-top:var(--s5)}
@media (max-width:640px){
 :root{--sec:28px;--grp:36px;--grp-in:20px}
 main .blk .learn{margin-top:var(--in4)}
}
/* ===== slightly stronger hairlines ===== */
:root[data-theme="light"]{--line:#D8DFE8;--line2:#E6EBF1}
:root[data-theme="dark"]{--line:#38383F;--line2:#26262B}
:root{--hair:var(--line);--hair2:color-mix(in srgb,var(--line) 70%,transparent)}
/* ===== accordions (FAQ, All financials, dividend years) ===== */
@keyframes acin{from{opacity:0;transform:translateY(-4px)}to{opacity:1;transform:none}}
main .blk .faq{gap:0;margin-top:var(--in4)}
main .blk .faq details{background:none;border:0!important;border-bottom:1px solid var(--hair)!important;border-radius:0!important;padding:0}
main .blk .faq details:first-child{border-top:1px solid var(--hair)!important}
main .blk .faq summary{min-height:56px;padding:var(--in3) 0;font-size:var(--fs-md);font-weight:500;gap:var(--in4);line-height:1.4}
main .blk .faq summary::after{width:28px;height:28px;border-radius:50%;background:none;border:1px solid var(--hair);color:var(--tx2);font-size:var(--fs-md);line-height:1;transition:background-color .15s,border-color .15s,color .15s}
main .blk .faq summary:hover::after{border-color:var(--accent);color:var(--accent)}
main .blk .faq details[open] summary{font-weight:600}
main .blk .faq details[open] summary::after{background:var(--accent);border-color:var(--accent);color:var(--accent-ink)}
main .blk .faq p{border-top:0;padding:0 44px var(--in4) 0;margin:0;line-height:1.65;font-size:var(--fs-sm);animation:acin .2s ease}
main .blk>.allfin{border:0!important;border-top:1px solid var(--hair)!important;border-bottom:1px solid var(--hair)!important;border-radius:0!important;background:none;padding:0;margin-top:var(--in5)}
main .blk>.allfin>summary{display:flex;align-items:center;justify-content:space-between;min-height:52px;padding:var(--in3) 0;font-size:var(--fs-md);font-weight:600;color:var(--accent);cursor:pointer;list-style:none}
main .blk>.allfin>summary::-webkit-details-marker{display:none}
main .blk>.allfin[open]>summary{border-bottom:1px solid var(--hair)}
main .blk>.allfin>*:not(summary){animation:acin .2s ease}
main .blk .evc>summary{min-height:64px;cursor:pointer;list-style:none}
main .blk .evc>summary::-webkit-details-marker{display:none}
main .blk .evc[open]{border-color:color-mix(in srgb,var(--accent) 30%,var(--line))!important}
main .blk .evc .chev{transition:transform .2s}
main .blk .evc[open] .chev{transform:rotate(180deg)}
@media (prefers-reduced-motion:reduce){main .blk .faq p,main .blk>.allfin>*:not(summary){animation:none}}
/* ===== accordions: clean Groww-style ===== */
main .blk .faq summary{min-height:56px;font-size:var(--fs-md);font-weight:500;color:var(--tx)}
main .blk .faq details[open] summary{font-weight:500}
main .blk .faq summary::after{content:"";width:8px;height:8px;border:0;border-right:1.5px solid var(--tx2);border-bottom:1.5px solid var(--tx2);border-radius:0;background:none!important;transform:rotate(45deg) translate(-2px,-2px);margin:0 6px 0 0;transition:transform .2s;flex:none}
main .blk .faq summary:hover::after{border-color:var(--accent);background:none}
main .blk .faq details[open] summary::after{transform:rotate(-135deg) translate(-2px,-2px);background:none!important;border-color:var(--tx2);color:inherit}
main .blk .faq p{padding-right:32px;color:var(--tx2)}
main .blk>.allfin{border:0!important;margin-top:var(--in4)}
main .blk>.allfin>summary{min-height:44px;padding:var(--in2) 0;font-size:var(--fs-sm);color:var(--tx)}
main .blk>.allfin[open]>summary{border-bottom:0;margin-bottom:var(--in3)}
main .blk .evc[open]{border-color:var(--hair)!important}
/* ===== mutual funds: spacing identical to similar stocks ===== */
main .blk#mf .sc table td:first-child{position:static!important;padding-left:20px!important;padding-right:12px}
main .blk#mf .sc table td:first-child .fav{position:static!important;transform:none!important;display:inline-grid;vertical-align:middle;margin:0 14px 0 0!important;width:36px;height:36px;left:auto}
main .blk#mf .sc table td:first-child .fn{display:inline-block;vertical-align:middle;max-width:calc(100% - 54px);white-space:normal;line-height:1.35}
main .blk#mf .sc table td:last-child{padding-right:20px!important}
main .blk#mf .sc table td{height:67px;padding-top:10px!important;padding-bottom:10px!important}
main .blk#mf .sc table th:first-child{padding-left:20px!important}main .blk#mf .sc table th:last-child{padding-right:20px!important}
@media (max-width:640px){
 main .blk#mf .sc table td:first-child{padding-left:16px!important}
 main .blk#mf .sc table td:first-child .fav{margin-right:12px!important}
 main .blk#mf .sc table td:first-child .fn{max-width:calc(100% - 50px)}
 main .blk#mf .sc table td:last-child{padding-right:16px!important}
 main .blk#mf .sc table td{height:67px}
 main .blk#mf .sc table th:first-child{padding-left:16px!important}main .blk#mf .sc table th:last-child{padding-right:16px!important}
}
main .blk:is(#mf,#peers) .sc .tw{border-radius:0!important;border:0!important}
/* ===== clean: spacing instead of divider lines ===== */
:root{--sec:36px;--grp:60px;--grp-in:0px}
main .blk[data-g],main .tc2[data-g]{border-top:0!important;padding-top:0!important;margin-top:var(--grp)!important}
main .blk#performance[data-g],main .blk#tech-summary[data-g],main .blk#events-list[data-g]{margin-top:var(--s5)!important}
main .blk[data-g]::before,main .tc2[data-g]::before{margin-bottom:14px}
main .blk .p3,main .blk .rets,main .blk>.subh,main .blk .fgrow,main .blk .facts,main .blk .fstats,main .blk .anr .fgrid2{border-top:0!important;padding-top:0!important;margin-top:var(--in6)}
main .blk .p3::before,main .blk .rets::before{margin-bottom:0}
main .blk#fno-data>h2~h2{border-top:0!important;padding-top:0!important;margin-top:var(--grp-sub,44px)}
main .blk#events-list>h3.evy:last-of-type{border-top:0!important;padding-top:0!important}
main .blk .learn{margin-top:var(--in5)}
.anr .fgrid2{margin-top:var(--in5)}
.tabbar{border-bottom:1px solid var(--hair)}
@media (max-width:640px){
 :root{--sec:30px;--grp:48px;--grp-sub:36px}
 main .blk .p3,main .blk .rets,main .blk>.subh,main .blk .fgrow,main .blk .facts,main .blk .fstats,main .blk .anr .fgrid2{margin-top:var(--in5)}
 main .blk#fno-data>h2~h2{margin-top:var(--grp-sub)}
}
main .blk#fno-data[data-g]{margin-top:var(--s5)!important}
/* ===== micro animations ===== */
@property --w{syntax:'<percentage>';inherits:false;initial-value:0%}
@keyframes lndraw{to{stroke-dashoffset:0}}
@keyframes fadein{from{opacity:0}to{opacity:1}}
@keyframes popin{from{opacity:0;transform:scale(.2)}to{opacity:1;transform:scale(1)}}
@keyframes growy{from{transform:scaleY(0)}to{transform:scaleY(1)}}
@keyframes growx{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@keyframes ltpup{0%{color:var(--pos)}100%{color:var(--tx)}}
@keyframes ltpdn{0%{color:var(--neg)}100%{color:var(--tx)}}
@keyframes chgpop{0%{transform:scale(.9)}60%{transform:scale(1.07)}100%{transform:scale(1)}}
.shb i,.ans i,.oibar i,.dpbar i,.cmp i{transform-origin:left}
.vb i,.db i,.sum .gauge i,.fc i{transform-origin:bottom}
@media (prefers-reduced-motion:no-preference){
 #chart.anim .ln{stroke-dasharray:1;stroke-dashoffset:1;animation:lndraw 1s cubic-bezier(.22,1,.36,1) forwards}
 #chart.anim .ar{opacity:0;animation:fadein .9s .3s ease forwards}
 #chart.anim .ed{opacity:0;transform-box:fill-box;transform-origin:center;animation:popin .45s .95s cubic-bezier(.3,1.6,.5,1) forwards}
 #chart.anim .cn{transform-box:fill-box;transform-origin:50% 100%;animation:growy .5s var(--d,0ms) cubic-bezier(.22,1,.36,1) both}
 .price .ltp.fu{animation:ltpup .9s ease-out}
 .price .ltp.fd{animation:ltpdn .9s ease-out}
 /* bars grow in when their section scrolls into view */
 .js .blk:not(.in) :is(.shb i,.ans i,.oibar i,.dpbar i,.cmp i){transform:scaleX(0)}
 .js .blk.in :is(.shb i,.ans i,.oibar i,.dpbar i,.cmp i){animation:growx .8s cubic-bezier(.22,1,.36,1) both}
 .js .blk.in .shr:nth-of-type(2) .shb i,.js .blk.in .ans i:nth-child(2),.js .blk.in .oibar i:nth-child(2),.js .blk.in .dpbar i:nth-child(2),.js .blk.in .cmp i:nth-child(2){animation-delay:.1s}
 .js .blk.in .shr:nth-of-type(3) .shb i,.js .blk.in .ans i:nth-child(3){animation-delay:.2s}
 .js .blk.in .shr:nth-of-type(4) .shb i{animation-delay:.3s}
 .js .blk:not(.in) :is(.vb i,.db i,.sum .gauge i){transform:scaleY(0)}
 .js .blk.in :is(.vb i,.db i){animation:growy .6s calc(var(--i,0)*70ms) cubic-bezier(.22,1,.36,1) both}
 .js .blk.in .sum .gauge i{animation:growy .4s calc(var(--i,0)*16ms) cubic-bezier(.22,1,.36,1) both}
 .js #financials:not(.in) .fc i{opacity:0}
 .fplot.anim .fc i{animation:growy .6s calc(var(--i,0)*55ms) cubic-bezier(.22,1,.36,1) both}
 /* pointers slide to their value */
 .pbar i,.sum .gmark i,.rgb i,.mr2 .trk i{transition:left .9s cubic-bezier(.22,1,.36,1)}
 .js .blk:not(.in) :is(.pbar i,.rgb i,.mr2 .trk i){left:0!important}
 .js .blk:not(.in) .sum .gmark i{left:0!important}
 /* depth quantity shading */
 td.bq,td.aq{transition:--w .9s cubic-bezier(.22,1,.36,1)}
 .js #depth:not(.in) :is(td.bq,td.aq){--w:0%!important}
}
/* ===== subtle divider lines (restored, fainter) ===== */
:root{--soft:color-mix(in srgb,var(--line) 48%,transparent)}
main .blk[data-g],main .tc2[data-g]{border-top:1px solid var(--soft)!important;padding-top:28px!important;margin-top:48px!important}
main .blk#performance[data-g],main .blk#tech-summary[data-g],main .blk#events-list[data-g],main .blk#fno-data[data-g]{border-top:0!important;padding-top:0!important;margin-top:var(--s5)!important}
main .blk .p3,main .blk .rets,main .blk>.subh,main .blk .fgrow,main .blk .facts,main .blk .fstats,main .blk .anr .fgrid2{border-top:1px solid var(--soft)!important;padding-top:var(--in5)!important;margin-top:var(--in5)}
main .blk#fno-data>h2~h2{border-top:1px solid var(--soft)!important;padding-top:32px!important;margin-top:40px}
main .blk#events-list>h3.evy:last-of-type{border-top:1px solid var(--soft)!important;padding-top:var(--in6)!important}
@media (max-width:640px){
 main .blk[data-g],main .tc2[data-g]{padding-top:22px!important;margin-top:40px!important}
 main .blk#fno-data>h2~h2{padding-top:24px!important;margin-top:32px}
}
/* ===== technicals page alignment ===== */
main .tc.sum{grid-template-columns:minmax(0,1fr) minmax(260px,340px);gap:var(--in6);align-items:center}
.sum .cnt{grid-template-columns:repeat(3,minmax(0,1fr))}
.sum .cnt>div{min-height:88px;display:flex;flex-direction:column;justify-content:space-between}
.sum .gauge{height:40px}
.tc2{align-items:stretch;row-gap:var(--in3)}
.tc2>section{display:flex;flex-direction:column;min-width:0}
.tc2>section>.tc,.tc2>section>.tw{flex:1}
.tc2 h2{margin-bottom:0}
.tc2>section>h2+*{margin-top:var(--in4)}
main .tc2[data-g]{row-gap:0}
main .tc2[data-g]>section{margin-top:0}
#tech-about>.seo,#tech-edu .edu p,#ev-about>.seo,#fno-about>.seo{max-width:72ch}
@media (max-width:900px){main .tc.sum{grid-template-columns:1fr}}
@media (max-width:700px){.tc2>section+section{margin-top:var(--in6)}}
@media (max-width:640px){.sum .cnt>div{min-height:72px}.sum .gauge{height:34px}}
/* ===== live price dot: subtle blink ===== */
@keyframes blinkring{0%,100%{fill-opacity:.12}50%{fill-opacity:.5}}
@keyframes blinkdot{0%,100%{opacity:1}50%{opacity:.6}}
@media (prefers-reduced-motion:no-preference){
 #chart .ed2{animation:blinkring 1.8s ease-in-out infinite}
 #chart .ed:not(.ed2){animation:blinkdot 1.8s ease-in-out infinite}
 #chart.anim .ed2{animation:popin .45s .95s cubic-bezier(.3,1.6,.5,1) both,blinkring 1.8s 1.5s ease-in-out infinite}
 #chart.anim .ed:not(.ed2){animation:popin .45s .95s cubic-bezier(.3,1.6,.5,1) both,blinkdot 1.8s 1.5s ease-in-out infinite}
}
/* ===== quick read bars ===== */
.qr .cmp{display:grid;gap:8px;height:auto;margin-top:var(--in3);background:none;overflow:visible;position:static}
.qr .cmp i{position:relative;display:block;left:auto;top:auto;height:10px;border-radius:99px;background:linear-gradient(90deg,color-mix(in srgb,var(--accent) 45%,transparent),var(--accent))}
.qr .cmp i.o{height:6px;background:linear-gradient(90deg,color-mix(in srgb,var(--mut) 30%,transparent),var(--mut))}
.qr .cmp{background-repeat:no-repeat;background-image:linear-gradient(var(--surf),var(--surf));background-size:100% 10px;background-position:0 0}
.qr .cmp:has(.o){background-image:linear-gradient(var(--surf),var(--surf)),linear-gradient(var(--surf),var(--surf));background-size:100% 10px,100% 6px;background-position:0 0,0 18px}
.qr .qc>span{letter-spacing:.06em}
.qr .qc b{font-size:var(--fs-xl);letter-spacing:-.01em}
/* ===== financial performance ===== */
main .blk#financials .lgs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0;margin:0 0 var(--in5)}
main .blk#financials .lgi{padding:0 var(--in4);border-left:1px solid var(--soft);min-width:0}
main .blk#financials .lgi:first-child{padding-left:0;border-left:0}
main .blk#financials .lgv{display:flex;align-items:baseline;flex-wrap:wrap;gap:2px 8px}
main .blk#financials .lgv b{font-size:var(--fs-md);white-space:nowrap}
main .blk#financials .lgv em{font-size:var(--fs-xs);font-style:normal;white-space:nowrap}
main .blk#financials .fper{margin-bottom:var(--in4);font-size:var(--fs-xs);color:var(--mut)}
main .blk#financials .fplot{margin-top:var(--in5)}
main .blk#financials .fc{cursor:pointer;border-radius:6px;transition:background-color .15s}
main .blk#financials .fc:hover{background:color-mix(in srgb,var(--tx) 4%,transparent)}
main .blk#financials .fc:focus-visible{outline:2px solid var(--accent);outline-offset:1px}
main .blk#financials .fc i{width:min(28px,34%);border-radius:5px 5px 0 0}
main .blk#financials .frow{margin-bottom:var(--in4)}
@media (max-width:640px){
 main .blk#financials .lgs{grid-template-columns:1fr 1fr;row-gap:var(--in3)}
 main .blk#financials .lgi{padding:0 0 0 var(--in3)}
 main .blk#financials .lgi:nth-child(odd){padding-left:0;border-left:0}
 main .blk#financials .lgi.mg{grid-column:1/-1;border-left:0;padding-left:0;padding-top:var(--in3);border-top:1px solid var(--soft)}
 main .blk#financials .lgv b{font-size:var(--fs-md)}
}
main .blk#news-list[data-g]{border-top:0!important;padding-top:0!important;margin-top:var(--s5)!important}
/* ===== shareholding pattern ===== */
main .blk#shareholding .shc{padding:var(--in4) var(--in5)}
main .blk#shareholding .stack{display:flex;height:10px;border-radius:99px;overflow:hidden;gap:2px;margin:0 0 var(--in4)}
main .blk#shareholding .stack i{display:block;height:100%;min-width:3px}
main .blk#shareholding .shr{grid-template-columns:130px minmax(0,1fr) 68px 80px;gap:var(--in4);padding:13px 0;border:0;font-size:var(--fs-sm)}
main .blk#shareholding .shr>span:first-child{display:flex;align-items:center;gap:10px;color:var(--tx)}
main .blk#shareholding .shr .d{display:inline-block;width:9px;height:9px;border-radius:3px;flex:none;margin:0}
main .blk#shareholding .shb{height:8px;background:var(--surf)}
main .blk#shareholding .shr b{font-weight:600;text-align:right;color:var(--tx)}
main .blk#shareholding .shr em{justify-self:end;display:inline-flex;align-items:center;font-size:var(--fs-xs);font-weight:600;padding:2px 8px;border-radius:99px;font-style:normal;color:var(--mut)}
main .blk#shareholding .shr em.pos{background:color-mix(in srgb,var(--pos) 12%,transparent);color:var(--pos)}
main .blk#shareholding .shr em.neg{background:color-mix(in srgb,var(--neg) 12%,transparent);color:var(--neg)}
main .blk#shareholding .shr em:empty{display:none}
@media (hover:hover){main .blk#shareholding .shr:hover{background:color-mix(in srgb,var(--tx) 3%,transparent);border-radius:8px}}
#shq .pill{min-height:40px}
#shq .pill.on{background:color-mix(in srgb,var(--accent) 10%,transparent);border-color:var(--accent);color:var(--accent);font-weight:600}
@media (max-width:640px){
 main .blk#shareholding .shc{padding:var(--in3)}
 main .blk#shareholding .shr{grid-template-columns:minmax(0,1fr) 62px 72px;gap:8px 10px;padding:11px 0}
 main .blk#shareholding .shr .shb{grid-column:1/-1;order:3}
}
@media (prefers-reduced-motion:no-preference){.js .blk:not(.in) .stack i{transform:scaleX(0)}.js .blk.in .stack i{transform-origin:left;animation:growx .8s cubic-bezier(.22,1,.36,1) both}}
/* ===== one control style: segmented track (everything except the page tabs) ===== */
:root{--ctl-h:36px;--ctl-r:999px}
.tf,.ctype,.seg,#shq{display:inline-flex;align-items:center;gap:2px;padding:4px!important;margin:0;background:var(--elev)!important;border:0!important;border-radius:var(--ctl-r)!important;max-width:100%;overflow-x:auto;scrollbar-width:none;flex-wrap:nowrap}
.tf::-webkit-scrollbar,.ctype::-webkit-scrollbar,.seg::-webkit-scrollbar,#shq::-webkit-scrollbar{display:none}
.tf button,.ctype button,.seg button,#shq .pill{flex:none;display:inline-grid;place-items:center;min-width:44px;height:var(--ctl-h)!important;min-height:var(--ctl-h)!important;padding:0 14px!important;margin:0!important;border:0!important;border-radius:var(--ctl-r)!important;background:transparent!important;color:var(--tx2)!important;font-family:inherit;font-size:var(--fs-sm)!important;font-weight:500!important;line-height:1;white-space:nowrap;box-shadow:none;transition:background-color .15s,color .15s,box-shadow .15s}
.ctype button{padding:0 12px!important;min-width:44px}
.ctype button svg{width:20px;height:20px}
.tf button:hover,.ctype button:hover,.seg button:hover,#shq .pill:hover{background:color-mix(in srgb,var(--tx) 6%,transparent)!important;color:var(--tx)!important}
.tf button.on,.ctype button.on,.seg button.on,#shq .pill.on{background:var(--card)!important;color:var(--tx)!important;font-weight:600!important;box-shadow:0 1px 3px rgba(11,29,46,.16),0 0 0 1px var(--line)!important}
.ctype button.on{color:var(--accent)!important}
:root[data-theme="dark"] .tf button.on,:root[data-theme="dark"] .ctype button.on,:root[data-theme="dark"] .seg button.on,:root[data-theme="dark"] #shq .pill.on{background:var(--surf)!important;box-shadow:0 0 0 1px var(--line)!important}
.tf button:focus-visible,.ctype button:focus-visible,.seg button:focus-visible,#shq .pill:focus-visible{outline:2px solid var(--accent);outline-offset:1px}
.tf button[disabled],.seg button[disabled]{opacity:.45;cursor:not-allowed}
.tf button.ct::before{display:none}
/* timeline spans the chart, others hug their content */
.tf{flex:1 1 auto;justify-content:space-between;max-width:520px}
.tf button{flex:1 1 0;min-width:0;padding:0 8px!important}
#shq{margin-top:var(--in4)}
@media (max-width:640px){
 :root{--ctl-h:44px}
 .tf{max-width:none}
 .tf button{padding:0!important}
 #shq .pill,.seg button{padding:0 16px!important}
 .ctype button{width:44px;padding:0!important}
}
/* ===== type scale (px): 11 micro · 12 caption · 13 secondary · 14 body · 15 ui · 16 value · 18/20 headings · 24 key figure · 28 price ===== */
main .blk>h2{font-size:var(--fs-lg)!important;line-height:1.3}
#top h1{font-size:var(--fs-lg)!important}
#top .price .ltp{font-size:var(--fs-xxl)!important}
.sum .vd{font-size:var(--fs-xl)!important}
.rcard .rh{font-size:var(--fs-lg)!important}
.fc span,#chart .ax{font-size:var(--fs-xs)!important}
@media (max-width:640px){
 main .blk>h2{font-size:var(--fs-lg)!important}
 #top h1{font-size:var(--fs-lg)!important}
 .sum .vd{font-size:var(--fs-lg)!important}
}
/* ===== heading -> content rhythm: 16px web / 14px mobile ===== */
main .blk>h2+*,main .blk>.sec-d+*{margin-top:var(--in4)}
main .blk>.sec-d{margin-top:6px}
main .blk .fg2 .fr:nth-child(-n+2){padding-top:0}
main .blk .seo,main .blk .abt{margin-top:var(--in4)}
main .blk#shareholding>.chips,#shq{margin-top:var(--in4)}
@media (max-width:640px){
 main .blk>h2+*,main .blk>.sec-d+*{margin-top:var(--in3)}
 main .blk .fg2 .fr:nth-child(-n+1){padding-top:0}
 main .blk .seo,main .blk .abt{margin-top:var(--in3)}
 main .blk#shareholding>.chips,#shq{margin-top:var(--in3)}
}
/* ===== colour / contrast pass ===== */
:root[data-theme="light"]{--ctl-bd:#8493A8;--mut:#566478}
:root[data-theme="dark"]{--ctl-bd:#70707A;--mut:#A3AAB5}
.search input,.themebtn{border-color:var(--ctl-bd)!important}
#top .icons a::before,#top .icons button::before{border-color:var(--ctl-bd)}
.search input:focus{border-color:var(--accent)!important;box-shadow:0 0 0 3px color-mix(in srgb,var(--accent) 22%,transparent)}
.search input::placeholder{color:var(--mut)}
main .blk>h2+.tw,main .blk>h2+.faq{margin-top:var(--in4)}
main .blk .sec-d+.evy{margin-top:var(--in4)}
@media (max-width:640px){main .blk>h2+.tw,main .blk>h2+.faq{margin-top:var(--in3)}}
/* ===== mobile sizes for chips and tabs ===== */
.topcr a{min-height:44px;display:inline-flex;align-items:center}
@media (max-width:640px){
 :root{--ctl-h:40px}
 .tf,.ctype,.seg,#shq{padding:3px!important}
 .tf button,.seg button,#shq .pill{font-size:var(--fs-sm)!important}
 #shq .pill,.seg button{padding:0 14px!important;min-width:56px}
 .ctype button{width:40px;min-width:40px;padding:0!important}
 .tfrow{gap:8px}
 .tabs{gap:18px}
 .tabs a{font-size:var(--fs-sm);min-height:48px;padding-left:2px;padding-right:2px}
}
@media (max-width:400px){
 .tabs{gap:14px}
 .tabs a{font-size:var(--fs-sm)}
 .tf button{font-size:var(--fs-xs)!important}
}
@media (max-width:340px){
 .tfrow{flex-wrap:wrap;row-gap:8px}
 .tf{flex:1 1 100%;max-width:none}
 .tf button{min-width:0!important;padding:0!important}
 .ctype{margin-left:auto}
 .tabs{gap:12px}
}
/* ===== subtler lines + RSI bar colours ===== */
:root[data-theme="light"]{--line:#DEE4EB;--line2:#EAEEF3}
:root[data-theme="dark"]{--line:#303036;--line2:#222226}
:root{--soft:color-mix(in srgb,var(--line) 42%,transparent)}
.rgb{height:8px;border-radius:99px;background:linear-gradient(90deg,color-mix(in srgb,var(--gfx-up) 80%,transparent) 0 30%,var(--surf) 30% 70%,color-mix(in srgb,var(--gfx-dn) 80%,transparent) 70% 100%)}
.rgb i{top:-3px;width:14px;height:14px;border:3px solid var(--card);box-shadow:0 0 0 1px var(--ctl-bd)}
.rgl{margin-top:var(--in2)}
.rgl span:first-child{color:var(--pos)}.rgl span:last-child{color:var(--neg)}
/* ===== lines subtler + RSI gradient + indicators spacing ===== */
:root[data-theme="light"]{--line:#E3E8EE;--line2:#EEF1F5}
:root[data-theme="dark"]{--line:#2A2A30;--line2:#1E1E22}
:root{--soft:color-mix(in srgb,var(--line) 36%,transparent)}
.rgb{height:8px;background:linear-gradient(90deg,color-mix(in srgb,var(--gfx-up) 72%,transparent) 0,color-mix(in srgb,var(--gfx-up) 72%,transparent) 22%,var(--surf) 38%,var(--surf) 62%,color-mix(in srgb,var(--gfx-dn) 72%,transparent) 78%,color-mix(in srgb,var(--gfx-dn) 72%,transparent) 100%)}
.tc2>section>*:not(h2){flex:1}
main .tc2[data-g]>section+section{margin-top:0}
@media (max-width:700px){
 main .tc2[data-g]>section+section{margin-top:var(--sec)}
 main .tc2[data-g]{row-gap:0}
}
.tc2 h2{font-size:var(--fs-lg)!important;line-height:1.3;margin:0}
@media (max-width:640px){.tc2 h2{font-size:var(--fs-lg)!important}}
/* ===== lines, borders and card borders: fainter ===== */
:root[data-theme="light"]{--line:#E9EDF2;--line2:#F2F4F7}
:root[data-theme="dark"]{--line:#26262B;--line2:#1B1B1F}
:root{--hair:color-mix(in srgb,var(--line) 78%,transparent);--hair2:color-mix(in srgb,var(--line) 52%,transparent);--soft:color-mix(in srgb,var(--line) 30%,transparent)}
.tabbar{border-bottom-color:var(--hair)!important}
main table th,main table td{border-bottom-color:var(--hair2)!important}
main .blk .dpc,main .blk .anr,main .blk#mf .sc,main .blk#peers .sc,main .blk#news-list .news,main .blk#shareholding .shc,main .blk#financials .fcard,main .tc,main .fut,main .chainlink,main .evd,main .evc,main .allfin,main .tw,.faq details,.rcard{border-color:var(--hair)!important}
.rcard{border-color:color-mix(in srgb,var(--accent) 16%,var(--line))!important}
.news .ni{border-top-color:var(--hair2)!important}
main .blk .faq details{border-bottom-color:var(--hair)!important}
main .blk .faq details:first-child{border-top-color:var(--hair)!important}
.chiprow::before,.chiprow::after{background:var(--hair)}
.gl,.gl2{opacity:.6}
.topcr+*{border-color:var(--hair)}
footer{border-top-color:var(--hair)}
.top{border-bottom-color:var(--hair)!important}
.topcr a{height:44px;min-height:44px;box-sizing:border-box}.topcr{min-height:44px}
.crumbs a{display:inline-flex;align-items:center;height:44px;min-height:44px;box-sizing:border-box}
/* ===== header, theme button and icon borders match the page's subtle borders ===== */
:root[data-theme="light"],:root[data-theme="dark"]{--ctl-bd:var(--hair)}
.search input,.themebtn,#top .icons a::before,#top .icons button::before,.chainlink{border-color:var(--hair)!important}
#top .icons a:hover::before,#top .icons button:hover::before{border-color:color-mix(in srgb,var(--accent) 45%,var(--hair))!important}
/* ===== how to buy ===== */
main .blk#how .howcard{border:1px solid var(--hair);border-radius:var(--r-card,14px);background:var(--card);overflow:hidden}
main .blk#how .steps{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:0;margin:0;padding:var(--in5) var(--in5) var(--in4);list-style:none}
main .blk#how .steps li{position:relative;display:flex;flex-direction:column;gap:6px;padding:0 var(--in3) 0 0;background:none;border:0}
main .blk#how .steps li::after{content:"";position:absolute;top:14px;left:40px;right:8px;height:2px;border-radius:2px;background:linear-gradient(90deg,color-mix(in srgb,var(--accent) 55%,transparent),color-mix(in srgb,var(--accent) 12%,transparent))}
main .blk#how .steps li:last-child::after{display:none}
main .blk#how .sn{position:relative;z-index:1;width:30px;height:30px;font-size:var(--fs-sm);margin-bottom:var(--in2);box-shadow:0 0 0 4px var(--card)}
main .blk#how .steps b{font-size:var(--fs-sm);line-height:1.35}
main .blk#how .steps p{font-size:var(--fs-sm);color:var(--tx2);margin:0;line-height:1.5}
main .blk#how .howcta{display:flex;align-items:center;justify-content:space-between;gap:var(--in4);padding:var(--in4) var(--in5);background:color-mix(in srgb,var(--accent) 6%,var(--card));border-top:1px solid var(--hair)}
main .blk#how .hc-t{display:flex;flex-direction:column;gap:2px;min-width:0}
main .blk#how .hc-t b{font-size:var(--fs-md)}
main .blk#how .hc-t span{font-size:var(--fs-sm);color:var(--tx2)}
main .blk#how .howcta .btn{flex:none;margin:0!important}
@media (max-width:900px){
 main .blk#how .steps{grid-template-columns:1fr;gap:0;padding:var(--in4)}
 main .blk#how .steps li{flex-direction:row;align-items:flex-start;gap:0 var(--in3);padding:0 0 var(--in5) 0}
 main .blk#how .steps li:last-child{padding-bottom:0}
 main .blk#how .steps li>div,main .blk#how .steps li>b{min-width:0}
 main .blk#how .steps li::after{top:34px;bottom:2px;left:14px;right:auto;width:2px;height:auto;background:linear-gradient(180deg,color-mix(in srgb,var(--accent) 45%,transparent),color-mix(in srgb,var(--accent) 10%,transparent))}
 main .blk#how .sn{margin:0;flex:none}
 main .blk#how .howcta{flex-direction:column;align-items:stretch;gap:var(--in3);padding:var(--in4)}
 main .blk#how .howcta .btn{width:100%}
}
/* ===== Want to invest card: same language as How to buy ===== */
.rcard{padding:0!important;overflow:hidden;background:var(--card)!important;border:1px solid var(--hair)!important;border-radius:var(--r-card,14px)!important}
.rcard .rc-h{padding:var(--in5) var(--in5) var(--in4);gap:var(--in3);background:linear-gradient(180deg,color-mix(in srgb,var(--accent) 8%,var(--card)) 0,var(--card) 100%)}
.rcard svg.ill{width:48px;height:48px;padding:8px;border-radius:12px;background:color-mix(in srgb,var(--accent) 12%,var(--card));box-sizing:border-box}
.rcard .rh{font-size:var(--fs-md)!important;line-height:1.3}
.rcard p.rs{font-size:var(--fs-sm);color:var(--tx2)}
.rcard .trust{margin:0;padding:0 var(--in5) var(--in5);border:0;display:grid;gap:var(--in3);list-style:none}
.rcard .trust li{display:flex;align-items:center;gap:10px;font-size:var(--fs-sm);color:var(--tx);padding:0}
.rcard .trust li::before{content:"";flex:none;width:18px;height:18px;border-radius:50%;background:color-mix(in srgb,var(--accent) 14%,transparent) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%230B7A3B' stroke-width='3.2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='m6 12.5 4 4 8-9'/%3E%3C/svg%3E") center/11px no-repeat}
:root[data-theme="dark"] .rcard .trust li::before{background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%2317D061' stroke-width='3.2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='m6 12.5 4 4 8-9'/%3E%3C/svg%3E")}
.rcard .trust li svg{display:none}
.rcard .rc-f{display:grid;gap:var(--in2);padding:var(--in4) var(--in5);background:color-mix(in srgb,var(--accent) 6%,var(--card));border-top:1px solid var(--hair)}
.rcard .rc-f .btn{width:100%;margin:0}
.rcard .rc-f .rl{margin:0;padding:6px 0;text-align:center}
.rcard .rc-l{display:block;margin:0;padding:var(--in3) var(--in5);text-align:center;font-size:var(--fs-xs);color:var(--mut)}
/* ===== hover / pressed / focus states (all sections) ===== */
:root{--hv:color-mix(in srgb,var(--tx) 5%,transparent);--hv2:color-mix(in srgb,var(--tx) 9%,transparent)}
a,button,summary,.btn{-webkit-tap-highlight-color:transparent}
.btn,.navl a,.tabs a,.faq summary,.evc>summary,.allfin>summary,.chainlink,.evd,.themebtn,.search input,.seemore,.soc a,.totop{transition:color .15s,background-color .15s,border-color .15s,box-shadow .15s,opacity .15s,transform .1s}
@media (hover:hover){
 .navl a:hover{background:var(--hv);color:var(--tx);border-radius:8px}
 .tabs a:not([aria-current]):hover{color:var(--tx);box-shadow:inset 0 -2px 0 var(--hair)}
 .learn a:hover,.cmpl a:hover,.rl:hover,.evl:hover,.seo a:hover,.crumbs a:hover,.topcr a:hover{text-decoration:underline;text-underline-offset:3px}
 .btn-p:hover{background:var(--accent-h)}
 .themebtn:hover{background:var(--hv)}
 .search input:hover{background:var(--hv)}
 .faq summary:hover,.evc>summary:hover,.allfin>summary:hover{background:var(--hv)}
 .faq summary:hover,.allfin>summary:hover{border-radius:8px}
 .evd:hover,.chainlink:hover{background:var(--hv)}
 main .blk table tbody tr:hover td{background:var(--hv)}
 main .dpw table tbody tr:hover td{background:none}
 .seemore:hover{color:var(--accent);text-decoration-color:var(--accent)}
 .co:hover b{color:var(--accent)}
 .soc a:hover{border-color:var(--accent);color:var(--accent)}
 .totop:hover{background:var(--elev);border-color:var(--accent)}
 footer a:hover,.fgrid a:hover,.ftab a:hover{color:var(--accent)}
 .news .ni:hover{background:var(--hv)}
 .btn-p:active,.btn:active{transform:scale(.98)}
}
/* touch screens: no sticky hover, clear pressed feedback instead */
@media (hover:none){
 .tf button:not(.on):hover,.ctype button:not(.on):hover,.seg button:not(.on):hover,#shq .pill:not(.on):hover{background:transparent!important;color:var(--tx2)!important}
 main .blk table tbody tr:hover td{background:transparent}
 .sip:hover,.chainlink:hover,.fut:hover,.evd:hover{border-color:var(--hair)}
 #top .icons a:hover::before,#top .icons button:hover::before{border-color:var(--hair)!important;background:none}
 .fc:hover{background:transparent}
 .co:hover b,.learn a:hover,.cmpl a:hover{text-decoration:none}
 a:active,button:active,summary:active{opacity:.65}
 .tf button.on:active,.ctype button.on:active{opacity:1}
 .btn:active{transform:scale(.98);opacity:1}
}
a:focus-visible,button:focus-visible,summary:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.tabs a:focus-visible{outline-offset:-2px;border-radius:6px}
/* ===== chart hover system: tooltips, focus, dimming ===== */
[data-tip]{position:relative}
[data-tip]:focus{outline:none}
[data-tip]:focus-visible{outline:2px solid var(--accent);outline-offset:2px;border-radius:6px}
.vbars .vb,.dbars .db,.fcols .fc{transition:opacity .15s}
.vb i,.db i,.fc i,.shb i,.stack i,.ans i,.oibar i,.dpbar i,.cmp i,.sum .gauge i{transition:filter .15s}
@media (hover:hover){
 [data-tip]:hover::after,[data-tip]:focus-visible::after{content:attr(data-tip);position:absolute;bottom:calc(100% + 8px);left:50%;transform:translateX(-50%);z-index:40;max-width:min(320px,70vw);width:max-content;padding:6px 10px;border-radius:8px;background:var(--tx);color:var(--bg);font:500 var(--fs-xs)/1.35 'Inter',sans-serif;letter-spacing:0;text-transform:none;white-space:normal;text-align:center;box-shadow:0 6px 18px rgba(0,0,0,.18);pointer-events:none}
 [data-tip]:hover::before,[data-tip]:focus-visible::before{content:"";position:absolute;bottom:calc(100% + 3px);left:50%;transform:translateX(-50%);z-index:41;border:5px solid transparent;border-top-color:var(--tx);border-bottom:0;pointer-events:none}
 .vbars:hover .vb:not(:hover),.dbars:hover .db:not(:hover),.fcols:hover .fc:not(:hover){opacity:.5}
 .vb:hover i,.db:hover i,.fc:hover i{filter:brightness(1.1)}
 .stack i:hover,.ans i:hover,.oibar i:hover,.dpbar i:hover,.cmp i:hover{filter:brightness(1.14)}
 .sum .gauge i:hover{filter:brightness(1.2);box-shadow:0 0 0 2px color-mix(in srgb,var(--tx) 28%,transparent)}
 .shr:hover .shb i{filter:brightness(1.12)}
 .pbar:hover i,.rgb:hover i{transform:translateX(-50%) scale(1.18)}
 .dptbl tbody tr:hover td{box-shadow:inset 0 0 0 999px var(--hv)}
 #chart{cursor:crosshair}
}
@media (hover:none){
 [data-tip]:focus::after{content:attr(data-tip);position:absolute;bottom:calc(100% + 8px);left:50%;transform:translateX(-50%);z-index:40;max-width:70vw;width:max-content;padding:6px 10px;border-radius:8px;background:var(--tx);color:var(--bg);font:500 var(--fs-xs)/1.35 'Inter',sans-serif;white-space:normal;text-align:center;pointer-events:none}
}
/* keep tooltips inside the card at both ends of a bar row */
.vbars .vb:first-child::after,.dbars .db:first-child::after,.fcols .fc:first-child::after{left:0!important;transform:none!important}
.vbars .vb:last-child::after,.dbars .db:last-child::after,.fcols .fc:last-child::after{left:auto!important;right:0!important;transform:none!important}
.vbars .vb:first-child::before,.dbars .db:first-child::before,.fcols .fc:first-child::before{left:18px!important}
.vbars .vb:last-child::before,.dbars .db:last-child::before,.fcols .fc:last-child::before{left:auto!important;right:18px!important;transform:none!important}
/* invest card + chart cards respond to hover too */
@media (hover:hover){
 .rcard{transition:box-shadow .2s,border-color .2s}
 .rcard:hover{box-shadow:0 8px 24px rgba(11,29,46,.10);border-color:color-mix(in srgb,var(--accent) 30%,var(--hair))!important}
 :root[data-theme="dark"] .rcard:hover{box-shadow:0 8px 24px rgba(0,0,0,.5)}
 .rcard .rc-f .btn:hover{box-shadow:0 4px 12px color-mix(in srgb,var(--accent) 35%,transparent)}
}
@media (hover:hover){main .blk .evd:hover,main .blk .chainlink:hover{background:var(--hv)!important}main .blk .evc:hover{border-color:color-mix(in srgb,var(--accent) 30%,var(--hair))!important}}
/* ===== technical meters + speedometer + pivot ===== */
.gauge-svg{display:block;width:100%;height:auto;overflow:visible}
.gauge-svg .gz{fill:none;stroke-width:11}
.gauge-svg .gz1{stroke:var(--gfx-dn)}.gauge-svg .gz2{stroke:color-mix(in srgb,var(--gfx-dn) 48%,var(--surf))}.gauge-svg .gz3{stroke:var(--bar-sel)}.gauge-svg .gz4{stroke:color-mix(in srgb,var(--gfx-up) 48%,var(--surf))}.gauge-svg .gz5{stroke:var(--gfx-up)}
.gauge-svg text{font-size:9px;font-weight:600;fill:var(--mut);letter-spacing:.01em}
.gauge-svg .gneedle{transform-origin:120px 106px;transform:rotate(var(--a,0deg))}
.gauge-svg .gneedle line{stroke:var(--tx);stroke-width:2.4;stroke-linecap:round}
.gauge-svg .gh{fill:var(--tx);stroke:var(--card);stroke-width:2}
@keyframes needle{from{transform:rotate(-90deg)}}
@media (prefers-reduced-motion:no-preference){.js .blk.in .gauge-svg .gneedle{animation:needle 1.1s cubic-bezier(.22,1,.36,1) both}.js .blk:not(.in) .gauge-svg .gneedle{transform:rotate(-90deg)}}
main .tc.sum{display:grid;grid-template-columns:minmax(0,1fr) minmax(220px,300px) minmax(220px,300px);gap:var(--in6);align-items:center}
.sum .sgauge{max-width:300px;width:100%;justify-self:center}
.sum .sumn{margin-top:var(--in2);font-size:var(--fs-sm);color:var(--tx2);line-height:1.5}
.sum .cnt{grid-template-columns:repeat(3,minmax(0,1fr))}
@media (max-width:1000px){main .tc.sum{grid-template-columns:minmax(0,1fr) minmax(200px,260px)}.sum .cnt{grid-column:1/-1}}
@media (max-width:640px){main .tc.sum{grid-template-columns:1fr}.sum .sgauge{max-width:280px}}
#meters>.seg{margin-top:var(--in4)}
.mgrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:var(--in4);margin-top:var(--in4)}
.mcard{border:1px solid var(--hair);border-radius:var(--r-card,14px);background:var(--card);padding:var(--in4) var(--in5) var(--in3);min-width:0}
.mcard h3{text-align:center;font-size:var(--fs-md);font-weight:600;margin:0 0 var(--in2)}
.msig{display:flex;flex-wrap:wrap;justify-content:center;gap:2px var(--in4);font-size:var(--fs-sm);color:var(--tx2);margin:var(--in2) 0 var(--in4);text-align:center}
.msig b{color:var(--tx)}.msig .of{flex-basis:100%;color:var(--mut)}
.ml{list-style:none;margin:0;padding:0;border-top:1px solid var(--hair2)}
.ml li{display:grid;grid-template-columns:minmax(0,1fr) auto 64px;gap:var(--in3);align-items:center;padding:11px 0;border-bottom:1px solid var(--hair2);font-size:var(--fs-sm)}
.ml li:last-child{border-bottom:0}
.ml li span{color:var(--tx);min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.ml li b{font-weight:600;text-align:right}
.ml li em{font-style:normal;font-size:var(--fs-sm);font-weight:600;text-align:right}
.sg.buy{color:var(--pos)}.sg.sell{color:var(--neg)}.sg.neu{color:var(--mut)}
@media (max-width:760px){.mgrid{grid-template-columns:1fr}}
#pivots>.seg{margin-top:var(--in4)}
.pvc{margin-top:var(--in4);padding:0!important;overflow:hidden}
.ptbl{width:100%;border-collapse:collapse}
.ptbl th{text-align:left;padding:13px var(--in5);font-size:var(--fs-sm);color:var(--mut);font-weight:600;border-bottom:1px solid var(--hair2)}
.ptbl th:last-child,.ptbl td:last-child{text-align:right}
.ptbl td{padding:12px var(--in5);font-size:var(--fs-sm);border-bottom:1px solid var(--hair2)}
.ptbl tbody tr:nth-child(odd) td{background:color-mix(in srgb,var(--tx) 2.5%,transparent)}
.ptbl tr.pv td{font-weight:600;background:color-mix(in srgb,var(--accent) 8%,transparent)}
.ptbl tbody tr:last-child td{border-bottom:0}
.gauge-svg text{stroke:none!important;paint-order:normal}
main .tc.sum{grid-template-columns:minmax(0,1fr) minmax(220px,300px)!important;row-gap:var(--in4)}
.sum .cnt{grid-column:1/-1}
@media (max-width:640px){main .tc.sum{grid-template-columns:1fr!important}}
/* ===== v9: dark background, Inter, chart palette, white selected chips, donut ===== */
:root{--v1:#4C6EF5;--v2:#F2994A;--v3:#8B5CF6;--v4:#14B8C4}
:root[data-theme="dark"]{--v1:#7C93FF;--v2:#FFB066;--v3:#B497FF;--v4:#4FD6E0}
:root,:root[data-theme="dark"]{--bg:#131316;--card:#131316;--elev:#131316;--surf:#1D1D22;--line:#26262B;--line2:#1D1D21;--glass:rgba(19,19,22,.985);--foot:#131316;--bar:#34343B;--bar-sel:#A1A1AB}
:root[data-theme="dark"]{--hair:color-mix(in srgb,var(--line) 85%,transparent);--hair2:color-mix(in srgb,var(--line) 60%,transparent)}
@font-face{font-family:'Inter Fallback';src:local('Arial');size-adjust:107%;ascent-override:90%;descent-override:22%;line-gap-override:0%}
body{font-family:'Inter','Inter Fallback',system-ui,sans-serif}
html{font-size:106.25%}
.num,td,th,.price .ltp{font-variant-numeric:tabular-nums;font-feature-settings:"tnum" 1}
/* selected chips: white in dark theme */
:root[data-theme="dark"] .tf button.on,:root[data-theme="dark"] .ctype button.on,:root[data-theme="dark"] .seg button.on,:root[data-theme="dark"] #shq .pill.on{background:#fff!important;color:#131316!important;box-shadow:none!important}
:root[data-theme="dark"] .tf button.on:hover,:root[data-theme="dark"] .seg button.on:hover{background:#fff!important;color:#131316!important}
/* bar chart palette (not green/red) */
.fc i{background:color-mix(in srgb,var(--v1) 34%,transparent)!important}
.fc i.pf{background:color-mix(in srgb,var(--v2) 38%,transparent)!important}
.fc.sel i{background:var(--v1)!important}.fc.sel i.pf{background:var(--v2)!important}
.sw.r{background:var(--v1)!important}.sw.p{background:var(--v2)!important}
.vb i.t{background:var(--v1)!important}.vb i.d{background:var(--v2)!important}
.vhd .lg{background:var(--v1)!important}.vhd .lg.d{background:var(--v2)!important}
.db i{background:var(--v3)!important;opacity:.9}
.qr .cmp i:not(.o){background:linear-gradient(90deg,color-mix(in srgb,var(--v1) 45%,transparent),var(--v1))!important}
.fc.sel{background:color-mix(in srgb,var(--v1) 7%,transparent)}
/* shareholding donut */
#shl{display:grid;grid-template-columns:200px minmax(0,1fr);gap:var(--in6);align-items:center}
.shd{position:relative;width:100%;max-width:200px;justify-self:center}
.shd svg{display:block;width:100%;height:auto}
.shd .dsl{transition:stroke-width .15s}
.shd .dsl:hover{stroke-width:6.2}
.shdc{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;pointer-events:none}
.shdc b{font-size:var(--fs-xl);font-weight:600;letter-spacing:-.02em}
.shdc span{font-size:var(--fs-xs);color:var(--mut)}
.shrows{min-width:0}
@media (prefers-reduced-motion:no-preference){.shd .dsl{transition:stroke-dasharray 1s cubic-bezier(.22,1,.36,1),stroke-width .2s,opacity .2s}}@media (prefers-reduced-motion:reduce){.shd .dsl{stroke-dasharray:var(--fin,0 100)}}
@media (max-width:760px){#shl{grid-template-columns:1fr;gap:var(--in4)}.shd{max-width:190px}}
/* ===== section nav bar ===== */
main h2{scroll-margin-top:calc(var(--hdr) + 72px)}
.secbar{position:fixed;left:0;right:0;top:calc(var(--hdr) + env(safe-area-inset-top,0px));z-index:44;background:var(--glass);border-bottom:1px solid var(--hair);transform:translateY(-12px);opacity:0;visibility:hidden;transition:transform .25s ease,opacity .2s ease,visibility 0s linear .25s}
.sec-on .secbar{transform:none;opacity:1;visibility:visible;transition-delay:0s}
.sec-on .tabbar{position:static!important;box-shadow:none!important}
.secin{display:flex;align-items:center;justify-content:space-between;gap:var(--in5);height:56px}
.secid{display:flex;align-items:center;gap:10px;min-width:0;flex:none}
.secid img{width:28px;height:28px;border-radius:8px;object-fit:cover;border:1px solid var(--hair);background:#fff}
.secid b{font-size:var(--fs-md);font-weight:600;white-space:nowrap}
.secpx{font-size:var(--fs-sm);font-weight:600}.secpx.pos{color:var(--pos)}.secpx.neg{color:var(--neg)}
.secch{display:flex;align-items:center;gap:4px;min-width:0}
.seclist{position:relative;display:flex;gap:4px;overflow-x:auto;scrollbar-width:none;min-width:0;scroll-snap-type:x proximity}
.seclist::-webkit-scrollbar{display:none}
.seclist a{flex:none;display:inline-flex;align-items:center;height:36px;padding:0 14px;border-radius:999px;font-size:var(--fs-sm);font-weight:600;color:var(--tx2);white-space:nowrap;transition:background-color .15s,color .15s}
.seclist a:hover{background:var(--hv);color:var(--tx)}
.seclist a.on{background:var(--elev);color:var(--tx)}
:root[data-theme="dark"] .seclist a.on{background:#fff;color:#131316}
.sarr{flex:none;width:32px;height:32px;border-radius:50%;border:0;background:none;color:var(--mut);font-size:var(--fs-lg);line-height:1;display:grid;place-items:center}
.sarr:hover{background:var(--hv);color:var(--tx)}
@media (max-width:900px){.secid{display:none}.secin{justify-content:center}.secch{width:100%}.seclist{flex:1}}
@media (max-width:640px){.secin{height:50px}.seclist a{height:34px;padding:0 12px}.sarr{display:none}}
/* ===== v10: green kept where it was, better speedometer, smooth motion ===== */
.fc i.pf{background:color-mix(in srgb,var(--gfx-up) 40%,transparent)!important}
.fc.sel i.pf{background:var(--gfx-up)!important}
.sw.p{background:var(--gfx-up)!important}
.vb i.d{background:var(--gfx-up)!important}
.vhd .lg.d{background:var(--gfx-up)!important}
.db i{background:var(--gfx-up)!important;opacity:.9}
.qr .cmp i:not(.o){background:linear-gradient(90deg,color-mix(in srgb,var(--accent) 45%,transparent),var(--accent))!important}
/* speedometer */
.gauge-svg{max-width:340px;margin:0 auto}
.gauge-svg .gz{stroke-width:16;opacity:.42;transition:opacity .4s}
.gauge-svg .gz.act{opacity:1;filter:drop-shadow(0 0 5px color-mix(in srgb,currentColor 40%,transparent))}
.gauge-svg .gz1{stroke:var(--gfx-dn)}.gauge-svg .gz2{stroke:#F08A4B}.gauge-svg .gz3{stroke:var(--bar-sel)}.gauge-svg .gz4{stroke:#7BCB8A}.gauge-svg .gz5{stroke:var(--gfx-up)}
.gauge-svg .gz1.act{color:var(--gfx-dn)}.gauge-svg .gz2.act{color:#F08A4B}.gauge-svg .gz3.act{color:var(--bar-sel)}.gauge-svg .gz4.act{color:#7BCB8A}.gauge-svg .gz5.act{color:var(--gfx-up)}
.gauge-svg .gt{stroke:var(--bar-sel);stroke-width:1.2;opacity:.45;stroke-linecap:round}.gauge-svg .gt.big{stroke-width:1.8;opacity:.7}
.gauge-svg text{font-size:11.7px;font-weight:600;fill:var(--mut)}
.gauge-svg .gneedle{transform-origin:130px 120px;transform:rotate(var(--a,0deg))}
.gauge-svg .gnp{fill:var(--tx)}
.gauge-svg .gho{fill:var(--card);stroke:var(--tx);stroke-width:3}.gauge-svg .ghi{fill:var(--tx)}
.gauge-svg text.gv{font-size:17px;font-weight:600;letter-spacing:-.01em}
.gauge-svg .gv.z1,.gauge-svg .gv.z2{fill:var(--neg)}.gauge-svg .gv.z3{fill:var(--tx2)}.gauge-svg .gv.z4,.gauge-svg .gv.z5{fill:var(--pos)}
@keyframes needle{0%{transform:rotate(-90deg)}70%{transform:rotate(calc(var(--a) + 5deg))}100%{transform:rotate(var(--a))}}
@media (prefers-reduced-motion:no-preference){
 .js .blk.in .gauge-svg .gneedle{animation:needle 1.4s cubic-bezier(.22,1,.36,1) both}
 .js .blk:not(.in) .gauge-svg .gneedle{transform:rotate(-90deg)}
 .js .blk:not(.in) .gauge-svg .gz{opacity:.15}
 /* donut hover link */
 .shd .dsl.on{stroke-width:8.6}
 #shl.hl .shd .dsl:not(.on){opacity:.35}
 #shl.hl .shr:not(.on){opacity:.5}
 .shr{transition:opacity .2s,background-color .2s}
 /* soft page entrance + theme fade */
 main,.top{animation:pgfade .5s ease both}
 @keyframes pgfade{from{opacity:0}}
 .theme-fx *,.theme-fx *::before,.theme-fx *::after{transition:background-color .3s ease,color .3s ease,border-color .3s ease,fill .3s ease,stroke .3s ease,box-shadow .3s ease!important}
}
.shd .dsl{cursor:pointer}
.shdc b,.shdc span{transition:opacity .15s}
/* ===== one height for every horizontal bar ===== */
:root{--bh:8px}
.pbar{height:var(--bh)!important;border-radius:99px!important}
.pbar i{top:calc(var(--bh) + 4px)!important}
.dpbar,.ans,.oibar,.shb{height:var(--bh)!important;border-radius:99px!important}
.qr .cmp i,.qr .cmp i.o{height:var(--bh)!important}
.qr .cmp{background-size:100% var(--bh)!important}
.qr .cmp:has(.o){background-size:100% var(--bh),100% var(--bh)!important;background-position:0 0,0 calc(var(--bh) + 8px)!important}
.mr2 .trk{height:var(--bh)!important;border-radius:99px}
.mr2 .trk i{height:calc(var(--bh) + 8px)!important;width:5px;border-radius:3px}
.fplot,.vbars{--ignore:1}
.dpbar i,.oibar i,.ans i,.shb i{border-radius:0}
.dpbar,.oibar,.ans{overflow:hidden}
/* ===== v11: clean thin speedometer (reference style) ===== */
.gauge-svg{max-width:300px;margin:0 auto;overflow:visible}
.gauge-svg .gz{fill:none;stroke-width:3;stroke-linecap:round;opacity:.32;filter:none;transition:opacity .4s,stroke-width .3s}
.gauge-svg .gz.act{opacity:1;stroke-width:4.5;filter:none}
.gauge-svg .gz1,.gauge-svg .gz2{stroke:var(--gfx-dn)}.gauge-svg .gz3{stroke:var(--tx)}.gauge-svg .gz4,.gauge-svg .gz5{stroke:var(--gfx-up)}
.gauge-svg .gz2,.gauge-svg .gz4{opacity:.5}.gauge-svg .gz2.act,.gauge-svg .gz4.act{opacity:1}
.gauge-svg .gz1,.gauge-svg .gz3,.gauge-svg .gz5{opacity:.85}
.gauge-svg text{font-size:8.5px;font-weight:600;fill:var(--tx2);letter-spacing:0}
.gauge-svg .gneedle{transform-origin:120px 98px;transform:rotate(var(--a,0deg))}
.gauge-svg .gneedle line{stroke:var(--tx2);stroke-width:1.5;stroke-linecap:round}
.gauge-svg .ghi{fill:var(--tx2);stroke:none}
@media (prefers-reduced-motion:no-preference){.js .blk:not(.in) .gauge-svg .gz{opacity:.12!important}}
/* ===== minimal chart sizes ===== */
:root{--bh:6px}
#chart{height:clamp(200px,31vh,290px)!important}
@media (max-width:640px){#chart{height:clamp(180px,27vh,240px)!important}}
#chart .ax{font-size:var(--fs-xs)!important}#chart .bll{font-size:var(--fs-xs)!important}
.tf button,.seg button,#shq .pill{font-size:var(--fs-xs)!important}
.fplot{height:150px!important}
@media (max-width:640px){.fplot{height:150px!important}}
main .blk#financials .fc i{width:min(18px,28%)!important;border-radius:4px 4px 0 0!important}
.fc span{font-size:var(--fs-xs)!important}
.gl span{font-size:var(--fs-xs)!important}
.vbars{height:108px!important}
.vb i{width:min(20px,32%)!important;border-radius:4px 4px 0 0!important}
.vb .vl,.vb span{font-size:var(--fs-xs)!important}
.dbars{height:130px!important}
.db i{width:min(26px,44%)!important;border-radius:4px 4px 0 0!important}
.db span,.db em{font-size:var(--fs-xs)!important}
.gauge-svg{max-width:230px!important}
.sum .sgauge{max-width:230px!important}
.mgrid .gauge-svg{max-width:210px!important}
#shl{grid-template-columns:150px minmax(0,1fr)!important}
.shd{max-width:150px!important}
.shdc b{font-size:var(--fs-lg)!important}.shdc span{font-size:var(--fs-xs)!important}
@media (max-width:760px){#shl{grid-template-columns:1fr!important}.shd{max-width:140px!important}}
.pbar i::after{font-size:var(--fs-xs)!important}
.dptbl{font-size:var(--fs-sm)}
.mcard{padding:var(--in3) var(--in4) var(--in2)}
.mcard h3{font-size:var(--fs-md)}
/* ===== section bar: page switcher + section chips (reference layout) ===== */
.secin{gap:var(--in4);height:60px}
.secid{gap:12px}
.secid img{width:32px;height:32px;border-radius:50%}
.secid b{font-size:var(--fs-md);font-weight:600}
.secpgw{position:relative;flex:none}
.secpg{display:inline-flex;align-items:center;gap:8px;height:36px;padding:0 14px;border:0;border-radius:999px;background:var(--elev);color:var(--tx);font:600 var(--fs-sm)/1 'Inter',system-ui,sans-serif;cursor:pointer;transition:background-color .15s}
.secpg:hover{background:var(--surf)}
.secpg svg{transition:transform .2s;color:var(--mut)}
.secpg[aria-expanded="true"] svg{transform:rotate(180deg)}
.secmenu{position:absolute;left:0;top:calc(100% + 8px);min-width:190px;padding:6px;background:var(--card);border:1px solid var(--hair);border-radius:12px;box-shadow:0 12px 30px rgba(11,29,46,.14);z-index:60}
:root[data-theme="dark"] .secmenu{background:var(--elev);box-shadow:0 12px 30px rgba(0,0,0,.55)}
.secmenu a{display:flex;align-items:center;min-height:44px;padding:0 12px;border-radius:8px;font-size:var(--fs-sm);font-weight:600;color:var(--tx2)}
.secmenu a:hover{background:var(--hv);color:var(--tx)}
.secmenu a.on{color:var(--accent);background:color-mix(in srgb,var(--accent) 9%,transparent)}
.secch{margin-left:auto;flex:1;justify-content:flex-end;min-width:0}
.seclist a{height:36px;padding:0 14px;font-size:var(--fs-sm);font-weight:600}
@media (max-width:900px){.secid{display:none}.secin{justify-content:flex-start}.secch{margin-left:0}}
@media (max-width:640px){.secin{height:54px;gap:var(--in2)}.secpg{height:34px;padding:0 12px}.seclist a{height:34px;padding:0 12px}.secmenu{min-width:170px}}
/* ===== v12: refined speedometer ===== */
.gauge-svg{max-width:250px!important;margin:0 auto;overflow:visible}
.gauge-svg .gbase,.gauge-svg .gact{fill:none;stroke-linecap:round}
.gauge-svg .gbase{stroke-width:7;opacity:.34}
.gauge-svg .gact{stroke-width:11;opacity:1;filter:drop-shadow(0 1px 4px color-mix(in srgb,var(--tx) 18%,transparent))}
.gauge-svg text{font-size:8.5px;font-weight:600;fill:var(--mut)}
.gauge-svg .gneedle{transform-origin:120px 100px!important;transform:rotate(var(--a,0deg))}
.gauge-svg .gnp{fill:var(--tx)}
.gauge-svg .gho{fill:var(--card);stroke:var(--tx);stroke-width:2.6}
.gauge-svg .ghi{fill:var(--tx)}
.gauge-svg text.gv{font-size:12px;font-weight:600;letter-spacing:.01em}
.gauge-svg .gv.z1,.gauge-svg .gv.z2{fill:var(--neg)}.gauge-svg .gv.z3{fill:var(--tx2)}.gauge-svg .gv.z4,.gauge-svg .gv.z5{fill:var(--pos)}
.gauge-svg .gz,.gauge-svg .gt,.gauge-svg .gneedle line{display:none}
@keyframes needle{0%{transform:rotate(-90deg)}65%{transform:rotate(calc(var(--a) + 6deg))}100%{transform:rotate(var(--a))}}
@media (prefers-reduced-motion:no-preference){
 .js .blk.in .gauge-svg .gneedle{animation:needle 1.5s cubic-bezier(.22,1,.36,1) both}
 .js .blk:not(.in) .gauge-svg .gneedle{transform:rotate(-90deg)}
 .js .blk:not(.in) .gauge-svg .gact{opacity:0}
 .gauge-svg .gact{transition:opacity .6s .5s}
}
.gauge-svg{max-width:280px!important}
.sum .sgauge{max-width:280px!important}
.mgrid .gauge-svg{max-width:270px!important}
.gauge-svg text{font-size:11.7px!important}
.gauge-svg text.gv{font-size:13px!important}
.sum .sgauge .gauge-svg{max-width:100%!important}
/* ===== section bar: fewer visible chips, faded edges, arrows ===== */
@media (min-width:901px){.secch{flex:0 1 auto;margin-left:auto}.seclist{max-width:430px}}
.seclist.fr{-webkit-mask-image:linear-gradient(90deg,#000 calc(100% - 34px),transparent);mask-image:linear-gradient(90deg,#000 calc(100% - 34px),transparent)}
.seclist.fl{-webkit-mask-image:linear-gradient(270deg,#000 calc(100% - 34px),transparent);mask-image:linear-gradient(270deg,#000 calc(100% - 34px),transparent)}
.seclist.fl.fr{-webkit-mask-image:linear-gradient(90deg,transparent,#000 34px,#000 calc(100% - 34px),transparent);mask-image:linear-gradient(90deg,transparent,#000 34px,#000 calc(100% - 34px),transparent)}
.sarr{width:28px;height:28px;font-size:var(--fs-lg)}
/* ===== v2 clean-up: tables and sections ===== */
:root[data-theme="dark"]{--elev:#131316;--surf:#1D1D22}
.ptbl tbody tr:nth-child(odd) td{background:transparent!important}
.ptbl tr.pv td{background:color-mix(in srgb,var(--accent) 7%,transparent)!important}
main table th{background:transparent!important;font-weight:600;letter-spacing:.04em}
main table th,main table td{border-bottom:1px solid var(--hair2)!important}
main table tbody tr:last-child td{border-bottom:0!important}
main .blk table td{height:46px;padding-top:10px;padding-bottom:10px}
main table thead th{padding-top:14px;padding-bottom:12px}
/* quieter shading inside data tables */
main .dpw table.dptbl td.bq{background:linear-gradient(to left,color-mix(in srgb,var(--pos) 13%,transparent) var(--w),transparent var(--w))!important}
main .dpw table.dptbl td.aq{background:linear-gradient(to left,color-mix(in srgb,var(--neg) 12%,transparent) var(--w),transparent var(--w))!important}
.chain .oic i,.chain td i{opacity:.55}
.chain td.itm,.chain td.itmc,.chain td.itmp{background:color-mix(in srgb,var(--accent) 4%,transparent)!important}
/* flatter sections: single hairline between groups, no stacked borders */
main .blk .dpc,main .blk .anr,main .blk .tc,main .blk#mf .sc,main .blk#peers .sc,.mcard,.pvc{box-shadow:none}
main .tc.sum,.mcard,.pvc,.rcard{background:var(--card)}
.ml li{border-bottom-color:var(--hair2)}
.ml{border-top-color:var(--hair2)}
.ptbl th,.ptbl td{border-bottom-color:var(--hair2)}
main .blk .learn{opacity:.95}
/* ===== all card + page backgrounds = --card (#131316 dark) ===== */
:root[data-theme="dark"] body,:root[data-theme="dark"] .banner,:root[data-theme="dark"] .banner *:not(.btn):not(a):not(i):not(svg):not(path),:root[data-theme="dark"] .sum .cnt>div,:root[data-theme="dark"] .chain .sk,:root[data-theme="dark"] .secmenu,:root[data-theme="dark"] .sm,:root[data-theme="dark"] .tip,:root[data-theme="dark"] .inf::after{background-color:var(--card)!important;background-image:none!important}
:root[data-theme="dark"] .banner{border-color:var(--line)!important}
:root[data-theme="dark"] .sum .cnt>div{border:1px solid var(--hair2)}
.rcard{background:var(--card)!important;background-image:none!important}
.rcard *:not(.btn):not(.ci):not(svg):not(path):not(rect):not(circle){background:transparent!important;background-image:none!important}
.rcard::before,.rcard::after{background:none!important}
:root[data-theme="dark"] .rcard .ill,.rcard .ci{background-color:transparent!important}
.howcta{background:var(--card)!important}
:root[data-theme="dark"] .chain td.itm,:root[data-theme="dark"] .chain td.itmc,:root[data-theme="dark"] .chain td.itmp,:root[data-theme="dark"] .ptbl tr.pv td,:root[data-theme="dark"] main .blk table tbody tr:hover td{background:var(--card)!important}
:root[data-theme="dark"] .ptbl tr.pv td{font-weight:600;color:var(--accent)}
/* ===== dark: every surface = #131316, tracks keep a hairline ===== */
:root[data-theme="dark"]{--bg:#131316;--card:#131316;--elev:#131316}
:root[data-theme="dark"] .tf,:root[data-theme="dark"] .ctype,:root[data-theme="dark"] .seg,:root[data-theme="dark"] #shq,:root[data-theme="dark"] .chips,:root[data-theme="dark"] .secpg,:root[data-theme="dark"] .logo,:root[data-theme="dark"] .ci,:root[data-theme="dark"] .faq summary::after{background:#131316!important;box-shadow:inset 0 0 0 1px var(--line)}
:root[data-theme="dark"] .logo{box-shadow:none}
/* ===== dark theme: neutral palette derived from #131316 ===== */
:root[data-theme="dark"]{--tx:#F4F4F6;--tx2:#C6C6CD;--mut:#9494A0;--surf:#1D1D22;--line:#26262B;--line2:#1D1D21;--bar:#34343B;--bar-sel:#A1A1AB;--v1:#7C93FF;--v2:#FFB066;--v3:#B497FF;--v4:#4FD6E0;--gfx-dn:#F2545B;--neg:#F2545B;--down:#F2545B;--hair:color-mix(in srgb,var(--line) 80%,transparent);--hair2:color-mix(in srgb,var(--line) 55%,transparent);--soft:color-mix(in srgb,var(--line) 40%,transparent)}
:root[data-theme="dark"] .chg.num,:root[data-theme="dark"] em.pos{background:color-mix(in srgb,currentColor 9%,transparent)!important}
:root[data-theme="dark"] .banner,:root[data-theme="dark"] .rcard,:root[data-theme="dark"] main .blk .sc,:root[data-theme="dark"] main .tc,:root[data-theme="dark"] .mcard,:root[data-theme="dark"] .pvc{border-color:var(--line)!important;box-shadow:none!important}
:root[data-theme="dark"] .secmenu,:root[data-theme="dark"] .sm,:root[data-theme="dark"] .tip{box-shadow:0 10px 28px rgba(0,0,0,.45);border-color:var(--line)}
:root[data-theme="dark"] .tf button:not(.on),:root[data-theme="dark"] .ctype button:not(.on),:root[data-theme="dark"] .seg button:not(.on){color:var(--mut)}
:root[data-theme="dark"] .tf button:not(.on):hover,:root[data-theme="dark"] .ctype button:not(.on):hover,:root[data-theme="dark"] .seg button:not(.on):hover{color:var(--tx);background:var(--surf)}
:root[data-theme="dark"] main table td{color:var(--tx)}
:root[data-theme="dark"] main table th{color:var(--mut)}
:root[data-theme="dark"] .ml li:hover,:root[data-theme="dark"] .sm a:hover,:root[data-theme="dark"] .secmenu a:hover{background:var(--surf)}
/* ===== technicals: simple 3-state signal bars ===== */
.sbar{display:flex;gap:3px;height:8px;width:100%}.sbar i{display:block;min-width:4px;border-radius:99px;transform-origin:left;transition:flex .5s cubic-bezier(.22,1,.36,1)}
.sbar i.r{background:var(--gfx-dn)}.sbar i.n{background:var(--bar-sel);opacity:.7}.sbar i.g{background:var(--gfx-up)}
.slg{display:flex;flex-wrap:wrap;gap:4px 18px;margin:12px 0 0;font-size:var(--fs-sm);color:var(--mut)}.slg span{display:inline-flex;align-items:center;gap:6px}.slg b{color:var(--tx);font-weight:600}
.slg i{width:8px;height:8px;border-radius:50%;display:inline-block}.slg i.r{background:var(--gfx-dn)}.slg i.n{background:var(--bar-sel)}.slg i.g{background:var(--gfx-up)}
.mcard .mh{display:flex;align-items:center;justify-content:space-between;gap:12px;margin:0 0 16px}
.mcard h3{text-align:left!important;margin:0!important;font-size:var(--fs-md)}
.mz{font-size:var(--fs-sm);font-weight:600;color:var(--tx2)}.mz.pos{color:var(--pos)}.mz.neg{color:var(--neg)}
.mcard .slg{margin:12px 0 var(--in4)}
.sum .sgauge{max-width:none!important;width:100%;align-self:center;justify-self:stretch}
.sum .sgauge .sbar{height:10px}
@media (prefers-reduced-motion:no-preference){.js .blk:not(.in) .sbar i{transform:scaleX(0)}.js .blk.in .sbar i{animation:growx .6s cubic-bezier(.22,1,.36,1) both}}
@keyframes growx{from{transform:scaleX(0)}to{transform:scaleX(1)}}
/* ===== v3 polish ===== */
main .blk .learn{display:flex;flex-wrap:wrap;align-items:center;gap:0 18px}
main .blk .learn span,main .blk .learn a{display:inline-flex;align-items:center;min-height:32px}
main .blk .learn span{flex-basis:100%;min-height:24px}
@media (min-width:641px){main .blk .learn span{flex-basis:auto;margin-right:-6px}}
/* ===== chart: Coinbase-style load and hover ===== */
.dm{fill:var(--bg);opacity:.62;pointer-events:none}
#chart .pl{transition:opacity .15s}#chart.hv .pl{opacity:0}
:root[data-theme] .tip{box-shadow:none!important}
#chart .vl{stroke-width:1}
.tip{top:0!important;bottom:auto!important;background:transparent!important;color:var(--tx2)!important;border:0!important;padding:0 2px!important;font-weight:600;font-size:var(--fs-xs);transform:translateX(-50%)}
@media (prefers-reduced-motion:no-preference){
 #chart.anim .ln{animation-duration:1.3s;animation-timing-function:cubic-bezier(.45,0,.2,1)}
 #chart.anim .ar{opacity:1;clip-path:inset(0 100% 0 0);animation:arwipe 1.3s cubic-bezier(.45,0,.2,1) forwards}
 #chart.anim .bl,#chart.anim .bll{animation:fadein .35s ease both}
 #chart.anim .ed,#chart.anim .ed2{animation-delay:1.25s,1.75s!important}
}
@keyframes arwipe{to{clip-path:inset(0 0 0 0)}}
/* ===== v4 redesign layer: tiles, range bars, softer charts ===== */
:root{--rad:14px}
/* range bars: neutral track, filled to the current price, ring marker */
main .pbar{background:linear-gradient(90deg,var(--gfx-dn),var(--amber) 50%,var(--gfx-up))!important;height:6px!important;margin:10px 0 40px!important}
main .pbar i{border:0!important;width:14px!important;height:14px!important;border-radius:50%;background:var(--tx);box-shadow:0 0 0 3px var(--card),0 0 0 4px var(--line);top:50%!important;transform:translate(-50%,-50%)}
main .pbar i::after{top:22px!important}
main .pbar:hover i{transform:translate(-50%,-50%) scale(1.15)}
/* fundamentals: bordered two-column tile table */
main .blk .fg2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0;border:1px solid var(--line);border-radius:var(--rad);overflow:hidden;background:var(--card)}
main .blk .fg2 .fr{display:flex!important;align-items:center;justify-content:space-between;gap:12px;padding:15px 20px!important;border:0!important;border-bottom:1px solid var(--hair2)!important}
main .blk .fg2 .fr:nth-child(odd){border-right:1px solid var(--hair2)!important}
main .blk .fg2 .fr:nth-last-child(-n+2){border-bottom:0!important}
main .blk .fg2 .fr b{font-size:var(--fs-md);font-weight:600}
@media (max-width:640px){main .blk .fg2{grid-template-columns:1fr}main .blk .fg2 .fr{border-right:0!important;padding:13px 16px!important}main .blk .fg2 .fr:nth-last-child(2){border-bottom:1px solid var(--hair2)!important}}
/* quick read: one card, three columns */
main .blk .qr{border:1px solid var(--line);border-radius:var(--rad);padding:20px 22px;gap:0 28px}
@media (max-width:640px){main .blk .qr{padding:16px}}
/* returns and trading details as tile rows */
main .blk .rets{border:1px solid var(--line)!important;border-radius:var(--rad);padding:0!important;gap:0!important;overflow:hidden;margin-top:var(--in5)!important}
main .blk .rets::before{grid-column:1/-1;padding:14px 18px 10px;margin:0!important}
main .blk .rets .ret{padding:12px 18px 16px;border:0!important;border-radius:0!important;background:none!important;box-shadow:none!important;border-top:1px solid var(--hair2)!important}
main .blk .rets .ret+.ret{border-left:1px solid var(--hair2)!important}
@media (max-width:640px){main .blk .rets{grid-template-columns:repeat(4,minmax(0,1fr))!important}main .blk .rets .ret{padding:10px 12px 12px}main .blk .rets .ret:nth-child(5){border-left:0!important}}
main .blk .p3{border:1px solid var(--line);border-radius:var(--rad);padding:16px 20px!important;gap:16px 24px!important;margin-top:var(--in5)!important}
/* chart bars: rounded tops, calmer colour */
.vb i,.db i,.fc i,.stack i{border-radius:5px 5px 2px 2px}
.shd .dsl{stroke-width:4.4}.shd .dsl:hover{stroke-width:5.4}
/* headings: slightly tighter, clearer hierarchy */
main .blk>h2{letter-spacing:-.012em;font-weight:600}
main .blk .sec-d{margin-top:4px}
/* tables: calmer header, softer hover */
main table th{font-size:var(--fs-xs);text-transform:uppercase;letter-spacing:.07em}
/* ===== summary: simple 3-zone speedometer ===== */
.sp3{display:block;width:100%;max-width:280px;height:auto;margin:0 auto;overflow:visible}
.sp3 .sp-s{fill:none;stroke-width:12;stroke-linecap:round;opacity:.38;transition:opacity .4s}
.sp3 .sp-s.r{stroke:var(--gfx-dn)}.sp3 .sp-s.n{stroke:var(--bar-sel)}.sp3 .sp-s.g{stroke:var(--gfx-up)}
.sp3 .sp-s.on{opacity:1}
.sp3 .sp-l{font-size:12px;font-weight:600;fill:var(--mut);stroke:none!important}
.sp3 .sp-n{transform-origin:120px 112px;transform:rotate(var(--a,0deg))}
.sp3 .sp-n line{stroke:var(--tx);stroke-width:3;stroke-linecap:round}
.sp3 .sp-h{fill:var(--card);stroke:var(--tx);stroke-width:3}
@media (prefers-reduced-motion:no-preference){.js .blk.in .sp3 .sp-n{animation:sp3n 1.2s cubic-bezier(.22,1,.36,1) both}.js .blk:not(.in) .sp3 .sp-n{transform:rotate(-80deg)}}
@keyframes sp3n{from{transform:rotate(-80deg)}to{transform:rotate(var(--a,0deg))}}
.sum .sgauge{max-width:280px!important;justify-self:center;align-self:center}
/* ===== v5: grey group labels, no section hairlines, merged trading card ===== */
main .blk[data-g]::before,main .tc2[data-g]::before{color:var(--mut)!important;opacity:.85;font-size:var(--fs-xs);letter-spacing:.1em;font-weight:600}
main .blk,main .blk[data-g],main .tc2[data-g]{border-top:0!important}
main .blk>.subh,main .blk .fgrow,main .blk .facts,main .blk .fstats{border-top:0!important}
main .blk .trc{border:1px solid var(--line);border-radius:var(--rad);overflow:hidden;margin-top:var(--in5)}
main .blk .trc .p3{border:0!important;border-radius:0!important;margin:0!important;padding:18px 20px!important}
main .blk .trc .rets{border:0!important;border-top:1px solid var(--hair2)!important;border-radius:0!important;margin:0!important}
main .blk .trc .rets::before{padding-top:14px}
/* ===== v5: compact technicals cards ===== */
#p-technicals .tc.sum{display:grid!important;grid-template-columns:minmax(0,1fr) 210px 150px!important;gap:8px 24px!important;align-items:center;padding:16px 20px!important}
#p-technicals .sum .sg .vd{margin:4px 0 2px!important}
#p-technicals .sum .sumn{margin:4px 0 0!important}
#p-technicals .sum .sgauge{max-width:210px!important;width:100%;grid-column:2!important;grid-row:1}
#p-technicals .sum .sgauge .sp3{max-width:210px}
#p-technicals .sum .sg{grid-column:1!important;grid-row:1}
.sp3 .sp-l{font-size:12px!important}
#p-technicals .sum .cnt{grid-column:3!important;grid-row:1;display:grid!important;grid-template-columns:1fr!important;gap:6px!important;margin:0!important;padding:0!important}
#p-technicals .sum .cnt>div{display:flex!important;flex-direction:row!important;align-items:center;justify-content:space-between;min-height:0!important;padding:7px 12px!important;border-radius:10px}
#p-technicals .sum .cnt b{font-size:var(--fs-md)!important;margin:0!important}
@media (max-width:760px){
 #p-technicals .tc.sum{grid-template-columns:minmax(0,1fr) 170px!important;padding:14px 16px!important}
 #p-technicals .sum .sgauge,#p-technicals .sum .sgauge .sp3{max-width:170px}
 #p-technicals .sum .cnt{grid-column:1/-1!important;grid-row:2!important;grid-template-columns:repeat(3,minmax(0,1fr))!important}
 #p-technicals .sum .cnt>div{flex-direction:column!important;align-items:flex-start;gap:2px;padding:8px 10px!important}
}
@media (max-width:420px){#p-technicals .tc.sum{grid-template-columns:1fr!important}#p-technicals .sum .sgauge{justify-self:center;max-width:200px;grid-column:1!important;grid-row:2!important}#p-technicals .sum .sgauge .sp3{max-width:200px}#p-technicals .sum .sg{grid-row:1!important}#p-technicals .sum .cnt{grid-row:3!important}}
#p-technicals .mcard{padding:14px 16px 4px!important}
#p-technicals .mcard .mh{margin-bottom:10px!important}
#p-technicals .mcard .slg{margin:8px 0 6px!important}
#p-technicals .ml li{min-height:0!important;padding:7px 0!important}
#p-technicals .ptbl td{height:36px!important;padding-top:6px!important;padding-bottom:6px!important}
#p-technicals .ptbl th{padding-top:9px!important;padding-bottom:9px!important}
#p-technicals .blk#meters .seg,#p-technicals .blk#pivots .seg{margin-bottom:12px}
/* ===== pivot points: all types in one table ===== */
.ptw{overflow-x:auto;-webkit-overflow-scrolling:touch}
.ptall{width:100%;min-width:560px;border-collapse:collapse}
.ptall th,.ptall td{white-space:nowrap;text-align:right;padding:9px 14px!important}
.ptall thead th{font-size:var(--fs-xs);text-transform:uppercase;letter-spacing:.06em;color:var(--mut);font-weight:600}
.ptall th:first-child,.ptall td:first-child{text-align:left;position:sticky;left:0;background-color:var(--card)!important;z-index:1;box-shadow:1px 0 0 var(--hair2)}
main .ptall thead th:first-child{background-color:var(--card)!important}
.ptall tbody th{font-weight:500;color:var(--tx);font-size:var(--fs-sm)!important;text-transform:none!important;letter-spacing:0!important}
.ptall tr.pv th,.ptall tr.pv td{font-weight:600;color:var(--accent)}
.ptall tr.pv th,.ptall tr.pv td{background:var(--card)!important}
.ptall td{color:var(--tx)}
@media (max-width:640px){.ptall{min-width:520px}.ptall th,.ptall td{padding:9px 12px!important}}
/* ===== v5 audit: option chain fits phone width ===== */
@media (max-width:640px){
 .chain .oic{min-width:78px!important}
 .chain td,.chain th{padding:10px 3px!important;font-size:var(--fs-xs)!important;letter-spacing:.02em}
 .chain th{font-size:var(--fs-xs)!important;letter-spacing:.04em}
 .chain .oic b{font-size:var(--fs-xs)}
 .chain td.sk{font-size:var(--fs-sm)}
}
/* ===== v5 type scale: 11.7 / 12.8 / 14.9 / 17 / 19 / 21 / 25 / 30, weights 400 / 500 / 600 ===== */
b,strong,th{font-weight:600}
.ax,.ax.bll,.vb .vl,.db span,.db em,.fc span,.gl span{font-size:var(--fs-xs)}
main .blk>h2{font-size:var(--fs-lg);line-height:1.25}
main .blk .subh,main .blk h3{font-size:var(--fs-md);font-weight:600}
@media (max-width:640px){main .blk>h2{font-size:var(--fs-lg)}}
/* ===== v5 consistency: quick read spacing, invest card ===== */
@media (max-width:640px){main .blk .qr{display:grid;grid-template-columns:1fr;gap:22px}}
main .blk .qr .qc>p{margin-top:10px}
.rcard p.rs,.rcard .rs{font-size:var(--fs-xs)!important;white-space:nowrap}@media (max-width:400px){.rcard p.rs{white-space:normal}}
/* ===== v5 spacing and cleanliness: more air, fewer boxes, one stat style ===== */
main .blk{margin-top:68px!important}
main .blk[data-g],main .tc2[data-g]{margin-top:104px!important;padding-top:0!important}
main .blk#performance[data-g],main .blk#tech-summary[data-g],main .blk#events-list[data-g],main .blk#fno-data[data-g],main .blk#news-list[data-g],main .blk#depth{margin-top:32px!important}
main .blk[data-g]::before,main .tc2[data-g]::before{margin-bottom:18px!important}
main .blk>h2{margin-bottom:6px}
main .blk>h2+*,main .blk>.sec-d+*{margin-top:20px}
main .blk>.sec-d{margin-bottom:0}
@media (max-width:640px){
 main .blk{margin-top:52px!important}
 main .blk[data-g],main .tc2[data-g]{margin-top:80px!important}
 main .blk#performance[data-g],main .blk#tech-summary[data-g],main .blk#events-list[data-g],main .blk#fno-data[data-g],main .blk#news-list[data-g],main .blk#depth{margin-top:28px!important}
}
/* stat groups lose their boxes */
main .blk .qr{border:0!important;padding:0!important;border-radius:0}
main .blk .trc{border:0!important;border-radius:0;overflow:visible;margin-top:44px!important}
main .blk .trc .p3{padding:0!important}
main .blk .trc .rets{border:0!important;margin-top:36px!important}
main .blk .rets .ret{border:0!important;padding:0!important;border-radius:0!important}
main .blk .rets{gap:20px 12px!important}
main .blk .trc .p3::before,main .blk .trc .rets::before{padding:0!important;margin:0 0 14px!important;font-size:var(--fs-sm);font-weight:600;color:var(--tx)}
main .blk .trc .p3::before{grid-column:1/-1}
main .blk .fg2{border:0!important;border-radius:0;overflow:visible;column-gap:56px}
main .blk .fg2 .fr{padding:15px 0!important;border-right:0!important;border-bottom:1px solid var(--hair2)!important}
main .blk .fg2 .fr:nth-last-child(-n+2){border-bottom:1px solid var(--hair2)!important}
main .blk .fg2 .fr:last-child{border-bottom:0!important}
@media (min-width:641px){main .blk .fg2 .fr:nth-last-child(2){border-bottom:0!important}}
@media (max-width:640px){main .blk .fg2{grid-template-columns:1fr}main .blk .fg2 .fr:nth-last-child(2){border-bottom:1px solid var(--hair2)!important}}
#p-technicals .sum .cnt>div{border:0!important;background:transparent!important;border-radius:0!important;padding:8px 0!important;border-bottom:1px solid var(--hair2)!important}
#p-technicals .sum .cnt>div:last-child{border-bottom:0!important}
@media (max-width:760px){#p-technicals .sum .cnt>div{border-bottom:0!important;padding:4px 0!important}}
.chainlink{display:none!important}
/* one style for label + value pairs */
main .blk .p3>div>span,main .blk .fgrid2>div>span,main .blk .facts>div>span,main .blk .fstats>div>span,main .blk .rets .ret>span,main .blk .oi3 span{display:block;font-size:var(--fs-xs);font-weight:400;color:var(--mut);letter-spacing:0;text-transform:none;margin:0 0 4px}
main .blk .p3 b,main .blk .fgrid2 b,main .blk .facts b,main .blk .fstats b,main .blk .rets .ret b,main .blk .oi3 b{font-size:var(--fs-md);font-weight:600;margin:0}
main .dpw table.dptbl tfoot td,main .dpw table.dptbl tfoot th{border-bottom:0!important}
main .blk .fg2 .fr:nth-child(odd){border-right:0!important}
main .blk .rets .ret+.ret,main .blk .trc .rets .ret+.ret{border-left:0!important}
main .blk .trc .p3::before,main .blk .trc .rets::before{margin:0!important}
main .blk .trc .p3,main .blk .trc .rets{row-gap:16px!important}
/* cards for quick read + returns */
main .blk .qr{border:0!important;padding:0!important;gap:14px!important}
main .blk .qr .qc{background:var(--card);border:1px solid var(--line)!important;border-radius:var(--rad);padding:18px 20px!important;border-left:1px solid var(--line)!important}
main .blk .qr .qc+.qc{border-left:1px solid var(--line)!important}
main .blk .rets{gap:12px!important}
main .blk .rets .ret{background:var(--card);border:1px solid var(--line)!important;border-radius:var(--rad)!important;padding:14px 16px!important}
main .blk .trc .rets{margin-top:28px!important}
@media (max-width:640px){main .blk .qr{gap:12px!important}main .blk .qr .qc{padding:16px!important}main .blk .rets{gap:10px!important}main .blk .rets .ret{padding:12px 14px!important}}
/* ===== design system: type scale (6 sizes) ===== */
:root{--fs-xs:12px;--fs-sm:14px;--fs-md:16px;--fs-lg:18px;--fs-xl:24px;--fs-xxl:28px}
@media (min-width:641px){:root{--fs-lg:20px;--fs-xxl:32px}}
body{font-size:var(--fs-sm)}
/* events: one right edge for amount and link */
.evd .evl,.evd .evr{margin-left:auto;flex:none;text-align:right}
.evd .evl{padding:10px 0 10px 12px;display:block}
.evd .evm{min-width:0;flex:1}
/* ===== groww-referenced treatment: cards, tables, stat values ===== */
:root{--rad:16px}
/* plain stat values: 14/500, labels 12 grey (groww) */
main .blk .p3 b,main .blk .fgrid2 b,main .blk .facts b,main .blk .fstats b,main .blk .pr b{font-size:var(--fs-sm)!important;font-weight:500!important}
main .blk .fg2 .fr b,main .blk .fg2 .fr b.num{font-size:var(--fs-sm)!important;font-weight:500!important}
/* fundamentals rows: compact like groww */
main .blk .fg2 .fr{padding:12px 0!important}
/* trading details: one row on desktop */
@media (min-width:901px){main .blk .p3{grid-template-columns:repeat(5,minmax(0,1fr))!important}}
/* table headers: sentence case grey */
main table th,main .qr .qc>span{text-transform:none!important;letter-spacing:0!important;font-weight:500}
main table th{color:var(--mut)}
/* peers: price 14/500, change 12 */
main .blk#peers td.num b{font-size:var(--fs-sm)!important;font-weight:600!important}
main .blk#peers td small{font-size:var(--fs-xs)!important}
main .blk#peers .co small{font-size:var(--fs-xs)!important}
/* cards: 16 radius, 20 padding */
main .blk .qr .qc,main .blk .rets .ret{border-radius:var(--rad)!important}
main .blk .qr .qc{padding:20px!important}
/* range bars: neutral track + triangle marker (groww) */
main .pbar{background:var(--bar)!important;height:4px!important;border-radius:99px!important;margin:10px 0 40px!important}
main .pbar i{width:0!important;height:0!important;border-radius:0!important;background:none!important;box-shadow:none!important;border-left:6px solid transparent!important;border-right:6px solid transparent!important;border-bottom:9px solid var(--tx)!important;border-top:0!important;top:9px!important;transform:translateX(-50%)}
main .pbar i::after{top:13px!important}
main .pbar:hover i{transform:translateX(-50%) scale(1.15)}
/* ===== mobile design system: type ladder and chip spec (Figma) ===== */
:root{--fs-xs:12px;--fs-sm:14px;--fs-md:16px;--fs-lg:18px;--fs-xl:24px;--fs-xxl:32px}
@media (min-width:641px){:root{--fs-lg:22px;--fs-xxl:36px}}
body{letter-spacing:-.25px}
.tf,.ctype,.seg,#shq,.chips{display:inline-flex!important;align-items:center;gap:0!important;padding:2px!important;border:0!important;border-radius:999px!important;background:#F6F6F6!important;box-shadow:none!important;max-width:100%;overflow-x:auto;scrollbar-width:none}
:root[data-theme="dark"] .tf,:root[data-theme="dark"] .ctype,:root[data-theme="dark"] .seg,:root[data-theme="dark"] #shq,:root[data-theme="dark"] .chips{background:#27272A!important}
.tf::-webkit-scrollbar,.seg::-webkit-scrollbar,.chips::-webkit-scrollbar,.ctype::-webkit-scrollbar{display:none}
.tf button,.ctype button,.seg button,#shq .pill{flex:none!important;display:inline-grid!important;place-items:center;height:28px!important;min-height:28px!important;min-width:0!important;padding:6px 12px!important;margin:0!important;border:0!important;border-radius:999px!important;background:transparent!important;color:#52525B!important;font:500 var(--fs-xs)/16px 'Inter',sans-serif!important;letter-spacing:-.25px;white-space:nowrap;box-shadow:none!important}
:root[data-theme="dark"] .tf button,:root[data-theme="dark"] .ctype button,:root[data-theme="dark"] .seg button,:root[data-theme="dark"] #shq .pill{color:#A1A1AA!important}
.tf button:not(.on):hover,.ctype button:not(.on):hover,.seg button:not(.on):hover,#shq .pill:not(.on):hover{color:var(--tx)!important;background:transparent!important}
.tf button.on,.ctype button.on,.seg button.on,#shq .pill.on{background:#fff!important;color:#27272A!important;font-weight:600!important;box-shadow:0 0 2px rgba(0,0,0,.1)!important}
:root[data-theme="dark"] .tf button.on,:root[data-theme="dark"] .ctype button.on,:root[data-theme="dark"] .seg button.on,:root[data-theme="dark"] #shq .pill.on{background:#fff!important;color:#131316!important;box-shadow:none!important}
.ctype button{width:32px;padding:0!important}.ctype button svg{width:16px;height:16px}
.tf{flex:none!important;width:auto!important}
@media (max-width:640px){.tf button.m-hide{display:none!important}}
/* chip tap area (44px) without changing the visual size */
.tf button,.ctype button,.seg button,#shq .pill{position:relative}
.tf button::after,.ctype button::after,.seg button::after,#shq .pill::after{content:'';position:absolute;left:-2px;right:-2px;top:-8px;bottom:-8px}
/* section bar uses the same chip spec */
.secpg{height:32px!important;padding:0 12px!important;font:600 var(--fs-xs)/16px 'Inter',sans-serif!important;letter-spacing:-.25px}
.seclist a{height:28px!important;padding:6px 12px!important;font:500 var(--fs-xs)/16px 'Inter',sans-serif!important;letter-spacing:-.25px;border-radius:999px!important}
.seclist a.on{background:#fff!important;color:#27272A!important;font-weight:600!important;box-shadow:0 0 2px rgba(0,0,0,.1)!important}
:root[data-theme="light"] .seclist a.on{background:#F6F6F6!important}
.tf{flex:0 1 auto!important;min-width:0}.tfrow{min-width:0;gap:8px}
@media (max-width:400px){.tf button{padding:6px 8px!important}}
/* ===== v5 polish: one hover system, size tokens, smooth motion ===== */
:root{--ctl-h:44px;--cta-h:48px;--rad-card:14px;--rad-ctl:8px;--ease:cubic-bezier(.22,1,.36,1);--t-fast:.15s;--t-med:.2s}
/* sizes (DS): controls 44, primary CTAs 48, cards 14, small controls 8 */
.search{height:var(--ctl-h)!important}
.howcta .btn,.rc-f .btn,.mob .btn{height:var(--cta-h)!important}
header .btn-p,.themebtn,.icons a,.icons button{height:var(--ctl-h)}
main .blk .ret,main .blk .qc{border-radius:var(--rad-card)!important}
.search,.themebtn,a.btn,.btn{border-radius:var(--rad-ctl)}
.inf{width:16px;height:16px}
/* motion: one duration + easing for state changes */
a,button,summary,input,.btn,.icons a,.icons button,.themebtn,.chainlink,.evd,main .blk table tbody td,.faq summary,.seemore,.soc a,.totop{transition:background-color var(--t-fast) ease,color var(--t-fast) ease,border-color var(--t-fast) ease,opacity var(--t-fast) ease,transform var(--t-med) var(--ease)}
.btn:active,.tf button:active,.seg button:active,#shq .pill:active,.ctype button:active,.themebtn:active,.icons a:active,.icons button:active{transform:scale(.97)}
/* hover: subtle tint on interactive surfaces only, no colour shifts or lifts */
.btn-p:hover{background:var(--accent-h)!important;filter:none!important;box-shadow:none!important;transform:none}
.btn-o:hover,.term:hover,.themebtn:hover,.icons a:hover,.icons button:hover,.totop:hover,.soc a:hover,.chainlink:hover,main .blk .chainlink:hover,.sip:hover,.kc:hover{background:var(--hv)!important;border-color:var(--line)!important;color:var(--tx)!important;transform:none!important;box-shadow:none!important}
#top .icons a:hover::before,#top .icons button:hover::before{background:none!important;border-color:var(--line)!important}
.navl a:hover{background:var(--hv)!important;color:var(--tx)!important}
.crumbs a:hover,.topcr a:hover,.fgrid a:hover,.ftab a:hover,footer a:hover,.tabs a:hover,.seclist a:not(.on):hover{color:var(--tx)!important}
.learn a:hover,.cmpl a:hover,.rl:hover,.evl:hover,.seo a:hover,.seemore:hover{color:var(--accent)!important;text-decoration:underline!important;text-underline-offset:3px;text-decoration-color:currentColor!important}
.co:hover b{color:var(--tx)!important;text-decoration:underline;text-underline-offset:3px}
/* non-interactive cards do not react */
.rcard:hover,.fut:hover,.evd:hover,main .blk .evd:hover,.evc:hover,main .blk .evc:hover,.news .ni:hover{background:transparent!important;border-color:var(--hair)!important;box-shadow:none!important;transform:none!important}
.rcard .rc-f .btn:hover{box-shadow:none!important}
/* charts: dim siblings a little, no brightness jumps */
.vbars:hover .vb:not(:hover),.dbars:hover .db:not(:hover),.fcols:hover .fc:not(:hover){opacity:.6}
.fc:hover i,.vb:hover i,.db:hover i,.stack i:hover,.ans i:hover,.oibar i:hover,.dpbar i:hover,.cmp i:hover,.shr:hover .shb i{filter:none!important}
.vb,.db,.fc{transition:opacity var(--t-med) ease}
/* paint less below the fold */
#about-price,#how,#faq,#peers,#mf,#about{content-visibility:auto;contain-intrinsic-size:auto 560px}
.chartbox,.fplot{contain:layout paint}
.seclist{-webkit-mask-image:linear-gradient(90deg,transparent,#000 14px,#000 calc(100% - 14px),transparent);mask-image:linear-gradient(90deg,transparent,#000 14px,#000 calc(100% - 14px),transparent);padding:0 6px}
/* range bars: gradient track (red, amber, green) with triangle marker */
main .pbar{background:linear-gradient(90deg,var(--gfx-dn),var(--amber) 50%,var(--gfx-up))!important}
/* ===== size audit: one height/radius per control class ===== */
.seemore,main .blk:is(#mf,#peers) .seemore{min-height:var(--cta-h)!important;padding-top:0!important;padding-bottom:0!important;border-radius:var(--rad-ctl)}
.search input,input[type=text],input[type=search]{border-radius:var(--rad-ctl)}
.faq summary{min-height:52px}
.sarr{min-width:44px;min-height:44px;display:inline-grid;place-items:center}
/* ===== card borders: ONE token, 1px solid --line, every card (no alpha mixes, no tints) ===== */
:root{--bd:var(--line)}
main .blk .dpc,main .blk .anr,main .blk#shareholding .shc,main .blk#financials .fcard,main .blk#news-list .news,main .tc,main .blk#mf .sc,main .blk#peers .sc,main .blk .fut,main .blk .chainlink,main .blk .evd,main .blk .evc,main .blk .evc[open],main .blk .dch,main .blk .tw,main .blk .ret,main .blk .ret:has(.pos),main .blk .ret:has(.neg),main .blk#how .howcard,.mcard,.rcard,.faq details,.qc{border-color:var(--line)!important}
main .blk .dpc,main .blk .anr,main .blk#shareholding .shc,main .blk#financials .fcard,main .blk#news-list .news,main .tc,main .blk#mf .sc,main .blk#peers .sc,main .blk .fut,main .blk .evd,main .blk .evc,main .blk .dch,main .blk#how .howcard,.mcard,.rcard{border-style:solid;border-width:1px}
@media (hover:hover){main .blk .fut:hover,main .blk .evd:hover,main .blk .chainlink:hover{border-color:var(--line)!important}}
/* ===== All financials panel (Figma 3133:47854 / 5396:75562) ===== */
.af{padding:var(--s4) 0 0}
.aft{display:flex;gap:0;overflow-x:auto;scrollbar-width:none;border-bottom:1px solid var(--line);margin:0 calc(-1*var(--in4));padding:0 var(--in4) 10px}.aft::-webkit-scrollbar{display:none}
.aft button{flex:none;height:36px;padding:8px 13px;border-radius:999px;font-weight:500;font-size:var(--fs-sm);line-height:20px;font-family:inherit;color:var(--tx2);background:none;border:0;position:relative;white-space:nowrap}
.aft button.on{background:color-mix(in srgb,var(--accent) 8%,transparent);color:var(--accent);font-weight:600}
.aft button::after{content:"";position:absolute;left:0;right:0;top:-4px;bottom:-4px}
.afc{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:16px 0 12px;flex-wrap:wrap}
.afp{display:inline-flex;align-items:center;background:var(--surf);border-radius:var(--rad-ctl);padding:0 4px;height:32px}
.afp span{min-width:64px;text-align:center;font-weight:600;font-size:var(--fs-xs);line-height:16px;font-family:inherit;color:var(--tx2)}
.afp button{display:grid;place-items:center;width:28px;height:28px;border-radius:6px;background:none;border:0;color:var(--tx2);position:relative}.afp button:disabled{opacity:.35;cursor:default}
.afp button::after{content:"";position:absolute;inset:-8px -4px}
.afh,.afr{display:grid;grid-template-columns:minmax(0,1fr) 32px minmax(76px,auto);column-gap:16px;align-items:center}
.afh{padding:10px 0;border-top:1px solid var(--line);border-bottom:1px solid var(--line);font-size:var(--fs-xs);line-height:16px;color:var(--tx2);font-weight:500}.afh span:last-child{text-align:right}
.afr{width:100%;min-height:45px;padding:0;background:none;border:0;border-bottom:1px solid var(--line);text-align:left;font-weight:500;font-size:var(--fs-sm);line-height:20px;font-family:inherit;color:var(--tx2)}
.afb>.afr:last-child{border-bottom:0}
.afl{display:inline-flex;align-items:center;gap:6px;min-width:0}.afp1{flex:none;color:var(--tx2)}
.afv{text-align:right;color:var(--tx);font-weight:500}
.aft5{display:flex;align-items:flex-end;gap:2px;height:20px;width:32px;justify-content:flex-end}.aft5 i{flex:1;background:color-mix(in srgb,var(--tx) 16%,transparent);min-height:4px;border-radius:1px 1px 0 0}.aft5 i.l{background:var(--accent)}
.afr.x{cursor:pointer;border-radius:0}
.afs{margin:0 calc(-1*var(--in4));padding:18px var(--in4) 6px;border-top:1px solid var(--line);font-weight:500;font-size:var(--fs-md);line-height:24px;font-family:inherit;color:var(--tx)}
.afch{border:1px solid var(--line);border-radius:var(--rad-card);padding:16px 16px 12px;margin:4px 0 12px;animation:acin .25s var(--ease)}
.afch-h{display:flex;justify-content:space-between;gap:8px;font-size:var(--fs-xs);line-height:16px}.afch-h b{font-weight:600;color:var(--tx)}.afch-h span{color:var(--mut)}
.afch-b{display:flex;align-items:flex-end;justify-content:space-around;gap:8px;height:122px;padding-top:12px;border-bottom:1px solid var(--line)}
.afch-b>div{display:flex;flex-direction:column;align-items:center;justify-content:flex-end;gap:6px;flex:1;min-width:0}
.afch-b em{font-weight:600;font-size:var(--fs-xs);line-height:16px;font-family:inherit;font-style:normal;color:var(--tx)}
.afch-b i{width:min(32px,70%);background:var(--accent);border-radius:2px 2px 0 0;transform-origin:bottom;animation:growy .5s var(--ease) both}
.afch-x{display:flex;justify-content:space-around;gap:8px;padding-top:8px}.afch-x span{flex:1;text-align:center;font-size:var(--fs-xs);line-height:16px;color:var(--mut);min-width:0}
.afr.x:hover{background:var(--hv)}.aft button:not(.on):hover,.afp button:not(:disabled):hover{background:var(--hv)}
@media (max-width:640px){.af{padding-top:var(--s3)}.aft button{padding:8px 12px}}
main .blk>.allfin>summary{margin-bottom:0}
/* ===== DS hover / press / focus for icon buttons and secondary CTAs ===== */
#top .icons a::before,#top .icons button::before{transition:background-color var(--t-fast) ease,transform var(--t-fast) var(--ease)}
#top .icons a:hover::before,#top .icons button:hover::before{background:var(--hv2)!important;border-color:var(--line)!important}
#top .icons a:hover,#top .icons button:hover{color:var(--tx)!important;background:none!important}
#top .icons a:active::before,#top .icons button:active::before{transform:scale(.94);background:var(--hv2)!important}
#top .icons a:focus-visible,#top .icons button:focus-visible{outline:2px solid var(--accent);outline-offset:0;border-radius:50%}
.chainlink svg,.chainlink .chev{transition:transform var(--t-fast) var(--ease)}
.chainlink:hover svg{transform:translateX(3px)}
.chainlink:active,.link:active,.exsw:active,.sarr:active,.seemore:active{transform:scale(.98)}
.link:hover{background:var(--hv)!important;border-radius:var(--rad-ctl)}
.link,.exsw,.chainlink,.seemore{transition:background-color var(--t-fast) ease,transform var(--t-fast) var(--ease),color var(--t-fast) ease}
.link:focus-visible,.exsw:focus-visible,.chainlink:focus-visible,.seemore:focus-visible,.sarr:focus-visible{outline:2px solid var(--accent);outline-offset:2px;border-radius:var(--rad-ctl)}
/* ===== market depth: subtle inset tint behind quantities (mobile DS) ===== */
:root{--tint-p:color-mix(in srgb,var(--gfx-up) 16%,transparent);--tint-n:color-mix(in srgb,var(--gfx-dn) 15%,transparent)}
:root[data-theme="light"]{--tint-p:color-mix(in srgb,var(--pos) 11%,transparent);--tint-n:color-mix(in srgb,var(--neg) 10%,transparent)}
main .dpw table.dptbl td.bq,main .dpw table.dptbl td.aq{background:none!important;position:relative;z-index:0;padding-right:8px;text-align:right}
main .dpw table.dptbl td.bq::before,main .dpw table.dptbl td.aq::before{content:"";position:absolute;top:4px;bottom:4px;right:0;--w:inherit;width:min(100%,calc(44px + var(--w) * .6));z-index:-1;border-radius:4px;pointer-events:none;transition:width .9s var(--ease)}
main .dpw table.dptbl td.bq::before{background:var(--tint-p)}
main .dpw table.dptbl td.aq::before{background:var(--tint-n)}
main .dpw table.dptbl td.bq{color:var(--pos)}main .dpw table.dptbl td.aq{color:var(--neg)}
.js #depth:not(.in) :is(td.bq,td.aq)::before{width:0}
/* ===== returns cards: equal widths, no orphan cell ===== */
@media (max-width:760px){
main .blk .rets{display:flex!important;flex-wrap:wrap;gap:8px!important;align-items:stretch}
main .blk .rets::before{flex:0 0 100%}
main .blk .rets .ret{flex:1 1 calc(25% - 8px);min-width:0;display:flex;flex-direction:column;justify-content:center;gap:2px;border:1px solid var(--line)!important;border-radius:var(--rad-card)!important;padding:12px 12px!important;margin:0!important}
}
/* ===== Trading details + Returns redesign ===== */
.tr2{display:grid;grid-template-columns:1fr;gap:var(--in3);margin-top:var(--in5)}
@media (min-width:900px){.tr2{grid-template-columns:1fr 1fr;gap:var(--in4);align-items:stretch}}
.tdx,.rtx{border:1px solid var(--line);border-radius:var(--rad-card);padding:var(--in4);min-width:0;background:var(--card)}
.tdx h3,.rtx h3{margin:0 0 var(--in3);font-size:var(--fs-md);font-weight:600;color:var(--tx);line-height:24px}
.rtx h3 small{font-size:var(--fs-xs);font-weight:500;color:var(--mut);margin-left:6px}
.tdx-g{margin-bottom:var(--in3);display:grid;grid-template-columns:repeat(3,minmax(0,1fr))}
.tdx-g>div{padding:0 12px;border-left:1px solid var(--line);min-width:0}.tdx-g>div:first-child{padding-left:0;border-left:0}
.tdx-g span,.cl span{display:block;font-size:var(--fs-xs);line-height:16px;color:var(--mut);font-weight:500}
.tdx-g b{display:block;margin-top:4px;font-size:var(--fs-sm);line-height:20px;font-weight:500;color:var(--tx);overflow-wrap:anywhere}
.tdx{display:flex;flex-direction:column}.tdx-c{margin-top:auto;padding-top:var(--in3);border-top:1px solid var(--line)}
.tdx-h span{font-size:var(--fs-xs);line-height:16px;color:var(--tx2);font-weight:600}
.cl{display:flex;justify-content:space-between;margin-top:var(--in2)}.cl .r{text-align:right}
.cl b{display:block;margin-top:2px;font-size:var(--fs-sm);line-height:20px;font-weight:500;color:var(--tx)}
.cbar{position:relative;height:var(--bh,6px);border-radius:99px;background:var(--surf);margin:10px 0 26px}
.cbar i{position:absolute;left:var(--p);top:100%;margin-top:4px;width:10px;height:8px;background:var(--tx);clip-path:polygon(50% 0,0 100%,100% 100%);transform:translateX(-50%);transition:left .9s var(--ease)}
.cbar em{position:absolute;top:100%;margin-top:14px;left:clamp(34px,var(--p),calc(100% - 34px));transform:translateX(-50%);font-style:normal;font-size:var(--fs-xs);line-height:16px;font-weight:600;color:var(--tx);white-space:nowrap}

.tdx-hero{margin-bottom:var(--in3)}.tdx-hero span{display:block;font-size:var(--fs-xs);line-height:16px;color:var(--mut);font-weight:500}.tdx-hero b{display:block;margin-top:2px;font-size:var(--fs-xl);line-height:32px;font-weight:600;color:var(--tx);letter-spacing:-.02em}
.tdx-g b small{font-size:var(--fs-xs);font-weight:500}
.rcols{position:relative;display:grid;grid-template-columns:repeat(7,minmax(0,1fr));height:172px;padding-bottom:24px;margin-top:4px}
.rcols::before{content:"";position:absolute;left:0;right:0;top:var(--base);height:1px;background:var(--line);z-index:0}
.rc{position:relative;min-width:0}
.rc i{position:absolute;left:50%;width:min(26px,62%);transform:translateX(-50%) scaleY(1);border-radius:4px;transition:transform .9s var(--ease)}
.rc i.pos{background:var(--gfx-up);transform-origin:bottom}.rc i.neg{background:var(--gfx-dn);transform-origin:top}
.rc b{position:absolute;left:0;right:0;text-align:center;font-size:var(--fs-xs);line-height:16px;font-weight:600;white-space:nowrap}
.rc span{position:absolute;left:0;right:0;bottom:-24px;text-align:center;font-size:var(--fs-xs);line-height:16px;color:var(--mut);font-weight:500}
.js .blk:not(.in) .rc i{transform:translateX(-50%) scaleY(0)}
.tdx .num,.rtx .num{font-variant-numeric:tabular-nums}
/* ===== audit fix 1: peers table fits; scroll-hint shadows on scrollable tables ===== */
main .blk#peers table th,main .blk#peers table td{padding-left:12px!important;padding-right:12px!important}
main .blk#peers table th:first-child,main .blk#peers table td:first-child{padding-left:16px!important}
main .blk#peers .co b{white-space:normal!important;max-width:none!important;display:-webkit-box!important;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;line-height:1.3}
main .blk#peers td.num b{font-size:var(--fs-sm)!important}
.tw{background-image:linear-gradient(90deg,var(--card),var(--card)),linear-gradient(270deg,var(--card),var(--card)),linear-gradient(90deg,color-mix(in srgb,var(--tx) 16%,transparent),transparent),linear-gradient(270deg,color-mix(in srgb,var(--tx) 16%,transparent),transparent)!important;background-position:left center,right center,left center,right center!important;background-repeat:no-repeat!important;background-size:28px 100%,28px 100%,14px 100%,14px 100%!important;background-attachment:local,local,scroll,scroll!important}
/* ===== audit fix 2: option chain uses the same inset tint language as market depth ===== */
.chain .ob{opacity:1!important;top:5px!important;bottom:5px!important;border-radius:4px!important;background:var(--tint-n)!important}
.chain .ob.p{background:var(--tint-p)!important}
.chain .oic i,.chain td i{opacity:1!important}
.chain td.oic b{font-weight:500}
.chain th:first-child,.chain td:first-child{padding-left:16px!important}
.chain th:last-child,.chain td:last-child{padding-right:16px!important}
.cgl{display:flex;gap:16px;margin:10px 0 0;font-size:var(--fs-xs);line-height:16px;color:var(--tx2)}
.cgl span{display:inline-flex;align-items:center;gap:6px}.cgl i{width:14px;height:8px;border-radius:2px;background:var(--tint-n);box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--gfx-dn) 40%,transparent)}.cgl i.p{background:var(--tint-p);box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--gfx-up) 40%,transparent)}
.chain td.oic:first-child,.chain th:first-child{text-align:right!important;padding-right:14px!important}
.chain td.oic:last-child,.chain th:last-child{text-align:left!important;padding-left:14px!important}
.chain td.oic:first-child b,.chain td.oic:last-child b{display:block}
/* ===== audit fixes 4-16 ===== */
.totop{width:40px;height:40px}
/* 5 tap targets */
main .learn a,main .cmpl a{display:inline-flex;align-items:center;min-height:44px;padding:0}
main .blk#peers a.co{min-height:44px}
.search input{height:44px!important}
.sortb{min-width:44px}
/* 6 sticky chip bar: fade partial chips fully */
.seclist{-webkit-mask-image:linear-gradient(90deg,transparent,#000 22px,#000 calc(100% - 22px),transparent)!important;mask-image:linear-gradient(90deg,transparent,#000 22px,#000 calc(100% - 22px),transparent)!important;padding:0 10px!important}
/* 7 header + section bar hide on scroll down (mobile), return on scroll up */
@media (max-width:640px){
.top{transition:transform .25s var(--ease)}.secbar{transition:transform .25s var(--ease),opacity .2s,visibility .2s}
html.hid .top{transform:translateY(-100%)}
html.hid.sec-on .secbar{transform:translateY(calc(-1 * var(--hdr)))}
}
/* 8 chart labels get a halo so they never collide with the line */
#chart .ax{paint-order:stroke;stroke:var(--card);stroke-width:3px;stroke-linejoin:round}
/* 12 one See more / Show all pattern */
.seemore{display:flex!important;width:100%;justify-content:center;align-items:center;gap:6px;min-height:var(--cta-h)!important;padding:0 16px!important;border:0!important;border-top:1px solid var(--line)!important;border-radius:0!important;background:none;color:var(--tx)!important;font-size:var(--fs-sm)!important;font-weight:600!important;text-decoration:none!important}
.seemore.out{border:1px solid var(--line)!important;border-radius:var(--rad-ctl)!important;margin-top:12px}
.seemore svg{width:14px;height:14px}
/* 13 quick read legend */
.cmk{display:flex;gap:14px;margin-top:8px;font-size:var(--fs-xs);line-height:16px;color:var(--mut)}.cmk span{display:inline-flex;align-items:center;gap:6px}.cmk i{width:10px;height:6px;border-radius:99px;background:var(--accent)}.cmk i.o{background:var(--mut)}
/* 16 tiny period tag contrast */
.price .per{color:var(--tx2)!important}
/* fade only on the side that has more chips */
.seclist{-webkit-mask-image:none!important;mask-image:none!important}
.seclist.fl{-webkit-mask-image:linear-gradient(90deg,transparent,#000 22px)!important;mask-image:linear-gradient(90deg,transparent,#000 22px)!important}
.seclist.fr{-webkit-mask-image:linear-gradient(270deg,transparent,#000 22px)!important;mask-image:linear-gradient(270deg,transparent,#000 22px)!important}
.seclist.fl.fr{-webkit-mask-image:linear-gradient(90deg,transparent,#000 22px,#000 calc(100% - 22px),transparent)!important;mask-image:linear-gradient(90deg,transparent,#000 22px,#000 calc(100% - 22px),transparent)!important}
.seclist{scroll-padding-inline:28px}
/* ===== chips / tabs / toggles: one family ===== */
:root{--trk:#F6F6F6}:root[data-theme="dark"]{--trk:#27272A}
/* selectors/steppers that sit beside chips use the same track fill, 32px height, 12px/600 */
.secpg{background:var(--trk)!important;border:0!important;height:32px!important;padding:0 12px!important;font:600 var(--fs-xs)/16px 'Inter',system-ui,sans-serif!important;color:var(--tx)!important;border-radius:999px!important;box-shadow:none!important}
.secpg:hover{background:color-mix(in srgb,var(--tx) 10%,var(--trk))!important}
.afp{background:var(--trk)!important;border-radius:var(--rad-ctl)}
.afp span{font-weight:600}
/* panel tabs: pill tabs share chip typography weight rule (500, 600 when selected) */
.aft button{font-weight:500}.aft button.on{font-weight:600}
/* every toggle exposes the same focus ring */
.tf button:focus-visible,.ctype button:focus-visible,.seg button:focus-visible,#shq .pill:focus-visible,.chips button:focus-visible,.chips a:focus-visible,.seclist a:focus-visible,.aft button:focus-visible,.afp button:focus-visible,.secpg:focus-visible,.tabs a:focus-visible{outline:2px solid var(--accent)!important;outline-offset:2px!important}
/* disabled toggle state */
.seg button:disabled,.tf button:disabled{opacity:.4;cursor:not-allowed}
main .rl,main .evd .evl{display:inline-flex;align-items:center;min-height:44px;padding-top:0;padding-bottom:0}
.rcard .rl{justify-content:center}
.inf::before{inset:-15px}
/* ===== all financials: ux fixes ===== */
.aft5 i.n,.afch-b i.n{background:var(--gfx-dn)}
.afch-b em.neg{color:var(--neg)}
.afch-b i.n{border-radius:0 0 2px 2px}
.af{padding-top:var(--s3)}
.allfin>summary{min-height:48px}
.afr{transition:background-color var(--t-fast) ease}
.afr:active{background:var(--hv)}
.afc .seg button:disabled{cursor:not-allowed}
.afb{min-height:45px}
.aft{scroll-snap-type:x proximity}.aft button{scroll-snap-align:start}
@media (max-width:640px){.afh,.afr{column-gap:12px}.afr{min-height:48px}}
/* ===== magical load: staged entrance, chart intro, page transitions ===== */
@keyframes rise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
@keyframes shim{from{background-position:-200% 0}to{background-position:200% 0}}
@media (prefers-reduced-motion:no-preference){
#top .bar-ico,#top .sym,#top h1,#top .price,#top .dly,.tfrow,#top ~ .tabbar,.tabbar,.rcard{animation:rise .65s var(--ease) both}
#top .sym{animation-delay:.04s}#top h1{animation-delay:.08s}#top .price{animation-delay:.12s}#top .dly{animation-delay:.16s}
.chartbox{animation:fadein .5s .14s ease both}
.tfrow{animation-delay:.42s}.tabbar{animation-delay:.5s}.rcard{animation-delay:.32s}
/* chart intro: axes first, then the line draws, then the live dot lands */
#chart.anim.first .gl2,#chart.anim.first .ax,#chart.anim.first .bl{animation:fadein .45s ease both}
#chart.anim.first .ax{animation-delay:.1s}
#chart.anim.first .ln{animation-delay:.4s;animation-duration:1.5s;animation-timing-function:cubic-bezier(.4,0,.15,1)}
#chart.anim.first .ar{animation-delay:.4s;animation-duration:1.5s;animation-timing-function:cubic-bezier(.4,0,.15,1)}
#chart.anim.first .pin,#chart.anim.first .pl{animation:fadein .4s 1.5s ease both}
#chart.anim.first .ed,#chart.anim.first .ed2{animation-delay:1.85s,2.3s!important}
/* chart placeholder shimmer if script is slow */
#chart:empty{border-radius:12px;background:linear-gradient(90deg,transparent 30%,color-mix(in srgb,var(--tx) 6%,transparent) 50%,transparent 70%);background-size:200% 100%;animation:shim 1.4s linear infinite}
/* cross-page view transition for the Overview / Technicals / F&O / News / Events tabs */
@view-transition{navigation:auto}
.top{view-transition-name:site-header}
::view-transition-old(root),::view-transition-new(root){animation-duration:.3s;animation-timing-function:var(--ease)}
::view-transition-group(site-header){animation-duration:0s}
}
/* ===== chips / toggles / tabs: WEB sizes from v1 (>=641px). Mobile keeps the Figma chip spec. ===== */
@media (min-width:641px){
.tf,.ctype,.seg,#shq,.chips{padding:4px!important;gap:2px!important}
.tf button,.ctype button,.seg button,#shq .pill,.chips button,.chips a,.pill{height:36px!important;min-height:36px!important;padding:0 14px!important;font-size:13px!important;line-height:16px!important}
.tf button{padding:0 8px!important;min-width:52px!important}
.ctype button{padding:0!important;width:36px;min-width:36px}
.seclist a{height:36px!important;min-height:36px;padding:0 14px!important;font-size:13px!important}
.secpg{height:36px!important;font-size:13px!important}
.afp,.aft button{height:36px}
.afp span{font-size:13px}
.tabs a{font-size:15px!important}
}
/* mobile: slightly smaller headline price so long values like ₹1,333.85 breathe */
@media (max-width:640px){#top .price .ltp,.price .ltp{font-size:28px!important;letter-spacing:-.025em}}
/* mobile timeframe chips: one row, track fills the space, pills share width evenly */
@media (max-width:640px){
.tfrow{flex-direction:row!important;flex-wrap:nowrap!important;align-items:center!important;gap:8px!important}
.tfrow .tf{flex:1 1 0!important;min-width:0;width:auto;justify-content:space-between;gap:0}
.tfrow .tf button{flex:1 1 0!important;min-width:0!important;padding:0 2px!important}
.tfrow .ctype{flex:0 0 auto}
}
@media (max-width:359px){.tfrow .ctype button{width:30px!important;height:28px!important}.tfrow{gap:6px!important}.tfrow .tf button{font-size:11.5px}}
/* Trading details + Returns v3: simple, flat, v1-like */
.tr2{display:grid!important;grid-template-columns:1fr!important;gap:var(--s6,32px)!important;margin-top:var(--s6,32px)}
.tdv h3,.rtv h3{margin:0 0 16px;font-size:var(--fs-md);font-weight:600;color:var(--tx);line-height:24px}
.rtv h3 small{font-size:var(--fs-xs);font-weight:500;color:var(--mut);margin-left:6px}
.tdv-g{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px 24px}
.tdv-g>div{min-width:0}
.tdv-g span,.rt span{display:block;font-size:var(--fs-xs);line-height:16px;color:var(--mut);font-weight:500}
.tdv-g b{display:block;margin-top:4px;font-size:var(--fs-md);line-height:24px;font-weight:600;color:var(--tx);font-variant-numeric:tabular-nums}
.rts{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:8px}
.rt{border:1px solid var(--line);border-radius:10px;padding:12px 6px;text-align:center;min-width:0}
.rt b{display:block;margin-top:2px;font-size:var(--fs-sm);line-height:20px;font-weight:600;font-variant-numeric:tabular-nums}
@media (max-width:640px){.tdv-g{grid-template-columns:repeat(2,minmax(0,1fr));gap:16px 20px}.rts{grid-template-columns:repeat(4,minmax(0,1fr))}.rt b{font-size:var(--fs-md)}}
/* ===== UX round: spacing, change colours, returns, labels, chart, fundamentals, rail ===== */
/* one section rhythm: 64px web, 40px mobile */
:root{--sp:64px}
@media (max-width:640px){:root{--sp:40px}}
main .blk,main .blk[data-g],main .tc2[data-g]{margin-top:var(--sp)!important;padding-top:0!important;border-top:0!important}
main .blk#performance[data-g],main .blk#tech-summary[data-g],main .blk#events-list[data-g],main .blk#fno-data[data-g],main .blk#news-list[data-g]{margin-top:32px!important}
main .tc2[data-g]>section+section{margin-top:var(--sp)}
@media (min-width:901px){main .tc2[data-g]>section+section{margin-top:0}}
/* green section labels */
main .blk[data-g]::before,main .tc2[data-g]::before{color:var(--accent)!important;opacity:1;margin-bottom:12px!important}
/* change colours: red/green only for changes, neutral for plain values */
.tdv-g b.pos,.rt b.pos{color:var(--pos)}.tdv-g b.neg,.rt b.neg{color:var(--neg)}
.tdv-g b:not(.pos):not(.neg){color:var(--tx)}
/* returns: left aligned, same type as trading details, 3 per row on mobile */
.rt{text-align:left;padding:12px 14px}
.rt span{font-size:var(--fs-xs);line-height:16px}
.rt b{margin-top:4px;font-size:var(--fs-md)!important;line-height:24px;font-weight:600}
@media (max-width:640px){.rts{grid-template-columns:repeat(3,minmax(0,1fr))}}
/* chart axis: smaller + lighter */
#chart .ax:not(.pl):not(.bll){font-size:11px!important;opacity:.65}
#chart .bll{font-size:12px!important;opacity:1;fill:var(--tx2);font-weight:500}
#chart .gl2{opacity:.5}
/* no fake zero count-up: skeleton shimmer then settle */
.cu-sk{background:linear-gradient(90deg,var(--hv) 25%,var(--hv2,var(--surf)) 50%,var(--hv) 75%);background-size:200% 100%;animation:cush 1s linear infinite;border-radius:6px;-webkit-text-fill-color:transparent}
b.cu-sk,span.cu-sk{width:fit-content;min-width:44px}
.cu-in{animation:cuin .4s var(--ease) both}
@keyframes cush{to{background-position:-200% 0}}@keyframes cuin{from{opacity:0}to{opacity:1}}
@media (prefers-reduced-motion:reduce){.cu-sk{animation:none}}
/* fundamentals: 3 key figures + collapsed rest */
.fkeys{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-top:20px}
.fk{border:1px solid var(--line);border-radius:var(--rad-card);padding:16px}
.fk span{display:block;font-size:var(--fs-xs);line-height:16px;color:var(--mut);font-weight:500}
.fk b{display:block;margin-top:6px;font-size:var(--fs-xl,24px);line-height:32px;font-weight:600;color:var(--tx);font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
@media (max-width:640px){.fkeys{grid-template-columns:repeat(2,minmax(0,1fr))}.fk:first-child{grid-column:1/-1}.fk b{font-size:var(--fs-lg,20px)}}
.fmore{margin-top:16px}.fmore[open] .fg2{margin-top:4px}
/* web sidebar: sticky buy card + key stats */
.rail{display:flex;flex-direction:column;gap:16px}
.rkeys{border:1px solid var(--line);border-radius:var(--rad-card);padding:16px 20px}
.rkh{margin:0 0 8px;font-size:var(--fs-sm);font-weight:600;color:var(--tx)}
.rkeys dl{margin:0}.rkeys dl>div{display:flex;justify-content:space-between;gap:12px;padding:10px 0;border-top:1px solid var(--line)}.rkeys dl>div:first-child{border-top:0}
.rkeys dt{font-size:var(--fs-sm);color:var(--mut)}.rkeys dd{margin:0;font-size:var(--fs-sm);font-weight:600;color:var(--tx);text-align:right}
.rku{margin:8px 0 0;font-size:var(--fs-xs);color:var(--mut)}
@media (max-width:1024px){.rkeys{display:none}}
/* sticky bar: simpler (no logo, quiet page switcher) */
.secid img{display:none}
.secpg{background:none!important;border:0;padding:0 8px!important;color:var(--mut)}
.secpg:hover{color:var(--tx)}
.secpgw{border-left:1px solid var(--line);padding-left:8px}
/* All financials: same chip family as every other toggle */
.aft{display:inline-flex;max-width:100%;gap:0;background:var(--trk);border:0;border-radius:999px;padding:4px;margin:0 0 16px}
.af>.aft{margin-left:0;margin-right:0}
.aft button{height:36px;border-radius:999px;color:var(--tx2)}
.aft button.on{background:#fff!important;color:#27272A!important;font-weight:600!important;box-shadow:0 0 2px rgba(0,0,0,.1)}
:root[data-theme="dark"] .aft button.on{background:#fff!important;color:#131316!important;box-shadow:none}
.afp{background:var(--trk)!important;border-radius:999px;padding:0 4px;height:44px}
.afp1{width:18px;height:18px}
.fmore[open]{padding-bottom:6px}
.aft{padding:2px}.afp{height:40px!important}
main .blk#depth{margin-top:var(--sp)!important}
@media (max-width:640px){main .blk#performance[data-g],main .blk#tech-summary[data-g],main .blk#events-list[data-g],main .blk#fno-data[data-g],main .blk#news-list[data-g]{margin-top:24px!important}}
/* data points: one value style everywhere (label 12/500 muted, value 16/600) */
main .blk .pr b,main .blk .p3 b,main .blk .fgrid2 b,main .blk .facts b,main .blk .fstats b,main .blk .oi3 b,.perf .pr b{font-size:var(--fs-md)!important;line-height:24px;font-weight:600!important;margin-top:4px}
main .blk .pr span,main .blk .p3 span,main .blk .fgrid2 span,main .blk .facts span,main .blk .fstats span,main .blk .oi3 span{font-size:var(--fs-xs);line-height:16px;font-weight:500;color:var(--mut)}
/* All financials: a card. closed = header row, open = everything inside the card */
main .blk>.allfin{border:1px solid var(--line)!important;border-radius:var(--rad-card)!important;padding:0 var(--in4)!important;background:var(--card);margin-top:var(--s4)}
main .blk>.allfin>summary{min-height:64px;padding:var(--s3) 0!important;margin:0!important;font-size:var(--fs-md);font-weight:600;color:var(--tx)}
main .blk>.allfin>summary small{display:block!important;margin-top:2px;font-size:var(--fs-xs);line-height:16px;font-weight:400;color:var(--mut)}
main .blk>.allfin[open]>summary{border-bottom:1px solid var(--line);margin-bottom:0!important}
main .blk>.allfin[open]{padding-bottom:var(--s4)!important}
main .blk>.allfin>.af{padding-top:var(--s4)}
/* ONE border: 1px solid var(--line). Every hairline/soft/control variant resolves to it. */
:root,:root[data-theme="light"],:root[data-theme="dark"]{--hair:var(--line);--hair2:var(--line);--soft:var(--line);--ctl-bd:var(--line);--line2:var(--line)}
.inf{border-color:var(--line)}
main table td,main table th,.top,.secbar,.tabs,.tabbar{border-color:var(--line)!important}
.tw td,.tw th{border-width:0 0 1px!important}
/* market depth: bigger, clearer numbers */
main .blk .dpt{font-size:var(--fs-xs);line-height:16px;font-weight:500}
main .blk .dpt b{margin-top:4px;font-size:var(--fs-xl)!important;line-height:32px;font-weight:600}
main .dpw table.dptbl th{font-size:var(--fs-xs)!important;font-weight:500;color:var(--mut)}
main .dpw table.dptbl td,main .dpw table.dptbl tfoot td,main .dpw table.dptbl tfoot th{font-size:var(--fs-md)!important;line-height:24px;font-variant-numeric:tabular-nums}
main .dpw table.dptbl td{font-weight:500}
main .dpw table.dptbl tfoot th{font-size:var(--fs-xs)!important;font-weight:600;color:var(--mut)}
main .dpw table.dptbl tfoot td{font-weight:600}
@media (max-width:640px){
 main .dpw table.dptbl td,main .dpw table.dptbl tfoot td{font-size:var(--fs-sm)!important}
 main .dpw table.dptbl th{font-size:var(--fs-xs)!important}
 main .blk .dpt b{font-size:var(--fs-xl)!important}
}
@media (max-width:640px){main .dpw table.dptbl tfoot td{font-size:var(--fs-xs)!important;letter-spacing:-.01em}}
@media (max-width:359px){main .dpw table.dptbl td{font-size:var(--fs-xs)!important}}
/* tab switch: the first screen (header, price, chart, tabs) stays put; only the content below changes */
html.tabnav #top *,html.tabnav .tfrow,html.tabnav .tabbar,html.tabnav .rcard,html.tabnav .chartbox{animation:none!important}
html.tabnav .panel{animation:rise .38s var(--ease) both}
@media (prefers-reduced-motion:no-preference){
#top{view-transition-name:vt-top}.tabbar{view-transition-name:vt-tabs}
::view-transition-group(vt-top),::view-transition-group(vt-tabs){animation-duration:0s}
::view-transition-old(root){animation-duration:.16s}::view-transition-new(root){animation-duration:.3s}
}
/* fundamentals: value 16/600 like Trading details; mobile = 2 columns, label over value */
main .blk .fg2 .fr b,main .blk .fg2 .fr b.num{font-size:var(--fs-md)!important;font-weight:600!important;line-height:24px}
@media (max-width:640px){
 main .blk .fg2{grid-template-columns:repeat(2,minmax(0,1fr))!important;column-gap:20px}
 main .blk .fg2 .fr{display:block!important;padding:14px 0!important;border-bottom:1px solid var(--line)!important}
 main .blk .fg2 .fr:nth-last-child(2){border-bottom:0!important}
 main .blk .fg2 .fr .k{display:flex;align-items:center;gap:6px;font-size:var(--fs-xs);line-height:16px;color:var(--mut);font-weight:500}
 main .blk .fg2 .fr b{display:block;margin-top:4px;text-align:left!important}
}
/* all financials: subtotals + group headings */
.afr.t{font-weight:600;color:var(--tx)}.afr.t .afv{font-weight:600}
.afs2{padding:16px 0 6px;font-size:var(--fs-xs);line-height:16px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--mut)}
/* peers 52-week bar: same red-amber-green gradient as the performance bars */
main .mr2 .trk{background:linear-gradient(90deg,var(--gfx-dn),var(--amber) 50%,var(--gfx-up))!important;height:var(--bh)!important}
main .mr2 .trk i{background:var(--tx);box-shadow:0 0 0 2px var(--bg)}
/* delivery volume card */
.vhd{align-items:center}.vhd b{font-size:var(--fs-md);font-weight:600}
.vhd span{display:flex;align-items:center;flex-wrap:wrap;gap:4px 0}.vhd .lg{margin-left:0;margin-right:6px}.vhd .lg.d{margin-left:16px}
.dvs{gap:16px 24px;margin:20px 0 8px}
.dvs b{font-size:var(--fs-md)!important;font-weight:600!important;line-height:24px}
.dvs .vcmp{display:none}
.vbars{height:132px!important;margin-top:var(--s4);border-bottom:1px solid var(--line)}
.vb{padding-bottom:40px!important}
.vb span{display:flex!important;flex-direction:column;align-items:center;gap:2px;line-height:16px;bottom:6px!important}
.vb span em{font-style:normal;font-weight:600;color:var(--pos)}
.vnote{margin:10px 0 0}
.vb:focus-visible{outline:2px solid var(--accent);outline-offset:2px;border-radius:8px}
@media (max-width:640px){
 .dvs{grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:12px}
 .dvs .vfull{display:none}.dvs .vcmp{display:block}
 .dvs span{font-size:var(--fs-xs);line-height:16px}
 .vhd{gap:8px}
 .vbars{gap:6px}
}
.dvs>div{display:flex;flex-direction:column}.dvs b{margin-top:auto!important;padding-top:4px}
.vbars{margin-top:32px!important}
/* events + dividend history */
main .blk h3.evy,main .blk#events-list h3.evh{margin:32px 0 0;font-size:var(--fs-md);line-height:24px;font-weight:600;color:var(--tx);text-transform:none;letter-spacing:0}
main .blk h3.evy:first-of-type{margin-top:24px}
main .blk h3.evy+.evd{margin-top:12px}
main .blk .evd+.evd,main .blk .evc+.evc,main .blk .evd+.evc{margin-top:12px}
.evm b{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.evs{font-style:normal;font-size:var(--fs-xs);line-height:16px;font-weight:600;padding:2px 8px;border-radius:999px;background:color-mix(in srgb,var(--accent) 12%,transparent);color:var(--accent)}
.evd .evm small,.evc .evm small{display:block;margin-top:2px}
/* dividend bars: heights are true to scale (0 baseline), not squeezed by the labels */
.dbars{height:156px!important;margin-top:20px!important;border-bottom:1px solid var(--line);gap:8px}
.db i{flex:none!important;height:max(4px,calc((100% - 50px) * var(--r,1)))!important;width:min(44px,60%)!important}
.db span{font-size:var(--fs-xs);line-height:16px;font-weight:600;color:var(--tx)}
.db em{font-size:var(--fs-xs);line-height:16px;color:var(--mut)}
.db{padding-bottom:6px}
.dch{padding:var(--in4) var(--in5)}
/* chart hover must never move the page: one-line hint, tooltip never wraps */
#hint{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-height:20px}
.chartbox .tip{white-space:nowrap}
@media (max-width:640px){.learn a,.cmpl a{display:inline-flex;align-items:center;min-height:44px}}
@media (max-width:640px){main .blk .learn a,main .blk .learn span{min-height:44px}}
/* fundamentals: flat label-over-value grid, no lines (same as Trading details) */
main .blk .fg2{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:20px 24px!important;border:0!important;margin-top:20px}
@media (min-width:641px){main .blk .fg2{grid-template-columns:repeat(3,minmax(0,1fr))!important}}
@media (min-width:901px){main .blk .fg2{grid-template-columns:repeat(5,minmax(0,1fr))!important}}
main .blk .fg2 .fr,main .blk .fg2 .fr:nth-last-child(n){display:block!important;padding:0!important;border:0!important;min-width:0}
main .blk .fg2 .fr .k{display:flex;align-items:center;gap:6px;font-size:var(--fs-xs);line-height:16px;color:var(--mut);font-weight:500}
main .blk .fg2 .fr b,main .blk .fg2 .fr b.num{display:block;margin-top:4px;text-align:left!important;font-size:var(--fs-md)!important;line-height:24px;font-weight:600!important;overflow-wrap:anywhere}
/* delivery stats text */
.dvs span{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.dvs span i{font-style:normal}.dvs .ls{display:none}
.dvs b{white-space:nowrap;font-variant-numeric:tabular-nums}
.dvs b small{display:inline;margin:0 0 0 2px;font-size:var(--fs-xs);font-weight:500;color:var(--mut)}
@media (max-width:640px){.dvs .lf{display:none}.dvs .ls{display:inline}}
/* pivot table = oscillator table style */
main .ptall th,main .ptall td{padding:7px 14px!important;height:37px;border-bottom:1px solid var(--line)!important;letter-spacing:-.25px}
main .ptall tbody tr:last-child th,main .ptall tbody tr:last-child td{border-bottom:0!important}
main .ptall thead th{height:auto;padding:9px 14px!important;font-size:var(--fs-xs);font-weight:600;color:var(--mut)!important;text-transform:none!important;letter-spacing:0}
main .ptall tbody th{font-size:var(--fs-sm)!important;font-weight:400!important;color:var(--tx)!important;letter-spacing:-.25px!important}
main .ptall tbody td{font-size:var(--fs-sm);font-weight:600;color:var(--tx);font-variant-numeric:tabular-nums}
main .ptall tr.pv th,main .ptall tr.pv td{font-weight:600!important;color:var(--accent)!important}
main .ptall th:first-child,main .ptall td:first-child{padding-left:16px!important;box-shadow:none!important}
main .ptall th:last-child,main .ptall td:last-child{padding-right:16px!important}
main .ptall tbody td:empty,main .ptall tbody td.na{color:var(--mut)}
/* delivery stat labels: full wording, two lines on mobile */
.dvs br.m{display:none}
@media (max-width:640px){.dvs .lf{display:inline}.dvs .ls{display:none}.dvs br.m{display:inline}.dvs span{white-space:normal;line-height:16px;min-height:32px}}
/* events page consistency */
main .evd,main details.evc>summary{min-height:72px;align-items:center}
main .evb{box-sizing:border-box;width:52px;min-width:52px;height:52px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;line-height:1.15;flex:none}
main .evb b{font-size:var(--fs-md);font-weight:600;line-height:20px}
main .evb small{font-size:var(--fs-xs);font-weight:500;color:var(--mut);line-height:16px}
main .evm{display:flex;flex-direction:column;gap:2px;min-width:0;flex:1}
main .evm b{font-size:var(--fs-sm);font-weight:600;line-height:20px}
main .evm small{font-size:var(--fs-xs);color:var(--mut);line-height:16px}
main .evr{display:flex;flex-direction:column;align-items:flex-end;gap:2px;text-align:right;flex:none}
main .evr b{font-size:var(--fs-md);font-weight:600;line-height:20px}
main .evr small{font-size:var(--fs-xs);color:var(--mut);line-height:16px}
main a.evl{display:inline-flex;align-items:center;gap:6px;flex:none;min-height:44px;font-size:var(--fs-sm);font-weight:600;color:var(--accent);white-space:nowrap}
main a.evl::after{content:"\2192";font-weight:500}
main .evy{margin:36px 0 12px;font-size:var(--fs-md);font-weight:600}
main .evd+.evd,main .evc+.evc,main .evd+.evc{margin-top:12px}
@media (max-width:640px){main a.evl{font-size:var(--fs-xs)}}
/* audit fixes: 44px learn links on web, signal labels carry a symbol not just colour */
main .blk .learn a{min-height:44px}
em.sg::before{display:inline-block;margin-right:4px;font-size:10px;line-height:1;vertical-align:1px}
em.sg.buy::before{content:"\25B2"}em.sg.sell::before{content:"\25BC"}em.sg.neu::before{content:"\25AC"}
/* events type filter */
main .evf{margin:20px 0 4px;overflow-x:auto;scrollbar-width:none;flex-wrap:nowrap;max-width:100%}
main .evf::-webkit-scrollbar{display:none}
main .evf button{flex:none;white-space:nowrap}
.evd[hidden],.evyr[hidden]{display:none!important}
#evempty{margin-top:24px}
/* market depth + option chain = pivot/oscillator table style */
main .chain th,main table.dptbl th{font-size:var(--fs-xs)!important;font-weight:600!important;color:var(--mut)!important;text-transform:none!important;letter-spacing:0!important;padding:9px 12px!important}
main .chain td,main table.dptbl td{font-size:var(--fs-sm)!important;height:37px;padding:7px 12px!important;border-bottom:1px solid var(--line)!important;letter-spacing:-.25px;font-variant-numeric:tabular-nums;color:var(--tx)}
main .chain tbody tr:last-child td{border-bottom:0!important}
main .chain td.oic b,main .chain td.sk,main .chain td.sk b,main table.dptbl td.num{font-weight:600!important;font-size:var(--fs-sm)!important}
main .chain td:not(.oic):not(.sk){font-weight:400}
main .chain td.itm,main .chain td.itmc,main .chain td.itmp{background:color-mix(in srgb,var(--tx) 3%,transparent)!important}
main .chain td.oic:first-child,main .chain th:first-child{padding-left:16px!important}
main .chain td.oic:last-child,main .chain th:last-child{padding-right:16px!important}
main table.dptbl tbody tr:last-child td{border-bottom:0!important}
main table.dptbl tfoot th,main table.dptbl tfoot td{font-size:var(--fs-sm)!important;padding:9px 12px!important;border-top:1px solid var(--line)!important;border-bottom:0!important}
main table.dptbl tfoot th{font-weight:400!important;color:var(--mut)!important}
main table.dptbl tfoot td{font-weight:600!important;color:var(--tx)!important}
main table.dptbl th:first-child,main table.dptbl td:first-child{padding-left:16px!important}
main table.dptbl th:last-child,main table.dptbl td:last-child{padding-right:16px!important}
main table.dptbl td.bq,main table.dptbl td.aq{font-weight:600}
main .dpw{border:0!important;box-shadow:none!important;background:none!important;padding:0!important;border-radius:0!important;overflow:visible}
main table.dptbl th:first-child,main table.dptbl td:first-child{padding-left:0!important}
main table.dptbl th:last-child,main table.dptbl td:last-child{padding-right:0!important}
main .dpw table.dptbl tfoot td,main .dpw table.dptbl tfoot th{font-size:var(--fs-sm)!important;padding:9px 0!important}
main .dpw table.dptbl tfoot th{font-size:var(--fs-sm)!important}
/* ONE card: 1px --line, 14px radius, card background; padded cards 16px mobile / 20px web */
main .ds-card{border:1px solid var(--line)!important;border-radius:var(--rad-card)!important;background-color:var(--card)!important}
main .ds-card-pad{padding:16px!important}
@media (min-width:641px){main .ds-card-pad{padding:20px!important}}
/* common table cells: header 12/600 muted, body rows 7px, row labels regular */
main .blk table thead th{font-size:var(--fs-xs)!important;font-weight:600!important;color:var(--mut)!important;letter-spacing:0!important;text-transform:none!important}
main .blk table tbody td{padding-top:7px!important;padding-bottom:7px!important;line-height:22px}
main .blk table tbody th[scope=row]{font-size:var(--fs-sm);font-weight:400;line-height:22px}
/* common label/value labels: 12/500 muted, 16px line */
main .blk :is(.pr,.p3,.dvs,.fr,.fg2) :is(span,.k){font-size:var(--fs-xs)!important;font-weight:500!important;line-height:16px!important;color:var(--mut)}
/* common text: body paragraphs 14/22 --tx2, notes 12/18 --mut, sub-labels 12/16, h3 16/24 */
main .blk p:not(.note):not(.sec-d):not(.rs):not(.nm):not([class*=ft]){font-size:var(--fs-sm);line-height:22px}
main .blk :is(.seo,.edu,.sec-d.long) p,main .blk .qc>p{color:var(--tx2)}
main .blk :is(.note,.sec-d){font-size:var(--fs-xs)!important;line-height:18px!important;color:var(--mut)}
main .blk small{line-height:16px}
main .blk td small,main .blk th small{line-height:16px}
main .blk h3,main .blk .subh{font-size:var(--fs-md)!important;line-height:24px!important;letter-spacing:-.02em!important;color:var(--tx)}
main .blk p.seo,main .blk .howcard p{color:var(--tx2);line-height:22px!important}
main .blk :is(p.upd,p.facts2,p.cmpl){font-size:var(--fs-xs);line-height:18px;color:var(--mut)}
main .blk b small,main .blk .num small{font-size:var(--fs-xs)}
/* learn links: tight rows on mobile, 44px tap area kept via ::after */
@media (max-width:640px){main .blk .learn{gap:0 16px}main .blk .learn a{position:relative;min-height:30px!important;line-height:20px}main .blk .learn a::after{content:"";position:absolute;inset:-7px -4px}main .blk .learn span{min-height:24px!important;margin-bottom:2px}}
/* same tight rows for every link list on mobile (Learn more, Compare, related links) */
@media (max-width:640px){main .blk .cmpl{display:flex;flex-wrap:wrap;gap:0 16px;align-items:center}main .blk .cmpl a{position:relative;min-height:30px!important;line-height:20px;display:inline-flex;align-items:center}main .blk .cmpl a::after{content:"";position:absolute;inset:-7px -4px}main .blk .cmpl span{flex-basis:100%;min-height:24px;margin-bottom:2px}}
@media (max-width:640px){main .blk .cmpl>:not(a){flex-basis:100%;min-height:24px;margin-bottom:2px;font-weight:400;color:var(--mut)}}
/* text on tinted change chips needs 4.5:1 in light theme */
:root:not([data-theme="dark"]){--pos-t:#09672D;--neg-t:#A8271B}
:root[data-theme="dark"]{--pos-t:var(--pos);--neg-t:var(--neg)}
#top .price .chg.neg,main .blk .shr em.neg,.chg.neg{color:var(--neg-t)!important}
#top .price .chg.pos,main .blk#shareholding .shr em.pos,.chg.pos{color:var(--pos-t)!important}
/* chart legend labels: sentence case like every other label; top axis label no longer clipped */
main .blk .lgh{text-transform:none!important;letter-spacing:0!important;font-size:var(--fs-xs)!important;font-weight:500!important;color:var(--mut)}
main .fplot{overflow:visible}
main .fplot{contain:layout!important;padding-top:10px}
/* scroll cue for wide tables on phones: soft edge shadows that appear only while more columns are hidden */
@media (max-width:640px){.ptw{background:linear-gradient(to right,var(--card),var(--card)) left center/20px 100% local no-repeat,linear-gradient(to left,var(--card),var(--card)) right center/20px 100% local no-repeat,linear-gradient(to right,rgba(11,29,46,.14),transparent) left center/14px 100% scroll no-repeat,linear-gradient(to left,rgba(11,29,46,.14),transparent) right center/14px 100% scroll no-repeat}
:root[data-theme="dark"] .ptw{background:linear-gradient(to right,var(--card),var(--card)) left center/20px 100% local no-repeat,linear-gradient(to left,var(--card),var(--card)) right center/20px 100% local no-repeat,linear-gradient(to right,rgba(0,0,0,.6),transparent) left center/14px 100% scroll no-repeat,linear-gradient(to left,rgba(0,0,0,.6),transparent) right center/14px 100% scroll no-repeat}}
/* search field: visible keyboard focus on its container */
#q:focus-visible{outline:0}
*:has(>#q):focus-within{outline:2px solid var(--accent);outline-offset:2px;border-radius:var(--rad-ctl)}

/* v7.1 final-audit fixes */
main .dpw table.dptbl tfoot td:nth-child(2){padding-right:12px!important}
main .dpw table.dptbl tfoot th:nth-child(3){padding-left:12px!important}
main .blk .abt .more{min-height:32px;display:inline-flex;align-items:center;padding:0;position:relative}
main .blk .abt .more::after{content:"";position:absolute;inset:-6px -4px}
main .blk#about .facts{margin-top:12px!important;padding-top:0!important}
#top .price .ltp{color:var(--tx)}
main .blk#shareholding .shr em.neu{background:color-mix(in srgb,var(--mut) 12%,transparent);color:var(--mut)}
main .blk :is(p.upd,p.facts2,p.cmpl){font-size:var(--fs-xs)!important;line-height:18px!important;color:var(--mut)}
main .learn{display:flex;flex-wrap:wrap;align-items:center;gap:0 18px}
main .learn span,main .learn a{display:inline-flex;align-items:center;min-height:32px}
main .learn span{flex-basis:100%;min-height:24px}
@media (max-width:640px){main .learn{gap:0 16px}main .learn a{position:relative;min-height:30px!important;line-height:20px}main .learn a::after{content:"";position:absolute;inset:-7px -4px}main .learn span{min-height:24px!important;margin-bottom:2px}}
.chain .ob.c{right:4px!important;max-width:calc(100% - 8px)}
.chain .ob.p{left:4px!important;max-width:calc(100% - 8px)}

/* v7.2 tables + cards: one table card everywhere */
main .ds-card .ds-card{border:0!important;border-radius:0!important;background-color:transparent!important}
main .ds-card table tbody tr:last-child>*{border-bottom:0!important}
main .ds-card table tbody:has(~tbody:not([hidden])) tr:last-child>*{border-bottom:1px solid var(--line)!important}
main .ds-card:not(.ds-card-pad) table:not(.dptbl) tr>:first-child{padding-left:16px!important}
main .ds-card:not(.ds-card-pad) table:not(.dptbl) tr>:last-child{padding-right:16px!important}
main .ds-card:has(+.seemore.out){border-bottom-left-radius:0!important;border-bottom-right-radius:0!important}
main .ds-card+.seemore.out{margin-top:-1px!important;border-radius:0 0 var(--rad-card) var(--rad-card)!important}
main .dpw table.dptbl td{line-height:22px!important}
main table.ptbl :is(th,td){padding-top:7px!important;padding-bottom:7px!important;line-height:22px!important}
main table.ptbl thead th{line-height:20px!important;padding-top:9px!important;padding-bottom:9px!important}
main table.chain td{padding-top:7px!important;padding-bottom:7px!important;line-height:22px!important}
.chain .ob{top:4px!important;bottom:4px!important}
#opttbl thead th{padding-top:0!important;padding-bottom:0!important;height:38px;line-height:20px}
#opttbl .sortb{min-height:36px!important;position:relative}
#opttbl .sortb::before{content:"";position:absolute;inset:-4px -2px}
#opttbl tbody td{padding-top:8px!important;padding-bottom:8px!important;vertical-align:top}
#opttbl tbody td:last-child{vertical-align:middle}
main .blk .dpt b{font-size:var(--fs-sm)!important;line-height:20px!important;margin-top:2px!important}
main .blk .dpt{padding-bottom:0!important;margin-bottom:8px!important}
main .blk .dpbar{margin-bottom:12px!important}
main .blk#pivots table.ptbl.ptall tbody :is(th,td){padding-top:7px!important;padding-bottom:7px!important;line-height:22px!important;height:37px}
main .blk:is(#mf,#peers) .sc.ds-card table tr>:first-child{padding-left:16px!important}
main table tbody td.num,main table tbody td.num b{font-weight:600!important}
main table tbody td.num small{font-weight:400!important}
#opttbl tbody td:first-child b{font-weight:400!important}
/* v7.2 inset = card padding (16 mobile / 20 web) */
main .blk .evd{padding:16px!important}
#p-technicals .mcard,main .mcard{padding:14px 16px 4px!important}
main .blk>.allfin{padding:0 16px!important}
@media (min-width:641px){
main .blk .evd{padding:16px 20px!important}
#p-technicals .mcard,main .mcard{padding:16px 20px 4px!important}
main .blk>.allfin{padding:0 20px!important}
main .ds-card:not(.ds-card-pad) table:not(.dptbl) tr>:first-child,main .blk:is(#mf,#peers) .sc.ds-card table tr>:first-child{padding-left:20px!important}
main .ds-card:not(.ds-card-pad) table:not(.dptbl) tr>:last-child,main .blk:is(#mf,#peers) .sc.ds-card table tr>:last-child{padding-right:20px!important}
main .blk .seemore{padding-left:20px!important;padding-right:20px!important}}
/* bullet lists: one style (.take, .ins) */
main .blk :is(ul.take,ul.ins){display:grid!important;gap:8px!important}
main .blk :is(ul.take,ul.ins) li{margin:0!important;padding-left:18px!important;font-size:var(--fs-sm)!important;line-height:22px!important;color:var(--tx2)}
main .blk :is(ul.take,ul.ins) li::before{top:8px!important;width:6px!important;height:6px!important;background:var(--accent)!important}
/* link-list labels: one style */
main .blk p.cmpl,main .blk p.cmpl>:not(a){font-size:var(--fs-sm)!important;line-height:22px!important}
/* meter legend = chart legend: 12/500 muted, counts 12/600 */
main .mcard p.slg{font-size:var(--fs-xs)!important;line-height:16px!important;font-weight:500;color:var(--mut)}
main .mcard p.slg b{font-size:var(--fs-xs)!important;font-weight:600;color:var(--tx)}
main .blk:is(#mf,#peers) .sc.ds-card table tr>:last-child{padding-right:16px!important}
main .blk:is(#mf,#peers) .sc.ds-card table thead th{padding-top:9px!important;padding-bottom:9px!important;line-height:20px}

/* v7.3 data points (label/value): label 12/500/16 muted, 2px, value 14/600/20; 12px between rows */
main .blk :is(.tdv-g,.rts,.fg2,.facts,.pr,.dvs,.oi3,.fstats)>*>:is(span,.k):first-child{font-size:var(--fs-xs)!important;line-height:16px!important;font-weight:500!important;color:var(--mut)!important;margin:0!important}
main .blk :is(.tdv-g,.rts,.fg2,.facts,.pr,.dvs,.oi3,.fstats)>*>b{font-size:var(--fs-sm)!important;line-height:20px!important;font-weight:600!important;margin-top:2px!important}
main .blk :is(.tdv-g,.fg2,.facts,.fstats){row-gap:12px!important}
main .blk :is(.pr,.dpt)>*>span:first-child{display:block!important}
main .blk#financials .lgi .lgh{line-height:16px!important}
main .blk#financials .lgv{margin-top:2px;line-height:20px!important}
main .blk#financials .lgv b{font-size:var(--fs-sm)!important;font-weight:600!important;line-height:20px!important}
#p-technicals .sum .cnt span,main .sum .cnt span{font-size:var(--fs-xs)!important;font-weight:500!important;line-height:16px!important;color:var(--mut)}
#p-technicals .sum .cnt b,main .sum .cnt b{font-size:var(--fs-sm)!important;line-height:20px!important;font-weight:600!important}
main .blk .evm b{line-height:20px}main .blk .evm small{display:block!important;margin-top:0!important;line-height:16px}
main .blk .evr b{font-size:var(--fs-sm)!important;line-height:20px!important;font-weight:600!important}
main .blk .evd .evl{font-size:var(--fs-sm)!important;font-weight:600!important}
main .blk .fut b{line-height:20px!important}main .blk .fut small{line-height:16px;margin-top:2px}
main .blk .fg2>.fr>b,main .blk .fg2>.fr>b.num{font-size:var(--fs-sm)!important;line-height:20px!important;margin-top:2px!important}

/* v7.4 section eyebrow: grey, 11px */
main .blk[data-g]::before,main .tc2[data-g]::before{color:var(--mut)!important;opacity:1!important;font-size:11px!important;line-height:16px!important;font-weight:600!important;letter-spacing:.08em!important}

/* v7.5 F&O: four h2 blocks spaced like sections */
main .blk#fno-data>h2:first-of-type,main .blk#fno-data>.chainlink+h2{margin-top:0!important}
main .blk#fno-data>h2~h2,main .blk#fno-data>.row2{margin-top:var(--sp)!important;padding-top:0!important;border-top:0!important}
main .blk#fno-data>.fstats{margin-top:16px!important;padding-top:0!important;border-top:0!important}
/* v7.5 section eyebrows removed (no SEO value); data-g stays as an empty spacing hook */
main .blk[data-g]::before,main .tc2[data-g]::before{content:none!important;display:none!important}

/* v7.5 growth tiles (same as Returns) */
main .blk .rts.fgt{grid-template-columns:repeat(2,minmax(0,1fr))!important;border-top:0!important;padding-top:0!important}
@media (min-width:641px){main .blk .rts.fgt{grid-template-columns:repeat(4,minmax(0,1fr))!important}}

/* v7.5 All financials statement tabs = page underline tabs */
main .blk .af .aft{display:flex!important;gap:16px!important;padding:0!important;margin:0!important;background:none!important;border:0!important;border-radius:0!important;border-bottom:1px solid var(--line)!important;box-shadow:none!important;overflow-x:auto;scrollbar-width:none}
main .blk .af .aft::-webkit-scrollbar{display:none}
main .blk .af .aft button{flex:none!important;min-height:44px!important;height:auto!important;padding:0 2px!important;margin:0 0 -1px!important;background:none!important;border:0!important;border-bottom:2px solid transparent!important;border-radius:0!important;box-shadow:none!important;font-size:var(--fs-sm)!important;line-height:20px!important;font-weight:500!important;color:var(--tx2)!important;transform:none!important}
main .blk .af .aft button::after{content:none!important}
main .blk .af .aft button.on{background:none!important;box-shadow:none!important;color:var(--accent)!important;font-weight:600!important;border-bottom-color:var(--accent)!important}
@media (hover:hover){main .blk .af .aft button:not(.on):hover{color:var(--tx)!important}}
@media (min-width:641px){main .blk .af .aft{gap:32px!important}}

/* v7.5 All financials polish */
main .blk .af .afr,main .blk .af .afr .afl{color:var(--tx)!important}
main .blk .af .afr{min-height:44px!important}
main .blk .af .afh{font-weight:600!important;color:var(--mut)!important;padding-top:9px!important;padding-bottom:9px!important}
main .blk .af .afs2{text-transform:none!important;letter-spacing:0!important;font-size:var(--fs-xs)!important;font-weight:600!important;color:var(--mut)!important;padding:16px 0 4px!important}
main .blk .af .afs{font-size:var(--fs-md)!important;font-weight:600!important;line-height:24px!important}
main .blk .af :is(.aft5 i.n,.afch-b i.n){background:color-mix(in srgb,var(--tx) 45%,transparent)!important}
main .blk .af .afch-b em.neg{color:var(--tx)!important}
main .blk .af .afp span{font-size:var(--fs-sm)!important;font-weight:600!important}
/* Growth heading: same as Returns */
main .blk h3.fgh{margin-top:24px!important;margin-bottom:12px!important}
main .blk h3 small,main .blk h3.fgh small{font-size:var(--fs-xs)!important;font-weight:400!important;color:var(--mut)!important;margin-left:6px;letter-spacing:0}
main .blk .af .afr:not(.t) .afl{font-weight:400!important}
main .blk .af .afv{font-weight:600!important}

/* v7.6 selected chip in dark = subtle step above the track (mirrors light: white pill on #F6F6F6) */
:root{--chip-on:#fff;--chip-on-tx:#27272A;--chip-on-sh:0 0 2px rgba(0,0,0,.1)}
:root[data-theme="dark"]{--chip-on:#4A4A53;--chip-on-tx:#FFFFFF;--chip-on-sh:inset 0 0 0 1px rgba(255,255,255,.08),0 1px 2px rgba(0,0,0,.4)}
html:root[data-theme="dark"] :is(.tf button.on,.tf button.ct.on,.ctype button.on,.seg button.on,#shq .pill.on,.seclist a.on,.chips button.on,.chips a.on),
html:root[data-theme="dark"] :is(.tf button.on,.ctype button.on,.seg button.on,#shq .pill.on,.seclist a.on):hover{background:var(--chip-on)!important;color:var(--chip-on-tx)!important;box-shadow:var(--chip-on-sh)!important}

/* v7.6 market depth numbers 12/600 (dense 4-column grid) */
main .blk#depth .dpw table.dptbl tbody td,main .blk#depth .dpw table.dptbl tbody td *{font-size:var(--fs-xs)!important;line-height:20px!important}
main .blk#depth .dpw table.dptbl tbody td{height:37px}
main .blk#depth .dpw table.dptbl tfoot :is(th,td){font-size:var(--fs-xs)!important;line-height:20px!important}

/* v7.7 market depth card: balanced top/bottom, tighter middle */
main .blk#depth .dpbar{margin-bottom:8px!important}
main .blk#depth .dpw{margin-top:0!important}
main .blk#depth .dpw table.dptbl tfoot :is(th,td){padding-top:12px!important;padding-bottom:0!important;line-height:16px!important;height:auto!important;vertical-align:bottom}
/* heading -> content = 20px everywhere */
main .blk#fno-data>h2+:is(.oi3,.futs){margin-top:20px!important}
main .blk>h2+:is(.seg,.chips){margin-top:14px!important}

/* v7.8 CTA scale (smaller): primary 44/14/600; header 40/14/600 (search + theme match); card footer 44/14/600 */
html header .btn.btn-p .lg2{margin-left:.28em}
html header .btn.btn-p{gap:0!important;height:40px!important;min-height:40px!important;padding:0 14px!important;font-size:var(--fs-sm)!important;font-weight:600!important;line-height:20px!important}
html header :is(.search,.themebtn){height:40px!important;min-height:40px!important}
html header .themebtn{width:40px!important}
html header .search input{height:38px!important;min-height:0!important}
html :is(.howcta,.rc-f,.rcard,.mob) .btn.btn-p{height:44px!important;min-height:44px!important;padding:0 16px!important;font-size:var(--fs-sm)!important;font-weight:600!important;line-height:20px!important}
html .mob .btn.btn-p{min-width:128px;justify-content:center}
html .mob{padding-top:8px!important;padding-bottom:calc(8px + env(safe-area-inset-bottom,0px))!important}
html body .seemore,html main .blk:is(#mf,#peers) .seemore{min-height:44px!important;height:44px}

/* v7.8 links + icon buttons synced to the CTA scale */
#top .icons a::before,#top .icons button::before{top:2px!important;left:2px!important;width:40px!important;height:40px!important}
html :is(aside,.rcard) a.rl{display:inline-flex!important;align-items:center;min-height:44px!important;padding-top:0!important;padding-bottom:0!important;font-size:var(--fs-sm)!important;font-weight:600!important}
html .secpg{position:relative}
html .secpg::after{content:"";position:absolute;left:0;right:0;top:-6px;bottom:-6px}
main .seo a,main p.seo a{color:var(--accent)!important;text-decoration:none!important}
@media (hover:hover){main .seo a:hover{text-decoration:underline!important;text-underline-offset:3px}}

/* v7.10 Quick read: minimal, identical cards (label, value + period, one context line) */
main .blk .qr2{align-items:stretch}
main .blk .qr2 .qc{display:flex!important;flex-direction:column}
main .blk .qr2 .ql{display:block;font-size:var(--fs-xs)!important;line-height:16px!important;font-weight:500!important;color:var(--mut)!important;margin:0!important}
main .blk .qr2 .qc>b{display:block;margin-top:4px!important;font-size:var(--fs-lg)!important;line-height:24px!important;font-weight:600!important;letter-spacing:-.01em;color:var(--tx)}
main .blk .qr2 .qc>b small{margin-left:4px;font-size:var(--fs-xs)!important;font-weight:400!important;color:var(--mut)!important;letter-spacing:0}
main .blk .qr2 .qc p{margin:8px 0 0!important;font-size:var(--fs-sm)!important;line-height:20px!important;color:var(--tx2)!important}

/* v7.9 header price change: plain coloured text (sign carries direction), lighter than a pill */
#top .price .chg{background:none!important;box-shadow:none!important;padding:0!important;border-radius:0!important;height:auto!important;font-size:var(--fs-sm)!important;font-weight:500!important;line-height:20px!important;margin-left:-2px}
#top .price .chg::before,#top .price .chg::after{display:none!important;content:none!important}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}*{transition:none!important}}
'''

JS=r'''
(function () {
  if (window._tnY != null) window.scrollTo({ top: window._tnY, behavior: 'instant' });
  var DATA = __DATA__, LTP = __LTP__, PREV = __PREV__, ASOF = __ASOF__, DLY = __DLY__, FINS = __FINS__, AFD = __AFD__, SH = __SH__, SHC = __SHC__, MON = __MON__, STOCKS = __STOCKS__;
  var fmt = function (v, d) { return v.toLocaleString('en-IN', { minimumFractionDigits: d == null ? 2 : d, maximumFractionDigits: d == null ? 2 : d }); };
  var root = document.documentElement, NOEL = document.createElement('div'), $ = function (id) { return document.getElementById(id) || NOEL; };
  function lab(t, p) {
    var d = t.slice(0, 10).split('-'), tm = t.slice(11), h = +tm.slice(0, 2), m = tm.slice(3, 5);
    var ds = d[2] + ' ' + MON[+d[1] - 1] + ' ' + d[0], ts = (h % 12 || 12) + ':' + m + ' ' + (h >= 12 ? 'PM' : 'AM');
    return p === '1D' ? ts : tm === '05:30' ? ds : ds + ', ' + ts;
  }
  function seriesFor(k) {
    if (k === '6M' || k === '5Y') {
      var src = DATA[k === '6M' ? '1Y' : 'ALL'], n = new Date(2026, 11, 4); n.setMonth(n.getMonth() - (k === '6M' ? 6 : 60));
      var cut = n.getFullYear() + '-' + ('0' + (n.getMonth() + 1)).slice(-2) + '-' + ('0' + n.getDate()).slice(-2);
      var c = src.c.filter(function (r) { return r[0] >= cut; });
      return { base: c[0][1], c: c };
    }
    return DATA[k];
  }
  /* ---------- chart ---------- */
  var svg = $('chart'), tip = $('tip'), cur = '1D', mode = 'line', S = seriesFor('1D'), idx = -1, XS = [], VIEW0 = null;
  var RM = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  var shown = null, twf = 0, twt = 0, lastChg = '', LTPDUR = 380, TN = document.documentElement.classList.contains('tabnav'), firstDraw = !TN;
  function showLtp(v, smooth) {
    var from = shown; shown = v;
    if (RM || !smooth || from === null || Math.abs(v - from) < 0.005) { ltpEl.textContent = '₹' + fmt(v); return; }
    cancelAnimationFrame(twf); clearTimeout(twt); var t0 = performance.now(), dur = LTPDUR; twt = setTimeout(function () { ltpEl.textContent = '₹' + fmt(v); }, dur + 120);
    (function step(t) { var k = Math.max(0, Math.min(1, (t - t0) / dur)), e = 1 - Math.pow(1 - k, 3); ltpEl.textContent = '₹' + fmt(k < 1 ? from + (v - from) * e : v); if (k < 1) twf = requestAnimationFrame(step); })(t0);
    ltpEl.classList.remove('fu', 'fd'); void ltpEl.offsetWidth; ltpEl.classList.add(v > from ? 'fu' : 'fd');
  }
  var ltpEl = $('ltp'), chgEl = $('chg'), perEl = $('per'), hint = $('hint'), mp = $('mp');
  var chgNow = null, chgT = 0, chgTm = 0;
  function chgTxt(d, p) { return (d >= 0 ? '+' : '-') + fmt(Math.abs(d)) + ' (' + fmt(Math.abs(p)) + '%)'; }
  function showChg(d, p, smooth) {
    var from = chgNow; chgNow = [d, p];
    if (RM || !smooth || !from || (Math.abs(d - from[0]) < 0.005 && Math.abs(p - from[1]) < 0.0005)) { chgEl.textContent = chgTxt(d, p); return; }
    cancelAnimationFrame(chgT); clearTimeout(chgTm); var t0 = performance.now(), dur = LTPDUR;
    chgTm = setTimeout(function () { chgEl.textContent = chgTxt(d, p); }, dur + 120);
    (function step(t) { var k = Math.max(0, Math.min(1, (t - t0) / dur)), e = 1 - Math.pow(1 - k, 3); chgEl.textContent = k < 1 ? chgTxt(from[0] + (d - from[0]) * e, from[1] + (p - from[1]) * e) : chgTxt(d, p); if (k < 1) chgT = requestAnimationFrame(step); })(t0);
  }
  function setPrice(v, label) {
    var d = v - S.base, p = d / S.base * 100, up = d >= 0;
    if (label) { cancelAnimationFrame(twf); clearTimeout(twt); cancelAnimationFrame(chgT); clearTimeout(chgTm); }
    showLtp(v, !label); mp.textContent = '₹' + fmt(v); if (typeof syncMini === 'function') syncMini(v);
    showChg(d, p, !label);
    chgEl.className = 'chg num ' + (up ? 'pos' : 'neg'); perEl.textContent = cur === 'ALL' ? 'All' : cur;
    if (label) hint.textContent = label; else hint.innerHTML = '<i class="dot"></i>' + DLY;
  }
  function minutes(t) { return +t.slice(11, 13) * 60 + +t.slice(14, 16); }
  function cmpct(v) { return v >= 1e7 ? (v / 1e7).toFixed(2) + 'Cr' : v >= 1e5 ? (v / 1e5).toFixed(2) + 'L' : v >= 1e3 ? (v / 1e3).toFixed(1) + 'K' : String(v); }
  function agg(pts, n) {
    if (pts.length <= n) return pts;
    var g = Math.ceil(pts.length / n), out = [], i, s;
    for (i = 0; i < pts.length; i += g) {
      s = pts.slice(i, i + g);
      out.push([s[0][0], s[0][1], Math.max.apply(null, s.map(function (x) { return x[2]; })), Math.min.apply(null, s.map(function (x) { return x[3]; })), s[s.length - 1][4], s.reduce(function (a, x) { return a + (x[5] || 0); }, 0)]);
    }
    return out;
  }
  function axl(t, p) {
    var d = t.slice(0, 10).split('-');
    return p === '3Y' || p === '5Y' || p === 'ALL' ? MON[+d[1] - 1] + " '" + d[0].slice(2) : +d[2] + ' ' + MON[+d[1] - 1];
  }
  var VIEW = S.c, GEO = {}, YR = {}, chOver = false;
  function draw(an) {
    an = an === true && !RM;
    var W = svg.clientWidth || 600, H = svg.clientHeight || 300, cs = getComputedStyle(root), candle = mode === 'candle';
    var UP = cs.getPropertyValue('--gfx-up').trim(), DN = cs.getPropertyValue('--gfx-dn').trim();
    var padL = 0, padR = 52, padT = 18, padB = 28, volH = candle ? Math.round(H * 0.16) : 0, gap = volH ? 10 : 0;
    var plotW = W - padL - padR, plotB = H - padB - volH - gap;
    var view = VIEW = candle ? agg(S.c, Math.max(20, Math.min(110, Math.floor(plotW / 8)))) : S.c;
    var hi = Math.max.apply(null, view.map(function (p) { return candle ? p[2] : p[4]; }).concat(S.base)), lo = Math.min.apply(null, view.map(function (p) { return candle ? p[3] : p[4]; }).concat(S.base));
    var yk = cur + '|' + mode + '|' + curEx; if (YR.k === yk) { hi = Math.max(hi, YR.hi); lo = Math.min(lo, YR.lo); } else YR = { k: yk }; YR.hi = hi; YR.lo = lo;
    var pd = (hi - lo) * 0.08 || 1; hi += pd; lo -= pd * 2.2;
    var Y = function (v) { return padT + (hi - v) / (hi - lo) * (plotB - padT); };
    var n = view.length;
    var XS2 = view.map(function (p, i) { return cur === '1D' ? padL + (minutes(p[0]) - 555) / 375 * plotW : candle ? padL + (i + 0.5) / n * plotW : padL + i / Math.max(1, n - 1) * plotW; });
    XS = XS2;
    var out = '', st = nice(hi - lo), t0 = Math.ceil(lo / st) * st, v, dec = st < 1 ? 2 : st < 10 ? 1 : 0;
    for (v = t0; v <= hi; v += st) out += '<line x1="' + padL + '" x2="' + (W - padR) + '" y1="' + Y(v) + '" y2="' + Y(v) + '" class="gl2"/><text x="' + (W - 4) + '" y="' + (Y(v) + 4) + '" text-anchor="end" class="ax">' + fmt(v, dec) + '</text>';
    /* x axis */
    var xt = [];
    if (cur === '1D') { xt = (plotW < 380 ? [[555, '9:15 AM', 'start'], [735, '12:15 PM', 'middle'], [930, '3:30 PM', 'end']] : [[555, '9:15 AM', 'start'], [645, '10:45 AM', 'middle'], [735, '12:15 PM', 'middle'], [825, '1:45 PM', 'middle'], [930, '3:30 PM', 'end']]).map(function (a) { return [padL + (a[0] - 555) / 375 * plotW, a[1], a[2]]; }); }
    else { [0, 1 / 3, 2 / 3, 1].forEach(function (f, k) { var i = Math.min(n - 1, Math.round(f * (n - 1))); xt.push([XS2[i], axl(view[i][0], cur), k === 0 ? 'start' : k === 3 ? 'end' : 'middle']); }); }
    xt.forEach(function (a) { out += '<text x="' + a[0] + '" y="' + (H - 6) + '" text-anchor="' + a[2] + '" class="ax">' + a[1] + '</text>'; });
    /* baseline */
    out += '<line x1="' + padL + '" x2="' + (W - padR) + '" y1="' + Y(S.base) + '" y2="' + Y(S.base) + '" class="bl" stroke-dasharray="3 4"/>';
    var bllS = (cur === '1D' ? 'Prev close ' : 'Start ') + fmt(S.base), bllW = bllS.length * 6.9 + 8, by = Y(S.base), bestC = -1, bx = padL + 2, bAnc = 'start', bdy = -5;
    [['end', -5], ['end', 13], ['start', -5], ['start', 13]].forEach(function (c) {
      var x1 = c[0] === 'end' ? W - padR - 4 - bllW : padL + 2, x2 = x1 + bllW, ty = by + (c[1] < 0 ? -15 : 3), cl = 999;
      view.forEach(function (p, i) { var px = XS2[i]; if (px >= x1 - 16 && px <= x2 + 16) { var py = Y(candle ? p[3] : p[4]), py2 = Y(candle ? p[2] : p[4]); var lo2 = Math.min(py, py2), hi2 = Math.max(py, py2); var dst = (ty + 12 < lo2) ? lo2 - (ty + 12) : (ty > hi2) ? ty - hi2 : 0; cl = Math.min(cl, dst); } });
      if (cl > bestC + 0.5) { bestC = cl; bx = c[0] === 'end' ? W - padR - 4 : padL + 2; bAnc = c[0]; bdy = c[1]; }
    });
    var bllTxt = '<text x="' + bx + '" y="' + (by + bdy) + '" text-anchor="' + bAnc + '" class="ax bll">' + bllS + '</text>';
    if (!candle) {
      var up = view[n - 1][4] >= S.base, col = up ? UP : DN, dd = view.map(function (p, i) { return (i ? 'L' : 'M') + XS2[i].toFixed(1) + ' ' + Y(p[4]).toFixed(1); }).join(''), x0 = XS2[0];
      if (cur === '1D' && (x0 > padL + 0.5 || Math.abs(view[0][4] - S.base) > 0.005)) { dd = 'M' + padL + ' ' + Y(S.base).toFixed(1) + 'L' + dd.slice(1); x0 = padL; }
      out += '<defs><pattern id="dp" width="4" height="4" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.05" fill="' + col + '"/></pattern><linearGradient id="gm" gradientUnits="userSpaceOnUse" x1="0" y1="' + padT + '" x2="0" y2="' + plotB + '"><stop offset="0" stop-color="#fff" stop-opacity=".5"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient><mask id="mk" maskUnits="userSpaceOnUse" x="0" y="0" width="' + W + '" height="' + H + '"><rect x="0" y="0" width="' + W + '" height="' + H + '" fill="url(#gm)"/></mask></defs><path d="' + dd + 'L' + XS2[n - 1] + ' ' + plotB + 'L' + x0 + ' ' + plotB + 'Z" class="ar" fill="url(#dp)" mask="url(#mk)" stroke="none"/>';
      out += '<path d="' + dd + '" class="ln" pathLength="1" fill="none" stroke="' + col + '" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round"/>';
      var mi = 0, ni = 0; view.forEach(function (p, i) { if (p[4] > view[mi][4]) mi = i; if (p[4] < view[ni][4]) ni = i; });
      [[mi, 'High'], [ni, 'Low']].forEach(function (a) { var p = view[a[0]], x = XS2[a[0]], y = Y(p[4]), anc = x > W - padR - 90 ? 'end' : x < 90 ? 'start' : 'middle', dx = anc === 'end' ? -8 : anc === 'start' ? 8 : 0, dy = a[1] === 'High' ? -10 : 17; out += '<circle cx="' + x + '" cy="' + y + '" r="3" class="pin"/><text x="' + (x + dx) + '" y="' + (y + dy) + '" text-anchor="' + anc + '" class="ax pl">' + a[1] + ' ₹' + fmt(p[4]) + '</text>'; });
      out += '<circle class="ed" cx="' + XS2[n - 1] + '" cy="' + Y(view[n - 1][4]) + '" r="4" fill="' + col + '" stroke="none"/><circle class="ed ed2" cx="' + XS2[n - 1] + '" cy="' + Y(view[n - 1][4]) + '" r="8" fill="' + col + '" fill-opacity=".2" stroke="none"/>';
    } else {
      var cw = Math.max(3, Math.min(14, plotW / n * 0.64)), vmx = Math.max.apply(null, view.map(function (p) { return p[5] || 0; })) || 1;
      view.forEach(function (p, i) {
        var c = p[4] >= p[1] ? UP : DN, x = XS2[i], yo = Y(p[1]), yc = Y(p[4]), bh = Math.max(1.5, Math.abs(yc - yo));
        var dly = ' style="--d:' + Math.min(i * 7, 700) + 'ms"'; out += '<line class="cn"' + dly + ' x1="' + x + '" x2="' + x + '" y1="' + Y(p[2]) + '" y2="' + Y(p[3]) + '" stroke="' + c + '" stroke-width="1.4" stroke-linecap="round"/><rect class="cn"' + dly + ' x="' + (x - cw / 2) + '" y="' + Math.min(yo, yc) + '" width="' + cw + '" height="' + bh + '" rx="1.2" fill="' + c + '" stroke="none"/>';
        if (volH) { var vh = (p[5] || 0) / vmx * volH; out += '<rect class="cn"' + dly + ' x="' + (x - cw / 2) + '" y="' + (H - padB - vh) + '" width="' + cw + '" height="' + vh + '" rx="1" fill="' + c + '" fill-opacity=".38" stroke="none"/>'; }
      });
      if (volH) out += '<text x="' + padL + '" y="' + (H - padB - volH - 2) + '" class="ax">Volume</text>';
    }
    out += '<rect id="dm" class="dm" x="0" y="0" width="0" height="' + (plotB + 1) + '" style="display:none"/><line id="vl" y1="' + padT + '" y2="' + (H - padB) + '" class="vl" stroke-dasharray="3 3" style="display:none"/><line id="hl" x1="' + padL + '" x2="' + (W - padR) + '" class="vl" stroke-dasharray="3 3" style="display:none"/><circle id="dot" r="5" class="dt" stroke-width="2.5" style="display:none"/>';
    out += '<g id="hy" style="display:none"><rect x="' + (W - padR + 2) + '" width="' + (padR - 4) + '" height="20" rx="5" class="chip2"/><text x="' + (W - padR / 2) + '" text-anchor="middle" class="chipt"></text></g>';
    svg.setAttribute('viewBox', '0 0 ' + W + ' ' + H); svg.classList.toggle('anim', an); svg.classList.toggle('first', an && firstDraw); firstDraw = false; svg.innerHTML = out + bllTxt;
    GEO = { plotB: plotB, Y: Y, W: W, H: H, padR: padR, padB: padB, UP: UP, DN: DN, cw: candle ? Math.max(3, Math.min(14, plotW / n * 0.64)) : 0 };
    if (idx >= 0 && VIEW[idx] && typeof show === 'function') show(idx);
  }
  function show(i) {
    i = Math.max(0, Math.min(VIEW.length - 1, i)); idx = i;
    var p = VIEW[i], px = XS[i], y = GEO.Y(p[4]), vl = svg.querySelector('#vl'), hl = svg.querySelector('#hl'), dot = svg.querySelector('#dot'), hy = svg.querySelector('#hy'), cd = mode === 'candle';
    vl.setAttribute('x1', px); vl.setAttribute('x2', px); vl.style.display = ''; if (cd) { vl.setAttribute('stroke-width', GEO.cw + 6); vl.style.opacity = '.1'; vl.setAttribute('stroke-dasharray', 'none'); } else { vl.setAttribute('stroke-width', 1); vl.style.opacity = ''; vl.setAttribute('stroke-dasharray', '3 3'); }
    var dm = svg.querySelector('#dm'); svg.classList.add('hv');
    hl.setAttribute('y1', y); hl.setAttribute('y2', y); hl.style.display = cd ? '' : 'none';
    if (!cd) { vl.setAttribute('stroke-dasharray', 'none'); vl.setAttribute('y1', 0); vl.style.opacity = '.55'; dm.setAttribute('x', px); dm.setAttribute('width', Math.max(0, GEO.W - GEO.padR - px)); dm.style.display = ''; } else dm.style.display = 'none';
    if (!cd) { dot.setAttribute('cx', px); dot.setAttribute('cy', y); dot.style.display = ''; var c0 = getComputedStyle(root); dot.setAttribute('fill', (p[4] >= S.base ? GEO.UP : GEO.DN)); } else dot.style.display = 'none';
    hy.style.display = cd ? '' : 'none'; hy.querySelector('rect').setAttribute('y', y - 10); hy.querySelector('text').setAttribute('y', y + 4); hy.querySelector('text').textContent = fmt(p[4], 2);
    var l = lab(p[0], cur); tip.style.display = 'block'; tip.textContent = l;
    var half = tip.offsetWidth / 2 + 4; tip.style.left = Math.max(half, Math.min(GEO.W - GEO.padR - half, px)) + 'px';
    var info = cd ? 'O ' + fmt(p[1]) + '   H ' + fmt(p[2]) + '   L ' + fmt(p[3]) + '   C ' + fmt(p[4]) + (p[5] ? '   Vol ' + cmpct(p[5]) : '') : l + '  ·  ₹' + fmt(p[4]);
    setPrice(p[4], info);
  }
  function at(e) {
    var r = svg.getBoundingClientRect(), x = (e.touches ? e.touches[0].clientX : e.clientX) - r.left, best = 0, bd = 1e9;
    for (var i = 0; i < XS.length; i++) { var dd = Math.abs(XS[i] - x); if (dd < bd) { bd = dd; best = i; } }
    show(best);
  }
  function leave() { idx = -1; svg.classList.remove('hv'); tip.style.display = 'none'; ['#vl', '#hl', '#dot', '#hy', '#dm'].forEach(function (q) { var el = svg.querySelector(q); if (el) el.style.display = 'none'; }); setPrice(LTP); }
  svg.addEventListener('pointerenter', function () { chOver = true; }); svg.addEventListener('pointerleave', function () { chOver = false; if (typeof chartStale !== 'undefined' && chartStale) { chartStale = false; draw(false); } });
  svg.addEventListener('pointermove', at); svg.addEventListener('pointerleave', leave);
  svg.addEventListener('touchmove', at, { passive: true }); svg.addEventListener('touchend', leave);
  svg.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowLeft') { show((idx < 0 ? VIEW.length - 1 : idx) - 1); e.preventDefault(); }
    else if (e.key === 'ArrowRight') { show((idx < 0 ? VIEW.length - 1 : idx) + 1); e.preventDefault(); }
    else if (e.key === 'Escape') leave();
  });
  svg.addEventListener('blur', leave);
  document.querySelectorAll('#tf button[data-p]').forEach(function (b) {
    b.addEventListener('click', function () {
      document.querySelectorAll('#tf button[data-p]').forEach(function (x) { x.classList.remove('on'); x.setAttribute('aria-pressed', 'false'); });
      b.classList.add('on'); b.setAttribute('aria-pressed', 'true'); cur = b.dataset.p; S = seriesFor(cur); idx = -1; tip.style.display = 'none'; swapDraw(); setPrice(LTP); $('live').textContent = 'Chart range ' + b.textContent + ': ' + ltpEl.textContent + ', ' + chgEl.textContent;
    });
  });
  function setMode(m) { if (m === mode) return; mode = m; $('cline').classList.toggle('on', m === 'line'); $('cline').setAttribute('aria-pressed', String(m === 'line')); $('ccandle').classList.toggle('on', m === 'candle'); $('ccandle').setAttribute('aria-pressed', String(m === 'candle')); svg.setAttribute('aria-label', 'Reliance Industries share price ' + (m === 'candle' ? 'candlestick' : 'line') + ' chart'); idx = -1; draw(true); setPrice(LTP); }
  $('cline').addEventListener('click', function () { setMode('line'); });
  $('ccandle').addEventListener('click', function () { setMode('candle'); });
  document.querySelectorAll('#ctype button').forEach(function (b) { b.addEventListener('click', function () { document.querySelectorAll('#ctype button').forEach(function (x) { x.classList.remove('on'); x.setAttribute('aria-pressed', 'false'); }); b.classList.add('on'); b.setAttribute('aria-pressed', 'true'); mode = b.dataset.ty; svg.setAttribute('aria-label', 'Reliance Industries share price ' + (mode === 'candle' ? 'candlestick' : 'line') + ' chart'); idx = -1; draw(true); setPrice(LTP); }); });
  var rt; window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(function () { draw(); setPrice(LTP); renderFin(); }, 80); });
  /* ---------- financial chart ---------- */
  var fmode = FINS.q ? 'q' : 'y', finSel = FINS[fmode].l.length - 1, show_rev = true, show_pro = true;
  document.querySelectorAll('#fmode button:not([disabled])').forEach(function (b) { b.addEventListener('click', function () { document.querySelectorAll('#fmode button:not([disabled])').forEach(function (x) { x.classList.remove('on'); x.setAttribute('aria-pressed', 'false'); }); b.classList.add('on'); b.setAttribute('aria-pressed', 'true'); fmode = b.dataset.m; finSel = FINS[fmode].l.length - 1; var g = document.querySelector('.fgrow'); if (g) g.hidden = fmode === 'q'; renderFin(true); }); });
  function nice(mx) { var raw = mx / 4, p = Math.pow(10, Math.floor(Math.log10(raw))), f = raw / p; return (f <= 1 ? 1 : f <= 2 ? 2 : f <= 2.5 ? 2.5 : f <= 5 ? 5 : 10) * p; }
  function renderFin(a) {
    var box = $('fplot'); if (!box || !box.offsetParent) return;
    var FD = FINS[fmode], vals = (show_rev ? FD.rev : []).concat(show_pro ? FD.profit : []), mx = Math.max.apply(null, vals), st = nice(mx), top = st * 4, Hh = box.clientHeight - 24, g = '', i;
    for (i = 0; i <= 4; i++) g += '<div class="gl" style="bottom:' + (24 + i * Hh / 4) + 'px"><span class="num">' + (i === 0 ? '0' : i * st >= 1e5 ? (i * st / 1e5) + 'L' : (i * st / 1e3) + 'k') + '</span></div>';
    var cols = FD.l.map(function (l, k) {
      return '<button type="button" data-tip="' + l + ' · Revenue ₹' + fmt(FD.rev[k], 0) + ' Cr · Profit ₹' + fmt(FD.profit[k], 0) + ' Cr" class="fc' + (k === finSel ? ' sel' : '') + (show_rev && show_pro ? '' : ' one') + '" data-k="' + k + '" title="' + l + ': revenue ₹' + fmt(FD.rev[k], 0) + ' Cr, profit ₹' + fmt(FD.profit[k], 0) + ' Cr" aria-label="' + l + ' revenue ' + fmt(FD.rev[k], 0) + ' crore, profit ' + fmt(FD.profit[k], 0) + ' crore">' +
        (show_rev ? '<i style="height:' + Math.max(2, FD.rev[k] / top * Hh) + 'px"></i>' : '') + (show_pro ? '<i class="pf" style="height:' + Math.max(2, FD.profit[k] / top * Hh) + 'px"></i>' : '') + '<span>' + l + '</span></button>';
    }).join('');
    box.innerHTML = g + '<div class="fcols">' + cols + '</div>'; box.classList.toggle('anim', !!a && !RM); box.querySelectorAll('.fc').forEach(function (c, q) { c.style.setProperty('--i', q); });
    box.querySelectorAll('.fc').forEach(function (b) { b.addEventListener('click', function () { finSel = Math.min(+b.dataset.k, FINS[fmode].l.length - 1); renderFin(); }); });
    var k = finSel, gr = function (a) { return k >= (fmode === 'q' ? 4 : 1) ? (a[k] / a[k - (fmode === 'q' ? 4 : 1)] - 1) * 100 : null; };
    function leg(n, a) { var q = gr(a); return '<b class="num">₹' + (a[k] >= 1e5 ? (a[k] / 1e5).toFixed(2) + 'L Cr' : fmt(a[k], 0) + ' Cr') + '</b>' + (q === null ? '' : '<em class="num ' + (q >= 0 ? 'pos' : 'neg') + '">' + (q >= 0 ? '+' : '') + q.toFixed(2) + '%</em>'); }
    $('fper').textContent = FD.l[k] + ' · ₹ Cr · L = lakh Cr';
    $('lv1').innerHTML = leg('rev', FD.rev); $('lv2').innerHTML = leg('pro', FD.profit); if (a && typeof countUp === 'function') { $('lv1').querySelectorAll('b').forEach(function (b) { countUp(b, 0); }); $('lv2').querySelectorAll('b').forEach(function (b) { countUp(b, 120); }); } $('lv3').innerHTML = '<b class="num">' + (FD.profit[k] / FD.rev[k] * 100).toFixed(1) + '%</b>';
  }
  $('lg1').addEventListener('click', function () { if (show_rev && !show_pro) return; show_rev = !show_rev; this.classList.toggle('on', show_rev); this.setAttribute('aria-pressed', String(show_rev)); renderFin(true); });
  $('lg2').addEventListener('click', function () { if (show_pro && !show_rev) return; show_pro = !show_pro; this.classList.toggle('on', show_pro); this.setAttribute('aria-pressed', String(show_pro)); renderFin(true); });
  

  /* ---------- all financials panel (P&L / Balance sheet / Cash flow) ---------- */
  (function () {
    var root = $('af'); if (!root) return;
    var TABS = [['pl', 'Profit and loss'], ['bs', 'Balance sheet'], ['cf', 'Cash flow']], tab = 'pl', mode = 'y', pi = AFD.y.l.length - 1, open = {};
    function ds() { return mode === 'q' && AFD.q ? AFD.q : AFD.y; }
    function f0(v) { return v == null ? '–' : (v < 0 ? '-' : '') + Math.abs(Math.round(v)).toLocaleString('en-IN'); }
    function fv(r, v) { return v == null ? '–' : r.u === '%' ? v.toFixed(1) + '%' : r.u === 'd' ? '₹' + v.toFixed(2) : f0(v); }
    function trend(vals) {
      var a = vals.filter(function (x) { return x != null; }), mx = Math.max.apply(null, a.map(Math.abs)) || 1;
      return '<span class="aft5" aria-hidden="true">' + vals.map(function (v, i) { var h = Math.max(4, Math.round(Math.abs(v || 0) / mx * 20)); return '<i class="' + (i === vals.length - 1 ? 'l' : '') + (v < 0 ? ' n' : '') + '" style="height:' + h + 'px"></i>'; }).join('') + '</span>';
    }
    function chart(r, labs, sl) {
      var vals = r.v.slice(sl[0], sl[1] + 1), lb = labs.slice(sl[0], sl[1] + 1), mx = Math.max.apply(null, vals.map(Math.abs)) || 1;
      return '<div class="afch"><div class="afch-h"><b>Trend</b><span>All values in ₹ Cr</span></div><div class="afch-b">' + vals.map(function (v, i) {
        return '<div><em class="num' + (v < 0 ? ' neg' : '') + '">' + fv(r, v) + '</em><i class="' + (v < 0 ? 'n' : '') + '" style="height:' + Math.max(6, Math.round(Math.abs(v) / mx * 88)) + 'px"></i></div>';
      }).join('') + '</div><div class="afch-x">' + lb.map(function (l) { return '<span>' + l + '</span>'; }).join('') + '</div></div>';
    }
    function row(r, labs, sl, key) {
      var vals = r.v.slice(sl[0], sl[1] + 1), v = r.v[pi], x = r.x, on = open[key];
      var inner = '<span class="afl">' + r.n + (x ? '<svg class="afp1" viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><circle cx="8" cy="8" r="7" fill="none" stroke="currentColor" stroke-width="1.4"/><path d="M5 8h6" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/>' + (on ? '' : '<path d="M8 5v6" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/>') + '</svg>' : '') + '</span>' + trend(vals) + '<b class="num afv">' + fv(r, v) + '</b>';
      return x ? '<button type="button" class="afr x' + (r.t ? ' t' : '') + '" data-k="' + key + '" aria-expanded="' + !!on + '">' + inner + '</button>' + (on ? chart(r, labs, sl) : '') : '<div class="afr' + (r.t ? ' t' : '') + '">' + inner + '</div>';
    }
    function render() {
      var d = ds(), labs = d.l, n = labs.length, sl, rows = d[tab] || (mode === 'q' ? AFD.y[tab] : []), ratio = tab === 'pl' ? d.ratio : null;
      if (pi > n - 1) pi = n - 1; sl = [Math.max(0, pi - 4), pi];
      var qOK = !!AFD.q && tab === 'pl';
      var h = '<div class="aft" role="tablist" aria-label="Statement">' + TABS.map(function (t) { return '<button type="button" role="tab" class="' + (t[0] === tab ? 'on' : '') + '" aria-selected="' + (t[0] === tab) + '" data-t="' + t[0] + '" id="aft-' + t[0] + '" aria-controls="afb" tabindex="' + (t[0] === tab ? 0 : -1) + '">' + t[1] + '</button>'; }).join('') + '</div>';
      h += '<div class="afc">';
      h += '<div class="afp" role="group" aria-label="Period"><button type="button" data-s="-1" aria-label="Previous period"' + (pi === 0 ? ' disabled' : '') + '><svg viewBox="0 0 16 16" width="16" height="16"><path d="M10 3 5 8l5 5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg></button><span aria-live="polite">' + labs[pi] + '</span><button type="button" data-s="1" aria-label="Next period"' + (pi === n - 1 ? ' disabled' : '') + '><svg viewBox="0 0 16 16" width="16" height="16"><path d="m6 3 5 5-5 5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg></button></div></div>';
      h += '<div class="afh"><span>Particulars</span><span>Trend</span><span>₹ Cr</span></div><div class="afb" id="afb" role="tabpanel" aria-labelledby="aft-' + tab + '">';
      h += (rows.length ? rows : AFD.y[tab]).map(function (r, i) { return r.h ? '<div class="afs2">' + r.h + '</div>' : row(r, labs, sl, tab + mode + i); }).join('') + '</div>';
      if (ratio) { h += '<div class="afs">Financial ratios</div><div class="afb">' + ratio.map(function (r, i) { return row(r, labs, sl, 'r' + mode + i); }).join('') + '</div>'; }
      root.innerHTML = h;
    }
    root.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b || b.disabled) return;
      if (b.dataset.t) { tab = b.dataset.t; if (tab !== 'pl') { mode = 'y'; pi = AFD.y.l.length - 1; } }
      else if (b.dataset.m) { mode = b.dataset.m; pi = ds().l.length - 1; }
      else if (b.dataset.s) pi = Math.max(0, Math.min(ds().l.length - 1, pi + +b.dataset.s));
      else if (b.dataset.k) open[b.dataset.k] = !open[b.dataset.k];
      else return;
      render();
      var f = b.dataset.k && e.detail === 0 ? root.querySelector('[data-k="' + b.dataset.k + '"]') : null; if (f) f.focus();
    });
    root.addEventListener('keydown', function (e) {
      var t = e.target.closest('[role=tab]'); if (!t || (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft')) return;
      var i = TABS.findIndex(function (x) { return x[0] === tab; }); i = (i + (e.key === 'ArrowRight' ? 1 : TABS.length - 1)) % TABS.length;
      tab = TABS[i][0]; if (tab !== 'pl') { mode = 'y'; pi = AFD.y.l.length - 1; } render(); root.querySelector('#aft-' + tab).focus(); e.preventDefault();
    });
    render();
  })();
  /* ---------- about / shareholding / see more ---------- */
  var ab = $('abt'), more = $('abmore'); if (more) more.addEventListener('click', function () { var c = ab.classList.toggle('clamp'); more.textContent = c ? 'Read more' : 'Show less'; });
  function sh(i, a) {
    var cu = SH[i].h, pv = SH[i + 1] ? SH[i + 1].h : null, nm = function (n) { return n.replace('Indian Promoters and Groups', 'Promoters').replace('Domestic Institutions', 'DII').replace('Foreign Institutions', 'FII').replace('Non-Promoter Non-Institutions', 'Public'); };
    var R = 14.5, off = 0, parts = '', SW = 7;
    cu.forEach(function (r, k) { if (!(r[1] > 0)) return; var len = Math.max(0, r[1] - 0.9); parts += '<circle class="dsl" cx="18" cy="18" r="' + R + '" fill="none" stroke="' + SHC[k] + '" stroke-width="' + SW + '" stroke-linecap="butt" data-d="' + len.toFixed(2) + ' ' + (100 - len).toFixed(2) + '" data-k="' + k + '" data-n="' + nm(r[0]) + '" data-p="' + r[1].toFixed(2) + '" style="stroke-dasharray:0 100;stroke-dashoffset:' + (-off).toFixed(2) + ';transition-delay:' + (k * 70) + 'ms" transform="rotate(-90 18 18)"><title>' + nm(r[0]) + ' ' + r[1].toFixed(2) + '%</title></circle>'; off += r[1]; });
    var top = cu.reduce(function (m, r, k) { return r[1] > cu[m][1] ? k : m; }, 0);
    var donut = '<div class="shd" data-def-n="' + nm(cu[top][0]) + '" data-def-p="' + cu[top][1].toFixed(1) + '"><svg viewBox="0 0 36 36" role="img" aria-label="Shareholding pie chart"><circle cx="18" cy="18" r="' + R + '" fill="none" stroke="var(--surf)" stroke-width="' + SW + '"/>' + parts + '</svg><div class="shdc"><b class="num">' + cu[top][1].toFixed(1) + '%</b><span>' + nm(cu[top][0]) + '</span></div></div>';
    var stack = '';
    var shn = $('shn'); if (shn) shn.textContent = 'Quarter ended ' + SH[i].q + ' · Data as per latest exchange filings.';
    $('shl').innerHTML = donut + '<div class="shrows">' + cu.map(function (r, k) {
      if (!(r[1] > 0)) return '';
      var d = pv ? r[1] - pv[k][1] : 0, c = !pv ? '<em></em>' : d > 0.004 ? '<em class="pos">▲ ' + d.toFixed(2) + '%</em>' : d < -0.004 ? '<em class="neg">▼ ' + Math.abs(d).toFixed(2) + '%</em>' : '<em class="neu" title="No change since last quarter">0.00%</em>';
      return '<div class="shr" data-k="' + k + '"><span><i class="d" style="background:' + SHC[k] + '"></i>' + nm(r[0]) + '</span><span class="shb"><i style="width:' + r[1] + '%;background:' + SHC[k] + '"></i></span><b class="num">' + r[1].toFixed(2) + '%</b>' + c + '</div>';
    }).join('') + '</div>';
    shLink(); if (shRev) requestAnimationFrame(shGrow);
  }
  var shRev = false;
  function shGrow() { document.querySelectorAll('#shl .dsl').forEach(function (c) { c.style.strokeDasharray = c.dataset.d; }); }
  function shLink() {
    var box = $('shl'), d = box.querySelector('.shd'); if (!d) return; var cb = d.querySelector('.shdc b'), cs = d.querySelector('.shdc span');
    function focus(k) { box.classList.toggle('hl', k !== null); box.querySelectorAll('.dsl').forEach(function (c) { c.classList.toggle('on', c.dataset.k === k); }); box.querySelectorAll('.shr').forEach(function (r) { r.classList.toggle('on', r.dataset.k === k); });
      if (k === null) { cb.textContent = d.dataset.defP + '%'; cs.textContent = d.dataset.defN; } else { var c = box.querySelector('.dsl[data-k="' + k + '"]'); cb.textContent = parseFloat(c.dataset.p).toFixed(1) + '%'; cs.textContent = c.dataset.n; } }
    box.querySelectorAll('.dsl,.shr').forEach(function (e) { e.addEventListener('mouseenter', function () { focus(e.dataset.k); }); e.addEventListener('mouseleave', function () { focus(null); }); });
  }
  document.querySelectorAll('#shq .pill').forEach(function (b) { b.addEventListener('click', function () { document.querySelectorAll('#shq .pill').forEach(function (x) { x.classList.remove('on'); }); b.classList.add('on'); sh(+b.dataset.q, true); }); });
  var shInit = 0; function shOnce() { if (!shInit) { shInit = 1; sh(0); } } (window.requestIdleCallback || function (f) { setTimeout(f, 200); })(shOnce);
  var evf = $('evf');
  if (evf) evf.addEventListener('click', function (ev) {
    var b = ev.target.closest('button'); if (!b) return; var k = b.dataset.ef, n = 0;
    if (b.scrollIntoView) b.scrollIntoView({ block: 'nearest', inline: 'center', behavior: 'smooth' });
    [].forEach.call(evf.children, function (x) { var on = x === b; x.classList.toggle('on', on); x.setAttribute('aria-pressed', on ? 'true' : 'false'); });
    [].forEach.call(document.querySelectorAll('#evlist .evd'), function (r) { var show = k === 'all' || r.dataset.c === k; r.hidden = !show; if (show) n++; });
    [].forEach.call(document.querySelectorAll('#evlist .evyr'), function (y) { y.hidden = !y.querySelector('.evd:not([hidden])'); });
    $('evempty').hidden = n > 0;
  });
  var mfb = $('mfSeeMore'); if (mfb) mfb.addEventListener('click', function () { var m = $('mfMore'), open = m.hidden; m.hidden = !open; mfb.firstChild.nodeValue = open ? 'See less' : 'See more'; mfb.setAttribute('aria-expanded', String(open)); });
  var sm2 = $('seeMore'); if (sm2) sm2.addEventListener('click', function () { var m = $('peerMore'), open = m.hidden; m.hidden = !open; sm2.firstChild.nodeValue = open ? 'See less' : 'See more'; sm2.setAttribute('aria-expanded', String(open)); });
  /* ---------- F&O ---------- */
  var of = $('optf'), ot = $('opttbl');
  if (of) {
    of.querySelectorAll('button').forEach(function (b) { b.addEventListener('click', function () {
      of.querySelectorAll('button').forEach(function (x) { x.classList.remove('on'); }); b.classList.add('on');
      ot.querySelectorAll('tbody tr').forEach(function (r) { r.hidden = b.dataset.f !== 'all' && r.dataset.t !== b.dataset.f; });
    }); });
    ot.querySelectorAll('.sortb').forEach(function (b) { b.addEventListener('click', function () {
      var asc = b.classList.contains('on') && !b.classList.contains('asc'), k = b.dataset.k, tb = ot.querySelector('tbody'), rows = [].slice.call(tb.rows);
      ot.querySelectorAll('.sortb').forEach(function (x) { x.classList.remove('on', 'asc'); x.parentNode.setAttribute('aria-sort', 'none'); });
      b.classList.add('on'); if (asc) b.classList.add('asc'); b.parentNode.setAttribute('aria-sort', asc ? 'ascending' : 'descending');
      rows.sort(function (a, c) { return asc ? a.dataset[k] - c.dataset[k] : c.dataset[k] - a.dataset[k]; }).forEach(function (r) { tb.appendChild(r); });
    }); });
    $('chainmore').addEventListener('click', function () { var open = this.getAttribute('aria-expanded') !== 'true'; document.querySelectorAll('.chain .far').forEach(function (r) { r.hidden = !open; }); this.firstChild.textContent = open ? 'Show fewer strikes' : 'Show all strikes'; this.setAttribute('aria-expanded', String(open)); });
    $('chainbtn').addEventListener('click', function (e) { e.preventDefault(); $('chain').scrollIntoView({ behavior: 'smooth' }); });
  }
  /* ---------- sticky mini price ---------- */
  var mini = $('mini'), miniv = $('miniv'), priceEl = document.querySelector('.price');
  if (mini && 'IntersectionObserver' in window) new IntersectionObserver(function (en) { mini.classList.toggle('show', !en[0].isIntersecting && en[0].boundingClientRect.top < 0); }).observe(priceEl);
  function syncMini(v) { var d = v - PREV, p = d / PREV * 100; miniv.textContent = '₹' + fmt(v) + '  ' + (d >= 0 ? '+' : '-') + fmt(Math.abs(p)) + '%'; miniv.className = 'num ' + (d >= 0 ? 'pos' : 'neg'); var sp = $('secpx'); if (sp) { sp.textContent = miniv.textContent; sp.className = 'secpx num ' + (d >= 0 ? 'pos' : 'neg'); } }
  /* ---------- footer tabs ---------- */
  var ftb = [].slice.call(document.querySelectorAll('#ft button')), ftp = ftb.map(function (b) { return $(b.getAttribute('aria-controls')); });
  ftb.forEach(function (b, i) { b.addEventListener('click', function () { ftb.forEach(function (x, k) { x.setAttribute('aria-selected', String(k === i)); ftp[k].hidden = k !== i; }); }); });
  /* ---------- search ---------- */
  var LEGACY_SEARCH = !!$('sw'); /* the shared header (site.js) owns search; the old box only runs if it is still on the page */
  var q = $('q'), sm = $('sm');
  function results() {
    var v = q.value.trim().toLowerCase(); if (!v) { sm.hidden = true; q.setAttribute('aria-expanded', 'false'); return []; }
    var r = STOCKS.filter(function (x) { return (x.n + ' ' + x.t).toLowerCase().indexOf(v) > -1; }).slice(0, 6);
    sm.innerHTML = r.length ? r.map(function (x) { return '<a role="option" href="' + x.u + '"><b>' + x.t + '</b><span>' + x.n + '</span></a>'; }).join('') : '<div class="none">No stocks found</div>';
    sm.hidden = false; q.setAttribute('aria-expanded', 'true'); return r;
  }
  if (LEGACY_SEARCH) q.addEventListener('input', results);
  if (LEGACY_SEARCH) q.addEventListener('keydown', function (e) { if (e.key === 'Enter') { var r = results(); if (r[0]) location.href = r[0].u; } else if (e.key === 'Escape') { sm.hidden = true; q.blur(); } });
  if (LEGACY_SEARCH) document.addEventListener('keydown', function (e) { if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); q.focus(); } });
  if (LEGACY_SEARCH) document.addEventListener('click', function (e) { if (!$('sw').contains(e.target)) sm.hidden = true; });
  /* ---------- info tooltips stay on screen ---------- */
  document.querySelectorAll('.inf').forEach(function (e) { ['mouseenter', 'focus', 'touchstart'].forEach(function (ev) { e.addEventListener(ev, function () { var r = e.getBoundingClientRect(); e.classList.toggle('flip', r.left + Math.min(220, window.innerWidth * 0.64) > window.innerWidth - 12); }, { passive: true }); }); });
  if (LEGACY_SEARCH && window.innerWidth <= 640) { var qi = document.getElementById('q'); if (qi) qi.placeholder = 'Search'; }
  /* ---------- trade ticket ---------- */
  var qty = $('qty'), side = 'buy';
  function est() { var q = Math.max(1, Math.floor(+qty.value || 0)), v = q * LTP, t = side === 'buy' ? v + 11 : v - 11; $('ev').textContent = '₹' + fmt(v); $('et').textContent = '₹' + fmt(Math.max(0, t)); $('tl').textContent = side === 'buy' ? 'Approx. you pay' : 'Approx. you receive'; }
  qty.addEventListener('input', est);
  document.querySelectorAll('#side button').forEach(function (b) { b.addEventListener('click', function () { document.querySelectorAll('#side button').forEach(function (x) { x.classList.remove('on'); x.setAttribute('aria-pressed', 'false'); }); b.classList.add('on'); b.setAttribute('aria-pressed', 'true'); side = b.dataset.s; est(); }); });
  /* ---------- back to top ---------- */
  var hy0 = 0; window.addEventListener('scroll', function () { var y = window.scrollY, dlt = y - hy0; if (Math.abs(dlt) < 8) return; document.documentElement.classList.toggle('hid', dlt > 0 && y > 260); hy0 = y; }, { passive: true });
  var tt = $('totop'), lastY = 0; window.addEventListener('scroll', function () { var y = window.scrollY; tt.hidden = !(y > 1200 && y < lastY - 2); lastY = y; }, { passive: true });
  tt.addEventListener('click', function () { window.scrollTo({ top: 0, behavior: 'smooth' }); });
  /* ---------- theme + share ---------- */
  var tb = $('theme') || { setAttribute: function () {}, addEventListener: function () {} }; /* the shared header owns the toggle; it fires 'ibtheme' */
  function theme(t, nosave) {
    root.setAttribute('data-theme', t); tb.textContent = t === 'dark' ? '☀' : '☾'; tb.setAttribute('aria-label', t === 'dark' ? 'Switch to light theme' : 'Switch to dark theme');
    var u = 'https://image.indiabullssecurities.com/prelogin/assets/images/ib_logo_' + (t === 'dark' ? 'darkbg' : 'lightbg') + '.svg';
    document.querySelectorAll('.brandlogo').forEach(function (i) { i.src = u; });
    var m = document.querySelector('meta[name=theme-color]'); if (m) m.content = t === 'dark' ? '#131316' : '#ffffff';
    if (!nosave) { try { localStorage.setItem('ib-theme', t); } catch (e) {} }
    draw(); renderFin();
  }
  document.addEventListener('ibtheme', function () { draw(); renderFin(); });
  tb.addEventListener('click', function () { root.classList.add('theme-fx'); theme(root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark'); setTimeout(function () { root.classList.remove('theme-fx'); }, 450); });
  function toast(m) { var t = $('toast'); t.textContent = m; t.style.display = 'block'; setTimeout(function () { t.style.display = 'none'; }, 1800); }
  $('share').addEventListener('click', function () {
    var u = location.href.split('#')[0];
    if (navigator.share) { navigator.share({ title: document.title, url: u }).catch(function () {}); return; }
    if (navigator.clipboard) navigator.clipboard.writeText(u).then(function () { toast('Link copied'); }, function () { toast(u); }); else toast(u);
  });
  /* ---------- init ---------- */
  var saved = null; try { saved = localStorage.getItem('ib-theme'); } catch (e) {}
  theme(root.getAttribute('data-theme') || 'dark', true);
  /* ---------- exchange switch (NSE / BSE) ---------- */
  var DATA0 = JSON.parse(JSON.stringify(DATA)), LTP0 = LTP, PREV0 = PREV, EXF = { NSE: 1, BSE: 1.0004 }, EXS = { NSE: 'RELIANCE · NSE', BSE: 'RELIANCE · BSE' }, curEx = 'NSE';
  var q5 = function (x) { return Math.round(x * 20) / 20; };
  function rebuild() {
    var f = EXF[curEx];
    Object.keys(DATA0).forEach(function (k) { var s0 = DATA0[k]; DATA[k] = { base: q5(s0.base * f), c: s0.c.map(function (r) { return [r[0], q5(r[1] * f), q5(r[2] * f), q5(r[3] * f), q5(r[4] * f), r[5]]; }) }; });
    LTP = q5(LTP0 * f); PREV = q5(PREV0 * f);
  }
  var swT = 0, swTok = 0;
  function swapDraw() {
    clearTimeout(swT); var tok = ++swTok;
    if (RM) { draw(false); return; }
    svg.style.transition = 'opacity .12s ease'; svg.style.opacity = '0';
    swT = setTimeout(function () {
      if (tok !== swTok) return;
      draw(true);
      svg.style.transition = 'opacity .2s ease'; svg.style.opacity = '';
    }, 130);
  }
  function setEx(e) {
    if (e === curEx) return; curEx = e; rebuild();
    $('exl').textContent = EXS[e]; $('exl2').textContent = EXS[e];
    S = seriesFor(cur); idx = -1; draw(true); setPrice(LTP);
  }
  var exsw = $('exsw');
  if (exsw) exsw.addEventListener('click', function () { setEx(curEx === 'NSE' ? 'BSE' : 'NSE'); });
  draw(!TN); if (!RM && !TN) { shown = PREV; chgNow = [0, 0]; LTPDUR = 1300; } setPrice(LTP); syncMini(LTP); ltpEl.classList.remove('fu', 'fd'); setTimeout(function () { LTPDUR = 380; }, 1500);
  /* ---------- LIVE DEMO: simulated price ticks ----------
     Set LIVE_DEMO = false (or replace liveTick with a real feed) to stop the simulation. */
  var LIVE_DEMO = true, LIVE_MS = 2200;
  function nums(el) { return el ? parseFloat(el.textContent.replace(/[^\d.\-]/g, '')) : NaN; }
  function tweenNum(el, to, dec, ms, pre, suf) {
    if (!el || !isFinite(to)) return; var from = el.dataset.v !== undefined && el.dataset.v !== '' ? parseFloat(el.dataset.v) : nums(el); el.dataset.v = String(to); var _unused = 0, fm = function (v) { return (pre || '') + v.toLocaleString('en-IN', { minimumFractionDigits: dec, maximumFractionDigits: dec }) + (suf || ''); };
    if (RM || !isFinite(from) || from === to) { el.textContent = fm(to); return; }
    var t0 = performance.now(); ms = ms || 600; (function step(t) { var k = Math.max(0, Math.min(1, (t - t0) / ms)), e = 1 - Math.pow(1 - k, 3); el.textContent = fm(k < 1 ? from + (to - from) * e : to); if (k < 1) requestAnimationFrame(step); })(t0); setTimeout(function () { el.textContent = fm(to); }, ms + 120);
    el.classList.remove('fu', 'fd'); void el.offsetWidth; el.classList.add(to > from ? 'fu' : 'fd');
  }
  var P0 = (function () { var b = document.querySelectorAll('.perf .pr b'); return b.length >= 4 ? [nums(b[0]), nums(b[1]), nums(b[2]), nums(b[3])] : null; })();
  function livePerf() {
    if (!P0) return; var b = document.querySelectorAll('.perf .pr b'), ptr = document.querySelectorAll('.perf .pbar i');
    if (LTP < P0[0]) { P0[0] = LTP; tweenNum(b[0], LTP, 2, 400); } if (LTP > P0[1]) { P0[1] = LTP; tweenNum(b[1], LTP, 2, 400); }
    if (LTP < P0[2]) { P0[2] = LTP; tweenNum(b[2], LTP, 2, 400); } if (LTP > P0[3]) { P0[3] = LTP; tweenNum(b[3], LTP, 2, 400); }
    [[0, 1], [2, 3]].forEach(function (r, q) { if (ptr[q]) { ptr[q].style.left = Math.max(0, Math.min(100, (LTP - P0[r[0]]) / (P0[r[1]] - P0[r[0]]) * 100)) + '%'; ptr[q].setAttribute('data-v', '₹' + fmt(LTP)); } });
    var pn = document.querySelectorAll('.pnote b'); if (pn.length >= 2) { pn[0].textContent = Math.abs((LTP / P0[3] - 1) * 100).toFixed(1) + '% below'; pn[1].textContent = ((LTP / P0[2] - 1) * 100).toFixed(1) + '% above'; }
    var vol = document.querySelectorAll('.p3 b'); if (vol[2]) { var cv = vol[2].dataset.v !== undefined ? parseFloat(vol[2].dataset.v) : nums(vol[2]); tweenNum(vol[2], cv + Math.round(500 + Math.random() * 4500), 0, 700); }
  }
  function liveDepth() {
    var rows = document.querySelectorAll('#depth tbody tr'); if (!rows.length) return;
    var bq = [], aq = [];
    rows.forEach(function (tr, i) {
      var c = { bp: tr.querySelector('.bp'), bq: tr.querySelector('.bq'), ap: tr.querySelector('.ap'), aq: tr.querySelector('.aq') };
      tweenNum(c.bp, q5(LTP - 0.1 * (i + 1) + 0.0001), 2, 500); tweenNum(c.ap, q5(LTP + 0.1 * (i + 1) + 0.0001), 2, 500);
      var qv = function (e) { return e.dataset.v !== undefined ? parseFloat(e.dataset.v) : nums(e); }; var jb = Math.max(900, Math.round(qv(c.bq) * (0.88 + Math.random() * 0.26))), ja = Math.max(900, Math.round(qv(c.aq) * (0.88 + Math.random() * 0.26)));
      jb = Math.min(jb, 6000); ja = Math.min(ja, 6000); bq.push([c.bq, jb]); aq.push([c.aq, ja]);
    });
    var mx = Math.max.apply(null, bq.concat(aq).map(function (x) { return x[1]; }));
    bq.concat(aq).forEach(function (x) { tweenNum(x[0], x[1], 0, 700); x[0].style.setProperty('--w', (x[1] / mx * 100).toFixed(0) + '%'); });
    var sb = bq.reduce(function (a, x) { return a + x[1]; }, 0) * 1100, sa = aq.reduce(function (a, x) { return a + x[1]; }, 0) * 1100, ft = document.querySelectorAll('#depth tfoot td.num');
    if (ft[0]) tweenNum(ft[0], sb, 0, 700); if (ft[1]) tweenNum(ft[1], sa, 0, 700);
    var pc = sb / (sb + sa) * 100, tb = document.querySelectorAll('#depth .dpt b'); if (tb[0]) tweenNum(tb[0], pc, 2, 600, '', '%'); if (tb[1]) tweenNum(tb[1], 100 - pc, 2, 600, '', '%');
    var bs = document.querySelectorAll('#depth .dpbar i'); if (bs[0]) { bs[0].style.width = pc.toFixed(2) + '%'; bs[1].style.width = (100 - pc).toFixed(2) + '%'; }
  }
  var chT = 0, chTm = 0;
  function applyLast(vs) { ['1D', '1W', '1M', '3M', '1Y', '3Y', 'ALL'].forEach(function (k) { var c = DATA[k] && DATA[k].c; if (!c || !c.length) return; var r = c[c.length - 1]; r[4] = vs; if (vs > r[2]) r[2] = vs; if (vs < r[3]) r[3] = vs; }); S = seriesFor(cur); }
  var chartStale = false;
  function chartVisible() { var r = svg.getBoundingClientRect(); return r.bottom > -60 && r.top < window.innerHeight + 60; }
  function liveTick() {
    if (!LIVE_DEMO || document.hidden || idx >= 0 || chOver) return;
    var step = Math.round((Math.random() - 0.5) * 8) * 0.05; if (!step) step = Math.random() < 0.5 ? 0.05 : -0.05;
    var nl = Math.round((LTP0 + step) * 20) / 20; nl = Math.max(PREV0 * 0.97, Math.min(PREV0 * 1.03, nl)); if (nl === LTP0) return;
    var fx = EXF[curEx], from = q5(LTP0 * fx); LTP0 = nl;
    var d1 = DATA0['1D'].c, r = d1[d1.length - 1]; r[4] = LTP0; if (LTP0 > r[2]) r[2] = LTP0; if (LTP0 < r[3]) r[3] = LTP0;
    ['1W', '1M', '3M', '1Y', 'ALL'].forEach(function (k) { var c = DATA0[k] && DATA0[k].c; if (c && c.length) c[c.length - 1][4] = LTP0; });
    var tgt = q5(LTP0 * fx); LTP = tgt; PREV = q5(PREV0 * fx); setPrice(tgt); livePerf(); liveDepth();
    cancelAnimationFrame(chT); clearTimeout(chTm);
    applyLast(tgt); if (chartVisible() && !chOver) draw(false); else chartStale = true;
  }
  if (LIVE_DEMO) setInterval(liveTick, LIVE_MS);
  /* ---------- number count up / down ---------- */
  var NUMSEL = '.fk b, .fr b, .p3 b, .rets b, .tdv b, .rtv b, .pr b, .fgrid2 b, .cnt b, .dvs b, .qc b, .oi3 b, .fstats b, .shr b.num, .anr b.num, #depth td.num, .dpt b, .evr b.num, .facts b.num';
  function countUp(el, delay) {
    if (RM || el.dataset.cu) return;
    if (!/\d/.test(el.textContent)) return;
    el.dataset.cu = '1'; el.classList.add('cu-sk');
    setTimeout(function () { el.classList.remove('cu-sk'); el.classList.add('cu-in'); setTimeout(function () { el.classList.remove('cu-in'); }, 500); }, 260 + (delay || 0));
  }
  /* ---------- technical meters + pivots ---------- */
  var METERS = __METERS__, PIVOTS = __PIVOTS__, PIVL = __PIVL__;
  function zoneOf(sc) { return sc < -0.2 ? 'Bearish' : sc > 0.2 ? 'Bullish' : 'Neutral'; }
  function sigbar(nb, nn, nu) {
    var seg = [['r', nb, 'Bearish'], ['n', nn, 'Neutral'], ['g', nu, 'Bullish']].filter(function (x) { return x[1] > 0; }).map(function (x) { return '<i class="' + x[0] + '" style="flex:' + x[1] + '" title="' + x[2] + ': ' + x[1] + '"></i>'; }).join('');
    return '<div class="sbar" role="img" aria-label="' + nb + ' bearish, ' + nn + ' neutral, ' + nu + ' bullish">' + seg + '</div>';
  }
  function meterHtml(id, title, m, noun) {
    var z = zoneOf(m.score), zc = z === 'Bearish' ? 'neg' : z === 'Bullish' ? 'pos' : '', nn = m.t - m.b - m.s;
    var rows = m.rows.map(function (r) { var c = r[2] === 'Bullish' ? 'buy' : r[2] === 'Bearish' ? 'sell' : 'neu'; return '<li><span>' + r[0] + '</span><b class="num">' + fmt(r[1]) + '</b><em class="sg ' + c + '">' + r[2] + '</em></li>'; }).join('');
    return '<div class="mcard" id="' + id + '"><div class="mh"><h3>' + title + '</h3><b class="mz ' + zc + '">' + z + '</b></div>' + sigbar(m.s, nn, m.b) + '<p class="slg"><span><i class="r"></i>Bearish <b class="num">' + m.s + '</b></span><span><i class="n"></i>Neutral <b class="num">' + nn + '</b></span><span><i class="g"></i>Bullish <b class="num">' + m.b + '</b></span></p><ul class="ml">' + rows + '</ul></div>';
  }
  var mtfEl = $('mtf');
  if (mtfEl) mtfEl.querySelectorAll('button').forEach(function (b) { b.addEventListener('click', function () {
    mtfEl.querySelectorAll('button').forEach(function (x) { x.classList.remove('on'); x.setAttribute('aria-pressed', 'false'); }); b.classList.add('on'); b.setAttribute('aria-pressed', 'true');
    var m = METERS[b.dataset.tf]; $('osc').outerHTML = meterHtml('osc', 'Oscillators', m.osc, 'oscillators'); $('mav').outerHTML = meterHtml('mav', 'Moving averages', m.mav, 'moving averages');
    var sb = m.osc.b + m.mav.b, ss = m.osc.s + m.mav.s, st = m.osc.t + m.mav.t, sn = st - sb - ss, sc = (sb - ss) / st, sz = zoneOf(sc), sg = $('sumg'), svd = $('sumvd');
    if (svd) {
      svd.className = 'vd ' + (sz === 'Bearish' ? 'bear' : sz === 'Bullish' ? 'bull' : 'neu'); $('sumv').textContent = sz;
      $('sumn').textContent = 'Across ' + st + ' indicators: ' + sb + ' bullish, ' + sn + ' neutral and ' + ss + ' bearish signals.';
      var tl = $('sumtf'); if (tl) tl.textContent = 'Based on ' + b.textContent.trim() + ' data';
      var cs = document.querySelectorAll('#tech-summary .cnt b'); if (cs.length === 3) { cs[0].textContent = ss; cs[1].textContent = sn; cs[2].textContent = sb; }
      if (sg) {
        var zi = sz === 'Bearish' ? 0 : sz === 'Bullish' ? 2 : 1; sg.querySelectorAll('.sp-s').forEach(function (a, i) { a.classList.toggle('on', i === zi); });
        var sv = sg.querySelector('svg'), ang = Math.abs(sc) <= 0.2 ? sc / 0.2 * 30 : (sc > 0 ? 30 + (sc - 0.2) / 0.8 * 50 : -30 + (sc + 0.2) / 0.8 * 50), nd = sg.querySelector('.sp-n');
        if (sv) sv.setAttribute('aria-label', 'Technical summary: ' + sz); if (nd) { nd.style.animation = 'none'; nd.style.transition = 'transform .6s cubic-bezier(.22,1,.36,1)'; nd.style.setProperty('--a', ang.toFixed(1) + 'deg'); }
      }
    }
  }); });
  var pvtEl = $('pvt');
  if (pvtEl) pvtEl.querySelectorAll('button').forEach(function (b) { b.addEventListener('click', function () {
    pvtEl.querySelectorAll('button').forEach(function (x) { x.classList.remove('on'); x.setAttribute('aria-pressed', 'false'); }); b.classList.add('on'); b.setAttribute('aria-pressed', 'true');
    var v = PIVOTS[b.dataset.pv]; $('pvbox').innerHTML = '<table class="ptbl"><caption class="sr">' + b.dataset.pv + ' pivot points</caption><thead><tr><th scope="col">Pivot</th><th scope="col">' + b.dataset.pv + '</th></tr></thead><tbody>' + PIVL.map(function (l, i) { return '<tr class="' + (l === 'Pivot' ? 'pv' : '') + '"><td>' + l + '</td><td class="num">' + (v[i] === null ? '–' : fmt(v[i])) + '</td></tr>'; }).join('') + '</tbody></table>';
  }); });
  /* ---------- one scroll pass per frame ---------- */
  var scrollTick = 0, scrollFns = [];
  function schedScroll() { if (scrollTick) return; scrollTick = 1; var run = function () { if (!scrollTick) return; scrollTick = 0; scrollFns.forEach(function (f) { f(); }); }; requestAnimationFrame(run); setTimeout(run, 120); }
  window.addEventListener('scroll', schedScroll, { passive: true });
  scrollFns.push(function () { if (typeof chartStale !== 'undefined' && chartStale && chartVisible()) { chartStale = false; draw(false); } });
  /* ---------- section nav bar (appears on scroll) ---------- */
  (function () {
    var heads = [].slice.call(document.querySelectorAll('main h2')).filter(function (h) { return h.offsetParent !== null && !h.closest('aside'); });
    var MAP = [[/option chain/i, 'Option chain'], [/share price performance/i, 'Performance'], [/market depth/i, 'Market depth'], [/fundamentals/i, 'Fundamentals'], [/financial performance/i, 'Financials'], [/analyst/i, 'Analysts'], [/^about reliance industries$/i, 'About'], [/shareholding/i, 'Shareholding'], [/mutual funds/i, 'Mutual funds'], [/similar|stocks similar/i, 'Peers'], [/key takeaways/i, 'Summary'], [/how to buy/i, 'How to buy'], [/faq/i, 'FAQs'], [/technical summary/i, 'Summary'], [/technical meters/i, 'Indicators'], [/pivot/i, 'Pivot'], [/delivery volume/i, 'Volume'], [/technical analysis today/i, 'About'], [/how to read/i, 'Learn'], [/open interest/i, 'Open interest'], [/futures and options$/i, 'About'], [/understanding/i, 'Learn'], [/futures$/i, 'Futures'], [/options$/i, 'Options'], [/dividends and events/i, 'Events'], [/dividend history/i, 'About'], [/how reliance dividends/i, 'Learn'], [/^news$/i, 'Headlines'], [/news$/i, 'About']];
    var seen = {}, items = [];
    heads.forEach(function (h, i) {
      var t = h.textContent.replace(/\s+/g, ' ').trim(), lab = null, k;
      for (k = 0; k < MAP.length; k++) if (MAP[k][0].test(t)) { lab = MAP[k][1]; break; }
      if (!lab) lab = t.replace(/^Reliance( Industries)?\s*/i, '').slice(0, 18);
      if (seen[lab]) return; seen[lab] = 1; if (!h.id) h.id = 'sec-' + i; items.push([lab, h]);
    });
    if (items.length < 2) return;
    var bar = document.createElement('nav'); bar.className = 'secbar'; bar.id = 'secbar'; bar.setAttribute('aria-label', 'Jump to a section');
    var logo = document.querySelector('#top .logo');
    bar.innerHTML = '<div class="wrap secin"><div class="secid">' + (logo && logo.tagName === 'IMG' ? '<img src="' + logo.src + '" alt="" width="28" height="28">' : '') + '<b>Reliance Industries</b><span class="secpx num" id="secpx"></span></div><div class="secpgw"><button type="button" class="secpg" id="secpg" aria-haspopup="menu" aria-expanded="false"><span id="secpgl">Overview</span><svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg></button><div class="secmenu" id="secmenu" role="menu" hidden></div></div><div class="secch"><button type="button" class="sarr" id="sl" aria-label="Scroll sections left">‹</button><div class="seclist" id="seclist">' + items.map(function (it) { return '<a href="#' + it[1].id + '">' + it[0] + '</a>'; }).join('') + '</div><button type="button" class="sarr" id="sr" aria-label="Scroll sections right">›</button></div></div>';
    document.body.appendChild(bar);
    /* page switcher (page navigation inside the same bar) */
    var pg = $('secpg'), pm = $('secmenu'), pl = $('secpgl'), tabs = [].slice.call(document.querySelectorAll('#tabs a'));
    if (tabs.length) {
      var curTab = tabs.filter(function (a) { return a.getAttribute('aria-current') === 'page'; })[0] || tabs[0]; pl.textContent = curTab.textContent.replace(/\s+/g, ' ').trim();
      pm.innerHTML = tabs.map(function (a) { var on = a === curTab; return '<a role="menuitem" href="' + a.getAttribute('href') + '"' + (on ? ' aria-current="page" class="on"' : '') + '>' + a.textContent.replace(/\s+/g, ' ').trim() + '</a>'; }).join('');
      var pclose = function () { pm.hidden = true; pg.setAttribute('aria-expanded', 'false'); };
      pg.addEventListener('click', function (ev) { ev.stopPropagation(); var o = pm.hidden; pm.hidden = !o; pg.setAttribute('aria-expanded', String(o)); });
      document.addEventListener('click', function (ev) { if (!pm.contains(ev.target)) pclose(); });
      document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape' && !pm.hidden) { pclose(); pg.focus(); } });
    }
    var list = $('seclist'), al = $('sl'), ar = $('sr'), links = [].slice.call(list.querySelectorAll('a'));
    function arrows() { var l = list.scrollLeft > 4, r = list.scrollLeft + list.clientWidth < list.scrollWidth - 4; al.style.visibility = l ? 'visible' : 'hidden'; ar.style.visibility = r ? 'visible' : 'hidden'; list.classList.toggle('fl', l); list.classList.toggle('fr', r); }
    al.addEventListener('click', function () { list.scrollBy({ left: -list.clientWidth * 0.6, behavior: 'smooth' }); }); ar.addEventListener('click', function () { list.scrollBy({ left: list.clientWidth * 0.6, behavior: 'smooth' }); });
    list.addEventListener('scroll', arrows, { passive: true });
    var tb = $('tabbar'), cur = -1, snt = document.createElement('div'); snt.style.cssText = 'height:0;margin:0;padding:0'; if (tb && tb.parentNode) tb.parentNode.insertBefore(snt, tb);
    function spy() {
      var hd = parseFloat(getComputedStyle(root).getPropertyValue('--hdr')) || 64, y = hd + 96, a = 0, i;
      root.classList.toggle('sec-on', snt.getBoundingClientRect().top <= hd);
      for (i = 0; i < items.length; i++) if (items[i][1].getBoundingClientRect().top <= y) a = i;
      if (a !== cur) { cur = a; links.forEach(function (l, j) { l.classList.toggle('on', j === a); if (j === a) l.setAttribute('aria-current', 'true'); else l.removeAttribute('aria-current'); }); var l = links[a]; if (l && list.scrollWidth > list.clientWidth) list.scrollTo({ left: l.offsetLeft - list.clientWidth / 2 + l.offsetWidth / 2, behavior: 'smooth' }); }
    }
    window.addEventListener('resize', function () { arrows(); spy(); }); arrows(); spy(); scrollFns.push(spy);
    if (typeof syncMini === 'function') syncMini(LTP);
  })();
  /* ---------- reveal-on-scroll for data viz ---------- */
  document.querySelectorAll('.gauge,.vbars,.dbars').forEach(function (g) { Array.prototype.forEach.call(g.children, function (c, q) { c.style.setProperty('--i', q); }); });
  var revEls = document.querySelectorAll('main .blk, main .tc2');
  function reveal(el) { if (el.classList.contains('in')) return; el.classList.add('in'); if (el.id === 'financials') renderFin(true); if (el.id === 'shareholding') { shOnce(); shRev = true; shGrow(); } var q = 0; el.querySelectorAll(NUMSEL).forEach(function (n) { countUp(n, Math.min(q++ * 28, 520)); }); }
  var rvTick = false;
  function rvCheck() { var vh = window.innerHeight; revEls.forEach(function (e) { if (!e.classList.contains('in')) { var r = e.getBoundingClientRect(); if (r.top < vh * 0.94 && r.bottom > 0) reveal(e); } }); }
  if (RM) { revEls.forEach(reveal); }
  else { rvCheck(); scrollFns.push(rvCheck); window.addEventListener('resize', rvCheck); setTimeout(function () { revEls.forEach(reveal); }, 12000); }

  var gr0 = document.querySelector('.fgrow'); if (gr0) gr0.hidden = fmode === 'q';
  renderFin();
  if (location.hash === '#faq') $('faq').scrollIntoView();
})();
'''
JS=(JS.replace('__DATA__',json.dumps(DATA,separators=(',',':'))).replace('__LTP__',str(ltp)).replace('__PREV__',str(prev)).replace('__METERS__',json.dumps(METERS)).replace('__PIVOTS__',json.dumps(PIVOTS)).replace('__PIVL__',json.dumps(PIV_LABELS)).replace('__ASOF__',json.dumps(tl+' IST')).replace('__DLY__',json.dumps('Delayed prices as of '+asof))
  .replace('__FINS__',fin_json).replace('__AFD__',af_json).replace('__SH__',sh_json).replace('__SHC__',json.dumps(sh_cols)).replace('__MON__',json.dumps(MON))
  .replace('__STOCKS__',json.dumps([{'n':'Reliance Industries Ltd','t':'RELIANCE','u':'/stock/reliance-industries-ltd'}]+[{'n':p['compName'],'t':p['symbol'],'u':'/stock/'+p['slug']} for p in peers])))

pe_heads='<th scope="col">P/E ratio</th><th scope="col">P/B ratio</th>' if EX.get('peers') else ''
news_panel=('<!--P:news--><div class="panel" id="p-news"><section class="blk" id="news-list" style="padding-top:28px"><h2>News</h2>'+news_html+'</section></div><!--/P:news-->') if EX.get('news') else ''
ev_h3='<h3 class="evy">Dividend history</h3>' if EX.get('events') else ''
qa=bool(EX.get('quarterly')); q_on='on' if qa else ''; q_pr='true' if qa else 'false'; q_dis='' if qa else ' disabled title="Quarterly results are not available for this stock yet"'; y_on='' if qa else 'on'; y_pr='false' if qa else 'true'
fq_btn='<button type="button" class="pill on" data-m="q" aria-pressed="true">Quarterly</button>' if EX.get('quarterly') else ''
sh_chips=''.join(f'<button type="button" class="pill{" on" if i==0 else ""}" data-q="{i}">{s_["q"]}</button>' for i,s_ in enumerate(SH))
faq_html=''.join(f'<details{" open" if i==0 else ""}><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>' for i,(q,a) in enumerate(faqs))
tn=lambda n: {'overview':'Overview','technicals':'Technicals','news':'News','events':'Events','fno':'F&amp;O'}[n]
tabs_html=''.join(f'<a href="@@TAB:{n}@@" id="t-{n}" data-t="{n}" @@CUR:{n}@@>{tn(n)}</a>' for n in (['overview','technicals','fno']+(['news'] if EX.get('news') else [])+['events']))
summary_txt=f'Reliance Industries (NSE: RELIANCE, BSE: 500325) is trading at <strong>₹{inr(ltp)}</strong> as of {asof}, {"up" if up else "down"} {abs(pct):.2f}% from its previous close of ₹{inr(prev)}. The stock has moved between ₹{inr(lo)} and ₹{inr(hi)} today and sits {pos52:.0f}% of the way up its 52-week range of ₹{inr(w52l)} to ₹{inr(w52h)}. At a P/E of {pe:.2f} against an industry P/E of {fd["indPe"]:.2f}, the market cap is ₹{mcap_cr} Cr. Consolidated revenue for FY{str(yrs[-1])[2:]} was ₹{inr(rev[-1],0)} Cr and profit ₹{inr(pro[-1],0)} Cr.'
summary_txt+=f' Over the last year the share has returned {ret1y:+.1f}%, and over three and five years {dict(rets)["3Y"]:+.1f}% and {dict(rets)["5Y"]:+.1f}%.'
about_txt='Reliance Industries Limited is an Indian conglomerate founded in 1973 and led by Chairman and Managing Director Mukesh D Ambani. Its businesses span oil to chemicals (O2C), oil and gas, retail, digital services and new energy. It is one of the largest listed companies in India by market capitalisation. It is listed on the NSE (RELIANCE) and BSE (500325) and is classified as a large-cap stock in the refineries industry.'
sgn='+' if up else '-'
title=f'Reliance Share Price Today ₹{inr(ltp)} | NSE & BSE | Indiabulls'
desc=f'Reliance Industries share price today ₹{inr(ltp)} ({sgn}{abs(pct):.2f}%). Live NSE/BSE chart, market cap, P/E, 52-week range, financials and technicals.'
_l=json.loads(ld)
_l['@graph'].append({'@type':'ItemList','name':'Stocks similar to Reliance Industries','itemListElement':[{'@type':'ListItem','position':i+1,'name':p['compName'],'url':'https://www.indiabullssecurities.com/stock/'+p['slug']} for i,p in enumerate(peers[:6])]})
_l['@graph'][1]['isAccessibleForFree']=True
LD=json.dumps(_l,ensure_ascii=False,indent=1)
ico_search=ico['search'].replace('<svg','<svg class="si"')
ico_build=ico['build'].replace('<svg','<svg class="ill"')

def _min_css(c):
    c=re.sub(r'/\*.*?\*/','',c,flags=re.S)
    c=re.sub(r'\s+',' ',c)
    c=re.sub(r'\s*([{};,>])\s*',r'\1',c)
    c=re.sub(r';}','}',c)
    return _hover_only(c.strip())
def _split_top(sel):
    out=[];d=0;cur=''
    for ch in sel:
        if ch in '([':d+=1
        elif ch in ')]':d-=1
        if ch==',' and d==0: out.append(cur);cur=''
        else: cur+=ch
    out.append(cur);return out
def _hover_only(c):
    res=[];d=0;st=0
    for k,ch in enumerate(c):
        if ch=='{':d+=1
        elif ch=='}':
            d-=1
            if d==0:
                b=c[st:k+1];st=k+1;head,body=b.split('{',1)
                if head.startswith('@media') and 'hover:hover' in head: res.append(b)
                elif head.startswith('@media') or head.startswith('@supports'):
                    res.append(head+'{'+_hover_only(body[:-1])+'}')
                elif head.startswith('@') or ':hover' not in head: res.append(b)
                else:
                    parts=_split_top(head);hv=[x for x in parts if ':hover' in x];nh=[x for x in parts if ':hover' not in x]
                    if nh: res.append(','.join(nh)+'{'+body)
                    res.append('@media (hover:hover){'+','.join(hv)+'{'+body+'}')
    return ''.join(res)
def _min_js(j):
    j=re.sub(r'/\*.*?\*/','',j,flags=re.S)
    j=re.sub(r'(?m)^[ \t]+','',j)
    j=re.sub(r'\n{2,}','\n',j)
    return j.strip()
import hashlib
ASSET_BASE='assets/'   # for production use an absolute path such as '/assets/stock/'
BRIDGE="""
/* legacy pages sit in the same column as the shared header and footer */
.wrap{max-width:var(--wrap);padding-inline:var(--pad)}
html{--hdr:65px!important}   /* height of the shared header: sticky bars sit under it */
html.hid.sec-on .secbar{transform:none}   /* the shared header does not hide on scroll */
.morelinks{margin-top:var(--sp)}
.morelinks .mnote{margin:16px 0 0;font-size:var(--fs-xs);line-height:18px;color:var(--mut)}
.morelinks+footer.ds-ftr{margin-top:var(--sp)}
"""
CSS=CSS+BRIDGE
CSS_MIN=_min_css(CSS); JS_MIN=_min_js(JS)
DS_V=hashlib.md5(open(R+'../design-system/design-system.css','rb').read()+open(R+'web/site.js','rb').read()).hexdigest()[:8]; CSS_V=hashlib.md5(CSS_MIN.encode()).hexdigest()[:8]; JS_V=hashlib.md5(JS_MIN.encode()).hexdigest()[:8]
HTML=f'''<!DOCTYPE html>
<html lang="en-IN" data-theme="dark">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
<title>{title}</title>
<meta name="description" content="{desc}" />
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1" />
<link rel="canonical" href="https://www.indiabullssecurities.com/stock/reliance-industries-ltd" />
<link rel="alternate" hreflang="en-in" href="https://www.indiabullssecurities.com/stock/reliance-industries-ltd" />
<link rel="alternate" hreflang="x-default" href="https://www.indiabullssecurities.com/stock/reliance-industries-ltd" />
<meta property="og:type" content="website" />
<meta property="og:site_name" content="Indiabulls Securities" />
<meta property="og:locale" content="en_IN" />
<meta property="og:title" content="Reliance Share Price Today | Live NSE/BSE Price" />
<meta property="og:description" content="Live Reliance share price, chart, fundamentals, financials, shareholding and technicals." />
<meta property="og:url" content="https://www.indiabullssecurities.com/stock/reliance-industries-ltd" />
<meta property="og:image" content="https://www.indiabullssecurities.com/og/stock/reliance-industries-ltd.png" />
<meta property="og:image:width" content="1200" />
<meta property="og:image:height" content="630" />
<meta property="og:image:alt" content="Reliance Industries share price on Indiabulls Securities" />
<meta name="twitter:card" content="summary_large_image" />
<meta name="twitter:title" content="Reliance Share Price Today | Live NSE/BSE Price" />
<meta name="twitter:description" content="Live Reliance share price, chart, fundamentals, financials and shareholding." />
<meta name="twitter:image" content="https://www.indiabullssecurities.com/og/stock/reliance-industries-ltd.png" />
<meta name="theme-color" content="#FFFFFF" media="(prefers-color-scheme: light)" />
<meta name="theme-color" content="#131316" media="(prefers-color-scheme: dark)" />
<meta name="format-detection" content="telephone=no" />
<link rel="preconnect" href="https://image.ibullssecurities.com" crossorigin />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&amp;display=swap" rel="stylesheet" media="print" onload="this.media='all'" />
<noscript><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&amp;display=swap" rel="stylesheet" /></noscript>
<script>document.documentElement.classList.add('js');try{{var _t=localStorage.getItem('ib-theme')||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');document.documentElement.setAttribute('data-theme',_t)}}catch(e){{}}try{{var _n=JSON.parse(sessionStorage.getItem('ib-tn')||'null');sessionStorage.removeItem('ib-tn');if(_n&&Date.now()-_n.t<6000){{document.documentElement.classList.add('tabnav');window._tnY=_n.y;history.scrollRestoration='manual';setTimeout(function(){{document.documentElement.classList.remove('tabnav')}},2800)}}}}catch(e){{}}
document.addEventListener('click',function(e){{var a=e.target.closest&&e.target.closest('#tabs a,#secmenu a');if(!a||e.defaultPrevented||e.metaKey||e.ctrlKey||e.shiftKey||a.getAttribute('aria-current')==='page')return;try{{var t=document.getElementById('top'),h=parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--hdr'))||64,lim=t?t.getBoundingClientRect().bottom+scrollY-h:0;sessionStorage.setItem('ib-tn',JSON.stringify({{y:Math.max(0,Math.min(scrollY,lim)),t:Date.now()}}))}}catch(_){{}}}},true);
addEventListener('pagereveal',function(){{if(window._tnY!=null)scrollTo({{top:window._tnY,behavior:'instant'}})}});</script>
<link rel="stylesheet" href="{ASSET_BASE}design-system.css?v={DS_V}" />
<link rel="stylesheet" href="{ASSET_BASE}app.css?v={CSS_V}" />
<script defer src="{ASSET_BASE}app.js?v={JS_V}"></script>
<script defer src="{ASSET_BASE}search-index.js?v={DS_V}"></script>
<script defer src="{ASSET_BASE}site.js?v={DS_V}"></script>
<script type="application/ld+json">
{LD}
</script>
</head>
<body>
<a class="skip" href="#main">Skip to main content</a>
{SHELL_HEADER}

<div class="wrap page">
<main id="main">
  <nav class="topcr" aria-label="Breadcrumb"><a href="/">Home</a><span>›</span><a href="/stock">Stocks</a><span>›</span><span aria-current="page">Reliance Industries</span></nav>
  <section id="top" aria-label="Reliance Industries price">
    <div class="bar-ico">
      <img class="logo" src="https://image.ibullssecurities.com/company-logos/80/reliance.webp" alt="Reliance Industries logo" width="44" height="44" fetchpriority="high" decoding="async" onerror="this.replaceWith(Object.assign(document.createElement('span'),{{className:'logo',textContent:'R'}}))" />
      <div class="icons">
        <button type="button" id="share" aria-label="Share this page">{ico["link"]}</button>
        <a href="{LOGIN}" rel="noopener" aria-label="Set a price alert">{ico["bell"]}</a>
        <a href="{LOGIN}" rel="noopener" aria-label="Add to watchlist">{ico["mark"]}</a>
      </div>
    </div>
    <div class="sym"><button type="button" class="exsw" id="exsw" aria-label="Switch exchange between NSE and BSE" aria-live="polite"><span id="exl">RELIANCE · NSE</span><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m8 9 4-4 4 4M8 15l4 4 4-4"/></svg></button></div>
    <h1>Reliance Industries <span class="h1s">Share Price</span></h1>
    <div class="price"><span class="ltp num" id="ltp">₹{inr(ltp)}</span><span class="chg num {cls(chg)}" id="chg">{sign}{inr(abs(chg))} ({abs(pct):.2f}%)</span><span class="per" id="per">1D</span></div>
    <div class="hint" id="hint"><i class="dot"></i>Delayed prices as of {asof}</div>
    <div class="chartbox"><svg id="chart" role="img" aria-label="Reliance Industries share price line chart" tabindex="0"></svg><div class="tip" id="tip"></div></div>
    <noscript><p class="note">Last price ₹{inr(ltp)} · Open ₹{inr(o)} · High ₹{inr(hi)} · Low ₹{inr(lo)}</p></noscript>
    <div class="tfrow">
      <div class="tf" id="tf" role="group" aria-label="Chart timeframe">
        <button type="button" class="on" data-p="1D" aria-pressed="true">1D</button><button type="button" data-p="1W">1W</button><button type="button" data-p="1M">1M</button><button type="button" data-p="3M" class="m-hide">3M</button><button type="button" data-p="6M">6M</button><button type="button" data-p="1Y">1Y</button><button type="button" data-p="3Y" class="m-hide">3Y</button><button type="button" data-p="5Y">5Y</button><button type="button" data-p="ALL">All</button>
      </div>
      <div class="ctype" role="group" aria-label="Chart type"><button type="button" class="on" id="cline" aria-pressed="true" aria-label="Line chart" title="Line chart"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 17l5-6 4 3 4-7 5 5"/></svg></button><button type="button" id="ccandle" aria-pressed="false" aria-label="Candlestick chart" title="Candlestick chart"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 3v3M8 14v4M16 6v3M16 17v3"/><rect x="5.5" y="6" width="5" height="8" rx="1"/><rect x="13.5" y="9" width="5" height="8" rx="1"/></svg></button></div>
    </div>
  </section>


  <div class="tabbar" id="tabbar"><nav class="tabs" id="tabs" aria-label="Stock sections">{tabs_html}</nav><div class="mini" id="mini" aria-hidden="true"><b>RELIANCE</b><span class="num" id="miniv"></span></div></div>

  <!--P:overview--><div class="panel" id="p-overview">
    <section class="blk" id="performance">
      <h2>Performance <span class="inf2" title="Today's range, the 52-week range and volume">{ico["info"]}</span></h2>
      <div class="perf">{perf_html}</div>
      <div class="tr2">{tdet_html}{rtn_html}</div>
      <p class="note">Returns show the price change over each period up to the latest price. Updated {asof}.</p>
      {circ_note}
    </section>

    {depth_html}
    <section class="blk" id="fundamentals">
      <h2>Fundamentals <span class="inf2" title="Valuation and return ratios worked out from the latest price and reported results">{ico["info"]}</span></h2>
      <div class="fg2">{fund_rows}</div>
      <h3 class="subh">Quick read</h3>{qr_html}
      <p class="note">Ratios use the last traded price. Book value and debt to equity are consolidated, FY25. Data from Indiabulls Securities market data. Updated {asof}.</p>
    </section>

    <section class="blk" id="financials">
      <h2>Financial performance</h2>
      <div class="fcard">
        <div class="fper" id="fper"></div>
        <div class="lgs">
          <button type="button" class="lgi on" id="lg1" aria-pressed="true"><span class="lgh"><i class="sw r"></i>Revenue</span><span class="lgv" id="lv1"></span></button>
          <button type="button" class="lgi on" id="lg2" aria-pressed="true"><span class="lgh"><i class="sw p"></i>Profit</span><span class="lgv" id="lv2"></span></button>
          <div class="lgi mg"><span class="lgh">Net margin</span><span class="lgv" id="lv3"></span></div>
        </div>
        <div class="fplot" id="fplot" role="group" aria-label="Revenue and profit by period"></div>
      </div>
      <h3 class="fgh">Growth <small>FY{str(yrs[-1])[2:]}, year on year and 3-year CAGR</small></h3><div class="rts fgt"><div class="rt"><span>Revenue 1Y</span><b class="num {cls(g1(rev))}">{g1(rev):+.1f}%</b></div><div class="rt"><span>Revenue 3Y CAGR</span><b class="num {cls(cg(rev))}">{cg(rev):+.1f}%</b></div><div class="rt"><span>Profit 1Y</span><b class="num {cls(g1(pro))}">{g1(pro):+.1f}%</b></div><div class="rt"><span>Profit 3Y CAGR</span><b class="num {cls(cg(pro))}">{cg(pro):+.1f}%</b></div></div>
      <details class="allfin" id="allfin"><summary><span>All financials <small>Profit and loss, balance sheet, cash flow</small></span></summary><div class="af" id="af"></div><noscript>{allfin}</noscript></details>
      <p class="note">Consolidated, ₹ Cr, financial years ending March. Latest year: FY{str(yrs[-1])[2:]}. Margins are on net sales; EPS is diluted. Minority interest and other items bridge profit before tax, less tax, to reported net profit.</p>
    </section>

    {analyst_html}
    <section class="blk" id="shareholding">
      <h2>Shareholding pattern</h2>
      <div class="chips" id="shq">{sh_chips}</div>
      <div class="shc" id="shl"></div>
      <p class="note" id="shn">Data as per latest exchange filings.</p>
    </section>

    <section class="blk" id="about">
      <h2>About</h2>
      <p class="abt clamp" id="abt"><span id="abtx">{about_txt}</span> <button type="button" class="more" id="abmore">Read more</button></p>
      <div class="facts"><div><span>CEO/MD</span><b>Mukesh D Ambani</b></div><div><span>Founded in</span><b class="num">1973</b></div><div><span>NSE symbol</span><b>RELIANCE</b></div><div><span>Industry</span><b>Refineries</b></div></div>
      <p class="facts2">BSE code 500325 · ISIN INE002A01018 · Auditors: Deloitte Haskins &amp; Sells LLP / Chaturvedi &amp; Shah LLP</p>
    </section>

    {mf_html}
    <section class="blk" id="peers">
      <h2>Similar stocks</h2>
      <div class="sc"><div class="tw"><table><caption class="sr">Stocks similar to Reliance Industries</caption>
        <thead><tr><th scope="col">Stock</th><th scope="col">Mkt price (1D)</th><th scope="col">52-week performance</th><th scope="col">Market cap</th>{pe_heads}</tr></thead>
        <tbody>{peers_main}</tbody><tbody id="peerMore" hidden>{peers_more}</tbody></table></div>
        <button type="button" class="seemore" id="seeMore" aria-expanded="false">See more{ico["chev"]}</button></div>
    </section>
  </div>

  <!--/P:overview-->
  <!--P:technicals--><div class="panel" id="p-technicals">
    <section class="blk" id="tech-summary" style="padding-top:28px">
      <h2>Summary <span class="inf2" title="Overall view from {len(M1['osc']['rows'])} oscillators and {len(M1['mav']['rows'])} moving averages for the timeframe chosen in Technical meters">{ico["info"]}</span></h2>
      <p class="sec-d" id="sumtf">Based on 1D data</p>
      <div class="tc sum"><div class="sg"><div class="vd {'bear' if score<-0.2 else 'bull' if score>0.2 else 'neu'}" id="sumvd"><i></i><span id="sumv">{verdict}</span></div><p class="sumn" id="sumn">Across {mt_t} indicators: {n_bull} bullish, {n_neu} neutral and {n_bear} bearish signals.</p></div>
        <div class="sgauge" id="sumg">{sum_gauge}</div>
        <div class="cnt"><div class="cb"><span><i style="background:var(--gfx-dn)"></i>Bearish</span><b class="num">{n_bear}</b></div><div class="cn"><span><i style="background:var(--bar-sel)"></i>Neutral</span><b class="num">{n_neu}</b></div><div class="cg"><span><i style="background:var(--gfx-up)"></i>Bullish</span><b class="num">{n_bull}</b></div></div></div>
    </section>
    <section class="blk" id="meters">
      <h2>Technical meters <span class="inf2" title="Signals from each indicator: price versus the average for moving averages, standard overbought and oversold rules for oscillators">{ico["info"]}</span></h2>
      <div class="seg" id="mtf" role="group" aria-label="Timeframe">{meters_chips}</div>
      <div class="mgrid">{meter_card("osc","Oscillators",M1["osc"],"oscillators")}{meter_card("mav","Moving averages",M1["mav"],"moving averages")}</div>
      <p class="note">Calculated from price candles for the chosen timeframe. Indicator signals are for information and are not investment advice.</p>
    </section>
    <section class="blk" id="pivots">
      <h2>Pivot <span class="inf2" title="Support and resistance levels worked out from the previous session's open, high, low and close">{ico["info"]}</span></h2>
      <div class="tc pvc" id="pvbox">{pivot_table()}</div>
    </section>
    <section class="blk" id="vol"><h2>Volume <span class="inf2" title="Total shares traded in the last five completed sessions">{ico["info"]}</span></h2>{vol_html}</section>

  </div>

  <!--/P:technicals-->
  {news_panel}
  <!--P:events--><div class="panel" id="p-events">
    <section class="blk" id="events-list" style="padding-top:28px">
      <h2>Events</h2>
      <p class="sec-d">{"Results, dividends and other company events." if EX.get("events") else "Dividends declared by Reliance Industries, from reported results."}</p>
      {ev_dated}
      {ev_h3}
      {div_chart}
      {ev_html}
    </section>
  </div>

  <!--/P:events-->
  <!--P:fno--><div class="panel" id="p-fno">
    <section class="blk" id="fno-data" style="padding-top:28px">
      {sample_note}
      <a class="chainlink" href="#chain" id="chainbtn"><span>Reliance Industries Option Chain</span>{ico["chev"]}</a>
      <h2>Open Interest (OI) <span class="inf2" title="Open interest is the number of option contracts still open. Put:Call ratio is total put OI divided by total call OI">{ico["info"]}</span></h2>
      <div class="oi3"><div><span>Total Put OI</span><b class="num">{inr(tput,0)}</b></div><div class="c"><span>Put:Call ratio</span><b class="num">{pcr:.2f}</b></div><div class="r"><span>Total Call OI</span><b class="num">{inr(tcall,0)}</b></div></div>
      <div class="oibar" role="img" aria-label="Put open interest {put_w:.0f} percent, call open interest {100-put_w:.0f} percent"><i class="p" title="Put OI {put_w:.0f}%" style="width:{put_w:.1f}%"></i><i class="c" title="Call OI {100-put_w:.0f}%" style="width:{100-put_w:.1f}%"></i></div>
      <p class="oiread"><b>How to read this:</b> {pcr_txt} It is an indicator, not advice.</p>
      <div class="fstats">{fno_stats}</div>
      <h2>Reliance futures</h2>
      <div class="futs">{fut_cards}</div>
      <h2 id="chain">Option chain <small style="font-weight:400;color:var(--mut);font-size:var(--fs-sm)">{opts[0]["expiry"]}</small></h2>
      <p class="sec-d">Strikes around the current price. Bars show open interest. Shaded cells are in the money.</p><div class="cgl" aria-hidden="true"><span><i class="c"></i>Call open interest</span><span><i class="p"></i>Put open interest</span></div>
      <div class="tw" style="margin-top:14px"><table class="chain"><caption class="sr">Option chain around the current price</caption><thead><tr><th scope="col">Call OI</th><th scope="col">Call LTP</th><th scope="col">Strike</th><th scope="col">Put LTP</th><th scope="col">Put OI</th></tr></thead><tbody>{ladder_rows}</tbody></table></div>
      <button type="button" class="seemore out" id="chainmore" aria-expanded="false"><span>Show all strikes</span>{ico["chev"]}</button>
      <div class="row2"><h2>Top Reliance options</h2><div class="seg" id="optf" role="group" aria-label="Filter options"><button type="button" class="on" data-f="all">All</button><button type="button" data-f="put">Put</button><button type="button" data-f="call">Call</button></div></div>
      <div class="tw" style="margin-top:14px"><table id="opttbl"><caption class="sr">Most active Reliance options by volume</caption><thead><tr><th scope="col">Contract</th><th scope="col" aria-sort="none"><button type="button" class="sortb" data-k="p">Price</button></th><th scope="col" aria-sort="none"><button type="button" class="sortb" data-k="o">OI</button></th><th scope="col" aria-sort="descending"><button type="button" class="sortb on" data-k="v">Volume</button></th></tr></thead><tbody>{top_rows}</tbody></table></div>
      <p class="note">Spot ₹{inr(ltp)}. Option and futures prices are not live; check the trading platform before placing orders. Futures and options carry a high risk of loss.</p>
    </section>
  </div>

  <!--/P:fno-->
  <!--O-->
  <section class="blk" id="about-price"><h2>Reliance Industries share price today: key takeaways</h2><p class="upd">Last updated <time datetime="{ts.replace(" ","T")}+05:30">{asof}</time></p><ul class="take">{take_html}</ul><p class="seo">{summary_txt}</p><p class="cmpl"><b>Compare:</b> {cmp_links}</p></section>
  <section class="blk" id="how"><h2>How to buy Reliance Industries shares</h2><p class="sec-d">Five steps with Indiabulls Securities. Brokerage is a flat ₹11 per executed order; statutory charges apply.</p><div class="howcard"><ol class="steps">{steps_html}</ol><div class="howcta"><div class="hc-t"><b>Flat ₹11 brokerage</b><span>per executed order · statutory charges apply</span></div><a class="btn btn-p" href="{ONB}" rel="noopener">Open a Demat account</a></div></div></section>
  <section class="blk" id="faq"><h2>Reliance Industries share price FAQs</h2><div class="faq">{faq_html}</div></section>
  <!--/O-->
</main>

<aside class="rail" id="open" aria-label="Open a demat account">
  <div class="rcard"><div class="rc-h">{ico_build}<div><p class="rh">Want to invest in this stock?</p><p class="rs">Open a free Demat account in minutes.</p></div></div><ul class="trust"><li>Flat ₹11 per executed order</li><li>100% digital, paperless onboarding</li><li>SEBI registered stock broker</li></ul><div class="rc-f"><a class="btn btn-p" href="{ONB}" rel="noopener">Buy now</a><a class="rl" href="/calculators/brokerage-calculator">Calculate your brokerage <span aria-hidden="true">→</span></a></div><small class="rc-l">SEBI Reg. INZ000036136 · Subject to market risks</small></div>

</aside>
</div>

<section class="morelinks" aria-label="Explore more"><div class="wrap">
    <div class="ftabs">
      <div class="ft" id="ft" role="tablist"><button type="button" role="tab" aria-selected="true" aria-controls="f1">Similar stocks</button><button type="button" role="tab" aria-selected="false" aria-controls="f2">Calculators</button><button type="button" role="tab" aria-selected="false" aria-controls="f3">Learn</button></div>
      <div class="ftab" id="f1" role="tabpanel">{stocks_links}</div>
      <div class="ftab" id="f2" role="tabpanel" hidden>{lk(calc)}</div>
      <div class="ftab" id="f3" role="tabpanel" hidden>{lk(blog)}</div>
    </div>
    <p class="mnote">Market data as of {asof}. Price history, fundamentals and shareholding are sourced from Indiabulls Securities market data and exchange filings.</p>
  </div></section>
{SHELL_FOOTER}
<div class="mob"><div><div style="font-size:var(--fs-xs);color:var(--mut)" id="exl2">RELIANCE · NSE</div><strong class="num" id="mp">₹{inr(ltp)}</strong></div><a class="btn btn-p" href="{ONB}" rel="noopener">Buy now</a></div>
<button type="button" class="totop" id="totop" aria-label="Back to top" hidden><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m6 15 6-6 6 6"/></svg></button>
<div class="sr" id="live" role="status" aria-live="polite"></div>
<div class="toast" id="toast" role="status"></div>

</body>
</html>
'''
HTML=HTML.replace('<th>','<th scope="col">').replace('<div class="tw">','<div class="tw" role="region" tabindex="0" aria-label="Scrollable table">')
BASE='https://www.indiabullssecurities.com/stock/reliance-industries-ltd'
FILES={'overview':'index.html','technicals':'technicals.html','news':'news.html','events':'events.html','fno':'fno.html'}
ABOVE=M1['mav']['b']; BELOW=M1['mav']['s']; NMA=len(M1['mav']['rows']); NMT=NMA-ABOVE-BELOW; NMTX=f' ({NMT} neutral)' if NMT else ''
tech_p=f'Reliance Industries is trading at <strong>₹{inr(ltp)}</strong>. The RSI (14) is {rsi:.1f}, which reads as {rsi_lbl.lower()}, and the MACD histogram is {macd_v-macd_s:+.2f} ({"bullish" if macd_bull else "bearish"}). The price is above {ABOVE} and below {BELOW} of the {NMA} moving averages in the daily meter{NMTX}. The classic pivot is ₹{inr(piv["P"])}, with first resistance at ₹{inr(piv["R1"])} and first support at ₹{inr(piv["S1"])}. Indicators are calculated from daily closing prices over the last year.'
tech_faq=[('What is the RSI of Reliance Industries today?',f'The 14-day RSI of Reliance Industries is {rsi:.1f}, which is {rsi_lbl.lower()}. Readings below 30 are usually called oversold and above 70 overbought.'),
 ('What are the support and resistance levels for Reliance?',f'Using the previous session, the pivot is ₹{inr(piv["P"])}. Resistance levels are ₹{inr(piv["R1"])}, ₹{inr(piv["R2"])} and ₹{inr(piv["R3"])}. Support levels are ₹{inr(piv["S1"])}, ₹{inr(piv["S2"])} and ₹{inr(piv["S3"])}.'),
 ('Is Reliance above its 200-day moving average?',f'The 200-day SMA is ₹{inr(SMA[200])} and the 200-day EMA is ₹{inr(EMA[200])}. The latest price of ₹{inr(ltp)} is {"above" if ltp>SMA[200] else "below"} the 200-day SMA.')]
ev_p=f'Reliance Industries declared a dividend of ₹{divs[0][1]:g} per share for FY{str(divs[0][0])[2:]}, after ₹{divs[1][1]:g} for FY{str(divs[1][0])[2:]}. The current dividend yield is {fd["divYield"]:.2f}%. Dividend amounts are from the consolidated reported results.'
ev_faq=[('What dividend did Reliance pay for FY25?',f'Reliance Industries paid a dividend of ₹{divs[0][1]:g} per share for FY{str(divs[0][0])[2:]}.'),('What is the dividend yield of RELIANCE?',f'The current dividend yield for Reliance Industries is {fd["divYield"]:.2f}%.'),('How has the Reliance dividend changed over the years?','Dividends per share were '+', '.join(f'₹{d_:g} for FY{str(y_)[2:]}' for y_,d_ in sorted(divs))+'.')]
fno_faq=[('What is the lot size of Reliance futures and options?',f'One lot of Reliance Industries futures and options is {lot} shares. Prices on the option chain are quoted per share, so multiply by the lot size to get the contract value.'),
 ('What is the put to call ratio of Reliance?',f'The put to call ratio from the strikes shown here is {pcr:.2f}. {pcr_txt} It is an indicator and not investment advice.'),
 ('What is max pain for Reliance options?',f'Max pain is the strike at which option buyers as a group would lose the most at expiry. For the current expiry it is {maxpain}. It is a reference level and not a prediction.')]
fno_p='Futures and options on Reliance Industries trade on the NSE in fixed lots. Use the option chain to compare strikes, open interest and premiums, and read the put to call ratio as a sentiment indicator rather than a signal. Futures and options carry a high risk of loss, so check live prices on the trading platform before you place an order.'

sma50,sma200=SMA[50],SMA[200]
tech_edu=f'<section class="blk" id="tech-edu"><h2>How to read the Reliance technical indicators</h2><div class="edu"><p><strong>RSI (14).</strong> The Relative Strength Index compares the size of recent gains and losses on a scale of 0 to 100. A reading above 70 is usually called overbought and below 30 oversold. Reliance is at {rsi:.1f}, which is {rsi_lbl.lower()}.</p><p><strong>MACD (12, 26, 9).</strong> MACD is the difference between the 12-day and 26-day exponential moving averages. The signal line is a 9-day average of MACD, and the histogram is the gap between the two. The histogram for Reliance is {macd_v-macd_s:+.2f}, so momentum is currently {"positive" if macd_bull else "negative"}.</p><p><strong>Moving averages.</strong> A simple moving average (SMA) gives every day the same weight, while an exponential moving average (EMA) gives more weight to recent days. The 50-day SMA is ₹{inr(sma50)}, {"above" if sma50>sma200 else "below"} the 200-day SMA of ₹{inr(sma200)}. A 50-day average crossing above the 200-day is often called a golden cross, and crossing below it a death cross.</p><p><strong>Support, resistance and pivots.</strong> Support is a price level where buying has tended to appear, and resistance is a level where selling has tended to appear. Classic pivot points come from the previous session: pivot = (high + low + close) / 3, first resistance = 2 x pivot - low and first support = 2 x pivot - high.</p><p>Technical indicators describe past prices and do not predict future returns. Read them together with the fundamentals and your own risk limits.</p></div></section>'
dseq=sorted(divs)
trend=', '.join(f'₹{d_:g} in FY{str(y_)[2:]}' for y_,d_ in dseq)
ev_edu=f'<section class="blk" id="ev-edu"><h2>How Reliance dividends work</h2><div class="edu"><p>Reliance Industries paid {trend}. The dividend yield, which is the yearly dividend divided by the share price, is currently {fd["divYield"]:.2f}%.</p><p><strong>Key dates.</strong> The board recommends a dividend and shareholders approve it at the annual general meeting. The record date decides which shareholders are eligible. The ex-dividend date is the first day the share trades without the right to the upcoming dividend, so you need to hold the share before that date to receive it.</p><p><strong>Where the figures come from.</strong> Amounts are dividends per share from the consolidated reported results for each financial year ending in March. Check the exchange announcements for the exact record and payment dates.</p></div></section>'
fno_edu='<section class="blk" id="fno-edu"><h2>Understanding Reliance futures and options</h2><div class="edu"><p><strong>Futures</strong> are contracts to buy or sell Reliance at a fixed price on a future expiry date. They trade in fixed lots, so one contract covers a set number of shares. The gap between the futures price and the spot price is called the premium or discount.</p><p><strong>Options</strong> give the right, not the obligation, to buy (a call) or sell (a put) at a chosen strike price before expiry. The price paid for the option is the premium, and it depends on the spot price, the strike, the time left and implied volatility.</p><p><strong>Open interest (OI)</strong> is the number of contracts still open. The put to call ratio divides total put OI by total call OI, and traders read it as a sentiment indicator. Max pain is the strike at which option buyers as a group would lose the most at expiry.</p><p>Futures and options carry a high risk of loss and are not suitable for every investor. Read the risk disclosure document and check live prices on the trading platform before you place an order.</p></div></section>'
EDU_MAP={'technicals':tech_edu,'events':ev_edu,'fno':fno_edu}
LEARN={
 'performance':[('/blog/understanding-stock-market-circuit-breakers','Stock market circuit breakers explained'),('/blog/candlestick-patterns-for-traders','Candlestick patterns for traders')],
 'fundamentals':[('/blog/value-vs-growth-stocks','Value vs growth stocks'),('/blog/dividend-investing-explained','Dividend investing explained')],
 'about':[('/blog/what-are-blue-chip-stocks-and-why-they-are-popular','What are blue chip stocks'),('/blog/difference-between-nse-and-bse','Difference between NSE and BSE')],
 'shareholding':[('/blog/fii-vs-dii-indian-market','FII vs DII and the Indian market')],
 'tech-summary':[('/blog/price-action-trading','Price action trading'),('/blog/intraday-trading-strategies','Intraday trading strategies')],
 'mas':[('/blog/candlestick-patterns-for-traders','Candlestick patterns for traders')],
 'events-list':[('/blog/dividend-investing-explained','Dividend investing explained')],
 'fno-data':[('/blog/covered-call','Covered call'),('/blog/bull-call-spread','Bull call spread'),('/blog/iron-condor','Iron condor'),('/blog/long-straddle','Long straddle')],
 'how':[('/calculators/brokerage-calculator','Brokerage calculator'),('/calculators/sip-calculator','SIP calculator'),('/blog/what-are-different-types-of-stocks','Types of stocks')],
}
def add_learn(h):
    for sid,links in LEARN.items():
        tag='<p class="learn"><span>Learn more:</span>'+''.join(f'<a href="{u}">{t}</a>' for u,t in links)+'</p>'
        h=re.sub(r'(<section class="blk"[^>]*?id="'+sid+r'"[^>]*>.*?)(</section>)',lambda m:m.group(1)+tag+m.group(2),h,count=1,flags=re.S)
    return h
TABLINKS={'overview':('index.html','Reliance share price'),'technicals':('technicals.html','Technical analysis'),'fno':('fno.html','Futures and options'),'news':('news.html','Latest news'),'events':('events.html','Dividends and events')}
if not EX.get('news'): TABLINKS.pop('news')
def also_see(n):
    return '<p class="learn"><span>Also see:</span>'+''.join(f'<a href="{u}">{t}</a>' for k,(u,t) in TABLINKS.items() if k!=n)+'</p>'
H2MAP=[('Performance','Reliance share price performance'),('Market depth','Reliance market depth'),('Fundamentals','Reliance fundamentals'),('Financial performance','Reliance financial performance'),('About','About Reliance Industries'),('Shareholding pattern','Reliance shareholding pattern'),('Similar stocks','Stocks similar to Reliance'),('Summary','Reliance technical summary'),('Support and Resistance','Reliance support and resistance'),('Technical meters','Reliance technical meters'),('Pivot','Reliance pivot points'),('Indicators','Reliance technical indicators'),('Volume','Reliance delivery volume percentage'),('Moving averages','Reliance moving averages'),('Events','Reliance dividends and events'),('Open Interest (OI)','Reliance open interest (OI)'),('Option chain','Reliance option chain')]
GROUPS={'performance':'Price and trading','fundamentals':'Valuation and financials','shareholding':'Company and ownership','peers':'Compare with peers','about-price':'Summary and guides','tech-summary':'Signals','vol':'Volume and trend','events-list':'Dividends and events','fno-data':'Open interest and contracts','meters':'Indicators','pivots':'Support and resistance','tech-about':'About this analysis','ev-about':'About dividends','fno-about':'About futures and options','news-list':'Latest headlines','news-about':'About this page'}
def group(h):
    for sid,lab in GROUPS.items():
        h=re.sub(r'<section class="blk"([^>]*?)id="'+sid+'"',lambda m:'<section class="blk" data-g'+m.group(1)+'id="'+sid+'"',h,count=1)
    return h.replace('<div class="tc2"','<div class="tc2" data-g',1)
def retitle(h):
    for old,new in H2MAP:
        h=re.sub(r'(<h2[^>]*>)\s*'+re.escape(old)+r'(?=[\s<])',lambda m:m.group(1)+new,h)
    return h
def faq_block(items): return '<div class="faq">'+''.join(f'<details{" open" if i==0 else ""}><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>' for i,(q,a) in enumerate(items))+'</div>'
PAGES={
 'overview':dict(title=title,desc=desc,h1='Reliance Industries <span class="h1s">Share Price</span>',name='Overview',faq=faqs,extra=''),
 'technicals':dict(title='Reliance Technical Analysis: RSI, MACD, Averages | Indiabulls',desc=f'Reliance Industries technical analysis: RSI {rsi:.1f} ({rsi_lbl.lower()}), MACD {"bullish" if macd_bull else "bearish"}, support and resistance levels, SMA and EMA moving averages.',h1='Reliance Industries <span class="h1s">Technical Analysis</span>',name='Technicals',faq=tech_faq,extra=f'<section class="blk" id="tech-about"><h2>Reliance technical analysis today</h2><p class="seo">{tech_p}</p>{faq_block(tech_faq)}</section>'),
 'events':dict(title='Reliance Dividend History & Events | Indiabulls',desc=f'Reliance Industries dividend history: ₹{divs[0][1]:g} per share for FY{str(divs[0][0])[2:]}, yield {fd["divYield"]:.2f}%. Corporate events and dividend per share by year.',h1='Reliance Industries <span class="h1s">Dividends &amp; Events</span>',name='Events',faq=ev_faq,extra=f'<section class="blk" id="ev-about"><h2>Reliance dividend history</h2><p class="seo">{ev_p}</p>{faq_block(ev_faq)}</section>'),
 'fno':dict(title='Reliance F&O: Option Chain, Futures, OI | Indiabulls',desc='Reliance Industries futures and options: option chain, open interest, put to call ratio, futures prices and the most active contracts.',h1='Reliance Industries <span class="h1s">Futures &amp; Options</span>',name='F&amp;O',faq=fno_faq,extra=f'<section class="blk" id="fno-about"><h2>About Reliance futures and options</h2><p class="seo">{fno_p}</p>{faq_block(fno_faq)}</section>'),
}
if EX.get('news'):
    PAGES['news']=dict(title='Reliance Industries News Today: Latest Headlines | Indiabulls',desc=f'Latest Reliance Industries (RELIANCE) news and market headlines from leading sources, with the live share price ₹{inr(ltp)} and related analysis.',h1='Reliance Industries <span class="h1s">News</span>',name='News',faq=None,extra='<section class="blk" id="news-about"><h2>About Reliance Industries news</h2><p class="seo">This page collects recent headlines on Reliance Industries from business news sources, covering results, brokerage views, Jio and retail updates, and new energy projects. Read them together with the <a href="@@TAB:overview@@">share price and fundamentals</a>, the <a href="@@TAB:technicals@@">technical analysis</a> and the <a href="@@TAB:events@@">dividend and events calendar</a>. Headlines are for information and are not investment advice.</p></section>')
ORDER=[n for n in ('overview','technicals','fno','news','events') if n in PAGES]
def url_of(n): return BASE if n=='overview' else f'{BASE}/{n}'
EYEBROW={'analyst':'Targets','depth':'Order book','performance':'Price action','fundamentals':'Valuation','financials':'Results','about':'Company','shareholding':'Ownership','mf':'Funds','peers':'Compare','tech-summary':'Signals','vol':'Activity','mas':'Trend','events-list':'Calendar','fno-data':'Derivatives','faq':'Help','about-price':'Summary','how':'Guide','tech-about':'Insight','ev-about':'Insight','fno-about':'Insight','news-list':'Latest'}
def restyle(h):
    return re.sub(r'(<section class="blk"[^>]*?) style="padding-top:28px"',r'\1',h)
def make_page(n):
    pg=PAGES[n]; h=add_learn(retitle(restyle(HTML)))
    for k in ORDER:
        if k!=n: h=re.sub(r'<!--P:'+k+r'-->.*?<!--/P:'+k+r'-->','',h,flags=re.S)
    h=re.sub(r'<!--/?P:\w+-->','',h)
    if n=='overview': h=h.replace('<!--O-->','').replace('<!--/O-->','').replace('</main>',also_see('overview')+'</main>',1)
    else: h=re.sub(r'<!--O-->.*?<!--/O-->',lambda m:pg['extra']+EDU_MAP.get(n,'')+also_see(n),h,flags=re.S)
    for k in ORDER:
        h=h.replace(f'@@TAB:{k}@@',FILES[k]).replace(f'@@CUR:{k}@@','aria-current="page"' if k==n else '')
    u=url_of(n); t=pg['title']; d=pg['desc']
    h=re.sub(r'<title>.*?</title>','<title>'+html.escape(t,quote=False)+'</title>',h,count=1)
    h=re.sub(r'(<meta name="description" content=")[^"]*(")',lambda m:m.group(1)+html.escape(d)+m.group(2),h,count=1)
    h=re.sub(r'(rel="canonical" href=")[^"]*(")',lambda m:m.group(1)+u+m.group(2),h,count=1)
    h=re.sub(r'(hreflang="en-in" href=")[^"]*(")',lambda m:m.group(1)+u+m.group(2),h,count=1)
    h=re.sub(r'(hreflang="x-default" href=")[^"]*(")',lambda m:m.group(1)+u+m.group(2),h,count=1)
    h=re.sub(r'(property="og:url" content=")[^"]*(")',lambda m:m.group(1)+u+m.group(2),h,count=1)
    h=re.sub(r'(property="og:title" content=")[^"]*(")',lambda m:m.group(1)+html.escape(t.replace(' | Indiabulls',''))+m.group(2),h,count=1)
    h=re.sub(r'(name="twitter:title" content=")[^"]*(")',lambda m:m.group(1)+html.escape(t.replace(' | Indiabulls',''))+m.group(2),h,count=1)
    h=re.sub(r'(property="og:description" content=")[^"]*(")',lambda m:m.group(1)+html.escape(d)+m.group(2),h,count=1)
    h=re.sub(r'(name="twitter:description" content=")[^"]*(")',lambda m:m.group(1)+html.escape(d)+m.group(2),h,count=1)
    h=h.replace('<meta name="theme-color"','<meta property="og:updated_time" content="'+ts.replace(' ','T')+'+05:30" />\n<meta name="theme-color"',1)
    h=h.replace('<h1>Reliance Industries <span class="h1s">Share Price</span></h1>','<h1>'+pg['h1']+'</h1>')
    if n!='overview':
        h=h.replace('<span aria-current="page">Reliance Industries</span></nav>','<a href="index.html">Reliance Industries</a><span>›</span><span aria-current="page">'+pg['name']+'</span></nav>',1)
    L=json.loads(LD)
    for node in L['@graph']:
        if node['@type']=='BreadcrumbList':
            items=node['itemListElement']
            if n!='overview': items.append({'@type':'ListItem','position':4,'name':re.sub('&amp;','&',pg['name']),'item':u})
        if node['@type']=='WebPage': node['url']=u; node['name']=t; node['@id']=u+'#webpage'
    pub={'@type':'Organization','@id':'https://www.indiabullssecurities.com/#org','name':'Indiabulls Securities','url':'https://www.indiabullssecurities.com/','logo':{'@type':'ImageObject','url':'https://image.indiabullssecurities.com/prelogin/assets/images/ib_logo_lightbg.svg'}}
    for node in L['@graph']:
        if node['@type']=='WebPage':
            node['publisher']={'@id':pub['@id']}; node['primaryImageOfPage']={'@type':'ImageObject','url':'https://www.indiabullssecurities.com/og/stock/reliance-industries-ltd.png','width':1200,'height':630}; node['description']=d
        if node['@type']=='Corporation':
            node['url']='https://www.ril.com'; node['sameAs']=['https://en.wikipedia.org/wiki/Reliance_Industries']; node['description']='Indian conglomerate with businesses in oil to chemicals, oil and gas, retail, digital services and new energy.'
    L['@graph'].append(pub)
    L['@graph']=[x for x in L['@graph'] if x['@type']!='FAQPage']
    if pg.get('faq'): L['@graph'].append({'@type':'FAQPage','mainEntity':[{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':a}} for q,a in pg['faq']]})
    h=re.sub(r'(<script type="application/ld\+json">).*?(</script>)',lambda m:m.group(1)+'\n'+json.dumps(L,ensure_ascii=False,indent=1)+'\n'+m.group(2),h,count=1,flags=re.S)
    h=group(h)
    return h
import os as _os, shutil as _sh
OUT=R+'../stock-page/'; _os.makedirs(OUT,exist_ok=True)
_os.makedirs(OUT+'assets',exist_ok=True)
open(OUT+'assets/app.css','w').write(CSS_MIN); open(OUT+'assets/app.js','w').write(JS_MIN)
import shutil
for f in ('design-system.css','site.js','search-index.js'): shutil.copy(R+'../web-pages/assets/'+f, OUT+'assets/'+f)   # shared header/footer assets (run web/build.py first)
DS_PAD={'dpc','anr','fcard','news','shc','tc','qc','dch','fut'}; DS_FLUSH={'sc','tw','evc','allfin','howcard','evd'}
def add_ds(h):
    def f(m):
        toks=m.group(3).split()
        if 'dpw' in toks: return m.group(0)
        if 'pvc' in toks: return m.group(0).replace('class="'+m.group(3)+'"','class="'+m.group(3)+' ds-card"')
        else: pad=bool(DS_PAD&set(toks))
        if not (pad or DS_FLUSH&set(toks)): return m.group(0)
        return '<'+m.group(1)+m.group(2)+'class="'+m.group(3)+' ds-card'+(' ds-card-pad' if pad else '')+'"'
    return re.sub(r'<(div|details|article|section)([^>]*?)class="([^"]*)"',f,h)
for n in ORDER: open(OUT+FILES[n],'w').write(add_ds(make_page(n)))
_d=ts[:10]
open(OUT+'sitemap-reliance.xml','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{url_of(n)}</loc><lastmod>{_d}</lastmod><changefreq>hourly</changefreq><priority>{"0.9" if n=="overview" else "0.7"}</priority></url>\n' for n in ORDER)+'</urlset>\n')
open(OUT+'robots-snippet.txt','w').write('# Merge into the site robots.txt\nUser-agent: *\nAllow: /stock/\nSitemap: https://www.indiabullssecurities.com/sitemap-reliance.xml\n')
try: _sh.copy(R+'../og-reliance-industries-ltd.png',OUT+'og-reliance-industries-ltd.png')
except Exception: pass

print('built',len(HTML),'ltp',ltp,'verdict',verdict,n_bull,n_neu,n_bear,'macd',round(macd_v,2),round(macd_s,2))

print('pages:',', '.join(FILES[n] for n in ORDER))
import subprocess,sys;subprocess.run([sys.executable,os.path.join(os.path.dirname(os.path.abspath(__file__)),'css_prune.py')],check=True)
