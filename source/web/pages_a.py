"""Home, Pricing, Calculators hub, SIP calculator."""
from shell import *
from data import *

def chg(pct):
    c = 'up' if pct > 0 else 'dn' if pct < 0 else 'nt'
    a = '▲ ' if pct > 0 else '▼ ' if pct < 0 else ''
    return f'<div class="ds-chg {c}">{a}{abs(pct):.2f}%</div>'

def idx_strip(names=('Nifty 50', 'Nifty IT', 'Nifty Pharma', 'Nifty PSU Bank', 'Nifty FMCG', 'Nifty Smallcap 100')):
    by = {i[0]: i for i in INDICES}
    out = '<div class="ds-scroll">'
    for n in names:
        i = by[n]
        out += f'<a class="ds-idx" href="indices.html"><span>{n}</span><b>{inr(i[3], 2)}</b>{chg(i[5])}</a>'
    return out + '</div>'

BLOGS_GENERIC = [('Butterfly option strategy', '/blog'), ('What is EBITDA?', '/blog'), ('What is a GTT order?', '/blog'),
                 ('Difference between equity and preference shares', '/blog'), ('What is LTP in the share market?', '/blog'), ('Bid and ask price explained', '/blog')]

# ------------------------------------------------------------------ HOME
def home():
    faqs = [
        ('What is Indiabulls Securities?', 'Indiabulls Securities Limited (formerly Dhani Stocks Limited) is a SEBI-registered stock broker. You can trade equity, derivatives, commodities and currency, apply for IPOs and invest in mutual funds from one account.'),
        ('How can I open a trading account?', ['Enter your mobile number above, complete your KYC online and your account is activated after verification. Opening is quicker if your KYC is already verified with a KRA and your documents are correct.', 'You can place trades once your Unique Client Code (UCC) is verified. There are no account opening charges.']),
        ('Can I trade from my mobile phone?', 'Yes. Trade on the Indiabulls Securities mobile app, the IBT ProTrade web terminal or the PIB EXE desktop platform.'),
        ('How do I invest in IPOs?', 'Log in to your trading account, open the IPO section, pick an open issue, choose your lot size and apply using UPI. You can track the allotment status from your dashboard.'),
    ]
    body = hero('index', 'Redefining the way <span style="color:var(--accent)">you trade</span>',
                'Stocks, F&amp;O, IPOs and mutual funds in one account. Trade smarter with a ₹11 flat fee per executed order across all segments*.',
                ['₹11 per executed order on all segments*', 'Seamless trading on mobile, web and desktop', 'Real-time market insights at your fingertips', 'Quick, paperless account opening'])
    body += trust()
    body += section('Markets today', idx_strip() + f'<p class="ds-note">Snapshot, {SNAP}. Prices are delayed. <a class="ds-a" href="indices.html">See all indices</a></p>')
    body += section('Explore our key offerings', feat_grid([
        ('chart', 'Stocks', 'Invest in your favourite stocks with real-time insights and powerful tools.', '/stock', None),
        ('pie', 'Mutual funds', 'Invest in mutual funds online and monitor your portfolio effortlessly.', '/mutual-fund', None),
        ('repeat', 'Stock SIP', 'Build wealth steadily by investing monthly in your favourite stocks.', '/stock-sip', None),
        ('rocket', 'IPO', 'Apply for upcoming IPOs and become a shareholder from day one.', '/ipo', None),
        ('percent', 'MTF', 'Margin trading at a flat 14% interest.', '/margin-trading-facility', None),
        ('layers', 'ETFs', 'Diversify across an index or sector in a single trade.', '/etf', None),
        ('gift', 'NFOs', 'Discover new fund offers as they open.', '/mutual-fund/nfo', None),
        ('gold', 'Bonds and G-Secs', 'Add fixed-income instruments to your portfolio.', '/bonds', None),
    ], 4), sub='Multiple market opportunities in one place', id='offerings')
    body += section('Why choose us', feat_grid([
        ('wallet', 'Flat ₹11 per executed order*', 'Buy or sell across segments at a flat ₹11 per executed order. Brokerage never grows with your trade size.', '/pricing', 'See all charges'),
        ('percent', 'Flat 14% interest on MTF', 'Trade with margin at a fixed 14% interest. No slabs, no surprises.', '/margin-trading-facility', None),
        ('bolt', 'Power-packed platforms', 'Mobile app, web terminal and desktop. Charts, option chain and analytics included.', '/derivative-trading', 'Explore platforms'),
        ('headset', 'Expert assistance when you need it', 'Reach your Relationship Manager for market updates, guidance and support.', '/support', 'Get support'),
    ], 4), sub='Clear, simple and built for confident trading')
    est = f'''<div class="ds-card"><div class="ds-split2"><div>
<h3 class="ds-h3" style="margin-top:0">What will it cost you?</h3><p class="ds-p">Brokerage is the lower of 2.5% or ₹11 per executed order, so it is never more than ₹11.</p>
<div style="margin-top:16px">{fld('hm-orders', 'Orders a month', 20, mn=1, mx=500, step=1, lo='1', hi='500')}</div></div>
<div><div class="ds-kv"><div><span>Brokerage, at most</span><b class="ds-big" id="hm-brk">₹220</b></div><div><span>Account opening</span><b class="ds-big">₹0</b></div><div><span>Demat AMC</span><b class="ds-big">₹25<small style="font-size:12px;font-weight:400;color:var(--mut)"> + GST a month</small></b></div></div>
<p class="ds-note">Statutory charges (STT, exchange charges, GST, SEBI fees, stamp duty) are extra. <a class="ds-a" href="pricing.html#estimate">Estimate them for a trade</a>.</p>
<div class="ds-actions" style="margin-top:20px"><a class="ds-btn ds-btn-p" href="{ONBOARD}" data-cta="pricing-snapshot">Open account</a><a class="ds-btn ds-btn-s" href="pricing.html">View all charges</a></div></div></div></div>'''
    body += section('Pricing that stays simple', est, id='pricing')
    algo = f'''<div class="ds-split2"><div>
{checks(['Automate strategies with no-code templates', 'Execute trades in real time', 'Remove emotional bias from your orders'])}
<div class="ds-actions"><a class="ds-btn ds-btn-p" href="{ONBOARD}" data-cta="algo">Get started today</a><a class="ds-link ds-arrow" href="{SITE}/ib-algo">Explore IB Algo</a></div></div>
<div>{tabs('tools', ['IB Algo', 'Option analytics', 'Option chain', 'F&amp;O analytics', 'Charts'], [
        f'<p class="ds-p">Build and run strategies without writing code. Use ready templates, automate entries and exits, and review insights on how they perform.</p><p style="margin:8px 0 0"><a class="ds-link ds-arrow" href="{SITE}/ib-algo">Explore IB Algo</a></p>',
        f'<p class="ds-p">Read option interest, combined OI and multi-strike OI in one place to see where the market is positioned.</p><p style="margin:8px 0 0"><a class="ds-link ds-arrow" href="{SITE}/option-analytics">Explore option analytics</a></p>',
        f'<p class="ds-p">A live option chain with Greeks, open interest and premiums, so you can pick a strike with confidence.</p><p style="margin:8px 0 0"><a class="ds-link ds-arrow" href="{SITE}/option-chain">Open the option chain</a></p>',
        f'<p class="ds-p">Track OI build-up, historical build-up and FII/DII data to follow the flow of money in derivatives.</p><p style="margin:8px 0 0"><a class="ds-link ds-arrow" href="{SITE}/f&o-analytics">Explore F&amp;O analytics</a></p>',
        f'<p class="ds-p">TradingView-powered charts with candlesticks, hundreds of indicators and drawing tools.</p><p style="margin:8px 0 0"><a class="ds-link ds-arrow" href="{SITE}/charts-for-traders">See the charts</a></p>'], 'Trading tools')}</div></div>'''
    body += section('Trade smarter with advanced tools', algo, sub='Powerful tools built for faster and wiser trading', id='tools')
    body += section('Open your account in 3 steps', steps([
        ('Enter your mobile number', 'Start with your number. We verify it with a one-time password.'),
        ('Complete your KYC online', 'Add your PAN and Aadhaar details and sign digitally. No paperwork and no cheque.'),
        ('Add funds and start investing', 'Once your Unique Client Code (UCC) is verified, place your first order.')]) +
        f'<div class="ds-actions"><a class="ds-btn ds-btn-p" href="{ONBOARD}" data-cta="steps">Open free account</a></div>', id='how')
    body += section('Expert guidance for confident investments', feat_grid([
        ('trend', 'Expert advice', 'Access market updates and insights.', None, None),
        ('headset', 'Dedicated support', 'Guidance aligned to your investment goals.', None, None),
        ('book', 'In-depth research', 'Fund analysis and market reports to back your decisions.', None, None)], 3) +
        f'<div class="ds-actions"><a class="ds-btn ds-btn-s" href="{SITE}/support">Talk to a Relationship Manager</a></div>',
        lede='Our Assisted Brokerage Model pairs you with a Relationship Manager for personalised guidance.')
    body += section('Frequently asked questions', faq(faqs))
    body += section('Articles that simplify trading', blogs(BLOGS_GENERIC), sub='Learn strategies for smarter, more confident trades')
    body += learn(LEARN)
    body += band('Start trading with ₹11 flat brokerage*', 'Open a free Demat account in minutes. No account opening charges.', ('Open free account', ONBOARD), ('Download app', APP))
    return page('index', 'Stock Broker & Online Trading Platform in India | Indiabulls Securities',
                'Open a free Demat account with Indiabulls Securities. ₹11 flat per executed order across segments, flat 14% MTF, IPOs, mutual funds and F&O on mobile, web and desktop.',
                body, '/', [faq_ld(faqs), {'@context': 'https://schema.org', '@type': 'Organization', 'name': 'Indiabulls Securities', 'url': SITE,
                                            'logo': LOGO % 'light'}])

