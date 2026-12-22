"""Builds the six pages of the Weekpot site from one place, so English and Russian never drift apart:
index.html, privacy.html, support.html and ru/ with the same three. Texts are the store page's facts
(MealPlan/docs/store-page/en-US.md, ru.md); sample data only, no shop or brand names, no prices of the app.

    python3 -I tools/build.py        # writes the pages and stamps ?v=<hash> on the CSS and JS

Edit the texts and markup here, never the generated HTML."""
import hashlib, html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://ogphantom.github.io/weekpot-site/"
STORE = "https://apps.apple.com/app/id6849837502"
MAIL = "storschajnikita@gmail.com"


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


TICK = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M5 10.5l3.4 3.4L15.2 6.8"/></svg>'
AGAIN = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M19.5 12a7.5 7.5 0 1 1-2.2-5.3"/><path d="M19.8 4.2v4.4h-4.4"/></svg>'
CAMERA = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 8.5A1.5 1.5 0 0 1 5.5 7h2.3l1.4-2h5.6l1.4 2h2.3A1.5 1.5 0 0 1 20 8.5v9a1.5 1.5 0 0 1-1.5 1.5h-13A1.5 1.5 0 0 1 4 17.5z"/><circle cx="12" cy="12.8" r="3.4"/></svg>'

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


def slip():
    """A receipt from the till (MealPlan ScenePen.slip): a torn top edge, the shop's bar, five lines of print (one per
    row of the check beside it, so the scan reads each line into its row), the total."""
    w, h, x, y = 180, 300, 0, 0
    teeth = round(w / 9); half = w / teeth / 2
    edge = f"M{x} {y + 5}" + f"l{half:.3f} -5l{half:.3f} 5" * teeth + f"V{h}H{x}Z"
    rows = "".join(
        f'<g class="ln" data-y="{52 + 34 * i}"><rect x="{0.13 * w:.1f}" y="{52 + 34 * i}" width="{[0.44, 0.56, 0.36, 0.5, 0.4][i] * w:.1f}" height="5" rx="2.5"/>'
        f'<rect x="{0.72 * w:.1f}" y="{52 + 34 * i}" width="{0.15 * w:.1f}" height="5" rx="2.5"/></g>' for i in range(5))
    return (f'<svg viewBox="0 0 {w} {h}" aria-hidden="true"><path d="{edge}" fill="#fff"/>'
            f'<rect x="{0.2 * w}" y="18" width="{0.6 * w}" height="7" rx="3.5" fill="#5B2A7A"/>{rows}'
            f'<rect x="{0.13 * w:.1f}" y="232" width="{0.74 * w:.1f}" height="2" fill="#E8E5EC"/>'
            f'<rect x="{0.13 * w:.1f}" y="248" width="{0.3 * w:.1f}" height="7" rx="3.5" fill="#5B2A7A"/>'
            f'<rect x="{0.65 * w:.1f}" y="248" width="{0.22 * w:.1f}" height="7" rx="3.5" fill="#5B2A7A"/></svg>')


def route(L):
    """The cart card's walk through the shop: six stops on a dashed line over the hills, the sun low on the right."""
    stops = [(34, 50), (96, 78), (160, 56), (222, 78), (284, 58), (334, 78)]
    dash = "M" + " ".join(f"{x} {y}" for x, y in stops)
    pts = "".join(f'<circle cx="{x}" cy="{y}" r="8.5" fill="{"#5B2A7A" if i == 0 else "none"}" stroke="#fff" stroke-width="3"/>' for i, (x, y) in enumerate(stops))
    ring = f'<circle cx="34" cy="50" r="13" fill="none" stroke="rgba(255,255,255,.55)" stroke-width="3"/>'
    labels = "".join(f'<text x="{x if i < 5 else 350}" y="{y - 18}" text-anchor="{"middle" if i < 5 else "end"}">{t}</text>'
                     for i, ((x, y), t) in enumerate(zip(stops, L["route"])))
    return ('<svg class="route" viewBox="0 0 360 132" aria-hidden="true">'
            '<circle cx="292" cy="96" r="50" fill="rgba(255,226,196,.85)"/>'
            '<path d="M0 92C60 76 110 80 170 94S292 108 360 84V132H0Z" fill="rgba(106,60,134,.55)"/>'
            '<path d="M0 112C70 100 140 104 200 112S322 122 360 106V132H0Z" fill="#3B1D52"/>'
            f'<path d="{dash}" fill="none" stroke="#fff" stroke-width="2.5" stroke-dasharray="1 6" stroke-linecap="round"/>{ring}{pts}'
            f'<g font-family="Rubik" font-weight="600" font-size="13" fill="#2A1238">{labels}</g></svg>')


