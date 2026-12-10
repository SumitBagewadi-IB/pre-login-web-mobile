const { chromium } = require('playwright-core');
const fs = require('fs');
const exe = process.env.CHROME;
const base = 'file:///Users/sumit.bagewadi/Documents/pre-login%20web%20v1/Indiabulls-Stock-Page-FINAL/web-pages/';
const pages = ['index','pricing','calculators','sip-calculator','stock','derivative-trading','mutual-fund','ipo','market-movers','indices','mf-hdfc-aggressive-hybrid-fund','ipo-lalbaba-engineering-ltd','index-nifty-50'];
const only = process.argv[2] ? process.argv[2].split(',') : pages;
const shots = process.argv[3] === 'shots';
(async () => {
  const b = await chromium.launch({ executablePath: exe, args: ['--no-sandbox'] });
  fs.mkdirSync('shots', { recursive: true });
  for (const p of only) for (const [w, h] of [[390, 844], [1280, 900]]) for (const theme of ['light', 'dark']) {
    const ctx = await b.newContext({ viewport: { width: w, height: h }, colorScheme: theme });
    const pg = await ctx.newPage();
    const errs = [];
    pg.on('pageerror', e => errs.push('PAGEERR ' + e.message));
    pg.on('console', m => { if (m.type() === 'error' && !/ERR_|Failed to load resource/.test(m.text())) errs.push('CONSOLE ' + m.text()); });
    await pg.goto(base + p + '.html', { waitUntil: 'domcontentloaded' });
    await pg.waitForTimeout(400);
    const info = await pg.evaluate(() => {
      const de = document.documentElement; const over = de.scrollWidth - innerWidth;
      const wide = []; document.querySelectorAll('body *').forEach(e => { const r = e.getBoundingClientRect(); if (r.right > innerWidth + 1 && r.width > 0 && !e.closest('.ds-tw,.ds-scroll,.ds-tabs,.ds-filter,.ds-chips,[hidden]') && getComputedStyle(e).position !== 'fixed' && !e.closest('.ds-skip,.ds-sr')) wide.push(e.tagName + '.' + e.className + ' ' + Math.round(r.right)); });
      return { theme: de.getAttribute('data-theme'), over, wide: wide.slice(0, 4), h1: (document.querySelector('h1') || {}).textContent };
    });
    console.log(p.padEnd(20), w, theme.padEnd(5), 'theme=' + info.theme, 'overflow=' + info.over, info.wide.length ? 'WIDE ' + info.wide.join(' | ') : '', errs.length ? errs.join(' ;; ') : 'no-errors');
    if (shots && theme === (process.argv[4] || 'light')) await pg.screenshot({ path: `shots/${p}-${w}-${theme}.png`, fullPage: true });
    await ctx.close();
  }
  await b.close();
})();
