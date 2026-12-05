"""MiniMax M Plan helpers: quota query, video task create / poll / download.

The key is read from ~/.hermes/.env (MINIMAX_API_KEY) and never printed.

Usage:
  .venv/bin/python mmx.py quota
  .venv/bin/python mmx.py run takes/some-take.json
"""
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.request

API = "https://api.minimax.io"


def key():
    for line in open(os.path.expanduser("~/.hermes/.env"), encoding="utf-8"):
        line = line.strip()
        if line.startswith("MINIMAX_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit("MINIMAX_API_KEY not found in ~/.hermes/.env")


def call(method, path, body=None, timeout=90):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(
        API + path,
        data=data,
        method=method,
        headers={"Authorization": "Bearer " + key(), "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", "replace")
        try:
            return exc.code, json.loads(raw)
        except ValueError:
            return exc.code, {"raw": raw[:2000]}


def data_uri(path, mime):
    with open(path, "rb") as fh:
        return f"data:{mime};base64," + base64.b64encode(fh.read()).decode()


def download(url, dest):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=300) as resp, open(dest, "wb") as fh:
        total = 0
        while True:
            chunk = resp.read(1 << 16)
            if not chunk:
                break
            fh.write(chunk)
            total += len(chunk)
    return total


def quota():
    status, body = call("GET", "/v1/token_plan/remains")
    print(status)
    print(json.dumps(body, indent=1, ensure_ascii=False))


def run(spec_path):
    spec = json.load(open(spec_path, encoding="utf-8"))
    content = [{"type": "text", "text": spec["prompt"]}]
    for im in spec.get("images", []):
        mime = "image/png" if im["path"].lower().endswith(".png") else "image/jpeg"
        content.append({"type": "image_url", "image_url": {"url": data_uri(im["path"], mime)}, "role": im["role"]})
    for au in spec.get("audios", []):
        mime = "audio/mpeg" if au["path"].lower().endswith(".mp3") else "audio/wav"
        content.append({"type": "audio_url", "audio_url": {"url": data_uri(au["path"], mime)}, "role": au["role"]})
    body = {
        "model": spec["model"],
        "content": content,
        "resolution": spec["resolution"],
        "duration": int(spec["duration"]),
        "ratio": spec.get("ratio", "16:9"),
        "generate_audio": spec.get("generate_audio", False),
    }
    started = time.time()
    status, resp = call("POST", "/v2/video_generation", body)
    print("create ->", status, json.dumps(resp, ensure_ascii=False))
    if status != 200:
        return 1
    task_id = resp.get("task_id")
    limit = int(spec.get("poll_seconds", 480))
    last = None
    while time.time() - started < limit:
        time.sleep(10)
        qs, q = call("GET", f"/v2/query/video_generation/{task_id}")
        task = q.get("task", q) if isinstance(q, dict) else {}
        state = task.get("status")
        if state != last:
            print(f"{time.time() - started:6.1f}s  status={state}")
            last = state
        if state == "succeeded":
            url = task["content"]["url"]
            out = spec["out"]
            os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
            size = download(url, out)
            print("usage:", json.dumps(task.get("usage"), ensure_ascii=False))
            print(f"downloaded {size} bytes -> {out}")
            with open(out + ".task.json", "w", encoding="utf-8") as fh:
                json.dump({"task_id": task_id, "spec": spec_path, "task": task}, fh, indent=1, ensure_ascii=False)
            return 0
        if state in ("failed", "cancelled"):
            print("task ended:", json.dumps(task, ensure_ascii=False))
            return 1
    print(f"still running after {limit}s, task_id={task_id}")
    return 2


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "quota":
        quota()
    elif cmd == "run":
        sys.exit(run(sys.argv[2]))
    else:
        print(__doc__)
