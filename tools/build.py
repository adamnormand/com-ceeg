# -*- coding: utf-8 -*-
"""Generate the static CEEG site into OUT from content.py."""
import os, sys, json, html, datetime, shutil, struct
sys.path.insert(0, os.path.dirname(__file__))
from content import *

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import zoneinfo
TODAY = (datetime.date.fromisoformat(os.environ["CEEG_TODAY"]) if os.environ.get("CEEG_TODAY")
         else datetime.datetime.now(zoneinfo.ZoneInfo("America/Toronto")).date())
SITE = "https://" + open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "CNAME")).read().strip()
SITEMAP = []  # pages à indexer
ACTIVE_PROGRAMMES = [p for p in PROGRAMMES if p["slug"] not in ARCHIVED_PROGRAMMES]
SRC = "https://ceegim.com/wp-content/uploads/"
MANIFEST = {}

MOIS = ["janvier","février","mars","avril","mai","juin","juillet","août","septembre","octobre","novembre","décembre"]

def img(path):
    """Register an upload and return its site-root-relative local path."""
    if not path: return ""
    if path.startswith("http") or path.startswith("assets/"): return path
    ym = "-".join(path.split("/")[:2])
    local = "assets/img/" + ym + "-" + path.split("/")[-1]
    MANIFEST[SRC + path] = local
    return local

def esc(s): return html.escape(s, quote=True)

def fdate(d):
    d = datetime.date.fromisoformat(d[:10])
    return f"{d.day} {MOIS[d.month-1]} {d.year}"

def ftime(t): return t[11:16].replace(":", " h ") if t[11:16] != "00:00" else ""

# « Nos activités » regroupe Nouvelles et Programmes dans un seul onglet (menu déroulant)
NAV = [("Accueil",""),("À propos","a-propos/"),("Nos activités","activites/"),
       ("Événements","evenements/"),("Partenaires","partenaires/"),("Studio fond vert","studio-fond-vert/"),("Nous joindre","nous-joindre/")]
if not SHOW_STUDIO: NAV = [n for n in NAV if n[1] != "studio-fond-vert/"]

ICONS = {
 "Facebook": '<path d="M14 8h3V4h-3c-2.8 0-4 1.7-4 4.2V10H7v4h3v8h4v-8h3l1-4h-4V8.5c0-.4.2-.5.5-.5z"/>',
 "Instagram": '<path d="M12 7a5 5 0 1 0 0 10 5 5 0 0 0 0-10zm0 8a3 3 0 1 1 0-6 3 3 0 0 1 0 6zm5.2-8.4a1.2 1.2 0 1 1-2.4 0 1.2 1.2 0 0 1 2.4 0zM12 3c-2.4 0-2.7 0-3.7.1C5.4 3.2 3.2 5.4 3.1 8.3 3 9.3 3 9.6 3 12s0 2.7.1 3.7c.1 2.9 2.3 5.1 5.2 5.2 1 .1 1.3.1 3.7.1s2.7 0 3.7-.1c2.9-.1 5.1-2.3 5.2-5.2.1-1 .1-1.3.1-3.7s0-2.7-.1-3.7c-.1-2.9-2.3-5.1-5.2-5.2C14.7 3 14.4 3 12 3zm0 1.8c2.4 0 2.6 0 3.6.1 2 .1 3.4 1.5 3.5 3.5.1.9.1 1.2.1 3.6s0 2.7-.1 3.6c-.1 2-1.5 3.4-3.5 3.5-.9.1-1.2.1-3.6.1s-2.7 0-3.6-.1c-2-.1-3.4-1.5-3.5-3.5-.1-.9-.1-1.2-.1-3.6s0-2.7.1-3.6c.1-2 1.5-3.4 3.5-3.5.9-.1 1.2-.1 3.6-.1z"/>',
 "LinkedIn": '<path d="M5 3a2 2 0 1 0 0 4 2 2 0 0 0 0-4zM3 9h4v12H3zm6 0h3.8v1.7c.6-1 1.9-2 3.9-2 4 0 4.3 2.6 4.3 6V21h-4v-5.6c0-1.4 0-3.1-1.9-3.1s-2.2 1.5-2.2 3V21H9z"/>',
}

def short(t, n=160):
    t = " ".join(html.unescape(__import__("re").sub(r"<[^>]+>", "", t)).split())
    return t if len(t) <= n else t[:n-1].rsplit(" ", 1)[0] + "…"

