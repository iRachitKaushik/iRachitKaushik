from html import escape
from generate import ASSETS, THEMES, FONT

PANELS = {
    "about": {
        "command": "cat ~/about.txt",
        "lines": [
            ("text", "Independent developer focused on"),
            ("text", "software engineering and artificial intelligence."),
            ("muted", ""),
            ("text", "Building practical applications while developing"),
            ("text", "a deeper understanding of intelligent systems."),
        ],
    },
    "projects": {
        "command": "ls -la ~/projects",
        "lines": [
            ("accent", "PROJECT                         STATUS"),
            ("muted", "──────────────────────────────────────"),
            ("success", "spendwise/                      live"),
            ("text", "Personal finance and expense analytics."),
            ("muted", ""),
            ("success", "portfolio/                      live"),
            ("text", "Personal engineering website."),
        ],
    },
    "stack": {
        "command": "neofetch",
        "lines": [
            ("accent", "rachit@engineering"),
            ("muted", "──────────────────────────────────────"),
            ("text", "OS          macOS"),
            ("text", "Shell       Zsh"),
            ("text", "Languages   Python, C++"),
            ("text", "Web         Next.js, TypeScript"),
            ("text", "Database    SQL, MySQL"),
            ("text", "VCS         Git, GitHub"),
        ],
    },
    "learning": {
        "command": "tree ~/learning",
        "lines": [
            ("accent", "learning/"),
            ("text", "├── Artificial Intelligence"),
            ("text", "├── Machine Learning"),
            ("text", "├── Deep Learning"),
            ("text", "├── Software Engineering"),
            ("text", "├── Algorithms"),
            ("text", "└── Mathematics"),
        ],
    },
    "contact": {
        "command": "ls ~/contact",
        "lines": [
            ("accent", "portfolio    rachitkaushik.engineer"),
            ("accent", "linkedin     @irachitkaushik"),
            ("accent", "leetcode     @iRachitKaushik"),
        ],
    },
    "footer": {
        "command": "systemctl status developer",
        "lines": [
            ("success", "● BUILDING & LEARNING"),
            ("text", "Create more than you consume."),
            ("muted", ""),
            ("success", "rachit@engineering ~ ❯ █"),
        ],
    },
}


def generate_panel(name, data, theme):
    c = THEMES[theme]

    width = 840
    height = 88 + len(data["lines"]) * 29

    body = []

    for index, (color, value) in enumerate(data["lines"]):
        y = 83 + index * 29

        body.append(
            f'<text x="24" y="{y}" '
            f'font-size="18" '
            f'fill="{c[color]}">'
            f'{escape(value)}</text>'
        )

    lines = "\n".join(body)

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg"
     width="{width}" height="{height}"
     viewBox="0 0 {width} {height}">

  <title>{escape(name)}</title>

  <rect x="1" y="1"
        width="{width - 2}"
        height="{height - 2}"
        rx="10"
        fill="{c['background']}"
        stroke="{c['border']}"/>

  <g font-family="{FONT}"
     xml:space="preserve">

    <text x="24" y="30"
          font-size="15"
          fill="{c['success']}">❯ {escape(data['command'])}</text>

    <line x1="24" y1="48"
          x2="816" y2="48"
          stroke="{c['border']}"/>

    {lines}
  </g>
</svg>
"""

    path = ASSETS / theme / f"{name}.svg"
    path.write_text(svg.strip(), encoding="utf-8")

    print(f"[OK] {theme}/{name}.svg")


if __name__ == "__main__":
    for theme in THEMES:
        for name, data in PANELS.items():
            generate_panel(name, data, theme)

    print("\n[SUCCESS] All 12 Nord panels generated.")
