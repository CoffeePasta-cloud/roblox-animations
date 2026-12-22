"""No Treat: "Simon can't spell" meme skit, acted to the user's own audio (audio.mp3, 60 s).

Simon = the noob main character (yellow noob + red scarf). Friend 1 and Friend 2 are guys, the Newcomer a girl (female torso),
dressed in the user's own avatar outfits and hair (assets/avatar_src), mixed and matched. Set: the dining room (shorts/dining-room).
Word timings come from Whisper on audio.mp3 (build/whisper.json); this script assigns them to speakers,
writes script.json, build/timeline.json and build/voice.wav (the user's audio), so no TTS runs.

Run: python3 shorts/no-treat/build_script.py   then   scripts/render-parallel.sh shorts/no-treat
"""
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "shorts", "dining-room"))
from zfight import zfight_check  # noqa: E402
from build_script import dining_room  # noqa: E402

BUILD = os.path.join(HERE, "build")
DUR = 60.0

# ------------------------------------------------------------ cast: the user's avatar outfits and hair (assets/avatar_src), mixed and matched
def look(outfit, acc, skin):
    return {"outfit": outfit, "accessories": acc, "colors": {"head": skin, "arms": skin, "legs": skin, "skin": skin}}


CAST = {
    "f1": look("guyOrange", ["guyHair1", "guy2Headphones"], "#EAB892"),   # orange tee, dark fringe, headphones
    "f2": look("guySuit", ["guyHair3", "guy2Shades"], "#CC8E69"),         # black suit, golden spiky hair, shades
    "new": look("girlOutfit1", ["girlHair3"], "#FFCC99"),                 # the newcomer: red teddy hoodie, brown space buns (female torso: automatic)
}

# positions (dining room at x 0: table around (-1, 0.5); the group stands between the table and the camera side)
Y = 0.21   # standing on the rug (its pattern tops out at y 0.205)
POS = {"f1": [-4.0, Y, 7.0], "simon": [-0.9, Y, 6.3], "f2": [2.8, Y, 7.0], "new": [6.2, Y, 5.6]}
CENTER = [0.5, 0, 9.5]
chars = {}
for cid, lk in CAST.items():
    chars[cid] = dict(lk)
chars["simon"] = {"outfit": False, "accessories": ["scarf"], "subtitleColor": "#FFE14D"}
for cid, p in POS.items():
    chars[cid]["position"] = p
    chars[cid]["rotationY"] = round(math.atan2(CENTER[0] - p[0], CENTER[2] - p[2]), 3)
chars["simon"] = {**chars["simon"]}

# ------------------------------------------------------------ words -> lines
W = json.load(open(os.path.join(BUILD, "whisper.json")))
RETIME = {12.18: (11.42, 11.97), 12.54: (12.35, 12.62), 12.82: (12.64, 13.06),   # "Simon... can't spell.": Whisper was late (checked on the waveform)
          15.58: (15.78, 15.96)}                                                    # "What?": Whisper was early
words = []
for w in W:
    if w["s"] in RETIME:
        w["s"], w["e"] = RETIME[w["s"]]
    t = w["w"]
    if t == "-":
        continue
    if t == "z":
        t = "des—"
    if t == "party?":
        t = "party"           # the user's ask: no question mark
    if t.startswith("-") and words and (len(words[-1]["w"].rstrip("?.,!")) == 1 or "-" in words[-1]["w"]):
        words[-1]["w"] += t          # spelled out loud: one caption word, "S-N-A-C-K"
        words[-1]["end"] = max(w["e"], w["s"] + 0.08)
        continue
    words.append({"w": t.lstrip("-"), "start": w["s"], "end": max(w["e"], w["s"] + 0.08)})

