#!/usr/bin/env python3
"""Zero-dependency static site generator for Toroidal.life."""

from __future__ import annotations

import datetime as dt
import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
POSTS_DIR = ROOT / "posts"
ASSETS_DIR = ROOT / "assets"
DIST_DIR = ROOT / "dist"
CONFIG_PATH = ROOT / "site.config.json"

TORUS_SVG = """<svg width="26" height="26" viewBox="0 0 32 32" fill="none" aria-hidden="true">
  <circle cx="16" cy="16" r="13.5" stroke="#161614" stroke-width="2"/>
  <ellipse cx="16" cy="16" rx="13.5" ry="6" stroke="#a64b17" stroke-width="1.6"/>
  <circle cx="16" cy="16" r="4.2" stroke="#161614" stroke-width="2"/>
</svg>"""


def load_config() -> dict:
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))


def parse_frontmatter(raw: str) -> tuple[dict, str]:
    raw = raw.lstrip("\ufeff")
    if not raw.startswith("---"):
        return {}, raw
    parts = raw.split("---", 2)
    if len(parts) < 3:
        return {}, raw
    meta_block, body = parts[1].strip(), parts[2].strip()
    meta: dict[str, object] = {}
    for line in meta_block.splitlines():
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        k = k.strip().lower()
        v = v.strip().strip('"').strip("'")
        if v.lower() in ("true", "false"):
            meta[k] = v.lower() == "true"
        else:
            meta[k] = v
    return meta, body


def render_inline(text: str) -> str:
    text = html.escape(text, quote=False)
    # Images ![alt](url)
    text = re.sub(
        r"!\[([^\]]*)\]\(([^)]+)\)",
        lambda m: f'<img src="{html.escape(m.group(2), quote=True)}" alt="{html.escape(m.group(1), quote=True)}" loading="lazy">',
        text,
    )
    # Links [label](url)
    text = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        lambda m: f'<a href="{html.escape(m.group(2), quote=True)}">{m.group(1)}</a>',
        text,
    )
    # Inline code
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    # Bold then italic
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", text)
    return text


def render_markdown(md: str) -> str:
    lines = md.splitlines()
    out: list[str] = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Fenced code block
        if stripped.startswith("```"):
            code_lines: list[str] = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            out.append(f"<pre><code>{html.escape(chr(10).join(code_lines))}</code></pre>")
            continue

        # Headings
        m_h = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if m_h:
            level = min(len(m_h.group(1)), 4)
            out.append(f"<h{level}>{render_inline(m_h.group(2))}</h{level}>")
            i += 1
            continue

        # Blockquote
        if stripped.startswith(">"):
            bq: list[str] = []
            while i < n and lines[i].strip().startswith(">"):
                bq.append(lines[i].strip().lstrip(">").strip())
                i += 1
            out.append(f"<blockquote><p>{render_inline(' '.join(bq))}</p></blockquote>")
            continue

        # Markdown Table
        if "|" in stripped and i + 1 < n and re.match(r"^\|?[\s:-]+\|[\s|:-]+$", lines[i + 1].strip()):
            header_cells = [c.strip() for c in stripped.strip("|").split("|")]
            i += 2
            rows: list[list[str]] = []
            while i < n and "|" in lines[i].strip() and lines[i].strip():
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            thead = "".join(f"<th>{render_inline(c)}</th>" for c in header_cells)
            tbody = "".join(
                "<tr>" + "".join(f"<td>{render_inline(c)}</td>" for c in r) + "</tr>"
                for r in rows
            )
            out.append(f'<div class="table-wrap"><table><thead><tr>{thead}</tr></thead><tbody>{tbody}</tbody></table></div>')
            continue

        # Unordered list
        if re.match(r"^[-*]\s+", stripped):
            items: list[str] = []
            while i < n and re.match(r"^[-*]\s+", lines[i].strip()):
                items.append(re.sub(r"^[-*]\s+", "", lines[i].strip()))
                i += 1
            out.append("<ul>" + "".join(f"<li>{render_inline(it)}</li>" for it in items) + "</ul>")
            continue

        # Ordered list
        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < n and re.match(r"^\d+\.\s+", lines[i].strip()):
                items.append(re.sub(r"^\d+\.\s+", "", lines[i].strip()))
                i += 1
            out.append("<ol>" + "".join(f"<li>{render_inline(it)}</li>" for it in items) + "</ol>")
            continue

        # Paragraph
        para: list[str] = []
        while (
            i < n
            and lines[i].strip()
            and not lines[i].strip().startswith(("#", ">", "```"))
            and not re.match(r"^[-*]\s+", lines[i].strip())
            and not re.match(r"^\d+\.\s+", lines[i].strip())
        ):
            para.append(lines[i].strip())
            i += 1
        out.append(f"<p>{render_inline(' '.join(para))}</p>")

    return "\n".join(out)


