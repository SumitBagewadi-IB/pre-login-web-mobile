/* inv.js: investors pages, download forms, benchmark rates and partner form. No dependencies. Works with site.js chips. */
(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
  var IB = window.IB || {};

  /* ---------- investor page jump (mobile select) ---------- */
  $$('[data-inv-jump]').forEach(function (s) { s.addEventListener('change', function () { if (s.value) location.href = s.value; }); });

  /* ---------- copy link buttons ---------- */
  function copyText(t) {
    if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(t);
    return new Promise(function (ok, no) {
      var ta = document.createElement('textarea'); ta.value = t; ta.setAttribute('readonly', ''); ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.appendChild(ta); ta.select();
      try { document.execCommand('copy') ? ok() : no(); } catch (e) { no(e); } document.body.removeChild(ta);
    });
  }
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-copy]'); if (!b) return;
    var live = $('#inv-live'), lab = $('.ds-inv-cl', b), old = lab ? lab.textContent : '';
    var done = function (msg) { if (lab) lab.textContent = msg === 'Copied' ? 'Copied' : 'Copy failed'; if (live) live.textContent = msg; setTimeout(function () { if (lab) lab.textContent = old; if (live) live.textContent = ''; }, 1800); };
    copyText(b.getAttribute('data-copy')).then(function () { done('Copied'); }, function () { done('Copy failed'); });
  });

  /* ---------- list controller: search, filters, sort, show more ---------- */
  function initList(root) {
    var rows = $$('[data-row]', root), box = rows.length ? rows[0].parentNode : null;
    var size = +root.getAttribute('data-page') || 20, shown = size, unit = root.getAttribute('data-unit') || 'items';
    var st = { q: '', f: {}, key: root.getAttribute('data-sort') || '', dir: root.getAttribute('data-dir') || 'desc' };
    var qin = $('[data-q]', root), count = $('[data-count]', root), more = $('[data-more]', root), moreBox = $('[data-morebox]', root), all = $('[data-all]', root), empty = $('[data-empty]', root), clear = $('[data-clear]', root);
    var sortSel = $('[data-sortsel]', root);
    function tokens(s) { return s.toLowerCase().split(/\s+/).filter(Boolean); }
    function match(r) {
      var q = r.getAttribute('data-q') || '', ts = tokens(st.q);
      for (var i = 0; i < ts.length; i++) if (q.indexOf(ts[i]) < 0) return false;
      for (var k in st.f) { if (st.f[k] === 'all') continue; var v = (r.getAttribute('data-' + k) || '').split('|'); if (v.indexOf(st.f[k]) < 0) return false; }
      return true;
    }
    function sortRows() {
      if (!st.key) return;
      var attr = 'data-s' + st.key, num = root.getAttribute('data-num-' + st.key) === '1' || /^(d|s|c)$/.test(st.key), dir = st.dir === 'asc' ? 1 : -1;
      var idx = rows.map(function (r, i) { return { r: r, i: i }; });
      idx.sort(function (a, b) {
        var x = a.r.getAttribute(attr) || '', y = b.r.getAttribute(attr) || '', c;
        if (num) { c = (parseFloat(x) || 0) - (parseFloat(y) || 0); if (!c && x !== y) c = x < y ? -1 : 1; } else c = x < y ? -1 : x > y ? 1 : 0;
        return c ? c * dir : a.i - b.i;
      });
      idx.forEach(function (o) { box.appendChild(o.r); });
    }
    function heads() {
      $$('th[aria-sort]', root).forEach(function (th) { var b = $('button[data-sort]', th); th.setAttribute('aria-sort', b && b.getAttribute('data-sort') === st.key ? (st.dir === 'asc' ? 'ascending' : 'descending') : 'none'); });
      if (sortSel) sortSel.value = st.key + ':' + st.dir;
    }
    function paint() {
      var ok = rows.filter(match), vis = 0;
      rows.forEach(function (r) { r.hidden = true; });
      var ordered = $$('[data-row]', box);
      ordered.forEach(function (r) { if (ok.indexOf(r) > -1 && vis < shown) { r.hidden = false; vis++; } });
      if (count) {
        var filtered = ok.length !== rows.length;
        count.textContent = ok.length ? 'Showing ' + vis + ' of ' + ok.length + ' ' + unit + (filtered ? ' (filtered from ' + rows.length + ')' : '') : '';
      }
      if (empty) empty.hidden = ok.length > 0;
      var tw = $('.ds-tw', root); if (tw) tw.hidden = !ok.length;
      var rest = ok.length - vis;
      if (moreBox) moreBox.hidden = rest <= 0;
      if (more) more.textContent = 'Show ' + Math.min(size, rest) + ' more';
      if (all) all.textContent = 'Show all ' + ok.length;
    }
    function reset() { shown = size; paint(); }
    if (qin) qin.addEventListener('input', function () { st.q = qin.value; reset(); });
    if (qin) qin.addEventListener('keydown', function (e) { if (e.key === 'Escape' && qin.value) { qin.value = ''; st.q = ''; reset(); } });
    $$('[data-chips]', root).forEach(function (c) { var key = c.getAttribute('data-fkey'); st.f[key] = 'all'; var on = $('[aria-pressed="true"]', c); if (on) st.f[key] = on.getAttribute('data-v'); });
    document.addEventListener('chipchange', function (e) {
      var c = $('[data-chips="' + e.detail.group + '"]', root); if (!c) return;
      st.f[c.getAttribute('data-fkey')] = e.detail.value; reset();
    });
    $$('select[data-fsel]', root).forEach(function (s) { var key = s.getAttribute('data-fkey'); st.f[key] = s.value; s.addEventListener('change', function () { st.f[key] = s.value; reset(); }); });
    $$('button[data-sort]', root).forEach(function (b) {
      b.addEventListener('click', function () {
        var k = b.getAttribute('data-sort');
        if (st.key === k) st.dir = st.dir === 'asc' ? 'desc' : 'asc'; else { st.key = k; st.dir = /^(d|s|c)$/.test(k) ? 'desc' : 'asc'; }
        sortRows(); heads(); reset();
      });
    });
    if (sortSel) sortSel.addEventListener('change', function () { var p = sortSel.value.split(':'); st.key = p[0]; st.dir = p[1]; sortRows(); heads(); reset(); });
    if (more) more.addEventListener('click', function () { shown += size; paint(); });
    if (all) all.addEventListener('click', function () { shown = rows.length; paint(); });
    if (clear) clear.addEventListener('click', function () {
      st.q = ''; if (qin) qin.value = '';
      $$('[data-chips]', root).forEach(function (c) { var first = $('button', c); $$('button', c).forEach(function (b) { var on = b === first; b.setAttribute('aria-pressed', on); b.classList.toggle('on', on); }); st.f[c.getAttribute('data-fkey')] = first.getAttribute('data-v'); });
      $$('select[data-fsel]', root).forEach(function (s) { s.selectedIndex = 0; st.f[s.getAttribute('data-fkey')] = s.value; });
      reset(); if (qin) qin.focus();
    });
    heads(); paint();
  }
  $$('[data-inv-list]').forEach(initList);

  /* ---------- partner enquiry form ---------- */
  $$('form[data-inv-form]').forEach(function (f) {
    var fields = {
      name: { el: f.elements.fullname, ok: function (v) { return /^[A-Za-z][A-Za-z .'\-]{1,59}$/.test(v.trim()); }, msg: function (v) { return v.trim() ? 'Enter your full name using letters only.' : 'Enter your full name.'; } },
      mobile: { el: f.elements.mobile, ok: function (v) { return /^[6-9]\d{9}$/.test(v); }, msg: function (v) { return v ? 'Enter a valid 10-digit mobile number that starts with 6, 7, 8 or 9.' : 'Enter your mobile number.'; } },
      email: { el: f.elements.email, ok: function (v) { return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v.trim()); }, msg: function (v) { return v.trim() ? 'Enter a valid email ID, for example name@example.com.' : 'Enter your email ID.'; } }
    };
    function show(k, text) {
      var fd = fields[k], box = fd.el.closest('.ds-in'), err = document.getElementById(fd.el.getAttribute('aria-describedby'));
      if (box) box.classList.toggle('err', !!text); fd.el.setAttribute('aria-invalid', text ? 'true' : 'false'); if (err) err.textContent = text || '';
    }
    fields.mobile.el.addEventListener('input', function () { var d = this.value.replace(/\D/g, ''); if (d.length > 10 && d.slice(0, 2) === '91') d = d.slice(2); if (d.length > 10 && d.charAt(0) === '0') d = d.slice(1); this.value = d.slice(0, 10); });
    Object.keys(fields).forEach(function (k) {
      fields[k].el.addEventListener('input', function () { show(k, ''); });
      fields[k].el.addEventListener('blur', function () { var v = fields[k].el.value; if (v && !fields[k].ok(v)) show(k, fields[k].msg(v)); });
    });
    f.addEventListener('submit', function (e) {
      e.preventDefault(); var first = null;
      Object.keys(fields).forEach(function (k) { var v = fields[k].el.value, bad = !fields[k].ok(v); show(k, bad ? fields[k].msg(v) : ''); if (bad && !first) first = fields[k].el; });
      if (first) { first.focus(); return; }
      var data = { name: fields.name.el.value.trim(), mobile: fields.mobile.el.value, email: fields.email.el.value.trim(), page: IB.page, ts: new Date().toISOString() };
      var btn = $('button[type=submit]', f); btn.disabled = true;
      var done = function () {
        var ok = document.getElementById(f.getAttribute('data-done'));
        f.hidden = true; var h = $('[data-form-head]', f.parentNode); if (h) h.hidden = true;
        if (ok) { $('[data-ok-name]', ok).textContent = data.name.split(' ')[0]; $('[data-ok-mob]', ok).textContent = '+91 ' + data.mobile.slice(0, 2) + 'XXXXXX' + data.mobile.slice(-2); var pv = $('[data-ok-preview]', ok); if (pv) pv.hidden = !!IB.leadEndpoint; ok.hidden = false; ok.setAttribute('tabindex', '-1'); ok.focus(); }
      };
      if (IB.leadEndpoint) fetch(IB.leadEndpoint, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) }).catch(function () {}).then(done); else done();
    });
  });
  $$('[data-focus]').forEach(function (a) { a.addEventListener('click', function () { var t = $(a.getAttribute('data-focus')); if (t) setTimeout(function () { t.focus({ preventScroll: true }); }, 350); }); });
})();
