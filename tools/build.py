"""Builds the twelve pages of the Weekpot site from one place, so its four languages never drift apart:
index.html, privacy.html, support.html in English and ru/, uk/, de/ with the same three. Which one a visitor sees is the
browser's language (LANG_PICK); there is no language link. Texts are the store page's facts
(MealPlan/docs/store-page/en-US.md, ru.md); sample data only, no shop or brand names, no prices of the app.

    python3 -I tools/build.py        # writes the pages and stamps ?v=<hash> on the CSS and JS

The pot card and the shelf are the app's own drawings, exported by tools/drawings.mjs into tools/drawings.json.

Edit the texts and markup here, never the generated HTML."""
import hashlib, html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://ogphantom.github.io/weekpot-site/"
STORE = "https://apps.apple.com/app/id6849837502"
MAIL = "storschajnikita@gmail.com"
ART = json.loads((ROOT / "tools/drawings.json").read_text())


def stamp(rel):
    return hashlib.sha1((ROOT / rel).read_bytes()).hexdigest()[:8]


def words(text, start=0):
    """Each word in its own span for the word-by-word reveal; <br> keeps the hand-made line breaks."""
    out, i = [], start
    for line in text.split("<br>"):
        ws = []
        for w in line.split():
            ws.append(f'<span class="w" style="--i:{i}">{w}</span>')
            i += 1
        out.append(" ".join(ws))
    return "<br>".join(out)


CLOSE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></svg>'
MORE = '<svg class="more" viewBox="0 0 8 14" aria-hidden="true"><path d="M1.5 1.5L7 7l-5.500 5.500"/></svg>'
TICK = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M5 10.5l3.4 3.4L15.2 6.8"/></svg>'
AGAIN = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M19.5 12a7.5 7.5 0 1 1-2.2-5.3"/><path d="M19.8 4.2v4.4h-4.4"/></svg>'
SCAN = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 8.5V6a2 2 0 0 1 2-2h2.5M15.5 4H18a2 2 0 0 1 2 2v2.5M20 15.5V18a2 2 0 0 1-2 2h-2.5M8.5 20H6a2 2 0 0 1-2-2v-2.5M4 12h16"/></svg>'

# The card's hills (the app's DuskHills): the far one plum at 55 %, the near one the deepest plum.
HILLS = ('<svg class="hills" viewBox="0 0 380 60" preserveAspectRatio="none" aria-hidden="true">'
         '<path d="M0 24C60 8 112 12 170 24S292 40 380 14V60H0Z" fill="rgba(106,60,134,.55)"/>'
         '<path d="M0 42C70 28 140 32 200 42S322 52 380 34V60H0Z" fill="#3B1D52"/></svg>')

# «Куда ушло» marks (MealPlan PurchaseDrawings.swift, SpendingMark, 40 x 40), light colours.
C = dict(print="#D3BEDF", timber="#5B2A7A", roof="#E2694F", roofShade="#C4503F", roomTop="#FFF1DC", crownShade="#7F4A8E", gold="#F6BE73", goldShade="#E09A4E")


def mark(kind):
    p = lambda d, f: f'<path d="{d}" fill="{C[f]}"/>'
    ln = lambda d, f, w, o=1: f'<path d="{d}" fill="none" stroke="{C[f]}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" stroke-opacity="{o}"/>'
    disc = lambda x, y, r, f: f'<circle cx="{x}" cy="{y}" r="{r}" fill="{C[f]}"/>'
    rect = lambda x, y, w, h, f, r=0: f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{C[f]}"/>'
    if kind == "meat":
        body = ln("M25.5 25.5L32 32", "print", 4.2) + disc(34, 31, 3, "print") + disc(31, 34, 3, "print") + \
            p("M8 15C8 8 14 5 20 7 28 10 31 18 28 25 22 31 8 27 8 15Z", "roof") + ln("M12 14C13 10 17 9 20 10", "roomTop", 2.4, .7)
    elif kind == "sweets":
        body = p("M12 20L3 13 4 27ZM28 20L37 13 36 27Z", "goldShade") + disc(20, 20, 10, "roof") + ln("M13.5 13C18 17 18 24 14 28M21 10.5C26 15 26 25 21 29.5", "roomTop", 2.4)
    elif kind == "produce":
        r = 30 / 8
        body = "".join(disc(round(5 + r + i * (30 - 2 * r) / 3, 2), 19, round(r + .6, 2), "roof") for i in range(4)) + \
            "".join(disc(round(5 + 2.2 * r + i * (30 - 4.4 * r) / 2, 2), round(20 - 1.5 * r, 2), round(r + .4, 2), "roof") for i in range(3)) + \
            rect(5, 20, 30, 15.6, "goldShade", 1.5) + ln("M7 27.8h26", "roofShade", 1.2, .5) + ln("M12.7 9.5l2-3M20 9.5l2-3M27.3 9.5l2-3", "crownShade", 2)
    elif kind == "dairy":
        body = p("M9 34V18C9 14 12 13 12 9V7H20V9C20 13 23 14 23 18V34Q23 36 21 36H11Q9 36 9 34Z", "print") + rect(11, 4, 10, 5, "timber", 1.5) + \
            rect(9, 21, 14, 8, "timber") + p("M30.5 19C35 19 37 27 37 30 37 34 34 36 30.5 36 27 36 24 34 24 30 24 27 26 19 30.5 19Z", "gold")
    elif kind == "ready":
        body = p("M5 12Q20 1 35 12L20 36Z", "gold") + p("M4 13Q2 9 6 7.5 20-1 34 7.5 38 9 36 13 20 2 4 13Z", "goldShade") + \
            disc(15, 15, 3.4, "roof") + disc(25, 14, 3.4, "roof") + disc(20, 24, 3.2, "roof")
    return f'<svg viewBox="0 0 40 40" aria-hidden="true">{body}</svg>'


def slip(L):
    """A receipt from the till (MealPlan ScenePen.slip): a torn top edge, the shop's awning, the five lines the check
    beside it is read from, the total."""
    w, h, x, y = 180, 300, 0, 0
    teeth = round(w / 9); half = w / teeth / 2
    edge = f"M{x} {y + 5}" + f"l{half:.3f} -5l{half:.3f} 5" * teeth + f"V{h}H{x}Z"
    line = lambda y, a, b: f'<text x="16" y="{y}">{a}</text><text x="{w - 16}" y="{y}" text-anchor="end">{b}</text>'
    rows = "".join(f'<g class="ln" data-y="{74 + 28 * i}">{line(78 + 28 * i, n, f"{s:.2f}".replace(".", L["decimal"]))}</g>'
                   for i, (n, _, _, s) in enumerate(L["receipt"]))
    q = 12
    awning = f'<rect x="{w / 2 - 3.5 * q}" y="20" width="{7 * q}" height="4" fill="#C4503F"/>' + "".join(
        f'<path d="M{w / 2 - 3.5 * q + i * q} 24h{q}v9a{q / 2} {q / 2} 0 0 1 -{q} 0Z" fill="{"#F6DCE0" if i % 2 else "#E2694F"}"/>' for i in range(7))
    total = f'{sum(r[3] for r in L["receipt"]):.2f}'.replace(".", L["decimal"])
    return (f'<svg viewBox="0 0 {w} {h}" aria-hidden="true"><path d="{edge}" fill="#fff"/>{awning}{rows}'
            f'<path d="M16 208h{w - 32}" stroke="#CFC6D8" stroke-width="1.5" stroke-dasharray="4 4"/>'
            f'<g class="ln-sum">{line(232, L["total"], total)}</g></svg>')


def art():
    """Every drawing the page uses more than once, defined once: a dish is its vessel, its food and its lid, a thing on
    the shelf takes its ghost from the same shapes (--g and --h, .gh in site.css)."""
    defs = {**ART["symbols"], "shelf": ART["shelf"]["back"], **{f"g-{n}": g["svg"] for n, g in ART["products"].items()}}
    return ('<svg class="art" width="0" height="0" aria-hidden="true"><defs>'
            '<linearGradient id="dusk" x1=".4" y1="0" x2=".6" y2="1"><stop offset="0" stop-color="#BFA6E0"/><stop offset=".5" stop-color="#E0A3C6"/><stop offset="1" stop-color="#F8BC98"/></linearGradient>'
            + "".join(f'<g id="{k}">{v}</g>' for k, v in defs.items()) + "</defs></svg>\n")


# the tall dishes' steam starts lower, so it ends under the card's subtitle instead of running through it
STEAM_DROP = {"burgers": 26, "lentil_soup": 9}


def pot(dish, steam=False, lid=True):
    """A dish in what it is cooked in, seven of them at one scale; the lid waits above until it is cooked."""
    d = ART["dishes"][dish]
    wisps = f'<g transform="translate(0 {STEAM_DROP.get(dish, 0)})">{d["steam"]}</g>' if steam else ""
    return (f'<svg class="pot" viewBox="{d["box"]}" aria-hidden="true">{wisps}<use href="#v-{d["vessel"]}"/>'
            f'<use class="food" href="#f-{dish}"/>' + (f'<use class="lid" href="#l-{d["vessel"]}"/>' if lid else "") + "</svg>")


def bowl(dish, full=True):
    d = ART["dishes"][dish]
    return (f'<svg class="bowl" viewBox="{d["bowlBox"]}" aria-hidden="true"><use href="#b-{d["bowl"]}"/>'
            f'<use class="full" href="#p-{dish}"/></svg>')


def shelf(L, left, bought=(), live=()):
    """«Полка дома»: every product has its place at home, a silhouette until it is bought. `live` things can still
    change, so they carry both drawings."""
    out = []
    for t in ART["shelf"]["things"]:
        n = t["n"]
        has = t["s"] == "home" or n in bought
        gh = "" if has and n not in live else f'<use class="gh" href="#g-{n}"/>'
        re_ = f'<use class="re" href="#g-{n}"/>' if has or n in live else ""
        out.append(f'<g class="thing{" has" if has else ""}"{f" data-g={chr(34)}{n}{chr(34)}" if n in live else ""} transform="translate({t["x"]} {t["y"]}) scale({t["k"]})">{gh}{re_}</g>')
    return (f'<div class="shelf"><svg viewBox="0 0 378 252" aria-hidden="true"><use href="#shelf"/>{"".join(out)}</svg>'
            f'<div class="shelf-head"><b data-left>{L["left"].format(left, 24)}</b><span>{L["week_dates"]}</span></div>'
            f'<span class="shelf-shop" aria-hidden="true">{L["in_shop"]}</span></div>')


def month(L):
    """The month card: a hill for each month's spending, this month's the darkest, the budget dotted."""
    peaks = [(22, 88), (50, 66), (78, 58), (104, 92), (132, 98), (158, 74), (186, 84), (212, 62), (240, 80)]
    hills = "".join(f'<path d="M{x - 34} 148C{x - 14} 148 {x - 12} {y} {x} {y}S{x + 14} 148 {x + 34} 148Z" fill="rgba(255,255,255,{.16 + .03 * (i % 3)})"/>'
                    for i, (x, y) in enumerate(peaks))
    labels = "".join(f'<text x="{x}" y="163" text-anchor="middle">{m}</text>' for (x, _), m in zip(peaks, L["months"]))
    return ('<svg class="month" viewBox="0 0 360 170" aria-hidden="true">'
            '<circle cx="300" cy="96" r="68" fill="rgba(255,236,214,.35)"/><circle cx="300" cy="96" r="46" fill="rgba(255,226,196,.95)"/>'
            f'{hills}<path d="M236 150C262 150 272 96 300 96S342 142 362 150Z" fill="#5B2A7A"/>'
            '<path d="M0 72H262" stroke="#2A1238" stroke-width="2" stroke-dasharray="1 5" stroke-linecap="round"/>'
            f'<text x="262" y="62" text-anchor="end" font-family="Rubik" font-weight="600" font-size="13" fill="#2A1238">{L["budget_line"]}</text>'
            '<rect x="0" y="148" width="360" height="22" fill="#3B1D52"/>'
            f'<g font-family="Rubik" font-weight="500" font-size="11" fill="#FFF4E8">{labels}'
            f'<text x="300" y="163" text-anchor="middle" font-weight="600">{L["month_now_short"]}</text></g></svg>')