def page(path, title, body, desc="", active="", og="", noindex=False, jsonld=""):
    depth = path.count("/")
    r = "../" * depth  # relative root
    nav = []
    for label, href in NAV:
        cls = ' class="active"' if href == active else ""
        if href == "activites/":
            sub = (f'<li><a href="{r}activites/#programmes">Nos programmes</a></li>'
                   f'<li><a href="{r}activites/#nouvelles">Nouvelles</a></li><li class="sep" role="separator"></li>'
                   + "".join(f'<li><a href="{r}programmes/{p["slug"]}/">{esc(p["title"])}</a></li>' for p in ACTIVE_PROGRAMMES))
            nav.append(f'<li class="has-sub"><a href="{r}{href}"{cls}>{label}</a><ul class="sub">{sub}</ul></li>')
        else:
            nav.append(f'<li><a href="{r}{href}"{cls}>{label}</a></li>')
    icons = "".join(f'<a href="{u}" rel="noopener" aria-label="{n}"><svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor" aria-hidden="true">{ICONS[n]}</svg></a>' for n, u in SOCIAL.items())
    social = "".join(f'<a href="{u}" rel="noopener">{n}</a>' for n, u in SOCIAL.items())
    full_title = f"{title} – Club Entrepreneur Étudiant Gaspé" if title != "Accueil" else "Club Entrepreneur Étudiant Gaspé"
    doc = f"""<!DOCTYPE html>
<html lang="fr-CA">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(short(desc or FOOTER_TEXT))}">
{'<meta name="robots" content="noindex">' if noindex else f'<link rel="canonical" href="{SITE}/{path}">'}
<meta property="og:type" content="website"><meta property="og:site_name" content="Club Entrepreneur Étudiant Gaspé"><meta property="og:locale" content="fr_CA">
<meta property="og:title" content="{esc(full_title)}">
<meta property="og:description" content="{esc(short(desc or FOOTER_TEXT))}">
<meta property="og:url" content="{SITE}/{path}">
<meta property="og:image" content="{SITE}/{og or 'assets/img/hero-etudiants.jpg'}">
<meta name="twitter:card" content="summary_large_image">
{jsonld}
<link rel="icon" href="{r}favicon.ico" sizes="any"><link rel="icon" href="{r}favicon-32.png" type="image/png" sizes="32x32"><link rel="icon" href="{r}favicon-192.png" type="image/png" sizes="192x192"><link rel="apple-touch-icon" href="{r}apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=League+Spartan:wght@800&family=Poppins:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{r}assets/site.css?v=20261130o">
</head>
<body>
<header class="navbar">
 <div class="nb-in">
  <a class="brand" href="{r}"><img src="{r}assets/img/logo-trim.png" alt="Club Entrepreneur Étudiant Gaspé" width="136" height="44"></a>
  <button class="menu-toggle" aria-expanded="false" aria-controls="nav">Menu</button>
  <nav id="nav"><ul class="menu">{''.join(nav)}<li><details class="network"><summary>Réseau CEEGIM</summary><ul class="sub">{''.join(f'<li><a href="{u if u.startswith("http") else r}">{esc(n)}</a></li>' for n, u in NETWORK)}</ul></details></li></ul>
  <p class="tb-social">{icons}</p></nav>
 </div>
</header>
<main>
{body.replace("url('assets/", f"url('{r}assets/").replace('src="assets/', f'src="{r}assets/').replace('href="assets/', f'href="{r}assets/').replace('href="/', f'href="{r}')}
</main>
<footer class="site-footer">
 <div class="wrap cols">
  <div><img class="flogo" src="{r}assets/img/logo-trim.png" alt="" width="160" height="52"><p>{FOOTER_TEXT}</p></div>
  <div><h3>Nous joindre</h3><p>{ADDRESS}<br><a href="tel:+15142223064">{PHONE}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></p></div>
  <div><h3>@ceegim</h3><p class="social">{social}</p></div>
 </div>
 <div class="wrap legal"><span>© {TODAY.year} Club Entrepreneur Étudiant Gaspé</span><a href="{r}privacy-policy/">Politique de confidentialité</a></div>
</footer>
<script src="{r}assets/site.js?v=20261130g"></script>
</body>
</html>
"""
    if not noindex: SITEMAP.append(path)
    dest = os.path.join(OUT, path, "index.html") if path else os.path.join(OUT, "index.html")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w", encoding="utf-8") as f: f.write(doc)

