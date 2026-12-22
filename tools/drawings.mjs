/* The app's own drawings for the page, from the two HTML designs of the new tabs in the app's repo:
   dishes/ («Котелок на огне», the pot on the fire) and list/ («Полка дома», the shelf at home).

       node tools/drawings.mjs        # reads ../MealPlan/design/tabs-2026-12-22, writes tools/drawings.json

   Run it only when a drawing changes there; tools/build.py reads the JSON, so the page builds without that repo.
   Colours are the light look, written into the shapes (the page has no dark look). A thing on the shelf takes its
   ghost from the same drawing: --g and --h, set where it is used, repaint every shape of it. */
import fs from 'node:fs'
import path from 'node:path'
import vm from 'node:vm'
import { fileURLToPath } from 'node:url'

const HERE = path.dirname(fileURLToPath(import.meta.url))
const APP = path.resolve(HERE, '../../MealPlan')
const SRC = path.join(APP, 'design/tabs-2026-12-22')
const read = f => fs.readFileSync(path.join(SRC, f), 'utf8')

const WEEK = ['bolognese', 'chicken_lentils', 'burgers', 'chicken_soy_rice', 'pork_soy_rice', 'lentil_soup', 'pasta_casserole']

/** One decimal is a tenth of a point: nothing moves on screen, and the page gets a third lighter */
const short = s => s.replace(/ (d|cx|cy|r|rx|ry|x|y|x1|y1|x2|y2|width|height|stroke-width)="([^"]*)"/g, (m, a, v) =>
  ` ${a}="${v.replace(/-?\d*\.\d+/g, n => String(+(+n).toFixed(1)))}"`).replace(/ class="(?:food|sun|fl|embers?)"/g, '').replace(/\s+\/>/g, '/>').replace(/\s+>/g, '>').replace(/ {2,}/g, ' ')
const own = (s, p) => s.replace(/\bid="(\w+)"/g, `id="${p}$1"`).replace(/url\(#(\w+)\)/g, `url(#${p}$1)`)

// ---- The dishes ------------------------------------------------------------------------------------------------------
const recipes = JSON.parse(fs.readFileSync(path.join(APP, 'MealPlan/Resources/recipes.json'), 'utf8')).recipes
  .map(r => ({ ...r, weight: r.cookedWeight, ing: r.ingredients.map(i => [i.productId, i.quantity]) }))
const D = vm.createContext({ RECIPES: recipes })
vm.runInContext(['draw.js', 'food.js', 'world.js'].map(f => read('dishes/src/' + f)).join('\n') + `
  this.api = { TOKENS, vesselArt, dishPic, lookOf, VESSEL, lidOf, steamOf, BASE, P, S, G, clipTo, tuft, ridge, sky, sun, cloud, hill, stars, campfire, stand, rug }`, D)
const d = D.api, light = d.TOKENS.light
const flat = s => own(short(s.replace(/style="(fill|stroke):var\(--(\w+)\)"/g, (m, k, t) => `${k}="${light[t]}"`)
  .replace(/style="(fill|stroke):(#\w+)"/g, '$1="$2"')
  .replace(/style="stop-color:(?:var\(--(\w+)\)|(#\w+));stop-opacity:([\d.]+)"/g, (m, t, h, o) => `stop-color="${t ? light[t] : h}"${o === '1' ? '' : ` stop-opacity="${o}"`}`)), 'd')

const box = (r, more) => d.dishPic(r, { w: 236, h: 192, ...more }).match(/viewBox="([^"]+)"/)[1]
const bowlBox = r => d.dishPic(r, { w: 50, h: 36, vessel: 'bowl' }).match(/viewBox="([^"]+)"/)[1]
const food = s => s.match(/<g class="food">([\s\S]*)<\/g>$/)[1]
const out = { symbols: {}, dishes: {}, land: '', lay: '', shelf: {}, products: {} }
for (const id of WEEK) {
  const r = recipes.find(x => x.id === id), look = d.lookOf(r), v = look.v, plate = look.one && !['peppers', 'omelette'].includes(look.one) ? 'plate' : 'bowl'
  const whole = d.vesselArt(r).svg, at = whole.indexOf('<g class="food">'), bowl = d.vesselArt(r, { vessel: 'bowl', tiny: true }).svg
  out.symbols['v-' + v] ||= flat(whole.slice(0, at))
  out.symbols['l-' + v] ||= flat(d.lidOf(d.VESSEL[v](.54), d.VESSEL[v](.54).hue, d.VESSEL[v](.54).knob))
  out.symbols['f-' + id] = flat(food(whole))
  out.symbols['b-' + plate] ||= flat(d.vesselArt(r, { vessel: 'bowl', tiny: true, empty: true }).svg)
  out.symbols['p-' + id] = flat(food(bowl))
  out.dishes[id] = { vessel: v, bowl: plate, box: box(r), bowlBox: bowlBox(r), steam: flat(d.steamOf(d.VESSEL[v](.54), look.base ? d.BASE[look.base][0] : 12)) }
}
{ // the evening the pot stands in (variants.js, land1) and the fire with the rug beside it (V1.view)
  const { ridge, sky, sun, cloud, hill, stars, tuft } = d, near = ridge([[-20, 318], [70, 306], [170, 300], [270, 284], [400, 290]])
  out.land = flat(sky(378, 330, 330) + `<g class="night"><rect width="378" height="330" fill="#1D1040" opacity=".5"/>${stars(378, 200)}</g>` + cloud(86, 150, 190, 22, .5) + cloud(330, 112, 150, 16, .4) + `<g class="sunset">${sun(300, 214, 40)}</g>` +
    hill(ridge([[-20, 262], [60, 236], [150, 262], [240, 268], [330, 244], [400, 252]]), 420, 'hillA0', 'hillA1', 300, 60) + hill(ridge([[-20, 288], [50, 284], [130, 262], [220, 282], [300, 274], [400, 284]]), 420, 'hillB0', 'hillB1', 300, 60) + hill(near, 654, 'near0', 'near1', 300, 150, 1) +
    tuft(22, 330, .9, 'hillC0') + tuft(214, 312, .7, 'hillC0') + tuft(362, 306, .8, 'hillC0') +
    hill(ridge([[-20, 436], [120, 426], [260, 432], [400, 422]]), 654, 'near1', 'deep', 190, 120, 1))
  out.lay = flat(d.rug(248, 318, 118, 34) + `<g transform="translate(120 338)">${d.campfire(true)}${d.stand()}</g>`)
}

