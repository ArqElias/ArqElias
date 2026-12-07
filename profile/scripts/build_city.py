#!/usr/bin/env python3
"""Transforma o gráfico de contribuições do GitHub numa cidade.

Cada quadradinho (dia) vira um lote:
  nível 0 -> terreno vazio      nível 1 -> casinha
  nível 2 -> sobrado            nível 3 -> prédio
  nível 4 -> torre com antena e janelas piscando

Uso:
  GITHUB_TOKEN=... python3 build_city.py USUARIO          # dados reais
  python3 build_city.py --demo                            # dados fictícios (teste)
Gera assets/city-dark.svg e assets/city-light.svg
"""
import json
import os
import random
import sys
import urllib.request
from datetime import date, timedelta
from pathlib import Path

CELL_W, CELL_H = 17, 19          # passo horizontal / vertical de cada lote
LEFT, TOP = 34, 26               # margens (esquerda p/ rótulos de dia, topo p/ meses)
MONTHS = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]
LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}

THEMES = {
    "dark": dict(
        bg="#0d1117", text="#8b949e", ground="#30363d", lot="#30363d",
        house=["#2f6fb5", "#3d85d1"], roof=["#c9573f", "#e0694f"],
        block=["#2a5f9e", "#2f6fb5"], tower=["#2f7fd1", "#58a6ff"],
        win="#ffd978", dark_win="#0d2a4d", door="#0d2a4d", line="#9cc9f5",
    ),
    "light": dict(
        bg="#ffffff", text="#57606a", ground="#d0d7de", lot="#d0d7de",
        house=["#7fb4e8", "#5a9de0"], roof=["#d9694f", "#c9573f"],
        block=["#5a9de0", "#3d85d1"], tower=["#2f6fb5", "#1f4f8a"],
        win="#ffcf5c", dark_win="#cfe3f7", door="#1f4f8a", line="#1f4f8a",
    ),
}


def fetch(user, token):
    query = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
      totalContributions weeks{contributionDays{contributionCount contributionLevel date weekday}}}}}}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"u": user}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "city-profile"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        sys.exit(f"Erro GraphQL: {data['errors']}")
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [
        [(d["date"], LEVELS[d["contributionLevel"]], d["contributionCount"]) for d in w["contributionDays"]]
        for w in cal["weeks"]
    ]
    return weeks, cal["totalContributions"]


def demo():
    random.seed(3)
    start = date.today() - timedelta(days=364)
    start -= timedelta(days=(start.weekday() + 1) % 7)  # domingo
    weeks, total = [], 0
    for w in range(53):
        days = []
        for d in range(7):
            day = start + timedelta(days=w * 7 + d)
            if day > date.today():
                break
            lvl = random.choices([0, 1, 2, 3, 4], [30, 28, 20, 14, 8])[0]
            if d in (0, 6):
                lvl = max(0, lvl - 1)
            total += lvl * 2
            days.append((day.isoformat(), lvl, lvl * 2))
        weeks.append(days)
    return weeks, total


def lot(level, x, y, t, seed):
    """Desenha um lote; (x, y) = canto inferior esquerdo da célula."""
    b = y + CELL_H - 3            # linha do chão
    cx = x + CELL_W / 2 - 1
    r = random.Random(seed)
    if level == 0:
        return (f'<line x1="{x + 3}" y1="{b}" x2="{x + CELL_W - 5}" y2="{b}" stroke="{t["lot"]}" stroke-width="1.5" stroke-dasharray="2 2"/>')
    if level == 1:  # casinha
        w, h = 9, 6
        return (f'<rect x="{cx - w / 2}" y="{b - h}" width="{w}" height="{h}" fill="{t["house"][0]}"/>'
                f'<polygon points="{cx - w / 2 - 1.5},{b - h} {cx},{b - h - 5} {cx + w / 2 + 1.5},{b - h}" fill="{t["roof"][0]}"/>'
                f'<rect x="{cx - 1}" y="{b - 3.5}" width="2" height="3.5" fill="{t["door"]}"/>')
    if level == 2:  # sobrado
        w, h = 10, 9
        return (f'<rect x="{cx - w / 2}" y="{b - h}" width="{w}" height="{h}" fill="{t["house"][1]}"/>'
                f'<polygon points="{cx - w / 2 - 1.5},{b - h} {cx},{b - h - 5.5} {cx + w / 2 + 1.5},{b - h}" fill="{t["roof"][1]}"/>'
                f'<rect x="{cx - 1}" y="{b - 3.5}" width="2" height="3.5" fill="{t["door"]}"/>'
                f'<rect x="{cx - 3.5}" y="{b - 7}" width="2" height="2" fill="{t["win"]}" class="w" style="animation-delay:{r.random() * 6:.1f}s"/>'
                f'<rect x="{cx + 1.5}" y="{b - 7}" width="2" height="2" fill="{t["win"]}" class="w" style="animation-delay:{r.random() * 6:.1f}s"/>')
    # prédios: nível 3 e 4
    w = 10 if level == 3 else 9
    h = 13 if level == 3 else 16
    fill = t["block"][1] if level == 3 else t["tower"][0]
    parts = [f'<rect x="{cx - w / 2}" y="{b - h}" width="{w}" height="{h}" fill="{fill}"/>']
    if level == 4:
        parts.append(f'<line x1="{cx}" y1="{b - h}" x2="{cx}" y2="{b - h - 3}" stroke="{t["line"]}" stroke-width="1"/>')
        parts.append(f'<circle cx="{cx}" cy="{b - h - 3.5}" r="1.2" fill="#ff6b5e" class="bk" style="animation-delay:{r.random() * 2:.1f}s"/>')
    rows = (h - 3) // 4
    for rr in range(rows):
        for cc in range(2):
            wx = cx - w / 2 + 2 + cc * 4
            wy = b - h + 2 + rr * 4
            if r.random() < 0.6:
                parts.append(f'<rect x="{wx}" y="{wy}" width="2.2" height="2.2" fill="{t["win"]}" class="w" style="animation-delay:{r.random() * 8:.1f}s"/>')
            else:
                parts.append(f'<rect x="{wx}" y="{wy}" width="2.2" height="2.2" fill="{t["dark_win"]}"/>')
    return "".join(parts)


