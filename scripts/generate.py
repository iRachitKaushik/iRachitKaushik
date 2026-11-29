
from pathlib import Path
from html import escape
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"

FONT = "SF Mono, Menlo, Consolas, monospace"

THEMES = {
    "dark": {
        "background": "#2E3440",
        "surface": "#3B4252",
        "border": "#4C566A",
        "accent": "#88C0D0",
        "arctic": "#81A1C1",
        "success": "#A3BE8C",
        "text": "#ECEFF4",
        "muted": "#D8DEE9",
    },
    "light": {
        "background": "#ECEFF4",
        "surface": "#E5E9F0",
        "border": "#D8DEE9",
        "accent": "#426C88",
        "arctic": "#426C88",
        "success": "#42663A",
        "text": "#2E3440",
        "muted": "#4C566A",
    },
}


def load_font(size):
    paths = [
        "/System/Library/Fonts/SFNSMono.ttf",
        "/System/Library/Fonts/Menlo.ttc",
        "DejaVuSansMono.ttf",
    ]

    for path in paths:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue

    return ImageFont.load_default(size=size)


def generate_avatar():
    image = Image.new("RGB", (512, 512), "#2E3440")
    draw = ImageDraw.Draw(image)

    draw.text(
        (256, 256),
        "<rk/>",
        font=load_font(122),
        fill="#81A1C1",
        anchor="mm",
    )

    image.save(ASSETS / "avatar.png")
    print("[OK] Avatar generated")


def generate_header(theme):
    c = THEMES[theme]

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg"
     width="840" height="220"
     viewBox="0 0 840 220">

  <title>Rachit Kaushik - Independent Developer</title>

  <rect x="1" y="1" width="838" height="218"
        rx="12" fill="{c['background']}"
        stroke="{c['border']}"/>

  <path d="M13 1 H827 Q839 1 839 13
           V36 H1 V13 Q1 1 13 1"
        fill="{c['surface']}"/>

  <g font-family="{FONT}">
    <text x="20" y="23" font-size="12"
          fill="{c['accent']}">TERMINAL</text>

    <text x="105" y="23" font-size="12"
          fill="{c['muted']}">OUTPUT</text>

    <text x="785" y="23" font-size="12"
          fill="{c['muted']}">zsh</text>

    <line x1="1" y1="36" x2="839" y2="36"
          stroke="{c['border']}"/>

    <text x="26" y="65" font-size="13"
          fill="{c['success']}">
      rachit@engineering ~ ❯ whoami
    </text>

    <text x="26" y="111" font-size="32"
          font-weight="600" fill="{c['text']}">
      Rachit Kaushik
    </text>

    <text x="26" y="143" font-size="17"
          fill="{c['accent']}">
      Independent Developer
    </text>

    <text x="26" y="173" font-size="15"
          fill="{c['muted']}">
      Building toward intelligent systems.
    </text>

    <text x="26" y="202" font-size="14"
          fill="{c['success']}">❯ █</text>

    <text x="790" y="112" font-size="30"
          text-anchor="end"
          font-weight="600"
          fill="{c['arctic']}">&lt;rk/&gt;</text>
  </g>
</svg>
"""

    path = ASSETS / theme / "header.svg"
    path.write_text(svg.strip(), encoding="utf-8")

    print(f"[OK] {theme} header generated")


def generate_icons():
    icons = {
        "python": "Py",
        "cpp": "C++",
        "sql": "SQL",
        "git": "Git",
        "github": "GH",
        "nextjs": "N",
        "typescript": "TS",
        "mysql": "MY",
        "macos": "OS",
    }

    for name, symbol in icons.items():
        svg = f"""
<svg xmlns="http://www.w3.org/2000/svg"
     width="48" height="48" viewBox="0 0 48 48">

  <title>{escape(name)}</title>

  <rect x="1" y="1" width="46" height="46"
        rx="8" fill="#2E3440"
        stroke="#4C566A"/>

  <text x="24" y="29"
        text-anchor="middle"
        font-family="{FONT}"
        font-size="14"
        font-weight="600"
        fill="#88C0D0">{escape(symbol)}</text>
</svg>
"""

        path = ASSETS / "icons" / f"{name}.svg"
        path.write_text(svg.strip(), encoding="utf-8")

    print("[OK] Technology icons generated")


def main():
    for directory in ["dark", "light", "icons"]:
        (ASSETS / directory).mkdir(
            parents=True, exist_ok=True
        )

    generate_avatar()

    for theme in THEMES:
        generate_header(theme)

    generate_icons()

    print("\n[SUCCESS] All brand assets generated.")


if __name__ == "__main__":
    main()
