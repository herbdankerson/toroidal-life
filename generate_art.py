#!/usr/bin/env python3
"""Generate crisp dark-mode geometric & data-journalism SVG cover art for Toroidal.life."""

from __future__ import annotations

import math
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent / "assets" / "images"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def write_cosmology_svg() -> None:
    w, h = 1200, 675
    cx, cy = w / 2, h / 2
    R, r = 215.0, 96.0
    tilt_x = math.radians(56)
    tilt_z = math.radians(-18)

    def proj(u: float, v: float) -> tuple[float, float, float]:
        x = (R + r * math.cos(v)) * math.cos(u)
        y = (R + r * math.cos(v)) * math.sin(u)
        z = r * math.sin(v)
        # Rotate around Z then X
        x1 = x * math.cos(tilt_z) - y * math.sin(tilt_z)
        y1 = x * math.sin(tilt_z) + y * math.cos(tilt_z)
        y2 = y1 * math.cos(tilt_x) - z * math.sin(tilt_x)
        z2 = y1 * math.sin(tilt_x) + z * math.cos(tilt_x)
        persp = 900.0 / (900.0 - z2)
        return cx + x1 * persp, cy + y2 * persp, z2

    # Polar background grid
    grid_parts = []
    for rad in (110, 200, 290, 380, 470):
        dash = ' stroke-dasharray="4 6"' if rad in (200, 380) else ""
        grid_parts.append(
            f'<circle cx="{cx}" cy="{cy}" r="{rad}" fill="none" stroke="#1e2430" stroke-width="1"{dash}/>'
        )
    for deg in range(0, 360, 30):
        ang = math.radians(deg)
        x2 = cx + 620 * math.cos(ang)
        y2 = cy + 620 * math.sin(ang)
        grid_parts.append(
            f'<line x1="{cx}" y1="{cy}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#171b24" stroke-width="1"/>'
        )

    # Geodesic winding curves (p=3, q=7 amber and p=2, q=5 slate-blue)
    curves = []
    configs = [
        (3, 7, 14, "#e5a443", 1.35, 0.72),
        (2, 5, 12, "#5da9e9", 1.15, 0.58),
    ]
    for p, q, count, color, sw, base_op in configs:
        for k in range(count):
            phase = (2 * math.pi * k) / count
            pts = []
            steps = 220
            z_sum = 0.0
            for s in range(steps + 1):
                t = (2 * math.pi * s) / steps
                u = t
                v = (q / p) * t + phase
                px, py, pz = proj(u, v)
                z_sum += pz
                pts.append(f"{px:.1f},{py:.1f}")
            op = base_op * (0.45 + 0.55 * ((k % 3) / 2.0))
            curves.append(
                f'<polyline points="{" ".join(pts)}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-opacity="{op:.2f}" stroke-linecap="round"/>'
            )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  <defs>
    <radialGradient id="bg" cx="50%" cy="50%" r="65%">
      <stop offset="0%" stop-color="#131823"/>
      <stop offset="65%" stop-color="#0a0c10"/>
      <stop offset="100%" stop-color="#06070a"/>
    </radialGradient>
    <filter id="glow" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="2.2" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  <rect width="{w}" height="{h}" fill="url(#bg)"/>
  <g>{"".join(grid_parts)}</g>
  <g filter="url(#glow)">{"".join(curves)}</g>
