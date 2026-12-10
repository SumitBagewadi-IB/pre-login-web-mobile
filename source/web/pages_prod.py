"""Product pages: equity trading, currency, currency trading, commodity trading, ETF, IB Algo, research, news and events, futures and options (/f&o).
Content comes from the live pages (read 10 Dec 2026). Live prices use the 09 Dec 2026 snapshot in data.py; anything else is a tag() sample or an honest note."""
import datetime
from shell import *
from data import *
from pages_a import chg
from pages_b import dlabel, logo_cell

JS = ('assets/prod.js',)
MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
RISK_TRADE = ('Investments in the securities market are subject to market risks. Read all related documents carefully before investing. '
              'Brokerage will not exceed the SEBI-prescribed limit.')


def crumb_ld(name, path):
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE}, {'@type': 'ListItem', 'position': 2, 'name': name, 'item': SITE + path}]}


def ld(faqs):
    import html as _h
    j = faq_ld(faqs)
    for q in j['mainEntity']:
        q['name'] = _h.unescape(q['name']); q['acceptedAnswer']['text'] = _h.unescape(q['acceptedAnswer']['text'])
    return j


def risk(txt):
    return f'<p class="ds-note">{txt}</p>'


def search_box(pf, ph, label):
    return (f'<div class="ds-search"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg>'
            f'<input id="{pf}-q" type="search" data-pf-q placeholder="{E(ph)}" aria-label="{E(label)}" autocomplete="off"></div>')


def sort_box(pf, opts, label='Sort by'):
    o = ''.join(f'<option value="{v}">{t}</option>' for v, t in opts)
    return f'<select class="ds-sel ds-prod-sort" id="{pf}-sort" data-pf-sort aria-label="{E(label)}">{o}</select>'


def blog_cards(items, more=('See more articles', '/blog')):
    return blogs(items, more)


def platforms():
    return section('Our trading platforms', feat_grid([
        ('phone', 'Mobile app', 'The all new Indiabulls Securities is a discount broking platform offering subscription based plans for unlimited trading.', '/mobile-app', None),
        ('monitor', 'IBT ProTrade terminal', 'A comprehensive web-based trading platform with real-time streaming market data, advanced charts, and an elegant design.', '/ibt-protrade', None),
        ('cpu', 'PIB EXE', 'PIB provides the best in the class internet trading features and delivers a seamless and rich online trading experience for its users.', '/power-indiabulls-exe', None)], 3))


def guidance():
    return section('Expert guidance for confident investments', feat_grid([
        ('trend', 'Expert advice', 'Access to market updates and insights.', None, None), ('headset', 'Dedicated support', 'Guidance aligned to your investment goals.', None, None),
        ('book', 'In-depth research', 'Access comprehensive fund analysis and market reports.', '/research', 'See research')], 3) +
        f'<div class="ds-actions"><a class="ds-btn ds-btn-s" href="{E(L("/support"))}">Talk to support</a></div>',
        lede='Need support with your investments? Our Assisted Brokerage Model pairs you with a Relationship Manager for personalised guidance.')


def seg_hero(page, h1, sub, points, crumb, active_lead=True):
    return hero(page, h1, sub, points, lead=active_lead, crumbs=[('Home', '/'), (crumb, None)])


def calc_card(inner, key, note):
    return f'<div class="ds-card" data-pc="{key}">{inner}<p class="ds-note">{note}</p></div>'


def plain_fld(id_, label, pre='', ph='', val=''):
    p = f'<span>{pre}</span>' if pre else ''
    return (f'<div class="ds-fld"><div class="ds-fh"><label for="{id_}">{label}</label><div class="ds-in">{p}'
            f'<input id="{id_}" type="text" inputmode="decimal" placeholder="{E(ph)}" value="{val}" autocomplete="off"></div></div></div>')


def lst(items):
    return '<ul class="ds-list">' + ''.join(f'<li>{i}</li>' for i in items) + '</ul>'


def kv(items, cols=2):
    return (f'<div class="ds-kv" style="grid-template-columns:repeat({cols},minmax(0,1fr))">' +
            ''.join(f'<div><span>{a}</span><b{" class=ds-big" if big else ""} data-out="{k}">–</b></div>' for a, k, big in items) + '</div>')


# =================================================================== EQUITY TRADING
def equity():
    faqs = [
        ('What is the difference between stock and equity?', 'Stocks and equity are the same, both represent the ownership in a company and are traded on the stock exchanges (NSE and BSE).'),
        ('How to trade in equity in India?', 'The Indian share market comprises two major stock exchanges, the Bombay Stock Exchange (BSE) and the National Stock Exchange (NSE). To start trading in equity, you will need to open a trading account and a Demat account. You can easily open your trading and Demat account with Indiabulls Securities within 15 minutes and start trading in the stock market the same day.'),
        ('How do I open an equity trading account?', 'We appreciate your interest in opening an account with us. You can enjoy our completely online account opening process by downloading the mobile app, or you can drop in your details by sending us an email at <a class="ds-a" href="mailto:helpdesk@indiabulls.com">helpdesk@indiabulls.com</a>. Our Relationship Manager will contact you to complete the initial account opening formalities.'),
        ('How soon would my account be opened?', 'Trading always comes down to timing. With our ultra-edge technology and hassle-free account opening process, your trading account gets opened in just 15 minutes. You will receive a welcome email from Indiabulls Securities with your complete account details once your account is activated.'),
        ('What are the advantages of equity trading with Indiabulls Securities?', ['With the Subscription plan, you only pay ₹500 and enjoy unlimited trading in Equity, F&amp;O and Currency segments. In addition to this, you can enjoy ₹11 brokerage for delivery and intraday. The more you trade, the more you save.',
                                                                                    'The plan saves around 71% on brokerage charges. For instance, if you execute 2 buy and 2 sell orders* each day with the biggest discount broker of India, you will end up paying ₹1,760 per month. With the subscription plan, you just pay ₹500 for 30 days.']),
    ]
    why = [('trend', 'Investment gains', 'Share prices can rise as a company grows. Selling above your buying price gives a capital gain.'),
           ('wallet', 'Dividend income', 'Many companies share part of their profit with shareholders as dividends.'),
           ('layers', 'Diversification', 'Spread money across companies and sectors so no single stock decides your result.'),
           ('users', 'Ownership', 'A share makes you a part-owner of the company, with voting rights on key decisions.')]
    types = [('Cash trading', 'account', 'In simple words, cash trading is when you buy or sell securities using cash. This requires a cash account wherein you have to pay within 2 days of the purchase.'),
             ('Margin trading', 'account', 'Margin trading is wherein you can trade a financial asset by borrowing funds from a broker. The financial asset is then the collateral for the loan from the broker.'),
             ('Market order', 'order', 'A market order is when you are willing to take any price offered when your order is executed by the broker.'),
             ('Limit order', 'order', 'A limit order is when you set a limit to paying a maximum amount or accepting a minimum amount when buying or selling a stock.'),
             ('Intraday trading', 'style', 'Intraday trading is where you buy and sell stocks on the same day.'),
             ('Delivery trading', 'style', 'Delivery trading is done after extensive research. In this type of trading, you invest for a longer time. It can be holding stocks for weeks or months.'),
             ('Short sell', 'style', 'Short sell is when you sell shares without holding them. This is when you sell at a higher price and buy the same later, at a lower price before the market closes.'),
             ('Buy today sell tomorrow', 'style', 'This is when an investor buys shares today and sells the shares tomorrow in anticipation of higher rates.')]
    cards = ''.join(f'<div class="ds-card ds-feat" data-pfi data-kind="{k}"><h3>{t}</h3><p>{d}</p></div>' for t, k, d in types)
    explorer = (f'<div data-pf="eq"><div class="ds-toolbar">{chips("eq-kind", [("all", "All"), ("account", "Account type"), ("order", "Order type"), ("style", "Trading style")], "Filter ways to trade")}</div>'
                f'<div class="ds-grid ds-grid-4" data-pf-list>{cards}</div><div class="ds-empty" data-pf-empty hidden>Nothing matches. Choose another group.</div></div>')
    plan = calc_card(f'''<div class="ds-calc"><div>
{fld('eq-orders', 'Executed orders a day', 4, '', '', mn=1, mx=40, step=1, lo='1', hi='40')}
{fld('eq-days', 'Trading days a month', 22, '', '', mn=1, mx=31, step=1, lo='1', hi='31')}</div>
<div>{kv([('Pay per order, at most', 'po', True), ('Subscription plan, 30 days', 'sub', True), ('Orders a month', 'n', False), ('Cheaper option', 'best', False)])}
<p class="ds-p" style="margin-top:16px" data-out="msg"></p></div></div>''', 'eqplan',
        'Brokerage only, before statutory charges and GST. Pay per order is the lower of 2.5% or ₹11, so small orders cost less than shown. The ₹500 plan is the one described on the live Equity page: unlimited trading in Equity, F&amp;O and Currency for 30 days. Check the <a class="ds-a" href="pricing.html">pricing page</a> for current plans.')
    cost = table('Cost to trade equity', ['Charge', ('Delivery', False), ('Intraday', False)], [
        ['Brokerage', 'Lower of 2.5% or ₹11', 'Lower of 2.5% or ₹11'], ['STT', '0.1% buy and sell', '0.025% sell'],
        ['Stamp duty', '0.015% buy', '0.003% buy'], ['Account opening', '₹0', '₹0']], foot='<a class="ds-foot" href="pricing.html">See every charge</a>')
    body = seg_hero('equity-trading', 'Equity trading with <span style="color:var(--accent)">₹11 flat</span> delivery',
                    'Buy and sell stocks on NSE and BSE. Open your trading and Demat account in 15 minutes and start trading the same day.',
                    ['Equity delivery at ₹11 per executed order*', 'Cash, margin, intraday and delivery trading', 'Market, limit and advanced order types', 'Mobile app, web terminal and desktop platform'], 'Equity trading')
    body += trust()
    body += section('What is equity trading?', '<p class="ds-p">Equity trading is the buying and selling of company stock shares for which one needs to open a demat account. An equity market is a platform for trading in company shares. It is also called the stock market. Equity trading is the process of buying and selling of shares in the secondary market with a view to profit from the difference in the buying price and selling price of the share.</p>')
    body += section('Why equity markets', feat_grid([(i, t, d, None, None) for i, t, d in why], 4))
    body += section('Why invest in equities through Indiabulls Securities', explorer, lede='Pick a group to see the ways you can trade stocks with us.', id='ways')
    body += section('Pay per order or take the plan?', plan, lede='Work out which pricing suits how often you trade.', id='plan')
    body += section('Know your costs', f'<div class="ds-split2"><div><p class="ds-p">One flat fee, whatever the size of your trade. The charges here are the same ones you will see on your contract note.</p><div class="ds-actions"><a class="ds-btn ds-btn-p" href="{ONBOARD}" data-cta="eq-cost">Open account</a><a class="ds-btn ds-btn-s" href="{E(L("/calculators/brokerage-calculator"))}">Brokerage calculator</a></div></div>{cost}</div>')
    body += platforms()
    body += section('Start in 3 steps', steps([('Enter your mobile number', 'Verify it with a one-time password.'), ('Complete KYC online', 'Add PAN and Aadhaar details and sign digitally.'),
                                               ('Fund and trade', 'Add funds and place your first order once your account is active, usually in 15 minutes.')]) +
                    f'<div class="ds-actions"><a class="ds-btn ds-btn-p" href="{ONBOARD}" data-cta="eq-steps">Open free account</a></div>')
    body += section('Explore more ways to invest', feat_grid([
        ('chart', 'Stocks', 'Charts, Stock SIP, MTF and IPOs from one account.', '/stock', None), ('swap', 'Futures and options', 'Option chain, OI analytics and no-code algos.', '/derivative-trading', None),
        ('pie', 'Mutual funds', 'SIPs from ₹100 a month.', '/mutual-fund', None), ('layers', 'ETFs', 'Diversify in one trade.', '/etf', None)], 4))
    body += guidance()
    body += section('Frequently asked questions', faq(faqs))
    body += section('Learn about equity trading', blog_cards([
        ('Benefits of holding equity shares for the long term', '/blog/benefits-of-holding-equity-shares-long-term'), ('Common terms every equity shareholder should know', '/blog/common-terms-every-equity-shareholder-should-know'),
        ('Intraday trading vs delivery trading: which one should you choose?', '/blog/intraday-vs-delivery-trading'), ('ESG investing in India: trends, funds and growth potential', '/blog/esg-investing-in-india'),
        ('Difference between equity and preference shares', '/blog/equity-vs-preference-shares'), ('How can one choose the best stocks for intraday trading?', '/blog/how-to-select-stocks-intraday')],
        ('See more articles', '/blog?category=Equity%20Investing')))
    body += learn(LEARN[0:1] + LEARN[1:2] + LEARN[2:3])
    body += band('Start equity trading at ₹11 flat*', 'Open a free Demat account in 15 minutes. No account opening charges.', ('Open free account', ONBOARD), ('Download app', APP))
    body += risk(RISK_TRADE + ' *Applicable in all segments of NSE (CM, FO, CD), BSE (CM, FO) and MCX. Margin trading magnifies both gains and losses.')
    return page('equity-trading', 'Equity Trading: Buy & Sell Stocks Online | Indiabulls Securities',
                'Start equity trading online with Indiabulls Securities. Open your trading account and enjoy seamless equity trading with equity delivery at ₹11 per executed order.',
                body, '/stock', [ld(faqs), crumb_ld('Equity trading', '/equity-trading')], scripts=JS)


