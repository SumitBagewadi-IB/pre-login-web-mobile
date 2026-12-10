# Indiabulls Securities design guide

**Version:** v8.2, 09 Dec 2026. Ready for development.
**Scope:** the Reliance stock page (5 pages: Overview, Technicals, F&O, News, Events), the 10 marketing pages in `web-pages/` (section 13), and every future Indiabulls page or project.

| You need | Open |
|---|---|
| Rules and specs | this file |
| Stylesheet for new pages | `design-system/design-system.css` (tokens and every `ds-` component) |
| Live preview of every component, light and dark | `design-system/design-system.html` |
| The finished stock pages | `stock-page/index.html` |
| The finished marketing pages | `web-pages/index.html` (see section 13) |
| Page source and data | `source/build.py`, `source/raw/` |

**Precedence:** if this guide and a screen disagree, the guide wins. To change a rule, change it here first, add it to the change log (section 12), then update the stylesheet.

---

## 1. Principles

1. **Mobile first.** Design at 390px, then widen. The page never scrolls sideways. Wide tables, chip rows and tab bars scroll inside their own container.
2. **One style per component.** A card, chip, table, data point, button or link looks the same on every page. Reuse a component before adding a variant.
3. **Colour means change.** Green (`--pos`) and red (`--neg`) are only for changes: +/− values, change chips, buy/sell signals and the price tick flash. Prices, totals and plain values use `--tx`. Brand green (`--accent`) is for links, primary buttons, selected tabs and highlights.
4. **Never colour alone.** Signals also carry a symbol (▲ ▼ ▬) or a word.
5. **Quiet structure.** One 1px `--line` border, one card radius (14px) and one bar height (6px). No shadows on cards. A card never sits inside a card.
6. **Honest data.** Every data block shows when it was updated. Use skeletons while loading, never fake zeros. Only chart what has a real scale. Don't show a toggle for data you don't have (financials are yearly only).
7. **Reachable for everyone.** Tap targets are at least 44px; header controls are 40px. Text meets WCAG AA contrast in both themes. Every control shows a focus ring, and reduced motion is respected.

## 2. Tokens

### Colour

| Token | Light | Dark | Use |
|---|---|---|---|
| `--bg` / `--card` | #FFFFFF / #FFFFFF | #131316 / #131316 | page, card |
| `--elev` / `--surf` | #F5F7FA / #EEF2F6 | #131316 / #1D1D22 | raised areas, bar tracks |
| `--line` | #E9EDF2 | #26262B | **the only** border, divider and table line |
| `--tx` | #0B1D2E | #F4F4F6 | headings, values, primary text |
| `--tx2` | #2A4860 | #C6C6CD | body paragraphs, unselected tabs and chips |
| `--mut` | #566478 | #9494A0 | labels, notes, table headers, meta |
| `--accent` / `--accent-h` | #0B7A3B / #096231 | #17D061 / #22E06E | links, primary button (hover), selected tab |
| `--accent-ink` | #FFFFFF | #04150A | text on the primary button |
| `--pos` / `--neg` | #0B7A3B / #C0392B | #17D061 / #F2545B | **changes only** |
| `--pos-t` / `--neg-t` | #09672D / #A8271B | = `--pos` / `--neg` | text on tinted change chips (≥ 4.5:1) |
| `--trk` | #F6F6F6 | #27272A | chip track |
| `--chip-on` / `--chip-on-tx` | #FFFFFF / #27272A | #4A4A53 / #FFFFFF | selected chip: one subtle step above the track |
| `--chip-on-sh` | soft 2px shadow | 8% white inner ring + soft drop | selected chip depth |

A tinted chip is 12% of its colour on a transparent background, with text in `--pos-t`, `--neg-t` or `--mut`.

### Type

Font: Inter, then system-ui. Numbers always use tabular figures.

| Token | Mobile | Web (≥ 641px) | Use |
|---|---|---|---|
| `--fs-xs` | 12 | 12 | labels, notes, table headers, chips, change chips |
| `--fs-sm` | 14 | 14 | body, table cells, data values, **all buttons and links** |
| `--fs-md` | 16 | 16 | sub-headings (h3), card titles |
| `--fs-lg` | 18 | 22 | section headings (h2); Quick read values (18 at both widths) |
| `--fs-xl` | 24 | 24 | page title |
| `--fs-xxl` | 32 (price 28) | 36 | header price |

