#!/usr/bin/env python3
"""Build shots.json + SHOTLIST.md for FIFTY WAYS (first-pass cut, 0.00-111.64 s)."""
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))

ID = "{{EMIN_IDENTITY}}"
W_NAR = "{{EMIN_WARDROBE_NARRATOR}}"
W_JACK = "{{EMIN_WARDROBE_JACK}}"
W_STAN = "{{EMIN_WARDROBE_STAN}}"
W_ROY = "{{EMIN_WARDROBE_ROY}}"
W_GUS = "{{EMIN_WARDROBE_GUS}}"
W_LEE = "{{EMIN_WARDROBE_LEE}}"

LOOKS = [
    ("NARRATOR", W_NAR,
     "a charcoal wool crewneck sweater with a stretched collar, dark grey trousers, black socks, no shoes, a steel watch on the left wrist"),
    ("JACK", W_JACK,
     "a navy wool two-piece suit, a white cotton shirt with the collar open, a black tie pulled loose and hanging below the knot, black leather shoes"),
    ("STAN", W_STAN,
     "a pale blue cotton work shirt with the sleeves rolled to the elbow, grey flannel trousers, a steel watch, brown leather shoes"),
    ("ROY", W_ROY,
     "a burgundy velvet jacket over a cream silk shirt open at the collar, charcoal trousers, black loafers"),
    ("GUS", W_GUS,
     "a grey wool overcoat worn open over a dark hooded sweatshirt, dark jeans, scuffed white trainers, a canvas holdall on a strap across the chest"),
    ("LEE", W_LEE,
     "a white cotton shirt buttoned to the third button, sleeves down, dark trousers, polished black shoes, a bunch of keys in the right hand"),
]

HEAD = ("Photographic film still, 35mm, framed 16:9, Kodak Vision3 500T, visible grain, "
        "tungsten and practical light, deep shadows, not illustrated.")
TAIL = ("Keep his head, face and hair exactly as in the face sheet. No lettering, no logos, "
        "no text or numbers anywhere in frame, no second person in frame, no watermark, "
        "no smile at the camera.")

def lip():
    return ("Lip-sync: his mouth follows the reference audio clip exactly, natural jaw and lip "
            "movement, no exaggerated shapes, he keeps looking where the shot says.")

ROOM = ("Interior, night: a first-floor flat living room. A low two-seat sofa with a worn grey "
        "throw, a side table with a black rotary telephone, a glass ashtray with stubs in it, a "
        "floor lamp with a parchment shade, venetian blinds half closed over a window onto a "
        "street of sodium lamps, a folded newspaper on the arm of the sofa, a pale patch on the "
        "wallpaper where a picture was taken down.")

shots = []

def add(id, start, end, section, lyric, world, look, action, camera, audio_ref, prompt, typ):
    dur = max(4, math.ceil(round(end - start, 2)))
    shots.append({
        "id": id, "start": round(start, 2), "end": round(end, 2), "duration": dur,
        "section": section, "lyric": lyric, "world": world, "look": look,
        "action": action, "camera": camera, "audio_ref": audio_ref,
        "prompt": prompt, "type": typ,
    })

# ---------------------------------------------------------------- S00 plate
add("S00", 0.00, 4.00, "intro", "", "The flat, night (no person)", "none",
    "Empty room. The blinds move a little in a draught; the lamp filament flickers once. No person enters frame.",
    "Static, 35mm lens, seated eye height, telephone in the right third, hallway dark in the foreground.",
    None,
    HEAD + "\n" + ROOM + "\n" + (
        "No person in frame at any point. The room is still: the venetian blinds shift a few "
        "millimetres in a draught, the lamp filament flickers once, dust turns in the light. The "
        "telephone sits on the side table with the receiver on the cradle, cord coiled.\n"
        "Camera: static, 35mm lens, seated eye height, the telephone in the right third, the "
        "hallway dark in the foreground, the lamp the only source of light in frame.\n"
        "Light: one tungsten lamp as key from the left, a cold sodium stripe through the blinds "
        "across the wall behind the sofa.\n"
        "This is the opening world plate and the pipeline test: no face, no wardrobe, no audio."),
    "title")

