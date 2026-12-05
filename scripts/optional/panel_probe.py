"""Classify every panel of the canon reference sheets by face landmarks (no vision model needed).

Usage: LD_LIBRARY_PATH=... .venv-face/bin/python panel_probe.py
Prints, per panel: face found, head-turn asymmetry, eye-distance ratio, mouth opening, mouth
width and eye openness, so the views can be named: frontal / three-quarter / profile / back of
head, neutral / smiling / talking / singing / laughing.
"""
import numpy as np
from PIL import Image

import lipsync

TOP = [(962, 38, 1222, 558), (1232, 38, 1492, 558), (1502, 38, 1762, 558), (1772, 38, 2032, 558),
       (2042, 38, 2302, 558), (2312, 38, 2572, 558), (2582, 38, 2842, 558)]
BOT = [(962, 610, 1330, 1170), (1340, 610, 1708, 1170), (1718, 610, 2086, 1170), (2096, 610, 2464, 1170),
       (2474, 610, 2842, 1170)]
LOW = [(962, 1222, 1582, 2322), (1592, 1222, 2212, 2322), (2222, 1222, 2842, 2322)]


def dist(a, b):
    return float(np.hypot(a[0] - b[0], a[1] - b[1]))


def classify(landmarker, img):
    rgb = np.asarray(img.convert("RGB"))
    h, w = rgb.shape[:2]
    found = landmarker.detect(lipsync.mp.Image(image_format=lipsync.mp.ImageFormat.SRGB, data=rgb)).face_landmarks
    if not found:
        return None
    p = [(lm.x * w, lm.y * h) for lm in found[0]]
    face_h = dist(p[10], p[152])
    face_w = dist(p[234], p[454])
    nose = p[1]
    dl, dr = nose[0] - p[234][0], p[454][0] - nose[0]
    asym = (dr - dl) / max(dr + dl, 1e-6)          # > 0: more face on the right of the nose -> head turned to the left
    eye_ratio = dist(p[33], p[263]) / max(face_w, 1e-6)
    opening = dist(p[13], p[14]) / max(face_h, 1e-6)
    width = dist(p[61], p[291]) / max(face_h, 1e-6)
    eye_open = (dist(p[159], p[145]) / max(dist(p[33], p[133]), 1e-6) + dist(p[386], p[374]) / max(dist(p[362], p[263]), 1e-6)) / 2
    corners = (p[61][1] + p[291][1]) / 2 - p[13][1]       # < 0: corners above the upper inner lip = smile
    face_rel = face_h / h
    return asym, eye_ratio, opening, width, eye_open, corners, face_rel


if __name__ == "__main__":
    landmarker = lipsync.vision.FaceLandmarker.create_from_options(lipsync.vision.FaceLandmarkerOptions(
        base_options=lipsync.mp_python.BaseOptions(model_asset_path=lipsync.MODEL), num_faces=1))
    F = Image.open("claudia-kit/claudia-face-sheet.png").convert("RGB")
    B = Image.open("claudia-kit/claudia-reference-sheet.png").convert("RGB")
    items = [("HERO", F.crop((24, 24, 924, 1149)))] + [(f"T{i + 1}", F.crop(b)) for i, b in enumerate(TOP)]
    items += [(f"E{i + 1}", F.crop(b)) for i, b in enumerate(BOT)]
    items += [("B0", B.crop((24, 1173, 924, 2336)))] + [(f"B{i + 1}", B.crop(b)) for i, b in enumerate(LOW)]
    print("panel  asym  eye/W  open   width  eyeOpen  corners  face/h")
    for name, img in items:
        r = classify(landmarker, img)
        if r is None:
            print(f"{name:5}  no face")
            continue
        asym, er, op, wd, eo, co, fr = r
        print(f"{name:5}  {asym:+.2f}  {er:.2f}  {op:.3f}  {wd:.3f}  {eo:.2f}    {co:+.3f}   {fr:.2f}")
