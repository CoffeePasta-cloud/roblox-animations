"""Night call: the noob sleeps in his dark room, then his phone rings next to the pillow.
python3 shorts/night-call/build_script.py  -> script.json + build/timeline.json + build/voice.wav (ringtone)"""
import json, math, os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
FPS, DUR = 30, 8.6
RING = 4.6            # cut to the phone; it starts ringing here
BURSTS = [(RING + 0.05, RING + 1.15), (RING + 1.65, RING + 2.75), (RING + 3.25, DUR)]  # buzz on / off pattern

props = []
def P(**k): props.append(k); return k

# --- room: 16 x 16, ceiling at 10, everything dark ---
WALL = "#2B2F4A"
P(size=[16.4, 0.2, 16.8], pos=[0, -0.1, 3.8], color="#3A2C28", noShadow=True)                       # wood floor
P(size=[16.4, 10, 0.4], pos=[0, 5, -4.6], color=WALL, noShadow=True)                                  # back wall (headboard)
P(size=[0.4, 10, 16.8], pos=[-8.2, 5, 3.8], color=WALL, noShadow=True)                                # left wall
P(size=[0.4, 3.0, 16.8], pos=[8.2, 1.5, 3.8], color=WALL, noShadow=True)                              # right wall, under window
P(size=[0.4, 2.6, 16.8], pos=[8.2, 8.7, 3.8], color=WALL, noShadow=True)                              # right wall, over window
P(size=[0.4, 4.4, 4.6], pos=[8.2, 5.2, -2.3], color=WALL, noShadow=True)                              # right wall, left of window
P(size=[0.4, 4.4, 7.4], pos=[8.2, 5.2, 8.5], color=WALL, noShadow=True)                               # right wall, right of window
P(size=[16.4, 10, 0.4], pos=[0, 5, 12.2], color=WALL, noShadow=True)                                  # front wall (behind camera)
P(size=[16.4, 0.3, 16.8], pos=[0, 10.15, 3.8], color="#1C1F33", flat=True, noShadow=True)             # ceiling
P(size=[0.12, 4.4, 4.8], pos=[8.45, 5.2, 2.4], glow="#2E4C9E", noShadow=True)                         # night sky in the window
P(size=[0.2, 0.25, 5.0], pos=[8.0, 3.05, 2.4], color="#C8CCD8", noShadow=True)                        # window frame
P(size=[0.2, 0.25, 5.0], pos=[8.0, 7.35, 2.4], color="#C8CCD8", noShadow=True)
P(size=[0.2, 4.4, 0.25], pos=[8.0, 5.2, 2.4], color="#C8CCD8", noShadow=True)
P(size=[0.2, 4.6, 0.3], pos=[8.0, 5.2, -0.1], color="#C8CCD8", noShadow=True)
P(size=[0.2, 4.6, 0.3], pos=[8.0, 5.2, 4.9], color="#C8CCD8", noShadow=True)
P(size=[0.3, 6.2, 1.4], pos=[7.75, 5.4, -0.8], color="#3B4A7A", noShadow=True)                        # curtains
P(size=[0.3, 6.2, 1.4], pos=[7.75, 5.4, 5.6], color="#3B4A7A", noShadow=True)
P(size=[1.2, 0.18, 1.2], pos=[0, 9.92, 3.5], color="#4A4D5E", noShadow=True)                          # ceiling lamp (off)