# ---------------------------------------------------------------- intro
add("S01", 4.00, 14.00, "intro", "", "The flat, night (NARRATOR)", "NARRATOR",
    "He walks in from the hallway with a tumbler of water, sets it beside the telephone, sits on the sofa and looks at the telephone without picking it up.",
    "Static wide from the hallway doorway, 35mm, standing height; he crosses right to left and sits in the right third.",
    None,
    HEAD + "\n" + ROOM + "\n" + (
        f"{ID} wears {W_NAR}. He walks in from the hallway on the right carrying a tumbler of "
        "water, sets the tumbler on the side table beside the telephone, sits down on the sofa, "
        "rests both hands on his knees and looks at the telephone. He does not pick it up. He "
        "sits still for the last three seconds.\n"
        "Camera: static, 35mm lens, from the hallway doorway at standing height, the sofa and the "
        "telephone in the right third, the dark hallway in the foreground.\n"
        "Light: the tungsten lamp as key from the left, the sodium stripe from the blinds across "
        "the wall behind him.\n") + TAIL,
    None)

add("S02", 14.00, 24.00, "intro", "", "The flat, night (NARRATOR)", "NARRATOR",
    "His right hand lifts the receiver off the cradle and holds it to his ear; he sits back and listens, the cord straightening.",
    "Medium close-up, 50mm, static, framed from the shirt collar to the top of the head, telephone in the lower left of frame.",
    None,
    HEAD + "\n" + (
        f"{ID} wears {W_NAR}. Close on him on the sofa: his right hand lifts the receiver off the "
        "cradle, holds it to his ear and he sits back against the cushion. The coiled cord "
        "straightens and swings. His left hand stays flat on the side table. He listens, eyes "
        "moving to the window and back. He does not speak into the receiver.\n"
        "Camera: medium close-up, 50mm, static, framed from the shirt collar to the top of the "
        "head, the black telephone in the lower left of frame in the foreground.\n"
        "Light: lamp from the left, the window as a cold rim on his right cheek.\n") + TAIL,
    None)

add("S03", 24.00, 33.06, "intro", "", "The flat, night (NARRATOR)", "NARRATOR",
    "He stands up with the receiver at his ear, walks to the window and looks down at the street; at the end he turns his head back toward the room.",
    "Wide, slow dolly right, 35mm, starting on the sofa and settling on him at the window.",
    None,
    HEAD + "\n" + ROOM + "\n" + (
        f"{ID} wears {W_NAR}. He stands up with the receiver still at his ear, walks to the "
        "window, pulls one blind slat down with two fingers and looks out at the street below. "
        "The cord runs from the side table to his hand. In the last two seconds he turns his head "
        "back toward the room, over his shoulder, and holds.\n"
        "Camera: wide, slow dolly to the right, 35mm lens, starting on the sofa and settling on "
        "him at the window in the left third.\n"
        "Light: the window as key, cold and flat on his face, the lamp warm on his shoulder.\n") + TAIL,
    None)

# ---------------------------------------------------------------- verse 1a
add("S04", 33.06, 42.70, "verse1",
    "[V1] / [V2]",
    "The flat, night (NARRATOR)", "NARRATOR",
    "He stands at the window with the receiver at his ear, then turns away and lowers himself onto the arm of the sofa, one elbow on his knee.",
    "Medium, static, 40mm, from the far side of the room, the window behind him.",
    {"start": 33.06, "end": 42.70},
    HEAD + "\n" + ROOM + "\n" + (
        f"{ID} wears {W_NAR}. He stands at the window with the receiver at his ear. He listens, "
        "then turns away from the window and walks to the sofa, lowering himself onto the arm of "
        "it, one elbow on his knee, the receiver still at his ear, the other hand open on his "
        "thigh. His mouth moves with the sung line.\n"
        "Camera: medium, static, 40mm lens, from the far side of the room, the window and the "
        "blinds behind him, the sofa arm in the foreground.\n"
        "Light: cold window light from behind, the lamp filling the near side of his face.\n"
        + lip() + "\n") + TAIL,
    "lyric")