def redirect(path, target_from_root, keep_hash=False):
    depth = path.count("/")
    t = "../" * depth + target_from_root
    js = ""
    if keep_hash:  # an old link with #fragment keeps it; otherwise the target's own fragment
        base, _, frag = t.partition("#")
        js = f'<script>location.replace("{base}"+(location.hash||"{"#" + frag if frag else ""}"))</script>'
    dest = os.path.join(OUT, path, "index.html"); os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w", encoding="utf-8") as f:
        f.write(f'<!DOCTYPE html><html lang="fr-CA"><head><meta charset="utf-8"><title>Redirection</title>'
                f'<meta name="robots" content="noindex">{js}<meta http-equiv="refresh" content="0; url={t}">'
                f'<link rel="canonical" href="{t}"></head><body><p><a href="{t}">Continuer</a></p></body></html>')

def hero(title, sub="", image="", pos=""):
    bg = f' style="--hero:url(\'{img(image)}\'){f";--hero-pos:{pos}" if pos else ""}"' if image else ""
    cls = "page-hero has-img" if image else "page-hero"
    return f'<section class="{cls}"{bg}><div class="wrap"><p class="ph-kicker">Club Entrepreneur Étudiant Gaspé</p><h1>{esc(title)}</h1>{f"<p>{sub}</p>" if sub else ""}</div></section>'

# Banner photos for programme pages (photos, not posters, so the heading stays readable)
PROG_BANNER = {"pex":"2026/08/20241121_111507.jpg","festif":"2024/04/20231104_205707-min-scaled.jpg",
 "cantine":"2024/04/20231103_150215-min-scaled.jpg","boutique":"2024/04/20231103_145936-min-scaled.jpg",
 "pef":"2026/08/20241119_134500.jpg","pdp":"2024/04/20231104_081107-min-scaled.jpg",
 "simulations":"2024/04/20231104_183218-min-scaled.jpg","clq":"assets/img/clq-2026-acee.jpg"}  # CLQ 2026, official ACEE backdrop

POSTS_BY = {p[0]: p for p in POSTS}

def post_card(slug):
    s, d, t, feat, body, extra = POSTS_BY[slug]
    im = f'<img src="{img(feat)}" alt="" loading="lazy">' if feat else '<div class="ph"></div>'
    return (f'<a class="card" href="/activites/#{s}">{im}<div class="card-body"><time>{fdate(d)}</time>'
            f'<h3>{esc(t)}</h3></div></a>')

def ev_when(e):
    s, start, end, allday = e[0], e[1], e[2], e[3]
    if allday:
        return fdate(start) if start[:10] == end[:10] else f"{fdate(start)} au {fdate(end)}"
    t = ftime(start)
    return f"{fdate(start)}{' à ' + t if t else ''}"

def ev_row(e, full=True):
    s, start, end, allday, title, venue, cost, url, image, desc = e
    meta = " · ".join(x for x in [ev_when(e), venue, cost] if x)
    link = f'<p><a class="btn small" href="{url}" rel="noopener">{"Billets" if "zeffy" in url else "Détails"}</a></p>' if url and full else ""
    anchor = s + "-" + start[:10]
    return (f'<article class="event" id="{anchor}">'
            + (f'<a href="{img(image)}" target="_blank" rel="noopener" aria-label="Voir l’affiche : {esc(title)}"><img src="{img(image)}" alt="" loading="lazy"></a>' if image else '<div></div>') +
            f'<div><h3>{esc(title)}</h3><p class="meta">{esc(meta)}</p>{desc if full else ""}{link}</div></article>')

def gallery(items):
    if not items: return ""
    return '<div class="gallery">' + "".join(f'<a href="{img(i)}"><img src="{img(i)}" alt="" loading="lazy"></a>' for i in items) + "</div>"

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def sponsor_src(slug):
    return f"assets/img/partenaires/sur-bleu/{slug}.png"

def png_size(src):
    with open(os.path.join(ROOT, src), "rb") as f:
        return struct.unpack(">II", f.read(24)[16:24])  # PNG IHDR

def logo_h(src, area=8000, hmax=80, wmax=190):
    """Height (px) giving every logo about the same visual area in the sponsor strip."""
    w, h = png_size(src)
    r = w / h
    return round(min(hmax, (area / r) ** 0.5, wmax / r))

def logos(items):
    """items: image paths, or (path, name) tuples so the name becomes the alt text."""
    def one(i):
        src, alt = i if isinstance(i, tuple) else (i, "Partenaire")
        return f'<img src="{img(src)}" alt="{esc(alt)}" loading="lazy">'
    return '<div class="logos">' + "".join(one(i) for i in items) + "</div>"

