"""Calculator pages: 24 calculator types plus bank/AMC variants, one config-driven engine (js/calc.js) and one page template.
Each type below is a config dict (fields, result layout, content) plus a reference formula in PY that mirrors the formula in js/calc.js.
PY is used for the worked examples at build time and by the test script. Live content (titles, descriptions, FAQs) is in calc_data.json."""
import json, math, os, re, datetime
from shell import *
from data import inr, CALCS, LEARN, CALC_ICON
import pages_a

HERE = os.path.dirname(os.path.abspath(__file__))
LIVE = json.load(open(os.path.join(HERE, 'calc_data.json'), encoding='utf-8'))   # slug -> title, desc, faqs, name (read from the live site on 09 Dec 2026)
ASOF = '09 Dec 2026'

# ------------------------------------------------------------------ small helpers
def rs(x, d=0): return '₹' + inr(round(x, d), d)
def cmp_(n):
    return f'₹{n/1e7:g} Cr' if n >= 1e7 else f'₹{n/1e5:g} L' if n >= 1e5 else f'₹{inr(n)}'
def R(id, label, v, mn, mx, step=1, pre='', post='', lo=None, hi=None, hmax=None, note='', **kw):
    d = dict(id=id, kind='range', label=label, v=v, min=mn, max=mx, step=step, pre=pre, post=post, hmax=hmax or mx, note=note,
             lo=lo if lo is not None else (cmp_(mn) if pre else f'{mn:g}{post}'), hi=hi if hi is not None else (cmp_(mx) if pre else f'{mx:g}{post}'))
    d.update(kw); return d
def AMT(id, label, v, mn, mx, step, hmax=None, **kw): return R(id, label, v, mn, mx, step, pre='₹', hmax=hmax or mx, **kw)
def PCT(id, label, v, mn, mx, step=0.5, **kw):
    lo = kw.pop('lo', f'{mn:g}%')
    hi = kw.pop('hi', f'{mx:g}%')
    return R(id, label, v, mn, mx, step, post='%', lo=lo, hi=hi, **kw)
def YRS(id, label, v, mn, mx, **kw):
    lo = kw.pop('lo', f'{mn} yr')
    hi = kw.pop('hi', f'{mx} yr')
    return R(id, label, v, mn, mx, 1, post='Yr', lo=lo, hi=hi, int=True, **kw)
def TEN(label='Time period', v=5, ymax=10, mmax=None, id='ten'):
    mmax = mmax or ymax * 12
    return dict(id=id, kind='range', label=label, v=v, pre='', post='', note='', units=dict(v='y', opts=[
        ['y', 'Years', dict(min=1, max=ymax, step=1, lo='1 yr', hi=f'{ymax} yr', hmax=ymax)],
        ['m', 'Months', dict(min=1, max=mmax, step=1, lo='1 mo', hi=f'{mmax} mo', hmax=mmax)]]))
def CH(id, label, v, opts, **kw): d = dict(id=id, kind='chips', label=label, v=v, opts=[list(o) for o in opts]); d.update(kw); return d
def SEL(id, label, v, opts, **kw): d = dict(id=id, kind='select', label=label, v=v, opts=[list(o) for o in opts]); d.update(kw); return d

# ------------------------------------------------------------------ reference formulas (mirror js/calc.js)
def _mr(r): return (1 + r / 100) ** (1 / 12) - 1
def _due(P, i, n): return P * n if not i else P * (((1 + i) ** n - 1) / i) * (1 + i)
def _yrs(v, k='ten'): return v[k] / 12 if v.get(k + '_u') == 'm' else v[k]

def py_fd(v):
    P, r, T, m = v['amount'], v['rate'] / 100, _yrs(v), v['comp']
    if m == '0': mat = P * (1 + r * T)
    elif m == 'p': mat = P + P * ((1 + r / 4) ** 4 - 1) * T
    else: n = int(m); mat = P * (1 + r / n) ** (n * T)
    return dict(inv=P, int=mat - P, mat=mat, ey=((mat / P) ** (1 / T) - 1) * 100)
def py_rd(v):
    P, r, n = v['amount'], v['rate'] / 100, max(1, round(_yrs(v) * 12))
    g = (1 + r / 4) ** (1 / 3); mat = sum(P * g ** (n - k) for k in range(n))
    return dict(inv=P * n, int=mat - P * n, mat=mat)
def _ledger(P, r, years, dep):
    b = inv = 0
    for k in range(1, years + 1):
        d = P if k <= dep else 0; b = (b + d) * (1 + r); inv += d
    return inv, b
def py_ppf(v):
    inv, b = _ledger(v['amount'], v['rate'] / 100, v['ten'], v['ten']); return dict(inv=inv, int=b - inv, mat=b)
def py_ssy(v):
    inv, b = _ledger(v['amount'], v['rate'] / 100, 21, 15); return dict(inv=inv, int=b - inv, mat=b, myear=f"{v['year'] + 21} (girl's age: {v['age'] + 21})")
def py_epf(v):
    bal = emp = er = intr = 0; sal = v['salary']
    for _ in range(v['age'], 58):
        e = sal * v['pct'] / 100; c = 0.12 * sal - 1250 if sal > 15000 else 0.0367 * sal; acc = 0
        for _m in range(12):
            bal += e + c; acc += bal * v['rate'] / 1200
        bal += acc; emp += e * 12; er += c * 12; intr += acc; sal *= 1 + v['grow'] / 100
    return dict(corpus=bal, emp=emp, er=er, int=intr, inv=emp + er)
def py_nps(v):
    n = (60 - v['age']) * 12; i = _mr(v['rate']); corpus = _due(v['amount'], i, n); ann = corpus * v['ann'] / 100
    return dict(corpus=corpus, inv=v['amount'] * n, ret=corpus - v['amount'] * n, lump=corpus - ann, ann=ann, pension=ann * v['annrate'] / 100 / 12)
def py_lump(v):
    t = v['amount'] * (1 + v['rate'] / 100) ** v['years']; return dict(inv=v['amount'], ret=t - v['amount'], tot=t)
def py_step(v):
    i = _mr(v['rate']); b = inv = 0; a = v['amount']
    for _ in range(v['years']):
        for _m in range(12): b = (b + a) * (1 + i); inv += a
        a *= 1 + v['step'] / 100
    return dict(inv=inv, ret=b - inv, tot=b)
def py_swp(v):
    i = _mr(v['rate']); b = v['amount']; wd = 0
    for _ in range(v['years'] * 12):
        if b <= 0: continue
        b *= 1 + i; t = min(v['wd'], b); b -= t; wd += t
        if b <= 1e-6: b = 0
    return dict(inv=v['amount'], wd=wd, fin=b, gain=b + wd - v['amount'])
def py_cagr(v):
    r = v['fin'] / v['init']; return dict(abs=(r - 1) * 100, cagr=(r ** (1 / v['years']) - 1) * 100, gain=v['fin'] - v['init'])
def py_infl(v):
    f = v['amount'] * (1 + v['rate'] / 100) ** v['years']; return dict(cur=v['amount'], incr=f - v['amount'], fut=f, power=v['amount'] / (1 + v['rate'] / 100) ** v['years'])
def py_emi(v):
    P, i, n = v['amount'], v['rate'] / 1200, max(1, round(_yrs(v) * 12))
    e = P * i * (1 + i) ** n / ((1 + i) ** n - 1) if i else P / n
    return dict(emi=e, principal=P, int=e * n - P, total=e * n)
def py_gst(v):
    r = (v['crate'] if v['rate'] == 'c' else float(v['rate'])) / 100
    if v['mode'] == 'add': base = v['amount']; g = base * r; tot = base + g
    else: tot = v['amount']; base = tot / (1 + r); g = tot - base
    inter = v['supply'] == 'inter'
    return dict(base=base, cgst=0 if inter else g / 2, sgst=0 if inter else g / 2, igst=g if inter else 0, gst=g, total=tot)
def py_hra(v):
    c1 = v['hra']; c2 = max(0, v['rent'] - 0.1 * v['basic']); c3 = v['basic'] * (0.5 if v['city'] == 'metro' else 0.4)
    ex = min(c1, c2, c3); return dict(c1=c1, c2=c2, c3=c3, ex=ex, tx=v['hra'] - ex, pct=ex / v['hra'] * 100 if v['hra'] else 0)
def py_stock(v):
    q = sum(r['q'] for r in v['buys'] if r['p'] > 0 and r['q'] > 0); a = sum(r['p'] * r['q'] for r in v['buys'] if r['p'] > 0 and r['q'] > 0)
    o = dict(qty=q, amt=a, avg=a / q if q else 0)
    if v.get('cmp', 0) > 0 and q: o.update(val=q * v['cmp'], pnl=q * v['cmp'] - a, pnlp=(q * v['cmp'] - a) / a * 100)
    return o
SEG = {  # rates as listed on the Indiabulls pricing page (brokerage rule, STT buy/sell %, exchange txn %, stamp % on buy, SEBI per crore)
    'delivery': ('cap', (0.1, 0.1), {'nse': 0.00307, 'bse': 0.00375}, 0.015, 10), 'intraday': ('cap', (0, 0.025), {'nse': 0.00307, 'bse': 0.00375}, 0.003, 10),
    'futures': ('cap', (0, 0.05), {'nse': 0.00183, 'bse': 0}, 0.002, 10), 'options': ('cap', (0, 0.15), {'nse': 0.03553, 'bse': 0.0325}, 0.003, 10),
    'cfut': ('cap', (0, 0), {'nse': 0.0004, 'bse': 0.0004}, 0.0001, 10), 'copt': ('cap', (0, 0), {'nse': 0.0331, 'bse': 0.0331}, 0.0001, 10),
    'mfut': ('cap', (0, 0.01), {'nse': 0.0021, 'bse': 0.0021}, 0.002, 5), 'mopt': ('cap', (0, 0.05), {'nse': 0.0418, 'bse': 0.0418}, 0.003, 5)}
def py_brk(v):
    b, stt, txn, stamp, sebi = SEG[v['seg']]; ex = 'nse' if v['seg'] in ('cfut', 'copt', 'mfut', 'mopt') else v['ex']
    bv, sv = v['buy'] * v['qty'], v['sell'] * v['qty']; t = bv + sv
    f = lambda x: 0 if x <= 0 else (11 if b == 'flat' else min(x * 0.025, 11))
    brk = f(bv) + f(sv); s = bv * stt[0] / 100 + sv * stt[1] / 100; tx = t * txn[ex] / 100; sb = t * sebi / 1e7
    g = 0.18 * (brk + sb + tx); st = bv * stamp / 100; ch = brk + s + tx + g + sb + st
    return dict(bv=bv, sv=sv, turn=t, pnl=sv - bv, charges=ch, brokerage=brk, nonbrk=ch - brk, stt=s, txn=tx, sebi=sb, gst=g, stamp=st, net=sv - bv - ch, be=ch / v['qty'] if v['qty'] else 0)