// ---- The shelf -------------------------------------------------------------------------------------------------------
const L = vm.createContext({})
vm.runInContext(['art.js', 'scenes.js', 'data.js'].map(f => read('list/src/' + f)).join('\n') + `
  this.api = { P, R, sky, sun, hill, ridge, board, plank, thing, size, ITEMS, HOME, defsRoom }`, L)
const l = L.api, tokens = Object.fromEntries([...read('list/src/tokens.css').split('.dark{')[0].matchAll(/--(\w+):([^;}]+)/g)].map(m => [m[1], m[2]]))
const ghost = Object.fromEntries([...read('list/src/style.css').match(/\.gh\{([^}]+)\}/)[1].matchAll(/--(\w+):var\(--(ghost2?)\)/g)].map(m => [m[1], m[2]]))
const paint = (s, gh) => own(short(s.replace(/style="(fill:none;)?(fill|stroke):(?:var\(--(\w+)\)|([^"]+))"/g, (m, none, k, t, raw) => {
  const c = t ? tokens[t] : raw, f = none ? 'fill="none" ' : ''
  return gh && ghost[t] ? `${f}style="${k}:var(--${ghost[t] === 'ghost' ? 'g' : 'h'},${c})"` : `${f}${k}="${c}"` })
  .replace(/style="stop-color:(?:var\(--(\w+)\)|(#\w+));stop-opacity:([\d.]+)"/g, (m, t, h, o) => `stop-color="${t ? tokens[t] : h}"${o === '1' ? '' : ` stop-opacity="${o}"`}`)
  .replace(/ class="(f|s)"/g, '')), 'l')
{ // the shelf as variants.js draws it (SHELF_V.card), its things listed apart so each has a place of its own
  const { sky, sun, hill, ridge, board, plank } = l, h = 252
  const of = s => l.ITEMS.filter(i => i[2] === s).map(i => [i[0], i[2]]), boards = [[126, [...of('dry'), ...l.HOME.map(i => [i[0], 'home'])]], [184, [...of('bread'), ...of('meat'), ...of('dairy')]], [240, of('veg')]]
  const halo = s => s.replace(/class="halo2"/g, `fill="${tokens.glow}" opacity=".16"`).replace(/class="halo1"/g, `fill="${tokens.glow}" opacity=".26"`).replace(/class="far"/g, 'opacity=".42"').replace(/class="near"/g, 'opacity=".7"')
  out.shelf.back = paint(`<defs>${l.defsRoom.replace(/<linearGradient id="room"[\s\S]*?<\/linearGradient>/, '')}<linearGradient id="under" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2A1238" stop-opacity=".28"/><stop offset="1" stop-color="#2A1238" stop-opacity="0"/></linearGradient></defs>` +
    halo(sky(378, h, 230) + sun(296, 150, 40)) + hill(ridge([[-6, 190], [90, 172], [200, 182], [290, 164], [384, 172]]), h, 0, 296) + hill(ridge([[-6, 218], [100, 208], [210, 220], [384, 200]]), h, 1, 296) +
    '<ellipse cx="189" cy="150" rx="260" ry="140" fill="url(#lamp)"/>' + boards.map(([y], i) => plank(y, 378, i === 2 ? 14 : 7)).join(''))
  out.shelf.things = boards.flatMap(([y, list]) => { const pl = board(list.map(i => i[0]), 14, 364, 4, 1.02); return list.map(([n, s], j) => ({ n, s, x: +pl[j].x.toFixed(1), y: y + .5, k: +pl[j].k.toFixed(3) })) })
  for (const { n } of out.shelf.things) { const s = l.thing(n); out.products[n] = { svg: paint(s, true), size: l.size(n).map(q => +q.toFixed(1)) } }
}
const file = path.join(HERE, 'drawings.json')
fs.writeFileSync(file, JSON.stringify(out, null, 1) + '\n')
const left = JSON.stringify(out).match(/var\(--(?![gh],)\w+|class=\\"(?!night|sunset|ember|fire|fl |steam)[^"]*/g)
console.log(path.relative(process.cwd(), file), fs.statSync(file).size, 'bytes;', Object.keys(out.symbols).length, 'symbols,', Object.keys(out.products).length, 'products; unresolved:', left ? [...new Set(left)] : 'none')
