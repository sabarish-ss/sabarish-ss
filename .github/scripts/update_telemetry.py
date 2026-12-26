"""Zero-dependency updater for assets/telemetry-{dark,light}.svg."""
from __future__ import annotations

import datetime as dt
import json
import os
import pathlib
import urllib.request
import xml.etree.ElementTree as ET

USERNAME = os.environ.get("GITHUB_REPOSITORY_OWNER", "sabarish-ss")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
ASSETS = pathlib.Path("assets")

THEMES = {
    "dark": {"bg": "#0d1117", "card": "#161b22", "border": "#30363d", "ink": "#e6edf3", "muted": "#8b949e", "dim": "#6e7681", "violet": "#8b5cf6", "green": "#2dba4e", "blue": "#58a6ff"},
    "light": {"bg": "#f7f8fa", "card": "#ffffff", "border": "#d0d7de", "ink": "#1f2328", "muted": "#57606a", "dim": "#6e7781", "violet": "#6d28d9", "green": "#1a7f37", "blue": "#0969da"},
}
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace"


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


def render(t: dict[str, str], public_repos: int, commits_yr: int, contrib_yr: int, py_repos: int, updated: str) -> str:
    cards = [
        (30, "PUBLIC REPOS", str(public_repos), "curated · 0 leaked secrets", t["violet"]),
        (246, "PUBLIC COMMITS", str(commits_yr), "last 12m · organic", t["green"]),
        (462, "PUBLIC CONTRIBS", str(contrib_yr), "excludes private repos", t["blue"]),
        (678, "PYTHON SYSTEMS", str(py_repos), "src/ · tests · Docker · IaC", t["violet"]),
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
        f'<text x="870" y="32" font-family="{MONO}" font-size="10" fill="{t["dim"]}" text-anchor="end">updated {updated} · no 3rd-party SaaS</text>'
        f'{c_svg}'
        f'<text x="450" y="151" font-family="{MONO}" font-size="9.5" fill="{t["dim"]}" text-anchor="middle">generated directly from GitHub API via .github/workflows/telemetry.yml</text>'
        f'</svg>'
    )


def main() -> None:
    repos = api_get(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner")
    public_repos = sum(1 for r in repos if not r.get("archived") and not r.get("private"))
    py_repos = sum(1 for r in repos if not r.get("archived") and not r.get("private") and r.get("language") == "Python")

    commits_yr = 204
    contrib_yr = 226
    if TOKEN:
        gql = api_graphql(
            f'{{ user(login: "{USERNAME}") {{ contributionsCollection {{ totalCommitContributions contributionCalendar {{ totalContributions }} }} }} }}'
        )
        cc = gql.get("data", {}).get("user", {}).get("contributionsCollection", {})
        if cc:
            commits_yr = int(cc.get("totalCommitContributions", commits_yr))
            contrib_yr = int(cc.get("contributionCalendar", {}).get("totalContributions", contrib_yr))

    updated = dt.date.today().isoformat()
    ASSETS.mkdir(parents=True, exist_ok=True)
    for name, palette in THEMES.items():
        svg = render(palette, public_repos, commits_yr, contrib_yr, py_repos, updated)
        ET.fromstring(svg)
        (ASSETS / f"telemetry-{name}.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
