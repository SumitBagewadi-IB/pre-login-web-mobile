/* Indiabulls v8 marketing pages: theme, menu, tabs, chips, lead form, sticky CTA and calculators. No dependencies. */
(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
  var IB = window.IB || {};
  var fmt = function (n, d) { return n.toLocaleString('en-IN', { minimumFractionDigits: d || 0, maximumFractionDigits: d || 0 }); };
  var rs = function (n, d) { return (n < 0 ? '-' : '') + '₹' + fmt(Math.abs(n), d); };
  var compact = function (n) { return n >= 1e7 ? (n / 1e7).toFixed(n >= 1e8 ? 0 : 1).replace('.0', '') + ' Cr' : n >= 1e5 ? (n / 1e5).toFixed(n >= 1e6 ? 0 : 1).replace('.0', '') + ' L' : n >= 1e3 ? Math.round(n / 1e3) + 'k' : String(Math.round(n)); };
  var NS = 'http://www.w3.org/2000/svg';

  /* ---------- theme ---------- */
  var ICON = {
    moon: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4 8 8 0 1 0 20 14.5z"/></svg>',
    sun: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.5 1.5M17.5 17.5 19 19M5 19l1.5-1.5M17.5 6.5 19 5"/></svg>'
  };
  var root = document.documentElement, tbs = $$('[data-theme-toggle]');
  function setTheme(t, save) {
    root.setAttribute('data-theme', t);
    if (save) { try { localStorage.setItem('ib-theme', t); } catch (e) {} }
    tbs.forEach(function (tb) {
      var lab = 'Switch to ' + (t === 'dark' ? 'light' : 'dark') + ' theme'; tb.setAttribute('aria-label', lab);
      if (tb.classList.contains('ds-icon-btn')) tb.innerHTML = ICON[t === 'dark' ? 'sun' : 'moon']; else $('span', tb).textContent = lab;
    });
    document.dispatchEvent(new Event('ibtheme'));
  }
  setTheme(root.getAttribute('data-theme') || 'light', false);
  tbs.forEach(function (tb) { tb.addEventListener('click', function () { setTheme(root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark', true); }); });

  /* ---------- header: mobile menu, dropdowns, search ---------- */
  var hdr = $('.ds-hdr'), mb = $('#menubtn'), mn = $('#menu');
  if (mb && mn) mb.addEventListener('click', function () { var open = mn.hidden; mn.hidden = !open; mb.setAttribute('aria-expanded', open); if (open) closeSearch(); });

  var nbs = $$('.ds-nb'), hoverTimer;
  function closeDD(except) {
    nbs.forEach(function (b) { if (b === except) return; b.setAttribute('aria-expanded', 'false'); var d = document.getElementById(b.getAttribute('aria-controls')); if (d) d.hidden = true; });
  }
  function openDD(b) { closeDD(b); closeSearch(); b.setAttribute('aria-expanded', 'true'); document.getElementById(b.getAttribute('aria-controls')).hidden = false; }
  var canHover = window.matchMedia('(hover:hover) and (min-width:1025px)');
  nbs.forEach(function (b) {
    b.addEventListener('click', function () { b.getAttribute('aria-expanded') === 'true' ? closeDD() : openDD(b); });
    var item = b.parentElement;
    item.addEventListener('mouseenter', function () { if (!canHover.matches) return; clearTimeout(hoverTimer); hoverTimer = setTimeout(function () { openDD(b); }, 90); });
  });
  if (hdr) hdr.addEventListener('mouseleave', function () { if (!canHover.matches) return; clearTimeout(hoverTimer); hoverTimer = setTimeout(function () { closeDD(); }, 160); });
  if (hdr) hdr.addEventListener('mouseenter', function () { clearTimeout(hoverTimer); });
  document.addEventListener('click', function (e) { if (!e.target.closest('.ds-ni')) closeDD(); if (!e.target.closest('#sh')) closeSearch(); });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') {
      var openB = nbs.filter(function (b) { return b.getAttribute('aria-expanded') === 'true'; })[0];
      if (openB) { closeDD(); openB.focus(); }
    }
  });
  if (hdr) hdr.addEventListener('focusout', function (e) { if (e.relatedTarget && !hdr.contains(e.relatedTarget)) { closeDD(); } });

  /* ---------- search ---------- */
  var sq = $('#q'), sm = $('#sm'), sp = $('#sp'), sbtn = $('#sbtn'), sel = -1, shown = [];
  var ORDER = ['Stocks', 'Indices', 'IPOs', 'Mutual funds', 'Calculators', 'Tools', 'Pages', 'Company', 'Investors', 'Articles'];
  var POPULAR = ['Nifty 50', 'SIP calculator', 'IPO', 'Brokerage calculator', 'Market movers', 'Pricing'];
  var mac = /Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent);
  var kbd = $('#kbd'); if (kbd && !mac) kbd.textContent = 'Ctrl K';
  var norm = function (s) { return String(s || '').toLowerCase(); };
  function score(it, toks) {
    var t = norm(it.t), k = norm(it.k), s = norm(it.s), total = 0;
    for (var i = 0; i < toks.length; i++) {
      var q = toks[i], v = 0;
      if (t === q) v = 100; else if (t.indexOf(q) === 0) v = 80; else if (t.indexOf(' ' + q) > -1) v = 60; else if (t.indexOf(q) > -1) v = 40; else if (k.indexOf(q) > -1) v = 30; else if (s.indexOf(q) > -1) v = 15;
      if (!v) return 0; total += v;
    }
    return total;
  }
  function esc(x) { return String(x).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function render(q) {
    var idx = window.IB_INDEX || [], toks = norm(q).split(/\s+/).filter(Boolean), groups = {}, out = '', n = 0;
    shown = [];
    if (toks.length) {
      idx.forEach(function (it) { var s = score(it, toks); if (s) (groups[it.g] = groups[it.g] || []).push({ it: it, s: s }); });
      ORDER.forEach(function (g) {
        var l = (groups[g] || []).sort(function (a, b) { return b.s - a.s; }).slice(0, g === 'Articles' ? 3 : 4); if (!l.length || n >= 12) return;
        out += '<div class="ds-sg" role="presentation">' + g + '</div>';
        l.forEach(function (x) { out += opt(x.it); n++; });
      });
      if (!n) out = '<p class="ds-sn">No results for “' + esc(q) + '”. Try a stock name, an IPO, a calculator or a topic.</p>';
    }
    if (!n) {
      var pop = POPULAR.map(function (p) { return idx.filter(function (it) { return it.t === p; })[0]; }).filter(Boolean);
      out += '<div class="ds-sg" role="presentation">Popular</div>' + pop.map(opt).join('');
    }
    sm.innerHTML = out; sel = -1;
    function opt(it) { var i = shown.length; shown.push(it); return '<a class="ds-so" role="option" id="so' + i + '" aria-selected="false" href="' + esc(it.u) + '"><b>' + esc(it.t) + '</b><small>' + esc(it.s || it.g) + '</small></a>'; }
  }
  function setSel(i) {
    var os = $$('.ds-so', sm); if (!os.length) return;
    sel = (i + os.length) % os.length; os.forEach(function (o, k) { o.setAttribute('aria-selected', k === sel); });
    sq.setAttribute('aria-activedescendant', os[sel].id); os[sel].scrollIntoView({ block: 'nearest' });
  }
  function openSearch(focus) {
    closeDD(); if (mn && !mn.hidden) { mn.hidden = true; mb.setAttribute('aria-expanded', 'false'); }
    sp.classList.add('on'); sbtn.setAttribute('aria-expanded', 'true'); sm.hidden = false; sq.setAttribute('aria-expanded', 'true'); render(sq.value); if (focus) sq.focus();
  }
  function closeSearch() { if (!sq) return; sm.hidden = true; sq.setAttribute('aria-expanded', 'false'); sq.removeAttribute('aria-activedescendant'); sp.classList.remove('on'); sbtn.setAttribute('aria-expanded', 'false'); }
  if (sq) {
    sbtn.addEventListener('click', function () { sp.classList.contains('on') ? closeSearch() : openSearch(true); });
    sq.addEventListener('focus', function () { if (sm.hidden) openSearch(false); });
    sq.addEventListener('input', function () { sm.hidden = false; sq.setAttribute('aria-expanded', 'true'); render(sq.value); });
    sq.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowDown') { e.preventDefault(); setSel(sel + 1); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); setSel(sel - 1); }
      else if (e.key === 'Enter') { var os = $$('.ds-so', sm), t = os[sel < 0 ? 0 : sel]; if (t) { e.preventDefault(); location.href = t.href; } }
      else if (e.key === 'Escape') { if (sq.value) { sq.value = ''; render(''); } else { closeSearch(); sq.blur(); if (sbtn.offsetParent) sbtn.focus(); } }
    });
    document.addEventListener('keydown', function (e) { if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); openSearch(true); sq.select(); } });
  }

  /* ---------- tabs ---------- */
  $$('[data-tabs]').forEach(function (tl) {
    var btns = $$('[role=tab]', tl);
    function select(b) {
      btns.forEach(function (x) {
        var on = x === b; x.setAttribute('aria-selected', on); x.tabIndex = on ? 0 : -1;
        var p = x.getAttribute('aria-controls'), el = p && document.getElementById(p); if (el) el.hidden = !on;
      });
    }
    tl.addEventListener('click', function (e) { var b = e.target.closest('[role=tab]'); if (b) select(b); });
    tl.addEventListener('keydown', function (e) {
      var i = btns.indexOf(document.activeElement); if (i < 0) return;
      var n = e.key === 'ArrowRight' ? i + 1 : e.key === 'ArrowLeft' ? i - 1 : e.key === 'Home' ? 0 : e.key === 'End' ? btns.length - 1 : -1;
      if (n < 0) return; e.preventDefault(); n = (n + btns.length) % btns.length; btns[n].focus(); btns[n].click();
    });
  });

  /* ---------- chips (filters) ---------- */
  function chipValue(g) { var b = $('[data-chips="' + g + '"] [aria-pressed="true"]'); return b ? b.dataset.v : null; }
  function chipSet(g, v) {
    $$('[data-chips="' + g + '"] button').forEach(function (b) { var on = b.dataset.v === v; b.setAttribute('aria-pressed', on); b.classList.toggle('on', on); });
  }
  $$('[data-chips]').forEach(function (grp) {
    grp.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      chipSet(grp.dataset.chips, b.dataset.v);
      document.dispatchEvent(new CustomEvent('chipchange', { detail: { group: grp.dataset.chips, value: b.dataset.v } }));
    });
  });

  /* ---------- lead form ---------- */
  $$('form[data-lead]').forEach(function (f) {
    var inp = f.elements.mobile, box = inp.closest('.ds-in'), msg = $('.ds-msg', f), btn = $('button[type=submit]', f);
    inp.addEventListener('input', function () { var d = inp.value.replace(/\D/g, ''); if (d.length > 10 && d.slice(0, 2) === '91') d = d.slice(2); if (d.length > 10 && d.charAt(0) === '0') d = d.slice(1); inp.value = d.slice(0, 10); box.classList.remove('err'); msg.textContent = ''; msg.classList.remove('ok'); });
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var v = inp.value;
      if (!/^[6-9]\d{9}$/.test(v)) {
        box.classList.add('err'); inp.focus();
        msg.textContent = v ? 'Enter a valid 10-digit mobile number that starts with 6, 7, 8 or 9.' : 'Enter your mobile number to get started.';
        return;
      }
      btn.disabled = true; msg.classList.add('ok'); msg.textContent = 'Thanks. Taking you to account opening.';
      var go = function () { location.href = (IB.onboard || '#') + '?utm_source=prelogin&utm_medium=' + encodeURIComponent(IB.page || ''); };
      if (IB.leadEndpoint) {
        fetch(IB.leadEndpoint, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ mobile: v, page: IB.page, ts: new Date().toISOString() }) }).catch(function () {}).then(go);
      } else go();
    });
  });

  /* ---------- sticky mobile CTA: shows only when no other CTA is on screen ---------- */
  var mob = $('#mob');
  if (mob && 'IntersectionObserver' in window) {
    var seen = new Set(), tgt = $$('[data-lead-card], .ds-hero .ds-actions, .ds-band, .ds-ftr');
    var upd = function () {
      var on = !seen.size && window.scrollY > 300;
      mob.classList.toggle('on', on); mob.setAttribute('aria-hidden', !on); var a = $('a', mob); if (a) a.tabIndex = on ? 0 : -1;
    };
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { e.isIntersecting ? seen.add(e.target) : seen.delete(e.target); }); upd(); });
    tgt.forEach(function (t) { io.observe(t); });
    window.addEventListener('scroll', upd, { passive: true });
  }

  /* ---------- broken logos fall back to initials ---------- */
  document.addEventListener('error', function (e) {
    var t = e.target; if (t.tagName === 'IMG' && t.dataset.ini) { var d = document.createElement('div'); d.className = 'lg'; d.textContent = t.dataset.ini; t.replaceWith(d); }
  }, true);

  /* ---------- slider + number pairs ---------- */
  function num(el) { var v = parseFloat(String(el.value).replace(/[^0-9.]/g, '')); return isNaN(v) ? 0 : v; }
  function show(inp, v, rg) { inp.value = parseFloat(rg.max) >= 1000 ? fmt(v) : String(v); }
  function bindPairs(scope) {
    $$('.ds-range[data-for]', scope).forEach(function (rg) {
      var inp = document.getElementById(rg.dataset.for); if (!inp || inp.dataset.bound) return; inp.dataset.bound = 1;
      show(inp, parseFloat(rg.value), rg);
      rg.addEventListener('input', function () { show(inp, parseFloat(rg.value), rg); inp.dispatchEvent(new Event('ibchange', { bubbles: true })); });
      inp.addEventListener('input', function () { var v = num(inp); if (v >= rg.min && v <= rg.max) rg.value = v; inp.dispatchEvent(new Event('ibchange', { bubbles: true })); });
      inp.addEventListener('blur', function () { var v = Math.min(Math.max(num(inp), +rg.min), +rg.max); rg.value = v; show(inp, v, rg); inp.dispatchEvent(new Event('ibchange', { bubbles: true })); });
    });
  }
  bindPairs(document);
  var val = function (id) { return num(document.getElementById(id)); };

  /* ---------- home: orders a month ---------- */
  var hm = $('#hm-orders');
  if (hm) { var hmr = function () { $('#hm-brk').textContent = rs(Math.round(val('hm-orders') * 11)); }; document.addEventListener('ibchange', hmr); hmr(); }

  /* ---------- brokerage estimator ---------- */
  var brk = $('[data-calc=brk]');
  if (brk) {
    var R = {
      delivery: { stt: [0.1, 0.1], txn: { nse: 0.00307, bse: 0.00375 }, stamp: 0.015, flat: false },
      intraday: { stt: [0, 0.025], txn: { nse: 0.00307, bse: 0.00375 }, stamp: 0.003, flat: false },
      futures: { stt: [0, 0.05], txn: { nse: 0.00183, bse: 0 }, stamp: 0.002, flat: false },
      options: { stt: [0, 0.15], txn: { nse: 0.03553, bse: 0.0325 }, stamp: 0.003, flat: true }
    };
    var out = function (k, v, cls) { var el = $('[data-out=' + k + ']', brk); el.textContent = v; if (cls !== undefined) { el.classList.remove('ds-pos', 'ds-neg'); if (cls) el.classList.add(cls); } };
    var calcB = function () {
      var r = R[chipValue('brk-seg')], ex = chipValue('brk-ex'), b = val('brk-buy'), s = val('brk-sell'), q = val('brk-qty');
      var bv = b * q, sv = s * q, t = bv + sv;
      var f = function (v) { return r.flat ? 11 : Math.min(v * 0.025, 11); };
      var brokerage = (bv ? f(bv) : 0) + (sv ? f(sv) : 0), stt = bv * r.stt[0] / 100 + sv * r.stt[1] / 100, txn = t * r.txn[ex] / 100, sebi = t * 1e-6, gst = 0.18 * (brokerage + sebi + txn), stamp = bv * r.stamp / 100;
      var total = brokerage + stt + txn + gst + sebi + stamp, net = sv - bv - total;
      out('turnover', rs(t, 2)); out('brokerage', rs(brokerage, 2)); out('stt', rs(stt, 2)); out('txn', rs(txn, 2)); out('gst', rs(gst, 2)); out('sebi', rs(sebi, 2)); out('stamp', rs(stamp, 2));
      out('total', rs(total, 2)); out('net', rs(net, 2), net > 0 ? 'ds-pos' : net < 0 ? 'ds-neg' : '');
    };
    document.addEventListener('ibchange', calcB); document.addEventListener('chipchange', function (e) { if (/^brk-/.test(e.detail.group)) calcB(); });
    chipSet('brk-seg', 'delivery'); chipSet('brk-ex', 'nse'); calcB();
  }

  /* ---------- SIP / lump sum ---------- */
  var sipc = $('[data-calc=sip]');
  if (sipc) {
    var MODE = { sip: { label: 'Monthly investment', min: 500, max: 100000, step: 500, v: 5000, lo: '₹500', hi: '₹1,00,000' }, lump: { label: 'Total investment', min: 5000, max: 10000000, step: 5000, v: 100000, lo: '₹5,000', hi: '₹1 Cr' } };
    var mode = 'sip', wrap = $('#sip-amt-wrap');
    var build = function () {
      var m = MODE[mode];
      wrap.innerHTML = '<div class="ds-fh"><label for="sip-amt">' + m.label + '</label><div class="ds-in"><span>₹</span><input id="sip-amt" type="text" inputmode="decimal" autocomplete="off"></div></div>' +
        '<input class="ds-range" type="range" min="' + m.min + '" max="' + m.max + '" step="' + m.step + '" value="' + m.v + '" data-for="sip-amt" aria-label="' + m.label + ' slider"><div class="ds-rl"><span>' + m.lo + '</span><span>' + m.hi + '</span></div>';
      bindPairs(wrap);
    };
    var series = function (P, r, y) {
      var a = [], i = r / 1200;
      for (var k = 1; k <= y; k++) {
        if (mode === 'sip') { var m = k * 12; a.push({ y: k, inv: P * m, val: i ? P * ((Math.pow(1 + i, m) - 1) / i) * (1 + i) : P * m }); }
        else a.push({ y: k, inv: P, val: P * Math.pow(1 + r / 100, k) });
      }
      return a;
    };
    var o = function (k, v) { $$('[data-out=' + k + ']', sipc).forEach(function (el) { el.textContent = v; }); };
    var chart = $('#sip-chart');
    var draw = function (s) {
      var W = 520, H = 220, L = 44, Rr = 8, T = 10, B = 24, max = s[s.length - 1].val, n = s.length, bw = (W - L - Rr) / n, g = '';
      var y = function (v) { return T + (H - T - B) * (1 - v / max); };
      for (var t = 0; t <= 4; t++) { var v = max * t / 4, yy = y(v); g += '<line x1="' + L + '" x2="' + (W - Rr) + '" y1="' + yy + '" y2="' + yy + '" stroke="var(--line)"/><text x="' + (L - 6) + '" y="' + (yy + 4) + '" text-anchor="end">' + (v ? '₹' + compact(v) : '0') + '</text>'; }
      s.forEach(function (d, i) {
        var x = L + i * bw + bw * 0.14, w = bw * 0.72, yi = y(d.inv), yv = y(d.val);
        g += '<rect x="' + x + '" y="' + yi + '" width="' + w + '" height="' + Math.max(0, H - B - yi) + '" fill="var(--mut)" opacity=".45"/>';
        g += '<rect x="' + x + '" y="' + yv + '" width="' + w + '" height="' + Math.max(0, yi - yv) + '" fill="var(--accent)"/>';
        var step = n > 20 ? 5 : n > 10 ? 2 : 1;
        if ((i + 1) % step === 0 || i === 0) g += '<text x="' + (x + w / 2) + '" y="' + (H - 6) + '" text-anchor="middle">' + (i + 1) + 'y</text>';
      });
      chart.innerHTML = g;
    };
    var calcS = function () {
      var P = val('sip-amt'), r = val('sip-rate'), y = Math.max(1, Math.round(val('sip-yrs'))), s = series(P, r, y), last = s[s.length - 1], ret = last.val - last.inv;
      o('inv', rs(Math.round(last.inv))); o('ret', rs(Math.round(ret))); o('tot', rs(Math.round(last.val))); o('tot2', rs(Math.round(last.val)));
      var pi = last.val ? last.inv / last.val * 100 : 0; $('[data-bar=inv]', sipc).style.width = pi + '%'; $('[data-bar=ret]', sipc).style.width = (100 - pi) + '%';
      draw(s); chart.setAttribute('aria-label', 'Chart of invested amount and total value by year. After ' + y + ' years you invest ' + rs(Math.round(last.inv)) + ' and it grows to ' + rs(Math.round(last.val)) + '.');
      var tb = $('#sip-table tbody'); if (tb) tb.innerHTML = s.map(function (d) { return '<tr><th scope="row">' + d.y + '</th><td>' + rs(Math.round(d.inv)) + '</td><td>' + rs(Math.round(d.val - d.inv)) + '</td><td>' + rs(Math.round(d.val)) + '</td></tr>'; }).join('');
    };
    build(); calcS();
    document.addEventListener('ibchange', function (e) { if (sipc.contains(e.target)) calcS(); });
    $('[data-tabs=sipmode]', sipc).addEventListener('click', function (e) { var b = e.target.closest('[data-mode]'); if (!b || b.dataset.mode === mode) return; mode = b.dataset.mode; build(); calcS(); });
  }

  /* ---------- option payoff ---------- */
  var po = $('[data-calc=payoff]');
  if (po) {
    var svg = $('#po-chart'), mk = function (t, a, c) { var e = document.createElementNS(NS, t); for (var k in a) e.setAttribute(k, a[k]); if (c) e.textContent = c; return e; };
    var oo = function (k, v) { $$('[data-out=' + k + ']', po).forEach(function (el) { el.textContent = v; }); };
    var calcP = function () {
      var type = chipValue('po-type'), side = chipValue('po-side'), K = val('po-k'), pr = val('po-p'), q = val('po-q'), sg = side === 'buy' ? 1 : -1;
      var pl = function (S) { var iv = type === 'call' ? Math.max(S - K, 0) : Math.max(K - S, 0); return (iv - pr) * q * sg; };
      var be = type === 'call' ? K + pr : K - pr;
      oo('be', rs(be, 2)); oo('pl', side === 'buy' ? 'paid' : 'received'); oo('prem', rs(pr * q));
      var unl = 'Unlimited', cap = rs(Math.max(K - pr, 0) * q);
      var mp = side === 'buy' ? (type === 'call' ? unl : cap) : rs(pr * q), ml = side === 'buy' ? rs(pr * q) : (type === 'call' ? unl : cap);
      oo('maxp', mp); oo('maxl', ml);
      var W = 520, H = 240, L = 10, R2 = 10, T = 12, B = 26, lo = K * 0.85, hi = K * 1.15, pts = [], mn = 0, mx = 0, i;
      for (i = 0; i <= 60; i++) { var S = lo + (hi - lo) * i / 60, v = pl(S); pts.push([S, v]); mn = Math.min(mn, v); mx = Math.max(mx, v); }
      if (mx === mn) { mx = 1; mn = -1; }
      var pad = (mx - mn) * 0.08; mx += pad; mn -= pad;
      var X = function (S) { return L + (W - L - R2) * (S - lo) / (hi - lo); }, Y = function (v) { return T + (H - T - B) * (1 - (v - mn) / (mx - mn)); }, y0 = Y(0);
      svg.innerHTML = '';
      var d = pts.map(function (p, j) { return (j ? 'L' : 'M') + X(p[0]).toFixed(1) + ' ' + Y(p[1]).toFixed(1); }).join(' ');
      var area = d + ' L' + X(hi) + ' ' + y0 + ' L' + X(lo) + ' ' + y0 + ' Z';
      var defs = mk('defs', {}); var c1 = mk('clipPath', { id: 'po-up' }); c1.appendChild(mk('rect', { x: 0, y: 0, width: W, height: y0 })); var c2 = mk('clipPath', { id: 'po-dn' }); c2.appendChild(mk('rect', { x: 0, y: y0, width: W, height: H - y0 }));
      defs.appendChild(c1); defs.appendChild(c2); svg.appendChild(defs);
      svg.appendChild(mk('path', { d: area, fill: 'var(--pos)', opacity: '.14', 'clip-path': 'url(#po-up)' }));
      svg.appendChild(mk('path', { d: area, fill: 'var(--neg)', opacity: '.14', 'clip-path': 'url(#po-dn)' }));
      svg.appendChild(mk('line', { x1: L, x2: W - R2, y1: y0, y2: y0, stroke: 'var(--line)', 'stroke-width': 1.5 }));
      svg.appendChild(mk('path', { d: d, fill: 'none', stroke: 'var(--tx)', 'stroke-width': 2, 'stroke-linejoin': 'round' }));
      if (be > lo && be < hi) { svg.appendChild(mk('circle', { cx: X(be), cy: y0, r: 4, fill: 'var(--card)', stroke: 'var(--tx)', 'stroke-width': 2 })); }
      [lo, K, hi].forEach(function (S, j) { svg.appendChild(mk('text', { x: X(S), y: H - 6, 'text-anchor': j === 0 ? 'start' : j === 2 ? 'end' : 'middle' }, fmt(Math.round(S)))); });
      svg.setAttribute('aria-label', (side === 'buy' ? 'Long ' : 'Short ') + type + ' option, strike ' + fmt(K) + ', premium ' + fmt(pr) + '. Breakeven ' + fmt(be) + '. Maximum profit ' + mp + ', maximum loss ' + ml + '.');
    };
    document.addEventListener('ibchange', function (e) { if (po.contains(e.target)) calcP(); });
    document.addEventListener('chipchange', function (e) { if (/^po-/.test(e.detail.group)) calcP(); });
    document.addEventListener('ibtheme', calcP);
    chipSet('po-type', 'call'); chipSet('po-side', 'buy'); calcP();
  }

  /* ---------- calculators hub: search + category ---------- */
  var grid = $('#calc-grid');
  if (grid) {
    var q = $('#calc-q'), cards = $$('[data-cat]', grid), empty = $('#calc-empty');
    var filt = function () {
      var t = q.value.trim().toLowerCase(), c = chipValue('calc-cat'), n = 0;
      cards.forEach(function (el) { var ok = (c === 'all' || el.dataset.cat === c) && (!t || el.dataset.text.indexOf(t) > -1); el.hidden = !ok; if (ok) n++; });
      $('#calc-n').textContent = n; empty.hidden = n > 0;
    };
    q.addEventListener('input', filt); document.addEventListener('chipchange', function (e) { if (e.detail.group === 'calc-cat') filt(); }); chipSet('calc-cat', 'all');
  }

  /* ---------- indices: group filter ---------- */
  var it = $('#idx-table');
  if (it) {
    document.addEventListener('chipchange', function (e) {
      if (e.detail.group !== 'idx-cat') return; var c = e.detail.value, n = 0;
      $$('tbody tr', it).forEach(function (r) { var ok = c === 'all' || r.dataset.cat === c; r.hidden = !ok; if (ok) n++; });
      $('#idx-n').textContent = n; $('#idx-empty').hidden = n > 0; it.hidden = n === 0;
    });
    chipSet('idx-cat', 'all');
  }

  /* ---------- IPO list: status from dates, filters ---------- */
  var ipt = $('#ipo-table');
  if (ipt) {
    var day = function (s) { return new Date(s + 'T00:00:00'); }, now = new Date(); now.setHours(0, 0, 0, 0);
    var rows = $$('tbody tr', ipt), counts = { open: 0, upcoming: 0, closed: 0, listed: 0 };
    var plural = function (n) { return n + (n === 1 ? ' day' : ' days'); };
    rows.forEach(function (r) {
      var st = day(r.dataset.open), cl = day(r.dataset.close), s, when, cls;
      if (now < st) { s = 'upcoming'; var dd = Math.round((st - now) / 864e5); when = dd === 1 ? 'Opens tomorrow' : 'Opens in ' + plural(dd); cls = 'nt'; }
      else if (now <= cl) { s = 'open'; var d2 = Math.round((cl - now) / 864e5); when = d2 === 0 ? 'Closes today' : d2 === 1 ? 'Closes tomorrow' : 'Closes in ' + plural(d2); cls = 'up'; }
      else { s = 'closed'; when = 'Closed'; cls = 'nt'; }
      r.dataset.st = s; counts[s]++; $('.ds-when', r).textContent = r.dataset.cat + ' · ' + when;
      var chip = $('.ds-stat', r); chip.textContent = s.charAt(0).toUpperCase() + s.slice(1); chip.className = 'ds-chg ' + cls + ' ds-stat';
      var a = $('.ds-btn', r); if (s === 'closed') { a.className = 'ds-btn ds-btn-s ds-btn-sm'; a.textContent = 'View'; }
    });
    $$('[data-chips="ipo-st"] button').forEach(function (b) { var lab = b.textContent.replace(/ \(\d+\)$/, ''); b.textContent = lab + ' (' + counts[b.dataset.v] + ')'; });
    var on = $('#ipo-open-n'), up = $('#ipo-up-n'); if (on) on.textContent = counts.open; if (up) up.textContent = counts.upcoming;
    var apply = function () {
      var s = chipValue('ipo-st'), c = chipValue('ipo-cat'), n = 0;
      rows.forEach(function (r) { var ok = r.dataset.st === s && (c === 'all' || r.dataset.cat === c); r.hidden = !ok; if (ok) n++; });
      $('#ipo-empty').hidden = n > 0; ipt.hidden = n === 0;
    };
    document.addEventListener('chipchange', function (e) { if (/^ipo-/.test(e.detail.group)) apply(); });
    chipSet('ipo-st', counts.open ? 'open' : counts.upcoming ? 'upcoming' : 'closed'); chipSet('ipo-cat', 'all'); apply();
  }
  /* ---------- IPO detail: status chip from dates ---------- */
  var ist = $('#ipo-status');
  if (ist) {
    var dd = function (s) { return new Date(s + 'T00:00:00'); }, t0 = new Date(); t0.setHours(0, 0, 0, 0);
    var o = dd(ist.dataset.open), c = dd(ist.dataset.close), l = dd(ist.dataset.list), days = function (a, b) { return Math.round((a - b) / 864e5); }, txt, cl;
    var pl = function (n) { return n + (n === 1 ? ' day' : ' days'); };
    if (t0 < o) { var n1 = days(o, t0); txt = n1 === 1 ? 'Opens tomorrow' : 'Opens in ' + pl(n1); cl = 'nt'; }
    else if (t0 <= c) { var n2 = days(c, t0); txt = n2 === 0 ? 'Open · closes today' : n2 === 1 ? 'Open · closes tomorrow' : 'Open · closes in ' + pl(n2); cl = 'up'; }
    else if (t0 < l) { txt = 'Closed · listing ' + ist.dataset.list.split('-').reverse().slice(0, 2).join('/'); cl = 'nt'; }
    else { txt = 'Closed'; cl = 'nt'; }
    ist.textContent = txt; ist.className = 'ds-tag' + (cl === 'up' ? ' on' : '');
  }
})();
