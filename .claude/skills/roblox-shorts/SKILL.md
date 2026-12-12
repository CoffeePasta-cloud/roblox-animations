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

1. Pick the idea and write the story first, following **What makes a short go viral** and **Story style** below. Then create `shorts/<name>/script.json` (format below), starting from `shorts/gneef-test/script.json`. Run `python3 tools/story-check.py shorts/<name>/script.json` and fix what it flags before any voice work.
2. Run `node scripts/make.mjs shorts/<name>`. Output: `shorts/<name>/<name>.mp4`.
   - Add `--seconds 5` to render only the first 5 s.
   - Add `--still 0.5,2,4` to write JPEG stills to `build/` without rendering video. Check them before a full render.
   - Add `--draft` to turn off SSAO and MSAA. Draft is about 3x faster and good for previews. A full-quality render on CPU takes about 1.3 s per frame.
3. Unchanged voice lines are cached in `build/`. Editing only camera or actions re-renders without TTS.

Iterate: render stills, look at them (Read the JPEGs), fix the camera or poses, then render.

## What makes a short go viral (from a study of ~800 Shorts on 17 channels)

The idea matters more than the animation. On the same channels, with the same animation, explainers got about 200K views while stories got 10–36M. One Roblox channel went from about 150K per joke video to 33M after switching to "a world with one strange rule". A great story with okay animation beats perfect animation with a weak story.

**Pick the idea**
- Base the strange rule on something the viewer has **seen, used or lived**: school, a phone, a game, siblings, money, a pet. Use your own rule, not another channel's. Take the recipe, not their dish.
- Skip famous stories people already know: they swipe away.
- **Open a curiosity gap**, a question the viewer needs answered. Ideas that win:
  - something ordinary that causes something huge;
  - someone everyone laughed at who turns out to be right;
  - someone who finds a clever loophole in the rule.
- **Friends test**: say the premise to someone as "Did you know…?" If they answer "Wait, what? How?", make it. If they answer "Oh, okay", try the next idea.
- Timing multiplies a good idea: a holiday, a big game update or launch, a season, or what everyone is talking about this week.

**Write the script (six steps)**
1. **Start with the most surprising thing**: the rule or the shocking image. No intro, no "hi guys". The first second decides if people stay.
2. **Who and what's at stake, in one sentence.**
3. **The problem**: someone doubts it or laughs at it, or the rule makes it impossible. Make it bigger and crazier with every beat.
4. **The twist** nobody sees coming.
5. **The answer comes at the end, as the reward**, not at the start.
6. **Loop it**: the last sentence leads back into the first, so people watch twice without noticing (`story-check` tests this).

Further rules:
- **35–60 seconds.** Cut every sentence that doesn't move the story forward. At 4.1 words per second that's about 130–230 words.
- Don't make two videos in one, like a story followed by a lesson. Let the story do the explaining.
- A good trick: ask a question, give a funny or absurd answer, then the real answer.
- **Mute test**: many people watch with the sound off, so the picture must tell the story by itself. Show the rule on screen in the first second, so people see it before they hear it: the first shot is the rule in action, not an establishing view. Every line's `show` list should put what it talks about on screen (see the view check).
- Before posting, watch it honestly and ask: "If this wasn't my video, would I still watch it?" Then show it to a friend and ask where they got bored.

**Title**: the title should open the gap as well. "The Science Behind Slot Machines" only names a topic. "The Ancient Jar That Warned an Empire" makes people ask "what jar? warned about what?". Keep the "The <Noun>" style, but give the noun a hook, e.g. "The Button That Takes Your Trouble 🔴".

**Make it yours**: keep your own characters, rules, voice and edits from round to round. Channels that post exactly what a tool makes look like everyone else, and YouTube demonetizes channels that all make the same thing. Showing a real person's work behind the channel got one channel its monetization back.

