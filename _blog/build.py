#!/usr/bin/env python3
"""Builds the blog: python3 _blog/build.py

Each file in _blog/posts is named YYYY-MM-DD-slug.html. It starts with
"key: value" lines (title, description, kind, and optionally search_title, the
title search engines show), then a blank line, then the
article body as HTML. The script writes blog/, feed.xml and sitemap.xml.
GitHub Pages does not serve folders that start with an underscore.

To preview unpublished posts too, pass their folder: build.py path/to/drafts
"""
import html
import json
import re
import sys
from datetime import date, datetime, timezone
from email.utils import format_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://yasirtehsin.com"
HOME_LASTMOD = "2026-12-26"
BLOG_TITLE = "Notes on Hindi, localization and AI"
BLOG_DESC = "Short, practical notes on Hindi localization and what AI gets right and wrong in Hindi, by English–Hindi translator Yasir Tehsin."
esc = html.escape


def load(path):
    m = re.fullmatch(r"(\d{4}-\d{2}-\d{2})-([a-z0-9-]+)", path.stem)
    if not m:
        raise SystemExit(f"{path.name}: expected YYYY-MM-DD-slug.html")
    head, body = path.read_text(encoding="utf-8").split("\n\n", 1)
    meta = dict(line.split(": ", 1) for line in head.splitlines())
    missing = {"title", "description", "kind"} - meta.keys()
    if missing:
        raise SystemExit(f"{path.name}: missing {', '.join(sorted(missing))}")
    day = date.fromisoformat(m[1])
    words = len(re.sub(r"<[^>]+>", " ", body).split())
    return {
        **meta, "body": body.strip(), "slug": m[2], "date": day,
        "nice": f"{day.day} {day:%B %Y}", "url": f"{SITE}/blog/{m[2]}/",
        "minutes": max(1, round(words / 220)),
    }


def page(title, desc, url, main, ld, og_type, search_title=None):
    data = json.dumps(ld, ensure_ascii=False, indent=2).replace("</", "<\\/")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(search_title or title)} | Yasir Tehsin</title>
<meta name="description" content="{esc(desc)}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="canonical" href="{url}">
<meta name="robots" content="max-image-preview:large">
<link rel="alternate" type="application/rss+xml" title="{esc(BLOG_TITLE)}" href="/feed.xml">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/assets/img/yasir-tehsin.jpg">
<meta name="twitter:card" content="summary">
<link rel="stylesheet" href="/assets/site.css">
<link rel="stylesheet" href="/assets/blog.css">
<script type="application/ld+json">
{data}
</script>
</head>
<body>

<header class="nav" id="top">
  <div class="wrap">
    <a class="brand" href="/">Yasir Tehsin <span class="deva" lang="hi">यासिर तहसीन</span></a>
    <button class="nav-toggle" aria-expanded="false" aria-controls="nav-links">Menu</button>
    <nav class="nav-links" id="nav-links" aria-label="Main">
      <a href="/#approach">AI in the loop</a>
      <a href="/#domains">Domains</a>
      <a href="/#work">Work</a>
      <a href="/#tools">Tools</a>
      <a href="/#writing">Writing</a>
      <a href="/blog/">Blog</a>
      <a class="btn btn--primary" href="#contact">Get a quote</a>
    </nav>
  </div>
</header>

<main>
{main}

  <section class="dark cta" id="contact">
    <div class="wrap">
      <h2>Have Hindi that needs to be right?</h2>
      <p>Send me the brief or a sample file, under your NDA if you need. I reply within one working day, IST.</p>
      <div class="btn-row">
        <a class="btn btn--primary" href="mailto:yasirtehsin@gmail.com?subject=Hindi%20project%20enquiry">Email me →</a>
        <a class="btn btn--ghost" href="https://wa.me/918368691849" rel="noopener">WhatsApp</a>
        <a class="btn btn--ghost" href="https://www.linkedin.com/in/yasirtehsin/" rel="noopener">LinkedIn</a>
      </div>
    </div>
  </section>
</main>

<footer class="footer">
  <div class="wrap">
    <span>© {date.today().year} Yasir Tehsin · New Delhi, India · Member, CITLoB</span>
    <nav aria-label="Profiles">
      <a href="/feed.xml">RSS</a>
      <a href="https://www.linkedin.com/in/yasirtehsin/" rel="noopener">LinkedIn</a>
      <a href="https://www.proz.com/profile/3677674" rel="noopener">ProZ</a>
      <a href="https://github.com/ytehsin" rel="noopener">GitHub</a>
      <a href="https://www.upwork.com/freelancers/~01b1eea60939ad7a9d" rel="noopener">Upwork</a>
      <a href="https://www.rekhta.org/poets/yasir-tahsin/all" rel="noopener">Rekhta</a>
    </nav>
  </div>
</footer>

<script>
  const nav = document.querySelector('.nav'), btn = document.querySelector('.nav-toggle');
  btn.addEventListener('click', () => {{ const o = nav.classList.toggle('open'); btn.setAttribute('aria-expanded', o); }});
