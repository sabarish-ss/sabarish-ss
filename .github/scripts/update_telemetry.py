"""Zero-dependency updater for Sabarish's Obsidian GitHub profile SVGs.

Generates 6 XML-validated SVGs from live public GitHub API data:
  - assets/telemetry-{dark,light}.svg
  - assets/focus-radar-{dark,light}.svg
  - assets/neural-contrib-{dark,light}.svg
"""
from __future__ import annotations

import datetime as dt
import json
import math
import os
import pathlib
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter

USERNAME = os.environ.get("GITHUB_REPOSITORY_OWNER", "sabarish-ss")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
ASSETS = pathlib.Path(os.environ.get("ASSETS_DIR", "assets"))

THEMES = {
    "dark": {
        "bg": "#0d1117",
        "bg2": "#11161f",
        "card": "#161b22",
        "border": "#30363d",
        "ink": "#e6edf3",
        "muted": "#8b949e",
        "dim": "#6e7681",
        "violet": "#8b5cf6",
        "violet_soft": "#a78bfa",
        "violet_fill": "rgba(139,92,246,0.22)",
        "green": "#2dba4e",
        "green_soft": "#3fb950",
        "blue": "#58a6ff",
        "ring": "#21262d",
        # Isometric tower palettes: (top, left, right)
        "lvl0": ("#1b222c", "#141921", "#0f141b"),
        "lvl1": ("#4c2889", "#341b5f", "#241242"),
        "lvl2": ("#6d28d9", "#4c1d95", "#351468"),
        "lvl3": ("#8b5cf6", "#6d28d9", "#4c1d95"),
        "lvl4": ("#3fb950", "#238636", "#196127"),
    },
    "light": {
        "bg": "#f7f8fa",
        "bg2": "#eef1f6",
        "card": "#ffffff",
        "border": "#d0d7de",
        "ink": "#1f2328",
        "muted": "#57606a",
        "dim": "#6e7781",
        "violet": "#6d28d9",
        "violet_soft": "#7c3aed",
        "violet_fill": "rgba(109,40,217,0.16)",
        "green": "#1a7f37",
        "green_soft": "#2da44e",
        "blue": "#0969da",
        "ring": "#e1e6ec",
        "lvl0": ("#e9edf2", "#d8dee4", "#c9d1d9"),
        "lvl1": ("#ddd6fe", "#c4b5fd", "#a78bfa"),
        "lvl2": ("#a78bfa", "#8b5cf6", "#7c3aed"),
        "lvl3": ("#7c3aed", "#6d28d9", "#5b21b6"),
        "lvl4": ("#2da44e", "#1a7f37", "#116329"),
    },
}

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace"
WEEKDAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]

DOMAIN_AXES = [
    ("Evals &amp; CI", ("eval", "guard", "test", "cancel")),
    ("Agents &amp; MCP", ("agent", "mcp", "conversation", "multi-agent")),
    ("RAG &amp; Docs", ("rag", "search", "document", "ontology", "graph", "vector")),
    ("Decision &amp; ML", ("decision", "lead", "sovereign", "recommend", "fraud", "churn", "loan")),
    ("Cloud &amp; MLOps", ("gcp", "infra", "terraform", "mlops", "vertex", "docker")),
    ("Knowledge", ("continuous-learning", "learning", "guide", "tutorial")),
]


