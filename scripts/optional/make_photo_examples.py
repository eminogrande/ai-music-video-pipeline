"""Build the example sheet for the eight photos: the canon's own views, cropped from its reference sheets.

Usage: .venv/bin/python make_photo_examples.py
Writes bogen/BEISPIEL-8-fotos.jpg (2 rows x 4: the eight required photos, each with a label and a
short shooting note) and bogen/BEISPIEL-extras.jpg (the optional ones).

Panel geometry of the canon sheets (2880 px wide, light ground 236/237/239): a large portrait on
the left, seven head angles above and five expressions below on the face sheet; the reference
sheet adds full-length views under the same top part. The views were named from face landmarks
(panel_probe.py): T2 turned to the subject's right shoulder, T4 left profile, T5 right profile,
E5 mouth widest with eyes shut; B2 is the side view, B3 the back view.
"""
from PIL import Image, ImageDraw, ImageFont

FACE = "claudia-kit/claudia-face-sheet.png"
BODY = "claudia-kit/claudia-reference-sheet.png"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
CELL_W, CELL_H, CAPTION = 620, 700, 150
BG, PANEL, TEXT = (238, 236, 232), (214, 211, 205), (30, 30, 30)
HERO = (24, 24, 924, 1149)
TOP = [(962, 38, 1222, 558), (1232, 38, 1492, 558), (1502, 38, 1762, 558), (1772, 38, 2032, 558),
       (2042, 38, 2302, 558), (2312, 38, 2572, 558), (2582, 38, 2842, 558)]
EXPR = [(962, 610, 1330, 1170), (1340, 610, 1708, 1170), (1718, 610, 2086, 1170), (2096, 610, 2464, 1170),
        (2474, 610, 2842, 1170)]
FULL = [(24, 1173, 924, 2336), (962, 1222, 1582, 2322), (1592, 1222, 2212, 2322), (2222, 1222, 2842, 2322)]


def font(size):
    return ImageFont.truetype(FONT, size)


def sheet(items, path, title):
    cols = 4 if len(items) > 3 else len(items)
    rows = (len(items) + cols - 1) // cols
    img = Image.new("RGB", (cols * CELL_W + 20 * (cols + 1), 120 + rows * (CELL_H + CAPTION + 20)), BG)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, img.width, 100), fill=(20, 20, 20))
    d.text((20, 24), title, font=font(46), fill=(255, 255, 255))
    for i, (photo, label, note) in enumerate(items):
        x = 20 + (i % cols) * (CELL_W + 20)
        y = 120 + (i // cols) * (CELL_H + CAPTION + 20)
        d.rounded_rectangle((x, y, x + CELL_W, y + CELL_H + CAPTION), radius=16, fill=PANEL, outline=(120, 116, 110), width=3)
        fitted = photo.copy()
        fitted.thumbnail((CELL_W - 16, CELL_H - 16))
        img.paste(fitted, (x + (CELL_W - fitted.width) // 2, y + 8 + (CELL_H - 16 - fitted.height) // 2))
        d.text((x + 20, y + CELL_H + 8), label, font=font(34), fill=TEXT)
        for k, line in enumerate(note.split("\n")):
            d.text((x + 20, y + CELL_H + 56 + k * 36), line, font=font(27), fill=(70, 66, 60))
    img.save(path, quality=88)
    return path


if __name__ == "__main__":
    f, b = Image.open(FACE).convert("RGB"), Image.open(BODY).convert("RGB")
    three_quarter = f.crop(TOP[1])
    eight = [
        (f.crop(HERO), "1 · FRONTAL · neutral", "Mund zu, kein Lächeln\nBlick in die Kamera, Brust aufwärts"),
        (three_quarter, "2 · 3/4 zur rechten Schulter", "Kopf etwa 40° zu deiner rechten Schulter\nBlick weiter in die Kamera"),
        (three_quarter.transpose(Image.FLIP_LEFT_RIGHT), "3 · 3/4 zur linken Schulter",
         "andersherum, gleicher Winkel\n(Beispiel hier gespiegelt)"),
        (f.crop(TOP[3]), "4 · PROFIL LINKS", "Kopf ganz zu deiner linken Schulter\nlinkes Ohr vollständig zur Kamera"),
        (f.crop(TOP[4]), "5 · PROFIL RECHTS", "Kopf ganz zu deiner rechten Schulter\nrechtes Ohr vollständig zur Kamera"),
        (f.crop(EXPR[4]), "6 · SINGEN", "Mund weit offen wie auf einem Ton\nAugen zu"),
        (b.crop(FULL[0]), "7 · GANZKÖRPER · frontal", "Kopf bis Schuhe, Arme seitlich\ngleiches Outfit wie oben"),
        (b.crop(FULL[2]), "8 · GANZKÖRPER · seitlich", "Im Profil, Arme seitlich\nKopf bis Schuhe"),
    ]
    print(sheet(eight, "bogen/BEISPIEL-8-fotos.jpg", "DIE 8 FOTOS  ·  so sollen sie aussehen"))
    extras = [
        (f.crop(EXPR[1]), "EXTRA · LEICHT LÄCHELN", "Mund geschlossen"),
        (f.crop(EXPR[3]), "EXTRA · ERZÄHLEN", "Mitten im Wort, Mund offen"),
        (b.crop(FULL[3]), "EXTRA · GANZKÖRPER · hinten", "Kopf bis Schuhe"),
    ]
    print(sheet(extras, "bogen/BEISPIEL-extras.jpg", "EXTRAS  ·  nett, aber nicht nötig"))
