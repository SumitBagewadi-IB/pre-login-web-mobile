/* Indiabulls v8 calculators: one config-driven engine. Each page embeds <script type="application/json" id="c2-cfg"> with the
   field list and result layout; this file holds one formula function per calculator type (F.<type>). No dependencies. */
(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
  var cfgEl = document.getElementById('c2-cfg'), root = document.getElementById('c2-root');
  if (!cfgEl || !root) return;
  var CFG = JSON.parse(cfgEl.textContent);

  /* ---------- formatting ---------- */
  var fmtN = function (n, d) { return n.toLocaleString('en-IN', { minimumFractionDigits: d || 0, maximumFractionDigits: d || 0 }); };
  var rs = function (n, d) { if (!isFinite(n)) return '–'; var r = Math.round(Math.abs(n) * Math.pow(10, d || 0)) / Math.pow(10, d || 0); return (n < 0 && r > 0 ? '-' : '') + '₹' + fmtN(r, d || 0); };
  var compact = function (n) { var a = Math.abs(n); return a >= 1e7 ? (a / 1e7).toFixed(a >= 1e8 ? 0 : 1).replace('.0', '') + ' Cr' : a >= 1e5 ? (a / 1e5).toFixed(a >= 1e6 ? 0 : 1).replace('.0', '') + ' L' : a >= 1e3 ? (a / 1e3).toFixed(a >= 1e4 ? 0 : 1).replace('.0', '') + 'k' : String(Math.round(a)); };
  var esc = function (x) { return String(x).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var FMT = {
    inr: function (v) { return rs(v); }, inr2: function (v) { return rs(v, 2); },
    pnl: function (v) { return rs(v, 2); },
    pct: function (v) { return fmtN(v, 2) + '%'; }, pct1: function (v) { return fmtN(v, 1) + '%'; },
    num: function (v) { return fmtN(Math.round(v)); }, num2: function (v) { return fmtN(v, 2); }, n4: function (v) { return (Math.abs(v) < 5e-5 ? 0 : v).toFixed(4); },
    n2: function (v) { return (Math.abs(v) < 5e-3 ? 0 : v).toFixed(2); },
    str: function (v) { return String(v); }, yrs: function (v) { return fmtN(v, v % 1 ? 1 : 0) + ' yr'; }, x: function (v) { return fmtN(v, 2) + '×'; }
  };
  var fmt = function (k, v) { return (FMT[k] || FMT.inr)(v); };
  var money = function (v) { return rs(Math.round(v)); };

  /* ---------- maths helpers ---------- */
  var mrate = function (r) { return Math.pow(1 + r / 100, 1 / 12) - 1; };           // effective monthly rate from an annual %
  var annDue = function (P, i, n) { return i ? P * ((Math.pow(1 + i, n) - 1) / i) * (1 + i) : P * n; };
  var yrsOf = function (v, id) { return v[id + '_u'] === 'm' ? v[id] / 12 : v[id]; };
  var clampN = function (x, a, b) { return Math.min(b, Math.max(a, x)); };
  var erf = function (x) {                                                          // Numerical Recipes erfc, |error| < 1.2e-7
    var z = Math.abs(x), t = 1 / (1 + 0.5 * z);
    var r = t * Math.exp(-z * z - 1.26551223 + t * (1.00002368 + t * (0.37409196 + t * (0.09678418 + t * (-0.18628806 + t * (0.27886807 + t * (-1.13520398 + t * (1.48851587 + t * (-0.82215223 + t * 0.17087277)))))))));
    return x >= 0 ? 1 - r : r - 1;
  };
  var N = function (x) { return 0.5 * (1 + erf(x / Math.SQRT2)); };
  var phi = function (x) { return Math.exp(-x * x / 2) / Math.sqrt(2 * Math.PI); };
  var MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

  /* ---------- formulas ---------- */
  var F = {};

  F.fd = function (v) {
    var P = v.amount, r = v.rate / 100, T = yrsOf(v, 'ten'), m = v.comp;
    var val = function (t) {
      if (m === '0') return P * (1 + r * t);
      if (m === 'p') return P + P * (Math.pow(1 + r / 4, 4) - 1) * t;
      var n = +m; return P * Math.pow(1 + r / n, n * t);
    };
    var mat = val(T), rows = [], xs = [], a = [], b = [], k, K = Math.ceil(T - 1e-9);
    for (k = 1; k <= K; k++) {
      var t0 = Math.min(k - 1, T), t1 = Math.min(k, T);
      rows.push([k === K && T % 1 ? 'Year ' + k + ' (to ' + fmtN(T, 2).replace(/\.?0+$/, '') + ' yr)' : 'Year ' + k, val(t0), val(t1) - val(t0), val(t1)]);
      xs.push(k); a.push(P); b.push(val(t1) - P);
    }
    return { out: { inv: P, int: mat - P, mat: mat, ey: T > 0 && P > 0 ? (Math.pow(mat / P, 1 / T) - 1) * 100 : 0 }, bar: [P, mat - P], rows: rows, chart: { type: 'stack', x: xs, a: a, b: b } };
  };

  F.rd = function (v) {
    var P = v.amount, r = v.rate / 100, n = Math.max(1, Math.round(yrsOf(v, 'ten') * 12)), g = Math.pow(1 + r / 4, 1 / 3);
    var bal = function (m) { return g === 1 ? P * m : P * g * (Math.pow(g, m) - 1) / (g - 1); };
    var rows = [], xs = [], a = [], b = [], K = Math.ceil(n / 12), k;
    for (k = 1; k <= K; k++) {
      var m0 = (k - 1) * 12, m1 = Math.min(k * 12, n);
      rows.push(['Year ' + k, bal(m0), P * (m1 - m0), bal(m1) - bal(m0) - P * (m1 - m0), bal(m1)]);
      xs.push(k); a.push(P * m1); b.push(bal(m1) - P * m1);
    }
    var mat = bal(n);
    return { out: { inv: P * n, int: mat - P * n, mat: mat }, bar: [P * n, mat - P * n], rows: rows, chart: { type: 'stack', x: xs, a: a, b: b } };
  };

  var yearlyLedger = function (P, r, years, depositYears) {                          // PPF and SSY: balance = (opening + deposit) x (1 + r)
    var bal = 0, rows = [], xs = [], a = [], b = [], inv = 0, k;
    for (k = 1; k <= years; k++) {
      var d = k <= depositYears ? P : 0, open = bal, int = (open + d) * r; bal = open + d + int; inv += d;
      rows.push([k, open, d, int, bal]); xs.push(k); a.push(inv); b.push(bal - inv);
    }
    return { rows: rows, xs: xs, a: a, b: b, bal: bal, inv: inv };
  };
  F.ppf = function (v) {
    var L = yearlyLedger(v.amount, v.rate / 100, v.ten, v.ten);
    return { out: { inv: L.inv, int: L.bal - L.inv, mat: L.bal }, bar: [L.inv, L.bal - L.inv], rows: L.rows, chart: { type: 'stack', x: L.xs, a: L.a, b: L.b } };
  };
  F.ssy = function (v) {
    var L = yearlyLedger(v.amount, v.rate / 100, 21, 15), my = v.year + 21;
    return { out: { inv: L.inv, int: L.bal - L.inv, mat: L.bal, myear: my + " (girl's age: " + (v.age + 21) + ')' }, bar: [L.inv, L.bal - L.inv], rows: L.rows, chart: { type: 'stack', x: L.xs, a: L.a, b: L.b, band: [15, 20] } };
  };

  F.epf = function (v) {
    var age = v.age, ret = 58, i, m, bal = 0, sal = v.salary, empT = 0, erT = 0, intT = 0, rows = [], xs = [], a = [], b = [];
    if (age >= ret) return { msg: 'Your age must be less than the standard EPF retirement age (58) to project a corpus.' };
    for (i = age; i < ret; i++) {
      var emp = sal * v.pct / 100, er = sal > 15000 ? 0.12 * sal - 1250 : 0.0367 * sal, acc = 0, e = 0, c = 0;
      for (m = 0; m < 12; m++) { bal += emp + er; acc += bal * v.rate / 1200; e += emp; c += er; }
      bal += acc; empT += e; erT += c; intT += acc;
      rows.push([i + 1, sal, e, c, acc, bal]); xs.push(i + 1); a.push(empT + erT); b.push(intT);
      sal *= 1 + v.grow / 100;
    }
    return { out: { corpus: bal, emp: empT, er: erT, int: intT, inv: empT + erT }, bar: [empT + erT, intT], rows: rows, chart: { type: 'stack', x: xs, a: a, b: b } };
  };

  F.nps = function (v) {
    var n = (60 - v.age) * 12, i = mrate(v.rate), P = v.amount, k, rows = [], xs = [], a = [], b = [];
    if (n <= 0) return { msg: 'NPS matures at age 60. Enter a current age below 60.' };
    var corpus = annDue(P, i, n), inv = P * n, ann = corpus * v.ann / 100, lump = corpus - ann;
    for (k = 1; k <= Math.ceil(n / 12); k++) {
      var m = Math.min(k * 12, n), c = annDue(P, i, m);
      rows.push([v.age + k, P * m, c - P * m, c]); xs.push(v.age + k); a.push(P * m); b.push(c - P * m);
    }
    return { out: { corpus: corpus, inv: inv, ret: corpus - inv, lump: lump, ann: ann, pension: ann * v.annrate / 100 / 12 }, bar: [lump, ann], rows: rows, chart: { type: 'stack', x: xs, a: a, b: b } };
  };

  F.lump = function (v) {
    var P = v.amount, r = v.rate / 100, rows = [], xs = [], a = [], b = [], k;
    for (k = 1; k <= v.years; k++) { var t = P * Math.pow(1 + r, k); rows.push([k, P, t - P, t]); xs.push(k); a.push(P); b.push(t - P); }
    var tot = P * Math.pow(1 + r, v.years);
    return { out: { inv: P, ret: tot - P, tot: tot }, bar: [P, tot - P], rows: rows, chart: { type: 'stack', x: xs, a: a, b: b } };
  };

  F.step = function (v) {
    var i = mrate(v.rate), bal = 0, inv = 0, amt = v.amount, rows = [], xs = [], a = [], b = [], y, m;
    for (y = 1; y <= v.years; y++) {
      for (m = 0; m < 12; m++) { bal = (bal + amt) * (1 + i); inv += amt; }
      rows.push([y, amt, inv, bal - inv, bal]); xs.push(y); a.push(inv); b.push(bal - inv);
      amt *= 1 + v.step / 100;
    }
    return { out: { inv: inv, ret: bal - inv, tot: bal }, bar: [inv, bal - inv], rows: rows, chart: { type: 'stack', x: xs, a: a, b: b } };
  };

  F.swp = function (v) {
    var i = mrate(v.rate), b = v.amount, wd = 0, y, m, rows = [], xs = [], ys = [0], dep = 0, open, w0, last = v.years * 12;
    xs.push(0); ys[0] = b;
    for (y = 1; y <= v.years; y++) {
      open = b; w0 = wd;
      for (m = 0; m < 12; m++) {
        if (b <= 0) continue;
        b = b * (1 + i); var take = Math.min(v.wd, b); b -= take; wd += take;
        if (b <= 1e-6) { b = 0; if (!dep) dep = (y - 1) * 12 + m + 1; }
      }
      rows.push([y, open, wd - w0, b - open + (wd - w0), b]); xs.push(y); ys.push(b);
    }
    var o = { out: { inv: v.amount, wd: wd, fin: b, gain: b + wd - v.amount, lasts: dep ? dep : last }, bar: [Math.max(b, 0), wd], rows: rows, chart: { type: 'line', x: xs, lines: [{ y: ys, cls: 'a' }] } };
    o.banner = dep ? 'Your corpus runs out after ' + Math.floor(dep / 12) + ' years and ' + (dep % 12) + ' months at this withdrawal. Lower the withdrawal or raise the return to make it last.' : 'Your corpus lasts the full ' + v.years + ' years.';
    return o;
  };

  F.cagr = function (v) {
    if (!(v.init > 0) || !(v.fin > 0)) return { msg: 'Enter an initial and a final value above zero.' };
    var ratio = v.fin / v.init, c = (Math.pow(ratio, 1 / v.years) - 1) * 100, K = Math.ceil(v.years), xs = [0], ys = [v.init], k;
    for (k = 1; k <= K; k++) { xs.push(k); ys.push(v.init * Math.pow(1 + c / 100, Math.min(k, v.years))); }
    return { out: { abs: (ratio - 1) * 100, cagr: c, gain: v.fin - v.init }, bar: [v.init, Math.max(0, v.fin - v.init)], chart: { type: 'line', x: xs, lines: [{ y: ys, cls: 'a' }] },
      banner: 'CAGR is ' + fmtN(c, 2) + '% a year.' };
  };

  F.infl = function (v) {
    var r = v.rate / 100, fut = v.amount * Math.pow(1 + r, v.years), rows = [], xs = [0], ys = [v.amount], k;
    for (k = 1; k <= v.years; k++) { var c = v.amount * Math.pow(1 + r, k); rows.push([k, c, c - v.amount, v.amount / Math.pow(1 + r, k)]); xs.push(k); ys.push(c); }
    return { out: { cur: v.amount, incr: fut - v.amount, fut: fut, power: v.amount / Math.pow(1 + r, v.years) }, bar: [v.amount, fut - v.amount], rows: rows, chart: { type: 'line', x: xs, lines: [{ y: ys, cls: 'a' }] } };
  };

  F.emi = function (v) {
    var P = v.amount, i = v.rate / 1200, n = Math.max(1, Math.round(yrsOf(v, 'ten') * 12));
    var emi = i ? P * i * Math.pow(1 + i, n) / (Math.pow(1 + i, n) - 1) : P / n;
    var d = new Date(), y = d.getFullYear(), mo = d.getMonth() + 1; if (mo > 11) { mo = 0; y++; }
    var bal = P, years = [], cur = null, k, xs = [], a = [], b = [];
    for (k = 0; k < n; k++) {
      var int = bal * i, pr = emi - int; bal = Math.max(0, bal - pr); if (k === n - 1) bal = 0;
      if (!cur || cur.y !== y) { cur = { y: y, p: 0, i: 0, rows: [] }; years.push(cur); }
      cur.p += pr; cur.i += int; cur.bal = bal; cur.rows.push([MON[mo] + ' ' + y, pr, int, emi, bal]);
      mo++; if (mo > 11) { mo = 0; y++; }
    }
    years.forEach(function (Y) { Y.tot = Y.p + Y.i; Y.pct = (P - Y.bal) / P * 100; xs.push(String(Y.y)); a.push(Y.p); b.push(Y.i); });
    return { out: { emi: emi, principal: P, int: emi * n - P, total: emi * n }, bar: [P, emi * n - P], amort: years, chart: { type: 'stack', x: xs, a: a, b: b, nostackLabel: true } };
  };

  F.gst = function (v) {
    var r = (v.rate === 'c' ? v.crate : +v.rate) / 100, base, gst, total;
    if (v.mode === 'add') { base = v.amount; gst = base * r; total = base + gst; } else { total = v.amount; base = total / (1 + r); gst = total - base; }
    var inter = v.supply === 'inter';
    return { out: { base: base, cgst: inter ? 0 : gst / 2, sgst: inter ? 0 : gst / 2, igst: inter ? gst : 0, gst: gst, total: total }, bar: [base, gst], show: inter ? ['igst'] : ['cgst', 'sgst'], label: { base: v.mode === 'add' ? 'Amount (excl. GST)' : 'Base amount (excl. GST)', total: v.mode === 'add' ? 'Total amount (incl. GST)' : 'Amount (incl. GST)' } };
  };

  F.hra = function (v) {
    var c1 = v.hra, c2 = Math.max(0, v.rent - 0.1 * v.basic), c3 = v.basic * (v.city === 'metro' ? 0.5 : 0.4);
    var ex = Math.min(c1, c2, c3), tx = v.hra - ex, pct = v.hra > 0 ? ex / v.hra * 100 : 0;
    return { out: { c1: c1, c2: c2, c3: c3, ex: ex, tx: tx, pct: pct }, bar: [tx, ex], label: { c3: (v.city === 'metro' ? '50' : '40') + '% of Basic + DA (' + (v.city === 'metro' ? 'metro' : 'non-metro') + ')' },
      banner: fmtN(pct, 0) + '% of your HRA received is exempt under Section 10(13A), based on the figures above. HRA exemption is available only under the Old tax regime.' };
  };

  F.stock = function (v) {
    var q = 0, amt = 0, rows = [];
    v.buys.forEach(function (r) { if (r.p > 0 && r.q > 0) { q += r.q; amt += r.p * r.q; } });
    v.buys.forEach(function (r, i) { if (r.p > 0 && r.q > 0) rows.push([i + 1, r.p, r.q, r.p * r.q, amt ? r.p * r.q / amt * 100 : 0]); });
    var avg = q ? amt / q : 0, out = { qty: q, amt: amt, avg: avg };
    if (v.cmp > 0 && q) { out.val = q * v.cmp; out.pnl = out.val - amt; out.pnlp = out.pnl / amt * 100; }
    var o = { out: out, rows: rows };
    if (!q) o.msg = 'Enter a buy price and quantity above zero for at least one purchase.';
    o.show = v.cmp > 0 && q ? ['val', 'pnl', 'pnlp'] : [];
    return o;
  };

  var SEG = {                                                                         // rates as listed on the Indiabulls pricing page
    delivery: { b: 'cap', stt: [0.1, 0.1], txn: { nse: 0.00307, bse: 0.00375 }, stamp: 0.015, sebi: 10 },
    intraday: { b: 'cap', stt: [0, 0.025], txn: { nse: 0.00307, bse: 0.00375 }, stamp: 0.003, sebi: 10 },
    futures: { b: 'cap', stt: [0, 0.05], txn: { nse: 0.00183, bse: 0 }, stamp: 0.002, sebi: 10 },
    options: { b: 'flat', stt: [0, 0.15], txn: { nse: 0.03553, bse: 0.0325 }, stamp: 0.003, sebi: 10 },
    cfut: { b: 'cap', stt: [0, 0], txn: { nse: 0.0004, bse: 0.0004 }, stamp: 0.0001, sebi: 10 },
    copt: { b: 'cap', stt: [0, 0], txn: { nse: 0.0331, bse: 0.0331 }, stamp: 0.0001, sebi: 10 },
    mfut: { b: 'cap', stt: [0, 0.01], txn: { nse: 0.0021, bse: 0.0021 }, stamp: 0.002, sebi: 5 },
    mopt: { b: 'cap', stt: [0, 0.05], txn: { nse: 0.0418, bse: 0.0418 }, stamp: 0.003, sebi: 5 }
  };
  F.brk = function (v) {
    var R = SEG[v.seg], ex = (v.seg === 'cfut' || v.seg === 'copt') ? 'nse' : (v.seg === 'mfut' || v.seg === 'mopt') ? 'nse' : v.ex;
    var bv = v.buy * v.qty, sv = v.sell * v.qty, t = bv + sv;
    var f = function (x) { return x > 0 ? (R.b === 'flat' ? 11 : Math.min(x * 0.025, 11)) : 0; };
    var brokerage = f(bv) + f(sv), stt = bv * R.stt[0] / 100 + sv * R.stt[1] / 100, txn = t * R.txn[ex] / 100, sebi = t * R.sebi / 1e7;
    var gst = 0.18 * (brokerage + sebi + txn), stamp = bv * R.stamp / 100, charges = brokerage + stt + txn + gst + sebi + stamp, pnl = sv - bv;
    return { out: { bv: bv, sv: sv, turn: t, pnl: pnl, charges: charges, brokerage: brokerage, nonbrk: charges - brokerage, stt: stt, txn: txn, sebi: sebi, gst: gst, stamp: stamp, net: pnl - charges, be: v.qty > 0 ? charges / v.qty : 0 },
      bar: [brokerage, charges - brokerage] };
  };

  F.greeks = function (v) {
    var today = new Date(); today.setHours(0, 0, 0, 0);
    var ex = v.expiry ? new Date(v.expiry + 'T00:00:00') : today, days = Math.round((ex - today) / 864e5);
    var S = v.spot, K = v.strike, s = v.vol / 100, r = v.rate / 100, q = v.div / 100;
    if (!(S > 0) || !(K > 0) || !(s > 0)) return { msg: 'Enter a spot price, strike price and volatility above zero.' };
    var T = Math.max(days, 0.5) / 365, sq = s * Math.sqrt(T);
    var d1 = (Math.log(S / K) + (r - q + s * s / 2) * T) / sq, d2 = d1 - sq, eq = Math.exp(-q * T), er = Math.exp(-r * T);
    var pdf = phi(d1), th = -S * eq * pdf * s / (2 * Math.sqrt(T));
    var out = {
      days: days, d1: d1, d2: d2,
      price_c: S * eq * N(d1) - K * er * N(d2), price_p: K * er * N(-d2) - S * eq * N(-d1),
      delta_c: eq * N(d1), delta_p: -eq * N(-d1), gamma_c: eq * pdf / (S * sq), gamma_p: eq * pdf / (S * sq),
      theta_c: (th - r * K * er * N(d2) + q * S * eq * N(d1)) / 365, theta_p: (th + r * K * er * N(-d2) - q * S * eq * N(-d1)) / 365,
      vega_c: S * eq * pdf * Math.sqrt(T) / 100, vega_p: S * eq * pdf * Math.sqrt(T) / 100,
      rho_c: K * T * er * N(d2) / 100, rho_p: -K * T * er * N(-d2) / 100
    };
    var o = { out: out };
    if (days <= 0) o.banner = days < 0 ? 'The expiry date is in the past. Pick a later date.' : 'Expiry is today. The calculator treats it as half a day to expiry.';
    return o;
  };

  F.margin = function (v) {
    var span = 0, expo = 0, prem = 0, notional = 0, qtyS = 0;
    v.legs.forEach(function (l) {
      var qty = l.lots * v.lot;
      if (!(qty > 0)) return;
      var long = l.side === 'buy', isOpt = l.type !== 'fut';
      if (isOpt && long) { prem += l.px * qty; return; }                           // buying an option needs the full premium, not margin
      var n = v.under * qty; notional += n; qtyS += qty;
      span += n * v.span / 100; expo += n * v.expo / 100;
    });
    return { out: { span: span, expo: expo, total: span + expo, prem: prem, notional: notional, req: span + expo + prem }, bar: [span, expo] };
  };

  var T_CFG = {                                                                       // income tax: slabs, rebate and surcharge as on the live calculator
    old: {
      below60: [[0, 250000, 0], [250000, 500000, 5], [500000, 1000000, 20], [1000000, null, 30]],
      s60: [[0, 300000, 0], [300000, 500000, 5], [500000, 1000000, 20], [1000000, null, 30]],
      s80: [[0, 500000, 0], [500000, 1000000, 20], [1000000, null, 30]]
    },
    newA: [[0, 300000, 0], [300000, 700000, 5], [700000, 1000000, 10], [1000000, 1200000, 15], [1200000, 1500000, 20], [1500000, null, 30]],
    newB: [[0, 400000, 0], [400000, 800000, 5], [800000, 1200000, 10], [1200000, 1600000, 15], [1600000, 2000000, 20], [2000000, 2400000, 25], [2400000, null, 30]],
    reb: { 'y24': [700000, 25000], 'y25': [1200000, 60000] },
    sur: [[5e6, 1e7, 10], [1e7, 2e7, 15], [2e7, 5e7, 25], [5e7, null, 37]]
  };
  var slabTax = function (inc, slabs) {
    var t = 0, rows = [];
    slabs.forEach(function (s) {
      var hi = s[1] == null ? Infinity : s[1], amt = inc > s[0] ? Math.min(inc, hi) - s[0] : 0, tx = amt * s[2] / 100; t += tx;
      rows.push([s[1] == null ? 'Above ' + rs(s[0]) : rs(s[0]) + ' to ' + rs(s[1]), s[2], amt, tx]);
    });
    return { tax: t, rows: rows };
  };
  var taxFor = function (regime, v) {
    var gross = v.salary + v.other, isNew = regime === 'new', fy = v.fy, slabs, reb, std, ded = 0;
    if (isNew) { slabs = fy === '2024-25' ? T_CFG.newA : T_CFG.newB; reb = fy === '2024-25' ? T_CFG.reb.y24 : T_CFG.reb.y25; std = Math.min(75000, v.salary); }
    else {
      slabs = T_CFG.old[v.age === 'below60' ? 'below60' : v.age]; reb = [500000, 12500]; std = Math.min(50000, v.salary);
      var ttaCap = v.age === 'below60' ? 10000 : 50000;
      ded = Math.min(v.d80c, 150000) + Math.min(v.d80d, 100000) + Math.min(v.d80ccd, 50000) + Math.min(v.dhra, gross) + Math.min(v.d24b, 200000) + Math.min(v.dtta, ttaCap) + Math.min(v.dother, gross);
    }
    var taxable = Math.max(0, gross - std - ded), S = slabTax(taxable, slabs), tax = S.tax, rebate = 0;
    if (taxable <= reb[0]) rebate = Math.min(tax, reb[1]);
    else if (isNew) rebate = Math.max(0, tax - Math.min(tax, taxable - reb[0]));
    var after = tax - rebate, sc = 0, i, rate = 0, start = null, prev = 0;
    for (i = 0; i < T_CFG.sur.length; i++) {
      var s = T_CFG.sur[i];
      if (taxable > s[0]) { var rt = isNew ? Math.min(s[2], 25) : s[2]; if (rt !== rate) { start = s[0]; prev = rate; } rate = rt; }
    }
    if (rate) {
      sc = after * rate / 100;
      var tAt = slabTax(start, slabs).tax, lim = tAt + tAt * prev / 100 + (taxable - start);
      if (after + sc > lim) sc = Math.max(0, lim - after);
    }
    var cess = (after + sc) * 0.04, total = after + sc + cess;
    return { taxable: taxable, tax: tax, rebate: rebate, sur: sc, cess: cess, total: total, eff: gross > 0 ? total / gross * 100 : 0, inhand: (gross - total) / 12, rows: S.rows, gross: gross };
  };
  F.tax = function (v) {
    var o = taxFor('old', v), n = taxFor('new', v), out = {}, k;
    for (k in o) if (k !== 'rows') out[k + '_o'] = o[k];
    for (k in n) if (k !== 'rows') out[k + '_n'] = n[k];
    var diff = Math.abs(o.total - n.total), best = n.total <= o.total ? 'new' : 'old';
    out.save = diff; out.best = best === 'new' ? 'New regime' : 'Old regime';
    var banner = diff < 1 ? 'Both regimes give the same tax.' : (best === 'new' ? 'New' : 'Old') + ' regime saves you ' + rs(diff) + ' per year.';
    var tx = best === 'new' ? n : o;
    return { out: out, bar: [Math.max(0, tx.gross - tx.total), tx.total], banner: banner, slabs: { old: o.rows, new: n.rows }, best: best };
  };

  F.retire = function (v) {
    if (v.ret <= v.age) return { msg: 'Retirement age must be greater than your current age (' + v.age + ').' };
    if (v.life <= v.ret) return { msg: 'Life expectancy must be greater than your retirement age (' + v.ret + ').' };
    var n = v.ret - v.age, L = v.life - v.ret, infl = v.infl / 100, post = v.post / 100, pre = v.pre / 100, k;
    var expR = v.exp * Math.pow(1 + infl, n), corpus = 0;
    for (k = 0; k < L; k++) corpus += expR * 12 * Math.pow(1 + infl, k) / Math.pow(1 + post, k + 1);
    var fvEx = v.save * Math.pow(1 + pre, n), gap = Math.max(0, corpus - fvEx), i = v.pre / 1200, sip = gap / annDue(1, i, n * 12);
    var xs = [], ys = [], bal, y;
    for (y = 0; y <= n; y++) { xs.push(v.age + y); ys.push(v.save * Math.pow(1 + pre, y) + sip * annDue(1, i, y * 12)); }
    bal = ys[n];
    for (y = 1; y <= L; y++) { bal = bal * (1 + post) - expR * 12 * Math.pow(1 + infl, y - 1); xs.push(v.ret + y); ys.push(Math.max(0, bal)); }
    var o = { out: { expR: expR, corpus: corpus, fvEx: fvEx, sip: sip, gap: gap }, bar: [fvEx, gap], chart: { type: 'line', x: xs, lines: [{ y: ys, cls: 'a' }], mark: n, markLabel: 'Retirement' } };
    o.banner = sip <= 0 ? "You're on track! Your existing savings already cover the corpus." : null;
    if (sip > 0) o.link = { text: 'Start a SIP for ' + rs(Math.round(sip)) + ' a month', q: 'amount=' + Math.round(sip) + '&rate=' + v.pre + '&years=' + n };
    return o;
  };

  F.goal = function (v) {
    var infl = v.infl / 100, r = v.rate / 100, n = v.years, fut = v.cost * Math.pow(1 + infl, n), fvEx = v.save * Math.pow(1 + r, n), gap = Math.max(0, fut - fvEx);
    var i = v.rate / 1200, sip = gap / annDue(1, i, n * 12), lump = gap / Math.pow(1 + r, n), xs = [], goal = [], inv = [], y;
    for (y = 0; y <= n; y++) { xs.push(y); goal.push(v.cost * Math.pow(1 + infl, y)); inv.push(v.save * Math.pow(1 + r, y) + sip * annDue(1, i, y * 12)); }
    var o = { out: { fut: fut, fvEx: fvEx, covered: fut > 0 ? Math.min(100, fvEx / fut * 100) : 0, sip: sip, lump: lump, gap: gap }, bar: [Math.min(fvEx, fut), gap],
      chart: { type: 'line', x: xs, lines: [{ y: inv, cls: 'a' }, { y: goal, cls: 'd' }] } };
    o.banner = gap <= 0 ? 'You are on track! Your existing savings already cover the future cost of this goal.' : null;
    if (gap > 0) o.link = v.mode === 'lump' ? { text: 'Invest ' + rs(Math.round(lump)) + ' as a lumpsum', q: 'amount=' + Math.round(lump) + '&rate=' + v.rate + '&years=' + n + '&mode=lump' } : { text: 'Start a SIP for ' + rs(Math.round(sip)) + ' a month', q: 'amount=' + Math.round(sip) + '&rate=' + v.rate + '&years=' + n };
    return o;
  };

  /* ---------- state, fields ---------- */
  var S = {}, DEF = {}, FIELDS = CFG.fields, ERR = {};
  var fieldById = function (id) { return FIELDS.filter(function (f) { return f.id === id; })[0]; };
  var num = function (x) { var n = parseFloat(String(x).replace(/[^0-9.\-]/g, '')); return isNaN(n) ? NaN : n; };
  var lim = function (f) { var u = f.units && S[f.id + '_u'], o = u ? f.units.opts.filter(function (x) { return x[0] === u; })[0][2] : f; return { min: o.min, max: o.max, step: o.step || 1, hmax: o.hmax || o.max, lo: o.lo, hi: o.hi }; };
  var clampField = function (f, x) {
    var l = lim(f); if (isNaN(x)) x = f.v; x = clampN(x, l.min, l.hmax);
    if (f.snap) x = Math.max(l.min, Math.round(x / f.snap) * f.snap);
    else if (f.int) x = Math.round(x);
    return x;
  };
  var visible = function (f) { return !f.showIf || f.showIf[1].indexOf(S[f.showIf[0]]) > -1; };

  FIELDS.forEach(function (f) {
    if (f.kind === 'rows') DEF[f.id] = JSON.parse(JSON.stringify(f.defaults)); else DEF[f.id] = f.v;
    if (f.units) DEF[f.id + '_u'] = f.units.v;
  });
  var resetState = function () { S = JSON.parse(JSON.stringify(DEF)); };
  resetState();

  /* ---------- build the form ---------- */
  var showVal = function (f, x) { var l = lim(f); return l.hmax >= 1000 ? fmtN(x, x % 1 ? 2 : 0) : String(x); };
  var fieldHTML = function (f) {
    var id = 'c2-' + f.id, h = '', l, i;
    var hidden = visible(f) ? '' : ' hidden';
    if (f.kind === 'range') {
      l = lim(f);
      h += '<div class="ds-fld" data-f="' + f.id + '"' + hidden + '><div class="ds-fh"><label for="' + id + '">' + f.label + '</label><div class="ds-in">' + (f.pre ? '<span>' + f.pre + '</span>' : '') +
        '<input id="' + id + '" type="text" inputmode="decimal" autocomplete="off" data-in aria-describedby="' + id + '-m">' + (f.post ? '<b>' + f.post + '</b>' : '') + '</div></div>';
      if (f.units) {
        h += '<div class="ds-chips ds-calc2-unit" role="group" aria-label="' + esc(f.label) + ' unit" data-unit="' + f.id + '">' + f.units.opts.map(function (o) { return '<button type="button" data-v="' + o[0] + '" aria-pressed="' + (o[0] === f.units.v) + '"' + (o[0] === f.units.v ? ' class="on"' : '') + '>' + o[1] + '</button>'; }).join('') + '</div>';
      }
      h += '<input class="ds-range" type="range" min="' + l.min + '" max="' + l.max + '" step="' + l.step + '" aria-label="' + esc(f.label) + ' slider" data-rg>' +
        '<div class="ds-rl"><span data-lo>' + l.lo + '</span><span data-hi>' + l.hi + '</span></div><p class="ds-calc2-hint" id="' + id + '-m">' + (f.note || '') + '</p></div>';
    } else if (f.kind === 'chips') {
      h += '<div class="ds-fld" data-f="' + f.id + '"' + hidden + '><div class="ds-fh"><span id="' + id + '-l">' + f.label + '</span></div><div class="ds-chips ds-filter" role="group" aria-labelledby="' + id + '-l">' +
        f.opts.map(function (o) { return '<button type="button" data-v="' + o[0] + '" aria-pressed="false">' + o[1] + '</button>'; }).join('') + '</div>' + (f.note ? '<p class="ds-calc2-hint">' + f.note + '</p>' : '') + '</div>';
    } else if (f.kind === 'select') {
      h += '<div class="ds-fld" data-f="' + f.id + '"' + hidden + '><div class="ds-fh"><label for="' + id + '">' + f.label + '</label></div><div class="ds-in ds-calc2-sel"><select id="' + id + '">' +
        f.opts.map(function (o) { return '<option value="' + o[0] + '">' + o[1] + '</option>'; }).join('') + '</select></div>' + (f.note ? '<p class="ds-calc2-hint">' + f.note + '</p>' : '') + '</div>';
    } else if (f.kind === 'date') {
      h += '<div class="ds-fld" data-f="' + f.id + '"' + hidden + '><div class="ds-fh"><label for="' + id + '">' + f.label + '</label></div><div class="ds-in ds-calc2-sel"><input id="' + id + '" type="date"></div>' + (f.note ? '<p class="ds-calc2-hint">' + f.note + '</p>' : '') + '</div>';
    } else if (f.kind === 'rows') {
      h += '<div class="ds-fld" data-f="' + f.id + '"' + hidden + '><div class="ds-fh"><span>' + f.label + '</span></div><div class="ds-calc2-rows" data-rows="' + f.id + '"></div>' +
        '<button type="button" class="ds-btn ds-btn-s ds-calc2-add" data-add="' + f.id + '">' + f.add + '</button>' + (f.note ? '<p class="ds-calc2-hint">' + f.note + '</p>' : '') + '</div>';
    }
    return h;
  };
  var buildForm = function () {
    var h = '', i = 0, grp;
    while (i < FIELDS.length) {
      var f = FIELDS[i];
      if (f.group) {
        grp = f.group; var inner = '';
        while (i < FIELDS.length && FIELDS[i].group === grp) { inner += fieldHTML(FIELDS[i]); i++; }
        h += '<details class="ds-acc ds-calc2-grp"><summary>' + grp + '</summary><div class="ds-body">' + inner + '</div></details>';
      } else { h += fieldHTML(f); i++; }
    }
    $('#c2-form').innerHTML = h;
  };

  var rowsHTML = function (f) {
    var rows = S[f.id], h = '';
    rows.forEach(function (r, i) {
      h += '<div class="ds-calc2-row" role="group" aria-label="' + esc(f.rowLabel) + ' ' + (i + 1) + '" style="--c:' + f.cols.length + '"><span class="ds-calc2-n" aria-hidden="true">' + (i + 1) + '</span>';
      f.cols.forEach(function (c) {
        if (c.type === 'select') {
          h += '<div class="ds-in ds-calc2-sel"><select data-r="' + f.id + '" data-i="' + i + '" data-c="' + c.id + '" aria-label="' + esc(f.rowLabel + ' ' + (i + 1) + ' ' + c.label) + '">' + c.opts.map(function (o) { return '<option value="' + o[0] + '"' + (r[c.id] === o[0] ? ' selected' : '') + '>' + o[1] + '</option>'; }).join('') + '</select></div>';
        } else {
          h += '<div class="ds-in">' + (c.pre ? '<span>' + c.pre + '</span>' : '') + '<input type="text" inputmode="decimal" autocomplete="off" data-r="' + f.id + '" data-i="' + i + '" data-c="' + c.id + '" value="' + (r[c.id] === '' || r[c.id] == null ? '' : r[c.id]) + '" placeholder="' + esc(c.label) + '" aria-label="' + esc(f.rowLabel + ' ' + (i + 1) + ' ' + c.label) + '"></div>';
        }
      });
      h += '<button type="button" class="ds-icon-btn ds-calc2-rm" data-rm="' + f.id + '" data-i="' + i + '" aria-label="Remove ' + esc(f.rowLabel.toLowerCase()) + ' ' + (i + 1) + '"' + (rows.length <= (f.minRows || 1) ? ' disabled' : '') + '><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg></button></div>';
    });
    if (f.heads) h = '<div class="ds-calc2-rhead" style="--c:' + f.cols.length + '" aria-hidden="true"><span></span>' + f.cols.map(function (c) { return '<span>' + c.label + '</span>'; }).join('') + '<span></span></div>' + h;
    return h;
  };

  /* sync controls from state */
  var syncField = function (f) {
    var el = $('[data-f="' + f.id + '"]'); if (!el) return;
    el.hidden = !visible(f);
    if (f.kind === 'range') {
      var l = lim(f), inp = $('[data-in]', el), rg = $('[data-rg]', el);
      rg.min = l.min; rg.max = l.max; rg.step = l.step; rg.value = S[f.id];
      if (document.activeElement !== inp) inp.value = showVal(f, S[f.id]);
      var pc = (clampN(S[f.id], l.min, l.max) - l.min) / (l.max - l.min) * 100; rg.style.setProperty('--p', pc + '%');
      $('[data-lo]', el).textContent = l.lo; $('[data-hi]', el).textContent = l.hi;
      if (f.units) $$('[data-unit] button', el).forEach(function (b) { var on = b.dataset.v === S[f.id + '_u']; b.setAttribute('aria-pressed', on); b.classList.toggle('on', on); });
      var m = $('.ds-calc2-hint', el), e = ERR[f.id];
      inp.parentNode.classList.toggle('err', !!e); inp.setAttribute('aria-invalid', !!e);
      m.textContent = e || f.note || ''; m.classList.toggle('err', !!e);
    } else if (f.kind === 'chips') {
      $$('.ds-chips button', el).forEach(function (b) { var on = b.dataset.v === String(S[f.id]); b.setAttribute('aria-pressed', on); b.classList.toggle('on', on); });
    } else if (f.kind === 'select' || f.kind === 'date') {
      var c = $('select,input', el); if (c.value !== String(S[f.id])) c.value = S[f.id];
    }
  };
  var syncAll = function () { FIELDS.forEach(function (f) { if (f.kind === 'rows') { var w = $('[data-rows="' + f.id + '"]'); w.innerHTML = rowsHTML(f); } syncField(f); }); };

  /* ---------- results ---------- */
  var chartEl, lastRes = null;
  var DONUT = function (a, b, labA, labB, big, small) {
    var tot = a + b, pa = tot > 0 ? a / tot * 100 : 0, pb = 100 - pa;
    return '<div class="ds-calc2-dn"><svg viewBox="0 0 42 42" role="img" aria-label="' + esc(labA + ' ' + fmtN(pa, 1) + '%, ' + labB + ' ' + fmtN(pb, 1) + '%') + '"><circle class="t" cx="21" cy="21" r="15.9155"/><circle class="a" cx="21" cy="21" r="15.9155" stroke-dasharray="' + pa.toFixed(3) + ' ' + (100 - pa).toFixed(3) + '" stroke-dashoffset="25"/>' +
      '<circle class="b" cx="21" cy="21" r="15.9155" stroke-dasharray="' + pb.toFixed(3) + ' ' + (100 - pb).toFixed(3) + '" stroke-dashoffset="' + (25 - pa).toFixed(3) + '"/></svg>' +
      '<ul class="ds-calc2-dl"><li><i></i><span>' + labA + '</span><b>' + fmtN(pa, 1) + '%</b></li><li><i class="a"></i><span>' + labB + '</span><b>' + fmtN(pb, 1) + '%</b></li></ul></div>';
  };

  var render = function (res) {
    lastRes = res;
    var C = CFG, h = '', out = res.out, lab = res.label || {};
    var box = $('#c2-res'), msg = res.msg;
    if (msg) { box.innerHTML = '<p class="ds-calc2-ban" role="status">' + esc(msg) + '</p>'; $('#c2-tbl').hidden = true; $('#c2-chartw') && ($('#c2-chartw').hidden = true); return; }
    var hd = C.head, hk = hd.k;
    if (hd.byMode) hk = hd.byMode[S[hd.byMode.field]] || hk;
    h += '<div class="ds-calc2-hl"><span>' + (hd.byMode ? (hd.labels[hk] || hd.l) : (lab[hk] || hd.l)) + '</span><b class="ds-big" data-out="' + hk + '" data-raw="' + out[hk] + '">' + fmt(hd.f, out[hk]) + '</b></div>';
    if (res.banner) h += '<p class="ds-calc2-ban" role="status">' + esc(res.banner) + '</p>';
    var tiles = C.tiles.filter(function (t) { return t.k !== hk && (!t.opt || (res.show || []).indexOf(t.k) > -1); });
    if (tiles.length) h += '<div class="ds-kv ds-calc2-kv">' + tiles.map(function (t) { return '<div><span>' + (lab[t.k] || t.l) + '</span><b data-out="' + t.k + '" data-raw="' + out[t.k] + '"' + (t.f === 'pnl' ? ' class="' + (out[t.k] > 0 ? 'ds-pos' : out[t.k] < 0 ? 'ds-neg' : '') + '"' : '') + '>' + fmt(t.f, out[t.k]) + '</b></div>'; }).join('') + '</div>';
    if (C.split && res.bar) {
      var sp = C.split;
      if (sp.viz === 'donut') h += DONUT(res.bar[0], res.bar[1], sp.a, sp.b);
      else {
        var tot = res.bar[0] + res.bar[1], pa = tot > 0 ? res.bar[0] / tot * 100 : 0;
        h += '<div><div class="ds-split" role="img" aria-label="' + esc(sp.a + ' ' + fmtN(pa, 1) + '%, ' + sp.b + ' ' + fmtN(100 - pa, 1) + '%') + '"><i style="width:' + pa + '%"></i><i style="width:' + (100 - pa) + '%"></i></div><p class="ds-leg"><span><i></i>' + sp.a + '</span><span><i class="a"></i>' + sp.b + '</span></p></div>';
      }
    }
    if (C.matrix) {
      var mx = C.matrix;
      h += '<div class="ds-tw ds-calc2-mx"><table><caption class="ds-sr">' + esc(mx.title) + '</caption><thead><tr><th scope="col">' + esc(mx.title) + '</th>' + mx.cols.map(function (c) { return '<th scope="col">' + c[1] + '</th>'; }).join('') + '</tr></thead><tbody>' +
        mx.rows.map(function (r) { return '<tr><th scope="row">' + r[1] + '</th>' + mx.cols.map(function (c) { var k = r[0] + '_' + c[0]; return '<td data-out="' + k + '" data-raw="' + out[k] + '">' + fmt(r[2], out[k]) + '</td>'; }).join('') + '</tr>'; }).join('') + '</tbody></table></div>';
    }
    (C.groups || []).forEach(function (g) {
      h += '<div class="ds-calc2-g"><h3>' + g.t + '</h3><ul class="ds-lt">' + g.rows.map(function (r) { return '<li>' + (lab[r[0]] || r[1]) + '<b data-out="' + r[0] + '" data-raw="' + out[r[0]] + '"' + (r[2] === 'pnl' ? ' class="' + (out[r[0]] > 0 ? 'ds-pos' : out[r[0]] < 0 ? 'ds-neg' : '') + '"' : '') + '>' + fmt(r[2], out[r[0]]) + '</b></li>'; }).join('') + '</ul></div>';
    });
    if (res.link) h += '<div class="ds-actions" style="margin:0"><a class="ds-btn ds-btn-p" href="' + esc(CFG.sipHref + '?' + res.link.q) + '" data-cta="calc-sip-link">' + esc(res.link.text) + '</a></div>';
    $('#c2-res').innerHTML = h;
    var cw = $('#c2-chartw');
    if (cw) { cw.hidden = !res.chart; if (res.chart) drawChart(res.chart); }
    renderTable(res);
  };

  /* ---------- chart ---------- */
  var drawChart = function (c) {
    var svg = $('#c2-chart'), W = Math.max(280, Math.round(svg.parentNode.clientWidth || 520)), H = W < 420 ? 200 : 230, L = 46, R = 8, T = 10, B = 24, g = '', i, n = c.x.length;
    var cc = CFG.chart || {}, max = 0, a = c.a, b = c.b;
    if (c.type === 'stack') for (i = 0; i < n; i++) max = Math.max(max, a[i] + b[i]); else c.lines.forEach(function (l) { l.y.forEach(function (y) { max = Math.max(max, y); }); });
    if (!(max > 0)) max = 1;
    var Y = function (v) { return T + (H - T - B) * (1 - v / max); }, t;
    svg.setAttribute('viewBox', '0 0 ' + W + ' ' + H); svg.setAttribute('height', H);
    for (t = 0; t <= 4; t++) { var yv = max * t / 4, yy = Y(yv); g += '<line x1="' + L + '" x2="' + (W - R) + '" y1="' + yy + '" y2="' + yy + '" stroke="var(--line)"/><text x="' + (L - 6) + '" y="' + (yy + 4) + '" text-anchor="end">' + (yv ? '₹' + compact(yv) : '0') + '</text>'; }
    var step = n > 24 ? Math.ceil(n / 10) : n > 12 ? 2 : 1;
    if (c.type === 'stack') {
      var bw = (W - L - R) / n;
      if (c.band) { var bx = L + c.band[0] * bw, bwid = (c.band[1] - c.band[0] + 1) * bw; g += '<rect x="' + bx.toFixed(1) + '" y="' + T + '" width="' + bwid.toFixed(1) + '" height="' + (H - B - T) + '" fill="var(--surf)"/><text x="' + (bx + bwid / 2).toFixed(1) + '" y="' + (T + 12) + '" text-anchor="middle">' + (cc.bandLabel || '') + '</text>'; }
      for (i = 0; i < n; i++) {
        var x = L + i * bw + bw * 0.14, w = bw * 0.72, yi = Y(a[i]), yv2 = Y(a[i] + b[i]);
        var inBand = c.band && i >= c.band[0] && i <= c.band[1];
        g += '<g' + (inBand ? ' class="band"' : '') + '><title>' + c.x[i] + ': ' + (cc.a || 'Invested') + ' ' + money(a[i]) + ', ' + (cc.b || 'Returns') + ' ' + money(b[i]) + '</title><rect x="' + x.toFixed(1) + '" y="' + yi.toFixed(1) + '" width="' + w.toFixed(1) + '" height="' + Math.max(0, H - B - yi).toFixed(1) + '" fill="var(--mut)" opacity=".45"/>' +
          '<rect x="' + x.toFixed(1) + '" y="' + yv2.toFixed(1) + '" width="' + w.toFixed(1) + '" height="' + Math.max(0, yi - yv2).toFixed(1) + '" fill="var(--accent)"/></g>';
        if (i % step === step - 1 || i === 0 || i === n - 1 && step === 1) g += '<text x="' + (x + w / 2).toFixed(1) + '" y="' + (H - 6) + '" text-anchor="middle">' + c.x[i] + '</text>';
      }
    } else {
      var X = function (k) { return L + (W - L - R) * (n > 1 ? k / (n - 1) : 0); }, area = '';
      c.lines.forEach(function (l, li) {
        var d = l.y.map(function (y, k) { return (k ? 'L' : 'M') + X(k).toFixed(1) + ' ' + Y(y).toFixed(1); }).join(' ');
        if (li === 0) area = '<path d="' + d + ' L' + X(n - 1).toFixed(1) + ' ' + (H - B) + ' L' + X(0).toFixed(1) + ' ' + (H - B) + ' Z" fill="var(--accent)" opacity=".12"/>';
        g += area + '<path d="' + d + '" fill="none" stroke="' + (l.cls === 'd' ? 'var(--mut)' : 'var(--accent)') + '" stroke-width="2" stroke-linejoin="round"' + (l.cls === 'd' ? ' stroke-dasharray="5 4"' : '') + '/>'; area = '';
      });
      for (i = 0; i < n; i += step) g += '<text x="' + X(i).toFixed(1) + '" y="' + (H - 6) + '" text-anchor="' + (i === 0 ? 'start' : 'middle') + '">' + c.x[i] + '</text>';
      if (c.mark != null) { var mx = X(c.mark); g += '<line x1="' + mx + '" x2="' + mx + '" y1="' + T + '" y2="' + (H - B) + '" stroke="var(--mut)" stroke-dasharray="4 4"/><text x="' + (mx + 4) + '" y="' + (T + 10) + '">' + (c.markLabel || '') + '</text>'; }
    }
    svg.innerHTML = g;
    var last = c.type === 'stack' ? a[n - 1] + b[n - 1] : c.lines[0].y[n - 1];
    svg.setAttribute('aria-label', (cc.title || 'Chart') + '. Final value ' + money(last) + ' at ' + c.x[n - 1] + '.');
  };

  /* ---------- table ---------- */
  var tbl = function (cap, heads, rows, fm) {
    return '<div class="ds-tw"><table><caption class="ds-sr">' + esc(cap) + '</caption><thead><tr>' + heads.map(function (x, i) { return '<th scope="col">' + x + '</th>'; }).join('') + '</tr></thead><tbody>' +
      rows.map(function (r) { return '<tr><th scope="row">' + (fm[0] === 'str' ? r[0] : fmt(fm[0], r[0])) + '</th>' + r.slice(1).map(function (c, j) { return '<td' + (fm[j + 1] === 'pnl' ? ' class="' + (c > 0 ? 'ds-pos' : c < 0 ? 'ds-neg' : '') + '"' : '') + '>' + fmt(fm[j + 1], c) + '</td>'; }).join('') + '</tr>'; }).join('') + '</tbody></table></div>';
  };
  var amortView = 'year', slabView = 'new';
  var renderTable = function (res) {
    var T = CFG.table, host = $('#c2-tbl'); if (!T) return;
    var body = $('#c2-tbody'), h = '';
    if (T.type === 'amort' && res.amort) {
      h += '<div class="ds-chips ds-calc2-view" role="group" aria-label="Schedule view"><button type="button" data-view="year" aria-pressed="' + (amortView === 'year') + '"' + (amortView === 'year' ? ' class="on"' : '') + '>Yearly</button><button type="button" data-view="month" aria-pressed="' + (amortView === 'month') + '"' + (amortView === 'month' ? ' class="on"' : '') + '>Monthly</button></div>';
      if (amortView === 'year') {
        h += tbl('Yearly loan repayment schedule', ['Year', 'Principal paid', 'Interest paid', 'Total payment', 'Balance', 'Loan repaid'], res.amort.map(function (Y) { return [String(Y.y), Y.p, Y.i, Y.tot, Y.bal, Y.pct]; }), ['str', 'inr', 'inr', 'inr', 'inr', 'pct1']);
      } else {
        h += '<div class="ds-calc2-yrs">' + res.amort.map(function (Y, k) {
          return '<details class="ds-calc2-yr"' + (k === 0 ? ' open' : '') + '><summary><b>' + Y.y + '</b><span>Paid ' + money(Y.tot) + '</span><span>Balance ' + money(Y.bal) + '</span></summary>' +
            tbl('Monthly schedule for ' + Y.y, ['Month', 'Principal paid', 'Interest paid', 'Total payment', 'Balance'], Y.rows, ['str', 'inr', 'inr', 'inr', 'inr']) + '</details>';
        }).join('') + '</div>';
      }
    } else if (T.type === 'slabs' && res.slabs) {
      h += '<div class="ds-chips ds-calc2-view" role="group" aria-label="Tax regime"><button type="button" data-view="new" aria-pressed="' + (slabView === 'new') + '"' + (slabView === 'new' ? ' class="on"' : '') + '>New regime</button><button type="button" data-view="old" aria-pressed="' + (slabView === 'old') + '"' + (slabView === 'old' ? ' class="on"' : '') + '>Old regime</button></div>';
      h += tbl('Slab-wise tax computation, ' + (slabView === 'new' ? 'new' : 'old') + ' regime', ['Income slab', 'Rate', 'Taxable amount', 'Tax'], res.slabs[slabView].map(function (r) { return [r[0], r[1], r[2], r[3]]; }), ['str', 'pct1', 'inr', 'inr']);
    } else if (res.rows && res.rows.length) {
      h += tbl(T.title, T.cols.map(function (c) { return c[0]; }), res.rows, T.cols.map(function (c) { return c[1]; }));
    } else { host.hidden = true; return; }
    host.hidden = false; body.innerHTML = h;
  };

  /* ---------- compute + state persistence ---------- */
  var summary = function () {
    var res = lastRes, C = CFG, lines = [C.name + ' (Indiabulls Securities)'];
    FIELDS.forEach(function (f) {
      if (!visible(f)) return;
      if (f.kind === 'range') lines.push(f.label + ': ' + (f.pre || '') + showVal(f, S[f.id]) + (f.post ? ' ' + f.post : '') + (f.units ? ' (' + (S[f.id + '_u'] === 'm' ? 'months' : 'years') + ')' : ''));
      else if (f.kind === 'chips' || f.kind === 'select') lines.push(f.label + ': ' + (f.opts.filter(function (o) { return o[0] === S[f.id]; })[0] || ['', S[f.id]])[1]);
    });
    if (res && res.out) {
      var hk = CFG.head.byMode ? CFG.head.byMode[S[CFG.head.byMode.field]] : CFG.head.k;
      lines.push('Result, ' + (CFG.head.byMode ? CFG.head.labels[hk] : (res.label && res.label[hk]) || CFG.head.l) + ': ' + fmt(CFG.head.f, res.out[hk]));
      CFG.tiles.forEach(function (t) { if (t.k !== hk && res.out[t.k] != null && (!t.opt || (res.show || []).indexOf(t.k) > -1)) lines.push((res.label && res.label[t.k] || t.l) + ': ' + fmt(t.f, res.out[t.k])); });
    }
    lines.push('Estimate only. ' + location.href.split('#')[0]);
    return lines.join('\n');
  };
  var persist = function () {
    var p = [];
    FIELDS.forEach(function (f) {
      if (f.kind === 'rows') { if (JSON.stringify(S[f.id]) !== JSON.stringify(DEF[f.id])) p.push(f.id + '=' + encodeURIComponent(JSON.stringify(S[f.id]))); }
      else { if (S[f.id] !== DEF[f.id]) p.push(f.id + '=' + encodeURIComponent(S[f.id])); if (f.units && S[f.id + '_u'] !== DEF[f.id + '_u']) p.push(f.id + '_u=' + S[f.id + '_u']); }
    });
    try { history.replaceState(null, '', location.pathname + location.search + (p.length ? '#' + p.join('&') : '')); } catch (e) {}
  };
  var restore = function () {
    var hs = location.hash.slice(1); if (!hs) return;
    hs.split('&').forEach(function (kv) {
      var i = kv.indexOf('='), k = kv.slice(0, i), val = decodeURIComponent(kv.slice(i + 1)), f = fieldById(k.replace(/_u$/, ''));
      if (!f) return;
      if (/_u$/.test(k)) { if (f.units && f.units.opts.some(function (o) { return o[0] === val; })) S[k] = val; return; }
      if (f.kind === 'range') S[k] = clampField(f, num(val));
      else if (f.kind === 'rows') { try { var a = JSON.parse(val); if (Array.isArray(a) && a.length) S[k] = a; } catch (e) {} }
      else if (f.kind === 'date') { if (/^\d{4}-\d{2}-\d{2}$/.test(val)) S[k] = val; }
      else if (f.opts.some(function (o) { return o[0] === val; })) S[k] = val;
    });
  };
  var timer;
  var update = function (skipSync) {
    // numeric state for rows
    var v = {};
    Object.keys(S).forEach(function (k) { v[k] = S[k]; });
    FIELDS.forEach(function (f) { if (f.kind === 'rows') v[f.id] = S[f.id].map(function (r) { var o = {}; Object.keys(r).forEach(function (c) { var col = f.cols.filter(function (x) { return x.id === c; })[0]; o[c] = col && col.type === 'select' ? r[c] : (num(r[c]) || 0); }); return o; }); });
    var res = F[CFG.type](v);
    if (!skipSync) FIELDS.forEach(syncField); else FIELDS.forEach(function (f) { var el = $('[data-f="' + f.id + '"]'); if (el) el.hidden = !visible(f); });
    render(res);
    clearTimeout(timer); timer = setTimeout(persist, 250);
    document.dispatchEvent(new CustomEvent('c2update', { detail: res }));
  };

  /* ---------- events ---------- */
  var form = $('#c2-form');
  buildForm();
  restore();
  syncAll();
  var setMsg = function (t, ok) { var m = $('#c2-msg'); m.textContent = t; m.classList.toggle('ok', !!ok); clearTimeout(setMsg.t); if (t) setMsg.t = setTimeout(function () { m.textContent = ''; }, 3500); };

  form.addEventListener('input', function (e) {
    var t = e.target, f;
    if (t.matches('[data-rg]')) { f = fieldById(t.closest('[data-f]').dataset.f); S[f.id] = clampField(f, parseFloat(t.value)); delete ERR[f.id]; $('[data-in]', t.closest('[data-f]')).value = showVal(f, S[f.id]); update(); }
    else if (t.matches('[data-in]')) {
      f = fieldById(t.closest('[data-f]').dataset.f); var x = num(t.value), l = lim(f);
      if (isNaN(x) || x < l.min || x > l.hmax) { ERR[f.id] = 'Enter a value between ' + (f.pre || '') + fmtN(l.min, l.min % 1 ? 2 : 0) + (f.post ? f.post : '') + ' and ' + (f.pre || '') + fmtN(l.hmax, l.hmax % 1 ? 2 : 0) + (f.post ? f.post : '') + '.'; }
      else delete ERR[f.id];
      S[f.id] = clampField(f, x); var rg = $('[data-rg]', t.closest('[data-f]')); rg.value = S[f.id]; rg.style.setProperty('--p', (clampN(S[f.id], +rg.min, +rg.max) - rg.min) / (rg.max - rg.min) * 100 + '%'); update(true); syncErr(f);
    }
    else if (t.matches('[data-r]')) { var rf = fieldById(t.dataset.r); S[rf.id][+t.dataset.i][t.dataset.c] = t.value; update(true); }
  });
  var syncErr = function (f) { var el = $('[data-f="' + f.id + '"]'), inp = $('[data-in]', el), m = $('.ds-calc2-hint', el), e = ERR[f.id]; inp.parentNode.classList.toggle('err', !!e); inp.setAttribute('aria-invalid', !!e); m.textContent = e || f.note || ''; m.classList.toggle('err', !!e); };
  form.addEventListener('change', function (e) {
    var t = e.target, f;
    if (t.matches('[data-in]')) { f = fieldById(t.closest('[data-f]').dataset.f); delete ERR[f.id]; S[f.id] = clampField(f, num(t.value)); update(); }
    else if (t.matches('select[id^="c2-"],input[type=date]')) { f = fieldById(t.closest('[data-f]').dataset.f); S[f.id] = t.value; update(); }
    else if (t.matches('select[data-r]')) { S[t.dataset.r][+t.dataset.i][t.dataset.c] = t.value; update(true); }
  });
  form.addEventListener('focusout', function (e) {
    var t = e.target; if (t.matches('[data-in]')) { var f = fieldById(t.closest('[data-f]').dataset.f); delete ERR[f.id]; S[f.id] = clampField(f, num(t.value)); update(); }
  });
  form.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return;
    var wrap = b.closest('[data-f]'), f = wrap && fieldById(wrap.dataset.f);
    if (b.closest('[data-unit]')) {
      var nu = b.dataset.v, ou = S[f.id + '_u']; if (nu === ou) return;
      S[f.id + '_u'] = nu; S[f.id] = clampField(f, nu === 'm' ? S[f.id] * 12 : S[f.id] / 12); delete ERR[f.id]; update();
    } else if (b.matches('.ds-chips button') && f && f.kind === 'chips') {
      S[f.id] = b.dataset.v;
      if (f.presets && f.presets[b.dataset.v]) { var pr = f.presets[b.dataset.v]; Object.keys(pr).forEach(function (k) { S[k] = clampField(fieldById(k), pr[k]); }); }
      update();
    } else if (b.matches('[data-add]')) {
      var rf = fieldById(b.dataset.add); if (S[rf.id].length >= (rf.maxRows || 20)) return;
      var nr = {}; rf.cols.forEach(function (c) { nr[c.id] = c.type === 'select' ? c.opts[0][0] : ''; }); if (rf.addDefault) Object.keys(rf.addDefault).forEach(function (k) { nr[k] = rf.addDefault[k]; });
      S[rf.id].push(nr); $('[data-rows="' + rf.id + '"]').innerHTML = rowsHTML(rf); update(true);
      var ins = $$('[data-rows="' + rf.id + '"] .ds-calc2-row:last-child input'); if (ins[0]) ins[0].focus();
    } else if (b.matches('[data-rm]')) {
      var rm = fieldById(b.dataset.rm); if (S[rm.id].length <= (rm.minRows || 1)) return;
      S[rm.id].splice(+b.dataset.i, 1); $('[data-rows="' + rm.id + '"]').innerHTML = rowsHTML(rm); update(true);
    }
  });
  $('#c2-tbl').addEventListener('click', function (e) {
    var b = e.target.closest('[data-view]'); if (!b) return;
    if (CFG.table.type === 'amort') amortView = b.dataset.view; else slabView = b.dataset.view;
    renderTable(lastRes);
  });
  var copy = function (txt, okMsg) {
    var done = function () { setMsg(okMsg, true); };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(txt).then(done, function () { fallback(); }); else fallback();
    function fallback() { var ta = document.createElement('textarea'); ta.value = txt; ta.setAttribute('readonly', ''); ta.style.position = 'fixed'; ta.style.opacity = '0'; document.body.appendChild(ta); ta.select(); try { document.execCommand('copy'); done(); } catch (er) { setMsg('Copy is not available in this browser.'); } document.body.removeChild(ta); }
  };
  $('#c2-copy').addEventListener('click', function () { copy(summary(), 'Result copied.'); });
  $('#c2-share').addEventListener('click', function () {
    persist();
    var data = { title: CFG.name, text: summary().split('\n').slice(0, -1).join('\n'), url: location.href };
    if (navigator.share) navigator.share(data).catch(function () {}); else copy(location.href, 'Link copied. It opens with your numbers.');
  });
  $('#c2-reset').addEventListener('click', function () { resetState(); ERR = {}; amortView = 'year'; syncAll(); update(); setMsg('Reset to the default numbers.', true); });
  window.addEventListener('resize', function () { if (lastRes && lastRes.chart) drawChart(lastRes.chart); });
  if (window.ResizeObserver) new ResizeObserver(function () { if (lastRes && lastRes.chart) drawChart(lastRes.chart); }).observe($('#c2-chartw'));

  // default expiry for the Greeks calculator: seven days out
  if (CFG.type === 'greeks' && !location.hash) { var d = new Date(); d.setDate(d.getDate() + 7); var iso = d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); DEF.expiry = iso; S.expiry = iso; syncAll(); }
  root.classList.add('ready');
  update();
  window.IBCALC = { state: S, compute: function (v) { return F[CFG.type](v); } };
})();