- **Allowed exceptions:** 11px for SVG chart axis text, 13px for web chips, 15px for web page tabs.
- **Line heights:** body 14/22, values 14/20, labels 12/16, notes 12/18, h3 16/24.
- **Headings:** 600 weight with −0.02em tracking.

### Space, shape and sizes

| Token | Value | Use |
|---|---|---|
| `--s1…--s7` | 4, 8, 12, 16, 24, 32, 48 | spacing scale |
| `--sp` | 40 mobile / 64 web | gap between page sections |
| `--pad` | 16 mobile / 20 web | card inset, and the inset of table and list rows |
| `--rad-card` / `--rad-tile` / `--rad-ctl` / `--rad-pill` | 14 / 10 / 8 / 999 | radii |
| `--bh` | 6 | every horizontal bar |
| `--tap` | 44 | minimum tap target |
| `--fs-hero` | 32 mobile / 48 web | marketing page title (h1) only |
| `--wrap` | 1200 | marketing page content width |
| `--cta-h` | 44 | primary button, card footer |
| `--ctl-sm` | 40 | header controls (search, theme, login), icon buttons |

### Breakpoints

| Range | Name | Notes |
|---|---|---|
| ≤ 640px | mobile | design here first |
| 641–1024px | tablet | |
| ≥ 1025px | web | sticky right rail (open-account card) |

Minor adjustments exist at 400, 760 and 900px. Don't add breakpoints without a reason.

## 3. Layout and spacing

- **Sections:** the first section heading sits 32px (mobile) or 40px (web) under the page tabs. After that, every section is exactly `--sp` apart: 40px mobile, 64px web.
- **No eyebrow labels** above section headings (the small uppercase labels were removed in v7.5; they had no SEO value).
- **Heading → first content:** 20px. **Heading → sub-description:** 6px. **Sub-heading (h3):** 24px above, 12px below.
- **Last block → "Updated …" note:** 14px.
- **Card inset** = `--pad` (16/20). Flush cards (tables, lists) have no padding, and their rows use the same inset, so content lines up across cards.
- **Inside a card:** label → value 2px; value → bar 8px; bar → table 8px. The bottom inset equals the top inset (no padding on the last row).

## 4. Writing rules

- **Sentence case everywhere:** "Market cap", "P/E ratio (TTM)", "Profit and loss", "Board meeting". Acronyms keep their capitals (AGM, EPS, ROE, NSE, OI). Uppercase is used only for footer headings.
- **Spacing and hyphens:** a space before a bracket ("EPS (TTM)"). Hyphenate compound adjectives ("52-week high", "3-year CAGR").
- **Buttons and links:** plain text ("Read more", "Show less", no ellipsis). Arrows are added in CSS (`→`), never typed.
- **Headings:** name the thing simply ("Mutual funds holding Reliance (8)", "Reliance futures"), with counts in brackets.
- **Numbers, Indian format:** ₹1,34,500.00, 2,10,01,200, ₹18,06,187 Cr. Units (Cr, L, ×) are small and muted after the number. Financial years are "FY25" everywhere.
- **Dates:** "04 Dec 2026, 1:24 PM IST".
- **Generated sentences use real counts,** never a hard-coded total.

## 5. Components

Classes are from `design-system.css`. The legacy class on the v7 pages is in brackets.

### 5.1 CTAs (buttons)

| Type | Class | Size | Text | Where |
|---|---|---|---|---|
| Primary | `.ds-btn .ds-btn-p` | **44px**, 16px side padding, 8px radius | 14/600 `--accent-ink` on `--accent` | Open a Demat account, Buy now (side card, sticky mobile bar) |
| Primary, full width | `+ .ds-btn-block` | 44px | 14/600 | inside cards on mobile |
| Small | `.ds-btn-sm` | **40px**, 14px padding (44px tap) | 14/600 | header Login / Sign up |
| Secondary | `.ds-btn .ds-btn-s` | 44px, 1px `--line` border | 14/600 `--tx` | secondary actions |
| Card footer | `.ds-foot` (`.seemore`) | 44px full width, 1px `--line` top border | 14/600 `--tx` + chevron | See more, Show all strikes: always **inside** the card, never a separate box |
| Icon button | `.ds-icon-btn` (`#top .icons`) | **40px** circle, 1px `--line` border (44px tap) | 18px icon | share, alert, save, theme |
| Sticky mobile bar | `.mob` | bar about 60px, button 44px and at least 128px wide | 14/600 | mobile only |

- **Hover:** primary darkens to `--accent-h`; secondary and icon buttons get a `--hv` tint.
- **Press:** scale .98.
- **Focus:** 2px `--accent` ring, 2px offset.

