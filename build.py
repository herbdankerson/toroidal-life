#!/usr/bin/env python3
"""Dark-mode research & data journal static site generator for Toroidal.life."""

from __future__ import annotations

import datetime as dt
import html
import json
import math
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
POSTS_DIR = ROOT / "posts"
ASSETS_DIR = ROOT / "assets"
DIST_DIR = ROOT / "dist"
CONFIG_PATH = ROOT / "site.config.json"

TORUS_SVG = """<svg width="24" height="24" viewBox="0 0 32 32" fill="none" aria-hidden="true">
  <circle cx="16" cy="16" r="13.5" stroke="#eef1f6" stroke-width="1.8"/>
  <ellipse cx="16" cy="16" rx="13.5" ry="5.8" stroke="#e5a443" stroke-width="1.6"/>
  <circle cx="16" cy="16" r="4" stroke="#5da9e9" stroke-width="1.8"/>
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
    text = re.sub(
        r"!\[([^\]]*)\]\(([^)]+)\)",
        lambda m: f'<img src="{html.escape(m.group(2), quote=True)}" alt="{html.escape(m.group(1), quote=True)}" loading="lazy">',
        text,
    )
    text = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        lambda m: f'<a href="{html.escape(m.group(2), quote=True)}">{m.group(1)}</a>',
        text,
    )
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", text)
    return text


def render_markdown(md: str) -> str:
    lines = md.splitlines()
    out: list[str] = []
    i = 0
    n = len(lines)
    while i < n:
        stripped = lines[i].strip()
        if not stripped:
            i += 1
            continue
        if stripped.startswith("```"):
            code_lines = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            out.append(f"<pre><code>{html.escape(chr(10).join(code_lines))}</code></pre>")
            continue
        m_h = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if m_h:
            level = min(len(m_h.group(1)), 4)
            out.append(f"<h{level}>{render_inline(m_h.group(2))}</h{level}>")
            i += 1
            continue
        if stripped.startswith(">"):
            bq = []
            while i < n and lines[i].strip().startswith(">"):
                bq.append(lines[i].strip().lstrip(">").strip())
                i += 1
            out.append(f"<blockquote><p>{render_inline(' '.join(bq))}</p></blockquote>")
            continue
        if "|" in stripped and i + 1 < n and re.match(r"^\|?[\s:-]+\|[\s|:-]+$", lines[i + 1].strip()):
            header_cells = [c.strip() for c in stripped.strip("|").split("|")]
            i += 2
            rows = []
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
        if re.match(r"^[-*]\s+", stripped):
            items = []
            while i < n and re.match(r"^[-*]\s+", lines[i].strip()):
                items.append(re.sub(r"^[-*]\s+", "", lines[i].strip()))
                i += 1
            out.append("<ul>" + "".join(f"<li>{render_inline(it)}</li>" for it in items) + "</ul>")
            continue
        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < n and re.match(r"^\d+\.\s+", lines[i].strip()):
                items.append(re.sub(r"^\d+\.\s+", "", lines[i].strip()))
                i += 1
            out.append("<ol>" + "".join(f"<li>{render_inline(it)}</li>" for it in items) + "</ol>")
            continue
        para = []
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


def parse_stats(raw_stats: str) -> list[tuple[str, str]]:
    out = []
    for chunk in raw_stats.split(";"):
        if "|" in chunk:
            val, lbl = chunk.split("|", 1)
            out.append((val.strip(), lbl.strip()))
    return out


def render_stats(stats: list[tuple[str, str]]) -> str:
    if not stats:
        return ""
    cells = "".join(
        f'<div class="stat-cell"><div class="stat-val">{html.escape(v)}</div><div class="stat-lbl">{html.escape(l)}</div></div>'
        for v, l in stats
    )
    return f'<div class="stat-strip">{cells}</div>'


def render_quiet_strip(cfg: dict) -> str:
    action = cfg["monetization"].get("newsletter_action_url", "").strip()
    if action:
        ctrl = f"""<form class="newsletter-form" action="{html.escape(action, quote=True)}" method="post" target="_blank">
          <input type="email" name="email" placeholder="you@domain.com" required aria-label="Email">
          <button class="btn-outline" type="submit">Follow</button>
        </form>"""
    else:
        ctrl = '<a class="btn-outline" href="/feed.xml">RSS Feed</a>'
    return f"""<aside class="quiet-strip">
      <div>
        <h3>Follow New Research Notes</h3>
        <p>Primary data, toroidal models, and occasional long-form dispatches—zero spam.</p>
      </div>
      {ctrl}
    </aside>"""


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
    full_title = f"{title} — {cfg['site_name']}" if title != cfg["site_name"] else cfg["site_name"]
    ad_head = cfg["monetization"].get("display_ads_head_html", "") if allow_ads else ""

    main_cats = [c for c in cfg["categories"] if not c.get("isolated")]
    iso_cats = [c for c in cfg["categories"] if c.get("isolated")]

    nav_parts = []
    for c in main_cats:
        cls = ' class="active"' if active_nav == c["slug"] else ""
        nav_parts.append(f'<a href="/{c["slug"]}/"{cls}>{html.escape(c["name"])}</a>')
    about_cls = ' class="active"' if active_nav == "about" else ""
    nav_parts.append(f'<a href="/about/"{about_cls}>About</a>')
    if iso_cats:
        nav_parts.append('<span class="nav-divider" aria-hidden="true"></span>')
        for c in iso_cats:
            cls = "nav-isolated active" if active_nav == c["slug"] else "nav-isolated"
            nav_parts.append(f'<a href="/{c["slug"]}/" class="{cls}">{html.escape(c["name"])}</a>')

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
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600;700&family=Newsreader:ital,opsz,wght@0,6..72,500;0,6..72,600;1,6..72,400&display=swap" rel="stylesheet">
  <meta property="og:title" content="{html.escape(full_title, quote=True)}">
  <meta property="og:description" content="{html.escape(description, quote=True)}">
  <meta property="og:url" content="{html.escape(canonical, quote=True)}">
  <meta property="og:site_name" content="{html.escape(cfg['site_name'], quote=True)}">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="stylesheet" href="/assets/style.css">
  {ad_head}
  {extra_head}
</head>
<body>
  <header class="site-header">
    <div class="container header-inner">
      <a class="brand" href="/">{TORUS_SVG}<span>{html.escape(cfg['site_name'])}</span></a>
      <nav class="site-nav" aria-label="Primary">{"".join(nav_parts)}</nav>
    </div>
  </header>
  <main>{body_html}</main>
  <footer class="site-footer">
    <div class="container footer-inner">
      <div>&copy; {year} {html.escape(cfg['author'])} &middot; TOROIDAL.LIFE</div>
      <div>
        <a href="/feed.xml">RSS</a> &middot;
        <a href="/about/">About</a> &middot;
        <a href="/cannabis/">Cannabis Notes</a>
      </div>
    </div>
  </footer>
</body>
</html>
"""