add("S05", 42.70, 52.02, "verse1",
    "[V3] / [V4]",
    "The flat, night (NARRATOR)", "NARRATOR",
    "He sits down fully, leans back, holds the receiver out at arm's length and looks at it, then brings it back to his ear and looks up at the ceiling.",
    "Static medium close, 65mm, side-on, his profile against the blinds.",
    {"start": 42.70, "end": 52.02},
    HEAD + "\n" + ROOM + "\n" + (
        f"{ID} wears {W_NAR}. He sits down fully on the sofa and leans back. He holds the "
        "receiver away from his ear at arm's length and looks at it, then brings it back to his "
        "ear. He looks up at the ceiling and stays there, throat moving.\n"
        "Camera: static medium close, 65mm lens, side-on, his profile against the bright blinds, "
        "the receiver between his hand and the lens.\n"
        "Light: the blinds as backlight, a hard sodium edge on his profile, the room warm behind.\n"
        + lip() + "\n") + TAIL,
    "lyric")

# ---------------------------------------------------------------- verse 1b
add("S06", 52.02, 60.84, "verse1",
    "[V5] / [V6]",
    "The flat, night (NARRATOR)", "NARRATOR",
    "He stands and walks to the kitchenette with the cord stretching behind him, opens a cupboard, stands looking into it and closes it without taking anything out.",
    "Wide, static, from the living room into the kitchenette, doorway framing him.",
    {"start": 52.02, "end": 60.84},
    HEAD + "\n" + (
        "Interior, night: a small kitchenette at the back of a first-floor flat. A formica "
        "counter, one cupboard above it with a door that hangs slightly, a kettle, a single "
        "window with a net curtain, a wall clock. The living room sofa is visible in the "
        "foreground of the same shot.\n"
        f"{ID} wears {W_NAR}. He stands up from the sofa and walks to the kitchenette, the "
        "telephone cord stretching behind him across the floor. He opens the cupboard door, "
        "stands looking into it with the receiver down by his side, and closes it again without "
        "taking anything out. His mouth moves with the sung line.\n"
        "Camera: wide, static, 28mm, from the living room through the kitchen doorway, he is "
        "framed by the door, the cupboard above him.\n"
        "Light: one bulb in the kitchenette under the cupboard, the lamp behind him from the "
        "living room.\n" + lip() + "\n") + TAIL,
    "lyric")

add("S07", 60.84, 73.94, "verse1",
    "[V7] / [V4] / [V9]",
    "The flat, night (NARRATOR)", "NARRATOR",
    "He walks back in, drinks the tumbler empty, sets it down, stands with his hand on the table, then turns his head and looks straight into the lens and holds it.",
    "Static wide 35mm; the frame does not move when he turns to the lens.",
    {"start": 60.84, "end": 73.94},
    HEAD + "\n" + ROOM + "\n" + (
        f"{ID} wears {W_NAR}. He walks back into the living room, picks the tumbler up from the "
        "side table, drinks it empty, sets it down and stands still with his hand flat on the "
        "table, looking at the wall. With about four seconds left he turns his head and looks "
        "straight into the lens and holds it, chin level, mouth closed, without smiling.\n"
        "Camera: static wide, 35mm lens, from the far corner of the room at chest height; the "
        "frame does not move or push when he turns to the lens.\n"
        "Light: lamp on the near side, the sodium stripe across the wall behind him, one side of "
        "his face in shadow.\n" + lip() + "\n") + TAIL,
    "tag")

# ---------------------------------------------------------------- chorus 1a
add("S08", 73.94, 77.14, "chorus1", "[L1]",
    "Function-room corridor, night (JACK)", "JACK",
    "He lifts a coat from a brass hook, puts it on over the suit in one movement and steps toward the fire door propped open with a brick.",
    "Static long lens 85mm down the corridor, compressed perspective, the fire door small at the end.",
    {"start": 73.94, "end": 77.14},
    HEAD + "\n" + (
        "Interior, night: the back corridor of a rented function room. A row of coats on brass "
        "hooks along the left wall, a fire door propped open with a brick at the far end, wet "
        "asphalt and a sodium lamp visible through the gap, paper streamers and a burst balloon "
        "on the lino floor, a fire extinguisher, a noticeboard with blank paper on it.\n"
        f"{ID} wears {W_JACK}. He walks into the corridor from the right, lifts a dark overcoat "
        "off a hook with one hand, swings it on over his suit in one movement, and walks toward "
        "the fire door. He does not look back.\n"
        "Camera: static, 85mm long lens down the corridor, compressed, the fire door small at the "
        "end of the frame, he walks away from the lens.\n"
        "Light: one fluorescent tube overhead, greenish, and the sodium glow through the open door "
        "at the far end.\n" + lip() + "\n") + TAIL,
    "name:JACK")