**Upload**
- Stick to one niche and one style, so YouTube learns who to show your videos to. A brand-new channel can warm up for 3–5 days by watching, liking and commenting in its niche like a normal viewer.
- Set the video's language when uploading, and upload the captions file: `tts.py` writes `shorts/<name>/<name>.srt`.
- Render in good quality, not the maximum. Phone versus PC upload doesn't matter. Posting time, posting more often and hashtags matter very little. Quality does.
- Don't send your posted videos to friends for views: if the first viewers aren't the real audience, YouTube shows the video to the wrong people.

**Read the stats**
- **Stayed to watch vs swiped away**: this grades the hook. About 70% is a good start. If it's low, fix the first second.
- **Average percentage viewed**: 100% or more means people rewatched. A tight script and a loop push it up.
- **Retention graph**: where it drops, that sentence is boring. Fix it or cut it.
- Many videos stall around 30K views, where YouTube starts showing them to strangers. Only a strong hook plus people watching to the end gets past that. On a new channel, 200 views doesn't mean the idea is bad. Compare your top 3 and bottom 3 videos on first second, topic, title, length and twist.

## Story style (measured from 3 Gneef shorts: The Lock, Stone Heads, The Deep)

Gneef's own shorts run **2:40–3:00 (650–760 words)**, but default to **35–60 s (about 130–230 words)** as above. Go longer only when every line moves the story. Narrate in the first person. Read at **~4.1 words/sec (~250 WPM)** with only about 0.2 s between sentences and almost no dramatic pauses. Cut to a new shot every **~1.2 s** (most shots are 0.8–1.8 s). That is about one cut per sentence, and two-thirds of cuts land on a sentence start.

Structure:
1. **The world rule (first 1–2 sentences, the hook).** Open with "In this world, …" or "In this town, …" and state one strange rule or system, then "You see, …" to explain it. The first shot shows the rule happening. Example: "In this world, every prisoner lives in a massive tower called The Lock."
2. **Show the rule.** Give 3–5 quick, concrete, funny or creepy details of how people live with it (roosters banned, "quiet drills" at school, grandmas yelling answers at the TV).
3. **The narrator.** "Me? I'm 17." Give the narrator one skill and a **best friend** with a shared secret or trait. **Plant a detail** that pays off later (the robot dog's hidden off-switch, the two of them being able to copy each other's voices).
4. **The inciting event.** "Until one night…" / "Then, out of nowhere…" The narrator is forced into the rule's danger.
5. **Escalation.** Rapid trials or action beats: very short sentences, sound effects as their own sentences ("Click!", "Boom!", "Crunch, crunch, crunch!"), characters' lines quoted inside the narration.
6. **The twist.** The best friend is the betrayer: "Who do you think showed them through the teeth?"
7. **The payoff.** The planted detail beats the betrayer.
8. **The ironic last line**, which mirrors the hook and leads back into it (the loop): "And Theo's room doesn't have an answer." / "Kai can scream all he wants."

Writing rules:
- One sentence per `dialogue` line. Mostly 3–12 words, and fragments are fine ("Shoulders. Chest. Arms like towers.").
- Use plain kid-level words, concrete numbers ("12 million votes", "60 seconds") and present-day details.
- Titles: "The <Noun>" plus one emoji, e.g. "The Lock 🧩", "Three Knocks 🚪", with a hook that opens the gap (see **Title** above).

## script.json