def _ncdf(x): return 0.5 * (1 + math.erf(x / math.sqrt(2)))
def py_greeks(v):
    S, K, s, r, q = v['spot'], v['strike'], v['vol'] / 100, v['rate'] / 100, v['div'] / 100; days = v['days']
    T = max(days, 0.5) / 365; sq = s * math.sqrt(T); d1 = (math.log(S / K) + (r - q + s * s / 2) * T) / sq; d2 = d1 - sq
    eq, er = math.exp(-q * T), math.exp(-r * T); pdf = math.exp(-d1 * d1 / 2) / math.sqrt(2 * math.pi); th = -S * eq * pdf * s / (2 * math.sqrt(T))
    return dict(days=days, d1=d1, d2=d2, price_c=S * eq * _ncdf(d1) - K * er * _ncdf(d2), price_p=K * er * _ncdf(-d2) - S * eq * _ncdf(-d1),
                delta_c=eq * _ncdf(d1), delta_p=-eq * _ncdf(-d1), gamma_c=eq * pdf / (S * sq), gamma_p=eq * pdf / (S * sq),
                theta_c=(th - r * K * er * _ncdf(d2) + q * S * eq * _ncdf(d1)) / 365, theta_p=(th + r * K * er * _ncdf(-d2) - q * S * eq * _ncdf(-d1)) / 365,
                vega_c=S * eq * pdf * math.sqrt(T) / 100, vega_p=S * eq * pdf * math.sqrt(T) / 100, rho_c=K * T * er * _ncdf(d2) / 100, rho_p=-K * T * er * _ncdf(-d2) / 100)
def py_margin(v):
    span = expo = prem = notional = 0
    under = float(v.get('under', 0) or 0)
    lot = float(v.get('lot', 0) or 0)
    span_pct = float(v.get('span', 0) or 0)
    expo_pct = float(v.get('expo', 0) or 0)
    for l in v['legs']:
        qty = float(l.get('lots', 0) or 0) * lot
        if qty <= 0:
            continue
        px = float(l.get('px', 0) or 0)
        if l['type'] != 'fut' and l['side'] == 'buy':
            prem += px * qty
            continue
        n = under * qty
        notional += n
        span += n * span_pct / 100
        expo += n * expo_pct / 100
    return dict(span=span, expo=expo, total=span + expo, prem=prem, notional=notional, req=span + expo + prem)
OLD = {'below60': [(0, 250000, 0), (250000, 500000, 5), (500000, 1000000, 20), (1000000, None, 30)], 's60': [(0, 300000, 0), (300000, 500000, 5), (500000, 1000000, 20), (1000000, None, 30)],
       's80': [(0, 500000, 0), (500000, 1000000, 20), (1000000, None, 30)]}
NEW_A = [(0, 300000, 0), (300000, 700000, 5), (700000, 1000000, 10), (1000000, 1200000, 15), (1200000, 1500000, 20), (1500000, None, 30)]
NEW_B = [(0, 400000, 0), (400000, 800000, 5), (800000, 1200000, 10), (1200000, 1600000, 15), (1600000, 2000000, 20), (2000000, 2400000, 25), (2400000, None, 30)]
SUR = [(5e6, 1e7, 10), (1e7, 2e7, 15), (2e7, 5e7, 25), (5e7, None, 37)]
def _slab(inc, slabs):
    return sum((min(inc, hi if hi is not None else 1e30) - lo) * r / 100 for lo, hi, r in slabs if inc > lo)
def _tax(regime, v):
    gross = v['salary'] + v['other']; new = regime == 'new'
    if new:
        slabs = NEW_A if v['fy'] == '2024-25' else NEW_B; reb = (700000, 25000) if v['fy'] == '2024-25' else (1200000, 60000); std = min(75000, v['salary']); ded = 0
    else:
        slabs = OLD[v['age']]; reb = (500000, 12500); std = min(50000, v['salary']); cap = 10000 if v['age'] == 'below60' else 50000
        ded = min(v['d80c'], 150000) + min(v['d80d'], 100000) + min(v['d80ccd'], 50000) + min(v['dhra'], gross) + min(v['d24b'], 200000) + min(v['dtta'], cap) + min(v['dother'], gross)
    taxable = max(0, gross - std - ded); tax = _slab(taxable, slabs)
    if taxable <= reb[0]: rebate = min(tax, reb[1])
    elif new: rebate = max(0, tax - min(tax, taxable - reb[0]))
    else: rebate = 0
    after = tax - rebate; rate = 0; start = None; prev = 0
    for lo, hi, r in SUR:
        if taxable > lo:
            rt = min(r, 25) if new else r
            if rt != rate: start, prev = lo, rate
            rate = rt
    sc = 0
    if rate:
        sc = after * rate / 100; t_at = _slab(start, slabs); lim = t_at + t_at * prev / 100 + (taxable - start)
        if after + sc > lim: sc = max(0, lim - after)
    cess = (after + sc) * 0.04; total = after + sc + cess
    return dict(taxable=taxable, tax=tax, rebate=rebate, sur=sc, cess=cess, total=total, eff=total / gross * 100 if gross else 0, inhand=(gross - total) / 12, gross=gross)
def py_tax(v):
    o, n = _tax('old', v), _tax('new', v); out = {k + '_o': x for k, x in o.items()}; out.update({k + '_n': x for k, x in n.items()})
    out['save'] = abs(o['total'] - n['total']); out['best'] = 'New regime' if n['total'] <= o['total'] else 'Old regime'; return out
def py_retire(v):
    n = v['ret'] - v['age']; L = v['life'] - v['ret']; infl, post, pre = v['infl'] / 100, v['post'] / 100, v['pre'] / 100
    exp_r = v['exp'] * (1 + infl) ** n; corpus = sum(exp_r * 12 * (1 + infl) ** k / (1 + post) ** (k + 1) for k in range(L))
    fv = v['save'] * (1 + pre) ** n; gap = max(0, corpus - fv); sip = gap / _due(1, v['pre'] / 1200, n * 12)
    return dict(expR=exp_r, corpus=corpus, fvEx=fv, sip=sip, gap=gap)
def py_goal(v):
    infl, r, n = v['infl'] / 100, v['rate'] / 100, v['years']; fut = v['cost'] * (1 + infl) ** n; fv = v['save'] * (1 + r) ** n; gap = max(0, fut - fv)
    return dict(fut=fut, fvEx=fv, covered=min(100, fv / fut * 100), sip=gap / _due(1, v['rate'] / 1200, n * 12), lump=gap / (1 + r) ** n, gap=gap)
PY = dict(fd=py_fd, rd=py_rd, ppf=py_ppf, ssy=py_ssy, epf=py_epf, nps=py_nps, lump=py_lump, step=py_step, swp=py_swp, cagr=py_cagr, infl=py_infl, emi=py_emi, gst=py_gst,
          hra=py_hra, stock=py_stock, brk=py_brk, greeks=py_greeks, margin=py_margin, tax=py_tax, retire=py_retire, goal=py_goal)

# ------------------------------------------------------------------ type configs
INV_CTA = ('Start investing with Indiabulls', 'mutual-fund.html', 'Explore mutual funds')
LOAN_CTA = ('Open free account', None, None)
GROWTH_TABLE = ('Year-wise growth', [('Year', 'num'), ('Invested', 'inr'), ('Returns', 'inr'), ('Total value', 'inr')])

def _def(fields):
    """default values keyed by field id (also tenure unit), used for worked examples and tests"""
    d = {}
    for f in fields:
        if f['kind'] == 'rows': d[f['id']] = [dict(r) for r in f['defaults']]
        else: d[f['id']] = f['v']
        if f.get('units'): d[f['id'] + '_u'] = f['units']['v']
    return d

DISC_INV = 'Returns are estimates and not guaranteed. Mutual fund investments are subject to market risks. Read all scheme related documents carefully.'
DISC_FIX = 'This is an estimate using the rate you enter. Banks revise rates from time to time, so check the current rate with your bank. Indiabulls Securities does not accept deposits.'
DISC_LOAN = 'An estimate for a fixed-rate loan with equal monthly instalments. Your lender may add processing fees, insurance or a floating rate, so the real schedule can differ.'
DISC_TAX = 'For general information only and not tax advice. Check the rules for your year and consult a tax adviser before you file.'

T = {}
def add(id, **k):
    k['js'] = k.get('js', id)
    T[id] = k

add('fd', slug='fd-calculator', name='FD calculator', cat='Save', icon='wallet', h2='Estimate your maturity value',
    sub='Enter your deposit, interest rate and tenure to see the maturity value and interest on a fixed deposit, with compounding by frequency.',
    fields=[AMT('amount', 'Total investment', 100000, 1000, 10000000, 1000, hmax=100000000, hi='₹1 Cr'),
            PCT('rate', 'Rate of interest (p.a.)', 7, 1, 15, 0.05), TEN('Time period', 5, 10),
            CH('comp', 'Compounding', '4', [('4', 'Quarterly'), ('12', 'Monthly'), ('2', 'Half-yearly'), ('1', 'Yearly'), ('0', 'Simple')], note='Most banks compound a cumulative FD every quarter.')],
    head=('mat', 'Maturity value', 'inr'), tiles=[('inv', 'Invested amount', 'inr'), ('int', 'Total interest', 'inr'), ('ey', 'Effective yield a year', 'pct')],
    split=('Invested amount', 'Total interest', 'bar'), chart=dict(title='Invested amount and interest by year', a='Invested amount', b='Interest earned'),
    table=('Year-wise growth', [('Year', 'str'), ('Opening balance', 'inr'), ('Interest', 'inr'), ('Closing balance', 'inr')]),
    how=['A cumulative fixed deposit pays no interest along the way. Each period the interest is added to the balance, and the next period earns interest on the larger balance. That is compounding.',
         'The more often interest is compounded, the higher the maturity value for the same rate. Choose the frequency your bank uses. Most banks compound a cumulative FD every quarter.'],
    formula='A = P × (1 + r ÷ n) ^ (n × t)', vars=['<strong>A</strong> is the maturity amount.', '<strong>P</strong> is the amount you deposit.', '<strong>r</strong> is the annual interest rate as a decimal (7% is 0.07).',
                                                 '<strong>n</strong> is how many times a year interest compounds (4 for quarterly).', '<strong>t</strong> is the tenure in years.'],
    ex=lambda v, o: f"A deposit of {rs(v['amount'])} at {v['rate']:g}% a year for {v['ten']} years, compounded quarterly, grows to {rs(o['mat'])}. The interest earned is {rs(o['int'])}.",
    cta=INV_CTA, disc=DISC_FIX, rel=['rd-calculator', 'ppf-calculator', 'sip-calculator', 'lumpsum-calculator', 'cagr-calculator', 'inflation-calculator'])

