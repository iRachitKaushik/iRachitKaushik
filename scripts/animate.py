from PIL import Image, ImageDraw
from generate import ASSETS, THEMES, load_font

WIDTH = 840
HEIGHT = 220

BOOT_LINES = [
    "[ OK ] Initializing environment...",
    "[ OK ] Loading developer identity...",
    "[ OK ] Mounting project directories...",
    "[ OK ] System ready.",
]

FONTS = {
    "small": load_font(12),
    "normal": load_font(15),
    "medium": load_font(17),
    "large": load_font(32),
    "logo": load_font(30),
}



def terminal_text(draw, position, text, *, font, fill):
    x, y = position

    for i, part in enumerate(text.split("❯")):
        if i:
            box = draw.textbbox((x, y), "M", font=font)
            mid = (box[1] + box[3]) / 2

            draw.line(
                [(x + 1, mid - 4),
                 (x + 5, mid),
                 (x + 1, mid + 4)],
                fill=fill,
                width=2,
            )
            x += 9

        draw.text((x, y), part, font=font, fill=fill)
        x += draw.textlength(part, font=font)


def base_frame(theme):
    c = THEMES[theme]

    image = Image.new(
        "RGB", (WIDTH, HEIGHT), c["background"]
    )
    draw = ImageDraw.Draw(image)

    draw.rounded_rectangle(
        (0, 0, WIDTH - 1, HEIGHT - 1),
        radius=12,
        fill=c["background"],
        outline=c["border"],
    )

    draw.rounded_rectangle(
        (1, 1, WIDTH - 2, 36),
        radius=11,
        fill=c["surface"],
    )

    draw.rectangle(
        (1, 18, WIDTH - 2, 36),
        fill=c["surface"],
    )

    draw.line(
        (1, 36, WIDTH - 2, 36),
        fill=c["border"],
    )

    draw.text(
        (20, 12), "TERMINAL",
        font=FONTS["small"],
        fill=c["accent"],
    )

    draw.text(
        (105, 12), "OUTPUT",
        font=FONTS["small"],
        fill=c["muted"],
    )

    draw.text(
        (785, 12), "zsh",
        font=FONTS["small"],
        fill=c["muted"],
    )

    return image, draw


def boot_frame(theme, lines):
    c = THEMES[theme]
    image, draw = base_frame(theme)

    terminal_text(draw,
        (26, 52),
        "rachit@engineering ~ ❯ ./initialize",
        font=FONTS["small"],
        fill=c["success"],
    )

    for i, line in enumerate(lines):
        y = 85 + i * 26

        draw.text(
            (26, y),
            line[:6],
            font=FONTS["normal"],
            fill=c["success"],
        )

        draw.text(
            (95, y),
            line[6:],
            font=FONTS["normal"],
            fill=c["text"],
        )

    return image


def identity_frame(theme):
    c = THEMES[theme]
    image, draw = base_frame(theme)

    content = [
        (26, 52, "rachit@engineering ~ ❯ whoami",
         "small", "success"),

        (26, 82, "Rachit Kaushik",
         "large", "text"),

        (26, 129, "Independent Developer",
         "medium", "accent"),

        (26, 158, "Building toward intelligent systems.",
         "normal", "muted"),

        (26, 188, "❯ █",
         "normal", "success"),

        (695, 84, "<rk/>",
         "logo", "arctic"),
    ]

    for x, y, text, font, color in content:
        terminal_text(draw,
            (x, y),
            text,
            font=FONTS[font],
            fill=c[color],
        )

    return image


def generate_animation(theme):
    frames = []
    durations = []

    def add(frame, duration):
        frames.append(frame)
        durations.append(duration)

    completed = []

    add(boot_frame(theme, []), 350)

    for line in BOOT_LINES:
        for length in range(1, len(line) + 1, 2):
            add(
                boot_frame(
                    theme,
                    completed + [line[:length]]
                ),
                45,
            )

        completed.append(line)
        add(boot_frame(theme, completed), 180)

    add(boot_frame(theme, completed), 300)
    add(identity_frame(theme), 1000)

    output = ASSETS / theme / "header.gif"

    # Omitting the loop parameter prevents repetition.
    frames[0].save(
        output,
        save_all=True,
        append_images=frames[1:],
        duration=durations,
        optimize=True,
        disposal=2,
    )

    print(f"[OK] {theme} animation generated")
    print(f"     Frames: {len(frames)}")
    print(f"     Size: {output.stat().st_size / 1024:.1f} KB")


if __name__ == "__main__":
    for theme in THEMES:
        generate_animation(theme)

    print("\n[SUCCESS] Terminal animations generated.")