```jsonc
{
  "fps": 30,
  "duration": 5,                  // optional; default = end of last line + "tail" (0.8 s)
  "startDelay": 0.3,              // when the first line starts if it has no "start"
  "pace": { "wps": 4.1, "maxTempo": 1.15 },  // narration speed; speed-up capped at 1.15x (more sounds robotic)
  "pause": 0.2,                   // gap between lines (Gneef: ~0.2 s)
  "captionStyle": "gneef",        // or "bold", or "phrase" (2-4 word chunks with a coloured key word)
  "pitch": { "targetHz": 183 },  // OFF unless set: pitch-shifting sounds robotic. Gneef narrator ~183 Hz
  "lighting": "cinematic",        // default; or "gneef" (night) / "day"; fine-tune with "lightingOverrides"
  "environment": { "ground": "#232846", "sky": ["#07081C", "#24275A"], "fog": true },   // optional, overrides the preset
  "lights": [ { "pos": [-5, 3.2, -4], "color": "#FFB36B", "intensity": 1, "range": 10 } ],  // extra point lights (lamps, neon)
  "characters": {
    "noob": {
      "position": [0, 0, 0], "rotationY": 0,           // studs; faces +Z (toward default camera)
      "colors": { "head": "#F5CD30", "arms": "#F5CD30", "torso": "#0D69AC", "legs": "#A4BD47" }, // optional, noob by default
      "subtitleColor": "#FFFFFF",                        // per-speaker caption color
      "voice": { "exaggeration": 0.65, "cfg_weight": 0.4, "temperature": 0.8, "seed": 7, "ref": "voices/noob.wav" }
    }
  },
  "dialogue": [
    { "char": "noob", "text": "In this world, nobody is allowed to jump.", "focus": "noob" },  // one sentence per line; "focus" = who the shots show
    { "char": "noob", "text": "Click!", "pause": 0.4 }    // "start" optional; else previous end + "pause"
  ],
  "actions": [ { "char": "noob", "anim": "wave", "start": 0.3, "end": 2.2, "fade": 0.2 } ],
  "moves":   [ { "char": "noob", "t": 3, "pos": [0, 0] }, { "char": "noob", "t": 5, "pos": [0, 6], "yaw": 0 } ], // [x, z] waypoints
  // camera: leave out for automatic Gneef-style cuts. Or give "shots" (hard cuts) or "camera" (one continuous eased move):
  "shots":   [ { "start": 0, "type": "close", "focus": "noob", "side": 1, "push": 0.08 } ],
  "camera":  [ { "t": 0, "pos": [3, 4.4, 13], "target": [0, 3, 0], "fov": 40, "shake": 0 } ],
  "props":   [ { "size": [4, 8, 4], "pos": [10, 4, -20], "color": "#C4281C", "rotY": 0 },
              { "size": [10, 0.3, 0.3], "pos": [2, 6, -12], "glow": "#3FD8FF" } ]   // "glow" = emissive neon/lamp part
}
```

