#!/usr/bin/env python3
"""Gera assets/header.svg: skyline animado com guindaste, janelas piscando e cotas de projeto."""
import random
import sys
from pathlib import Path

TITLE = "Hey there!"
SUBTITLE = "Arquitetura  ·  BIM  ·  Automação"
W, H = 1000, 300
GROUND = 262

random.seed(7)


def building(x, w, h, shade, idx):
    top = GROUND - h
    out = [f'<rect x="{x}" y="{top}" width="{w}" height="{h}" fill="{shade}"/>']
    # contorno de projeto
    out.append(
        f'<rect x="{x}" y="{top}" width="{w}" height="{h}" fill="none" '
        f'stroke="#7fb4e8" stroke-opacity=".35" stroke-width="1"/>'
    )
    # coroamento
    if idx % 3 == 0:
        out.append(f'<rect x="{x + w * 0.3:.1f}" y="{top - 9}" width="{w * 0.4:.1f}" height="9" fill="{shade}" stroke="#7fb4e8" stroke-opacity=".35"/>')
    if idx % 4 == 1:
        out.append(f'<line x1="{x + w / 2:.1f}" y1="{top}" x2="{x + w / 2:.1f}" y2="{top - 20}" stroke="#7fb4e8" stroke-opacity=".6"/>')
        out.append(f'<circle cx="{x + w / 2:.1f}" cy="{top - 21}" r="2" fill="#ff6b5e" class="beacon" style="animation-delay:{(idx % 5) * .4}s"/>')
    # janelas
    cols = max(2, int((w - 8) // 11))
    gap = (w - 8 - cols * 6) / max(cols - 1, 1)
    rows = int((h - 14) // 14)
    for r in range(rows):
        for c in range(cols):
            wx = x + 4 + c * (6 + gap)
            wy = top + 8 + r * 14
            if random.random() < 0.55:
                d = round(random.random() * 6, 2)
                dur = round(3 + random.random() * 5, 2)
                out.append(
                    f'<rect x="{wx:.1f}" y="{wy}" width="6" height="8" rx="1" fill="#ffd978" '
                    f'class="win" style="animation-delay:{d}s;animation-duration:{dur}s"/>'
                )
            else:
                out.append(f'<rect x="{wx:.1f}" y="{wy}" width="6" height="8" rx="1" fill="#0d2a4d" fill-opacity=".8"/>')
    return "\n".join(out)


def skyline():
    parts = []
    x = 380
    idx = 0
    shades = ["#16406e", "#1b4e84", "#235b98", "#1a4777"]
    while x < W - 10:
        w = random.choice([44, 52, 60, 68, 76])
        # prédios mais baixos à esquerda para não cobrir o título
        base = 90 + (x - 380) * 0.25
        h = int(min(190, base + random.randint(0, 60)))
        if x + w > W:
            w = W - x - 2
        parts.append(building(x, w, h, shades[idx % len(shades)], idx))
        x += w + random.choice([4, 6, 8])
        idx += 1
    # prédios baixos (casas) à esquerda
    x = 30
    while x < 360:
        w = random.choice([34, 40, 46])
        h = random.randint(34, 52)
        parts.append(
            f'<g><rect x="{x}" y="{GROUND - h}" width="{w}" height="{h}" fill="#16406e" stroke="#7fb4e8" stroke-opacity=".35"/>'
            f'<polygon points="{x - 3},{GROUND - h} {x + w / 2},{GROUND - h - 16} {x + w + 3},{GROUND - h}" fill="#1b4e84" stroke="#7fb4e8" stroke-opacity=".35"/>'
            f'<rect x="{x + w / 2 - 4}" y="{GROUND - 16}" width="8" height="16" fill="#0d2a4d"/>'
            f'<rect x="{x + 6}" y="{GROUND - h + 10}" width="7" height="8" fill="#ffd978" class="win" style="animation-delay:{random.random() * 5:.2f}s"/></g>'
        )
        x += w + random.choice([14, 22, 30])
    return "\n".join(parts)


def crane():
    cx = 700
    return f'''
<g stroke="#ffb84d" stroke-width="2" fill="none">
  <line x1="{cx}" y1="{GROUND}" x2="{cx}" y2="36"/>
  <line x1="{cx - 8}" y1="{GROUND}" x2="{cx - 8}" y2="36" stroke-width="1"/>
  <line x1="{cx + 8}" y1="{GROUND}" x2="{cx + 8}" y2="36" stroke-width="1"/>
  <g stroke-width="1" stroke-opacity=".8">
    {"".join(f'<line x1="{cx - 8}" y1="{y}" x2="{cx + 8}" y2="{y + 14}"/><line x1="{cx + 8}" y1="{y}" x2="{cx - 8}" y2="{y + 14}"/>' for y in range(44, GROUND - 10, 28))}
  </g>
  <line x1="{cx - 90}" y1="36" x2="{cx + 150}" y2="36" stroke-width="3"/>
  <line x1="{cx}" y1="14" x2="{cx - 90}" y2="36" stroke-width="1"/>
  <line x1="{cx}" y1="14" x2="{cx + 150}" y2="36" stroke-width="1"/>
  <line x1="{cx}" y1="14" x2="{cx}" y2="36"/>
  <rect x="{cx - 96}" y="36" width="14" height="14" fill="#ffb84d" stroke="none"/>
</g>
<g class="trolley" transform="translate(720 0)">
  <line x1="0" y1="38" x2="0" y2="150" stroke="#ffe3b0" stroke-width="1.2"/>
  <rect x="-5" y="36" width="10" height="5" fill="#ffb84d"/>
  <g class="load">
    <path d="M0 150 L-12 166 M0 150 L12 166" stroke="#ffe3b0" stroke-width="1"/>
    <rect x="-16" y="166" width="32" height="12" fill="#2f7fd1" stroke="#9cc9f5"/>
    <line x1="-16" y1="172" x2="16" y2="172" stroke="#9cc9f5" stroke-opacity=".6"/>
  </g>
</g>'''


def dims():
    # cotas arquitetônicas decorativas
    y = 196
    return f'''
<g stroke="#9cc9f5" stroke-opacity=".75" stroke-width="1" fill="none" font-family="Consolas, 'Courier New', monospace" font-size="11">
  <line x1="60" y1="{y}" x2="330" y2="{y}"/>
  <line x1="60" y1="{y - 5}" x2="60" y2="{y + 5}"/><line x1="330" y1="{y - 5}" x2="330" y2="{y + 5}"/>
  <line x1="56" y1="{y + 4}" x2="64" y2="{y - 4}"/><line x1="326" y1="{y + 4}" x2="334" y2="{y - 4}"/>
  <text x="195" y="{y - 7}" fill="#9cc9f5" stroke="none" text-anchor="middle">12.000</text>
</g>'''


svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{TITLE} {SUBTITLE}">
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#081a33"/><stop offset="1" stop-color="#14396b"/>
  </linearGradient>
  <pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse">
    <path d="M20 0H0V20" fill="none" stroke="#5a9de0" stroke-opacity=".12" stroke-width="1"/>
  </pattern>
  <pattern id="grid5" width="100" height="100" patternUnits="userSpaceOnUse">
    <path d="M100 0H0V100" fill="none" stroke="#5a9de0" stroke-opacity=".22" stroke-width="1"/>
  </pattern>
</defs>
<style>
  .win {{ animation: tw 5s ease-in-out infinite; }}
  @keyframes tw {{ 0%,100% {{ opacity: 1; }} 45% {{ opacity: .15; }} 55% {{ opacity: .15; }} }}
  .beacon {{ animation: bk 1.6s steps(1) infinite; }}
  @keyframes bk {{ 0%,100% {{ opacity: 1; }} 50% {{ opacity: .1; }} }}
  .trolley {{ animation: tr 14s ease-in-out infinite alternate; }}
  @keyframes tr {{ 0% {{ transform: translate(640px,0); }} 100% {{ transform: translate(800px,0); }} }}
  .load {{ animation: bob 3.5s ease-in-out infinite; transform-origin: 0 38px; }}
  @keyframes bob {{ 0%,100% {{ transform: rotate(-2.5deg); }} 50% {{ transform: rotate(2.5deg); }} }}
  .title {{ font: 700 54px 'Segoe UI', Helvetica, Arial, sans-serif; fill: #ffffff; }}
  .sub {{ font: 400 19px 'Segoe UI', Helvetica, Arial, sans-serif; fill: #bcd9f7; letter-spacing: .8px; }}
  .fade {{ animation: fi 1.2s ease-out both; }}
  @keyframes fi {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: none; }} }}
  @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
</style>
<rect width="{W}" height="{H}" fill="url(#sky)"/>
<rect width="{W}" height="{H}" fill="url(#grid)"/>
<rect width="{W}" height="{H}" fill="url(#grid5)"/>
{skyline()}
{crane()}
<rect x="0" y="{GROUND}" width="{W}" height="{H - GROUND}" fill="#06152a"/>
<line x1="0" y1="{GROUND}" x2="{W}" y2="{GROUND}" stroke="#7fb4e8" stroke-opacity=".6"/>
<g stroke="#7fb4e8" stroke-opacity=".25">{"".join(f'<line x1="{x}" y1="{GROUND}" x2="{x - 10}" y2="{GROUND + 12}"/>' for x in range(0, W + 20, 20))}</g>
{dims()}
<g class="fade">
  <text x="60" y="118" class="title">{TITLE}</text>
  <text x="62" y="158" class="sub">{SUBTITLE}</text>
</g>
<g font-family="Consolas, 'Courier New', monospace" font-size="10" fill="#7fb4e8" fill-opacity=".7">
  <text x="{W - 12}" y="{H - 10}" text-anchor="end">ESC 1:100 · PRANCHA 01</text>
</g>
</svg>'''

out = Path(__file__).resolve().parent.parent / "assets" / "header.svg"
out.parent.mkdir(exist_ok=True)
out.write_text(svg, encoding="utf-8")
print("ok", out, len(svg) // 1024, "KB", file=sys.stderr)
