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
CSS_VERSION = "v6"
INDEXNOW_KEY = "7f1e23f19c00ede5959030777ef4227b"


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
        if stripped == ":::gallery":
            gal_lines = []
            i += 1
            while i < n and lines[i].strip() != ":::":
                gal_lines.append(lines[i])
                i += 1
            i += 1
            out.append(f'<div class="photo-grid-2">{render_markdown(chr(10).join(gal_lines))}</div>')
            continue
        m_img = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", stripped)
        if m_img:
            alt_txt, src_url = m_img.group(1), m_img.group(2)
            caption_html = ""
            j = i + 1
            while j < n and not lines[j].strip():
                j += 1
            if j < n and lines[j].strip().startswith("*") and lines[j].strip().endswith("*") and not lines[j].strip().startswith("**") and len(lines[j].strip()) > 2:
                cap_raw = lines[j].strip()[1:-1].strip()
                caption_html = f"<figcaption>{render_inline(cap_raw)}</figcaption>"
                i = j + 1
            else:
                i += 1
            out.append(
                f'<figure class="editorial-figure">'
                f'<img src="{html.escape(src_url, quote=True)}" alt="{html.escape(alt_txt, quote=True)}" loading="lazy">'
                f'{caption_html}</figure>'
            )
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


def extract_images(md: str) -> list[tuple[str, str]]:
    """Extract (src, alt) pairs for all embedded Markdown images for JSON-LD and Google Image Sitemap."""
    imgs: list[tuple[str, str]] = []
    seen: set[str] = set()
    for m in re.finditer(r"!\[([^\]]*)\]\(([^)]+)\)", md):
        alt_txt, src = m.group(1).strip(), m.group(2).strip()
        if src not in seen:
            seen.add(src)
            imgs.append((src, alt_txt))
    return imgs