# --- bed: headboard at the back wall, mattress top at y = 2 ---
P(size=[5.0, 1.1, 8.4], pos=[0, 0.85, 0.2], color="#5A3A24")                                          # frame
P(size=[4.8, 0.62, 8.2], pos=[0, 1.69, 0.2], color="#D9DCE6", noCollide=True)                         # mattress
P(size=[5.3, 4.0, 0.4], pos=[0, 2.0, -4.15], color="#6B452B")                                         # headboard
P(size=[5.3, 2.4, 0.4], pos=[0, 1.2, 4.55], color="#6B452B")                                          # footboard
P(size=[3.0, 0.4, 1.75], pos=[0, 2.16, -1.12], color="#EEF0F6", noCollide=True)                       # pillow
P(size=[5.1, 1.3, 2.5], pos=[0, 2.5, 3.1], color="#3E63B8", noCollide=True)                          # blanket over the legs
P(size=[5.12, 0.25, 0.5], pos=[0, 3.08, 1.95], color="#E8E8F0", noCollide=True)                       # blanket fold
for x, z in [(-2.3, -3.8), (2.3, -3.8), (-2.3, 4.2), (2.3, 4.2)]:
    P(size=[0.4, 0.4, 0.4], pos=[x, 0.2, z], color="#4A2F1E")                                         # bed feet

# --- nightstand + off lamp, rug, a shelf ---
P(size=[1.9, 2.3, 1.9], pos=[3.9, 1.15, -3.3], color="#5A3A24")
P(size=[1.5, 0.08, 0.1], pos=[3.9, 1.6, -2.32], color="#8B6A4A", noShadow=True)                       # drawer handle line
P(shape="cylinder", size=[0.5, 1.2, 0.5], pos=[3.9, 2.9, -3.5], color="#6E6E7A")
P(shape="cylinder", size=[1.2, 0.9, 1.2], pos=[3.9, 3.9, -3.5], color="#BFB8A8")
P(size=[7.0, 0.06, 4.0], pos=[0, 0.03, 7.0], color="#5E2F49", noShadow=True)                          # rug
P(size=[4.0, 0.25, 1.0], pos=[-5.0, 6.5, -4.0], color="#5A3A24")                                      # shelf
P(size=[0.7, 1.0, 0.6], pos=[-6.0, 7.13, -4.0], color="#B03A2E")
P(size=[0.5, 0.8, 0.6], pos=[-5.2, 7.03, -4.0], color="#2F7A4A")
P(size=[1.4, 1.2, 0.2], pos=[-5.0, 4.4, -4.35], color="#8C7A5A", noShadow=True)                       # poster

# --- the phone, lying flat on the bed next to the pillow ---
PX, PY, PZ = 2.25, 2.05, -1.6
keys = []
t = RING
while t < DUR:
    on = any(a <= t < b for a, b in BURSTS)
    k = round(t * FPS)
    j = (1 if k % 2 else -1) if on else 0
    keys.append({"t": round(t, 4), "pos": [PX + 0.035 * j, PY, PZ + 0.02 * j], "rotY": 0.35 + 0.07 * j, "ease": "linear"})
    t += 1 / FPS
P(id="phone", size=[0.78, 0.09, 1.5], pos=[PX, PY, PZ], rotY=0.35, color="#15161C", keys=keys, noCollide=True)
P(id="screenOff", parent="phone", size=[0.66, 0.02, 1.32], pos=[0, 0.05, 0], color="#050507", show=[0, RING], noShadow=True)
P(id="screen", parent="phone", size=[0.66, 0.02, 1.32], pos=[0, 0.05, 0], glow="#1C48A8", show=[RING, DUR], noShadow=True)
P(parent="phone", shape="cylinder", size=[0.3, 0.02, 0.3], pos=[0, 0.065, -0.32], glow="#9FB4E8", show=[RING, DUR], noShadow=True)     # caller photo
P(parent="phone", size=[0.4, 0.02, 0.06], pos=[0, 0.065, -0.08], glow="#B8C6EE", show=[RING, DUR], noShadow=True)                    # caller name bar
P(parent="phone", shape="cylinder", size=[0.2, 0.02, 0.2], pos=[-0.17, 0.065, 0.42], glow="#1FA851", show=[RING, DUR], noShadow=True) # answer
P(parent="phone", shape="cylinder", size=[0.2, 0.02, 0.2], pos=[0.17, 0.065, 0.42], glow="#D02A2A", show=[RING, DUR], noShadow=True)  # decline
for a, b in BURSTS:  # the screen flashes brighter on each buzz
    P(parent="phone", size=[0.7, 0.012, 1.36], pos=[0, 0.042, 0], glow="#3A74D8", show=[a, min(b, a + 0.5)], noShadow=True)

