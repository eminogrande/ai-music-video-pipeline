#!/usr/bin/env python3
"""Rewrite the prompt field of every shot in canon order and add a timeline field."""
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, "shots.json")

ID = "{{EMIN_IDENTITY}}"
W = {k: "{{EMIN_WARDROBE_%s}}" % k for k in
     ("NARRATOR", "JACK", "STAN", "ROY", "GUS", "LEE")}

FLAT = ("A first-floor flat living room at night: a worn two-seat sofa, a side table with a "
        "black rotary telephone, a glass ashtray, a floor lamp with a parchment shade, "
        "venetian blinds half closed onto a street of sodium lamps.")
KITCHEN = ("A small kitchenette at the back of the flat: a formica counter, one cupboard above "
           "it with a door that hangs slightly, a kettle, a net curtain, the sofa in the "
           "foreground of the same shot.")
CORRIDOR = ("The back corridor of a rented function room: coats on brass hooks, a fire door "
            "propped open with a brick, wet asphalt and a sodium lamp beyond it, streamers on "
            "the lino, a noticeboard with blank paper on it.")
LAUNDERETTE = ("A 24-hour launderette: two rows of front-loading machines turning behind him, "
               "a formica folding table, a plastic chair, fluorescent tubes on the ceiling.")
BALLROOM = ("An empty 1970s ballroom: parquet floor worn in the middle, a wall of mirrors, "
            "stacked banquet chairs, a chandelier switched off, one work lamp on a stand.")
BUS = ("The inside of a moving city bus at night, empty: blue patterned seats, a lit strip "
       "along the ceiling, a yellow grab rail, rain on the windows.")
STAIR = ("A narrow apartment stairwell: terracotta tiles, a painted handrail, one bare bulb per "
         "landing, a dark green door with a brass letter slot.")
ALLEY = ("The alley behind the function room at night: wet asphalt, a brick wall, a fire "
         "escape, one lit window two floors up, steady rain.")

SUNG_REQ = ("Requirements: lip sync to @Audio1 word by word; his identity as in the references; "
            "natural anatomy and hands; no on-screen text or lettering anywhere in frame; no "
            "second person.")
INST_REQ = ("Requirements: his identity as in the references; natural anatomy and hands; no "
            "on-screen text or lettering anywhere in frame; no speech, no singing; no second "
            "person.")

# id -> (goal, refs, identity_line, world, camera_line, requirements, segments)
# segments: (song_time, words, action) for sung takes, (clip_time, words, action) for instrumental
D = {}

D["S00"] = (
    "Establish the empty flat and its light before anyone enters.",
    "No reference images: the room is built from this text alone.",
    "No person in frame at any point.",
    FLAT,
    "Static, 35mm lens, seated eye height, the telephone in the right third, the hallway dark in the foreground.",
    "Requirements: no person; no audio; no on-screen text or lettering anywhere in frame; film grain and halation around the lamp.",
    [(0, "", "The blinds shift a few millimetres in a draught."),
     (2, "", "The lamp filament flickers once and settles.")])

D["S01"] = (
    "Put him in the room before the call comes.",
    "@Image1 is his face-on sheet and fixes his face; @Image2 is his wardrobe plate for this look and fixes the clothes.",
    "%s wears %s." % (ID, W["NARRATOR"]),
    FLAT,
    "Static wide from the hallway doorway, 35mm, standing height; he crosses from right to left and sits in the right third.",
    INST_REQ,
    [(0, "", "He walks in from the hallway on the right with a tumbler of water."),
     (2, "", "He sets the tumbler on the side table beside the telephone."),
     (4, "", "He sits down on the sofa and rests both hands on his knees."),
     (6, "", "He looks at the telephone and leaves it on the cradle.")])

D["S02"] = (
    "The call starts here: he lifts the receiver and listens.",
    "@Image1 is his face-on sheet and fixes his face; @Image2 is his wardrobe plate for this look and fixes the clothes.",
    "%s wears %s." % (ID, W["NARRATOR"]),
    FLAT,
    "Medium close-up, 50mm, static, framed from the shirt collar to the top of the head, the black telephone in the lower left of frame.",
    INST_REQ,
    [(0, "", "He sits on the sofa with the receiver on the cradle."),
     (2, "", "His right hand lifts the receiver off the cradle."),
     (4, "", "He holds it to his ear and sits back against the cushion."),
     (6, "", "The coiled cord straightens and swings; his left hand stays flat on the table.")])