### 5.2 Links

| Type | Class | Spec |
|---|---|---|
| Inline (in running text) | `.ds-a` (`p.seo a`) | 14/400 `--accent`, underline on hover. Exempt from the 44px tap rule as an inline link (WCAG 2.5.8). |
| Action link | `.ds-link .ds-arrow` (`.evl`, `.rl`, `.more`) | 14/600 `--accent`, `→` from CSS, 44px tap. Examples: "View financials →", "Calculate your brokerage →", "Read more". |
| Link list | `.ds-links` (`.learn`, `.cmpl`) | Label ("Learn more:", "Also see:", "Compare:") 14/22 `--mut`, on its own line on mobile. Links 14/400 `--accent`, 30px rows with a 44px invisible tap area (44px on web). |

### 5.3 Tabs and chips

| Type | Class | Spec |
|---|---|---|
| Page tabs | `.ds-tabs` (`#tabs`) | Underline style. 14/500 `--tx2` (15px web); selected 600 `--accent` with a 2px accent underline over a 1px `--line` baseline. 48px tall (52 web), gap 14 (32 web). |
| In-card tabs | `.ds-tabs .ds-tabs-in` (`.aft`) | Same style, 44px, 14px, gap 16 (32 web). Example: Profit and loss / Balance sheet / Cash flow. |
| Chips | `.ds-chips` (`.seg`, `.tf`, `#shq`) | Track `--trk` plus a pill. Mobile: 28px pill in a 32px track, 12px. Web: 36px, 13px. Selected: `--chip-on` + `--chip-on-sh`, 600. 44px tap. |
| Filter row | `.ds-filter` | A chip row that filters a list and scrolls inside itself. Shows an empty-state note when nothing matches. |

**Tabs switch views; chips filter or pick a period.** Never use chips to switch content views.

### 5.4 Cards and data

| Component | Class | Spec |
|---|---|---|
| Card | `.ds-card` (+ `.ds-flush`) | 1px `--line`, 14px radius, `--card` background, `--pad` inset (or flush). Never nested. |
| Data point | `.ds-kv` (`.tdv-g`, `.fg2`, `.facts`, `.pr`, `.oi3`, `.fstats`, `.dpt`) | Label 12/500/16 `--mut`, 2px, value 14/600/20 `--tx`. 12px between rows. 2 columns on mobile, 3–5 on web. No row lines. |
| Value with sub-line | `.ds-val` (`.evr`, `.evm`, `.fut`, `.lgv`) | Value 14/600/20, 2px, sub-line 12/400/16 `--mut` ("3:00 PM / IST", "₹5.5 / per share"). |
| Stat strip | `.ds-stats` (`.dvs`) | 3 pairs. Labels may wrap to 2 lines on mobile; units muted. |
| Tiles | `.ds-tiles` / `.ds-tile` (`.rts`) | Returns: 3 per row mobile, 7 web. Growth (`.ds-tiles-4`): 2 mobile, 4 web. Values 14/600, coloured because they are changes. |
| Quick read card | (`.qr2 .qc`) | Minimal: label, value + period, one context line. See 5.6. |
| Bar | `.ds-bar` | Always 6px, rounded, `--surf` track. |
| Signal | `.ds-sig .up/.dn/.nt` (`em.sg`) | Colour + ▲ ▼ ▬ + the word. |
| Change chip | `.ds-chg .up/.dn/.nt` (`.chg`, `.shr em`) | 12/600 tinted pill with ▲/▼. 0.00% uses `.nt`, never blank. |
| Bullet list | `.ds-list` (`.take`, `.ins`) | 14/22 `--tx2`, 6px accent dot, 18px indent, 8px between items. |
| Row list | `.ds-row` + `.ds-date` `.ds-main` `.ds-end` (`.evd`) | Events and dividends. 52×52 date box, title 14/600, sub 12 muted, end value 14/600. |
| Expandable | `.ds-acc` (`details`) | The whole header row is the tap target, with a chevron or +/−. |
| Skeleton | `.ds-sk` | Shimmer while a value loads. |

### 5.5 Tables (`.ds-tw`; legacy `.ptbl`, `.chain`, `.dptbl`, `#opttbl`)

