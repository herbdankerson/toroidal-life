#!/usr/bin/env python3
"""Nature x Futura-Sciences editorial static site generator for Toroidal.life."""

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
CSS_VERSION = "v4"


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
    full_title = f"{title} | {cfg['site_name']}" if title != cfg["site_name"] else f"{cfg['site_name']} — Science, Cosmology & Data Journal"
    ad_head = cfg["monetization"].get("display_ads_head_html", "") if allow_ads else ""

    main_cats = [c for c in cfg["categories"] if not c.get("isolated")]
    iso_cats = [c for c in cfg["categories"] if c.get("isolated")]

    primary_links = []
    for c in main_cats:
        cls = f"c-{c['slug']} active" if active_nav == c["slug"] else f"c-{c['slug']}"
        primary_links.append(f'<a href="/{c["slug"]}/" class="{cls}">{html.escape(c["name"])}</a>')

    sec_links = []
    for c in iso_cats:
        cls = "active" if active_nav == c["slug"] else ""
        sec_links.append(f'<a href="/{c["slug"]}/" class="{cls}">{html.escape(c["name"])}</a>')

    year = dt.date.today().year
    theme_script = """<script>
      (function(){
        var t = localStorage.getItem('tl-theme');
        if (t === 'dark') document.documentElement.setAttribute('data-theme', 'dark');
      })();
      function toggleTheme(){
        var el = document.documentElement;
        var next = el.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
        if (next === 'dark') el.setAttribute('data-theme', 'dark'); else el.removeAttribute('data-theme');
        localStorage.setItem('tl-theme', next);
      }
    </script>"""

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
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600;700&family=Newsreader:ital,opsz,wght@0,6..72,500;0,6..72,600;0,6..72,700;1,6..72,400&display=swap" rel="stylesheet">
  <meta property="og:title" content="{html.escape(full_title, quote=True)}">
  <meta property="og:description" content="{html.escape(description, quote=True)}">
  <meta property="og:url" content="{html.escape(canonical, quote=True)}">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="stylesheet" href="/assets/style.css?{CSS_VERSION}">
  {theme_script}
  {ad_head}
  {extra_head}
</head>
<body>
  <div class="utility-bar">
    <div class="container utility-inner">
      <div>Independent Science, Cosmology &amp; Primary Data</div>
      <div class="utility-links">
        <a href="/about/">About</a>
        <a href="/feed.xml">RSS</a>
        <button class="theme-btn" type="button" onclick="toggleTheme()">Light / Dark</button>
      </div>
    </div>
  </div>
  <header class="masthead">
    <div class="container">
      <div class="masthead-top">
        <a class="wordmark" href="/">toroidal<span>.</span>life</a>
        <div class="masthead-tagline">{html.escape(cfg['tagline'])}</div>
      </div>
      <nav class="section-nav" aria-label="Primary">
        <div class="nav-primary">{"".join(primary_links)}</div>
        <div class="nav-secondary">{"".join(sec_links)}</div>
      </nav>
    </div>
  </header>
  <main>{body_html}</main>
  <footer class="site-footer">
    <div class="container footer-inner">
      <div>&copy; {year} {html.escape(cfg['author'])} &middot; TOROIDAL.LIFE</div>
      <div>
        <a href="/cosmology/">Cosmology</a> &middot;
        <a href="/macro/">Macro &amp; Data</a> &middot;
        <a href="/loops/">Systems</a> &middot;
        <a href="/cannabis/">Cannabis Notes</a> &middot;
        <a href="/llms.txt">llms.txt</a> &middot;
        <a href="/feed.xml">RSS</a>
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
                "cover": str(meta.get("cover", "/assets/images/photo-cosmology.jpg")),
                "credit": str(meta.get("credit", "")),
                "stats": parse_stats(str(meta.get("stats", ""))),
                "summary": str(meta.get("summary", "")),
                "audio": str(meta.get("audio", "")),
                "audio_title": str(meta.get("audio_title", "Audio Deep Dive")),
                "pdf": str(meta.get("pdf", "")),
                "lean": str(meta.get("lean", "")),
                "read_min": read_min,
                "ads": ads_flag,
                "body_html": render_markdown(body),
            }
        )
    posts.sort(key=lambda p: (p["date"], p["slug"]), reverse=True)
    return posts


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


