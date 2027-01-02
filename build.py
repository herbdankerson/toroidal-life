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
CSS_VERSION = "v20"
INDEXNOW_KEY = "7f1e23f19c00ede5959030777ef4227b"
WORDMARK_SVG = (ASSETS_DIR / "images" / "logo-toroidal.svg").read_text(encoding="utf-8").strip()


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
        if stripped == ":::take":
            take_lines = []
            i += 1
            while i < n and lines[i].strip() != ":::":
                if lines[i].strip():
                    take_lines.append(lines[i].strip())
                i += 1
            i += 1
            rows_html = []
            for tl in take_lines:
                m_hot = re.match(r"^Hot Take:\s*(.+)$", tl, re.I)
                m_cold = re.match(r"^(Cold Facts?):\s*(.+)$", tl, re.I)
                if m_hot:
                    rows_html.append(
                        f'<div class="htcf-row htcf-hot">'
                        f'<span class="htcf-label"><img class="htcf-icon" src="/assets/images/logo-hot-takes.svg?{CSS_VERSION}" alt="" width="46" height="46" loading="lazy">Hot Take</span>'
                        f'<p>{render_inline(m_hot.group(1))}</p>'
                        f'</div>'
                    )
                elif m_cold:
                    lbl = m_cold.group(1)
                    rows_html.append(
                        f'<div class="htcf-row htcf-cold">'
                        f'<span class="htcf-label"><img class="htcf-icon" src="/assets/images/logo-cold-facts.svg?{CSS_VERSION}" alt="" width="46" height="46" loading="lazy">{html.escape(lbl)}</span>'
                        f'<p>{render_inline(m_cold.group(2))}</p>'
                        f'</div>'
                    )
                else:
                    rows_html.append(f'<div class="htcf-row"><p>{render_inline(tl)}</p></div>')
            out.append(f'<div class="htcf-card">{"".join(rows_html)}</div>')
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
            and not lines[i].strip().startswith(("#", ">", "```", ":::"))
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
      function copyShareLink(btn, url){
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(url);
        }
        var sp = btn.querySelector('span');
        var orig = sp ? sp.textContent : '';
        btn.classList.add('copied');
        if (sp) sp.textContent = 'Copied!';
        setTimeout(function(){
          btn.classList.remove('copied');
          if (sp) sp.textContent = orig;
        }, 1800);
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
  <link rel="icon" type="image/svg+xml" href="/assets/images/favicon.svg?{CSS_VERSION}">
  <link rel="icon" href="/favicon.ico?{CSS_VERSION}" sizes="any">
  <link rel="icon" type="image/png" sizes="32x32" href="/assets/images/favicon-32.png?{CSS_VERSION}">
  <link rel="icon" type="image/png" sizes="64x64" href="/assets/images/favicon-64.png?{CSS_VERSION}">
  <link rel="apple-touch-icon" sizes="180x180" href="/assets/images/apple-touch-icon.png?{CSS_VERSION}">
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
        <a href="/methods/">Methods &amp; Proofs</a>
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
        <a class="wordmark" href="/"><span class="wordmark-icon" aria-hidden="true">{WORDMARK_SVG}</span><span class="wordmark-text">toroidal<span class="wordmark-dot">.</span>life</span></a>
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
        <a href="/hot-takes-cold-facts/">Hot Takes, Cold Facts</a> &middot;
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
                "read_aloud": str(meta.get("read_aloud", "")),
                "read_aloud_title": str(meta.get("read_aloud_title", "Listen to This Article")),
                "youtube_id": str(meta.get("youtube_id", "")),
                "video_title": str(meta.get("video_title", "")),
                "video_duration": str(meta.get("video_duration", "")),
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
    fav_src = ASSETS_DIR / "images" / "favicon.ico"
    if fav_src.exists():
        shutil.copy2(fav_src, DIST_DIR / "favicon.ico")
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
                "logo": f"{base_url}/assets/images/logo-toroidal.png",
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
            "publisher": {"@type": "Organization", "name": cfg["site_name"], "url": f"{base_url}/", "logo": f"{base_url}/assets/images/logo-toroidal.png"},
            "mainEntityOfPage": f"{base_url}{p['url']}",
        }
        if p["tags"]:
            article_ld["keywords"] = p["tags"]
        media_objs: list[dict[str, object]] = []
        if p["audio"]:
            media_objs.append(
                {
                    "@type": "AudioObject",
                    "name": p["audio_title"],
                    "contentUrl": f"{base_url}{p['audio']}",
                    "encodingFormat": "audio/mp4",
                    "inLanguage": "en-US",
                }
            )
        if p["read_aloud"]:
            media_objs.append(
                {
                    "@type": "AudioObject",
                    "name": p["read_aloud_title"],
                    "contentUrl": f"{base_url}{p['read_aloud']}",
                    "encodingFormat": "audio/mp4",
                    "inLanguage": "en-US",
                }
            )
        if media_objs:
            article_ld["associatedMedia"] = media_objs if len(media_objs) > 1 else media_objs[0]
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
        if p["youtube_id"]:
            vid_ld: dict[str, object] = {
                "@context": "https://schema.org",
                "@type": "VideoObject",
                "name": p["video_title"] or p["title"],
                "description": p["summary"],
                "thumbnailUrl": f"https://img.youtube.com/vi/{p['youtube_id']}/maxresdefault.jpg",
                "uploadDate": p["date"],
                "embedUrl": f"https://www.youtube.com/embed/{p['youtube_id']}",
                "contentUrl": f"https://www.youtube.com/watch?v={p['youtube_id']}",
            }
            if p["video_duration"]:
                vid_ld["duration"] = p["video_duration"]
            schemas.append(vid_ld)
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
            rail_files.append(f'<a class="rail-file-link" href="{html.escape(p["lean"], quote=True)}" download>Inspect Lean 4 Proofs (.lean)</a>')
            rail_files.append('<a class="rail-file-link" href="/methods/lean-4-formal-verification/">What is Lean 4 &amp; "0 sorry"?</a>')
            rail_files.append('<a class="rail-file-link" href="/methods/reading-our-physics-proofs/">How to Read Our Physics Proofs</a>')
        if p["read_aloud"]:
            rail_files.append(f'<a class="rail-file-link" href="{html.escape(p["read_aloud"], quote=True)}" download>Download Article Narration (.m4a)</a>')
        if p["audio"]:
            rail_files.append(f'<a class="rail-file-link" href="{html.escape(p["audio"], quote=True)}" download>Download Audio Deep Dive (.m4a)</a>')
        rail_files_html = ""
        if rail_files:
            rail_files_html = f'<div class="rail-files"><div class="rail-title" style="margin-top:22px;">Research Files</div>{"".join(rail_files)}</div>'

        rail_related_html = ""
        keep_reading_html = ""
        if not p.get("isolated"):
            rel_candidates = [o for o in posts if not o.get("isolated") and o["slug"] != p["slug"]]
            same_cat = [o for o in rel_candidates if o["category"] == p["category"]]
            other_cat = [o for o in rel_candidates if o["category"] != p["category"]]
            related = (same_cat + other_cat)[:3]
            if related:
                rail_items = "".join(
                    f'<a class="rail-related-item" href="{html.escape(r["url"], quote=True)}">'
                    f'<span class="kicker k-{r["category"]}">{html.escape(r["category_name"])}</span>'
                    f'<span class="rail-related-title">{html.escape(r["title"])}</span>'
                    f'<span class="rail-related-meta">{r["read_min"]} min read</span>'
                    f'</a>'
                    for r in related
                )
                rail_related_html = f'<div class="rail-related"><div class="rail-title" style="margin-top:24px;">Read Next</div>{rail_items}</div>'

                kr_cards = "".join(
                    f'<a class="keep-reading-card" href="{html.escape(r["url"], quote=True)}">'
                    f'<div class="kr-thumb"><img src="{html.escape(r["cover"], quote=True)}" alt="{html.escape(r["title"], quote=True)}" loading="lazy"></div>'
                    f'<div class="kr-body">'
                    f'<span class="kicker k-{r["category"]}">{html.escape(r["category_name"])}</span>'
                    f'<h3 class="kr-title">{html.escape(r["title"])}</h3>'
                    f'<p class="kr-summary">{html.escape(r["summary"])}</p>'
                    f'<span class="kr-meta">{html.escape(r["date"])} &middot; {r["read_min"]} min read</span>'
                    f'</div></a>'
                    for r in related
                )
                keep_reading_html = (
                    f'<section class="keep-reading" aria-label="Keep reading">'
                    f'<div class="kr-head"><h2>Keep Reading</h2>'
                    f'<a class="kr-all" href="/{p["category"]}/">More in {html.escape(p["category_name"])} &rarr;</a></div>'
                    f'<div class="keep-reading-grid">{kr_cards}</div>'
                    f'</section>'
                )

        from urllib.parse import quote
        full_url = f"{base_url}{p['url']}"
        q_url = quote(full_url, safe="")
        q_title = quote(p["title"], safe="")
        q_combo = quote(f"{p['title']} — {full_url}", safe="")

        def build_share_bar(extra_cls: str = "", label: str = "Share") -> str:
            cls = f"share-bar {extra_cls}".strip()
            return f"""<div class="{cls}" aria-label="Share this article">
              <span class="share-label">{label}</span>
              <a class="share-btn s-x" href="https://twitter.com/intent/tweet?text={q_title}&amp;url={q_url}" target="_blank" rel="noopener noreferrer" aria-label="Post on X">
                <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z"/></svg>
                <span>X</span>
              </a>
              <a class="share-btn s-threads" href="https://www.threads.net/intent/post?text={q_combo}" target="_blank" rel="noopener noreferrer" aria-label="Post on Threads">
                <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12.186 24h-.007c-3.581-.024-6.334-1.205-8.184-3.509C2.35 18.44 1.5 15.586 1.472 12.01v-.017c.03-3.579.879-6.43 2.525-8.482C5.845 1.205 8.6.024 12.18 0h.014c2.746.02 5.043.725 6.826 2.098 1.677 1.29 2.858 3.13 3.509 5.467l-2.04.569c-1.104-3.96-3.898-5.984-8.304-6.015-2.91.022-5.11.936-6.54 2.717C4.307 6.504 3.616 8.914 3.589 12c.027 3.086.718 5.496 2.057 7.164 1.43 1.783 3.631 2.698 6.54 2.717 2.623-.02 4.358-.631 5.8-2.045 1.647-1.613 1.618-3.593 1.09-4.798-.31-.71-.873-1.3-1.634-1.75-.192 1.352-.622 2.446-1.284 3.272-.886 1.102-2.14 1.704-3.73 1.79-1.202.065-2.361-.218-3.259-.801-1.063-.689-1.685-1.74-1.752-2.964-.065-1.19.408-2.285 1.33-3.082.88-.76 2.119-1.207 3.583-1.291a13.853 13.853 0 0 1 3.02.142c-.126-.742-.375-1.332-.75-1.757-.513-.586-1.308-.883-2.359-.89h-.029c-.844 0-1.992.232-2.721 1.32L7.734 7.847c.98-1.454 2.568-2.256 4.478-2.256h.044c3.194.02 5.097 1.975 5.287 5.388.108.046.216.094.321.142 1.49.7 2.58 1.761 3.154 3.07.797 1.82.871 4.79-1.548 7.158-1.85 1.81-4.094 2.628-7.277 2.65zm1.003-11.69c-.242 0-.487.007-.739.021-1.836.103-2.98.946-2.916 2.143.067 1.256 1.452 1.839 2.784 1.767 1.224-.065 2.818-.543 3.086-3.71a10.5 10.5 0 0 0-2.215-.221z"/></svg>
                <span>Threads</span>
              </a>
              <a class="share-btn s-bsky" href="https://bsky.app/intent/compose?text={q_combo}" target="_blank" rel="noopener noreferrer" aria-label="Post on Bluesky">
                <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 10.8c-1.087-2.114-4.046-6.053-6.798-7.995C2.566.944 1.561 1.266.902 1.565.139 1.908 0 3.08 0 3.768c0 .69.378 5.65.624 6.479.815 2.736 3.713 3.66 6.383 3.364.136-.02.275-.039.415-.056-.138.022-.276.04-.415.056-3.912.58-7.387 2.005-2.83 7.078 5.013 5.19 6.87-1.113 7.823-4.308.953 3.195 2.05 9.271 7.733 4.308 4.267-4.308 1.172-6.498-2.74-7.078a8.741 8.741 0 0 1-.415-.056c.14.017.279.036.415.056 2.67.297 5.568-.628 6.383-3.364.246-.828.624-5.79.624-6.478 0-.69-.139-1.861-.902-2.206-.659-.298-1.664-.62-4.3 1.24C16.046 4.748 13.087 8.687 12 10.8z"/></svg>
                <span>Bluesky</span>
              </a>
              <a class="share-btn s-fb" href="https://www.facebook.com/sharer/sharer.php?u={q_url}" target="_blank" rel="noopener noreferrer" aria-label="Share on Facebook">
                <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M24 12.073c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.99 4.388 10.954 10.125 11.854v-8.385H7.078v-3.47h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.47h-2.796v8.385C19.612 23.027 24 18.062 24 12.073z"/></svg>
                <span>Facebook</span>
              </a>
              <a class="share-btn s-reddit" href="https://www.reddit.com/submit?url={q_url}&amp;title={q_title}" target="_blank" rel="noopener noreferrer" aria-label="Post on Reddit">
                <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0zm5.01 4.744c.688 0 1.25.561 1.25 1.249a1.25 1.25 0 0 1-2.498.056l-2.597-.547-.8 3.747c1.824.07 3.48.632 4.674 1.488.308-.309.73-.491 1.207-.491.968 0 1.754.786 1.754 1.754 0 .716-.435 1.333-1.01 1.614a3.111 3.111 0 0 1 .042.52c0 2.694-3.13 4.87-7.004 4.87-3.874 0-7.004-2.176-7.004-4.87 0-.183.015-.366.043-.534A1.748 1.748 0 0 1 4.028 12c0-.968.786-1.754 1.754-1.754.463 0 .898.196 1.207.49 1.207-.883 2.878-1.43 4.744-1.487l.885-4.182a.342.342 0 0 1 .14-.197.35.35 0 0 1 .238-.042l2.906.617a1.214 1.214 0 0 1 1.108-.701zM9.25 12C8.561 12 8 12.562 8 13.25c0 .687.561 1.248 1.25 1.248.687 0 1.248-.561 1.248-1.249 0-.688-.561-1.249-1.249-1.249zm5.5 0c-.687 0-1.248.561-1.248 1.25 0 .687.561 1.248 1.249 1.248.688 0 1.249-.561 1.249-1.249 0-.687-.562-1.249-1.25-1.249zm-5.466 3.99a.327.327 0 0 0-.231.094.33.33 0 0 0 0 .463c.842.842 2.484.913 2.961.913.477 0 2.105-.056 2.961-.913a.361.361 0 0 0 .029-.463.33.33 0 0 0-.464 0c-.547.533-1.684.73-2.512.73-.828 0-1.979-.196-2.512-.73a.326.326 0 0 0-.232-.095z"/></svg>
                <span>Reddit</span>
              </a>
              <a class="share-btn s-li" href="https://www.linkedin.com/sharing/share-offsite/?url={q_url}" target="_blank" rel="noopener noreferrer" aria-label="Share on LinkedIn">
                <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433a2.062 2.062 0 0 1-2.063-2.065 2.064 2.064 0 1 1 2.063 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/></svg>
                <span>LinkedIn</span>
              </a>
              <a class="share-btn s-wa" href="https://api.whatsapp.com/send?text={q_combo}" target="_blank" rel="noopener noreferrer" aria-label="Share on WhatsApp">
                <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12.031 6.172c-3.181 0-5.767 2.586-5.768 5.766-.001 1.298.38 2.27 1.019 3.287l-.582 2.128 2.182-.573c.978.58 1.911.928 3.145.929 3.178 0 5.767-2.587 5.768-5.766.001-3.187-2.575-5.77-5.764-5.771zm3.392 8.244c-.144.405-.837.774-1.17.824-.299.045-.677.063-1.092-.069-.252-.08-.575-.187-.988-.365-1.739-.751-2.874-2.502-2.961-2.617-.087-.116-.708-.94-.708-1.793s.448-1.273.607-1.446c.159-.173.346-.217.462-.217l.332.006c.106.005.249-.04.39.298.144.347.491 1.2.534 1.287.043.087.072.188.014.304-.058.116-.087.188-.173.289l-.26.304c-.087.086-.177.18-.076.354.101.174.449.741.964 1.201.662.591 1.221.774 1.394.86s.274.072.376-.043c.101-.116.433-.506.549-.68.116-.173.231-.145.39-.087s1.011.477 1.184.564.289.13.332.202c.045.072.045.419-.1.824zm-3.423-14.416c-6.627 0-12 5.373-12 12s5.373 12 12 12 12-5.373 12-12-5.373-12-12-12zm.029 18.88c-1.161 0-2.305-.292-3.318-.844l-3.677.964.984-3.595c-.607-1.052-.927-2.246-.926-3.468.001-3.825 3.113-6.937 6.937-6.937 1.856.001 3.598.723 4.907 2.034 1.31 1.311 2.031 3.054 2.03 4.908-.001 3.825-3.113 6.938-6.937 6.938z"/></svg>
                <span>WhatsApp</span>
              </a>
              <a class="share-btn s-hn" href="https://news.ycombinator.com/submitlink?u={q_url}&amp;t={q_title}" target="_blank" rel="noopener noreferrer" aria-label="Submit to Hacker News">
                <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M0 0v24h24V0H0zm12.8 14.4v5.2h-1.6v-5.2L6.6 5.6h1.9l3.5 6.8 3.5-6.8h1.9l-4.6 8.8z"/></svg>
                <span>HN</span>
              </a>
              <a class="share-btn s-mail" href="mailto:?subject={q_title}&amp;body={q_combo}" aria-label="Share by Email">
                <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 4H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zm0 4-8 5-8-5V6l8 5 8-5v2z"/></svg>
                <span>Email</span>
              </a>
              <button class="share-btn s-copy" type="button" onclick="copyShareLink(this, '{html.escape(full_url, quote=True)}')" aria-label="Copy link">
                <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M16 1H4c-1.1 0-2 .9-2 2v14h2V3h12V1zm3 4H8c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h11c1.1 0 2-.9 2-2V7c0-1.1-.9-2-2-2zm0 16H8V7h11v14z"/></svg>
                <span>Copy</span>
              </button>
            </div>"""

        top_share_html = build_share_bar("", "Share")
        bottom_share_html = build_share_bar("share-bar-bottom", "Share this dispatch")

        audio_blocks = []
        if p["youtube_id"]:
            yt_title = html.escape(p["video_title"] or p["title"], quote=True)
            audio_blocks.append(f"""<div class="audio-card">
              <div class="audio-card-head">
                <span class="audio-badge">Watch Video</span>
                <span class="audio-title">{yt_title}</span>
              </div>
              <div style="position:relative;padding-bottom:56.25%;height:0;overflow:hidden;border-radius:4px;background:#0e1118;">
                <iframe src="https://www.youtube.com/embed/{html.escape(p['youtube_id'], quote=True)}" title="{yt_title}" style="position:absolute;top:0;left:0;width:100%;height:100%;border:0;" loading="lazy" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen></iframe>
              </div>
            </div>""")
        if p["read_aloud"]:
            audio_blocks.append(f"""<div class="audio-card">
              <div class="audio-card-head">
                <span class="audio-badge">Listen to Article</span>
                <span class="audio-title">{html.escape(p['read_aloud_title'])}</span>
              </div>
              <audio controls preload="metadata" src="{html.escape(p['read_aloud'], quote=True)}">
                Your browser does not support embedded audio. <a href="{html.escape(p['read_aloud'], quote=True)}">Download the narration</a>.
              </audio>
            </div>""")
        if p["audio"]:
            audio_blocks.append(f"""<div class="audio-card">
              <div class="audio-card-head">
                <span class="audio-badge">Audio Briefing</span>
                <span class="audio-title">{html.escape(p['audio_title'])}</span>
              </div>
              <audio controls preload="metadata" src="{html.escape(p['audio'], quote=True)}">
                Your browser does not support embedded audio. <a href="{html.escape(p['audio'], quote=True)}">Download the recording</a>.
              </audio>
            </div>""")
        audio_html = "\n".join(audio_blocks)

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
            {top_share_html}
          </header>
          <div class="article-layout">
            <div>
              <div class="photo-frame">
                <img src="{html.escape(p['cover'], quote=True)}" alt="{html.escape(p['title'], quote=True)}">
              </div>
              {credit_html}
              {audio_html}
              <div class="article-body">{p['body_html']}</div>
              {bottom_share_html}
              {ad_slot}
            </div>
            <aside class="article-rail">
              <div class="rail-title">Key Figures</div>
              {rail_stats or '<div class="rail-stat-lbl">Primary-source dispatch</div>'}
              {rail_files_html}
              {rail_related_html}
              <div style="margin-top:20px;">
                <a class="byline" href="/{p['category']}/">&larr; Back to {html.escape(p['category_name'])}</a>
              </div>
            </aside>
          </div>
          {keep_reading_html}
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
        <p>Toroidal.life publishes research notes and primary-data audits across four core areas: <a href="/hot-takes-cold-facts/">Hot Takes, Cold Facts</a> (viral claims tested from zero institutional trust), <a href="/cosmology/">toroidal cosmology and first-principles physics</a>, <a href="/macro/">U.S. macroeconomic structure</a>, and <a href="/loops/">closed-loop physical and institutional systems</a>.</p>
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

    # 4b. Methods & Proof Reference Guides (/methods/ and /methods/<slug>/)
    from methods_pages import METHODS_PAGES
    methods_cards = []
    for mp in METHODS_PAGES:
        mp_url = f"/methods/{mp['slug']}/"
        methods_cards.append(f"""<div style="border:1px solid var(--border);border-radius:8px;padding:18px 20px;margin-bottom:16px;background:var(--card-bg,transparent);">
          <div class="kicker k-cosmology" style="margin-bottom:6px;">{html.escape(mp['kicker'])}</div>
          <h2 style="margin:4px 0 8px 0;font-size:1.25rem;"><a href="{mp_url}">{html.escape(mp['title'])}</a></h2>
          <p style="margin:0 0 10px 0;">{html.escape(mp['standfirst'])}</p>
          <a href="{mp_url}" style="font-weight:600;">Read guide &rarr;</a>
        </div>""")
        mp_body = f"""<article class="container article-wrap">
          <header class="article-head">
            <a class="kicker k-cosmology" href="/methods/">{html.escape(mp['kicker'])}</a>
            <h1>{html.escape(mp['title'])}</h1>
            <p class="article-standfirst">{html.escape(mp['standfirst'])}</p>
            <div class="byline">Toroidal.life Reference Guide &middot; <a href="/methods/">All Methods Guides</a></div>
          </header>
          <div class="article-body" style="max-width:740px;">{mp['body_html']}</div>
        </article>"""
        mp_dir = DIST_DIR / "methods" / mp["slug"]
        mp_dir.mkdir(parents=True, exist_ok=True)
        (mp_dir / "index.html").write_text(
            page_shell(cfg, title=mp["seo_title"], description=mp["description"], canonical_path=mp_url, body_html=mp_body, active_nav="methods", allow_ads=True),
            encoding="utf-8",
        )
    methods_hub_body = f"""<article class="container article-wrap">
      <header class="article-head">
        <span class="kicker k-cosmology">Reference Guides</span>
        <h1>Methods &amp; Proof Guides</h1>
        <p class="article-standfirst">Short, plain-English explainers on Lean 4 formal verification, first-principles physics checks, and how we audit primary records.</p>
      </header>
      <div class="article-body" style="max-width:740px;">
        {''.join(methods_cards)}
      </div>
    </article>"""
    methods_dir = DIST_DIR / "methods"
    methods_dir.mkdir(parents=True, exist_ok=True)
    (methods_dir / "index.html").write_text(
        page_shell(cfg, title="Methods & Proof Guides", description="Plain-English guides to Lean 4 formal proofs, zero-institutional-trust physics audits, and primary source verification on Toroidal.life.", canonical_path="/methods/", body_html=methods_hub_body, active_nav="methods", allow_ads=True),
        encoding="utf-8",
    )

    # 5. RSS, Sitemap (with lastmod), robots.txt (all AI crawlers), llms.txt & llms-full.txt
    write_rss(DIST_DIR / "feed.xml", cfg, cfg["site_name"], main_posts)
    sitemap_urls: list[str] = []
    for u, lm in [("/", today_iso), ("/about/", today_iso), ("/methods/", today_iso)] + [(f"/methods/{mp['slug']}/", today_iso) for mp in METHODS_PAGES] + [(f"/{c['slug']}/", today_iso) for c in cfg["categories"]]:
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
    sitemap_urls.append(f"  <url><loc>{base_url}/assets/papers/wtc-first-principles-audit.pdf</loc><lastmod>2027-01-01</lastmod></url>")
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
        if p["read_aloud"]:
            llms_lines.append(f"  - Article Narration: {base_url}{p['read_aloud']}")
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
