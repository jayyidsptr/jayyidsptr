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
            f'<defs><clipPath id="canvas">{rect(0, 0, width, height, PAPER, 20)}</clipPath></defs>'
            f'<g font-family="Arial, Helvetica, sans-serif" clip-path="url(#canvas)">'
            f'{rect(0, 0, width, height, background)}{body}</g></svg>\n')


def brand(x, y, size):
    element = ET.parse(ROOT / "brand.svg").getroot().find("{http://www.w3.org/2000/svg}g")
    element.set("fill", PAPER)
    return f'<g transform="translate({x} {y}) scale({size / 1000})">{ET.tostring(element, encoding="unicode")}</g>'


def hero(mobile):
    w, h = (480, 660) if mobile else (960, 490)
    body = text(32 if mobile else 44, 48, "jayyidsptr / Indonesia", 20, PAPER)
    body += '<g font-family="Georgia, Times New Roman, serif" font-style="italic">'
    body += text(28 if mobile else 38, 167 if mobile else 220, "Putra.", 118 if mobile else 154, PAPER)
    body += '</g>'
    body += text(32 if mobile else 44, 225 if mobile else 286,
                 "Founder, PRACODE Studio", 28 if mobile else 32, PAPER, 700)
    body += text(32 if mobile else 44, 265 if mobile else 332, "Full-stack developer & code mentor.", 22 if mobile else 25, PAPER)
    x, y, pw, ph = (42, 315, 396, 222) if mobile else (654, 72, 250, 316)
    body += f'<g transform="rotate({-3 if mobile else 5} {x + pw / 2} {y + ph / 2})">'
    body += rect(x, y, pw, ph, INK, 12)
    body += brand(x + (245 if mobile else 55), y + (39 if mobile else 28), 126 if mobile else 140)
    body += text(x + 25, y + (76 if mobile else 210), "PRACODE", 31, PAPER, 700)
    body += text(x + 25, y + (118 if mobile else 260), "Studio", 24, PAPER)
    body += text(x + 25, y + ph - 20, "Founded by Putra.", 17, PAPER)
    body += '</g>'
    strip_y = h - (84 if mobile else 72)
    body += rect(0, strip_y, w, h - strip_y, PAPER)
    body += text(32 if mobile else 44, strip_y + 35 if mobile else strip_y + 46,
                 "Thoughtful interfaces." if mobile else "Thoughtful interfaces. Useful software.", 23 if mobile else 27, INK, 700)
    if mobile:
        body += text(32, h - 17, "Useful software.", 23, INK, 700)
    return svg(w, h, "Putra, founder of PRACODE Studio. Full-stack developer and code mentor in Indonesia.", body, BLUE)


def studio(mobile):
    w, h = (480, 335) if mobile else (960, 245)
    body = text(32, 46, "The studio I founded", 21, PAPER)
    body += text(32, 108, "PRACODE Studio.", 43 if mobile else 55, PAPER, 700)
    x, y = (32, 166) if mobile else (540, 68)
    for i, line in enumerate(["Websites. UI/UX design.", "System integrations."]):
        body += text(x, y + i * 35, line, 24, PAPER)
    body += text(32, h - 63, "Independent studio / Indonesia", 20, PAPER)
    body += text(32 if mobile else 540, h - 27 if mobile else h - 63,
                 "pracodestudio.com", 24, PAPER, 700)
    return svg(w, h, "PRACODE Studio, founded by Putra. Websites, UI/UX design and system integrations in Indonesia.", body, INK)


def activity(data, mobile):
    w, h = (480, 600) if mobile else (960, 430)
    body = text(32, 38, "The work, in commits.", 24, PAPER, 700)
    body += text(28, 174 if mobile else 186, f'{data["total"]:,}', 110 if mobile else 120, PAPER, 700)
    body += text(32, 225 if mobile else 239, "contributions / last 12 months", 22, PAPER)
    if not mobile:
        body += rect(640, 24, 296, 382, BLUE, 12)
    for i, (value, label) in enumerate([
        (data["repos"], "Original repos"), (data["active"], "Active days"),
        (data["longest"], "Best streak" if mobile else "Best streak, days"),
    ]):
        x, y = (32 + i * 148, 286) if mobile else (670, 106 + i * 121)
        body += text(x, y, value, 46 if mobile else 55, PAPER, 700)
        body += text(x, y + (31 if mobile else 42), label, 19 if mobile else 21, PAPER)
    chart_x, chart_y, chart_w = (32, 389, 416) if mobile else (32, 285, 568)
    months = data["months"]
    step = chart_w / len(months)
    peak = max((count for _, count in months), default=0) or 1
    for i, (month, count) in enumerate(months):
        bar_h = round(count / peak * (115 if mobile else 70))
        x = round(chart_x + i * step)
        body += rect(x, chart_y + (115 if mobile else 70) - bar_h,
                     round(step - 7), max(2, bar_h), BLUE, 2)
        if not mobile or i % 3 == 0 or i == len(months) - 1:
            body += text(x, chart_y + (143 if mobile else 98),
                         date.fromisoformat(month + "-01").strftime("%b"), 15 if mobile else 18, PAPER)
    body += text(32, 363 if mobile else 272, "Monthly contributions", 20, PAPER)
    body += text(32, h - 24, f'Updated {data["updated"]} · best streak measured in days', 16 if mobile else 17, PAPER)
    title = (f'{data["total"]} contributions in the last 12 months; {data["repos"]} public non-fork repositories; '
             f'{data["active"]} active days; longest streak {data["longest"]} days. Updated {data["updated"]}.')
    return svg(w, h, title, body, INK)


