# Brief: adding pages to web-pages/ (frontend only)

Goal: every page of indiabullssecurities.com gets a finished page in the v8 design, light and dark, with all the live page's content, sections and functions kept (or improved), and conversion paths (open account, lead card, CTA band, sticky mobile CTA).
Scope is frontend only. No backend. Forms, search and calculators work in the browser with sample or fetched data and are tagged honestly (`tag()`, `.ds-note`).

## Read first
1. `../../DESIGN.md` (rules: sentence case, Indian number format, 14/600 values, 44px taps, one card radius 14, 6px bars, colour means change only, no nested cards, 40/64 section gap, honest data).
2. `../../design-system/design-system.css` (every `ds-` class). Reuse before inventing.
3. `shell.py` (page shell, `section feat_grid steps checks faq faq_ld band blogs table tabs chips fld tag lead_card hero trust learn`, `reg`, `L`), `menu.py` (menu links to every page), `data.py`.
4. Exemplars to imitate: `pages_b.py` (`ipo`, `indices`, `movers`), `pages_c.py` (detail pages with the sticky rail: `detail()`, `rail()`, `mobile_lead()`, `kv()`, `rng()`), `pages_a.py` (`sip`, `sip_card`).
5. `fetch_live.py` shows how live pages are read (curl the page, parse text lines and the Next.js `self.__next_f.push` flight data).

## How to add a page
- Create ONLY your own files: `pages_<yourmodule>.py`, `css/<yourmodule>.css` (appended to design-system.css by the build), `js/<yourmodule>.js` (copied to `assets/`; load per page with `page(..., scripts=('assets/<yourmodule>.js',))`).
- Do NOT edit `shell.py`, `build.py`, `menu.py`, `site.js`, `data.py`, `pages_a/b/c.py`, `../../design-system/design-system.css`, `../../DESIGN.md`. If you need a change there, work around it inside your own files, and list it in your final report.
- In your module, at import time: `reg('/live/path', 'file-name.html', fn, label='Search label', desc='short subtitle', group='Tools')`. `fn()` returns the full HTML from `page(slug, ...)`. The slug MUST equal the filename stem. Use `L('/other/path')` for every internal link (it points to the local file once that page is registered, otherwise to the live site). Group names for search: Stocks, Indices, IPOs, Mutual funds, Calculators, Tools, Pages, Company, Investors, Articles.
- Build: `cd source/web && python3 build.py`. (Several people build at the same time. If the build fails because of someone else's module, fix only yours and rerun.) Output: `../../web-pages/<file>.html`.
- The build only imports modules listed in `MODULES` in `build.py`: pages_blog, pages_calc, pages_corp, pages_inv, pages_prod, pages_tools. Use exactly your assigned module name(s).

## Content rules
- Fetch the live page(s) with `curl -s -A 'Mozilla/5.0' https://www.indiabullssecurities.com/<path>` and read ALL of it: every section, table, FAQ, link, number and disclaimer. Keep all real content. Rewrite for the design (short sentences, sentence case, no jargon), never drop a section. Where the live page is thin, add useful, accurate sections (FAQ, how it works, related links) from general knowledge, labelled as drafted where it states facts. No invented statistics, prices, rates or regulatory claims: if data is not on the live page, show an honest empty state or a `tag()` sample label.
- Every page: breadcrumb, one H1, hero or head, at least one conversion element (lead card, CTA band or both), FAQ where it fits (with `faq_ld` JSON-LD), related links, risk or regulatory disclaimer where money is involved. Use `window.IB` lead form (`lead_card`) and onboarding links as the other pages do. Keep Smart Basket out of everything.
- Data-driven families (many URLs with one layout): build the template as a function that takes ONE record, build real exemplar pages from fetched records, and keep the loop easy. If the family is small (under about 40 pages) or cheap to fetch, build every page.
- Functions: whatever the live page does (search, filters, sort, tabs, calculators, forms, accordions, downloads, copy buttons), the new page does too, working in the browser, keyboard accessible, with empty, error and success states. Forms validate on the client and show a success message (no network call; keep an `IB.leadEndpoint`-style hook only where the other pages do).

## Design rules that tests check
- Tokens only. No hex or rgb in inline styles. Both themes (`[data-theme=dark]`) must look right: check every page in both.
- One H1 (32px, 48px from 1025px), H2 via `section()`, section gap 40/64, card radius 14, buttons 44px, 12/14/16/18/24/32 type scale, tables inside `.ds-tw`, no sideways scroll at 320, 390, 768 and 1280.
- Unique element ids per page. Skip link and landmarks come from `page()`.
- New CSS goes only in your `css/<module>.css`, with `ds-` prefixed class names that cannot collide with others (e.g. prefix with your module: `.ds-art-`, `.ds-calc2-`, `.ds-inv-`).

## Test your pages (from the scratchpad folder, which has playwright-core)
```
cd /private/tmp/claude-502/s/677285023556/scratchpad && . ./env.sh
node check.js page-stem1,page-stem2          # overflow + JS errors, 390 and 1280, light and dark
node shot.js page-stem 1280 light 0 1500     # screenshot to shots/<page>-<w>-<theme>-<y>.png, then Read the PNG
node shot.js page-stem 390 dark 0 1700
node audit.js                                  # type, spacing, radius, header/footer consistency (edit its page list or pass stems)
```
You must LOOK at screenshots of each distinct template at 390 and 1280 in light and dark, and fix what is wrong, before you report. `check.js`/`audit.js` take a comma list of stems as the first argument.

## Final report (keep it short)
List: files created, every page built (path -> file), anything you could not do and why, any shared-file change you needed. Do not paste code.
