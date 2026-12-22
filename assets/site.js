/* Weekpot landing: the live parts. Classic script (file:// previews work). Every motion is the product explaining
   itself: «Cooked» moves the week's evening on, a tick on one phone arrives on the other, a photo of a receipt
   fills the check. Reduce Motion: the same state changes as cross-fades. Spec: docs/site-design.md. */
(function () {
  'use strict';
  var root = document.documentElement;
  root.classList.add('js');
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  var data = (function () { var el = document.getElementById('weekpot-data'); return el ? JSON.parse(el.textContent) : {}; })();
  function $(s, el) { return (el || document).querySelector(s); }
  function $$(s, el) { return [].slice.call((el || document).querySelectorAll(s)); }
  function later(ms, fn) { return setTimeout(fn, ms); }

  // ---- the language switch remembers a choice, so the first-visit guess never overrides it
  $$('.lang a, a[hreflang]').forEach(function (a) {
    a.addEventListener('click', function () { try { localStorage.setItem('weekpot-lang', a.getAttribute('hreflang')); } catch (e) {} });
  });

  // ---- nav: glass over a picture, paper over the page
  var nav = $('.nav'), darks = $$('[data-dark]');
  function tone() {
    // a picture with a paper panel on it is dark only above the paper
    var y = 42, over = darks.some(function (el) { var r = el.getBoundingClientRect(), p = el.querySelector(':scope > .paper'), b = p ? p.getBoundingClientRect().top : r.bottom; return r.top <= y && b >= y; });
    nav.classList.toggle('on-page', !over);
  }
  addEventListener('scroll', tone, { passive: true }); addEventListener('resize', tone); tone();

  // ---- the drawn scenes (land.js); a tap anywhere on the hills sends a ring of light over them
  var lands = {};
  $$('canvas[data-land]').forEach(function (c, i) {
    var key = c.getAttribute('data-land');
    if (window.Land && window.WeekpotScenes && WeekpotScenes[key]) lands[c.closest('.hero') ? 'hero' : key + i] = Land.mount(c, { scenes: WeekpotScenes[key], eve: +c.getAttribute('data-eve') });
  });

  // ---- reveals: words, panels and charts come in once, when they reach the screen
  var seen = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); seen.unobserve(e.target); if (e.target.onseen) e.target.onseen(); } });
  }, { threshold: .2, rootMargin: '0px 0px -8% 0px' });
  $$('[data-words], [data-rise], .closing').forEach(function (el) { if (!el.closest('.hero')) seen.observe(el); });
  requestAnimationFrame(function () { requestAnimationFrame(function () { $$('.hero [data-words]').forEach(function (el) { el.classList.add('in'); }); }); });

  // ==== The week: «Cooked» closes the open dish into the panel above, the next one opens, the sun goes down to it;
  //      the hero's sky follows, and after the last dish it is night with the windows lit.
  var card = $('[data-week]');
  if (card) (function () {
    var rows = $$('.wrow', card), n = +card.getAttribute('data-n'), N = rows.length, busy = false;
    var wrap = $('.wrows', card), above = $('[data-panel="above"]', card), below = $('[data-panel="below"]', card), sun = $('.wsun', card);
    var title = $('[data-title]', card), again = $('.again', card), said = $('[data-said]', card);
    var cs = getComputedStyle(card), ROW = parseFloat(cs.getPropertyValue('--row')), WIN = parseFloat(cs.getPropertyValue('--win'));
    var EVE0 = .62, EVE1 = 1.78;
    function meta(row, kind) { var m = $('.meta', row); m.textContent = m.getAttribute('data-' + kind); }
    function place() {
      var a = n * ROW, b = Math.max(0, N - n - 1) * ROW, top = n * ROW + WIN;
      above.style.height = a + 'px'; above.setAttribute('data-h', a ? 1 : 0);
      below.style.setProperty('--y', (n >= N ? N * ROW : top) + 'px'); below.style.height = (n >= N ? 0 : b) + 'px'; below.setAttribute('data-h', n >= N ? 0 : 1);
      sun.style.setProperty('--sun-y', (n >= N ? N * ROW + WIN + 52 : top) + 'px');
    }
    function paint() {
      rows.forEach(function (r, i) {
        r.classList.toggle('is-cooked', i < n); r.classList.toggle('is-open', i === n); r.classList.toggle('is-later', i > n);
        meta(r, i < n ? 'cooked' : i === n ? 'open' : 'later');
        $('.cook', r).tabIndex = i === n ? 0 : -1;
      });
      card.classList.toggle('is-done', n >= N);
      title.textContent = title.getAttribute(n >= N ? 'data-done' : 'data-lasts');
      again.tabIndex = n >= N ? 0 : -1;
    }
    function sky(dur) { if (lands.hero) lands.hero.go({ eve: EVE0 + (EVE1 - EVE0) * Math.pow((n - 1) / (N - 1), 1.15), sink: 1.25 * (n - 1) / (N - 1) }, dur); }
    place();
    rows.forEach(function (r, i) {
      $('.cook', r).addEventListener('click', function () {
        if (busy || i !== n) return;
        busy = true;
        var focused = document.activeElement === this, nextRow = rows[i + 1];
        var name = $('.name', r).textContent, next = nextRow ? $('.name', nextRow).textContent : '';
        if (reduce.matches) {
          card.classList.add('fading');
          later(150, function () { n++; rows.forEach(function (x) { x.classList.add('was-cooked'); }); paint(); place(); card.classList.remove('fading'); done(); });
        } else {
          // old text out in 0.12 s, the rows and the sun move on the sunset spring, new text in after 0.16 s
          r.classList.add('moving'); if (nextRow) nextRow.classList.add('moving');
          if (!nextRow) card.classList.add('swap-title');
          wrap.classList.add('swapping');
          n++; place();
          r.classList.remove('was-cooked');
          later(130, function () { paint(); wrap.classList.remove('swapping'); card.classList.remove('swap-title'); later(400, function () { r.classList.remove('moving'); if (nextRow) nextRow.classList.remove('moving'); }); done(); });
        }
        function done() {
          sky(1400);
          said.textContent = (next ? data.said_cooked : data.said_done || '').replace('{}', name).replace('{}', next);
          later(reduce.matches ? 200 : 820, function () { busy = false; });
          if (focused) (nextRow ? $('.cook', nextRow) : again).focus({ preventScroll: true });
        }
      });
    });
    again.addEventListener('click', function () {
      if (busy) return;
      busy = true;
      card.classList.add('fading-all');
      card.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 200, easing: 'ease-in', fill: 'forwards' }).onfinish = function () {
        n = 1; rows.forEach(function (x, i) { x.classList.toggle('was-cooked', i === 0); });
        wrap.classList.add('no-anim'); paint(); place(); void wrap.offsetHeight; wrap.classList.remove('no-anim');
        card.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 300, easing: 'ease-out', fill: 'forwards' });
        sky(1600); busy = false;
        $('.cook', rows[1]).focus({ preventScroll: true });
      };
    });
  })();

  // ==== Two phones: a tick on one arrives on the other through iCloud (the dotted link carries it)
  var sync = $('[data-sync]');
  if (sync) (function () {
    var phones = $$('.phone', sync), arc = $('.link-arc', sync), path = arc && $('path', arc), dot = arc && $('circle', arc);
    function count(p) { var all = $$('.item', p), on = all.filter(function (b) { return b.getAttribute('aria-pressed') === 'true'; }).length; $('[data-count]', p).textContent = data.count.replace('{}', on).replace('{}', all.length); }
    function set(p, k, on) { var b = $('.item[data-k="' + k + '"]', p); b.setAttribute('aria-pressed', on ? 'true' : 'false'); count(p); }
    function travel(fromLeft, done) {
      if (reduce.matches || !arc || getComputedStyle(arc).display === 'none') return later(reduce.matches ? 300 : 650, done);
      var L = path.getTotalLength(), t0 = performance.now(), D = 620;
      dot.style.opacity = 1;
      (function step(now) {
        var k = Math.min(1, (now - t0) / D), e = 1 - Math.pow(1 - k, 3), at = path.getPointAtLength((fromLeft ? e : 1 - e) * L);
        dot.setAttribute('cx', at.x); dot.setAttribute('cy', at.y); dot.style.opacity = k < .85 ? 1 : (1 - k) / .15;
        if (k < 1) requestAnimationFrame(step); else done();
      })(t0);
    }
    phones.forEach(function (p, pi) {
      $$('.item', p).forEach(function (b) {
        b.addEventListener('click', function () {
          var k = b.getAttribute('data-k'), on = b.getAttribute('aria-pressed') !== 'true', other = phones[1 - pi];
          set(p, k, on);
          travel(pi === 0, function () { set(other, k, on); });
        });
      });
    });
    // shown once by itself when it comes into view, then it waits for the visitor
    sync.onseen = function () { later(1300, function () { var b = $('.item[data-k="0"]', phones[0]); if (b.getAttribute('aria-pressed') !== 'true') { set(phones[0], 0, true); travel(true, function () { set(phones[1], 0, true); }); } }); };
  })();

  // ==== The receipt: the photo is taken, the line of light reads it, the check fills row by row
  var rec = $('[data-receipt]');
  if (rec) (function () {
    var btn = $('.shoot', rec), label = $('span', btn), wrap = $('.slip-wrap', rec), rows = $$('.check li', rec), head = $('[data-total]', rec), foot = $('[data-total-foot]', rec);
    var first = label.textContent, again = btn.getAttribute('data-label-again'), zero = head.getAttribute('data-zero');
    function money(v) { var s = v.toFixed(2).replace('.', data.decimal); return data.total_fmt.replace('{}', s); }
    btn.addEventListener('click', function () {
      btn.disabled = true;
      rows.forEach(function (r) { r.classList.remove('got'); r.classList.add('ghost'); });
      head.textContent = zero; foot.textContent = zero;
      wrap.style.setProperty('--slip-h', $('.slip', wrap).offsetHeight + 'px');
      wrap.classList.remove('reading'); void wrap.offsetWidth; wrap.classList.add('reading');
      var sum = 0, step = reduce.matches ? 0 : 170, start = reduce.matches ? 300 : 360;
      rows.forEach(function (r, i) {
        later(start + i * step, function () {
          r.classList.remove('ghost'); r.classList.add('got');
          sum += parseFloat(r.getAttribute('data-sum')); head.textContent = money(sum); foot.textContent = money(sum);
          if (i === rows.length - 1) later(400, function () { btn.disabled = false; label.textContent = again; wrap.classList.remove('reading'); });
        });
      });
    });
    label.setAttribute('data-first', first);
  })();

  // ==== The pot answers a tap as in the app: it rocks, a little, it is heavy, and steams more
  $$('[data-pot]').forEach(function (b) {
    b.addEventListener('click', function () { b.classList.remove('rock'); void b.offsetWidth; b.classList.add('rock'); later(1500, function () { b.classList.remove('rock'); }); });
  });

  // ==== Closing: the groceries round the promise tick off one by one, once
  var closing = $('.closing');
  if (closing) closing.onseen = function () {
    $$('.chip[data-tick]', closing).forEach(function (c, j) { later(reduce.matches ? 0 : 900 + j * 380, function () { c.classList.add('ticked'); }); });
  };
})();