# =================================================================== CURRENCY
PAIRS = [('USD-INR', 'USDINR', 'US Dollar', '$1,000', 1000, '$'), ('EUR-INR', 'EURINR', 'European currency (Euro)', '€1,000', 1000, '€'),
         ('GBP-INR', 'GBPINR', 'Great Britain Pound', '£1,000', 1000, '£'), ('JPY-INR', 'JPYINR', 'Japanese Yen', '¥1,00,000', 100000, '¥')]
SESSIONS = [('Asia: Tokyo', '5:30 AM', '2:30 PM', '05:30', '14:30'), ('Europe: London', '1:30 PM', '10:30 PM', '13:30', '22:30'),
            ('North America: New York', '6:30 PM', '1:30 AM', '18:30', '01:30'), ('Australia: Sydney', '3:30 AM', '12:30 PM', '03:30', '12:30')]


def currency_trading():
    faqs = [
        ('How do you trade currency?', 'Currency is traded in pairs unlike the stocks, where you can buy or sell a single stock. While trading in currency, you have to buy one currency and sell another currency in the forex market.'),
        ('How do I start trading currency online?', 'To start trading currency online you will need to open a trading account. You can easily open your trading account with Indiabulls Securities within 15 minutes and start trading the same day.'),
        ('What are the available cross currency pairs for trading?', 'The most popular pairs available for trading are Dollar-Rupee (USD-INR), Pound-Rupee (GBP-INR), Yen-Rupee (JPY-INR) and Euro-Rupee (EUR-INR).'),
        ('What is the market timing?', 'Currency trading is a 24-hour market that is only closed from Friday evening to Sunday evening. There are three sessions that include the European, Asian and United States trading sessions. Indian currency market trading hours are from Monday to Friday, 9:00 a.m. to 5:00 p.m.'),
        ('What will be the base currency in any cross currency pair contract?', 'The base currency (transaction currency) is the first currency appearing in any currency pair quotation, followed by the second part of the quotation, called the quote currency (counter currency).'),
    ]
    rows = [[f'<b>{p}</b><small>{n}</small>', sym, size, 'NSE'] for p, sym, n, size, _, _ in PAIRS]
    pair_t = table('Currency pairs you can trade in India', ['Pair', ('Symbol', False), ('Contract size', False), ('Exchange', False)], rows,
                   foot='<a class="ds-foot" href="currency.html#guide">Pair rules and contract details</a>')
    calc = calc_card(f'''<div class="ds-calc"><div>
<div class="ds-fld"><div class="ds-fh"><span>Currency pair</span></div>{chips('cv-pair', [(p, p) for p, *_ in PAIRS], 'Currency pair')}</div>
{fld('cv-lots', 'Number of lots', 1, '', '', mn=1, mx=100, step=1, lo='1', hi='100')}
{plain_fld('cv-rate', 'Exchange rate (₹ per 1 unit of foreign currency)', '₹', '0.00')}</div>
<div>{kv([('Contract size per lot', 'size', False), ('Units in your position', 'units', False), ('Contract value', 'val', True), ('Contract value in words', 'words', False)])}
<p class="ds-p" style="margin-top:16px" data-out="msg">Enter a rate to see the contract value.</p></div></div>''', 'curval',
        'Contract value = lots × contract size × rate. For JPY-INR enter the rate for one yen. This is the value you are exposed to, not the margin you pay. Margin is set by the exchange and changes with volatility. We do not show live rates here.')
    body = seg_hero('currency-trading', 'Currency trading at <span style="color:var(--accent)">₹11 flat</span>',
                    'Trade USD-INR, EUR-INR, GBP-INR and JPY-INR currency futures and options on NSE. Open your account in 15 minutes and start the same day.',
                    ['₹11 flat brokerage per executed order*', 'Four INR pairs, cash-settled in rupees', 'Trade hours 9:00 AM to 5:00 PM, Monday to Friday', 'Hedge import and export exposure or trade the view'], 'Currency trading')
    body += trust()
    body += section('Currency trading', '<p class="ds-p">Currency derivatives are futures and options contracts in which you buy or sell a specific quantity of a particular currency pair at a future date. It is similar to stock futures and options, but the underlying is a currency pair (USDINR, EURINR, JPYINR or GBPINR) instead of a stock. A call option contract of USDINR with expiry on 27 Jun 2017 and strike price 46 is represented by the symbol <code>OPTCUR-USDINR-27JUN2017-46-CE</code>. It is not only a good investment option, there are multiple benefits of currency trading in India as well.</p>')
    body += section('Currency trading pairs for India', f'<div class="ds-split2"><div><p class="ds-p">Currency is always traded in pairs: you buy one currency and sell another. In India you trade the four INR pairs below. Each lot has a fixed contract size, set by the exchange.</p><div class="ds-actions"><span class="ds-tag on" data-cur-status>Checking market status</span></div><p class="ds-note">Indian currency market hours: 9:00 AM to 5:00 PM, Monday to Friday, except trading holidays. Status is worked out from your device clock in IST.</p></div>{pair_t}</div>', id='pairs')
    body += section('Work out your contract value', calc, lede='See how much one lot is worth before you place an order.', id='value')
    body += section('Features of currency trading', feat_grid([
        ('swap', 'Currency futures and options', 'In currency trading, the underlying asset is the currency pair at its exchange rate, compared with a stock or index in equity futures.', None, None),
        ('users', 'Participants in currency trading', 'Traders, importers and exporters, stockists, hedgers, arbitrageurs and speculators.', None, None),
        ('clock', 'Date of expiry', 'All currency contracts expire two working days prior to the last business day of the expiry month at 12 noon.', None, None),
        ('bell', 'Trade timings', 'On NSE, currency derivatives trade Monday to Friday, 9:00 AM to 5:00 PM.', None, None)], 4))
    body += platforms()
    body += section('Start in 3 steps', steps([('Open your account', 'Enter your mobile number and complete KYC online in about 15 minutes.'), ('Activate currency', 'Add the currency segment to your trading account.'),
                                               ('Add margin and trade', 'Fund your account and place your first order on the app, web terminal or desktop.')]) +
                    f'<div class="ds-actions"><a class="ds-btn ds-btn-p" href="{ONBOARD}" data-cta="cur-steps">Open free account</a><a class="ds-btn ds-btn-s" href="{E(L("/currency"))}">Read the currency guide</a></div>')
    body += section('Frequently asked questions', faq(faqs))
    body += section('Learn about currency and the rupee', blog_cards([
        ('Crude oil impact on Indian stock market: why the rupee moves first', '/blog/crude-oil-impact-on-indian-stock-market-why-the-rupee-moves-first'),
        ('How to build a forex risk-management strategy', '/blog/how-to-build-forex-risk-management-strategy'),
        ('Repo rate hike: why “calibrated tightening” matters more than the 25 bps', '/blog/repo-rate-hike-calibrated-tightening'),
        ('Repo rate changes affect your home loan EMI', '/blog/how-repo-rate-cut-affects-home-loan-emi'),
        ('The US Federal Reserve cut key interest rates by 0.25%: what does it mean for India?', '/blog/us-fed-cuts-interest-rates-what-it-means-for-indian-economy-investors')]))
    body += learn(LEARN[1:2] + LEARN[3:4])
    body += band('Trade currency at ₹11 flat*', 'Open a free account, add the currency segment and start with USD-INR.', ('Open free account', ONBOARD), ('Download app', APP))
    body += risk('Currency derivatives carry a high risk of loss. Leverage magnifies both gains and losses. ' + RISK_TRADE)
    return page('currency-trading', 'Online Currency Trading Platform: Trade Forex at ₹11 Brokerage | Indiabulls Securities',
                'Trade currency and forex pairs online with Indiabulls Securities at ₹11 flat brokerage. Start currency trading with a trusted online currency broker and open your account today.',
                body, '/derivative-trading', [ld(faqs), crumb_ld('Currency trading', '/currency-trading')], scripts=JS)