def month(L):
    """The month card: a hill for each month's spending, this month's the darkest, the learned budget dotted."""
    peaks = [(22, 88), (50, 60), (78, 52), (104, 92), (132, 98), (158, 70), (186, 84), (212, 62), (240, 80)]
    hills = "".join(f'<path d="M{x - 34} 148C{x - 14} 148 {x - 12} {y} {x} {y}S{x + 14} 148 {x + 34} 148Z" fill="rgba(255,255,255,{.16 + .03 * (i % 3)})"/>'
                    for i, (x, y) in enumerate(peaks))
    labels = "".join(f'<text x="{x}" y="163" text-anchor="middle">{m}</text>' for (x, _), m in zip(peaks, L["months"]))
    return ('<svg class="month" viewBox="0 0 360 170" aria-hidden="true">'
            '<circle cx="300" cy="96" r="68" fill="rgba(255,236,214,.35)"/><circle cx="300" cy="96" r="46" fill="rgba(255,226,196,.95)"/>'
            f'{hills}<path d="M236 150C262 150 272 92 300 92S342 140 362 150Z" fill="#5B2A7A"/>'
            '<path d="M0 72H262" stroke="#2A1238" stroke-width="2" stroke-dasharray="1 5" stroke-linecap="round"/>'
            f'<text x="262" y="62" text-anchor="end" font-family="Rubik" font-weight="600" font-size="13" fill="#2A1238">{L["budget_line"]}</text>'
            '<rect x="0" y="148" width="360" height="22" fill="#3B1D52"/>'
            f'<g font-family="Rubik" font-weight="500" font-size="11" fill="#FFF4E8">{labels}'
            f'<text x="300" y="163" text-anchor="middle" font-weight="600">{L["month_now_short"]}</text></g></svg>')


def money(L, v):
    return L["total_fmt"].format(f"{v:.2f}".replace(".", L["decimal"]))


def plate(L, where):
    return (f'<div class="store"><a class="store-plate plate-out" href="{STORE}"><img src="{L["root"]}img/download-badge.svg" alt="{L["badge_alt"]}" width="117" height="40">'
            f'<span class="plate-text"><small>{L["out_small"]}</small>{L["out_big"]}</span></a>'
            f'<div class="store-plate plate-soon"><img class="plate-icon" src="{L["root"]}img/icon-96.png" alt="" width="40" height="40">'
            f'<span class="plate-text"><small>{L["soon_small"]}</small>{L["soon_big"]}</span></div></div>')


def head(L, page):
    title = L[f"title_{page}"]
    desc = L[f"desc_{page}"]
    file = "" if page == "index" else f"{page}.html"
    url = SITE + L["dir"] + file
    alt_en, alt_ru = SITE + file, SITE + "ru/" + file
    og = f'{SITE}img/og-{L["lang"]}.png'
    pick = ""
    if page == "index" and L["lang"] == "en":
        # the first visit picks Russian for a Russian-language browser; a choice made on the switch is kept
        pick = ("<script>(function(){try{if(!localStorage.getItem('weekpot-lang')&&/^ru\\b/i.test((navigator.languages&&navigator.languages[0])||navigator.language||''))"
                "location.replace('ru/');}catch(e){}})();</script>\n")
    return f'''<!DOCTYPE html>
<html lang="{L["lang"]}" data-store="soon">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{alt_en}">
<link rel="alternate" hreflang="ru" href="{alt_ru}">
<link rel="alternate" hreflang="x-default" href="{alt_en}">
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
{pick}</head>
<body>
<a class="skip" href="#main">{L["skip"]}</a>
<header class="nav">
  <a class="pill brand" href="{L["home"]}"><img src="{L["root"]}img/icon-96.png" alt="" width="36" height="36"><span>Weekpot</span></a>
  <nav class="pill links" aria-label="{L["nav_label"]}">
    <a href="{L["home"]}privacy.html">{L["privacy"]}</a><a href="{L["home"]}support.html">{L["support"]}</a>
    <span class="lang" role="group" aria-label="{L["lang_label"]}"><a href="{L["root"]}{file}" lang="en" hreflang="en"{' aria-current="page"' if L["lang"] == "en" else ""}>EN</a><a href="{L["root"]}ru/{file}" lang="ru" hreflang="ru"{' aria-current="page"' if L["lang"] == "ru" else ""}>RU</a></span>
  </nav>
</header>
'''


def foot(L, page):
    file = "" if page == "index" else f"{page}.html"
    return f'''<footer class="foot" data-dark>
  <canvas class="land" data-land="night" data-eve="2" aria-hidden="true"></canvas>
  <div class="wrap foot-top">
    <a class="brand-big" href="{L["home"]}"><img src="{L["root"]}img/icon-96.png" alt="" width="48" height="48">Weekpot</a>
    <nav aria-label="{L["pages_label"]}"><a href="{L["home"]}privacy.html">{L["privacy"]}</a><a href="{L["home"]}support.html">{L["support"]}</a><a href="{L["other_root"]}{file}" lang="{L["other_lang"]}" hreflang="{L["other_lang"]}">{L["other_name"]}</a></nav>
  </div>
  <div class="wrap foot-legal"><span>© 2026 Nikita Storchai</span><p>{L["credit"]}</p></div>
</footer>
<script src="{L["root"]}assets/land.js?v={stamp("assets/land.js")}"></script>
<script src="{L["root"]}assets/scenes.js?v={stamp("assets/scenes.js")}"></script>
<script src="{L["root"]}assets/site.js?v={stamp("assets/site.js")}"></script>
</body>
</html>
'''


def week_rows(L):
    out = []
    for i, d in enumerate(L["dishes"]):
        state = "is-cooked was-cooked" if i == 0 else ("is-open" if i == 1 else "is-later")
        meta = d["cooked"] if i == 0 else (d["open"] if i == 1 else d["later"])
        out.append(
            f'<li class="wrow {state}" data-i="{i}"><div class="in">'
            f'<span class="tick">{TICK}</span><span class="thumb {d["base"]}"></span>'
            f'<span class="txt"><span class="line"><span class="name">{d["name"]}</span></span>'
            f'<span class="line"><span class="meta" data-cooked="{d["cooked"]}" data-open="{d["open"]}" data-later="{d["later"]}">{meta}</span>'
            f'<span class="price">{d["price"]}</span></span></span></div>'
            f'<button class="cook" type="button" tabindex="{0 if i == 1 else -1}">{L["cooked_btn"]}</button></li>')
    return "".join(out)


