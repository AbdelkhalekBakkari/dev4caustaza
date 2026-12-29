#!/usr/bin/env python3
"""Build the dev4caustaza.com blog from the article sources in .github/blog/posts.

Each article exists in French and English: two files that share an id,
<id>.fr.html and <id>.en.html. Name the id <date>-<topic>; articles are
listed newest first, and articles of the same date by id, Z to A. A file starts with a front matter block:

    ---
    slug: preparer-ds-algorithmique
    date: 2026-12-29
    topic: DS et examens
    title: Préparer un DS d'algorithmique en une semaine
    description: One or two sentences, used as the lead and in search results.
    ---
    <p>Body in plain HTML: p, h2, h3, ul, ol, li, strong, em, a, code.</p>

Run from the repository root:  python3 .github/blog/build.py
It writes blog/*.html, en/blog/*.html and sitemap.xml, and stops with an
error when a source file is incomplete. Python 3 standard library only.
"""
import datetime as dt
import html
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
POSTS = ROOT / ".github" / "blog" / "posts"
SITE = "https://dev4caustaza.com"
DUO = "https://www.subul.uk"
REQUIRED = ("slug", "date", "topic", "title", "description")

T = {
    "fr": {
        "dir": "blog", "up": "../", "home": "../index.html", "other": "en",
        "blog": "Blog", "eyebrow": "Blog · SUBUL Duo",
        "index_title": "Blog SUBUL Duo",
        "index_h1": "Le blog SUBUL Duo",
        "index_lead": "Des conseils pour les étudiants en informatique de Tunisie et du Maroc&nbsp;: préparer un DS ou un examen, avancer sur un projet académique, apprendre une technologie, avec SUBUL Duo.",
        "index_desc": "Conseils pour les étudiants en informatique de Tunisie et du Maroc : DS et examens, projets académiques, nouvelles technologies, avec SUBUL Duo.",
        "read": "Lire l'article", "min": "min de lecture", "all": "Tous les articles",
        "more": "À lire aussi",
        "cta_title": "Un ingénieur vérifié à tes côtés",
        "cta_text": "SUBUL Duo met en relation les étudiants en informatique de Tunisie et du Maroc avec des ingénieurs et des diplômés de master en informatique, vérifiés, pour préparer un DS ou un examen, avancer sur un projet académique ou apprendre une technologie. Ton paiement reste protégé jusqu'à ce que l'accompagnement soit terminé.",
        "cta_btn": "Découvrir SUBUL Duo",
        "privacy": ("confidentialite.html", "Politique de confidentialité"),
        "terms": ("conditions.html", "Mentions légales &amp; conditions"),
        "months": ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"],
        "switch": "EN",
    },
    "en": {
        "dir": "en/blog", "up": "../../", "home": "../index.html", "other": "fr",
        "blog": "Blog", "eyebrow": "Blog · SUBUL Duo",
        "index_title": "SUBUL Duo blog",
        "index_h1": "The SUBUL Duo blog",
        "index_lead": "Advice for computer science students in Tunisia and Morocco: preparing for a test or exam, moving an academic project forward, learning a technology, with SUBUL Duo.",
        "index_desc": "Advice for computer science students in Tunisia and Morocco: tests and exams, academic projects, new technologies, with SUBUL Duo.",
        "read": "Read the article", "min": "min read", "all": "All articles",
        "more": "Read next",
        "cta_title": "A verified engineer by your side",
        "cta_text": "SUBUL Duo connects computer science students in Tunisia and Morocco with verified engineers and master's graduates in computer science, to prepare for a test or exam, move an academic project forward or learn a technology. Your payment stays protected until the support is complete.",
        "cta_btn": "Discover SUBUL Duo",
        "privacy": ("en/privacy.html", "Privacy policy"),
        "terms": ("en/terms.html", "Legal notice &amp; terms"),
        "months": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
        "switch": "FR",
    },
}

