"""Equity, F&O, Mutual funds, IPO, Market movers, Indices."""
from shell import *
from data import *
from pages_a import chg, idx_strip, sip_card

def logo_cell(name, tk, slug=None):
    img = f'<img src="https://image.ibullssecurities.com/company-logos/80/{tk.lower()}.webp" alt="" width="32" height="32" loading="lazy" data-ini="{E(tk[:2])}">'
    link = f'<a href="{L("/stock/" + slug)}">{name}</a>' if slug else f'<b>{name}</b>'
    return f'<div class="ds-co">{img}<div>{link}<small>{tk} · NSE</small></div></div>'

def mover_rows(rows, vol=True):
    out = []
    for n, tk, s, p, c, v in rows:
        out.append([logo_cell(n, tk, s), inr(p, 2), chg(c).replace('<div', '<div style="margin-left:auto"'), inr(v)])
    return out

# ------------------------------------------------------------------ EQUITY
def stock():
    faqs = [
        ('How long does it take to open an account?', 'Your account is activated after onboarding, subject to KRA validation. Opening is quicker if your KYC is already verified with a KRA and your documents are correct. You can place trades once your Unique Client Code (UCC) is verified.'),
        ('Are there any hidden charges?', ['No. Brokerage is the lower of 2.5% or ₹11 per executed order, and opening an account is free. Demat AMC is ₹25 + GST a month.', 'Statutory charges such as STT, exchange charges, GST, SEBI fees and stamp duty apply as listed on the <a class="ds-a" href="pricing.html">pricing page</a>.']),
        ('What is a Margin Trading Facility (MTF)?', ['MTF lets you buy shares by paying part of the value upfront while the rest is funded for you. Indiabulls Securities charges a flat 14% interest on the funded amount.', 'Margin trading magnifies both gains and losses. Read the risk disclosures before you use it.']),
        ('How can I add or withdraw funds?', 'Add funds to your trading account from your linked bank account, and withdraw your available balance back to the same bank account, from the app or web platform.'),
        ('Can I trade from my phone and computer?', 'Yes. Use the Indiabulls Securities mobile app, the IBT ProTrade web terminal or the PIB EXE desktop platform. Your watchlists and positions stay in sync.'),
    ]
    gain = table('Top NSE gainers', ['Stock', ('Price', False), ('Change', False)], [[logo_cell(n, tk, s), inr(p, 2), chg(c).replace('<div', '<div style="margin-left:auto"')] for n, tk, s, p, c, v in GAINERS[:5]],
                 foot=f'<a class="ds-foot" href="market-movers.html">See all market movers</a>')
    cost = table('Cost to trade stocks', ['Charge', ('Delivery', False), ('Intraday', False)], [
        ['Brokerage', 'Lower of 2.5% or ₹11', 'Lower of 2.5% or ₹11'], ['STT', '0.1% buy and sell', '0.025% sell'],
        ['Stamp duty', '0.015% buy', '0.003% buy'], ['Account opening', '₹0', '₹0']], foot='<a class="ds-foot" href="pricing.html">See every charge</a>')
    body = hero('stock', 'Simply invest in <span style="color:var(--accent)">stocks</span>',
                '₹11 per executed order in all segments*, and a flat 14% interest on Margin Trading Facility (MTF).',
                ['Build wealth with monthly Stock SIPs', 'Advanced charts with hundreds of indicators', 'Market, limit, stop-loss and GTT orders', 'Real-time pledge and unpledge to unlock margin'])
    body += trust()
    body += section('Essential tools', feat_grid([
        ('chart', 'Advanced technical charts', 'World-class charting with hundreds of indicators and drawing tools.', '/charts-for-traders', None),
        ('repeat', 'Stock SIP', 'Build wealth steadily by investing monthly in your favourite stocks.', '/stock-sip', None)], 2))
    body += section('Why invest with us', feat_grid([
        ('percent', 'Margin Trading Facility (MTF)', 'Flat 14% interest on margin trading.', '/margin-trading-facility', None),
        ('layers', 'Advanced order types', 'Trade with market, limit, stop-loss, GTT and more for full control.', '/order-types', None),
        ('lock', 'Real-time pledge and unpledge', 'Instantly pledge holdings to unlock margin. Unpledge anytime.', ONBOARD, None),
        ('rocket', 'Initial public offerings', 'Apply for top IPOs early, directly through the app.', '/ipo', None),
        ('pie', 'Portfolio analytics', 'Monitor, analyse and optimise your investments with real-time performance insights.', ONBOARD, None),
        ('doc', 'Financials and fundamentals', 'Detailed reports, key ratios and company insights to make informed decisions.', ONBOARD, None)], 3),
        sub='Maximise growth with tools, insights and smart investing')
    body += section('Stocks in focus today', f'<div class="ds-split2"><div><p class="ds-p">IT and pharma names lead the gainers list. Open an account to trade them at ₹11 flat.</p><div class="ds-actions"><a class="ds-btn ds-btn-p" href="{ONBOARD}" data-cta="focus">Open account</a></div><p class="ds-note">Snapshot, {SNAP}. NSE prices, delayed.</p></div>{gain}</div>')
    body += section('Know your costs', f'<div class="ds-split2"><div><p class="ds-p">One flat fee, whatever the size of your trade. The charges here are the same ones you will see on your contract note.</p></div>{cost}</div>')
    body += section('Trade on any device', feat_grid([
        ('phone', 'Mobile app', 'Trade, track and invest on the go with the Indiabulls Securities app.', APP, 'Download app'),
        ('monitor', 'IBT ProTrade', 'A web terminal with streaming market data, advanced charts and a clean design.', '/ibt-protrade', None),
        ('cpu', 'PIB EXE', 'A desktop platform for a seamless online trading experience.', '/power-indiabulls-exe', None)], 3))
    body += section('Start in 3 steps', steps([('Enter your mobile number', 'Verify it with a one-time password.'), ('Complete KYC online', 'Add PAN and Aadhaar details and sign digitally.'), ('Fund and trade', 'Add funds and place your first order once your UCC is verified.')]) +
                    f'<div class="ds-actions"><a class="ds-btn ds-btn-p" href="{ONBOARD}" data-cta="steps">Open free account</a></div>')
    body += section('Expert guidance for confident investments', feat_grid([
        ('trend', 'Expert advice', 'Access to market updates and insights.', None, None), ('headset', 'Dedicated support', 'Guidance aligned to your investment goals.', None, None),
        ('book', 'In-depth research', 'Comprehensive fund analysis and market reports.', None, None)], 3),
        lede='Our Assisted Brokerage Model pairs you with a Relationship Manager for personalised guidance.')
    body += section('Frequently asked questions', faq(faqs))
    body += section('Learn about investing in stocks', blogs([
        ("What is equity in the stock market? A beginner's guide", '/blog/understanding-equity-in-the-stock-market'), ('How to get started with investing in the stock market', '/blog/how-to-get-started-investing-in-stock-market'),
        ('How can I start investing in the stock market?', '/blog/how-can-i-start-investing-in-stock-market'), ('Benefits of holding equity shares for the long term', '/blog/benefits-of-holding-equity-shares-long-term'),
        ('What is stock market liquidity and why does it matter?', '/blog/what-is-stock-market-liquidity-and-why-it-matters'), ('Common stock market mistakes to avoid', '/blog/common-stock-market-mistakes-to-avoid')],
        ('See more articles', '/blog?category=Beginners%20Guide%2CDividend%20Investing%2CEquity%20Investing')))
    body += learn(LEARN[:1] + LEARN[3:4] + LEARN[2:3])
    body += band('Invest in stocks at ₹11 flat*', 'Open a free Demat account in minutes. No account opening charges.', ('Open free account', ONBOARD), ('Download app', APP))
    return page('stock', 'Invest in Stocks & Share Market: Stock Trading App | Indiabulls Securities',
                'Invest in stocks with ₹11 flat per executed order and 14% flat MTF interest. Stock SIP, advanced charts and IPOs on mobile, web and desktop.',
                body, '/stock', [faq_ld(faqs)])