</svg>"""
    (OUT_DIR / "cover-cosmology.svg").write_text(svg, encoding="utf-8")


def write_loops_svg() -> None:
    w, h = 1200, 675
    cx, cy = w / 2, h / 2
    elems = []

    # Subtle grid
    for x in range(0, w + 1, 80):
        elems.append(f'<line x1="{x}" y1="0" x2="{x}" y2="{h}" stroke="#141821" stroke-width="1"/>')
    for y in range(0, h + 1, 80):
        elems.append(f'<line x1="0" y1="{y}" x2="{w}" y2="{y}" stroke="#141821" stroke-width="1"/>')

    # Three coupled orbital loops (left, center, right)
    rings = [
        (cx - 250, cy, 130, "#293244", 1.2, ""),
        (cx - 250, cy, 85, "#5da9e9", 1.4, "6 6"),
        (cx + 250, cy, 130, "#293244", 1.2, ""),
        (cx + 250, cy, 85, "#5da9e9", 1.4, "6 6"),
        (cx, cy, 240, "#2f3748", 1.4, ""),
        (cx, cy, 185, "#e5a443", 2.0, ""),
        (cx, cy, 130, "#d8dee9", 1.3, "3 5"),
        (cx, cy, 72, "#5da9e9", 1.6, ""),
    ]
    for rx, ry, rad, col, sw, dash in rings:
        d = f' stroke-dasharray="{dash}"' if dash else ""
        elems.append(f'<circle cx="{rx}" cy="{ry}" r="{rad}" fill="none" stroke="{col}" stroke-width="{sw}"{d}/>')

    # Harmonic wave connecting the three loops
    pts = []
    for s in range(0, 361):
        t = math.radians(s)
        x = cx + 335 * math.sin(t)
        y = cy + 165 * math.sin(2 * t)
        pts.append(f"{x:.1f},{y:.1f}")
    elems.append(
        f'<polyline points="{" ".join(pts)}" fill="none" stroke="#e5a443" stroke-width="2.2" stroke-opacity="0.9"/>'
    )

    # Nodes
    nodes = [
        (cx, cy - 185, "#e5a443"),
        (cx, cy + 185, "#e5a443"),
        (cx - 185, cy, "#5da9e9"),
        (cx + 185, cy, "#5da9e9"),
        (cx - 250, cy, "#eef1f6"),
        (cx + 250, cy, "#eef1f6"),
        (cx, cy, "#e5a443"),
    ]
    for nx, ny, col in nodes:
        elems.append(f'<circle cx="{nx}" cy="{ny}" r="5.5" fill="{col}"/>')
        elems.append(f'<circle cx="{nx}" cy="{ny}" r="11" fill="none" stroke="{col}" stroke-opacity="0.35" stroke-width="1.5"/>')

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  <defs>
    <radialGradient id="bg2" cx="50%" cy="50%" r="68%">
      <stop offset="0%" stop-color="#141923"/>
      <stop offset="100%" stop-color="#07080b"/>
    </radialGradient>
  </defs>
  <rect width="{w}" height="{h}" fill="url(#bg2)"/>
  {"".join(elems)}
</svg>"""
    (OUT_DIR / "cover-loops.svg").write_text(svg, encoding="utf-8")