def languages(data, mobile):
    w, h = (480, 440) if mobile else (960, 265)
    body = text(32, 48, "Languages in the mix.", 30, INK, 700)
    body += text(32, 81, "Public originals, by primary language", 20, GREY)
    if not data["languages"]:
        body += text(32, 145, "No language data available yet.", 23, GREY)
    for i, (name, count) in enumerate(data["languages"]):
        x, y = (32, 141 + i * 62) if mobile else (32 + i * 180, 132)
        body += text(x, y, name, 23, INK, 700)
        body += text(x if not mobile else 398, y + (60 if not mobile else 0), count, 21 if mobile else 42, BLUE, 700)
        width = 143 * count / max(value for _, value in data["languages"])
        body += rect(220 if mobile else x, y - 12 if mobile else y + 83, width, 8, BLUE, 3)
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
    w, h = (480, 340) if mobile else (960, 245)
    cover = BLUE if index % 2 else INK
    monogram = ["Q", "sh", "db", "P"][index - 1]
    body = rect(0 if mobile else 16, 0 if mobile else 16, w if mobile else 214, 90 if mobile else 213, cover, 12)
    body += '<g font-family="Georgia, Times New Roman, serif" font-style="italic">'
    body += text(366 if mobile else 48, 73 if mobile else 165, monogram, 73 if mobile else 115, PAPER)
    body += '</g>'
    body += text(28 if mobile else 270, 38 if mobile else 46, f'0{index} / Selected project', 19, PAPER if mobile else GREY)
    body += text(28 if mobile else 270, 146 if mobile else 99, name, 39, INK, 700)
    x, y = (28, 192) if mobile else (270, 143)
    body += text(x, y, line1, 24, GREY) + text(x, y + 33, line2, 24, GREY)
    body += text(28 if mobile else 270, h - 31, language, 21, BLUE, 700)
    body += text(285 if mobile else 768, h - 31, "View repository", 20, INK)
    return svg(w, h, f'{name}: {line1} {line2} {language}. Open repository.', body)


def stack(mobile):
    w, h = (480, 505) if mobile else (960, 320)
    body = text(32, 52, "Design × engineering.", 34 if mobile else 40, INK, 700)
    rows = [("Frontend", "TypeScript · React · Next.js"),
            ("Backend", "Node.js · PHP · Laravel"),
            ("Data & delivery", "MySQL · Docker · Vercel"),
            ("Design", "Figma · UI/UX")]
    for i, (label, value) in enumerate(rows):
        y = 109 + i * (92 if mobile else 48)
        body += text(32, y, label, 22, BLUE, 700)
        body += text(32 if mobile else 260, y + (33 if mobile else 0), value, 23, INK)
    return svg(w, h, "Tools: TypeScript, React, Next.js, Node.js, PHP, Laravel, MySQL, Docker, Vercel, Figma and UI/UX.", body)


def footer(mobile):
    w, h = (480, 345) if mobile else (960, 285)
    body = text(32, 48, "Have something in mind?", 23, PAPER)
    body += '<g font-family="Georgia, Times New Roman, serif" font-style="italic">'
    body += text(28, 126 if mobile else 151, "Let's make", 59 if mobile else 86, PAPER)
    body += text(28 if mobile else 451, 196 if mobile else 151, "it happen.", 59 if mobile else 86, PAPER)
    body += '</g>'
    body += text(32, h - 70, "Work directly with the founder.", 23, PAPER)
    body += text(32 if mobile else 658, h - 29 if mobile else h - 70,
                 "Talk to PRACODE Studio", 23, PAPER, 700)
    return svg(w, h, "Work directly with Putra, founder of PRACODE Studio. Discuss your website, UI/UX design or integration project.", body, BLUE)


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