add('rd', slug='rd-calculator', name='RD calculator', cat='Save', icon='wallet', h2='Estimate your maturity value',
    sub='Enter your monthly deposit, interest rate and tenure to see what a recurring deposit grows to, with interest compounded quarterly.',
    fields=[AMT('amount', 'Monthly investment', 5000, 100, 1000000, 100, hi='₹10 L'), PCT('rate', 'Rate of interest (p.a.)', 7, 1, 15, 0.05), TEN('Time period', 5, 10)],
    head=('mat', 'Maturity value', 'inr'), tiles=[('inv', 'Invested amount', 'inr'), ('int', 'Total interest', 'inr')],
    split=('Invested amount', 'Total interest', 'bar'), chart=dict(title='Deposits and interest by year', a='Deposits', b='Interest earned'),
    table=('Year-wise growth', [('Year', 'str'), ('Opening balance', 'inr'), ('Deposits', 'inr'), ('Interest', 'inr'), ('Closing balance', 'inr')]),
    how=['In a recurring deposit you put in a fixed amount every month. Each instalment earns interest from the day it goes in until maturity, compounded every quarter.',
         'So the first deposit earns for the whole tenure and the last one earns for a single month. The maturity value is the sum of all deposits plus all that interest.'],
    formula='M = Σ P × (1 + r ÷ 4) ^ (4 × k ÷ 12)', vars=['<strong>M</strong> is the maturity amount.', '<strong>P</strong> is the monthly deposit.', '<strong>r</strong> is the annual interest rate as a decimal.',
                                                          '<strong>k</strong> is the number of months an instalment stays invested. The sum runs over every instalment.'],
    ex=lambda v, o: f"A monthly deposit of {rs(v['amount'])} at {v['rate']:g}% for {v['ten']} years means {rs(o['inv'])} deposited. It matures at {rs(o['mat'])}, which includes {rs(o['int'])} of interest.",
    cta=INV_CTA, disc=DISC_FIX, rel=['fd-calculator', 'ppf-calculator', 'sip-calculator', 'step-up-sip-calculator', 'goal-planning-calculator', 'cagr-calculator'])

PPF_FACTS = [('percent', 'Section 80C deduction', 'Your yearly PPF deposit qualifies for a tax deduction of up to ₹1,50,000 under Section 80C of the Income Tax Act.'),
             ('shield', 'EEE tax status', 'PPF enjoys Exempt-Exempt-Exempt status. The deposit, the interest earned and the maturity amount are all tax-free.'),
             ('lock', '15-year lock-in', 'The account matures after 15 financial years from the year of opening, extendable in blocks of 5 years thereafter.'),
             ('wallet', 'Partial withdrawal', 'One partial withdrawal is allowed every year from the 7th financial year onward, subject to prescribed limits.')]
add('ppf', slug='ppf-calculator', name='PPF calculator', cat='Save', icon='wallet', h2='Estimate your PPF maturity value',
    sub='Enter your yearly deposit and tenure to see the maturity value and tax-free interest on your Public Provident Fund.',
    fields=[AMT('amount', 'Yearly investment', 10000, 500, 150000, 500, note='Statutory limit under Section 80C: ₹500 to ₹1,50,000 per financial year.', hi='₹1,50,000'),
            R('ten', 'Tenure', 15, 15, 50, 5, post='Yr', lo='15 yr', hi='50 yr', snap=5, note='15 years, then extend in blocks of 5 years.'),
            PCT('rate', 'Rate of interest (p.a.)', 7.1, 1, 15, 0.1, note='7.1% is the rate notified for July to September 2026. The government revises it every quarter.')],
    head=('mat', 'Maturity value', 'inr'), tiles=[('inv', 'Total invested', 'inr'), ('int', 'Interest earned', 'inr')],
    split=('Total invested', 'Interest earned', 'bar'), chart=dict(title='Balance growth by year', a='Total invested', b='Interest earned'),
    table=('Year-wise ledger', [('Year', 'num'), ('Opening balance', 'inr'), ('Deposit', 'inr'), ('Interest', 'inr'), ('Closing balance', 'inr')]),
    how=['Each year you deposit up to ₹1,50,000. Interest is added once a year and earns interest in the following years. The calculator assumes the whole yearly deposit goes in at the start of the year.',
         'The rate is set by the government every quarter and is the same at every bank and post office.'],
    formula='Closing balance = (Opening balance + Deposit) × (1 + r)', vars=['<strong>Opening balance</strong> is the closing balance of the year before.', '<strong>Deposit</strong> is your yearly investment.', '<strong>r</strong> is the PPF interest rate as a decimal.',
                                                                                'The closing balance of the last year is the maturity value.'],
    ex=lambda v, o: f"Depositing {rs(v['amount'])} a year for {v['ten']} years at {v['rate']:g}% means {rs(o['inv'])} invested. The account grows to {rs(o['mat'])}, of which {rs(o['int'])} is tax-free interest.",
    facts=PPF_FACTS, cta=INV_CTA, disc='PPF accounts are opened through banks and post offices. The rate is notified by the government every quarter and can change. This is an estimate.',
    rel=['sukanya-samriddhi-yojana-calculator', 'epf-calculator', 'nps-calculator', 'fd-calculator', 'rd-calculator', 'sip-calculator'])

add('ssy', slug='sukanya-samriddhi-yojana-calculator', name='Sukanya Samriddhi Yojana calculator', cat='Save', icon='wallet', h2='Estimate your SSY maturity value',
    sub="Enter your yearly deposit and your daughter's age to see the maturity value and tax-free interest of a Sukanya Samriddhi Yojana account.",
    fields=[AMT('amount', 'Yearly investment', 100000, 250, 150000, 250, hi='₹1,50,000'), YRS('age', "Girl child's age", 5, 0, 10),
            R('year', 'Account opening year', 2026, 2015, 2036, 1, lo='2015', hi='2036', int=True),
            PCT('rate', 'Rate of interest (p.a.)', 8.2, 1, 15, 0.1, note='8.2% is the rate shown on the live Indiabulls page on 09 Dec 2026. The government revises it every quarter.')],
    head=('mat', 'Maturity value', 'inr'), tiles=[('inv', 'Total invested', 'inr'), ('int', 'Interest earned', 'inr'), ('myear', 'Maturity year', 'str')],
    split=('Total invested', 'Interest earned', 'bar'), chart=dict(title='Balance growth over 21 years', a='Total invested', b='Interest earned', bandLabel='No new deposits (years 16 to 21)'),
    table=('Year-wise ledger', [('Year', 'num'), ('Opening balance', 'inr'), ('Deposit', 'inr'), ('Interest', 'inr'), ('Closing balance', 'inr')]),
    how=['You deposit every year for 15 years from opening the account. After that no new deposits are needed, but the balance keeps earning interest until the account matures 21 years after it was opened.',
         'Interest is compounded yearly. The shaded years in the chart are the years with no deposits.'],
    formula='Closing balance = (Opening balance + Deposit) × (1 + r)', vars=['<strong>Deposit</strong> is your yearly investment for years 1 to 15, and zero from year 16 to 21.', '<strong>r</strong> is the SSY interest rate as a decimal.',
                                                                                'The closing balance of year 21 is the maturity value.'],
    ex=lambda v, o: f"Depositing {rs(v['amount'])} a year for 15 years at {v['rate']:g}% means {rs(o['inv'])} invested. The account matures in {v['year'] + 21} at {rs(o['mat'])}, of which {rs(o['int'])} is tax-free interest.",
    facts=[('percent', 'Section 80C deduction', 'Your yearly SSY deposit qualifies for a tax deduction of up to ₹1,50,000 under Section 80C of the Income Tax Act.'),
           ('shield', 'EEE tax status', 'SSY enjoys Exempt-Exempt-Exempt status. The deposit, the interest earned and the maturity amount are all tax-free.'),
           ('clock', '15-year deposit, 21-year maturity', 'You deposit every year for 15 years from account opening. No further deposits are needed after that, but the balance keeps earning interest until the account matures 21 years after it was opened.'),
           ('gift', 'Partial withdrawal at 18', 'Once the girl turns 18, up to 50% of the previous year-end balance can be withdrawn for her higher education or marriage expenses.')],
    cta=INV_CTA, disc='SSY accounts are opened at post offices and authorised banks. The rate is notified by the government every quarter and can change. This is an estimate.',
    rel=['ppf-calculator', 'goal-planning-calculator', 'sip-calculator', 'fd-calculator', 'inflation-calculator', 'epf-calculator'])

add('epf', slug='epf-calculator', name='EPF calculator', cat='Save', icon='wallet', h2='Estimate your EPF corpus',
    sub='Enter your salary, age and contribution to estimate the Employee Provident Fund corpus you will have at retirement.',
    fields=[AMT('salary', 'Monthly salary (Basic + DA)', 30000, 1000, 500000, 1000), YRS('age', 'Your age', 30, 15, 58),
            PCT('pct', 'Your contribution to EPF', 12, 12, 20, 1, int=True, note='EPFO mandates a minimum of 12%.'),
            PCT('grow', 'Annual increase in salary', 5, 0, 15, 0.5),
            PCT('rate', 'Rate of interest (p.a.)', 8.25, 1, 15, 0.05, note='8.25% as declared by EPFO for FY 2025-26. EPFO reviews it every year.')],
    head=('corpus', 'You will have accumulated by the time you retire', 'inr'), tiles=[('emp', 'Your contributions', 'inr'), ('er', 'Employer contributions to EPF', 'inr'), ('int', 'Interest earned', 'inr')],
    split=('Contributions', 'Interest earned', 'bar'), chart=dict(title='Contributions and interest by year', a='Contributions', b='Interest earned'),
    table=('Year-wise growth', [('Age', 'num'), ('Monthly salary', 'inr'), ('Your contribution', 'inr'), ('Employer contribution', 'inr'), ('Interest', 'inr'), ('Closing balance', 'inr')]),
    how=['You contribute a share of your Basic + DA every month (at least 12%). Your employer adds 12% of Basic + DA. Of that, part goes to the Employees\' Pension Scheme and the rest goes to your EPF.',
         'Interest is worked out on the monthly running balance and credited once a year. The calculator projects this to age 58, with your salary rising by the percentage you enter each year.'],
    formula='Employer share to EPF = 12% of Basic + DA − ₹1,250 (above ₹15,000 wage)', vars=['The EPS share is 8.33% of wages, capped at ₹1,250 a month (8.33% of the ₹15,000 wage ceiling).', 'Below ₹15,000 of Basic + DA, only 3.67% of wages goes to your EPF.',
                                                                                          'Interest each month = month-end balance × annual rate ÷ 12, added to the balance on 31 March.', 'Retirement age is taken as 58.'],
    ex=lambda v, o: f"With {rs(v['salary'])} Basic + DA at age {v['age']}, {v['pct']}% contribution and {v['grow']}% yearly raises, the EPF grows to about {rs(o['corpus'])} by age 58 at {v['rate']:g}% interest.",
    facts=[('shield', 'Tax treatment', 'Contributions qualify under Section 80C. Interest and maturity are generally tax-free. Interest on your own contributions above ₹2.5 lakh in a year is taxable.'),
           ('users', 'Who manages EPF', 'EPF is managed by the EPFO through your employer, not by Indiabulls Securities.')],
    cta=INV_CTA, disc='An estimate. EPFO declares the rate each year, and your actual contributions depend on your employer. This model ignores gaps in service and withdrawals.',
    rel=['nps-calculator', 'ppf-calculator', 'retirement-calculator', 'sip-calculator', 'inflation-calculator', 'goal-planning-calculator'])

