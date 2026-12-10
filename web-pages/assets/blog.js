/* Blog: reading progress, table of contents, copy and share, and the article list (search, filters, sort, load more). No dependencies. */
(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
  var raf = window.requestAnimationFrame || function (f) { return setTimeout(f, 16); };

  /* ---------- article: progress bar + contents highlight ---------- */
  var body = $('#art-body'), bar = $('.ds-art-prog i');
  if (body) {
    var heads = $$('[data-toc]', body), links = $$('.ds-art-toc a'), tick = false, curId = '';
    var update = function () {
      tick = false;
      var r = body.getBoundingClientRect(), vh = window.innerHeight;
      var total = r.height - vh * 0.6;
      var p = total > 0 ? Math.min(1, Math.max(0, (-r.top + 80) / total)) : (r.top < 0 ? 1 : 0);
      if (bar) bar.style.width = (p * 100).toFixed(1) + '%';
      var id = '';
      for (var i = 0; i < heads.length; i++) { if (heads[i].getBoundingClientRect().top <= 120) id = heads[i].id; else break; }
      if (id !== curId) {
        curId = id;
        links.forEach(function (a) {
          var on = id && a.getAttribute('href') === '#' + id;
          if (on) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current');
          if (on && a.closest('.ds-rail')) {
            var box = a.closest('ol');
            if (box && box.scrollHeight > box.clientHeight) box.scrollTop = a.offsetTop - box.clientHeight / 2 + a.offsetHeight / 2;
          }
        });
      }
    };
    var onScroll = function () { if (!tick) { tick = true; raf(update); } };
    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', onScroll);
    update();
    links.forEach(function (a) {
      a.addEventListener('click', function () { var d = a.closest('details'); if (d) setTimeout(function () { d.open = false; }, 0); });
    });
  }

  /* ---------- share: copy link + native share ---------- */
  $$('[data-share]').forEach(function (box) {
    var url = box.getAttribute('data-url') || location.href, title = box.getAttribute('data-title') || document.title;
    var msg = $('.ds-art-copied', box), cp = $('[data-copy]', box), nat = $('[data-native]', box), t;
    var say = function (m, ok) {
      if (msg) msg.textContent = m;
      if (cp) cp.classList.toggle('ok', !!ok);
      clearTimeout(t); t = setTimeout(function () { if (msg) msg.textContent = ''; if (cp) cp.classList.remove('ok'); }, 2400);
    };
    if (cp) cp.addEventListener('click', function () {
      var done = function () { say('Link copied', true); };
      var fallback = function () {
        var ta = document.createElement('textarea'); ta.value = url; ta.setAttribute('readonly', ''); ta.style.position = 'fixed'; ta.style.opacity = '0';
        document.body.appendChild(ta); ta.select();
        try { document.execCommand('copy') ? done() : say('Could not copy. Copy the address from your browser.'); } catch (e) { say('Could not copy. Copy the address from your browser.'); }
        document.body.removeChild(ta);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url).then(done, fallback); else fallback();
    });
    if (nat && navigator.share) {
      nat.hidden = false;
      nat.addEventListener('click', function () { navigator.share({ title: title, url: url }).catch(function () {}); });
    }
  });


  /* ---------- payoff simulator (F&O strategy articles) ---------- */
  var SIMS = $$('[data-sim]');
  if (SIMS.length) (function () {
    var NF = new Intl.NumberFormat('en-IN', { maximumFractionDigits: 0 });
    var inr = function (n) { return (n < 0 ? '-' : n > 0 ? '+' : '') + '₹' + NF.format(Math.abs(Math.round(n))); };
    var inr0 = function (n) { return '₹' + NF.format(Math.round(n)); };
    var LBL = { spot: 'Index price', strike: 'Strike', strikeS: 'Sold strike', strikeL: 'Lower strike', strikeH: 'Higher strike', strikeM: 'Middle strike', strikePL: 'Bought put strike', strikePS: 'Sold put strike',
      strikeCS: 'Sold call strike', strikeCL: 'Bought call strike', prem: 'Premium', premS: 'Sold premium', premL: 'Lower-strike premium', premH: 'Higher-strike premium', premM: 'Middle premium',
      premPL: 'Bought put premium', premPS: 'Sold put premium', premCS: 'Sold call premium', premCL: 'Bought call premium', callP: 'Call premium', putP: 'Put premium', callK: 'Call strike', putK: 'Put strike',
      spotBuy: 'Buy price', spotSell: 'Sell price', netCr: 'Net credit', totalCr: 'Total credit', wingW: 'Wing width', nearP: 'Near-leg premium', farP: 'Far-leg premium', nearK: 'Near-leg strike',
      farK: 'Far-leg strike', iv: 'Implied volatility (%)', daysFarRemaining: 'Days left on far leg', lot: 'Lot size', exit: 'Price at exit' };
    var cdf = function (x) { var t = 1 / (1 + 0.2316419 * Math.abs(x)), d = 0.3989423 * Math.exp(-x * x / 2), p = d * t * (0.3193815 + t * (-0.3565638 + t * (1.781478 + t * (-1.821256 + t * 1.330274)))); return x > 0 ? 1 - p : p; };
    var bs = function (S, K, T, iv) { if (T <= 0 || iv <= 0 || S <= 0) return Math.max(S - K, 0); var s = iv / 100, r = 0.07, d1 = (Math.log(S / K) + (r + s * s / 2) * T) / (s * Math.sqrt(T)); return S * cdf(d1) - K * Math.exp(-r * T) * cdf(d1 - s * Math.sqrt(T)); };
    var C = function (k, p, q, S) { return q * (Math.max(S - k, 0) - p); };
    var P = function (k, p, q, S) { return q * (Math.max(k - S, 0) - p); };
    var PAY = {
      'long-call': function (v, S) { return C(v.strike, v.prem, 1, S); },
      'short-call': function (v, S) { return C(v.strike, v.prem, -1, S); },
      'long-put': function (v, S) { return P(v.strike, v.prem, 1, S); },
      'short-put': function (v, S) { return P(v.strike, v.prem, -1, S); },
      'bull-call-spread': function (v, S) { return C(v.strikeL, v.premL, 1, S) + C(v.strikeH, v.premH, -1, S); },
      'bear-call-spread': function (v, S) { return C(v.strikeS, v.premS, -1, S) + C(v.strikeH, v.premH, 1, S); },
      'bull-put-spread': function (v, S) { return P(v.strikeS, v.premS, -1, S) + P(v.strikeL, v.premL, 1, S); },
      'bear-put-spread': function (v, S) { return P(v.strikeH, v.premH, 1, S) + P(v.strikeL, v.premL, -1, S); },
      'long-straddle': function (v, S) { return C(v.spot, v.callP, 1, S) + P(v.spot, v.putP, 1, S); },
      'short-straddle': function (v, S) { return C(v.spot, v.callP, -1, S) + P(v.spot, v.putP, -1, S); },
      'long-strangle': function (v, S) { return C(v.callK, v.callP, 1, S) + P(v.putK, v.putP, 1, S); },
      'short-strangle': function (v, S) { return C(v.callK, v.callP, -1, S) + P(v.putK, v.putP, -1, S); },
      'strap': function (v, S) { return C(v.strike, v.callP, 2, S) + P(v.strike, v.putP, 1, S); },
      'strip': function (v, S) { return C(v.strike, v.callP, 1, S) + P(v.strike, v.putP, 2, S); },
      'long-call-butterfly': function (v, S) { return C(v.strikeL, v.premL, 1, S) + C(v.strikeM, v.premM, -2, S) + C(v.strikeH, v.premH, 1, S); },
      'short-call-butterfly': function (v, S) { return C(v.strikeL, v.premL, -1, S) + C(v.strikeM, v.premM, 2, S) + C(v.strikeH, v.premH, -1, S); },
      'short-put-butterfly': function (v, S) { return P(v.strikeH, v.premH, -1, S) + P(v.strikeM, v.premM, 2, S) + P(v.strikeL, v.premL, -1, S); },
      'iron-condor': function (v, S) { return P(v.strikePL, v.premPL, 1, S) + P(v.strikePS, v.premPS, -1, S) + C(v.strikeCS, v.premCS, -1, S) + C(v.strikeCL, v.premCL, 1, S); },
      'iron-butterfly': function (v, S) { return v.totalCr - Math.max(S - v.strike, 0) - Math.max(v.strike - S, 0) + Math.max(S - v.strike - v.wingW, 0) + Math.max(v.strike - v.wingW - S, 0); },
      'covered-call': function (v, S) { return (S - v.spotBuy) + C(v.strike, v.prem, -1, S); },
      'covered-put': function (v, S) { return (v.spotSell - S) + P(v.strike, v.prem, -1, S); },
      'protective-put': function (v, S) { return (S - v.spotBuy) + P(v.strike, v.prem, 1, S); },
      'collar': function (v, S) { return (S - v.spotBuy) + P(v.putK, v.putP, 1, S) + C(v.callK, v.callP, -1, S); },
      'call-ratio-spread': function (v, S) { return Math.max(S - v.strikeL, 0) - 2 * Math.max(S - v.strikeH, 0) + v.netCr; },
      'put-ratio-spread': function (v, S) { return Math.max(v.strikeH - S, 0) - 2 * Math.max(v.strikeL - S, 0) + v.netCr; },
      'calendar-spread': function (v, S) { return bs(S, v.strike, v.daysFarRemaining / 365, v.iv) - v.farP + v.nearP - Math.max(S - v.strike, 0); },
      'diagonal-spread': function (v, S) { return bs(S, v.farK, v.daysFarRemaining / 365, v.iv) - v.farP + v.nearP - Math.max(S - v.nearK, 0); }
    };
    var NS = 'http://www.w3.org/2000/svg';
    SIMS.forEach(function (box, n) {
      var cfg; try { cfg = JSON.parse(box.getAttribute('data-sim')); } catch (e) { return; }
      var fn = PAY[cfg.slug]; if (!fn) return;
      var def = cfg.vals, v = {}, id = 'sim' + n, keys = Object.keys(def);
      keys.forEach(function (k) { v[k] = +def[k]; });
      var order = keys.filter(function (k) { return k !== 'exit' && k !== 'lot'; }).concat(['lot', 'exit']);
      var h = '<div class="ds-art-simf">';
      order.forEach(function (k) {
        h += '<div class="ds-fld"><div class="ds-fh"><label for="' + id + '-' + k + '">' + (LBL[k] || k) + '</label><div class="ds-in"><input id="' + id + '-' + k + '" data-k="' + k + '" type="text" inputmode="decimal" value="' + def[k] + '" autocomplete="off"></div></div></div>';
      });
      h += '</div><div class="ds-fld"><div class="ds-fh"><label for="' + id + '-rng">Move the price at exit</label></div><input class="ds-range" id="' + id + '-rng" type="range" aria-label="Price at exit slider"></div>' +
        '<div class="ds-kv ds-art-simr" role="status" aria-live="polite"></div><svg class="ds-chart ds-art-simc" viewBox="0 0 640 260" role="img" aria-label="Payoff at expiry"></svg>' +
        '<p class="ds-note">Payoff at expiry for the example in this article, per lot, before brokerage and taxes. Change the inputs to test your own numbers. Illustration only, not a quote or advice.' +
        (cfg.slug === 'calendar-spread' || cfg.slug === 'diagonal-spread' ? ' The far leg is valued with the Black-Scholes model at the volatility you enter.' : '') +
        ' <button type="button" class="ds-art-reset">Reset to the example</button></p>';
      box.innerHTML = h;
      var res = $('.ds-art-simr', box), svg = $('.ds-art-simc', box), rng = $('.ds-range', box), msg = '';
      var pnl = function (S) { return fn(v, S) * v.lot; };
      var bounds = function () {
        var a = [], b = [];
        keys.forEach(function (k) { if (/^(spot|strike|callK|putK|nearK|farK|exit)/.test(k) && isFinite(v[k]) && v[k] > 0) a.push(v[k]); });
        var lo = Math.min.apply(null, a), hi = Math.max.apply(null, a), mid = v.spot || (lo + hi) / 2;
        lo = Math.max(1, Math.min(lo * 0.97, mid * 0.94)); hi = Math.max(hi * 1.03, mid * 1.06);
        return [lo, hi];
      };
      function draw() {
        var bd = bounds(), lo = bd[0], hi = bd[1], N = 160, xs = [], ys = [], i, S;
        for (i = 0; i <= N; i++) { S = lo + (hi - lo) * i / N; xs.push(S); ys.push(pnl(S)); }
        /* whole-range stats: from price 0 to 3x the top of the chart */
        var best = -Infinity, worst = Infinity, M = 1500, top = hi * 3, be = [], prev = null, ps = null;
        for (i = 0; i <= M; i++) {
          S = top * i / M; var y = pnl(S);
          if (y > best) best = y; if (y < worst) worst = y;
          if (prev !== null && ((prev < 0 && y >= 0) || (prev > 0 && y <= 0))) be.push(S - (top / M) * y / ((y - prev) || 1));
          prev = y; ps = y;
        }
        var slope = pnl(top) - pnl(top * 0.98);
        var upUnl = slope > 0.5, dnUnl = slope < -0.5;
        var exitV = pnl(v.exit);
        var eps = 0.5, cls = exitV > eps ? 'up' : exitV < -eps ? 'dn' : 'nt';
        res.innerHTML = '<div><span>Profit or loss at exit</span><b class="ds-chg ' + cls + '" style="margin-top:4px">' + (exitV > eps ? '▲ ' : exitV < -eps ? '▼ ' : '') + inr(exitV) + '</b></div>' +
          '<div><span>Max profit</span><b>' + (upUnl ? 'Unlimited' : inr0(Math.max(best, 0))) + '</b></div>' +
          '<div><span>Max loss</span><b>' + (dnUnl ? 'Unlimited' : worst < 0 ? inr(worst) : inr0(0)) + '</b></div>' +
          '<div><span>Breakeven' + (be.length > 1 ? 's' : '') + '</span><b>' + (be.length ? be.slice(0, 3).map(function (x) { return NF.format(Math.round(x)); }).join(' and ') : 'None in range') + '</b></div>';
        /* chart */
        var W = 640, H = 260, L = 56, R = 16, T = 16, B = 32, ymin = Math.min.apply(null, ys), ymax = Math.max.apply(null, ys);
        if (ymax - ymin < 1) { ymax += 1; ymin -= 1; }
        var pad = (ymax - ymin) * 0.1; ymin = Math.min(ymin - pad, 0 - pad * 0.2); ymax = Math.max(ymax + pad, 0 + pad * 0.2);
        var X = function (x) { return L + (x - lo) / (hi - lo) * (W - L - R); }, Y = function (y) { return T + (ymax - y) / (ymax - ymin) * (H - T - B); };
        var pts = xs.map(function (x, j) { return X(x).toFixed(1) + ',' + Y(ys[j]).toFixed(1); }), z = Y(0).toFixed(1);
        var area = 'M' + X(lo).toFixed(1) + ',' + z + ' L' + pts.join(' L') + ' L' + X(hi).toFixed(1) + ',' + z + ' Z';
        var comp = function (v2) { return v2 >= 1e5 ? (v2 / 1e5).toFixed(v2 % 1e5 ? 1 : 0) + 'L' : v2 >= 1e3 ? (v2 / 1e3).toFixed(v2 % 1e3 ? 1 : 0) + 'k' : String(Math.round(v2)); };
        var g = '<defs><clipPath id="' + id + 'a"><rect x="' + L + '" y="' + T + '" width="' + (W - L - R) + '" height="' + Math.max(0, Y(0) - T).toFixed(1) + '"/></clipPath><clipPath id="' + id + 'b"><rect x="' + L + '" y="' + Y(0).toFixed(1) + '" width="' + (W - L - R) + '" height="' + Math.max(0, H - B - Y(0)).toFixed(1) + '"/></clipPath></defs>' +
          '<path class="p" d="' + area + '" clip-path="url(#' + id + 'a)"/><path class="n" d="' + area + '" clip-path="url(#' + id + 'b)"/>';
        [ymax, 0, ymin].forEach(function (t, j) { var yy = Y(t); g += '<line class="g" x1="' + L + '" x2="' + (W - R) + '" y1="' + yy.toFixed(1) + '" y2="' + yy.toFixed(1) + '"' + (t === 0 ? ' data-zero="1"' : '') + '/><text x="' + (L - 6) + '" y="' + (yy + 4).toFixed(1) + '" text-anchor="end">' + (t < 0 ? '-' : '') + comp(Math.abs(t)) + '</text>'; });
        for (i = 0; i < 5; i++) { var xv = lo + (hi - lo) * i / 4; g += '<text x="' + X(xv).toFixed(1) + '" y="' + (H - 10) + '" text-anchor="' + (i === 0 ? 'start' : i === 4 ? 'end' : 'middle') + '">' + NF.format(Math.round(xv)) + '</text>'; }
        if (v.spot >= lo && v.spot <= hi) g += '<line class="m" x1="' + X(v.spot).toFixed(1) + '" x2="' + X(v.spot).toFixed(1) + '" y1="' + T + '" y2="' + (H - B) + '"/><text x="' + (X(v.spot) + 4).toFixed(1) + '" y="' + (T + 10) + '">Spot</text>';
        g += '<polyline class="l" points="' + pts.join(' ') + '"/>';
        var ex = Math.min(hi, Math.max(lo, v.exit)); g += '<circle class="d" cx="' + X(ex).toFixed(1) + '" cy="' + Y(pnl(ex)).toFixed(1) + '" r="5"/>';
        svg.innerHTML = g;
        rng.min = Math.round(lo); rng.max = Math.round(hi); rng.step = Math.max(1, Math.round((hi - lo) / 400)); rng.value = Math.round(ex);
      }
      var parse = function (s) { s = String(s).replace(/[₹,\s]/g, ''); return s !== '' && isFinite(s) ? +s : NaN; };
      $$('input[data-k]', box).forEach(function (inp) {
        inp.addEventListener('input', function () {
          var x = parse(inp.value), k = inp.getAttribute('data-k'), bad = isNaN(x) || x < 0 || (k === 'lot' && x < 1);
          inp.closest('.ds-in').classList.toggle('err', bad);
          if (!bad) { v[k] = x; draw(); }
        });
      });
      rng.addEventListener('input', function () { v.exit = +rng.value; var e = $('#' + id + '-exit', box); if (e) { e.value = rng.value; e.closest('.ds-in').classList.remove('err'); } draw(); });
      $('.ds-art-reset', box).addEventListener('click', function () { keys.forEach(function (k) { v[k] = +def[k]; var e = $('#' + id + '-' + k, box); if (e) { e.value = def[k]; e.closest('.ds-in').classList.remove('err'); } }); draw(); });
      draw();
    });
  })();

  /* ---------- article list ---------- */
  var D = window.IB_BLOG, root = $('[data-hub]');
  if (!D || !root) return;
  var IMG = 'https://storage.googleapis.com/indiabullssecurities/uploads/blogs/images/';
  var MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  var PAGE = +root.getAttribute('data-page') || 12, fixedAuthor = root.getAttribute('data-author') || '';
  var el = function (id) { return document.getElementById(id); };
  var qI = el('hub-q'), catS = el('hub-cat'), autS = el('hub-author'), sortS = el('hub-sort'), chipsB = el('hub-chips'),
      grid = el('hub-grid'), state = el('hub-state'), more = el('hub-more'), moreB = el('hub-morebtn'), moreN = el('hub-morenote'), clr = el('hub-clear');
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var dl = function (iso) { var p = (iso || '').split('-'); return p.length === 3 ? (+p[2]) + ' ' + MON[+p[1] - 1] + ' ' + p[0] : ''; };
  var items = D.i.map(function (r) {
    return { f: r[0], t: r[1], d: r[2], c: r[3].map(function (i) { return D.c[i]; }), p: r[4], m: r[5], img: r[6] ? (/^https?:/.test(r[6]) ? r[6] : IMG + r[6]) : '', a: D.a[r[7]] ? D.a[r[7]][0] : '', ai: r[7] };
  });
  items.forEach(function (x) { x.s = (x.t + ' ' + x.d + ' ' + x.c.join(' ')).toLowerCase(); });
  var S = { q: '', cat: '', author: fixedAuthor, sort: 'new', n: PAGE };

  function card(x) {
    var meta = [dl(x.p), x.m ? x.m + ' min read' : ''].filter(Boolean).join(' · ');
    return '<a class="ds-card ds-art-card" href="' + esc(x.f) + '"><span class="ds-art-th">' + (x.img ? '<img src="' + esc(x.img) + '" alt="" loading="lazy" width="489" height="250">' : '') + '</span>' +
      '<span class="ds-art-ct">' + (x.c[0] ? '<span class="ds-tag">' + esc(x.c[0]) + '</span>' : '') + '<h3>' + esc(x.t) + '</h3>' + (x.d ? '<p>' + esc(x.d) + '</p>' : '') +
      '<span class="ds-art-mt">' + esc(meta) + '</span></span></a>';
  }
  function filtered() {
    var toks = S.q.toLowerCase().split(/\s+/).filter(Boolean);
    var out = items.filter(function (x) {
      if (S.cat && x.c.indexOf(S.cat) < 0) return false;
      if (S.author && (D.a[x.ai] ? D.a[x.ai][0] : '') !== S.author) return false;
      for (var i = 0; i < toks.length; i++) if (x.s.indexOf(toks[i]) < 0) return false;
      return true;
    });
    if (S.sort === 'old') out = out.slice().sort(function (a, b) { return a.p < b.p ? -1 : a.p > b.p ? 1 : 0; });
    else if (S.sort === 'quick') out = out.slice().sort(function (a, b) { return (a.m || 99) - (b.m || 99) || (a.p < b.p ? 1 : -1); });
    return out;
  }
  function sync() {
    if (chipsB) $$('button', chipsB).forEach(function (b) { var on = b.getAttribute('data-v') === S.cat; b.setAttribute('aria-pressed', on); b.classList.toggle('on', on); });
    if (catS) catS.value = S.cat;
    if (autS) autS.value = S.author;
    if (sortS) sortS.value = S.sort;
    if (qI && qI.value !== S.q) qI.value = S.q;
  }
  function url() {
    if (!window.history || !history.replaceState || root.hasAttribute('data-nourl')) return;
    var p = [];
    if (S.q) p.push('q=' + encodeURIComponent(S.q));
    if (S.cat) p.push('cat=' + encodeURIComponent(S.cat));
    if (!fixedAuthor && S.author) p.push('author=' + encodeURIComponent(S.author));
    if (S.sort !== 'new') p.push('sort=' + S.sort);
    try { history.replaceState(null, '', location.pathname + (p.length ? '?' + p.join('&') : '')); } catch (e) {}
  }
  function render() {
    var list = filtered(), shown = list.slice(0, S.n), active = !!(S.q || S.cat || (!fixedAuthor && S.author));
    grid.innerHTML = shown.length ? shown.map(card).join('') : '';
    if (!shown.length) grid.innerHTML = '<div class="ds-empty" style="grid-column:1/-1">No articles match' + (S.q ? ' “' + esc(S.q) + '”' : '') + (S.cat ? ' in ' + esc(S.cat) : '') + '. Try a different word or clear the filters.</div>';
    if (state) {
      var tx = el('hub-count'); if (tx) tx.textContent = list.length === items.filter(function (x) { return !fixedAuthor || (D.a[x.ai] && D.a[x.ai][0] === fixedAuthor); }).length && !active ?
        (list.length + ' articles') : (list.length + (list.length === 1 ? ' article' : ' articles') + ' found');
      if (clr) clr.hidden = !active;
    }
    if (more) { more.hidden = list.length <= S.n; if (moreN) moreN.textContent = 'Showing ' + Math.min(S.n, list.length) + ' of ' + list.length; }
    sync(); url();
  }
  /* read state from the address */
  (function () {
    var q = new URLSearchParams(location.search);
    S.q = (q.get('q') || '').slice(0, 80);
    var c = q.get('cat'); if (c && D.c.indexOf(c) >= 0) S.cat = c;
    var a = q.get('author'); if (a && !fixedAuthor && D.a.some(function (x) { return x[0] === a; })) S.author = a;
    var s = q.get('sort'); if (s === 'old' || s === 'quick') S.sort = s;
  })();
  var t;
  if (qI) {
    qI.addEventListener('input', function () { clearTimeout(t); t = setTimeout(function () { S.q = qI.value.trim(); S.n = PAGE; render(); }, 140); });
    qI.form && qI.form.addEventListener('submit', function (e) { e.preventDefault(); S.q = qI.value.trim(); S.n = PAGE; render(); });
  }
  if (catS) catS.addEventListener('change', function () { S.cat = catS.value; S.n = PAGE; render(); });
  if (autS) autS.addEventListener('change', function () { S.author = autS.value; S.n = PAGE; render(); });
  if (sortS) sortS.addEventListener('change', function () { S.sort = sortS.value; S.n = PAGE; render(); });
  if (chipsB) chipsB.addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b) return; S.cat = b.getAttribute('data-v'); S.n = PAGE; render(); });
  if (moreB) moreB.addEventListener('click', function () { S.n += PAGE; var before = grid.children.length; render(); var nx = grid.children[before]; if (nx) { var a = nx.querySelector('a') || nx; try { a.focus({ preventScroll: true }); } catch (e) {} } });
  if (clr) clr.addEventListener('click', function () { S.q = ''; S.cat = ''; if (!fixedAuthor) S.author = ''; S.n = PAGE; render(); if (qI) qI.focus(); });
  render();
})();