# ------------------------------------------------------------------ PRICING
def pricing():
    faqs = [
        ('What are the brokerage charges for intraday trading?', 'Intraday brokerage is the lower of 2.5% or ₹11 per executed order, so a flat ₹11 at most. There are no percentage-based fees on large trades.'),
        ('Are there any hidden charges?', 'No. Brokerage and every statutory charge (STT, exchange transaction charges, GST, SEBI fees and stamp duty) are listed on this page. Opening an account and holding an inactive account are free.'),
        ('What is AMC and how much do you charge?', 'AMC is the annual maintenance charge for your Demat account. At Indiabulls Securities it is ₹25 plus GST per month.'),
        ('What are DP charges and when do they apply?', 'DP charges apply on specific Demat actions. Pledge creation, confirmation, closure and invocation cost ₹35 or 0.02% of the transaction value, whichever is higher. Margin pledge creation and closure cost ₹15.'),
    ]
    est = f'''<div class="ds-card" id="estimate" data-calc="brk"><div class="ds-calc"><div>
<div class="ds-fld"><div class="ds-fh"><span>Segment</span></div>{chips('brk-seg', [('delivery', 'Equity delivery'), ('intraday', 'Equity intraday'), ('futures', 'Futures'), ('options', 'Options')], 'Segment')}</div>
<div class="ds-fld"><div class="ds-fh"><span>Exchange</span></div>{chips('brk-ex', [('nse', 'NSE'), ('bse', 'BSE')], 'Exchange')}</div>
{fld('brk-buy', 'Buy price', 1000, '₹', mn=1, mx=100000, step=1, lo='₹1', hi='₹1,00,000')}
{fld('brk-sell', 'Sell price', 1020, '₹', mn=1, mx=100000, step=1, lo='₹1', hi='₹1,00,000')}
{fld('brk-qty', 'Quantity', 100, '', mn=1, mx=10000, step=1, lo='1', hi='10,000')}</div>
<div><ul class="ds-lt" aria-live="polite"><li>Turnover (buy + sell)<b data-out="turnover">–</b></li><li>Brokerage<b data-out="brokerage">–</b></li><li>STT / CTT<b data-out="stt">–</b></li><li>Exchange transaction charges<b data-out="txn">–</b></li><li>GST (18%)<b data-out="gst">–</b></li><li>SEBI charges<b data-out="sebi">–</b></li><li>Stamp duty<b data-out="stamp">–</b></li></ul>
<div class="ds-kv" style="margin-top:16px;grid-template-columns:repeat(2,minmax(0,1fr))"><div><span>Total charges</span><b class="ds-big" data-out="total">–</b></div><div><span>Net profit or loss after charges</span><b class="ds-big" data-out="net">–</b></div></div>
<p class="ds-note">An estimate using the rates on this page. Final charges are on your contract note.</p>
<div class="ds-actions" style="margin-top:16px"><a class="ds-btn ds-btn-p" href="{ONBOARD}" data-cta="estimator">Open account and trade at ₹11</a></div></div></div></div>'''
    rate = lambda *r: list(r)
    eq = table('Equity and F&O charges', ['Charge', ('Equity delivery', False), ('Equity intraday', False), ('Futures', False), ('Options', False)], [
        ['Brokerage', 'Lower of 2.5% or ₹11', 'Lower of 2.5% or ₹11', 'Lower of 2.5% or ₹11', '₹11 per order'],
        ['STT / CTT', '0.1% buy and sell', '0.025% sell', '0.05% sell', '0.15% sell (premium)'],
        ['Exchange transaction charges', 'NSE 0.00307%<small>BSE 0.00375%</small>', 'NSE 0.00307%<small>BSE 0.00375%</small>', 'NSE 0.00183%<small>BSE 0%</small>', 'NSE 0.03553%<small>BSE 0.0325% (premium)</small>'],
        ['GST', '18% on brokerage, SEBI and transaction charges', '18%', '18%', '18%'],
        ['SEBI charges', '₹10 per crore', '₹10 per crore', '₹10 per crore', '₹10 per crore'],
        ['Stamp duty', '0.015% buy<small>or ₹1,500 per crore</small>', '0.003% buy<small>or ₹300 per crore</small>', '0.002% buy<small>or ₹200 per crore</small>', '0.003% buy<small>or ₹300 per crore</small>']])
    cur = table('Currency charges', ['Charge', ('Currency futures', False), ('Currency options', False)], [
        ['Brokerage', 'Lower of 2.5% or ₹11', 'Lower of 2.5% or ₹11'], ['STT / CTT', 'Not applicable', 'Not applicable'],
        ['Exchange transaction charges', 'NSE 0.0004%', 'NSE 0.0331%'], ['GST', '18%', '18%'],
        ['SEBI charges', '₹10 per crore', '₹10 per crore'], ['Stamp duty', '0.0001% buy', '0.0001% buy']])
    com = table('Commodity charges', ['Charge', ('Commodity futures', False), ('Commodity options', False)], [
        ['Brokerage', 'Lower of 2.5% or ₹11', 'Lower of 2.5% or ₹11'], ['STT / CTT', '0.01% sell', '0.05% sell'],
        ['Exchange transaction charges', 'MCX 0.00210% of turnover', 'MCX 0.04180% of turnover'], ['GST', '18%', '18%'],
        ['SEBI charges', '₹5 per crore', '₹5 per crore'], ['Stamp duty', '0.002% buy', '0.003% buy']])
    dm = table('Demat account charges', ['Service', ('Charge', False)], [
        ['Account opening', '₹0'], ['Annual maintenance (AMC)', '₹25 + GST per month'], ['Inactive account', 'No charge'],
        ['Pledge creation, confirmation, closure and invocation', '₹35 or 0.02% of value, whichever is higher'], ['Margin pledge creation and closure', '₹15']])
    body = hero('pricing', 'Transparent pricing. <span style="color:var(--accent)">No hidden charges.</span>',
                'Simple, affordable brokerage with every charge listed. Pay a flat ₹11 per executed order across segments*.',
                ['₹0 account opening and no inactivity charges', 'Brokerage never above ₹11 per executed order*', 'Flat 14% interest on margin trading (MTF)', 'Demat AMC of just ₹25 + GST a month'])
    body += trust([('₹0', 'Account opening'), ('₹11', 'Flat per executed order*'), ('14%', 'Flat MTF interest'), ('₹25 + GST', 'Demat AMC per month')])
    body += section('Estimate your charges', est, lede='Enter a trade to see every charge, with the exact rates from the tables below.')
    body += section('Brokerage and charges', tabs('seg', ['Equity and F&amp;O', 'Currency', 'Commodity'], [eq, cur, com], 'Segment') +
                    '<p class="ds-note">Brokerage is the lower of 2.5% or ₹11 per executed order. Statutory charges are set by the exchanges, SEBI and the government.</p>', id='charges')
    body += section('Demat account fees', dm)
    body += section('What you get', feat_grid([
        ('shield', 'No hidden charges', 'Every fee is on this page. Your contract note matches it line by line.', None, None),
        ('bolt', 'Pro tools included', 'Charts, option chain and analytics at no extra subscription.', None, None),
        ('headset', 'Human support', 'Assisted brokerage with a Relationship Manager.', None, None)], 3))
    body += section('Frequently asked questions', faq(faqs))
    body += band('Trade at ₹11 flat. Open your account in minutes.', 'No account opening charges and no inactivity charges.', ('Open Demat account now', ONBOARD), ('Download app', APP))
    return page('pricing', 'Brokerage Charges & Pricing: ₹11 Flat Brokerage | Indiabulls Securities',
                'Transparent pricing with no hidden charges. ₹11 flat per executed order, ₹0 account opening, ₹25 + GST monthly Demat AMC. Estimate your charges for any trade.',
                body, '/pricing', [faq_ld(faqs)])