- **Header row:** 38px, 12/600 `--mut`, not uppercase. Sort buttons fit the row and use a 44px invisible tap area.
- **Labels:** first column or `th[scope=row]`, 14/400 `--tx`.
- **Numbers:** every number cell is **14/600**, tabular and right-aligned. Sub-lines (change %, dates) are 12/400.
- **Rows:** single-line rows are 37px. Two-line rows and rows with logos grow as needed. 1px `--line` dividers; **the last row has none**.
- **Outer cell padding:** equals `--pad` (16/20). Touching columns (a right-aligned number next to a left-aligned label) get at least 12px between them.
- **One table per card.** The card footer row ("See more") is inside the card.
- **Totals:** label 12 muted, value 600, 1px top border, no bottom padding.
- **Highlights:** in-the-money cells get a neutral 3% `--tx` tint, never green. Key rows (pivot P) use `--accent`.
- **Overflow:** tables wider than the screen scroll inside the wrapper, with soft edge shadows on mobile.
- **Market depth only (`.ds-dense`):** prices, quantities and totals are 12/600, because it is a dense 4-column grid. In-cell quantity bars are inset 4px and never wider than the cell.
- **Interactive table (All financials):** rows are 44px because they are tappable. Group labels ("Liabilities") are 12/600 muted. Trend mini-bars are neutral grey with the selected year in accent; negative values are not red.

### 5.6 Quick read card (Fundamentals)

Minimal by design, because this data is not always available. All three cards are identical in structure and height:

1. **Label:** 12/500 `--mut` ("P/E ratio", "Dividend yield", "Debt to equity").
2. **Value:** 18/600 `--tx`, with a small 12/400 muted period ("TTM", "FY25"). 4px below the label.
3. **Context line:** one short line, 14/20 `--tx2`, 8px below the value. Comparison or basis only: "25% above industry (15.10)", "₹5.5 per share", "Consolidated".

- **No charts, tags or long sentences.**
- **Missing data:** the value shows "–" and the line reads "Not available yet". A missing context line stays empty, so card heights still match.
- **Layout:** 1 column on mobile, 3 on web, equal height.

## 6. Page patterns

- **Header:** logo, navigation (web), search, theme and Login / Sign up. All controls in this row are 40px. Top navigation is never replaced by tabs.
- **Price:** `--tx` at rest. A 0.9s green or red tick flash on a price change is allowed. The day change beside it ("-1.00 (0.07%)") is **plain coloured text, 14/500, 8px from the price**, with no pill or triangle; the sign carries the direction. Tinted change chips are for lists and rows, not the hero.
- **Chart:** line with a dotted area fill fading from 50% to 0. Axis text 11px at 65% opacity. Labels never clipped; hover never moves the page; OHLC goes in the tooltip.
- **Market depth:** Buy/Sell orders as data points, a 6px split bar, then the dense bid/ask table with in-cell bars and totals. The top and bottom insets are equal.
- **Fundamentals:** a flat data-point grid (2 columns mobile, 5 web), then the minimal Quick read cards (1 column mobile, 3 web).
- **Financial performance:** yearly only (no Quarterly/Yearly toggle). Chart, then Growth (`<h3>` + 4 tiles), then All financials (an expandable card with in-card tabs, an FY stepper and the interactive table).
- **Shareholding:** quarter chips, a donut, then rows (label, 6px bar, value, change chip). Every row has a chip, including 0.00%.
- **Technicals:** the summary equals oscillators plus moving averages for the chosen timeframe. Meter cards show the verdict, a split bar, a 12px legend and 37px rows. Indicator names are in sentence case.
- **F&O:** open interest, Reliance futures, option chain and top options, each spaced like a section (40/64).
- **Events:** filter chips, grouped by year (newest first), an "Upcoming" tag on future dates and an empty state for empty filters.
- **Tab switching:** the header, price, chart and tabs stay still; only the content below crossfades (view transitions in Chrome/Edge 126+ and Safari 18.2+).
- **Web sidebar (≥ 1025px):** a sticky open-account card. No stats card (it would duplicate Fundamentals).

## 7. Interaction and motion

- Hover only inside `@media (hover:hover)`. Borders and text colours never jump on hover.
- Focus: a 2px `--accent` ring with a 2px offset on every control. A field inside a container shows the ring on the container.
- Press: scale .94–.98. Cards that can't be clicked don't react.
- Timing: 150ms for hover, ≤ 500ms for entrances, easing `--ease` = cubic-bezier(.22,1,.36,1). Turn motion off under `prefers-reduced-motion`.

## 8. Accessibility acceptance criteria