def item(it, pressed=False, button=True):
    tag = "button" if button else "div"
    extra = f' type="button" aria-pressed="{"true" if pressed else "false"}" data-k="{it["k"]}"' if button else ""
    steps = f' data-steps="{html.escape(json.dumps(it["steps"], ensure_ascii=False))}"' if it.get("steps") else ""
    psteps = f' data-steps="{html.escape(json.dumps(it["psteps"], ensure_ascii=False))}"' if it.get("psteps") else ""
    return (f'<{tag} class="item"{extra}><span class="circle">{TICK}</span><span class="txt"><span class="name">{it["name"]}</span>'
            f'<span class="meta"{steps}>{it["meta"]}</span></span><span class="price"{psteps}>{it["price"]}</span></{tag}>')


def index(L):
    cart, mon = L["cart"], L["month"]
    phone = lambda who, av, cls: (
        f'<div class="phone" data-phone="{who}"><div class="phone-who"><i class="{cls}">{av}</i>{L["people"][who]}'
        f'<span class="count" data-count>{L["count"].format(1, len(L["items"]))}</span></div>'
        f'<div class="list" role="group" aria-label="{L["phone_label"].format(L["people"][who])}">'
        + "".join(item(it, it.get("ticked", False)) for it in L["items"]) + '</div></div>')
    chips = "".join(f'<span class="chip{" ticked" if c[4] else ""}" style="--i:{i};--r:{c[3]}deg;{c[1]};{c[2]}"><span class="circle">{TICK}</span>{c[0]}</span>'
                    for i, c in enumerate(L["chips"]))
    cats = "".join(f'<li>{mark(k)}<b>{n}</b><span class="sum">{s}</span><span class="track"><i style="--w:{w}%"></i></span></li>' for k, n, s, w in L["cats"])
    months = "".join(f'<span class="mo{" now" if j == 3 else ""}"><span class="bar" style="--h:{h}px"></span><span>{m}</span></span>' for j, (m, h) in enumerate(L["budget_months"]))
    faq = "".join(f'<details><summary>{q}<i aria-hidden="true"></i></summary><p>{a}</p></details>' for q, a in L["faq"])
    return head(L, "index") + f'''<main id="main">

<!-- ===== Hero: dusk over the house; the week floats in the sky and the evening follows the cooking ===== -->
<section class="hero" data-dark aria-labelledby="hero-h">
  <canvas class="land" data-land="hero" data-eve=".62" aria-hidden="true"></canvas>
  <div class="wrap hero-copy">
    <h1 id="hero-h" class="display" data-words>{words(L["h1"])}</h1>
    <p class="lead">{L["lead"]}</p>
    {plate(L, "hero")}
  </div>
  <div class="stage">
    <div class="float float-cart" aria-hidden="true"><div class="mock dusk mini">
      <div class="mini-head"><span>{cart["title"]}</span><span>{cart["sum"]}</span></div>
      <div class="mini-sub"><span>{cart["of"]}</span><span>{cart["rest"]}</span></div>{route(L)}</div></div>
    <div class="float float-week"><article class="mock dusk wcard" aria-labelledby="week-title" data-week data-n="1">
      <div class="wsky" aria-hidden="true"></div>
      <div class="wcard-head"><h2 class="wcard-title" id="week-title" data-title data-lasts="{L["lasts"]}" data-done="{L["all_cooked"]}">{L["lasts"]}</h2><span class="wcard-sum">{L["week_sum"]}</span>
        <button class="again" type="button" aria-label="{L["again_label"]}" tabindex="-1">{AGAIN}</button></div>
      <div class="wrows"><div class="wsky"><span class="wsun"></span><span class="wpanel" data-panel="above"></span><span class="wpanel" data-panel="below"></span></div>
        <ol aria-label="{L["week_label"]}">{week_rows(L)}</ol></div>
      {HILLS}
      <p class="sr" aria-live="polite" data-said></p>
    </article></div>
    <div class="float float-month" aria-hidden="true"><div class="mock dusk mini">
      <div class="m-name">{mon["name"]}</div><div class="m-sum">{mon["sum"]}</div>
      <div class="m-left">{mon["left"]}</div><div class="m-when">{mon["when"]}</div>{month(L)}</div></div>
  </div>
</section>

<!-- ===== Statement: why seven dishes and not a grid ===== -->
<section class="statement wrap">
  <p class="h2" data-words>{words(L["statement"])}</p>
  <div class="proof mock" aria-hidden="true"><span class="tick">{TICK}</span><span class="txt"><span class="name">{L["dishes"][2]["name"]}</span><span class="meta">{L["dishes"][2]["cooked"]}</span></span></div>
</section>

<!-- ===== Chapter: one week, two phones ===== -->
<section class="chapter" aria-labelledby="phones-h">
  <div class="pic" data-dark>
    <canvas class="land" data-land="phones" data-eve="1" aria-hidden="true"></canvas>
    <div class="pic-head"><h2 class="h2" id="phones-h">{L["ch1_h"]}</h2></div>
    <div class="paper" data-rise data-sync>
      <p class="paper-line">{L["ch1_line"]}</p>
      <div class="phones mock">{phone("a", L["people"]["a"][0], "av-a")}
        <svg class="link-arc" viewBox="0 0 180 90" preserveAspectRatio="none" aria-hidden="true"><path d="M4 80C40 6 140 6 176 80"/><circle r="5" cx="4" cy="80"/></svg>
        {phone("b", L["people"]["b"][0], "av-b")}</div>
    </div>
  </div>
  <div class="cols">
    <div class="col" data-rise><h3 class="h3">{L["ch1_c1_h"]}</h3>
      <div class="card mock from"><div class="list">{"".join(item(it, button=False) for it in L["from_items"])}</div></div></div>
    <div class="col" data-rise><h3 class="h3">{L["ch1_c2_h"]}</h3>
      <div class="card mock">{"".join(f'<div class="who-row"><i class="{c}">{n[0]}</i><b>{n}</b><span class="meta">{r}</span></div>' for n, r, c in L["who"])}<div class="who-row invite"><i>+</i><b>{L["invite"]}</b></div></div></div>
  </div>
</section>

<div class="gap"></div>

<!-- ===== Chapter: the month's food money ===== -->
<section class="chapter" aria-labelledby="money-h">
  <div class="pic" data-dark>
    <canvas class="land" data-land="money" data-eve="1.35" aria-hidden="true"></canvas>
    <div class="pic-head"><h2 class="h2" id="money-h">{L["ch2_h"]}</h2></div>
    <div class="paper" data-rise data-receipt>
      <p class="paper-line">{L["ch2_line"]}</p>
      <div class="receipt">
        <div><div class="slip-wrap mock dusk"><div class="slip">{slip()}<span class="scan"></span></div>{HILLS}<span class="flash"></span></div>
          <button class="shoot" type="button" data-label-again="{L["read_again"]}">{CAMERA}<span>{L["shoot"]}</span></button></div>
        <div class="check mock"><div class="check-head">{L["check_h"]}</div>
          <ol>{"".join(f'<li data-sum="{s}"><span class="nm">{n}<span class="meta">{q}</span></span><b>{p}</b></li>' for n, q, p, s in L["receipt"])}</ol>
          <div class="check-foot"><span>{L["total"]}</span><b data-total-foot>{money(L, sum(r[3] for r in L["receipt"]))}</b></div></div>
        <p class="sr" aria-live="polite" data-read data-said="{L["said_read"]}"></p>
      </div>
    </div>
  </div>
  <div class="cols even">
    <div class="col" data-rise><h3 class="h3">{L["ch2_c1_h"]}</h3>
      <div class="card mock budget"><div class="mini-head"><span>{L["budget_h"]}</span><span>{L["budget_v"]}</span></div>
        <div class="months" style="--b:{L["budget_px"]}px">{months}<span class="line"><span>{L["budget_mark"]}</span></span></div></div></div>
    <div class="col" data-rise><h3 class="h3">{L["ch2_c2_h"]}</h3>
      <div class="card mock"><ol class="cats">{cats}</ol></div></div>
  </div>
</section>

<!-- ===== Statement: private by design ===== -->
<section class="statement wrap">
  <p class="h2" data-words>{words(L["private"])}</p>
</section>

<!-- ===== Closing: the promise and the plate, the groceries ticking off round it ===== -->
<section class="closing" aria-labelledby="close-h">
  <div class="chips mock" aria-hidden="true">{chips}</div>
  <div class="wrap">
    <h2 class="display" id="close-h">{L["close_h"]}</h2>
    <p class="lead">{L["close_p"]}</p>
    {plate(L, "end")}
  </div>
</section>

<!-- ===== FAQ ===== -->
<section class="wrap faq" aria-labelledby="faq-h">
  <h2 class="h2" id="faq-h">{L["faq_h"]}</h2>
  <div>{faq}</div>
</section>
</main>
''' + foot(L, "index")


