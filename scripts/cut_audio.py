"""Cut the lead-vocal stem into one clip per sung take.

Usage: .venv/bin/python cut_audio.py
Reads lines.json (measured line onsets and texts) and the vocal stem
stems/htdemucs/50-ways-archive-album/vocals.wav. Writes takes/audio/<ID>.wav (44.1 kHz mono) and
takes/audio/windows.json with every take's film window and the clip time of each of its lines.

A sung take starts LEAD seconds before its first line and runs to the start of the next take.
The clip holds only the take's own lines: the previous line's tail in the lead-in and anything
after the next line's onset is silenced.
"""
import json
import math
import os
import subprocess
import wave

import numpy as np

STEM = "stems/htdemucs/50-ways-archive-album/vocals.wav"
OUT_DIR = "takes/audio"
LEAD = 0.7          # seconds of silence before the first sung word of a take
GUARD = 0.06        # the word's first consonant is kept this long before the measured onset
FILM_END = 111.64   # end of the first lyric pass
MIN_DURATION = 4

# Which lines each sung take carries, in order.
TAKES = [
    ("S04", ["V1", "V2"]),
    ("S05", ["V3", "V4"]),
    ("S06", ["V5", "V6"]),
    ("S07", ["V7", "V8", "V9"]),
    ("S08", ["L1"]),
    ("S09", ["L2"]),
    ("S10", ["L3", "L4"]),
    ("S11", ["L5", "L6"]),
    ("S12", ["L7", "L8"]),
    ("S13", ["B1", "B2", "B3", "B4"]),
    ("S14", ["B5", "B6", "B7", "B8"]),
]


def load_wav(path):
    with wave.open(path) as w:
        sr, ch, sw, n = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()
        raw = w.readframes(n)
    assert sw == 2, sw
    audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if ch > 1:
        audio = audio.reshape(-1, ch).mean(axis=1)
    return audio, sr


def write_clip(stem, sr, film_start, clip_len, keep_from, keep_to, dest):
    """Cut [film_start, film_start+clip_len) from the stem, keep only [keep_from, keep_to) (clip time)."""
    i0 = int(round(film_start * sr))
    clip = stem[i0: i0 + int(round(clip_len * sr))].copy()
    fade = int(0.01 * sr)
    a, b = max(0, int(round(keep_from * sr))), min(len(clip), int(round(keep_to * sr)))
    if a > fade:
        clip[a - fade: a] *= np.linspace(1, 0, fade)
        clip[: a - fade] = 0.0
    if b < len(clip) - fade:
        clip[b: b + fade] *= np.linspace(1, 0, fade)
        clip[b + fade:] = 0.0
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    tmp = dest + ".src.wav"
    with wave.open(tmp, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((np.clip(clip, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-ar", str(sr), "-ac", "1", dest], check=True)
    os.remove(tmp)
    return len(clip) / sr


def main():
    lines = {l["id"]: l for l in json.load(open("lines.json", encoding="utf-8"))}
    order = [l["id"] for l in lines.values()]
    stem, sr = load_wav(STEM)
    starts = {sid: lines[ids[0]]["onset"] - LEAD for sid, ids in TAKES}
    windows = []
    for idx, (sid, ids) in enumerate(TAKES):
        film_start = starts[sid]
        film_end = starts[TAKES[idx + 1][0]] if idx + 1 < len(TAKES) else FILM_END
        clip_len = max(MIN_DURATION, math.ceil(film_end - film_start - 1e-6))
        last = order.index(ids[-1])
        next_line = order[last + 1] if last + 1 < len(order) else None
        keep_from = LEAD - GUARD
        keep_to = clip_len if next_line is None else lines[next_line]["onset"] - film_start - GUARD
        dest = f"{OUT_DIR}/{sid}.wav"
        written = write_clip(stem, sr, film_start, clip_len, keep_from, keep_to, dest)
        kept = stem[int((film_start + keep_from) * sr): int((film_start + min(keep_to, clip_len)) * sr)]
        hop = int(0.02 * sr)
        peaks = np.abs(kept[: len(kept) // hop * hop]).reshape(-1, hop).max(axis=1)
        active = np.nonzero(peaks > 0.03)[0]
        words_end = keep_from + (active[-1] + 1) * 0.02 if len(active) else keep_from
        windows.append({
            "id": sid, "lines": ids, "file": dest,
            "film_start": round(film_start, 2), "film_end": round(film_end, 2),
            "duration": clip_len, "clip_len": round(written, 3),
            "line_onsets_in_clip": [round(lines[i]["onset"] - film_start, 2) for i in ids],
            "line_texts": [lines[i]["text"] for i in ids],
            "keep_from": round(keep_from, 2), "keep_to": round(min(keep_to, written), 2),
            "words_end_in_clip": round(words_end, 2),
        })
        print(f"{sid}: film {film_start:6.2f}-{film_end:6.2f} ({film_end - film_start:5.2f}s), clip {clip_len}s, "
              f"lines at {[round(lines[i]['onset'] - film_start, 2) for i in ids]}, words end {words_end:.2f}s")
    os.makedirs(OUT_DIR, exist_ok=True)
    json.dump(windows, open(f"{OUT_DIR}/windows.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(len(windows), "clips ->", OUT_DIR)


if __name__ == "__main__":
    main()