add("S09", 77.14, 80.16, "chorus1", "[L2]",
    "24-hour launderette, night (STAN)", "STAN",
    "He leans over a formica folding table and writes on the back of a laundry ticket with a stub of pencil, underlining something twice.",
    "Side-on medium, 50mm, static, fluorescent tubes overhead, the writing hand in the lower third.",
    {"start": 77.14, "end": 80.16},
    HEAD + "\n" + (
        "Interior, night: a 24-hour launderette. Two rows of front-loading machines with round "
        "glass doors turning, one machine off with its door open, a formica folding table, a "
        "plastic chair, a wall change machine, a bucket and mop against the far wall, "
        "fluorescent tubes on the ceiling.\n"
        f"{ID} wears {W_STAN}. He leans over the folding table on both forearms, a laundry ticket "
        "in front of him, and writes on the back of it with a stub of pencil. He stops, underlines "
        "something twice, and turns the ticket slightly with his free hand. A machine behind him "
        "turns over.\n"
        "Camera: side-on medium, 50mm, static, at table height, his writing hand in the lower "
        "third, the turning machines behind him.\n"
        "Light: hard fluorescent from directly above, cool, no fill on his face from the near side.\n"
        + lip() + "\n") + TAIL,
    "name:STAN")

add("S10", 80.16, 84.26, "chorus1", "[L3]",
    "Empty ballroom, night (ROY)", "ROY",
    "He walks toward the lens across the parquet and stops a metre short, hands at his sides, jacket open.",
    "Low angle, 35mm, tracking backward in front of him at his walking pace; the mirror wall on the left doubles him.",
    {"start": 80.16, "end": 84.26},
    HEAD + "\n" + (
        "Interior, night: an empty 1970s ballroom. Parquet floor with a worn patch in the middle, "
        "a wall of mirrors on the left, stacked banquet chairs along the right wall, a chandelier "
        "switched off, one work lamp on a stand in the corner throwing a hard pool of light, a "
        "curtain half drawn across a stage.\n"
        f"{ID} wears {W_ROY}. He walks straight toward the lens across the parquet, jacket open, "
        "arms loose at his sides, and stops a metre short of the lens without changing his "
        "expression or reaching out.\n"
        "Camera: low angle at hip height, 35mm, tracking backward in front of him at his walking "
        "pace, the mirror wall on the left carrying his reflection the whole way.\n"
        "Light: the single work lamp as a hard key from the left, everything else falling to "
        "near black, the mirror doubling the light.\n" + lip() + "\n") + TAIL,
    "name:ROY")

add("S11", 84.26, 88.34, "chorus1", "[L5] / [L6]",
    "Night bus, empty (GUS)", "GUS",
    "He stands in the aisle holding the ceiling rail, sways with the bus, then sits down on the window seat and looks out at the rain.",
    "From the front of the bus looking back down the aisle, 28mm, static, the ceiling strip light at the top of frame.",
    {"start": 84.26, "end": 88.34},
    HEAD + "\n" + (
        "Interior, night: the inside of a moving city bus, empty. Blue patterned seats, a yellow "
        "grab rail, a lit strip along the ceiling, rain on the windows, a bell cord, a ticket "
        "machine with no one at it, the destination blind above the driver's empty seat showing "
        "no readable text.\n"
        f"{ID} wears {W_GUS}. He stands in the aisle holding the ceiling rail with his right hand, "
        "swaying with the movement of the bus, the holdall hanging off his shoulder. He turns, "
        "sits down on the window seat, and looks out at the rain running down the glass.\n"
        "Camera: from the front of the bus looking back down the aisle, 28mm, static, the ceiling "
        "strip light flaring at the top of frame, the aisle receding.\n"
        "Light: the ceiling strip as a top light, sodium street light strobing through the "
        "windows as the bus passes.\n" + lip() + "\n") + TAIL,
    "name:GUS")

