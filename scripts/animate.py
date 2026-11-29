from PIL import Image, ImageDraw
from generate import ASSETS, THEMES, load_font

SCALE = 2
WIDTH = 840
HEIGHT = 220

BOOT_LINES = [
    "[ OK ] Initializing environment...",
    "[ OK ] Loading developer identity...",
    "[ OK ] Mounting project directories...",
    "[ OK ] System ready.",
]


def coords(values):
    return tuple(round(v * SCALE) for v in values)


def text(draw, x, y, value, size, color, bold=False):
    font = load_font(size * SCALE)
    x *= SCALE
    y *= SCALE

    for i, part in enumerate(value.split("❯")):
        if i:
            mid = y + size * SCALE * 0.55

            draw.line(
                [
                    (x + SCALE, mid - 4 * SCALE),
                    (x + 5 * SCALE, mid),
                    (x + SCALE, mid + 4 * SCALE),
                ],
                fill=color,
                width=2 * SCALE,
            )

            x += 9 * SCALE

        draw.text(
            (x, y),
            part,
            font=font,
            fill=color,
            stroke_width=1 if bold else 0,
            stroke_fill=color,
        )

        x += draw.textlength(part, font=font)


def base_frame(theme):
    c = THEMES[theme]

    image = Image.new(
        "RGB",
        (WIDTH * SCALE, HEIGHT * SCALE),
        c["background"],
    )

    draw = ImageDraw.Draw(image)

    draw.rounded_rectangle(
        coords((0, 0, 839, 219)),
        radius=12 * SCALE,
        fill=c["background"],
        outline=c["border"],
        width=SCALE,
    )

    draw.rounded_rectangle(
        coords((1, 1, 838, 36)),
        radius=11 * SCALE,
        fill=c["surface"],
    )

    draw.rectangle(
        coords((1, 18, 838, 36)),
        fill=c["surface"],
    )

    draw.line(
        coords((1, 36, 838, 36)),
        fill=c["border"],
        width=SCALE,
    )

    text(draw, 20, 11, "TERMINAL", 12, c["accent"])
    text(draw, 105, 11, "OUTPUT", 12, c["muted"])
    text(draw, 785, 11, "zsh", 12, c["muted"])

    return image, draw


def boot_frame(theme, lines):
    c = THEMES[theme]
    image, draw = base_frame(theme)

    text(
        draw, 26, 52,
        "rachit@engineering ~ ❯ ./initialize",
        13, c["success"],
    )

    for i, line in enumerate(lines):
        y = 85 + i * 26

        text(draw, 26, y, line[:6], 15, c["success"])
        text(draw, 95, y, line[6:], 15, c["text"])

    return image


def identity_frame(theme):
    c = THEMES[theme]
    image, draw = base_frame(theme)

    text(
        draw, 26, 52,
        "rachit@engineering ~ ❯ whoami",
        13, c["success"],
    )

    text(
        draw, 26, 82,
        "Rachit Kaushik",
        32, c["text"], bold=True,
    )

    text(
        draw, 26, 129,
        "Independent Developer",
        17, c["accent"],
    )

    text(
        draw, 26, 158,
        "Building toward intelligent systems.",
        15, c["muted"],
    )

    text(draw, 695, 84, "<rk/>", 30, c["arctic"], bold=True)

    text(draw, 26, 188, "❯", 15, c["success"])

    draw.rectangle(
        coords((44, 190, 52, 204)),
        fill=c["success"],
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
                    completed + [line[:length]],
                ),
                45,
            )

        completed.append(line)
        add(boot_frame(theme, completed), 180)

    add(boot_frame(theme, completed), 300)
    add(identity_frame(theme), 1000)

    output = ASSETS / theme / "header.gif"

    frames[0].save(
        output,
        save_all=True,
        append_images=frames[1:],
        duration=durations,
        optimize=True,
        disposal=2,
    )

    print(f"[OK] {theme} HD header generated")
    print(f"     Resolution: {WIDTH*SCALE}x{HEIGHT*SCALE}")
    print(f"     Size: {output.stat().st_size/1024:.1f} KB")


if __name__ == "__main__":
    for theme in THEMES:
        generate_animation(theme)

    print("[SUCCESS] HD animations generated.")