def write_macro_svg() -> None:
    """Dark-mode editorial data chart: U.S. FDIC Insured Commercial Banks & New Charters."""
    w, h = 1200, 675
    years = ["2001", "2007", "2010", "2015", "2020", "2023"]
    banks = [8082, 7283, 6519, 5340, 4379, 4641]
    # Left panel: Total Banks; Right panel: New Charters (181 -> 5/yr avg)
    bars = []
    base_y = 530
    max_h = 310
    for idx, (yr, val) in enumerate(zip(years, banks)):
        x = 110 + idx * 102
        bh = int((val / 8500) * max_h)
        y = base_y - bh
        col = "#e5a443" if yr in ("2001", "2023") else "#3a465c"
        bars.append(f'<rect x="{x}" y="{y}" width="64" height="{bh}" rx="3" fill="{col}"/>')
        bars.append(f'<text x="{x + 32}" y="{y - 12}" text-anchor="middle" fill="#eef1f6" font-family="monospace" font-size="16" font-weight="700">{val:,}</text>')
        bars.append(f'<text x="{x + 32}" y="{base_y + 28}" text-anchor="middle" fill="#8b93a6" font-family="monospace" font-size="15">{yr}</text>')

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  <rect width="{w}" height="{h}" fill="#090b10"/>
  <line x1="80" y1="530" x2="730" y2="530" stroke="#262c3a" stroke-width="1.5"/>
  <line x1="780" y1="90" x2="780" y2="585" stroke="#1f2532" stroke-width="1.5" stroke-dasharray="5 6"/>

  <text x="90" y="105" fill="#e5a443" font-family="monospace" font-size="15" letter-spacing="2">U.S. BANKING CONSOLIDATION (FDIC)</text>
  <text x="90" y="146" fill="#eef1f6" font-family="Georgia, serif" font-size="32" font-weight="700">Insured Banks Cut Nearly in Half</text>
  {"".join(bars)}

  <text x="825" y="105" fill="#5da9e9" font-family="monospace" font-size="15" letter-spacing="2">THE CHARTER FREEZE</text>
  <text x="825" y="210" fill="#eef1f6" font-family="monospace" font-size="68" font-weight="700">181</text>
  <text x="825" y="242" fill="#8b93a6" font-family="sans-serif" font-size="17">New bank charters in 2007</text>

  <line x1="825" y1="295" x2="1110" y2="295" stroke="#222836" stroke-width="1.5"/>

  <text x="825" y="385" fill="#e5a443" font-family="monospace" font-size="68" font-weight="700">~5 / yr</text>
  <text x="825" y="418" fill="#8b93a6" font-family="sans-serif" font-size="17">Average new charters (2011–2025)</text>

  <rect x="825" y="468" width="295" height="62" rx="6" fill="#121620" stroke="#262d3d"/>
  <text x="845" y="495" fill="#8b93a6" font-family="monospace" font-size="13">STARTUP CAPITAL FLOOR</text>
  <text x="845" y="518" fill="#eef1f6" font-family="monospace" font-size="18" font-weight="700">$11.8M  &#x2192;  $29.6M</text>
</svg>"""
    (OUT_DIR / "cover-macro.svg").write_text(svg, encoding="utf-8")


def write_cannabis_svg() -> None:
    """Dark-mode editorial data graphic: Regulatory Shakeout across 4 benchmarks."""
    w, h = 1200, 675
    cards = [
        ("DENVER MED LICENSES", "152 → 83", "Active stores down 45% (2022–2026)", "#e5a443", 90, 210),
        ("COLORADO LEGAL SALES", "$2.2B → $1.3B", "State tax revenue down ~44% (2021–2025)", "#5da9e9", 620, 210),
        ("FDA VAPING PMTAs", "18M → 34", "Authorized products held by Big Tobacco", "#e5a443", 90, 415),
        ("POST-PROHIBITION BEER", "~1,000 → <50", "U.S. breweries (1919–1980) as output 4x'd", "#5da9e9", 620, 415),
    ]
    card_svg = []
    for label, stat, sub, accent, x, y in cards:
        card_svg.append(f'<rect x="{x}" y="{y}" width="490" height="170" rx="8" fill="#10131a" stroke="#222836" stroke-width="1.5"/>')
        card_svg.append(f'<rect x="{x}" y="{y}" width="4" height="170" rx="2" fill="{accent}"/>')
        card_svg.append(f'<text x="{x + 28}" y="{y + 42}" fill="{accent}" font-family="monospace" font-size="14" letter-spacing="1.5">{label}</text>')
        card_svg.append(f'<text x="{x + 28}" y="{y + 106}" fill="#eef1f6" font-family="monospace" font-size="44" font-weight="700">{stat}</text>')
        card_svg.append(f'<text x="{x + 28}" y="{y + 142}" fill="#8b93a6" font-family="sans-serif" font-size="16">{sub}</text>')

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  <rect width="{w}" height="{h}" fill="#090b10"/>
  <text x="90" y="102" fill="#e5a443" font-family="monospace" font-size="15" letter-spacing="2">REGULATORY SHAKEOUT BENCHMARKS</text>
  <text x="90" y="148" fill="#eef1f6" font-family="Georgia, serif" font-size="36" font-weight="700">How Compliance Walls Collapse Small Operators</text>
  {"".join(card_svg)}
</svg>"""
    (OUT_DIR / "cover-cannabis.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    write_cosmology_svg()
    write_loops_svg()
    write_macro_svg()
    write_cannabis_svg()
    print("Generated 4 dark-mode SVG covers in", OUT_DIR)
