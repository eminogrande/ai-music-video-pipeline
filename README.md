# AI music video: one face, many worlds

How a lip-synced music video was built from a song and one portrait photo: 15 video takes, cut to
111.64 s of the song, generated with a video model (MiniMax H3-Lite, 480P) from a reference portrait
and one clip of the isolated lead vocal per sung take.

This repo holds the scripts, the data and the learnings, so you can do the same with your own song
and your own face. It was built on 5 December 2026 by an AI agent (Hermes) directed by Emin. Every
number below was measured in that run.

## What came out

| | |
|---|---|
| Song section | first lyric pass, 0 to 111.64 s, 25 lyric lines |
| Takes | 15: 4 silent shots (S00 to S03) and 11 sung takes (S04 to S14) |
| Model | `MiniMax-H3-Lite`, 480P, 16:9, 4 to 14 s per take, `generate_audio: false` |
| Generated | 123 s of video, 31 to 155 s wall time per take |
| Cost | 18 generations, 132 billed seconds, $3.30 at list price: 26 % of one week's Explore quota (`docs/COST.md`) |
| Lip sync, close-up test | correlation +0.74, lag 0 frames |
| Lip sync, final takes | +0.22 to +0.48 in the 5 of 11 sung takes that could be measured |
| Film | hard cuts, the original song from 0 to 111.64 s laid under the picture |

The weak spot is honest: in the long-lens shots the head is often under 60 pixels tall, so the mouth
cannot be measured and the lip sync barely reads. See "Learnings".

## The method in one paragraph