add("S12", 88.34, 93.38, "chorus1", "[L7] / [L8]",
    "Stairwell, night (LEE)", "LEE",
    "He crouches at a door on the landing, slides a key through the brass letter slot, and stays crouched with his fingers still on the flap.",
    "Static, from the landing above, 50mm, looking down at him; one bulb on the tiles.",
    {"start": 88.34, "end": 92.60},
    HEAD + "\n" + (
        "Interior, night: a narrow apartment stairwell. Terracotta floor tiles, a painted wood "
        "handrail, one bare bulb per landing, a door painted dark green with a brass letter slot "
        "and a brass number plate with no readable number, a doormat, a bicycle chain looped "
        "round the rail.\n"
        f"{ID} wears {W_LEE}. He crouches at the green door, pushes a single key through the brass "
        "letter slot with his right hand, and stays crouched with his fingers still resting on "
        "the flap. Then he takes his hand away and looks at the door.\n"
        "Camera: static, 50mm, from the landing above looking down at him, the door filling the "
        "left of frame, the stairwell going down in the background.\n"
        "Light: one bulb above the landing, hard falloff down the stairs, a little cold light "
        "from below.\n" + lip() + "\n") + TAIL,
    "name:LEE")

# ---------------------------------------------------------------- chorus 1b
add("S13", 93.38, 102.44, "chorus1",
    "[B1] / [L2] / [L3] / [B4]",
    "Alley behind the function room, rain (JACK)", "JACK",
    "He pulls the fire door shut behind him, stands in the rain and turns his face up to a lit window, then walks away toward the street.",
    "Static wide, 35mm, rain falling between the lens and him, the lit window upper left.",
    {"start": 93.38, "end": 102.44},
    HEAD + "\n" + (
        "Exterior, night: the alley behind a rented function room. Wet asphalt, a brick wall with "
        "a downpipe, a fire escape, one lit window two floors up with a curtain moving, a skip, "
        "rain falling steadily, a sodium lamp at the mouth of the alley.\n"
        f"{ID} wears {W_JACK}. He comes out through the fire door, pulls it shut behind him with "
        "both hands until it clicks, and stands in the rain. He turns his face up to the lit "
        "window, water running off his hair and chin, then walks away from the door toward the "
        "street and out of the light.\n"
        "Camera: static wide, 35mm, at chest height, rain falling through the frame between the "
        "lens and him, the lit window upper left, the alley mouth right.\n"
        "Light: sodium from the street end as a hard side key, the window as a soft top light, "
        "everything else blue-black.\n" + lip() + "\n") + TAIL,
    None)

add("S14", 102.44, 111.64, "chorus1",
    "[L5] / [L6] / [L7] / [L8]",
    "Night bus, moving (GUS)", "GUS",
    "He sits by the window, the street passing behind him; he wipes the condensation off the glass with his sleeve and looks at his own reflection.",
    "Static, 65mm, from the seat across the aisle; rain on the glass, sodium light passing over his face.",
    {"start": 102.44, "end": 111.64},
    HEAD + "\n" + (
        "Interior, night: the inside of a moving city bus. Empty blue seats, rain on the windows, "
        "a lit strip along the ceiling, a stop bell, handrails, the dark street sliding past "
        "outside.\n"
        f"{ID} wears {W_GUS}. He sits by the window with the holdall on the seat beside him. The "
        "street slides past behind his head. He lifts his right sleeve and wipes a patch of "
        "condensation off the glass, then looks at his own reflection in the wet patch. He stays "
        "looking at the glass until the end of the take.\n"
        "Camera: static, 65mm, from the seat across the aisle, his head and shoulder in the left "
        "third, the window filling the frame behind him, rain on the glass in focus over his "
        "reflection.\n"
        "Light: the ceiling strip as a top light, sodium street lamps passing behind him throwing "
        "moving bars of light across his face.\n" + lip() + "\n") + TAIL,
    None)

# ---------------------------------------------------------------- verify tiling
total = round(sum(s["duration"] for s in shots), 2)
covered = round(shots[-1]["end"] - shots[0]["start"], 2)
gaps = []
for a, b in zip(shots, shots[1:]):
    if round(b["start"] - a["end"], 2) != 0:
        gaps.append((a["id"], b["id"], round(b["start"] - a["end"], 2)))

with open(os.path.join(HERE, "shots.json"), "w") as f:
    json.dump(shots, f, indent=2, ensure_ascii=False)