def money(L, v):
    return L["total_fmt"].format(f"{v:.2f}".replace(".", L["decimal"]))


def plate(L, where):
    # before approval a line and not a link; <html data-store="out"> shows Apple's untouched badge in the same place.
    # In the hero ("tab") it is a paper tab behind the week's card, in the closing the app's icon and the words
    icon = "" if where == "tab" else f'<img src="{L["root"]}img/apple-touch-icon.png" alt="" width="64" height="64" loading="lazy">'
    return (f'<div class="store {where}"><p class="plate-soon">{icon}{L["soon"]}</p>'
            f'<a class="plate-out" href="{STORE}"><img src="{L["root"]}img/download-badge.svg" alt="{L["badge_alt"]}" width="117" height="40">{L["out"]}</a></div>')


# Every page sends the visitor to the first of the browser's languages the site has, English when it has none, so a link
# to any page works for everyone. ?lang=de shows a language on purpose; crawlers read each page where it is.
LANG_PICK = ("<script>(function(){try{var d={en:'',ru:'ru/',uk:'uk/',de:'de/'},n=navigator,q=/[?&]lang=(\\w\\w)/.exec(location.search),w=q&&q[1] in d?q[1]:'';"
             "if(!w){if(/bot|crawl|spider|preview|facebookexternalhit/i.test(n.userAgent))return;"
             "w=(n.languages&&n.languages.length?[].slice.call(n.languages):[n.language||'']).map(function(l){return l.toLowerCase().split('-')[0]}).filter(function(l){return l in d})[0]||'en'}"
             "if(w!=='%s')location.replace('%s'+d[w]+'%s'+location.search+location.hash)}catch(e){}})();</script>\n")


def head(L, page):
    title = L[f"title_{page}"]
    desc = L[f"desc_{page}"]
    file = "" if page == "index" else f"{page}.html"
    url = SITE + L["dir"] + file
    og = f'{SITE}img/og-{L["lang"]}.png'
    alts = "".join(f'<link rel="alternate" hreflang="{x["lang"]}" href="{SITE}{x["dir"]}{file}">\n' for x in LANGS)
    pick = LANG_PICK % (L["lang"], L["root"], file)
    return f'''<!DOCTYPE html>
<html lang="{L["lang"]}" data-store="soon">
<head>
<meta charset="utf-8">
{pick}<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
{alts}<link rel="alternate" hreflang="x-default" href="{SITE}{file}">
<meta name="theme-color" content="#1E1638">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Weekpot">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{L["og_alt"]}">
<meta property="og:locale" content="{L["locale"]}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" sizes="32x32" href="{L["root"]}img/favicon-32.png">
<link rel="apple-touch-icon" href="{L["root"]}img/apple-touch-icon.png">
<link rel="preload" href="{L["root"]}fonts/Rubik-Variable.woff" as="font" type="font/woff" crossorigin>
<link rel="stylesheet" href="{L["root"]}assets/site.css?v={stamp("assets/site.css")}">
</head>
<body>
<a class="skip" href="#main">{L["skip"]}</a>
<header class="nav">
  <a class="brand" href="./">Weekpot</a>
  <nav aria-label="{L["nav_label"]}">
    <a class="page" href="{L["home"]}privacy.html">{L["privacy"]}</a><a class="page" href="{L["home"]}support.html">{L["support"]}</a>
  </nav>
</header>
'''


def foot(L, page):
    file = "" if page == "index" else f"{page}.html"
    return f'''<footer class="foot">
  <canvas class="land" data-land="night" data-eve="2" aria-hidden="true"></canvas>
  <div class="wrap foot-top">
    <a class="brand-big" href="./"><img src="{L["root"]}img/icon-96.png" alt="" width="48" height="48">Weekpot</a>
    <nav aria-label="{L["pages_label"]}"><a href="{L["home"]}privacy.html">{L["privacy"]}</a><a href="{L["home"]}support.html">{L["support"]}</a></nav>
  </div>
  <div class="wrap foot-legal"><span>© 2026 Nikita Storchai</span><p>{L["credit"]}</p></div>
</footer>
<script src="{L["root"]}assets/land.js?v={stamp("assets/land.js")}"></script>
<script src="{L["root"]}assets/scenes.js?v={stamp("assets/scenes.js")}"></script>
<script src="{L["root"]}assets/site.js?v={stamp("assets/site.js")}"></script>
</body>
</html>
'''


def week_card(L):
    """«Котелок на огне»: what is on the fire is what you cook, the bowls beside it are its portions, the other six
    dishes wait below. site.js moves the dishes; this is the week with one dish cooked."""
    week = L["dishes"]
    cells = "".join(
        f'<li class="wd{" is-cooked" if i == COOKED else ""}" data-slot="{i}"><button type="button" aria-label="{L["lbl_cooked" if i == COOKED else "lbl_recipe" if i == 0 else "lbl_fire"].format(d["name"])}">'
        f'<span class="wp">{pot(d["id"], steam=True)}</span><span class="ok">{TICK}</span><span class="wn">{d["name"]}</span></button></li>'
        for i, d in enumerate(week))
    first = week[0]
    return f'''<article class="mock wcard" aria-labelledby="week-title" data-week>
      <svg class="wland" viewBox="0 0 378 654" preserveAspectRatio="none" aria-hidden="true">{ART["land"]}</svg>
      <div class="wtitle"><h2 id="week-title" data-title>{first["name"]}.</h2><p data-sub>{first["side"]}, {first["min"]}</p></div>
      <svg class="wlay" viewBox="0 0 378 420" aria-hidden="true">{ART["lay"]}</svg>
      <div class="wbowls" data-n="{first["meals"]}" aria-hidden="true">{"".join(f"<i>{bowl(first['id'])}</i>" for _ in range(2 * first["meals"]))}</div>
      <ol aria-label="{L["week_label"]}">{cells}</ol>
      <div class="wact"><button class="wcook" type="button">{L["cooked_btn"]}</button><button class="wrecipe" type="button">{L["recipe"]}</button>
        <button class="again" type="button" hidden>{L["again_label"]}</button></div>
      <div class="wsheet" role="group" aria-labelledby="recipe-title" hidden>
        <div class="ws-top"><b id="recipe-title"></b><button class="ws-x" type="button" aria-label="{L["close"]}">{CLOSE}</button></div>
        <div class="ws-bars" aria-hidden="true"></div><div class="ws-steps" aria-hidden="true"></div>
        <button class="ws-next" type="button">{L["next"]}</button></div>
      <p class="sr" aria-live="polite" data-said></p>
    </article>'''


COOKED = 1  # the dish of the week that is already done when the page opens


def row(it, live=True):
    """A line of the List tab: a circle, the name, how much. `live` = it can be ticked on the page."""
    body = f'<span class="circle">{TICK}</span><span class="name">{it["name"]}</span><b class="amount">{it["amount"]}</b>{MORE}'
    if not live:
        return f'<div class="item" aria-hidden="true">{body}</div>'
    return f'<button class="item" type="button" aria-pressed="{"true" if it.get("ticked") else "false"}" data-k="{it["k"]}">{body}</button>'


def need(it):
    """A product and the dishes it is for (the app's product sheet: How much, What for)."""
    g = ART["products"][it["k"]]
    w, h = g["size"]
    k = min(40 / w, 34 / h)
    steps = html.escape(json.dumps([html.unescape(t) for t in it["steps"]], ensure_ascii=False))
    return (f'<li class="need"><svg viewBox="0 0 56 56" aria-hidden="true"><rect width="56" height="56" fill="url(#dusk)"/><path d="M0 40C14 34 32 36 56 42V56H0Z" fill="#5E3380"/>'
            f'<g transform="translate(28 {round(43 + (h * k - 26) * .1, 1)}) scale({round(k, 3)})"><use href="#g-{it["k"]}"/></g></svg>'
            f'<b>{it["name"]}</b><b class="amount">{it["amount"]}</b><span class="for meta"><span aria-hidden="true">{it["steps"][-1]}</span><span data-steps="{steps}">{it["steps"][-1]}</span></span></li>')


# the app's house (its Settings landscape, also drawn on the scenes by land.js) in its light colours: both windows light
# up, two people at home
HOUSE = ('<svg class="home" viewBox="16 50 298 172" aria-hidden="true"><g fill="none" stroke-linecap="round" stroke-linejoin="round">'
         '<path d="M62 214V132M62 163L76 146M62 173L44 151" stroke="#7F4A8E" stroke-width="6"/></g><circle cx="62" cy="108" r="30" fill="#7F4A8E"/><circle cx="38" cy="126" r="20" fill="#7F4A8E"/><circle cx="86" cy="126" r="19" fill="#7F4A8E"/>'
         '<circle cx="54" cy="104" r="21" fill="#A0669F"/><circle cx="36" cy="124" r="15" fill="#A0669F"/><circle cx="79" cy="122" r="13" fill="#A0669F"/>'
         '<path d="M262 72h15v34h-15zM190 136h104v84H190z" fill="#E6D8EE"/><rect x="259" y="68" width="21" height="7" rx="2" fill="#C4503F"/><path d="M176 96H274Q279 96 282 101L306 140Q309 148 301 148H176Z" fill="#C4503F"/>'
         '<path d="M112 220V132L156 66L200 132V220Z" fill="#fff"/><path d="M99 149Q113 143 122 126L149 71Q156 59 163 71L190 126Q199 143 213 149" fill="none" stroke="#E2694F" stroke-width="12.5" stroke-linecap="round" stroke-linejoin="round"/>'
         '<path d="M134 156H178V188H134ZM144 128V108A12 12 0 0 1 168 108V128Z" fill="#8E6BA8"/>'
         '<path class="full pane" style="--i:0" d="M144 128V108A12 12 0 0 1 168 108V128Z" fill="#FFC766"/><path class="full pane" style="--i:1" d="M134 156H178V188H134Z" fill="#FFC766"/>'
         '<path d="M156 156V188M134 169.4H178M156 96V128M144 113.6H168" stroke="#fff" stroke-width="3"/><rect x="131" y="189" width="50" height="7" rx="2" fill="#5B2A7A"/>'
         '<path d="M224 220V174A12.5 12.5 0 0 1 249 174V220Z" fill="#5B2A7A"/><path d="M217 166V218M256 166V218" stroke="#fff" stroke-width="4" stroke-linecap="round"/><path d="M209 166L236.5 146L264 166Q265 170 261 170H212Q208 170 209 166Z" fill="#E2694F"/></svg>')


def who(name, state, av):
    """A person in the shared week; the second one joins with the link (the app's Settings, Sharing)."""
    return f'<div class="who-row{" joins" if av == "av-b" else ""}"><i class="{av}">{name[0]}</i><b>{name}</b><span class="meta">{state}</span></div>'


