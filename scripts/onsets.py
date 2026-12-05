"""Measure the true onset of every lyric line on the vocal stem.

Usage: .venv/bin/python onsets.py          -> prints a table and writes lines.json

The recogniser pads the first word of a line backwards over the pause before it (V1: listed
33.06, sung at 33.78), so its times cannot be used to cut. For every line the onset is taken
from the stem: the deepest dip near the listed start, then the first sustained rise after it.
"""
import json
import wave

import numpy as np

STEM = "stems/htdemucs/50-ways-archive-album/vocals.wav"
HOP = 0.02
LINES = [  # id, listed start of the line's first word (recogniser), text
    ("V1", 33.06, "[V1]"),
    ("V2", 37.90, "[V2]"),
    ("V3", 42.70, "[V3]"),
    ("V4", 46.58, "[V4]"),
    ("V5", 52.02, "[V5]"),
    ("V6", 55.98, "[V6]"),
    ("V7", 60.84, "[V7]"),
    ("V8", 65.34, "[V4]"),
    ("V9", 71.26, "[V9]"),
    ("L1", 73.94, "[L1]"),
    ("L2", 77.14, "[L2]"),
    ("L3", 79.10, "[L3]"),
    ("L4", 81.86, "[L4]"),
    ("L5", 84.26, "[L5]"),
    ("L6", 86.42, "[L6]"),
    ("L7", 88.34, "[L7]"),
    ("L8", 91.34, "[L8]"),
    ("B1", 93.38, "[B1]"),
    ("B2", 95.96, "[L2]"),
    ("B3", 97.76, "[L3]"),
    ("B4", 100.14, "[B4]"),
    ("B5", 102.44, "[L5]"),
    ("B6", 105.24, "[L6]"),
    ("B7", 107.54, "[L7]"),
    ("B8", 109.98, "[L8]"),
]


def load(path):
    with wave.open(path) as w:
        sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
        raw = w.readframes(n)
    a = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if ch > 1:
        a = a.reshape(-1, ch).mean(axis=1)
    return a, sr


def envelope(a, sr):
    hop = int(sr * HOP)
    m = len(a) // hop
    blocks = a[: m * hop].reshape(m, hop)
    rms = np.sqrt((blocks ** 2).mean(axis=1))
    smooth = np.convolve(rms, np.ones(3) / 3, mode="same")
    return smooth


def onset(env, listed):
    """Onset of the line that starts near `listed`: first sustained rise after the deepest dip."""
    lo, hi = int((listed - 0.25) / HOP), int((listed + 0.35) / HOP)
    dip = lo + int(np.argmin(env[lo:hi]))
    thresh = THRESH[0]
    i = dip
    while i < int((listed + 1.3) / HOP):
        window = env[i: i + 4]
        if len(window) == 4 and (window > thresh).sum() >= 3:
            return i * HOP, dip * HOP
        i += 1
    return None, dip * HOP


# Lines where the widest dip near the listed start is not the word boundary: the previous word is
# held past the listed start (L7: "much" rings until 88.86, "Just" starts at 89.00). Checked on the
# stem envelope. A wider search (listed+0.9) wrongly finds closures inside V4, V7, V8 and B7.
MANUAL = {"L7": 89.00}


if __name__ == "__main__":
    a, sr = load(STEM)
    env = envelope(a, sr)
    loud = float(np.percentile(env, 97))
    THRESH = [max(0.012, loud * 0.06)]
    print(f"97th percentile {loud:.3f}, threshold {THRESH[0]:.4f}")
    out = []
    for lid, listed, text in LINES:
        on, dip = onset(env, listed)
        if lid in MANUAL:
            on = MANUAL[lid]
        print(f"{lid}: listed {listed:6.2f}  dip {dip:6.2f}  onset {on if on is None else round(on, 2)}  "
              f"({'' if on is None else f'{on - listed:+.2f}'})  {text}")
        out.append({"id": lid, "listed": listed, "onset": None if on is None else round(on, 2), "text": text})
    json.dump(out, open("lines.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("-> lines.json")
