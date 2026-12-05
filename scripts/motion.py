"""Measure motion in a clip: mean absolute luminance difference between consecutive frames.

Usage: .venv/bin/python motion.py takes/S00.mp4 [more clips]
A locked-off shot with only grain sits near 0-2; visible action pushes the number up.
"""
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image


def frames(path, fps):
    tmp = tempfile.mkdtemp(dir=os.environ.get("TMPDIR") or "/tmp")
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", path, "-vf", f"fps={fps},scale=320:-1", "-f", "image2", os.path.join(tmp, "%05d.png")],
        check=True,
    )
    names = sorted(os.listdir(tmp))
    out = [np.asarray(Image.open(os.path.join(tmp, n)).convert("L"), dtype=np.float32) for n in names]
    shutil.rmtree(tmp)
    return out


def report(path, fps=8):
    fr = frames(path, fps)
    diffs = [float(np.abs(b - a).mean()) for a, b in zip(fr, fr[1:])]
    print(f"{path}: {len(fr)} frames @ {fps}/s, mean diff {sum(diffs) / len(diffs):.3f}, min {min(diffs):.3f}, max {max(diffs):.3f}")
    print("   ", " ".join(f"{d:.2f}" for d in diffs))


if __name__ == "__main__":
    for clip in sys.argv[1:]:
        report(clip)