def load_posts(cfg: dict) -> list[dict]:
    cat_map = {c["slug"]: c for c in cfg["categories"]}
    posts = []
    for path in sorted(POSTS_DIR.glob("*.md")):
        meta, body = parse_frontmatter(path.read_text(encoding="utf-8"))
        slug = re.sub(r"^\d{4}-\d{2}-\d{2}-", "", path.stem)
        cat_slug = str(meta.get("category", "loops"))
        cat_cfg = cat_map.get(cat_slug, {"name": cat_slug.title(), "isolated": False, "ads_allowed": True})
        words = len(body.split())
        read_min = max(1, math.ceil(words / 220))
        ads_flag = bool(meta.get("ads", True)) and bool(cat_cfg.get("ads_allowed", True))
        posts.append(
            {
                "slug": slug,
                "url": f"/posts/{slug}/",
                "title": str(meta.get("title", slug.replace("-", " ").title())),
                "date": str(meta.get("date", "2026-12-11")),
                "category": cat_slug,
                "category_name": cat_cfg["name"],
                "isolated": bool(cat_cfg.get("isolated", False)),
                "featured": bool(meta.get("featured", False)),
                "cover": str(meta.get("cover", "/assets/images/cover-cosmology.svg")),
                "stats": parse_stats(str(meta.get("stats", ""))),
                "summary": str(meta.get("summary", "")),
                "read_min": read_min,
                "ads": ads_flag,
                "body_html": render_markdown(body),
            }
        )
    posts.sort(key=lambda p: (p["date"], p["slug"]), reverse=True)
    return posts