add('nps', slug='nps-calculator', name='NPS calculator', cat='Save', icon='wallet', h2='Estimate your NPS corpus and pension',
    sub='Enter your monthly contribution and age to estimate your NPS corpus at 60, the lumpsum you can withdraw and your monthly pension.',
    fields=[AMT('amount', 'Monthly contribution', 5000, 500, 150000, 500), YRS('age', 'Current age', 30, 18, 65), PCT('rate', 'Expected return rate (p.a.)', 10, 5, 15, 0.5),
            PCT('ann', 'Annuity purchase', 40, 40, 100, 1, int=True, note='PFRDA mandates a minimum of 40% of your corpus for annuity purchase.'), PCT('annrate', 'Expected annuity rate (p.a.)', 6, 3, 10, 0.25)],
    head=('corpus', 'Total corpus at retirement', 'inr'), tiles=[('lump', 'Lumpsum withdrawal', 'inr'), ('ann', 'Annuity purchase amount', 'inr'), ('pension', 'Estimated monthly pension', 'inr'), ('inv', 'Total invested', 'inr')],
    split=('Lumpsum withdrawal', 'Annuity purchase', 'donut'), chart=dict(title='Invested amount and returns by year', a='Invested amount', b='Returns'),
    table=('Year-wise growth', [('Age', 'num'), ('Invested', 'inr'), ('Returns', 'inr'), ('Corpus', 'inr')]),
    how=['Your monthly contributions are projected to age 60 with monthly compounding, the same way as a SIP. At 60 you must put at least 40% of the corpus into an annuity. You can take the rest as a lumpsum.',
         'The annuity amount is multiplied by the annuity rate to get a yearly payout. Divide it by 12 for the monthly pension. Your actual pension depends on the annuity plan you choose at retirement.'],
    formula='Corpus = P × [((1 + i) ^ n − 1) ÷ i] × (1 + i)', vars=['<strong>P</strong> is the monthly contribution.', '<strong>i</strong> is the monthly return, equal to (1 + annual return) ^ (1 ÷ 12) − 1.', '<strong>n</strong> is the number of months until age 60.',
                                                                    'Monthly pension = annuity amount × annuity rate ÷ 12.'],
    ex=lambda v, o: f"Investing {rs(v['amount'])} a month from age {v['age']} at {v['rate']:g}% builds a corpus of {rs(o['corpus'])} at 60. With {v['ann']}% used for an annuity at {v['annrate']:g}%, you can withdraw {rs(o['lump'])} and receive about {rs(o['pension'])} a month.",
    facts=[('percent', 'Extra tax deduction', 'Beyond the ₹1.5 lakh limit under Section 80C, NPS lets you claim up to ₹50,000 more under Section 80CCD(1B) for contributions to your Tier-I account.'),
           ('lock', 'Annuity rule', 'PFRDA rules require at least 40% of your corpus to buy an annuity. If your total corpus is ₹5 lakh or less, you may withdraw it all as a lumpsum. Check the current PFRDA rules.')],
    cta=INV_CTA, disc='NPS returns are market-linked and not guaranteed. The corpus and pension shown are estimates based on the rates you enter.',
    rel=['epf-calculator', 'retirement-calculator', 'sip-calculator', 'ppf-calculator', 'swp-calculator', 'inflation-calculator'])

add('lump', slug='lumpsum-calculator', name='Lumpsum calculator', cat='Invest', icon='trend', h2='Estimate your returns',
    sub='Estimate the long-term value of a one-time mutual fund investment from the amount, expected return and time period.',
    fields=[AMT('amount', 'Total investment', 100000, 100, 10000000, 100, hi='₹1 Cr', hmax=1000000000), PCT('rate', 'Expected return rate (p.a.)', 6, 1, 30, 0.5), YRS('years', 'Time period', 5, 1, 40)],
    head=('tot', 'Total value', 'inr'), tiles=[('inv', 'Invested amount', 'inr'), ('ret', 'Est. returns', 'inr')], split=('Invested amount', 'Est. returns', 'bar'),
    chart=dict(title='Invested amount and total value by year', a='Invested amount', b='Est. returns'), table=GROWTH_TABLE,
    how=['A lumpsum is invested once and left to grow. Each year the return is added to the value, and the next year\'s return is earned on the larger amount.', 'The calculator assumes a constant return every year. Real markets do not deliver that, so treat the result as a planning estimate.'],
    formula='A = P × (1 + r) ^ n', vars=['<strong>A</strong> is the value at the end.', '<strong>P</strong> is the amount you invest once.', '<strong>r</strong> is the expected annual return as a decimal.', '<strong>n</strong> is the number of years.'],
    ex=lambda v, o: f"Investing {rs(v['amount'])} once at {v['rate']:g}% a year for {v['years']} years grows to {rs(o['tot'])}. The estimated return is {rs(o['ret'])}.",
    cta=INV_CTA, disc=DISC_INV, note_extra='Investing every month instead? Try the <a class="ds-a" href="%s">SIP calculator</a>.', rel=['sip-calculator', 'step-up-sip-calculator', 'swp-calculator', 'cagr-calculator', 'fd-calculator', 'inflation-calculator'])

add('step', slug='step-up-sip-calculator', name='Step-up SIP calculator', cat='Invest', icon='trend', h2='Estimate your returns',
    sub='Estimate your returns when you raise your SIP amount by a fixed percentage every year.',
    fields=[AMT('amount', 'Monthly investment', 5000, 100, 1000000, 100, hi='₹10 L'), PCT('step', 'Annual step-up', 10, 0, 50, 1, int=True), PCT('rate', 'Expected return rate (p.a.)', 12, 1, 30, 0.5), YRS('years', 'Time period', 10, 1, 40)],
    head=('tot', 'Total value', 'inr'), tiles=[('inv', 'Invested amount', 'inr'), ('ret', 'Est. returns', 'inr')], split=('Invested amount', 'Est. returns', 'bar'),
    chart=dict(title='Invested amount and total value by year', a='Invested amount', b='Est. returns'),
    table=('Year-wise growth', [('Year', 'num'), ('Monthly SIP', 'inr'), ('Invested so far', 'inr'), ('Returns', 'inr'), ('Total value', 'inr')]),
    how=['You start with a fixed monthly amount and raise it by a set percentage every year, for example when your salary goes up. Each higher instalment is invested and compounds for the rest of the tenure.', 'A top-up SIP and a step-up SIP are the same thing.'],
    formula='Value = Σ (instalment × (1 + i)) compounded monthly, with instalment × (1 + step-up) each year', vars=['<strong>i</strong> is the monthly return, equal to (1 + annual return) ^ (1 ÷ 12) − 1.', 'The instalment rises by the step-up percentage at the start of each year.', 'Each instalment is invested at the start of its month.'],
    ex=lambda v, o: f"Starting at {rs(v['amount'])} a month and raising it {v['step']}% every year for {v['years']} years at {v['rate']:g}% means {rs(o['inv'])} invested. It grows to {rs(o['tot'])}.",
    cta=INV_CTA, disc=DISC_INV, rel=['sip-calculator', 'lumpsum-calculator', 'swp-calculator', 'goal-planning-calculator', 'retirement-calculator', 'cagr-calculator'])

add('swp', slug='swp-calculator', name='SWP calculator', cat='Invest', icon='trend', h2='Plan your withdrawals',
    sub='Plan regular withdrawals from your investment and see how long your corpus lasts.',
    fields=[AMT('amount', 'Total investment', 1000000, 10000, 100000000, 10000, hmax=1000000000, hi='₹10 Cr'), AMT('wd', 'Withdrawal per month', 10000, 100, 1000000, 100, hi='₹10 L'),
            PCT('rate', 'Expected return rate (p.a.)', 8, 1, 30, 0.5), YRS('years', 'Time period', 10, 1, 40)],
    head=('fin', 'Final value', 'inr'), tiles=[('inv', 'Total investment', 'inr'), ('wd', 'Total withdrawal', 'inr'), ('gain', 'Returns earned', 'inr')], split=('Remaining corpus', 'Withdrawn so far', 'bar'),
    chart=dict(title='Remaining corpus by year', a='Remaining corpus', b='', legend=[['Remaining corpus', 'a']]), table=('Year-wise balance', [('Year', 'num'), ('Opening balance', 'inr'), ('Withdrawn', 'inr'), ('Returns', 'inr'), ('Closing balance', 'inr')]),
    how=['You invest a lumpsum and withdraw a fixed amount every month. The money still invested keeps earning the expected return, while the withdrawals reduce the corpus.', 'If you withdraw more than the corpus earns, the balance shrinks and can run out. The calculator tells you when.'],
    formula='Balance = Balance × (1 + i) − W, repeated every month', vars=['<strong>i</strong> is the monthly return, equal to (1 + annual return) ^ (1 ÷ 12) − 1.', '<strong>W</strong> is the monthly withdrawal, taken at the end of the month.', 'The balance left after the last month is the final value.'],
    ex=lambda v, o: f"Investing {rs(v['amount'])} and withdrawing {rs(v['wd'])} a month for {v['years']} years at {v['rate']:g}% means {rs(o['wd'])} withdrawn in total and {rs(o['fin'])} left at the end.",
    cta=INV_CTA, disc=DISC_INV + ' Each withdrawal may attract capital gains tax.', rel=['sip-calculator', 'lumpsum-calculator', 'retirement-calculator', 'step-up-sip-calculator', 'inflation-calculator', 'cagr-calculator'])

add('retire', slug='retirement-calculator', name='Retirement calculator', cat='Plan', icon='target', h2='Plan your retirement corpus',
    sub='Estimate the corpus you need at retirement and the monthly SIP required to reach it, allowing for inflation and returns before and after retirement.',
    fields=[YRS('age', 'Current age', 30, 18, 59), YRS('ret', 'Retirement age', 60, 31, 70), YRS('life', 'Life expectancy', 85, 61, 100),
            AMT('exp', 'Current monthly expenses', 50000, 5000, 1000000, 1000, hi='₹10 L'), PCT('infl', 'Expected inflation (p.a.)', 6, 2, 12, 0.5), PCT('pre', 'Pre-retirement return (p.a.)', 12, 4, 20, 0.5),
            PCT('post', 'Post-retirement return (p.a.)', 7, 2, 15, 0.5), AMT('save', 'Existing retirement savings', 0, 0, 100000000, 10000, hmax=1000000000, hi='₹10 Cr')],
    head=('corpus', 'Corpus required', 'inr'), tiles=[('expR', 'Monthly expense at retirement', 'inr'), ('fvEx', 'Corpus from existing savings', 'inr'), ('sip', 'Additional monthly SIP needed', 'inr')],
    split=('Covered by existing savings', 'Still to build', 'bar'), chart=dict(title='Wealth timeline: building up, then drawing down', a='Balance', b='', legend=[['Balance by age', 'a']]), table=None,
    how=['The calculator grows your current monthly expenses to the year you retire using your inflation rate. It then works out the corpus that can fund those still-inflating expenses until your life expectancy, given your post-retirement return.',
         'It subtracts what your existing savings will grow to and shows the monthly SIP needed to fill the gap.'],
    formula='Corpus = Σ [yearly expense × (1 + inflation) ^ k ÷ (1 + post-retirement return) ^ (k + 1)]', vars=['<strong>Yearly expense</strong> is the monthly expense at retirement × 12.', '<strong>k</strong> runs from 0 to the years you expect to live after retirement.',
                                                                                                                    'Monthly SIP = (corpus − future value of existing savings) ÷ SIP growth factor at the pre-retirement return.'],
    ex=lambda v, o: f"At age {v['age']}, with {rs(v['exp'])} of monthly expenses, 6% inflation and retirement at {v['ret']}, expenses become {rs(o['expR'])} a month. The corpus required to last to {v['life']} is {rs(o['corpus'])}, which needs a SIP of about {rs(o['sip'])} a month.",
    notes=['Results are highly sensitive to the assumptions. Small changes in inflation or returns can meaningfully shift the corpus and SIP needed.', 'This version uses a fixed monthly SIP and ignores capital gains tax and annual step-ups. Treat the output as directional, not as financial advice.'],
    cta=INV_CTA, disc='Disclaimer: these are estimates based on assumptions. Actual returns may vary. Mutual fund investments are subject to market risks.', rel=['sip-calculator', 'nps-calculator', 'epf-calculator', 'swp-calculator', 'inflation-calculator', 'goal-planning-calculator'])

