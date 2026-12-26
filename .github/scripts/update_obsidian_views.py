"""Seamless Monochrome + Warm Brass-Amber Obsidian Profile SVG Generator (v4).

Consensus output of the 6-persona panel (Google, Claude, OpenAI, Qwen, Sheldon, Penny):
  - ZERO blue/green/purple neon AI-slop.
  - Exact GitHub background parity: #0d1117 (dark) / #ffffff (light), NO outer card borders.
  - Single restrained accent: muted brass-amber (#c89b54 dark / #8c5f24 light).
  - ZERO mention of excluded repos (ai-lead-generation) anywhere.
  - ZERO employer/company names or private data.
  - ZERO vanity anti-signals (no 4d streak, no 12/53 weeks).

Outputs (XML-validated):
  - assets/masthead-{dark,light}.svg
  - assets/schematic-{dark,light}.svg
  - assets/focus-radar-{dark,light}.svg
  - assets/terrain-{dark,light}.svg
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

# Hard exclusion list: never featured in charts, latest-pushes, or domain shares
EXCLUDED_REPOS = {USERNAME, "ai-lead-generation"}

THEMES = {
    "dark": {
        "bg": "#0d1117",
        "surface": "#151920",
        "line": "#2d3139",
        "line_soft": "#1f242c",
        "ink": "#e8e5df",
        "muted": "#949088",
        "dim": "#6b675f",
        "amber": "#c89b54",
        "amber_soft": "#d4ad6a",
        "amber_fill": "rgba(200,155,84,0.14)",
        "amber_wash": "rgba(200,155,84,0.08)",
        # Isometric terrain: monochrome charcoal -> warm stone -> muted brass-amber peaks
        "lvl0": ("#161a21", "#111419", "#0d1015"),
        "lvl1": ("#2b2926", "#211f1c", "#181715"),
        "lvl2": ("#4a4236", "#393229", "#2b261f"),
        "lvl3": ("#806944", "#665335", "#4c3e27"),
        "lvl4": ("#c89b54", "#a37c40", "#7f5f30"),
    },
    "light": {
        "bg": "#ffffff",
        "surface": "#f7f5f0",
        "line": "#dad5cc",
        "line_soft": "#ebe7df",
        "ink": "#1f1d1a",
        "muted": "#5c5850",
        "dim": "#7d776d",
        "amber": "#8c5f24",
        "amber_soft": "#a37130",
        "amber_fill": "rgba(140,95,36,0.12)",
        "amber_wash": "rgba(140,95,36,0.07)",
        # Isometric terrain: warm paper -> sand -> taupe -> muted bronze peaks
        "lvl0": ("#efeae1", "#e3ddd2", "#d6cfc3"),
        "lvl1": ("#ddd5c6", "#cec5b4", "#bfb5a2"),
        "lvl2": ("#c4b59b", "#b2a286", "#9f8f73"),
        "lvl3": ("#a68658", "#917247", "#7a5e38"),
        "lvl4": ("#8c5f24", "#734d1b", "#5c3d14"),
    },
}

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace"
WEEKDAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]

DOMAIN_AXES = [
    ("Evals &amp; Gates", ("eval", "guard", "cancel", "test")),
    ("Retrieval &amp; RAG", ("rag", "search", "document", "ontology", "vector")),
    ("Decision &amp; ML", ("decision", "sovereign", "recommend", "fraud", "churn", "loan")),
    ("Agent Labs", ("agent", "mcp", "conversation", "multi-agent")),
    ("Cloud &amp; IaC", ("gcp", "infra", "terraform", "mlops", "vertex", "docker")),
    ("Teaching &amp; Notes", ("continuous-learning", "learning", "guide")),
]


def xml_esc(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def api_get(url: str) -> object:
    req = urllib.request.Request(url, headers={"User-Agent": "obsidian-views-bot", "Accept": "application/vnd.github+json"})
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def api_graphql(query: str) -> dict:
    body = json.dumps({"query": query}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={"User-Agent": "obsidian-views-bot", "Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"},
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
    py_repos = sum(1 for r in pub_rest if r.get("language") == "Python" and r.get("name") not in EXCLUDED_REPOS)
    total_py_repos = sum(1 for r in pub_rest if r.get("language") == "Python")

    cc = gql_user.get("contributionsCollection", {})
    commits_yr = int(cc.get("totalCommitContributions", 0))
    cal = cc.get("contributionCalendar", {})
    contrib_yr = int(cal.get("totalContributions", 0))
    weeks = cal.get("weeks", [])
    days = [d for w in weeks for d in w.get("contributionDays", [])]

    weekday_totals = Counter()
    max_day = 0
    for d in days:
        c = int(d["contributionCount"])
        weekday_totals[int(d["weekday"])] += c
        if c > max_day:
            max_day = c
    peak_wd = WEEKDAYS[weekday_totals.most_common(1)[0][0]] if weekday_totals else "—"

    repo_nodes = gql_user.get("repositories", {}).get("nodes", [])
    weights = {axis: 0.0 for axis, _ in DOMAIN_AXES}
    active_45d: list[tuple[str, str]] = []
    for node in repo_nodes:
        rname = node["name"]
        if rname in EXCLUDED_REPOS:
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
    raw = [(axis, weights[axis], 100.0 * weights[axis] / total_w) for axis, _ in DOMAIN_AXES]
    floored = [(a, w, int(p), p - int(p)) for a, w, p in raw]
    rem = 100 - sum(p for _, _, p, _ in floored)
    order = sorted(range(len(floored)), key=lambda i: floored[i][3], reverse=True)
    pct_list = [p for _, _, p, _ in floored]
    for i in order[:max(0, rem)]:
        pct_list[i] += 1
    domain_pcts = [(floored[i][0], floored[i][1], pct_list[i]) for i in range(len(floored))]

    return {
        "public_repos": public_repos,
        "py_repos": py_repos,
        "total_py_repos": total_py_repos,
        "commits_yr": commits_yr,
        "contrib_yr": contrib_yr,
        "peak_wd": peak_wd,
        "max_day": max_day,
        "active_45d": active_45d,
        "domain_pcts": domain_pcts,
        "weeks": weeks,
        "updated": today.isoformat(),
    }


def make_masthead(t: dict[str, str]) -> str:
    # Seamless borderless masthead — warm human voice, 4-node Obsidian link line, muted amber accent.
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="140" viewBox="0 0 900 140" role="img" aria-label="Sabarish S — AI Engineer">
  <rect width="900" height="140" fill="{t["bg"]}"/>
  <line x1="0" y1="139" x2="900" y2="139" stroke="{t["line"]}" stroke-width="1"/>

  <!-- Left: warm nameplate & plain-English thesis -->
  <text x="12" y="24" font-family="{MONO}" font-size="9.5" fill="{t["dim"]}" letter-spacing="0.8">BANGALORE &middot; FROM MEGA-SCALE RISK OPS TO AI SYSTEMS</text>
  <text x="12" y="72" font-family="{SANS}" font-size="40" font-weight="700" letter-spacing="-1.1" fill="{t["ink"]}">Sabarish S</text>
  <text x="12" y="100" font-family="{SANS}" font-size="15.5" font-weight="400" fill="{t["muted"]}">I build AI systems that check their own work &#8212; and say &ldquo;I don&#8217;t know&rdquo; instead of bluffing.</text>
  <text x="12" y="122" font-family="{MONO}" font-size="10" fill="{t["dim"]}">clarity over hype &middot; explicit tradeoffs &middot; reproducible infrastructure</text>

  <!-- Right: tiny static Obsidian 4-node constellation -->
  <g>
    <line x1="658" y1="68" x2="722" y2="48" stroke="{t["line"]}" stroke-width="1.2"/>
    <line x1="722" y1="48" x2="796" y2="82" stroke="{t["line"]}" stroke-width="1.2"/>
    <line x1="796" y1="82" x2="870" y2="54" stroke="{t["line"]}" stroke-width="1.2"/>
    <line x1="658" y1="68" x2="796" y2="82" stroke="{t["line_soft"]}" stroke-width="1" stroke-dasharray="2 3"/>
    <line x1="722" y1="48" x2="870" y2="54" stroke="{t["line_soft"]}" stroke-width="1" stroke-dasharray="2 3"/>

    <circle cx="658" cy="68" r="3.5" fill="{t["muted"]}"/>
    <circle cx="722" cy="48" r="4" fill="{t["muted"]}"/>
    <circle cx="796" cy="82" r="5" fill="{t["amber"]}"/>
    <circle cx="870" cy="54" r="3.5" fill="{t["muted"]}"/>

    <text x="658" y="88" font-family="{MONO}" font-size="9" fill="{t["dim"]}" text-anchor="middle">retrieve</text>
    <text x="722" y="36" font-family="{MONO}" font-size="9" fill="{t["dim"]}" text-anchor="middle">score</text>
    <text x="796" y="104" font-family="{MONO}" font-size="9" font-weight="600" fill="{t["amber"]}" text-anchor="middle">check</text>
    <text x="870" y="42" font-family="{MONO}" font-size="9" fill="{t["dim"]}" text-anchor="middle">ship</text>
  </g>
</svg>'''


def make_schematic(t: dict[str, str]) -> str:
    # Seamless borderless 4-node flow map with readable plain-English guardrails
    nodes = [
        (12, "01", "RETRIEVE", "rag-guard-pg", "Hybrid Postgres + MCP", "refuses if unsure"),
        (240, "02", "SCORE", "decision-system", "Single-pass probabilities", "explicit thresholds"),
        (468, "03", "EVALUATE", "llm-evals-order-cancel", "Policy &amp; judge harness", "mock CI gate (3/3)"),
        (696, "04", "DEPLOY", "InfraBuild-GCP", "Terraform &amp; Cloud Run", "6 automated checks"),
    ]
    n_svg = []
    for x, idx, step, repo, desc, gate in nodes:
        n_svg.append(
            f'<rect x="{x}" y="48" width="192" height="122" rx="4" fill="{t["surface"]}" stroke="{t["line"]}" stroke-width="1"/>'
            f'<text x="{x + 14}" y="70" font-family="{MONO}" font-size="9.5" fill="{t["amber"]}" font-weight="700">{idx} &middot; {step}</text>'
            f'<text x="{x + 14}" y="94" font-family="{MONO}" font-size="11.2" font-weight="700" fill="{t["ink"]}">{repo}</text>'
            f'<text x="{x + 14}" y="114" font-family="{SANS}" font-size="11" fill="{t["muted"]}">{desc}</text>'
            f'<line x1="{x + 14}" y1="130" x2="{x + 178}" y2="130" stroke="{t["line_soft"]}" stroke-width="1"/>'
            f'<rect x="{x + 14}" y="138" width="164" height="22" rx="3" fill="{t["amber_wash"]}"/>'
            f'<circle cx="{x + 24}" cy="149" r="2.6" fill="{t["amber"]}"/>'
            f'<text x="{x + 33}" y="152.5" font-family="{MONO}" font-size="9.5" fill="{t["amber_soft"]}">{gate}</text>'
        )
    arrows = "".join(
        f'<line x1="{x1}" y1="109" x2="{x2}" y2="109" stroke="{t["muted"]}" stroke-width="1.2" marker-end="url(#ar)"/>'
        for x1, x2 in ((204, 236), (432, 464), (660, 692))
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="196" viewBox="0 0 900 196" role="img" aria-label="How the core AI systems interlock">
  <defs>
    <marker id="ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M0,1 L10,5 L0,9 z" fill="{t["muted"]}"/>
    </marker>
  </defs>
  <rect width="900" height="196" fill="{t["bg"]}"/>
  <text x="12" y="24" font-family="{MONO}" font-size="10" font-weight="700" fill="{t["ink"]}" letter-spacing="0.6">HOW THE SYSTEMS INTERLOCK</text>
  <text x="888" y="24" font-family="{MONO}" font-size="9.5" fill="{t["dim"]}" text-anchor="end">amber strip = deterministic check enforced in code / SQL</text>
  <line x1="12" y1="34" x2="888" y2="34" stroke="{t["line_soft"]}" stroke-width="1"/>
  {arrows}
  {''.join(n_svg)}
  <text x="12" y="188" font-family="{MONO}" font-size="9.2" fill="{t["dim"]}">Note: node 03 full repo name is llm-evals-order-cancel-agent; node 04 default branch is dev.</text>
</svg>'''


def make_focus_radar(t: dict[str, str], s: dict) -> str:
    # Seamless borderless 6-axis Focus Radar + honest KPIs (no 4d streak!)
    cx, cy, max_r = 162, 152, 78
    n = len(s["domain_pcts"])
    max_w = max((w for _, w, _ in s["domain_pcts"]), default=1.0) or 1.0

    rings = []
    for frac in (0.33, 0.66, 1.0):
        pts = [
            f"{cx + max_r * frac * math.cos(-math.pi / 2 + 2 * math.pi * i / n):.1f},"
            f"{cy + max_r * frac * math.sin(-math.pi / 2 + 2 * math.pi * i / n):.1f}"
            for i in range(n)
        ]
        rings.append(f'<polygon points="{" ".join(pts)}" fill="none" stroke="{t["line"]}" stroke-width="0.9" opacity="0.8"/>')

    spokes, poly_pts, dots = [], [], []
    for i, (axis, w, _pct) in enumerate(s["domain_pcts"]):
        ang = -math.pi / 2 + 2 * math.pi * i / n
        ex, ey = cx + max_r * math.cos(ang), cy + max_r * math.sin(ang)
        spokes.append(f'<line x1="{cx}" y1="{cy}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{t["line_soft"]}" stroke-width="1"/>')
        norm = max(0.16, min(1.0, w / max_w))
        px, py = cx + max_r * norm * math.cos(ang), cy + max_r * norm * math.sin(ang)
        poly_pts.append(f"{px:.1f},{py:.1f}")
        dots.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.2" fill="{t["amber"]}" stroke="{t["bg"]}" stroke-width="1.2"/>')
        lx = cx + (max_r + 18) * math.cos(ang)
        ly = cy + (max_r + 17) * math.sin(ang) + 3.5
        anchor = "middle" if abs(math.cos(ang)) < 0.25 else ("start" if math.cos(ang) > 0 else "end")
        spokes.append(f'<text x="{lx:.1f}" y="{ly:.1f}" font-family="{MONO}" font-size="9.5" fill="{t["muted"]}" text-anchor="{anchor}">{axis}</text>')

    kpis = [
        (376, "PUBLIC REPOS", str(s["public_repos"])),
        (506, "ACTIVE (45D)", f'{len(s["active_45d"])} repos'),
        (636, "PUBLIC COMMITS", str(s["commits_yr"])),
        (766, "PEAK WEEKDAY", s["peak_wd"]),
    ]
    kpi_svg = "".join(
        f'<rect x="{x}" y="50" width="118" height="50" rx="4" fill="{t["surface"]}" stroke="{t["line"]}" stroke-width="1"/>'
        f'<text x="{x + 12}" y="68" font-family="{MONO}" font-size="8.4" fill="{t["dim"]}" letter-spacing="0.4">{lbl}</text>'
        f'<text x="{x + 12}" y="89" font-family="{SANS}" font-size="18" font-weight="700" fill="{t["ink"]}">{val}</text>'
        for x, lbl, val in kpis
    )

    sorted_d = sorted(s["domain_pcts"], key=lambda r: r[1], reverse=True)
    bars = []
    for idx, (axis, _w, pct) in enumerate(sorted_d):
        y = 126 + idx * 21
        bw = 0 if pct == 0 else max(5, int(290 * pct / max(1, sorted_d[0][2])))
        fill = t["amber"] if idx == 0 else (t["muted"] if idx < 3 else t["dim"])
        bars.append(
            f'<text x="376" y="{y + 9.5}" font-family="{MONO}" font-size="9.6" fill="{t["muted"]}">{axis}</text>'
            f'<rect x="524" y="{y + 1}" width="290" height="8" rx="2" fill="{t["line_soft"]}"/>'
            f'<rect x="524" y="{y + 1}" width="{bw}" height="8" rx="2" fill="{fill}"/>'
            f'<text x="884" y="{y + 9.5}" font-family="{MONO}" font-size="9.6" font-weight="600" fill="{t["ink"]}" text-anchor="end">{pct}%</text>'
        )

    latest = " · ".join(xml_esc(n) for _, n in s["active_45d"][:3]) or "—"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="280" viewBox="0 0 900 280" role="img" aria-label="Public repo focus distribution radar">
  <rect width="900" height="280" fill="{t["bg"]}"/>
  <text x="12" y="24" font-family="{MONO}" font-size="10" font-weight="700" fill="{t["ink"]}" letter-spacing="0.6">WHERE RECENT FOCUS GOES</text>
  <text x="888" y="24" font-family="{MONO}" font-size="9.2" fill="{t["dim"]}" text-anchor="end">public repo focus distribution, not self-graded mastery &middot; updated {s["updated"]}</text>
  <line x1="12" y1="34" x2="888" y2="34" stroke="{t["line_soft"]}" stroke-width="1"/>

  <g>{''.join(rings)}{''.join(spokes)}</g>
  <polygon points="{' '.join(poly_pts)}" fill="{t["amber_fill"]}" stroke="{t["amber"]}" stroke-width="1.8" stroke-linejoin="round"/>
  <g>{''.join(dots)}</g>

  <line x1="348" y1="50" x2="348" y2="256" stroke="{t["line_soft"]}" stroke-width="1"/>
  {kpi_svg}
  {''.join(bars)}
  <text x="376" y="264" font-family="{MONO}" font-size="9.2" fill="{t["dim"]}">latest featured pushes: {latest} &middot; live calendar: {s["contrib_yr"]} public contribs (12m)</text>
</svg>'''


def make_terrain(t: dict[str, str], s: dict) -> str:
    # Seamless borderless 3D isometric terrain — monochrome charcoal/stone -> muted brass-amber peaks.
    # Echoes Monte Carlo risk surfaces & topographic elevation contours. Zero blue/green neon!
    weeks = s["weeks"][-28:] if len(s["weeks"]) >= 28 else s["weeks"]
    tw, th = 12.6, 6.3
    towers = []
    for wi, week in enumerate(weeks):
        for day in week.get("contributionDays", []):
            di = int(day["weekday"])
            cnt = int(day["contributionCount"])
            if cnt == 0:
                lvl, h = 0, 2.5
            elif cnt <= 2:
                lvl, h = 1, 9
            elif cnt <= 5:
                lvl, h = 2, 18
            elif cnt <= 10:
                lvl, h = 3, 29
            else:
                lvl, h = 4, 42
            ix = 68 + wi * 25.0 + di * 14.0
            iy = 148 + di * 11.4 - wi * 1.1
            towers.append((iy, ix, lvl, h))

    towers.sort(key=lambda item: (item[0], item[1]))
    cubes = []
    for iy, ix, lvl, h in towers:
        c_top, c_left, c_right = t[f"lvl{lvl}"]
        ty = iy - h
        top = f"{ix:.1f},{ty - th:.1f} {ix + tw:.1f},{ty:.1f} {ix:.1f},{ty + th:.1f} {ix - tw:.1f},{ty:.1f}"
        left = f"{ix - tw:.1f},{ty:.1f} {ix:.1f},{ty + th:.1f} {ix:.1f},{iy + th:.1f} {ix - tw:.1f},{iy:.1f}"
        right = f"{ix + tw:.1f},{ty:.1f} {ix:.1f},{ty + th:.1f} {ix:.1f},{iy + th:.1f} {ix + tw:.1f},{iy:.1f}"
        cubes.append(
            f'<polygon points="{left}" fill="{c_left}"/>'
            f'<polygon points="{right}" fill="{c_right}"/>'
            f'<polygon points="{top}" fill="{c_top}" stroke="{t["bg"]}" stroke-width="0.45" stroke-opacity="0.6"/>'
        )

    swatches = "".join(
        f'<rect x="{766 + i * 21}" y="229" width="14" height="8" rx="1.5" fill="{t[f"lvl{i}"][0]}"/>'
        for i in range(5)
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="252" viewBox="0 0 900 252" role="img" aria-label="28-week public contribution terrain">
  <rect width="900" height="252" fill="{t["bg"]}"/>
  <text x="12" y="24" font-family="{MONO}" font-size="10" font-weight="700" fill="{t["ink"]}" letter-spacing="0.6">SHIPPING TERRAIN &middot; LAST {len(weeks)} WEEKS (PUBLIC)</text>
  <text x="888" y="24" font-family="{MONO}" font-size="9.2" fill="{t["dim"]}" text-anchor="end">max single day: {s["max_day"]} &middot; self-hosted via GitHub Actions</text>
  <line x1="12" y1="34" x2="888" y2="34" stroke="{t["line_soft"]}" stroke-width="1"/>
  <g>{''.join(cubes)}</g>
  <text x="12" y="236" font-family="{MONO}" font-size="9.2" fill="{t["dim"]}">elevation = daily public commit density &middot; echoes Monte Carlo surface modeling</text>
  <text x="758" y="236" font-family="{MONO}" font-size="9" fill="{t["dim"]}" text-anchor="end">low</text>
  {swatches}
  <text x="874" y="236" font-family="{MONO}" font-size="9" fill="{t["dim"]}">peak</text>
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
            (f"masthead-{name}.svg", make_masthead(palette)),
            (f"schematic-{name}.svg", make_schematic(palette)),
            (f"focus-radar-{name}.svg", make_focus_radar(palette, stats)),
            (f"terrain-{name}.svg", make_terrain(palette, stats)),
        ]:
            ET.fromstring(svg)  # strict XML check
            (ASSETS / fname).write_text(svg, encoding="utf-8")
            print(f"OK valid XML: {fname} ({len(svg):,} B)")


if __name__ == "__main__":
    main()