- **Voice**: `ref` is an optional 5–10 s reference WAV for voice cloning (path relative to the short's folder). Without it Chatterbox uses its default voice.
- **Pitch**: off by default (the user found shifted voices robotic). With `"pitch"` set, each character's lines are shifted together (rubberband, formants preserved) to `targetHz` (or `voice.pitchHz`). The default voice (exaggeration 0.5, cfg 0.5) already reads ~4.6 words/sec, so it needs no speed-up.
- Raise `exaggeration` (0.7–1.0) and lower `cfg_weight` (0.3) for more dramatic, faster speech. Change `seed` for another take.
- **Animations** (`actions[].anim`): `wave`, `point`, `walk`, `run`, `jump`, `shrug`, `cheer`, `dance`, `think`, `facepalm`, `scared`, `laugh`, `sit`, `fall`. `idle` is always running underneath. Speaking characters get a head bob on each word automatically. Pair `walk` or `run` actions with `moves` over the same time span.
- **Shots** (the default): with no `shots` and no `camera`, cuts are planned automatically from the voice timing. See **Camera language** below for where the numbers come from.
  - A new shot starts on each sentence. A long sentence is split at a word boundary after 2.2 s. No shot is shorter than 0.9 s (`shotMin` / `shotMax`).
  - Each shot aims at the line's `focus` character, or at the speaker if `focus` is not set.
  - Shot types cycle through `close, low, medium, up, close, side, high, low, face, dutch, medium, wide`. Camera moves cycle through `push, pull, push, truck, push, pull, arc, push, rise, push, pull, truck`.
  - Explicit `shots[]` entries take `type`, `focus`, `side` (±1), `move`, `moveAmt`, `moveDir` (±1), `in` (transition), `handheld`, or a custom `pos`/`target`/`endPos`/`endTarget`/`fov`/`endFov`. `push: n` alone still means a push-in of that size.
- **Camera** keyframes: used only if `camera` is given without `shots`. They are eased (cubic in-out). For one character in 9:16, full body is about z = 12–13 from the character and upper body about z = 8–9, with target y ≈ 3–3.5.
- **Units** are Roblox studs. Character height is about 5.1 and the ground is y = 0.

## Camera language (measured from "Every Kid He Takes Home", a 25 s Roblox story short)

Measured frame by frame (60 fps optical flow: zoom, pan and roll between frames, cut detection). The engine does all of this by default; set it per shot or per line only to override.

- **Shot length**: 0.9–2.4 s, median about 1.5 s, one shot per spoken phrase (2–6 words). Calm or sad beats get the longer shots (2.1–2.4 s); the hook and reveals get the short ones.
- **No shot is static.** About 60% push in (image zoom 1.05–1.7x over the shot), 30% pull out (0.55–0.9x), the rest slide sideways about a quarter of the frame width per second. The move is steady, not eased to a stop, with a slight hand-held float (about 0.15° of roll). Engine: `move` = `push` | `pull` | `truck` (sideways, with parallax) | `arc` (orbit, `moveAmt` in degrees, default 14) | `rise` (crane up) | `static`; `moveAmt` defaults 0.25 / 0.22 / 0.2 / 14 / 0.25 / 0.04 (share of the shot distance). `"handheld": 0` (script or shot) turns the float off.
- **Angles**: mostly close. Faces fill a third to half the frame width, low cameras look up at faces (`up`, `low`), plus top-down on someone lying in bed (`top`), a dutch tilt on scary beats, and shots peeking past a door frame or wall edge in the foreground. Establishing wides are rare and short. For a peek, hand-place the shot's `pos` just behind a doorway prop's edge.
- **Transitions** (`in` on a shot, or `"transition"` on a dialogue line for its first shot; `"transitions": false` = hard cuts only):
  - `snap`: the opener. It starts in an extreme close-up of the face and snaps back to the shot in 0.22 s (ease-out). Added to shot 0 automatically (`"opener": false` to skip).
  - `dissolve`: a 0.12 s crossfade, used into a flashback or a tinted "what really happened" scene.
  - `black`: dip to black (0.15 s out, 0.15 s in) when the story changes place or time. Added automatically when the focus jumps more than 60 studs (sets are 110 apart), alternating with `dissolve`.
  - `whip`: a 0.28 s whip pan with motion smear from the last shot's subject to the new one in the same room. Added automatically at most every 5th shot when the focus moves to another character 2.5–30 studs away.
  - `flash`: a white flash; use it for the big reveal or the jump to the ending photos.
  - Mid-transition frames (snap, whip) are skipped by the view check.

## Making a short like the reference ("misdirect" true story, ~25 s)

The reference is a true story told as a dark mystery that flips to wholesome: "This man adopted 10 kids, and not a single one came out alive." It sounds like a horror story until the reveal ("Turns out every kid he brought home was already dying, so he would take them and make them feel loved one last time"), then ends on real photos of the real man.

- **Length**: 25 s, about 105 words at 4.2 words/s, about 17 shots. Third-person narration in short phrases.
- **Beats**: hook that sounds sinister (0–3 s) → creepy details that are literally true (3–16 s: funerals, "last breath in his arms", "kept her in that bed for years, already knowing she'd be next") → an outsider walks in (a reporter, 16 s) → "what she saw left her speechless" → the reveal reframes every earlier line → "one last time" → real photos with a heart.
- Every line must be true **and** read darker than it is. The reveal must explain all of them. `story-check` still applies; the loop can be the first line read again with new meaning.
- **Captions**: `"captionStyle": "phrase"`: 2–4 words at a time, white lowercase, with the key word UPPERCASE in green, cyan, yellow, red or magenta on its own line ("this man / ADOPTED", "came out / ALIVE", "left her / SPEECHLESS"). Mark key words per line with `"emph": ["adopted"]` (optional `"emphColor"`). Without `emph`, each line's last non-filler word is the key word. A key word always ends its phrase, so it reads last.
- **Look**: bright, warm sunlit interiors (`"lighting": "cinematic"`), with the mood carried by tints and weather:
  - `"grades": [{ "start": "L2", "end": "L3", "color": "#FF4A0A", "amount": 0.65, "mode": "multiply", "lift": 0.15 }]` for the deep-orange "not a single one came out alive" flashback (enter it with `dissolve`). A dark blue-grey multiply works for the funeral. `mode` can be `multiply`, `color` or `overlay`; `fade` is the edge fade.
  - `"rain": [{ "start": "L4", "end": "L5", "amount": 1 }]` for the rainy funeral (with `"lighting": "gneef"` or a dark `environment` for that set).
- **Faces carry it**: X eyes on the kid in bed, spiral eyes, a worried face for the man, shocked for the reporter, soft closed-eye smiles at the end. Ask the user for these face PNGs (`assets/faces/`) and map them with `actions[].face`.
- **Sets**: the man's house (front door, hallway, living room, bedroom with a bookshelf), a playground, a graveyard at night, the street with a news van. Build them with the `house()`, `room()`, `street()` helpers, 110 studs apart.
- **Ending photos**: `"images": [{ "file": "/shorts/<name>/photo1.jpg", "start": "L17.end", "end": 25.5, "fit": "cover", "zoom": 1.08 }]` shows full-frame pictures with a white flash on their first frame. Use only photos the user supplies and has the right to use; for a real person, keep the story respectful and true.
- **Audio**: one narrator, calm and a little ominous, ~4.2 words/s, with a soft sad piano bed under it (mix the music yourself after `make.mjs`, about -20 dB under the voice).

## Staging features (see `shorts/the-button/build_script.py` for a full example)

- **Time anchors**: any time (`actions` start/end, `moves.t`, `shots.start`, prop `show`/`keys`/`fall`, button changes) can be a number or an anchor: `"L12"` (line 12 start), `"L12.end"`, `"L12@word"` (that word's start), plus an offset `"L12@Click+0.3"`. Staging then follows the voice. Writing the script.json from a small Python generator keeps big sets readable.
- **Moves**: `pos` is `[x, z]` or `[x, y, z]`; `ease` is `io` (default), `linear`, `in`, `out` or `step` (teleport, for scene changes).
- **Wrist buttons**: `"buttons": true` gives every character a button on the left wrist; per character `"button": { "color": "#E3171B", "changes": [{ "t": "L4@Press", "color": "#6E6E73" }] }` or `false`.
- **Props**: `shape` box/cylinder/sphere, `id`, `show: [t0, t1]`, `keys: [{ t, pos, rotY, ease }]`, `fall: { t, g, spin }` (drops with gravity), `parent: "<id>"` (positioned relative to it), `alpha` (glass), `glow`, `noShadow`, `rotX/rotY/rotZ`.
- **Characters**: `scale` (0.72 for a kid), `bob: false` to skip the talking head bob (use for a narrator who isn't on screen).
- **Per-line shots**: a dialogue line can take `"shot": ["wrist", "establish"]` (types for that line's cuts in order), `"focusList"`, `"shotOpts"` and `"cut": true` (always cut on its first word). `focus` can be a character, a prop id or a point `[x, y, z]`. Shots track a moving focus.
- **Shot types**: wide, medium, close, low, high, side, dutch, plus `wrist` (button insert), `face`, `two` (two-shot), `establish` and `top` (straight down).
- **More animations**: press, showWrist, guard, holdL, holdR, reachDown, flail, sad, angry, brag, swim, sitSlump, shocked.

## Main character, accessories, faces, sets

- **Main character scarf (every video)**: the main character (`"mainCharacter"` in script.json, else the first character) wears `assets/accessories/scarf.glb`, the user's red scarf, by default. It covers the mouth, the "R" faces forward, and it's turned 51° so the long end sits on the noob's left. Accessory textures are opaque unless the accessory sets `alpha: true`; glTF alpha blending made the scarf's inner faces draw over its outer ones. Turn it off with `"accessories": []` on that character.
- **Accessories**: per character, `"accessories": ["scarf", { "file": "/assets/accessories/<hat>.glb", "joint": "neck", "top": 5.6, "offset": [0, 0, 0], "scale": 1, "rotY": 0 }]`. Textured GLB files are supported. The model is centred on the joint, with its top at `top` (y in character studs; the head top is about 5.2). Joints are root (torso), neck (head), lsh, rsh, lhip and rhip. Add reusable ones to `ACCESSORIES` in `src/engine.js`. Use only hats and accessories from the user's Roblox asset uploads, not body or face models.
- **User's Roblox hats/hair** (in `ACCESSORIES`, fitted to the rig): `redCap` (backwards), `shortHair`, `topHat`, `bunHair` (grey), `longHair` (brown), `glasses` and `roundGlasses`. Sources are in `assets/accessories/src/`. Convert a new OBJ+MTL with `python3 tools/obj-to-glb.py in.obj out.glb [--color "#RRGGBB"]` (the texture PNG is embedded if it sits next to the MTL), then add a preset. Roblox models face -Z and ours face +Z, so most need `rotY: Math.PI`. Keep the user's hats at their own size (no `scale`), set about 0.15 studs toward the back of the head. The short hair is turned 180° (rotY π) so its front faces forward. Roblox OBJ exports wind their faces inward, so the converter flips them and back faces are culled; otherwise hats look see-through. Check the fit with front and side stills.
- **Expression faces** (use the PNGs exactly as the user gives them; keep their white parts such as teeth and eye whites): an `actions` entry with `"face": "<name>"` (start/end, anchors allowed) swaps the face decal to `assets/faces/<name>.png` while it is active. If that file is missing, the default smile stays. The user's faces are smug, laugh, happy, evil, nervous, angry, shocked and scared. A script can map other names to them, e.g. `"faces": { "sad": "/assets/faces/nervous.png", "determined": "/assets/faces/angry.png" }`.
- **Side characters** have skin-tone heads and arms (Roblox "Nougat" #CC8E69). Only the noob main character keeps the yellow noob colours.
- **Ground** is a plain colour (no stud texture).
- **Sets at Roblox scale**: a character is 5 studs tall. Use doors of 4x7.5, walls of 12 per floor, windows of about 5x5 with white frames, roads 14 wide with sidewalks, trees 15–18 tall and a school bus of 36x9x9. Build roofs from `"shape": "wedge"` props (a Roblox WedgePart: tall at -z, sloping to +z; use rotY π for the other side). `house()`, `room()`, `street()`, `window()` and `tree()` in `shorts/the-button/build_script.py` are ready-made helpers. Put sets about 110 studs apart.
- **Showing a button**: don't raise the arm for a plain "everyone has a button" beat. The `wrist` shot finds the button wherever the arm is.

## Before a full render: staging check

Run `node scripts/render.mjs shorts/<name> --check`. It samples the whole timeline and lists characters standing in each other or inside props. It must report 0 issues.
- Mark walkable surfaces (roads, sidewalks, porches, room floors) with `"floor": true`. Characters on them are lifted onto the top.
- Mark seats with `"noCollide": true`.
- Z-fighting is handled in the engine: every box/wedge prop grows by a tiny unique amount (2–10 thousandths of a stud), and the camera near plane is 0.3. Still never make a see-through prop (water, glass) whose face sits flush with the ground or another face.
- A lying-down pose (`swim`, head lifted so the face looks forward) sits below the default shot heights. Lower the line's shots with `"shotOpts": {"tweak": {"ty": 1.4, "h": 2.4}}`.

## Before a full render: view check (every frame)

Run `node scripts/render.mjs shorts/<name> --check-view`. It poses every frame (no rendering, about 30 s) and writes `build/view-check.json`, with each frame's issues and each visible character's screen position. Per frame it checks the shot's subject:
- **Character focus**: the whole body is in frame: head, hat top, chin, head sides, torso, arms, legs and feet (`close`/`face` shots need only the head). Nothing may block it except its own body. Exceptions: a prop may hide the legs, water may cover anything, and glow effects (fire, splash) never block. The character's own arm in front of its head does count. The body must be at least 20% of the frame height, measured as on-screen length so top-down views count. Establish shots, and shots that must also hold something big, need 12%. The face doesn't have to show.
- **Fog**: anything past a third of the way into the fog counts as "lost in fog".
- **Mentioned things**: a line's `"show": ["shark", "swimmer"]` lists what it talks about. Each item is required in one of the line's shots, spread over the shots and preferring a shot with a hand-placed `pos`. A required character must pass the same whole-body rules. A required prop needs 7 of 9 sample points in frame (5 of 9 if it is bigger than 10 studs), at least 9% of the frame height or 16% of its width, and at most 3 points blocked. Parts touching it (bus windows, the roof a flame sits on) don't count as blocking. The log prints `[shown] L# id: clear Xs of Ys`, and an item is OK at 0.8 s or 40% of the line.
- **Wrist shots**: the button is in frame, facing the camera, and only its own arm sits in front of it.
- **Any shot**: the camera is not inside a prop.

**Auto framing** runs in `setup` before every render or check. Each shot is scored on 9 sample frames. When one is bad, it tries both sides, other angles, distances and heights (wrist shots: other offsets), then other shot types, and keeps the best. Shots with a fixed `pos`, `establish` and `top` shots are left alone. Turn it off with `"autoFrame": false`. The `--check-view` log lists every shot it changed and any it couldn't fix.

What's left is usually fine: one or two frames at a cut, or wide shots where turning away is the action (kids teleporting off, a fall into water). Fix anything else in the staging:
- Don't make a character face a wall the camera can't get behind, e.g. someone hanging on a cliff should face out.
- A focus can be a point with a yaw, `[x, y, z, yaw]`, which frames two things at once. The yaw is the direction the camera looks from.
- Make what the line talks about the focus (`focusList`), e.g. the shark in "a shark swims at you".
- When the mentioned thing is far from the speaker (a fire on a roof, a bus behind the table, a river 40 studs below a bridge), auto framing can't fit both. Hand-place that shot's camera: `"shotOpts"` can be a list with one entry per shot, e.g. `[{"pos": [...], "endPos": [...], "target": [...], "fov": 54}]`. Put the camera low in front and look up past the characters, with a wider fov (50–60). Don't cut away to the prop alone, because a lone glow box or a slab of bus doesn't read.
- Colour: characters use flat shading (`charFlat`, default 0.55, part emissive) plus a fill light that follows the camera and gets stronger when the character is backlit, so skin keeps the same tone in sun and shadow.

Colour check on a finished video: `python3 tools/color-check.py shorts/<name>/<name>.mp4 shorts/<name>/build/view-check.json shorts/<name>/script.json`. It samples each character's torso and head pixels and lists, per shot, any frames whose hue is off from that character's usual colour. Run `--check-view` first, on the same version of the script as the video.

## Lighting and water (handled by the engine)

- The fill light follows the camera, and grows stronger and warmer when the shot faces into the sun. Character materials have a small self-light floor (`"charGlow"`, default 0.1). Heads don't receive shadows, so a hat never shades its own face. Together these keep skin the same colour in every shot.
- `"water": true` on a box prop turns it into animated water: a wave surface with lighter crests and gloss, and the box below darkened as depth. Characters, and props marked `"wake": true`, floating in it get expanding ripple rings. Build animals and vehicles from parented parts (see the shark in `the-button`): a dark back, a light belly, wedge fins, eyes.

## Rules that are already handled (don't re-implement)

- **Character**: `assets/RobloxRig.fbx` is the user's R6 rig, one unskinned mesh. Babylon has no FBX loader, so it was converted once to `assets/RobloxRig.glb` with `node tools/fbx-to-glb.mjs assets/RobloxRig.fbx assets/RobloxRig.glb`. Re-run that if the FBX changes. At load the mesh is split into head, torso, two arms and two legs.
  - The head keeps the rig's own mesh, with crease-angle smoothed normals.
  - The torso and limbs are rebuilt as rounded boxes at the rig's exact part sizes, so they get smooth, rounded edges instead of flat chamfers.
  - The R6 joints are Neck (0,4,0), Shoulders (±1.5,3.65,0) and Hips (±0.5,2,0).
  - Default colors are the noob BrickColors: Bright yellow, Bright blue, Br. yellowish green.
- **Face**: `assets/face.png` (transparent PNG, the user's smile face) is mapped onto the front of the head. Set `"face": "/shorts/<name>/face.png"` in script.json to use another face.
- **Lighting**: set `"lighting"` to `"cinematic"` (the default, preferred by the user), `"gneef"` or `"day"` in script.json. Tweak any value with `"lightingOverrides": { ... }` (keys are listed in `LIGHTING` in `src/engine.js`).
  - `gneef` was tuned against 254 frames of Gneef's shorts. It matches their mean brightness (about 0.17) and contrast (about 0.19), with about half the frame near black. It is a low-key night look: deep blue-violet ambient light and fog, cool moonlight, a warm practical light pooling on the first character plus a cyan one behind, and a purple rim light. It also adds glowing props (`"glow"`), floating glowing particles, strong bloom, a vignette, grain and a shallow depth of field. Put lamps or neon (`glow` props, `lights`) in the set: Gneef's scenes are lit by these.
  - `cinematic` is modeled on popular Roblox animation channels: a warm golden key light from the side, a cool soft fill from the camera side, a warm rim light from behind, and a warm/teal color grade.
  - It also adds a vignette, light bloom, film grain, and a shallow depth of field that auto-focuses on the camera target.
  - `day` is the plain, bright baseplate look.
  - All presets use soft PCF shadows, SSAO2, MSAA x4 and ACES tone mapping. `--draft` turns off depth of field, SSAO and MSAA.
- The scene uses `scene.useRightHandedSystem = true`, so coordinates match the docs: the character faces +Z.
- **Captions**: one word at a time, always inside the Shorts safe area. A word stays up until the next word starts, or for at most 0.6 s after it ends.
  - `gneef` (default, measured from Gneef's shorts): the word as spoken, not uppercased, in white Montserrat ExtraBold at about 86 px. It has a thin dark outline and a soft shadow, sits at 68% height, and drops trailing punctuation.
  - `bold`: uppercase Montserrat Black, 118 px, thick outline, pop-in, 62% height.
  - Edit `CAPTION_STYLES` in `src/engine.js` to change either style.
- **Adding an animation**: add a function to `ANIMS` in `src/engine.js`. It returns `pose({...})` with radians. Arm and leg `P` values are forward pitch, `R` values are outward roll. `headPitch` > 0 looks down, `lean` > 0 leans forward, `rootY` raises the body.

## Files

- `src/engine.js`: Babylon scene, rig split, rounded parts, face, animations, camera, captions. `renderAt(t)` is deterministic.
- `src/index.html`: page loaded by the renderer (UMD `babylon.js` from node_modules).
- `tools/fbx-to-glb.mjs`: one-time FBX→GLB conversion, the only place three.js is used (dev dependency).
- `scripts/tts.py`: Chatterbox lines and Whisper word alignment. Writes `build/timeline.json` and `build/voice.wav`.
- `scripts/render.mjs`: headless Chromium (SwiftShader) to ffmpeg.
- `scripts/make.mjs`: runs both steps.