</script>
</body>
</html>
"""


def rows(posts):
    return "\n".join(
        f"""        <a href="/blog/{p['slug']}/"><span class="kind">{esc(p['kind'])}</span><span class="title">{esc(p['title'])}</span><span class="where">{p['nice']}</span></a>"""
        for p in posts)


def article(p, others):
    more = f"""

  <section class="section grey writing">
    <div class="wrap">
      <div class="intro">
        <p class="eyebrow">Read next</p>
        <h2>More small words, more big mistakes.</h2>
        <a class="btn btn--ghost" href="/blog/">All posts →</a>
      </div>
      <div class="articles">
{rows(others)}
      </div>
    </div>
  </section>""" if others else ""
    main = f"""  <article>
    <header class="post-head">
      <div class="wrap">
        <p class="eyebrow">{esc(p['kind'])}</p>
        <h1>{esc(p['title'])}</h1>
        <p class="sub">{esc(p['description'])}</p>
        <p class="post-meta"><time datetime="{p['date']}">{p['nice']}</time> · {p['minutes']} min read</p>
      </div>
    </header>
    <div class="wrap post-grid">
      <aside class="post-author">
        <img src="/assets/img/yasir-tehsin.jpg" width="880" height="1120" alt="Yasir Tehsin" loading="lazy">
        <b>Yasir Tehsin</b>
        <span>English → Hindi translator &amp; AI trainer · New Delhi</span>
      </aside>
      <div>
        <div class="post-body">
{p['body']}
        </div>
        <p class="post-note">Written with AI assistance. Reviewed by Yasir Tehsin before publishing.</p>
      </div>
    </div>
  </article>{more}"""
    post = {
        "@type": "BlogPosting",
        "headline": p["title"], "description": p["description"],
        "datePublished": str(p["date"]), "url": p["url"], "mainEntityOfPage": p["url"],
        "inLanguage": "en", "image": f"{SITE}/assets/img/yasir-tehsin.jpg",
        "author": {"@type": "Person", "@id": f"{SITE}/#person", "name": "Yasir Tehsin", "url": f"{SITE}/"},
    }
    crumbs = [("Home", f"{SITE}/"), ("Blog", f"{SITE}/blog/"), (p["title"], p["url"])]
    ld = {"@context": "https://schema.org", "@graph": [post, {
        "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": n, "item": u}
            for i, (n, u) in enumerate(crumbs, 1)]}]}
    return page(p["title"], p["description"], p["url"], main, ld, "article", p.get("search_title"))


def listing(posts):
    new = posts[0]
    main = f"""  <section class="hero">
    <div class="wrap">
      <div>
        <p class="eyebrow">Blog · Hindi, localization and AI</p>
        <h1>Small words. <span class="accent">Big mistakes.</span></h1>
        <p class="sub">Stories about language, and what happens when it goes wrong.</p>
        <p class="body">Real stories from India and around the world: signboards, films, apps and AI. What went wrong, why it happened, and what to check in your own product.</p>
        <div class="btn-row">
          <a class="btn btn--primary" href="/blog/{new['slug']}/">Read the latest →</a>
          <a class="btn btn--ghost" href="#posts">All posts</a>
        </div>
      </div>
      <figure class="photo-card">
        <img src="/assets/img/yasir-tehsin.jpg" width="880" height="1120" alt="Yasir Tehsin, English–Hindi translator" fetchpriority="high">
        <figcaption><b>Yasir Tehsin</b><span>English → Hindi translator &amp; AI trainer · New Delhi</span></figcaption>
      </figure>
    </div>
  </section>

  <section class="section grey writing" id="posts">
    <div class="wrap">
      <div class="intro">
        <p class="eyebrow">All posts</p>
        <h2>Short reads on Hindi, localization and AI.</h2>
        <p>Most take a minute or two. Sources are linked in each post.</p>
        <a class="btn btn--ghost" href="/feed.xml">Follow by RSS →</a>
      </div>
      <div class="articles">
{rows(posts)}
      </div>
    </div>
  </section>"""
    ld = {"@context": "https://schema.org", "@type": "Blog", "name": BLOG_TITLE,
          "url": f"{SITE}/blog/", "author": {"@id": f"{SITE}/#person"}}
    return page(BLOG_TITLE, BLOG_DESC, f"{SITE}/blog/", main, ld, "website")


def feed(posts):
    items = "".join(
        f"  <item><title>{esc(p['title'])}</title><link>{p['url']}</link><guid>{p['url']}</guid>"
        f"<pubDate>{format_datetime(datetime(p['date'].year, p['date'].month, p['date'].day, tzinfo=timezone.utc))}</pubDate>"
        f"<description>{esc(p['description'])}</description></item>\n" for p in posts)
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>\n'
            f"  <title>{esc(BLOG_TITLE)}</title><link>{SITE}/blog/</link>"
            f"<description>{esc(BLOG_DESC)}</description>\n{items}</channel></rss>\n")


def sitemap(posts):
    urls = [(f"{SITE}/", HOME_LASTMOD), (f"{SITE}/blog/", posts[0]["date"])]
    urls += [(p["url"], p["date"]) for p in posts]
    rows = "".join(f"  <url>\n    <loc>{u}</loc>\n    <lastmod>{d}</lastmod>\n  </url>\n" for u, d in urls)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{rows}</urlset>\n')


def write(rel, text):
    out = ROOT / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    folders = [ROOT / "_blog/posts", *map(Path, sys.argv[1:])]
    posts = sorted((load(f) for folder in folders for f in folder.glob("*.html")),
                   key=lambda p: (p["date"], p["slug"]), reverse=True)
    if not posts:
        raise SystemExit("No posts found")
    for i, p in enumerate(posts):
        others = (posts[i + 1:] + posts[:i])[:3]
        write(f"blog/{p['slug']}/index.html", article(p, others))
    write("blog/index.html", listing(posts))
    write("feed.xml", feed(posts))
    write("sitemap.xml", sitemap(posts))
    print(f"Built {len(posts)} post(s)")
