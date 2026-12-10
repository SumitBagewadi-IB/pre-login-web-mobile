"""Data for the v8 pages. 'live' = read from indiabullssecurities.com on 09 Dec 2026; 'sample' = generated placeholder."""
import random

SNAP = '09 Dec 2026'   # date the live snapshot was taken

# ---- live: Indian indices, NSE, page 1 (last, day change, pct, open, high, low, previous close)
INDICES = [
    ('Nifty IT', 'nifty-it', 'CNXIT', 34443.95, 1520.05, 4.62, 33151.35, 34444.85, 33132.95, 32923.9, 'Sectoral'),
    ('Nifty Pharma', 'nifty-pharma', 'CNXPHARMA', 30338.6, 498.05, 1.67, 29924.25, 30338.6, 29892.55, 29840.55, 'Sectoral'),
    ('Nifty Smallcap 50', 'nifty-smallcap-50', 'SMALLCAP50', 10173.15, 143.15, 1.43, 10063.3, 10173.15, 10047.2, 10030, 'Broad market'),
    ('Nifty CPSE', 'nifty-cpse', 'CPSE', 6332.4, 71, 1.13, 6270.05, 6332.4, 6257.05, 6261.4, 'Thematic'),
    ('Nifty PSU Bank', 'nifty-psu-bank', 'CNXPSUBANK', 9701.05, 104.35, 1.09, 9601.7, 9701.05, 9571.05, 9596.7, 'Sectoral'),
    ('Nifty Smallcap 100', 'nifty-smallcap-100', 'CNXSMALLCA', 19917.65, 199.05, 1.01, 19756.95, 19917.65, 19722.35, 19718.6, 'Broad market'),
    ('Nifty PSE', 'nifty-pse', 'CNXPSE', 9630.4, 84.2, 0.88, 9563.4, 9630.4, 9529.8, 9546.2, 'Thematic'),
    ('Nifty 50', 'nifty-50', 'NIFTY', 25921.2, 222.3, 0.87, 25726.9, 25921.2, 25677, 25698.9, 'Broad market'),
    ('Nifty FMCG', 'nifty-fmcg', 'CNXFMCG', 49623.45, 413.35, 0.84, 49269.6, 49623.45, 49123, 49210.1, 'Sectoral'),
    ('Nifty 100', 'nifty-100', 'CNX100', 26798.45, 207.5, 0.78, 26620.35, 26798.45, 26557.95, 26590.95, 'Broad market'),
]

# ---- live: NSE top gainers (name, ticker, slug, price, pct, volume)
GAINERS = [
    ('Tech Mahindra Ltd', 'TECHM', 'tech-mahindra-limited', 963.05, 5.38, 11016014),
    ('HCL Technologies Ltd', 'HCLTECH', 'hcl-technologies-ltd', 1512, 5.09, 6567702),
    ('Tata Consultancy Services Ltd', 'TCS', 'tata-consultancy-serv-lt', 2664.6, 4.66, 6417949),
    ('Infosys Ltd', 'INFY', 'infosys-limited', 1221.9, 4.32, 15200229),
    ('Dr Reddys Laboratories Ltd', 'DRREDDY', 'dr-reddy-s-laboratories', 1437, 3.86, 5166961),
    ('JSW Steel Ltd', 'JSWSTEEL', 'jsw-steel-limited', 1346.9, 3.32, 1365600),
    ('Bajaj Finance Ltd', 'BAJFINANCE', 'bajaj-finance-limited', 1087.9, 2.58, 6766291),
    ('Sun Pharmaceutical Industries Ltd', 'SUNPHARMA', 'sun-pharmaceutical-ind-l', 1915, 2.28, 1774682),
    ('NTPC Ltd', 'NTPC', 'ntpc-ltd', 328.75, 2.1, 8000316),
    ('Titan Company Ltd', 'TITAN', 'titan-company-limited', 4668.4, 2.04, 809287),
]
# ---- sample: other tabs (the live page loads these client-side and they did not extract)
_r = random.Random(7)
_POOL = [('Reliance Industries Ltd', 'RELIANCE', 'reliance-industries-ltd', 1334.7), ('HDFC Bank Ltd', 'HDFCBANK', 'hdfc-bank-ltd', 1005.4),
         ('ICICI Bank Ltd', 'ICICIBANK', 'icici-bank-ltd', 1388.2), ('State Bank of India', 'SBIN', 'state-bank-of-india', 842.1),
         ('Bharti Airtel Ltd', 'BHARTIARTL', 'bharti-airtel-ltd', 2072.5), ('ITC Ltd', 'ITC', 'itc-ltd', 405.3),
         ('Larsen & Toubro Ltd', 'LT', 'larsen-toubro-ltd', 3961), ('Maruti Suzuki India Ltd', 'MARUTI', 'maruti-suzuki-india-ltd', 16240),
         ('Asian Paints Ltd', 'ASIANPAINT', 'asian-paints-ltd', 2395.6), ('Axis Bank Ltd', 'AXISBANK', 'axis-bank-ltd', 1260.8),
         ('Hindustan Unilever Ltd', 'HINDUNILVR', 'hindustan-unilever-ltd', 2288.9), ('Tata Steel Ltd', 'TATASTEEL', 'tata-steel-ltd', 171.4)]