D["S03"] = (
    "Carry him to the window, where the voice finds him.",
    "@Image1 is his face-on sheet and fixes his face; @Image2 is his wardrobe plate for this look and fixes the clothes.",
    "%s wears %s." % (ID, W["NARRATOR"]),
    FLAT,
    "Wide, slow dolly to the right, 35mm, starting on the sofa and settling on him at the window in the left third.",
    INST_REQ,
    [(0, "", "He stands up with the receiver at his ear."),
     (2, "", "He walks to the window."),
     (5, "", "He pulls one blind slat down with two fingers and looks at the street below."),
     (8, "", "He turns his head back toward the room over his shoulder.")])

D["S04"] = (
    "He hears the first two lines and comes back into the room.",
    "@Image1 is his face-on sheet and fixes his face; @Image2 is his wardrobe plate for this look and fixes the clothes.",
    "%s wears %s." % (ID, W["NARRATOR"]),
    FLAT,
    "Medium, static, 40mm, from the far side of the room, the window and blinds behind him, the sofa arm in the foreground.",
    SUNG_REQ,
    [(0, "", "He stands at the window with the receiver at his ear."),
     (33.06, "[lyric]",
      "He turns away from the window and walks to the sofa."),
     (37.90, "[lyric]",
      "He lowers himself onto the arm of the sofa, one elbow on his knee.")])

D["S05"] = (
    "He sits with the line and holds the receiver away from his ear.",
    "@Image1 is his face-on sheet and fixes his face; @Image2 is his wardrobe plate for this look and fixes the clothes.",
    "%s wears %s." % (ID, W["NARRATOR"]),
    FLAT,
    "Static medium close, 65mm, side-on, his profile against the bright blinds, the receiver between his hand and the lens.",
    SUNG_REQ,
    [(0, "", "He sits on the arm of the sofa with the receiver at his ear."),
     (42.70, "[lyric]",
      "He sits down fully on the sofa and leans back."),
     (46.58, "[lyric]",
      "He holds the receiver out at arm's length and looks at it, then brings it back to his ear.")])

D["S06"] = (
    "He takes the call into the kitchen and looks into a cupboard.",
    "@Image1 is his face-on sheet and fixes his face; @Image2 is his wardrobe plate for this look and fixes the clothes.",
    "%s wears %s." % (ID, W["NARRATOR"]),
    KITCHEN,
    "Wide, static, 28mm, from the living room through the kitchen doorway; he is framed by the door, the cupboard above him.",
    SUNG_REQ,
    [(0, "", "He sits on the sofa with the receiver at his ear."),
     (52.02, "[lyric]",
      "He stands and walks toward the kitchenette, the cord stretching behind him."),
     (55.98, "[lyric]",
      "He opens the cupboard door and stands looking into it, the receiver down by his side.")])

D["S07"] = (
    "He ends the call at the lens: the tag lands on her, unseen.",
    "@Image1 is his face-on sheet and fixes his face; @Image2 is his wardrobe plate for this look and fixes the clothes.",
    "%s wears %s." % (ID, W["NARRATOR"]),
    FLAT,
    "Static wide, 35mm, from the far corner of the room at chest height; the frame does not move when he turns to the lens.",
    SUNG_REQ,
    [(0, "", "He stands at the kitchenette door with the receiver in his hand."),
     (60.84, "[lyric]",
      "He walks back into the living room and picks the tumbler up from the side table."),
     (65.34, "[lyric]",
      "He drinks it empty and sets it down, his hand flat on the table."),
     (71.26, "[lyric]",
      "He turns his head and looks straight into the lens, still singing the line.")])

D["S08"] = (
    "The first of the five: Jack leaves by the back door.",
    "@Image1 is his face-on sheet and fixes his face; @Image2 is his wardrobe plate for this look and fixes the clothes.",
    "%s wears %s." % (ID, W["JACK"]),
    CORRIDOR,
    "Static, 85mm long lens down the corridor, compressed, the fire door small at the end of the frame.",
    SUNG_REQ,
    [(0, "", "He walks into the corridor from the right and lifts a dark overcoat off a hook."),
     (73.94, "[lyric]",
      "He swings the coat on over his suit and walks toward the fire door.")])

