"""Build an empty, labelled shooting template in the layout of the Claudia reference sheets.

Sheet A (face):  one large frontal portrait on the left, six head angles on top, five expressions below.
Sheet B (body):  full body front, side and back.

Usage: .venv/bin/python make_sheet_template.py
Writes bogen/emin-gesichtsbogen-vorlage.png and bogen/emin-koerperbogen-vorlage.png
"""
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 2560, 1440
GUTTER = 24
BG = (238, 236, 232)
SLOT = (214, 211, 205)
LINE = (120, 116, 110)
TEXT = (30, 30, 30)
ACCENT = (217, 119, 87)  # clay orange, like the canon's one accent

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
]


def font(size):
    for path in FONT_CANDIDATES:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def text_width(draw, text, f):
    box = draw.textbbox((0, 0), text, font=f)
    return box[2] - box[0]


def fitted(draw, text, max_width, start, minimum=14):
    """Largest font size (>= minimum) at which every line of text fits max_width."""
    size = start
    while size > minimum and any(text_width(draw, line, font(size)) > max_width for line in text.split("\n")):
        size -= 1
    return font(size)


def slot(draw, box, label, sub=""):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, radius=18, fill=SLOT, outline=LINE, width=3)
    pad = 28
    inner = (x1 - x0) - 2 * pad
    f_label = fitted(draw, label, inner, 34)
    f_sub = fitted(draw, sub, inner, 24)
    lines = [(label, f_label)] + ([(sub, f_sub)] if sub else [])
    heights = [draw.textbbox((0, 0), t, font=f)[3] - draw.textbbox((0, 0), t, font=f)[1] for t, f in lines]
    total = sum(heights) + 12 * (len(lines) - 1)
    y = (y0 + y1) / 2 - total / 2
    for (text, f), h in zip(lines, heights):
        w = text_width(draw, text, f)
        draw.text(((x0 + x1) / 2 - w / 2, y - draw.textbbox((0, 0), text, font=f)[1]), text, font=f, fill=TEXT)
        y += h + 12


def title(draw, text, sub):
    draw.rectangle((0, 0, W, 120), fill=(20, 20, 20))
    draw.text((GUTTER, 22), text, font=font(52), fill=(255, 255, 255))
    draw.text((W - GUTTER - draw.textbbox((0, 0), sub, font=font(30))[2], 46), sub, font=font(30), fill=ACCENT)


def face_sheet(path):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    title(d, "GESICHTSBOGEN  ·  Vorlage zum Abfotografieren", "gleiche Kleidung · gleicher Hintergrund · gleiches Licht")
    top = 150
    hero_w = int(W * 0.32)
    slot(d, (GUTTER, top, GUTTER + hero_w, H - GUTTER), "FRONTAL · neutral", "großes Portrait,\nBrust aufwärts, Mund zu,\nBlick in die Kamera")
    x0 = GUTTER + hero_w + GUTTER
    usable = W - x0 - GUTTER
    row_h = (H - GUTTER - top - GUTTER) // 2
    angles = [
        ("FRONTAL", "neutral"),
        ("3/4 LINKS", "Dreiviertel"),
        ("3/4 RECHTS", "Dreiviertel"),
        ("PROFIL LINKS", ""),
        ("PROFIL RECHTS", ""),
        ("HINTEN", "Haare / Hinterkopf"),
    ]
    expr = [
        ("NEUTRAL", "Blick in die Kamera"),
        ("LEICHT LÄCHELN", "Mund geschlossen"),
        ("ERZÄHLEN", "Mund offen,\nmitten im Wort"),
        ("SINGEN", "Mund weit offen,\nAugen zu"),
        ("LACHEN", ""),
    ]
    for row, items in ((0, angles), (1, expr)):
        n = len(items)
        cw = (usable - GUTTER * (n - 1)) / n
        y0 = top + row * (row_h + GUTTER)
        for i, (label, sub) in enumerate(items):
            box = (int(x0 + i * (cw + GUTTER)), y0, int(x0 + i * (cw + GUTTER) + cw), y0 + row_h)
            slot(d, box, label, sub)
    img.save(path)
    return path


def body_sheet(path):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    title(d, "KÖRPERBOGEN  ·  Ganzkörper", "ganze Figur im Bild, Kopf bis Schuhe, gerade stehen, Arme seitlich")
    top = 150
    items = [
        ("Ganzkörper · FRONTAL", ""),
        ("Ganzkörper · SEITLICH", "Profil"),
        ("Ganzkörper · HINTEN", ""),
    ]
    n = len(items)
    cw = (W - GUTTER * (n + 1)) / n
    for i, (label, sub) in enumerate(items):
        box = (int(GUTTER + i * (cw + GUTTER)), top, int(GUTTER + i * (cw + GUTTER) + cw), H - GUTTER)
        slot(d, box, label, sub)
    img.save(path)
    return path


if __name__ == "__main__":
    os.makedirs("bogen", exist_ok=True)
    print(face_sheet("bogen/emin-gesichtsbogen-vorlage.png"))
    print(body_sheet("bogen/emin-koerperbogen-vorlage.png"))