def doc(L, page):
    body = L[f"{page}_body"]
    return head(L, page) + f'''<main id="main">
<section class="doc-top" data-dark>
  <canvas class="land" data-land="doc" data-eve="1.15" aria-hidden="true"></canvas>
  <div class="wrap"><h1 class="display">{L[f"{page}_h"]}</h1></div>
</section>
<article class="doc">
{body}
</article>
</main>
''' + foot(L, page)


# the groceries round the closing promise: name, x, y, tilt, ticked once on view
CHIPS_EN = [("Potatoes", "left:8%", "top:20%", -4, True), ("Mince", "left:20%", "top:38%", 3, False), ("Rice", "left:6%", "top:56%", -2, True),
            ("Hake fillet", "left:18%", "top:74%", 4, False), ("Lentils", "right:8%", "top:18%", 3, True), ("Buckwheat", "right:19%", "top:36%", -3, False),
            ("Onions", "right:6%", "top:55%", 2, True), ("Eggs", "right:18%", "top:73%", -4, False), ("Carrots", "left:31%", "top:12%", 2, False),
            ("Cheese", "right:31%", "top:84%", -2, True)]

EN = dict(
    lang="en", locale="en_US", dir="", root="", home="", other_root="ru/", other_lang="ru", other_name="Русский",
    title_index="Weekpot: Meal Plan & Budget for iPhone", title_privacy="Privacy policy · Weekpot", title_support="Support · Weekpot",
    desc_index="Seven home-cooked dishes for the week, one grocery list on both your phones, and the month's food money read from your own receipts, right on your iPhone.",
    desc_privacy="Weekpot collects no data. Your household's week stays on your iPhone and in your own iCloud.",
    desc_support="Help with Weekpot: write to the developer.",
    og_alt="Weekpot: your food week, sorted.", skip="Skip to content", nav_label="Main", pages_label="Pages", lang_label="Language",
    privacy="Privacy", support="Support",
    badge_alt="Download on the App Store", out_small="Out", out_big="now", soon_small="For iPhone", soon_big="Coming to the App Store",
    credit="Apple, the Apple logo, App Store, iPhone and iCloud are trademarks of Apple Inc., registered in the U.S. and other countries.",
    h1="Your food week,<br>sorted.",
    lead="Seven home-cooked dishes, one grocery list on both your phones, and the food money read from your own receipts.",
    lasts="Lasts 9 days", all_cooked="All cooked.", week_sum="€43.17", cooked_btn="Cooked", again_label="Start the week again",
    week_label="Seven dishes in cooking order",
    said_cooked="{} cooked. Next: {}.", said_done="{} cooked. All cooked.",
    dishes=[
        dict(name="Chicken in soy sauce", base="meat", price="€12.31", cooked="cooked · 1 more day", open="with rice · 45 min · 3 meals", later="45 min · 3 meals"),
        dict(name="Potato bake", base="meat", price="€6.05", cooked="cooked · today", open="with mince · 60 min · 2 meals", later="60 min · 2 meals"),
        dict(name="Goulash", base="meat", price="€6.40", cooked="cooked · 1 more day", open="with rice · 70 min · 3 meals", later="70 min · 3 meals"),
        dict(name="Hake with buckwheat", base="fish", price="€8.30", cooked="cooked · 1 more day", open="in sour cream · 35 min · 3 meals", later="35 min · 3 meals"),
        dict(name="Lentil soup", base="veg", price="€3.19", cooked="cooked · 1 more day", open="with tomatoes · 35 min · 3 meals", later="35 min · 3 meals"),
        dict(name="Pasta bake", base="grain", price="€4.09", cooked="cooked · today", open="with cheese · 40 min · 2 meals", later="40 min · 2 meals"),
        dict(name="Lentil stew", base="veg", price="€2.83", cooked="cooked · today", open="with carrots · 30 min · 2 meals", later="30 min · 2 meals"),
    ],
    cart=dict(title="Cart", sum="€70.84", of="1 of 29 in the cart", rest="€15 for the rest"),
    route=["Veg", "Bread", "Meat", "Dairy", "Pantry", "Drinks"],
    month=dict(name="December", sum="€318", left="€92 left", when="lasts to the end of the month"),
    months=["Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov"], month_now_short="Dec", budget_line="budget €410",
    statement="No grid of fixed meals.<br>One pot often lasts two&nbsp;days.",
    ch1_h="One week,<br>two phones.",
    ch1_line="A tick in the shop shows on both phones.",
    people=dict(a="Anna", b="Max"), count="{} of {}", phone_label="{}'s list",
    items=[dict(k=0, name="Potatoes", meta="2 kg · potato bake", price="€1.98"), dict(k=1, name="Onions", meta="1 kg · goulash", price="€0.86"),
           dict(k=2, name="Cherry tomatoes", meta="250 g · pasta bake", price="€1.18", ticked=True), dict(k=3, name="Carrots", meta="900 g · lentil soup", price="€1.16"),
           dict(k=4, name="Garlic", meta="1 pack · lentil stew", price="€0.99")],
    ch1_c1_h="One shared list.", ch1_c1_p="Built from the week's dishes and shared by both of you.",
    from_items=[dict(name="Onions", meta="1 kg · potato bake, goulash, lentil stew", price="€0.86",
                     steps=["300 g · potato bake", "700 g · potato bake, goulash", "1 kg · potato bake, goulash, lentil stew"],
                     psteps=["€0.26", "€0.60", "€0.86"]),
                dict(name="Rice", meta="1 kg · chicken in soy sauce, goulash", price="€1.49",
                     steps=["500 g · chicken in soy sauce", "1 kg · chicken in soy sauce, goulash"], psteps=["€0.75", "€1.49"])],
    ch1_c2_h="Only who you invite.", ch1_c2_p="The week lives in your own iCloud and is shared only with the person you invite.",
    who=[("Anna", "owner", "av-a"), ("Max", "in the family", "av-b")], invite="Invite",
    ch2_h="The month's<br>food money.",
    ch2_line="Weekpot reads a receipt photo on your iPhone.",
    shoot="Photograph a receipt", read_again="Read it again", check_h="Check the receipt", total="Total", said_read="Receipt read: 5 items, total {}.",
    receipt=[("Chicken fillet", "2 × 650 g", "€12.28", 12.28), ("Milk", "2 × 1 L", "€2.74", 2.74), ("Hake fillet", "1 kg", "€6.13", 6.13),
             ("Bananas", "1 kg", "€1.45", 1.45), ("Turkey mince", "400 g", "€2.89", 2.89)],
    total_fmt="€{}", decimal=".",
    ch2_c1_h="A budget that learns.", ch2_c1_p="The month's budget is learned from your receipts, so it follows what your home really spends.",
    budget_h="Budget", budget_v="€410 a month", budget_mark="€410", budget_px=94,
    budget_months=[("Sep", 92), ("Oct", 102), ("Nov", 88), ("Dec", 70)],
    ch2_c2_h="Where it went.", ch2_c2_p="Spending by category, so the biggest share is clear at a glance.",
    cats=[("meat", "Meat and fish", "€96.40", 100), ("sweets", "Sweets and snacks", "€58.10", 60), ("produce", "Fruit and veg", "€54.30", 56),
          ("dairy", "Dairy and eggs", "€49.80", 52), ("ready", "Ready meals and frozen", "€28.20", 29)],
    private="No account, no ads,<br>no tracking, no&nbsp;AI&nbsp;service.",
    close_h="Cook at home.", close_p="Shop from one list, and know where the food money goes.",
    chips=CHIPS_EN,
    faq_h="Good to know.",
    faq=[("Is there an account to make?", "No. There is nothing to sign up for: Weekpot keeps your week in your own iCloud."),
         ("Breakfast, lunch or dinner?", "Any dish works for any of them. There is no grid of fixed meals: one pot often lasts two days."),
         ("Does it plan sweets?", "No. Weekpot does not plan or suggest them. Want some? Buy them."),
         ("What are the drawings?", "The week and the month are shown as hand-drawn, animated scenes. The hills on this page come from the app: tap them."),
         ("What is the camera for?", "Only for photos of receipts. They are read on your iPhone with Apple's on-device text recognition; Weekpot keeps what it read, the items and their sums, not the photo.")],
    privacy_h="Privacy policy.", support_h="Support.",
)