# speaker turns: (first word time, speaker). "both" = Friend 1 & Friend 2 together; the last treat / no treat round is Simon vs the Newcomer.
TURNS = [(0.0, "f1"), (2.6, "f2"), (4.6, "simon"), (5.85, "new"), (7.4, "f1"), (8.8, "new"), (10.1, "f1"),
         (15.5, "new"), (16.1, "f2"), (20.65, "new"), (23.5, "simon"), (23.9, "both"), (24.4, "simon"), (24.8, "both"),
         (25.35, "simon"), (25.7, "both"), (26.5, "simon"), (27.4, "new"), (28.25, "f1"), (31.35, "simon"), (32.6, "f2"),
         (33.3, "simon"), (34.0, "new"), (35.4, "simon"), (35.65, "both"), (36.1, "simon"), (36.5, "both"),
         (36.9, "simon"), (37.35, "both"), (38.05, "simon"), (38.6, "f2"), (41.1, "new"), (44.45, "simon"),
         (44.8, "f1"), (45.8, "f2"), (46.15, "new"), (47.45, "f1"), (48.9, "new"), (51.0, "simon"), (51.35, "new"),
         (51.9, "simon"), (52.15, "new"), (52.65, "simon"), (53.05, "new"), (53.41, "simon"), (54.35, "f1"),
         (57.0, "simon"), (57.7, "new"), (58.9, "simon")]
lines = []
for i, (t0, who) in enumerate(TURNS):
    t1 = TURNS[i + 1][0] if i + 1 < len(TURNS) else 99
    ws = [w for w in words if t0 <= w["start"] < t1]
    if not ws:
        print("empty turn", t0, who)
        continue
    lines.append({"char": "f1" if who == "both" else who, "both": who == "both", "text": " ".join(w["w"] for w in ws),
                  "start": ws[0]["start"], "end": ws[-1]["end"], "wav": "voice.wav", "words": ws})
timeline = {"duration": DUR, "lines": [{k: v for k, v in ln.items() if k != "both"} for ln in lines]}
json.dump(timeline, open(os.path.join(BUILD, "timeline.json"), "w"), indent=1)

# ------------------------------------------------------------ acting
A = []


def act(c, anim, s, e, **kw):
    A.append({"char": c, "anim": anim, "start": round(s, 2), "end": round(e, 2), "fade": 0.2, **kw})


def whos(ln):
    return ["f1", "f2"] if ln["both"] else [ln["char"]]


for ln in lines:
    s, e, txt = ln["start"], ln["end"] + 0.15, ln["text"].lower()
    if ln["char"] == "simon" and txt.startswith("treat"):
        act("simon", "cheer", s - 0.05, e + 0.1, fade=0.1)
    elif txt.startswith("no treat"):
        for c in whos(ln):
            act(c, "headShake", s, e, fade=0.1)
    elif ln["char"] == "simon" and txt.startswith("aw"):
        act("simon", "sad", s, e + 0.5)
    else:
        for c in whos(ln):
            act(c, "talk", s, e)

act("new", "shrug", 9.4, 10.1)
act("new", "crossArms", 13.15, 15.7)                     # weirded out after "Simon can't spell"
act("f1", "hips", 7.4, 8.6, fade=0.1)                     # "No no no shut up!"
act("f1", "facepalm", 10.1, 11.4); act("f1", "think", 11.4, 13.2)
act("new", "scared", 23.7, 26.4)
act("simon", "think", 4.6, 5.8)
act("simon", "think", 31.35, 32.3)
act("f2", "point", 32.6, 33.2)
act("new", "crossArms", 41.1, 44.4)
act("simon", "jump", 44.45, 45.1)                         # "Snack?"
act("f1", "facepalm", 44.8, 45.8)
act("f2", "facepalm", 45.8, 46.3)
act("new", "shrug", 46.15, 47.4)
act("simon", "stomp", 53.41, 54.35, fade=0.1)              # Simon: "God damn it!"
act("f1", "nod", 54.35, 55.0)
act("simon", "cheer", 57.0, 57.7, fade=0.1)                # Simon: "Yeah!"
act("new", "think", 57.7, 58.9)                            # Newcomer: "What does N-A-P spell?"
act("simon", "dance", 58.9, 60.0)                          # Simon: "Party."