def currency_guide():
    faqs = [
        ('Is currency trading legal in India?', 'Yes, it is regulated by SEBI and available on NSE.'),
        ('Which currency pairs can I trade?', 'USD-INR, EUR-INR, GBP-INR and JPY-INR.'),
        ('Can I trade cross-currency pairs like EUR-USD?', 'No. Cross-currency trading is restricted for retail participants.'),
        ('Are contracts physically delivered?', 'All contracts are cash-settled. There is no physical delivery, that is, no actual delivery of the currency on expiry.'),
        ('What is the minimum capital required to trade?', 'As low as ₹2,000 to ₹3,000 per lot, depending on volatility.'),
        ('Can I trade currency options?', 'Currency options give you the right, but not the obligation, to buy or sell a currency pair at a specific price (strike price) on or before a certain date.'),
        ('What are the currency trading hours in India?', '9:00 AM to 5:00 PM, Monday to Friday (except trading holidays).'),
        ('Where are currency derivatives traded in India?', 'On NSE and BSE under SEBI oversight.'),
        ('Is leverage available in currency trading?', 'The term “leverage” in the forex market refers to the amount of borrowed capital provided by brokers to traders, allowing them to control a larger position than their initial investment. Indian forex markets are highly leveraged, typically offering leverage ratios of 20:1 to 30:1, meaning traders can control a position 20 to 30 times their initial capital. While leverage can boost profits, it also magnifies the risk of losses, necessitating careful risk management.'),
        ('Who should consider currency trading?', 'Ideal for importers and exporters, global investors, and traders hedging forex exposure.'),
    ]
    gloss = [('Base currency (BC) and quotation currency (QC)', 'Base currency refers to the first currency listed in a currency pair in forex trading.'),
             ('Pip', 'A pip is the smallest whole unit price move that an exchange rate can make, based on forex market convention. Most currency pairs are priced out to four decimal places, so a single pip is in the fourth decimal place (1/10,000th). A pip is one-hundredth of 1%. The current prices of forex currency pairs are quoted in pips, short for percentage in points.'),
             ('Spread', 'Difference between bid and ask price. The bid price is the price a buyer is willing to pay, while the ask price is the price a seller is willing to accept for a security.'),
             ('Leverage', 'Leverage is the ability to buy the underlying without fully paying for it immediately, or sell it without delivering it immediately.'),
             ('Hedging', 'Hedging protects your investments from foreign currency exposure and fluctuations by trading currency derivatives and taking a hedging position. Generally, you may want to trade currency options to hedge against currency fluctuations. Even institutions, importers and exporters hedge to minimise losses due to fluctuating exchange and interest rates.'),
             ('Trading', 'Trading refers to the regular buying and selling of currency derivatives, such as futures and options contracts, on exchanges like NSE or BSE. It includes both short-term and long-term strategies and can be done for speculation, hedging or arbitrage. Traders can be individuals, institutions or corporations.'),
             ('Lot size', 'Futures contracts are traded in lots. Contract size specifies the amount of the asset in a single contract. This is also called the lot size or contract multiplier. Trading always takes place in multiples of the lot size. For example, the lot size for a USDINR contract is 1,000 USD.'),
             ('Speculation', 'Speculation in currency trading means taking positions in currency futures or options with the aim of making a profit from expected movements in exchange rates. Speculators do not necessarily need the currency. They are primarily trying to benefit from price changes.'),
             ('Settlement', 'All currency trades are INR cash-settled.'),
             ('MTM', 'Mark-to-market: the daily profit or loss adjustment. Positions in futures contracts for each stock broker are marked to the daily settlement price at the end of each trade day. The exchange or clearing corporation collects these margins from the loss-making participants and pays the gainers day to day.'),
             ('Open interest', 'Total number of outstanding contracts (yet to be settled) for an underlying asset. The number of long positions as well as the number of short positions is equal to the open interest.'),
             ('Carry cost / opportunity cost', 'Cost of holding a position over time due to interest rate differences.'),
             ('Long position', 'A long position means buying a currency derivative contract expecting the price of the underlying currency to rise.'),
             ('Short position', 'A short position means selling a currency derivative contract expecting the price of the underlying currency to fall.')]
    pair_t = table('Currency pairs you can trade', ['Currency pair', ('Symbol', False), ('Contract size', False), ('Exchange', False)],
                   [[f'<b>{p}</b>', sym, size, 'NSE/BSE'] for p, sym, n, size, _, _ in PAIRS])
    sess = ''.join(f'<tr data-open="{o}" data-close="{c}"><th scope="row">{r}</th><td>{ol}</td><td>{cl}</td><td><span class="ds-tag ds-prod-st">–</span></td></tr>' for r, ol, cl, o, c in SESSIONS)
    sess_t = (f'<div class="ds-tw" data-sessions><table><caption class="ds-sr">Global forex market timings in IST</caption><thead><tr><th scope="col">Region</th><th scope="col">Opening time</th><th scope="col">Closing time</th><th scope="col">Now</th></tr></thead><tbody>{sess}</tbody></table></div>')
    acc = [
        ('What is currency trading?', '<p>The currency market, also known as the foreign exchange or forex market, is a global decentralised platform where participants buy and sell different currencies. It facilitates international trade and investment by enabling currency conversion and plays a crucial role in determining the exchange rates between currencies.</p>'),
        ('What are currency derivatives?', '<p>Currency derivatives are financial contracts that derive their value from the underlying currency exchange rates. These are standardised futures and options contracts that allow market participants to buy or sell a specific quantity of a currency pair at a pre-determined future date and price. Unlike physical forex transactions, these contracts are cash-settled in INR, SEBI-regulated, and traded on recognised Indian exchanges such as NSE and BSE, ensuring transparency in pricing.</p>'),
        ('Currency derivatives in India', '<p>In India, currency derivatives are offered through recognised stock exchanges in the form of:</p>' + checks(['<b>Currency futures:</b> agreements to buy or sell a particular currency pair at a specified future date and price.', '<b>Currency options:</b> contracts that give the buyer the right, but not the obligation, to buy or sell a currency pair at a pre-determined price on or before a specified date.'])),
        ('Overview of currency futures and options', checks(['<b>Currency futures:</b> legally binding contracts to exchange a set amount of one currency for another at a future date, based on a fixed exchange rate. They are useful for businesses and individuals to hedge against unfavourable currency movements.', '<b>Currency options:</b> give the holder the right, but not the obligation, to buy or sell a currency pair at a specific price before the contract’s expiration. Options provide strategic flexibility for hedging or speculative trading.'])),
        ('Participants in the Indian currency derivatives market', '<p>The major participants include:</p>' + checks(['Banks', 'Corporations (especially importers and exporters)', 'Financial institutions', 'Individual retail traders']) + '<p style="margin:16px 0 12px">You can trade the following currency pairs. A currency pair is the quotation of two different currencies, where one is bought and the other is sold:</p>' + pair_t),
        ('Regulatory restrictions in India', checks(['Only INR-based currency pairs are permitted: USD, EUR, GBP, JPY', 'No trading of cross-currency pairs like EUR-USD or GBP-USD for retail traders', 'All contracts are cash-settled. There is no physical delivery, that is, no actual delivery of the currency on expiry.', 'Exclusively available via NSE under SEBI’s regulatory framework', 'Trading is only allowed through SEBI-regulated brokers on NSE.'])),
        ('Why trade currency derivatives?', checks(['Offers diversification to your investments.', 'Hedging opportunities for importers and exporters, for their future payables and receivables.', 'Gives trading opportunities because of volatility in currency.', 'Exclusively available via NSE under SEBI’s regulatory framework.', 'Provides transparent rates to traders as it is exchange-traded.'])),
        ('Pro tip', '<p>Always manage your risk using stop-loss orders. Stay updated with global events that can impact currency fluctuations and avoid over-leveraging.</p>'),
    ]
    acc_html = '<div class="ds-faq" style="grid-template-columns:minmax(0,1fr)">' + ''.join(
        f'<details class="ds-acc"{" open" if i == 0 else ""}><summary>{t}</summary><div class="ds-body">{b}</div></details>' for i, (t, b) in enumerate(acc)) + '</div>'
    gl = ''.join(f'<details class="ds-acc" data-pfi data-text="{E((t + " " + d).lower())}"><summary>{t}</summary><div class="ds-body"><p>{d}</p></div></details>' for t, d in gloss)
    glossary = (f'<div data-pf="gl"><div class="ds-toolbar">{search_box("gl", "Search terms, for example pip or MTM", "Search the currency jargon")}<span class="ds-sub" style="margin:0" aria-live="polite"><span data-pf-n>{len(gloss)}</span> of {len(gloss)} terms</span></div>'
                f'<div class="ds-faq" data-pf-list>{gl}</div><div class="ds-empty" data-pf-empty hidden>No term matches your search.</div></div>')
    body = seg_hero('currency', 'Currency trading: how <span style="color:var(--accent)">currency derivatives</span> work',
                    'A plain guide to forex and currency futures and options in India: the pairs, the rules, the market hours and the jargon.',
                    ['USD-INR, EUR-INR, GBP-INR and JPY-INR on NSE', 'Cash-settled in rupees, no physical delivery', 'See when each global forex session is open', 'Search the jargon, from pip to MTM'], 'Currency')
    body += section('Learn currency trading', acc_html, lede='Eight short topics, from the basics to the rules that apply to retail traders.', id='guide')
    body += section('Global forex market timings (IST)', sess_t + '<p class="ds-note">Typical session hours in IST. Status uses your device clock and ignores weekends and holidays in each country. In India, currency derivatives trade 9:00 AM to 5:00 PM, Monday to Friday.</p>', id='timings')
    body += section('Know the jargon', glossary, id='jargon')
    body += section('Ready to trade currency?', feat_grid([
        ('swap', 'Currency trading', 'Pairs, contract value and how to start.', '/currency-trading', None), ('layers', 'Futures and options', 'Equity and index derivatives at ₹11 flat.', '/derivative-trading', None),
        ('percent', 'Pricing', 'See brokerage and statutory charges.', '/pricing', None)], 3))
    body += section('Frequently asked questions', faq(faqs))
    body += section('Learn about currency and derivatives', blog_cards([
        ('The US Federal Reserve cut key interest rates by 0.25%: what does it mean for India?', '/blog/us-fed-cuts-interest-rates-what-it-means-for-indian-economy-investors'),
        ('RBI’s MPC meeting: tackling rising inflation', '/blog/rbis-mpc-meeting-tackling-rising-inflation'), ('What is equity derivatives: meaning, benefits and types', '/blog/what-is-equity-derivative'),
        ('Crude oil impact on Indian stock market: why the rupee moves first', '/blog/crude-oil-impact-on-indian-stock-market-why-the-rupee-moves-first'),
        ('What are swaps derivatives? Meaning, types and how they work in India', '/blog/what-are-swaps-derivatives'), ('What is hedging? Meaning, types, benefits and examples', '/blog/what-is-hedging')]))
    body += learn(LEARN[1:2] + LEARN[0:1])
    body += band('Trade currency derivatives at ₹11 flat*', 'Open a free account in minutes and add the currency segment.', ('Open free account', ONBOARD), ('Download app', APP))
    body += risk('Currency derivatives carry a high risk of loss. Leverage magnifies both gains and losses. ' + RISK_TRADE)
    return page('currency', 'Currency Trading Online: USD-INR and More | Indiabulls Securities',
                'Trade USD-INR, EUR-INR, GBP-INR and JPY-INR currency derivatives on NSE at ₹11 flat brokerage with Indiabulls Securities. Start currency trading today.',
                body, '/derivative-trading', [ld(faqs), crumb_ld('Currency', '/currency')], scripts=JS)


# =================================================================== COMMODITY
CONTRACTS = [('Gold', 'Metals', '1 kg'), ('Gold Mini', 'Metals', '100 g'), ('Gold Guinea', 'Metals', '8 g'), ('Gold Petal', 'Metals', '1 g'),
             ('Silver', 'Metals', '30 kg'), ('Silver Mini', 'Metals', '5 kg'), ('Silver Micro', 'Metals', '1 kg'), ('Copper', 'Metals', '2,500 kg'),
             ('Zinc', 'Metals', '5,000 kg'), ('Aluminium', 'Metals', '5,000 kg'), ('Lead', 'Metals', '5,000 kg'), ('Nickel', 'Metals', '1,500 kg'),
             ('Crude oil', 'Energy', '100 barrels'), ('Crude oil mini', 'Energy', '10 barrels'), ('Natural gas', 'Energy', '1,250 mmBtu'), ('Natural gas mini', 'Energy', '250 mmBtu')]