def index(L):
    mon = L["month"]
    ticked = [it["k"] for it in L["items"] if it.get("ticked")]
    phone = lambda who, av, cls: (
        f'<div class="phone" data-phone="{who}"><div class="phone-who"><i class="{cls}">{av}</i>{L["people"][who]}</div>'
        + shelf(L, 24 - len(ticked), ticked, [it["k"] for it in L["items"]]) +
        f'<div class="sec">{mark("produce")}<b>{L["veg"]}</b><span data-sec-left>{L["sec_left"].format(8 - len(ticked))}</span></div>'
        f'<div class="list" role="group" aria-label="{L["phone_label"].format(L["people"][who])}">'
        + "".join(row(it) for it in L["items"]) + row(L["item_cut"], live=False) + '</div></div>')
    chips = "".join(f'<span class="chip ticked" data-g="{c[5]}"{" data-fly" if c[4] else ""} style="--i:{i};--r:{c[3]}deg;{c[1]};{c[2]}"><svg viewBox="-22 -36 44 40"><g class="thing has"><use class="gh" href="#g-{c[5]}"/><use class="re" href="#g-{c[5]}"/></g></svg>{c[0]}<span class="circle">{TICK}</span></span>'
                    for i, c in enumerate(L["chips"]))
    cats = "".join(f'<li>{mark(k)}<b>{n}</b><span class="sum">{s}</span><span class="track"><i style="--w:{w}%"></i></span></li>' for k, n, s, w in L["cats"])
    months = "".join(f'<span class="mo{" now" if j == 3 else ""}"><span class="bar" style="--h:{round(s * .2233)}px"><b>{L["money_fmt"].format(s)}</b></span><span>{m}</span></span>' for j, (m, s) in enumerate(L["budget_months"]))
    faq = "".join(f'<details><summary>{q}<i aria-hidden="true"></i></summary><p>{a}</p></details>' for q, a in L["faq"])
    return head(L, "index") + art() + f'''<main id="main">

<!-- ===== Hero: dusk over the house; the week floats in the sky and the evening follows the cooking ===== -->
<section class="hero" aria-labelledby="hero-h">
  <canvas class="land" data-land="hero" data-eve=".62" aria-hidden="true"></canvas>
  <div class="wrap hero-copy">
    <h1 id="hero-h" class="display" data-words>{words(L["h1"])}</h1>
    <p class="lead">{L["lead"]}</p>
  </div>
  <div class="stage">
    <div class="float float-cart" aria-hidden="true"><div class="mock mini-shelf">{shelf(L, 19, ["potato", "onion", "carrot", "cucumber", "cherry"], [t["n"] for t in ART["shelf"]["things"] if t["s"] != "home"])}</div></div>
    <div class="float float-week">{plate(L, "tab")}{week_card(L)}</div>
    <div class="float float-month" aria-hidden="true"><div class="mock dusk mini">
      <div class="m-name">{mon["name"]}</div><div class="m-sum">{mon["sum"]}</div>
      <div class="m-left">{mon["left"]}</div><div class="m-when">{mon["when"]}</div>{month(L)}</div></div>
  </div>
</section>

<!-- ===== Statement: why seven dishes and not a grid ===== -->
<section class="statement wrap">
  <p class="h2" data-words>{words(L["statement"])}</p>
  <div class="proof mock" aria-hidden="true">{pot(L["proof"]["id"], lid=False)}<span class="txt"><span class="name">{L["proof"]["name"]}</span><span class="meta">{L["proof"]["meals"]}</span></span>
    <span class="proof-bowls">{"".join(f'<i style="--i:{i}">{bowl(L["proof"]["id"])}</i>' for i in range(3))}</span></div>
</section>

<!-- ===== Chapter: one week, two phones ===== -->
<section class="chapter" aria-labelledby="phones-h">
  <div class="pic">
    <canvas class="land" data-land="phones" data-eve="1" aria-hidden="true"></canvas>
    <div class="pic-head"><h2 class="h2" id="phones-h">{L["ch1_h"]}</h2></div>
    <div class="paper" data-rise data-sync>
      <p class="paper-line">{L["ch1_line"]}</p>
      <div class="phones mock">{phone("a", L["people"]["a"][0], "av-a")}
        <div class="link" aria-hidden="true"><svg class="wire" viewBox="0 0 100 48" preserveAspectRatio="none"><path d="M0 46Q50 -10 100 46" vector-effect="non-scaling-stroke"/></svg><svg class="cargo" viewBox="-24 -36 48 40"><use href="#g-potato"/></svg></div>
        {phone("b", L["people"]["b"][0], "av-b")}</div>
    </div>
  </div>
  <div class="cols">
    <div class="col" data-rise><h3 class="h3">{L["ch1_c1_h"]}</h3>
      <div class="card mock from"><ul>{"".join(need(it) for it in L["from_items"])}</ul></div></div>
    <div class="col" data-rise><h3 class="h3">{L["ch1_c2_h"]}</h3>
      <div class="card mock from">{"".join(who(*p) for p in L["who"])}<div class="who-row invite"><i>+</i><b>{L["invite"]}</b></div></div></div>
  </div>
</section>

<div class="gap"></div>

<!-- ===== Chapter: the month's food money ===== -->
<section class="chapter" aria-labelledby="money-h">
  <div class="pic">
    <canvas class="land" data-land="money" data-eve="1.35" aria-hidden="true"></canvas>
    <div class="pic-head"><h2 class="h2" id="money-h">{L["ch2_h"]}</h2></div>
    <div class="paper" data-rise data-receipt>
      <p class="paper-line">{L["ch2_line"]}</p>
      <div class="receipt">
        <div><div class="slip-wrap mock dusk"><div class="slip">{slip(L)}<span class="scan"></span></div>{HILLS}<span class="flash"></span></div>
          <button class="shoot" type="button" data-label-again="{L["read_again"]}">{SCAN}<span>{L["shoot"]}</span></button></div>
        <div class="check mock"><div class="check-head">{L["check_h"]}</div>
          <ol>{"".join(f'<li data-sum="{s}"><span class="nm">{n}<span class="meta">{q}</span></span><b>{p}</b></li>' for n, q, p, s in L["receipt"])}<li class="sum"><span class="nm">{L["total"]}</span><b data-total-foot>{money(L, sum(r[3] for r in L["receipt"]))}</b></li></ol></div>
        <p class="sr" aria-live="polite" data-read data-said="{L["said_read"]}"></p>
      </div>
    </div>
  </div>
  <div class="cols even">
    <div class="col" data-rise><h3 class="h3">{L["ch2_c1_h"]}</h3>
      <div class="card mock budget"><div class="mini-head"><b>{L["budget_v"]}</b><span class="key">{L["budget_mark"]}</span></div>
        <div class="months" style="--b:{round(421 * .2233)}px">{months}<span class="line"></span></div></div></div>
    <div class="col" data-rise><h3 class="h3">{L["ch2_c2_h"]}</h3>
      <div class="card mock"><div class="mini-head"><b>{mon["name"]}</b><b>{mon["sum"]}</b></div><ol class="cats">{cats}</ol></div></div>
  </div>
</section>

<!-- ===== Statement: private by design ===== -->
<section class="statement wrap">
  <p class="h2" data-words>{words(L["private"])}</p>
  <div class="proof mock" aria-hidden="true">{HOUSE}<span class="txt"><span class="name">{L["at_home"][0]}</span><span class="meta">{L["at_home"][1]}</span></span>
    <span class="proof-who">{"".join(f'<i class="{c} full" style="--i:{i}">{n[0]}</i>' for i, (n, _, c) in enumerate(L["who"]))}</span></div>
</section>

<!-- ===== Closing: the promise and the plate, the groceries ticking off round it ===== -->
<section class="closing" aria-labelledby="close-h">
  <div class="chips mock" aria-hidden="true">{chips}</div>
  <div class="wrap">
    <div class="stew mock" aria-hidden="true">{pot("lentil_soup", steam=True, lid=False)}</div>
    <h2 class="display" id="close-h">{L["close_h"]}</h2>
    <p class="lead">{L["close_p"]}</p>
    {plate(L, "end")}
  </div>
</section>

<!-- ===== FAQ ===== -->
<section class="wrap faq" aria-labelledby="faq-h">
  <div class="faq-side"><h2 class="h2" id="faq-h">{L["faq_h"]}</h2><a href="{L["home"]}support.html">{L["faq_more"]}</a></div>
  <div>{faq}</div>
</section>
</main>
''' + foot(L, "index")


def doc(L, page):
    body = L[f"{page}_body"]
    return head(L, page) + f'''<main id="main">
<section class="doc-top">
  <canvas class="land" data-land="doc" data-eve="1.15" aria-hidden="true"></canvas>
  <div class="wrap"><h1 class="display">{L[f"{page}_h"]}</h1></div>
</section>
<article class="doc">
{body}
</article>
</main>
''' + foot(L, page)


# the groceries round the closing promise: name, x, y, tilt, goes into the pot (the recipe of the app's lentil soup)
CHIPS_EN = [("Potatoes", "left:7%", "top:22%", -4, True, "potato"), ("Mince", "left:13%", "top:43%", 3, False, "mince"), ("Rice", "left:5%", "top:62%", -2, False, "rice"),
            ("Garlic", "left:20%", "top:82%", 4, False, "garlic"), ("Lentils", "right:7%", "top:20%", 3, True, "lentils"), ("Cucumbers", "right:11%", "top:42%", -3, False, "cucumber"),
            ("Onions", "right:5%", "top:62%", 2, True, "onion"), ("Eggs", "right:19%", "top:82%", -4, False, "eggs"), ("Carrots", "left:23%", "top:3%", 2, True, "carrot"),
            ("Cheese", "right:24%", "top:1%", -2, False, "emmental")]