def render_newsletter_box(cfg: dict) -> str:
    mon = cfg["monetization"]
    action = mon.get("newsletter_action_url", "").strip()
    if action:
        form_html = f"""<form class="newsletter-form" action="{html.escape(action, quote=True)}" method="post" target="_blank">
          <input type="email" name="email" placeholder="you@domain.com" required aria-label="Email address">
          <button class="btn" type="submit">Subscribe</button>
        </form>"""
    else:
        email = html.escape(cfg["contact_email"], quote=True)
        form_html = f"""<p style="margin-bottom:12px;">Email dispatches are launching soon. Want to be on the first send list?</p>
        <a class="btn" href="mailto:{email}?subject=Subscribe%20to%20Toroidal.life">Join via Email</a>"""
    return f"""<section class="callout-box" id="subscribe">
      <h3>Get New Dispatches Directly</h3>
      <p>Primary-data breakdowns on markets, regulatory shakeouts, and toroidal cosmology. No spam, no daily filler.</p>
      {form_html}
    </section>"""


def render_sponsor_box(cfg: dict) -> str:
    mon = cfg["monetization"]
    email = html.escape(cfg["contact_email"], quote=True)
    return f"""<section class="callout-box">
      <h3>{html.escape(mon["sponsor_cta_title"])}</h3>
      <p>{html.escape(mon["sponsor_cta_body"])}</p>
      <a class="btn" href="mailto:{email}?subject=Sponsorship%20Inquiry%20-%20Toroidal.life">Inquire About Sponsorship</a>
    </section>"""


def page_shell(
    cfg: dict,
    *,
    title: str,
    description: str,
    canonical_path: str,
    body_html: str,
    active_nav: str = "",
    allow_ads: bool = True,
    extra_head: str = "",
) -> str:
    base_url = cfg["base_url"].rstrip("/")
    canonical = f"{base_url}{canonical_path}"
    full_title = f"{title} | {cfg['site_name']}" if title != cfg["site_name"] else title
    ad_head = cfg["monetization"].get("display_ads_head_html", "") if allow_ads else ""

    nav_links = []
    for cat in cfg["categories"]:
        cls = ' class="active"' if active_nav == cat["slug"] else ""
        nav_links.append(f'<a href="/{cat["slug"]}/"{cls}>{html.escape(cat["name"])}</a>')
    about_cls = ' class="active"' if active_nav == "about" else ""
    nav_links.append(f'<a href="/about/"{about_cls}>About &amp; Sponsor</a>')
    nav_links.append('<a href="#subscribe" class="nav-cta">Subscribe</a>')

    year = dt.date.today().year
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(full_title)}</title>
  <meta name="description" content="{html.escape(description, quote=True)}">
  <link rel="canonical" href="{html.escape(canonical, quote=True)}">
  <link rel="alternate" type="application/rss+xml" title="{html.escape(cfg['site_name'])} RSS" href="/feed.xml">
  <meta property="og:title" content="{html.escape(full_title, quote=True)}">
  <meta property="og:description" content="{html.escape(description, quote=True)}">
  <meta property="og:url" content="{html.escape(canonical, quote=True)}">
  <meta property="og:site_name" content="{html.escape(cfg['site_name'], quote=True)}">
  <meta property="og:type" content="website">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="stylesheet" href="/assets/style.css">
  {ad_head}
  {extra_head}
</head>
<body>
  <header class="site-header">
    <div class="container header-inner">
      <a class="brand" href="/">{TORUS_SVG}<span>{html.escape(cfg['site_name'])}</span></a>
      <nav class="site-nav" aria-label="Primary">{"".join(nav_links)}</nav>
    </div>
  </header>
  <main>
    {body_html}
  </main>
  <footer class="site-footer">
    <div class="container footer-inner">
      <div>&copy; {year} {html.escape(cfg['author'])} &middot; {html.escape(cfg['site_name'])}</div>
      <div>
        <a href="/feed.xml">RSS Feed</a> &middot;
        <a href="/about/">About &amp; Sponsorship</a> &middot;
        <a href="mailto:{html.escape(cfg['contact_email'], quote=True)}">Contact</a>
      </div>
    </div>
  </footer>
