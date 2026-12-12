# Toroidal.life

Static editorial site for **Toroidal.life**—hosted free on GitHub Pages and built automatically on every push to `main`.

## How to Publish a New Article
1. Create a Markdown file in `posts/`, e.g. `posts/2026-12-15-my-article.md`:
   ```markdown
   ---
   title: Your Article Headline
   date: 2026-12-15
   category: markets
   summary: One-sentence summary for the homepage, Google Search, and RSS feed.
   ads: false
   tags: hemp, regulation, consolidation
   ---

   Write your article in standard Markdown here.
   ```
   - `category` must be one of: `markets`, `cosmology`, `loops`
   - `ads: false` suppresses third-party ad-network scripts on that URL (recommended for hemp/cannabis pages) and displays a clean Direct Sponsor / Newsletter card instead.
   - `ads: true` renders the ad-network slot configured in `site.config.json` (once you add AdSense / Mediavine Journey code).
2. Preview locally if desired:
   ```bash
   python3 build.py
   python3 -m http.server 8080 --directory dist
   ```
3. Push to GitHub:
   ```bash
   git add . && git commit -m "Add new article" && git push
   ```
   GitHub Actions rebuilds `dist/` and deploys to `https://toroidal.life/` automatically in ~20 seconds.

## Monetization & Newsletter Setup
Edit `site.config.json`:
- **`monetization.newsletter_action_url`**: Paste your Beehiiv or Substack signup URL to turn on the email capture form site-wide.
- **`monetization.display_ads_head_html`** & **`display_ads_slot_html`**: Paste your Mediavine Journey / Grow or AdSense script once approved. They will only render on posts with `ads: true`.
