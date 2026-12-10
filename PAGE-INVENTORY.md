# Page inventory: indiabullssecurities.com vs design status

Counted from the six public sitemaps on 09 Dec 2026. Unique URLs after removing duplicates: **11,672**.

| Sitemap | Unique URLs |
|---|---|
| Stocks (9,129 stock pages, 1 root, 28 stock A–Z lists, 20 ETF A–Z lists) | 9,178 |
| Mutual funds (1,437 schemes + hub) | 1,438 |
| IPOs (415 issues + hub) | 416 |
| Blogs (405 articles, /blog, 3 author pages) | 409 |
| Pages (static pages, calculators, investors, about) | 167 |
| Indices (68 indices + hub) | 69 |
| Shared between sitemaps (hubs counted once) | -5 |
| **Total** | **11,672** |

## Status

| Status | Pages or URLs | What it means |
|---|---:|---|
| Frontend templates and page families built | 573 | 568 generated `web-pages/` HTML files plus 5 Reliance `stock-page/` views. Includes article, calculator, company, investor, product and tool page families. |
| Live sitemap URL data loops remaining | Many record families | Schemes, IPOs, indices and stock/ETF records still need real data loops. The templates and local exemplars are complete. |

### Designed page families and remaining live-data work

| Group | Pages or URLs | Status |
|---|---:|---|
| Stocks | 9,129 stock pages, 1 root, 28 stock A–Z lists, 20 ETF A–Z lists | Template and frontend build complete |
| Mutual funds | 1,437 schemes + hub | Template and frontend build complete |
| IPOs | 415 issues + hub | Template and frontend build complete |
| Blogs | 405 articles, /blog, 3 author pages | Template and frontend build complete |
| Pages | Static pages, calculators, investors, about | Template and frontend build complete |
| Indices | 68 indices + hub | Template and frontend build complete |
| Reliance stock pages | 5 pages in `stock-page/` | Shared header, footer and theme migrated; legacy chart UI retained |

Smart Basket is left out on purpose. Pages linked from menus but missing from the sitemaps (MTF, Stock SIP, Bonds, Option chain, Charts for traders) are not counted.

Known gap: the 5 Reliance pages in `stock-page/` still use the legacy header and footer.