EN["privacy_body"] = f'''<p class="when">Effective 22 December 2026</p>
<div class="short">Weekpot collects no data. There is no account, no ads, no analytics and no tracking. Your household's week stays on your iPhone and in your own iCloud.</div>
<h2>Who makes Weekpot</h2>
<p>Weekpot is made by Nikita Storchai, an individual developer. Questions about this policy: <a href="mailto:{MAIL}">{MAIL}</a>.</p>
<h2>What the developer collects</h2>
<p>Nothing. The developer does not receive your dishes, your list, your receipts, your budget or anything else you enter, and cannot see them.</p>
<h2>Where your data lives</h2>
<p>Everything you enter is kept on your iPhone and in your own iCloud account, with Apple's CloudKit:</p>
<ul><li>your household is stored in your private iCloud database;</li>
<li>when you invite someone, the shared household is kept in iCloud's shared database, which only the people in it can open.</li></ul>
<p>That storage is covered by Apple's iCloud terms and privacy policy. Deleting the app removes its data from that iPhone; what is in your iCloud can be deleted in the Settings app, under your name, iCloud.</p>
<h2>The camera</h2>
<p>Weekpot uses the camera only to photograph receipts. The text is read on your iPhone with Apple's on-device text recognition. Weekpot keeps what it read, the items and their sums, and does not keep or send the photo.</p>
<h2>No analytics, no third parties</h2>
<p>Weekpot contains no analytics, advertising or tracking, and no third-party SDKs. It uses no AI service.</p>
<h2>Children</h2>
<p>Weekpot is not directed at children and collects no data from anyone.</p>
<h2>Changes</h2>
<p>If this policy changes, the new version is published on this page with a new date.</p>'''

