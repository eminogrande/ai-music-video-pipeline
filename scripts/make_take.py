"""Assemble the request spec for one take from shots.json, for `mmx.py run`.

Usage: .venv/bin/python make_take.py S08 [--model MiniMax-H3-Lite] [--resolution 480P] [--images a.png,b.png]

Reads identity.json (token -> text), shots.json and takes/audio/windows.json.
Resolves every {{TOKEN}} in the prompt, attaches the reference images (default: the face sheet)
and, for sung takes, the vocal clip of the take. Writes takes/specs/<ID>-a<N>.json and prints it.
Refuses to write while a token is empty: no take without the real identity text.
"""
import argparse
import base64
import glob
import json
import os
import re

FACE_SHEET = "bogen/emin-gesichtsbogen.png"


def data_uri(path):
    mime = "image/png" if path.lower().endswith(".png") else "image/jpeg"
    with open(path, "rb") as fh:
        return f"data:{mime};base64," + base64.b64encode(fh.read()).decode()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("id")
    ap.add_argument("--model", default="MiniMax-H3-Lite")
    ap.add_argument("--resolution", default="480P")
    ap.add_argument("--images", default=FACE_SHEET, help="comma-separated reference images")
    ap.add_argument("--identity", default="identity.json", help="token file (identity-test.json for stand-in tests)")
    args = ap.parse_args()

    identity = json.load(open(args.identity, encoding="utf-8"))
    shots = {s["id"]: s for s in json.load(open("shots.json", encoding="utf-8"))}
    shot = shots[args.id]
    prompt = shot["prompt"]
    missing = []
    for token in sorted(set(re.findall(r"\{\{([A-Z_]+)\}\}", prompt))):
        value = identity.get(token, "")
        if not value:
            missing.append(token)
        prompt = prompt.replace("{{" + token + "}}", value)
    if missing:
        raise SystemExit(f"{args.id}: empty token(s) {missing} in identity.json, no take written")
    assert "{{" not in prompt
    # "Identity: <text> wears <clothes>." reads badly for a text that ends on a feature: split it
    prompt = re.sub(r"(Identity: .*) wears (.*)\.\n", r"\1.\nWardrobe: \2.\n", prompt)
    if "golden" in identity.get("EMIN_IDENTITY", ""):
        # the general no-lettering rule would erase the golden M his cap is meant to carry
        prompt = prompt.replace(
            "no on-screen text or lettering anywhere in frame",
            "no burned-in captions, titles or watermarks; the golden double-arch M on the front of his cap stays visible")

    images = [{"path": p.strip(), "role": "reference_image"} for p in args.images.split(",") if p.strip()]
    for im in images:
        assert os.path.exists(im["path"]), im["path"]
    if len(images) == 1:                      # the prompts name a wardrobe plate as @Image2; drop it when none is attached
        prompt = re.sub(r"; @Image2 [^.]*\.", ".", prompt)
    assert len(images) <= 2, "the prompts name at most two reference images"
    assert "@Image2" not in prompt or len(images) == 2
    audios = []
    windows_path = "takes/audio/windows.json"
    if shot.get("audio_ref"):
        assert os.path.exists(windows_path), "run cut_audio.py first"
        win = {w["id"]: w for w in json.load(open(windows_path, encoding="utf-8"))}[args.id]
        audios.append({"path": win["file"], "role": "reference_audio"})

    attempt = len(glob.glob(f"takes/{args.id}-a*.mp4")) + 1
    out = f"takes/{args.id}-a{attempt}.mp4"
    spec = {
        "model": args.model,
        "resolution": args.resolution,
        "duration": int(shot["duration"]),
        "ratio": "16:9",
        "generate_audio": False,
        "out": out,
        "prompt": prompt,
        "images": images,
        "audios": audios,
    }
    os.makedirs("takes/specs", exist_ok=True)
    path = f"takes/specs/{args.id}-a{attempt}.json"
    json.dump(spec, open(path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(path, "| out", out, "| images", [im["path"] for im in images], "| audio", [a["path"] for a in audios], "| prompt chars", len(prompt))


if __name__ == "__main__":
    main()
