"""Turn a mirrored video-call screenshot into frontal portrait photos for the face sheet.

Usage: .venv/bin/python prep_screenshot.py <screenshot.png> <out-dir> [name]
A front-camera self-view is mirrored, so the image is flipped back. The face is found with YuNet
and cut out with room for the shoulders; a yellow logo on the headwear is painted out (no logos
in the canon); the crop is upscaled and mildly sharpened. Writes 01-frontal.jpg and 02-neutral.jpg
(the same portrait for the two slots that a single frontal photo can fill).
"""
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageFilter

MODEL = "models/face_detection_yunet.onnx"


def paint_out_logo(rgb, window):
    """Cover the gold embroidered mark on the cap with cap cloth.

    `window` (x0, y0, x1, y1) is the part of the cap that holds the mark, found once by its bright
    gold. Inside it every gold-ish pixel, dim edges included, marks the area; skin is outside the
    window, so the warm tone of a face cannot be mistaken for the thread. The area is filled with
    the median of the dark cloth around it plus a little of its own grain: the cloth is plain, and
    cloth copied from elsewhere brought a fold or a strip of skin into the patch."""
    x0, y0, x1, y1 = window
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
    r, g, b = (bgr[:, :, i].astype(int) for i in (2, 1, 0))
    gold = np.zeros(r.shape, bool)
    gold[y0:y1, x0:x1] = ((g - b > 25) & (r - b > 50) & (r > 80))[y0:y1, x0:x1]
    count, labels, stats, _ = cv2.connectedComponentsWithStats(gold.astype(np.uint8), connectivity=8)
    if count < 2:
        return rgb, 0
    areas = stats[1:, cv2.CC_STAT_AREA]
    big = 1 + int(np.argmax(areas))                                    # the mark is one cluster; stray warm pixels are not
    bx, by, bw, bh = (int(v) for v in stats[big, :4])
    near = (abs(stats[:, cv2.CC_STAT_LEFT] - bx) < 30) & (abs(stats[:, cv2.CC_STAT_TOP] - by) < 30)
    near[0] = False
    mark = near[labels]                                                # the mark with its loose threads
    n = int(mark.sum())
    pad = 9
    bx0, by0, bx1, by1 = max(0, bx - pad), max(0, by - pad), bx + bw + pad, by + bh + pad
    mask = cv2.dilate(mark.astype(np.uint8) * 255, np.ones((2 * pad + 1, 2 * pad + 1), np.uint8))
    filled = cv2.inpaint(bgr, mask, 4, cv2.INPAINT_TELEA)
    if filled[mask > 0].max(axis=1).mean() > 75:                       # thread halo leaked in: use plain cloth instead
        ring = bgr[by0:by1, bx0:bx1].reshape(-1, 3).astype(float)
        ring = ring[ring.max(axis=1) < 80]
        if len(ring) < 50:
            return rgb, 0
        centre, grain = np.percentile(ring, 70, axis=0), ring.std(axis=0)
        cloth = np.clip(centre + np.random.default_rng(7).normal(0, 1, (by1 - by0, bx1 - bx0, 3)) * grain, 0, 255)
        filled = bgr.copy()
        filled[by0:by1, bx0:bx1] = cv2.GaussianBlur(cloth, (0, 0), 0.8).astype(np.uint8)
    return cv2.cvtColor(filled, cv2.COLOR_BGR2RGB), n


def main():
    src, out_dir = sys.argv[1], sys.argv[2]
    os.makedirs(out_dir, exist_ok=True)
    img = Image.open(src).convert("RGB").transpose(Image.FLIP_LEFT_RIGHT)      # undo the self-view mirror
    arr = cv2.cvtColor(np.asarray(img), cv2.COLOR_RGB2BGR)
    h, w = arr.shape[:2]
    detector = cv2.FaceDetectorYN_create(MODEL, "", (w, h), 0.5, 0.3, 50)
    _, faces = detector.detect(arr)
    assert faces is not None, "no face found"
    x, y, fw, fh = (int(v) for v in max(faces, key=lambda r: r[2] * r[3])[:4])
    box = (max(0, x - fw // 2), max(0, y - fh // 3), min(w, x + fw + fw // 2), min(h, y + fh + fh // 3))
    crop = np.asarray(img.crop(box))
    # the window around the mark, relative to the face: right of the face centre, upper third of the head box
    fx, fy = x - box[0], y - box[1]
    window = (int(fx + fw * 0.35), int(fy - fh * 0.15), int(fx + fw * 0.95), int(fy + fh * 0.10))
    crop, painted = paint_out_logo(crop, window)
    portrait = Image.fromarray(crop)
    portrait = portrait.resize((portrait.width * 2, portrait.height * 2), Image.LANCZOS)
    portrait = portrait.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=3))
    for name in ("01-frontal.jpg", "02-neutral.jpg"):
        portrait.save(os.path.join(out_dir, name), quality=95)
    print(f"face box {(x, y, fw, fh)}, crop {box}, mark window {window}, {portrait.size}, gold pixels covered: {painted}")


if __name__ == "__main__":
    main()