LOGO = '<svg width="22" height="22" viewBox="0 0 1000 1000" fill="none" aria-hidden="true"><rect width="1000" height="1000" rx="220" fill="#3D2AA8"/><g transform="translate(24,0)"><path d="M190 682.6V317.4H309.1Q368.4 317.4 412 341Q455.6 364.5 479.7 405.7Q503.7 446.8 503.7 499.8Q503.7 552.7 479.7 594.1Q455.6 635.5 412 659Q368.4 682.6 309.1 682.6ZM266 616.4H311.1Q346.8 616.4 372.8 601.9Q398.8 587.5 413.2 561.3Q427.7 535 427.7 499.8Q427.7 464 413.2 438Q398.8 412 372.8 397.8Q346.8 383.6 311.1 383.6H266Z" fill="#fff"/><path d="M645.3 682.6V604.2H483.6V540.4L640.4 317.4H721.3V540.4H777.7V604.2H721.3V682.6ZM539 567.9 524.8 540.4H645.3V376.2L664.4 382.1Z" fill="#fff"/></g></svg>'

CSS = """
  :root{
    --bg:#0E0D12; --paper:#F6F4EF; --card:#FFFFFF; --title:#0E0D12; --body:#4A463F; --label:#5E5A52;
    --line:#DDD8CD; --purple-dk:#3D2AA8; --purple-lt:#EEECF8; --indigo-soft:#B9AEF5;
    --sans:"Geist", system-ui, sans-serif; --serif:"Instrument Serif", Georgia, serif; --mono:"Geist Mono", ui-monospace, monospace;
  }
  *{ box-sizing:border-box; }
  html{ -webkit-text-size-adjust:100%; }
  body{ margin:0; background:var(--paper); color:var(--title); font-family:var(--sans); font-synthesis-weight:none; line-height:1.7; -webkit-font-smoothing:antialiased; }
  a{ color:var(--purple-dk); text-underline-offset:2px; }
  a:focus-visible{ outline:2px solid currentColor; outline-offset:3px; border-radius:2px; }
  header{ background:var(--bg); }
  .bar{ max-width:760px; margin:0 auto; padding:16px 24px; display:flex; justify-content:space-between; align-items:center; gap:16px; }
  .home{ display:inline-flex; align-items:center; gap:10px; color:#fff; text-decoration:none; font-weight:700; font-size:15px; }
  .bar-right{ display:flex; align-items:center; gap:18px; }
  .bar-link{ color:#fff; font-size:14px; text-decoration:none; opacity:.85; }
  .bar-link:hover{ opacity:1; }
  .lang{ font-family:var(--mono); font-size:11.5px; font-weight:600; letter-spacing:.05em; color:#fff; text-decoration:none; padding:6px 10px; border:1px solid rgba(255,255,255,.25); border-radius:4px; }
  main{ max-width:760px; margin:0 auto; padding:64px 24px 88px; }
  .eyebrow{ font-family:var(--mono); font-size:12px; font-weight:500; letter-spacing:.1em; text-transform:uppercase; color:var(--purple-dk); margin:0 0 16px; }
  .eyebrow a{ color:inherit; text-decoration:none; }
  h1{ font-family:var(--serif); font-weight:400; font-size:clamp(38px,6vw,58px); line-height:1.04; letter-spacing:-.01em; margin:0 0 18px; }
  .meta{ margin:0 0 28px; font-family:var(--mono); font-size:12px; letter-spacing:.06em; text-transform:uppercase; color:var(--label); }
  .lead{ font-size:19px; line-height:1.6; color:var(--title); margin:0 0 36px; padding-bottom:32px; border-bottom:1px solid var(--line); }
  article h2{ margin:44px 0 12px; font-family:var(--serif); font-weight:400; font-size:32px; line-height:1.1; letter-spacing:-.005em; }
  article h3{ margin:28px 0 8px; font-size:18px; font-weight:600; }
  p, li{ font-size:17px; color:var(--body); }
  p{ margin:0 0 16px; }
  ul, ol{ margin:0 0 18px; padding-left:24px; }
  li{ margin:0 0 8px; }
  strong{ color:var(--title); font-weight:600; }
  code{ font-family:var(--mono); font-size:.9em; background:var(--purple-lt); padding:1px 5px; border-radius:3px; }
  .cta{ margin:56px 0 0; padding:32px; border-radius:12px; background:var(--bg); color:var(--paper); }
  .cta h2{ margin:0 0 10px; font-family:var(--serif); font-weight:400; font-size:30px; line-height:1.1; color:var(--paper); }
  .cta p{ color:#C9C5BC; font-size:16px; margin:0 0 22px; }
  .btn{ display:inline-flex; align-items:center; gap:10px; padding:13px 20px; border-radius:6px; background:var(--paper); color:var(--title); font-weight:600; font-size:15px; text-decoration:none; }
  .btn:hover{ background:#fff; }
  .related{ margin:56px 0 0; }
  .related h2{ margin:0 0 16px; font-family:var(--mono); font-size:12px; font-weight:500; letter-spacing:.1em; text-transform:uppercase; color:var(--label); }
  .cards{ list-style:none; margin:0; padding:0; display:grid; gap:16px; }
  .card{ margin:0; padding:24px; border-radius:12px; background:var(--card); border:1px solid var(--line); }
  .card .meta{ margin:0 0 10px; }
  .card h2, .card h3{ margin:0 0 8px; font-family:var(--serif); font-weight:400; font-size:28px; line-height:1.12; }
  .card h3{ font-size:24px; }
  .card h2 a, .card h3 a{ color:var(--title); text-decoration:none; }
  .card h2 a:hover, .card h3 a:hover{ color:var(--purple-dk); }
  .card p{ margin:0; font-size:16px; }
  .index-lead{ font-size:18px; margin:0 0 40px; }
  footer{ border-top:1px solid var(--line); }
  .foot{ max-width:760px; margin:0 auto; padding:28px 24px 40px; display:flex; flex-wrap:wrap; gap:8px 24px; font-size:13.5px; color:var(--label); }
  .foot a{ color:var(--body); }
  @media (max-width:560px){ main{ padding:44px 20px 64px; } .cta{ padding:24px 20px; } .lead{ font-size:18px; } }
"""


