---
name: roblox-shorts
description: Make 3D Roblox-style animated YouTube Shorts (1080x1920) with R6 noob characters, Chatterbox TTS voices and one-word-at-a-time captions, rendered with Babylon.js. Use when the user asks for a Roblox animation, Roblox short, noob story/skit video, or to add scenes/dialogue to one.
---

# Roblox Shorts

Pipeline: `script.json` → Chatterbox voice per line + Whisper word timings → Babylon.js render in headless Chromium (SwiftShader WebGL2) → `ffmpeg` MP4 (H.264 + AAC, 1080x1920, 30 fps).

## Setup (once per machine)

```bash
bash scripts/setup.sh        # npm deps + .venv (Python 3.11, chatterbox-tts, faster-whisper)
```
Needs `ffmpeg`, Node 18+, Playwright Chromium. Chatterbox runs on CPU (~45 s per line) or CUDA if present. Model weights come from huggingface.co.

## Make a short

1. Create `shorts/<name>/script.json` (format below). Start from `shorts/test/script.json`.
2. Run `node scripts/make.mjs shorts/<name>`. Output: `shorts/<name>/<name>.mp4`.
   - Add `--seconds 5` to render only the first 5 s.
   - Add `--still 0.5,2,4` to write JPEG stills to `build/` without rendering video. Check them before a full render.
   - Add `--draft` to turn off SSAO and MSAA. Draft is about 3x faster and good for previews. A full-quality render on CPU takes about 1.3 s per frame.
3. Unchanged voice lines are cached in `build/`. Editing only camera or actions re-renders without TTS.

Iterate: render stills, look at them (Read the JPEGs), fix the camera or poses, then render.

## script.json

```jsonc
{
  "fps": 30,
  "duration": 5,                  // optional; default = end of last line + "tail" (0.8 s)
  "startDelay": 0.3,              // when the first line starts if it has no "start"
  "lighting": "cinematic",        // or "day"; fine-tune with "lightingOverrides"
  "environment": { "ground": "#4E8F35", "sky": ["#6FA0D8", "#FBE1BC"], "fog": true },   // optional, overrides the preset
  "characters": {
    "noob": {
      "position": [0, 0, 0], "rotationY": 0,           // studs; faces +Z (toward default camera)
      "colors": { "head": "#F5CD30", "arms": "#F5CD30", "torso": "#0D69AC", "legs": "#A4BD47" }, // optional, noob by default
      "subtitleColor": "#FFFFFF",                        // per-speaker caption color
      "voice": { "exaggeration": 0.65, "cfg_weight": 0.4, "temperature": 0.8, "seed": 7, "ref": "voices/noob.wav" }
    }
  },
  "dialogue": [
    { "char": "noob", "text": "Hey guys!", "start": 0.4 },   // "start" optional; else previous end + "pause" (0.25)
    { "char": "noob", "text": "Watch this.", "pause": 0.5 }
  ],
  "actions": [ { "char": "noob", "anim": "wave", "start": 0.3, "end": 2.2, "fade": 0.2 } ],
  "moves":   [ { "char": "noob", "t": 3, "pos": [0, 0] }, { "char": "noob", "t": 5, "pos": [0, 6], "yaw": 0 } ], // [x, z] waypoints
  "camera":  [ { "t": 0, "pos": [3, 4.4, 13], "target": [0, 3, 0], "fov": 40, "shake": 0 } ],
  "props":   [ { "size": [4, 8, 4], "pos": [10, 4, -20], "color": "#C4281C", "rotY": 0 } ]
}
```

- **Voice**: `ref` is an optional 5–10 s reference WAV for voice cloning (path relative to the short's folder). Without it Chatterbox uses its default voice. Raise `exaggeration` (0.7–1.0) and lower `cfg_weight` (0.3) for more dramatic, faster speech. Change `seed` for another take.
- **Animations** (`actions[].anim`): `wave`, `point`, `walk`, `run`, `jump`, `shrug`, `cheer`, `dance`, `think`, `facepalm`, `scared`, `laugh`, `sit`, `fall`. `idle` is always running underneath. Speaking characters get a head bob on each word automatically. Pair `walk` or `run` actions with `moves` over the same time span.
- **Camera** keyframes are eased (cubic in-out). For one character in 9:16, full body is about z = 12–13 from the character and upper body about z = 8–9, with target y ≈ 3–3.5.
- **Units** are Roblox studs. Character height is about 5.1 and the ground is y = 0.

## Rules that are already handled (don't re-implement)

- **Character**: `assets/RobloxRig.fbx` is the user's R6 rig, one unskinned mesh. Babylon has no FBX loader, so it was converted once to `assets/RobloxRig.glb` with `node tools/fbx-to-glb.mjs assets/RobloxRig.fbx assets/RobloxRig.glb`. Re-run that if the FBX changes. At load the mesh is split into head, torso, two arms and two legs.
  - The head keeps the rig's own mesh, with crease-angle smoothed normals.
  - The torso and limbs are rebuilt as rounded boxes at the rig's exact part sizes, so they get smooth, rounded edges instead of flat chamfers.
  - The R6 joints are Neck (0,4,0), Shoulders (±1.5,3.65,0) and Hips (±0.5,2,0).
  - Default colors are the noob BrickColors: Bright yellow, Bright blue, Br. yellowish green.
- **Face**: `assets/face.png` (transparent PNG, the user's smile face) is mapped onto the front of the head. Set `"face": "/shorts/<name>/face.png"` in script.json to use another face.
- **Lighting**: set `"lighting": "cinematic"` (the default) or `"day"` in script.json. Tweak any value with `"lightingOverrides": { ... }` (keys are listed in `LIGHTING` in `src/engine.js`).
  - `cinematic` is modeled on popular Roblox animation channels: a warm golden key light from the side, a cool soft fill from the camera side, a warm rim light from behind, and a warm/teal color grade.
  - It also adds a vignette, light bloom, film grain, and a shallow depth of field that auto-focuses on the camera target.
  - `day` is the plain, bright baseplate look.
  - Both use soft PCF shadows, SSAO2, MSAA x4 and ACES tone mapping. `--draft` turns off depth of field, SSAO and MSAA.
- The scene uses `scene.useRightHandedSystem = true`, so coordinates match the docs: the character faces +Z.
- **Captions**: one word at a time, in Montserrat Black, uppercase, white with a thick black outline and drop shadow, with a pop-in scale. They sit centered at 62% height, with max width 820 px, so they stay inside the Shorts safe area (clear of the top bar, the bottom title/channel overlay and the right-side buttons). Trailing `.,;:` is dropped. A word stays up until the next word starts, or for at most 0.6 s after it ends. To change the style, edit `SUB` and `drawSubtitle` in `src/engine.js`.
- **Adding an animation**: add a function to `ANIMS` in `src/engine.js`. It returns `pose({...})` with radians. Arm and leg `P` values are forward pitch, `R` values are outward roll. `headPitch` > 0 looks down, `lean` > 0 leans forward, `rootY` raises the body.

## Files

- `src/engine.js`: Babylon scene, rig split, rounded parts, face, animations, camera, captions. `renderAt(t)` is deterministic.
- `src/index.html`: page loaded by the renderer (UMD `babylon.js` from node_modules).
- `tools/fbx-to-glb.mjs`: one-time FBX→GLB conversion, the only place three.js is used (dev dependency).
- `scripts/tts.py`: Chatterbox lines and Whisper word alignment. Writes `build/timeline.json` and `build/voice.wav`.
- `scripts/render.mjs`: headless Chromium (SwiftShader) to ffmpeg.
- `scripts/make.mjs`: runs both steps.