def commodity():
    faqs = [
        ('How do I start trading commodities?', ['Open an online trading account. To start trading commodities, you will need to open a trading account. You can easily open your trading account with Indiabulls Securities within 15 minutes.',
                                                 'Select an initial investment amount. You have to make an initial investment to start trading. The initial margin varies from commodity to commodity.',
                                                 'Build a trading strategy. You need a plan to start commodity trading. You can make a plan based on your understanding of the market, your trading style, risk appetite, capital availability and so on.']),
        ('What are the types of commodity one can trade in?', ['You can trade in commodities classified in the following types:', '<b>Metals:</b> silver, gold, copper and others.', '<b>Energy sources:</b> crude oil, natural gas and others.', '<b>Agricultural commodities:</b> corn, beans, cotton, rice, wheat and others.']),
        ('What are the benefits of commodity trading?', ['Investment in commodities has various benefits. Commodities offer clear protection during inflation and times of economic uncertainty. They are a good source of investment even during tough times, and they diversify your portfolio.',
                                                        'Commodities experience huge swings in prices, which opens up opportunities to make profits if you plan your investments right. They also help with hedging.']),
        ('How to trade in commodity futures?', 'Commodity futures are where buyers and sellers trade a commodity based on a standardised contract considering the future price. This can be done by opening a trading account with Indiabulls Securities within 15 minutes.'),
    ]
    rows = ''.join(f'<tr data-pfi data-kind="{k}" data-text="{E((n + " " + k).lower())}"><th scope="row">{n}</th><td class="l">{k}</td><td>{s}</td></tr>' for n, k, s in CONTRACTS)
    spec = (f'<div data-pf="cs"><div class="ds-toolbar">{search_box("cs", "Search a commodity, for example gold", "Search commodity contracts")}'
            f'{chips("cs-kind", [("all", "All"), ("Metals", "Metals"), ("Energy", "Energy")], "Commodity group")}'
            f'{sort_box("cs", [("name:asc", "Name A to Z"), ("name:desc", "Name Z to A"), ("kind:asc", "Group")])}</div>'
            f'<div class="ds-tw"><table><caption class="ds-sr">Popular MCX commodity contracts and indicative lot sizes</caption><thead><tr><th scope="col">Commodity</th><th scope="col" class="l">Group</th><th scope="col">Indicative lot size</th></tr></thead><tbody data-pf-list>{rows}</tbody></table>'
            f'<div class="ds-empty" data-pf-empty hidden>No contract matches. Clear the search or choose another group.</div></div>'
            f'<p class="ds-note"><span data-pf-n>{len(CONTRACTS)}</span> of {len(CONTRACTS)} contracts. {tag("Indicative")} Typical MCX lot sizes, drafted for orientation. Agricultural contracts are not listed. Lot sizes, expiries and margins are set by the exchange and can change, so check the latest MCX contract specification before you trade.</p></div>')
    marg = calc_card(f'''<div class="ds-calc"><div>
{fld('cm-val', 'Contract value', 1000000, '₹', '', mn=50000, mx=5000000, step=10000, lo='₹50,000', hi='₹50,00,000')}</div>
<div>{kv([('Initial margin at 5%', 'lo', True), ('Initial margin at 10%', 'hi', True)])}
<p class="ds-p" style="margin-top:16px">The initial margin range is 5% to 10% of the contract value. Keep extra funds for maintenance margin.</p></div></div>''', 'cmmargin',
        'Based on the 5% to 10% initial margin range stated for commodity trading. Actual margin varies from commodity to commodity and is set by the exchange. Contract value here is any amount you enter.')
    ben = [('layers', 'Diversification', 'A diversified portfolio with a low correlation between its assets tends to have less volatile returns. Thus, investing in commodities ensures diversification and improves risk-adjusted returns.'),
           ('shield', 'Inflation protection', 'Commodities maintain their value and price even during high inflation. In this environment, investors can turn to hard assets such as gold and other precious metals.'),
           ('bell', 'Hedge against event risk', 'Events such as natural disasters, wars and economic crises can lead to depreciation of an investor’s assets and also lead to a rise in the prices of certain commodities.'),
           ('swap', 'Liquidity', 'Investment in commodity futures offers high liquidity. It is easy to buy and sell commodity futures. An investor can liquidate their position whenever required.'),
           ('percent', 'Trading on lower margin', 'Investors can take larger positions while investing less capital. This also helps increase the potential for high profits.'),
           ('trend', 'High returns', 'Commodity markets can experience huge swings in prices. Smart investors can take advantage of these price swings to make gains.')]
    body = seg_hero('commodity-trading', 'Commodity trading on <span style="color:var(--accent)">MCX</span>',
                    'Trade gold, silver, crude oil and other commodity futures from one account. Open in 15 minutes and start with a margin of 5% to 10% of contract value.',
                    ['₹11 flat brokerage per executed order on MCX*', 'Gold, silver, base metals and energy', 'Diversify beyond equity, bonds and real estate', 'Mobile app, web terminal and desktop platform'], 'Commodity trading')
    body += trust()
    body += section('Commodity trading', '<p class="ds-p">A commodity is a product having commercial value that can be produced, bought, sold and consumed. A commodity future is a contract to buy or sell a specific commodity, of a specific quality, at a specific price, for a specific future date on the exchange. Commodity trading in India brings a basket full of diverse avenues for investment, away from the traditional avenues of equity, bonds and real estate. Based on historical data, adding commodities exposure to your existing portfolio helps you increase the returns while lowering the risk. Commodities have very little or negative correlation with other asset classes.</p>')
    body += section('Steps to invest in commodity trading', steps([
        ('Choose a broker', 'The broker should be registered and well informed. The broker will execute your trades in the commodity market, so be sure about the authenticity of the brokerage company.'),
        ('Deposit money', 'Once the account is opened, deposit a minimum amount which includes your margin money and maintenance margin. The initial margin range is from 5% to 10% of the contract value.'),
        ('Make a trading plan', 'Come up with a trading plan in consultation with your broker.'),
        ('Follow market info', 'As an investor, you also need access to information such as market movements and prices on the exchange.')]) +
        f'<div class="ds-actions"><a class="ds-btn ds-btn-p" href="{ONBOARD}" data-cta="com-steps">Open free account</a></div>')
    body += section('Benefits of commodity trading', feat_grid([(i, t, d, None, None) for i, t, d in ben], 3))
    body += section('Popular commodity contracts', spec, lede='Browse the contracts most traders start with.', id='contracts')
    body += section('Estimate your margin', marg, lede='See the initial margin range for a contract value.', id='margin')
    body += platforms()
    body += guidance()
    body += section('Frequently asked questions', faq(faqs))
    body += section('Learn about commodity trading', blog_cards([
        ('Crude oil impact on Indian stock market: why the rupee moves first', '/blog/crude-oil-impact-on-indian-stock-market-why-the-rupee-moves-first'),
        ('What is NCDEX? Meaning, full form and how it works', '/blog/what-is-ncdex'), ('What is MCX trading? Meaning, factors and benefits', '/blog/what-is-mcx-trading'),
        ('Commodity market timings in India', '/blog/commodity-market-timings'), ('What is paper gold: meaning, how to buy and invest in India', '/blog/what-is-paper-gold'),
        ('Commodity market vs stock market: what is the difference?', '/blog/commodity-market-vs-stock-market-differences')], ('See more articles', '/blog?category=Commodity%20Trading')))
    body += learn(LEARN[1:2] + LEARN[2:3])
    body += band('Trade commodities at ₹11 flat*', 'Open a free account in minutes and add the commodity segment.', ('Open free account', ONBOARD), ('Download app', APP))
    body += risk('Commodity derivatives carry a high risk of loss, and prices can swing sharply. ' + RISK_TRADE)
    return page('commodity-trading', 'Commodity Trading: Trade Gold, Silver, Oil & Other Commodities Online | Indiabulls Securities',
                'Trade commodities online with Indiabulls Securities. Start commodity trading across MCX with a seamless platform, real-time insights and secure trading tools.',
                body, '/derivative-trading', [ld(faqs), crumb_ld('Commodity trading', '/commodity-trading')], scripts=JS)


# =================================================================== ETF
SECTORS = [('Financial services', 37.74), ('Information technology', 11.11), ('Oil, gas and consumables', 11.11), ('Consumer goods (FMCG)', 9.79),
           ('Construction', 5.63), ('Automobiles', 3.95), ('Pharmaceuticals', 3.23), ('Power', 3.10)]
ETFS = [('Nippon India ETF Nifty 50 BeES', 'NIFTYBEES', 'Equity', 'Nifty 50'), ('Nippon India ETF Nifty Next 50 Junior BeES', 'JUNIORBEES', 'Equity', 'Nifty Next 50'),
        ('SBI ETF Nifty 50', 'SETFNIF50', 'Equity', 'Nifty 50'), ('Nippon India ETF Bank BeES', 'BANKBEES', 'Sectoral', 'Nifty Bank'),
        ('Nippon India ETF Nifty IT', 'ITBEES', 'Sectoral', 'Nifty IT'), ('Nippon India ETF Pharma BeES', 'PHARMABEES', 'Sectoral', 'Nifty Pharma'),
        ('Nippon India ETF PSU Bank BeES', 'PSUBNKBEES', 'Sectoral', 'Nifty PSU Bank'), ('Nippon India ETF Liquid BeES', 'LIQUIDBEES', 'Bond', 'Nifty 1D Rate Index'),
        ('Nippon India ETF Gold BeES', 'GOLDBEES', 'Commodity', 'Domestic gold price'), ('Nippon India ETF Silver BeES', 'SILVERBEES', 'Commodity', 'Domestic silver price'),
        ('Motilal Oswal Nasdaq 100 ETF', 'MON100', 'International', 'Nasdaq-100'), ('Mirae Asset NYSE FANG+ ETF', 'MAFANG', 'International', 'NYSE FANG+')]


