"""Draw the build and search diagrams with the guide's DejaVu fonts."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path("docs/guide/images")
BG, PANEL, TEXT = "#17182e", "#292b49", "#ffefd2"
MINT, GOLD, BLUE, PINK = "#8ce5cd", "#ffcb6b", "#afbcff", "#ff9993"


def label(draw, x, y, text, color=TEXT, size=23, bold=False):
    face = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    draw.text(
        (x, y), text, font=ImageFont.truetype(face, size), fill=color, anchor="mm"
    )


def arrow(draw, points, color):
    draw.line(points, fill=color, width=4)
    x, y = points[-1]
    u, v = points[-2]
    dx, dy = (x > u) - (x < u), (y > v) - (y < v)
    draw.polygon(
        [
            (x, y),
            (x - 13 * dx + 8 * dy, y - 13 * dy + 8 * dx),
            (x - 13 * dx - 8 * dy, y - 13 * dy - 8 * dx),
        ],
        fill=color,
    )


def architecture():
    image = Image.new("RGB", (900, 590), BG)
    draw = ImageDraw.Draw(image)
    for x, title in zip((148, 454, 750), ("Source", "Build tool", "Output")):
        label(draw, x, 37, title, TEXT, 25, True)
    rows = [
        ("C + assembly", "cc65 toolchain", "engine.prg", BLUE),
        ("Room art", "convert.py", "Room bitmaps", MINT),
        ("Story JSON", "story.py", "story.bin", GOLD),
    ]
    for y, (source, tool, output, color) in zip((106, 201, 296), rows):
        for x, text in zip((148, 454, 750), (source, tool, output)):
            draw.rounded_rectangle((x - 125, y - 33, x + 125, y + 33), 9, PANEL)
            label(draw, x, y, text, color, 22, True)
        for start, end in ((274, 325), (580, 621)):
            arrow(draw, [(start, y), (end, y)], color)
    arrow(draw, [(450, 340), (450, 371)], TEXT)
    label(draw, 450, 397, "pack.py   •   16 banks of 8 KiB", TEXT, 25, True)
    colors = [PINK] + [BLUE] * 3 + [MINT] * 6 + [GOLD] * 4 + [MINT] * 2
    for i, color in enumerate(colors):
        x = 34 + i * 52
        draw.rectangle((x, 433, x + 47, 484), fill=color)
        label(draw, x + 24, 459, str(i), BG, 23, True)
    arrow(draw, [(450, 494), (450, 523)], TEXT)
    label(draw, 450, 553, "cartconv   →   barnacle.crt", TEXT, 27, True)
    image.save(OUT / "build-banks.png")


def search():
    image = Image.new("RGB", (900, 600), BG)
    draw = ImageDraw.Draw(image)
    for y, reverse in [(0, False), (300, True)]:
        color = MINT if reverse else GOLD
        label(
            draw,
            450,
            y + 36,
            "2   Trace back from the ending" if reverse else "1   Follow every choice",
            color,
            26,
            True,
        )
        for x, words in [(146, "Boot found"), (450, "Coin found"), (754, "Victory")]:
            draw.rounded_rectangle(
                (x - 110, y + 104, x + 110, y + 168), 10, PANEL, outline=color, width=3
            )
            label(draw, x, y + 136, words, TEXT, 24, True)
        for x, action in [(298, "Search"), (602, "Later steps")]:
            points = [(x - 38, y + 136), (x + 38, y + 136)]
            arrow(draw, points[::-1] if reverse else points, color)
            if not reverse:
                label(draw, x, y + 84, action, TEXT, 21)
        branch = PINK if reverse else GOLD
        draw.rounded_rectangle(
            (340, y + 210, 560, y + 274), 10, PANEL, outline=branch, width=3
        )
        label(draw, 450, y + 242, "Coin lost", branch, 24, True)
        if reverse:
            label(draw, 708, y + 242, "No route to victory", PINK, 23)
        else:
            arrow(draw, [(146, y + 170), (146, y + 242), (336, y + 242)], GOLD)
            label(draw, 240, y + 211, "Give away", TEXT, 21)
    draw.line((28, 300, 872, 300), fill="#48425e", width=2)
    image.save(OUT / "boot-search.png")


if __name__ == "__main__":
    architecture()
    search()