</body>
</html>
"""


def load_posts(cfg: dict) -> list[dict]:
    cat_map = {c["slug"]: c["name"] for c in cfg["categories"]}
    posts: list[dict] = []
    for path in sorted(POSTS_DIR.glob("*.md")):
        meta, body = parse_frontmatter(path.read_text(encoding="utf-8"))
        slug = re.sub(r"^\d{4}-\d{2}-\d{2}-", "", path.stem)
        date_str = str(meta.get("date", "2026-12-11"))
        cat_slug = str(meta.get("category", "loops"))
        posts.append(
            {
                "slug": slug,
                "url": f"/posts/{slug}/",
                "title": str(meta.get("title", slug.replace("-", " ").title())),
                "date": date_str,
                "category": cat_slug,
                "category_name": cat_map.get(cat_slug, cat_slug.title()),
                "summary": str(meta.get("summary", "")),
                "ads": bool(meta.get("ads", True)),
                "tags": [t.strip() for t in str(meta.get("tags", "")).split(",") if t.strip()],
                "body_html": render_markdown(body),
            }
        )
    posts.sort(key=lambda p: (p["date"], p["slug"]), reverse=True)
    return posts


def render_post_card(p: dict) -> str:
    return f"""<article class="post-card">
      <div class="post-meta">
        <span class="badge">{html.escape(p['category_name'])}</span>
        <time datetime="{html.escape(p['date'])}">{html.escape(p['date'])}</time>
      </div>
      <h3><a href="{p['url']}">{html.escape(p['title'])}</a></h3>
      <p>{html.escape(p['summary'])}</p>
    </article>"""


def build() -> None:
    cfg = load_config()
    posts = load_posts(cfg)

    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    DIST_DIR.mkdir(parents=True)
    shutil.copytree(ASSETS_DIR, DIST_DIR / "assets")

    # GitHub Pages markers
    (DIST_DIR / "CNAME").write_text(cfg["domain"] + "\n", encoding="utf-8")
    (DIST_DIR / ".nojekyll").write_text("", encoding="utf-8")

    # 1. Homepage
    pillar_cards = "".join(
        f"""<a class="pillar-card" href="/{c['slug']}/">
          <h3>{html.escape(c['name'])}</h3>
          <p>{html.escape(c['description'])}</p>
        </a>"""
        for c in cfg["categories"]
    )
    latest_cards = "".join(render_post_card(p) for p in posts)
    home_body = f"""<section class="hero">
      <div class="container">
        <div class="hero-eyebrow">Independent Research &amp; Field Notes</div>
        <h1>Closed loops, circulation, and collapse—from regulated markets to cosmology.</h1>
        <p>{html.escape(cfg['tagline'])}</p>
      </div>
    </section>
    <section class="container">
      <div class="pillars">{pillar_cards}</div>
      <div class="section-head">
        <h2>Latest Dispatches</h2>
        <a href="/feed.xml">RSS</a>
      </div>
      <div class="post-list">{latest_cards}</div>
      {render_newsletter_box(cfg)}
    </section>"""

    (DIST_DIR / "index.html").write_text(
        page_shell(
            cfg,
            title=cfg["site_name"],
            description=cfg["tagline"],
            canonical_path="/",
            body_html=home_body,
        ),
        encoding="utf-8",
    )

    # 2. Category pages
    for cat in cfg["categories"]:
        cat_posts = [p for p in posts if p["category"] == cat["slug"]]
        cards = "".join(render_post_card(p) for p in cat_posts) or "<p>First dispatches coming soon.</p>"
        allow_cat_ads = cat["slug"] != "markets"
        cat_body = f"""<section class="hero">
          <div class="container">
            <div class="hero-eyebrow">Section</div>
            <h1>{html.escape(cat['name'])}</h1>
            <p>{html.escape(cat['description'])}</p>
          </div>
        </section>
        <section class="container" style="padding-top:32px;">
          <div class="post-list">{cards}</div>
          {render_newsletter_box(cfg)}
        </section>"""
        out_dir = DIST_DIR / cat["slug"]
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "index.html").write_text(
            page_shell(
                cfg,
                title=cat["name"],
                description=cat["description"],
                canonical_path=f"/{cat['slug']}/",
                body_html=cat_body,
                active_nav=cat["slug"],
                allow_ads=allow_cat_ads,
            ),
            encoding="utf-8",
        )

    # 3. Post pages
    for p in posts:
        json_ld = json.dumps(
            {
                "@context": "https://schema.org",
                "@type": "Article",
                "headline": p["title"],
                "description": p["summary"],
                "datePublished": p["date"],
                "author": {"@type": "Person", "name": cfg["author"]},
                "publisher": {"@type": "Organization", "name": cfg["site_name"]},
                "mainEntityOfPage": f"{cfg['base_url'].rstrip('/')}{p['url']}",
            }
        )
        extra_head = f'<script type="application/ld+json">{json_ld}</script>'
        ad_slot = ""
        if p["ads"] and cfg["monetization"].get("display_ads_slot_html"):
            ad_slot = f'<div class="ad-slot">{cfg["monetization"]["display_ads_slot_html"]}</div>'
        elif not p["ads"]:
            ad_slot = render_sponsor_box(cfg)

        post_body = f"""<article class="prose-container">
          <header class="article-header">
            <div class="post-meta">
              <a class="badge" href="/{p['category']}/">{html.escape(p['category_name'])}</a>
              <time datetime="{html.escape(p['date'])}">{html.escape(p['date'])}</time>
              <span>By {html.escape(cfg['author'])}</span>
            </div>
            <h1>{html.escape(p['title'])}</h1>
            <p class="article-summary">{html.escape(p['summary'])}</p>
          </header>
          <div class="article-body">
            {p['body_html']}
          </div>
          {ad_slot}
          {render_newsletter_box(cfg)}
        </article>"""
        out_dir = DIST_DIR / "posts" / p["slug"]
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "index.html").write_text(
            page_shell(
                cfg,
                title=p["title"],
                description=p["summary"],
                canonical_path=p["url"],
                body_html=post_body,
                active_nav=p["category"],
                allow_ads=p["ads"],
                extra_head=extra_head,
            ),
            encoding="utf-8",
        )

    # 4. About & Sponsorship page
    about_body = f"""<article class="prose-container">
      <header class="article-header">
        <div class="post-meta"><span class="badge">About</span></div>
        <h1>About Toroidal.life</h1>
        <p class="article-summary">Primary-data market structure, regulatory economics, and toroidal cosmology—written by {html.escape(cfg['author'])}.</p>
      </header>
      <div class="article-body">
        <p>Toroidal.life explores a single structural pattern across seemingly unrelated fields: closed loops, circulation, bottlenecks, and collapse. Whether looking at federal licensing walls wiping out small operators in regulated markets or closed-loop geometry in cosmology, the same feedback mechanics show up over and over.</p>
        <h2>Background</h2>
        <p>Built from 15 years of hands-on experience inside regulated supply chains and the hemp/cannabis industry, combined with independent quantitative work in U.S. macroeconomics and toroidal physics. Every market piece is anchored to primary public filings, federal agencies, and verifiable state records—never recycled press releases.</p>
        <h2>Direct Sponsorships &amp; Partnerships</h2>
        <p>Mainstream ad platforms restrict compliant B2B operators across cannabis, hemp, and adjacent industries. Toroidal.life offers direct banner placements, dedicated newsletter sponsorships, and custom research briefs for law firms, CPAs, compliance labs, equipment suppliers, and data vendors looking to reach real industry decision-makers.</p>
      </div>
      {render_sponsor_box(cfg)}
      {render_newsletter_box(cfg)}
    </article>"""
    about_dir = DIST_DIR / "about"
    about_dir.mkdir(parents=True, exist_ok=True)
    (about_dir / "index.html").write_text(
        page_shell(
            cfg,
            title="About & Sponsorship",
            description="About Toroidal.life and direct B2B sponsorship opportunities.",
            canonical_path="/about/",
            body_html=about_body,
            active_nav="about",
            allow_ads=False,
        ),
        encoding="utf-8",
    )

    # 5. RSS feed
    base_url = cfg["base_url"].rstrip("/")
    rss_items = "\n".join(
        f"""    <item>
      <title>{html.escape(p['title'])}</title>
      <link>{base_url}{p['url']}</link>
      <guid>{base_url}{p['url']}</guid>
      <pubDate>{dt.datetime.strptime(p['date'], '%Y-%m-%d').strftime('%a, %d %b %Y 12:00:00 +0000')}</pubDate>
      <description>{html.escape(p['summary'])}</description>
    </item>"""
        for p in posts
    )
    rss = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>{html.escape(cfg['site_name'])}</title>
    <link>{base_url}/</link>
    <description>{html.escape(cfg['tagline'])}</description>
{rss_items}
  </channel>
</rss>
"""
    (DIST_DIR / "feed.xml").write_text(rss, encoding="utf-8")

    # 6. Sitemap & robots.txt
    urls = ["/", "/about/"] + [f"/{c['slug']}/" for c in cfg["categories"]] + [p["url"] for p in posts]
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(f"  <url><loc>{base_url}{u}</loc></url>" for u in urls)
        + "\n</urlset>\n"
    )
    (DIST_DIR / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    (DIST_DIR / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {base_url}/sitemap.xml\n", encoding="utf-8")
    print(f"Built {len(posts)} posts into {DIST_DIR}")


if __name__ == "__main__":
    build()