EN = dict(
    lang="en", locale="en_US", dir="", root="", home="",
    title_index="Weekpot: Meal Plan & Budget for iPhone", title_privacy="Privacy policy · Weekpot", title_support="Support · Weekpot",
    desc_index="Seven home-cooked dishes for the week, one grocery list on two iPhones, and what you spend on food each month, read from your receipts on your iPhone.",
    desc_privacy="Weekpot collects no data. Your household's week stays on your iPhone and in iCloud, open only to you and the people who open your invite link.",
    desc_support="Help with Weekpot: write to the developer.",
    og_alt="Weekpot: your food week, sorted.", skip="Skip to content", nav_label="Main", pages_label="Pages",
    privacy="Privacy", support="Support",
    badge_alt="Download on the App Store", out="Out now", soon="Coming to the App Store",
    credit="Apple, the Apple logo, App Store, iPhone and iCloud are trademarks of Apple Inc., registered in the U.S. and other countries.",
    h1="Your food week,<br>sorted.",
    lead="Seven home-cooked dishes, one grocery list on two iPhones, and what you spend on food, read from your receipts.",
    all_cooked="All cooked", all_bought="All bought.", food_until="Food until 30 December", cooked_btn="Mark as cooked", recipe="Recipe", next="Next", close="Close",
    again_label="Start the week again", week_label="Seven dishes in cooking order",
    said_cooked="{} cooked. Next: {}.", said_done="{} cooked. All cooked.", said_step="Step {} of {}. {}",
    lbl_fire="{}: put it on the fire", lbl_recipe="{}: recipe", lbl_cooked="{}: cooked, recipe",
    # the week of the app's own sample: seven of its recipes with their steps (MealPlan/Resources/recipes.json)
    dishes=[
        dict(id="bolognese", name="Bolognese", side="with spaghetti", min="40 min", meals=3,
             steps=["Finely chop the onion, carrot and 2 garlic cloves, fry in oil for 5 minutes.",
                    "Add the mince, fry for 10 minutes, breaking up the lumps.",
                    "Pour in the passata, season with salt, simmer covered for 20 minutes.",
                    "Cook the spaghetti in a big pot of boiling salted water, time on the pack, drain, mix with the sauce."]),
        dict(id="chicken_lentils", name="Chicken with lentils", side="and carrots", min="40 min", meals=3,
             steps=["Rinse the lentils.",
                    "Dice the fillet, fry in oil with finely chopped onion and grated carrot for 7 minutes.",
                    "Add the lentils and 800 ml of water, season with salt.",
                    "Simmer covered for 15 minutes, add 2 garlic cloves at the end."]),
        dict(id="burgers", name="Homemade burgers", side="with air fryer fries", min="50 min", meals=3,
             steps=["Cut the potatoes into sticks, salt, drizzle with oil, air fryer at 200 °C for 25 minutes, shake twice.",
                    "Shape as many patties as there are buns, 1.5 cm thick, salt.",
                    "Patties in the air fryer at 200 °C for 12 minutes, turn halfway. No pink should be left inside.",
                    "Put a slice of Emmental on each, 1 more minute in the air fryer.",
                    "Build the burgers just before eating: bun, patty, cucumber, pickles, ketchup."]),
        dict(id="chicken_soy_rice", name="Chicken in soy sauce", side="with rice and peas", min="30 min", meals=3,
             steps=["Rinse the rice, add 600 ml of water, cook covered on low heat for 15 minutes.",
                    "Cut the fillet into strips, fry in oil in two batches, 6 minutes each. No pink should be left inside.",
                    "Put all the meat back, add grated carrot and the drained peas, fry for 3 minutes.",
                    "Pour in the soy sauce with 2 garlic cloves, mix with the rice."]),
        dict(id="pork_soy_rice", name="Pork in soy sauce", side="with rice and corn", min="35 min", meals=3,
             steps=["Rinse the rice, add 700 ml of water, cook covered on low heat for 15 minutes.",
                    "Cut the pork into strips, fry in oil for 8 minutes. No pink should be left inside.",
                    "Add grated carrot and the drained corn, fry for 3 minutes.",
                    "Pour in the soy sauce with 2 garlic cloves, simmer for 3 minutes, serve with the rice."]),
        dict(id="lentil_soup", name="Lentil soup", side="with tomatoes", min="45 min", meals=3,
             steps=["Fry finely chopped onion and grated carrot in oil for 5 minutes.",
                    "Add the rinsed lentils, potatoes in 2 cm cubes and the tomatoes, pour in 2 L of water.",
                    "Once it boils, cook for 20 minutes, season with salt."]),
        dict(id="pasta_casserole", name="Pasta bake", side="with egg and cheese", min="60 min", meals=2,
             steps=["Boil the pasta for 8 minutes in a big pot of boiling salted water, drain.",
                    "Whisk the eggs with milk and salt.",
                    "Put the pasta in a baking dish, pour the eggs over, cherry tomatoes and grated mozzarella on top.",
                    "Heat the oven to 190 °C, bake for 35 minutes, until the middle no longer wobbles."]),
    ],
    left="{} of {} left", week_dates="21–27 December", in_shop="In the shop", veg="Fruit and veg", sec_left="{} left",
    month=dict(name="December", sum="€287", left="€134 left", when="lasts to the end of the month"),
    months=["Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov"], month_now_short="Dec", budget_line="budget €421",
    statement="No meal slots to fill.<br>One pot often lasts two&nbsp;days.",
    ch1_h="One week,<br>two phones.",
    ch1_line="Tick it in the shop, see it at home.",
    proof=dict(id="lentil_soup", name="Lentil soup", meals="3 meals each"), at_home=("Your week", "on iPhone and in iCloud"),
    people=dict(a="Anna", b="Max"), phone_label="{}'s list",
    items=[dict(k="potato", name="Potatoes", amount="1 kg"), dict(k="onion", name="Onions", amount="500 g"),
           dict(k="carrot", name="Carrots", amount="500 g", ticked=True), dict(k="cucumber", name="Cucumbers", amount="1 pc")],
    item_cut=dict(name="Cherry tomatoes", amount="250 g"),
    ch1_c1_h="A list from your dishes.",
    from_items=[dict(k="onion", name="Onions", amount="500 g",
                     steps=["Bolognese", "Bolognese, chicken with lentils", "Bolognese, chicken with lentils, lentil soup"]),
                dict(k="chicken", name="Chicken breast", amount="1.1 kg", steps=["Chicken with lentils", "Chicken with lentils, chicken in soy sauce"])],
    ch1_c2_h="Join with one link.",
    who=[("Anna", "owner", "av-a"), ("Max", "in the family", "av-b")], invite="Invite",
    ch2_h="The month's<br>food money.",
    ch2_line="Weekpot reads receipts on your iPhone.",
    shoot="Read the receipt", read_again="Read it again", check_h="Check the receipt", total="Total", said_read="Receipt read: 5 items, total {}.",
    receipt=[("Chicken breast", "2 × 650 g", "€12.28", 12.28), ("Milk", "2 × 1 L", "€2.74", 2.74), ("Hake fillet", "1 kg", "€6.13", 6.13),
             ("Bananas", "1 kg", "€1.45", 1.45), ("Turkey mince", "400 g", "€2.89", 2.89)],
    total_fmt="€{}", decimal=".",
    ch2_c1_h="A budget you set.",
    budget_v="€95 a week", budget_mark="€421 a month", money_fmt="€{}",
    budget_months=[("Sep", 354), ("Oct", 475), ("Nov", 376), ("Dec", 287)],
    ch2_c2_h="Where it went.",
    cats=[("meat", "Meat and fish", "€96.40", 100), ("sweets", "Sweets and snacks", "€58.10", 60), ("produce", "Fruit and veg", "€54.30", 56),
          ("dairy", "Dairy and eggs", "€49.80", 52), ("ready", "Ready meals and frozen", "€28.20", 29)],
    private="No account, no ads,<br>no tracking, no&nbsp;AI&nbsp;service.",
    close_h="Cook at home.", close_p="Shop from one list, and know where the food money goes.",
    chips=CHIPS_EN,
    faq_h="Good to know.", faq_more="Something else? Write to me.",
    faq=[("Who picks the dishes?", "Weekpot puts seven together for the week. Not in the mood for one? Replace it or remove it, and the list follows."),
         ("Breakfast, lunch or dinner?", "Any dish works for any of them, and the basics for breakfast are on the list too."),
         ("Do I need an account?", "No. Your week stays on your iPhone and in iCloud. To share it, you both need to be signed in to iCloud."),
         ("Is there a subscription?", "No. You buy Weekpot once, for iPhone. There is nothing to buy inside the app."),
         ("What is the camera for?", "Only for photos of receipts. They are read on your iPhone with Apple's on-device text recognition; Weekpot keeps what it read: the shop, the date, the items and what they cost, not the photo.")],
    privacy_h="Privacy policy.", support_h="Support.",
)

EN["privacy_body"] = f'''<p class="when">Effective 22 December 2026</p>
<div class="short">Weekpot collects no data. There is no account, no ads, no analytics and no tracking. Your household's week stays on your iPhone and in iCloud, open only to you and the people who open your invite link.</div>
<h2>Who makes Weekpot</h2>
<p>Weekpot is made by Nikita Storchai, an individual developer. Questions about this policy: <a href="mailto:{MAIL}">{MAIL}</a>.</p>
<h2>What the developer collects</h2>
<p>Nothing from the app. The developer does not receive your dishes, your list, your receipts, your budget or anything else you enter, and cannot see them. If you write an email, the developer sees your address and your message.</p>
<h2>Where your data lives</h2>
<p>Everything you enter is kept on your iPhone. When you are signed in to iCloud, it is kept there too, with Apple's CloudKit, so it reaches your other iPhone and the people you share it with:</p>
<ul><li>your household is stored in your private iCloud database;</li>
<li>when you invite someone, the household stays in your iCloud, and everyone who opens your invite link sees and changes it through iCloud sharing, until you stop sharing in the app;</li>
<li>when you join someone else's household, it is stored in their iCloud, with a copy on your iPhone.</li></ul>
<p>That storage is covered by Apple's iCloud terms and privacy policy. Deleting the app removes its data from that iPhone; what is in your iCloud can be deleted in the Settings app, under your name, iCloud.</p>
<h2>The camera and photos</h2>
<p>Weekpot uses the camera only to photograph receipts; you can also pick a photo of a receipt yourself. The text is read on your iPhone with Apple's on-device text recognition. Weekpot keeps what it read: the shop, the date, the items and what they cost. It does not keep or send the photo.</p>
<h2>No analytics, no third parties</h2>
<p>Weekpot contains no analytics, advertising or tracking, and no third-party SDKs. It uses no AI service.</p>
<h2>Children</h2>
<p>Weekpot is not directed at children and collects no data from anyone.</p>
<h2>Changes</h2>
<p>If this policy changes, the new version is published on this page with a new date.</p>'''

EN["support_body"] = f'''<div class="mailbox"><b>{MAIL}</b><a class="button" href="mailto:{MAIL}?subject=Weekpot">Write an email</a></div>
<p>Questions, ideas or something that does not work: write, and I will answer. A&nbsp;screenshot helps.</p>
<h2>Sharing the week</h2>
<p>In Weekpot's settings, open “Sharing” and invite the other person. Both of you need to be signed in to iCloud. If an invite does not open, check the iCloud sign-in in the Settings app and open the link again.</p>
<h2>Reading a receipt</h2>
<p>On “Summary”, tap “Add a purchase” and photograph the receipt. Check the items before you save: a long or creased receipt may need a fix.</p>
<h2>Your data</h2>
<p>Weekpot has no account and collects nothing: your week stays on your iPhone and in iCloud. The details are in the <a href="privacy.html">privacy policy</a>.</p>'''