def _mk(sign, vols=False):
    rows = []
    for n, t, s, p in _POOL[:10]:
        rows.append((n, t, s, p, round(sign * _r.uniform(1.1, 3.9), 2), _r.randint(900000, 14000000)))
    rows.sort(key=lambda x: -x[5] if vols else x[4] * sign * -1)
    return rows
SAMPLE_TABS = {'Losers': _mk(-1), '52W high': _mk(1), '52W low': _mk(-1), 'Volume': _mk(1, True)}

# ---- live: IPO list (company, slug, category, start, close, band low, band high)
IPOS = [
    ('Mehta Hitech Industries Ltd', 'mehta-hitech-industries-ltd', 'Mainboard', '2026-12-08', '2026-12-10', 225, 240),
    ('Mother Agri Food Ltd', 'mother-agri-food-ltd', 'SME', '2026-12-08', '2026-12-10', 40, 42),
    ('Milestone Gears Ltd', 'milestone-gears-ltd', 'Mainboard', '2026-12-08', '2026-12-10', 211, 222),
    ('Incred Holdings Ltd', 'incred-holdings-ltd', 'Mainboard', '2026-12-09', '2026-12-11', 123, 130),
    ('Aditya Creative Ornaments Ltd', 'aditya-creative-ornaments-ltd', 'SME', '2026-12-09', '2026-12-11', 101, 106),
    ('SOBO Films Holding Ltd', 'sobo-films-holding-ltd', 'SME', '2026-12-09', '2026-12-11', 81, 81),
    ('Veritas Finance Ltd', 'veritas-finance-ltd', 'Mainboard', '2026-12-09', '2026-12-11', 333, 351),
    ('Lalbaba Engineering Ltd', 'lalbaba-engineering-ltd', 'Mainboard', '2026-12-10', '2026-12-14', 400, 422),
    ('Social Worth Technologies Ltd', 'social-worth-technologies-ltd', 'Mainboard', '2026-12-10', '2026-12-14', 170, 179),
    ('Oravel Stays Ltd', 'oravel-stays-ltd', 'Mainboard', '2026-12-11', '2026-12-15', 12, 13),
]