def etf():
    faqs = [
        ('Is an ETF safe for beginners?', 'Safer than picking individual stocks due to diversification, but still carries market risk.'),
        ('Do I need a large amount to invest in ETFs?', 'No. You can start with as little as ₹100 to ₹500.'),
        ('Do ETFs pay dividends?', 'Yes. Some ETFs distribute dividends, while others reinvest them.'),
        ('Can I sell ETFs anytime?', 'Yes. ETFs can be bought and sold like any stock on NSE and BSE.'),
        ('What is tracking error?', 'It is the gap between an ETF’s performance and its index. Lower is better.'),
        ('Are ETFs taxed?', ['Equity ETFs: STCG 15% (under 1 year), LTCG 10% (over 1 year, gains above ₹1 lakh).', 'Debt and gold ETFs: STCG as per your tax slab, LTCG 20% with indexation (over 3 years).', 'Tax rules change, so check the current rates before you invest.']),
        ('Can I do SIPs in ETFs?', 'Not automatically like mutual funds, but you can set up manual or regular purchases.'),
        ('How do I choose the best ETF?', 'Check the expense ratio, liquidity, AUM size, tracking error and fund house reputation.'),
    ]
    top = max(s for _, s in SECTORS)
    sec_rows = ''.join(f'<div><div class="t"><span>{n}</span><b>{w:.2f}%</b></div><div class="ds-bar" role="img" aria-label="{n} weight {w:.2f} percent"><i style="width:{w / top * 100:.0f}%"></i></div></div>' for n, w in SECTORS)
    sec_rows += '<div><div class="t"><span>Others</span><b>Remaining</b></div></div>'
    offer = [('layers', 'Diversification', 'Invest across sectors and industries instantly.'), ('percent', 'Low fees', 'Cheaper than most mutual funds.'), ('swap', 'Liquidity', 'Trade like a stock during market hours.'),
             ('search', 'Transparency', 'Daily disclosure of holdings.'), ('chart', 'Arbitrage opportunities', 'Between cash, futures and options markets.'), ('shield', 'Hedging risks', 'Use ETFs for short-selling and risk management.'),
             ('wallet', 'Tax efficiency', 'Lower tax incidence compared to mutual funds.'), ('phone', 'Convenience', 'Easy to buy and sell via your Demat account.'), ('target', 'Flexibility', 'Choose from equity, sectoral, bond and commodity ETFs.')]
    cmp_t = table('ETF vs mutual fund vs stock', ['Feature', ('ETF', False), ('Mutual fund', False), ('Stock', False)], [
        ['Traded intraday?', 'Yes', 'No', 'Yes'], ['Entry or exit load?', 'No', 'Sometimes', 'No'], ['Fund manager required?', 'Optional', 'Always', 'No'],
        ['Expense ratio', 'Low', 'High', 'None'], ['Diversification', 'High', 'High', 'Low (single stock)'], ['Liquidity', 'High', 'Moderate', 'High']],
        foot='')
    types = [('Equity ETFs', 'Equity', 'Track stock indices such as Nifty 50 and S&amp;P 500.'), ('Sectoral ETFs', 'Sectoral', 'Banking, IT, pharma and more.'), ('Bond ETFs', 'Bond', 'Fixed-income securities.'),
             ('Commodity ETFs', 'Commodity', 'Gold, silver, oil and more.'), ('International ETFs', 'International', 'Exposure to global markets.')]
    rows = ''.join(f'<tr data-pfi data-kind="{k}" data-name="{E(n.lower())}" data-text="{E((n + " " + s + " " + k + " " + t).lower())}"><th scope="row"><b>{n}</b><small>NSE: {s}</small></th><td class="l">{k}</td><td class="l hm">{t}</td></tr>' for n, s, k, t in ETFS)
    explorer = (f'<div data-pf="etf"><div class="ds-toolbar">{search_box("etf", "Search by name, symbol or index", "Search ETFs")}'
                f'{chips("etf-kind", [("all", "All")] + [(k, k) for k in ["Equity", "Sectoral", "Bond", "Commodity", "International"]], "ETF category")}'
                f'{sort_box("etf", [("name:asc", "Name A to Z"), ("name:desc", "Name Z to A"), ("kind:asc", "Category")])}</div>'
                f'<div class="ds-tw"><table><caption class="ds-sr">Well-known ETFs on NSE by category</caption><thead><tr><th scope="col">ETF</th><th scope="col" class="l">Category</th><th scope="col" class="l hm">Tracks</th></tr></thead><tbody data-pf-list>{rows}</tbody></table>'
                f'<div class="ds-empty" data-pf-empty hidden>No ETF matches. Clear the search or choose another category.</div></div>'
                f'<p class="ds-note"><span data-pf-n>{len(ETFS)}</span> of {len(ETFS)} ETFs. {tag("Sample")} A short list of well-known ETFs to browse by category. It is not a recommendation and not the full list. Prices, expense ratios and AUM are not shown. Browse every ETF in the A to Z lists below.</p></div>')
    az = ''.join(f'<a href="{SITE}/etf/etf-list/{c}">{c.upper()}</a>' for c in 'abcdefghijklmnopqrstuvwxyz') + f'<a href="{SITE}/etf/etf-list/others">Others</a>'
    body = seg_hero('etf', 'Invest smart, diversify better with <span style="color:var(--accent)">ETFs</span>',
                    'ETFs (exchange traded funds) combine the best of stocks and mutual funds: diversified, low-cost and easy to trade.',
                    ['Diversify across sectors in one trade', 'Trade like a stock during market hours', 'Start with as little as ₹100 to ₹500', 'Equity, sectoral, bond, commodity and international ETFs'], 'ETFs')
    body += trust()
    body += section('What is an ETF?', '<p class="ds-p">An ETF (exchange traded fund) is a type of investment fund traded on stock exchanges, much like stocks. It tracks an index, commodity, bonds or a basket of assets such as Nifty 50, Sensex or gold. When you buy ETF units, you are investing in a portfolio of securities that replicate the performance of its benchmark index. Unlike actively managed mutual funds, ETFs do not aim to beat the market. They mirror it.</p>')
    body += section('ETFs explained simply', f'<div class="ds-split2"><div><p class="ds-p">Just as a mall has multiple stores under one roof, an ETF gives you exposure to multiple companies in a single investment. That makes diversification simple, affordable and efficient.</p><div class="ds-actions"><a class="ds-btn ds-btn-p" href="{ONBOARD}" data-cta="etf-explain">Explore ETFs</a><a class="ds-btn ds-btn-s" href="{APP}" rel="noopener">Download app</a></div></div>'
                    f'<div class="ds-card"><h3 class="ds-h3" style="margin-top:0">Nifty 50 sector weightage</h3><div class="ds-rows">{sec_rows}</div><p class="ds-note">Source: NSE Nifty 50 index. Data as on 30 Apr 2026.</p></div></div>', id='sectors')
    body += section('Our key offerings', feat_grid([(i, t, d, None, None) for i, t, d in offer], 3), sub='Multiple market opportunities in one place')
    body += section('ETF vs mutual fund vs stock', cmp_t + '<p class="ds-note">Stocks and ETFs have brokerage and transaction charges.</p>', lede='ETFs, mutual funds and stocks each offer different benefits for investors.')
    body += section('Types of ETFs', feat_grid([(ic, t, d, None, None) for (t, k, d), ic in zip(types, ['trend', 'pie', 'doc', 'gold', 'swap'])], 3), sub='Powerful tools built for faster and wiser trading')
    body += section('How ETFs are better', f'<div class="ds-split2"><div>{checks(["Lower costs than mutual funds", "Trade anytime during market hours", "Easy portfolio diversification in one click", "Safer than buying individual stocks (reduced risk)", "No lock-in, no exit load"])}</div>'
                    f'<div class="ds-card"><h3 class="ds-h3" style="margin-top:0">Key risks to consider</h3>{checks(["Market volatility affects ETF prices", "Tracking error may cause a mismatch with the index", "Low-liquidity ETFs may face wider bid-ask spreads", "No guaranteed returns: they depend on index movement"])}</div></div>')
    body += section('Browse ETFs by category', explorer, lede='Filter by type, search by name or sort the list.', id='explore')
    body += section('Browse ETFs A to Z', f'<div class="ds-letters">{az}</div><p class="ds-note">Opens the full ETF lists on indiabullssecurities.com.</p>')
    body += section('Learn about ETFs', blog_cards([
        ('Gold ETF vs gold mutual fund', '/blog/gold-etf-vs-gold-mutual-fund'), ('How to invest in Gold ETF: a step-by-step guide for first-time buyers', '/blog/how-to-invest-in-gold-etf'),
        ('Gold ETF vs physical gold: differences, benefits and which to choose', '/blog/gold-etf-vs-physical-gold'), ('Difference between ETF and index fund: which is better for you?', '/blog/etf-vs-index-fund'),
        ('What is an index fund and how is it different from an ETF?', '/blog/what-is-an-index-fund-and-etf-comparison'), ('ETF vs mutual fund: key differences and which one to choose', '/blog/difference-between-etf-and-mutual-fund')]))
    body += section('Frequently asked questions', faq(faqs))
    body += learn(LEARN[2:3] + LEARN[0:1])
    body += band('Diversify, save costs, trade smart', 'Invest in ETFs today with a free Demat account.', ('Start now', ONBOARD), ('Download app', APP))
    body += risk('ETFs are subject to market risks, including tracking error and liquidity risk. ' + RISK_TRADE + ' Tax rates shown are as stated on the live page and may change.')
    return page('etf', 'ETFs: Invest in Exchange Traded Funds Online in India | Indiabulls Securities',
                'Find exchange traded funds that match your investment goals. Explore ETF types, key benefits and start investing in ETFs online with Indiabulls Securities.',
                body, '/stock', [ld(faqs), crumb_ld('ETFs', '/etf')], scripts=JS)