def render_card(p: dict) -> str:
    return f"""<article class="card">
      <a class="card-thumb" href="{p['url']}">
        <img src="{html.escape(p['cover'], quote=True)}" alt="{html.escape(p['title'], quote=True)}" loading="lazy">
      </a>
      <div class="card-body">
        <div class="meta-row">
          <span class="pill">{html.escape(p['category_name'])}</span>
          <time datetime="{html.escape(p['date'])}">{html.escape(p['date'])}</time>
          <span>{p['read_min']} min</span>
        </div>
        <h3><a href="{p['url']}">{html.escape(p['title'])}</a></h3>
        <p>{html.escape(p['summary'])}</p>
      </div>
    </article>"""


def write_rss(path: Path, cfg: dict, title: str, posts: list[dict]) -> None:
    base_url = cfg["base_url"].rstrip("/")
    items = "\n".join(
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
    <title>{html.escape(title)}</title>
    <link>{base_url}/</link>
    <description>{html.escape(cfg['tagline'])}</description>
{items}
  </channel>
</rss>
"""
    path.write_text(rss, encoding="utf-8")


def build() -> None:
    cfg = load_config()
    posts = load_posts(cfg)
    main_posts = [p for p in posts if not p["isolated"]]

    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    DIST_DIR.mkdir(parents=True)
    shutil.copytree(ASSETS_DIR, DIST_DIR / "assets")
    (DIST_DIR / "CNAME").write_text(cfg["domain"] + "\n", encoding="utf-8")
    (DIST_DIR / ".nojekyll").write_text("", encoding="utf-8")

    # 1. Homepage (Lead feature + Editorial Grid, main journal only — zero isolated cannabis posts)
    lead = next((p for p in main_posts if p["featured"]), main_posts[0] if main_posts else None)
    rest = [p for p in main_posts if p is not lead]

    lead_html = ""
    if lead:
        lead_html = f"""<section class="container">
          <div class="lead-feature">
            <a class="lead-media" href="{lead['url']}">
              <img src="{html.escape(lead['cover'], quote=True)}" alt="{html.escape(lead['title'], quote=True)}">
            </a>
            <div class="lead-copy">
              <div class="meta-row">
                <span class="pill">{html.escape(lead['category_name'])}</span>
                <time datetime="{html.escape(lead['date'])}">{html.escape(lead['date'])}</time>
                <span>{lead['read_min']} min read</span>
              </div>
              <h1><a href="{lead['url']}">{html.escape(lead['title'])}</a></h1>
              <p>{html.escape(lead['summary'])}</p>
              {render_stats(lead['stats'])}
              <a class="btn-outline" href="{lead['url']}">Read Dispatch &rarr;</a>
            </div>
          </div>
        </section>"""

    grid_cards = "".join(render_card(p) for p in rest)
    home_body = f"""{lead_html}
    <section class="container">
      <div class="section-bar">
        <h2>Latest Research &amp; Data Notes</h2>
        <a href="/feed.xml" style="font-family:var(--font-mono);font-size:0.78rem;">RSS &rarr;</a>
      </div>
      <div class="card-grid">{grid_cards}</div>
      {render_quiet_strip(cfg)}
    </section>"""

    (DIST_DIR / "index.html").write_text(
        page_shell(cfg, title=cfg["site_name"], description=cfg["tagline"], canonical_path="/", body_html=home_body),
        encoding="utf-8",
    )

    # 2. Category pages
    for cat in cfg["categories"]:
        cat_posts = [p for p in posts if p["category"] == cat["slug"]]
        cards = "".join(render_card(p) for p in cat_posts) or '<p style="color:var(--ink-muted);">First notes publishing soon.</p>'
        eyebrow = "Separate Archive" if cat.get("isolated") else "Journal Section"
        cat_body = f"""<section class="cat-header">
          <div class="container">
            <div class="meta-row"><span class="pill">{eyebrow}</span></div>
            <h1>{html.escape(cat['name'])}</h1>
            <p>{html.escape(cat['description'])}</p>
          </div>
        </section>
        <section class="container" style="padding-top:32px;">
          <div class="card-grid">{cards}</div>
          {render_quiet_strip(cfg)}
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
                allow_ads=bool(cat.get("ads_allowed", True)),
            ),
            encoding="utf-8",
        )
        if cat.get("isolated"):
            write_rss(out_dir / "feed.xml", cfg, f"{cfg['site_name']} — {cat['name']}", cat_posts)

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
        ad_slot = ""
        if p["ads"] and cfg["monetization"].get("display_ads_slot_html"):
            ad_slot = f'<div class="ad-slot">{cfg["monetization"]["display_ads_slot_html"]}</div>'

        post_body = f"""<article class="prose-container">
          <header class="article-header">
            <div class="meta-row">
              <a class="pill" href="/{p['category']}/">{html.escape(p['category_name'])}</a>
              <time datetime="{html.escape(p['date'])}">{html.escape(p['date'])}</time>
              <span>{p['read_min']} min read</span>
              <span>By {html.escape(cfg['author'])}</span>
            </div>
            <h1>{html.escape(p['title'])}</h1>
            <p class="article-summary">{html.escape(p['summary'])}</p>
            {render_stats(p['stats'])}
          </header>
          <figure class="article-cover">
            <img src="{html.escape(p['cover'], quote=True)}" alt="{html.escape(p['title'], quote=True)}">
          </figure>
          <div class="article-body">{p['body_html']}</div>
          {ad_slot}
          {render_quiet_strip(cfg)}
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
                extra_head=f'<script type="application/ld+json">{json_ld}</script>',
            ),
            encoding="utf-8",
        )

    # 4. About page
    about_body = f"""<article class="prose-container">
      <header class="article-header">
        <div class="meta-row"><span class="pill">About</span></div>
        <h1>About Toroidal.life</h1>
        <p class="article-summary">An independent research notebook on closed-loop cosmology, U.S. macro data, and regulated market consolidation.</p>
      </header>
      <div class="article-body">
        <p>Toroidal.life is a personal research and data journal maintained by {html.escape(cfg['author'])}. The main journal focuses on toroidal cosmology, closed-loop systems, and primary-source federal economic data.</p>
        <p>A separate, standalone section (<a href="/cannabis/">Cannabis Notes</a>) tracks federal hemp legislation, DEA licensing shifts, and state-level cannabis market consolidation—drawing on 15 years inside the industry.</p>
        <p>Everything published here prioritizes verifiable numbers, clean geometry, and direct writing over hype.</p>
      </div>
      {render_quiet_strip(cfg)}
    </article>"""
    about_dir = DIST_DIR / "about"
    about_dir.mkdir(parents=True, exist_ok=True)
    (about_dir / "index.html").write_text(
        page_shell(
            cfg,
            title="About",
            description="About Toroidal.life — independent research on toroidal cosmology and primary-data economics.",
            canonical_path="/about/",
            body_html=about_body,
            active_nav="about",
            allow_ads=True,
        ),
        encoding="utf-8",
    )

    # 5. Main RSS & Sitemap
    write_rss(DIST_DIR / "feed.xml", cfg, cfg["site_name"], main_posts)
    base_url = cfg["base_url"].rstrip("/")
    urls = ["/", "/about/"] + [f"/{c['slug']}/" for c in cfg["categories"]] + [p["url"] for p in posts]
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(f"  <url><loc>{base_url}{u}</loc></url>" for u in urls)
        + "\n</urlset>\n"
    )
    (DIST_DIR / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    (DIST_DIR / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {base_url}/sitemap.xml\n", encoding="utf-8")
    print(f"Built {len(main_posts)} main posts + {len(posts) - len(main_posts)} isolated posts into {DIST_DIR}")


if __name__ == "__main__":
    build()