# ------------------------------------------------------------------ F&O
def fno():
    faqs = [
        ('What are derivatives and their types?', 'Derivatives are contracts whose value comes from an underlying asset such as a stock, index, commodity or currency. They have no value of their own. The four main types are futures, forwards, options and swaps. Futures and options are the most widely traded.'),
        ('What are the advantages of derivatives trading?', 'Derivatives let you hedge existing positions, take a view on the market with a smaller outlay than buying the underlying, and trade both rising and falling markets. They also carry higher risk, so understand them before you trade.'),
        ('What is the difference between futures and options?', 'A futures contract is an obligation to buy or sell at a set price on a future date. An option gives the buyer the right, but not the obligation, to do so. The option seller carries the obligation if the buyer exercises.'),
        ('How do I start trading derivatives?', 'Open a Demat and trading account, activate the Futures and Options segment, add margin funds and place your first order from the app, web terminal or desktop platform.'),
    ]
    payoff = f'''<div class="ds-card" data-calc="payoff"><div class="ds-calc"><div>
<div class="ds-fld"><div class="ds-fh"><span>Option type</span></div>{chips('po-type', [('call', 'Call'), ('put', 'Put')], 'Option type')}</div>
<div class="ds-fld"><div class="ds-fh"><span>Position</span></div>{chips('po-side', [('buy', 'Buy'), ('sell', 'Sell')], 'Position')}</div>
{fld('po-k', 'Strike price', 26000, '₹', mn=100, mx=60000, step=50, lo='₹100', hi='₹60,000')}
{fld('po-p', 'Premium (per unit)', 150, '₹', mn=1, mx=3000, step=1, lo='₹1', hi='₹3,000')}
{fld('po-q', 'Quantity (lot size × lots)', 75, '', mn=1, mx=2000, step=1, lo='1', hi='2,000')}</div>
<div><div class="ds-kv" style="grid-template-columns:repeat(2,minmax(0,1fr))"><div><span>Breakeven at expiry</span><b class="ds-big" data-out="be">–</b></div><div><span>Premium <i style="font-style:normal" data-out="pl">paid</i></span><b class="ds-big" data-out="prem">–</b></div><div><span>Maximum profit</span><b data-out="maxp">–</b></div><div><span>Maximum loss</span><b data-out="maxl">–</b></div></div>
<svg class="ds-chart" id="po-chart" role="img" aria-label="Profit and loss at expiry for the selected option" viewBox="0 0 520 240"></svg>
<p class="ds-note">The circle marks your breakeven. An illustration at expiry, before charges. Lot sizes change, so check the current lot size for your contract. Derivatives carry a high risk of loss.</p></div></div></div>'''
    terms = [('Long position', 'You bought a contract and expect its value to rise. It stays open until you sell it.'),
             ('Short position', 'You sold a contract and expect its value to fall. It stays open until you buy it back.'),
             ('Option writer', 'The seller of an option. They collect the premium and take on the obligation if the buyer exercises.'),
             ('Strike price', 'The price at which an option can be exercised.'),
             ('At the money (ATM)', 'The strike price equals the current price of the underlying.'),
             ('Near the money', 'The strike price is close to the current price of the underlying.'),
             ('In the money (ITM)', 'A call with a strike below the market price, or a put with a strike above it. It has intrinsic value.'),
             ('Out of the money (OTM)', 'A call with a strike above the market price, or a put with a strike below it. It has no intrinsic value.'),
             ('Lot size', 'The fixed contract size you must trade, set by the exchange. You trade in multiples of one lot.'),
             ('Time decay', 'An option loses value as its expiry approaches, all else equal.')]
    money = table('Moneyness of options', ['Option', ('In the money', False), ('At the money', False), ('Out of the money', False)], [
        ['Call', 'Strike below market price', 'Strike equals market price', 'Strike above market price'],
        ['Put', 'Strike above market price', 'Strike equals market price', 'Strike below market price']])
    chg_t = table('F&O charges', ['Charge', ('Futures', False), ('Options', False)], [
        ['Brokerage', 'Lower of 2.5% or ₹11', '₹11 per order'], ['STT', '0.05% sell', '0.15% sell (premium)'], ['Exchange charges (NSE)', '0.00183%', '0.03553% (premium)'],
        ['Stamp duty', '0.002% buy', '0.003% buy']], foot='<a class="ds-foot" href="pricing.html">See every charge</a>')
    body = hero('fno', 'Derivative trading with <span style="color:var(--accent)">₹11 flat</span>',
                'Trade futures and options on NSE and BSE with a live option chain, OI analytics and advanced charts, at ₹11 per executed order*.',
                ['Option chain with Greeks, OI and premiums', 'OI build-up and FII/DII data', 'No-code algo strategies with IB Algo', 'Margin and charges shown before you trade'])
    body += trust()
    body += section('Futures and options in a minute', feat_grid([
        ('swap', 'Futures', 'A commitment to buy or sell the underlying at a fixed price on a future date. Both sides are obligated.', None, None),
        ('target', 'Options', 'The buyer gets the right, not the obligation, to buy or sell at a fixed price. The seller must settle if the buyer exercises.', None, None),
        ('layers', 'Derivatives', 'Exchange-traded contracts whose value comes from a stock, index, commodity or currency. Contract and lot sizes are fixed.', None, None)], 3))
    body += section('Call and put options', feat_grid([
        ('trend', 'Call option', 'The right, not the obligation, to buy the underlying at the strike price on or before expiry. Buyers expect the price to rise.', None, None),
        ('chart', 'Put option', 'The right, not the obligation, to sell the underlying at the strike price on or before expiry. Buyers expect the price to fall.', None, None)], 2))
    body += section('See how an option pays off', payoff, lede='Change the strike, premium and quantity to see your profit or loss at expiry.', id='payoff')
    body += section('Common terms in the F&O market', '<div class="ds-grid ds-grid-3">' + ''.join(f'<div class="ds-card ds-feat"><h3>{t}</h3><p>{d}</p></div>' for t, d in terms) + '</div>' +
                    '<h3 class="ds-h3">In, at or out of the money</h3>' + money)
    body += section('Our trading platforms', feat_grid([
        ('phone', 'Mobile app', 'A discount broking app with subscription-based plans for unlimited trading.', '/mobile-app', None),
        ('monitor', 'IBT ProTrade terminal', 'A web platform with real-time streaming data, advanced charts and a clean design.', '/ibt-protrade', None),
        ('cpu', 'PIB EXE', 'Internet trading features and a seamless online trading experience.', '/power-indiabulls-exe', None)], 3))
    body += section('Analytics for derivatives traders', feat_grid([
        ('layers', 'Option chain', 'Greeks, OI and premiums by strike.', '/option-chain', None), ('chart', 'Option analytics', 'Option interest, combined OI and multi-strike OI.', '/option-analytics', None),
        ('trend', 'F&O analytics', 'OI build-up, historical build-up and FII/DII data.', '/f&o-analytics', None), ('cpu', 'IB Algo', 'Automate strategies with no-code templates.', '/ib-algo', None)], 4))
    body += section('What it costs', f'<div class="ds-split2"><div><p class="ds-p">Futures brokerage is the lower of 2.5% or ₹11. Options brokerage is a flat ₹11 per executed order, however large the premium.</p><div class="ds-actions"><a class="ds-btn ds-btn-p" href="{ONBOARD}" data-cta="fno-cost">Open account</a><a class="ds-btn ds-btn-s" href="pricing.html#estimate">Estimate charges</a></div></div>{chg_t}</div>')
    body += section('Frequently asked questions', faq(faqs))
    body += section('Learn derivatives', blogs([
        ('Futures and options: meaning, examples and types', '/blog/what-is-futures-and-options'), ('What are swaps derivatives? Meaning, types and how they work', '/blog/what-are-swaps-derivatives'),
        ('What is strike price in options?', '/blog/what-is-strike-price-in-options'), ("Futures vs options: what's the difference?", '/blog/futures-vs-options-which-is-right-for-you'),
        ('How to choose the right strike price', '/blog/how-to-choose-strike-price-in-options-trading'), ('Options selling: know the obligation you carry', '/blog/options-selling')],
        ('See more articles', '/blog?category=Futures%20%26%20Options%2Coptions%20strategy%2CDerivatives%2CStock%20%2B%20Options%2COptions%20Trading')))
    body += learn(LEARN[1:2] + LEARN[0:1])
    body += band('Trade futures and options at ₹11 flat*', 'Open a free account, activate F&O and start with a live option chain.', ('Open free account', ONBOARD), ('Download app', APP))
    body += '<p class="ds-note">Trading in derivatives involves high risk. Losses can exceed the amount you invest in some positions. Read the risk disclosure document before trading.</p>'
    return page('derivative-trading', 'Derivative Trading Online in India: Trade F&O | Indiabulls Securities',
                'Trade futures and options with ₹11 flat per executed order. Live option chain, OI analytics, advanced charts and no-code algo strategies on mobile, web and desktop.',
                body, '/derivative-trading', [faq_ld(faqs)])

