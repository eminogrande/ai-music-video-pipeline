"""Measure lip sync of a take: mouth opening per frame against the loudness of its vocal clip.

Usage: .venv-face/bin/python lipsync.py takes/LIPSYNC-a1.mp4 takes/audio/S08.wav [out.jpg]

The mouth opening is the gap between the inner lips from a face-landmark model, relative to the
face height. Prints the opening next to the vocal loudness, the correlation of the two and the
lag (in frames) that fits best, plus the mean opening while the vocal is silent and while it
sings. Writes a strip image: mouth crops over time with the vocal loudness under each crop.
"""
import sys
import wave

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision
from PIL import Image, ImageDraw, ImageFont

MODEL = "models/face_landmarker.task"
UPPER_INNER, LOWER_INNER = 13, 14
MOUTH_L, MOUTH_R = 78, 308
FOREHEAD, CHIN = 10, 152


def measure(video):
    cap = cv2.VideoCapture(video)
    fps = cap.get(cv2.CAP_PROP_FPS)
    landmarker = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=MODEL), num_faces=1))
    opening, crops = [], []
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        h, w = frame.shape[:2]
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        found = landmarker.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)).face_landmarks
        if not found:
            opening.append(np.nan)
            crops.append(None)
            continue
        p = [(lm.x * w, lm.y * h) for lm in found[0]]
        face_h = np.hypot(p[FOREHEAD][0] - p[CHIN][0], p[FOREHEAD][1] - p[CHIN][1])
        mouth_w = np.hypot(p[MOUTH_L][0] - p[MOUTH_R][0], p[MOUTH_L][1] - p[MOUTH_R][1])
        up, low = p[UPPER_INNER], p[LOWER_INNER]
        opening.append(np.hypot(up[0] - low[0], up[1] - low[1]) / face_h)
        cx, cy = (up[0] + low[0]) / 2, (up[1] + low[1]) / 2
        side = mouth_w * 2.4
        x0, y0 = int(cx - side / 2), int(cy - side / 2)
        crop = frame[max(0, y0): int(cy + side / 2), max(0, x0): int(cx + side / 2)]
        crops.append(cv2.resize(crop, (96, 96), interpolation=cv2.INTER_AREA) if crop.size else None)
    return np.array(opening), crops, fps


def vocal_rms(path, seconds):
    with wave.open(path) as w:
        sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
        a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0
    if ch > 1:
        a = a.reshape(-1, ch).mean(axis=1)
    a = np.pad(a, (0, max(0, int(seconds * sr) + 1 - len(a))))      # the clip may be shorter than the video
    return a, sr


def main():
    video, audio = sys.argv[1], sys.argv[2]
    out = sys.argv[3] if len(sys.argv) > 3 else video.rsplit(".", 1)[0] + "-lipsync.jpg"
    opening, crops, fps = measure(video)
    a, sr = vocal_rms(audio, len(opening) / fps)
    rms = np.array([np.sqrt((a[int(i / fps * sr): int((i + 1) / fps * sr)] ** 2).mean()) for i in range(len(opening))])
    rms = np.nan_to_num(rms / (np.nanmax(rms) or 1.0))
    ok = ~np.isnan(opening)
    corr = float(np.corrcoef(opening[ok], rms[ok])[0, 1])
    lags = {}
    for lag in range(-8, 9):
        x, y = (opening[ok], np.roll(rms, lag)[ok]) if lag >= 0 else (np.roll(opening, -lag)[ok], rms[ok])
        lags[lag] = float(np.corrcoef(x, y)[0, 1])
    best = max(lags, key=lags.get)
    silent, singing = opening[ok & (rms < 0.05)], opening[ok & (rms > 0.2)]
    print(f"{len(opening)} frames @ {fps:.0f} fps, face found in {int(ok.sum())}")
    print(f"correlation opening/vocal {corr:+.2f}; best lag {best:+d} frames ({best / fps:+.2f} s) at {lags[best]:+.2f}")
    print(f"opening while silent {np.mean(silent):.3f} (max {silent.max():.3f}), while singing {np.mean(singing):.3f} (max {singing.max():.3f})")
    step = max(1, int(round(fps / 8)))
    print("  t(s)  vocal  opening")
    for i in range(0, len(opening), step):
        print(f"  {i / fps:4.2f}  {rms[i]:5.2f}  {opening[i]:6.3f}")
    idx = list(range(0, len(opening), step))[:16]
    cell, bar = 96, 40
    sheet = Image.new("RGB", (cell * len(idx), cell + bar + 22), (20, 20, 20))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    for k, i in enumerate(idx):
        x = k * cell
        if crops[i] is not None:
            sheet.paste(Image.fromarray(cv2.cvtColor(crops[i], cv2.COLOR_BGR2RGB)), (x, 0))
        draw.rectangle((x + 8, cell + bar, x + cell - 8, cell + bar + max(1, int(rms[i] * bar))), fill=(230, 150, 40))
        draw.text((x + 6, cell + bar + 4), f"{i / fps:.2f}s", font=font, fill=(230, 230, 230))
    sheet.save(out, quality=90)
    print("->", out)


if __name__ == "__main__":
    main()