add('goal', slug='goal-planning-calculator', name='Goal planning calculator', cat='Plan', icon='target', h2='Plan your goal',
    sub='Find the inflation-adjusted future cost of your goal and the monthly SIP or lumpsum needed to fund it.',
    fields=[CH('preset', 'Goal', 'education', [('education', 'Child education'), ('house', 'House'), ('car', 'Car'), ('wedding', 'Wedding'), ('vacation', 'Vacation'), ('custom', 'Custom')],
               presets=dict(education=dict(cost=2500000), house=dict(cost=5000000), car=dict(cost=800000), wedding=dict(cost=1500000), vacation=dict(cost=300000), custom=dict(cost=1000000)),
               note='Picking a goal sets a starting cost. You can change it.'),
            AMT('cost', 'Goal cost today', 2500000, 10000, 100000000, 10000, hmax=1000000000, hi='₹10 Cr'), YRS('years', 'Years to goal', 10, 1, 40), PCT('infl', 'Expected inflation (p.a.)', 6, 2, 12, 0.5),
            PCT('rate', 'Expected return (p.a.)', 12, 1, 30, 0.5), AMT('save', 'Existing amount saved', 0, 0, 100000000, 10000, hmax=1000000000, hi='₹10 Cr'),
            CH('mode', 'Fund it with', 'sip', [('sip', 'Monthly SIP'), ('lump', 'Lumpsum')])],
    head=dict(k='sip', l='Monthly SIP needed', f='inr', byMode=dict(field='mode', sip='sip', lump='lump'), labels=dict(sip='Monthly SIP needed', lump='Lumpsum needed today')),
    tiles=[('fut', 'Future cost of the goal', 'inr'), ('fvEx', 'Covered by existing savings', 'inr'), ('covered', 'Share covered', 'pct1'), ('sip', 'Monthly SIP needed', 'inr'), ('lump', 'Or a lumpsum today', 'inr')],
    split=('Covered by existing savings', 'Still to fund', 'bar'), chart=dict(title='Goal cost against investment growth', a='Investment value', b='', legend=[['Investment value', 'a'], ['Goal cost', 'd']]), table=None,
    how=['The calculator inflates your goal\'s cost today to its cost at the end of your chosen period. It grows your existing savings at your expected return and finds the gap between the two.', 'It then shows the monthly SIP or the one-time lumpsum you would need today to close that gap. Both close exactly the same gap.'],
    formula='Future cost = cost today × (1 + inflation) ^ years', vars=['<strong>Gap</strong> = future cost − what existing savings grow to.', '<strong>Lumpsum</strong> = gap ÷ (1 + return) ^ years.', '<strong>Monthly SIP</strong> = gap ÷ SIP growth factor at the expected return.'],
    ex=lambda v, o: f"A goal that costs {rs(v['cost'])} today will cost {rs(o['fut'])} in {v['years']} years at 6% inflation. To fund it at {v['rate']:g}% you need {rs(o['sip'])} a month, or {rs(o['lump'])} as a lumpsum today.",
    notes=['Results are highly sensitive to the assumptions. Small changes in inflation or returns can meaningfully shift the future cost and the investment needed.'],
    cta=INV_CTA, disc='Mutual fund investments are subject to market risks. Returns are not guaranteed. Actual growth may vary from the assumptions used here.', rel=['sip-calculator', 'lumpsum-calculator', 'inflation-calculator', 'retirement-calculator', 'step-up-sip-calculator', 'sukanya-samriddhi-yojana-calculator'])

add('cagr', slug='cagr-calculator', name='CAGR calculator', cat='Invest', icon='trend', h2='Find your CAGR',
    sub='Find the compound annual growth rate of an investment from its starting value, final value and duration.',
    fields=[AMT('init', 'Initial value', 100000, 100, 1000000, 100, hmax=1000000000, hi='₹10 L'), AMT('fin', 'Final value', 200000, 100, 1000000, 100, hmax=1000000000, hi='₹10 L'),
            R('years', 'Time period', 5, 0.5, 50, 0.5, post='Yr', lo='0.5 yr', hi='50 yr')],
    head=('cagr', 'CAGR (annualised)', 'pct'), tiles=[('abs', 'Absolute return', 'pct'), ('gain', 'Total gain', 'inr')], split=('Initial value', 'Gain', 'bar'),
    chart=dict(title='Growth curve at the CAGR', a='Value', b='', legend=[['Value at the CAGR', 'a']]), table=None,
    how=['CAGR is the steady yearly rate that would take your initial value to your final value over the period. It smooths out the ups and downs, which makes it a fair way to compare investments held for different lengths of time.', 'It is a measure of past growth. It says nothing about risk and does not predict future returns.'],
    formula='CAGR = (Final value ÷ Initial value) ^ (1 ÷ n) − 1', vars=['<strong>Final value</strong> is what the investment is worth at the end.', '<strong>Initial value</strong> is what you started with.', '<strong>n</strong> is the number of years.'],
    ex=lambda v, o: f"An investment that grows from {rs(v['init'])} to {rs(v['fin'])} in {v['years']:g} years has an absolute return of {o['abs']:.2f}% and a CAGR of {o['cagr']:.2f}% a year.",
    cta=INV_CTA, disc='CAGR is based on past values and does not guarantee future returns.', rel=['sip-calculator', 'lumpsum-calculator', 'inflation-calculator', 'fd-calculator', 'step-up-sip-calculator', 'goal-planning-calculator'])

add('infl', slug='inflation-calculator', name='Inflation calculator', cat='Plan', icon='target', h2='See what inflation does to your money',
    sub='See the future cost of a goal or expense, and how inflation erodes what your money can buy.',
    fields=[AMT('amount', 'Current cost / amount', 100000, 1000, 1000000, 1000, hmax=1000000000, hi='₹10 L'), PCT('rate', 'Expected inflation rate', 6, 1, 15, 0.5), YRS('years', 'Time period', 10, 1, 50)],
    head=('fut', 'Future cost', 'inr'), tiles=[('cur', 'Current cost', 'inr'), ('incr', 'Total increase', 'inr'), ('power', "Today's amount in today's money, after the period", 'inr')], split=('Current cost', 'Inflation impact', 'bar'),
    chart=dict(title='Growth in cost', a='Cost', b='', legend=[['Future cost by year', 'a']]), table=('Year-wise cost', [('Year', 'num'), ('Future cost', 'inr'), ('Increase', 'inr'), ('Purchasing power of today\'s amount', 'inr')]),
    how=['Inflation raises prices every year, so the same amount buys less over time. The future cost is your current cost grown at the inflation rate.', 'The purchasing power line shows the other side: what today\'s amount will be worth in today\'s prices after the period.'],
    formula='FV = PV × (1 + r) ^ n', vars=['<strong>FV</strong> is the future cost.', '<strong>PV</strong> is the current cost or amount.', '<strong>r</strong> is the expected annual inflation as a decimal.', '<strong>n</strong> is the number of years.'],
    ex=lambda v, o: f"Something that costs {rs(v['amount'])} today will cost {rs(o['fut'])} in {v['years']} years at {v['rate']:g}% inflation, an increase of {rs(o['incr'])}.",
    cta=INV_CTA, disc='Inflation varies from year to year. This uses one constant rate for the whole period.', rel=['goal-planning-calculator', 'retirement-calculator', 'sip-calculator', 'cagr-calculator', 'fd-calculator', 'lumpsum-calculator'])

def emi_type(id_, slug, name, h2sub, amt, rate, ten, rng, rate_rng, ymax=30):
    add(id_, slug=slug, name=name, cat='Loans', icon='doc', h2='Calculate your EMI', sub=h2sub, js='emi',
        fields=[AMT('amount', 'Loan amount', amt, rng[0], rng[1], rng[2], hi=cmp_(rng[1])), PCT('rate', 'Interest rate (p.a.)', rate, rate_rng[0], rate_rng[1], 0.05), TEN('Loan tenure', ten, ymax, ymax * 12)],
        head=('emi', 'Monthly EMI', 'inr'), tiles=[('principal', 'Principal amount', 'inr'), ('int', 'Total interest', 'inr'), ('total', 'Total payment', 'inr')], split=('Principal', 'Total interest', 'donut'),
        chart=dict(title='Principal and interest paid each year', a='Principal paid', b='Interest paid'), table=dict(type='amort', title='Amortisation schedule'),
        how=['Your EMI is a fixed amount paid every month. In the early months most of it is interest, because the balance is high. As the balance falls, more of each EMI goes to the principal.', 'A longer tenure lowers the EMI but raises the total interest you pay. A shorter tenure does the opposite.'],
        formula='EMI = P × i × (1 + i) ^ n ÷ [(1 + i) ^ n − 1]', vars=['<strong>P</strong> is the loan amount.', '<strong>i</strong> is the monthly interest rate (annual rate ÷ 12 ÷ 100).', '<strong>n</strong> is the tenure in months.'],
        ex=lambda v, o: f"A loan of {rs(v['amount'])} at {v['rate']:g}% for {v['ten']} years has an EMI of {rs(o['emi'])}. Over the loan you pay {rs(o['int'])} of interest, so the total payment is {rs(o['total'])}.",
        cta=LOAN_CTA, disc=DISC_LOAN, rel=[s for s in ['emi-calculator', 'home-loan-emi-calculator', 'car-loan-emi-calculator', 'personal-loan-emi-calculator', 'income-tax-calculator', 'sip-calculator'] if s != slug][:5] + ['goal-planning-calculator'])
emi_type('emi', 'emi-calculator', 'EMI calculator', 'Calculate your loan EMI, total interest and a year-wise amortisation schedule from the loan amount, rate and tenure.', 100000, 10, 5, (10000, 10000000, 10000), (1, 30))
emi_type('emi_home', 'home-loan-emi-calculator', 'Home loan EMI calculator', 'Calculate your home loan EMI, total interest and amortisation schedule. Defaults to a ₹30 lakh loan at 8.5% for 20 years.', 3000000, 8.5, 20, (100000, 200000000, 100000), (5, 20))
emi_type('emi_car', 'car-loan-emi-calculator', 'Car loan EMI calculator', 'Calculate your car loan EMI, total interest and amortisation schedule. Defaults to an ₹8 lakh loan at 9.5% for 5 years.', 800000, 9.5, 5, (50000, 20000000, 50000), (5, 25))
emi_type('emi_pers', 'personal-loan-emi-calculator', 'Personal loan EMI calculator', 'Calculate your personal loan EMI, total interest and amortisation schedule. Defaults to a ₹3 lakh loan at 12% for 3 years.', 300000, 12, 3, (10000, 5000000, 10000), (8, 36))
for k in ('emi_home', 'emi_car', 'emi_pers'): pass