# ------------------------------------------------------------------ MUTUAL FUNDS
def mf():
    faqs = [
        ('What is a mutual fund?', 'A mutual fund pools money from many investors and a professional fund manager invests it. Returns are shared in proportion to your units, valued at the fund’s net asset value (NAV). You can invest through a registered distributor such as Indiabulls Securities.'),
        ('How do I start investing in mutual funds?', 'Open a Demat account with Indiabulls Securities, complete your KYC, pick a scheme and start a SIP or a lump sum investment. Your Relationship Manager can help you choose.'),
        ('What is the difference between SIP and lump sum?', 'A SIP invests a fixed amount at regular intervals and suits regular income. A lump sum invests the full amount at once and suits surplus money. Compare them in the calculator above.'),
        ('What are the charges involved in mutual funds?', 'Funds charge an annual expense ratio, and some apply an exit load if you redeem early. Direct plans have a lower expense ratio than regular plans. Check the scheme’s factsheet for exact figures.'),
        ('Can I withdraw money from a mutual fund anytime?', 'Most open-ended funds can be redeemed on any business day, though an exit load may apply for early redemption. ELSS funds have a 3-year lock-in.'),
        ('What is ELSS?', 'An Equity Linked Savings Scheme is a diversified equity fund with a 3-year lock-in. Investments up to ₹1.5 lakh a year qualify for a deduction under Section 80C, under the old tax regime.'),
    ]
    cats = [('chart', 'Equity funds', 'Invest mainly in shares. Aim for long-term growth with higher volatility.'), ('wallet', 'Debt funds', 'Invest in bonds and money-market instruments for steadier, lower-risk returns.'),
            ('pie', 'Hybrid funds', 'Mix equity and debt in one fund to balance growth and stability.'), ('percent', 'ELSS', 'Tax-saving equity funds with a 3-year lock-in. Up to ₹1.5 lakh under 80C.'),
            ('layers', 'Index funds and ETFs', 'Track an index such as Nifty 50 at a low cost.'), ('clock', 'Liquid funds', 'Park short-term money with easy redemption.')]
    cmp_ = table('SIP vs lump sum', ['', ('SIP', False), ('Lump sum', False)], [['Best for', 'Regular income', 'Surplus money'], ['How you invest', 'Fixed amount, regularly', 'Full amount at once'],
                 ['Market timing', 'Spread across highs and lows', 'Depends on entry point'], ['Minimum', 'From ₹100 a month*', 'Varies by scheme']],
                 foot='')
    body = hero('mf', 'Invest in mutual funds <span style="color:var(--accent)">with ease</span>',
                'Explore top mutual funds for your investment goals and monitor your portfolio effortlessly.',
                ['Start a SIP with just ₹100 a month', 'Save up to ₹1.5 lakh under Section 80C with ELSS', 'Top fund houses, one dashboard', 'A Relationship Manager to guide you'])
    body += trust([('9 lakh+', 'Customers'), ('₹100', 'SIP from, per month'), ('₹1.5L', 'Deduction under 80C via ELSS'), ('ARN-160411', 'AMFI-registered distributor')], reg=False)
    body += section('Estimate your SIP returns', sip_card('mf-calc'), lede='See how a monthly SIP could grow. The result is an estimate, not a promise.', id='calc')
    body += section('Fund houses you can invest with', feat_grid([
        ('pie', 'SBI Mutual Fund', 'Explore a wide range of top-performing mutual fund schemes.', '/mutual-fund/screener', 'View schemes'),
        ('pie', 'HDFC Mutual Fund', 'Invest across equity, debt and hybrid mutual fund categories.', '/mutual-fund/screener', 'View schemes'),
        ('pie', 'Axis Mutual Fund', 'Build wealth steadily with top-rated mutual funds.', '/mutual-fund/screener', 'View schemes'),
        ('pie', 'ICICI Prudential Mutual Fund', 'Easy and diversified wealth creation.', '/mutual-fund/screener', 'View schemes'),
        ('pie', 'Nippon India Mutual Fund', 'Invest in stocks systematically.', '/mutual-fund/screener', 'View schemes'),
        ('search', 'Compare any scheme', 'Use the screener and scheme comparison to shortlist funds.', '/mutual-fund/scheme-comparison', 'Compare funds')], 3))
    body += section('Benefits of investing with Indiabulls', feat_grid([
        ('layers', 'Diversification', 'Spread your risk across sectors.', None, None), ('users', 'Professional management', 'Expertly managed by fund houses.', None, None),
        ('wallet', 'Low entry barrier', 'Start with just ₹100 a month via SIP.', None, None), ('clock', 'Liquidity', 'Easily redeem most open-ended funds.', None, None),
        ('percent', 'Tax benefits', 'Save up to ₹1.5 lakh under 80C with ELSS.', None, None), ('headset', 'Guided investing', 'Relationship Manager support through the Assisted Brokerage Model.', None, None)], 3))
    body += section('Choose a fund type', feat_grid([(i, t, d, None, None) for i, t, d in cats], 3) +
                    f'<p style="margin:12px 0 0"><a class="ds-link ds-arrow" href="{SITE}/blog/how-to-choose-the-right-mutual-fund-for-your-goals">How to choose the right mutual fund</a></p>')
    body += section('SIP or lump sum?', f'<div class="ds-split2"><div><p class="ds-p">Both work. The right choice depends on how and when you have money to invest.</p><div class="ds-actions"><a class="ds-btn ds-btn-p" href="{ONBOARD}" data-cta="mf-compare">Start investing</a></div><p class="ds-note">*The minimum SIP differs by scheme.</p></div>{cmp_}</div>')
    body += section('Get expert guidance for confident mutual fund investments', feat_grid([
        ('trend', 'Expert advice', 'Market updates and insights.', None, None), ('headset', 'Dedicated support', 'Guidance aligned to your goals.', None, None),
        ('book', 'In-depth research', 'Fund analysis and market reports.', None, None)], 3) +
        f'<div class="ds-actions"><a class="ds-btn ds-btn-s" href="{SITE}/support">Talk to a Relationship Manager</a></div>',
        lede='Our Assisted Brokerage Model pairs you with a Relationship Manager.')
    body += section('Frequently asked questions', faq(faqs))
    body += section('Mutual fund articles', blogs([
        ('SIP vs lump sum: which mutual fund investment style suits you?', '/blog/sip-vs-lump-sum-investment-which-suits-you'), ('XIRR vs CAGR: why the same SIP shows two different returns', '/blog/xirr-vs-cagr'),
        ('IDCW in mutual funds', '/blog/idcw-in-mutual-funds-guide'), ('Gold ETF vs gold mutual fund', '/blog/gold-etf-vs-gold-mutual-fund'),
        ('ETF vs mutual fund: key differences', '/blog/difference-between-etf-and-mutual-fund'), ('How to read a mutual fund factsheet', '/blog/how-to-read-mutual-fund-factsheet')],
        ('See more articles', '/blog?category=Mutual%20Funds%2CMutual%20Fund%2CSIP%2CStock%20SIP')))
    body += learn(LEARN[2:3] + LEARN[4:6])
    body += band('Start your SIP today', 'Open a free Demat account and invest in mutual funds from ₹100 a month.', ('Open free account', ONBOARD), ('SIP calculator', '/calculators/sip-calculator'))
    body += '<p class="ds-note">Mutual fund investments are subject to market risks. Read all scheme-related documents carefully. Past performance is not a guide to future returns. Indiabulls Securities is an AMFI-registered mutual fund distributor (ARN-160411).</p>'
    return page('mutual-fund', 'Mutual Funds: Invest in Mutual Funds Online in India | Indiabulls Securities',
                'Invest in mutual funds online. Start a SIP from ₹100 a month, save up to ₹1.5 lakh under 80C with ELSS and get guidance from a Relationship Manager.',
                body, '/mutual-fund', [faq_ld(faqs)])