D["S09"] = (
    "Stan writes the plan the lyric names.",
    "@Image1 is his face-on sheet and fixes his face; @Image2 is his wardrobe plate for this look and fixes the clothes.",
    "%s wears %s." % (ID, W["STAN"]),
    LAUNDERETTE,
    "Side-on medium, 50mm, static, at table height, his writing hand in the lower third, the turning machines behind him.",
    SUNG_REQ,
    [(0, "", "He stands at the folding table with a pencil in his hand."),
     (77.14, "[lyric]",
      "He leans over the table and writes on the back of a plain laundry ticket, then underlines something twice.")])

D["S10"] = (
    "Roy crosses the ballroom and stops at the lens.",
    "@Image1 is his face-on sheet and fixes his face; @Image2 is his wardrobe plate for this look and fixes the clothes.",
    "%s wears %s." % (ID, W["ROY"]),
    BALLROOM,
    "Low angle at hip height, 35mm, tracking backward in front of him at his walking pace, the mirror wall on the left.",
    SUNG_REQ,
    [(0, "", "He walks toward the lens across the parquet, jacket open."),
     (80.16, "[lyric]",
      "He keeps walking, arms loose at his sides."),
     (81.86, "[lyric]",
      "He stops a metre short of the lens and does not reach out.")])

D["S11"] = (
    "Gus takes a seat on the night bus.",
    "@Image1 is his face-on sheet and fixes his face; @Image2 is his wardrobe plate for this look and fixes the clothes.",
    "%s wears %s." % (ID, W["GUS"]),
    BUS,
    "From the front of the bus looking back down the aisle, 28mm, static, the ceiling strip light flaring at the top of frame.",
    SUNG_REQ,
    [(0, "", "He stands in the aisle holding the ceiling rail with his right hand."),
     (84.26, "[lyric]",
      "He sways with the bus and looks down the aisle."),
     (86.42, "[lyric]",
      "He sits down on the window seat and looks out at the rain.")])

D["S12"] = (
    "Lee leaves the key and nothing else.",
    "@Image1 is his face-on sheet and fixes his face; @Image2 is his wardrobe plate for this look and fixes the clothes.",
    "%s wears %s." % (ID, W["LEE"]),
    STAIR,
    "Static, 50mm, from the landing above looking down at him, the green door filling the left of frame, the stairs going down behind.",
    SUNG_REQ,
    [(0, "", "He crouches at the green door with a key in his right hand."),
     (88.34, "[lyric]",
      "He pushes the key through the brass letter slot."),
     (91.34, "[lyric]",
      "He takes his hand off the flap and looks at the door.")])

D["S13"] = (
    "Jack is outside in the rain with the party still going on above him.",
    "@Image1 is his face-on sheet and fixes his face; @Image2 is his wardrobe plate for this look and fixes the clothes.",
    "%s wears %s." % (ID, W["JACK"]),
    ALLEY,
    "Static wide, 35mm, at chest height, rain falling through the frame between the lens and him, the lit window upper left.",
    SUNG_REQ,
    [(0, "", "He comes out through the fire door and pulls it shut behind him with both hands."),
     (93.38, "[lyric]", "He stands in the rain."),
     (94.02, "[lyric]", "He turns his face up to the lit window."),
     (95.96, "[lyric]", "Water runs off his hair and chin."),
     (97.76, "[lyric]", "He looks down the alley toward the street."),
     (100.14, "[lyric]", "He walks away from the door and out of the light.")])

D["S14"] = (
    "Gus rides the bus and finds his own face in the window.",
    "@Image1 is his face-on sheet and fixes his face; @Image2 is his wardrobe plate for this look and fixes the clothes.",
    "%s wears %s." % (ID, W["GUS"]),
    BUS,
    "Static, 65mm, from the seat across the aisle, his head and shoulder in the left third, the window filling the frame behind him.",
    SUNG_REQ,
    [(0, "", "He sits by the window with the holdall on the seat beside him."),
     (102.44, "[lyric]", "The street slides past behind his head."),
     (105.24, "[lyric]",
      "He lifts his right sleeve and wipes a patch of condensation off the glass."),
     (107.54, "[lyric]",
      "He looks at his own reflection in the wet patch on the glass."),
     (109.98, "[lyric]",
      "He watches the glass as the street lamps pass behind him.")])