# =================================================================== IB ALGO
def ib_algo():
    faqs = [
        ('Does algo trading require coding or deep finance knowledge?', 'Not at all. IB Algo is intuitive and user-friendly. You do not need to be a programmer or financial expert. The platform handles the technicals while you focus on your goals.'),
        ('Will I still feel in control if everything is automated?', 'Absolutely. You design or choose the strategy, make changes anytime, and the platform executes. Think of it as autopilot: you are still in control of the direction.'),
        ('What if something goes wrong or I get stuck mid-trade?', 'Our support team is available round-the-clock. Whether it is a technical issue or a trading query, you will always find real people who understand and can guide you. Whether it is a strategy hiccup or a question that pops up mid-session, help is always within reach.'),
        ('Does an algo guarantee profits?', 'No. An algo follows the rules you set. It cannot remove market risk, and a strategy that worked on past data can lose money in live markets. Forward test first and start small. <i>(Drafted guidance.)</i>'),
    ]
    kinds = [('time', 'Time-based', 'clock', 'Orders fire at set times, for example a position opened after the first 15 minutes and closed before the session ends.', 'Disciplined entries and exits without watching the clock.', 'A fixed schedule ignores what the market is doing.'),
             ('indicator', 'Indicator-based', 'chart', 'Orders fire when an indicator condition is met, such as a moving-average crossover or RSI level.', 'Rule-based trend and momentum ideas.', 'Indicators lag and can whipsaw in sideways markets.'),
             ('options', 'Options-based', 'layers', 'Multi-leg option positions are entered and adjusted by rules, with exits set on premium or time.', 'Defined structures such as spreads, run to rules.', 'Options decay and can move fast. Check margin and maximum loss first.')]
    cards = ''.join(f'<div class="ds-card ds-feat" data-pfi data-kind="{k}">{icobox(i)}<h3>{t}</h3><p>{d}</p>'
                    f'<ul class="ds-list" style="margin-top:12px"><li><strong>Good for:</strong> {g}</li><li><strong>Watch out for:</strong> {w}</li></ul></div>' for k, t, i, d, g, w in kinds)
    explorer = (f'<div data-pf="al"><div class="ds-toolbar">{chips("al-kind", [("all", "All")] + [(k, t) for k, t, *_ in kinds], "Algo type")}</div>'
                f'<div class="ds-grid ds-grid-3" data-pf-list>{cards}</div></div>'
                f'<p class="ds-note">{tag("Drafted")} Strategy types from the live page (time-based, indicator-based and options-based), described in general terms. These are not recommendations and carry no performance claims.</p>')
    rule = calc_card(f'''<div class="ds-calc"><div>
<div class="ds-fld"><div class="ds-fh"><span>Strategy type</span></div>{chips('ar-type', [(k, t) for k, t, *_ in kinds], 'Strategy type')}</div>
<div class="ds-fld"><div class="ds-fh"><label for="ar-trig">When</label></div><select class="ds-sel" id="ar-trig"></select></div>
<div class="ds-fld"><div class="ds-fh"><label for="ar-act">Then</label></div><select class="ds-sel" id="ar-act"><option value="buy">Buy</option><option value="sell">Sell</option></select></div>
<div class="ds-fld"><div class="ds-fh"><label for="ar-exit">Exit</label></div><select class="ds-sel" id="ar-exit"><option value="on a 1% stop-loss">Stop-loss 1%</option><option value="on a 2% stop-loss">Stop-loss 2%</option><option value="on a 2% target">Target 2%</option><option value="at the end of the session">End of session</option></select></div></div>
<div><div class="ds-kv" style="grid-template-columns:minmax(0,1fr)"><div><span>Your rule in plain words</span><b data-out="rule" style="font-size:var(--fs-md);line-height:24px">–</b></div></div>
<p class="ds-p" style="margin-top:16px">Rules like this are what the no-code builder turns into live orders. Forward test them on live data before you deploy any money.</p></div></div>''', 'algorule',
        'A preview only. Nothing is saved or sent to the market. The real builder lives in your IB Algo login.')
    quotes = [('IB Algo has completely transformed my trading style. No more manual errors, and strategies work flawlessly!', 'Jijesh', 'Retail trader'),
              ('The no-code builder helped me set up my algo in minutes. I couldn’t have asked for a better experience.', 'Rohit', 'DIY trader'),
              ('Fast execution and powerful analytics: exactly what I needed to scale my trading.', 'Ayush', 'Professional trader')]
    qh = '<div class="ds-grid ds-grid-3">' + ''.join(f'<figure class="ds-card" style="margin:0"><blockquote style="margin:0" class="ds-p">“{q}”</blockquote><figcaption class="ds-note"><b>{n}</b>, {r}</figcaption></figure>' for q, n, r in quotes) + '</div>'
    body = seg_hero('ib-algo', 'IB Algo: automate your trades with <span style="color:var(--accent)">precision</span>',
                    'Our in-house algorithmic trading platform for smarter execution. Choose a pre-tested strategy or build your own, with no code.',
                    ['Fast execution, fewer manual errors', 'Pre-tested or custom strategies', 'No-code strategy builder for DIY traders', 'Forward testing and live performance analytics'], 'IB Algo')
    body += trust()
    body += section('What is IB Algo?', '<p class="ds-p">The Indiabulls algorithmic trading platform empowers you to trade smarter and faster by automating strategies that are designed to eliminate emotional biases. With pre-set rules and intelligent execution, IB Algo simplifies trading so you can focus on strategy while the system takes care of execution.</p>')
    body += section('Why use IB Algo?', feat_grid([
        ('bolt', 'Fast execution', 'Reduce manual errors and trade delays.', None, None), ('layers', 'Multiple strategy options', 'Choose from pre-tested or custom strategies.', None, None),
        ('chart', 'Forward testing tools', 'Validate strategies with historical performance data.', None, None), ('shield', 'Confidence in every trade', 'Execute with precision and discipline.', None, None)], 4),
        sub='Sit back, relax, and let IB Algo handle the complexity while you trade the smart way')
    body += section('Custom strategies and real-time trading analytics', f'<div class="ds-split2"><div><p class="ds-p">Deploy a ready strategy or design your own, then watch how it performs while the market is open.</p><div class="ds-actions"><a class="ds-btn ds-btn-p" href="{LOGIN}" rel="noopener" data-cta="algo-feat">Start trading with IB Algo</a><a class="ds-btn ds-btn-s" href="{APP}" rel="noopener">Download app</a></div></div>'
                    + f'<div class="ds-card">{checks(["Deploy pre-tested or in-house trading strategies", "No-code strategy builder for DIY traders", "Live performance analytics and forward testing", "Time-based, indicator-based and options-based algos"])}</div></div>')
    body += section('Strategy types', explorer, lede='Pick a type to see how it works and what to watch for.', id='types')
    body += section('Preview a rule', rule, lede='See how a no-code rule reads before you build it.', id='rule')
    body += f'<section class="ds-section"><div class="ds-card" role="note"><h2 class="ds-h3" style="margin-top:0">Algo trading risk</h2>{lst(["An algo follows your rules. It does not remove market risk, and you can lose money.", "A strategy that worked on past data may not work in live markets. Forward test and start small.", "Fast execution can make losses fast too. Set a stop-loss and a daily loss limit.", "Check your internet, margin and the strategy status regularly. You remain responsible for every order."])}</div></section>'
    body += section('How it works', steps([('Log in to IB Algo', 'Use your Indiabulls Securities login.'), ('Select a strategy', 'Pick a pre-tested strategy or build your own.'),
                                           ('Forward test and deploy', 'Validate on live data, then deploy.'), ('Monitor in real time', 'Track performance and adjust any time.')]) +
                    f'<div class="ds-actions"><a class="ds-btn ds-btn-p" href="{LOGIN}" rel="noopener" data-cta="algo-steps">Log in to IB Algo</a><a class="ds-btn ds-btn-s" href="{ONBOARD}">Open account</a></div>')
    body += section('Who it is for', feat_grid([
        ('bolt', 'Active traders', 'Looking for speed and accuracy.', None, None), ('target', 'Strategy-based traders', 'Who rely on discipline.', None, None),
        ('cpu', 'Automation seekers', 'Individuals seeking to automate high-frequency trades with minimal effort.', None, None)], 3), lede='IB Algo is built for all levels of traders.')
    body += section('Trusted by thousands, backed by results', qh + '<p class="ds-note">Customer feedback as shown on the live IB Algo page. Individual experiences vary and are not a guide to future results.</p>', lede='Real stories from everyday investors building wealth with confidence.')
    body += guidance()
    body += section('Frequently asked questions', faq(faqs))
    body += section('Learn about algo and API trading', blog_cards([
        ('Scaling trading strategies with API automation', '/blog/scaling-trading-strategies-with-api-automation'), ('The role of NEST Trader in backtesting and evaluating trading strategies', '/blog/the-role-of-nest-trader-in-backtesting-and-evaluating-trading-strategies'),
        ('The role of NEST Trader in automating F&amp;O trading strategies', '/blog/the-role-of-nest-trader-in-automating-fno-trading-strategies'), ('Revolutionizing trading with API automation', '/blog/revolutionizing-trading-with-api-automation'),
        ('Understand the impact of NEST Trader API on trading performance', '/blog/the-impact-of-nest-trader-api-on-trading-performance'), ('Using NEST Trader for algo trading in volatile markets', '/blog/using-nest-trader-for-algo-trading-in-volatile-markets')]))
    body += learn(LEARN[0:1] + LEARN[1:2])
    body += band('Grow your wealth with IB Algo', 'Log in and start automating your strategies.', ('Get started', LOGIN), ('Open account', ONBOARD))
    body += risk('Algorithmic trading involves risk of loss and is not suitable for everyone. Backtested or forward-tested results are not a guide to future returns. ' + RISK_TRADE)
    return page('ib-algo', 'IB Algo: Automated Algo Trading Software for Smarter Trading | Indiabulls Securities',
                'Automate your trades with IB Algo, a reliable in-house algorithmic trading software that offers smart execution, strategy automation and a robust algo trading platform.',
                body, '/derivative-trading', [ld(faqs), crumb_ld('IB Algo', '/ib-algo')], scripts=JS)


# =================================================================== RESEARCH
RESEARCH = [  # title, ISO date, slug, group (read from the live research feed, 10 Dec 2026)
    ('Research Analyst Investor Complaint Data', '2026-12-03', 'research-analyst-investor-complaint-data', 'Complaints'),
    ('Research analyst: Minimum Mandatory Terms & Conditions for Research Services', '2026-03-06', 'research-analyst-minimum-mandatory-terms-&-conditions-for-research-services', 'Terms'),
    ('Research Analyst Investor Charter', '2026-03-06', 'research-analyst-investor-charter', 'Terms'),
    ('Investor Grievances Escalation Matrix for Research Analyst', '2026-03-06', 'investor-grievances-escalation-matrix-for-research-analyst', 'Complaints'),
    ('Company Information & Regulatory Disclosures', '2026-03-06', 'company-information-&-regulatory-disclosures', 'Company'),
]


def research():
    faqs = [
        ('Are price targets and stop-loss levels shown on this page?', 'No. As per SEBI Research Analyst Regulations, specific price targets, stop-loss levels and entry or exit values are not displayed on this platform. Please refer to the detailed research report for complete call parameters.'),
        ('Do research recommendations guarantee returns?', 'No. Registration granted by SEBI, membership of BASL and certification from NISM in no way guarantee performance of the intermediary or provide any assurance of returns to investors. None of the research recommendations promise or guarantee any assured, minimum or risk free return to the investors.'),
        ('Who is the research analyst?', 'Indiabulls Securities Limited is a SEBI-registered Research Analyst (registration number INH000022358, BSE enlistment number 6629).'),
        ('How do I raise a complaint about research services?', 'Write to <a class="ds-a" href="mailto:grievances_research@indiabulls.com">grievances_research@indiabulls.com</a>. If your complaint is not addressed to your satisfaction, you may lodge it with SEBI on the SCORES portal or the SMARTODR dispute site. The escalation matrix below lists every contact.'),
    ]
    rows = ''
    for t, d, s, g in RESEARCH:
        y, m, dd = d.split('-')
        rows += (f'<tr data-pfi data-kind="{g}" data-date="{y}{m}{dd}" data-name="{E(t.lower())}" data-text="{E((t + " " + g).lower())}"><th scope="row"><a href="{SITE}/research/{E(s)}" rel="noopener">{E(t)}</a><small>{g if g != "Terms" else "Terms and charter"}{" disclosures" if g == "Company" else ""}</small></th>'
                 f'<td class="l ds-prod-nw">{int(dd):02d} {MONTHS[int(m) - 1]} {y}</td><td><a class="ds-link ds-arrow" href="{SITE}/research/{E(s)}" rel="noopener">Open</a></td></tr>')
    listing = (f'<div data-pf="rs"><div class="ds-toolbar">{search_box("rs", "Search reports and disclosures", "Search research reports")}'
               f'{chips("rs-kind", [("all", "All"), ("Complaints", "Complaints"), ("Terms", "Terms and charter"), ("Company", "Company")], "Report type")}'
               f'{sort_box("rs", [("date:desc", "Newest first"), ("date:asc", "Oldest first"), ("name:asc", "Title A to Z")])}</div>'
               f'<div class="ds-tw"><table><caption class="ds-sr">Research reports and regulatory disclosures</caption><thead><tr><th scope="col">Title</th><th scope="col" class="l">Date</th><th scope="col">Read</th></tr></thead><tbody data-pf-list>{rows}</tbody></table>'
               f'<div class="ds-empty" data-pf-empty hidden>No report matches. Clear the search or choose another type.</div></div>'
               f'<p class="ds-note"><span data-pf-n>{len(RESEARCH)}</span> of {len(RESEARCH)} items. Taken from the live research list on 10 Dec 2026. Each item opens on indiabullssecurities.com. The live site publishes these as web pages, not PDF files.</p></div>')
    contacts = [('Customer care', 'Ms. Diksha Singh', '022-61446300', ['helpdesk_research@indiabulls.com', 'grievances_research@indiabulls.com'], ['Queries and support: ', 'Grievances: ']),
                ('Head of customer care', 'Mr. Hitesh Gohil', '022-61446363', ['ISLheadresearch@indiabulls.com'], ['']),
                ('Compliance officer', 'Ms. Sangeeta Dahiya', '0124-6685974', ['Complianceofficer_research@indiabulls.com'], ['']),
                ('Principal officer', 'Ms. Vasundhara Nagpal', '0124-6685972', ['Principalofficer_research@indiabulls.com'], ['']),
                ('Whole time director', 'Mr. Ashu Khanna', '0124-6685811', ['ISL_regulatory@indiabulls.com'], [''])]
    esc = '<div class="ds-grid ds-grid-3">' + ''.join(
        f'<div class="ds-card"><h3 class="ds-h3" style="margin-top:0">{r}</h3><p class="ds-p" style="margin:0">{n}</p>'
        f'<p class="ds-p" style="margin:8px 0 0"><a class="ds-a" href="tel:{ph.replace("-", "")}">{ph}</a></p>' +
        ''.join(f'<p class="ds-p ds-prod-wrap" style="margin:8px 0 0">{lb}<a class="ds-a" href="mailto:{m}">{m}</a></p>' for m, lb in zip(ms, lbs)) + '</div>'
        for r, n, ph, ms, lbs in contacts) + '</div>'
    seg = ['Equity long', 'Swing trades', 'Futures', 'Options', 'Commodity', 'MTF', 'Stock SIP']
    method = [('Fundamental analysis', 'Deep-dive into company financials, management quality, industry dynamics and valuations to identify stocks with strong long-term growth potential.',
               ['Earnings and revenue growth', 'Balance sheet quality', 'Sector and competitive analysis', 'Management track record', 'Valuation metrics (P/E, EV/EBITDA)']),
              ('Technical analysis', 'Price action, volume patterns and advanced indicators identify precise entry zones, trend reversals and breakout opportunities for active traders.',
               ['Support and resistance zones', 'Momentum and volume analysis', 'Chart pattern recognition', 'Moving averages and oscillators', 'Risk-reward assessment'])]
    body = seg_hero('research', 'Smart calls. <span style="color:var(--accent)">Smarter decisions.</span>',
                    'Get expertly curated research calls across equity, F&amp;O and commodities, from intraday to long-term wealth creation.',
                    ['Calls from SEBI-registered analysts', 'Equity, F&amp;O and commodity coverage', 'Instant alerts with research in one place', 'Fundamental and technical analysis in every call'], 'Research')
    body += section('Professional advisory across every segment', '<p class="ds-p">Say goodbye to generalised tips. Get precise entry, exit and hedging guidance engineered by SEBI-registered analysts.</p>'
                    '<div class="ds-tags" role="list">' + ''.join(f'<span class="ds-tag on" role="listitem">{s}</span>' for s in seg) + '</div>')
    body += section('How it works', steps([('Analyst issues call', 'Receive timely stock recommendations from expert analysts.'), ('You get an instant alert', 'View entry, targets, stop loss and research in one place.'),
                                           ('Trade with clarity', 'Execute your strategy with complete information at every step.')]) +
                    f'<div class="ds-actions"><a class="ds-btn ds-btn-p" href="{ONBOARD}" data-cta="rs-steps">Open account</a><a class="ds-btn ds-btn-s" href="{APP}" rel="noopener">Download app</a></div>',
                    lede='Get expert stock recommendations in three simple steps, from receiving a trade idea to executing it with clear entry, target and stop-loss levels.')
    body += section('Our approach', '<div class="ds-grid ds-grid-2">' + ''.join(f'<div class="ds-card"><h3 class="ds-h3" style="margin-top:0">{t}</h3><p class="ds-p" style="margin-bottom:16px">{d}</p>{checks(p)}</div>' for t, d, p in method) + '</div>',
                    lede='Every call is backed by rigorous analysis combining fundamental research with technical precision.')
    body += f'<section class="ds-section"><div class="ds-card" role="note"><h2 class="ds-h3" style="margin-top:0">SEBI compliance notice</h2><p class="ds-p">As per SEBI Research Analyst Regulations, specific price targets, stop-loss levels and entry or exit values are not displayed on this platform. Please refer to the detailed research report for complete call parameters.</p></div></section>'
    body += section('Research and insights', '<p class="ds-p" style="margin-bottom:16px">The research section provides market information, analytical insights and structured reports designed to help investors stay informed about developments across financial markets. These reports cover equity markets, derivatives trends and sector developments through analytical perspectives.</p>' + feat_grid([
        ('doc', 'Research reports', 'Detailed market reports highlighting key developments, sector trends and technical perspectives across the equity markets.', None, None),
        ('chart', 'Equity market insights', 'Analytical coverage of companies and sectors based on market developments and technical observations.', None, None),
        ('swap', 'Derivatives market views', 'Market updates and analytical insights related to futures and derivatives segments, focusing on short-term and medium-term market movements.', None, None),
        ('trend', 'Technical market analysis', 'Chart-based analysis covering price trends, indicators and technical market patterns across various securities.', None, None),
        ('clock', 'Daily market updates', 'Brief market summaries highlighting key developments and movements observed during the trading session.', None, None),
        ('book', 'Featured research reports', 'Market outlook, sector insights and technical market views.', None, None)], 3))
    body += section('Research reports and disclosures', listing, lede='Search the list, filter by type or sort by date.', id='reports')
    body += section('Latest research analyst complaint data', f'<div class="ds-card"><div class="ds-kv" style="grid-template-columns:repeat(2,minmax(0,1fr))"><div><span>Reporting period</span><b>Month ending November 2026</b></div><div><span>Complaints received, resolved or pending</span><b>NIL in every category</b></div></div>'
                    f'<p class="ds-note">As published in the Research Analyst Investor Complaint Data report dated 03 Dec 2026. <a class="ds-a" href="{SITE}/research/research-analyst-investor-complaint-data" rel="noopener">Read the full report</a></p></div>')
    body += section('Investor grievances escalation matrix', esc + '<p class="ds-note">Working hours: Monday to Friday, 9:00 AM to 6:00 PM, excluding trading holidays. If you get no response, or your complaint is not addressed to your satisfaction, you may lodge a complaint with SEBI at <a class="ds-a" href="https://scores.sebi.gov.in/" rel="noopener">scores.sebi.gov.in</a>. SMARTODR dispute website: <a class="ds-a" href="https://smartodr.in/" rel="noopener">smartodr.in</a>. Quote your service ticket or complaint reference number on SCORES.</p>')
    body += section('Frequently asked questions', faq(faqs))
    body += learn(LEARN[0:1] + LEARN[3:4])
    body += band('Act on research with a free account', 'Open a Demat account in minutes and trade at ₹11 flat per executed order*.', ('Open account', ONBOARD), ('Download app', APP))
    body += risk('Disclaimer: Registration granted by SEBI, membership of BASL and certification from NISM in no way guarantee performance of the intermediary or provide any assurance of returns to investors. None of the research recommendations promise or guarantee any assured, minimum or risk free return to the investors. SEBI Research Analyst INH000022358 (BSE enlistment 6629). ' + RISK_TRADE)
    return page('research', 'Stock Market Research & Recommendations | Indiabulls Securities',
                'Access stock market research, reports and recommendations from Indiabulls Securities to guide your trading and investment decisions.',
                body, '/blog', [ld(faqs), crumb_ld('Research', '/research')], scripts=JS)


