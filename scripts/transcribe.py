"""Transcribe the downloaded track with word timestamps (verification + shot timing).

Usage: .venv/bin/python transcribe.py audio/50-ways-archive-album.mp3 [model]
Writes words.json (word-level) and segments.txt (readable).
"""
import json
import subprocess
import sys

import numpy as np
from faster_whisper import WhisperModel

src = sys.argv[1]
model_name = sys.argv[2] if len(sys.argv) > 2 else "small.en"


def load(path):
    """Decode with ffmpeg to 16 kHz mono float32 (PyAV in this venv is incompatible)."""
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
        capture_output=True,
        check=True,
    ).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0


model = WhisperModel(model_name, device="cpu", compute_type="int8")
segments, info = model.transcribe(
    load(src),
    language="en",
    word_timestamps=True,
    beam_size=5,
    condition_on_previous_text=False,
    vad_filter=False,
)

words = []
lines = []
for seg in segments:
    lines.append(f"[{seg.start:7.2f} -> {seg.end:7.2f}] {seg.text.strip()}")
    for w in seg.words or []:
        words.append({"w": w.word.strip(), "start": round(w.start, 2), "end": round(w.end, 2), "p": round(w.probability, 3)})

with open("words.json", "w") as fh:
    json.dump({"source": src, "model": model_name, "duration": info.duration, "words": words}, fh, indent=1)
with open("segments.txt", "w") as fh:
    fh.write("\n".join(lines) + "\n")

print(f"duration {info.duration:.2f}s, {len(words)} words, {len(lines)} segments")
for line in lines:
    print(line)