add('gst', slug='gst-calculator', name='GST calculator', cat='Tax', icon='percent', h2='Add or remove GST',
    sub='Add GST to an amount or remove it from a bill total, and see the CGST and SGST split instantly.',
    fields=[CH('mode', 'I want to', 'add', [('add', 'Add GST'), ('remove', 'Remove GST')]), AMT('amount', 'Amount', 25000, 5000, 10000000, 1000, hmax=10000000000, hi='₹1 Cr'),
            CH('rate', 'GST rate', '18', [('0.25', '0.25%'), ('3', '3%'), ('5', '5%'), ('12', '12%'), ('18', '18%'), ('28', '28%'), ('c', 'Custom')]),
            PCT('crate', 'Custom GST rate', 18, 0, 50, 0.25, showIf=['rate', ['c']]), CH('supply', 'Supply', 'intra', [('intra', 'Within the state'), ('inter', 'Between states')], note='Within a state the GST splits equally into CGST and SGST. Between states it is charged as IGST.')],
    head=('total', 'Total amount (incl. GST)', 'inr'), tiles=[('base', 'Amount (excl. GST)', 'inr'), ('cgst', 'CGST', 'inr2'), ('sgst', 'SGST', 'inr2'), ('igst', 'IGST', 'inr2'), ('gst', 'Total GST', 'inr2')], opt=['cgst', 'sgst', 'igst'],
    split=('Base amount', 'GST', 'donut'), chart=None, table=None,
    how=['To add GST, the calculator takes your pre-tax amount and works out the tax on top of it. To remove GST, it takes a GST-inclusive amount such as a bill total and works backwards to the base price and the tax inside it.', 'Pick one of the standard slabs or choose Custom and type any rate.'],
    formula='Add: Total = Base × (1 + rate)     Remove: Base = Total ÷ (1 + rate)', vars=['<strong>Base</strong> is the amount before GST.', '<strong>rate</strong> is the GST rate as a decimal (18% is 0.18).', '<strong>GST</strong> = Total − Base. CGST and SGST are half each.'],
    ex=lambda v, o: f"Adding 18% GST to {rs(v['amount'])} gives GST of {rs(o['gst'])} ({rs(o['cgst'], 2)} CGST and {rs(o['sgst'], 2)} SGST) and a total of {rs(o['total'])}.",
    cta=LOAN_CTA, disc='The GST rate depends on the goods or service. Check the rate that applies to your item. This is a calculator, not tax advice.', rel=['income-tax-calculator', 'hra-calculator', 'brokerage-calculator', 'emi-calculator', 'inflation-calculator', 'cagr-calculator'])

add('hra', slug='hra-calculator', name='HRA calculator', cat='Tax', icon='percent', h2='Find your HRA exemption',
    sub='See how much of your House Rent Allowance is tax-exempt under Section 10(13A).',
    fields=[CH('city', 'City type (metro: Delhi, Mumbai, Kolkata, Chennai)', 'metro', [('metro', 'Metro'), ('non', 'Non-metro')]), AMT('basic', 'Basic salary + DA (per year)', 600000, 0, 10000000, 10000, hmax=100000000, hi='₹1 Cr'),
            AMT('hra', 'HRA received (per year)', 300000, 0, 10000000, 10000, hmax=100000000, hi='₹1 Cr'), AMT('rent', 'Rent paid (per year)', 240000, 0, 10000000, 10000, hmax=100000000, hi='₹1 Cr')],
    head=('ex', 'Exempt HRA (least of the three)', 'inr'), tiles=[('tx', 'Taxable HRA', 'inr')], split=('Taxable HRA', 'Exempt HRA', 'donut'),
    groups=[dict(t='The three tests', rows=[('c1', 'Actual HRA received', 'inr'), ('c2', 'Rent paid − 10% of Basic + DA', 'inr'), ('c3', '50% of Basic + DA (metro)', 'inr'), ('ex', 'Exempt HRA (least of the above)', 'inr'), ('tx', 'Taxable HRA', 'inr')])],
    chart=None, table=None,
    how=['The exempt part of your HRA is the least of three amounts: the HRA your employer actually pays you, your rent minus 10% of Basic + DA, and 50% of Basic + DA in a metro (40% in a non-metro). Whatever HRA is left is taxed as salary.', 'If your rent is 10% of Basic + DA or less, the second test is zero and the whole HRA is taxable.'],
    formula='Exempt HRA = least of (HRA received, rent − 10% of Basic + DA, 50% or 40% of Basic + DA)', vars=['Only Delhi, Mumbai, Kolkata and Chennai count as metros. Every other city uses 40%.', 'Rent receipts are needed as proof. A landlord PAN is usually needed if yearly rent is above ₹1,00,000.', 'HRA exemption is available only under the Old tax regime.'],
    ex=lambda v, o: f"With Basic + DA of {rs(v['basic'])}, HRA of {rs(v['hra'])} and rent of {rs(v['rent'])} in a metro, the three amounts are {rs(o['c1'])}, {rs(o['c2'])} and {rs(o['c3'])}. The exempt HRA is {rs(o['ex'])} and {rs(o['tx'])} is taxable.",
    cta=LOAN_CTA, disc=DISC_TAX, rel=['income-tax-calculator', 'gst-calculator', 'emi-calculator', 'home-loan-emi-calculator', 'epf-calculator', 'nps-calculator'])

add('tax', slug='income-tax-calculator', name='Income tax calculator', cat='Tax', icon='percent', h2='Compare the old and new regimes',
    sub='Compare your tax under the old and new regimes for FY 2024-25, 2025-26 and 2026-27, and see which one saves you more.',
    fields=[CH('fy', 'Financial year', '2026-27', [('2024-25', 'FY 2024-25'), ('2025-26', 'FY 2025-26'), ('2026-27', 'FY 2026-27')], note='FY 2026-27 uses the same slabs as FY 2025-26, as on the live Indiabulls calculator.'),
            CH('age', 'Age group (affects Old regime slabs only)', 'below60', [('below60', 'Below 60'), ('s60', '60 - 80'), ('s80', '80+')]),
            AMT('salary', 'Gross annual salary income', 1200000, 0, 10000000, 50000, hmax=100000000, hi='₹1 Cr'), AMT('other', 'Income from other sources', 0, 0, 10000000, 10000, hi='₹1 Cr'),
            AMT('d80c', 'Section 80C (PPF, ELSS, life insurance, etc.)', 0, 0, 150000, 1000, group='Old regime deductions (optional)', hi='₹1,50,000'),
            AMT('d80d', 'Section 80D (health insurance premium)', 0, 0, 100000, 500, group='Old regime deductions (optional)', hi='₹1,00,000'),
            AMT('d80ccd', 'Section 80CCD(1B) (additional NPS)', 0, 0, 50000, 500, group='Old regime deductions (optional)', hi='₹50,000'),
            AMT('dhra', 'HRA exemption', 0, 0, 1200000, 1000, group='Old regime deductions (optional)', hi='₹12 L', note='Work it out with the HRA calculator.'),
            AMT('d24b', 'Home loan interest, Section 24(b)', 0, 0, 200000, 1000, group='Old regime deductions (optional)', hi='₹2,00,000'),
            AMT('dtta', 'Section 80TTA / 80TTB (savings interest)', 0, 0, 10000, 100, group='Old regime deductions (optional)', hi='₹10,000', hmax=50000, note='Up to ₹10,000 below age 60 (80TTA) and ₹50,000 from age 60 (80TTB).'),
            AMT('dother', 'Other deductions (80G, 80E, etc.)', 0, 0, 1200000, 1000, group='Old regime deductions (optional)', hi='₹12 L')],
    head=('save', 'Tax saved per year by the better regime', 'inr'), tiles=[('total_o', 'Old regime tax', 'inr'), ('total_n', 'New regime tax', 'inr'), ('best', 'Lower tax under', 'str')],
    split=('Take-home', 'Tax', 'donut'), matrix=dict(title='Old and new regime', cols=[['o', 'Old regime'], ['n', 'New regime']], rows=[('taxable', 'Taxable income', 'inr'), ('tax', 'Tax on slabs', 'inr'), ('rebate', 'Rebate (Sec 87A)', 'inr'),
                                                                                                                                       ('sur', 'Surcharge', 'inr'), ('cess', 'Health and education cess', 'inr'), ('total', 'Total tax', 'inr'), ('eff', 'Effective tax rate', 'pct'), ('inhand', 'Est. monthly in-hand', 'inr')]),
    chart=None, table=dict(type='slabs', title='Slab-wise computation'),
    how=['Both regimes are worked out side by side. The old regime has lower slabs-free limits but allows deductions such as 80C, 80D, HRA and home loan interest. The new regime has a higher standard deduction and a higher Section 87A rebate limit, but allows almost no deductions.', 'Which is cheaper depends on how much you can claim under the old regime. Add your deductions in the optional section to see the break-even.'],
    formula='Tax = slab tax − Sec 87A rebate + surcharge, then + 4% cess', vars=['<strong>Standard deduction</strong> is ₹75,000 under the new regime and ₹50,000 under the old regime.', '<strong>Rebate</strong>: new regime up to ₹7 lakh (FY 2024-25) or ₹12 lakh (FY 2025-26 and later), with marginal relief. Old regime up to ₹5 lakh.',
                                                                                'Surcharge applies above ₹50 lakh, capped at 25% in the new regime, with marginal relief.', 'Rental income and capital gains are not included.'],
    ex=lambda v, o: f"For FY 2026-27, a gross salary of {rs(v['salary'])} gives a tax of {rs(o['total_n'])} under the new regime and {rs(o['total_o'])} under the old regime, with no deductions claimed. The {o['best'].lower()} costs less.",
    cta=LOAN_CTA, disc=DISC_TAX, rel=['hra-calculator', 'gst-calculator', 'ppf-calculator', 'nps-calculator', 'epf-calculator', 'sip-calculator'],
    notes=['Rates used: slabs, standard deduction, Section 87A rebate and surcharge as on the live Indiabulls calculator for each financial year. FY 2026-27 is provisional and uses the FY 2025-26 slabs.'])