RU = dict(
    lang="ru", locale="ru_RU", dir="ru/", root="../", home="",
    title_index="Weekpot: меню на неделю и бюджет для iPhone", title_privacy="Конфиденциальность · Weekpot", title_support="Поддержка · Weekpot",
    desc_index="Семь домашних блюд на неделю, один список покупок на двух iPhone и траты на еду за месяц по твоим чекам.",
    desc_privacy="Weekpot не собирает данные. Неделя твоей семьи остаётся на iPhone и в iCloud, её видишь только ты и те, кто откроет твою ссылку-приглашение.",
    desc_support="Помощь с Weekpot: напиши разработчику.",
    og_alt="Weekpot: меню на неделю готово.", skip="К содержимому", nav_label="Главное", pages_label="Страницы",
    privacy="Конфиденциальность", support="Поддержка",
    badge_alt="Download on the App Store", out="Уже вышел", soon="Скоро в App Store",
    credit="Apple, логотип Apple, App Store, iPhone и iCloud являются товарными знаками Apple Inc., зарегистрированными в США и других странах.",
    h1="Меню на неделю<br>готово.",
    lead="Семь домашних блюд, один список покупок на&nbsp;двух iPhone и траты на&nbsp;еду по&nbsp;твоим чекам.",
    all_cooked="Всё приготовлено", all_bought="Всё куплено.", food_until="Еды до 30 декабря", cooked_btn="Отметить приготовленным", recipe="Рецепт", next="Дальше", close="Закрыть",
    again_label="Начать неделю заново", week_label="Семь блюд в порядке готовки",
    said_cooked="{}: готово. Дальше: {}.", said_done="{}: готово. Всё приготовлено.", said_step="Шаг {} из {}. {}",
    lbl_fire="{}: поставить на огонь", lbl_recipe="{}: рецепт", lbl_cooked="{}: приготовлено, рецепт",
    dishes=[
        dict(id="bolognese", name="Болоньезе", side="со спагетти", min="40 мин", meals=3,
             steps=["Лук, морковь и 2 зубчика чеснока мелко нарезать и обжарить на масле 5 минут.",
                    "Добавить фарш, жарить 10 минут, разбивая комки.",
                    "Влить пассату, посолить, тушить под крышкой 20 минут.",
                    "Спагетти сварить в большой кастрюле кипящей подсоленной воды, время на пачке, воду слить, смешать с соусом."]),
        dict(id="chicken_lentils", name="Курица с чечевицей", side="и морковью", min="40 мин", meals=3,
             steps=["Чечевицу промыть.",
                    "Филе нарезать кубиками, обжарить на масле с мелко нарезанным луком и тёртой морковью 7 минут.",
                    "Всыпать чечевицу, залить 800 мл воды, посолить.",
                    "Тушить под крышкой 15 минут, в конце добавить 2 зубчика чеснока."]),
        dict(id="burgers", name="Бургеры дома", side="с картошкой из аэрогриля", min="50 мин", meals=3,
             steps=["Картофель нарезать брусками, посолить, сбрызнуть маслом, аэрогриль 200 °C 25 минут, два раза встряхнуть.",
                    "Из фарша сформовать котлеты по числу булочек, толщиной 1,5 см, посолить.",
                    "Котлеты в аэрогриль 200 °C на 12 минут, на середине перевернуть. Внутри не должно остаться розового.",
                    "На каждую положить ломтик эмменталя, ещё 1 минута в аэрогриле.",
                    "Собрать бургеры перед едой: булочка, котлета, огурец, огурчики, кетчуп."]),
        dict(id="chicken_soy_rice", name="Курица в соевом соусе", side="с рисом и горошком", min="30 мин", meals=3,
             steps=["Рис промыть, залить 600 мл воды, варить под крышкой на слабом огне 15 минут.",
                    "Филе нарезать полосками, обжарить на масле в два захода, по 6 минут каждый. Внутри не должно остаться розового.",
                    "Вернуть всё мясо, добавить тёртую морковь и горошек без жидкости, жарить 3 минуты.",
                    "Влить соевый соус с 2 зубчиками чеснока, перемешать с рисом."]),
        dict(id="pork_soy_rice", name="Свинина в соевом соусе", side="с рисом и кукурузой", min="35 мин", meals=3,
             steps=["Рис промыть, залить 700 мл воды, варить под крышкой на слабом огне 15 минут.",
                    "Свинину нарезать полосками, обжарить на масле 8 минут. Внутри не должно остаться розового.",
                    "Добавить тёртую морковь и кукурузу без жидкости, жарить 3 минуты.",
                    "Влить соевый соус с 2 зубчиками чеснока, тушить 3 минуты, подать с рисом."]),
        dict(id="lentil_soup", name="Чечевичный суп", side="с томатами", min="45 мин", meals=3,
             steps=["Мелко нарезанный лук и тёртую морковь обжарить на масле 5 минут.",
                    "Добавить промытую чечевицу, картофель кубиками по 2 см и томаты, залить 2 л воды.",
                    "Когда закипит, варить 20 минут, посолить."]),
        dict(id="pasta_casserole", name="Запеканка из макарон", side="с яйцом и сыром", min="60 мин", meals=2,
             steps=["Макароны варить 8 минут в большой кастрюле кипящей подсоленной воды, воду слить.",
                    "Яйца взбить с молоком и солью.",
                    "Макароны выложить в форму, залить яйцами, сверху черри и тёртую моцареллу.",
                    "Духовку разогреть до 190 °C, запекать 35 минут, пока середина не перестанет дрожать."]),
    ],
    left="Осталось {} из {}", week_dates="21–27 декабря", in_shop="В магазине", veg="Овощи и фрукты", sec_left="осталось {}",
    month=dict(name="Декабрь", sum="287 €", left="Осталось 134 €", when="хватит до конца месяца"),
    months=["мар", "апр", "май", "июн", "июл", "авг", "сен", "окт", "ноя"], month_now_short="дек", budget_line="бюджет 421 €",
    statement="Не расписывай каждый&nbsp;ужин.<br>Кастрюли часто хватает на два&nbsp;дня.",
    ch1_h="Одна неделя<br>на два телефона.",
    ch1_line="Отметишь в магазине, дома сразу видно.",
    proof=dict(id="lentil_soup", name="Чечевичный суп", meals="3 раза на каждого"), at_home=("Твоя неделя", "на iPhone и в iCloud"),
    people=dict(a="Аня", b="Макс"), phone_label="Список: {}",
    items=[dict(k="potato", name="Картофель", amount="1 кг"), dict(k="onion", name="Лук", amount="500 г"),
           dict(k="carrot", name="Морковь", amount="500 г", ticked=True), dict(k="cucumber", name="Огурцы", amount="1 шт.")],
    item_cut=dict(name="Черри", amount="250 г"),
    ch1_c1_h="Список по твоим блюдам.",
    from_items=[dict(k="onion", name="Лук", amount="500 г",
                     steps=["Болоньезе", "Болоньезе, курица с чечевицей", "Болоньезе, курица с чечевицей, чечевичный суп"]),
                dict(k="chicken", name="Куриное филе", amount="1,1 кг", steps=["Курица с чечевицей", "Курица с чечевицей, курица в соевом соусе"])],
    ch1_c2_h="Вход по одной ссылке.",
    who=[("Аня", "владелец", "av-a"), ("Макс", "в семье", "av-b")], invite="Пригласить",
    ch2_h="Траты на еду<br>за месяц.",
    ch2_line="Weekpot читает чеки прямо на&nbsp;iPhone.",
    shoot="Прочитать чек", read_again="Прочитать ещё раз", check_h="Проверь чек", total="Итого", said_read="Чек прочитан: 5 покупок, итого {}.",
    receipt=[("Куриное филе", "2 × 650 г", "12,28 €", 12.28), ("Молоко", "2 × 1 л", "2,74 €", 2.74), ("Филе хека", "1 кг", "6,13 €", 6.13),
             ("Бананы", "1 кг", "1,45 €", 1.45), ("Фарш индейки", "400 г", "2,89 €", 2.89)],
    total_fmt="{} €", decimal=",",
    ch2_c1_h="Бюджет задаёшь ты.",
    budget_v="95 € в неделю", budget_mark="421 € в месяц", money_fmt="{} €",
    budget_months=[("сен", 354), ("окт", 475), ("ноя", 376), ("дек", 287)],
    ch2_c2_h="Куда ушло.",
    cats=[("meat", "Мясо и рыба", "96,40 €", 100), ("sweets", "Сладкое и снеки", "58,10 €", 60), ("produce", "Овощи и фрукты", "54,30 €", 56),
          ("dairy", "Молочное и яйца", "49,80 €", 52), ("ready", "Готовое и заморозка", "28,20 €", 29)],
    private="Без аккаунта и рекламы,<br>без слежки и ИИ-сервисов.",
    close_h="Готовь дома.", close_p="Покупай по одному списку и знай, куда уходят деньги на еду.",
    chips=[(n,) + c[1:] for n, c in zip(["Картофель", "Фарш", "Рис", "Чеснок", "Чечевица", "Огурцы", "Лук", "Яйца", "Морковь", "Сыр"], CHIPS_EN)],
    faq_h="Полезно знать.", faq_more="Другой вопрос? Напиши мне.",
    faq=[("Кто выбирает блюда?", "Weekpot собирает семь блюд на неделю. Какого-то не хочется? Замени его или убери, и список изменится сам."),
         ("Завтрак, обед или ужин?", "Любое блюдо годится в любое время, а основное для завтрака тоже есть в списке."),
         ("Нужен ли аккаунт?", "Нет. Неделя хранится на твоём iPhone и в iCloud. Чтобы делиться ею, iCloud нужен обоим."),
         ("Есть ли подписка?", "Нет. Weekpot покупается один раз, для iPhone. Внутри приложения покупок нет."),
         ("Зачем приложению камера?", "Только чтобы фотографировать чеки. Они распознаются на самом iPhone встроенным распознаванием текста Apple; Weekpot сохраняет прочитанное: магазин, дату, покупки и суммы, а не само фото.")],
    privacy_h="Конфиденциальность.", support_h="Поддержка.",
)

RU["privacy_body"] = f'''<p class="when">Действует с 22 декабря 2026 года</p>
<div class="short">Weekpot не собирает данные. Нет аккаунта, рекламы, аналитики и слежки. Неделя твоей семьи остаётся на iPhone и в iCloud, её видишь только ты и те, кто откроет твою ссылку-приглашение.</div>
<h2>Кто делает Weekpot</h2>
<p>Weekpot делает Никита Сторчай, индивидуальный разработчик. Вопросы об этой политике: <a href="mailto:{MAIL}">{MAIL}</a>.</p>
<h2>Что получает разработчик</h2>
<p>Из приложения он не получает ничего: ни блюд, ни списка, ни чеков, ни бюджета, ни остального, что ты вводишь. Увидеть это он тоже не может. Если напишешь письмо, разработчик увидит твой адрес и текст письма.</p>
<h2>Где хранятся данные</h2>
<p>Всё, что ты вводишь, хранится на твоём iPhone. Если выполнен вход в iCloud, данные хранятся и там, через Apple CloudKit, чтобы быть на другом твоём iPhone и у тех, с кем ты ими делишься:</p>
<ul><li>данные семьи хранятся в твоей частной базе данных iCloud;</li>
<li>когда ты кого-то приглашаешь, данные семьи остаются в твоём iCloud, а все, кто откроет твою ссылку, видят и меняют их через общий доступ iCloud, пока ты не закроешь доступ в приложении;</li>
<li>когда ты вступаешь в чужую семью, её данные хранятся в iCloud того, кто пригласил, с копией на твоём iPhone.</li></ul>
<p>На это хранилище распространяются условия и политика конфиденциальности iCloud от Apple. Если удалить приложение, его данные исчезнут с этого iPhone; то, что лежит в твоём iCloud, можно удалить в приложении «Настройки», в разделе с твоим именем, iCloud.</p>
<h2>Камера и фото</h2>
<p>Weekpot использует камеру только чтобы фотографировать чеки; готовое фото чека можно выбрать и из галереи. Текст распознаётся на самом iPhone встроенным распознаванием текста Apple. Weekpot сохраняет прочитанное: магазин, дату, покупки и суммы. Само фото не хранит и никуда не отправляет.</p>
<h2>Без аналитики и сторонних сервисов</h2>
<p>В Weekpot нет аналитики, рекламы, слежки и сторонних SDK. Приложение не использует ИИ-сервисы.</p>
<h2>Дети</h2>
<p>Weekpot не предназначен для детей и ни у кого не собирает данные.</p>
<h2>Изменения</h2>
<p>Если политика изменится, новая версия появится на этой странице с новой датой.</p>'''

RU["support_body"] = f'''<div class="mailbox"><b>{MAIL}</b><a class="button" href="mailto:{MAIL}?subject=Weekpot">Написать письмо</a></div>
<p>Вопрос, идея или что-то не работает: напиши, я отвечу. Скриншот очень помогает.</p>
<h2>Общая неделя</h2>
<p>В настройках Weekpot открой «Общий доступ» и пригласи второго человека. Оба должны войти в iCloud. Если приглашение не открывается, проверь вход в iCloud в приложении «Настройки» и открой ссылку ещё раз.</p>
<h2>Чтение чека</h2>
<p>В «Итогах» нажми «Добавить покупку» и сфотографируй чек. Проверь покупки перед сохранением: длинный или мятый чек иногда нужно поправить.</p>
<h2>Твои данные</h2>
<p>В Weekpot нет аккаунта, и он ничего не собирает: неделя остаётся на iPhone и в iCloud. Подробнее в <a href="privacy.html">политике конфиденциальности</a>.</p>'''