EN["support_body"] = f'''<div class="mailbox"><b>{MAIL}</b><a class="button" href="mailto:{MAIL}?subject=Weekpot">Write an email</a></div>
<p>Questions, ideas or something that does not work: write, and I will answer. A screenshot helps.</p>
<h2>Sharing the week</h2>
<p>In Settings, open Sharing and invite the other person. Both of you need to be signed in to iCloud. If an invite does not open, check the iCloud sign-in in the Settings app and open the link again.</p>
<h2>Reading a receipt</h2>
<p>On Summary, tap Add a purchase and photograph the receipt. Check the items before you save: a long or creased receipt may need a fix.</p>
<h2>Your data</h2>
<p>Weekpot has no account and collects nothing: your week stays on your iPhone and in your own iCloud. The details are in the <a href="privacy.html">privacy policy</a>.</p>'''

RU = dict(
    lang="ru", locale="ru_RU", dir="ru/", root="../", home="", other_root="../", other_lang="en", other_name="English",
    title_index="Weekpot: меню на неделю и бюджет для iPhone", title_privacy="Конфиденциальность · Weekpot", title_support="Поддержка · Weekpot",
    desc_index="Семь домашних блюд на неделю, один список покупок на двух телефонах и деньги на еду за месяц по твоим же чекам, прямо на iPhone.",
    desc_privacy="Weekpot не собирает данные. Неделя твоей семьи остаётся на iPhone и в твоём собственном iCloud.",
    desc_support="Помощь с Weekpot: напиши разработчику.",
    og_alt="Weekpot: неделя еды уже собрана.", skip="К содержимому", nav_label="Главное", pages_label="Страницы", lang_label="Язык",
    privacy="Конфиденциальность", support="Поддержка",
    badge_alt="Download on the App Store", out_small="Уже", out_big="в App Store", soon_small="Для iPhone", soon_big="Скоро в App Store",
    credit="Apple, логотип Apple, App Store, iPhone и iCloud являются товарными знаками Apple Inc., зарегистрированными в США и других странах.",
    h1="Неделя еды<br>уже собрана.",
    lead="Семь домашних блюд, один список покупок на двух телефонах и деньги на еду по твоим же чекам.",
    lasts="Хватит на 9 дней", all_cooked="Всё приготовлено.", week_sum="43,17 €", cooked_btn="Приготовлено", again_label="Начать неделю заново",
    week_label="Семь блюд в порядке готовки",
    said_cooked="{}: готово. Дальше: {}.", said_done="{}: готово. Всё приготовлено.",
    dishes=[
        dict(name="Курица в соевом соусе", base="meat", price="12,31 €", cooked="готово · ещё 1 день", open="с рисом · 45 мин · 3 приёма", later="45 мин · 3 приёма"),
        dict(name="Картофельная запеканка", base="meat", price="6,05 €", cooked="готово · на сегодня", open="с фаршем · 60 мин · 2 приёма", later="60 мин · 2 приёма"),
        dict(name="Гуляш", base="meat", price="6,40 €", cooked="готово · ещё 1 день", open="с рисом · 70 мин · 3 приёма", later="70 мин · 3 приёма"),
        dict(name="Хек с гречкой", base="fish", price="8,30 €", cooked="готово · ещё 1 день", open="в сметане · 35 мин · 3 приёма", later="35 мин · 3 приёма"),
        dict(name="Чечевичный суп", base="veg", price="3,19 €", cooked="готово · ещё 1 день", open="с томатами · 35 мин · 3 приёма", later="35 мин · 3 приёма"),
        dict(name="Макароны с сыром", base="grain", price="4,09 €", cooked="готово · на сегодня", open="запечённые · 40 мин · 2 приёма", later="40 мин · 2 приёма"),
        dict(name="Рагу из чечевицы", base="veg", price="2,83 €", cooked="готово · на сегодня", open="с морковью · 30 мин · 2 приёма", later="30 мин · 2 приёма"),
    ],
    cart=dict(title="Корзина", sum="70,84 €", of="1 из 29 в корзине", rest="15 € на остальное"),
    route=["Овощи", "Хлеб", "Мясо", "Молочное", "Бакалея", "Напитки"],
    month=dict(name="Декабрь", sum="318 €", left="Осталось 92 €", when="хватит до конца месяца"),
    months=["мар", "апр", "май", "июн", "июл", "авг", "сен", "окт", "ноя"], month_now_short="дек", budget_line="бюджет 410 €",
    statement="Без сетки «завтрак, обед, ужин».<br>Кастрюли часто хватает на два&nbsp;дня.",
    ch1_h="Одна неделя<br>на два телефона.",
    ch1_line="Отметка в магазине видна на обоих телефонах.",
    people=dict(a="Аня", b="Макс"), count="{} из {}", phone_label="Список: {}",
    items=[dict(k=0, name="Картофель", meta="2 кг · запеканка", price="1,98 €"), dict(k=1, name="Лук", meta="1 кг · гуляш", price="0,86 €"),
           dict(k=2, name="Помидоры черри", meta="250 г · макароны", price="1,18 €", ticked=True), dict(k=3, name="Морковь", meta="900 г · суп", price="1,16 €"),
           dict(k=4, name="Чеснок", meta="1 уп. · рагу", price="0,99 €")],
    ch1_c1_h="Один список.", ch1_c1_p="Собран из блюд недели и общий на двоих.",
    from_items=[dict(name="Лук", meta="1 кг · запеканка, гуляш, рагу", price="0,86 €",
                     steps=["300 г · запеканка", "700 г · запеканка, гуляш", "1 кг · запеканка, гуляш, рагу"],
                     psteps=["0,26 €", "0,60 €", "0,86 €"]),
                dict(name="Рис", meta="1 кг · курица в соевом соусе, гуляш", price="1,49 €",
                     steps=["500 г · курица в соевом соусе", "1 кг · курица в соевом соусе, гуляш"], psteps=["0,75 €", "1,49 €"])],
    ch1_c2_h="Только для своих.", ch1_c2_p="Неделя живёт в твоём собственном iCloud, и её видит только тот, кого ты пригласишь.",
    who=[("Аня", "владелец", "av-a"), ("Макс", "в семье", "av-b")], invite="Пригласить",
    ch2_h="Деньги на еду<br>за месяц.",
    ch2_line="Weekpot читает фото чека прямо на iPhone.",
    shoot="Сфотографировать чек", read_again="Прочитать ещё раз", check_h="Проверь чек", total="Итого", said_read="Чек прочитан: 5 покупок, итого {}.",
    receipt=[("Куриное филе", "2 × 650 г", "12,28 €", 12.28), ("Молоко", "2 × 1 л", "2,74 €", 2.74), ("Филе хека", "1 кг", "6,13 €", 6.13),
             ("Бананы", "1 кг", "1,45 €", 1.45), ("Фарш индейки", "400 г", "2,89 €", 2.89)],
    total_fmt="{} €", decimal=",",
    ch2_c1_h="Бюджет по чекам.", ch2_c1_p="Бюджет на месяц складывается из твоих же чеков, поэтому он про то, сколько дома тратят на самом деле.",
    budget_h="Бюджет", budget_v="410 € в месяц", budget_mark="410 €", budget_px=94,
    budget_months=[("сен", 92), ("окт", 102), ("ноя", 88), ("дек", 70)],
    ch2_c2_h="Куда ушло.", ch2_c2_p="Траты по категориям: сразу видно, на что уходит больше всего.",
    cats=[("meat", "Мясо и рыба", "96,40 €", 100), ("sweets", "Сладкое и снеки", "58,10 €", 60), ("produce", "Овощи и фрукты", "54,30 €", 56),
          ("dairy", "Молочное и яйца", "49,80 €", 52), ("ready", "Готовое и заморозка", "28,20 €", 29)],
    private="Без аккаунта и рекламы,<br>без слежки и ИИ-сервисов.",
    close_h="Готовь дома.", close_p="Покупай по одному списку и знай, куда уходят деньги на еду.",
    chips=[(n,) + c[1:] for n, c in zip(["Картофель", "Фарш", "Рис", "Филе хека", "Чечевица", "Гречка", "Лук", "Яйца", "Морковь", "Сыр"], CHIPS_EN)],
    faq_h="Полезно знать.",
    faq=[("Нужен ли аккаунт?", "Нет. Регистрироваться негде: Weekpot хранит неделю в твоём собственном iCloud."),
         ("Завтрак, обед или ужин?", "Любое блюдо годится в любое время. Сетки приёмов пищи нет: одной кастрюли часто хватает на два дня."),
         ("А сладкое?", "Weekpot не планирует и не предлагает сладости. Захочется? Купи."),
         ("Что за рисунки?", "Неделя и месяц показаны рисованными живыми сценами. Холмы на этой странице взяты из приложения: нажми на них."),
         ("Зачем приложению камера?", "Только чтобы фотографировать чеки. Они распознаются на самом iPhone встроенным распознаванием текста Apple; Weekpot сохраняет прочитанное, покупки и их суммы, а не само фото.")],
    privacy_h="Конфиденциальность.", support_h="Поддержка.",
)

