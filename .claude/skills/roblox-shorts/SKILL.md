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

## Ask first (every new short)

Before writing the story, ask the user a few short questions with the AskUserQuestion tool (1-4 questions, 2-4 options each, your recommended option first and marked "(Recommended)"). Ask only about things the request leaves open and that change the video. Don't ask about things the request already settles or that have a house default (lighting `cinematic`, `gneef` captions, the scarf on the main character, length). Good candidates:
- **Story direction**: two or three one-line premises or twists for the idea (e.g. "the narrator gets shelved and finds a party inside the books" vs "Benny turns out to be the Librarian's son").
- **Tone**: funny, creepy, or heartwarming.
- **Ending**: happy, twist-dark, or open loop.
- **Cast**: names, how many characters, a sibling or best friend, who the narrator is.
- **Length** only if the request hints at a very short or very long video.
- **Voice**: Chatterbox default, or a reference WAV if the user has one.

Write the story from the answers. If the user says "just make it" or the request is very detailed, skip the questions and say which defaults you picked.

## Make a short

1. Ask the questions above, then pick the idea and write the story, following **What makes a short go viral** and **Story style** below. Then create `shorts/<name>/script.json` (format below), starting from `shorts/gneef-test/script.json`. Run `python3 tools/story-check.py shorts/<name>/script.json` and fix what it flags before any voice work.
2. Run `node scripts/make.mjs shorts/<name>`. Output: `shorts/<name>/<name>.mp4`.
   - Add `--seconds 5` to render only the first 5 s.
   - Add `--still 0.5,2,4` to write JPEG stills to `build/` without rendering video. Check them before a full render.
   - Add `--draft` to turn off SSAO and MSAA. Draft is about 3x faster and good for previews. A full-quality render on CPU takes about 1.3 s per frame.
3. Unchanged voice lines are cached in `build/`. Editing only camera or actions re-renders without TTS.

Iterate: render stills, look at them (Read the JPEGs), fix the camera or poses, then render.

## Explain every twist (user rule)

When something important happens (someone turns into a book, a rule gets broken, a cure is found), the narration must say **why** in the same or the next line. A kid watching once should never ask "wait, why did that happen?". Examples: "Poof. The bang was mine, so I became a little yellow book." / "Poof. Her own yell turned the Librarian into a book." Also say what a character is trying to do ("looking for a way to save me") and why a step takes long ("all one thousand pages of it"). Keep the "Poof." at the start of such a line so word anchors stay on the poof.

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
- **No maximum length.** Make it as long as the story needs, but cut every sentence that doesn't move the story forward. At 4.1 words per second, a minute is about 245 words.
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

Gneef's own shorts run **2:40–3:00 (650–760 words)**. There is no length cap: go as long as the story holds, as long as every line moves it. Narrate in the first person. Read at **~4.1 words/sec (~250 WPM)** with only about 0.2 s between sentences and almost no dramatic pauses. Cut to a new shot every **~1.2 s** (most shots are 0.8–1.8 s). That is about one cut per sentence, and two-thirds of cuts land on a sentence start.

Structure:
1. **The world rule (first 1–2 sentences, the hook).** Open with "In this world, …" or "In this town, …" and state one strange rule or system, then "You see, …" to explain it. The first shot shows the rule happening. Example: "In this world, every prisoner lives in a massive tower called The Lock."
2. **Show the rule.** Give 3–5 quick, concrete, funny or creepy details of how people live with it (roosters banned, "quiet drills" at school, grandmas yelling answers at the TV).
3. **The narrator.** "Me? I'm a 4.9." Introduce the narrator by where they stand in the rule, **never by age**: no "I'm 17" and no other age. Give the narrator a **best friend** they would do anything for. **Plant a detail** that pays off later: a loophole in the rule that costs something huge to use ("Hug someone for ten seconds, and you can give them all your stars. All of them. Forever."). Frame it as something "nobody ever uses", so it sounds like world-building, not a setup.
4. **The inciting event.** "Until one night…" / "Then, out of nowhere…" The rule's danger turns on the best friend. A villain (a bully, a rival, someone in charge) can be behind it.
5. **Escalation.** Rapid trials or action beats: very short sentences, sound effects as their own sentences ("Ding.", "Click!", "Boom!"), characters' lines quoted inside the narration. The narrator tries to help and makes it worse. Count down to a deadline ("11:58 PM.").
6. **The twist: the sacrifice.** At the darkest moment the narrator uses the planted loophole on themselves to save the friend, and pays its full price ("I don't think. I hug him."). The friend begs them to stop. Count it out ("One. Two. Three.").
7. **The payoff.** The danger arrives, passes the friend and takes the narrator. No last-second rescue: show the cost plainly ("They walk right past Max. And grab me.").
8. **The bittersweet last line**: what the friend does now because of the sacrifice. It mirrors the hook and leads back into it (the loop): "Because he knows what one person's stars can be worth."

