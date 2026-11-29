import json
import os
import re
import calendar
from pathlib import Path
from html import escape
from urllib.request import Request, urlopen

from generate import THEMES, ASSETS, FONT

USERNAME = "iRachitKaushik"
ROOT = Path(__file__).resolve().parents[1]
API = "https://api.github.com"

QUERY = """
query($login: String!) {
  user(login: $login) {
    repositories(privacy: PUBLIC) {
      totalCount
    }
    contributionsCollection {
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
            contributionLevel
          }
        }
      }
    }
  }
}
"""


def request_json(url, payload=None, token=None):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "Nord-Profile-Analytics",
    }

    if token:
        headers["Authorization"] = f"Bearer {token}"

    data = None

    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode()

    request = Request(url, data=data, headers=headers)

    with urlopen(request, timeout=30) as response:
        return json.load(response)


def fetch_contributions():
    token = os.environ.get("PROFILE_DATA_TOKEN")

    if not token:
        raise RuntimeError("PROFILE_DATA_TOKEN is missing")

    result = request_json(
        f"{API}/graphql",
        payload={
            "query": QUERY,
            "variables": {"login": USERNAME},
        },
        token=token,
    )

    if result.get("errors"):
        raise RuntimeError(str(result["errors"]))

    user = result["data"]["user"]
    collection = user["contributionsCollection"]

    if collection["restrictedContributionsCount"] != 0:
        raise RuntimeError(
            "Restricted contributions detected. "
            "Public dashboard update cancelled."
        )

    return {
        "repositories": user["repositories"]["totalCount"],
        "calendar": collection["contributionCalendar"],
    }


def fetch_commits():
    # Unauthenticated REST requests expose public data only.
    commits = request_json(
        f"{API}/repos/{USERNAME}/SpendWise/commits"
        "?per_page=5"
    )

    return [
        {
            "sha": commit["sha"][:7],
            "message": commit["commit"]["message"].splitlines()[0],
        }
        for commit in commits
    ]


def svg_document(width, height, theme, body):
    c = THEMES[theme]

    return f"""
<svg xmlns="http://www.w3.org/2000/svg"
     width="{width}" height="{height}"
     viewBox="0 0 {width} {height}">
  <rect x="1" y="1"
        width="{width-2}" height="{height-2}"
        rx="10" fill="{c['background']}"
        stroke="{c['border']}"/>
  <g font-family="{FONT}">
    {body}
  </g>
</svg>
""".strip()


def generate_stats(data, theme):
    c = THEMES[theme]
    total = data["calendar"]["totalContributions"]
    repos = data["repositories"]

    body = f"""
    <text x="16" y="25" font-size="12"
          fill="{c['success']}">❯ github --stats</text>

    <text x="16" y="51" font-size="11"
          fill="{c['muted']}">CONTRIBUTIONS · 1 YEAR</text>

    <text x="16" y="88" font-size="30"
          font-weight="600"
          fill="{c['accent']}">{total}</text>

    <line x1="16" y1="103" x2="284" y2="103"
          stroke="{c['border']}"/>

    <text x="16" y="126" font-size="11"
          fill="{c['muted']}">PUBLIC REPOSITORIES</text>

    <text x="16" y="163" font-size="30"
          font-weight="600"
          fill="{c['accent']}">{repos}</text>
    """

    return svg_document(300, 180, theme, body)


def generate_heatmap(data, theme):
    c = THEMES[theme]

    colors = (
        ["#3B4252", "#4C566A", "#5E81AC",
         "#81A1C1", "#88C0D0"]
        if theme == "dark"
        else
        ["#D8DEE9", "#B8CDDC", "#81A1C1",
         "#5E81AC", "#426C88"]
    )

    levels = {
        "NONE": 0,
        "FIRST_QUARTILE": 1,
        "SECOND_QUARTILE": 2,
        "THIRD_QUARTILE": 3,
        "FOURTH_QUARTILE": 4,
    }

    body = [
        f'<text x="20" y="26" font-size="13" '
        f'fill="{c["success"]}">❯ contributions --year</text>'
    ]

    last_month = None

    for col, week in enumerate(data["calendar"]["weeks"]):
        x = 45 + col * 14

        for day in week["contributionDays"]:
            date = day["date"]
            year, month, number = map(int, date.split("-"))

            weekday = calendar.weekday(year, month, number)
            row = (weekday + 1) % 7

            y = 58 + row * 14
            level = levels[day["contributionLevel"]]

            if month != last_month:
                body.append(
                    f'<text x="{x}" y="47" font-size="10" '
                    f'fill="{c["muted"]}">'
                    f'{calendar.month_abbr[month]}</text>'
                )
                last_month = month

            body.append(
                f'<rect x="{x}" y="{y}" '
                f'width="11" height="11" rx="2" '
                f'fill="{colors[level]}">'
                f'<title>{date}: '
                f'{day["contributionCount"]} contributions'
                f'</title></rect>'
            )

    for label, row in [("Mon", 1), ("Wed", 3), ("Fri", 5)]:
        body.append(
            f'<text x="12" y="{67+row*14}" '
            f'font-size="10" fill="{c["muted"]}">'
            f'{label}</text>'
        )

    body.append(
        f'<text x="650" y="180" font-size="10" '
        f'fill="{c["muted"]}">Less</text>'
    )

    for i, color in enumerate(colors):
        body.append(
            f'<rect x="{685+i*14}" y="170" '
            f'width="11" height="11" rx="2" '
            f'fill="{color}"/>'
        )

    body.append(
        f'<text x="760" y="180" font-size="10" '
        f'fill="{c["muted"]}">More</text>'
    )

    return svg_document(840, 195, theme, "\n".join(body))


def generate_activity(commits, theme):
    c = THEMES[theme]

    body = [
        f'<text x="20" y="28" font-size="13" '
        f'fill="{c["success"]}">❯ git log --oneline -5</text>',
        f'<text x="20" y="48" font-size="11" '
        f'fill="{c["muted"]}">SpendWise / public repository</text>'
    ]

    for i, commit in enumerate(commits):
        y = 76 + i * 25
        message = commit["message"]

        if len(message) > 85:
            message = message[:82] + "..."

        body.append(
            f'<text x="20" y="{y}" font-size="12" '
            f'fill="{c["accent"]}">{escape(commit["sha"])}</text>'
        )

        body.append(
            f'<text x="88" y="{y}" font-size="12" '
            f'fill="{c["text"]}">{escape(message)}</text>'
        )

    return svg_document(840, 195, theme, "\n".join(body))


def main():
    # Fetch and validate all data before replacing existing assets.
    data = fetch_contributions()
    commits = fetch_commits()

    generated = {}

    for theme in THEMES:
        generated[ASSETS / theme / "stats.svg"] = (
            generate_stats(data, theme)
        )
        generated[ASSETS / theme / "heatmap.svg"] = (
            generate_heatmap(data, theme)
        )
        generated[ASSETS / theme / "activity.svg"] = (
            generate_activity(commits, theme)
        )

    import xml.etree.ElementTree as ET

    for content in generated.values():
        ET.fromstring(content)

    for path, content in generated.items():
        path.write_text(content, encoding="utf-8")
        print(f"[OK] {path.relative_to(ROOT)}")

    print("\nContributions:", data["calendar"]["totalContributions"])
    print("Public repositories:", data["repositories"])
    print("Public commit entries:", len(commits))
    print("\n[SUCCESS] GitHub activity assets generated.")


if __name__ == "__main__":
    main()