def clamp_t(x):
    return math.floor(x + 0.5)


def build(shot, goal, refs, ident, world, cam, req, segs):
    start = shot["start"]
    dur = shot["duration"]
    sung = shot["audio_ref"] is not None

    rows, tl = [], []
    prev = None
    for song_t, words, action in segs:
        if sung:
            t = song_t if isinstance(song_t, int) else clamp_t(0.7 + (song_t - start))
        else:
            t = song_t
        if prev is not None and t <= prev:
            t = prev + 0.5
        prev = t
        tl.append({"t": t, "words": words, "action": action})

    # first segment must open the clip
    if tl[0]["t"] != 0:
        tl.insert(0, {"t": 0, "words": "", "action": "He holds the position the take opens on."})

    for seg in tl:
        if seg["words"]:
            rows.append('%ss — "%s" — %s' % (fmt(seg["t"]), seg["words"], seg["action"]))
        else:
            rows.append("%ss — %s" % (fmt(seg["t"]), seg["action"]))

    if sung:
        audio = ("Audio: @Audio1 is the soundtrack, copied to the picture; it opens on a beat of "
                 "silence before the first word; no music, no other voices, nothing else audible.")
    else:
        audio = ("Audio: no reference audio; the take is silent, no music, no voices.")

    prompt = "\n".join([
        audio,
        "Goal: " + goal,
        "References: " + refs,
        "Identity: " + ident,
        "World: " + world,
        "Timeline:\n" + "\n".join(rows),
        "Camera: " + cam,
        req,
    ])
    return prompt, tl


def fmt(t):
    return ("%d" % t) if float(t).is_integer() else ("%.1f" % t)


shots = json.load(open(PATH))
assert len(shots) == 15
for s in shots:
    goal, refs, ident, world, cam, req, segs = D[s["id"]]
    s["prompt"], s["timeline"] = build(s, goal, refs, ident, world, cam, req, segs)

with open(PATH, "w") as f:
    json.dump(shots, f, indent=2, ensure_ascii=False)

# ------------------------------------------------------------------ validate
data = json.load(open(PATH))
assert isinstance(data, list) and len(data) == 15, "not 15 shots"
assert [x["id"] for x in data] == ["S%02d" % i for i in range(15)], "ids changed"

MARKERS = ["Audio:", "Goal:", "References:", "Identity:", "World:", "Timeline:", "Camera:", "Requirements:"]
for s in data:
    pos = -1
    for m in MARKERS:
        i = s["prompt"].find("\n" + m) if m != "Audio:" else s["prompt"].find("Audio:")
        assert i > pos, "%s: section %s out of order" % (s["id"], m)
        pos = i
    tl = s["timeline"]
    assert isinstance(tl, list) and tl, s["id"]
    assert tl[0]["t"] == 0, s["id"] + " timeline not starting at 0"
    for seg in tl:
        assert set(seg) == {"t", "words", "action"}, s["id"] + " timeline keys"
        assert isinstance(seg["t"], (int, float)) and isinstance(seg["words"], str) and isinstance(seg["action"], str)
    assert tl[-1]["t"] < s["duration"], s["id"] + " last segment beyond duration"
    ts = [seg["t"] for seg in tl]
    assert ts == sorted(ts) and len(set(ts)) == len(ts), s["id"] + " timeline not monotonic"
    for w in ("newspaper", "young", "mouth closed"):
        assert w not in s["prompt"], "%s still contains %r" % (s["id"], w)
    if s["audio_ref"]:
        assert "lip sync" in s["prompt"], s["id"] + " missing lip-sync line"
        assert ID in s["prompt"] and "{{EMIN_WARDROBE_" in s["prompt"], s["id"] + " tokens"
    else:
        assert "lip sync" not in s["prompt"], s["id"] + " instrumental must not carry lip-sync"
    assert "noticeboard with blank paper" not in s["prompt"] or "noticeboard" in s["prompt"]

print("OK: 15 shots, order + timelines valid")
print("max prompt chars:", max(len(s["prompt"]) for s in data))
print()
print("S08 timeline:", json.dumps(data[8]["timeline"], indent=1))
print()
print(data[8]["prompt"])
print()
print("durations vs last t:", [(s["id"], s["duration"], s["timeline"][-1]["t"]) for s in data])