def fail(msg):
    sys.exit("blog build: " + msg)


def esc(s):
    return html.escape(s, quote=True)


def read_post(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n(.*)\Z", text, re.S)
    if not m:
        fail(f"{path.name}: missing front matter")
    meta = {}
    for line in m.group(1).splitlines():
        if not line.strip():
            continue
        if ":" not in line:
            fail(f"{path.name}: bad front matter line: {line!r}")
        k, v = line.split(":", 1)
        meta[k.strip()] = v.strip()
    for k in REQUIRED:
        if not meta.get(k):
            fail(f"{path.name}: missing '{k}'")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", meta["slug"]):
        fail(f"{path.name}: slug must be lowercase words joined by hyphens")
    try:
        meta["day"] = dt.date.fromisoformat(meta["date"])
    except ValueError:
        fail(f"{path.name}: date must be YYYY-MM-DD")
    body = m.group(2).strip()
    if re.search(r"<\s*(script|style|iframe|form)\b", body, re.I):
        fail(f"{path.name}: script, style, iframe and form tags are not allowed in an article")
    if re.search(r"<\s*h1\b", body, re.I):
        fail(f"{path.name}: the title is the only h1; use h2 and h3 in the body")
    words = len(re.sub(r"<[^>]+>", " ", body).split())
    if words < 350:
        fail(f"{path.name}: only {words} words; an article needs at least 350")
    meta["body"] = body
    meta["minutes"] = max(1, round(words / 200))
    return meta


def load():
    posts = {}
    for path in sorted(POSTS.glob("*.html")):
        m = re.fullmatch(r"(.+)\.(fr|en)\.html", path.name)
        if not m:
            fail(f"{path.name}: name it <id>.fr.html or <id>.en.html")
        posts.setdefault(m.group(1), {})[m.group(2)] = read_post(path) | {"id": m.group(1)}
    for pid, pair in posts.items():
        if set(pair) != {"fr", "en"}:
            fail(f"{pid}: needs both a .fr.html and an .en.html file")
        if pair["fr"]["date"] != pair["en"]["date"]:
            fail(f"{pid}: the French and English dates differ")
    for lang in ("fr", "en"):
        slugs = [p[lang]["slug"] for p in posts.values()]
        dupes = {s for s in slugs if slugs.count(s) > 1}
        if dupes:
            fail(f"duplicate {lang} slug(s): {', '.join(sorted(dupes))}")
    return sorted(posts.values(), key=lambda p: (p["fr"]["day"], p["fr"]["id"]), reverse=True)


def nice_date(day, lang):
    return f"{day.day} {T[lang]['months'][day.month - 1]} {day.year}"


def url(lang, slug=None):
    base = f"{SITE}/{T[lang]['dir']}/"
    return base + (f"{slug}.html" if slug else "")


def page(lang, title, desc, canonical, alt_fr, alt_en, switch_href, og_type, body, ld, year):
    t = T[lang]
    up = t["up"]
    og_img = f"{SITE}/og-image.png" if lang == "fr" else f"{SITE}/en/og-image.png"
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canonical}">
<link rel="alternate" hreflang="fr" href="{alt_fr}">
<link rel="alternate" hreflang="en" href="{alt_en}">
<link rel="alternate" hreflang="x-default" href="{alt_fr}">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{og_img}">
<meta property="og:locale" content="{'fr_FR' if lang == 'fr' else 'en_US'}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{og_img}">
<link rel="icon" type="image/svg+xml" href="{up}favicon.svg">
<link rel="preload" href="{up}fonts/geist-latin-gyByhwUx.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{up}fonts/fonts.css">
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=2)}
</script>
<style>{CSS}</style>
</head>
<body>
<header>
  <div class="bar">
    <a class="home" href="{t['home']}">{LOGO}<span aria-hidden="true">←</span> Dev4Caustaza</a>
    <div class="bar-right">
      <a class="bar-link" href="./">{t['blog']}</a>
      <a class="lang" href="{switch_href}" hreflang="{t['other']}">{t['switch']}</a>
    </div>
  </div>