# ---------------------------------------------------------------- SHOTLIST.md
rows = []
for s in shots:
    rows.append("| {id} | {a:.2f}-{b:.2f} | {dur}s | {sec} | {world} | {act} | {cam} |".format(
        id=s["id"], a=s["start"], b=s["end"], dur=s["duration"], sec=s["section"],
        world=s["world"], act=s["action"], cam=s["camera"]))

look_md = []
for name, tok, ward in LOOKS:
    look_md.append(f"- **{name}** (`{tok}`) — {ward}.")

md = f"""# FIFTY WAYS — shot list (first-pass cut, 0.00–111.64 s)

Working title **FIFTY WAYS**. One face, many worlds. Emin is the only person in frame; "she"
is never seen — she is the voice on the phone line and, at the tag, the lens itself.

**Scope of this cut:** 0.00–111.64 s — instrumental intro, verse 1a, verse 1b, the tag line,
chorus 1 first half, chorus 1 second half.
**Dropped for now:** verse 2 (115.50–156.58), chorus 2 (156.58–194.68), outro (194.68–217.34).

**Numbers:** {len(shots)} takes, {int(total)} s requested for {covered} s of timeline
(requested durations are the ceiling of each cut window, so every take has a head and tail to
trim in the edit). No gaps: back-to-back windows, cut points on the line starts at 33.06,
42.70, 52.02, 60.84, 73.94, 93.38, 102.44.

## Tokens

- `{{{{EMIN_IDENTITY}}}}` → later replaced by, e.g. *"Emin, a 47-year-old man, close-cropped dark
  hair greying at the temples, deep-set brown eyes, a straight nose broken once, a two-day
  stubble, a mole under the left jaw"* — never the word "young", age always stated as a number.
- `{{{{EMIN_WARDROBE_<LOOK>}}}}` → the wardrobe line of the look below.

## Looks

{chr(10).join(look_md)}

S00 is the **world plate**: the flat with nobody in it, 4 s, no identity token, no audio. It is
the pipeline test — generate it first, check grain and light, then commit to the rest.

## Takes

| id | time | req | section | world / look | action | camera |
|---|---|---|---|---|---|---|
{chr(10).join(rows)}

## Audio references

Instrumental takes (S00–S03) carry no reference audio. Every sung take passes a 2–15 s excerpt of
the vocal that starts at its first word: 33.06–42.70, 42.70–52.02, 52.02–60.84, 60.84–73.94,
73.94–77.14, 77.14–80.16, 80.16–84.26, 84.26–88.34, 88.34–92.60, 93.38–102.44, 102.44–111.64.
The two long chorus-1b takes (S13, S14) are deliberately slower than the five chorus-1a cuts: the
first pass of the list is the montage, the reprise is where the camera stops.

## Type in post

S00 title card; verses carry single lyric lines in the lower third; chorus 1a carries a name card
on each cut (JACK, STAN, ROY, GUS, LEE); the tag (S07) sets the repeated line large; chorus 1b
carries no type. Nothing is lettered inside the generated frames.

## Pipeline

```mermaid
flowchart LR
  A[Client photos<br/>stills of Emin] --> B[Face sheet<br/>one portrait, daylight, neutral]
  A --> C[Wardrobe plates<br/>6 looks, body only]
  B --> D
  C --> D
  E[Vocal excerpts<br/>2-15 s, one per sung take] --> D
  D[H3 takes<br/>reference mode, 480/768P, 16:9<br/>S00 plate first as test]
  D --> F[ffmpeg edit<br/>trim to cut windows, concat]
  F --> G[Type in code<br/>title, lyric lines, name cards]
  G --> H[Final MP4<br/>111.64 s cut]
```
"""
with open(os.path.join(HERE, "SHOTLIST.md"), "w") as f:
    f.write(md)

print("takes:", len(shots))
print("total requested:", total, "covered:", covered)
print("gaps:", gaps)
print("max prompt chars:", max(len(s["prompt"]) for s in shots))
print("min dur:", min(s["duration"] for s in shots), "max dur:", max(s["duration"] for s in shots))
print("temps ok:", all(4 <= s["duration"] <= 15 for s in shots))
print("audio refs ok:", all(s["audio_ref"] is None or 2 <= s["audio_ref"]["end"] - s["audio_ref"]["start"] <= 15 for s in shots))
