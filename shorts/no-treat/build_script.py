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
words = []
for w in W:
    t = w["w"]
    if t == "-":
        continue
    if t == "z":
        t = "des—"
    t = t.lstrip("-")
    words.append({"w": t, "start": w["s"], "end": max(w["e"], w["s"] + 0.08)})

# speaker turns: (first word time, speaker). "both" = Friend 1 & Friend 2 together.
TURNS = [(0.0, "f1"), (2.6, "f2"), (4.6, "simon"), (5.85, "new"), (7.4, "f1"), (8.8, "new"), (10.1, "f1"),
         (15.5, "new"), (16.1, "f2"), (20.65, "new"), (23.5, "simon"), (23.9, "both"), (24.4, "simon"), (24.8, "both"),
         (25.35, "simon"), (25.7, "both"), (26.5, "simon"), (27.4, "new"), (28.25, "f1"), (31.35, "simon"), (32.6, "f2"),
         (33.3, "simon"), (34.0, "new"), (35.4, "simon"), (35.65, "both"), (36.1, "simon"), (36.5, "both"),
         (36.9, "simon"), (37.35, "both"), (38.05, "simon"), (38.6, "f2"), (41.1, "new"), (44.45, "simon"),
         (44.8, "f1"), (45.8, "f2"), (46.15, "new"), (47.45, "f1"), (48.9, "new"), (51.0, "simon"), (51.35, "both"),
         (51.9, "simon"), (52.15, "both"), (52.65, "simon"), (53.05, "both"), (53.41, "new"), (54.35, "f1"),
         (57.0, "f2"), (57.7, "simon"), (58.9, "f2")]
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


def face(c, f, s, e):
    A.append({"char": c, "face": f, "start": round(s, 2), "end": round(e, 2)})


# everyone talks with their hands while speaking (unless a beat below says otherwise)
special = set()
for ln in lines:
    s, e, txt = ln["start"], ln["end"] + 0.15, ln["text"].lower()
    whos = ["f1", "f2"] if ln["both"] else [ln["char"]]
    if ln["char"] == "simon" and txt.startswith("treat"):
        act("simon", "cheer", s - 0.05, e + 0.1, fade=0.1)
        face("simon", "happy", s - 0.05, e + 0.2)
    elif ln["both"]:
        for c in whos:
            act(c, "headShake", s, e, fade=0.1)
            face(c, "unamused", s, e)
    elif ln["char"] == "simon" and txt.startswith("aw"):
        act("simon", "sad", s, e + 0.5)
        face("simon", "nervous", s, e + 0.5)
    else:
        for c in whos:
            act(c, "talk", s, e)

# key beats
act("new", "shrug", 9.4, 10.1); face("new", "confused", 8.8, 10.1)
act("f1", "hips", 7.4, 8.6, fade=0.1); face("f1", "shocked", 7.4, 8.7)            # "No no no shut up!"
act("f1", "facepalm", 10.1, 11.4); act("f1", "think", 11.4, 13.2)
face("new", "shocked", 15.5, 16.1); face("new", "confused", 20.6, 23.4)
face("new", "shocked", 23.6, 27.4); act("new", "scared", 23.7, 26.4)
face("new", "confused", 27.4, 28.3)
act("simon", "think", 4.6, 5.8); face("simon", "confused", 4.6, 5.8)
act("simon", "think", 31.35, 32.3); face("simon", "confused", 31.35, 32.5)
face("simon", "sleepy", 33.3, 34.0)
act("f2", "point", 32.6, 33.2)
face("new", "unamused", 34.0, 35.4)
face("new", "shocked", 35.5, 38.5)
act("new", "crossArms", 41.1, 44.4); face("new", "smug", 41.1, 44.4)
act("simon", "jump", 44.45, 45.1); face("simon", "happy", 44.45, 45.4)            # "Snack?"
act("f1", "facepalm", 44.8, 45.8); face("f1", "angry", 44.8, 45.9)
act("f2", "facepalm", 45.8, 46.3); face("f2", "angry", 45.6, 46.4)
act("new", "shrug", 46.15, 47.4); face("new", "nervous", 46.15, 47.4)
face("new", "confused", 48.9, 51.0)
act("new", "stomp", 53.41, 54.35, fade=0.1); face("new", "angry", 53.2, 54.6)    # "God damn it!"
face("f1", "smile", 54.35, 57.0); act("f1", "nod", 54.35, 55.0)
act("f2", "nod", 57.0, 57.6)
face("simon", "confused", 57.7, 58.9); act("simon", "think", 57.7, 58.9)
act("f2", "cheer", 58.9, 60.0); face("f2", "evil", 58.9, 60.0)                   # "Party."
act("simon", "dance", 59.2, 60.0); face("simon", "happy", 59.2, 60.0)
# listeners glance at Simon when he speaks: subtle idle is automatic

# ------------------------------------------------------------ shots: auto-planned per line; the punchline gets a hold
dialogue = []
nb = 0
for ln in lines:
    d = {"char": ln["char"], "text": ln["text"], "start": ln["start"], "cut": True}
    if ln["both"]:   # "No treat": alternate between the two friends shaking their heads
        d["focus"] = ["f1", "f2"][nb % 2]
        d["shot"] = ["close"]
        nb += 1
    dialogue.append(d)

props = dining_room(ox=0.0)
for p in props:   # rugs and their borders are walkable: stand on them, not in them
    if "parent" not in p and p["size"][1] < 0.3 and p["pos"][1] - p["size"][1] / 2 < 0.2:
        p["floor"] = True
script = {
    "fps": 30,
    "duration": DUR,
    "captions": True,
    "captionStyle": "bold",
    "captionY": 0.62,
    "lighting": "skit",
    "ease": "quad",
    "shotMin": 0.3,
    "transitions": False,   # hard cuts (the user's ask for this short)
    "mainCharacter": "simon",
    "characters": chars,
    "dialogue": dialogue,
    "actions": A,
    "props": props,
}
json.dump(script, open(os.path.join(HERE, "script.json"), "w"), indent=1)
if not os.path.exists(os.path.join(BUILD, "voice.wav")):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", os.path.join(HERE, "audio.mp3"), "-ar", "48000", "-ac", "1",
                    os.path.join(BUILD, "voice.wav")], check=True)
print(f"{len(lines)} lines, {len(A)} actions; z-fight pairs: {len(zfight_check(props))}")