# ------------------------------------------------------------------ IPO
def ipo():
    faqs = [
        ('How is IPO allotment decided?', 'When retail applications exceed the shares on offer, a computerised lottery run by the registrar aims to give at least one lot to as many applicants as possible. Applying for more lots does not improve your odds once an issue is heavily oversubscribed. The registrar publishes the basis of allotment after the issue closes.'),
        ('What is the minimum amount needed to apply for an IPO?', 'The minimum is one lot at the price you bid. Lot size and price band differ by issue, so check the offer document. Retail applications are capped at ₹2,00,000 per PAN.'),
        ("What happens if I don't get an allotment?", 'The amount blocked in your bank account through UPI or ASBA is released automatically once allotment is finalised. You are not charged.'),
        ('Can I apply for the same IPO more than once?', 'Not from the same PAN in the same category. Duplicate applications from one PAN are rejected. Family members can apply with their own PAN and Demat accounts.'),
        ('Can I change or cancel my IPO application?', 'Yes, while the issue is open you can modify or withdraw your bid. Once the issue closes you cannot.'),
        ('Should I bid at cut-off price or at a specific price?', 'A cut-off bid (available to retail investors) means you accept whatever final price is set within the band, so your bid stays valid. A bid at a lower price is rejected if the final price comes out higher.'),
        ('When do IPO shares list after the issue closes?', 'Shares are generally listed on the exchanges within three working days after the issue closes.'),
        ('Do I need a Demat account to apply for an IPO?', 'Yes. Shares are credited to your Demat account on allotment, and you need a PAN to apply. Open one with Indiabulls Securities in minutes.'),
    ]
    rows = ''
    for n, s, cat, st, cl, lo, hi in IPOS:
        band_ = f'₹{lo} – {hi}' if lo != hi else f'₹{lo}'
        rows += (f'<tr data-open="{st}" data-close="{cl}" data-cat="{cat}"><th scope="row"><div class="ds-co"><div class="lg">{E(n[:2].upper())}</div><div><a href="{L("/ipo/" + s)}">{n}</a><small class="ds-when"></small></div></div></th>'
                 f'<td class="hm">{dlabel(st)}</td><td class="hm">{dlabel(cl)}</td><td>{band_}</td><td class="l hm"><span class="ds-chg nt ds-stat">–</span></td>'
                 f'<td><a class="ds-btn ds-btn-p ds-btn-sm" href="{LOGIN}" rel="noopener">Apply</a></td></tr>')
    listing = f'''<div id="ipo-app"><div class="ds-toolbar">{chips('ipo-st', [('open', 'Open'), ('upcoming', 'Upcoming'), ('closed', 'Closed'), ('listed', 'Listed')], 'IPO status')}{chips('ipo-cat', [('all', 'All'), ('Mainboard', 'Mainboard'), ('SME', 'SME')], 'IPO category')}</div>
<div class="ds-tw"><table id="ipo-table"><caption class="ds-sr">IPO list</caption><thead><tr><th scope="col">Company</th><th scope="col" class="hm">Opens</th><th scope="col" class="hm">Closes</th><th scope="col">Price band</th><th scope="col" class="l hm">Status</th><th scope="col"><span class="ds-sr">Action</span></th></tr></thead><tbody>{rows}</tbody></table>
<div class="ds-empty" id="ipo-empty" hidden>No IPOs here right now. Check another status.</div></div>
<p class="ds-note">Snapshot of the live IPO list, {SNAP}. Status is worked out from the issue dates. Lot size, GMP and subscription data are not shown. Always read the offer document before applying.</p></div>'''
    res = table('IPO reservation by investor category', ['Category', ('Who it is', True), ('Application size', False), ('Reserved share', False)], [
        ['Retail individual (RII)', 'Resident individuals and NRIs applying in their own name', 'Up to ₹2,00,000 per PAN', 'Minimum 35%'],
        ['Non-institutional (HNI)', 'Individuals, HUFs, trusts and companies above the retail limit', 'Above ₹2,00,000', 'Minimum 15%'],
        ['Qualified institutional (QIB)', 'Mutual funds, insurers, banks, pension funds, registered foreign investors', 'No fixed limit', 'Maximum 50%'],
        ['Anchor investor', 'A QIB committing before the issue opens, at a separately set price', 'Minimum ₹10 crore', 'Part of the QIB portion'],
        ['Employees', 'Employees of the issuer, where a quota is offered', 'As in the offer document', 'As disclosed per issue']])
    gloss = [('Anchor investor', 'A qualified institutional buyer that commits to the issue a day before it opens, at a price set in advance, for at least ₹10 crore.'),
             ('ASBA', 'Application Supported by Blocked Amount. Your money stays in your bank account, blocked, until allotment. Only the amount for allotted shares is debited.'),
             ('Basis of allotment', 'The method the registrar uses to decide how shares are distributed among applicants.'),
             ('Book building', 'A price discovery process where investors bid within a price band and the final price is set from the demand.'),
             ('Cut-off price', 'A bid option for retail investors that accepts whatever final price is decided within the band.'),
             ('Grey market premium (GMP)', 'An unofficial, unregulated premium at which IPO shares trade before listing. It is only a rumour of demand, not a guarantee of listing gains.'),
             ('Lot', 'The minimum number of shares you can bid for. You apply in multiples of one lot.'),
             ('Offer for sale (OFS)', 'Existing shareholders sell some of their shares in the IPO. The company does not receive money from this portion.'),
             ('Oversubscription', 'Total bids exceed the number of shares on offer.'),
             ('Price band', 'The range within which investors can place bids.'),
             ('Red herring prospectus (RHP)', 'The offer document filed before a book-built issue opens. It gives details of the company and the issue, without the final price.'),
             ('UPI mandate', 'A payment request in your UPI app that blocks the application amount. Approve it to complete your application.')]
    body = hero('ipo', 'Invest in <span style="color:var(--accent)">IPOs</span>',
                "Get early access to India's fastest-growing companies. Apply for upcoming IPOs and become a shareholder from day one.",
                ['Apply in minutes using UPI. No cheque needed', 'Mainboard and SME issues in one list', 'Track allotment status from your dashboard', 'Step-by-step help from a Relationship Manager'])
    body += trust([('<span id="ipo-open-n">7</span>', 'IPOs open now'), ('<span id="ipo-up-n">3</span>', 'IPOs opening soon'), ('₹2 lakh', 'Retail application limit per PAN'), ('₹0', 'Account opening charges')], reg=False)
    body += section('IPO list', listing, id='list')
    body += section('How to apply for an IPO', steps([
        ('Log in to your trading account', 'Use your Indiabulls Securities login.'), ('Go to the IPO section', 'Open the IPO tab in the app or web platform.'), ('View open IPOs', 'Check the price band, dates and category.'),
        ('Select lot size and apply with UPI', 'Choose your lots and approve the UPI mandate.'), ('Track your allotment', 'See the status from your dashboard.')]) +
        f'<div class="ds-actions"><a class="ds-btn ds-btn-p" href="{ONBOARD}" data-cta="ipo-steps">Open account to apply</a><a class="ds-btn ds-btn-s" href="{LOGIN}" rel="noopener">Log in</a></div>', id='apply')
    body += section('Who can invest in IPOs?', f'<p class="ds-p" style="margin-bottom:16px">Any individual, HNI or institutional investor who meets the criteria can apply. Retail investors need a Demat account and a PAN.</p>{res}<p class="ds-note">The 35/15/50 split applies to issues that meet SEBI profitability norms. Otherwise the retail share is lower and the institutional share higher. See each offer document for the exact reservation.</p>')
    body += section('Why invest in IPOs?', feat_grid([
        ('rocket', 'Emerging opportunities', 'Invest early in fast-growing businesses.', None, None), ('trend', 'Potential for returns', 'Gain from listing premiums when demand is strong.', None, None),
        ('layers', 'Diversification', 'Add companies across sectors.', None, None), ('clock', 'Liquidity', 'Sell shares after listing on NSE or BSE.', None, None),
        ('users', 'Ownership in growth', 'Be part of a company’s expansion story.', None, None), ('shield', 'Regulatory protection', 'SEBI norms for transparency and disclosure.', None, None)], 3))
    body += section('Why companies go public', feat_grid([('wallet', 'Raise funds', 'Fund expansion plans.', None, None), ('trend', 'Build credibility', 'Boost brand recognition.', None, None),
        ('swap', 'Provide an exit', 'Early investors and founders can sell part of their holding.', None, None), ('percent', 'Reduce debt', 'Lower the debt burden.', None, None)], 4))
    body += section('Types of IPOs', feat_grid([('doc', 'Fixed price IPO', 'Shares are issued at a pre-set price.', None, None), ('chart', 'Book building IPO', 'The price is discovered through bids within a range.', None, None),
        ('layers', 'SME IPO', 'For small and medium enterprises raising capital.', None, None)], 3))
    body += section('Risks in IPO investing', feat_grid([('bell', 'Market volatility', 'Prices can swing after listing.', None, None), ('percent', 'Overvaluation', 'Hype-driven pricing may not hold.', None, None),
        ('doc', 'Limited data', 'New companies may have a short track record.', None, None), ('target', 'Allotment uncertainty', 'Oversubscription lowers your chance of allotment.', None, None)], 4) +
        '<p class="ds-note">Read the red herring prospectus before you apply. An IPO is not a guaranteed gain.</p>')
    body += band('Apply for your next IPO in minutes', 'Open a free Demat account today, so you are ready when the next issue opens.', ('Open free account', ONBOARD), None)
    body += section('IPO glossary', '<div class="ds-faq">' + ''.join(f'<details class="ds-acc"><summary>{t}</summary><div class="ds-body"><p>{d}</p></div></details>' for t, d in gloss) + '</div>')
    body += section('Frequently asked questions', faq(faqs))
    body += section('IPO articles', blogs([
        ('What is an offer for sale (OFS)?', '/blog/offer-for-sale-ofs'), ('What is an IPO prospectus and how to read it', '/blog/what-is-ipo-prospectus'),
        ('Post-IPO performance: what to look for after listing', '/blog/post-ipo-trading-strategies'), ('IPO vs FPO: which should new investors choose first?', '/blog/difference-between-ipo-and-fpo'),
        ('How to check IPO allotment status online', '/blog/how-to-check-ipo-allotment-status-online'), ('HD Fire Protect IPO: five things the IPO pages leave out', '/blog/hd-fire-protect-ipo')],
        ('See more articles', '/blog?category=Ipo%2CIPO%2Cipo')))
    body += section('Expert guidance for confident investments', feat_grid([('trend', 'Expert advice', 'Market updates and insights.', None, None), ('headset', 'Dedicated support', 'Guidance for your goals.', None, None), ('book', 'In-depth research', 'Reports and analysis.', None, None)], 3))
    body += learn(LEARN[2:3] + LEARN[0:1])
    return page('ipo', 'IPO List 2026: Current, New & Upcoming IPOs in India | Indiabulls Securities',
                'See open, upcoming and closed IPOs in India with dates and price bands. Apply with UPI in minutes from your Indiabulls Securities Demat account.',
                body, '/ipo', [faq_ld(faqs)])