</header>
<main>
{body}
</main>
<footer>
  <div class="foot">
    <span>© {year} Dev4Caustaza SUARL</span>
    <a href="{t['home']}">Dev4Caustaza</a>
    <a href="./">{t['blog']}</a>
    <a href="{DUO}" target="_blank" rel="noopener">www.subul.uk</a>
    <a href="{up}{t['privacy'][0]}">{t['privacy'][1]}</a>
    <a href="{up}{t['terms'][0]}">{t['terms'][1]}</a>
  </div>
</footer>
</body>
</html>
"""


def card(p, lang, level="h2"):
    t = T[lang]
    return f"""    <li class="card">
      <p class="meta">{esc(p['topic'])} · <time datetime="{p['date']}">{nice_date(p['day'], lang)}</time> · {p['minutes']} {t['min']}</p>
      <{level}><a href="{p['slug']}.html">{esc(p['title'])}</a></{level}>
      <p>{esc(p['description'])}</p>
    </li>"""


def org():
    return {"@type": "Organization", "name": "Dev4Caustaza", "url": f"{SITE}/",
            "logo": {"@type": "ImageObject", "url": f"{SITE}/favicon.svg"}}


def build():
    posts = load()
    year = posts[0]["fr"]["day"].year if posts else dt.date.today().year
    out = {lang: ROOT / T[lang]["dir"] for lang in T}
    for lang, d in out.items():
        d.mkdir(parents=True, exist_ok=True)
        for old in d.glob("*.html"):
            old.unlink()

    for i, pair in enumerate(posts):
        for lang in ("fr", "en"):
            t, p, o = T[lang], pair[lang], pair[T[lang]["other"]]
            switch = (f"../en/blog/{o['slug']}.html" if lang == "fr" else f"../../blog/{o['slug']}.html")
            others = [q[lang] for j, q in enumerate(posts) if j != i][:3]
            related = ""
            if others:
                related = f"""
  <section class="related" aria-labelledby="more">
    <h2 id="more">{t['more']}</h2>
    <ul class="cards">
{chr(10).join(card(q, lang, "h3") for q in others)}
    </ul>
    <p style="margin-top:18px"><a href="./">{t['all']} →</a></p>
  </section>"""
            body = f"""<article>
  <p class="eyebrow"><a href="./">{t['eyebrow']}</a></p>
  <h1>{esc(p['title'])}</h1>
  <p class="meta">{esc(p['topic'])} · <time datetime="{p['date']}">{nice_date(p['day'], lang)}</time> · {p['minutes']} {t['min']}</p>
  <p class="lead">{esc(p['description'])}</p>
{p['body']}
  <aside class="cta" aria-labelledby="cta-title">
    <h2 id="cta-title">{t['cta_title']}</h2>
    <p>{t['cta_text']}</p>
    <a class="btn" href="{DUO}" target="_blank" rel="noopener">{t['cta_btn']} <span aria-hidden="true">→</span></a>
  </aside>