add('brk', slug='brokerage-calculator', name='Brokerage calculator', cat='Trade', icon='chart', h2='Break down your trading charges',
    sub='Work out brokerage, STT, exchange charges, GST, SEBI fees and stamp duty before you place a trade. Indiabulls charges a flat ₹11 per executed order.',
    fields=[SEL('seg', 'Segment', 'delivery', [('delivery', 'Equity delivery'), ('intraday', 'Equity intraday'), ('futures', 'Equity futures'), ('options', 'Equity options'), ('cfut', 'Currency futures'),
                                                 ('copt', 'Currency options'), ('mfut', 'Commodity futures'), ('mopt', 'Commodity options')]),
            CH('ex', 'Exchange', 'nse', [('nse', 'NSE'), ('bse', 'BSE')], showIf=['seg', ['delivery', 'intraday', 'futures', 'options']]),
            R('qty', 'Quantity (units)', 10, 1, 10000, 1, lo='1', hi='10,000', hmax=10000000, int=True, note='For F&O, enter lots × lot size.'),
            AMT('buy', 'Buy price', 100, 1, 100000, 1, hmax=10000000, hi='₹1,00,000', note='For options, enter the premium.'), AMT('sell', 'Sell price', 110, 1, 100000, 1, hmax=10000000, hi='₹1,00,000')],
    head=('net', 'Net profit or loss after charges', 'pnl'), tiles=[('charges', 'Total charges', 'inr2'), ('turn', 'Total turnover', 'inr'), ('be', 'Breakeven move per unit', 'inr2')], split=('Brokerage', 'Taxes and statutory charges', 'bar'),
    groups=[dict(t='Trade', rows=[('bv', 'Buy turnover', 'inr2'), ('sv', 'Sell turnover', 'inr2'), ('pnl', 'P&L before charges', 'pnl')]),
            dict(t='Charges', rows=[('brokerage', 'Brokerage', 'inr2'), ('stt', 'Securities transaction tax (STT / CTT)', 'inr2'), ('txn', 'Exchange transaction charges', 'inr2'), ('sebi', 'SEBI turnover fees', 'inr2'), ('gst', 'GST (18%)', 'inr2'), ('stamp', 'Stamp duty', 'inr2'),
                                    ('nonbrk', 'Non-brokerage charges', 'inr2'), ('charges', 'Total charges', 'inr2')])],
    chart=None, table=None,
    how=['Brokerage is the lower of 2.5% or ₹11 per executed order on every segment, and a flat ₹11 on equity options. On top of that you pay statutory charges: STT or CTT, exchange transaction charges, GST at 18% on brokerage, SEBI fees and transaction charges, SEBI turnover fees and stamp duty on the buy side.',
         'The rates come from the Indiabulls pricing page. The breakeven is the price move per unit you need just to recover all charges. Any price above it is a net profit.'],
    formula='Total charges = brokerage + STT + exchange charges + SEBI fees + GST + stamp duty', vars=['<strong>GST</strong> = 18% × (brokerage + SEBI fees + exchange charges). It is not charged on the trade value.', '<strong>Net P&L</strong> = (sell value − buy value) − total charges.',
                                                                                                    '<strong>Breakeven</strong> = total charges ÷ quantity.'],
    ex=lambda v, o: f"Buying {v['qty']} equity delivery shares at {rs(v['buy'])} and selling at {rs(v['sell'])} on NSE is a gross profit of {rs(o['pnl'], 2)}. Total charges are {rs(o['charges'], 2)}, so the net profit is {rs(o['net'], 2)}.",
    cta=('Open account and trade at ₹11', None, None), disc='An estimate using the rates on the Indiabulls pricing page. Final charges are on your contract note. Statutory rates are set by the exchanges, SEBI and the government and can change.',
    rel=['margin-calculator', 'greeks-calculator', 'stock-average-calculator', 'gst-calculator', 'cagr-calculator', 'income-tax-calculator'])

add('stock', slug='stock-average-calculator', name='Stock average calculator', cat='Trade', icon='chart', h2='Find your average price',
    sub='Find the average price you paid for a stock across several purchases, and see the effect of one more buy.',
    fields=[dict(id='buys', kind='rows', label='Purchases', rowLabel='Purchase', add='Add another purchase', minRows=1, maxRows=30, heads=True,
                 cols=[dict(id='p', label='Buy price', pre='₹'), dict(id='q', label='Quantity')], defaults=[dict(p=100, q=10), dict(p=90, q=10)], addDefault={},
                 note='To test averaging down, add the extra purchase you are considering at today\'s price.'),
            AMT('cmp', 'Current market price (optional)', 0, 0, 100000, 1, hmax=10000000, hi='₹1,00,000', note='Enter it to see the value of your holding and your profit or loss.')],
    head=('avg', 'Average price', 'inr2'), tiles=[('qty', 'Total shares', 'num'), ('amt', 'Total amount', 'inr'), ('val', 'Value at current price', 'inr'), ('pnl', 'Profit or loss', 'pnl'), ('pnlp', 'Profit or loss %', 'pct')], opt=['val', 'pnl', 'pnlp'],
    split=None, chart=None, table=('Your purchases', [('Purchase', 'num'), ('Buy price', 'inr2'), ('Quantity', 'num'), ('Amount', 'inr'), ('Share of total', 'pct1')]),
    how=['Add up everything you paid across all purchases, then divide by the total number of shares. That is a quantity-weighted average. A purchase of 100 shares moves your average more than a purchase of 10 shares.', 'The average is your cost before brokerage and taxes. Your all-in cost per share is slightly higher once charges are added.'],
    formula='Average price = Σ (price × quantity) ÷ Σ quantity', vars=['<strong>price × quantity</strong> is what you paid for each purchase.', 'Averaging down means buying more of a falling stock. It lowers your average but raises your exposure, so base the decision on your own research.'],
    ex=lambda v, o: f"Buying 10 shares at ₹100 and 10 shares at ₹90 means {o['qty']:g} shares for {rs(o['amt'])}, an average price of {rs(o['avg'], 2)}.",
    cta=('Open account and trade at ₹11', None, None), disc='This shows your average buy price before charges. It is not investment advice.', rel=['brokerage-calculator', 'margin-calculator', 'greeks-calculator', 'cagr-calculator', 'sip-calculator', 'gst-calculator'])

add('greeks', slug='greeks-calculator', name='Greeks calculator', cat='Trade', icon='chart', h2='Calculate option Greeks',
    sub='Compute the price, Delta, Gamma, Theta, Vega and Rho of a call and a put with the Black-Scholes model.',
    fields=[AMT('spot', 'Spot price', 22500, 1, 100000, 1, hmax=10000000, hi='₹1,00,000'), AMT('strike', 'Strike price', 22400, 1, 100000, 1, hmax=10000000, hi='₹1,00,000'),
            dict(id='expiry', kind='date', label='Expiry date', v='', note='Days to expiry are counted in calendar days.'),
            PCT('vol', 'Volatility (%)', 18.5, 1, 150, 0.5, lo='1%', hi='150%'), PCT('rate', 'Interest rate (%)', 6.5, 0, 20, 0.25), PCT('div', 'Dividend yield (%)', 0, 0, 20, 0.25)],
    head=('price_c', 'Call option price', 'inr2'), tiles=[('price_p', 'Put option price', 'inr2'), ('days', 'Days to expiry', 'num')], split=None,
    matrix=dict(title='Greeks', cols=[['c', 'Call'], ['p', 'Put']], rows=[('delta', 'Delta', 'n4'), ('gamma', 'Gamma', 'n4'), ('theta', 'Theta (per day)', 'n2'), ('vega', 'Vega (per 1% volatility)', 'n2'), ('rho', 'Rho (per 1% rate)', 'n2')]),
    chart=None, table=None,
    how=['The calculator prices a European call and put with the Black-Scholes model, then shows how sensitive each price is to the market. Delta is the price change for a ₹1 move in the underlying. Gamma is how fast Delta changes. Theta is time decay per day. Vega is the change for 1 point of volatility. Rho is the change for 1 point of interest rate.',
         'It gives model values. Live option prices also reflect supply and demand, so treat the numbers as a guide.'],
    formula='Call = S·e^(−qT)·N(d1) − K·e^(−rT)·N(d2)', vars=['<strong>d1</strong> = [ln(S ÷ K) + (r − q + σ² ÷ 2) × T] ÷ (σ × √T), and <strong>d2</strong> = d1 − σ × √T.', '<strong>S</strong> is spot, <strong>K</strong> is strike, <strong>σ</strong> is volatility, <strong>r</strong> is the interest rate, <strong>q</strong> is the dividend yield and <strong>T</strong> is years to expiry.',
                                                                    '<strong>Put</strong> = K·e^(−rT)·N(−d2) − S·e^(−qT)·N(−d1).'],
    ex=lambda v, o: f"For spot {rs(v['spot'])}, strike {rs(v['strike'])}, 18.5% volatility, a 6.5% rate and 7 days to expiry, the call is worth {rs(o['price_c'], 2)} with a Delta of {o['delta_c']:.4f}. The put is worth {rs(o['price_p'], 2)} with a Delta of {o['delta_p']:.4f}.",
    notes=['Spot is used as the underlying. For index options, many traders use the futures price instead.'],
    cta=('Open account and trade at ₹11', None, None), disc='Model values are estimates. Actual option prices differ because of supply, demand and changing volatility. Options trading is risky.', rel=['margin-calculator', 'brokerage-calculator', 'stock-average-calculator', 'cagr-calculator', 'gst-calculator', 'sip-calculator'])

add('margin', slug='margin-calculator', name='F&O margin calculator', cat='Trade', icon='chart', h2='Estimate your F&O margin',
    sub='Estimate the SPAN and exposure margin you need for futures and short option positions, leg by leg.',
    fields=[AMT('under', 'Underlying or futures price', 22500, 1, 100000, 1, hmax=10000000, hi='₹1,00,000'), R('lot', 'Lot size (units)', 75, 1, 5000, 1, lo='1', hi='5,000', int=True, hmax=1000000),
            PCT('span', 'SPAN margin (% of contract value)', 10, 0, 60, 0.5, note='Sample value. The exchange sets the real SPAN every day for each contract. Enter the figure you see on the exchange or in your terminal.'),
            PCT('expo', 'Exposure margin (% of contract value)', 2, 0, 20, 0.25, note='Sample value. Exposure margin differs between index and stock contracts. Check the latest exchange circular.'),
            dict(id='legs', kind='rows', label='Legs', rowLabel='Leg', add='Add a leg', minRows=1, maxRows=8,
                 cols=[dict(id='side', label='Side', type='select', opts=[['sell', 'Sell'], ['buy', 'Buy']]), dict(id='type', label='Type', type='select', opts=[['fut', 'Future'], ['call', 'Call'], ['put', 'Put']]),
                       dict(id='px', label='Premium', pre='₹'), dict(id='lots', label='Lots')], defaults=[dict(side='sell', type='fut', px='0', lots='1')], addDefault=dict(px='0', lots='1'),
                 note='Premium is needed only for bought options.')],
    head=('req', 'Total funds required', 'inr'), tiles=[('span', 'SPAN margin', 'inr'), ('expo', 'Exposure margin', 'inr'), ('total', 'SPAN + exposure', 'inr'), ('prem', 'Premium for bought options', 'inr'), ('notional', 'Contract value of margined legs', 'inr')],
    split=('SPAN margin', 'Exposure margin', 'bar'), chart=None, table=None,
    how=['The F&O calculator estimates the margin for option writing, futures or multi-leg strategies. SPAN is a risk-based margin set by the exchange. Exposure margin is an extra buffer collected on top of it. The total margin is the sum of both.',
         'Buying an option needs the full premium, not margin. Hedged positions usually attract less margin than the sum of their legs, because the exchange nets the risk. This estimate does not net legs, so treat it as an upper bound for hedged strategies.',
         'The new SEBI circular requires brokers to collect the complete SPAN plus exposure margin to carry futures and options positions to the next day.'],
    formula='Margin = contract value × (SPAN % + exposure %)', vars=['<strong>Contract value</strong> = underlying price × lot size × lots.', '<strong>Bought options</strong> need the premium × quantity, with no margin.', 'SPAN and exposure percentages are inputs because the exchange publishes them daily for every contract.'],
    ex=lambda v, o: f"Selling 1 lot of 75 at {rs(v['under'])} has a contract value of {rs(o['notional'])}. At 10% SPAN and 2% exposure, the margin is {rs(o['span'])} plus {rs(o['expo'])}, a total of {rs(o['total'])}.",
    cta=('Open account and trade at ₹11', None, None), disc='This is an estimate using the percentages you enter. Actual margin is set by the exchange and your broker and changes during the day. Options and futures trading carries a high risk of loss.',
    rel=['brokerage-calculator', 'greeks-calculator', 'stock-average-calculator', 'gst-calculator', 'cagr-calculator', 'inflation-calculator'])

