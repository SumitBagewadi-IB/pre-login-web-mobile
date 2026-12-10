# Indiabulls stock page and marketing pages (v8.0)

The finished Reliance Industries stock page, 10 revamped marketing pages and the Indiabulls design system, ready for development.

## Start here

| To | Open |
|---|---|
| See the pages | `stock-page/index.html` (Overview). The other tabs are `technicals.html`, `fno.html`, `news.html` and `events.html`. |
| See the complete frontend | `web-pages/` (568 generated HTML pages, including blogs, calculators, company, investor, products and tools) |
| See the 13 detail and marketing exemplars | `web-pages/index.html` (Home). Others: `pricing.html`, `calculators.html`, `sip-calculator.html`, `stock.html`, `derivative-trading.html`, `mutual-fund.html`, `ipo.html`, `market-movers.html`, `indices.html`. Detail templates: `mf-hdfc-aggressive-hybrid-fund.html`, `ipo-lalbaba-engineering-ltd.html`, `index-nifty-50.html`. |
| See every component, light and dark | `design-system/design-system.html` |
| Read the rules and specs | `DESIGN.md` |
| Build a new page | Link `design-system/design-system.css` and follow `DESIGN.md` |

## Folder

| Path | What it is |
|---|---|
| `DESIGN.md` | Design guide: principles, tokens, components, page patterns, accessibility criteria, handoff notes, change log |
| `design-system/design-system.css` | Tokens (light and dark) and every `ds-` component |
| `design-system/design-system.html` | Live preview of the design system |
| `stock-page/` | Built site: 5 Reliance pages with the shared v8 header, footer and theme, plus the legacy stock data UI and chart |
| `web-pages/` | Built site: 568 generated HTML pages, `assets/design-system.css`, `assets/site.js`, search index and page-family assets |
| `source/web/` | Generates `web-pages/`: `build.py`, `boot.py`, `shell.py`, `menu.py`, `data.py`, pages modules for hubs/detail/blog/calculator/company/investor/product/tool families, CSS/JS partials and live fetch scripts |
| `source/build.py` | Generates everything in `stock-page/` from the data |
| `source/css_prune.py` | Runs after each build and removes overridden CSS (cascade-safe) |
| `source/template-base.html` | Base page template read by `build.py` |
| `source/raw/` | Data: financials, candles, peers. `extra.json` holds sample events, news and funds. |

## Rebuild

```
cd source
python3 build.py
```

This writes `../stock-page/`. Open `stock-page/index.html` to check the result.

Marketing pages:

```
cd source/web
python3 build.py
```

This writes `../../web-pages/`. Open `web-pages/index.html`.

## Before production

- **Complete frontend rebuild:** 568 HTML pages are generated across blogs and articles, calculators and variants, company and legal pages, investor relations, products, screeners and A–Z directories. Run the full cross-page Playwright checks after any module or shared CSS change.
- **Marketing pages:** connect the stock search feed, connect the lead form (`IB.leadEndpoint`), replace snapshot and sample tabs with live feeds, and have compliance review drafted FAQ and compliance copy.
- **Detail pages:** loop the fund, IPO and index templates over real feeds, and replace exemplar-only records and fallback states.
- **Reliance pages:** the 5 legacy `stock-page/` pages now use the shared header and footer. Recheck real chart data, search, theme, tabs and sticky offsets after any shared header change.

Older versions (v1 to v7), build backups, superseded docs and reference material are in `../archive/`.

## Development and deployment

- **Build:** `npm run build`
- **Local Worker preview:** `npm run dev`
- **Deploy to Cloudflare:** `npm run deploy`
- The Worker serves the generated static files in `web-pages/`. `wrangler.toml` contains the Worker name and assets binding.

Cloudflare deployment requires `npx wrangler login` once for the Cloudflare account, followed by `npm run deploy`.