# The support pages quote the app's buttons in the languages the version on sale has (the first 1.0, build 10, had only English and Russian).
APP_SPEAKS = ("en", "ru", "uk", "de")
BUTTONS = {l: (n if l in APP_SPEAKS else ("“Sharing”", "“Summary”", "“Add a purchase”")) for l, n in dict(
    uk=("«Спільний доступ»", "«Підсумки»", "«Додати покупку»"), de=("„Teilen“", "„Übersicht“", "„Einkauf hinzufügen“")).items()}

UK = dict(
    lang="uk", locale="uk_UA", dir="uk/", root="../", home="",
    title_index="Weekpot: меню на тиждень і бюджет для iPhone", title_privacy="Конфіденційність · Weekpot", title_support="Підтримка · Weekpot",
    desc_index="Сім домашніх страв на тиждень, один список покупок на двох iPhone і місячні витрати на їжу з твоїх чеків.",
    desc_privacy="Weekpot не збирає даних. Тиждень твоєї сім’ї лишається на iPhone і в iCloud, доступний лише тобі й тим, хто відкриє твоє посилання-запрошення.",
    desc_support="Допомога з Weekpot: напиши розробнику.",
    og_alt="Weekpot: меню на тиждень готове.", skip="До вмісту", nav_label="Головне меню", pages_label="Сторінки",
    privacy="Конфіденційність", support="Підтримка",
    badge_alt="Download on the App Store", out="Уже вийшов", soon="Скоро в App Store",
    credit="Apple, логотип Apple, App Store, iPhone та iCloud є торговельними марками Apple Inc., зареєстрованими в США та інших країнах.",
    h1="Меню на тиждень<br>готове.",
    lead="Сім домашніх страв, один список покупок на&nbsp;двох iPhone і витрати на&nbsp;їжу за&nbsp;твоїми чеками.",
    all_cooked="Усе приготовано", all_bought="Усе куплено.", food_until="Їжі вистачить до 30 грудня", cooked_btn="Позначити як готове", recipe="Рецепт", next="Далі", close="Закрити",
    again_label="Почати тиждень знову", week_label="Сім страв у порядку приготування",
    said_cooked="{}: готово. Далі: {}.", said_done="{}: готово. Усе приготовано.", said_step="Крок {} з {}. {}",
    lbl_fire="{}: поставити на вогонь", lbl_recipe="{}: рецепт", lbl_cooked="{}: приготовано, рецепт",
    dishes=[
        dict(id="bolognese", name="Болоньєзе", side="зі спагеті", min="40 хв", meals=3,
             steps=["Цибулю, моркву й 2 зубчики часнику дрібно нарізати та обсмажити на олії 5 хвилин.",
                    "Додати фарш, смажити 10 хвилин, розбиваючи грудки.",
                    "Влити пасату, посолити, тушкувати під кришкою 20 хвилин.",
                    "Спагеті зварити у великій каструлі підсоленого окропу, час на пачці, воду злити, змішати із соусом."]),
        dict(id="chicken_lentils", name="Курка із сочевицею", side="і морквою", min="40 хв", meals=3,
             steps=["Сочевицю промити.",
                    "Філе нарізати кубиками, обсмажити на олії з дрібно нарізаною цибулею й тертою морквою 7 хвилин.",
                    "Всипати сочевицю, залити 800 мл води, посолити.",
                    "Тушкувати під кришкою 15 хвилин, наприкінці додати 2 зубчики часнику."]),
        dict(id="burgers", name="Домашні бургери", side="з картоплею з аерогриля", min="50 хв", meals=3,
             steps=["Картоплю нарізати брусочками, посолити, збризнути олією, аерогриль 200 °C 25 хвилин, двічі струсити.",
                    "Із фаршу сформувати котлети за кількістю булочок, завтовшки 1,5 см, посолити.",
                    "Котлети в аерогриль 200 °C на 12 хвилин, на половині часу перевернути. Усередині не має лишитися рожевого.",
                    "На кожну покласти скибочку ементалю, ще 1 хвилина в аерогрилі.",
                    "Зібрати бургери перед їдою: булочка, котлета, огірок, огірочки, кетчуп."]),
        dict(id="chicken_soy_rice", name="Курка в соєвому соусі", side="з рисом і горошком", min="30 хв", meals=3,
             steps=["Рис промити, залити 600 мл води, варити під кришкою на слабкому вогні 15 хвилин.",
                    "Філе нарізати смужками, обсмажити на олії у два заходи, по 6 хвилин кожен. Усередині не має лишитися рожевого.",
                    "Повернути все м’ясо, додати терту моркву й горошок без рідини, смажити 3 хвилини.",
                    "Влити соєвий соус із 2 зубчиками часнику, перемішати з рисом."]),
        dict(id="pork_soy_rice", name="Свинина в соєвому соусі", side="з рисом і кукурудзою", min="35 хв", meals=3,
             steps=["Рис промити, залити 700 мл води, варити під кришкою на слабкому вогні 15 хвилин.",
                    "Свинину нарізати смужками, обсмажити на олії 8 хвилин. Усередині не має лишитися рожевого.",
                    "Додати терту моркву й кукурудзу без рідини, смажити 3 хвилини.",
                    "Влити соєвий соус із 2 зубчиками часнику, тушкувати 3 хвилини, подати з рисом."]),
        dict(id="lentil_soup", name="Суп із сочевиці", side="з томатами", min="45 хв", meals=3,
             steps=["Дрібно нарізану цибулю й терту моркву обсмажити на олії 5 хвилин.",
                    "Додати промиту сочевицю, картоплю кубиками по 2 см і томати, залити 2 л води.",
                    "Коли закипить, варити 20 хвилин, посолити."]),
        dict(id="pasta_casserole", name="Макаронна запіканка", side="з яйцем і сиром", min="60 хв", meals=2,
             steps=["Макарони варити 8 хвилин у великій каструлі підсоленого окропу, воду злити.",
                    "Яйця збити з молоком і сіллю.",
                    "Макарони викласти у форму, залити яйцями, зверху чері й терту моцарелу.",
                    "Духовку розігріти до 190 °C, запікати 35 хвилин, поки середина не перестане тремтіти."]),
    ],
    left="Лишилося {} з {}", week_dates="21–27 грудня", in_shop="У магазині", veg="Овочі та фрукти", sec_left="лишилося {}",
    month=dict(name="Грудень", sum="287 €", left="Лишилося 134 €", when="вистачить до кінця місяця"),
    months=["бер", "кві", "тра", "чер", "лип", "сер", "вер", "жов", "лис"], month_now_short="гру", budget_line="бюджет 421 €",
    statement="Не розписуй кожну&nbsp;вечерю.<br>Каструлі часто вистачає на два&nbsp;дні.",
    ch1_h="Один тиждень<br>на два телефони.",
    ch1_line="Позначиш у магазині, вдома одразу видно.",
    proof=dict(id="lentil_soup", name="Суп із сочевиці", meals="3 порції на кожного"), at_home=("Твій тиждень", "на iPhone та в iCloud"),
    people=dict(a="Макс", b="Оля"), phone_label="Список: {}",
    items=[dict(k="potato", name="Картопля", amount="1 кг"), dict(k="onion", name="Цибуля", amount="500 г"),
           dict(k="carrot", name="Морква", amount="500 г", ticked=True), dict(k="cucumber", name="Огірки", amount="1 шт.")],
    item_cut=dict(name="Томати чері", amount="250 г"),
    ch1_c1_h="Список під твої страви.",
    from_items=[dict(k="onion", name="Цибуля", amount="500 г",
                     steps=["Болоньєзе", "Болоньєзе, курка із сочевицею", "Болоньєзе, курка із сочевицею, суп із сочевиці"]),
                dict(k="chicken", name="Куряче філе", amount="1,1 кг", steps=["Курка із сочевицею", "Курка із сочевицею, курка в соєвому соусі"])],
    ch1_c2_h="Вхід за одним посиланням.",
    who=[("Макс", "власник", "av-a"), ("Оля", "у сім’ї", "av-b")], invite="Запросити",
    ch2_h="Витрати на їжу<br>за місяць.",
    ch2_line="Weekpot читає чеки просто на&nbsp;iPhone.",
    shoot="Прочитати чек", read_again="Прочитати ще раз", check_h="Перевір чек", total="Разом", said_read="Чек прочитано: 5 товарів, разом {}.",
    receipt=[("Куряче філе", "2 × 650 г", "12,28 €", 12.28), ("Молоко", "2 × 1 л", "2,74 €", 2.74), ("Філе хека", "1 кг", "6,13 €", 6.13),
             ("Банани", "1 кг", "1,45 €", 1.45), ("Фарш з індички", "400 г", "2,89 €", 2.89)],
    total_fmt="{} €", decimal=",",
    ch2_c1_h="Бюджет задаєш ти.",
    budget_v="95 € на тиждень", budget_mark="421 € на місяць", money_fmt="{} €",
    budget_months=[("вер", 354), ("жов", 475), ("лис", 376), ("гру", 287)],
    ch2_c2_h="Куди пішли гроші.",
    cats=[("meat", "М’ясо та риба", "96,40 €", 100), ("sweets", "Солодке та снеки", "58,10 €", 60), ("produce", "Овочі та фрукти", "54,30 €", 56),
          ("dairy", "Молочне та яйця", "49,80 €", 52), ("ready", "Готове та заморожене", "28,20 €", 29)],
    private="Без акаунта й реклами,<br>без стеження та ШІ-сервісів.",
    close_h="Готуй удома.", close_p="Купуй за одним списком і знай, куди йдуть гроші на їжу.",
    chips=[(n,) + c[1:] for n, c in zip(["Картопля", "Фарш", "Рис", "Часник", "Сочевиця", "Огірки", "Цибуля", "Яйця", "Морква", "Сир"], CHIPS_EN)],
    faq_h="Корисно знати.", faq_more="Інше запитання? Напиши мені.",
    faq=[("Хто обирає страви?", "Weekpot збирає сім страв на тиждень. Якоїсь не хочеться? Заміни її або прибери, і список зміниться сам."),
         ("Сніданок, обід чи вечеря?", "Будь-яку страву можна їсти коли завгодно, а основне для сніданку теж є у списку."),
         ("Чи потрібен акаунт?", "Ні. Тиждень зберігається на твоєму iPhone і в iCloud. Щоб ділитися ним, вам обом треба ввійти в iCloud."),
         ("Чи є підписка?", "Ні. Ти купуєш Weekpot один раз, для iPhone. Усередині застосунку покупок немає."),
         ("Навіщо застосунку камера?", "Лише для того, щоб фотографувати чеки. Текст читає сам iPhone за допомогою вбудованого розпізнавання тексту Apple; Weekpot зберігає прочитане: магазин, дату, товари та їхні ціни, а не фото.")],
    privacy_h="Конфіденційність.", support_h="Підтримка.",
)