BASE_BY_SLUG = {t['slug']: k for k, t in T.items()}
BASE_BY_SLUG['sip-calculator'] = 'sip'

# ------------------------------------------------------------------ page template
def nm(slug):
    n = LIVE.get(slug, {}).get('name') or ''
    return n
def sentence(n):
    return re.sub(r' Calculator$', ' calculator', n).replace('Step Up SIP', 'Step-up SIP')
def disp(slug):
    for t, s, d, c in CALCS:
        if s == slug: return t
    return sentence(nm(slug))
HUB = [(t, s, d, c) for t, s, d, c in CALCS]
TITLE_TAIL = ' | Indiabulls Securities'

def cfg_json(t, extra=None):
    """the config the engine reads: fields, result layout, labels"""
    c = dict(type=t['js'], name=t['name'], fields=t['fields'], sipHref=L('/calculators/sip-calculator'))
    h = t['head']
    c['head'] = h if isinstance(h, dict) else dict(k=h[0], l=h[1], f=h[2])
    c['tiles'] = [dict(k=k, l=l, f=f, opt=(k in t.get('opt', []))) for k, l, f in t['tiles']]
    if t.get('split'): c['split'] = dict(a=t['split'][0], b=t['split'][1], viz=t['split'][2])
    if t.get('matrix'): c['matrix'] = dict(title=t['matrix']['title'], cols=t['matrix']['cols'], rows=[list(r) for r in t['matrix']['rows']])
    if t.get('groups'): c['groups'] = [dict(t=g['t'], rows=[list(r) for r in g['rows']]) for g in t['groups']]
    if t.get('chart'): c['chart'] = t['chart']
    tb = t.get('table')
    if isinstance(tb, dict): c['table'] = tb
    elif tb: c['table'] = dict(type='rows', title=tb[0], cols=[list(x) for x in tb[1]])
    if extra: c.update(extra)
    return json.dumps(c, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')

def example_block(t, d):
    o = PY[t['js']](d)
    s = t['ex'](d, o)
    return s

def calc_card(t, extra_cfg=None, cta_slug=None):
    cta = t['cta']
    legend = ''
    ch = t.get('chart')
    if ch:
        lg = ch.get('legend') or [[ch['a'], 'm'], [ch['b'], 'a']]
        legend = '<p class="ds-leg">' + ''.join(f'<span><i class="{c if c in ("a",) else ""}"></i>{l}</span>' if c != 'd' else f'<span><i class="ds-calc2-dash"></i>{l}</span>' for l, c in lg) + '</p>'
        chart = f'<div id="c2-chartw" hidden><h3 class="ds-h3" style="margin:4px 0 0">{ch["title"]}</h3><svg class="ds-chart" id="c2-chart" role="img" aria-label="{E(ch["title"])}" viewBox="0 0 520 230" height="230"></svg>{legend}</div>'
    else:
        chart = ''
    btn2 = ''
    if cta[1]: btn2 = f'<a class="ds-btn ds-btn-s" href="{E(L("/" + cta[1].replace(".html", "")) if False else cta[1])}">{cta[2]}</a>'
    note = t.get('note') or DISC_INV
    table = ''
    tb = t.get('table')
    if tb:
        ttl = tb['title'] if isinstance(tb, dict) else tb[0]
        table = f'<details class="ds-acc" id="c2-tbl" style="margin-top:12px" hidden><summary>{ttl}</summary><div class="ds-body ds-calc2-tb" id="c2-tbody"></div></details>'
    else:
        table = '<details id="c2-tbl" hidden></details><div id="c2-tbody" hidden></div>'
    extra_note = ''
    if t.get('note_extra'): extra_note = f'<p class="ds-note" style="margin-top:8px">{t["note_extra"] % L("/calculators/sip-calculator")}</p>'
    for n in t.get('notes', []): extra_note += f'<p class="ds-note" style="margin-top:8px">{n}</p>'
    primary = f'<a class="ds-btn ds-btn-p" href="{ONBOARD}" data-cta="calc-{t["js"]}">{cta[0]}</a>'
    return f'''<div class="ds-card ds-calc2" id="c2-root" data-calc2="{t['js']}">
<noscript><p class="ds-p">Turn on JavaScript to use this calculator.</p></noscript>
<div class="ds-calc"><div id="c2-form" class="ds-calc2-form"><div class="ds-sk" style="height:220px;border-radius:var(--rad-tile)" aria-hidden="true"></div></div>
<div class="ds-res"><div id="c2-res" class="ds-calc2-res" aria-live="polite"></div>{chart}</div></div>
<div class="ds-actions ds-calc2-act">{primary}{btn2}<button type="button" class="ds-btn ds-btn-s" id="c2-copy">Copy result</button><button type="button" class="ds-btn ds-btn-s" id="c2-share">Share</button><button type="button" class="ds-btn ds-btn-s" id="c2-reset">Reset</button></div>
<p class="ds-msg" id="c2-msg" role="status" aria-live="polite"></p>
<p class="ds-note" style="margin-top:8px">{note}</p>{extra_note}</div>{table}
<script type="application/json" id="c2-cfg">{cfg_json(t, extra_cfg)}</script>'''

def how_section(t, name):
    paras = ''.join(f'<p class="ds-p"{" style=%smargin-top:12px%s" % (chr(34), chr(34)) if i else ""}>{p}</p>' for i, p in enumerate(t['how']))
    return section(f'How the {name.lower() if name[:2].islower() else name} works', f'<div class="ds-split2"><div>{paras}<p class="ds-p" style="margin-top:12px"><b>{t["formula"]}</b></p></div>{checks(t["vars"])}</div>')

def example_section(t, name):
    d = _def(t['fields'])
    if t['js'] == 'greeks': d['days'] = 7
    return section('Worked example', f'<div class="ds-card"><p class="ds-p">{example_block(t, d)}</p><p class="ds-note">Computed with the default values in the calculator above.</p></div>')

def lead_section(name, uid):
    return section('Ready to put your plan to work?', f'''<div class="ds-split2"><div><p class="ds-p">Open a free Demat account to invest in stocks, mutual funds and IPOs from one place.</p>
{checks(['No account opening charges', '₹11 flat per executed order*', 'Paperless KYC in minutes'])}</div>{lead_card('calc-' + uid, 'Open a free Demat account', 'Join 9 lakh customers. No account opening charges.', uid)}</div>''')

def related_section(slugs, family=None):
    items = []
    by = {s: (t, d, c) for t, s, d, c in HUB}
    for s in slugs:
        if s in by:
            t, d, c = by[s]; items.append((CALC_ICON[c], t, d, f'/calculators/{s}', 'Calculate'))
        elif s in LIVE:
            items.append(('calc', disp(s), LIVE[s]['desc'][:110].rstrip(' .,') + '.', f'/calculators/{s}', 'Calculate'))
    body = feat_grid(items[:6], 3)
    return section('Related calculators', body, id='related')

def all_calcs_links(current):
    links = ''.join(f'<a href="{E(L("/calculators/" + s))}"{" aria-current=page" if s == current else ""}>{t}</a>' for t, s, d, c in HUB)
    return f'<p class="ds-links">{links}</p><p style="margin:12px 0 0"><a class="ds-link ds-arrow" href="{L("/calculators")}">All calculators</a></p>'

def breadcrumb_ld(name, slug):
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE}, {'@type': 'ListItem', 'position': 2, 'name': 'Calculators', 'item': SITE + '/calculators'},
        {'@type': 'ListItem', 'position': 3, 'name': name, 'item': f'{SITE}/calculators/{slug}'}]}
def app_ld(name, slug, desc):
    return {'@context': 'https://schema.org', '@type': 'WebApplication', 'name': name, 'url': f'{SITE}/calculators/{slug}', 'applicationCategory': 'FinanceApplication', 'operatingSystem': 'Web',
            'description': desc, 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'INR'}, 'provider': {'@type': 'Organization', 'name': 'Indiabulls Securities Limited', 'url': SITE}}

def title_of(slug, name, fallback):
    t = LIVE.get(slug, {}).get('title') or fallback
    if 'Stock Broker & Online' in t: t = fallback
    return t if 'Indiabulls' in t else t + TITLE_TAIL
def desc_of(slug, fallback):
    d = LIVE.get(slug, {}).get('desc') or ''
    return fallback if 'Trade stocks, F&O, commodities' in d or not d else d

def calc_page(slug, t, name, faqs, extra_cfg=None, variant=None, rel=None, hero_sub=None, title=None, desc=None, extra_sections=''):
    """Render one calculator page from its type config t. variant = dict(family, label, links, ref) for bank/AMC pages."""
    uid = slug.replace('-calculator', '')
    sub = hero_sub or t['sub']
    body = hero(slug, name[0].upper() + name[1:] if name[0].islower() else name, sub, None, lead=False, actions=False, crumbs=[('Home', '/'), ('Calculators', '/calculators'), (name, None)])
    body += section(t['h2'], calc_card(t, extra_cfg), id='calc')
    if variant and variant.get('ref'): body += variant['ref']
    body += how_section(t, name)
    body += example_section(t, name)
    if t.get('facts'): body += section('Key facts', feat_grid([(i, a, b, None, None) for i, a, b in t['facts']], 4 if len(t['facts']) == 4 else 3))
    body += extra_sections
    body += lead_section(name, uid)
    body += section('Frequently asked questions', faq(faqs))
    body += related_section(rel or t['rel'])
    if variant and variant.get('links'): body += section(variant['links'][0], f'<p class="ds-links">{variant["links"][1]}</p>')
    body += section('More calculators', all_calcs_links(slug))
    body += band('Start investing with ₹11 flat brokerage*', 'Open a free Demat account in minutes. No account opening charges.', ('Open free account', ONBOARD), ('Download app', APP))
    body += learn(LEARN[5:] + LEARN[:2])
    body += f'<section class="ds-section"><p class="ds-note" style="margin-top:0">{t["disc"]} Indiabulls Securities is a SEBI-registered stock broker. Investments in the securities market are subject to market risks.</p></section>'
    fb_title = f'{name} | Indiabulls Securities'
    ttl = title or title_of(slug, name, fb_title)
    d = desc or desc_of(slug, f'{sub}')
    return page(slug, ttl, d, body, '/calculators', [faq_ld(faqs), breadcrumb_ld(name, slug), app_ld(name, slug, d)], scripts=('assets/calc.js',), path=f'/calculators/{slug}')

# ------------------------------------------------------------------ registration: the 24 calculator types
def make_base(k):
    t = T[k]; slug = t['slug']; live = LIVE[slug]
    faqs = [(q, a) for q, a in live['faqs']]
    fn = lambda: calc_page(slug, t, disp(slug) if slug in {s for _, s, _, _ in CALCS} else t['name'], faqs)
    return fn

BASE_SLUGS = []
for k, t in T.items():
    slug = t['slug']
    if slug in ('sip-calculator',): continue
    if k in ('emi_home', 'emi_car', 'emi_pers'): pass
    reg('/calculators/' + slug, 'calc-' + slug + '.html', make_base(k), label=t['name'][0].upper() + t['name'][1:], desc=t['sub'][:90].rstrip(' .') + '.', group='Calculators', k=slug.replace('-', ' '))
    BASE_SLUGS.append(slug)