# =================================================================== NEWS AND EVENTS
def news():
    snap = datetime.date.fromisoformat('2026-12-09')
    items = []
    for n, tk, s, p, c, v in GAINERS:
        items.append(dict(kind='stock', date=snap, t=f'{n} gains {c:.2f}% to ₹{inr(p, 2)}', m=f'NSE: {tk} · Volume {inr(v)}', href='/stock/' + s, pct=c, ini=tk[:2]))
    for n, s, code, last, d, pct, o, h, l, pc, cat in INDICES:
        items.append(dict(kind='index', date=snap, t=f'{n} is up {pct:.2f}% at {inr(last, 2)}', m=f'{cat} index · Day high {inr(h, 2)} · Day low {inr(l, 2)}', href='/indices/' + s, pct=pct, ini=n[6:8].upper() or 'NI'))
    for n, s, cat, st, cl, lo, hi in IPOS:
        band_ = f'₹{lo} to ₹{hi}' if lo != hi else f'₹{lo}'
        items.append(dict(kind='ipo', date=datetime.date.fromisoformat(st), t=f'{n} IPO opens', m=f'{cat} · Price band {band_} · Closes {dlabel(cl)}', href='/ipo/' + s, pct=None, ev='Opens'))
        items.append(dict(kind='ipo', date=datetime.date.fromisoformat(cl), t=f'{n} IPO closes', m=f'{cat} · Price band {band_} · Opened {dlabel(st)}', href='/ipo/' + s, pct=None, ev='Closes'))
    dates = sorted({i['date'] for i in items}, reverse=True)
    wk = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
    feed = ''
    for d in dates:
        lab = f'{wk[d.weekday()]} {d.day:02d} {MONTHS[d.month - 1]} {d.year}'
        tagt = 'Snapshot day' if d == snap else 'Upcoming' if d > snap else 'Earlier'
        feed += f'<div data-pf-group data-date="{d.strftime("%Y%m%d")}"><h3 class="ds-prod-day">{lab} <span class="ds-tag{" on" if d >= snap else ""}">{tagt}</span></h3><ul class="ds-prod-feed">'
        for i in [x for x in items if x['date'] == d]:
            if i['kind'] == 'ipo':
                lead_ = f'<span class="ds-date" aria-hidden="true"><b>{d.day:02d}</b><small>{MONTHS[d.month - 1]}</small></span>'
                right = f'<span class="ds-tag">{i["ev"]}</span>'
            else:
                lead_ = f'<span class="ds-prod-lg" aria-hidden="true">{E(i["ini"])}</span>'
                right = chg(i['pct'])
            feed += (f'<li data-pfi data-kind="{i["kind"]}" data-text="{E((i["t"] + " " + i["m"]).lower())}" data-name="{E(i["t"].lower())}">{lead_}'
                     f'<div class="ds-prod-b"><a href="{E(L(i["href"]))}">{E(i["t"])}</a><small>{E(i["m"])}</small></div>{right}</li>')
        feed += '</ul></div>'
    n_st = sum(1 for i in items if i['kind'] == 'stock'); n_ix = sum(1 for i in items if i['kind'] == 'index'); n_ip = sum(1 for i in items if i['kind'] == 'ipo')
    listing = (f'<div data-pf="nw"><div class="ds-toolbar">{search_box("nw", "Search a company, index or IPO", "Search news and events")}'
               f'{chips("nw-kind", [("all", "All"), ("stock", "Stock moves"), ("index", "Index moves"), ("ipo", "IPO calendar")], "News type")}'
               f'{sort_box("nw", [("date:desc", "Newest first"), ("date:asc", "Oldest first")])}</div>'
               f'<div class="ds-card ds-flush" data-pf-list data-limit="14">{feed}</div>'
               f'<div class="ds-empty" data-pf-empty hidden>Nothing matches. Clear the search or choose another type.</div>'
               f'<div class="ds-actions" style="justify-content:center"><button type="button" class="ds-btn ds-btn-s" data-pf-more hidden>Show more</button></div>'
               f'<p class="ds-note"><span data-pf-n>{len(items)}</span> of {len(items)} items. Built from the live snapshot of {SNAP}: NSE top gainers, Nifty indices and the IPO calendar. Company headlines and results come from the Indiabulls news feed on the live site. '
               f'<a class="ds-a" href="{SITE}/news-and-events" rel="noopener">See live headlines</a></p></div>')
    gain_rows = ''.join(f'<tr{" data-extra hidden" if k >= 5 else ""}><th scope="row">{logo_cell(n, tk, s)}</th><td>{inr(p, 2)}</td><td>{chg(c).replace("<div", "<div style=" + chr(34) + "margin-left:auto" + chr(34))}</td></tr>' for k, (n, tk, s, p, c, v) in enumerate(GAINERS))
    los = SAMPLE_TABS['Losers']
    los_rows = ''.join(f'<tr{" data-extra hidden" if k >= 5 else ""}><th scope="row">{logo_cell(n, tk, s)}</th><td>{inr(p, 2)}</td><td>{chg(c).replace("<div", "<div style=" + chr(34) + "margin-left:auto" + chr(34))}</td></tr>' for k, (n, tk, s, p, c, v) in enumerate(los))
    def side(key, title, rows_, n_total, note, link):
        return (f'<div><h3 class="ds-h3" style="margin-top:0">{title}</h3><div class="ds-tw" data-more="{key}"><table><caption class="ds-sr">{title}</caption><thead><tr><th scope="col">Stock</th><th scope="col">Price (₹)</th><th scope="col">Change</th></tr></thead><tbody>{rows_}</tbody></table>'
                f'<button type="button" class="ds-foot" data-prod-toggle="{key}" aria-expanded="false">View more</button></div><p class="ds-note">{note} <a class="ds-a" href="{E(L(link))}">See all</a></p></div>')
    side_html = (side('gain', 'Top gainers today', gain_rows, 10, f'Snapshot, {SNAP}. NSE prices, delayed.', '/stock/market-movers') +
                 '<div style="height:24px"></div>' + side('lose', 'Top losers today', los_rows, 10, f'{tag()} Illustrative values until the market data feed is connected.', '/stock/market-movers'))
    body = hero('news-and-events', 'News and <span style="color:var(--accent)">events</span>',
                'Stocks in news, top gainers and losers, and the IPO calendar in one place. Filter by type, search by name and see what is coming up.',
                ['Stock and index moves from the latest snapshot', 'IPO opening and closing dates as a calendar', 'Top gainers and losers on NSE', 'Jump from a headline to the stock page and trade'],
                crumbs=[('Home', '/'), ('News and events', None)])
    body += trust([(str(n_st), 'Stock moves'), (str(n_ix), 'Index moves'), (str(n_ip), 'IPO dates'), ('09 Dec 2026', 'Snapshot date')], reg=False)
    body += section('Stocks in news', f'<div class="ds-prod-news"><div>{listing}</div><aside aria-label="Top movers">{side_html}</aside></div>', lede='Filter by type, search by name or sort by date.', id='feed')
    body += section('Explore more of the market', feat_grid([
        ('trend', 'Market movers', 'Top gainers, losers, 52-week highs and lows.', '/stock/market-movers', None), ('chart', 'Indices', 'Nifty 50, sectoral and thematic indices.', '/indices', None),
        ('rocket', 'IPOs', 'Open and upcoming issues with price bands.', '/ipo', None), ('bell', 'Corporate actions', 'Dividends, splits, bonus issues and results dates.', '/stock/corporate-actions', None)], 4))
    body += band('Found a mover or IPO you like?', 'Open a free Demat account and trade at ₹11 flat per executed order*.', ('Open free account', ONBOARD), ('Download app', APP))
    faqs = [('Where do the headlines come from?', 'Company headlines load from the Indiabulls news feed on the live site. This preview builds its list from the latest market snapshot and the IPO calendar, so every item has a real source.'),
            ('How are gainers and losers calculated?', 'Change is the difference between the latest price and the previous close, shown as a percentage. Prices are delayed.'),
            ('Where can I see results dates and dividends?', 'Open Corporate actions for dividends, splits, bonus issues and board meetings.')]
    body += section('Frequently asked questions', faq(faqs))
    body += learn(LEARN[0:1] + LEARN[3:4])
    body += risk('News and market data are for information only and are not a recommendation. ' + RISK_TRADE)
    return page('news-and-events', 'Stock Market News & Events | Indiabulls Securities',
                'Stay updated with the latest stock market news and events from Indiabulls Securities. Track what is moving the markets.',
                body, '/stock/market-movers', [ld(faqs), crumb_ld('News and events', '/news-and-events')], scripts=JS)