# ------------------------------------------------------------------ CALCULATORS HUB
def calculators():
    cats = [('all', 'All'), ('Invest', 'Invest'), ('Save', 'Save'), ('Plan', 'Plan'), ('Trade', 'Trade'), ('Loans', 'Loans'), ('Tax', 'Tax')]
    cards = ''
    for t, s, d, c in CALCS:
        href = f'/calculators/{s}'
        cards += (f'<a class="ds-card ds-feat" href="{E(L(href))}" data-cat="{c}" data-text="{E((t + " " + d).lower())}">{icobox(CALC_ICON[c])}<h3>{t}</h3><p>{d}</p>'
                  f'<span class="ds-go">Calculate</span></a>')
    grid = f'''<div class="ds-toolbar"><div class="ds-search"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg>
<input id="calc-q" type="search" placeholder="Search calculators" aria-label="Search calculators" autocomplete="off"></div>{chips('calc-cat', cats, 'Calculator type')}</div>
<div class="ds-grid ds-grid-3" id="calc-grid" data-count="calc-n">{cards}</div><div class="ds-empty" id="calc-empty" hidden>No calculator matches your search. Try another word.</div>'''
    body = hero('calculators', 'Calculators', 'Tools to help you plan, analyse and trade smarter. Free, instant and no sign-up needed.', None, lead=False, actions=False,
                extra=f'<div class="ds-card"><h2 class="ds-h3" style="margin-top:0">Most used</h2><ul class="ds-lt"><li><a class="ds-a" href="sip-calculator.html">SIP calculator</a><span>Grow wealth monthly</span></li><li><a class="ds-a" href="{SITE}/calculators/brokerage-calculator">Brokerage calculator</a><span>Know your charges</span></li><li><a class="ds-a" href="{SITE}/calculators/income-tax-calculator">Income tax calculator</a><span>Old or new regime</span></li><li><a class="ds-a" href="{SITE}/calculators/emi-calculator">EMI calculator</a><span>Plan your loan</span></li></ul></div>',
                crumbs=[('Home', '/'), ('Calculators', None)])
    body += section('All calculators (<span id="calc-n">25</span>)', grid, id='all')
    body += section('Put your plan to work', feat_grid([
        ('repeat', 'Start a SIP', 'Turn your calculation into a monthly habit with mutual fund SIPs from ₹100 a month.', '/mutual-fund', 'Explore mutual funds'),
        ('rocket', 'Invest in IPOs', 'Apply for open and upcoming issues using UPI.', '/ipo', 'See the IPO list'),
        ('chart', 'Trade at ₹11 flat', 'Stocks, F&amp;O, currency and commodity at a flat ₹11 per executed order*.', '/pricing', 'See all charges')], 3))
    body += band('Ready to invest what you planned?', 'Open a free Demat account in minutes and start your first SIP or trade.', ('Open free account', ONBOARD), None)
    body += learn(LEARN[5:] + LEARN[:2])
    return page('calculators', 'Financial Planning Calculators for SIP, Lumpsum & More | Indiabulls Securities',
                'Free SIP, lumpsum, SWP, FD, PPF, NPS, EMI, brokerage and income tax calculators. Plan, analyse and trade smarter with Indiabulls Securities.',
                body, '/calculators')

