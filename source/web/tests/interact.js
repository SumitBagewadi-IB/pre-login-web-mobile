const { chromium } = require('playwright-core');
const base = 'file:///Users/sumit.bagewadi/Documents/pre-login%20web%20v1/Indiabulls-Stock-Page-FINAL/web-pages/';
let fails = 0; const ok = (c, m) => { console.log((c ? 'PASS ' : 'FAIL ') + m); if (!c) fails++; };
(async () => {
  const b = await chromium.launch({ executablePath: process.env.CHROME });
  const open = async (p, w = 1280) => { const pg = await (await b.newContext({ viewport: { width: w, height: 900 } })).newPage(); const errs = []; pg.on('pageerror', e => errs.push(e.message)); await pg.goto(base + p + '.html'); await pg.waitForTimeout(250); pg.errs = errs; return pg; };

  // lead form
  let pg = await open('index');
  await pg.click('form[data-lead] button[type=submit]');
  ok((await pg.textContent('#msg-index')).includes('Enter your mobile'), 'lead: empty submit shows prompt');
  await pg.fill('#mob-index', '12345abc67890');
  ok((await pg.inputValue('#mob-index')) === '1234567890', 'lead: strips non-digits, caps at 10');
  await pg.fill('#mob-index', '+91 98765 43210'); ok((await pg.inputValue('#mob-index')) === '9876543210', 'lead: pasted +91 number normalises');
  await pg.fill('#mob-index', '09876543210'); ok((await pg.inputValue('#mob-index')) === '9876543210', 'lead: pasted leading-0 number normalises');
  await pg.fill('#mob-index', '12345abc67890');
  await pg.click('form[data-lead] button[type=submit]');
  ok((await pg.textContent('#msg-index')).includes('valid 10-digit'), 'lead: invalid number (starts with 1) rejected');
  ok(await pg.$eval('#mob-index', e => e.closest('.ds-in').classList.contains('err')), 'lead: error state on field');
  await pg.fill('#mob-index', '9876543210');
  await pg.evaluate(() => { window.__nav = null; });
  const [req] = await Promise.all([pg.waitForRequest(r => r.url().includes('stocks-onboarding'), { timeout: 3000 }).catch(() => null), pg.click('form[data-lead] button[type=submit]')]);
  ok(!!req && req.url().includes('utm_medium=index') && !req.url().includes('9876543210'), 'lead: valid number redirects to onboarding, number not leaked in URL');

  // theme toggle persists
  pg = await open('index');
  const t0 = await pg.getAttribute('html', 'data-theme'); await pg.click('.ds-themebtn');
  const t1 = await pg.getAttribute('html', 'data-theme'); ok(t0 !== t1, `theme: toggles (${t0} -> ${t1})`);
  await pg.reload(); ok((await pg.getAttribute('html', 'data-theme')) === t1, 'theme: persists after reload');

  // sticky bar on mobile
  pg = await open('index', 390);
  ok(!(await pg.$eval('#mob', e => e.classList.contains('on'))), 'sticky: hidden at top');
  await pg.evaluate(() => document.querySelector('#offerings').scrollIntoView()); await pg.waitForTimeout(400);
  ok(await pg.$eval('#mob', e => e.classList.contains('on')), 'sticky: shows after scrolling past lead card');
  await pg.evaluate(() => document.querySelector('.ds-band').scrollIntoView()); await pg.waitForTimeout(400);
  ok(!(await pg.$eval('#mob', e => e.classList.contains('on'))), 'sticky: hides when the CTA band is in view');

  // mobile menu
  await pg.click('#menubtn'); ok(!(await pg.$eval('#menu', e => e.hidden)), 'menu: opens on mobile');
  await pg.click('#menu details:nth-of-type(1) summary'); ok(await pg.$eval('#menu details:nth-of-type(1)', e => e.open) && (await pg.$$eval('#menu details:nth-of-type(1) a', a => a.length)) > 15, 'menu: Products accordion expands with all links');
  ok((await pg.isVisible('#menu [data-theme-toggle]')), 'menu: theme toggle available on mobile');
  ok((await pg.evaluate(() => document.documentElement.scrollWidth - innerWidth)) <= 0, 'menu: open menu causes no sideways scroll');

  // home estimator
  pg = await open('index'); await pg.fill('#hm-orders', '50'); await pg.waitForTimeout(100);
  ok((await pg.textContent('#hm-brk')) === '₹550', 'home: 50 orders -> ₹550 max brokerage');

  // tabs keyboard
  await pg.focus('[data-tabs=tools] [aria-selected=true]'); await pg.keyboard.press('ArrowRight');
  ok(await pg.$eval('#tools-p1', e => !e.hidden) && await pg.$eval('#tools-p0', e => e.hidden), 'tabs: ArrowRight switches panel');

  // pricing estimator
  pg = await open('pricing');
  ok((await pg.textContent('[data-out=total]')) === '₹250.52', 'pricing: delivery default total ₹250.52');
  await pg.click('[data-chips=brk-seg] [data-v=options]'); await pg.fill('#brk-buy', '100'); await pg.fill('#brk-sell', '120'); await pg.fill('#brk-qty', '75'); await pg.waitForTimeout(100);
  const brk = await pg.textContent('[data-out=brokerage]'), stt = await pg.textContent('[data-out=stt]');
  ok(brk === '₹22.00', `pricing: options brokerage flat ₹11 per side (${brk})`);
  ok(stt === '₹13.50', `pricing: options STT 0.15% on sell premium 9000 = 13.50 (${stt})`);
  await pg.click('[data-chips=brk-seg] [data-v=futures]'); await pg.click('[data-chips=brk-ex] [data-v=bse]'); await pg.waitForTimeout(100);
  ok((await pg.textContent('[data-out=txn]')) === '₹0.00', 'pricing: futures BSE txn charge 0%');

  // SIP
  pg = await open('sip-calculator');
  ok((await pg.textContent('[data-out=tot2]')) === '₹11,61,695', 'sip: default total ₹11,61,695');
  await pg.click('[data-mode=lump]'); await pg.waitForTimeout(100);
  ok((await pg.textContent('[data-out=tot2]')) === '₹3,10,585', 'lump sum: ₹1,00,000 @12% 10y = ₹3,10,585');
  await pg.fill('#sip-yrs', '20'); await pg.waitForTimeout(100);
  ok((await pg.$$eval('#sip-table tbody tr', r => r.length)) === 20, 'sip: year-wise table has 20 rows after changing period');
  await pg.fill('#sip-amt', '999999999'); await pg.press('#sip-amt', 'Tab');
  ok((await pg.inputValue('#sip-amt')) === '1,00,00,000', 'sip: amount clamps to max on blur');

  // payoff
  pg = await open('derivative-trading');
  ok((await pg.textContent('[data-out=be]')) === '₹26,150.00', 'payoff: long call breakeven 26,150');
  await pg.click('[data-chips=po-type] [data-v=put]'); await pg.click('[data-chips=po-side] [data-v=sell]'); await pg.waitForTimeout(100);
  ok((await pg.textContent('[data-out=maxl]')) === '₹19,38,750' && (await pg.textContent('[data-out=maxp]')) === '₹11,250', 'payoff: short put max profit=premium, max loss=(K-prem)*qty');
  ok((await pg.textContent('[data-out=pl]')) === 'received', 'payoff: label flips to received');

  // calculators hub
  pg = await open('calculators');
  ok((await pg.textContent('#calc-n')) === '25', 'hub: 25 calculators');
  await pg.click('[data-chips=calc-cat] [data-v=Loans]'); ok((await pg.textContent('#calc-n')) === '4', 'hub: Loans filter -> 4');
  await pg.click('[data-chips=calc-cat] [data-v=all]'); await pg.fill('#calc-q', 'sip'); ok((await pg.textContent('#calc-n')) === '4', 'hub: search "sip" -> 4 (SIP, Step-up SIP, Retirement, Goal planning)');
  await pg.fill('#calc-q', 'zzzz'); ok(!(await pg.$eval('#calc-empty', e => e.hidden)), 'hub: empty state shows');

  // indices
  pg = await open('indices'); await pg.click('[data-chips=idx-cat] [data-v=Sectoral]');
  ok((await pg.textContent('#idx-n')) === '4' && (await pg.$$eval('#idx-table tbody tr:not([hidden])', r => r.length)) === 4, 'indices: Sectoral -> 4 rows');

  // ipo
  pg = await open('ipo');
  const cnt = await pg.$$eval('[data-chips=ipo-st] button', b => b.map(x => x.textContent).join(','));
  ok(/Open \(7\)/.test(cnt) && /Upcoming \(3\)/.test(cnt), `ipo: counts computed from dates (${cnt})`);
  await pg.click('[data-chips=ipo-st] [data-v=listed]'); ok(!(await pg.$eval('#ipo-empty', e => e.hidden)), 'ipo: empty state on Listed');
  await pg.click('[data-chips=ipo-st] [data-v=upcoming]'); await pg.click('[data-chips=ipo-cat] [data-v=SME]');
  ok((await pg.$$eval('#ipo-table tbody tr:not([hidden])', r => r.length)) === 0, 'ipo: Upcoming + SME -> none (all upcoming are mainboard)');

  // movers
  pg = await open('market-movers'); await pg.click('#mv-t1');
  ok(await pg.$eval('#mv-p1', e => !e.hidden) && (await pg.textContent('#mv-p1')).includes('Sample'), 'movers: Losers tab opens and is tagged Sample');
  // desktop dropdowns
  pg = await open('index');
  await pg.click('.ds-nb >> text=Products'); ok(await pg.$eval('#dd0', e => !e.hidden), 'dropdown: Products opens on click');
  ok((await pg.$$eval('#dd0 a.ds-mi', a => a.length)) === 20, 'dropdown: Products has 20 links (7 invest + 6 trade + 7 tools)');
  await pg.click('.ds-nb >> text=Markets'); ok(await pg.$eval('#dd0', e => e.hidden) && await pg.$eval('#dd1', e => !e.hidden), 'dropdown: opening Markets closes Products');
  await pg.keyboard.press('Escape'); ok(await pg.$eval('#dd1', e => e.hidden), 'dropdown: Esc closes');
  await pg.mouse.move(700, 300); await pg.waitForTimeout(100); await pg.hover('.ds-nb >> text=Calculators'); await pg.waitForTimeout(250);
  ok(await pg.$eval('#dd2', e => !e.hidden), 'dropdown: opens on hover');
  await pg.mouse.click(300, 600); ok(await pg.$eval('#dd2', e => e.hidden), 'dropdown: closes on outside click');
  ok((await pg.$$eval('.ds-nl', a => a.map(x => x.textContent)))[0] === 'Pricing', 'nav: Pricing is a plain link');
  pg = await open('pricing'); ok(await pg.$eval('.ds-nl', e => e.getAttribute('aria-current') === 'page'), 'nav: Pricing marked current on Pricing page');
  pg = await open('ipo'); ok(await pg.$eval('.ds-nb', e => e.hasAttribute('aria-current')), 'nav: Products marked current on IPO page');

  // search (inline at 1280)
  pg = await open('index');
  ok(await pg.isVisible('#q') && !(await pg.isVisible('#sbtn')), 'search: inline box visible at 1280, icon hidden');
  await pg.keyboard.press('Control+k'); ok(await pg.evaluate(() => document.activeElement.id === 'q'), 'search: Ctrl+K focuses the box');
  ok((await pg.$$eval('#sm .ds-so', a => a.length)) === 6, 'search: empty query shows 6 popular suggestions');
  await pg.fill('#q', 'tcs'); ok((await pg.textContent('#sm .ds-so b')) === 'Tata Consultancy Services Ltd', 'search: "tcs" finds Tata Consultancy Services first');
  await pg.fill('#q', 'sip calc'); ok((await pg.textContent('#sm .ds-so b')) === 'SIP calculator', 'search: "sip calc" ranks SIP calculator first');
  await pg.fill('#q', 'nifty'); ok((await pg.$$eval('#sm .ds-sg', a => a.map(x => x.textContent))).includes('Indices'), 'search: "nifty" returns an Indices group');
  await pg.fill('#q', 'zzzzqq'); ok((await pg.textContent('#sm')).includes('No results'), 'search: no-result message shown');
  await pg.fill('#q', 'ipo'); await pg.keyboard.press('ArrowDown'); await pg.keyboard.press('ArrowDown');
  ok((await pg.$$eval('#sm .ds-so', a => a.filter(x => x.getAttribute('aria-selected') === 'true').length)) === 1 && !!(await pg.getAttribute('#q', 'aria-activedescendant')), 'search: arrow keys move selection and set aria-activedescendant');
  await pg.fill('#q', 'sip calculator'); await Promise.all([pg.waitForURL(/sip-calculator\.html/), pg.keyboard.press('Enter')]); ok(true, 'search: Enter opens the top result (local SIP calculator page)');
  // search (icon mode at 1100 and mobile)
  for (const w of [1100, 390]) { pg = await open('index', w);
    ok(!(await pg.isVisible('#q')) && await pg.isVisible('#sbtn'), `search: icon button at ${w}, box hidden`);
    await pg.click('#sbtn'); ok(await pg.isVisible('#q'), `search: icon opens the search bar at ${w}`);
    await pg.fill('#q', 'calculator'); ok((await pg.$$eval('#sm .ds-so', a => a.length)) >= 2, `search: results at ${w}`);
    const ov = await pg.evaluate(() => document.documentElement.scrollWidth - innerWidth); ok(ov <= 0, `search: no sideways scroll at ${w} (${ov})`);
    await pg.keyboard.press('Escape'); await pg.keyboard.press('Escape'); ok(!(await pg.isVisible('#q')), `search: Esc closes at ${w}`); }


  // ---- detail pages
  const DET = ['mf-hdfc-aggressive-hybrid-fund', 'ipo-lalbaba-engineering-ltd', 'index-nifty-50'];
  for (const p of DET) {
    for (const w of [1280, 390]) {
      pg = await open(p, w);
      const vis = await pg.evaluate(() => [...document.querySelectorAll('[data-lead-card]')].filter(e => e.offsetParent !== null).length);
      ok(vis === 1, `${p} @${w}: exactly one visible lead card (${vis})`);
      const ids = await pg.evaluate(() => { const a = [...document.querySelectorAll('[id]')].map(e => e.id); return a.length - new Set(a).size; });
      ok(ids === 0, `${p} @${w}: no duplicate ids (${ids})`);
      ok(await pg.evaluate(() => !!document.querySelector('script[type="application/ld+json"]')), `${p}: JSON-LD present`);
      if (w === 1280) {
        const sticky = await pg.evaluate(() => getComputedStyle(document.querySelector('.ds-rail')).position);
        ok(sticky === 'sticky', `${p}: rail is sticky on desktop`);
        const y0 = await pg.evaluate(() => document.querySelector('.ds-rail').getBoundingClientRect().top);
        await pg.evaluate(() => scrollBy(0, 900)); await pg.waitForTimeout(100);
        const y1 = await pg.evaluate(() => document.querySelector('.ds-rail').getBoundingClientRect().top);
        ok(y1 > 0 && y1 < 120 && y1 !== y0, `${p}: rail stays in view while scrolling (${Math.round(y1)})`);
        const fit = await pg.evaluate(() => { const r = document.querySelector('.ds-rail .ds-btn').getBoundingClientRect(), c = document.querySelector('.ds-rail .ds-card').getBoundingClientRect(); return r.right <= c.right; });
        ok(fit, `${p}: rail button fits inside card`);
      }
      const form = w === 1280 ? '.ds-rail form[data-lead]' : '.ds-only-m form[data-lead]';
      const id = await pg.$eval(form + ' input[name=mobile]', e => e.id);
      await pg.fill('#' + id, '9876543210');
      const [req] = await Promise.all([pg.waitForRequest(r => r.url().includes('stocks-onboarding'), { timeout: 3000 }).catch(() => null), pg.click(form + ' button[type=submit]')]);
      ok(!!req && /utm_medium=(mf|ipo|index)-/.test(req.url()) && !req.url().includes('9876543210'), `${p} @${w}: lead redirects with utm_medium, no number in URL`);
    }
  }
  pg = await open(DET[1]);
  ok(/Opens|Open|Closed/.test(await pg.textContent('#ipo-status')), 'ipo detail: status chip computed from dates (' + (await pg.textContent('#ipo-status')) + ')');
  await pg.click('#fin-t1'); ok(await pg.isVisible('#fin-p1') && !(await pg.isVisible('#fin-p0')), 'ipo detail: Standalone tab switches financials');
  await pg.click('.ds-faq details:nth-of-type(1) summary'); ok(await pg.$eval('.ds-faq details', e => e.open), 'ipo detail: risk accordion opens');
  pg = await open(DET[0]);
  const tv0 = await pg.textContent('[data-out=tot2]'); await pg.fill('#sip-rate', '12'); await pg.keyboard.press('Tab'); await pg.waitForTimeout(100);
  ok(tv0 !== (await pg.textContent('[data-out=tot2]')) && (await pg.inputValue('#sip-rate')) === '12', 'mf scheme: SIP planner recalculates when rate changes');
  ok((await pg.$$eval('.ds-tw tbody tr', a => a.length)) >= 10, 'mf scheme: holdings table rendered');

  for (const p of ['index','pricing','calculators','sip-calculator','stock','derivative-trading','mutual-fund','ipo','market-movers','indices'].concat(DET)) { const x = await open(p); if (x.errs.length) { ok(false, p + ' js errors ' + x.errs); } }
  console.log(fails ? `\n${fails} FAILED` : '\nALL PASSED');
  await b.close();
})();