RU["privacy_body"] = f'''<p class="when">Действует с 22 декабря 2026 года</p>
<div class="short">Weekpot не собирает данные. Нет аккаунта, рекламы, аналитики и слежки. Неделя твоей семьи остаётся на iPhone и в твоём собственном iCloud.</div>
<h2>Кто делает Weekpot</h2>
<p>Weekpot делает Никита Сторчай, независимый разработчик. Вопросы об этой политике: <a href="mailto:{MAIL}">{MAIL}</a>.</p>
<h2>Что получает разработчик</h2>
<p>Ничего. Разработчик не получает твои блюда, список, чеки, бюджет и всё остальное, что ты вводишь, и не может их увидеть.</p>
<h2>Где хранятся данные</h2>
<p>Всё, что ты вводишь, хранится на iPhone и в твоём собственном iCloud, через Apple CloudKit:</p>
<ul><li>данные семьи хранятся в твоей личной базе iCloud;</li>
<li>когда ты кого-то приглашаешь, общая семья хранится в общей базе iCloud, которую могут открыть только её участники.</li></ul>
<p>На это хранилище распространяются условия и политика конфиденциальности iCloud от Apple. Если удалить приложение, его данные исчезнут с этого iPhone; то, что лежит в iCloud, можно удалить в приложении «Настройки», в разделе с твоим именем, iCloud.</p>
<h2>Камера</h2>
<p>Weekpot использует камеру только чтобы фотографировать чеки. Текст распознаётся на самом iPhone встроенным распознаванием текста Apple. Weekpot сохраняет прочитанное, покупки и их суммы, а само фото не хранит и никуда не отправляет.</p>
<h2>Без аналитики и сторонних сервисов</h2>
<p>В Weekpot нет аналитики, рекламы, слежки и сторонних SDK. Приложение не использует ИИ-сервисы.</p>
<h2>Дети</h2>
<p>Weekpot не предназначен для детей и ни у кого не собирает данные.</p>
<h2>Изменения</h2>
<p>Если политика изменится, новая версия появится на этой странице с новой датой.</p>'''