# ------------------------------------------------------------------ SIP CALCULATOR
def sip_card(cta='sip-calc', rate=12):
    return f'''<div class="ds-card" data-calc="sip"><div class="ds-tabs" role="tablist" aria-label="Investment type" data-tabs="sipmode" style="margin:-4px 0 20px">
<button role="tab" aria-selected="true" tabindex="0" data-mode="sip">SIP</button><button role="tab" aria-selected="false" tabindex="-1" data-mode="lump">Lump sum</button></div>
<div class="ds-calc"><div>
<div class="ds-fld" id="sip-amt-wrap"></div>
{fld('sip-rate', 'Expected return rate (p.a.)', rate, unit_post='%', mn=1, mx=30, step=0.5, lo='1%', hi='30%')}
{fld('sip-yrs', 'Time period', 10, unit_post='Yr', mn=1, mx=40, step=1, lo='1 yr', hi='40 yr')}</div>
<div class="ds-res"><div class="ds-kv" style="grid-template-columns:repeat(3,minmax(0,1fr))"><div><span>Invested amount</span><b data-out="inv">–</b></div><div><span>Est. returns</span><b data-out="ret">–</b></div><div><span>Total value</span><b data-out="tot">–</b></div></div>
<div><div class="ds-big" data-out="tot2" aria-live="polite">–</div><div class="ds-split" style="margin-top:12px"><i data-bar="inv"></i><i data-bar="ret"></i></div>
<p class="ds-leg"><span><i></i>Invested amount</span><span><i class="a"></i>Est. returns</span></p></div>
<svg class="ds-chart" id="sip-chart" role="img" aria-label="Chart of invested amount and total value by year" viewBox="0 0 520 220"></svg></div></div>
<p class="ds-note">Returns are estimates and not guaranteed. Mutual fund investments are subject to market risks.</p>
<div class="ds-actions" style="margin-top:16px"><a class="ds-btn ds-btn-p" href="{ONBOARD}" data-cta="{cta}">Start investing with Indiabulls</a><a class="ds-btn ds-btn-s" href="mutual-fund.html">Explore mutual funds</a></div></div>
<details class="ds-acc" style="margin-top:12px"><summary>Year-wise growth</summary><div class="ds-body" style="padding:0"><div class="ds-tw" style="border:0;border-radius:0"><table id="sip-table"><caption class="ds-sr">Year-wise growth of your investment</caption><thead><tr><th scope="col">Year</th><th scope="col">Invested</th><th scope="col">Returns</th><th scope="col">Total value</th></tr></thead><tbody></tbody></table></div></div></details>'''