# ---- live: learning links (title, path) per group
LEARN = [
    ('Stock market basics', [
        ('What is SIP investment for beginners', '/blog/what-is-sip-investment-for-beginners'), ('Difference between market and limit orders', '/blog/difference-between-market-and-limit-orders'),
        ('Market breadth and sentiment indicators', '/blog/market-breadth-sentiment-indicators-guide'), ('Investor behaviour and biases', '/blog/investment-behavioural-biases'),
        ('Sensex vs Nifty 50 explained', '/blog/sensex-vs-nifty-50'), ('Difference between NSE and BSE', '/blog/difference-between-nse-and-bse'),
        ('What is diversification in investing', '/blog/what-is-diversification-in-investing'), ('Types of stocks to invest in', '/blog/what-are-different-types-of-stocks'),
        ('What are blue chip stocks', '/blog/what-are-blue-chip-stocks-and-why-they-are-popular'), ('Candlestick patterns for traders', '/blog/candlestick-patterns-for-traders'),
        ('What is algo trading', '/blog/what-is-algo-trading'), ('Stock market circuit breakers explained', '/blog/understanding-stock-market-circuit-breakers')]),
    ('Trading strategies', [
        ('Intraday trading strategies', '/blog/intraday-trading-strategies'), ('Long call butterfly strategy', '/blog/long-call-butterfly'), ('Collar strategy', '/blog/collar'),
        ('Hedging in finance explained', '/blog/finance-hedging-explained'), ('Iron condor strategy', '/blog/iron-condor'), ('Covered call strategy', '/blog/covered-call'),
        ('Bull call spread strategy', '/blog/bull-call-spread'), ('Swing trading strategies', '/blog/what-is-swing-trading'), ('Price action trading', '/blog/price-action-trading'),
        ('Iron butterfly options strategy', '/blog/iron-butterfly'), ('Long straddle options strategy', '/blog/long-straddle'), ('Positional trading strategy', '/blog/positional-trading-strategy-india')]),
    ('Investment options', [
        ('REITs investment guide', '/blog/reits-investment-guide'), ('Value vs growth stocks', '/blog/value-vs-growth-stocks'), ('Best investment sectors 2026', '/blog/top-investment-sectors-2026'),
        ('What are ETFs and why they are popular', '/blog/what-are-etfs-and-why-are-they-gaining-popularity'), ('Types of mutual funds', '/blog/types-of-mutual-funds'),
        ('What is an IPO: guide for beginners', '/blog/what-is-an-ipo-guide-for-beginners'), ('SIP vs lump sum investment', '/blog/sip-vs-lump-sum-investment-which-suits-you'),
        ('Dividend investing explained', '/blog/dividend-investing-explained'), ('What is XIRR in mutual funds', '/blog/what-is-xirr-in-mutual-funds'),
        ('Direct vs regular mutual funds', '/blog/direct-growth-vs-regular-mutual-funds'), ('What are sectoral ETFs', '/blog/what-are-sectoral-etfs'),
        ('How to choose the right mutual fund', '/blog/how-to-choose-the-right-mutual-fund-for-your-goals')]),
    ('Market insights', [
        ('FII vs DII impact on the Indian market', '/blog/fii-vs-dii-indian-market'), ('Market correction: impact on investors', '/blog/market-correction-impact-on-investors'),
        ('US-China trade war and Indian stock markets', '/blog/effect-of-us-china-trade-war-on-indian-stock-markets-sectoral-analysis'), ('Union Budget 2026: key announcements', '/blog/union-budget-2026-key-announcements'),
        ('How macroeconomic factors move Indian stocks', '/blog/how-macro-economic-factors-affect-stocks'), ('How to spot market trends early', '/blog/how-to-spot-market-trends-before-they-become-mainstream'),
        ('GIFT Nifty and market sentiment', '/blog/gift-nifty-market-sentiment-india'), ('Role of SEBI in Indian stock markets', '/blog/sebi-regulations-stock-market'),
        ('Short-term vs long-term capital gains', '/blog/short-term-vs-long-term-capital-gains'), ('Clean energy investment opportunities in India', '/blog/clean-energy-investment-opportunities')]),
    ('Financial planning', [
        ('How to build an emergency fund', '/blog/how-to-build-an-emergency-fund-for-financial-health'), ('Retirement planning in your 30s and 40s', '/blog/retirement-planning-for-30s-and-40s'),
        ('Ways to generate passive income', '/blog/ways-to-generate-passive-income'), ('How to build credit history without a credit card', '/blog/how-to-build-credit-history-without-credit-card'),
        ('How to save on taxes', '/blog/how-to-save-on-taxes'), ('How to create a monthly budget', '/blog/how-to-create-a-monthly-budget'),
        ('Term insurance vs life insurance', '/blog/term-insurance-vs-life-insurance'), ('Sovereign gold bond guide', '/blog/sovereign-gold-bond-complete-guide'),
        ("How to plan a child's education corpus", '/blog/how-to-plan-child-education-corpus-in-india'), ('ELSS for tax saving', '/blog/elss-for-tax-saving'),
        ('How to set financial goals in your 20s', '/blog/how-to-set-financial-goals-in-20s'), ('What is a Ponzi scheme', '/blog/what-is-ponzi-scheme-and-how-to-prevent-from-it')]),
    ('Tools and calculators', [
        ('Investment calculators guide', '/blog/investment-calculators-guide'), ('SIP calculator', '/calculators/sip-calculator'), ('Lumpsum calculator', '/calculators/lumpsum-calculator'),
        ('Step-up SIP calculator', '/calculators/step-up-sip-calculator'), ('SWP calculator', '/calculators/swp-calculator'), ('FD calculator', '/calculators/fd-calculator'),
        ('PPF calculator', '/calculators/ppf-calculator'), ('Retirement calculator', '/calculators/retirement-calculator'), ('EMI calculator', '/calculators/emi-calculator'),
        ('CAGR calculator', '/calculators/cagr-calculator'), ('Brokerage calculator', '/calculators/brokerage-calculator'), ('Income tax calculator', '/calculators/income-tax-calculator')]),
]