def mail_p(m):
    """Courriel cliquable; peut passer à la ligne juste avant le @."""
    return '<p><a href="mailto:' + m + '">' + m.replace("@", "<wbr>@") + '</a></p>'

# ------------------------------------------------------------------ build
def build():
    if os.path.isdir(OUT):
        for name in os.listdir(OUT):
            if name in (".git", "assets", ".github", "README.md", "CNAME", ".nojekyll", "favicon.ico", "favicon-32.png", "favicon-192.png", "apple-touch-icon.png", "tools", ".gitignore"): continue
            p = os.path.join(OUT, name)
            shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)

    upcoming = sorted([e for e in EVENTS if e[2][:10] >= TODAY.isoformat()], key=lambda e: e[1])
    past = sorted([e for e in EVENTS if e[2][:10] < TODAY.isoformat()], key=lambda e: e[1], reverse=True)

    # --- accueil
    slides = ""
    for k, e in enumerate(upcoming[:3]):
        _s, _st, _en, _ad, title, venue, cost, url, image, desc = e
        meta = " · ".join(x for x in [venue, cost] if x)
        meta_html = f'<p class="meta">{esc(meta)}</p>' if meta else ""
        btn = f'<a class="btn" href="{url}" rel="noopener">{"Billets" if "zeffy" in url else "Détails"}</a>' if url else ""
        pic = f'<img src="{img(image)}" alt="Affiche : {esc(title)}">' if image else "<div></div>"
        slides += f'<article class="slide{" on" if k == 0 else ""}" data-end="{_en[:10]}">{pic}<div><span class="date">{ev_when(e)}</span><h3>{esc(title)}</h3>{meta_html}<div class="d">{desc}</div>{btn}</div></article>'
    nxt_html = (f'<section class="events-rot" id="prochains" aria-label="Prochains événements"><div class="wrap">'
                f'<div class="ev-head"><h2 class="big">Prochains<br><em>événements</em></h2><div class="dots" id="dots" role="group" aria-label="Choisir un événement"></div></div>'
                f'<div class="stage" id="stage" aria-live="polite">{slides}</div><div class="progress" aria-hidden="true"><i id="prog"></i></div></div></section>') if slides else ""
    # pas de loading="lazy" ici : Safari (iPhone) laissait des logos vides ou coupés dans la bande en mouvement
    def strip_img(s, alt):
        src = sponsor_src(s); h = logo_h(src); w, ih = png_size(src)
        return f'<img src="{src}" alt="{alt}" width="{round(h * w / ih)}" height="{h}" style="--h:{h}px" decoding="async">'
    track1 = "".join(strip_img(s, esc(n)) for s, n in SPONSORS)
    track2 = "".join(strip_img(s, "") for s, n in SPONSORS)
    sponsors_html = (f'<section class="sponsors" aria-label="Nos commanditaires"><h2>Nos commanditaires</h2>'
                     f'<div class="marquee"><div class="track">{track1}</div><div class="track" aria-hidden="true">{track2}</div></div></section>')
    # nouvelles de l'accueil : « Prochainement » (événement à venir) puis « Récemment »
    post_when = lambda p: POST_EVENT_DATE.get(p[0], p[1])
    recent = [p for p in POSTS if p[1] >= "2026"]
    soon = sorted([p for p in recent if post_when(p) >= TODAY.isoformat()], key=post_when)[:3]
    lately = sorted([p for p in recent if post_when(p) < TODAY.isoformat()], key=post_when, reverse=True)[:3]
    news_html = "".join(f'<h3 class="year">{h}</h3><div class="cards">{"".join(post_card(p[0]) for p in ps)}</div>'
                        for h, ps in (("Prochainement", soon), ("Récemment", lately)) if ps)
    progs = "".join(f'<a class="card" href="/programmes/{p["slug"]}/"><img src="{img(p["card"])}" alt="" loading="lazy"><div class="card-body"><h3>{esc(p["title"])}</h3><p>{PROGRAMME_BLURB[p["slug"]]}</p></div></a>' for p in ACTIVE_PROGRAMMES)
    body = f'''<section class="home-hero"><div class="hero-in">
 <p class="kicker">Club Entrepreneur Étudiant Gaspé</p>
 <h1><span>Entreprendre</span><span class="o">pour la</span><span class="a">Gaspésie.</span></h1>
 <p class="sub-t">Fier membre du réseau de l’Association des clubs d’entrepreneurs étudiants du Québec.</p>
 <div class="cta"><a class="btn" href="#prochains">Prochains événements</a><a class="btn ghost" href="/a-propos/">Qui sommes-nous ?</a></div>
</div><span class="scroll" aria-hidden="true"></span></section>
{sponsors_html}
{nxt_html}
<section class="rv"><div class="wrap"><h2 class="big">Nouvelles</h2><p class="lead">Le Club Entrepreneur Étudiant de Gaspé vous invite à découvrir ses dernières actualités.</p>
{news_html}<p><a class="btn" href="/activites/#nouvelles">Toutes les nouvelles</a></p></div></section>
<section class="alt feature rv"><div class="wrap split">
 <div class="txt"><p class="eyebrow">01 · Le club</p><h2 class="big">Qui <span class="nw">sommes-nous&nbsp;?</span></h2>{"".join(f"<p>{x}</p>" for x in HOME_WHO)}<p><a class="btn ghost" href="/a-propos/">Rencontrer l’équipe</a></p></div>
 <div class="pic"><img src="assets/img/accueil-qui-sommes-nous.jpg" alt="Des membres du club en soirée au CLQ 2026" width="1400" height="933" loading="lazy"></div>
</div></section>
<section class="feature flip rv"><div class="wrap split">
 <div class="txt"><p class="eyebrow">02 · Nos actions</p><h2 class="big">Qu’est-ce qu’on fait ?</h2>{"".join(f"<p>{x}</p>" for x in HOME_WHAT)}<p><a class="btn ghost" href="/activites/">Voir nos activités</a></p></div>
 <div class="pic"><img src="assets/img/accueil-clq-2026.jpg" alt="Des membres du club au CLQ 2026" width="1400" height="933" loading="lazy"></div>
</div></section>
<section class="rv"><div class="wrap"><p class="eyebrow">03 · Notre impact</p><h2 class="big">Notre impact</h2><p class="lead">{HOME_IMPACT}</p><div class="cards">{progs}</div></div></section>
<section class="slogan" aria-hidden="true"><div class="wrap"><p><span>Entreprendre</span><span class="o">pour la</span><span class="a">Gaspésie.</span></p></div></section>'''
    import json
    def iso(dt):
        d = datetime.datetime.strptime(dt, "%Y-%m-%d %H:%M").replace(tzinfo=zoneinfo.ZoneInfo("America/Toronto"))
        return d.isoformat()
    org = {"@context": "https://schema.org", "@type": "Organization", "name": "Club Entrepreneur Étudiant Gaspé",
           "alternateName": "CEEGIM", "url": SITE + "/", "logo": SITE + "/assets/img/logo-trim.png",
           "email": EMAIL, "sameAs": list(SOCIAL.values()),
           "description": "Organisme à but non lucratif qui opère des programmes favorisant l’entrepreneuriat sur le territoire de la MRC de la Côte-de-Gaspé."}
    evs = []
    for e in upcoming[:5]:
        ev = {"@context": "https://schema.org", "@type": "Event", "name": e[4], "startDate": iso(e[1]), "endDate": iso(e[2]),
              "eventStatus": "https://schema.org/EventScheduled", "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
              "organizer": {"@type": "Organization", "name": "Club Entrepreneur Étudiant Gaspé", "url": SITE + "/"},
              "location": {"@type": "Place", "name": e[5] or "Gaspé"}}
        if e[8]: ev["image"] = SITE + "/" + img(e[8])
        evs.append(ev)
    ld = "".join('<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False).replace("</", "<\\/") + "</script>" for o in [org] + evs)
    page("", "Accueil", body, og="assets/img/hero-etudiants.jpg", jsonld=ld)

    # --- à propos
    mem = "".join(f'<figure class="person"><img src="{img(i)}" alt="{esc(n)}" loading="lazy"><figcaption>{esc(n)}</figcaption></figure>' for n, i in MEMBERS)
    alu = "".join(f'<figure class="person"><img src="{img(i)}" alt="{esc(n)}" loading="lazy"><figcaption>{esc(n)}{f"<small>{esc(t)}</small>" if t else ""}</figcaption></figure>' for n, i, t in ALUMNI)
    body = hero("À propos", "Un club-école opéré par ses étudiants, au service de l’entrepreneuriat gaspésien.", ABOUT_IMGS[0]) + f'''
<section><div class="wrap grid2"><div><h2>Notre mission</h2><p class="lead">{MISSION}</p><h2>Notre vision</h2><p class="lead">{VISION}</p></div>
<div><img class="rounded" src="{img(ABOUT_IMGS[1])}" alt="" loading="lazy"></div></div></section>
<section class="alt"><div class="wrap"><h2>Membres actuels</h2><div class="people">{mem}</div></div></section>
<section><div class="wrap"><h2>Anciens membres</h2><div class="people">{alu}</div></div></section>'''
    page("a-propos/", "À propos", body, desc=MISSION, active="a-propos/", og=img(ABOUT_IMGS[0]))

    # --- programmes
    cards = "".join(f'<a class="card" href="/programmes/{p["slug"]}/"><img src="{img(p["card"])}" alt="" loading="lazy"><div class="card-body"><h3>{esc(p["title"])}</h3><p>{PROGRAMME_BLURB[p["slug"]]}</p></div></a>' for p in ACTIVE_PROGRAMMES)

    ev_by = {}
    for e in EVENTS: ev_by.setdefault(e[0], []).append(e)
    for p in ACTIVE_PROGRAMMES:
        parts = [hero(p["title"], p["intro"], PROG_BANNER.get(p["slug"], p["card"]))]
        parts.append(f'<section><div class="wrap narrow"><h2>{p["services_h"]}</h2>{"".join(f"<p>{s}</p>" for s in p["services"])}</div></section>')
        if p["gallery"]:
            parts.append(f'<section class="alt"><div class="wrap"><h2>Revivez ces moments avec nous!</h2>{gallery(p["gallery"])}</div></section>')
        if p["posts"]:
            parts.append(f'<section><div class="wrap"><h2>Nouvelles du programme</h2><div class="cards">{"".join(post_card(s) for s in p["posts"])}</div></div></section>')
        evs = sorted([e for s in p["events"] for e in ev_by.get(s, [])], key=lambda e: e[1], reverse=True)
        if evs:
            parts.append(f'<section class="alt"><div class="wrap"><h2>Événements du programme</h2><div class="events compact">{"".join(ev_row(e, full=False) for e in evs)}</div><p><a class="btn" href="/evenements/">Tous les événements</a></p></div></section>')
        if SHOW_PROGRAMME_PARTNERS and p["partners"]:
            parts.append(f'<section><div class="wrap"><h2>Partenaires du programme</h2>{logos(p["partners"])}</div></section>')
        page(f'programmes/{p["slug"]}/', p["title"], "".join(parts), desc=p["intro"][:160], active="activites/", og=img(p["card"]))

    # --- nouvelles
    arts = []
    for s, d, t, feat, body_html, extra in POSTS:
        im = f'<img class="feat" src="{img(feat)}" alt="" loading="lazy">' if feat else ""
        arts.append(f'<article class="post" id="{s}">{im}<div><time>{fdate(d)}</time><h2>{esc(t)}</h2>{body_html}{gallery(extra)}</div></article>')
    # --- « Nos activités » : programmes puis nouvelles, sur une seule page
    body = (hero("Nos activités", "Les programmes que le Club opère et ses dernières nouvelles, au même endroit.", "2024/04/20231103_153043-min-scaled.jpg")
            + f'<section id="programmes"><div class="wrap"><h2>Nos programmes</h2><p class="lead">{PROGRAMMES_INTRO}</p><div class="cards">{cards}</div></div></section>'
            + f'<section class="alt" id="nouvelles"><div class="wrap"><h2>Nouvelles</h2><p class="lead">Les actualités du Club, de 2022 à aujourd’hui. Pour les nouvelles les plus récentes, suivez-nous sur Facebook et Instagram (@ceegim).</p></div>'
            + f'<div class="wrap narrow posts">{"".join(arts)}</div></section>')
    page("activites/", "Nos activités", body, desc="Les programmes du Club Entrepreneur Étudiant Gaspé et ses nouvelles : soirées, colloques et annonces, de 2022 à aujourd’hui.", active="activites/")
    redirect("programmes/", "activites/#programmes", keep_hash=True)
    redirect("nouvelles/", "activites/#nouvelles", keep_hash=True)

    # --- événements
    up = "".join(ev_row(e) for e in upcoming) or "<p>Aucun événement à venir pour le moment. Suivez-nous sur Facebook (@ceegim).</p>"
    years = {}
    for e in past: years.setdefault(e[1][:4], []).append(e)
    pastb = "".join(f'<h3 class="year">{y}</h3><div class="events">{"".join(ev_row(e) for e in es)}</div>' for y, es in sorted(years.items(), reverse=True))
    _cal = [{"d": e[1][:10], "t": e[4], "h": ("" if e[3] or e[1][11:16] == "00:00" else e[1][11:16].replace(":", " h ").replace(" h 00", " h")), "a": e[0] + "-" + e[1][:10]} for e in sorted(EVENTS, key=lambda e: e[1])]
    _calj = json.dumps(_cal, ensure_ascii=False).replace("</", "<\\/")
    cal_html = ('<section class="cal-sec" aria-label="Calendrier des événements"><div class="wrap"><h2>Calendrier</h2>'
                '<div class="cal-wrap"><div class="cal" id="cal"><p class="cal-fallback">Le calendrier se charge… Les événements sont listés plus bas.</p></div>'
                '<div class="cal-list" id="cal-list" aria-live="polite"></div></div>'
                f'<script type="application/json" id="cal-data">{_calj}</script></div></section>')
    body = hero("Événements", "Partys, ateliers, colloques et activités de financement organisés par le Club.", "assets/img/clq-2026-gala.jpg") + f'''
{cal_html}
<section><div class="wrap"><h2>À venir</h2><div class="events">{up}</div></div></section>
<section class="alt"><div class="wrap"><h2>Archives</h2>{pastb}</div></section>'''
    page("evenements/", "Événements", body, desc="Partys, ateliers, colloques et activités de financement du Club Entrepreneur Étudiant Gaspé : événements à venir et archives.", active="evenements/")

    # --- partenaires
    groups = "".join(f'<h2>{g}</h2>{logos(items)}' for g, items in PARTNERS)
    body = hero("Partenaires", "Ensemble, nous entreprenons!", "assets/img/partenaires-fond.jpg") + f'<section><div class="wrap"><p class="lead">{PARTNERS_INTRO}</p>{groups}</div></section>'
    page("partenaires/", "Partenaires", body, desc=PARTNERS_INTRO, active="partenaires/")

    # --- nous joindre
    grp = "".join(f'<div class="box"><h3>{g}</h3>{"".join(f"{mail_p(m)}" for m in ms)}</div>' for g, ms in CONTACT_GROUPS)
    icons = "".join(f'<a href="{u}" rel="noopener" aria-label="{n}"><svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor" aria-hidden="true">{ICONS[n]}</svg></a>' for n, u in SOCIAL.items())
    social = "".join(f'<a class="btn ghost" href="{u}" rel="noopener">{n}</a> ' for n, u in SOCIAL.items())
    body = hero("Nous joindre", "", "assets/img/nous-joindre-fond.jpg", "40%") + f'''<section><div class="wrap"><p class="lead">{CONTACT_INTRO}</p>
<div class="boxes"><div class="box"><h3>Locaux</h3><p>{CONTACT_LOCAL}</p></div>
<div class="box"><h3>Coordonnées</h3><p><a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a></p><p><a href="tel:+15142223064">{CONTACT_PHONE}</a></p></div>
<div class="box"><h3>Social</h3><p>@ceegim sur toutes les plateformes</p><p>{social}</p></div></div>
<h2>L’équipe</h2><div class="boxes">{grp}</div></div></section>'''
    page("nous-joindre/", "Nous joindre", body, desc=CONTACT_INTRO, active="nous-joindre/")

    # --- studio fond vert (location de salle) : page « À venir »
    body = hero("Studio fond vert", "Location de salle avec fond vert.", "2024/04/20231103_150524-min-scaled.jpg") + '''<section><div class="wrap center"><p class="soon">À venir</p><p class="lead" style="margin-inline:auto">Cette page sera bientôt complétée. Pour toute question, écrivez-nous à <a href="mailto:''' + CONTACT_EMAIL + '''">''' + CONTACT_EMAIL + '''</a>.</p></div></section>'''
    page("studio-fond-vert/", "Studio fond vert", body, desc="Location de salle avec fond vert par le Club Entrepreneur Étudiant Gaspé : à venir.", active="studio-fond-vert/", noindex=True)

    # --- gala, beach party, privacy
    body = hero("Gala du mérite éducatif 2025", "", "2024/04/20231104_205653-min-scaled.jpg") + f'<section><div class="wrap narrow center"><img class="gala-logo" src="{img(GALA_LOGO)}" alt="Gala des finissants 2025"><p class="lead">Le Club Entrepreneur Étudiant Gaspé souligne la réussite des finissants. Voir aussi <a href="/activites/#gala-finissant-2024">le Gala finissant 2024</a>.</p></div></section>'
    page("gala/", "Gala des finissants 2025", body, desc="Le Club Entrepreneur Étudiant Gaspé souligne la réussite des finissants au Gala du mérite éducatif.")
    body = hero("Beach Party 2024 – Fin de session", "", "2024/04/20231104_205646-min-scaled.jpg") + f'<section><div class="wrap center"><img class="rounded" src="{img(BEACH_PARTY_BANNER)}" alt="Beach Party 2024" loading="lazy"><p><a class="btn" href="/evenements/#16523-2024-05-04">Voir l’événement</a></p></div></section>'
    page("beach-party-2023-fin-de-session/", "Beach Party 2024 – Fin de session", body)
    body = hero("Politique de confidentialité", "", "2024/04/20231103_150524-min-scaled.jpg") + f'''<section><div class="wrap narrow">
<p>Ce site est un site statique hébergé sur GitHub Pages. Il ne comporte ni comptes utilisateurs, ni formulaires, ni commentaires, et le Club Entrepreneur Étudiant Gaspé n’y recueille aucune donnée personnelle.</p>
<h2>Contenu externe</h2><p>Les pages chargent les polices Google Fonts. Les liens vers Facebook, Instagram, LinkedIn ou Zeffy vous amènent sur ces plateformes, qui appliquent leurs propres politiques de confidentialité.</p>
<h2>Hébergement</h2><p>GitHub, l’hébergeur, peut conserver des journaux techniques (comme l’adresse IP) pour des raisons de sécurité, selon sa propre politique.</p>
<h2>Nous joindre</h2><p>Pour toute question : <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a>.</p></div></section>'''
    page("privacy-policy/", "Politique de confidentialité", body, desc="Ce site ne recueille aucune donnée personnelle. Informations sur le contenu externe et l’hébergement.")

    # --- 404
    body = hero("Page introuvable", "La page que vous cherchez a été déplacée lors de la migration du site.", "2024/04/20231103_150524-min-scaled.jpg") + '<section><div class="wrap center"><p><a class="btn" href="/">Accueil</a> <a class="btn ghost" href="/activites/#nouvelles">Nouvelles</a> <a class="btn ghost" href="/evenements/">Événements</a></p></div></section>'
    page("404/", "Page introuvable", body, noindex=True)
    os.replace(os.path.join(OUT, "404", "index.html"), os.path.join(OUT, "404.html")); os.rmdir(os.path.join(OUT, "404"))
    # 404.html is served for any bad URL at any depth: use root-relative paths
    _p = os.path.join(OUT, "404.html")
    with open(_p, encoding="utf-8") as _f: _t = _f.read()
    with open(_p, "w", encoding="utf-8") as _f: _f.write(_t.replace('"../', '"/').replace("('../", "('/"))
    # 404.html lives at root: fix relative prefix (it was built one level deep). Use absolute-root-safe rewrite later.

    # --- redirects for old WordPress URLs
    for s, *_ in POSTS: redirect(f"{s}/", f"activites/#{s}")
    redirect("a-determiner/", "activites/#nouvelles")
    seen = set()
    for e in EVENTS:
        if e[0] in seen: continue
        seen.add(e[0]); redirect(f"event/{e[0]}/", f"evenements/#{e[0]}-{e[1][:10]}")
    redirect("events/", "evenements/")
    for _p in PROGRAMMES:
        if _p["slug"] in ARCHIVED_PROGRAMMES: redirect(f'programmes/{_p["slug"]}/', "activites/#programmes")
    redirect("boutique/", "")

    # --- sitemap + robots
    urls = "".join(f"<url><loc>{SITE}/{u}</loc></url>" for u in SITEMAP)
    with open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    with open(os.path.join(OUT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")

    # --- manifest for the image-fetch workflow
    os.makedirs(os.path.join(OUT, "assets", "img"), exist_ok=True)
    with open(os.path.join(OUT, "assets", "img", "manifest.tsv"), "w", encoding="utf-8") as f:
        for url, local in sorted(MANIFEST.items(), key=lambda x: x[1]):
            f.write(f"{url}\t{local}\n")
    print(f"pages built; {len(MANIFEST)} images in manifest; {len(upcoming)} upcoming, {len(past)} past events")

build()