def render_ed_story(p: dict) -> str:
    return f"""<article class="ed-story">
      <a class="photo-frame" href="{p['url']}">
        <img src="{html.escape(p['cover'], quote=True)}" alt="{html.escape(p['title'], quote=True)}" loading="lazy">
      </a>
      <span class="kicker k-{p['category']}">{html.escape(p['category_name'])}</span>
      <h3><a href="{p['url']}">{html.escape(p['title'])}</a></h3>
      <p>{html.escape(p['summary'])}</p>
      <div class="byline">{html.escape(p['date'])} &middot; {p['read_min']} min read</div>
    </article>"""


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

    # 1. Homepage (Nature x Futura asymmetric mosaic + 3-col band + Dark Data Ledger)
    lead = next((p for p in main_posts if p["featured"]), main_posts[0] if main_posts else None)
    wire_items = "".join(
        f"""<article class="wire-item">
          <span class="kicker k-{p['category']}">{html.escape(p['category_name'])}</span>
          <h3><a href="{p['url']}">{html.escape(p['title'])}</a></h3>
          <p>{html.escape(p['summary'])}</p>
          <div class="byline">{html.escape(p['date'])} &middot; {p['read_min']} min</div>
        </article>"""
        for p in main_posts
    )

    hero_html = ""
    if lead:
        credit_html = f'<div class="photo-credit">{html.escape(lead["credit"])}</div>' if lead["credit"] else ""
        hero_html = f"""<section class="container">
          <div class="front-mosaic">
            <article class="hero-story">
              <a class="photo-frame" href="{lead['url']}">
                <img src="{html.escape(lead['cover'], quote=True)}" alt="{html.escape(lead['title'], quote=True)}">
              </a>
              {credit_html}
              <span class="kicker k-{lead['category']}">{html.escape(lead['category_name'])} &middot; Feature</span>
              <h1><a href="{lead['url']}">{html.escape(lead['title'])}</a></h1>
              <p class="hero-deck">{html.escape(lead['summary'])}</p>
              <div class="byline">By {html.escape(cfg['author'])} &middot; {html.escape(lead['date'])} &middot; {lead['read_min']} min read</div>
            </article>
            <aside>
              <h2 class="wire-rail-title">Latest Dispatches</h2>
              {wire_items}
            </aside>
          </div>
        </section>"""

    ed_cards = "".join(render_ed_story(p) for p in main_posts)
    home_body = f"""{hero_html}
    <section class="container band">
      <div class="band-header">
        <h2>Research &amp; Analysis</h2>
        <a href="/feed.xml" class="byline">RSS Feed &rarr;</a>
      </div>
      <div class="editorial-grid">{ed_cards}</div>
    </section>
    <section class="data-band">
      <div class="container">
        <div class="data-band-head">
          <h2>Primary Data Ledger</h2>
          <span>Verified Federal &amp; Structural Benchmarks</span>
        </div>
        <div class="ledger-grid">
          <div class="ledger-item">
            <div class="ledger-val">8,082 &rarr; 4,641</div>
            <div class="ledger-lbl">FDIC-insured U.S. banks (2000–2023)</div>
          </div>
          <div class="ledger-item" style="border-left-color:#10b981;">
            <div class="ledger-val">181 &rarr; ~5/yr</div>
            <div class="ledger-lbl">New U.S. bank charters post-Dodd-Frank</div>
          </div>
          <div class="ledger-item" style="border-left-color:#f59e0b;">
            <div class="ledger-val">$11.8M &rarr; $29.6M</div>
            <div class="ledger-lbl">Initial capital floor to launch a bank</div>
          </div>
          <div class="ledger-item" style="border-left-color:#60a5fa;">
            <div class="ledger-val">105.0x Gap</div>
            <div class="ledger-lbl">Lunar vacuum vs. Earth air regolith range</div>
          </div>
        </div>
      </div>
    </section>"""

    (DIST_DIR / "index.html").write_text(
        page_shell(cfg, title=cfg["site_name"], description=cfg["tagline"], canonical_path="/", body_html=home_body),
        encoding="utf-8",
    )

    # 2. Category pages
    for cat in cfg["categories"]:
        cat_posts = [p for p in posts if p["category"] == cat["slug"]]
        cards = "".join(render_ed_story(p) for p in cat_posts) or "<p>First dispatches coming soon.</p>"
        eyebrow = "Separate Personal Archive" if cat.get("isolated") else "Journal Section"
        cat_body = f"""<section class="cat-banner">
          <div class="container">
            <span class="kicker k-{cat['slug']}">{eyebrow}</span>
            <h1>{html.escape(cat['name'])}</h1>
            <p>{html.escape(cat['description'])}</p>
          </div>
        </section>
        <section class="container band" style="border-bottom:none;">
          <div class="editorial-grid">{cards}</div>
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

    # 3. Article pages (2-column Nature layout)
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
        rail_stats = "".join(
            f'<div class="rail-stat"><div class="rail-stat-val">{html.escape(v)}</div><div class="rail-stat-lbl">{html.escape(l)}</div></div>'
            for v, l in p["stats"]
        )
        rail_files = []
        if p["pdf"]:
            rail_files.append(f'<a class="rail-file-link" href="{html.escape(p["pdf"], quote=True)}" download>Download Technical Paper (PDF)</a>')
        if p["lean"]:
            rail_files.append(f'<a class="rail-file-link" href="{html.escape(p["lean"], quote=True)}" download>Inspect Lean 4.37.1 Proofs (.lean)</a>')
        if p["audio"]:
            rail_files.append(f'<a class="rail-file-link" href="{html.escape(p["audio"], quote=True)}" download>Download Audio Deep Dive (.m4a)</a>')
        rail_files_html = ""
        if rail_files:
            rail_files_html = f'<div class="rail-files"><div class="rail-title" style="margin-top:22px;">Research Files</div>{"".join(rail_files)}</div>'

        audio_html = ""
        if p["audio"]:
            audio_html = f"""<div class="audio-card">
              <div class="audio-card-head">
                <span class="audio-badge">Audio Briefing</span>
                <span class="audio-title">{html.escape(p['audio_title'])}</span>
              </div>
              <audio controls preload="metadata" src="{html.escape(p['audio'], quote=True)}">
                Your browser does not support embedded audio. <a href="{html.escape(p['audio'], quote=True)}">Download the recording</a>.
              </audio>
            </div>"""

        credit_html = f'<div class="photo-credit">{html.escape(p["credit"])}</div>' if p["credit"] else ""
        ad_slot = ""
        if p["ads"] and cfg["monetization"].get("display_ads_slot_html"):
            ad_slot = f'<div style="margin:28px 0;">{cfg["monetization"]["display_ads_slot_html"]}</div>'

        post_body = f"""<article class="container article-wrap">
          <header class="article-head">
            <a class="kicker k-{p['category']}" href="/{p['category']}/">{html.escape(p['category_name'])}</a>
            <h1>{html.escape(p['title'])}</h1>
            <p class="article-standfirst">{html.escape(p['summary'])}</p>
            <div class="byline">By {html.escape(cfg['author'])} &middot; Published {html.escape(p['date'])} &middot; {p['read_min']} min read</div>
          </header>
          <div class="article-layout">
            <div>
              <div class="photo-frame">
                <img src="{html.escape(p['cover'], quote=True)}" alt="{html.escape(p['title'], quote=True)}">
              </div>
              {credit_html}
              {audio_html}
              <div class="article-body">{p['body_html']}</div>
              {ad_slot}
            </div>
            <aside class="article-rail">
              <div class="rail-title">Key Figures</div>
              {rail_stats or '<div class="rail-stat-lbl">Primary-source dispatch</div>'}
              {rail_files_html}
              <div style="margin-top:20px;">
                <a class="byline" href="/{p['category']}/">&larr; Back to {html.escape(p['category_name'])}</a>
              </div>
            </aside>
          </div>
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
    about_body = f"""<article class="container article-wrap">
      <header class="article-head">
        <span class="kicker k-cosmology">About</span>
        <h1>About Toroidal.life</h1>
        <p class="article-standfirst">An independent science, cosmology, and primary-data journal maintained by {html.escape(cfg['author'])}.</p>
      </header>
      <div class="article-body" style="max-width:700px;">
        <p>Toroidal.life publishes research notes and primary-data audits across three core areas: toroidal cosmology, U.S. macroeconomic structure, and closed-loop physical and institutional systems.</p>
        <p>A separate, standalone corner (<a href="/cannabis/">Cannabis Notes</a>) tracks federal hemp legislation, DEA licensing shifts, and state cannabis market consolidation, drawing on 15 years inside the industry.</p>
      </div>
    </article>"""
    about_dir = DIST_DIR / "about"
    about_dir.mkdir(parents=True, exist_ok=True)
    (about_dir / "index.html").write_text(
        page_shell(cfg, title="About", description="About Toroidal.life.", canonical_path="/about/", body_html=about_body, active_nav="about", allow_ads=True),
        encoding="utf-8",
    )

    # 5. RSS, Sitemap, robots.txt & llms.txt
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
    robots = (
        "User-agent: *\nAllow: /\n\n"
        "User-agent: GPTBot\nAllow: /\n\n"
        "User-agent: ChatGPT-User\nAllow: /\n\n"
        "User-agent: ClaudeBot\nAllow: /\n\n"
        "User-agent: PerplexityBot\nAllow: /\n\n"
        "User-agent: Google-Extended\nAllow: /\n\n"
        f"Sitemap: {base_url}/sitemap.xml\n"
    )
    (DIST_DIR / "robots.txt").write_text(robots, encoding="utf-8")

    llms_lines = [
        f"# {cfg['site_name']}",
        "",
        f"> {cfg['tagline']}",
        "",
        f"Author: {cfg['author']} ({cfg['contact_email']})",
        "",
        "## Published Articles",
    ]
    for p in main_posts:
        llms_lines.append(f"- [{p['title']}]({base_url}{p['url']}): {p['summary']}")
    (DIST_DIR / "llms.txt").write_text("\n".join(llms_lines) + "\n", encoding="utf-8")
    print(f"Built {len(main_posts)} main posts + {len(posts) - len(main_posts)} isolated posts")


if __name__ == "__main__":
    build()
