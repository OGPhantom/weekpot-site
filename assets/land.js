/* Weekpot: the app's landscape, drawn live for the site.
   Forked on 22 Dec 2026 from MealPlan/design/settings-2026-12-21-v2/landscape/final-scene.js (the mock the app's
   Settings picture is built from: same ridges, house, colours, light and tap answer), for canvases of any size and a
   time of evening `eve`: 0 the app's light dusk, 1 its dark dusk, 2 night (stars, lit windows). Classic script, no
   modules, so file:// works.  window.Land = { mount(canvas, scene) } */
(function () {
  'use strict';
  var TAU = Math.PI * 2, LIFE = 1.6;
  function clamp(x, a, b) { a = a === undefined ? 0 : a; b = b === undefined ? 1 : b; return Math.min(b, Math.max(a, x)); }
  function mix(a, b, k) { return a + (b - a) * k; }
  function smooth(x) { x = clamp(x); return x * x * (3 - 2 * x); }
  function out(x) { return 1 - Math.pow(1 - clamp(x), 3); }
  function wave(t, period, phase) { return Math.sin((t / period + (phase || 0)) * TAU); }
  function hump(x, rise) { return x <= 0 || x >= 1 ? 0 : x < rise ? smooth(x / rise) : 1 - smooth((x - rise) / (1 - rise)); }
  function chan(h) { return [1, 3, 5].map(function (i) { return parseInt(h.slice(i, i + 2), 16); }); }
  function rgba(hex, a) { return 'rgba(' + chan(hex) + ',' + clamp(a).toFixed(4) + ')'; }
  function blend(a, b, k) { var B = chan(b); return '#' + chan(a).map(function (v, i) { return Math.round(mix(v, B[i], k)).toString(16).padStart(2, '0'); }).join(''); }
  function f2(n) { return String(+n.toFixed(2)); }

  // ---- Ridges: natural cubic splines, one bezier a segment (as the app)
  function ridge(points, bottom) {
    var n = points.length, x = points.map(function (p) { return p[0]; }), y = points.map(function (p) { return p[1]; });
    var h = [], a = new Array(n).fill(0), l = [1], mu = [0], z = [0], c = new Array(n).fill(0), m = [], i;
    for (i = 0; i < n - 1; i++) h[i] = x[i + 1] - x[i];
    for (i = 1; i < n - 1; i++) { a[i] = 3 * ((y[i + 1] - y[i]) / h[i] - (y[i] - y[i - 1]) / h[i - 1]); l[i] = 2 * (x[i + 1] - x[i - 1]) - h[i - 1] * mu[i - 1]; mu[i] = h[i] / l[i]; z[i] = (a[i] - h[i - 1] * z[i - 1]) / l[i]; }
    for (i = n - 2; i >= 0; i--) c[i] = (z[i] || 0) - (mu[i] || 0) * c[i + 1];
    for (i = 0; i < n - 1; i++) m[i] = (y[i + 1] - y[i]) / h[i] - h[i] * (c[i + 1] + 2 * c[i]) / 3;
    m[n - 1] = m[n - 2] + h[n - 2] * (c[n - 2] + c[n - 1]);
    var d = 'M' + f2(x[0]) + ' ' + f2(y[0]);
    for (i = 0; i < n - 1; i++) d += 'C' + [x[i] + h[i] / 3, y[i] + m[i] * h[i] / 3, x[i + 1] - h[i] / 3, y[i + 1] - m[i + 1] * h[i] / 3, x[i + 1], y[i + 1]].map(f2).join(' ');
    function at(q) { var j = 0; while (j < n - 2 && q > x[j + 1]) j++; var e = q - x[j], dd = (c[j + 1] - c[j]) / (3 * h[j]); return y[j] + m[j] * e + c[j] * e * e + dd * e * e * e; }
    return { d: d, line: new Path2D(d), body: new Path2D(d + 'V' + bottom + 'H' + f2(x[0]) + 'Z'), at: at, top: Math.min.apply(null, y) };
  }

  // ---- Colours: the app's light and dark land (Theme.swift / the mock), and a night of our own for the page's end
  var L = { zen: '#A58CD0', sky: ['#BFA6E0', '#E0A3C6', '#F8BC98'], sun: ['#FFF3DF', '#FFDDB4'], glow: '#FFEBD0', rim: '#FFE3C8', cloud: '#FFF4EC', cloudA: .62, mist: '#FFD9CE', mistA: .5,
    hills: [['#CE96BC', '#DDA4B4'], ['#A56DAB', '#C08BB0'], ['#77468F', '#8E5B9C'], ['#5E3380', '#42205D']], halo: .26, sky2: .42, near: .7,
    wall: '#FFFFFF', shade: '#E6D8EE', roof: '#E2694F', roof2: '#C4503F', tree: '#A0669F', tree2: '#7F4A8E', wood: '#5B2A7A', moon: '#FFF1DC', gold: '#F6BE73', lamp: '#FFE9C7', smoke: '#FFFAF6', smokeA: .75, haze: '#C79BC0', trail: .42, star: 0 };
  var D = { zen: '#2B2153', sky: ['#40306E', '#85457A', '#DB7C5E'], sun: ['#FFD9A2', '#FF9F6C'], glow: '#FFA873', rim: '#FFB48C', cloud: '#FFB59C', cloudA: .42, mist: '#E38C86', mistA: .38,
    hills: [['#9A5480', '#B0617C'], ['#72427C', '#8A4F80'], ['#573471', '#6A4080'], ['#573674', '#3C2656']], halo: .15, sky2: .3, near: .52,
    wall: '#A48FBA', shade: '#8C78A3', roof: '#C95F46', roof2: '#A14836', tree: '#48305C', tree2: '#36223F', wood: '#6E5187', moon: '#F0DDC4', gold: '#E8AE68', lamp: '#FFD59E', smoke: '#F0C2C0', smokeA: .5, haze: '#80507F', trail: .3, star: .15 };
  var N = { zen: '#120D22', sky: ['#1F1838', '#3A2350', '#6A3650'], sun: ['#FFC98C', '#F2875E'], glow: '#E0866A', rim: '#C9837E', cloud: '#9C6F93', cloudA: .22, mist: '#7E4C6E', mistA: .26,
    hills: [['#4A2C5C', '#55305F'], ['#3A2450', '#432857'], ['#2D1C44', '#341F4A'], ['#2A1A40', '#180E26']], halo: .06, sky2: .14, near: .26,
    wall: '#7C6896', shade: '#66547F', roof: '#934A3C', roof2: '#7A3D33', tree: '#2E1E3E', tree2: '#23172F', wood: '#4C3763', moon: '#FFF0D4', gold: '#F4A85A', lamp: '#FFD59E', smoke: '#B696B4', smokeA: .32, haze: '#3E2650', trail: .2, star: 1 };
  function mixPal(a, b, k) {
    var o = {}; Object.keys(a).forEach(function (key) {
      var u = a[key], v = b[key];
      if (typeof u === 'number') o[key] = mix(u, v, k);
      else if (typeof u === 'string') o[key] = blend(u, v, k);
      else o[key] = u.map(function (q, i) { return Array.isArray(q) ? q.map(function (r, j) { return blend(r, v[i][j], k); }) : blend(q, v[i], k); });
    }); return o;
  }
  function palette(eve) { eve = clamp(eve, 0, 2); return eve <= 1 ? mixPal(L, D, smooth(eve)) : mixPal(D, N, smooth(eve - 1)); }

  // ---- Drawings from the sheets' 374 x 246 space to scene points: x -> ox + k x, y -> oy + k y
  function place(d, at) {
    var ox = at[0], oy = at[1], k = at[2];
    var T = d.match(/[a-zA-Z]|-?\d*\.?\d+/g), i = 0, cx = 0, cy = 0, sx = 0, sy = 0, cmd = '', s = '';
    function num() { return parseFloat(T[i++]); }
    function pt(x, y) { return f2(ox + k * x) + ' ' + f2(oy + k * y); }
    while (i < T.length) {
      if (/[a-zA-Z]/.test(T[i])) cmd = T[i++];
      var rel = cmd === cmd.toLowerCase() && cmd !== 'z';
      var X = function (n) { return n + (rel ? cx : 0); }, Y = function (n) { return n + (rel ? cy : 0); }, p;
      switch (cmd.toUpperCase()) {
        case 'M': cx = X(num()); cy = Y(num()); sx = cx; sy = cy; s += 'M' + pt(cx, cy); cmd = rel ? 'l' : 'L'; break;
        case 'L': { var lx = X(num()), ly = Y(num()); cx = lx; cy = ly; s += 'L' + pt(cx, cy); break; }
        case 'H': cx = X(num()); s += 'L' + pt(cx, cy); break;
        case 'V': cy = Y(num()); s += 'L' + pt(cx, cy); break;
        case 'C': p = [X(num()), Y(num()), X(num()), Y(num()), X(num()), Y(num())]; s += 'C' + pt(p[0], p[1]) + ' ' + pt(p[2], p[3]) + ' ' + pt(p[4], p[5]); cx = p[4]; cy = p[5]; break;
        case 'Q': p = [X(num()), Y(num()), X(num()), Y(num())]; s += 'C' + pt(cx + 2 / 3 * (p[0] - cx), cy + 2 / 3 * (p[1] - cy)) + ' ' + pt(p[2] + 2 / 3 * (p[0] - p[2]), p[3] + 2 / 3 * (p[1] - p[3])) + ' ' + pt(p[2], p[3]); cx = p[2]; cy = p[3]; break;
        case 'A': { var r = num(); num(); num(); var la = num(), sw = num(), ax = X(num()), ay = Y(num()); s += 'A' + f2(r * k) + ' ' + f2(r * k) + ' 0 ' + la + ' ' + sw + ' ' + pt(ax, ay); cx = ax; cy = ay; break; }
        case 'Z': s += 'Z'; cx = sx; cy = sy; break;
      }
    }
    return s;
  }
  function R(x, y, w, h, f, r) { r = r || 0; return { d: r ? 'M' + (x + r) + ' ' + y + 'H' + (x + w - r) + 'A' + r + ' ' + r + ' 0 0 1 ' + (x + w) + ' ' + (y + r) + 'V' + (y + h - r) + 'A' + r + ' ' + r + ' 0 0 1 ' + (x + w - r) + ' ' + (y + h) + 'H' + (x + r) + 'A' + r + ' ' + r + ' 0 0 1 ' + x + ' ' + (y + h - r) + 'V' + (y + r) + 'A' + r + ' ' + r + ' 0 0 1 ' + (x + r) + ' ' + y + 'Z' : 'M' + x + ' ' + y + 'H' + (x + w) + 'V' + (y + h) + 'H' + x + 'Z', f: f }; }
  function P(d, f) { return { d: d, f: f }; }
  function S(d, f, w) { return { d: d, f: f, w: w }; }
  function C(x, y, r, f) { return { c: [x, y, r], f: f }; }
  function room(d, y0, y1) { return { d: d, room: [y0, y1] }; }
  function lamp(x, y, r) { return { c: [x, y, r], lamp: 1 }; }
  function n1(n) { return +n.toFixed(2); }
  function tree(x, y, k, foot) {
    function c(dx, dy, r, f) { return C(n1(x + dx * k), n1(y + dy * k), n1(r * k), f); }
    return [S('M' + x + ' ' + n1(y + 40 * k) + 'L' + n1(x + 14 * k) + ' ' + n1(y + 24 * k) + 'M' + x + ' ' + n1(y + 50 * k) + 'L' + n1(x - 18 * k) + ' ' + n1(y + 28 * k), 'tree2', n1(6 * k)), c(0, -14, 30, 'tree2'), c(-24, 6, 23, 'tree2'), c(25, 8, 22, 'tree2'),
      c(-8, -18, 21, 'tree'), c(-26, 2, 15, 'tree'), c(17, 0, 13, 'tree'), S('M' + x + ' ' + foot + 'V' + n1(y + 10 * k), 'tree2', n1(6 * k))];
  }
  // House 1 of the app, both windows lit: two people.
  var HOUSE = [].concat(tree(62, 122, 1.02, 214), tree(330, 150, .68, 222), [
    R(262, 72, 15, 34, 'shade'), R(259, 68, 21, 7, 'roof2', 2), R(190, 136, 104, 84, 'shade'), P('M176 96H274Q279 96 282 101L306 140Q309 148 301 148H176Z', 'roof2'),
    P('M112 220V132L156 66L200 132V220Z', 'wall'), S('M99 149Q113 143 122 126L149 71Q156 59 163 71L190 126Q199 143 213 149', 'roof', 12.5),
    room('M134 156H178V188H134Z', 156, 188), S('M156 156V188M134 169.4H178', 'wall', 3.2),
    room('M144 128V108A12 12 0 0 1 168 108V128Z', 96, 128), S('M156 96V128M144 113.600H168', 'wall', 2.6),
    R(131, 189, 50, 7, 'wood', 2), C(138, 188, 4, 'roof'), C(150, 188, 4, 'roof'), C(162, 188, 4, 'roof'), C(174, 188, 4, 'roof'),
    P('M224 220V174A12.500 12.500 0 0 1 249 174V220Z', 'wood'), room('M230 181V178A6.500 6.500 0 0 1 243 178V181Z', 171.5, 181), lamp(236.5, 178, 30),
    S('M217 166V218M256 166V218', 'wall', 4), P('M209 166L236.500 146L264 166Q265 170 261 170H212Q208 170 209 166Z', 'roof')]);
  function strip(x, y, w, h, n, a, b) { return Array.from({ length: n }, function (_, i) { var q = w / n; return P('M' + n1(x + i * q) + ' ' + y + 'H' + n1(x + i * q + q) + 'V' + n1(y + h - q / 2) + 'A' + n1(q / 2) + ' ' + n1(q / 2) + ' 0 0 1 ' + n1(x + i * q) + ' ' + n1(y + h - q / 2) + 'Z', i % 2 ? b : a); }); }
  // The app's greengrocer (a 150 x 228 space, the foot of its walls hidden by the hill); no name on it
  var SHOP = [R(8, 88, 134, 140, 'wall'), R(2, 78, 146, 9, 'wood', 2), R(14, 90, 122, 17, 'wood', 3),
    room('M21 122H81A3 3 0 0 1 84 125V175A3 3 0 0 1 81 178H21A3 3 0 0 1 18 175V125A3 3 0 0 1 21 122Z', 122, 178), S('M51 122V178M18 156H84', 'wall', 3.4), R(14, 180, 74, 6, 'wood', 2), lamp(113, 165, 36), R(96, 124, 34, 104, 'wood'), room('M102 131H124V178H102Z', 131, 178), C(104, 187, 2.2, 'gold')]
    .concat(strip(6, 108, 138, 24, 9, 'roof', 'wall'), [R(6, 107, 138, 4, 'roof2')]);
  function put(items, at) {
    return items.map(function (s) {
      var o = Object.assign({}, s);
      if (s.d) o.d = place(s.d, at);
      if (s.c) o.c = [at[0] + at[2] * s.c[0], at[1] + at[2] * s.c[1], at[2] * s.c[2]];
      if (s.w) o.w = s.w * at[2];
      if (s.room) o.room = s.room.map(function (y) { return at[1] + at[2] * y; });
      return o;
    });
  }
  function rand(n) { var s = Math.sin(n * 127.1 + 11.7) * 43758.5453; return s - Math.floor(s); }
  function fenceRow(Lr, x0, x1, n, k) {
    var p = Array.from({ length: n }, function (_, i) { var x = x0 + (x1 - x0) * i / (n - 1); return [x, Lr.at(x) + 2.2]; });
    return [4.7, 1.9].map(function (h) { return { d: 'M' + p.map(function (q) { return f2(q[0]) + ' ' + f2(q[1] - h * k); }).join('L'), f: 'shade', w: k }; })
      .concat([{ d: p.map(function (q) { var x = q[0], y = q[1]; return 'M' + f2(x - 1.2 * k) + ' ' + f2(y) + 'V' + f2(y - 6.3 * k) + 'L' + f2(x) + ' ' + f2(y - 7.9 * k) + 'L' + f2(x + 1.2 * k) + ' ' + f2(y - 6.3 * k) + 'V' + f2(y) + 'Z'; }).join(''), f: 'wall' }]);
  }
  function trail(p) {
    function side(q) { return p.map(function (pt, i) { var a = p[Math.max(0, i - 1)], b = p[Math.min(p.length - 1, i + 1)], dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy); return [pt[0] - q * dy / l * pt[2] / 2, pt[1] + q * dx / l * pt[2] / 2 * .62]; }); }
    function curve(e) { return e.slice(1).map(function (b, i) { var a = e[i], z = e[Math.max(0, i - 1)], nx = e[Math.min(e.length - 1, i + 2)]; return 'C' + [a[0] + (b[0] - z[0]) / 6, a[1] + (b[1] - z[1]) / 6, b[0] - (nx[0] - a[0]) / 6, b[1] - (nx[1] - a[1]) / 6, b[0], b[1]].map(f2).join(' '); }).join(''); }
    var l = side(1), r = side(-1).reverse(); return 'M' + l[0].map(f2).join(' ') + curve(l) + 'L' + r[0].map(f2).join(' ') + curve(r) + 'Z';
  }

  // ---- A scene: { W, H, sun:[x,y,r], drop (how far the sun can sink), hills: [points x4], house:{i, at}, shop:{i, at, far},
  //      fences:[[x0,x1,n,k]], trails:[[i, points]], clouds, mist, stars }
  function build(s) {
    var bottom = s.H + 20, hills = s.hills.map(function (p) { return ridge(p, bottom); }), house = null, shop = null, fence = [], spills = [];
    if (s.house) {
      var at = s.house.at, ox = at[0], oy = at[1], k = at[2];
      house = { i: s.house.i, items: put(HOUSE, at), chimney: [ox + k * 269.5, oy + k * 67, k / .37], windows: [[ox + k * 156, oy + k * 172, k * 34], [ox + k * 156, oy + k * 112, k * 26], [ox + k * 236.5, oy + k * 176, k * 18]] };
      spills = [[place('M222 199H251L262 222H212Z', at), oy + k * 199.5, oy + k * 226], [place('M134 204H178L190 222H120Z', at), oy + k * 202, oy + k * 224]];
      (s.fences || []).forEach(function (f) { fence = fence.concat(fenceRow(hills[s.house.i], f[0], f[1], f[2], f[3] || 1)); });
    }
    if (s.shop) shop = { i: s.shop.i, far: s.shop.far || 0, items: put(SHOP, s.shop.at) };
    var tufts = s.tufts || [], blades = Array.from({ length: Math.ceil(s.W / 5) + 2 }, function (_, i) { return [-2 + i * 5 + 3 * rand(i + 300), 2.5 + 3 * rand(i + 700), 1 + 3 * (rand(i + 900) - .5)]; })
      .concat([].concat.apply([], tufts.map(function (t, g) { return Array.from({ length: 8 }, function (_, i) { var d = i - 3.5; return [t[0] + d * 1.5 + rand(i + g * 9), t[1] * (17 - Math.abs(d) * 2.1 + 5 * rand(i + g * 17)), t[1] * (d * 1.9 + 1.4)]; }); })));
    if (s.house && s.house.i === 3) { var hx0 = s.house.at[0] + 96 * s.house.at[2], hx1 = s.house.at[0] + 300 * s.house.at[2]; blades = blades.filter(function (b) { return b[0] < hx0 || b[0] > hx1; }); }
    var stars = Array.from({ length: s.stars || 0 }, function (_, i) { return [rand(i + 40) * s.W, rand(i + 80) * (hills[0].top - 10) * .85, .5 + 1.1 * rand(i + 120), rand(i + 160)]; });
    return { W: s.W, H: s.H, shade: s.shade || s.H, ground: s.ground, upto: s.upto, sun: s.sun, drop: s.drop || 0, hills: hills, house: house, shop: shop, fence: fence, spills: spills, blades: blades,
      deep: s.deep || 0, trails: (s.trails || []).map(function (q) { return { i: q[0], d: new Path2D(trail(q[1])) }; }), clouds: s.clouds || [], mist: s.mist || [[], [], []], stars: stars, front: s.front };
  }

  // ---- Painting (the app's order: sky, glow, halos, light, sun, clouds, then each hill with what stands on it)
  var FALL = [[0, 1], [.2, .88], [.4, .6], [.6, .3], [.8, .09], [1, 0]];
  function blob(c, x, y, rx, ry, color, a) {
    if (a <= .002 || rx <= 0 || ry <= 0) return;
    c.save(); c.translate(x, y); c.scale(rx, ry);
    var g = c.createRadialGradient(0, 0, 0, 0, 0, 1); FALL.forEach(function (f) { g.addColorStop(f[0], rgba(color, a * f[1])); });
    c.fillStyle = g; c.beginPath(); c.arc(0, 0, 1, 0, TAU); c.fill(); c.restore();
  }
  function ring(c, x, y, r, w, color, a) {
    var Rr = r + w, g = c.createRadialGradient(x, y, 0, x, y, Rr);
    [[0, 0], [r - w * 1.6, 0], [r - w * .7, .4], [r, 1], [r + w * .5, .32], [Rr, 0]].forEach(function (q) { g.addColorStop(clamp(q[0] / Rr), rgba(color, a * q[1])); });
    return g;
  }
  function drift(t, way, fn) { [0, .5].forEach(function (k) { var p = (t / 24 + k) % 1; fn(way * (p - .5), Math.pow(Math.sin(p * Math.PI), 2)); }); }
  function cloud(c, x, y, w, h, color, a) {
    var g = c.createLinearGradient(x - w / 2, 0, x + w / 2, 0); [[0, 0], [.25, .7], [.5, 1], [.78, .6], [1, 0]].forEach(function (q) { g.addColorStop(q[0], rgba(color, a * q[1])); });
    c.fillStyle = g; c.beginPath(); c.moveTo(x - w / 2, y);
    c.bezierCurveTo(x - w * .3, y - h * .5, x - w * .16, y - h, x + w * .02, y - h * .9); c.bezierCurveTo(x + w * .2, y - h * .8, x + w * .3, y - h * .25, x + w / 2, y); c.bezierCurveTo(x + w * .2, y + h * .35, x - w * .2, y + h * .35, x - w / 2, y); c.fill();
  }
  function paint(c, items, Cl, far, lit) {
    function col(n) { return far ? blend(Cl[n], Cl.haze, far) : Cl[n]; }
    c.lineCap = 'round'; c.lineJoin = 'round';
    items.forEach(function (s) {
      if (s.lamp) { var lg = c.createRadialGradient(s.c[0], s.c[1], 0, s.c[0], s.c[1], s.c[2] * (1 + .5 * lit)); [[0, .75], [.45, .22], [1, 0]].forEach(function (q) { lg.addColorStop(q[0], rgba(Cl.lamp, Math.min(1, q[1] * (1 + lit)))); }); c.fillStyle = lg; c.beginPath(); c.arc(s.c[0], s.c[1], s.c[2] * (1 + .5 * lit), 0, TAU); c.fill(); return; }
      var f; if (s.room) { f = c.createLinearGradient(0, s.room[0], 0, s.room[1]); f.addColorStop(0, Cl.moon); f.addColorStop(1, Cl.gold); } else f = col(s.f);
      var p = new Path2D(s.d || ''); if (s.c) p.arc(s.c[0], s.c[1], s.c[2], 0, TAU);
      if (s.w) { c.strokeStyle = f; c.lineWidth = s.w; c.stroke(p); } else { c.fillStyle = f; c.fill(p); }
    });
    c.lineCap = 'butt';
  }
  function smoke(c, t, Cl, ch) {
    for (var k = 0; k < 12; k++) { var p = (t / 12 + k / 12) % 1, q = p * p * .4 + p * .6; blob(c, ch[0] + 34 * p * p + 3 * p * Math.sin(p * 7 - t * TAU / 6), ch[1] - 26 * q, 2 * ch[2] + 8 * p, 3 * ch[2] + 5.5 * p, Cl.smoke, Cl.smokeA * smooth(p / .08) * Math.pow(1 - p, 1.3)); }
  }
  function grass(c, r, t, still, Cl, blades) {
    c.fillStyle = Cl.hills[3][0]; c.beginPath();
    blades.forEach(function (b) {
      var x = b[0], h = b[1], lean = b[2], y = r.at(x) + 3, s = clamp(lean + (still ? 0 : h / 11 * (2.4 * wave(t, 6, -x / 230) + .9 * wave(t, 3, -x / 120))), -.75 * h, .75 * h), tip = y - 1.5 - h + s * s / (h * 3.2), w = .75 + h * .03;
      c.moveTo(x - w, y); c.quadraticCurveTo(x - w * .6 + s * .12, y - h * .62, x + s, tip); c.quadraticCurveTo(x + w * .9 + s * .2, y - h * .5, x + w, y); c.closePath();
    });
    c.fill();
  }

  function draw(c, Z, o) {
    var Cl = palette(o.eve), W = Z.W, H = Z.H, y0 = o.y0 || 0, still = !!o.still, t = still ? 3 : o.time;
    if (Z.deep) Cl.zen = blend(Cl.zen, N.zen, Z.deep);
    if (Z.front) { var fk = o.eve <= 1 ? smooth(o.eve) : 1, fn = o.eve > 1 ? smooth(o.eve - 1) : 0; Cl.hills[3] = [0, 1].map(function (j) { var a = blend(Z.front.light[j], Z.front.dark[j], fk); return fn ? blend(a, Z.front.night[j], fn) : a; }); }
    var sx = Z.sun[0], sy = Z.sun[1] + Z.drop * clamp(o.sink || 0, 0, 1.2), sr = Z.sun[2];
    var live = (o.taps || []).map(function (p) { return { x: p.x, y: p.y, age: o.now - p.t }; }).filter(function (p) { return p.age >= 0 && p.age < LIFE; });
    var calm = still ? Math.max.apply(null, [0].concat(live.map(function (p) { return hump(p.age / 1.2, .25); }))) : 0;
    function reach(p) { return .1 + Math.hypot(p.x - sx, p.y - sy) / 560; }
    var flare = still ? 0 : 1 - live.reduce(function (k, p) { return k * (1 - hump((p.age - reach(p)) / .85, .3)); }, 1);
    var breath = still ? .5 : .5 + .5 * wave(t, 6), slow = still ? .5 : .5 + .5 * wave(t, 12, .3), lift = Math.max(calm, flare);
    var horizon = Z.hills[0].top, lit = clamp(o.eve - .6, 0, 1.4);
    // 1 sky: the app's three stops over the land, a deeper zenith above them (Passionfroot's dark top)
    var g = c.createLinearGradient(0, y0, 0, horizon + 40), tall = horizon + 40 - y0;
    g.addColorStop(0, Cl.zen); g.addColorStop(clamp(1 - 158 / tall), Cl.sky[0]); g.addColorStop(clamp(1 - 79 / tall), Cl.sky[1]); g.addColorStop(1, Cl.sky[2]);
    c.fillStyle = g; c.fillRect(0, y0, W, H - y0);
    // stars, once the evening is late
    var sa = Cl.star * smooth((o.eve - 1.15) / .6);
    if (sa > .01) Z.stars.forEach(function (s) { var tw = still ? 1 : .75 + .25 * wave(t, 4 + s[3] * 5, s[3]); c.fillStyle = rgba('#FFF4E4', sa * tw * (.5 + .5 * s[3])); c.beginPath(); c.arc(s[0], y0 + s[1] * (1 - y0 / horizon), s[2] * .5, 0, TAU); c.fill(); });
    var sunUp = clamp(1 - (sy - sr - Z.hills[1].at(sx)) / (sr * 2.2));
    blob(c, sx, sy + sr * .5, sr * (5.2 + .5 * slow), sr * (2.6 + .3 * slow), Cl.glow, (Cl.sky2 + .1 * slow + .22 * lift) * mix(.45, 1, sunUp));
    for (var k = 0; k < 3; k++) { var hp = (t / 12 + k / 3) % 1; c.fillStyle = rgba(Cl.glow, Cl.halo * Math.pow(Math.sin(hp * Math.PI), 2) * sunUp); c.beginPath(); c.arc(sx, sy, sr + 6 + 62 * hp + 12 * flare, 0, TAU); c.fill(); }
    var rr = sr * (2.05 + .22 * breath + .5 * lift); blob(c, sx, sy, rr, rr, Cl.glow, (Cl.near + .14 * breath + .32 * lift) * mix(.5, 1, sunUp));
    g = c.createLinearGradient(0, sy - sr, 0, sy + sr); g.addColorStop(0, Cl.sun[0]); g.addColorStop(1, Cl.sun[1]); c.fillStyle = g; c.beginPath(); c.arc(sx, sy, sr + 2.5 * flare, 0, TAU); c.fill();
    Z.clouds.forEach(function (q) { drift(t, q[4], function (dx, kk) { cloud(c, q[0] + dx, q[1], q[2], q[3], Cl.cloud, Cl.cloudA * q[5] * kk); }); });
    // hills, far to near, each with what stands on it
    Z.hills.forEach(function (r, i) {
      var near = i / (Z.hills.length - 1), ab = Cl.hills[i];
      if (Z.shop && Z.shop.i === i) paint(c, Z.shop.items, Cl, Z.shop.far, lit);
      if (Z.house && Z.house.i === i) { smoke(c, t, Cl, Z.house.chimney); paint(c, Z.house.items, Cl, 0, lit); }
      if (i === 3 && Z.blades.length) grass(c, r, t, still, Cl, Z.blades);
      g = c.createLinearGradient(0, r.top, 0, i === 3 ? Z.shade : r.top + 62); g.addColorStop(0, ab[0]); g.addColorStop(1, ab[1]); c.fillStyle = g; c.fill(r.body);
      c.save(); c.clip(r.body);
      blob(c, sx, r.at(sx) - 4, 120 + 40 * near, 46, Cl.rim, mix(o.eve >= 1 ? .34 : .4, .1, near) * (1 + .25 * breath + 1.1 * lift) * mix(.35, 1, sunUp));
      g = c.createLinearGradient(sx - 150, 0, sx + 150, 0); [[0, 0], [.3, .35], [.5, 1], [.7, .35], [1, 0]].forEach(function (q) { g.addColorStop(q[0], rgba(Cl.rim, q[1] * mix(.7, .28, near) * (1 + .2 * breath + .6 * lift) * mix(.3, 1, sunUp))); });
      c.strokeStyle = g; c.lineWidth = 2.4; c.stroke(r.line);
      if (!still) {
        var p = (t / 12 + .22 * i) % 1, x = -80 + p * (W + 160); blob(c, x, r.at(clamp(x, 0, W)) + 4, 84, 26, Cl.rim, .3 * Math.sin(p * Math.PI) * mix(.4, 1, sunUp));
        var rings = live.map(function (q) { var age = q.age - .055 * (3 - i); return { p: q, r: 440 * (1 - Math.pow(1 - clamp(age / 1.45), 2)) + 4, k: smooth(age / .12) * (1 - smooth((age - .5) / .85)) }; }).filter(function (q) { return q.k > 0; });
        var share = Math.pow(Math.max(1, rings.reduce(function (n, q) { return n + q.k; }, 0)), -.7);
        rings.forEach(function (q) { c.fillStyle = ring(c, q.p.x, q.p.y, q.r, 46, Cl.rim, mix(.56, .3, near) * q.k * share); c.fillRect(0, 0, W, H); c.strokeStyle = ring(c, q.p.x, q.p.y, q.r, 58, Cl.sun[0], .95 * q.k * share); c.lineWidth = 3.4; c.stroke(r.line); });
      }
      Z.trails.forEach(function (q) { if (q.i === i) { c.fillStyle = rgba(Cl.rim, Cl.trail); c.fill(q.d); } });
      if (Z.house && Z.house.i === i) Z.spills.forEach(function (s) { g = c.createLinearGradient(0, s[1], 0, s[2]); g.addColorStop(0, rgba(Cl.lamp, Math.min(1, .5 * (1 + lit)))); g.addColorStop(1, rgba(Cl.lamp, 0)); c.fillStyle = g; c.fill(new Path2D(s[0])); });
      if (i < 3) (Z.mist[i] || []).forEach(function (m) { var y = Z.hills[i + 1].at(m[0]) - 1, amt = Cl.mistA * m[2] * 1.3 * (1 + .5 * lift); drift(t + 5 * i, 46 * (i % 2 ? -1 : 1), function (dx, q) { blob(c, m[0] + dx, y, m[1], 17, Cl.mist, amt * q); }); });
      c.restore();
      if (Z.house && Z.house.i === i) paint(c, Z.fence, Cl, 0, lit);
    });
    // a warm glow round the lit windows, stronger as it gets dark
    if (Z.house && lit > .05) Z.house.windows.forEach(function (w) { blob(c, w[0], w[1], w[2] * 1.6, w[2] * 1.3, Cl.lamp, .22 * lit); });
    if (!still) live.forEach(function (p) { var rr2 = 24 + 26 * out(p.age / .5); blob(c, p.x, p.y, rr2, rr2, Cl.rim, .36 * hump(p.age / .55, .16)); });
    if (still) live.forEach(function (p) { blob(c, sx, sy, sr * 2.4, sr * 2.4, Cl.glow, .35 * calm); });
  }

  // ---- Mount: one canvas and its scenes (one per shape); the scene whose aspect is nearest the canvas's is drawn,
  //      cover-fit and anchored at its foot. With `ground` (where a panel starts, in CSS px) the scene hangs from that
  //      edge instead: what stands on its `ground` keeps 24 px to the panel at every width and panel height. Runs at most 30 frames a second and only while on screen; with Reduce
  //      Motion it paints still frames (the app's `still`), and moves only through cross-fades.
  var reduce = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
  function mount(canvas, opts) {
    var scenes = opts.scenes.map(build), Z = scenes[0], state = { eve: opts.eve || 0, sink: opts.sink || 0, taps: [] };
    var ctx = canvas.getContext('2d'), scale = 1, offX = 0, offY = 0, y0 = 0, visible = false, raf = 0, last = -1e9, t0 = performance.now(), anim = null, cssW = 0, cssH = 0;
    function fit() {
      var rect = canvas.getBoundingClientRect(), dpr = Math.min(window.devicePixelRatio || 1, opts.dpr || 1.5), a = rect.width / Math.max(rect.height, 1);
      if (!rect.width || !rect.height) return;
      Z = scenes.reduce(function (best, z) { return Math.abs(Math.log(a * z.H / z.W)) < Math.abs(Math.log(a * best.H / best.W)) ? z : best; }, scenes[0]);
      if (opts.ground) Z = scenes.filter(function (z) { return !z.upto || rect.width <= z.upto; }).pop();
      cssW = rect.width; cssH = rect.height;
      canvas.width = Math.ceil(rect.width * dpr); canvas.height = Math.ceil(rect.height * dpr);
      scale = Math.max(rect.width / Z.W, rect.height / Z.H); offX = (rect.width - Z.W * scale) / 2; offY = rect.height - Z.H * scale; y0 = 0;
      if (opts.ground) { scale = rect.width / Z.W; offX = 0; offY = opts.ground() - 24 - Z.ground * scale; y0 = Math.min(0, -offY / scale); }
      if (opts.focusX !== undefined) offX = clamp(rect.width / 2 - opts.focusX * Z.W * scale, rect.width - Z.W * scale, 0);
      var kx = canvas.width / rect.width, ky = canvas.height / rect.height;   // whole pixels: no half-covered last column
      ctx.setTransform(kx * scale, 0, 0, ky * scale, kx * offX, ky * offY);
      frame(performance.now());
      if (opts.onfit) opts.onfit(api);
    }
    function frame(now) {
      if (anim) { var k = clamp((now - anim.start) / anim.dur), e = anim.ease(k); state.eve = mix(anim.from.eve, anim.to.eve, e); state.sink = mix(anim.from.sink, anim.to.sink, e); if (k >= 1) anim = null; }
      ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, canvas.width, canvas.height); ctx.restore();
      draw(ctx, Z, { y0: y0, eve: state.eve, sink: state.sink, time: (now - t0) / 1000, now: now / 1000, taps: state.taps, still: reduce.matches || !!opts.still });
    }
    function loop(now) {
      raf = 0; if (!visible) return;
      var still = reduce.matches || opts.still, busy = anim || state.taps.some(function (p) { return now / 1000 - p.t < LIFE; });
      if (now - last >= 33) { last = now; frame(now); }
      if (!still || busy) raf = requestAnimationFrame(loop);
    }
    function wake() { if (!raf && visible) raf = requestAnimationFrame(loop); }
    new IntersectionObserver(function (es) { visible = es[es.length - 1].isIntersecting; wake(); }, { rootMargin: '80px' }).observe(canvas);
    new ResizeObserver(fit).observe(canvas);
    var api = {
      toScene: function (cx, cy) { var r = canvas.getBoundingClientRect(); return [(cx - r.left - offX) / scale, (cy - r.top - offY) / scale]; },
      // where a scene point lands in the canvas's own CSS box, for drawings laid over it
      toBox: function (x, y) { return [offX + x * scale, offY + y * scale]; },
      scale: function () { return scale; },
      scene: function () { return Z; },
      tap: function (cx, cy) { var p = api.toScene(cx, cy), now = performance.now() / 1000; state.taps = state.taps.filter(function (q) { return now - q.t < LIFE; }); state.taps.push({ x: p[0], y: p[1], t: now }); wake(); },
      // move the evening to {eve, sink} over `dur` ms on the app's sunset curve (Reduce Motion: a 0.3 s cross-fade-like ease)
      go: function (to, dur) {
        var now = performance.now(); if (reduce.matches) dur = 300;
        anim = { start: now, dur: dur, from: { eve: state.eve, sink: state.sink }, to: { eve: to.eve === undefined ? state.eve : to.eve, sink: to.sink === undefined ? state.sink : to.sink }, ease: reduce.matches ? smooth : (to.ease || sunset) };
        if (!visible) { state.eve = anim.to.eve; state.sink = anim.to.sink; anim = null; frame(now); } else wake();
      },
      state: state
    };
    if (opts.tappable !== false) canvas.addEventListener('pointerdown', function (e) { if (e.button === 0 && e.isPrimary) api.tap(e.clientX, e.clientY); });
    fit();
    return api;
  }
  // the app's `sunset` spring (0.8 s, bounce 0.14) as a curve: a little overshoot, then settles
  function sunset(x) { if (x >= 1) return 1; var s = 1 - Math.exp(-6.5 * x) * Math.cos(5.6 * x); return s + (1 - s) * smooth((x - .75) / .25); }
  window.Land = { mount: mount, palette: palette };
})();