# ------------------------------------------------------------ faces: eyes and mouth mixed per emotion; an open mouth while talking
# emotion: (eyes from, closed mouth from, open mouth from, open-mouth scale)  -- names in assets/faces (excited, disappointed and
# frustrated are the user's drawings for Simon)
M = os.path.join(ROOT, "assets", "faces", "mouths")   # the user's extra mouths
DOME, CURVE, WAVY, GRIN = (os.path.join(M, n + ".png") for n in ("dome_open", "curve", "wavy", "grin_open"))
# emotion: (eyes from, shut mouth from, [open mouths (from, scale)] -- cycled line by line for variety)
EMO = {   # dot eyes only (no anime / realistic eyes); the user's own excited / disappointed / frustrated faces for Simon
    "default": ("face", "flat", [("excited", 0.7), (DOME, 1.0), (GRIN, 1.0)]),
    "excited": ("excited", "excited", [("excited", 1.0)]),
    "disappointed": ("disappointed", "disappointed", [("disappointed", 1.0)]),
    "frustrated": ("frustrated", "angry", [("shocked", 1.0), (DOME, 1.2)]),
    "confused": ("nervous", WAVY, [("scared", 0.8), (DOME, 1.0)]),
    "unamused": ("face", "flat", [("ooh", 1.0), (DOME, 0.9)]),
    "shocked": ("ooh", "ooh", [("shocked", 1.0), (DOME, 1.2)]),
    "weirded": ("scared", WAVY, [("scared", 0.8)]),
    "angry": ("angry", "angry", [("shocked", 0.9), (DOME, 1.1)]),
    "smug": ("smug", CURVE, [(GRIN, 1.0)]),
    "happy": ("happy", "happy", [("laugh", 0.8), (GRIN, 1.1)]),
    "nervous": ("nervous", WAVY, [("scared", 0.8), (DOME, 1.0)]),
    "cat": ("cat", "cat", [("cat", 1.0)]),
    "stunned": ("ooh", "ooh", [("shocked", 1.0), (DOME, 1.2)]),   # dot eyes, small "o" mouth
}
NO_EYES = {"f2"}   # wears shades: mouth only
FEELS = {c: [] for c in chars}


def feel(c, emo, s, e):
    FEELS[c].append((s, e, emo))


for ln in lines:
    txt = ln["text"].lower()
    if ln["char"] == "simon" and txt.startswith("treat"):
        feel("simon", "excited", ln["start"] - 0.05, ln["end"] + 0.25)
    elif ln["char"] == "simon" and txt.startswith("aw"):
        feel("simon", "disappointed", ln["start"], ln["end"] + 0.8)
    elif txt.startswith("no treat"):
        for c in whos(ln):
            feel(c, "angry" if c == "new" else "unamused", ln["start"] - 0.05, ln["end"] + 0.2)
feel("simon", "cat", 13.1, 15.78)                            # the silence after "Simon can't spell"
feel("simon", "confused", 4.6, 5.9); feel("simon", "confused", 31.35, 32.5); feel("simon", "disappointed", 33.3, 34.0)
feel("simon", "excited", 44.45, 45.4)                        # "Snack?"
feel("simon", "frustrated", 53.3, 54.6)                      # "God damn it!"
feel("simon", "happy", 57.0, 57.7); feel("simon", "happy", 58.9, 60.0)
feel("new", "confused", 8.8, 10.1); feel("new", "weirded", 13.1, 15.78); feel("new", "shocked", 15.78, 16.1); feel("new", "confused", 20.6, 23.4)
feel("new", "shocked", 23.6, 27.4); feel("new", "confused", 27.4, 28.3); feel("new", "unamused", 34.0, 35.4)
feel("new", "shocked", 35.5, 38.5); feel("new", "smug", 41.1, 44.4); feel("new", "nervous", 46.15, 47.4)
feel("new", "confused", 48.9, 51.0); feel("new", "confused", 57.7, 58.9)
feel("f1", "shocked", 7.4, 8.7); feel("f1", "angry", 44.8, 45.9); feel("f1", "smug", 28.2, 31.4)    # "We told you..." (smug eyes); "Okay, he's gettin' fussy..." = normal eyes
feel("f2", "angry", 45.6, 46.4)

FDIR = os.path.join(HERE, "faces")
os.makedirs(FDIR, exist_ok=True)
FACE_URLS = {}


def face_name(c, emo, k):
    """k: None = mouth shut, else the index of the line being spoken (picks the open mouth)."""
    eyes, shut, opens = EMO[emo]
    src, sc = (shut, 1.0) if k is None else opens[k % len(opens)]
    tag = "shut" if k is None else os.path.basename(src).replace(".png", "") + (f"{sc:g}" if sc != 1 else "")
    name = f"nt_{'noeyes_' if c in NO_EYES else ''}{emo}_{tag}"
    if name not in FACE_URLS:
        out = os.path.join(FDIR, name + ".png")
        args = ["mix", out, "none" if c in NO_EYES else eyes, src] + (["--mouth-scale", str(sc)] if sc != 1 else [])
        subprocess.run([sys.executable, os.path.join(ROOT, "tools", "face-mix.py")] + args, check=True)
        FACE_URLS[name] = f"/shorts/no-treat/faces/{name}.png"
    return name


