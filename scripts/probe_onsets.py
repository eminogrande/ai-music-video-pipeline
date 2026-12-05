"""Print the vocal-stem envelope around every line start, with the recogniser's words, to check onsets.

Usage: .venv/bin/python probe_onsets.py [shot-id ...]
"""
import json
import sys
import wave

import numpy as np

STEM = "stems/htdemucs/50-ways-archive-album/vocals.wav"
HOP = 0.02


def load(path):
    with wave.open(path) as w:
        sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
        raw = w.readframes(n)
    a = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if ch > 1:
        a = a.reshape(-1, ch).mean(axis=1)
    return a, sr


def env_of(a):
    hop = int(sr_global * HOP)
    m = len(a) // hop
    blocks = a[: m * hop].reshape(m, hop)
    return np.abs(blocks).max(axis=1), np.sqrt((blocks ** 2).mean(axis=1))


def show(peak, rms, words, t0, t1, label):
    print(f"\n== {label}: {t0:.2f}-{t1:.2f} s   (peak/rms per 20 ms)")
    i0, i1 = int(t0 / HOP), int(t1 / HOP)
    for i in range(i0, i1, 6):
        row = "  ".join(f"{j * HOP:6.2f}:{peak[j]:.2f}" for j in range(i, min(i + 6, i1)))
        print("  " + row)
    ws = [w for w in words if t0 - 0.4 <= w["start"] <= t1 + 0.4]
    print("  words: " + " | ".join(f"{w['w']} {w['start']:.2f}-{w['end']:.2f}" for w in ws))


if __name__ == "__main__":
    a, sr_global = load(STEM)
    peak, rms = env_of(a)
    loud = float(np.percentile(peak, 97))
    print(f"97th percentile of peaks {loud:.3f}")
    words = json.load(open("words.json", encoding="utf-8"))["words"]
    shots = {s["id"]: s for s in json.load(open("shots.json", encoding="utf-8"))}
    args = sys.argv[1:]
    if args and args[0] == "--range":
        for t0, t1 in zip(args[1::2], args[2::2]):
            show(peak, rms, words, float(t0), float(t1), "range")
    else:
        ids = args or [s["id"] for s in shots.values() if s.get("audio_ref")]
        for sid in ids:
            s = shots[sid]
            show(peak, rms, words, s["start"] - 1.0, s["start"] + 1.0, f"{sid} listed {s['start']:.2f}")