- [ ] Text contrast ≥ 4.5:1 (≥ 3:1 for 24px+ or bold 18.66px+) in light **and** dark.
- [ ] Tap targets ≥ 44px. Header controls are 40px. Inline text links are exempt.
- [ ] Every control shows a visible focus ring. Tab order follows reading order.
- [ ] Tables have a `<caption>` (it can be visually hidden) and `scope` on header cells.
- [ ] Charts have `role="img"` and an `aria-label` with the values.
- [ ] Decorative images use `alt=""`.
- [ ] Signals are never shown by colour alone.
- [ ] No sideways page scroll at 320, 390, 768 or 1280px.

## 9. Developer handoff

### Folder

```
Indiabulls-Stock-Page-FINAL/
├── README.md              start here
├── DESIGN.md              this guide
├── design-system/
│   ├── design-system.css  tokens + ds- components (link this on new pages)
│   └── design-system.html live preview, light/dark toggle
├── stock-page/            built site: 5 HTML pages + assets/app.css, assets/app.js
├── web-pages/             built site: 10 marketing pages + assets/design-system.css, assets/site.js
└── source/
    ├── build.py           generates stock-page/ (HTML, CSS, JS) from the data
    ├── css_prune.py       trims overridden CSS after each build (cascade-safe)
    ├── template-base.html base page template read by build.py
    ├── web/               build.py, shell.py, data.py, pages_a.py, pages_b.py, site.js for web-pages/
    └── raw/               data: fin.json, candles.json, peers, extra.json (sample events/news/funds)
```

### Build

```
cd Indiabulls-Stock-Page-FINAL/source
python3 build.py        # writes ../stock-page/ and runs css_prune.py
```

Then open `stock-page/index.html` in a browser.

The marketing pages build separately:

```
cd Indiabulls-Stock-Page-FINAL/source/web
python3 build.py        # writes ../../web-pages/ (10 pages + assets)
```

Then open `web-pages/index.html`.

### Theme

Set `data-theme="light"` or `data-theme="dark"` on `<html>`. The pages pick the theme from the system setting and remember the user's choice.

### Definition of done for any change

1. The change follows this guide (or the guide was updated first).
2. Checked at 390px and 1280px, light and dark: type sizes within the scale, contrast passes, no sideways scroll, focus rings visible, and no script errors when clicking through every control.
3. Screenshots reviewed for every area that changed.
4. The change log below is updated.

## 10. Known debt (before production)

- **Legacy CSS on the v7 pages.**
  - `app.css` is about 190 KB (about 34 KB gzipped) with many `!important` overrides.
  - New work must use `design-system.css` only.
  - Migrate the v7 pages section by section to `ds-` classes, deleting old rules, and re-run the checks after each section.
- **Sample data.** Events, news and mutual-fund data in `source/raw/extra.json` are samples. Connect real feeds.
- **Real-browser pass.** Test in Chrome and Safari on desktop and phone: hover states, the price tick-flash fade, tab-switch scroll and view transitions. Automated headless checks can't see these.

## 11. Exceptions (deliberate)

- Header price (32/36) and page title (24) are larger than the data scale.
- Marketing page title is 32 (mobile) / 48 (web), `--fs-hero`. Use it on the h1 only.
- Calculator and estimator results use 24/30 (`.ds-big`).
- Footer column headings are uppercase 12/600.
- Quick read values are 18px. The shareholding donut centre is 18/22.
- Market depth numbers are 12/600.
- Header controls are 40px.

## 12. Change log

