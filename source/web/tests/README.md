Playwright checks for `web-pages/`. Needs `npm i playwright-core` and a Chromium binary.
`. ./env.sh` sets `CHROME` (edit the path for your machine), then run `node check.js` (overflow and JS errors, 13 pages x 2 widths x 2 themes), `node interact.js` (forms, menus, search, tabs, calculators, detail pages) and `node audit.js` (type, spacing, radius, header and footer consistency).
Run `python3 ../build.py` first.