# ---- live: 25 calculators (title, path-slug, description, category)
CALCS = [
    ('SIP calculator', 'sip-calculator', 'Plan your systematic investment and estimate long-term returns with compounding.', 'Invest'),
    ('Step-up SIP calculator', 'step-up-sip-calculator', 'Estimate returns when you increase your SIP investment amount every year.', 'Invest'),
    ('SWP calculator', 'swp-calculator', 'Plan systematic withdrawals from your mutual fund investments and track your remaining corpus.', 'Invest'),
    ('Lumpsum calculator', 'lumpsum-calculator', 'Estimate long-term returns on a one-time lumpsum mutual fund investment.', 'Invest'),
    ('FD calculator', 'fd-calculator', 'Estimate the maturity value of your fixed deposit with compounded interest.', 'Save'),
    ('RD calculator', 'rd-calculator', 'Estimate the maturity value of your recurring monthly deposits with compounded interest.', 'Save'),
    ('PPF calculator', 'ppf-calculator', 'Estimate the maturity value and interest on your Public Provident Fund investment.', 'Save'),
    ('EPF calculator', 'epf-calculator', 'Estimate your Employee Provident Fund corpus at retirement based on salary and contributions.', 'Save'),
    ('NPS calculator', 'nps-calculator', 'Estimate your NPS retirement corpus, lumpsum withdrawal and monthly pension.', 'Save'),
    ('Retirement calculator', 'retirement-calculator', 'Estimate the retirement corpus you need and the monthly SIP required to reach it.', 'Plan'),
    ('Goal planning calculator', 'goal-planning-calculator', 'Find the inflation-adjusted future cost of your goal and the SIP or lumpsum needed to fund it.', 'Plan'),
    ('Sukanya Samriddhi Yojana calculator', 'sukanya-samriddhi-yojana-calculator', 'Estimate the maturity value of a Sukanya Samriddhi Yojana account for a girl child.', 'Save'),
    ('Brokerage calculator', 'brokerage-calculator', 'Break down every charge, including STT, GST and SEBI fees, before you trade.', 'Trade'),
    ('Greeks calculator', 'greeks-calculator', 'Compute Delta, Gamma, Theta, Vega and Rho for options contracts instantly.', 'Trade'),
    ('F&O margin calculator', 'margin-calculator', 'Calculate SPAN and exposure margins required for futures and options positions.', 'Trade'),
    ('Stock average calculator', 'stock-average-calculator', 'Calculate your average buy price across multiple stock purchases.', 'Trade'),
    ('GST calculator', 'gst-calculator', 'Add or remove GST from any amount and see the CGST and SGST split instantly.', 'Tax'),
    ('CAGR calculator', 'cagr-calculator', 'Find the compound annual growth rate of your investment between two values.', 'Invest'),
    ('Inflation calculator', 'inflation-calculator', 'See how inflation erodes purchasing power and estimate the future cost of your goals.', 'Plan'),
    ('EMI calculator', 'emi-calculator', 'Calculate your loan EMI, total interest and a year-wise amortisation schedule.', 'Loans'),
    ('Home loan EMI calculator', 'home-loan-emi-calculator', 'Calculate your home loan EMI, total interest and a year-wise amortisation schedule.', 'Loans'),
    ('Car loan EMI calculator', 'car-loan-emi-calculator', 'Calculate your car loan EMI, total interest and a year-wise amortisation schedule.', 'Loans'),
    ('Personal loan EMI calculator', 'personal-loan-emi-calculator', 'Calculate your personal loan EMI, total interest and a year-wise amortisation schedule.', 'Loans'),
    ('Income tax calculator', 'income-tax-calculator', 'Compare your tax liability under the old and new tax regimes and see which one saves you more.', 'Tax'),
    ('HRA calculator', 'hra-calculator', 'Find out how much of your House Rent Allowance is tax-exempt under Section 10(13A).', 'Tax'),
]
CALC_ICON = {'Invest': 'trend', 'Save': 'wallet', 'Plan': 'target', 'Trade': 'chart', 'Tax': 'percent', 'Loans': 'doc'}

AMC_SIP = [('UTI', 'uti'), ('Tata', 'tata'), ('SBI', 'sbi'), ('Nippon India', 'nippon-india'), ('Mirae Asset', 'mirae-asset'),
           ('Kotak', 'kotak'), ('ICICI', 'icici'), ('HDFC', 'hdfc'), ('Axis', 'axis'), ('Aditya Birla', 'aditya-birla')]

def inr(x, d=0):
    """Indian digit grouping: 1,23,456.78"""
    s = f'{abs(x):.{d}f}'
    ip, _, fp = s.partition('.')
    if len(ip) > 3:
        head, tail = ip[:-3], ip[-3:]
        parts = []
        while len(head) > 2: parts.insert(0, head[-2:]); head = head[:-2]
        if head: parts.insert(0, head)
        ip = ','.join(parts) + ',' + tail
    return ('-' if x < 0 else '') + ip + ('.' + fp if fp else '')