- **v8.3 (10 Dec 2026):** complete frontend template rebuild: 568 generated pages in `web-pages/` across blogs and 405 articles, calculators and variants, company and legal pages, investor relations, product pages, screeners and A–Z directories. Shared module registry and per-family CSS/JS partials added. The 5 Reliance stock views in `stock-page/` use the shared header, footer and theme; sticky offsets were verified. Automated overflow and JS checks cover phone and desktop widths in light and dark themes.
- **v8.2 (09 Dec 2026):** three detail-page templates added to `web-pages/`: mutual fund scheme (`mf-hdfc-aggressive-hybrid-fund.html`), IPO (`ipo-lalbaba-engineering-ltd.html`) and index (`index-nifty-50.html`). Each is built from one real record (`source/raw/web/*.json`, fetched by `source/web/fetch_live.py`) so a generator can loop over every scheme, IPO and index. New CSS section 13: `.ds-detail` (main column plus 360px sticky open-account rail from 1025px), `.ds-rail`, `.ds-only-m`, `.ds-tags`, `.ds-quote`, `.ds-hd2`, `.ds-rng`, `.ds-rows`, `.ds-lines`, `.ds-prc`. `.ds-co small` is now 12px (was 11.67px from the browser default). Consistency audit added (see section 13).
- **v8.1 (09 Dec 2026):** header on all 10 marketing pages gets search (⌘K / Ctrl K, grouped results, keyboard navigation) and dropdown navigation (Products, Markets, Calculators, Learn, More; accordion on mobile). Menu structure follows an audit of the live site (section 13). New component CSS in `design-system.css` section 12.
- **v8.0 (09 Dec 2026):** 10 marketing pages (`web-pages/`) built on the system: Home, Pricing, Calculators hub, SIP calculator, Equity, F&O, Mutual funds, IPO, Market movers, Indices. New components in `design-system.css` section 11 (header, hero, lead card, trust strip, feature cards, steps, CTA band, FAQ, calculator controls, index tiles, company cell, sticky CTA, footer). New tokens `--fs-hero`, `--wrap`. Spec in section 13.
- **v7.10 (08 Dec 2026):** Quick read cards made minimal and identical (label, 18/600 value + period, one context line), with a fallback for missing data. Charts and tags removed because the data is not always available.
- **v7.9 (08 Dec 2026):**
  - CTA scale: primary 44px, header 40px, card footer 44px, all at 14/600. Sticky mobile "Buy now" is at least 128px wide.
  - Links and icon buttons synced to the CTA scale: all action links have a 44px tap area, inline links are accent, icon buttons are 40px.
  - Final folder structure; design-system files rewritten for development.
  - Header price change lightened to plain coloured text (was a tinted pill with a triangle).
- **v7.7:** market depth card insets balanced; heading → content 20px everywhere.
- **v7.6:** subtle selected chip in dark mode (`--chip-on` tokens); market depth numbers 12/600.
- **v7.5:**
  - Eyebrow labels removed; sections exactly 40/64 apart.
  - F&O spacing fixed.
  - Financials yearly only.
  - Growth tiles added.
  - All financials uses underline tabs and the table rule.
- **v7.4:** eyebrows grey and 11px (later removed in v7.5).
- **v7.3:** one data-point spec (12px label, 2px, 14/600 value, 12px rows) across every label/value pair.
- **v7.2:**
  - No nested cards.
  - One table rule (38px header, 37px rows, 16/20 inset, numbers 600, last row without a line).
  - Card footers inside the card.
- **v7.1:** final audit fixes (sentence case, "52-week", neutral 0.00% chip, price at rest in `--tx`, and more).
- **v7 (07 Dec 2026):** the `ds-` design system, one card style, contrast tokens, event types and filter, CSS pruning.
- **v5:** Indiabulls colours, the base for v7.

## 13. Marketing pages (v8.0)

Ten pre-login pages rebuilt on the same system: **Home, Pricing, Calculators hub, SIP calculator, Equity, F&O, Mutual funds, IPO, Market movers, Indices.** Source: `source/web/` (`build.py` writes `web-pages/`). They use `design-system.css` only (no legacy CSS).

### Page recipe (conversion-first)

1. **Header** (sticky): logo, navigation, theme, Login, **Open account** (primary, always visible).
2. **Hero:** h1, one-line promise, 3–4 proof points, and the **lead card** (mobile number + Get started) beside it on web, under it on mobile. Pages with no product to sell (Calculators hub, Market movers, Indices) swap the lead card for a "Today's read" or "Most used" card and carry their CTA lower down.
3. **Trust strip:** 4 numbers from the live site (9 lakh+ customers, ₹11 flat, 14% MTF, ₹0 opening), then the SEBI/NSE/BSE/MCX line.
4. **Proof of value:** something the visitor can *use* before signing up: an estimator (Pricing, Home), a calculator (SIP, Mutual funds), a payoff chart (F&O), a live list (IPO, Movers, Indices).
5. **Product sections:** feature cards, steps, comparison tables.
6. **FAQ** (also emitted as `FAQPage` JSON-LD), **articles**, **Learn tabs** (internal links).
7. **CTA band** (accent background, one primary + one secondary button), then the footer with the regulatory block.
8. **Sticky mobile CTA:** appears after the first scroll, and hides whenever the lead card, hero buttons, CTA band or footer is on screen, so there is never a double CTA.

### Header, navigation and search (v8.1)

**Navigation** (source: `source/web/menu.py`). Products (Invest, Trade, Platforms and tools, plus an Open account card), Markets (Live markets, Funds and lists, Research, plus an IPO card), Calculators (Invest and save, Trade, Plan loans and tax), Pricing (plain link), Learn, More (Company, Investors, Help).