def render(weeks, total, theme):
    t = THEMES[theme]
    n = len(weeks)
    width = LEFT + n * CELL_W + 14
    height = TOP + 7 * CELL_H + 34
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="Cidade de contribuições: {total} contribuições no último ano">',
        "<style>"
        ".w{animation:tw 6s ease-in-out infinite}"
        "@keyframes tw{0%,100%{opacity:1}45%,60%{opacity:.2}}"
        ".bk{animation:bk 1.6s steps(1) infinite}"
        "@keyframes bk{0%,100%{opacity:1}50%{opacity:.1}}"
        f"text{{font:10px 'Segoe UI',Helvetica,Arial,sans-serif;fill:{t['text']}}}"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
        "</style>",
        f'<rect width="{width}" height="{height}" rx="6" fill="{t["bg"]}"/>',
    ]
    # rótulos de dia da semana (dom=0)
    for row, label in ((1, "Seg"), (3, "Qua"), (5, "Sex")):
        out.append(f'<text x="6" y="{TOP + row * CELL_H + CELL_H - 5}">{label}</text>')
    last_month = None
    for wi, days in enumerate(weeks):
        if not days:
            continue
        x = LEFT + wi * CELL_W
        month = int(days[0][0][5:7]) - 1
        if month != last_month and wi < n - 1:
            out.append(f'<text x="{x}" y="{TOP - 10}">{MONTHS[month]}</text>')
            last_month = month
        for di, (iso, lvl, count) in enumerate(days):
            y = TOP + di * CELL_H
            out.append(f'<g><title>{count} contribuições em {iso}</title>{lot(lvl, x, y, t, wi * 7 + di)}</g>')
    gy = TOP + 7 * CELL_H + 4
    out.append(f'<line x1="{LEFT}" y1="{gy}" x2="{width - 10}" y2="{gy}" stroke="{t["ground"]}"/>')
    # legenda
    lx = width - 10 - 5 * 22 - 62
    out.append(f'<text x="{lx - 4}" y="{gy + 17}" text-anchor="end">Terreno</text>')
    for i in range(5):
        out.append(lot(i, lx + i * 22, gy + 3, t, 100 + i))
    out.append(f'<text x="{lx + 5 * 22 + 4}" y="{gy + 17}">Arranha-céu</text>')
    out.append(f'<text x="{LEFT}" y="{gy + 17}">{total} contribuições no último ano</text>')
    out.append("</svg>")
    return "".join(out)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--demo" in sys.argv:
        weeks, total = demo()
    else:
        token = os.environ.get("GITHUB_TOKEN")
        if not args or not token:
            sys.exit("Uso: GITHUB_TOKEN=... build_city.py USUARIO   (ou --demo)")
        weeks, total = fetch(args[0], token)
    outdir = Path(__file__).resolve().parent.parent / "assets"
    outdir.mkdir(exist_ok=True)
    for theme in THEMES:
        (outdir / f"city-{theme}.svg").write_text(render(weeks, total, theme), encoding="utf-8")
    print("ok", total, "contribuições", file=sys.stderr)


if __name__ == "__main__":
    main()