def dlabel(iso):
    y, m, d = iso.split('-')
    return f'{d} {["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"][int(m)-1]} {y}'

# ------------------------------------------------------------------ MARKET MOVERS
def movers():
    faqs = [
        ('What are market movers?', 'Market movers are the stocks with the biggest price changes or trading activity in the day. This page lists the top gainers, top losers, stocks at 52-week highs and lows, and the most traded stocks by volume.'),
        ('How is the change calculated?', 'Change is the difference between the latest price and the previous close, shown as a percentage. Prices are delayed.'),
        ('Why does volume matter?', 'Volume is the number of shares traded. A big move on high volume shows broad participation, while the same move on low volume can reverse more easily.'),
        ('Can I trade these stocks with Indiabulls?', 'Yes. Open a free Demat account and trade any NSE or BSE stock at ₹11 flat per executed order*.'),
    ]
    head = ['Stock', ('Price (₹)', False), ('Change', False), ('Volume', False)]
    g = table('Top NSE gainers', head, mover_rows(GAINERS), 'ds-sticky1')
    tabsl = ['Gainers', 'Losers', '52-week high', '52-week low', 'Volume']
    panels = [g + f'<p class="ds-note">Snapshot of the live list, {SNAP}. NSE prices, delayed.</p>']
    for k in ['Losers', '52W high', '52W low', 'Volume']:
        panels.append(table(f'{k} (sample)', head, mover_rows(SAMPLE_TABS[k]), 'ds-sticky1') + f'<p class="ds-note">{tag()} Illustrative values until the market data feed is connected.</p>')
    it = sum(1 for x in GAINERS if x[1] in ('TECHM', 'HCLTECH', 'TCS', 'INFY'))
    top = GAINERS[0]
    insight = (f'<div class="ds-card"><h2 class="ds-h3" style="margin-top:0">Today’s read</h2><ul class="ds-list"><li><strong>IT leads:</strong> {it} of the top {len(GAINERS)} gainers are IT stocks, and Nifty IT is up 4.62%.</li>'
               f'<li><strong>{top[0]}</strong> is the top gainer at +{top[4]:.2f}% on {inr(top[5])} shares.</li><li>Pharma follows: Dr Reddys and Sun Pharma are in the top 10, with Nifty Pharma up 1.67%.</li></ul><p class="ds-note">Snapshot, {SNAP}.</p></div>')
    body = hero('movers', 'Market movers', 'Today’s top gainers and losers on NSE, with 52-week highs, lows and the most traded stocks. Spot the move, then trade it at ₹11 flat*.', None, lead=False, actions=False, extra=insight,
                crumbs=[('Home', '/'), ('Markets', None), ('Market movers', None)])
    body += section('Markets today', idx_strip() + f'<p class="ds-note">Snapshot, {SNAP}. <a class="ds-a" href="indices.html">See all indices</a></p>')
    body += section('NSE market movers', tabs('mv', tabsl, panels, 'Market movers list'), id='movers')
    body += band('Found a mover you like? Trade it at ₹11 flat.', 'Open a free Demat account in minutes. No account opening charges.', ('Open free account', ONBOARD), ('Download app', APP))
    body += section('Trade the market your way', feat_grid([
        ('chart', 'Advanced charts', 'Candlesticks, indicators and drawing tools.', '/charts-for-traders', None), ('search', 'Stock screener', 'Filter stocks by price, volume and fundamentals.', '/stock/screener', None),
        ('bell', 'News and events', 'Corporate actions and market news in one place.', '/news-and-events', None)], 3))
    body += section('Frequently asked questions', faq(faqs))
    body += learn(LEARN[0:1] + LEARN[3:4])
    return page('market-movers', 'Market Movers Today: Top Gainers & Losers on NSE | Indiabulls Securities',
                'Top NSE gainers and losers today, 52-week highs and lows and most traded stocks by volume. Trade them at ₹11 flat per executed order.',
                body, '/stock/market-movers', [faq_ld(faqs)])