def sip():
    faqs = [
        ('What is a SIP?', 'A Systematic Investment Plan (SIP) lets you invest a fixed amount in a mutual fund at regular intervals, usually monthly. It builds the habit of investing and spreads your purchases over market highs and lows.'),
        ('How is SIP return calculated?', ['This calculator uses the future value of an annuity due: M = P × [((1 + i)ⁿ − 1) ÷ i] × (1 + i).', 'P is the monthly investment, i is the monthly rate (annual rate ÷ 12) and n is the number of monthly instalments.']),
        ('Are SIP returns guaranteed?', 'No. Mutual fund returns depend on market performance and are not guaranteed. The calculator assumes a constant return, which real markets do not deliver every year.'),
        ('What is the minimum amount to start a SIP?', 'You can start a SIP with as little as ₹100 a month in many mutual fund schemes. The minimum differs by scheme.'),
        ('SIP or lump sum: which is better?', 'A SIP spreads your investment over time and suits regular income. A lump sum puts the full amount to work at once and suits surplus money. Use the Lump sum tab to compare both.'),
    ]
    calc = sip_card()
    amcs = ''.join(f'<a href="{SITE}/calculators/{s}-sip-calculator">{n} SIP calculator</a>' for n, s in AMC_SIP)
    body = hero('sip', 'SIP calculator', 'Plan your systematic investment and estimate long-term returns with compounding. Change the numbers and see the result instantly.', None, lead=False, actions=False,
                extra='', crumbs=[('Home', '/'), ('Calculators', '/calculators'), ('SIP calculator', None)])
    body += section('Estimate your returns', calc, id='calc')
    body += section('How the SIP calculator works', f'''<div class="ds-split2"><div><p class="ds-p">Each month your instalment is invested and earns the monthly return. Because the earnings are reinvested, growth compounds: the longer you stay invested, the larger the share of your final value that comes from returns.</p>
<p class="ds-p" style="margin-top:12px"><b>M = P × [((1 + i)ⁿ − 1) ÷ i] × (1 + i)</b></p></div>
{checks(['<strong>M</strong> is the amount you receive at maturity.', '<strong>P</strong> is the amount you invest each month.', '<strong>n</strong> is the number of monthly instalments.', '<strong>i</strong> is the monthly rate of return (annual rate ÷ 12).'])}</div>''')
    body += section('Why invest through a SIP', feat_grid([
        ('repeat', 'Discipline', 'A fixed date and amount builds the habit without timing the market.', None, None),
        ('chart', 'Rupee-cost averaging', 'You buy more units when prices fall and fewer when they rise.', None, None),
        ('wallet', 'Start small', 'Begin with as little as ₹100 a month in many schemes.', None, None),
        ('trend', 'Compounding', 'Returns earn returns. Time does the heavy lifting.', None, None)], 4))
    body += band('Turn this plan into a SIP', 'Open a free Demat account and start investing in mutual funds in minutes.', ('Open free account', ONBOARD), ('Explore mutual funds', '/mutual-fund'))
    body += section('Mutual fund SIP calculators', f'<p class="ds-links">{amcs}</p>')
    body += section('More calculators', feat_grid([('calc', t, d, f'/calculators/{s}', 'Calculate') for t, s, d, c in CALCS if s in ('lumpsum-calculator', 'step-up-sip-calculator', 'swp-calculator')], 3) +
                    f'<p style="margin:12px 0 0"><a class="ds-link ds-arrow" href="calculators.html">All 25 calculators</a></p>')
    body += section('Frequently asked questions', faq(faqs))
    return page('sip-calculator', 'SIP Calculator: Systematic Investment Plan Calculator Online | Indiabulls Securities',
                'Free SIP calculator. Estimate the maturity value of your monthly mutual fund investment, see year-wise growth and compare it with a lump sum.',
                body, '/calculators', [faq_ld(faqs)])
