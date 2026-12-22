/* Weekpot: the page's scenes for land.js, one evening from the hero to the footer. Each picture has a scene per
   shape (wide, middle, tall); `hills()` lays four ridges, the house on the nearest one, the greengrocer on the third
   (no name on it), the sun on the far ridge. Numbers are scene points. */
(function () {
  'use strict';
  function rnd(n) { var s = Math.sin(n * 91.7 + 3.1) * 43758.5453; return s - Math.floor(s); }
  // four ridges: `top` the far ridge's height, `gap` how far the near ones drop, `flat` the house's shelf (x0..x1)
  function hills(o) {
    var W = o.W, n = Math.max(6, Math.round(W / 150)), seed = o.seed || 1, out = [];
    [0, .38, .78, 1.22].forEach(function (k, i) {
      var amp = (o.amp || [9, 10, 14, 20])[i], pts = [];
      for (var j = 0; j <= n; j++) {
        var x = -12 + (W + 24) * j / n, y = o.top + k * o.gap + amp * Math.sin(j * (1.3 + .35 * i) + seed * (i + 1)) + amp * .45 * (rnd(j + 10 * i + seed) - .5);
        if (i === 3 && o.front) y += o.front(x / W) * o.gap;
        pts.push([Math.round(x), Math.round(y)]);
      }
      out.push(pts);
    });
    return out;
  }
  function ridgeAt(pts, x) { for (var i = 0; i < pts.length - 1; i++) if (x <= pts[i + 1][0]) { var a = pts[i], b = pts[i + 1], k = (x - a[0]) / (b[0] - a[0]); return a[1] + (b[1] - a[1]) * k; } return pts[pts.length - 1][1]; }
  // the house: its walls stand from x 112 to 306 (in its own 374-wide space); it stands on the lowest point under it
  function house(H, x, k) {
    var lo = -1e9; for (var q = 40; q <= 340; q += 10) lo = Math.max(lo, ridgeAt(H[3], x + q * k));
    return { i: 3, at: [x, Math.round(lo - 214 * k), k] };
  }
  // the shop: on the third ridge in the haze, or (i 3) on the nearest one
  function shop(H, x, k, i) { var lo = -1e9; for (var q = 0; q <= 150; q += 10) lo = Math.max(lo, ridgeAt(H[i], x + q * k)); return { i: i, at: [x, Math.round(lo - (i === 3 ? 206 : 196) * k), k], far: i === 3 ? 0 : .12, foot: lo }; }
  function scene(o) {
    var H = hills(o), z = { W: o.W, H: o.H, deep: o.deep || 0, hills: H, stars: o.stars || 0, clouds: o.clouds || [], tufts: o.tufts || [],
      front: { light: ['#5E3380', '#42205D'], dark: ['#4E2F6A', '#331F4C'], night: ['#2E1D44', '#1A1029'] },
      mist: [[[o.W * .3, o.W * .16, .8], [o.W * .75, o.W * .12, .6]], [[o.W * .55, o.W * .18, 1]], [[o.W * .2, o.W * .16, .8], [o.W * .7, o.W * .14, .7]]] };
    if (o.house) { z.house = house(H, o.house[0], o.house[1]); var f = z.house.at, k = f[2]; z.fences = o.fence === false ? [] : [[f[0] + 20 * k, f[0] + 96 * k, 6, 1.6 * k / .62], [f[0] + 316 * k, f[0] + 380 * k, 5, 1.6 * k / .62]]; }
    if (o.shop) z.shop = shop(H, o.shop[0], o.shop[1], o.shop[2] || 2);
    if (o.shade) { z.shade = o.shade; z.upto = o.upto; z.ground = z.house ? z.house.at[1] + 214 * z.house.at[2] : z.shop.foot; }
    var sx = o.sun[0], sr = o.sun[1]; z.sun = [sx, Math.round(ridgeAt(H[1], sx) - sr * (o.sun[2] === undefined ? .55 : o.sun[2])), sr]; z.drop = Math.round(sr * 2.6);
    return z;
  }
  function clouds(W, y, list) { return list.map(function (c) { return [c[0] * W, y + c[1], c[2] * W, c[3], c[4], c[5]]; }); }

  // no cloud drifts through a chapter's headline: on a wide picture they stay right of it, on a phone below it
  window.WeekpotScenes = {
    // the hero: dusk over the house and the shop down the road; the visitor's cooking moves it to night
    hero: [
      scene({ W: 1440, H: 1200, deep: .72, top: 930, gap: 150, seed: 2, sun: [1080, 44], house: [-30, 1.02], shop: [1210, .5], stars: 190,
        front: function (u) { return u < .3 ? -.1 : (u - .3) * .25; }, tufts: [[1330, 1.4], [1366, 1]],
        clouds: clouds(1440, 0, [[.94, 700, .12, 9, 30, .6], [.84, 820, .13, 8, 30, .55], [.2, 700, .16, 9, 40, .45], [.46, 640, .14, 8, 30, .35]]) }),
      scene({ W: 900, H: 1300, deep: .72, top: 1050, gap: 120, seed: 3, sun: [690, 36], house: [-24, .8], shop: [760, .4], stars: 140,
        front: function (u) { return u < .4 ? -.1 : (u - .4) * .3; },
        clouds: clouds(900, 0, [[.62, 900, .3, 9, 40, .6], [.2, 840, .25, 8, 34, .45]]) }),
      scene({ W: 420, H: 1300, deep: .72, top: 1100, gap: 90, seed: 4, sun: [320, 28], house: [-14, .5], stars: 90, amp: [6, 7, 9, 12],
        front: function (u) { return u < .55 ? -.12 : (u - .55) * .4; },
        clouds: clouds(420, 0, [[.7, 1000, .45, 7, 30, .6], [.25, 950, .4, 6, 26, .4]]) })
    ],
    // chapter one: later, the house in the middle distance with both windows lit. The chapters' scenes hang from the
    // white panel (`ground` in land.js), so H is only deep enough for the tallest panel and `shade` ends the near hill's colour
    phones: [
      scene({ W: 1280, H: 2400, shade: 1151, deep: .35, top: 300, gap: 120, seed: 5, sun: [660, 40, .35], house: [820, .78], stars: 120,
        front: function (u) { return (u - .6) * (u - .6) * .9 - .05; },
        clouds: clouds(1280, 0, [[.6, 236, .16, 8, 40, .55], [.72, 150, .16, 8, 30, .4]]) }),
      scene({ W: 420, H: 2400, shade: 1429, upto: 560, deep: .35, top: 300, gap: 80, seed: 6, sun: [90, 28, .35], house: [200, .5], stars: 70, amp: [6, 7, 9, 12],
        clouds: clouds(420, 0, [[.8, 264, .4, 6, 26, .5]]) })
    ],
    // chapter two: the sun nearly gone; the shop on the far hill, where the receipts come from
    money: [
      scene({ W: 1280, H: 2400, shade: 1000, deep: .4, top: 290, gap: 120, seed: 7, sun: [640, 40, .5], shop: [900, .9, 3], tufts: [[872, 1.2], [1058, 1], [1082, 1.3]], stars: 160,
        front: function (u) { return (u - .72) * (u - .72) * .9 - .05; },
        clouds: clouds(1280, 0, [[.6, 220, .2, 9, 40, .45], [.86, 160, .14, 8, 30, .35]]) }),
      scene({ W: 720, H: 2400, shade: 1360, upto: 820, deep: .4, top: 260, gap: 70, seed: 9, sun: [150, 32, .5], shop: [490, .72, 3], stars: 110, amp: [6, 7, 9, 12],
        clouds: clouds(720, 0, [[.75, 150, .36, 7, 30, .45]]) }),
      scene({ W: 420, H: 2400, shade: 1100, upto: 560, deep: .4, top: 260, gap: 60, seed: 8, sun: [90, 28, .5], shop: [262, .62, 3], stars: 90, amp: [6, 7, 9, 12],
        clouds: clouds(420, 0, [[.6, 214, .5, 7, 30, .45]]) })
    ],
    // the footer: night, both windows lit
    night: [
      scene({ W: 1440, H: 520, top: 330, gap: 70, seed: 9, sun: [1200, 30, -1.4], house: [1010, .62], stars: 220,
        front: function (u) { return (u - .75) * (u - .75) * .9 - .02; } }),
      // a tablet's footer: the house nearer the middle, so it is not cut at the right edge (768 px)
      scene({ W: 900, H: 520, top: 330, gap: 70, seed: 12, sun: [800, 28, -1.4], house: [600, .56], stars: 160, amp: [5, 6, 8, 10] }),
      scene({ W: 420, H: 620, top: 470, gap: 50, seed: 10, sun: [360, 22, -1.4], house: [170, .44], stars: 90, amp: [5, 6, 8, 10] })
    ],
    // the privacy and support pages' header: the same night in a short strip; the middle scene keeps the house in
    // view on a phone (the wide one put it off the right edge at 375 px)
    doc: [
      scene({ W: 1440, H: 520, top: 330, gap: 70, seed: 9, sun: [1200, 30, -1.4], house: [1010, .62], stars: 220,
        front: function (u) { return (u - .75) * (u - .75) * .9 - .02; } }),
      scene({ W: 760, H: 480, top: 360, gap: 60, seed: 11, sun: [120, 26, -1.4], house: [480, .5], stars: 140, amp: [5, 6, 8, 10] })
    ]
  };
})();