- Desktop (from 1025px): full-width panels under the header, opened by hover (90ms in, 160ms out), click or keyboard. One panel at a time; Esc, outside click and focus leaving the header close it. The current section is marked with `aria-current` and accent text.
- Mobile: a menu button opens an accordion (one section per dropdown), then Login and Switch theme. The header theme button is hidden below 641px because the menu carries it.
- Panels are flat: 1px `--line` borders, no shadow. Each link is 44px tall; a one-line description appears where it helps the choice.

**Search** (`.ds-sh`, index in `assets/search-index.js`, built from `data.py` and `menu.py`).
- Inline in the header from 1280px (220px wide, kbd hint); below that an icon button opens a full-width bar under the header.
- Results are grouped (Stocks, Indices, IPOs, Calculators, Pages, Articles), ranked by title match, up to 12. An empty box shows Popular suggestions. No match shows a message plus Popular.
- Keyboard: ⌘K or Ctrl K focuses it, Up/Down moves (`aria-activedescendant`), Enter opens, Esc clears then closes.
- **The stock index holds only the 10 stocks captured from the live site.** Connect the stock search feed before launch; every other group is complete for the pages built.

**Site audit (167 URLs in the live pages sitemap, 09 Dec 2026)** and what the menu does about it:
- 95 URLs (57%) are calculators, mostly bank-specific SIP/FD/RD/PPF variants. The menu lists the 17 that matter and links "All 25 calculators".
- 27 URLs are regulatory investor pages. They sit under More > Investors instead of being buried in the footer.
- Three product pairs duplicate each other: `/stock` and `/equity-trading`, `/f&o` and `/derivative-trading`, `/currency` and `/currency-trading`. The menu uses one of each. **Recommendation:** pick one canonical URL per pair and redirect the other, or the pages compete in search.
- Stock SIP, MTF, Bonds, Option chain, Option analytics, F&O analytics and the platform pages are linked from the homepage but are not in the sitemap. They are in the menu. **Smart Basket is deliberately left out of every page, menu, footer and search entry for now** (no SEO or sitemap work on it yet). **Recommendation:** add them to the sitemap.
- "Contact Us" in the live footer is a PDF, and there is no platforms page or market holidays page. **Recommendation:** add a real Contact page (the menu points to Support meanwhile).

### Lead capture

- Field: `+91` prefix, 10 digits starting 6–9. Paste of `+91…` or a leading `0` is normalised. Errors are inline, in words, with the field outlined (never colour alone).
- On submit the page goes to the onboarding URL with `utm_source=prelogin&utm_medium=<page>`. **The mobile number is never put in the URL.**
- To capture the lead server-side, set `IB.leadEndpoint` (in the page head, `shell.py`). The page POSTs `{mobile, page, ts}` as JSON, then redirects. It is empty by default.
- Consent line under the form links to Terms and Privacy.

### New components (section 11 of `design-system.css`)

| Component | Class | Spec |
|---|---|---|
| Page width | `.ds-wrap` | 1200 max, `--pad` side inset |
| Header | `.ds-hdr` `.ds-nav` `.ds-nb` `.ds-dd` `.ds-mi` `.ds-menu` `.ds-macc` | 64px, sticky; dropdown nav from 1025px, accordion menu below |
| Search | `.ds-sh` `.ds-spanel` `.ds-sbox` `.ds-smenu` `.ds-so` | 40px field, 44px result rows; inline from 1280px |
| Breadcrumb | `.ds-crumb` | 12/16 muted, 44px tap area |
| Hero | `.ds-hero` `.ds-hero-g` `.ds-h1` `.ds-checks` | two columns from 1025px |
| Lead card | `.ds-lead` `.ds-in` `.ds-msg` `.ds-fine` | 44px field, 44px button |
| Trust strip | `.ds-trust` `.ds-reg` | 2 columns mobile, 4 web; values 18/600 |
| Feature card | `.ds-feat` (+ `.ds-ico` `.ds-go`) | `ds-card` with icon, 16/600 title, 14/22 text; an `<a>` gets a hover tint |
| Grids | `.ds-grid-2/3/4` | 1 column mobile, 2 tablet, 3–4 web; every track is `minmax(0,1fr)` |
| Steps | `.ds-steps` | numbered cards, `--n` sets the columns |
| CTA band | `.ds-band` `.ds-btn-i` `.ds-btn-o` | accent background, `--accent-ink` text |
| FAQ | `.ds-faq` + `.ds-acc` | whole row taps; + / − indicator; 2 columns on web |
| Calculator | `.ds-calc` `.ds-fld` `.ds-fh` `.ds-range` `.ds-split` `.ds-leg` `.ds-chart` | slider + number field pairs, 44px tap; result bar is 6px |
| Index tile | `.ds-idx` inside `.ds-scroll` | name, value, change chip |
| Company cell | `.ds-co` | 32px logo (falls back to initials) + name + ticker |
| Tag | `.ds-tag` | "Sample" marker for non-live data |
| Sticky CTA | `.ds-mob` | mobile only |
| Footer | `.ds-ftr` `.ds-fcols` `.ds-legal` | link columns, social icon buttons, regulatory text, collapsible "Attention investors" |