UK["privacy_body"] = f'''<p class="when">Діє з 22 грудня 2026 року</p>
<div class="short">Weekpot не збирає даних. Немає акаунта, реклами, аналітики та стеження. Тиждень твоєї сім’ї лишається на iPhone і в iCloud, доступний лише тобі й тим, хто відкриє твоє посилання-запрошення.</div>
<h2>Хто робить Weekpot</h2>
<p>Weekpot робить Nikita Storchai, індивідуальний розробник. Запитання щодо цієї політики: <a href="mailto:{MAIL}">{MAIL}</a>.</p>
<h2>Що отримує розробник</h2>
<p>Із застосунку він не отримує нічого: ні страв, ні списку, ні чеків, ні бюджету, ні будь-чого іншого, що ти вводиш. Побачити це він теж не може. Якщо напишеш листа, розробник побачить твою адресу й текст листа.</p>
<h2>Де зберігаються дані</h2>
<p>Усе, що ти вводиш, зберігається на твоєму iPhone. Якщо виконано вхід в iCloud, дані зберігаються й там, через Apple CloudKit, щоб бути на іншому твоєму iPhone і в тих, з ким ти ними ділишся:</p>
<ul><li>дані сім’ї зберігаються у твоїй приватній базі даних iCloud;</li>
<li>коли ти когось запрошуєш, дані сім’ї лишаються у твоєму iCloud, а всі, хто відкриє твоє посилання, бачать і змінюють їх через спільний доступ iCloud, доки ти не закриєш доступ у застосунку;</li>
<li>коли ти приєднуєшся до чужої сім’ї, її дані зберігаються в iCloud того, хто запросив, з копією на твоєму iPhone.</li></ul>
<p>На це сховище поширюються умови та політика конфіденційності iCloud від Apple. Якщо видалити застосунок, його дані зникнуть із цього iPhone; те, що лежить у твоєму iCloud, можна видалити в застосунку «Параметри», у розділі з твоїм іменем, iCloud.</p>
<h2>Камера та фото</h2>
<p>Weekpot використовує камеру лише для того, щоб фотографувати чеки; готове фото чека можна вибрати й самостійно. Текст читає сам iPhone за допомогою вбудованого розпізнавання тексту Apple. Weekpot зберігає прочитане: магазин, дату, товари та їхні ціни. Фото застосунок не зберігає й нікуди не надсилає.</p>
<h2>Без аналітики та сторонніх сервісів</h2>
<p>У Weekpot немає аналітики, реклами, стеження та сторонніх SDK. Застосунок не використовує ШІ-сервіси.</p>
<h2>Діти</h2>
<p>Weekpot не орієнтований на дітей і ні в кого не збирає даних.</p>
<h2>Зміни</h2>
<p>Якщо політика зміниться, нова версія з’явиться на цій сторінці з новою датою.</p>'''

UK["support_body"] = f'''<div class="mailbox"><b>{MAIL}</b><a class="button" href="mailto:{MAIL}?subject=Weekpot">Написати листа</a></div>
<p>Запитання, ідея або щось не працює: напиши, я відповім. Скриншот дуже допомагає.</p>
<h2>Спільний тиждень</h2>
<p>У налаштуваннях Weekpot відкрий {BUTTONS['uk'][0]} і запроси іншу людину. Обоє мають увійти в iCloud. Якщо запрошення не відкривається, перевір вхід в iCloud у застосунку «Параметри» й відкрий посилання ще раз.</p>
<h2>Читання чека</h2>
<p>На екрані {BUTTONS['uk'][1]} натисни {BUTTONS['uk'][2]} й сфотографуй чек. Перевір товари перед збереженням: довгий або зім’ятий чек інколи треба поправити.</p>
<h2>Твої дані</h2>
<p>У Weekpot немає акаунта, і він нічого не збирає: тиждень лишається на iPhone і в iCloud. Докладніше в <a href="privacy.html">політиці конфіденційності</a>.</p>'''

DE = dict(
    lang="de", locale="de_DE", dir="de/", root="../", home="",
    title_index="Weekpot: Essensplan & Budget fürs iPhone", title_privacy="Datenschutz · Weekpot", title_support="Support · Weekpot",
    desc_index="Sieben Gerichte zum Selberkochen, eine Einkaufsliste auf zwei iPhones und was du im Monat fürs Essen ausgibst, direkt von deinen Kassenbons.",
    desc_privacy="Weekpot sammelt keine Daten. Eure Woche bleibt auf dem iPhone und in iCloud, sichtbar nur für dich und die Menschen, die deinen Einladungslink öffnen.",
    desc_support="Hilfe zu Weekpot: Schreib dem Entwickler.",
    og_alt="Weekpot: Dein Wochenmenü steht.", skip="Zum Inhalt", nav_label="Hauptmenü", pages_label="Seiten",
    privacy="Datenschutz", support="Support",
    badge_alt="Download on the App Store", out="Jetzt erhältlich", soon="Bald im App Store",
    credit="Apple, das Apple-Logo, App Store, iPhone und iCloud sind Marken der Apple Inc., eingetragen in den USA und weiteren Ländern.",
    h1="Dein Wochenmenü<br>steht.",
    lead="Sieben Gerichte zum Selberkochen, eine Einkaufsliste auf zwei iPhones und was du fürs Essen ausgibst, direkt von deinen Kassenbons.",
    all_cooked="Alles gekocht", all_bought="Alles gekauft.", food_until="Essen bis 30. Dezember", cooked_btn="Als gekocht markieren", recipe="Rezept", next="Weiter", close="Schließen",
    again_label="Woche neu beginnen", week_label="Sieben Gerichte in Kochreihenfolge",
    said_cooked="{}: gekocht. Als Nächstes: {}.", said_done="{}: gekocht. Alles gekocht.", said_step="Schritt {} von {}. {}",
    lbl_fire="{}: aufs Feuer stellen", lbl_recipe="{}: Rezept", lbl_cooked="{}: gekocht, Rezept",
    dishes=[
        dict(id="bolognese", name="Bolognese", side="mit Spaghetti", min="40 Min.", meals=3,
             steps=["Zwiebel, Karotte und 2 Knoblauchzehen fein hacken, 5 Minuten in Öl anbraten.",
                    "Hackfleisch zugeben, 10 Minuten braten, dabei die Klumpen zerteilen.",
                    "Passata angießen, salzen, zugedeckt 20 Minuten köcheln lassen.",
                    "Spaghetti in einem großen Topf mit kochendem Salzwasser nach Packungsangabe garen, abgießen, mit der Soße mischen."]),
        dict(id="chicken_lentils", name="Hähnchen mit Linsen", side="und Karotten", min="40 Min.", meals=3,
             steps=["Linsen abspülen.",
                    "Filet würfeln, mit fein gehackter Zwiebel und geriebener Karotte 7 Minuten in Öl anbraten.",
                    "Linsen zugeben, 800 ml Wasser angießen, salzen.",
                    "Zugedeckt 15 Minuten köcheln lassen, am Ende 2 Knoblauchzehen zugeben."]),
        dict(id="burgers", name="Hausgemachte Burger", side="mit knusprigen Kartoffeln", min="50 Min.", meals=3,
             steps=["Kartoffeln in Stifte schneiden, salzen, mit Öl beträufeln, Heißluftfritteuse 200 °C 25 Minuten, zweimal schütteln.",
                    "So viele Pattys formen, wie es Brötchen gibt, 1,5 cm dick, salzen.",
                    "Pattys bei 200 °C für 12 Minuten in die Heißluftfritteuse, nach der Hälfte wenden. Innen darf nichts mehr rosa sein.",
                    "Auf jedes eine Scheibe Emmentaler legen, noch 1 Minute in der Heißluftfritteuse.",
                    "Burger kurz vor dem Essen belegen: Brötchen, Patty, Gurke, Gewürzgurken, Ketchup."]),
        dict(id="chicken_soy_rice", name="Hähnchen in Sojasoße", side="mit Reis und Erbsen", min="30 Min.", meals=3,
             steps=["Reis abspülen, 600 ml Wasser zugeben, zugedeckt bei schwacher Hitze 15 Minuten kochen.",
                    "Filet in Streifen schneiden, in Öl in zwei Portionen je 6 Minuten anbraten. Innen darf nichts mehr rosa sein.",
                    "Das ganze Fleisch zurückgeben, geriebene Karotte und abgetropfte Erbsen zugeben, 3 Minuten braten.",
                    "Sojasoße mit 2 Knoblauchzehen zugießen, mit dem Reis mischen."]),
        dict(id="pork_soy_rice", name="Schwein in Sojasoße", side="mit Reis und Mais", min="35 Min.", meals=3,
             steps=["Reis abspülen, 700 ml Wasser zugeben, zugedeckt bei schwacher Hitze 15 Minuten kochen.",
                    "Fleisch in Streifen schneiden, 8 Minuten in Öl anbraten. Innen darf nichts mehr rosa sein.",
                    "Geriebene Karotte und abgetropften Mais zugeben, 3 Minuten braten.",
                    "Sojasoße mit 2 Knoblauchzehen zugießen, 3 Minuten köcheln lassen, mit Reis servieren."]),
        dict(id="lentil_soup", name="Linsensuppe", side="mit Tomaten", min="45 Min.", meals=3,
             steps=["Fein gehackte Zwiebel und geriebene Karotte 5 Minuten in Öl anbraten.",
                    "Abgespülte Linsen, Kartoffeln in 2 cm großen Würfeln und Tomaten zugeben, mit 2 l Wasser aufgießen.",
                    "Sobald es kocht, 20 Minuten garen, salzen."]),
        dict(id="pasta_casserole", name="Nudelauflauf", side="mit Ei und Käse", min="60 Min.", meals=2,
             steps=["Nudeln 8 Minuten in einem großen Topf mit kochendem Salzwasser garen, abgießen.",
                    "Eier mit Milch und Salz verquirlen.",
                    "Nudeln in eine Auflaufform geben, Eier darübergießen, Kirschtomaten und geriebenen Mozzarella darauf.",
                    "Backofen auf 190 °C vorheizen, 35 Minuten backen, bis die Mitte nicht mehr wackelt."]),
    ],
    left="Noch {} von {}", week_dates="21.–27. Dezember", in_shop="Im Laden", veg="Obst und Gemüse", sec_left="noch {}",
    month=dict(name="Dezember", sum="287 €", left="Noch 134 €", when="reicht bis Monatsende"),
    months=["Mär", "Apr", "Mai", "Jun", "Jul", "Aug", "Sep", "Okt", "Nov"], month_now_short="Dez", budget_line="Budget 421 €",
    statement="Du musst nicht jede&nbsp;Mahlzeit planen.<br>Ein Topf reicht oft für&nbsp;zwei&nbsp;Tage.",
    ch1_h="Eine Woche,<br>zwei Handys.",
    ch1_line="Im Laden abgehakt, zu&nbsp;Hause gleich zu&nbsp;sehen.",
    proof=dict(id="lentil_soup", name="Linsensuppe", meals="je 3 Portionen"), at_home=("Deine Woche", "auf iPhone und in iCloud"),
    people=dict(a="Max", b="Anna"), phone_label="Liste: {}",
    items=[dict(k="potato", name="Kartoffeln", amount="1 kg"), dict(k="onion", name="Zwiebeln", amount="500 g"),
           dict(k="carrot", name="Karotten", amount="500 g", ticked=True), dict(k="cucumber", name="Gurken", amount="1 Stk.")],
    item_cut=dict(name="Kirschtomaten", amount="250 g"),
    ch1_c1_h="Die Liste zu deinen Gerichten.",
    from_items=[dict(k="onion", name="Zwiebeln", amount="500 g",
                     steps=["Bolognese", "Bolognese, Hähnchen mit Linsen", "Bolognese, Hähnchen mit Linsen, Linsensuppe"]),
                dict(k="chicken", name="Hähnchen", amount="1,1 kg", steps=["Hähnchen mit Linsen", "Hähnchen mit Linsen, Hähnchen in Sojasoße"])],
    ch1_c2_h="Mit einem Link dabei.",
    who=[("Max", "Eigentümer", "av-a"), ("Anna", "in der Familie", "av-b")], invite="Einladen",
    ch2_h="Was das Essen<br>im Monat kostet.",
    ch2_line="Weekpot liest Kassenbons direkt auf&nbsp;dem&nbsp;iPhone.",
    shoot="Bon einlesen", read_again="Noch einmal einlesen", check_h="Bon prüfen", total="Summe", said_read="Bon eingelesen: 5 Artikel, Summe {}.",
    receipt=[("Hähnchenbrust", "2 × 650 g", "12,28 €", 12.28), ("Milch", "2 × 1 l", "2,74 €", 2.74), ("Seehechtfilet", "1 kg", "6,13 €", 6.13),
             ("Bananen", "1 kg", "1,45 €", 1.45), ("Putenhack", "400 g", "2,89 €", 2.89)],
    total_fmt="{} €", decimal=",",
    ch2_c1_h="Dein Budget bestimmst du.",
    budget_v="95 € pro Woche", budget_mark="421 € im Monat", money_fmt="{} €",
    budget_months=[("Sep", 354), ("Okt", 475), ("Nov", 376), ("Dez", 287)],
    ch2_c2_h="Wohin das Geld ging.",
    cats=[("meat", "Fleisch und Fisch", "96,40 €", 100), ("sweets", "Süßes und Snacks", "58,10 €", 60), ("produce", "Obst und Gemüse", "54,30 €", 56),
          ("dairy", "Milchprodukte und&nbsp;Eier", "49,80 €", 52), ("ready", "Fertiges und&nbsp;Tiefkühlkost", "28,20 €", 29)],
    private="Kein Konto, keine Werbung,<br>kein Tracking, kein&nbsp;KI-Dienst.",
    close_h="Koch zu Hause.", close_p="Kauf mit einer Liste ein und sieh, wo das Geld fürs Essen bleibt.",
    chips=[(n,) + c[1:] for n, c in zip(["Kartoffeln", "Hackfleisch", "Reis", "Knoblauch", "Linsen", "Gurken", "Zwiebeln", "Eier", "Karotten", "Käse"], CHIPS_EN)],
    faq_h="Gut zu wissen.", faq_more="Noch eine Frage? Schreib mir.",
    faq=[("Wer sucht die Gerichte aus?", "Weekpot stellt sieben für die Woche zusammen. Keine Lust auf eins davon? Tausch es aus oder nimm es raus, die Liste passt sich an."),
         ("Frühstück, Mittag- oder Abendessen?", "Jedes Gericht passt zu jeder Mahlzeit, und das Nötigste fürs Frühstück steht auch auf der Liste."),
         ("Brauche ich ein Konto?", "Nein. Deine Woche bleibt auf deinem iPhone und in iCloud. Zum Teilen müsst ihr beide bei iCloud angemeldet sein."),
         ("Gibt es ein Abo?", "Nein. Du kaufst Weekpot einmal, fürs iPhone. In-App-Käufe gibt es nicht."),
         ("Wofür braucht die App die Kamera?", "Nur für Fotos von Kassenbons. Sie werden auf deinem iPhone mit Apples geräteinterner Texterkennung gelesen; Weekpot speichert die ausgelesenen Angaben: Laden, Datum, Artikel und Preise, nicht das Foto.")],
    privacy_h="Datenschutz.", support_h="Support.",
)

