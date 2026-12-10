const { chromium } = require('playwright-core');
const base = 'file:///Users/sumit.bagewadi/Documents/pre-login%20web%20v1/Indiabulls-Stock-Page-FINAL/web-pages/';
const pages = ['index','pricing','calculators','sip-calculator','stock','derivative-trading','mutual-fund','ipo','market-movers','indices','mf-hdfc-aggressive-hybrid-fund','ipo-lalbaba-engineering-ltd','index-nifty-50'];
(async () => {
  const b = await chromium.launch({ executablePath: process.env.CHROME });
  const rows = [], hdr = {}, ftr = {};
  for (const w of [390, 1280]) for (const p of pages) {
    const pg = await (await b.newContext({ viewport: { width: w, height: 900 } })).newPage();
    await pg.goto(base + p + '.html'); await pg.waitForTimeout(250);
    const r = await pg.evaluate(() => {
      const cs = (e) => getComputedStyle(e), px = (v) => Math.round(parseFloat(v) * 10) / 10;
      const vis = (e) => e.offsetParent !== null && e.getBoundingClientRect().width > 0;
      const h1 = document.querySelector('h1'), h2 = [...document.querySelectorAll('main h2.ds-h2')], sec = [...document.querySelectorAll('main .ds-section')].filter(vis);
      const fs = new Set(); document.querySelectorAll('body *').forEach(e => { if (vis(e) && e.childNodes.length && [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) fs.add(px(cs(e).fontSize)); });
      const rad = new Set(); document.querySelectorAll('.ds-card,.ds-tw,.ds-band,.ds-acc').forEach(e => { if (vis(e)) rad.add(px(cs(e).borderTopLeftRadius)); });
      const small = []; document.querySelectorAll('main .ds-btn:not(.ds-btn-sm), main button, main summary, main input:not([type=range]):not([type=hidden]), .ds-tabs button, .ds-chips button').forEach(e => { if (vis(e) && !e.closest('.ds-ftr,[hidden]')) { const h = e.getBoundingClientRect().height; if (h < 43.5) small.push((e.className || e.tagName) + ':' + Math.round(h)); } });
      const gap = [...new Set(sec.slice(1).map(e => px(cs(e).marginTop)))];
      const inline = (document.body.innerHTML.match(/style="[^"]*(#[0-9a-fA-F]{3,8}|rgb\()/g) || []).length;
      return { h1: h1 ? px(cs(h1).fontSize) + '/' + cs(h1).fontWeight : '-', h2: [...new Set(h2.map(e => px(cs(e).fontSize) + '/' + cs(e).fontWeight))].join(','), gap: gap.join(','), rad: [...rad].join(','), fs: [...fs].sort((a, b) => a - b).join(','), font: cs(document.body).fontFamily.split(',')[0], small: [...new Set(small)].slice(0, 5), inline,
        hdr: document.querySelector('.ds-hdr').outerHTML.replace(/aria-current="[^"]*"|\sclass="([^"]*?)\bon\b([^"]*)"/g, '').replace(/\s+/g, ' '), ftr: document.querySelector('.ds-ftr').outerHTML.replace(/\s+/g, ' '), wrap: Math.round(document.querySelector('main .ds-wrap').getBoundingClientRect().width), h1n: document.querySelectorAll('h1').length };
    });
    rows.push([w, p, r]);
    if (w === 1280) { (hdr[r.hdr] = hdr[r.hdr] || []).push(p); (ftr[r.ftr] = ftr[r.ftr] || []).push(p); }
  }
  for (const w of [390, 1280]) { console.log('\n== ' + w); for (const [ww, p, r] of rows) if (ww === w) console.log(p.padEnd(32), 'h1', r.h1, '| h2', r.h2, '| gap', r.gap, '| rad', r.rad, '| fs', r.fs, '| h1s', r.h1n, '| inlineColors', r.inline, r.small.length ? '| SMALL ' + r.small.join(' ') : ''); }
  console.log('\nheader variants (ignoring active state):', Object.keys(hdr).length, '| footer variants:', Object.keys(ftr).length);
  if (Object.keys(hdr).length > 1) Object.values(hdr).forEach(v => console.log('  hdr group:', v.join(',')));
  if (Object.keys(ftr).length > 1) Object.values(ftr).forEach(v => console.log('  ftr group:', v.join(',')));
  await b.close();
})();
