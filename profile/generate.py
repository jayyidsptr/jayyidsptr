"""Render self-contained profile cards from a public GitHub snapshot."""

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
    createdAt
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
    days = sorted(
        (day for week in calendar["weeks"] for day in week["contributionDays"]),
        key=lambda day: day["date"],
    )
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
    languages = Counter(
        repo["primaryLanguage"]["name"] for repo in repos["nodes"] if repo["primaryLanguage"]
    )
    return {
        "total": calendar["totalContributions"], "repos": repos["totalCount"],
        "active": active, "longest": longest, "months": sorted(monthly.items())[-12:],
        "languages": languages.most_common(5), "updated": days[-1]["date"],
    }


def text(x, y, value, size=24, color=INK, weight=400):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'font-weight="{weight}">{escape(str(value))}</text>')


def rect(x, y, width, height, color, radius=0):
    return (f'<rect x="{x}" y="{y}" width="{width}" height="{height}" '
            f'fill="{color}" rx="{radius}"/>')


def svg(width, height, title, body, background=PAPER):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title">'
            f'<title id="title">{escape(title)}</title>'
            f'<g font-family="Arial, Helvetica, sans-serif">'
            f'{rect(0, 0, width, height, background, 16)}{body}</g></svg>\n')


def brand(x, y, size):
    element = ET.parse(ROOT / "brand.svg").getroot().find("{http://www.w3.org/2000/svg}g")
    element.set("fill", PAPER)
    return f'<g transform="translate({x} {y}) scale({size / 1000})">{ET.tostring(element, encoding="unicode")}</g>'


def hero(mobile):
    w, h = (480, 550) if mobile else (960, 390)
    body = text(36, 48, "jayyidsptr / Indonesia", 20, PAPER)
    body += text(32, 158 if mobile else 175, "Putra.", 104 if mobile else 128, PAPER, 700)
    body += text(36, 210 if mobile else 242, "I build for the web.", 29 if mobile else 34, PAPER, 700)
    body += text(36, 252 if mobile else 280, "Full-stack developer", 23, PAPER)
    body += text(36, 284 if mobile else 312, "& code mentor.", 23, PAPER)
    x, y, pw, ph = (24, 324, 432, 202) if mobile else (650, 24, 286, 342)
    body += rect(x, y, pw, ph, BLUE, 10)
    body += brand(x + (250 if mobile else 68), y + (28 if mobile else 36), 150)
    body += text(x + 26, y + (76 if mobile else 251), "PRACODE", 32, PAPER, 700)
    body += text(x + 26, y + (108 if mobile else 281), "Studio", 25, PAPER)
    body += text(x + 26, y + ph - 24, "Design. Code. Deliver.", 19, PAPER)
    return svg(w, h, "Putra. Full-stack developer and code mentor in Indonesia. Building PRACODE Studio.", body, INK)


def studio(mobile):
    w, h = (480, 305) if mobile else (960, 180)
    body = text(32, 47, "Currently building", 21, GREY)
    body += text(32, 96, "PRACODE Studio", 34 if mobile else 40, INK, 700)
    lines = ["Websites, UI/UX design,", "and system integrations", "for businesses in Indonesia."] if mobile else ["Websites, UI/UX design, and system integrations."]
    for i, line in enumerate(lines):
        body += text(32, 140 + 32 * i, line, 23, GREY)
    body += text(32 if mobile else 695, 267 if mobile else 96, "pracodestudio.com", 23, BLUE, 700)
    return svg(w, h, "PRACODE Studio: websites, UI/UX design, and system integrations. Visit pracodestudio.com.", body)


def activity(data, mobile):
    w, h = (480, 520) if mobile else (960, 400)
    body = text(32, 48, "GitHub, in numbers", 26, PAPER, 700)
    body += text(32, 144, f'{data["total"]:,}', 90, PAPER, 700)
    body += text(32, 190, "contributions / last 12 months", 22, PAPER)
    for i, (value, label) in enumerate([
        (data["repos"], "public originals"), (data["active"], "active days"),
        (data["longest"], "longest streak, days"),
    ]):
        x, y = (32, 245 + i * 82) if mobile else (405 + i * 181, 128)
        body += text(x, y, value, 46, PAPER, 700)
        body += text(x, y + 29, label, 19 if mobile else 17, PAPER)
    chart_x, chart_y, chart_w = (215, 274, 230) if mobile else (32, 235, 896)
    months = data["months"]
    step = chart_w / len(months)
    peak = max((count for _, count in months), default=0) or 1
    for i, (month, count) in enumerate(months):
        bar_h = round(count / peak * (125 if mobile else 70))
        x = round(chart_x + i * step)
        body += rect(x, chart_y + 125 - bar_h if mobile else chart_y + 70 - bar_h,
                     round(step - 6), max(2, bar_h), PAPER, 2)
        if not mobile or i % 3 == 0 or i == len(months) - 1:
            body += text(x, chart_y + (154 if mobile else 98),
                         date.fromisoformat(month + "-01").strftime("%b"), 15 if mobile else 18, PAPER)
    body += text(215 if mobile else 32, 250 if mobile else 223,
                 "Monthly activity" if mobile else "Monthly contributions", 18 if mobile else 20, PAPER)
    body += text(32, h - 25, f'GitHub API · updated {data["updated"]}', 18, PAPER)
    title = (f'{data["total"]} contributions in the last 12 months; {data["repos"]} public non-fork repositories; '
             f'{data["active"]} active days; longest streak {data["longest"]} days. Updated {data["updated"]}.')
    return svg(w, h, title, body, BLUE)