DE["privacy_body"] = f'''<p class="when">Gültig ab 22. Dezember 2026</p>
<div class="short">Weekpot sammelt keine Daten. Es gibt kein Konto, keine Werbung, keine Analysedienste und kein Tracking. Eure Woche bleibt auf dem iPhone und in iCloud, sichtbar nur für dich und die Menschen, die deinen Einladungslink öffnen.</div>
<h2>Wer Weekpot macht</h2>
<p>Weekpot kommt von Nikita Storchai, einem Einzelentwickler. Fragen zu dieser Erklärung: <a href="mailto:{MAIL}">{MAIL}</a>.</p>
<h2>Was der Entwickler erhält</h2>
<p>Aus der App nichts. Deine Gerichte, deine Liste, deine Kassenbons, dein Budget und alles andere, was du eingibst, erreichen den Entwickler nicht, und er kann sie nicht sehen. Wenn du eine E-Mail schreibst, sieht der Entwickler deine Adresse und deine Nachricht.</p>
<h2>Wo deine Daten liegen</h2>
<p>Alles, was du eingibst, wird auf deinem iPhone gespeichert. Wenn du bei iCloud angemeldet bist, wird es über Apples CloudKit auch dort gespeichert, damit es auf deinem anderen iPhone und bei den Menschen ankommt, mit denen du es teilst:</p>
<ul><li>die Daten eurer Familie liegen in deiner privaten iCloud-Datenbank;</li>
<li>wenn du jemanden einlädst, bleiben die Daten in deiner iCloud, und alle, die deinen Link öffnen, sehen und ändern sie über die iCloud-Freigabe, bis du das Teilen in der App beendest;</li>
<li>wenn du einer anderen Familie beitrittst, liegen deren Daten in der iCloud der Person, die dich eingeladen hat, mit einer Kopie auf deinem iPhone.</li></ul>
<p>Für diesen Speicher gelten Apples Nutzungsbedingungen und Datenschutzrichtlinie für iCloud. Wenn du die App löschst, verschwinden ihre Daten von diesem iPhone; was in deiner iCloud liegt, kannst du in der App „Einstellungen“ unter deinem Namen, iCloud, löschen.</p>
<h2>Kamera und Fotos</h2>
<p>Weekpot nutzt die Kamera nur, um Kassenbons zu fotografieren; du kannst auch selbst ein vorhandenes Foto eines Bons auswählen. Der Text wird auf deinem iPhone mit Apples geräteinterner Texterkennung gelesen. Weekpot speichert die ausgelesenen Angaben: Laden, Datum, Artikel und Preise. Das Foto wird weder gespeichert noch gesendet.</p>
<h2>Keine Analysedienste, keine Dritten</h2>
<p>Weekpot enthält keine Analysedienste, keine Werbung, kein Tracking und keine SDKs von Dritten. Es nutzt keinen KI-Dienst.</p>
<h2>Kinder</h2>
<p>Weekpot richtet sich nicht an Kinder und sammelt von niemandem Daten.</p>
<h2>Änderungen</h2>
<p>Wenn sich diese Erklärung ändert, erscheint die neue Fassung auf dieser Seite mit neuem Datum.</p>'''

DE["support_body"] = f'''<div class="mailbox"><b>{MAIL}</b><a class="button" href="mailto:{MAIL}?subject=Weekpot">E-Mail schreiben</a></div>
<p>Eine Frage, eine Idee oder etwas geht nicht: Schreib mir, ich antworte. Ein Screenshot hilft sehr.</p>
<h2>Die Woche teilen</h2>
<p>Öffne in den Einstellungen von Weekpot {BUTTONS['de'][0]} und lade die andere Person ein. Ihr müsst beide bei iCloud angemeldet sein. Wenn sich eine Einladung nicht öffnet, prüfe die iCloud-Anmeldung in der App „Einstellungen“ und öffne den Link noch einmal.</p>
<h2>Einen Bon einlesen</h2>
<p>Tippe unter {BUTTONS['de'][1]} auf {BUTTONS['de'][2]} und fotografiere den Bon. Prüfe die Artikel vor dem Sichern: Bei langen oder zerknitterten Bons musst du manchmal etwas korrigieren.</p>
<h2>Deine Daten</h2>
<p>Weekpot hat kein Konto und sammelt nichts: Deine Woche bleibt auf dem iPhone und in iCloud. Mehr dazu in der <a href="privacy.html">Datenschutzerklärung</a>.</p>'''


RAW = {"total_fmt", "decimal", "lang", "locale", "dir", "root", "home", "id", "k"}


# one-letter words and short prepositions stay with the next word
SHORT = dict(ru=r"[АВИКСУОЯавиксуоя]|[Ии]з|[Нн]а|[Нн]е|[Дд]о|[Зз]а|[Оо]т|[Пп]о|[Вв]о|[Сс]о|[Нн]и|[Оо]б",
             uk=r"[АВЗІЙОУЯЄавзійоуяє]|[Іі]з|[Зз]і|[Нн]а|[Нн]е|[Дд]о|[Зз]а|[Пп]о|[Нн]і|[Оо]б|[Тт]а|[Чч]и")


def glue(v, lang):
    if isinstance(v, str):
        return re.sub(rf'(?<![^\s>«(])({SHORT[lang]}) ', r'\1&nbsp;', v)
    if isinstance(v, list):
        return [glue(x, lang) for x in v]
    if isinstance(v, tuple):
        return tuple(glue(x, lang) for x in v)
    if isinstance(v, dict):
        return {k: (x if k in RAW else glue(x, lang)) for k, x in v.items()}
    return v


RU, UK = glue(RU, "ru"), glue(UK, "uk")


def curl(v):
    """English texts get the typographic apostrophe (month’s, Apple’s); markup and the script's JSON are untouched."""
    if isinstance(v, str):
        return re.sub(r"(?<=[A-Za-z])'(?=[a-z])", "\u2019", v)
    if isinstance(v, list):
        return [curl(x) for x in v]
    if isinstance(v, tuple):
        return tuple(curl(x) for x in v)
    if isinstance(v, dict):
        return {k: (x if k in RAW else curl(x)) for k, x in v.items()}
    return v


EN = curl(EN)
LANGS = (EN, RU, UK, DE)


def data_script(L):
    """What site.js needs, as JSON: the texts it writes and the week's dishes. Entities become characters, and a number
    with its unit in a cooking step stands out, as in the app."""
    def plain(v):
        return html.unescape(v) if isinstance(v, str) else [plain(x) for x in v]
    strong = lambda t: re.sub(r"(\d+(?:[–.,]\d+)?) (минут[аыу]?|хвилин[аиу]?|minutes?|Minuten?|°C|л|L|l|ml)(?![а-яёіїєґa-z])", "<b>\\1\u00a0\\2</b>", plain(t))
    d = {k: plain(L[k]) for k in ("said_cooked", "said_done", "said_step", "all_cooked", "food_until", "cooked_btn", "next", "close", "lbl_fire", "lbl_recipe", "lbl_cooked", "left", "all_bought", "sec_left", "total_fmt", "decimal")}
    d["cooked"] = [COOKED]
    d["week"] = [dict(id=x["id"], name=plain(x["name"]), sub=plain(f'{x["side"]}, {x["min"]}'), meals=x["meals"], bowl=ART["dishes"][x["id"]]["bowl"],
                      box=ART["dishes"][x["id"]]["bowlBox"], steps=[strong(t) for t in x["steps"]]) for x in L["dishes"]]
    return f'<script type="application/json" id="weekpot-data">{json.dumps(d, ensure_ascii=False)}</script>\n'


def main():
    for L in LANGS:
        out = ROOT / L["dir"]
        out.mkdir(exist_ok=True)
        page = index(L).replace("</main>\n", "</main>\n" + data_script(L), 1)
        (out / "index.html").write_text(page)
        (out / "privacy.html").write_text(doc(L, "privacy"))
        (out / "support.html").write_text(doc(L, "support"))
    print("built", [str(p.relative_to(ROOT)) for p in sorted(ROOT.glob("**/*.html")) if "drafts" not in p.parts])


if __name__ == "__main__":
    main()
