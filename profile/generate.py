"""Render a compact ASCII profile from the public GitHub snapshot."""

import json
import subprocess
import sys
from collections import Counter
from datetime import date, timedelta
from html import escape
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent
INK, PAPER, BLUE, GREY = "#0B0B0F", "#F8FAFC", "#2563EB", "#62646A"
QUERY = '''query {
  user(login: "jayyidsptr") {
    repositories(privacy: PUBLIC, ownerAffiliations: OWNER, first: 100, isFork: false) {
      totalCount
      nodes { stargazerCount primaryLanguage { name } }
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}'''


def metrics(user):
    repos = user["repositories"]
    if repos["totalCount"] != len(repos["nodes"]):
        raise ValueError("Repository list is incomplete; add pagination before publishing.")
    calendar = user["contributionsCollection"]["contributionCalendar"]
    days = sorted((day for week in calendar["weeks"] for day in week["contributionDays"]),
                  key=lambda day: day["date"])
    if not days:
        raise ValueError("No contribution calendar returned; keeping the existing snapshot.")
    monthly = Counter()
    active = longest = streak = 0
    previous = None
    for day in days:
        current = date.fromisoformat(day["date"])
        count = day["contributionCount"]
        if count < 0:
            raise ValueError("Contribution counts cannot be negative.")
        monthly[day["date"][:7]] += count
        streak = (streak + 1 if previous == current - timedelta(days=1) else 1) if count else 0
        longest = max(longest, streak)
        active += count > 0
        previous = current
    languages = Counter(repo["primaryLanguage"]["name"] for repo in repos["nodes"]
                        if repo["primaryLanguage"])
    return {"total": calendar["totalContributions"], "repos": repos["totalCount"],
            "active": active, "longest": longest, "months": sorted(monthly.items())[-12:],
            "languages": languages.most_common(5), "updated": days[-1]["date"]}


def text(x, y, value, size=20, color=INK, weight=400):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'font-weight="{weight}">{escape(str(value))}</text>')


def svg(width, height, title, body, background=PAPER):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title">'
            f'<title id="title">{escape(title)}</title>'
            f'<rect width="{width}" height="{height}" fill="{background}" rx="8"/>'
            f'<g font-family="DejaVu Sans Mono, Consolas, monospace">{body}</g></svg>\n')


def profile(data, mobile=False, dark=False):
    w, h = (480, 680) if mobile else (960, 424)
    bg, fg, muted, accent, line = (
        ("#0D1117", "#E6EDF3", "#A0AAB8", "#79A8FF", "#30363D") if dark else
        (PAPER, INK, GREY, BLUE, "#D8DDE5")
    )
    body = text(24, 39, "Putra", 28, fg, 700)
    body += text(24, 68, "@jayyidsptr", 17, accent)
    body += f'<path d="M24 87H{w - 24}" stroke="{line}"/>'
    if mobile:
        logo = ET.parse(ROOT / "logo.svg").getroot().find("{http://www.w3.org/2000/svg}g")
        logo.set("fill", accent)
        body += '<g transform="translate(28 125) scale(0.19)">'
        body += ET.tostring(logo, encoding="unicode") + '</g>'
    else:
        portrait = (ROOT / "avatar.txt").read_text().splitlines()
        if len(portrait) != 36 or any(len(row) > 58 for row in portrait):
            raise ValueError("ASCII logo must fit a 58 by 36 character canvas.")
        body += '<g xml:space="preserve">'
        for i, row in enumerate(portrait):
            body += text(24, 114 + i * 5.8, row, 6.5, accent)
        body += '</g>'
    x = 252 if mobile else 320
    if mobile:
        for i, (value, label) in enumerate([
            (data["repos"], "public repos"), (data["total"], "contributions"),
            (data["active"], "active days"),
        ]):
            body += text(x, 135 + i * 75, value, 28, fg, 700)
            body += text(x, 159 + i * 75, label, 15, muted)
        x, y = 24, 382
    else:
        y = 124
    body += text(x, y, "Founder / PRACODE Studio", 20 if mobile else 23, accent, 700)
    for i, value in enumerate(["Full-stack developer & code mentor.",
                               "Websites, UI/UX design,", "and system integrations."]):
        body += text(x, y + 37 + i * 29, value, 19, fg)
    body += text(x, y + 147, "Based in", 16, muted)
    body += text(x + 112, y + 147, "Indonesia", 18, fg)
    body += text(x, y + 181, "Studio", 16, muted)
    body += text(x + 112, y + 181, "pracodestudio.com", 18, accent)
    if mobile:
        body += f'<path d="M24 592H456" stroke="{line}"/>'
        body += text(24, 625, "TypeScript / React / Next.js", 18, fg)
        body += text(24, 655, "Laravel / Node.js / Figma", 18, muted)
    else:
        body += f'<path d="M24 337H936" stroke="{line}"/>'
        body += text(24, 371, "TypeScript / React / Next.js / Laravel / Node.js / Figma", 18, fg)
        body += text(24, 404,
                     f'{data["repos"]} public repos   /   {data["total"]:,} contributions   /   {data["active"]} active days', 18, accent)
    return svg(w, h, "PRACODE logo. Putra, founder of PRACODE Studio. "
               f'{data["repos"]} public original repos and {data["total"]} contributions in the last 12 months.', body, bg)


def render(user):
    data = metrics(user)
    cards = ROOT / "cards"
    cards.mkdir(exist_ok=True)
    for dark in (False, True):
        for mobile in (False, True):
            name = "profile" + ("-mobile" if mobile else "") + ("-dark" if dark else "-light")
            content = profile(data, mobile, dark)
            ET.fromstring(content)
            (cards / f"{name}.svg").write_text(content)
    template = (ROOT / "README.md").read_text()
    for key in ("total", "repos", "active", "longest", "updated"):
        template = template.replace("{{" + key + "}}", escape(str(data[key])))
    (ROOT.parent / "README.md").write_text(template)


if __name__ == "__main__":
    snapshot = ROOT / "data.json"
    if sys.argv[1:] == ["--refresh"]:
        result = subprocess.run(["gh", "api", "graphql", "--input", "-"],
                                input=json.dumps({"query": QUERY}), text=True,
                                capture_output=True, check=True, timeout=60)
        payload = json.loads(result.stdout)
        if payload.get("errors"):
            raise RuntimeError(payload["errors"])
        user = payload["data"]["user"]
        metrics(user)
    elif not sys.argv[1:]:
        user = json.loads(snapshot.read_text())
    else:
        sys.exit("Usage: python3 profile/generate.py [--refresh]")
    render(user)
    snapshot.write_text(json.dumps(user, indent=2) + "\n")