def languages(data, mobile):
    w, h = (480, 400) if mobile else (960, 220)
    body = text(32, 48, "Languages across my repos", 27, INK, 700)
    body += text(32, 81, "Public originals, by primary language", 20, GREY)
    if not data["languages"]:
        body += text(32, 145, "No language data available yet.", 23, GREY)
    for i, (name, count) in enumerate(data["languages"]):
        x, y = (32, 135 + i * 51) if mobile else (32 + i * 180, 137)
        body += text(x, y, name, 23, INK, 700)
        body += text(x if not mobile else 333, y + (38 if not mobile else 0), f'{count} repos', 21, BLUE)
    return svg(w, h, "Primary languages across public non-fork repositories: " +
               ", ".join(f"{name}: {count}" for name, count in data["languages"]), body)


PROJECTS = [
    ("qosmos", "Qosmos", "Education / REST API", "An open question bank", "for Indonesian schools.", "TypeScript"),
    ("sholawat", "appSholawat", "Reading / Progressive web app", "Find and read sholawat lyrics", "in a responsive web app.", "JavaScript"),
    ("db-sholawat", "dbSholawat", "Content / REST API", "Sholawat lyrics in Arabic,", "Latin script, and translation.", "JavaScript"),
    ("pra-clean", "praClean", "Developer tools / Linux", "An interactive Bash utility", "for Linux server maintenance.", "Shell"),
]


def project(item, index, mobile):
    _, name, category, line1, line2, language = item
    w, h = (480, 270) if mobile else (960, 174)
    body = text(28, 42, f'0{index}', 22, BLUE, 700)
    body += text(78, 42, category, 20, GREY)
    body += text(28, 101, name, 36, INK, 700)
    body += text(28, 234 if mobile else 143, language, 20, BLUE)
    x, y = (28, 152) if mobile else (445, 79)
    body += text(x, y, line1, 24, GREY) + text(x, y + 33, line2, 24, GREY)
    return svg(w, h, f'{name}: {line1} {line2} {language}. Open repository.', body)


def stack(mobile):
    w, h = (480, 465) if mobile else (960, 285)
    body = text(32, 48, "What I work with", 29, INK, 700)
    rows = [("Frontend", "TypeScript · React · Next.js"),
            ("Backend", "Node.js · PHP · Laravel"),
            ("Data & delivery", "MySQL · Docker · Vercel"),
            ("Design", "Figma · UI/UX")]
    for i, (label, value) in enumerate(rows):
        y = 98 + i * (92 if mobile else 48)
        body += text(32, y, label, 22, BLUE, 700)
        body += text(32 if mobile else 260, y + (33 if mobile else 0), value, 23, INK)
    return svg(w, h, "Tools: TypeScript, React, Next.js, Node.js, PHP, Laravel, MySQL, Docker, Vercel, Figma and UI/UX.", body)


def footer(mobile):
    w, h = (480, 285) if mobile else (960, 225)
    body = text(32, 48, "Have a project in mind?", 23, PAPER)
    body += text(32, 111, "Let's work on it.", 42 if mobile else 58, PAPER, 700)
    body += text(32, 160 if mobile else 166, "Website · Design · Integration", 22, PAPER)
    body += text(32 if mobile else 650, h - 34, "Talk to PRACODE Studio", 24, PAPER, 700)
    return svg(w, h, "Have a project in mind? Talk to PRACODE Studio about websites, design and integration.", body, INK)


def render(user):
    data = metrics(user)
    cards = ROOT / "cards"
    cards.mkdir(exist_ok=True)
    for mobile in (False, True):
        suffix = "-mobile" if mobile else ""
        outputs = {"hero": hero(mobile), "studio": studio(mobile),
                   "activity": activity(data, mobile), "languages": languages(data, mobile),
                   "stack": stack(mobile), "footer": footer(mobile)}
        for index, item in enumerate(PROJECTS, 1):
            outputs[item[0]] = project(item, index, mobile)
        for name, content in outputs.items():
            ET.fromstring(content)
            (cards / f"{name}{suffix}.svg").write_text(content)
    template = (ROOT / "README.md").read_text()
    alt = f'{data["total"]} contributions in the last 12 months, {data["repos"]} public original repos, {data["active"]} active days, and a {data["longest"]}-day longest streak. Updated {data["updated"]}.'
    template = template.replace("{{activity_alt}}", escape(alt, quote=True))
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