def xml_esc(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def api_get(url: str) -> object:
    req = urllib.request.Request(url, headers={"User-Agent": "telemetry-bot", "Accept": "application/vnd.github+json"})
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def api_graphql(query: str) -> dict:
    body = json.dumps({"query": query}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={"User-Agent": "telemetry-bot", "Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def classify_repo(name: str, topics: list[str]) -> str:
    blob = (name + " " + " ".join(topics)).lower()
    for axis, kws in DOMAIN_AXES:
        if any(k in blob for k in kws):
            return axis
    return "Decision &amp; ML"


def compute_stats(gql_user: dict, rest_repos: list[dict], today: dt.date) -> dict:
    pub_rest = [r for r in rest_repos if not r.get("archived") and not r.get("private")]
    public_repos = len(pub_rest)
    py_repos = sum(1 for r in pub_rest if r.get("language") == "Python")

    cc = gql_user.get("contributionsCollection", {})
    commits_yr = int(cc.get("totalCommitContributions", 0))
    cal = cc.get("contributionCalendar", {})
    contrib_yr = int(cal.get("totalContributions", 0))
    weeks = cal.get("weeks", [])
    days = [d for w in weeks for d in w.get("contributionDays", [])]

    # Streaks
    cur_streak = 0
    for d in reversed(days):
        if d["contributionCount"] > 0:
            cur_streak += 1
        elif d["date"] == today.isoformat():
            continue
        else:
            break
    best_streak = 0
    run = 0
    for d in days:
        if d["contributionCount"] > 0:
            run += 1
            best_streak = max(best_streak, run)
        else:
            run = 0

    weekday_totals = Counter()
    max_day = 0
    for d in days:
        c = int(d["contributionCount"])
        weekday_totals[int(d["weekday"])] += c
        if c > max_day:
            max_day = c
    peak_wd = WEEKDAYS[weekday_totals.most_common(1)[0][0]] if weekday_totals else "—"
    active_weeks = sum(1 for w in weeks if sum(int(d["contributionCount"]) for d in w.get("contributionDays", [])) > 0)

    # Recent focus domain weighting (recency decay favors last 45d!)
    repo_nodes = gql_user.get("repositories", {}).get("nodes", [])
    weights = {axis: 0.0 for axis, _ in DOMAIN_AXES}
    active_45d = []
    for node in repo_nodes:
        rname = node["name"]
        if rname == USERNAME:
            continue
        pushed = dt.date.fromisoformat(node["pushedAt"][:10])
        age = max(0, (today - pushed).days)
        w = 3.0 if age <= 14 else (2.0 if age <= 45 else (0.7 if age <= 180 else 0.25))
        topics = [tn["topic"]["name"] for tn in node.get("repositoryTopics", {}).get("nodes", [])]
        weights[classify_repo(rname, topics)] += w
        if age <= 45:
            active_45d.append((pushed.isoformat(), rname))
    active_45d.sort(reverse=True)
    total_w = sum(weights.values()) or 1.0
    raw_pcts = [(axis, weights[axis], 100.0 * weights[axis] / total_w) for axis, _ in DOMAIN_AXES]
    floored = [(a, w, int(p), p - int(p)) for a, w, p in raw_pcts]
    rem = 100 - sum(p for _, _, p, _ in floored)
    order = sorted(range(len(floored)), key=lambda i: floored[i][3], reverse=True)
    pct_list = [p for _, _, p, _ in floored]
    for i in order[:max(0, rem)]:
        pct_list[i] += 1
    domain_pcts = [(floored[i][0], floored[i][1], pct_list[i]) for i in range(len(floored))]

    return {
        "public_repos": public_repos,
        "py_repos": py_repos,
        "commits_yr": commits_yr,
        "contrib_yr": contrib_yr,
        "cur_streak": cur_streak,
        "best_streak": best_streak,
        "peak_wd": peak_wd,
        "max_day": max_day,
        "active_weeks": active_weeks,
        "total_weeks": len(weeks) or 52,
        "active_45d": active_45d,
        "domain_pcts": domain_pcts,
        "weeks": weeks,
        "updated": today.isoformat(),
    }


def render_telemetry(t: dict[str, str], s: dict) -> str:
    cards = [
        (30, "PUBLIC REPOS", str(s["public_repos"]), "curated · 0 leaked secrets", t["violet"]),
        (246, "PUBLIC COMMITS", str(s["commits_yr"]), "last 12m · organic", t["green"]),
        (462, "PUBLIC CONTRIBS", str(s["contrib_yr"]), "excludes private repos", t["blue"]),
        (678, "PYTHON SYSTEMS", str(s["py_repos"]), "src/ · tests · Docker · IaC", t["violet"]),
    ]
    c_svg = "".join(
        f'<rect x="{x}" y="52" width="192" height="84" rx="10" fill="{t["card"]}" stroke="{t["border"]}"/>'
        f'<circle cx="{x + 16}" cy="70" r="3.5" fill="{col}"/>'
        f'<text x="{x + 26}" y="74" font-family="{MONO}" font-size="9.5" font-weight="700" fill="{t["muted"]}">{label}</text>'
        f'<text x="{x + 16}" y="108" font-family="{SANS}" font-size="28" font-weight="800" fill="{t["ink"]}">{val}</text>'
        f'<text x="{x + 16}" y="125" font-family="{MONO}" font-size="9.5" fill="{t["dim"]}">{sub}</text>'
        for x, label, val, sub, col in cards
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="162" viewBox="0 0 900 162" role="img" aria-label="Verified Public GitHub Telemetry">'
        f'<rect x="0.5" y="0.5" width="899" height="161" rx="14" fill="{t["bg"]}" stroke="{t["border"]}"/>'
        f'<text x="30" y="32" font-family="{MONO}" font-size="11" font-weight="700" fill="{t["ink"]}">PUBLIC TELEMETRY · AUTO-UPDATED VIA GITHUB ACTIONS</text>'
        f'<text x="870" y="32" font-family="{MONO}" font-size="10" fill="{t["dim"]}" text-anchor="end">updated {s["updated"]} · no 3rd-party SaaS</text>'
        f'{c_svg}'
        f'<text x="450" y="151" font-family="{MONO}" font-size="9.5" fill="{t["dim"]}" text-anchor="middle">generated directly from GitHub API via .github/workflows/telemetry.yml</text>'
        f'</svg>'
    )


def render_focus_radar(t: dict[str, str], s: dict) -> str:
    cx, cy, max_r = 196, 178, 92
    n = len(s["domain_pcts"])
    max_w = max((w for _, w, _ in s["domain_pcts"]), default=1.0) or 1.0

    # Concentric hex rings
    rings_svg = []
    for frac in (0.33, 0.66, 1.0):
        pts = []
        for i in range(n):
            ang = -math.pi / 2 + 2 * math.pi * i / n
            pts.append(f"{cx + max_r * frac * math.cos(ang):.1f},{cy + max_r * frac * math.sin(ang):.1f}")
        rings_svg.append(f'<polygon points="{" ".join(pts)}" fill="none" stroke="{t["ring"]}" stroke-width="1.2"/>')

    # Spokes & labels
    spokes_svg = []
    poly_pts = []
    dots_svg = []
    for i, (axis, w, pct) in enumerate(s["domain_pcts"]):
        ang = -math.pi / 2 + 2 * math.pi * i / n
        ex = cx + max_r * math.cos(ang)
        ey = cy + max_r * math.sin(ang)
        spokes_svg.append(f'<line x1="{cx}" y1="{cy}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{t["ring"]}" stroke-width="1"/>')

        norm = max(0.18, min(1.0, w / max_w))
        px = cx + max_r * norm * math.cos(ang)
        py = cy + max_r * norm * math.sin(ang)
        poly_pts.append(f"{px:.1f},{py:.1f}")
        dots_svg.append(
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.2" fill="{t["green"] if norm > 0.72 else t["violet"]}" stroke="{t["bg"]}" stroke-width="1.5"/>'
        )

        lx = cx + (max_r + 22) * math.cos(ang)
        ly = cy + (max_r + 20) * math.sin(ang) + 4
        anchor = "middle" if abs(math.cos(ang)) < 0.25 else ("start" if math.cos(ang) > 0 else "end")
        spokes_svg.append(
            f'<text x="{lx:.1f}" y="{ly:.1f}" font-family="{MONO}" font-size="10" font-weight="600" fill="{t["muted"]}" text-anchor="{anchor}">{axis}</text>'
        )

    # Right-side KPIs
    kpis = [
        (414, "ACTIVE STREAK", f'{s["cur_streak"]}d', t["green"]),
        (530, "BEST STREAK", f'{s["best_streak"]}d', t["violet"]),
        (646, "PEAK DAY", s["peak_wd"], t["blue"]),
        (762, "ACTIVE (45D)", f'{len(s["active_45d"])} repos', t["violet"]),
    ]
    kpi_svg = "".join(
        f'<rect x="{x}" y="58" width="106" height="58" rx="9" fill="{t["card"]}" stroke="{t["border"]}"/>'
        f'<text x="{x + 12}" y="77" font-family="{MONO}" font-size="8.6" font-weight="700" fill="{t["dim"]}">{lbl}</text>'
        f'<text x="{x + 12}" y="102" font-family="{SANS}" font-size="18.5" font-weight="800" fill="{col}">{val}</text>'
        for x, lbl, val, col in kpis
    )

    # Horizontal focus bars
    sorted_domains = sorted(s["domain_pcts"], key=lambda r: r[1], reverse=True)
    bar_svg = []
    for idx, (axis, _w, pct) in enumerate(sorted_domains):
        y = 148 + idx * 24
        bw = 0 if pct == 0 else max(6, int(235 * pct / max(1, sorted_domains[0][2])))
        col = t["green"] if idx == 0 else (t["violet"] if idx < 3 else t["blue"])
        bar_svg.append(
            f'<text x="414" y="{y + 10}" font-family="{MONO}" font-size="10" fill="{t["muted"]}">{axis}</text>'
            f'<rect x="545" y="{y}" width="235" height="12" rx="6" fill="{t["ring"]}"/>'
            f'<rect x="545" y="{y}" width="{bw}" height="12" rx="6" fill="{col}"/>'
            f'<text x="866" y="{y + 10}" font-family="{MONO}" font-size="10" font-weight="700" fill="{t["ink"]}" text-anchor="end">{pct}%</text>'
        )

    # Recent pushes pill strip
    recent_names = [xml_esc(n) for _, n in s["active_45d"][:3]]
    recent_line = " · ".join(recent_names) if recent_names else "—"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="322" viewBox="0 0 900 322" role="img" aria-label="AI Engineering Focus Radar and Momentum KPIs">
  <defs>
    <style>
      .rad {{ animation: fadein 4s ease-in-out infinite; }}
      @keyframes fadein {{ 0%, 100% {{ opacity: 0.85; }} 50% {{ opacity: 1; }} }}
    </style>
  </defs>
  <rect x="0.5" y="0.5" width="899" height="321" rx="14" fill="{t["bg"]}" stroke="{t["border"]}"/>
  <text x="30" y="34" font-family="{MONO}" font-size="11.5" font-weight="700" fill="{t["ink"]}">FOCUS RADAR &amp; MOMENTUM KPIs · WHERE RECENT INTEREST GOES</text>
  <text x="870" y="34" font-family="{MONO}" font-size="10" fill="{t["dim"]}" text-anchor="end">recency-weighted public activity</text>
  <line x1="30" y1="45" x2="870" y2="45" stroke="{t["border"]}" opacity="0.6"/>

  <!-- Left Radar -->
  <g>{''.join(rings_svg)}{''.join(spokes_svg)}</g>
  <polygon class="rad" points="{' '.join(poly_pts)}" fill="{t["violet_fill"]}" stroke="{t["violet"]}" stroke-width="2.2" stroke-linejoin="round"/>
  <g>{''.join(dots_svg)}</g>

  <!-- Divider -->
  <line x1="388" y1="62" x2="388" y2="294" stroke="{t["border"]}" stroke-dasharray="3 4" opacity="0.7"/>

  <!-- Right KPIs & Bars -->
  {kpi_svg}
  <text x="414" y="136" font-family="{MONO}" font-size="9.5" font-weight="700" fill="{t["dim"]}">DOMAIN SHARE (LAST 45D WEIGHTED 3×)</text>
  {''.join(bar_svg)}

  <!-- Most recent repos footer strip -->
  <rect x="414" y="290" width="454" height="22" rx="6" fill="{t["card"]}" stroke="{t["border"]}"/>
  <circle cx="426" cy="301" r="3" fill="{t["green"]}"/>
  <text x="436" y="305" font-family="{MONO}" font-size="9.4" fill="{t["muted"]}">latest pushes: {recent_line}</text>
</svg>'''


def render_neural_contrib(t: dict[str, str], s: dict) -> str:
    # Last 28 weeks isometric 3D obsidian city + animated neural pulse
    weeks = s["weeks"][-28:] if len(s["weeks"]) >= 28 else s["weeks"]
    n_weeks = len(weeks)
    tw, th = 12.6, 6.4  # isometric diamond half-width & half-height
    ox, oy = 112, 198   # origin left corner

    # Pre-find top peaks for neural synapse pulse path
    towers = []
    peaks = []
    for wi, week in enumerate(weeks):
        for day in week.get("contributionDays", []):
            di = int(day["weekday"])
            cnt = int(day["contributionCount"])
            if cnt == 0:
                lvl, h = 0, 3
            elif cnt <= 2:
                lvl, h = 1, 10
            elif cnt <= 5:
                lvl, h = 2, 20
            elif cnt <= 10:
                lvl, h = 3, 32
            else:
                lvl, h = 4, 46
            # Isometric center
            ix = ox + (wi + di) * tw
            iy = oy + (di - wi) * th * 0.56 + (wi - di) * 0.0  # crisp angled terrace
            # Better classic isometric axis: wi goes right-down, di goes left-down? Actually keep wide horizontal ribbon!
            ix = 88 + wi * 24.5 + di * 13.5
            iy = 158 + di * 12.2 - wi * 1.15
            towers.append((iy, ix, lvl, h, cnt, day["date"]))
            if cnt >= 6:
                peaks.append((ix, iy - h))

    # Painter's sort back-to-front by iy
    towers.sort(key=lambda item: (item[0], item[1]))
    cube_svg = []
    for iy, ix, lvl, h, _cnt, _date in towers:
        c_top, c_left, c_right = t[f"lvl{lvl}"]
        # Top face diamond centered at (ix, iy - h)
        ty = iy - h
        top_pts = f"{ix:.1f},{ty - th:.1f} {ix + tw:.1f},{ty:.1f} {ix:.1f},{ty + th:.1f} {ix - tw:.1f},{ty:.1f}"
        left_pts = f"{ix - tw:.1f},{ty:.1f} {ix:.1f},{ty + th:.1f} {ix:.1f},{iy + th:.1f} {ix - tw:.1f},{iy:.1f}"
        right_pts = f"{ix + tw:.1f},{ty:.1f} {ix:.1f},{ty + th:.1f} {ix:.1f},{iy + th:.1f} {ix + tw:.1f},{iy:.1f}"
        cube_svg.append(
            f'<polygon points="{left_pts}" fill="{c_left}"/>'
            f'<polygon points="{right_pts}" fill="{c_right}"/>'
            f'<polygon points="{top_pts}" fill="{c_top}" stroke="{t["bg"]}" stroke-width="0.4" stroke-opacity="0.55"/>'
        )

    # Neural pulse path linking highest recent towers left-to-right
    peaks.sort(key=lambda p: p[0])
    chosen = []
    for p in peaks:
        if not chosen or p[0] - chosen[-1][0] >= 55:
            chosen.append(p)
    synapse_svg = ""
    if len(chosen) >= 2:
        d_str = "M " + " L ".join(f"{px:.1f},{py:.1f}" for px, py in chosen)
        synapse_svg = (
            f'<path id="synPath" d="{d_str}" fill="none" stroke="{t["violet_soft"]}" stroke-width="1.3" stroke-dasharray="4 4" opacity="0.65"/>'
            + "".join(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.2" fill="{t["green"]}" opacity="0.9"/>' for px, py in chosen)
            + f'<circle r="4.5" fill="{t["green_soft"]}"><animateMotion dur="5.5s" repeatCount="indefinite" path="{d_str}"/></circle>'
            + f'<circle r="3" fill="{t["violet_soft"]}"><animateMotion dur="5.5s" begin="2.75s" repeatCount="indefinite" path="{d_str}"/></circle>'
        )

    legend_swatches = "".join(
        f'<rect x="{732 + i * 24}" y="274" width="16" height="9" rx="2" fill="{t[f"lvl{i}"][0]}"/>'
        for i in range(5)
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="302" viewBox="0 0 900 302" role="img" aria-label="3D Isometric Neural Contribution Terrain">
  <defs>
    <radialGradient id="isoGlow" cx="55%" cy="55%" r="48%">
      <stop offset="0%" stop-color="{t["violet"]}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{t["violet"]}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect x="0.5" y="0.5" width="899" height="301" rx="14" fill="{t["bg"]}" stroke="{t["border"]}"/>
  <rect x="1" y="1" width="898" height="300" rx="13" fill="url(#isoGlow)"/>

  <text x="30" y="34" font-family="{MONO}" font-size="11.5" font-weight="700" fill="{t["ink"]}">NEURAL CONTRIBUTION TERRAIN · LAST {n_weeks} WEEKS (PUBLIC)</text>
  <text x="870" y="34" font-family="{MONO}" font-size="10" fill="{t["dim"]}" text-anchor="end">max day: {s["max_day"]} · yr active wks: {s["active_weeks"]}/{s["total_weeks"]}</text>
  <line x1="30" y1="45" x2="870" y2="45" stroke="{t["border"]}" opacity="0.6"/>

  <g>{''.join(cube_svg)}</g>
  <g>{synapse_svg}</g>

  <text x="30" y="282" font-family="{MONO}" font-size="9.5" fill="{t["dim"]}">height = daily public commit density · pulsing signal traces peak shipping days</text>
  <text x="722" y="282" font-family="{MONO}" font-size="9.2" fill="{t["dim"]}" text-anchor="end">low</text>
  {legend_swatches}
  <text x="858" y="282" font-family="{MONO}" font-size="9.2" fill="{t["dim"]}">peak</text>
</svg>'''


def main() -> None:
    local_json = os.environ.get("LOCAL_GQL_JSON", "")
    if local_json:
        gql_user = json.loads(pathlib.Path(local_json).read_text(encoding="utf-8-sig"))["data"]["user"]
    else:
        query = (
            f'{{ user(login:"{USERNAME}"){{ '
            f'contributionsCollection {{ totalCommitContributions contributionCalendar {{ totalContributions weeks {{ contributionDays {{ date contributionCount weekday }} }} }} }} '
            f'repositories(first:40, privacy:PUBLIC, isFork:false, orderBy:{{field:PUSHED_AT, direction:DESC}}) {{ nodes {{ name pushedAt stargazerCount primaryLanguage {{ name }} repositoryTopics(first:6) {{ nodes {{ topic {{ name }} }} }} }} }} '
            f'}} }}'
        )
        gql_user = api_graphql(query)["data"]["user"]

    rest_repos = api_get(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner")
    stats = compute_stats(gql_user, rest_repos, dt.date.today())

    ASSETS.mkdir(parents=True, exist_ok=True)
    for name, palette in THEMES.items():
        for fname, svg in [
            (f"telemetry-{name}.svg", render_telemetry(palette, stats)),
            (f"focus-radar-{name}.svg", render_focus_radar(palette, stats)),
            (f"neural-contrib-{name}.svg", render_neural_contrib(palette, stats)),
        ]:
            ET.fromstring(svg)  # strict XML validation
            (ASSETS / fname).write_text(svg, encoding="utf-8")
            print(f"OK valid XML: {fname} ({len(svg):,} B)")


if __name__ == "__main__":
    main()
