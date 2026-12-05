"""Compose Emin's face sheet and body sheet from his photos, in the layout of the canon sheets.

Usage: .venv/bin/python build_sheet.py [photo-folder]      (default: fotos)
Photos are matched by keyword in the file name, any order:
  frontal 34links 34rechts profillinks profilrechts hinten
  neutral laecheln erzaehlen singen lachen
  koerperfrontal koerperseitlich koerperhinten
A missing photo leaves its slot empty with the keyword, so the sheet shows what is still missing.
Writes <photo-folder>/../bogen/emin-gesichtsbogen.png and bogen/emin-koerperbogen.png

Face shots are cropped on the detected face (head, neck, top of the chest); body shots are
fitted whole. Nothing is retouched: the sheet only crops and places the real photographs.
"""
import glob
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

W, H = 2560, 1440
GUTTER = 16
BG = (238, 236, 232)
EMPTY = (214, 211, 205)
TEXT = (90, 88, 84)

FACE_SLOTS = {
    "hero": "frontal",
    "row1": ["frontal", "34links", "34rechts", "profillinks", "profilrechts", "hinten"],
    "row2": ["neutral", "laecheln", "erzaehlen", "singen", "lachen"],
}
BODY_SLOTS = ["koerperfrontal", "koerperseitlich", "koerperhinten"]

MODEL = "models/face_detection_yunet.onnx"   # YuNet: frontal and most profile faces
SCALE = 4.0        # head box height in face heights (hair top to upper chest)
ABOVE = 0.95       # distance from the eyes up to the top of the crop, in face heights


def find_photos(folder):
    found = {}
    for path in sorted(glob.glob(os.path.join(folder, "*"))):
        name = os.path.basename(path).lower()
        if not name.endswith((".jpg", ".jpeg", ".png", ".webp")):
            continue
        for keys in (["neutral", "laecheln", "erzaehlen", "singen", "lachen", "hinten",
                      "34links", "34rechts", "profillinks", "profilrechts", "frontal",
                      "koerperfrontal", "koerperseitlich", "koerperhinten"]):
            if keys in name and keys not in found:
                found[keys] = path
                break
    return found


def face_box(img):
    """Largest face in the image as (cx, eye_y, fh) in full-resolution pixels, or None."""
    rgb = np.asarray(img.convert("RGB"))
    h, w = rgb.shape[:2]
    scale = min(1.0, 1000.0 / max(h, w))
    small = cv2.resize(rgb, None, fx=scale, fy=scale) if scale < 1 else rgb
    sh, sw = small.shape[:2]
    detector = cv2.FaceDetectorYN_create(MODEL, "", (sw, sh), 0.6, 0.3, 50)
    _, faces = detector.detect(small)
    if faces is None:
        return None
    best = max(faces, key=lambda f: f[2] * f[3])      # x, y, w, h, score, then 10 landmarks
    eye_y = (best[5] + best[7]) / 2                   # right eye, left eye (y)
    return (best[0] + best[2] / 2) / scale, eye_y / scale, best[3] / scale


def head_crop(img, slot_w, slot_h):
    """Crop head, neck and upper chest around the face, in the slot's aspect ratio."""
    iw, ih = img.size
    box = face_box(img)
    if box is None:                                   # back of the head or no detection: upper middle
        cx, eye_y, fh = iw / 2, ih * 0.25, ih * 0.2
    else:
        cx, eye_y, fh = box
    top = eye_y - ABOVE * fh
    height = SCALE * fh
    width = height * slot_w / slot_h
    fit = min(1.0, ih / height, iw / width)            # never larger than the photo: no black padding
    height, width = height * fit, width * fit
    top = eye_y - ABOVE * fh * fit
    left = min(max(cx - width / 2, 0), iw - width)
    top = min(max(top, 0), ih - height)
    return img.crop((int(left), int(top), int(left + width), int(top + height)))


def paste_face(canvas, box, img):
    x0, y0, x1, y1 = box
    slot_w, slot_h = x1 - x0, y1 - y0
    crop = head_crop(img, slot_w, slot_h)
    crop = ImageOps.fit(crop, (slot_w, slot_h), method=Image.LANCZOS, centering=(0.5, 0.35))
    canvas.paste(crop, (x0, y0))


def paste_body(canvas, box, img):
    x0, y0, x1, y1 = box
    slot_w, slot_h = x1 - x0, y1 - y0
    fitted = ImageOps.contain(img, (slot_w, slot_h), method=Image.LANCZOS)
    canvas.paste(fitted, (x0 + (slot_w - fitted.width) // 2, y0 + (slot_h - fitted.height) // 2))


def empty(canvas, draw, box, label, font):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=EMPTY)
    draw.text((x0 + (x1 - x0 - draw.textlength(label, font=font)) / 2, y0 + (y1 - y0) / 2 - 20), label, font=font, fill=TEXT)


def load(path):
    return ImageOps.exif_transpose(Image.open(path)).convert("RGB")


def sheet(kind, photos, out):
    canvas = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 40)
    if kind == "face":
        hero_w = int(W * 0.32)
        slots = [(GUTTER, GUTTER, GUTTER + hero_w, H - GUTTER, FACE_SLOTS["hero"])]
        x0 = GUTTER + hero_w + GUTTER
        cw = (W - x0 - GUTTER - GUTTER * 5) / 6
        row_h = (H - GUTTER * 3) / 2
        for i, key in enumerate(FACE_SLOTS["row1"]):
            slots.append((int(x0 + i * (cw + GUTTER)), GUTTER, int(x0 + i * (cw + GUTTER) + cw), int(GUTTER + row_h), key))
        cw2 = (W - x0 - GUTTER - GUTTER * 4) / 5
        for i, key in enumerate(FACE_SLOTS["row2"]):
            slots.append((int(x0 + i * (cw2 + GUTTER)), int(GUTTER + row_h + GUTTER), int(x0 + i * (cw2 + GUTTER) + cw2), H - GUTTER, key))
    else:
        cw = (W - GUTTER * 4) / 3
        slots = [(int(GUTTER + i * (cw + GUTTER)), GUTTER, int(GUTTER + i * (cw + GUTTER) + cw), H - GUTTER, key)
                 for i, key in enumerate(BODY_SLOTS)]
    missing = []
    for box in slots:
        key = box[4]
        path = photos.get(key)
        if path is None:
            empty(canvas, draw, box[:4], key, font)
            missing.append(key)
            continue
        img = load(path)
        if key.startswith("koerper"):
            paste_body(canvas, box[:4], img)
        else:
            paste_face(canvas, box[:4], img)
    canvas.save(out, optimize=True)
    return out, missing


if __name__ == "__main__":
    folder = sys.argv[1] if len(sys.argv) > 1 else "fotos"
    photos = find_photos(folder)
    print("photos found:", sorted(photos))
    os.makedirs("bogen", exist_ok=True)
    for kind, out in (("face", "bogen/emin-gesichtsbogen.png"), ("body", "bogen/emin-koerperbogen.png")):
        path, missing = sheet(kind, photos, out)
        print(path, "| missing:", missing or "none")
