const { chromium } = require('playwright-core');
const base = 'file:///Users/sumit.bagewadi/Documents/pre-login%20web%20v1/Indiabulls-Stock-Page-FINAL/web-pages/';
// usage: node shot.js page width theme [y] [height] [selectorToScrollTo]
(async () => {
  const [p, w, theme, y, h, sel, act] = process.argv.slice(2);
  const b = await chromium.launch({ executablePath: process.env.CHROME });
  const ctx = await b.newContext({ viewport: { width: +w, height: 900 }, colorScheme: theme, deviceScaleFactor: 1 });
  const pg = await ctx.newPage();
  await pg.goto(base + p + '.html'); await pg.waitForTimeout(500);
  if (act) await pg.evaluate(act);
  let top = +y || 0;
  if (sel && sel !== '-') top = await pg.evaluate(s => document.querySelector(s).getBoundingClientRect().top + scrollY - 80, sel);
  await pg.screenshot({ path: `shots/${p}-${w}-${theme}-${Math.round(top)}.png`, fullPage: true, clip: { x: 0, y: top, width: +w, height: +h || 1100 } });
  console.log(`shots/${p}-${w}-${theme}-${Math.round(top)}.png`);
  await b.close();
})();