</article>{related}"""
            ld = {"@context": "https://schema.org", "@type": "BlogPosting",
                  "headline": p["title"], "description": p["description"],
                  "datePublished": p["date"], "dateModified": p["date"], "inLanguage": lang,
                  "mainEntityOfPage": url(lang, p["slug"]),
                  "image": f"{SITE}/og-image.png" if lang == "fr" else f"{SITE}/en/og-image.png",
                  "author": org(), "publisher": org()}
            html_out = page(lang, f"{p['title']} — Dev4Caustaza", p["description"], url(lang, p["slug"]),
                            url("fr", pair["fr"]["slug"]), url("en", pair["en"]["slug"]), switch, "article", body, ld, year)
            (out[lang] / f"{p['slug']}.html").write_text(html_out, encoding="utf-8")

    for lang in ("fr", "en"):
        t = T[lang]
        cards = "\n".join(card(pair[lang], lang) for pair in posts)
        body = f"""  <p class="eyebrow">{t['eyebrow']}</p>
  <h1>{t['index_h1']}</h1>
  <p class="index-lead">{t['index_lead']}</p>
  <ul class="cards">
{cards}
  </ul>"""
        ld = {"@context": "https://schema.org", "@type": "Blog", "name": t["index_title"],
              "url": url(lang), "inLanguage": lang, "publisher": org()}
        switch = "../en/blog/" if lang == "fr" else "../../blog/"
        html_out = page(lang, f"{t['index_title']} — Dev4Caustaza", t["index_desc"], url(lang),
                        url("fr"), url("en"), switch, "website", body, ld, year)
        (out[lang] / "index.html").write_text(html_out, encoding="utf-8")

    write_sitemap(posts)
    print(f"blog build: {len(posts)} article(s) in French and English")


def sm_url(loc, lastmod, freq, prio, fr, en):
    return f"""  <url>
    <loc>{loc}</loc>
    <lastmod>{lastmod}</lastmod>
    <changefreq>{freq}</changefreq>
    <priority>{prio}</priority>
    <xhtml:link rel="alternate" hreflang="fr" href="{fr}"/>
    <xhtml:link rel="alternate" hreflang="en" href="{en}"/>
    <xhtml:link rel="alternate" hreflang="x-default" href="{fr}"/>
  </url>"""


def write_sitemap(posts):
    """Keep every sitemap entry outside the blog as it is; regenerate the blog entries."""
    path = ROOT / "sitemap.xml"
    old = path.read_text(encoding="utf-8")
    blog = re.compile(r"<loc>" + re.escape(SITE) + r"/(en/)?blog/")
    kept = [u.rstrip() for u in re.findall(r"  <url>.*?</url>", old, re.S) if not blog.search(u)]
    entries = []
    if posts:
        latest = posts[0]["fr"]["date"]
        entries += [sm_url(url("fr"), latest, "weekly", "0.8", url("fr"), url("en")),
                    sm_url(url("en"), latest, "weekly", "0.7", url("fr"), url("en"))]
    for pair in posts:
        fr, en = url("fr", pair["fr"]["slug"]), url("en", pair["en"]["slug"])
        entries += [sm_url(fr, pair["fr"]["date"], "monthly", "0.6", fr, en),
                    sm_url(en, pair["en"]["date"], "monthly", "0.5", fr, en)]
    path.write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
                    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n'
                    '        xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
                    + "\n".join(kept + entries) + "\n</urlset>\n", encoding="utf-8")


if __name__ == "__main__":
    build()