for c in chars:
    talks = [(ln["start"], ln["end"] + 0.1) for ln in lines if c in whos(ln)]
    cuts = sorted({0.0, DUR} | {t for s, e, _ in FEELS[c] for t in (s, e)} | {t for s, e in talks for t in (s, e)})
    segs = []
    for t0, t1 in zip(cuts, cuts[1:]):
        if t1 - t0 < 1e-3:
            continue
        m = (t0 + t1) / 2
        emo = next((x for s, e, x in reversed(FEELS[c]) if s <= m < e), "default")
        k = next((i for i, (s, e) in enumerate(talks) if s <= m < e), None)
        if c == "new" and k is None and emo != "weirded":
            emo = "stunned"   # the newcomer, silent: stunned
        nm = face_name(c, emo, k)
        if segs and segs[-1][2] == nm:
            segs[-1][1] = t1
        else:
            segs.append([t0, t1, nm])
    for t0, t1, nm in segs:
        A.append({"char": c, "face": nm, "start": round(t0, 3), "end": round(t1, 3)})
chars["simon"]["faceY"] = 0.1   # lift the face so the mouth clears the scarf

# ------------------------------------------------------------ shots: auto-planned per line; the punchline gets a hold
dialogue = []
nb = 0
for ln in lines:
    d = {"char": ln["char"], "text": ln["text"], "start": ln["start"], "cut": True}
    if ln["char"] == "new" and ln["text"].lower().startswith("no treat"):
        d["focus"] = "new"
        d["shot"] = ["close"]
    if ln["both"]:   # "No treat": alternate between the two friends shaking their heads
        d["focus"] = ["f1", "f2"][nb % 2]
        d["shot"] = ["close"]
        nb += 1
    dialogue.append(d)

# camera shake with motion blur: a little on the newcomer's "No treat!", stronger on Simon's "God damn it!"
SHAKES = []
for i, ln in enumerate(lines):
    txt, nxt = ln["text"].lower(), lines[i + 1]["start"] if i + 1 < len(lines) else DUR
    if ln["char"] == "new" and txt.startswith("no treat"):
        SHAKES.append({"t": ln["start"], "amp": 0.014, "len": round(min(0.6, nxt - ln["start"]), 3), "freq": 9, "blur": True})
    elif txt.startswith("god damn"):
        SHAKES.append({"t": ln["start"], "amp": 0.026, "len": round(nxt - ln["start"], 3), "freq": 10, "blur": True})

props = dining_room(ox=0.0)
for p in props:   # rugs and their borders are walkable: stand on them, not in them
    if "parent" not in p and p["size"][1] < 0.3 and p["pos"][1] - p["size"][1] / 2 < 0.2:
        p["floor"] = True
script = {
    "fps": 60,
    "duration": DUR,
    "captions": True,
    "captionStyle": "bold",
    "captionY": 0.62,
    "lighting": "skit",
    "ease": "quad",
    "shotMin": 0.3,
    "cutMin": 0.2,          # treat / no treat volleys: cut to every speaker
    "transitions": False,   # hard cuts (the user's ask for this short)
    "shotCycle": ["medium", "close", "medium", "wide", "close", "face", "medium", "close"],   # the speaker centred: no two-shots
    # the silence after "Simon can't spell": half on Simon (cat face), half on the newcomer (weirded out)
    "inserts": [{"start": 13.1, "end": 14.45, "focus": "simon", "type": "close"},
                {"start": 14.45, "end": 15.78, "focus": "new", "type": "close"}],
    "shakes": SHAKES,
    "mainCharacter": "simon",
    "characters": chars,
    "dialogue": dialogue,
    "actions": A,
    "faces": FACE_URLS,
    "props": props,
}
json.dump(script, open(os.path.join(HERE, "script.json"), "w"), indent=1)
if not os.path.exists(os.path.join(BUILD, "voice.wav")):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", os.path.join(HERE, "audio.mp3"), "-ar", "48000", "-ac", "1",
                    os.path.join(BUILD, "voice.wav")], check=True)
print(f"{len(lines)} lines, {len(A)} actions; z-fight pairs: {len(zfight_check(props))}")