RU["support_body"] = f'''<div class="mailbox"><b>{MAIL}</b><a class="button" href="mailto:{MAIL}?subject=Weekpot">Написать письмо</a></div>
<p>Вопрос, идея или что-то не работает: напиши, я отвечу. Скриншот очень помогает.</p>
<h2>Общая неделя</h2>
<p>В Настройках открой «Общий доступ» и пригласи второго человека. Оба должны войти в iCloud. Если приглашение не открывается, проверь вход в iCloud в приложении «Настройки» и открой ссылку ещё раз.</p>
<h2>Чтение чека</h2>
<p>В Итогах нажми «Добавить покупку» и сфотографируй чек. Проверь покупки перед сохранением: длинный или мятый чек иногда нужно поправить.</p>
<h2>Твои данные</h2>
<p>В Weekpot нет аккаунта, и он ничего не собирает: неделя остаётся на iPhone и в твоём собственном iCloud. Подробнее в <a href="privacy.html">политике конфиденциальности</a>.</p>'''


RAW = {"said_cooked", "said_done", "total_fmt", "decimal", "count", "lang", "locale", "dir", "root", "home", "other_root", "other_lang", "steps", "psteps"}


def glue(v):
    if isinstance(v, str):
        return re.sub(r'(?<![^\s>«(])([АВИКСУОЯавиксуоя]) ', r'\1&nbsp;', v)
    if isinstance(v, list):
        return [glue(x) for x in v]
    if isinstance(v, tuple):
        return tuple(glue(x) for x in v)
    if isinstance(v, dict):
        return {k: (x if k in RAW else glue(x)) for k, x in v.items()}
    return v


RU = glue(RU)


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


def data_script(L):
    d = dict(said_cooked=L["said_cooked"], said_done=L["said_done"], total_fmt=L["total_fmt"], decimal=L["decimal"], count=L["count"])
    return f'<script type="application/json" id="weekpot-data">{json.dumps(d, ensure_ascii=False)}</script>\n'


def main():
    for L in (EN, RU):
        out = ROOT / L["dir"]
        out.mkdir(exist_ok=True)
        page = index(L).replace("</main>\n", "</main>\n" + data_script(L), 1)
        (out / "index.html").write_text(page)
        (out / "privacy.html").write_text(doc(L, "privacy"))
        (out / "support.html").write_text(doc(L, "support"))
    print("built", [str(p.relative_to(ROOT)) for p in sorted(ROOT.glob("**/*.html")) if "drafts" not in p.parts])


if __name__ == "__main__":
    main()