# =================================================================== F&O
def futures_and_options():
    faqs = [
        ('What’s the difference between futures and options?', 'Futures and options are two derivatives instruments where the trader buys or sells an underlying asset at a predetermined price. The trader makes a profit if the price rises and vice versa. A futures contract is an agreement to buy or sell assets at a set price on a future date. An option, on the other hand, provides the buyer with the right, but not the obligation, to buy or sell an asset at a fixed price before or on a specified date.'),
        ('Can I lose more than my initial investment in F&O?', 'Yes. Since F&O trading involves leverage, you could lose more than your initial investment. It is important to understand the risks and trade carefully. Buying options can result in losing the entire premium paid, while selling options can lead to even greater losses than the initial margin if the price does not move as expected.'),
        ('How do I calculate margin for F&O?', 'Margin is the amount of money you need to open a position. It is typically a small percentage of the total contract value. We have made it easy to calculate with a real-time <a class="ds-a" href="' + E(L('/calculators/margin-calculator')) + '">margin calculator</a>.'),
        ('Is F&O trading good for beginners?', 'F&O trading can be more complex, but beginners can start small and use demo accounts to get familiar with the basics. We provide plenty of resources to help you learn as you go.'),
    ]
    tools = ['Option analytics', 'Future analytics', 'Advanced order']
    panels = [
        '<p class="ds-p">Check option buildups, analyse trends with a consolidated view of the complete option market and trade better.</p>' + f'<p style="margin:12px 0 0"><a class="ds-link ds-arrow" href="{E(L("/option-analytics"))}">Open option analytics</a></p>',
        '<p class="ds-p">Check future buildups, analyse trends, index contribution and much more with future analytics. Get a complete view of the futures market.</p>' + f'<p style="margin:12px 0 0"><a class="ds-link ds-arrow" href="{E(L("/f&o-analytics"))}">Open F&amp;O analytics</a></p>',
        '<p class="ds-p">Trade derivatives using advanced orders like cover order, bracket order, bulk order, order slicing, 1-tap rollover and much more.</p>' + f'<p style="margin:12px 0 0"><a class="ds-link ds-arrow" href="{E(L("/order-types"))}">See order types</a></p>']
    lev = calc_card(f'''<div class="ds-calc"><div>
{fld('lv-val', 'Contract value', 1000000, '₹', '', mn=100000, mx=10000000, step=50000, lo='₹1 lakh', hi='₹1 crore')}
{fld('lv-mar', 'Margin as a share of contract value', 12, '', '%', mn=5, mx=50, step=1, lo='5%', hi='50%')}
{fld('lv-mv', 'Price move', 2, '', '%', mn=1, mx=20, step=1, lo='1%', hi='20%')}
<div class="ds-fld"><div class="ds-fh"><span>If the price (long position)</span></div>{chips('lv-dir', [('up', 'Price rises'), ('down', 'Price falls')], 'Price direction')}</div></div>
<div>{kv([('Margin you put up', 'mar', True), ('Profit or loss on the contract', 'pl', True), ('Return on your margin', 'ror', True), ('Fall that uses up all margin', 'wipe', True)])}
<p class="ds-p" style="margin-top:16px" data-out="msg"></p></div></div>''', 'folev',
        'An illustration for a long futures position, before charges. The margin share is yours to set, since real margin changes by contract and volatility. Use the <a class="ds-a" href="' + E(L('/calculators/margin-calculator')) + '">margin calculator</a> for actual figures. Derivatives carry a high risk of loss.')
    why = [('swap', 'Profit in both directions', 'With F&O you can profit whether the market goes up or down.'), ('percent', 'Leverage your capital', 'Control larger positions with less money upfront. This increases your potential returns, and your potential losses.'),
           ('layers', 'Flexibility for different strategies', 'F&O allows you to try various strategies, depending on what works best for the market.'), ('bolt', 'Easy to trade', 'The F&O market is highly liquid, which means you can easily enter and exit trades without delays.')]
    body = seg_hero('futures-and-options', 'Simplifying <span style="color:var(--accent)">derivative trading</span>',
                    'Trade smarter with clear strategies, risk control and the power of leverage. Futures and options at ₹11 per executed order*.',
                    ['₹11 per executed order in NSE (CM, FO, CD), BSE (CM, FO) and MCX', 'Option and future analytics, advanced orders', 'IB Algo, web pro platform and Open API', '100% collateral on pledged stocks, ETFs and bonds'], 'F&amp;O')
    body += trust()
    body += section('Powerpacked platforms', feat_grid([
        ('cpu', 'IB Algo', 'Automate your trading with precision and performance-driven strategies.', '/ib-algo', None),
        ('monitor', 'Web Pro platform', 'Smart, data-driven trading with real-time execution.', LOGIN, None),
        ('layers', 'Open API', 'Access and integrate real-time data for seamless, customisable trading solutions.', 'https://ibapi.ibullssecurities.com', None)], 3))
    body += section('Powerful tools to analyse your trades', tabs('fo-tools', tools, panels, 'F&O tools'), lede='Conquer derivatives with next-gen tools.', id='tools')
    body += section('Why trade F&O?', feat_grid([('percent', 'Pricing', '₹11 per executed order in NSE (CM, FO, CD), BSE (CM, FO) and MCX.', '/pricing', None),
                                                  ('lock', 'Margin pledge', 'Get 100% collateral by pledged stocks, ETFs, bonds and more.', ONBOARD, None),
                                                  ('search', 'F&O screeners', 'Your edge in every trade.', '/stock/screener', None)], 3), sub='F&O trading offers some unique advantages')
    body += section('Understanding F&O trading', '<p class="ds-p">Futures and options (F&amp;O) trading gives you a way to trade on the price movement of assets like stocks, commodities and indices. Unlike regular stock trading, F&amp;O lets you use leverage, which means you can control larger positions with a smaller upfront investment. This gives you more flexibility to diversify your portfolio, hedge existing positions, or use strategies that work in both rising and falling markets. F&amp;O trading is not just for experienced traders. It is an option for anyone looking to explore a new way of approaching the market.</p>')
    body += section('Why you should try F&O trading', feat_grid([(i, t, d, None, None) for i, t, d in why], 4), sub='Maximise opportunities, minimise risks')
    body += section('See what leverage does', lev, lede='A small move in price can be a big move on your margin, in both directions.', id='leverage')
    body += section('Go deeper on derivatives', feat_grid([
        ('doc', 'Derivative trading guide', 'Call and put options, F&O terms, moneyness and an option payoff calculator.', '/derivative-trading', None),
        ('calc', 'Calculators', 'Brokerage, margin and Greeks calculators.', '/calculators', None), ('trend', 'Option chain', 'Greeks, OI and premiums by strike.', '/option-chain', None)], 3))
    body += section('Frequently asked questions', faq(faqs))
    body += section('Learn derivatives', blog_cards([
        ('Futures and options: meaning, examples and types of F&O', '/blog/what-is-futures-and-options'), ('Option chain analysis: how to read an option chain step by step', '/blog/option-chain-analysis'),
        ('What is strike price in options?', '/blog/what-is-strike-price-in-options'), ('Put option: meaning, how it works and what happens at expiry', '/blog/what-is-put-option'),
        ('What are index options and how do they work?', '/blog/what-are-index-options'), ('Call and put options: meaning, types, key differences and examples', '/blog/call-and-put-options')],
        ('See more articles', '/blog?category=Futures%20%26%20Options%2CMulti-Leg%20Strategies%2Coptions%20strategy%2CVertical%20Spreads%2CVolatility%20Plays')))
    body += learn(LEARN[1:2] + LEARN[0:1] + LEARN[2:3])
    body += band('Ready to get started?', 'Open a free account, activate F&O and start trading at ₹11 flat*.', ('Start trading now', ONBOARD), ('Download app', APP))
    body += risk('Trading in derivatives involves high risk. Losses can exceed the amount you invest in some positions. Read the risk disclosure document before trading. ' + RISK_TRADE)
    return page('futures-and-options', 'Futures & Options (F&O) Trading Online | Indiabulls Securities',
                'Start F&O trading online with Indiabulls Securities. Trade futures and options confidently using smart tools, market insights and a seamless platform.',
                body, '/derivative-trading', [ld(faqs), crumb_ld('F&O', '/f&o')], scripts=JS, path='/f&amp;o')


reg('/equity-trading', 'equity-trading.html', equity, label='Equity trading', desc='Buy and sell stocks, ₹11 delivery', group='Pages', k='equity delivery intraday cash margin order types')
reg('/currency-trading', 'currency-trading.html', currency_trading, label='Currency trading', desc='USD-INR, EUR-INR, GBP-INR, JPY-INR', group='Pages', k='forex usdinr currency futures options')
reg('/currency', 'currency.html', currency_guide, label='Currency trading guide', desc='Pairs, rules, market hours and jargon', group='Pages', k='forex pip spread hedging currency derivatives')
reg('/commodity-trading', 'commodity-trading.html', commodity, label='Commodity trading', desc='Gold, silver, crude oil on MCX', group='Pages', k='mcx gold silver crude commodity futures')
reg('/etf', 'etf.html', etf, label='ETFs', desc='Exchange traded funds explained', group='Pages', k='exchange traded fund nifty bees gold etf')
reg('/ib-algo', 'ib-algo.html', ib_algo, label='IB Algo', desc='No-code algo trading platform', group='Tools', k='algo algorithmic automation strategy')
reg('/research', 'research.html', research, label='Research', desc='Research calls, reports and disclosures', group='Pages', k='research analyst recommendations sebi reports')
reg('/news-and-events', 'news-and-events.html', news, label='News and events', desc='Stocks in news, movers and IPO calendar', group='Pages', k='news events calendar gainers losers')
reg('/f&o', 'futures-and-options.html', futures_and_options, label='Futures and options (F&O)', desc='F&O tools, platforms and leverage', group='Pages', k='f&o futures options derivative leverage analytics')