script = {
    "fps": FPS, "duration": DUR, "captions": False, "lighting": "gneef",
    "transitions": False, "transitionBlur": {"win": 0.15, "samples": 10, "shutter": 0.018}, "charFlat": 0.2, "charGlow": 0.03, "autoFrame": False,
    "lightingOverrides": {
        "fog": [40, 120], "particles": {"count": 25, "color": "#8FA6FF", "area": [14, 8, 14], "size": 0.04},
        "key": 0.6, "keyColor": "#7F95FF", "keyDir": [-1, -0.75, -0.25],
        "practical": [{"offset": [5.5, 5.5, 2.4], "color": "#5C78FF", "intensity": 0.55, "range": 14},
                      {"offset": [2.5, 3.5, -1.5], "color": "#2A3A70", "intensity": 0.2, "range": 4}],
        "dof": {"fStop": 2.4, "focalLength": 50},
    },
    "characters": {"noob": {"position": [0, 2.0, 1.0], "rotationY": 0, "outfit": False, "accessories": [], "bob": False}},
    "dialogue": [],
    "actions": [
        {"char": "noob", "anim": "sleep", "start": -1, "end": RING + 1.9, "fade": 0.0},
        {"char": "noob", "face": "sleepy", "start": -1, "end": DUR + 1},
        {"char": "noob", "anim": "sleepStir", "start": RING + 1.9, "end": DUR, "fade": 0.4},
    ],
    "lights": [],
    "props": props,
    "shots": [
        # shot 1: slow push-in on the sleeping noob, from the foot of the bed, looking down the bed to his face
        {"start": 0, "type": "medium", "focus": "noob",
         "pos": [3.6, 7.2, 9.5], "target": [0, 2.6, -0.2], "fov": 58,
         "endPos": [1.2, 4.7, 2.1], "endTarget": [0, 2.6, -0.75], "endFov": 48,
         "move": "static", "moveEase": "linear", "orbit": 10, "orbitEase": "linear", "intro": {"back": 1.4, "up": 0.3, "dur": 1.1}},
        # shot 2: low on the mattress next to the phone, the noob's head behind it out of focus
        {"start": RING, "type": "close", "focus": "phone", "in": "down", "move": "static", "follow": False,
         "pos": [4.0, 4.4, -3.6], "target": [1.55, 2.2, -1.05], "fov": 50,
         "endPos": [3.9, 4.35, -3.5], "endTarget": [1.55, 2.2, -1.05], "endFov": 47},
    ],
}
json.dump(script, open(os.path.join(HERE, "script.json"), "w"), indent=1)

# timeline (no voice) + ringtone audio: room tone, then a two-tone ring + buzz on each burst
b = os.path.join(HERE, "build"); os.makedirs(b, exist_ok=True)
json.dump({"duration": DUR, "lines": [], "beats": []}, open(os.path.join(b, "timeline.json"), "w"))
ring = "+".join(f"between(t,{a:.3f},{bb:.3f})" for a, bb in BURSTS)
expr = (f"0.004*(random(0)-0.5)"
        f"+({ring})*(0.22*sin(2*PI*1320*t)*gt(sin(2*PI*16*t),0)+0.14*sin(2*PI*1760*t)*gt(sin(2*PI*16*t),0)"
        f"+0.10*sin(2*PI*150*t)*(0.5+0.5*sin(2*PI*30*t)))")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                f"aevalsrc='{expr}':s=48000:d={DUR}", "-af", "lowpass=f=6000", os.path.join(b, "voice.wav")], check=True)
print("ok", len(props), "props")
