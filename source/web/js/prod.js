/* pages_prod: list filters (search, chips, sort, show more), small calculators, market status. No dependencies. */
(function () {
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
  var fmt = function (n, d) { return n.toLocaleString('en-IN', { minimumFractionDigits: d || 0, maximumFractionDigits: d || 0 }); };
  var rs = function (n, d) { return (n < 0 ? '-' : '') + '₹' + fmt(Math.abs(n), d); };
  var num = function (el) { var v = parseFloat(String(el && el.value || '').replace(/[^0-9.]/g, '')); return isNaN(v) ? 0 : v; };
  var chip = function (g) { var b = $('[data-chips="' + g + '"] [aria-pressed="true"]'); return b ? b.dataset.v : null; };
  var out = function (root, k, v, cls) { var el = $('[data-out=' + k + ']', root); if (!el) return; el.textContent = v; if (cls !== undefined) { el.classList.remove('ds-pos', 'ds-neg'); if (cls) el.classList.add(cls); } };
  var words = function (n) { return n >= 1e7 ? fmt(n / 1e7, 2) + ' crore' : n >= 1e5 ? fmt(n / 1e5, 2) + ' lakh' : fmt(n); };

  /* ---------- list filter: [data-pf] with search, chip groups, sort, show more ---------- */
  $$('[data-pf]').forEach(function (root) {
    var id = root.dataset.pf, list = $('[data-pf-list]', root), q = $('[data-pf-q]', root), sel = $('[data-pf-sort]', root),
        more = $('[data-pf-more]', root), empty = $('[data-pf-empty]', root), cnt = $('[data-pf-n]', root), shown = 0;
    if (!list) return;
    var grouped = !!$('[data-pf-group]', list), limit = parseInt(list.dataset.limit || '0', 10), extra = 0;
    var items = function () { return $$('[data-pfi]', list); };
    var chipGroups = $$('[data-chips]', root).map(function (g) { return { g: g.dataset.chips, key: g.dataset.chips.split('-').slice(1).join('-') }; });
    var key = function (el, k) { var v = el.dataset[k] || ''; return /^\d+$/.test(v) ? parseInt(v, 10) : v; };
    var sorter = function () {
      if (!sel) return;
      var p = sel.value.split(':'), k = p[0], dir = p[1] === 'desc' ? -1 : 1;
      var cmp = function (a, b) { var x = key(a, k), y = key(b, k); return (x > y ? 1 : x < y ? -1 : 0) * dir; };
      if (grouped) {
        $$('[data-pf-group]', list).sort(function (a, b) { return cmp(a, b); }).forEach(function (g) { list.appendChild(g); });
      } else {
        var rows = items().sort(cmp); rows.forEach(function (r) { list.appendChild(r); });
      }
    };
    var apply = function () {
      var t = q ? q.value.trim().toLowerCase() : '', n = 0, vis = 0, cap = limit ? limit + extra : 1e9;
      items().forEach(function (el) {
        var ok = !t || (el.dataset.text || '').indexOf(t) > -1;
        chipGroups.forEach(function (cg) {
          if (!ok) return; var v = chip(cg.g); if (!v || v === 'all') return;
          ok = (el.dataset[cg.key] || '').split('|').indexOf(v) > -1;
        });
        if (ok) { n++; el.hidden = n > cap; if (n <= cap) vis++; } else el.hidden = true;
      });
      if (grouped) $$('[data-pf-group]', list).forEach(function (g) { g.hidden = !$$('[data-pfi]:not([hidden])', g).length; });
      if (cnt) cnt.textContent = n;
      if (empty) empty.hidden = n > 0;
      list.hidden = false; if (empty && n === 0) list.hidden = grouped;
      if (more) { more.hidden = !(limit && n > cap); more.textContent = 'Show more (' + (n - cap) + ' left)'; }
    };
    if (q) q.addEventListener('input', function () { extra = 0; apply(); });
    if (sel) sel.addEventListener('change', function () { sorter(); apply(); });
    if (more) more.addEventListener('click', function () { extra += limit; apply(); });
    document.addEventListener('chipchange', function (e) { if (e.detail.group.indexOf(id + '-') === 0) { extra = 0; apply(); } });
    sorter(); apply();
  });

  /* ---------- toggle: view more rows ---------- */
  $$('[data-prod-toggle]').forEach(function (b) {
    b.addEventListener('click', function () {
      var box = $('[data-more="' + b.dataset.prodToggle + '"]'), open = b.getAttribute('aria-expanded') !== 'true';
      $$('[data-extra]', box).forEach(function (r) { r.hidden = !open; });
      b.setAttribute('aria-expanded', open); b.textContent = open ? 'View less' : 'View more';
    });
  });

  /* ---------- equity: pay per order or plan ---------- */
  var ep = $('[data-pc=eqplan]');
  if (ep) {
    var calcE = function () {
      var o = num($('#eq-orders')), d = num($('#eq-days')), n = o * d, po = n * 11, sub = 500;
      out(ep, 'po', rs(po)); out(ep, 'sub', rs(sub)); out(ep, 'n', fmt(n));
      out(ep, 'best', po > sub ? 'Subscription plan' : po < sub ? 'Pay per order' : 'Same cost');
      var m = $('[data-out=msg]', ep);
      m.textContent = po > sub ? 'At this pace the plan costs ' + rs(po - sub) + ' less than paying ₹11 on every order.' : po < sub ? 'At this pace paying per order costs ' + rs(sub - po) + ' less than the plan.' : 'Both cost the same at this pace.';
    };
    document.addEventListener('ibchange', calcE); calcE();
  }

  /* ---------- currency: contract value ---------- */
  var cv = $('[data-pc=curval]');
  if (cv) {
    var SZ = { 'USD-INR': [1000, '$'], 'EUR-INR': [1000, '€'], 'GBP-INR': [1000, '£'], 'JPY-INR': [100000, '¥'] };
    var calcC = function () {
      var p = chip('cv-pair') || 'USD-INR', z = SZ[p], lots = Math.max(1, Math.round(num($('#cv-lots')))), rate = num($('#cv-rate')), units = lots * z[0];
      out(cv, 'size', z[1] + fmt(z[0])); out(cv, 'units', fmt(units) + ' ' + p.slice(0, 3));
      var m = $('[data-out=msg]', cv);
      if (rate > 0) { var v = units * rate; out(cv, 'val', rs(v)); out(cv, 'words', '₹' + words(v)); m.textContent = lots + ' lot' + (lots > 1 ? 's' : '') + ' of ' + p + ' at ₹' + fmt(rate, 4).replace(/0+$/, '').replace(/\.$/, '') + ' is worth ' + rs(v) + '.'; }
      else { out(cv, 'val', '–'); out(cv, 'words', '–'); m.textContent = 'Enter a rate to see the contract value.'; }
    };
    document.addEventListener('ibchange', calcC); $('#cv-rate').addEventListener('input', calcC);
    document.addEventListener('chipchange', function (e) { if (e.detail.group === 'cv-pair') calcC(); }); calcC();
  }

  /* ---------- commodity: margin range ---------- */
  var cm = $('[data-pc=cmmargin]');
  if (cm) { var calcM = function () { var v = num($('#cm-val')); out(cm, 'lo', rs(v * 0.05)); out(cm, 'hi', rs(v * 0.10)); }; document.addEventListener('ibchange', calcM); calcM(); }

  /* ---------- F&O: leverage illustration ---------- */
  var lv = $('[data-pc=folev]');
  if (lv) {
    var calcL = function () {
      var v = num($('#lv-val')), mp = Math.max(1, num($('#lv-mar'))), mv = num($('#lv-mv')), dir = chip('lv-dir') === 'down' ? -1 : 1;
      var mar = v * mp / 100, pl = v * mv / 100 * dir, ror = mar ? pl / mar * 100 : 0;
      out(lv, 'mar', rs(mar)); out(lv, 'pl', (pl > 0 ? '+' : '') + rs(pl), pl > 0 ? 'ds-pos' : pl < 0 ? 'ds-neg' : '');
      out(lv, 'ror', (ror > 0 ? '+' : '') + fmt(ror, 1) + '%', ror > 0 ? 'ds-pos' : ror < 0 ? 'ds-neg' : ''); out(lv, 'wipe', fmt(mp, 0) + '%');
      var m = $('[data-out=msg]', lv);
      m.textContent = (dir < 0 && Math.abs(pl) >= mar) ? 'A ' + fmt(mv, 0) + '% fall wipes out all of your margin. Losses can go beyond it, so you may have to add funds.' :
        'A ' + fmt(mv, 0) + '% move changes the contract value by ' + rs(Math.abs(pl)) + ', which is ' + fmt(Math.abs(ror), 1) + '% of the margin you put up.';
    };
    document.addEventListener('ibchange', calcL); document.addEventListener('chipchange', function (e) { if (e.detail.group === 'lv-dir') calcL(); }); calcL();
  }

  /* ---------- IB Algo: rule preview ---------- */
  var ar = $('[data-pc=algorule]');
  if (ar) {
    var TR = {
      time: [['the clock hits 9:30 AM', 'the clock hits 9:30 AM'], ['the clock hits 2:45 PM', 'the clock hits 2:45 PM'], ['15 minutes pass after the open', '15 minutes pass after the open']],
      indicator: [['the 20-day average crosses above the 50-day average', 'the 20-day average crosses above the 50-day average'], ['RSI falls below 30', 'RSI falls below 30'], ['price breaks the day’s high', 'price breaks the day’s high']],
      options: [['the index is near the day’s open at 9:30 AM', 'the index is near the day’s open at 9:30 AM'], ['implied volatility is above its recent average', 'implied volatility is above its recent average'], ['premium drops 30% from entry', 'premium drops 30% from entry']]
    };
    var T = $('#ar-trig'), A = $('#ar-act'), X = $('#ar-exit');
    var fill = function () { var t = chip('ar-type') || 'time'; T.innerHTML = TR[t].map(function (o) { return '<option value="' + o[0] + '">' + o[1].charAt(0).toUpperCase() + o[1].slice(1) + '</option>'; }).join(''); show(); };
    var show = function () { out(ar, 'rule', 'When ' + T.value + ', ' + A.value + '. Exit ' + X.value + '.'); };
    [T, A, X].forEach(function (s) { s.addEventListener('change', show); });
    document.addEventListener('chipchange', function (e) { if (e.detail.group === 'ar-type') fill(); }); fill();
  }

  /* ---------- currency: market status (IST) ---------- */
  var ist = function () {
    var p = new Intl.DateTimeFormat('en-GB', { timeZone: 'Asia/Kolkata', weekday: 'short', hour: '2-digit', minute: '2-digit', hour12: false }).formatToParts(new Date()), o = {};
    p.forEach(function (x) { o[x.type] = x.value; });
    return { day: o.weekday, min: (parseInt(o.hour, 10) % 24) * 60 + parseInt(o.minute, 10) };
  };
  var mins = function (s) { var p = s.split(':'); return parseInt(p[0], 10) * 60 + parseInt(p[1], 10); };
  var status = function () {
    var t = ist(), wk = !(t.day === 'Sat' || t.day === 'Sun');
    $$('[data-cur-status]').forEach(function (el) {
      var open = wk && t.min >= 540 && t.min < 1020;
      el.textContent = open ? 'Indian currency market is open now' : 'Indian currency market is closed now';
      el.classList.toggle('on', open);
    });
    $$('[data-sessions] tr[data-open]').forEach(function (r) {
      var a = mins(r.dataset.open), b = mins(r.dataset.close), open = wk && (a < b ? t.min >= a && t.min < b : t.min >= a || t.min < b), tg = $('.ds-prod-st', r);
      tg.textContent = !wk ? 'Weekend' : open ? 'Open' : 'Closed'; tg.classList.toggle('on', open);
    });
  };
  if ($('[data-cur-status]') || $('[data-sessions]')) { status(); setInterval(status, 30000); }
})();
