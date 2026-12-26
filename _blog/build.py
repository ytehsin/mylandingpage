#!/usr/bin/env python3
"""Builds the blog: python3 _blog/build.py

Each file in _blog/posts is named YYYY-MM-DD-slug.html. It starts with
"key: value" lines (title, description, kind), then a blank line, then the
article body as HTML. The script writes blog/, feed.xml and sitemap.xml.
GitHub Pages does not serve folders that start with an underscore.
"""
import html
import json
import re
from datetime import date, datetime, timezone
from email.utils import format_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://yasirtehsin.com"
HOME_LASTMOD = "2026-11-14"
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


def page(title, desc, url, main, ld, og_type):
    data = json.dumps(ld, ensure_ascii=False, indent=2).replace("</", "<\\/")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} | Yasir Tehsin</title>
<meta name="description" content="{esc(desc)}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="canonical" href="{url}">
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
      <a href="/blog/">Blog</a>
      <a class="btn btn--primary" href="/#contact">Get a quote</a>
    </nav>
  </div>
</header>

<main>
{main}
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


def article(p):
    main = f"""  <article class="post">
    <header>
      <p class="eyebrow">{esc(p['kind'])}</p>
      <h1>{esc(p['title'])}</h1>
      <p class="post-meta">Yasir Tehsin · <time datetime="{p['date']}">{p['nice']}</time> · {p['minutes']} min read</p>
    </header>
    <div class="post-body">
{p['body']}
    </div>
    <p class="post-note">Written with AI assistance. Reviewed by Yasir Tehsin before publishing.</p>
    <aside class="post-author">
      <p>Yasir Tehsin is an English–Hindi translator and AI trainer in New Delhi.</p>
      <div class="btn-row"><a class="btn btn--primary" href="/#contact">Get a quote →</a><a class="btn btn--ghost" href="/blog/">All posts</a></div>
    </aside>
  </article>"""
    ld = {
        "@context": "https://schema.org", "@type": "BlogPosting",
        "headline": p["title"], "description": p["description"],
        "datePublished": str(p["date"]), "url": p["url"], "mainEntityOfPage": p["url"],
        "inLanguage": "en", "image": f"{SITE}/assets/img/yasir-tehsin.jpg",
        "author": {"@type": "Person", "@id": f"{SITE}/#person", "name": "Yasir Tehsin", "url": f"{SITE}/"},
    }
    return page(p["title"], p["description"], p["url"], main, ld, "article")


def listing(posts):
    rows = "\n".join(
        f"""        <a href="/blog/{p['slug']}/"><span class="kind">{esc(p['kind'])}</span><span class="title">{esc(p['title'])}</span><span class="where">{p['nice']}</span></a>"""
        for p in posts)
    main = f"""  <section class="section blog-list">
    <div class="wrap">
      <p class="eyebrow">Blog</p>
      <h1>{esc(BLOG_TITLE)}</h1>
      <p class="lede">What breaks when products go into Hindi, how to fix it, and what new AI tools mean for the language.</p>
      <div class="articles">
{rows}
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
    posts = sorted((load(f) for f in (ROOT / "_blog/posts").glob("*.html")),
                   key=lambda p: (p["date"], p["slug"]), reverse=True)
    if not posts:
        raise SystemExit("No posts found")
    for p in posts:
        write(f"blog/{p['slug']}/index.html", article(p))
    write("blog/index.html", listing(posts))
    write("feed.xml", feed(posts))
    write("sitemap.xml", sitemap(posts))
    print(f"Built {len(posts)} post(s)")