One person plays the narrator and every character the song names, each in his own world ("one face,
many worlds"). The face is pinned by a reference image plus a one-sentence identity text that is
copied verbatim into every prompt. The clothes of each world are pinned by wardrobe sentences. Every
sung take is generated from its own clip of the isolated lead vocal, so the mouth moves with the
words, and the prompt says at which second inside the take each line starts. The takes are then
trimmed to the song timeline and the original song is laid under them.

## Pipeline

```
song ──► Demucs ──► vocal stem ──► onsets.py ──► lines.json ──► cut_audio.py ──► takes/audio/Sxx.wav
                                                                                       │
   build_shots.py ──► shots.json ◄── apply_windows.py (measured times + timeline)      │
                            │                                                          │
   prep_screenshot.py ──► portrait ──► mcd_cap.py        identity.json                 │
                            │                    │           │                        │
                            └──────────────► make_take.py ◄────┘◄───────────────────────┘
                                                 │
                                        takes/specs/Sxx.json
                                                 │
                                    mmx.py run ──► takes/Sxx-a1.mp4
                                                 │
                              lipsync.py / motion.py (check)
                                                 │
                                        assemble.py ──► film
```

The scripts run from the project root and expect this layout:

```
audio/<song>.mp3                         the song
stems/htdemucs/<song>/vocals.wav         the vocal stem (Demucs default model folder)
models/face_detection_yunet.onnx         face detector (OpenCV YuNet)
models/face_landmarker.task              MediaPipe face landmarker
fotos/  or  fotos-emin-mcd/              reference photos
bogen/                                  face and body sheets, templates
identity.json                           token -> text
lines.json  shots.json                  measured onsets, the shot list
takes/audio/  takes/specs/  takes/      vocal clips, request specs, generated takes
```

Every script keeps its song-specific values in constants at the top (file paths, the line table,
which lines each take carries, the end of the film). Change those for your song.

## Files

| Path | What it is |
|---|---|
| `scripts/onsets.py`, `probe_onsets.py` | measure the true start of every lyric line on the vocal stem |
| `scripts/cut_audio.py` | cut one vocal clip per sung take, write the film windows |
| `scripts/build_shots.py`, `rewrite_prompts.py`, `apply_windows.py` | build the shot list, then stamp the measured times into it |
| `scripts/make_sheet_template.py`, `build_sheet.py` | shooting template and face/body sheets from photos |
| `scripts/prep_screenshot.py`, `mcd_cap.py` | turn a call screenshot into a reference portrait, draw the cap logo |
| `scripts/make_take.py` | assemble the request for one take (tokens, image, vocal clip) |
| `scripts/mmx.py` | video API: quota, create, poll, download |
| `scripts/lipsync.py`, `motion.py` | checks: mouth opening against the vocal, motion in silent shots |
| `scripts/assemble.py` | trim the takes to the song timeline, lay the song under them |
| `scripts/transcribe.py` | word timestamps, for checking only |
| `scripts/cost_figures.py` | the cost tables in `docs/COST.md` from the measured seconds and the price list |
| `scripts/optional/` | two tools that need the canon's own reference sheets |
| `data/shots.json` | the 15 shots with their prompts (lyrics replaced by ids) |
| `data/lines.json`, `data/windows.json` | measured line onsets and the take windows |
| `data/words.json` | word timestamps with the words removed, to show the padding |
| `data/identity.example.json`, `identity.standin.json` | the identity tokens used, and a stand-in for tests |
| `docs/CONCEPT.md`, `docs/SHOTLIST.md` | the concept note (German) and the generated shot list |
| `docs/COST.md` | what every generation cost, the quota log, and cheaper routes |

### 0. Prerequisites

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
# a second venv only for the face-landmark model (mediapipe pulls its own OpenCV and GL libs)
python3 -m venv .venv-face && .venv-face/bin/pip install mediapipe opencv-python numpy pillow
# models
curl -L -o models/face_detection_yunet.onnx \
  https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx
curl -L -o models/face_landmarker.task \
  https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task
```

`ffmpeg` and `ffprobe` must be on the path. Put your video API key into `~/.hermes/.env` as
`MINIMAX_API_KEY=...` or change `key()` in `scripts/mmx.py`. The key is never printed.

### 1. Song to vocal stem

```bash
demucs --two-stems=vocals audio/<song>.mp3
```

Use a recording you have the rights to. The stem is the timing source for everything that follows.

### 2. Transcribe, but only to check

```bash
.venv/bin/python scripts/transcribe.py audio/<song>.mp3          # small.en on CPU, word timestamps
```

This writes `words.json` and `segments.txt`. It tells you what is sung and roughly when. Its
timestamps are not good enough to cut on (next step).

### 3. Measure the line onsets

```bash
.venv/bin/python scripts/onsets.py        # prints a table, writes lines.json
.venv/bin/python scripts/probe_onsets.py  # optional: the envelope around each line start
```

The recogniser pads the first word of a line backwards over the pause before it: line V1 was listed
at 33.06 s and is sung at 33.78 s. Cut there and the mouth opens on the pause.

`onsets.py` measures the real onset on the stem: a 20 ms RMS envelope, the deepest dip within
[-0.25, +0.35] s of the listed start, then the first sustained rise after it (3 of 4 hops above a
threshold of 6 % of the 97th percentile). Lines where the dip is not the word boundary go into the
`MANUAL` table (L7: the previous word rings past the listed start). Fill `LINES` with your own
transcription and listed times.

### 4. Cut one vocal clip per sung take

```bash
.venv/bin/python scripts/cut_audio.py    # takes/audio/Sxx.wav + takes/audio/windows.json
```

Each clip starts 0.7 s (`LEAD`) before the first line of its take and runs to the start of the next
take, at least 4 s (`MIN_DURATION`). It holds only that take's lines: the tail of the previous line
inside the lead-in and everything from the next line's onset on are silenced, with 10 ms fades.
`GUARD` (0.06 s) keeps the first consonant of the first word. `windows.json` records for every take
the film window, the clip time of each line, and where the words end inside the clip.

### 5. The shot list

```bash
.venv/bin/python scripts/build_shots.py     # shots.json + SHOTLIST.md
.venv/bin/python scripts/rewrite_prompts.py # second pass: prompts in canon order, timeline field
.venv/bin/python scripts/apply_windows.py   # measured start/end/duration/lyric/timeline into shots.json
```

`data/shots.json` is the result: 15 shots with `id`, `section`, `start`, `end`, `duration`, `type`,
`look`, `world`, `camera`, `action`, `prompt`, `timeline` and, for sung takes, `audio_ref`.
`apply_windows.py` re-stamps the sung takes with the measured times and builds their timeline from
`lines.json`: the action stays what the author wrote, the words and the second come from the
measurement.

Every prompt has the same eight sections, in this order:

```
Audio: @Audio1 is the soundtrack, copied to the picture; it opens on a beat of silence before the
       first word; no music, no other voices, nothing else audible.
Goal: The first of the five: Jack leaves by the back door.
References: @Image1 is his face-on sheet and fixes his face; @Image2 is his wardrobe plate for this
       look and fixes the clothes.
Identity: {{EMIN_IDENTITY}} wears {{EMIN_WARDROBE_JACK}}.
World: The back corridor of a rented function room: coats on brass hooks, a fire door propped open
       with a brick, wet asphalt and a sodium lamp beyond it, streamers on the lino, a noticeboard
       with blank paper on it.
Timeline:
       0s — He walks into the corridor from the right and lifts a dark overcoat off a hook.
       1s — "[L1]" — He swings the coat on over his suit and walks toward the fire door.
       3s — He finishes the line, closes his mouth and holds the look.
Camera: Static, 85mm long lens down the corridor, compressed, the fire door small at the end of the
       frame.
Requirements: lip sync to @Audio1 word by word; his identity as in the references; natural anatomy
       and hands; no on-screen text or lettering anywhere in frame; no second person.
```

The lyric text is replaced by line ids here and in `data/shots.json` (see "Not in this repo").

### 6. The face

The canon asks for eight photos on one sheet (frontal, two three-quarter views, two profiles, back
of the head, plus neutral, smile, talking, singing, laughing) and three body shots.

```bash
.venv/bin/python scripts/make_sheet_template.py        # empty labelled templates to shoot against
.venv/bin/python scripts/build_sheet.py fotos          # compose the sheets from photos named by keyword
```

We had one mirrored video-call screenshot instead:

```bash
.venv/bin/python scripts/prep_screenshot.py shot.png fotos-emin
```

`prep_screenshot.py` flips the image (a front-camera self-view is mirrored), finds the face with
YuNet, cuts it out with room for the shoulders, paints out a logo on the headwear, and upscales the
crop 2x with a mild sharpen. The owner then wanted his cap to carry a golden double-arch M:

```bash
.venv/bin/python scripts/mcd_cap.py fotos-emin/01-frontal.jpg fotos-emin-mcd/01-frontal.jpg
```

`mcd_cap.py` draws two gold half-ellipse arcs where the real logo sits, slightly blurred so they sit
in the photograph. The video model copies the cap from the reference image, so the M has to be in the
reference, not only in the text.

`data/identity.example.json` is the token file that was used. `make_take.py` refuses to write a
request while a token is empty, so no take can be generated with a placeholder face.

### 7. One take

```bash
.venv/bin/python scripts/make_take.py S08 --images fotos-emin-mcd/01-frontal.jpg
.venv/bin/python scripts/mmx.py run takes/specs/S08-a1.json
.venv/bin/python scripts/mmx.py quota
```

`make_take.py` resolves the `{{TOKEN}}`s, splits "Identity: ... wears ..." into an Identity and a
Wardrobe line, drops the `@Image2` clause when only one image is attached, attaches the vocal clip
for sung takes, and writes the request.

`mmx.py` sends `POST https://api.minimax.io/v2/video_generation` with a `content` list: the prompt
as text, the image as a data URI with role `reference_image`, the vocal clip as a data URI with role
`reference_audio`; plus `resolution`, `duration`, `ratio` and `generate_audio: false`. It polls
`GET /v2/query/video_generation/<task_id>` every 10 s (limit 480 s), downloads the result and stores
the task record next to it. The quota is `GET /v1/token_plan/remains`.

### 8. Check a take

```bash
LD_LIBRARY_PATH=<gl libs of the mediapipe venv> .venv-face/bin/python scripts/lipsync.py \
    takes/S08-a1.mp4 takes/audio/S08.wav takes/S08-a1-lipsync.jpg
.venv/bin/python scripts/motion.py takes/S00.mp4        # for silent shots
```

`lipsync.py` takes the gap between the inner lips (MediaPipe landmarks 13 and 14) relative to the
face height (landmarks 10 to 152) for every frame, and the RMS of the vocal clip for the same
frames. It prints the correlation, the best lag over +-8 frames, and the mean opening while the
vocal is silent against while it sings, and writes a strip image of mouth crops over the loudness
bars.

How to read it:

| Reading | Meaning |
|---|---|
| +0.6 and more, lag near 0 | the mouth follows the words |
| +0.2 to +0.5 | some following, or a small head: look at the strip image |
| face found in few frames | the head is too small or turned: the number says nothing |

A face detector (YuNet) on sampled frames shows whether there is exactly one moving face. A vision
model is useful for the rest (likeness, artefacts, text). When the vision backend was down in this
run, only the numeric checks were possible.

### 9. Assemble

```bash
.venv/bin/python scripts/assemble.py takes/film.mp4
```

Each shot is trimmed to the gap between its own start and the next shot's start. The takes overlap
by design (every sung take opens 0.7 s before its first word), so the slot is cut from the start of
the take. A take that ends early is held on its last frame (`tpad`). The clips are re-encoded to
24 fps, joined with the concat demuxer, and the original song from 0 to the end of the last shot is
laid under the picture.

## Rules we kept, and the one we broke on purpose

- No on-screen text, logos or lettering. No second person. No cut inside a take.
- One clear action per segment of the timeline.
- The mouth is closed between lines; every sung take ends with "He finishes the line, closes his
  mouth and holds the look."
- Silent takes say "no speech, no singing".
- At least 4 s per take. We raised this to 5 s wherever the song goes under the take, because the
  model returned clips slightly shorter than requested (4.42 s for a 4 s request).
- The identity text is copied verbatim into every prompt and never paraphrased between takes.

Broken on purpose: the cap carries a golden double-arch M. A logo in a reference image fights the
"no on-screen text or lettering" requirement, so `make_take.py` rewrites that requirement for these
takes into "no burned-in captions, titles or watermarks; the golden double-arch M on the front of his
cap stays visible". The rewrite triggers on the word "golden" in the identity text.

## Learnings

1. **Cut on the stem, not on the recogniser.** The first word of a line is padded back over the
   pause (0.72 s in V1). Everything downstream inherits that error.
2. **One vocal clip per take, only that take's lines.** The model copies the clip into the picture;
   neighbouring lines in the clip make the mouth move on the wrong words.
3. **Put the line timing into the prompt.** The timeline gives each line its second inside the clip
   and the action around it. Without it the model guesses when to sing.
4. **The reference image decides more than the text.** What is not in the reference gets invented.
   A cap logo survives only if it is drawn into the reference photo.
5. **A wanted logo needs the no-text rule relaxed for that take**, or the model erases it or turns
   it into lettering.
6. **Self-view screenshots are mirrored.** Flip them before they become the face reference.
7. **A 300 px face upscaled 2x is enough for 480P takes** (close-up test: +0.74, lag 0).
8. **Wide shots hide lip sync.** Measure on a close-up first. In a long-lens corridor shot with a
   50 px head the landmark model finds no face, and the viewer sees no lip sync either. Keep the
   head large in sung takes, or accept that those takes are atmosphere only.
9. **The clip length must cover the slot.** Trim with a held last frame as a safety net.
10. **Video and chat share one weekly quota, and the plan deducts list price.** 132 billed seconds of
    H3-Lite 480P at $0.025 are $3.30, 26 % of one week's Explore quota; the text turns in the same
    window took about 8 points more. The 5-hour window stayed at 100 % the whole time; the weekly
    number is the real budget. See `docs/COST.md`.
11. **MediaPipe needs its own environment.** It pulls its own OpenCV and GL libraries; a separate
    venv and `LD_LIBRARY_PATH` kept both worlds working.
12. **Verify edits to regexes by running the script.** A patch tool can silently double a backslash
    in a raw string; `repr()` on the line shows the truth.
13. **Have a numeric fallback for every visual check.** The vision backend rejected images for a
    whole session (error 1210); face detection, mouth opening and colour counts kept the run going.
14. **A crop that touches the image edge gives a black band.** Assert the crop lies inside the
    image before pasting.
15. **Mux the original song, not the model's audio.** `generate_audio: false`, then
    `ffmpeg -i take.mp4 -i vocal.wav -c:v copy -c:a aac`.

## Not in this repo

- The song, its stems, the vocal clips and the finished film. Use a recording you have the rights
  to.
- The photos and the reference sheets of the face, the generated takes and the request specs.
- The API key. `mmx.py` reads it from `~/.hermes/.env`.
- The lyrics. They are copyrighted, so every lyric line is replaced by its id: `[V1]`, `[L1]` and so
  on. `data/lines.json` keeps the measured times. To restore the text, run `transcribe.py` and put
  your own transcription into `LINES` in `scripts/onsets.py`; `build_shots.py`,
  `rewrite_prompts.py` and `apply_windows.py` then fill the prompts.
- The reference sheets of the canon the prompt layout follows. `scripts/optional/` contains two
  tools that work on those sheets and need them as input.

## Credits

- Video: MiniMax H3-Lite via the M Plan API. Stems: Demucs. Transcription: faster-whisper.
  Measurement: MediaPipe Face Landmarker and OpenCV YuNet. Cutting and muxing: FFmpeg.
- The "one face, many worlds" idea, the face-sheet layout and the eight-section prompt follow the
  canon published by claudia.gallery. No assets from it are included here.
- License: MIT.
