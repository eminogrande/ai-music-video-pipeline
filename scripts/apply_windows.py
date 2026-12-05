"""Write the measured windows into shots.json: start, end, duration, audio_ref, lyric, timeline.

Usage: .venv/bin/python apply_windows.py
Reads shots.json, takes/audio/windows.json (from cut_audio.py).
Sung takes get the film window and the timeline that belong to the measured line onsets; the
worker-written actions are kept and re-stamped, the words come from lines.json. Instrumental
takes keep their content; only the cut at the first sung take is adjusted.

Then validates: continuity of the film, the eight prompt sections in order, every line's text in
its prompt, and the clip duration against the film window.
"""
import difflib
import json
import re

SECTIONS = ["Audio:", "Goal:", "References:", "Identity:", "World:", "Timeline:", "Camera:", "Requirements:"]
CLOSING = "He finishes the line, closes his mouth and holds the look."


def norm(text):
    return re.sub(r"[^a-z' ]", " ", text.lower().replace("50", "fifty")).split()


def pick_action(segments, line_text, stamp):
    """The worker's segment whose words match the line best; else the one nearest in time."""
    scored = [(difflib.SequenceMatcher(None, norm(s["words"]), norm(line_text)).ratio(), s) for s in segments if s["words"]]
    if scored and max(scored, key=lambda x: x[0])[0] >= 0.3:
        return max(scored, key=lambda x: x[0])[1]["action"]
    return min(segments, key=lambda s: abs(s["t"] - stamp))["action"]


def render(timeline):
    out = []
    for seg in timeline:
        stamp = f"{seg['t']:g}s"
        words = f' "{seg["words"]}" —' if seg["words"] else ""
        out.append(f"{stamp} —{words} {seg['action']}")
    return "\n".join(out)


def main():
    shots = json.load(open("shots.json", encoding="utf-8"))
    windows = {w["id"]: w for w in json.load(open("takes/audio/windows.json", encoding="utf-8"))}
    for shot in shots:
        win = windows.get(shot["id"])
        if win is None:
            continue
        shot["start"], shot["end"], shot["duration"] = win["film_start"], win["film_end"], win["duration"]
        shot["lines"] = win["lines"]
        shot["lyric"] = " / ".join(win["line_texts"])
        shot["audio_ref"] = {
            "file": win["file"], "start": win["film_start"], "end": win["film_end"],
            "lines": [{"id": i, "text": t, "clip_onset": o}
                      for i, t, o in zip(win["lines"], win["line_texts"], win["line_onsets_in_clip"])],
        }
        old = shot.get("timeline") or [{"t": 0, "words": "", "action": "He stands still."}]
        lead = next((s for s in old if not s["words"]), {"t": 0, "words": "", "action": "He stands still."})
        timeline = [{"t": 0, "words": "", "action": lead["action"]}]
        for text, onset in zip(win["line_texts"], win["line_onsets_in_clip"]):
            stamp = max(1, round(onset))
            timeline.append({"t": stamp, "words": text, "action": pick_action(old, text, stamp)})
        closing = min(win["duration"] - 1, round(win["words_end_in_clip"]) + 1)
        if win["duration"] - win["words_end_in_clip"] >= 1.0 and closing > timeline[-1]["t"]:
            timeline.append({"t": closing, "words": "", "action": CLOSING})
        shot["timeline"] = timeline
        prompt, n = re.subn(r"Timeline:\n.*?\nCamera: ", f"Timeline:\n{render(timeline)}\nCamera: ", shot["prompt"], flags=re.S)
        assert n == 1, f"{shot['id']}: no Timeline block in the prompt"
        shot["prompt"] = prompt
    first_sung = next(s for s in shots if s["id"] in windows)
    before = [s for s in shots if s["id"] not in windows and s["start"] < first_sung["start"]]
    if before:
        before[-1]["end"] = first_sung["start"]
    json.dump(shots, open("shots.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)

    errors = []
    for a, b in zip(shots, shots[1:]):
        if abs(a["end"] - b["start"]) > 1e-6:
            errors.append(f"{a['id']} ends {a['end']}, {b['id']} starts {b['start']}")
    if abs(shots[-1]["end"] - 111.64) > 1e-6:
        errors.append(f"last end {shots[-1]['end']}")
    for shot in shots:
        pos = [shot["prompt"].find(sec) for sec in SECTIONS]
        if any(p < 0 for p in pos) or pos != sorted(pos):
            errors.append(f"{shot['id']}: prompt sections missing or out of order")
        if shot["look"] != "none" and "{{" not in shot["prompt"]:
            errors.append(f"{shot['id']}: no identity token left in the prompt")
        if shot["duration"] < shot["end"] - shot["start"] - 1e-6:
            errors.append(f"{shot['id']}: clip {shot['duration']} s shorter than its film window")
        for line in (shot.get("audio_ref") or {}).get("lines", []):
            if line["text"].lower() not in shot["prompt"].lower():
                errors.append(f"{shot['id']}: line '{line['text']}' missing from the prompt")
        stamps = [seg["t"] for seg in shot["timeline"]]
        if stamps != sorted(stamps) or len(set(stamps)) != len(stamps) or stamps[0] != 0:
            errors.append(f"{shot['id']}: timeline stamps {stamps}")
    print(f"{len(shots)} shots, {sum(1 for s in shots if s['id'] in windows)} sung, total clip seconds {sum(s['duration'] for s in shots)}")
    for shot in shots:
        print(f"  {shot['id']} {shot['start']:7.2f}-{shot['end']:7.2f}  clip {shot['duration']:2d}s  {shot['look']:<8} "
              + " | ".join(f"{seg['t']:g}s {seg['words'] or '(no words)'}" for seg in shot["timeline"]))
    print("VALIDATION:", "ok" if not errors else "\n  " + "\n  ".join(errors))


if __name__ == "__main__":
    main()
