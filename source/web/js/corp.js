/* Company, legal, grievance and help pages (pages_corp.py). No dependencies; every block is skipped when its markup is absent.
   Hooks: window.IB.formEndpoint (optional URL). When set, the forms POST their fields as JSON before showing the success state. */
(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
  var IB = window.IB || {};
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion:reduce)').matches;

  /* ---------- helpers ---------- */
  var live;
  function say(t) {
    if (!live) { live = document.createElement('div'); live.className = 'ds-sr'; live.setAttribute('role', 'status'); live.setAttribute('aria-live', 'polite'); document.body.appendChild(live); }
    live.textContent = ''; setTimeout(function () { live.textContent = t; }, 30);
  }
  function copyText(t) {
    return new Promise(function (ok, no) {
      if (navigator.clipboard && window.isSecureContext) { navigator.clipboard.writeText(t).then(ok, no); return; }
      var ta = document.createElement('textarea'); ta.value = t; ta.setAttribute('readonly', ''); ta.style.cssText = 'position:fixed;left:-9999px;top:0';
      document.body.appendChild(ta); ta.select();
      try { document.execCommand('copy') ? ok() : no(); } catch (e) { no(); } ta.remove();
    });
  }
  function flash(btn, txt) {
    var old = btn.textContent, had = btn.getAttribute('aria-label');
    if (btn.textContent.trim()) btn.textContent = txt;
    btn.classList.add('ok'); say(txt);
    setTimeout(function () { btn.textContent = old; btn.classList.remove('ok'); }, 1600);
  }
  function pageUrl(hash) { return location.href.split('#')[0] + (hash ? '#' + hash : ''); }
  function scrollTo(el) { el.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' }); }

  /* ---------- print, copy link, anchors, back to top ---------- */
  $$('[data-print]').forEach(function (b) { b.addEventListener('click', function () { window.print(); }); });
  $$('[data-copy-url]').forEach(function (b) { b.addEventListener('click', function () { copyText(pageUrl()).then(function () { flash(b, 'Link copied'); }, function () { say('Copy failed'); }); }); });
  $$('[data-anchor]').forEach(function (b) {
    b.addEventListener('click', function () {
      var id = b.dataset.anchor; history.replaceState(null, '', '#' + id);
      copyText(pageUrl(id)).then(function () { b.classList.add('ok'); say('Link copied'); setTimeout(function () { b.classList.remove('ok'); }, 1600); }, function () { say('Copy failed'); });
    });
  });
  $$('[data-copy]').forEach(function (b) {
    b.addEventListener('click', function () { copyText(b.dataset.copy).then(function () { flash(b, 'Copied'); }, function () { say('Copy failed'); }); });
  });
  var top = $('[data-top]');
  if (top) {
    var tp = function () { top.hidden = window.scrollY < 700; };
    window.addEventListener('scroll', tp, { passive: true }); tp();
    top.addEventListener('click', function () { window.scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' }); var h = $('h1'); if (h) { h.tabIndex = -1; h.focus({ preventScroll: true }); } });
  }

  /* ---------- legal: contents highlight follows the reader ---------- */
  var toc = $('.ds-corp-toc');
  if (toc && 'IntersectionObserver' in window) {
    var links = $$('a', toc), byId = {};
    links.forEach(function (a) { byId[a.getAttribute('href').slice(1)] = a; });
    var cur = null;
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) cur = e.target.id; });
      if (!cur) return;
      links.forEach(function (a) { a.removeAttribute('aria-current'); });
      if (byId[cur]) { byId[cur].setAttribute('aria-current', 'true'); var r = byId[cur].getBoundingClientRect(), t = toc.getBoundingClientRect(); if (r.top < t.top || r.bottom > t.bottom) byId[cur].scrollIntoView({ block: 'nearest' }); }
    }, { rootMargin: '-80px 0px -65% 0px' });
    $$('.ds-corp-doc section[id]').forEach(function (s) { io.observe(s); });
  }
  $$('.ds-corp-tocm a').forEach(function (a) { a.addEventListener('click', function () { var d = a.closest('details'); if (d) d.open = false; }); });

  /* ---------- cookie preferences and the demo banner ---------- */
  var ban = $('#ck-banner'), panel = $('#cookie-prefs');
  if (ban || panel) {
    var KEY = 'ib-cookie-prefs', tg = $$('[data-ck]'), msg = $('#ck-msg');
    var read = function () { try { return JSON.parse(localStorage.getItem(KEY)); } catch (e) { return null; } };
    var write = function (o) { try { localStorage.setItem(KEY, JSON.stringify(o)); return true; } catch (e) { return false; } };
    var when = function (iso) {
      try { return new Date(iso).toLocaleString('en-IN', { timeZone: 'Asia/Kolkata', day: '2-digit', month: 'short', year: 'numeric', hour: 'numeric', minute: '2-digit', hour12: true }).replace(/\bam\b/, 'AM').replace(/\bpm\b/, 'PM') + ' IST'; } catch (e) { return iso; }
    };
    var label = function () { tg.forEach(function (t) { var s = $('[data-st-for="' + t.id + '"]'); if (s && !t.disabled) s.textContent = t.checked ? 'On' : 'Off'; }); };
    var setAll = function (on) { tg.forEach(function (t) { if (!t.disabled) t.checked = on; }); label(); };
    var banner = function (show) { if (!ban) return; ban.hidden = !show; document.body.classList.toggle('ds-corp-cc', show); };
    var save = function () {
      var o = { essential: true, ts: new Date().toISOString() };
      tg.forEach(function (t) { o[t.dataset.ck] = t.disabled ? true : t.checked; });
      var ok = write(o); banner(false);
      if (msg) { msg.className = 'ds-msg ok'; msg.textContent = ok ? 'Preferences saved on this device, ' + when(o.ts) + '.' : 'Could not save: this browser blocks local storage. Your choice applies to this visit only.'; }
    };
    var st = read();
    if (st) { tg.forEach(function (t) { if (!t.disabled) t.checked = !!st[t.dataset.ck]; }); if (msg && st.ts) { msg.className = 'ds-msg ok'; msg.textContent = 'Your saved choice, ' + when(st.ts) + '.'; } }
    label(); banner(!st);
    tg.forEach(function (t) { t.addEventListener('change', label); });
    $$('[data-ck-save]').forEach(function (b) { b.addEventListener('click', save); });
    $$('[data-ck-all]').forEach(function (b) { b.addEventListener('click', function () { setAll(true); save(); }); });
    $$('[data-ck-none]').forEach(function (b) { b.addEventListener('click', function () { setAll(false); save(); }); });
    $$('[data-ck-manage]').forEach(function (a) { a.addEventListener('click', function () { banner(false); setTimeout(function () { var f = tg.filter(function (t) { return !t.disabled; })[0]; if (f) f.focus({ preventScroll: true }); }, 400); }); });
    $$('[data-ck-reset]').forEach(function (b) { b.addEventListener('click', function () {
      try { localStorage.removeItem(KEY); } catch (e) {} setAll(false); banner(true);
      if (msg) { msg.className = 'ds-msg ok'; msg.textContent = 'Your choice was cleared. The banner is back.'; }
    }); });
  }

  /* ---------- people: details dialog ---------- */
  var opener = null;
  $$('[data-dlg]').forEach(function (b) {
    b.addEventListener('click', function () {
      var d = document.getElementById(b.dataset.dlg); if (!d) return; opener = b;
      if (d.showModal) d.showModal(); else d.setAttribute('open', '');
      var c = $('[data-dlg-close]', d); if (c) c.focus();
    });
  });
  $$('dialog.ds-corp-dlg').forEach(function (d) {
    var close = function () { if (d.close) d.close(); else d.removeAttribute('open'); if (opener) opener.focus(); };
    d.addEventListener('click', function (e) { if (e.target === d || e.target.closest('[data-dlg-close]')) close(); });
    d.addEventListener('close', function () { if (opener) opener.focus(); });
  });

  /* ---------- forms: validation, counter, success state ---------- */
  var isMob = function (v) { return /^[6-9]\d{9}$/.test(v); };
  function check(el) {
    var rs = (el.getAttribute('data-rule') || '').split(/\s+/).filter(Boolean), lab = (el.dataset.label || 'this field').toLowerCase();
    var v = el.type === 'checkbox' ? el.checked : (el.value || '').trim(), m = '';
    rs.forEach(function (r) {
      if (m) return;
      if (r === 'req' && !v) m = el.dataset.msgReq || ((el.tagName === 'SELECT' ? 'Select ' : 'Enter ') + lab + '.');
      else if (r === 'email' && v && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v)) m = 'Enter a valid email address, like name@example.com.';
      else if (r === 'mobile' && v && !isMob(v)) m = 'Enter a valid 10-digit mobile number that starts with 6, 7, 8 or 9.';
      else if (r.indexOf('min:') === 0 && v && v.length < +r.slice(4)) m = 'Write at least ' + r.slice(4) + ' characters.';
    });
    var out = document.getElementById(el.id + '-e'), box = el.closest('.ds-in');
    if (out) out.textContent = m;
    if (box) box.classList.toggle('err', !!m); else el.classList.toggle('err', !!m);
    el.setAttribute('aria-invalid', m ? 'true' : 'false');
    return !m;
  }
  $$('form[data-corp-form]').forEach(function (f) {
    var ok = document.getElementById(f.id + '-ok'), fields = $$('[data-rule]', f), touched = {};
    fields.forEach(function (el) {
      if (/\bmobile\b/.test(el.dataset.rule)) el.addEventListener('input', function () {
        var d = el.value.replace(/\D/g, ''); if (d.length > 10 && d.slice(0, 2) === '91') d = d.slice(2); if (d.length > 10 && d.charAt(0) === '0') d = d.slice(1); el.value = d.slice(0, 10);
      });
      el.addEventListener('blur', function () { touched[el.id] = 1; check(el); });
      el.addEventListener(el.type === 'checkbox' || el.tagName === 'SELECT' ? 'change' : 'input', function () { if (touched[el.id] || $('#' + el.id + '-e').textContent) check(el); });
    });
    $$('[data-counter]', f).forEach(function (c) {
      var t = document.getElementById(c.dataset.counter), mx = +c.dataset.max;
      var up = function () { c.textContent = t.value.length + ' / ' + mx; };
      t.addEventListener('input', up); up();
    });
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var bad = fields.filter(function (el) { touched[el.id] = 1; return !check(el); });
      if (bad.length) { bad[0].focus(); say(bad.length + (bad.length === 1 ? ' field needs' : ' fields need') + ' your attention.'); return; }
      var data = {}; fields.forEach(function (el) { data[el.name || el.id] = el.type === 'checkbox' ? el.checked : el.value.trim(); });
      var ty = $('[data-chips] [aria-pressed="true"]', f); if (ty) data.type = ty.dataset.v;
      data.page = IB.page; data.ts = new Date().toISOString();
      var done = function () {
        var t = $('h3', ok); if (ty && f.id === 'fb-form') t.textContent = ty.dataset.v === 'Query' ? 'Thank you for your query' : 'Thank you for your feedback';
        f.hidden = true; ok.hidden = false; ok.focus(); ok.scrollIntoView({ block: 'nearest' });
      };
      if (IB.formEndpoint) fetch(IB.formEndpoint, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) }).catch(function () {}).then(done); else done();
    });
    var again = $('[data-again="' + f.id + '"]');
    if (again) again.addEventListener('click', function () {
      f.reset(); touched = {}; fields.forEach(function (el) { var o = document.getElementById(el.id + '-e'); if (o) o.textContent = ''; el.classList.remove('err'); var b = el.closest('.ds-in'); if (b) b.classList.remove('err'); el.setAttribute('aria-invalid', 'false'); });
      $$('[data-counter]', f).forEach(function (c) { c.textContent = '0 / ' + c.dataset.max; });
      ok.hidden = true; f.hidden = false; if (fields[0]) fields[0].focus();
    });
  });

  /* ---------- self-check lists ---------- */
  ['sc', 'ac'].forEach(function (g) {
    var boxes = $$('[data-chk="' + g + '"]'), out = $('#' + g + '-prog'), bar = $('#' + g + '-bar');
    if (!boxes.length || !out) return;
    var word = g === 'sc' ? 'ready' : 'confirmed';
    var up = function () {
      var n = boxes.filter(function (b) { return b.checked; }).length;
      out.textContent = n + ' of ' + boxes.length + ' ' + word + (n === boxes.length ? (g === 'sc' ? '. You can file now.' : '. You can continue in the app.') : '');
      bar.style.width = (n / boxes.length * 100) + '%';
    };
    boxes.forEach(function (b) { b.addEventListener('change', up); }); up();
  });

  /* ---------- FAQ hub: search, categories, deep links ---------- */
  var list = $('#fq-list');
  if (list) {
    var items = $$('details.ds-acc', list), q = $('#fq-q'), count = $('#fq-count'), empty = $('#fq-empty'), more = $('#fq-more'), term = $('#fq-term');
    var cat = 'all', text = '', showAll = false, LIM = 12, total = items.length;
    items.forEach(function (it) { it._t = it.textContent.toLowerCase(); });
    var chipset = function (v) {
      $$('[data-chips="fq-cat"] button').forEach(function (b) { var on = b.dataset.v === v; b.setAttribute('aria-pressed', on); b.classList.toggle('on', on); if (on && b.scrollIntoView) b.scrollIntoView({ block: 'nearest', inline: 'center' }); });
    };
    var apply = function () {
      var toks = text.toLowerCase().split(/\s+/).filter(Boolean), m = [];
      items.forEach(function (it) {
        var ok = (cat === 'all' || it.dataset.cat === cat) && toks.every(function (t) { return it._t.indexOf(t) > -1; });
        it._m = ok; if (ok) m.push(it);
      });
      var lim = (showAll || toks.length || cat !== 'all') ? Infinity : LIM;
      items.forEach(function (it) { it.hidden = !(it._m && m.indexOf(it) < lim); });
      var shown = Math.min(m.length, lim);
      count.textContent = toks.length ? m.length + (m.length === 1 ? ' question matches' : ' questions match') + ' “' + text.trim() + '”'
        : cat === 'all' ? 'Showing ' + shown + ' of ' + total + ' questions' : m.length + (m.length === 1 ? ' question' : ' questions') + ' in this category';
      empty.hidden = m.length > 0; if (term) term.textContent = text.trim();
      more.hidden = !(m.length > lim); more.textContent = 'Show all ' + m.length + ' questions';
    };
    var openItem = function (it) {
      cat = 'all'; text = ''; showAll = true; if (q) q.value = ''; chipset('all'); apply();
      it.open = true; setTimeout(function () { scrollTo(it); }, 60);
    };
    var fromHash = function () {
      var h = decodeURIComponent(location.hash.slice(1)), m;
      if ((m = /^faq-(\d+)$/.exec(h)) && document.getElementById(h)) openItem(document.getElementById(h));
      else if ((m = /^c=(.+)$/.exec(h)) && $('[data-chips="fq-cat"] [data-v="' + m[1] + '"]')) { cat = m[1]; text = ''; showAll = false; if (q) q.value = ''; chipset(cat); apply(); var hub = $('#hub'); if (hub) scrollTo(hub); }
    };
    document.addEventListener('chipchange', function (e) {
      if (e.detail.group !== 'fq-cat') return; cat = e.detail.value; showAll = false; apply();
      if (history.replaceState) history.replaceState(null, '', cat === 'all' ? location.pathname + location.search : '#c=' + cat);
    });
    var tmr;
    if (q) q.addEventListener('input', function () { clearTimeout(tmr); tmr = setTimeout(function () { text = q.value; apply(); }, 120); });
    more.addEventListener('click', function () { showAll = true; apply(); });
    $('#fq-clear').addEventListener('click', function () { text = ''; cat = 'all'; showAll = false; if (q) { q.value = ''; q.focus(); } chipset('all'); apply(); });
    $$('[data-copy-faq]', list).forEach(function (b) { b.addEventListener('click', function () { var id = b.dataset.copyFaq; copyText(pageUrl(id)).then(function () { flash(b, 'Link copied'); }, function () { say('Copy failed'); }); }); });
    list.addEventListener('toggle', function (e) { var d = e.target; if (d.open && d.id && history.replaceState) history.replaceState(null, '', '#' + d.id); }, true);
    var sp = new URLSearchParams(location.search); if (sp.get('q') && q) { q.value = sp.get('q'); text = q.value; }
    chipset('all'); apply(); fromHash(); window.addEventListener('hashchange', fromHash);
  }

  /* ---------- sitemap: find a page, jump to a group ---------- */
  var grid = $('#sm-grid');
  if (grid) {
    var cards = $$('[data-group]', grid), sq = $('#sm-q'), cnt = $('#sm-count'), none = $('#sm-empty'), grp = 'all';
    var run = function () {
      var t = (sq.value || '').trim().toLowerCase(), n = 0, vis = 0;
      cards.forEach(function (c) {
        var lis = $$('li', c), k = 0;
        lis.forEach(function (li) { var ok = !t || li.dataset.t.indexOf(t) > -1; li.hidden = !ok; if (ok) k++; });
        var show = (grp === 'all' || c.dataset.group === grp) && k > 0; c.hidden = !show; if (show) { n += k; vis++; }
        var d = $('details', c); if (d && t) d.open = true;
      });
      cnt.textContent = n + (n === 1 ? ' page' : ' pages') + (vis ? ' in ' + vis + (vis === 1 ? ' group' : ' groups') : '');
      none.hidden = n > 0;
    };
    sq.addEventListener('input', run);
    document.addEventListener('chipchange', function (e) { if (e.detail.group !== 'sm-grp') return; grp = e.detail.value; run(); var c = grp !== 'all' && document.getElementById(grp); if (c) { var d = $('details', c); if (d) d.open = true; } });
    run();
  }
})();