def extract_faqs(md: str) -> list[tuple[str, str]]:
    """Extract Q&A pairs under a '## Frequently asked questions' section for FAQPage JSON-LD."""
    m = re.search(r"^##\s+Frequently asked questions\s*$", md, re.I | re.M)
    if not m:
        return []
    sub = md[m.end():]
    next_h2 = re.search(r"^##\s+", sub, re.M)
    if next_h2:
        sub = sub[:next_h2.start()]
    faqs: list[tuple[str, str]] = []
    parts = re.split(r"^###\s+", sub, flags=re.M)
    for part in parts[1:]:
        lines = [l.strip() for l in part.strip().splitlines() if l.strip()]
        if len(lines) >= 2:
            q = lines[0]
            a = " ".join(lines[1:])
            a = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", a)
            a = re.sub(r"[`*]", "", a)
            faqs.append((q, a))
    return faqs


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
    og_type: str = "website",
    og_image: str = "/assets/images/photo-cosmology.jpg",
) -> str:
    base_url = cfg["base_url"].rstrip("/")
    canonical = f"{base_url}{canonical_path}"
    full_title = f"{title} | {cfg['site_name']}" if title != cfg["site_name"] else f"{cfg['site_name']} — Science, Cosmology & Data"
    og_img_abs = og_image if og_image.startswith("http") else f"{base_url}{og_image}"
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
  <meta property="og:site_name" content="{html.escape(cfg['site_name'], quote=True)}">
  <meta property="og:type" content="{html.escape(og_type, quote=True)}">
  <meta property="og:title" content="{html.escape(full_title, quote=True)}">
  <meta property="og:description" content="{html.escape(description, quote=True)}">
  <meta property="og:url" content="{html.escape(canonical, quote=True)}">
  <meta property="og:image" content="{html.escape(og_img_abs, quote=True)}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{html.escape(full_title, quote=True)}">
  <meta name="twitter:description" content="{html.escape(description, quote=True)}">
  <meta name="twitter:image" content="{html.escape(og_img_abs, quote=True)}">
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
        <a href="/llms.txt">llms.txt</a>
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
        <a href="/llms-full.txt">llms-full.txt</a> &middot;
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
        title = str(meta.get("title", slug.replace("-", " ").title()))
        seo_title = str(meta.get("seo_title", title))
        cover = str(meta.get("cover", "/assets/images/photo-cosmology.jpg"))
        og_image = str(meta.get("og_image", cover if not cover.endswith(".svg") else "/assets/images/photo-cosmology.jpg"))
        posts.append(
            {
                "slug": slug,
                "url": f"/posts/{slug}/",
                "title": title,
                "seo_title": seo_title,
                "date": str(meta.get("date", "2026-12-11")),
                "category": cat_slug,
                "category_name": cat_cfg["name"],
                "isolated": bool(cat_cfg.get("isolated", False)),
                "featured": bool(meta.get("featured", False)),
                "cover": cover,
                "og_image": og_image,
                "credit": str(meta.get("credit", "")),
                "stats": parse_stats(str(meta.get("stats", ""))),
                "summary": str(meta.get("summary", "")),
                "tags": str(meta.get("tags", "")),
                "audio": str(meta.get("audio", "")),
                "audio_title": str(meta.get("audio_title", "Audio Deep Dive")),
                "pdf": str(meta.get("pdf", "")),
                "lean": str(meta.get("lean", "")),
                "words": words,
                "read_min": read_min,
                "ads": ads_flag,
                "body_md": body,
                "faqs": extract_faqs(body),
                "images": extract_images(body),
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
    base_url = cfg["base_url"].rstrip("/")
    today_iso = dt.date.today().isoformat()

    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    DIST_DIR.mkdir(parents=True)
    shutil.copytree(ASSETS_DIR, DIST_DIR / "assets")
    (DIST_DIR / "CNAME").write_text(cfg["domain"] + "\n", encoding="utf-8")
    (DIST_DIR / ".nojekyll").write_text("", encoding="utf-8")
    (DIST_DIR / f"{INDEXNOW_KEY}.txt").write_text(INDEXNOW_KEY + "\n", encoding="utf-8")

    # 1. Homepage (Organization + WebSite JSON-LD)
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

    home_schema = json.dumps(
        [
            {
                "@context": "https://schema.org",
                "@type": "Organization",
                "name": cfg["site_name"],
                "url": f"{base_url}/",
                "founder": {"@type": "Person", "name": cfg["author"]},
                "email": cfg["contact_email"],
            },
            {
                "@context": "https://schema.org",
                "@type": "WebSite",
                "name": cfg["site_name"],
                "url": f"{base_url}/",
                "description": cfg["tagline"],
            },
        ]
    )
    (DIST_DIR / "index.html").write_text(
        page_shell(
            cfg,
            title=cfg["site_name"],
            description=cfg["tagline"],
            canonical_path="/",
            body_html=home_body,
            og_image=lead["og_image"] if lead else "/assets/images/photo-cosmology.jpg",
            extra_head=f'<script type="application/ld+json">{home_schema}</script>',
        ),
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

    # 3. Article pages (Article + BreadcrumbList + AudioObject + FAQPage JSON-LD)
    for p in posts:
        og_img_abs = p["og_image"] if p["og_image"].startswith("http") else f"{base_url}{p['og_image']}"
        ld_images = [og_img_abs] + [
            (src if src.startswith("http") else f"{base_url}{src}")
            for src, _ in p["images"]
            if (src if src.startswith("http") else f"{base_url}{src}") != og_img_abs
        ]
        article_ld: dict[str, object] = {
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": p["title"],
            "description": p["summary"],
            "image": ld_images if len(ld_images) > 1 else og_img_abs,
            "datePublished": p["date"],
            "dateModified": today_iso,
            "wordCount": p["words"],
            "author": {"@type": "Person", "name": cfg["author"]},
            "publisher": {"@type": "Organization", "name": cfg["site_name"], "url": f"{base_url}/"},
            "mainEntityOfPage": f"{base_url}{p['url']}",
        }
        if p["tags"]:
            article_ld["keywords"] = p["tags"]
        if p["audio"]:
            article_ld["associatedMedia"] = {
                "@type": "AudioObject",
                "name": p["audio_title"],
                "contentUrl": f"{base_url}{p['audio']}",
                "encodingFormat": "audio/mp4",
            }
        breadcrumb_ld = {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": cfg["site_name"], "item": f"{base_url}/"},
                {"@type": "ListItem", "position": 2, "name": p["category_name"], "item": f"{base_url}/{p['category']}/"},
                {"@type": "ListItem", "position": 3, "name": p["title"], "item": f"{base_url}{p['url']}"},
            ],
        }
        schemas: list[object] = [article_ld, breadcrumb_ld]
        if p["faqs"]:
            schemas.append(
                {
                    "@context": "https://schema.org",
                    "@type": "FAQPage",
                    "mainEntity": [
                        {
                            "@type": "Question",
                            "name": q,
                            "acceptedAnswer": {"@type": "Answer", "text": a},
                        }
                        for q, a in p["faqs"]
                    ],
                }
            )
        extra_head = (
            f'<meta property="article:published_time" content="{html.escape(p["date"], quote=True)}">\n'
            f'  <meta property="article:author" content="{html.escape(cfg["author"], quote=True)}">\n'
            f'  <script type="application/ld+json">{json.dumps(schemas)}</script>'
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

        from urllib.parse import quote
        threads_text = quote(f"{p['title']} — {base_url}{p['url']}")
        share_html = (
            f'<div class="rail-files"><div class="rail-title" style="margin-top:22px;">Share</div>'
            f'<a class="rail-file-link" href="https://www.threads.net/intent/post?text={threads_text}" target="_blank" rel="noopener noreferrer">Post to Threads &rarr;</a>'
            f'</div>'
        )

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
              {share_html}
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
                title=p["seo_title"],
                description=p["summary"],
                canonical_path=p["url"],
                body_html=post_body,
                active_nav=p["category"],
                allow_ads=p["ads"],
                og_type="article",
                og_image=p["og_image"],
                extra_head=extra_head,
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
        <p>Toroidal.life publishes research notes and primary-data audits across three core areas: <a href="/cosmology/">toroidal cosmology and first-principles physics</a>, <a href="/macro/">U.S. macroeconomic structure</a>, and <a href="/loops/">closed-loop physical and institutional systems</a>.</p>
        <p>Every physics and primary-data article pairs readable prose with reproducible code, downloadable technical PDFs, and machine-checked Lean 4 proofs where formal bounds apply.</p>
        <p>A separate, standalone corner (<a href="/cannabis/">Cannabis Notes</a>) tracks federal hemp legislation, DEA licensing shifts, and state cannabis market consolidation, drawing on 15 years inside the industry.</p>
      </div>
    </article>"""
    about_dir = DIST_DIR / "about"
    about_dir.mkdir(parents=True, exist_ok=True)
    (about_dir / "index.html").write_text(
        page_shell(cfg, title="About", description="About Toroidal.life — independent science, cosmology, and primary-data journal.", canonical_path="/about/", body_html=about_body, active_nav="about", allow_ads=True),
        encoding="utf-8",
    )

    # 5. RSS, Sitemap (with lastmod), robots.txt (all AI crawlers), llms.txt & llms-full.txt
    write_rss(DIST_DIR / "feed.xml", cfg, cfg["site_name"], main_posts)
    sitemap_urls: list[str] = []
    for u, lm in [("/", today_iso), ("/about/", today_iso)] + [(f"/{c['slug']}/", today_iso) for c in cfg["categories"]]:
        sitemap_urls.append(f"  <url><loc>{base_url}{u}</loc><lastmod>{lm}</lastmod></url>")
    for p in posts:
        img_tags = []
        for src, alt_txt in p["images"]:
            img_abs = src if src.startswith("http") else f"{base_url}{src}"
            cap_xml = f"<image:caption>{html.escape(alt_txt)}</image:caption>" if alt_txt else ""
            img_tags.append(f"    <image:image><image:loc>{html.escape(img_abs)}</image:loc>{cap_xml}</image:image>")
        if img_tags:
            sitemap_urls.append(
                f"  <url>\n    <loc>{base_url}{p['url']}</loc>\n    <lastmod>{today_iso}</lastmod>\n"
                + "\n".join(img_tags)
                + "\n  </url>"
            )
        else:
            sitemap_urls.append(f"  <url><loc>{base_url}{p['url']}</loc><lastmod>{p['date']}</lastmod></url>")
    sitemap_urls.append(f"  <url><loc>{base_url}/assets/papers/apollo-first-principles-audit.pdf</loc><lastmod>2026-12-31</lastmod></url>")
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'
        + "\n".join(sitemap_urls)
        + "\n</urlset>\n"
    )
    (DIST_DIR / "sitemap.xml").write_text(sitemap, encoding="utf-8")

    robots = (
        "User-agent: *\nAllow: /\n\n"
        "User-agent: GPTBot\nAllow: /\n\n"
        "User-agent: ChatGPT-User\nAllow: /\n\n"
        "User-agent: OAI-SearchBot\nAllow: /\n\n"
        "User-agent: ClaudeBot\nAllow: /\n\n"
        "User-agent: PerplexityBot\nAllow: /\n\n"
        "User-agent: Google-Extended\nAllow: /\n\n"
        "User-agent: CCBot\nAllow: /\n\n"
        "User-agent: Applebot-Extended\nAllow: /\n\n"
        "User-agent: meta-externalagent\nAllow: /\n\n"
        "User-agent: facebookexternalhit\nAllow: /\n\n"
        f"Sitemap: {base_url}/sitemap.xml\n"
    )
    (DIST_DIR / "robots.txt").write_text(robots, encoding="utf-8")

    llms_lines = [
        f"# {cfg['site_name']}",
        "",
        f"> {cfg['tagline']}",
        "",
        f"- Canonical URL: {base_url}/",
        f"- Author: {cfg['author']} ({cfg['contact_email']})",
        f"- Full plain-text digest for LLMs: {base_url}/llms-full.txt",
        f"- RSS Feed: {base_url}/feed.xml",
        f"- Sitemap: {base_url}/sitemap.xml",
        "",
        "## Sections",
    ]
    for c in cfg["categories"]:
        if not c.get("isolated"):
            llms_lines.append(f"- [{c['name']}]({base_url}/{c['slug']}/): {c['description']}")
    llms_lines += ["", "## Featured Research & Primary Artifacts"]
    for p in main_posts:
        llms_lines.append(f"- [{p['title']}]({base_url}{p['url']}) ({p['date']}): {p['summary']}")
        if p["pdf"]:
            llms_lines.append(f"  - Technical Paper (PDF): {base_url}{p['pdf']}")
        if p["lean"]:
            llms_lines.append(f"  - Formal Proof (Lean 4.37.1): {base_url}{p['lean']}")
        if p["audio"]:
            llms_lines.append(f"  - Audio Deep Dive: {base_url}{p['audio']}")
    llms_lines += [
        "",
        "## Citation & Reuse Guidance",
        "- All physics audits include exact equations, reproducible Python parameters, and machine-checked Lean 4.37.1 bounds where applicable.",
        "- Cite the canonical article URL on toroidal.life alongside the primary scientific sources linked in each dispatch.",
    ]
    (DIST_DIR / "llms.txt").write_text("\n".join(llms_lines) + "\n", encoding="utf-8")

    # llms-full.txt: full plain-Markdown text of all main articles for direct LLM ingestion
    full_lines = [
        f"# {cfg['site_name']} — Full Research Digest",
        "",
        f"Source: {base_url}/ | Author: {cfg['author']} | Updated: {today_iso}",
        "",
    ]
    for p in main_posts:
        full_lines.append(f"## {p['title']}")
        full_lines.append(f"URL: {base_url}{p['url']} | Date: {p['date']} | Section: {p['category_name']}")
        full_lines.append("")
        full_lines.append(p["body_md"])
        full_lines.append("")
    (DIST_DIR / "llms-full.txt").write_text("\n".join(full_lines) + "\n", encoding="utf-8")

    print(f"Built {len(main_posts)} main posts + {len(posts) - len(main_posts)} isolated posts (with FAQPage JSON-LD, llms.txt, llms-full.txt, IndexNow)")


if __name__ == "__main__":
    build()