# ------------------------------------------------------------------ INDICES
def indices():
    faqs = [
        ('What is a stock market index?', 'An index tracks the combined price movement of a basket of stocks, so you can see how a market or sector is doing in one number. Nifty 50 tracks 50 large companies on NSE.'),
        ('How is an index calculated?', 'Most Nifty indices are weighted by free-float market capitalisation. Companies with a larger share of freely tradable shares carry more weight.'),
        ('Can I invest directly in an index?', 'Not directly. You can invest through index funds and ETFs, or trade index futures and options on the exchange.'),
        ('What is the difference between broad, sectoral and thematic indices?', 'Broad-market indices cover a wide slice of the market, such as Nifty 50 or Nifty Smallcap 100. Sectoral indices track one sector, such as IT or pharma. Thematic indices follow a theme, such as PSU companies.'),
    ]
    cols = ['Index', ('Last', False), ('Day change', False), ('Day range', False), ('Open', False), ('High', False), ('Low', False), ('Prev. close', False)]
    rows = ''
    for n, s, code, last, d, pct, o, h, l, pc, cat in INDICES:
        pos = (last - l) / (h - l) * 100 if h > l else 50
        rows += (f'<tr data-cat="{cat}"><th scope="row"><div class="ds-co"><div><a href="{L("/indices/" + s)}">{n}</a><small>{code} · {cat}</small></div></div></th>'
                 f'<td>{inr(last, 2)}</td><td>{chg(pct).replace("<div", "<div style=" + chr(34) + "margin-left:auto" + chr(34))}<small>{"+" if d >= 0 else "-"}{inr(abs(d), 2)}</small></td>'
                 f'<td><div class="ds-bar" style="width:96px;margin-left:auto" role="img" aria-label="Last price is {pos:.0f}% of the way from the day low to the day high"><i style="width:{pos:.0f}%"></i></div></td>'
                 f'<td>{inr(o, 2)}</td><td>{inr(h, 2)}</td><td>{inr(l, 2)}</td><td>{inr(pc, 2)}</td></tr>')
    tbl = ('<div class="ds-tw ds-sticky1" id="idx-tw"><table id="idx-table"><caption class="ds-sr">Indian indices on NSE</caption><thead><tr>' +
           ''.join(f'<th scope="col"{"" if i == 0 else ""}>{c if isinstance(c, str) else c[0]}</th>' for i, c in enumerate(cols)) + f'</tr></thead><tbody>{rows}</tbody></table>'
           '<div class="ds-empty" id="idx-empty" hidden>No indices in this group.</div></div>')
    up = sum(1 for i in INDICES if i[5] > 0)
    best = max(INDICES, key=lambda i: i[5])
    summ = (f'<div class="ds-card"><h2 class="ds-h3" style="margin-top:0">Today’s read</h2><ul class="ds-list"><li><strong>{up} of {len(INDICES)}</strong> listed indices are up.</li>'
            f'<li><strong>{best[0]}</strong> leads at +{best[5]:.2f}% ({inr(best[3], 2)}).</li><li><strong>Nifty 50</strong> is at {inr(25921.2, 2)}, up 0.87%.</li></ul><p class="ds-note">Snapshot, {SNAP}. NSE, delayed.</p></div>')
    body = hero('indices', 'Indices', 'Track Nifty 50, sectoral and thematic indices on NSE: last price, day change, open, high, low and where each trades in its day range.', None, lead=False, actions=False, extra=summ,
                crumbs=[('Home', '/'), ('Markets', None), ('Indices', None)])
    body += section('Key indices', idx_strip(('Nifty 50', 'Nifty 100', 'Nifty IT', 'Nifty Pharma', 'Nifty FMCG', 'Nifty PSU Bank')))
    body += section('Indian indices (<span id="idx-n">10</span>)', f'<div class="ds-toolbar">{chips("idx-cat", [("all", "All"), ("Broad market", "Broad market"), ("Sectoral", "Sectoral"), ("Thematic", "Thematic")], "Index group")}</div>{tbl}'
                    f'<p class="ds-note">Snapshot of the live NSE list (page 1 of 4), {SNAP}. Prev. close is the previous session’s close. Global indices and the BSE view are not shown.</p>', id='list')
    body += section('Invest in an index', feat_grid([
        ('layers', 'Index funds and ETFs', 'Own the whole index in a single, low-cost investment.', '/etf', 'Explore ETFs'), ('repeat', 'Index SIP', 'Start a monthly SIP in an index fund from ₹100.', '/mutual-fund', 'Explore mutual funds'),
        ('chart', 'Index futures and options', 'Trade or hedge Nifty views at ₹11 flat per executed order*.', '/derivative-trading', 'Explore F&O')], 3))
    body += band('Trade the Nifty your way', 'Open a free Demat account and invest in index funds, ETFs, futures or options.', ('Open free account', ONBOARD), ('Download app', APP))
    body += section('Understanding indices', f'<div class="ds-split2"><div><p class="ds-p">An index turns hundreds of price quotes into one number. If Nifty 50 rises, the weighted value of its 50 large companies has risen.</p><p style="margin:12px 0 0"><a class="ds-link ds-arrow" href="{SITE}/blog/sensex-vs-nifty-50">Sensex vs Nifty 50 explained</a></p></div>{faq(faqs[:2])}</div>')
    body += section('More questions', faq(faqs[2:]))
    body += learn(LEARN[0:1] + LEARN[3:4])
    return page('indices', 'Share Market Indices Today: Live NSE Indexes | Indiabulls Securities',
                'Live NSE indices: Nifty 50, Nifty IT, Nifty Pharma, Nifty PSU Bank and more. See last price, day change, open, high, low and previous close.',
                body, '/stock/market-movers', [faq_ld(faqs)])