Rules that apply to every table: wide tables scroll inside `.ds-tw`; on phones secondary columns are hidden with `.hm` (the details move into the row's sub-line); company names wrap.

### Detail pages (v8.2)

One record in, one page out. Order of sections is fixed so users learn it once.

| Page | Head | Main column | Rail (desktop) / in-flow card (mobile) |
|---|---|---|---|
| Mutual fund scheme | Breadcrumb, H1, tags (category, plan, risk, rating, rank), NAV | Fund snapshot, Returns (vs category in pp), Pros and cons, Plan a SIP (pre-set near the 5-year return), Top holdings, About the fund, Fund manager, Similar funds, CTA band, FAQ, risk disclaimer | Open-account lead card (`.ds-rail`, sticky at top 88px) |
| IPO | Breadcrumb, H1 "<name> IPO", tags (category, status from dates, ISIN), price band | IPO details, Schedule, Application size by category, About, Financials (Consolidated / Standalone tabs), Strengths, Key risks (accordion), Subscription status, More IPOs, CTA band, FAQ, disclaimer | Same |
| Index | Breadcrumb, H1, tags (symbol, exchange), level and change | Price summary (day and 52-week range bars), Where it stands (worked-out distances), Invest in the index, Other indices, CTA band, FAQ, disclaimer | Same |

Rules:
- The rail form shows from 1025px. Below that, the same card sits in the main column after the first data section (`.ds-only-m`). Exactly one lead card is visible at any width (tested). Field ids use a `uid` (`<page>-rail`, `<page>-m`) so ids stay unique.
- Never fake data the source does not publish. Fund NAV history, index chart and IPO subscription figures are client-rendered on the live site, so they are left out. The IPO page shows an empty state until subscription opens. GMP is not shown.
- Worked-out numbers (profit margin, revenue growth, distance from 52-week high) say so in the note under them.
- The live IPO "Highlights" text is copied from another issue, so it is not used. The About text comes from the data blob.
- Every number comes from the record. Titles, descriptions and FAQ answers are built from the same record.

### Consistency audit

`source/web/tests/audit.js` (Playwright) checks all 13 pages at 390 and 1280: one H1 at 32 (48 from 1025px), H2 18 (22), section gap 40 (64), card radius 14, identical footer, identical header (only `aria-current` differs), no inline colours, no sideways scroll, no JS errors. Chip height 28/36 and input height 40 are visual sizes inside 44px hit areas. Font sizes outside the 12/14/16/18/24/32 scale are limited to: 11px SVG chart axis text, 13px web chips, 15px web tabs, 22px and 48px desktop headings. Known gap: the 5 `stock-page/` Reliance pages still use the legacy header and footer (`app.css`, `app.js`).

### Content rules for these pages

- **Real over invented:** figures come from indiabullssecurities.com (pricing, charges, IPO list, indices, gainers). Anything else is tagged **Sample** (`.ds-tag`). Dates say "Snapshot, 09 Dec 2026".
- **IPO status is computed from the issue dates** in the browser, so it never goes stale. Lot size, GMP and subscription data are not shown because the source does not provide them.
- **No toggle without data:** the BSE view and Global indices are not shown (their data was not available).
- **Risk text stays visible:** F&O, MTF, mutual fund and IPO pages carry a risk line. The footer carries the SEBI/AMFI disclosures.
- **Drafted copy needs compliance review.** The live FAQ answers did not extract for most questions. Only six answers are from the live site (first question on Home, Pricing, Equity, F&O, Mutual funds and IPO; Equity's account-opening answer included). Every other FAQ answer, the glossary definitions, the "Today's read" cards and the section lead-ins were written for these pages from the page facts and general market rules. Have compliance review them before launch.
