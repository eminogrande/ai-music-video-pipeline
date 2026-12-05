"""Cut the generated takes into the film timeline and lay the original song under them.

Usage: .venv/bin/python assemble.py [out.mp4]

Each shot is trimmed to the gap between its own start and the next shot's start (the takes
overlap by design: every sung take opens 0.7 s before its first word). A take that ends early is
held on its last frame. The audio is the album track, untouched, from 0 to the end of the last
shot. Takes are looked up as takes/<ID>-a1.mp4, then takes/<ID>.mp4.
"""
import json
import os
import subprocess
import sys

ALBUM = "audio/50-ways-archive-album.mp3"


def take_path(shot_id):
    for name in (f"takes/{shot_id}-a1.mp4", f"takes/{shot_id}.mp4"):
        if os.path.exists(name):
            return name
    raise SystemExit(f"missing take for {shot_id}")


def run(cmd):
    subprocess.run(cmd, check=True)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "takes/DEMO-full.mp4"
    shots = sorted(json.load(open("shots.json", encoding="utf-8")), key=lambda s: s["start"])
    clips = []
    for i, s in enumerate(shots):
        end = shots[i + 1]["start"] if i + 1 < len(shots) else s["end"]
        slot = round(end - s["start"], 3)
        clip = f"takes/clip-{s['id']}.mp4"
        run(["ffmpeg", "-v", "error", "-y", "-i", take_path(s["id"]), "-an",
             "-vf", f"tpad=stop_mode=clone:stop_duration=2,trim=duration={slot},setpts=PTS-STARTPTS",
             "-r", "24", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-crf", "18", clip])
        clips.append(clip)
        print(f"{s['id']} {s['start']:7.2f} -> {end:7.2f}  slot {slot:5.2f}s  {take_path(s['id'])}")
    with open("takes/concat.txt", "w", encoding="utf-8") as fh:
        fh.writelines(f"file '{os.path.basename(c)}'\n" for c in clips)
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "takes/concat.txt",
         "-c", "copy", "takes/film-video.mp4"])
    total = shots[-1]["end"]
    run(["ffmpeg", "-v", "error", "-y", "-i", "takes/film-video.mp4", "-t", str(total), "-i", ALBUM,
         "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out])
    print("wrote", out, "length", total)


if __name__ == "__main__":
    main()