Writing rules:
- One sentence per `dialogue` line. Mostly 3–12 words, and fragments are fine ("Shoulders. Chest. Arms like towers.").
- Never state the narrator's age, or anyone's age.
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
  "captionStyle": "gneef",        // or "bold"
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
- **Higher/younger voice (user's pick)**: `"pitch": {"ratio": 1.3, "method": "resample"}` plays the line faster (pitch and voice shape both up), then time-stretches it back (ffmpeg `asetrate,aresample,atempo`). Word timings stay valid. Measured at x1.3: harmonics-to-noise 12.4 dB (clean), Praat PSOLA ~11.8 dB (clean, keeps the adult voice shape), rubberband 7.5 dB (the robotic sound). Before changing the voice, render 3–4 short samples of the same lines with different methods into `shorts/<name>/samples/`, send them, and let the user pick.
- Raise `exaggeration` (0.7–1.0) and lower `cfg_weight` (0.3) for more dramatic, faster speech. Change `seed` for another take.
- **Animations** (`actions[].anim`): `wave`, `point`, `walk`, `run`, `jump`, `shrug`, `cheer`, `dance`, `think`, `facepalm`, `scared`, `laugh`, `sit`, `fall`. `idle` is always running underneath. Speaking characters get a head bob on each word automatically. Pair `walk` or `run` actions with `moves` over the same time span.
- **Shots** (the default): with no `shots` and no `camera`, cuts are planned automatically from the voice timing.
  - A new shot starts on each sentence. A long sentence is split at a word boundary after 1.8 s. No shot is shorter than 0.8 s (`shotMin` / `shotMax`).
  - Each shot aims at the line's `focus` character, or at the speaker if `focus` is not set.
  - Shot types cycle through `medium, close, wide, low, close, side, medium, high, close, dutch`. Each shot gets a slow push-in.
  - Explicit `shots[]` entries take `type` (wide/medium/close/low/high/side/dutch), `focus`, `side` (±1), `push`, or a custom `pos`/`target`/`endPos`/`endTarget`/`fov`.
- **Camera** keyframes: used only if `camera` is given without `shots`. They are eased (cubic in-out). For one character in 9:16, full body is about z = 12–13 from the character and upper body about z = 8–9, with target y ≈ 3–3.5.
- **Units** are Roblox studs. Character height is about 5.1 and the ground is y = 0.

## Staging features (see `shorts/the-button/build_script.py` for a full example)

- **Time anchors**: any time (`actions` start/end, `moves.t`, `shots.start`, prop `show`/`keys`/`fall`, button changes) can be a number or an anchor: `"L12"` (line 12 start), `"L12.end"`, `"L12@word"` (that word's start), plus an offset `"L12@Click+0.3"`. Staging then follows the voice. Writing the script.json from a small Python generator keeps big sets readable.
- **Moves**: `pos` is `[x, z]` or `[x, y, z]`; `ease` is `io` (default), `linear`, `in`, `out` or `step` (teleport, for scene changes).
- **Star ratings**: per character `"rating": [{ "t": -1e9, "v": 4.9 }, { "t": "L22@Ding", "v": 4.7 }, { "t": "L40", "v": null }]` floats a 3D star-rating badge just above the head (hat included); it faces the camera, is hidden by walls like any object, and pops on each change. `null` hides it. `"ratingName": [{ "t": ..., "name": "MAX" }]` adds a red name tag above it; `"ratingHeight"` moves it. Shots on a rated character aim a little higher, and `--check-view` reports "rating cut off" / "rating blocked" for the focus character, so auto framing keeps the badge in frame and unblocked.
- **Wrist buttons**: `"buttons": true` gives every character a button on the left wrist; per character `"button": { "color": "#E3171B", "changes": [{ "t": "L4@Press", "color": "#6E6E73" }] }` or `false`.
- **Props**: `shape` box/cylinder/sphere, `id`, `show: [t0, t1]`, `keys: [{ t, pos, rotY, ease }]`, `fall: { t, g, spin }` (drops with gravity), `parent: "<id>"` (positioned relative to it), `alpha` (glass), `glow`, `noShadow`, `rotX/rotY/rotZ`.
- **Characters**: `scale` (0.72 for a kid), `bob: false` to skip the talking head bob (use for a narrator who isn't on screen).
- **Growing up and held props**: `"grow": [{"t": "L22", "scale": 0.72}, {"t": "L22.end", "scale": 1.0}]` animates a character's size. A prop `hold` entry can take `"settle": 0.35` to glide from the hand to its own keyed spot when let go (without it, it jumps there). `"zoomOut": 1.3` in script.json widens every shot's view by that factor from the same camera spot. Carried stacks go out in front of the chest (`"offset": [0, 0.35, 0.75]` with `walkCarry`), never centred on the hands, or the top of the stack ends up in the head.
- **Per-line shots**: a dialogue line can take `"shot": ["wrist", "establish"]` (types for that line's cuts in order), `"focusList"`, `"shotOpts"` and `"cut": true` (always cut on its first word). `focus` can be a character, a prop id or a point `[x, y, z]`. Shots track a moving focus.
- **Shot types**: wide, medium, close, low, high, side, dutch, plus `wrist` (button insert), `face`, `two` (two-shot), `establish` and `top` (straight down).
- **More animations**: lookUp, hug, push, press, showWrist, guard, holdL, holdR, reachDown, flail, sad, angry, brag, swim, sitSlump, shocked, scanShelf (looking along a tall shelf), reachUp (pulling a book down), walkCarry, carryStack, tie (crouched, tying a knot low down), faceplant (tripped, flat on the face; `fall` lands on the back).

## Main character, accessories, faces, sets

- **Main character scarf (every video)**: the main character (`"mainCharacter"` in script.json, else the first character) wears `assets/accessories/scarf.glb`, the user's red scarf, by default. It covers the mouth, the "R" faces forward, and it's turned 51° so the long end sits on the noob's left. Accessory textures are opaque unless the accessory sets `alpha: true`; glTF alpha blending made the scarf's inner faces draw over its outer ones. Turn it off with `"accessories": []` on that character.
- **Accessories**: per character, `"accessories": ["scarf", { "file": "/assets/accessories/<hat>.glb", "joint": "neck", "top": 5.6, "offset": [0, 0, 0], "scale": 1, "rotY": 0 }]`. Textured GLB files are supported. The model is centred on the joint, with its top at `top` (y in character studs; the head top is about 5.2). Joints are root (torso), neck (head), lsh, rsh, lhip and rhip. Add reusable ones to `ACCESSORIES` in `src/engine.js`. Use only hats and accessories from the user's Roblox asset uploads, not body or face models.
- **User's Roblox hats/hair** (in `ACCESSORIES`, fitted to the rig): `redCap` (backwards), `shortHair`, `topHat`, `bunHair` (grey), `longHair` (brown), `glasses` and `roundGlasses`. Sources are in `assets/accessories/src/`. Convert a new OBJ+MTL with `python3 tools/obj-to-glb.py in.obj out.glb [--color "#RRGGBB"]` (the texture PNG is embedded if it sits next to the MTL), then add a preset. Roblox models face -Z and ours face +Z, so most need `rotY: Math.PI`. Keep the user's hats at their own size (no `scale`), set about 0.15 studs toward the back of the head. The short hair is turned 180° (rotY π) so its front faces forward. Roblox OBJ exports wind their faces inward, so the converter flips them and back faces are culled; otherwise hats look see-through. Check the fit with front and side stills.
- **More user hair** (flat colours by name until the user's `Handle1_diff.png` textures arrive; re-run the converter then): `pinkHair` (turned -90°), `longBlackHair` (black), `whiteHood` (rotY 0).
- **Female characters (every one)**: set `"body": "female"`. It swaps the torso block for the user's female torso (`assets/bodies/src/female_body.obj`, torso only, converted to `assets/bodies/female_torso.glb`), fitted to the rig's torso box and coloured with `colors.torso`. Arms, legs and head stay the standard rig parts. Add new body shapes to `BODIES` in `src/engine.js`.
- **Facing**: characters turn to face the way they move, automatically (the engine blends the path's heading in as they speed up). A move's `yaw` is the facing once they stop. To walk backward or sideways, give the move key `"face": false`.
- **Story math must add up**: when a rule moves ratings around (giving stars, averages), make the numbers on screen follow from it. Giving all your stars to someone *adds* them to theirs, so the new average lies between the two ratings, never a free 5.0.
- **Outfits**: `"outfit": "school" | "maid" | "pinkHoodie" | "hoodie"` (the `OUTFITS` table in `src/engine.js`) paints the user's outfit texture (`assets/outfits/*.glb`) onto the character's own body blocks. All outfits are the same R6 body, so each block point takes its UV from the same spot on the outfit's matching part; only the outfit's texture is used, never its mesh. It works with `"body": "female"` too: **give every female character `body: "female"`, whether or not she wears an outfit.** The outfit's painted skin (hands, neck, bare legs; its colour is in `OUTFIT_SKIN`) is recoloured to the character's `colors.head`; add the skin colour when adding an outfit. **Match the outfit to the character by its name:** `school` for a school kid, `pinkHoodie` / `hoodie` for casual kids, `maid` only for a maid. Never give an outfit to someone it doesn't fit (no maid outfit on a grandma, a vendor or a mom); grown-ups with no fitting outfit keep the plain body. `guy_cloth_1/2/3` have no textures yet. Build a new one with `python3 tools/obj-to-glb.py assets/outfits/src/<o>.obj assets/outfits/<o>.glb --tex-dir assets/outfits/textures/<o>` and add it to `OUTFITS` and `OUTFIT_SKIN`.
- **Outfit colour and timing**: `"outfitColor": "#F07A1A"` gives the outfit a new colour (every coloured pixel of its texture takes that hue and keeps its shading; greys, black and white trim stay). `"outfitFrom": "L24@Benny"` puts the outfit on at that time, with the plain blocks before it, e.g. a kid who grows up into a hoodie (pair it with `grow`, and put a cut on that word so the change is never seen).
- **Skin**: use a light skin tone for people (e.g. `#F2C9A1`); dark tan reads muddy under the flat shading.
- **Kids** are 20% smaller than grown-ups: `"scale": 0.8`.
- **Act out every line**: whatever the narration says someone does, show them doing it (a held door swinging open, a bill passed hand to hand, hearts over the bus driver, stars streaming between two people), with props on `keys` and matching `actions`.
- **Expression faces** (use the PNGs exactly as the user gives them; keep their white parts such as teeth and eye whites): an `actions` entry with `"face": "<name>"` (start/end, anchors allowed) swaps the face decal to `assets/faces/<name>.png` while it is active. If that file is missing, the default smile stays. The user's faces are smug, laugh, happy, evil, nervous, angry, shocked and scared. A script can map other names to them, e.g. `"faces": { "sad": "/assets/faces/nervous.png", "determined": "/assets/faces/angry.png" }`.
- **Mix-and-match faces**: every face is also split into an eyes layer and a mouth layer (`assets/faces/eyes/<name>.png`, `assets/faces/mouths/<name>.png`; the default face is `smile`). An action with `"eyes": "angry", "mouth": "smile"` (either one alone works too; the missing half comes from the `face` that is on, else the smile) builds a new expression, e.g. angry eyes + smug mouth for a scolding, shocked eyes + crying mouth for a scare, evil eyes + smile for a plan. After adding a face PNG, run `python3 tools/split-faces.py` to make its halves.
- **Side characters** have skin-tone heads and arms (Roblox "Nougat" #CC8E69). Only the noob main character keeps the yellow noob colours.
- **Ground** is a plain colour (no stud texture).
- **Sets at Roblox scale**: a character is 5 studs tall. Use doors of 4x7.5, walls of 12 per floor, windows of about 5x5 with white frames, roads 14 wide with sidewalks, trees 15–18 tall and a school bus of 36x9x9. Build roofs from `"shape": "wedge"` props (a Roblox WedgePart: tall at -z, sloping to +z; use rotY π for the other side). `house()`, `room()`, `street()`, `window()` and `tree()` in `shorts/the-button/build_script.py` are ready-made helpers. Put sets about 110 studs apart.
- **Showing a button**: don't raise the arm for a plain "everyone has a button" beat. The `wrist` shot finds the button wherever the arm is.

## Big sets (see `shorts/the-quiet-library/build_script.py`: a round library with 24,000 parts)

- **Merging**: with more than 400 props, every prop without an `id`, `keys`, `fall`, `show`, `parent` or `water` is merged per material and per 48-stud cell (`"mergeStatic": false` turns it off). Give an `id` only to props that a shot or check must find.
- **Auto framing cache**: `build/autoframe-last.json` keeps each shot's framing. A shot is re-solved only if its plan (start, next start, type, focus, pos, target, tweak, shake) changed. Delete the file after moving characters or props that auto-framed shots look at.
- **Explicit shots**: for exact cut counts, generate `"shots"` with times from `build/timeline.json` (one or more per line) instead of per-line `shot` lists, which can get fewer cuts than listed.
- **Hand-placed shot on a character**: set `focus` to the character id (not a point), or the engine hides that character when it stands between camera and target. Big (`scale` 1.75) or small (0.72) characters don't fit the stock shot sizes: hand-place their shots.
- **Turning late**: a move's first key interpolates from t = -infinity, so a character whose first move is a turn at L15 is already turned from the start. Add a `"step"` key with the old yaw just before the turn.
- `"openShake": {"style": "snap", "dur": 0.9}` (preferred): the impact snap measured frame by frame from a reference Short the user gave. Frame 0 is zoomed in about 1.5x and rolled about -20°. The roll springs back (-20°, +5°, -1.5°; period 0.4 s) while the zoom eases out, and everything settles in about 0.5 s. `amp` scales it. A shot can take the same thing as `"snap": {"amp": 0.45, "dur": 0.7}` to punch a moment (a poof, a bang). The older `{"dur": 1.1, "amp": 0.9}` is a soft decaying rumble.
- **Copying a reference video's camera move**: don't eyeball it. Track every frame against a settled frame with OpenCV (ORB features + `estimateAffinePartial2D`) to get roll, zoom and shift per frame, then fit a curve (damped cosine for roll, exponential for zoom). See `snapCam` in `src/engine.js`.
- **Held props** (`"hold"` on a prop): `[{"char": "benny", "t": ["L12", "L16@grabbed"], "hand": "r"|"l"|"both"|"back", "offset": [x, y, z], "rot": [pitch, yaw, roll]}]`. During each span, the prop rides in that hand (`both`: between the hands, turned with the torso; `back`: on the back, offset from the torso centre with -z behind, for a backpack and what's in it). Its parts (`parent`) follow, and outside the spans it uses `pos`/`keys` again. Chain spans to pass a thing from one character to another. Pair it with `read`, `readAloud`, `carry`, `shelve`, `hugBook`, `hug` or `holdUp`. Check every hold in a still.
- **Text props**: `"text": {"str", "color", "bg", "font", "align", "glow", "scale", "res"}`. Without `glow` the words are lit like paint (use `"color": "#111111"` for ink on a page). `scale` < 1 makes the words smaller on the same plane; `res` (default 128) is the texture height, use 256–512 for book pages. `rotX: -PI/2` lays a page flat, face up.
- **Music**: `"music": {"file": "music.mp3", "gain": -19, "length": 59, "fadeStart": 49, "fadeLength": 9}` mixes a track under the voice in the render (first `length` s only, faded to silence by fadeStart+fadeLength). About -19 dB keeps a loud song well under the voice. A two-part render (`--from`) has no audio: mux the voice and music with the same filter afterwards.
- **Bottomless fog**: `"heightFog": {"below": [-4, -58], "max": 1, "above": [36, 120], "aboveMax": 0.85}`. Fog thickens with depth below y = -4 until it's solid at -58, and thins out upward, on top of the distance fog. This is a real shader fog (Babylon's fog include, overridden), so floors melt into it, unlike stacked see-through sheets.
- **Neon**: give lamps, sign letters and thin trim tubes `glow` colours from one 4-colour neon set (pink #FF3FA0, cyan #3FE8FF, violet #B45CFF, amber #FFB43F). Then raise `lightingOverrides.glow` to about 0.55.
- **Turning into things (poof)**: hide the character with a `step` move to a spot deep under the set. At the same moment, add a flash sphere (0.12 s), white smoke balls rolling out (`keys`), and glowing sparkles flying out (`fall` with `dx`/`dz`). A new prop (the book) appears in its place. Do the reverse to bring them back. See `poof()` in the library script.
- **Camera roll gotcha (fixed in the engine)**: Babylon turns `camera.upVector` whenever roll is applied, and keeps it. The engine resets `upVector` and `rotation.z` every frame. Without that, every shake or snap leaves the rest of the video tilted. If stills look tilted only after a shake, check this first.
- **Held-prop shots**: `hand: "r"` puts the prop at the end of the right arm, which sits about 1.5 × scale studs to the character's right. Aim hand-placed shots at the hand, not at the body centre, and place shelf slots where that hand lands. To find where a prop really is, run `--debug <t>` on a shot with `show` set (it prints its world box and screen position).
- **Anchor offsets**: an anchor takes one offset only, so fold extra seconds in with a helper (`shift()` in the library script) instead of writing `"L9+0.2+0.1"`.
- **Nth word anchors**: `"L26@Poof:2"` is the second "Poof" in line 26.
- **Text props (real words, not blocks)**: any prop can take `"text": "QUIET"` or `{"str", "font" ("900 {px}px Montserrat" default; `\n` for line breaks), "color", "glow" (lit, ignores lighting), "bg", "align"}`. The words are drawn on the prop's front face (local +z) and size themselves to its width and height. Use them for shop signs, plaques, posters and book pages. Never build letters from blocks.
- **Particles** (`"particles": [...]` in script.json): deterministic soft sprites that always face the camera, so stills match the render. An emitter has `t` (a time, or `[t0, t1]` for a stream), `count` (burst) or `rate` (per second), `pos` plus `radius` or `box`, `dir`, `speed [min,max]`, `spread` (0 = straight, 1 = any way), `gravity` (negative rises), `drag`, `life [min,max]`, `size [start,end]`, `sizeVar`, `colors`, `alpha`, `blend` ("add" for sparks and magic, "alpha" for smoke and mist), `seed`. Recipes in `the-quiet-library`: `poof()` (white smoke burst plus neon sparks), `sparks()` (glowing motes rising out of a book being read), the Bang (hot sparks with gravity), and mist slowly rising from the bottomless well (huge, faint, alpha 0.1). Prefer particles over many little glowing props.
- **Bloom**: keep it low (`"bloom": {"threshold": 0.82, "weight": 0.15}`, `"glow": 0.35`). The user found strong bloom too much once a set has lots of neon.
- `"environment": {"ground": false}`: no ground plane (a bottomless well). Fog colour is the sky's bottom colour.
- More animations: `shush` (finger to lips), `hug` (squeeze something to the chest), `tiptoe`, `holdUp` (right arm straight up).
- `"timing": true` prints setup and auto-framing times.

## Before a full render: staging check

Run `node scripts/render.mjs shorts/<name> --check`. It samples the whole timeline and lists characters standing in each other or inside props. It must report 0 issues.
- Mark walkable surfaces (roads, sidewalks, porches, room floors) with `"floor": true`. Characters on them are lifted onto the top.
- Mark seats with `"noCollide": true`.
- Z-fighting is handled in the engine: every box/wedge prop grows by a tiny unique amount (2–10 thousandths of a stud), and the camera near plane is 0.3. Still never make a see-through prop (water, glass) whose face sits flush with the ground or another face.
- A lying-down pose (`swim`, head lifted so the face looks forward) sits below the default shot heights. Lower the line's shots with `"shotOpts": {"tweak": {"ty": 1.4, "h": 2.4}}`.

## Before a full render: view check (every frame)

Run `node scripts/render.mjs shorts/<name> --check-view`. It poses every frame (no rendering, about 30 s) and writes `build/view-check.json`, with each frame's issues and each visible character's screen position. Per frame it checks the shot's subject:

Characters standing between the camera and what a shot looks at are hidden for that whole shot (decided once per shot from 9 sample moments), so nobody pops in or out mid-shot. The shot's focus (and its `require` list) is never hidden.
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
