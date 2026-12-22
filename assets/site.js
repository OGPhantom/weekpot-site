/* Weekpot landing: the live parts. Classic script (file:// previews work). Every motion is the product explaining
   itself: «Mark as cooked» moves the week's evening on, a tick on one phone arrives on the other, a photo of a
   receipt fills the check. Reduce Motion: the same state changes as cross-fades. Spec: docs/site-design.md. */
(function () {
  'use strict';
  var root = document.documentElement;
  root.classList.add('js');
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  var data = (function () { var el = document.getElementById('weekpot-data'); return el ? JSON.parse(el.textContent) : {}; })();
  function $(s, el) { return (el || document).querySelector(s); }
  function $$(s, el) { return [].slice.call((el || document).querySelectorAll(s)); }
  function later(ms, fn) { return setTimeout(fn, ms); }

  // ---- the language link remembers a choice, so the first-visit guess never overrides it
  $$('a[hreflang]').forEach(function (a) {
    a.addEventListener('click', function () { try { localStorage.setItem('weekpot-lang', a.getAttribute('hreflang')); } catch (e) {} });
  });

  // ---- the drawn scenes (land.js); a tap anywhere on the hills sends a ring of light over them
  var lands = {};
  $$('canvas[data-land]').forEach(function (c, i) {
    var key = c.getAttribute('data-land'), paper = c.parentNode.querySelector('.paper');
    if (window.Land && window.WeekpotScenes && WeekpotScenes[key]) lands[c.closest('.hero') ? 'hero' : key + i] = Land.mount(c, { scenes: WeekpotScenes[key], eve: +c.getAttribute('data-eve'), ground: paper && function () { return paper.offsetTop; } });
  });

  // ---- reveals: words, panels and charts come in once, when they reach the screen
  var seen = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); seen.unobserve(e.target); } });
  }, { rootMargin: '0px 0px -10% 0px' });
  // a demonstration waits until the thing it moves is on the screen, then plays once
  function onView(el, share, fn) {
    var o = new IntersectionObserver(function (es) { if (es[es.length - 1].isIntersecting) { o.disconnect(); fn(); } }, { threshold: share });
    o.observe(el);
  }
  $$('[data-words], [data-rise], .closing').forEach(function (el) { if (!el.closest('.hero')) seen.observe(el); });
  requestAnimationFrame(function () { requestAnimationFrame(function () { $$('.hero [data-words]').forEach(function (el) { el.classList.add('in'); }); }); });

  // ==== The week, as in the app's Dishes tab: the dish on the fire is the one to cook. «Mark as cooked» drops the lid
  //      and fills the bowls, the next dish comes to the fire, and the hero's evening moves on; after the last dish it
  //      is night with the windows lit. A dish from below comes to the fire at a tap; «Recipe» shows its steps.
  var card = $('[data-week]');
  if (card) (function () {
    var week = data.week, N = week.length, items = $$('.wd', card), pics = $$('.wp', card), taps = $$('.wd button', card);
    var title = $('[data-title]', card), sub = $('[data-sub]', card), said = $('[data-said]', card), bowls = $('.wbowls', card), fire = $('.fire', card);
    var act = $('.wact', card), cook = $('.wcook', card), recipe = $('.wrecipe', card), again = $('.again', card), list = $('ol', card), sheet = $('.wsheet', card);
    var slots, cooked, busy = false, EVE0 = .62, EVE1 = 1.78, OVER = 'cubic-bezier(.3,1.32,.55,1)', SPRING = 'cubic-bezier(.3,1.16,.46,1)';
    var stock = $('.float-cart .shelf'), wanted = stock ? $$('.thing[data-g]:not(.has)', stock) : [], WEEK = 24;
    /** The shelf beside the card fills as the week is cooked: nothing is left to buy when the last lid is on */
    function shop() {
      if (!stock) return;
      var k = (cooked.filter(Boolean).length - data.cooked.length) / (N - data.cooked.length), left = Math.round(wanted.length * (1 - k));
      wanted.forEach(function (g, i) { g.classList.toggle('has', i < wanted.length - left); });
      $('[data-left]', stock).textContent = left ? data.left.replace('{}', left).replace('{}', WEEK) : data.all_bought;
    }
    function start() { slots = week.map(function (d, i) { return i; }); cooked = week.map(function (d, i) { return data.cooked.indexOf(i) >= 0; }); }
    function done() { return cooked.every(Boolean); }
    function fill(text) { for (var i = 1; i < arguments.length; i++) text = text.replace('{}', arguments[i]); return text; }
    function move(el, frames, ms, ease, delay) { return el.animate(frames, { duration: ms, easing: ease, delay: delay || 0, fill: 'backwards' }); }
    function sky(dur) {
      var k = (cooked.filter(Boolean).length - data.cooked.length) / (N - data.cooked.length);
      if (lands.hero) lands.hero.go({ eve: EVE0 + (EVE1 - EVE0) * Math.pow(k, 1.15), sink: 1.25 * k }, dur);
      shop();
    }
    /** Puts every dish in its place; with `ms` the ones that change place fly there */
    function place(ms) {
      var was = pics.map(function (p) { return p.getBoundingClientRect(); });
      items.forEach(function (li, i) {
        var s = slots.indexOf(i);
        li.setAttribute('data-slot', s); li.classList.toggle('is-cooked', cooked[i]); li.classList.remove('is-lidded');
        taps[i].setAttribute('aria-label', fill(cooked[i] ? data.lbl_cooked : s ? data.lbl_fire : data.lbl_recipe, week[i].name));
      });
      if (!ms || reduce.matches) return;
      pics.forEach(function (p, i) {
        var a = was[i], b = p.getBoundingClientRect(), li = items[i];
        if (Math.abs(a.left - b.left) + Math.abs(a.top - b.top) < 1) return;
        li.classList.add('is-flying');
        move(p, [{ transform: 'translate(' + (a.left - b.left) + 'px,' + (a.top - b.top) + 'px) scale(' + a.width / b.width + ')' }, { transform: 'none' }], ms, SPRING).onfinish = function () { li.classList.remove('is-flying'); };
      });
    }
    /** The words and the bowls of the dish on the fire */
    function tell() {
      var d = week[slots[0]], all = done(), n = d.meals * 2, one = '';
      title.textContent = (all ? data.all_cooked : d.name) + '.'; sub.textContent = all ? data.food_until : d.sub;
      for (var i = 0; i < n; i++) one += '<i><svg class="bowl" viewBox="' + d.box + '"><use href="#b-' + d.bowl + '"/><use class="full" href="#p-' + d.id + '"/></svg></i>';
      bowls.setAttribute('data-n', d.meals); bowls.innerHTML = one; bowls.classList.toggle('is-full', all);
      card.classList.toggle('is-done', all); cook.hidden = recipe.hidden = all; again.hidden = !all;
    }
    function swap(ms) {                                   // old words out in 0.12 s, the dishes move, new words in
      if (reduce.matches) { card.classList.add('fading'); later(150, function () { place(); tell(); card.classList.remove('fading'); }); return; }
      if (!done()) card.classList.add('swap');
      place(ms); later(130, function () { tell(); card.classList.remove('swap'); });
    }
    function toFire(i) { var j = slots.indexOf(i); slots[j] = slots[0]; slots[0] = i; }

    function markCooked() {
      if (busy) return;
      busy = true;
      var i = slots[0], li = items[i], pot = $('.pot', li), focused = act.contains(document.activeElement), wait = 300;
      if (reduce.matches) { li.classList.add('is-lidded'); $('.lid', pot).style.opacity = 1; bowls.classList.add('is-full'); }
      else {
        wait = 1250;
        li.classList.add('is-lidded');
        var lid = $('.lid', pot); lid.style.opacity = 1;
        move(lid, [{ transform: 'translateY(-130px) rotate(-9deg)', opacity: 0 }, { transform: 'translateY(-90px) rotate(-7deg)', opacity: 1, offset: .25 }, { transform: 'none', opacity: 1 }], 460, OVER);
        later(330, function () {
          move(pot, [{ transform: 'none' }, { transform: 'scale(1.03,.95)' }, { transform: 'none' }], 300, 'ease-out');
          fire.animate([{ transform: 'none' }, { transform: 'scale(.6,.34)' }], { duration: 420, easing: 'ease-out', fill: 'forwards' });
        });
        later(450, function () {
          bowls.classList.add('is-full');
          $$('.full', bowls).forEach(function (b, n) { move(b, [{ opacity: 0, transform: 'translateY(6px) scale(.7)' }, { opacity: 1, transform: 'none' }], 380, OVER, n * 90); });
        });
      }
      later(wait, function () {
        cooked[i] = true;
        var j = slots.findIndex(function (d) { return !cooked[d]; });
        if (j > 0) toFire(slots[j]);
        said.textContent = j > 0 ? fill(data.said_cooked, week[i].name, week[slots[0]].name) : fill(data.said_done, week[i].name);
        swap(700); sky(reduce.matches ? 300 : 1400);
        $('.lid', pot).style.opacity = '';
        if (!reduce.matches) fire.getAnimations().forEach(function (a) { a.cancel(); });
        if (!reduce.matches && j > 0) move(fire, [{ transform: 'scale(.5,.3)' }, { transform: 'scale(1.06,1.16)', offset: .7 }, { transform: 'none' }], 760, 'ease-out', 260);
        later(reduce.matches ? 200 : 720, function () { busy = false; if (focused) (done() ? again : cook).focus({ preventScroll: true }); });
      });
    }

    // ---- the recipe, cooked step by step
    var bars = $('.ws-bars', sheet), steps = $('.ws-steps', sheet), next = $('.ws-next', sheet), at = 0, open = -1, back;
    function step(n) {
      at = n; var all = week[open].steps, last = n === all.length - 1;
      $$('i', bars).forEach(function (b, i) { b.classList.toggle('on', i <= n); });
      $$('p', steps).forEach(function (p, i) { p.classList.toggle('on', i === n); });
      next.textContent = !last ? data.next : cooked[open] ? data.close : data.cooked_btn;
      said.textContent = fill(data.said_step, n + 1, all.length, all[n].replace(/<[^>]+>/g, ''));
    }
    function show(i) {
      if (busy) return;
      open = i; back = document.activeElement;
      $('#recipe-title').textContent = week[i].name;
      bars.innerHTML = week[i].steps.map(function () { return '<i></i>'; }).join(''); steps.innerHTML = week[i].steps.map(function (t) { return '<p>' + t + '</p>'; }).join('');
      sheet.hidden = false; list.inert = act.inert = true; step(0);
      move(sheet, reduce.matches ? [{ opacity: 0 }, { opacity: 1 }] : [{ transform: 'translateY(180%)' }, { transform: 'none' }], reduce.matches ? 300 : 620, 'cubic-bezier(.19,1,.22,1)');
      next.focus({ preventScroll: true });
    }
    function hide(then) {
      if (open < 0) return;
      open = -1; list.inert = act.inert = false;
      var a = sheet.animate(reduce.matches ? [{ opacity: 1 }, { opacity: 0 }] : [{ transform: 'none' }, { transform: 'translateY(180%)' }], { duration: reduce.matches ? 200 : 300, easing: 'cubic-bezier(.4,0,1,1)', fill: 'forwards' });
      a.onfinish = function () { sheet.hidden = true; a.cancel(); if (then) then(); };
      (then ? cook : back && back !== document.body ? back : recipe).focus({ preventScroll: true });
    }
    next.addEventListener('click', function () {
      if (open < 0) return;
      if (at < week[open].steps.length - 1) step(at + 1); else hide(cooked[open] ? null : markCooked);
    });
    $('.ws-x', sheet).addEventListener('click', function () { hide(); });
    sheet.addEventListener('keydown', function (e) { if (e.key === 'Escape') hide(); });

    cook.addEventListener('click', markCooked);
    recipe.addEventListener('click', function () { show(slots[0]); });
    taps.forEach(function (b, i) {
      b.addEventListener('click', function () {
        if (busy) return;
        if (cooked[i] || slots[0] === i) return show(i);
        busy = true; toFire(i); swap(620); later(reduce.matches ? 200 : 640, function () { busy = false; });
      });
    });
    again.addEventListener('click', function () {
      if (busy) return;
      busy = true;
      // the card fades out on the app's text-out curve and comes back at the start of the week on text-in; the
      // animations are cancelled when they end, so they never pin the card's opacity (Reduce Motion's fade needs it)
      var out = card.animate([{ opacity: 1 }, { opacity: 0 }], { duration: reduce.matches ? 150 : 200, easing: 'cubic-bezier(.42,0,1,1)', fill: 'forwards' });
      out.onfinish = function () {
        start(); place(); tell(); sky(reduce.matches ? 300 : 1400);
        var in_ = card.animate([{ opacity: 0 }, { opacity: 1 }], { duration: reduce.matches ? 150 : 300, easing: 'cubic-bezier(0,0,.58,1)' });
        out.cancel();
        in_.onfinish = function () { in_.cancel(); };
        busy = false; cook.focus({ preventScroll: true });
      };
    });
    // the fire and the steam rest while the card is off the screen
    new IntersectionObserver(function (es) { card.classList.toggle('is-still', !es[es.length - 1].isIntersecting); }).observe(card);
    start();
  })();

  // ==== Two phones: a tick on one puts the thing on its shelf and arrives on the other through iCloud: the
  //      thing itself rides the wire between them, and the same place fills
  var sync = $('[data-sync]');
  if (sync) (function () {
    var phones = $$('.phone', sync), link = $('.link', sync), cargo = $('.cargo', link), thing = $('use', cargo);
    function set(p, k, on) {
      $('.item[data-k="' + k + '"]', p).setAttribute('aria-pressed', on ? 'true' : 'false');
      $('.thing[data-g="' + k + '"]', p).classList.toggle('has', on);
      var n = $$('.item[aria-pressed="true"]', p).length;
      $('[data-left]', p).textContent = data.left.replace('{}', 24 - n).replace('{}', 24);
      $('[data-sec-left]', p).textContent = data.sec_left.replace('{}', 8 - n);
    }
    function travel(k, there, on, done) {
      if (reduce.matches) return later(300, done);
      var w = link.offsetWidth, h = link.offsetHeight, down = w < h, frames = [], i, q, x, y;
      for (i = 0; i <= 12; i++) {                          // along the wire: the arc of build.py, or straight down on a phone
        q = there ? i / 12 : 1 - i / 12; x = down ? w / 2 : q * w; y = down ? q * (h + 72) - 24 : (46 * (1 - q) * (1 - q) - 20 * q * (1 - q) + 46 * q * q) / 48 * h;
        frames.push({ transform: 'translate(' + x + 'px,' + (y + (down ? 10 : 4)) + 'px)', opacity: on ? 1 : .45 });
      }
      thing.setAttribute('href', '#g-' + k);
      cargo.animate(frames, { duration: 760, easing: 'cubic-bezier(.45,0,.3,1)' }).onfinish = done;
    }
    phones.forEach(function (p, pi) {
      $$('.item', p).forEach(function (b) {
        b.addEventListener('click', function () {
          var k = b.getAttribute('data-k'), on = b.getAttribute('aria-pressed') !== 'true', other = phones[1 - pi];
          set(p, k, on);
          travel(k, pi === 0, on, function () { set(other, k, on); });
        });
      });
    });
    // shown once by itself when it comes into view, then it waits for the visitor
    onView($('.list', phones[0]), .5, function () { later(900, function () { var b = $('.item', phones[0]), k = b.getAttribute('data-k'); if (b.getAttribute('aria-pressed') !== 'true') { set(phones[0], k, true); travel(k, true, true, function () { set(phones[1], k, true); }); } }); });
  })();

  // ==== The receipt: the shutter flashes, a line of light reads down the slip, and each printed line it passes lights
  //      up and lands as a row of the check; the total runs up row by row. Plays once on view, then on the button.
  var rec = $('[data-receipt]');
  if (rec) (function () {
    var btn = $('.shoot', rec), label = $('span', btn), wrap = $('.slip-wrap', rec), slipEl = $('.slip', wrap), scan = $('.scan', wrap);
    var rows = $$('.check li[data-sum]', rec), lines = $$('.slip .ln', rec), foot = $('[data-total-foot]', rec), said = $('[data-read]', rec);
    var again = btn.getAttribute('data-label-again'), busy = false, shown = 0, tween = 0, D = 1600;
    var sums = rows.map(function (r) { return parseFloat(r.getAttribute('data-sum')); });
    var total = sums.reduce(function (a, b) { return a + b; }, 0);
    function money(v) { return data.total_fmt.replace('{}', v.toFixed(2).replace('.', data.decimal)); }
    function scanEase(k) { return .5 - .5 * Math.cos(Math.PI * k); }   // --scan: an even reading pace with soft ends
    function count(to) {                                                // the total runs up to the new sum in 300 ms
      var from = shown, t0 = performance.now(); cancelAnimationFrame(tween);
      if (reduce.matches) { shown = to; foot.textContent = money(to); return; }
      (function f(now) { var k = Math.max(0, Math.min(1, (now - t0) / 300)), e = 1 - Math.pow(1 - k, 3); shown = from + (to - from) * e; foot.textContent = money(shown); if (k < 1) tween = requestAnimationFrame(f); })(t0);
    }
    var sum = 0, next = 0;
    function land() { lines[next].classList.add('lit'); rows[next].classList.remove('ghost'); rows[next].classList.add('got'); sum += sums[next]; next++; count(sum); }
    function read(spoken) {
      if (busy) return;
      busy = true; btn.setAttribute('aria-disabled', 'true'); said.textContent = '';
      rows.forEach(function (r) { r.classList.remove('got'); r.classList.add('ghost'); });
      lines.forEach(function (l) { l.classList.remove('lit'); });
      cancelAnimationFrame(tween); sum = 0; next = 0; shown = 0; foot.textContent = money(0);
      wrap.classList.remove('reading'); void wrap.offsetWidth; wrap.classList.add('reading');
      function finish() {
        busy = false; btn.removeAttribute('aria-disabled'); label.textContent = again; wrap.classList.remove('reading');
        if (spoken) said.textContent = said.getAttribute('data-said').replace('{}', money(total));
      }
      if (reduce.matches) { later(300, function () { while (next < rows.length) land(); later(300, finish); }); return; }
      var H = slipEl.offsetHeight, ys = lines.map(function (l) { return +l.getAttribute('data-y') / 300 * H; }), t0 = performance.now() + 250;
      (function step(now) {
        var k = Math.max(0, Math.min(1, (now - t0) / D)), y = scanEase(k) * H;
        scan.style.transform = 'translateY(' + y + 'px)';
        scan.style.opacity = now < t0 ? 0 : k < .9 ? 1 : (1 - k) / .1;
        while (next < rows.length && y >= ys[next]) land();
        if (k < 1) requestAnimationFrame(step); else { while (next < rows.length) land(); label.textContent = again; later(300, finish); }
      })(performance.now());
    }
    btn.addEventListener('click', function () { read(true); });
    // with scripts on, the check starts unread and reads itself once, as the panel comes in
    rows.forEach(function (r) { r.classList.add('ghost'); }); foot.textContent = money(0);
    onView(wrap, .6, function () { later(500, function () { read(false); }); });
  })();

  // ==== The shared list is built from the week's dishes: once on view, the dishes each product is for come in one
  //      after another, swapping on the app's text curves
  $$('.from').forEach(function (cardEl) {
    var metas = $$('[data-steps]', cardEl);
    if (!metas.length) return;
    var plans = metas.map(function (m) { return JSON.parse(m.getAttribute('data-steps')); });
    metas.forEach(function (m, i) { m.textContent = plans[i][0]; });
    onView(cardEl, .6, function () {
      var most = Math.max.apply(null, plans.map(function (p) { return p.length; }));
      for (var k = 1; k < most; k++) (function (k) {
        later(900 + (k - 1) * 800, function () {
          metas.forEach(function (m, i) {
            if (k >= plans[i].length) return;
            m.classList.add('out');
            later(130, function () { m.textContent = plans[i][k]; m.classList.remove('out'); if (k === most - 1) cardEl.classList.add('done'); });
          });
        });
      })(k);
    });
  });

  // ==== The groceries round the closing words: silhouettes that are bought one after another, and at a tap; what is
  //      bought goes over in an arc into the pot on the page's last fire
  var closing = $('.closing');
  if (closing) (function () {
    var chips = $$('.chip', closing), into = chips.filter(function (c) { return c.hasAttribute('data-fly') && c.offsetWidth; }), rest = chips.filter(function (c) { return into.indexOf(c) < 0; });
    var stew = $('.stew', closing);
    function buy(c, on, cook) { c.classList.toggle('ticked', on); $('.thing', c).classList.toggle('has', on); if (on && cook) drop(c); }
    function drop(c) {
      if (reduce.matches || !c.offsetWidth) return;
      var box = closing.getBoundingClientRect(), a = $('svg', c).getBoundingClientRect(), z = stew.getBoundingClientRect();
      var x0 = a.left - box.left, y0 = a.top - box.top, x1 = z.left + z.width / 2 - 22 - box.left, y1 = z.top + z.height * .34 - box.top;
      var top = Math.min(y0, y1) - 72, frames = [], i, q;
      for (i = 0; i <= 14; i++) { q = i / 14; frames.push({ transform: 'translate(' + (x0 + (x1 - x0) * q) + 'px,' + ((1 - q) * (1 - q) * y0 + 2 * q * (1 - q) * top + q * q * y1) + 'px) scale(' + (1 - .3 * q) + ')', opacity: q > .9 ? 0 : 1 }); }
      var g = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), u = document.createElementNS('http://www.w3.org/2000/svg', 'use');
      g.setAttribute('viewBox', '-22 -36 44 40'); g.setAttribute('class', 'drop'); u.setAttribute('href', '#g-' + c.getAttribute('data-g'));
      g.appendChild(u); closing.appendChild(g);
      g.animate(frames, { duration: 720, easing: 'cubic-bezier(.45,0,.4,1)' }).onfinish = function () {
        g.remove();
        $('.pot', stew).animate([{ transform: 'scale(1)' }, { transform: 'scale(1.025,.955)' }, { transform: 'scale(.992,1.015)' }, { transform: 'scale(1)' }], { duration: 360, easing: 'ease-out' });
      };
    }
    chips.forEach(function (c) { buy(c, false); });
    new IntersectionObserver(function (es) { closing.classList.toggle('is-still', !es[es.length - 1].isIntersecting); }).observe(closing);
    // the soup's groceries go in one by one, then the rest of the list is ticked where it is: the shopping is done
    onView($('.display', closing), .5, function () {
      into.forEach(function (c, i) { later(700 + i * 260, function () { buy(c, true, true); }); });
      rest.forEach(function (c, i) { later(1100 + into.length * 260 + i * 90, function () { buy(c, true); }); });
    });
    chips.forEach(function (c) { c.addEventListener('click', function () { buy(c, !c.classList.contains('ticked'), true); }); });
  })();
})();
