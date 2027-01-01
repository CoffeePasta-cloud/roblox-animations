---
name: roblox-shorts
description: Make 3D Roblox-style animated YouTube Shorts (1080x1920) with R6 noob characters, Chatterbox TTS voices and one-word-at-a-time captions, rendered with Babylon.js. Use when the user asks for a Roblox animation, Roblox short, noob story/skit video, or to add scenes/dialogue to one.
---

# Roblox Shorts

Pipeline: `script.json` → Chatterbox voice per line + Whisper word timings (only if there are voiced lines) → music beats + mix (`scripts/music.py`, if `"music"` is set) → Babylon.js render in headless Chromium (SwiftShader WebGL2) → `ffmpeg` MP4 (H.264 + AAC, 1080x1920, 30 fps).

**Default look and editing = the skit style** in **Skit style** below (measured frame by frame from three Roblox skit shorts). Camera, shot length, transitions, lighting, framing and character motion all default to it. Where an older rule further down disagrees, the skit style wins.

## Setup (once per machine)

```bash
bash scripts/setup.sh        # npm deps + .venv (Python 3.11, chatterbox-tts, faster-whisper)
```
Needs `ffmpeg`, Node 18+, Playwright Chromium. Chatterbox runs on CPU (~45 s per line) or CUDA if present. Model weights come from huggingface.co. `librosa` (installed by setup) finds the music's beats.

## Make a short

1. Pick the idea and write the story first, following **What makes a short go viral** and **Story style** below. Then create `shorts/<name>/script.json` (format below), starting from `shorts/gneef-test/script.json`. Run `python3 tools/story-check.py shorts/<name>/script.json` and fix what it flags before any voice work.
2. Run `node scripts/make.mjs shorts/<name>`. Output: `shorts/<name>/<name>.mp4`. A music-only skit (no voiced `dialogue`, just `"music"`) skips the TTS step.
   - Add `--seconds 5` to render only the first 5 s.
   - Add `--still 0.5,2,4` to write JPEG stills to `build/` without rendering video. Check them before a full render.
   - Add `--draft` to turn off SSAO and MSAA. Draft is about 3x faster and good for previews. A full-quality render on CPU takes about 1.3 s per frame.
3. Unchanged voice lines are cached in `build/`. Editing only camera or actions re-renders without TTS.

Iterate: render stills, look at them (Read the JPEGs), fix the camera or poses, then render. For a skit, run `.venv/bin/python scripts/music.py shorts/<name>/script.json` once first, so stills and checks know the beats.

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

Gneef's own shorts run **2:40–3:00 (650–760 words)**, but default to **35–60 s (about 130–230 words)** as above. Go longer only when every line moves the story. Narrate in the first person. Read at **~4.1 words/sec (~250 WPM)** with only about 0.2 s between sentences and almost no dramatic pauses. Shot length and camera follow **Skit style** (cuts about every 1.0 s, one per sentence at least).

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
  "captionStyle": "gneef",        // or "bold"
  "pitch": { "targetHz": 183 },  // OFF unless set: pitch-shifting sounds robotic. Gneef narrator ~183 Hz
  "lighting": "skit",             // default (bright skit look); or "cinematic" / "gneef" (night) / "day"; fine-tune with "lightingOverrides"
  "music": "song.mp3",            // skit soundtrack (relative to the short); "musicStart", "bpm" hint, "musicVolume"
  "title": "When you meet your bro after 10 years",   // fixed text at the top for the whole video
  "labels": [ { "start": "B8", "end": "B14", "text": "Mom:" } ],   // speaker label under the title
  "watermark": "@YourChannel",    // small, bottom-right
  "captions": false,              // skits have no spoken-word captions
  "focusAt": [ { "t": 0, "focus": "boy" }, { "t": "B8", "focus": "mom" } ],   // who the auto shots show (music skits)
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
  "shots":   [ { "start": 0, "type": "close", "focus": "noob", "side": 1 }, { "start": "B4", "type": "face", "focus": "noob", "in": "zoom" } ],
  "camera":  [ { "t": 0, "pos": [2, 3.2, 6], "target": [0, 3.9, 0], "fov": 58, "shake": 0 } ],
  "props":   [ { "size": [4, 8, 4], "pos": [10, 4, -20], "color": "#C4281C", "rotY": 0 },
              { "size": [10, 0.3, 0.3], "pos": [2, 6, -12], "glow": "#3FD8FF" } ]   // "glow" = emissive neon/lamp part
}
```

- **Voice**: `ref` is an optional 5–10 s reference WAV for voice cloning (path relative to the short's folder). Without it Chatterbox uses its default voice.
- **Pitch**: off by default (the user found shifted voices robotic). With `"pitch"` set, each character's lines are shifted together (rubberband, formants preserved) to `targetHz` (or `voice.pitchHz`). The default voice (exaggeration 0.5, cfg 0.5) already reads ~4.6 words/sec, so it needs no speed-up.
- Raise `exaggeration` (0.7–1.0) and lower `cfg_weight` (0.3) for more dramatic, faster speech. Change `seed` for another take.
- **Animations** (`actions[].anim`): `wave`, `point`, `walk`, `run`, `jump`, `shrug`, `cheer`, `dance`, `think`, `facepalm`, `scared`, `laugh`, `sit`, `fall`, and the skit gestures `talk`, `hips`, `crossArms`, `hug`, `cry`, `holdOut`, `nod`, `headShake`, `thumbsUp`, `waveBig`, `game`, `stomp`, and `lie` (on the back, head toward the character's -z: set y = surface top - 0.5 and turn it with `rotationY`/move `yaw`; see the bedroom scene). `lieBack` goes from `sit` to lying over 0.9 s with the seat kept on the surface the whole way (start it with fade 0.05 as `sit` ends; turn the character first so the legs swing onto the bed, slide it to the middle while it lies back). `sitLook` / `sitWave` are `sit` with the head turned to the left-front / waving the left arm. `sidestep` (moving sideways while facing ahead, e.g. side-on through a door narrower than the body); `holdEdge` (right hand forward on a door's free edge, standing behind the door), `peekHold` (the same, leaning to its right to peek past the edge; blend it in with `fadeIn` for the lean), `peekHoldHi` (plus a head-bob hello), `holdHi` (`holdEdge` with a nodding hello). `peekFace` (peekHold with the head turned to its right, toward what it peeks at), `peekNod` (plus nods), `peekThumb` (lets go of the edge, right arm out past it, thumb up: pair with the `thumbsUpHand` accessory). `sitCough` (sitting, hand at the mouth, coughing). Arms also take a twist about their own length: `lArmT` / `rArmT`. The right shoulder can be moved (studs): `rArmX` / `rArmY` / `rArmZ` (e.g. `sitCough2`: the middle of the arm held level across the mouth, two coughs in 0.5 s). `sitLookR`: sitting, head turned to its right. `armFwdR`: right arm a little ahead (clear of a door frame). To have a character turn with a door it holds, key its moves densely along the door's own curve, rotating its place about the hinge and adding the door angle to its yaw (see `dad_swing` in the bedroom scene). Actions also take `speed` (2 = play twice as fast) and `fadeIn` / `fadeOut` in place of `fade`. `idle` is always running underneath. Speaking characters get a head bob on each word automatically. Actions blend in and out over 0.3 s (`fade`).
- **Walking and turning** (automatic): a character that moves gets one gait for every speed: the steps follow the distance walked and grow smoothly into a run above ~6 studs/s, so speeding up, slowing down and stopping never jump (`"autoWalk": false` on the character to skip). Before walking it turns to face where it goes in a quick quad in-out turn (~0.35 s, the short way round), and at the end turns to the move's `yaw` (~0.4 s). The head leads every turn by ~0.1 s. Per move: `"turn"` (seconds) or `"faceDir": false` for the old slow blend.
- **Shots** (the default): with no `shots` and no `camera`, cuts are planned automatically (see **Skit style** for the numbers).
  - With `"music"`: cuts land on beats, cycling `beatPattern` (default `[2, 2, 1, 3, 2, 2, 4, 1, 2, 3]` beats per shot), plus a cut on each line start. `"beatCuts": false` turns this off.
  - Without music: a new shot starts on each sentence; a long sentence is split at a word boundary after 1.6 s; no shot is shorter than 0.6 s (`shotMin` / `shotMax`).
  - Each shot aims at `focusAt`'s current focus, else the line's `focus`, else the speaker.
  - Shot types cycle through `medium, close, medium, wide, close, face, medium, low, close, two`. The camera holds still inside a shot (with handheld drift, see **Camera**).
  - Transitions are added automatically on every cut (see **Transitions**). `"transitions": false` = plain cuts. A dialogue line can force one with `"transition"`.
  - Explicit `shots[]` entries take `type`, `focus`, `side` (±1), `move` (`static` default, `push`, `pull`, `crash`), `push` (size), `in` (`left`/`right`/`up`/`down`/`zoomIn`/`zoomOut`), `light`, `follow`/`followRef`/`followPos`, or a custom `pos`/`target`/`endPos`/`endTarget`/`fov`/`endFov`.
- **Easing**: script `"ease": "quad"` makes ease-in-out quad the default for moves, prop keys, action blends and camera moves (default is cubic). Per key: `"ease"`: `io`, `quad`, `bounce` (ease-out bounce, never past the target), `linear`, `in`, `out`, `step`.
- **Matte look**: script `"propSpecular": 0` takes the plastic shine off props (glass keeps its shine); `lightingOverrides.specular: 0` does the same for characters. `"bloom": null, "glow": 0` in `lightingOverrides` removes bloom and the glow halo.
- **Per-character face**: `"face": "<name>"` on a character uses `assets/faces/<name>.png` as its default face.
- **Sway** (bedroom-style handheld): `"sway": 0.05` on a shot (or the whole script) adds a slow, layered sway of position, aim and roll in studs, on top of `handheld` (set `"handheld": 0` to use sway alone, as the bedroom short does). Keep it 0.03–0.07.
- **Camera** keyframes: used only if `camera` is given without `shots`. They ease back in-out (see **Easing**). Frame like the skit style: camera at chest height (y ≈ 3.2), target y ≈ 3.9–4.4, fov 55–60; waist-up is about 5 studs from the character, full body about 10.
- **Units** are Roblox studs. Character height is about 5.1 and the ground is y = 0.

## Skit style (default; measured from 3 Roblox skit shorts)

Measured frame by frame on "Parent reaction when you gets rejected", "Dad and Mom backstory" and "When you meet your bro after 10 years" (optical flow at 60 fps for zoom, pan and roll; scene detection; beat tracking; per-frame stills of the acting).

**Format**
- 14–23 s. A meme skit, no narration: a trending song carries it (`"music"`), and the joke is in the title, the acting and the faces.
- Fixed title at the top the whole time (`"title"`), white, ~3.5% of frame height, soft shadow, no outline, 1–2 lines centred at ~9%. It states the situation: "Parent reaction when you gets rejected", "When you meet your bro after 10 years", "Mom and dad backstory".
- Speaker labels (`"labels"`): "Mom:", "Grandpa:", "Mom & Dad:", left-aligned under the title for that person's part. Structure is often a list: each relative gets a 1–2 s beat of reaction, then the payoff.
- Small watermark bottom-right (`"watermark"`). No spoken captions (`"captions": false`).
- Object inserts tell the story without words: a phone showing "BALANCE -999$" then "+999$", a framed photo, an "OLD CLOSET" sign, a "WEDDING DRESS" display. Build them as props (text on a box via a texture, or big readable shapes) and give them their own 0.7–1.2 s shot.

**Timing**
- Shots 0.35–2.3 s, median ~1.0 s (per video 0.75 / 1.0 / 1.25 s). With music every cut is on the beat (measured within 0.07–0.2 of a beat at ~104 BPM): a shot lasts 1–4 beats, most often 2.
- One action per shot: a reaction, a gesture, an entrance. The punchline shot is the longest (2–2.5 s).

**Camera**
- **Still, but handheld.** The camera holds its framing inside a shot, but it is never dead still: a clearly noticeable handheld drift and shake (about ±1.4° pan, ±1° tilt, ±1.2° roll, 0.09 studs bob, at 0.7–2.2 Hz plus a small 5–9 Hz shake) runs at all times by default, through transitions and orbits too, inserts and close-ups included, like a phone held by hand. It is not a shake. `"handheld": 0` (script or shot) turns it off, `2` doubles it. Image zoom stays within ±5% and pan under 0.05 frame widths per second; the motion comes from the characters. Use `move: "push"` (10%) or `"pull"` only for a slow drift, `"crash"` for a hold-then-punch-in on a face, and `"orbit": <degrees>` for a slow orbit round the subject while still looking at it (good for an opening shot, about 10–16° over 1–2 s; sign it so the camera circles toward the subject's face; add `"orbitEase": "linear"` for a steady, constant-speed orbit).
- **Easing.** Every camera move (push, pull, orbit, crash, camera keyframes) eases **back in-out**: a slight wind-up before it moves and a slight settle past the end (about 6% overshoot). Every character movement (walk paths, turns, action blends) eases **quad in-out**. Moves can still name `"ease"`: `quad`, `back`, `bouncy`, `linear`, `in`, `out`, `step`.
- **Low and wide**: camera at chest height looking a little up, so the ceiling and its lights are in frame, lens 55–62° vertical, close to the subject. Waist-up (`medium`) and head-and-shoulders (`close`) dominate; extreme close-up reactions (`face`) punch in for the jokes; full-body `low`/`wide` shots for entrances and group shots. Angles stay near frontal (within ~25°), with some over-the-shoulder.
- **Transitions: every cut gets a motion transition** (no plain cuts, no white flash). Each is one continuous camera move through the cut over ~0.5 s (0.25 s each side), eased **back in-out** over the whole window: a small wind-up before, fast at the cut, a small overshoot and settle after. Set with a shot's `"in"`:
  - `left` / `right`: whip pan (about 63° total swing). The camera also **rolls toward the side it turns to** (up to ~9° at the cut, a smooth bell): turning left leans left, turning right leans right.
  - `up` / `down`: whip tilt (about 46° total). `up` suits something rising into frame (a character coming up from below), `down` a cut onto something on a desk or the floor.
  - `zoomIn` / `zoomOut`: zoom through the cut (1.7x at the cut; the next shot starts the other way and settles). `zoomIn` into face close-ups.
  - Vary them: don't repeat one twice in a row; use both directions of each. Automatic shots cycle `left, zoomIn, down, right, zoomOut, up` (face shots get `zoomIn`); explicit `shots[]` without `in` get the same cycle with `"autoTransitions": true`. `"inLen"` (s) and `"inAmount"` (scale) tune one. `zoom` still means `zoomIn`; `white` still works but is no longer used.
- **Mind-blown reaction** (the "calculating" meme): hard cut (`"in": "cut"`) to a face close-up, `"fov"` → `"endFov"` (e.g. 24 → 50) with `"moveEase": "linear"` for a slow zoom out, `"rollTo": 7` (degrees over the shot), `"space": { "image": "/assets/backgrounds/space.jpg", "from": 0.4, "to": 2.6, "dist": 9, "behind": <studs from the camera just behind the head> }` fades the room behind the subject into space, and `"mathFloat": { "from": 0.6, "fadeIn": 1.4, "count": 14 }` floats white math formulas across the screen (`"lines"` for your own).
- **Follow the body.** A placed camera (`pos`) on a character (`focus`) follows that character's head: the target moves with it fully, the camera itself by half (`"followPos"`, 0–1). Seated fidgets, head scratches and leans move the frame a little; a walk becomes a pan. The offset is zero at the shot's start; `"followRef": <t>` zeroes it at another time (e.g. the middle of a walk, so the framing is centred there). `"follow": false` turns it off, `"follow": "<id>"` follows someone else. The handheld drift stays on top, on every shot.

**Characters and motion**
- Always moving, never frozen: idle sway, continuous gestures (a wave swings about 1.2 times a second, talking hands, crying shakes), head tilts and nods. Gestures blend in over ~0.3 s.
- Entrances: walk in from the side, turn to the camera in ~0.35 s (eased, head first), stop, react. The engine does the walk cycle and the turns from `moves`.
- Faces carry every joke: swap expression decals per beat (`actions[].face`): crying, shocked, smug, sleepy, evil grin, sweating. Ask the user for the face PNGs.
- Props in hands sell the situation: roses, a gift, a game controller, a phone. Parent them to the character (see accessories) or place them in front of the hands.
- Family cast (`shorts/family-sneeze`): kid noob (scale 0.72, headScale 1.3, no outfit, red scarf); sister: `femaleStudent`, `blackHair` (the long blonde hair recoloured black), pink torso; brother: `maleStudent`, `coolHair`; mom: female body, `longHair`, purple torso; dad: `shortHair` + `glasses`, blue shirt. All skin #CC8E69. **Anime-style faces (cool, unamused, smile) are only for the brother and sister**; mom, dad and the noob use the cartoon faces.
- Classic cast: the main noob boy (red cap / spiky hair), mom (orange hair, denim jacket), dad (sunglasses), grandparents, a crush; each with their own colours and accessories, the same in every video.

**Sets**: ready-made: dining room + kitchen counter (`shorts/dining-room`, `dining_room(ox, oz)`), bedroom (`shorts/homework-intro`), living room with sofa, TV, armchair, coffee table and Christmas tree (`shorts/family-sneeze`, x 120), classroom (`shorts/classroom`). Bright homes (living room with sofa and Christmas tree, hallway with doors, kitchen, bedroom), a street with houses, a school front. Rooms need four walls and a ceiling with a glowing light because the camera looks up.

## Staging features (see `shorts/the-button/build_script.py` for a full example)

- **Time anchors**: any time (`actions` start/end, `moves.t`, `shots.start`, prop `show`/`keys`/`fall`, button changes) can be a number or an anchor: `"L12"` (line 12 start), `"L12.end"`, `"L12@word"` (that word's start), plus an offset `"L12@Click+0.3"`. Staging then follows the voice. Writing the script.json from a small Python generator keeps big sets readable.
- **Moves**: `pos` is `[x, z]` or `[x, y, z]`; `ease` is `io` (default), `linear`, `in`, `out` or `step` (teleport, for scene changes).
- **Wrist buttons**: `"buttons": true` gives every character a button on the left wrist; per character `"button": { "color": "#E3171B", "changes": [{ "t": "L4@Press", "color": "#6E6E73" }] }` or `false`.
- **Props**: `shape` box/cylinder/sphere, `id`, `show: [t0, t1]`, `keys: [{ t, pos, rotY, ease }]`, `fall: { t, g, spin }` (drops with gravity), `parent: "<id>"` (positioned relative to it), `alpha` (glass), `glow`, `flat` (evenly lit, no bloom: use for ceilings, which otherwise render dark), `noShadow`, `rotX/rotY/rotZ`.
- **Classroom set**: `shorts/classroom/build_script.py` builds a detailed school classroom (blackboard wall, windows with curtains, 30 desks and chairs, lockers, bookcase, doors, ceiling lights). Copy its props into a short, offset as needed. Its z-fighting check (`zfight_check()`) flags any two prop faces that point the same way, lie within 0.03 studs and overlap without something solid in front; reuse it for any new set and keep it at 0. Rules that avoid z-fighting: parts that meet must differ in thickness by at least 0.03, decals and posters sit at least 0.03 in front of their wall, and no two boxes share an outer face.
- **Bedroom set**: the room is `sets/bedroom.py` (import it; see Files), staged by `shorts/bedroom/build_script.py` (default: a 17 s silent scene, bright room with the ceiling light on, handheld camera, ease-in-out quad everywhere, no bloom, matte props, characters at 0.8 scale: the door jolts with knocks and opens on its hinge (prop id `door` with `keys`; its parts are parented to the hinge pin); dad side-steps in, stands behind the open door holding its edge and leans out to peek; the plain noob waves back; dad goes, the door shuts, the noob lies back on the bed; `--views` writes the 18 inspection views instead) builds a small cosy bedroom (single pine bed, Roblox-scale wide so a lying body fits, under a curtained window with a garden outside, desk + chair, wall shelf with fern and books, chest of drawers on a sage wall, wardrobe, hinged door to a small hallway, jute rug, pendant light), 0 z-fighting pairs with the door shut and open. `shorts/bedroom/sheet.jpg` shows its 18 check views.
- **Characters**: `scale` (0.72 for a kid), `headScale` (kid look: small body, near-normal head, e.g. `scale` 0.72 + `headScale` 1.3), `faceY` (raise the face decal by a fraction of the head height, e.g. 0.12 so the mouth clears the scarf), `bob: false` to skip the talking head bob (use for a narrator who isn't on screen).
- **Per-line shots**: a dialogue line can take `"shot": ["wrist", "establish"]` (types for that line's cuts in order), `"focusList"`, `"shotOpts"` and `"cut": true` (always cut on its first word). `focus` can be a character, a prop id or a point `[x, y, z]`. Shots track a moving focus.
- **Shot types**: wide (full body + ceiling), medium (waist up), close (head and shoulders), face (extreme close-up reaction), low (full body from the floor), high, side, dutch, `two` (two-shot, waist up), `ots` (over the shoulder), `wrist` (button insert), `establish` and `top` (straight down). An object insert (phone screen, photo frame, sign) is a shot whose `focus` is that prop's id.
- **Time anchors for music**: `"B12"` is beat 12 of the song (`"B12.5"` half way to the next, `"B12+0.1"` offset). Use them for actions, moves, labels and shots so the acting hits the beat.
- **More animations**: press, showWrist, guard, holdL, holdR, reachDown, flail, sad, angry, brag, swim, sitSlump, shocked, write (sitting at a desk, writing), sitConfused (sitting, scratching his head). sitArmsOut (seated, both arms out to the sides: hopping up onto a chair), sitPeek (seated, rises a bit and leans over to look at a paper beside him: `look`, `down`, `tilt`, `lift`, `liftAt`), sitStunned (seated, frozen, faint tremble), sitTurnTilt (seated, turns to someone beside him and tilts his head, eased back in-out: `look`, `tilt`, `twist`, `in`), sitReachWave (seated, reaches his left arm out to wave a hand in front of the person beside him: `armP`, `armR`, `tilt`, `wave`, `rate`; shift him over with a move if the arm can't reach, and check the hand's world position against the other face), sitHandsOnTable (seated, both hands on the table; `"look": <rad>` on the action turns the head to someone, + = his left (from a camera facing him, his left is screen right: check which side the other person sits on); `"lift"` (studs) and `"lookUp"` (rad) from `"liftAt"` (s into the action) make him perk up as he looks).
- **Held pencil**: a character's `"pencil": { "hand": "r", "show": [t0, t1], "length": 1.0, "surface": <paper top y> }` puts a pencil at the end of the fist, always upright in the world, with its tip kept on the paper at `surface`. Give anyone who writes one; don't leave a second pencil lying on their page. The `write` pose rocks the writing hand left and right; its `armP` (default 1.2) lifts and reaches the writing arm. The tip only reaches the paper if the hand is over it and at most `length` above it: put the page under the hand (log the hand's world position), not the hand over the page. `"pen": true, "color": "#2457C5"` makes it a ballpoint pen instead.
- **Pencil lean**: `"lean": -0.35` on a held pencil/pen tilts it like real writing (tip forward, top back toward the writer). `show` can be a list of ranges; when the page is shown, hide the held pencil and lay a pencil prop (cylinders, `show` window) on the empty part of the page, with a `write` action `"still": true` so the hand stops.
- **Carried props**: never move or turn a carried prop except with the hand. A prop with `"carry": {"char", "joint": "lsh", "grip": [0, -1.7, 0], "release": t, "phases": [{"from", "at", "roll"}, {"from", "rest": [x, y, z], "yaw"}]}` is rigidly fixed to the hand. A `rest` phase solves the grip so it lands exactly flat at `rest` at `release`; after that it stays where the hand left it. Switch phases (regrip) only at a cut. Give parts of a multi-part prop `carryLocal` offsets. To put it down, use `sitPlaceL` (`from`, `raise`, `down`, `delay`) and tune `down` so the fist ends on the prop at table height. Overlap the arm actions (use `delay`) so one never fades out before the next fades in, or the arm dips. Check every frame for clipping: sample the prop corners against the table top and footprint. When rising from under a table, hold it up high (sitArmsOut `"lUp": true`), behind the table edge. A held pencil's `"hold": [[t0, t1]]` ranges keep it just carried (no reaching for a surface).
- **Thrown props**: `"throw": {"t0", "t1", "from", "h", "spin": [x, y, z], "pivot", "bounce"}` tosses a prop in an arc from `from`. It turns rigidly about `pivot` (the same throw on every part), finishes its spin just before touchdown so it lands flat on its own pos/rotation, and gives a small bounce. A character can throw things onto a table from below before hopping up (hold his rise until they land). Start the throw low behind the table edge, out of sight. Check the corners never dip into the table top; raise `h` if they do.
- **Centred walk**: shot `"aim": [0, -0.7, 0]` keeps looking at the focus character's head + offset every frame (with `"followAmt": 0`), so a walker stays centred.
- **Lean back**: sitTurnTilt `"back"`, `"backAt"`, `"backIn"` tilts the body back (eased back in-out), e.g. as the face changes to surprise.
- **Wave**: sitReachWave's `wave` swings up and down on an eased triangle (slows into each turn); 0.45 at `"rate": 1.3` reads as a big, smooth wave; 0.75 at `"rate": 1.0` swings as wide as the arm's first entry.
- **Elastic intro**: shot `"intro": {"back": 1.6, "up": 0.3, "dur": 1.1}` starts the camera further back and settles it into place with elastic out (use on the first shot).
- **Transition motion blur**: script `"transitionBlur": {"win": 0.15, "samples": 10, "shutter": 0.018}` averages sub-frames for 0.15 s each side of every motion-transition cut (0.3 s total).
- **Foreground depth of field**: shot `"dof": {"fStop": 0.5, "focalLength": 220, "focus": <studs to the face>}` blurs a near foreground (a hand waved in front of a face) while the face stays sharp; set `focus` to the face, not the head centre. Keep a waved hand well in front of the face (a clear depth gap), never touching it.
- **Frame rate**: 60 fps when asked (`"fps": 60`); a render takes about twice as long.
- **Outfit skin**: bare skin on an outfit (hands, neck) is filled pre-brightened so it renders the same colour as the head; set `colors.skin` = the head colour.
- **Face change after a gesture**: time the new face to start when the gesture ends (e.g. keep the old face through a 0.7 s turn-and-tilt, then switch).
- **Walking** (user reference: a Roblox walk): slow and planted. The cycle advances with the distance walked, not time, so the feet don't slide and a slow walk takes slow steps: legs ±0.55 rad, arms ±0.4 opposite, a small bob and torso twist. Keep walks slow, about 1.5–2.5 studs/s (give the move time). The walk's position moves at constant speed (`"ease": "linear"`), not eased; the body stays at one height (no bob; rugs under 0.15 thick don't lift him). The legs don't only rotate: the leg swinging forward also lifts (0.32 up, 0.18 forward at mid-swing) and goes back down to its socket as it lands.
- **Hops** (user reference): a character hopping up onto something uses `"ease": "bouncy"` on that move (fast launch, ~20% overshoot, a small dip, settle) over ~0.9 s, arms out to the sides (`sitArmsOut` or similar), and `"armDrag": 1` on the character so the arms lag the motion like a spring (drop as he shoots up, fly out as he stops).
- **Image props**: `"image": "/shorts/<name>/page.png"` on a box draws the PNG on its top face (paper, book pages, screens); the other faces take its corner colour. Check the orientation in a still and rotate the PNG if needed.
- **Silent scenes** (no voice, no music): write `build/timeline.json` (`{"duration": D, "lines": []}`) and a silent `build/voice.wav` from the build script (see `shorts/homework-intro/build_script.py`), then run `scripts/render.mjs` directly.
- **Sneeze** (`anim: "sneeze"`, see `shorts/family-sneeze/build_script.py`): `inhales` breaths in, each eased (`inhaleLen` s) and tilting the head and body back a bit more, with a tremble; at `at` (s into the action) it snaps forward in 0.07 s, holds `hold` s, settles over 0.6 s. `sit: true` for seated, `power` scales the lean back, `snap` the forward lurch, `armP` the arm lift. Faces: an "ah" face on the inhale, a squeezed-eyes face on the sneeze. For a slow, big sneeze (dad): 4 inhales over ~4.8 s, `power` ~1.15 (more looks at the ceiling), `snap` 1.7, and shoot the inhales from just above eye level so the tilted-back face still reads. Sneeze close-ups: a `close` shot with the camera a bit below the head (not a crash `face` shot, which ends on the top of the head when it snaps forward).
- **User sound effects at a moment**: the build script can mix the user's files (e.g. `sounds/<who>.*`) into `build/voice.wav`, each placed so its loudest moment (peak of a 10 ms envelope) lands on the event time; with no files the track is silent. Leave a few seconds of hold after a moment the user will cover with their own video (an explosion), and tell them the timestamp.
- **Z-fighting**: `tools/zfight.py` (`zfight_check(props)`) is the shared checker; every set's build script runs it and must report 0.

## Camera recipe (skit; the homework-intro short, `shorts/homework-intro/build_script.py`, uses all of it)

- **Every shot**: a placed, still camera (`pos`, `target`, `fov`, `"move": "static"`) with strong handheld drift at all times, including during transitions and orbits. A placed camera on a character follows their body (head delta; `followPos`, `followAmt`, `followRef`, `"follow": false`).
- **Opening**: a slow linear `orbit` round the subject toward their face, plus an elastic-out settle: `"intro": {"back": 1.6, "up": 0.3, "dur": 1.1}`.
- **Every cut**: a motion transition (`"in"`: left/right pans, up/down tilts, zoomIn/zoomOut), eased back in-out over 0.5 s. Pans roll toward their direction. Add `transitionBlur` (motion blur, 0.15 s each side of the cut). `"in": "cut"` is a hard cut with no transition, used for a punchline reaction.
- **Walks**: `"aim"` keeps the walker centred; moves are linear.
- **Inserts** (a page, a phone): tilt down onto it (`"in": "down"`), fov ~44–48, and check it reads in a still.
- **Reaction / mind-blown**: hard cut to a tight face (fov 24), slow linear zoom out (`endFov`, `"moveEase": "linear"`), slow roll (`rollTo`), room fading to space (`space`), and floating white maths (`mathFloat`).
- **Two characters**: keep the acting arm in frame (widen fov / shift target); give each face a solo shot with the other out of frame.
- **Foreground action** (a hand waved in front of a face): a face shot with `dof` focused on the face, so the near hand blurs.
- **Timing**: shots about 1.2–1.7 s; reactions longer (3–6 s). Hold 1–1.5 s of stillness before a gag beat (the pause before the wave).
- **Delivery**: 60 fps on request. After a small change, re-render only the changed time ranges (`--from F --seconds S`), check that the unchanged ranges match the last video frame for frame, and splice with ffmpeg.

## Main character, accessories, faces, sets

- **Main character scarf (every video)**: the main character (`"mainCharacter"` in script.json, else the first character) wears `assets/accessories/scarf.glb`, the user's red scarf, by default. It covers the mouth, the "R" faces forward, and it's turned 51° so the long end sits on the noob's left. Accessory textures are opaque unless the accessory sets `alpha: true`; glTF alpha blending made the scarf's inner faces draw over its outer ones. Turn it off with `"accessories": []` on that character.
- **Accessories**: per character, `"accessories": ["scarf", { "file": "/assets/accessories/<hat>.glb", "joint": "neck", "top": 5.6, "offset": [0, 0, 0], "scale": 1, "rotY": 0 }]`. Textured GLB files are supported. The model is centred on the joint, with its top at `top` (y in character studs; the head top is about 5.2). Joints are root (torso), neck (head), lsh, rsh, lhip and rhip. Add reusable ones to `ACCESSORIES` in `src/engine.js`. Use only hats and accessories from the user's Roblox asset uploads, not body or face models.
- **Clothing (user's outfits)**: per character `"outfit": "maleStudent" | "femaleStudent" | "teacher"` (or an atlas path; `false` = none). The **main character wears `maleStudent` by default** (with the scarf), keeping its own skin colour. **Every female character uses the female torso** (narrower waist, full hips and chest, measured from the user's female OBJ): it is automatic with a woman's outfit (`femaleStudent`, `teacher`) and set with `"body": "female"` for any other female character (`"body": "male"` overrides). Female characters wear the user's long blonde hair (or `blackHair`, the same hair in black): `"accessories": ["blondeHair"]` or `["blondeHair2"]` (the longer, side-swept one). `"outfit": "mom"` is the user's mom (brown cardigan, jeans, white shoes; female torso), baked from `assets/clothing/src/mom.obj` + `GraceMom1_diff.png` with `--front=+z --skin-exact "#EAB892,#FFCC99"` (only those flat skin fills become transparent, so her own skin colour shows; the hue test would also take the cardigan's tan). `"outfit": "dad"` is the user's dad, baked from `assets/clothing/src/dad.obj` + `Handle1_diff.png` with `--skin "#0000FF"`; give him `"face": "dad"` (beard, angry brows; `assets/faces/dad.png`), `"accessories": ["dadHair", "dadGlasses"]` (his hair and sunglasses, groups Handle2 / Handle1 of the OBJ) and skin `#EAB892`. `assets/accessories/src/thumbs_up.obj` is stored as a source; its texture was not supplied, so `assets/accessories/thumbs_up.glb` is flat-coloured. `thumbsUpHand` is that fist turned to sit over the right hand (`thumbs_up_hand.glb`, wrist stub cut off): thumb up when the arm points ahead, or held out sideways with `rArmT: -PI/2`. Give it `"color"` (the character's skin) and `"show": [t0, t1]` (accessories with `show` are only visible then; show it once the arm is clear of props). Female students get `femaleStudent`; **the teacher is female**: `teacher` outfit + female torso + long hair. Bare skin shows `colors.skin` (else the head colour), so set the skin colours to the character's skin, e.g. `#EAB892`. Atlases live in `assets/clothing/`, sources (Roblox OBJ export + texture) in `assets/clothing/src/`. Add a new outfit with `python3 tools/clothing-bake.py <char.obj> <texture.png> assets/clothing/<name>.png --front=-z --skin "#RRGGBB"` (`--front` is the character's front in OBJ axes, `-z` for normal Roblox exports; check the torso front tile shows the collar/buttons, else try `+x`/`-x`), then add it to `OUTFITS` in `src/engine.js`. Check with front and back stills, plus close-ups of the shoulders and the head from both sides: no bare skin line may show along any edge, and the hair must cover both sides of the head (fix a hair with its `offset`/`scale`/`top` in `ACCESSORIES`).
- **User's Roblox hats/hair** (in `ACCESSORIES`, fitted to the rig): `coolHair` (black spiky, the brother; its OBJ named a misspelt MTL, fixed in the source), `redCap` (backwards), `shortHair`, `topHat`, `bunHair` (grey), `longHair` (brown), `glasses` and `roundGlasses`. Sources are in `assets/accessories/src/`. Convert a new OBJ+MTL with `python3 tools/obj-to-glb.py in.obj out.glb [--color "#RRGGBB"]` (the texture PNG is embedded if it sits next to the MTL), then add a preset. Roblox models face -Z and ours face +Z, so most need `rotY: Math.PI`. Keep the user's hats at their own size (no `scale`), set about 0.15 studs toward the back of the head. Hair is the exception: if parts of it sink into the head, scale it up round the head centre (raise `top` with it: `top = 4.6 + (top0 - 4.6) * scale`) in steps until a bigger size no longer uncovers anything, checked on front/side/back stills; `coolHair` is 1.1x (the user's pick), 0.08 lower and 0.025 forward of its first fit; much further forward sinks the back hair into the head. The short hair is turned 180° (rotY π) so its front faces forward. Roblox OBJ exports wind their faces inward, so the converter flips them and back faces are culled; otherwise hats look see-through. Check the fit with front and side stills.
- **Default face = dot eyes with a flat "_" mouth** (`assets/faces/neutral.png`, the default when the script sets no `"face"`), not the smile (`assets/face.png`): a character who isn't talking keeps the "_" mouth. **While a character talks** the engine shows `assets/faces/talk.png` (the same dot eyes, mouth open), held for the whole line, no mouth animation, unless an action sets a face then. Change it with `"talkFace": "<url>"` on the script or a character (a character with its own `"face"` gets an open mouth only from its own `talkFace`); `"talkFace": false` turns it off. For emotions, give each one a shut and an open version: `python3 tools/face-mix.py mix <out.png> <eyes face> <mouth face> [--mouth-scale S]` takes the eyes of one face and the mouth of another; `tools/face-mix.py clean <in> <out>` makes a drawn face on white transparent (white inside the eyes stays).
- **Expression faces** (use the PNGs exactly as the user gives them; keep their white parts such as teeth and eye whites): an `actions` entry with `"face": "<name>"` (start/end, anchors allowed) swaps the face decal to `assets/faces/<name>.png` while it is active. If that file is missing, the default smile stays. The user's faces are smug, laugh, happy, evil, nervous, angry, shocked, scared, sleepy (half-closed eyes, wavy smile), confused (confused/irritated: frowning brows, wide eyes, open mouth), cat (`:3` dot eyes and tongue, cute/cheeky), stunned (glaring wide eyes, angry brows, grimace: mind blown by something), cool (calm half-lidded anime eyes, small smirk; the brother's face), smile (closed happy eyes, soft smile: a warm, teasing look) and unamused (half-lidded eyes, one raised brow, small "o" mouth: flat surprise, deadpan). The user's face PNGs come already transparent: copy them as they are (never flatten to RGB, which turns the transparent pixels black). A script can map other names to them, e.g. `"faces": { "sad": "/assets/faces/nervous.png", "determined": "/assets/faces/angry.png" }`.
- **Side characters** have skin-tone heads and arms (Roblox "Nougat" #CC8E69). Only the noob main character keeps the yellow noob colours.
- **Ground** is a plain colour (no stud texture).
- **Sets at Roblox scale**: a character is 5 studs tall. Use doors of 4x7.5, walls of 12 per floor, windows of about 5x5 with white frames, roads 14 wide with sidewalks, trees 15–18 tall and a school bus of 36x9x9. Build roofs from `"shape": "wedge"` props (a Roblox WedgePart: tall at -z, sloping to +z; use rotY π for the other side). `house()`, `room()`, `street()`, `window()` and `tree()` in `shorts/the-button/build_script.py` are ready-made helpers. Put sets about 110 studs apart.
- **Showing a button**: don't raise the arm for a plain "everyone has a button" beat. The `wrist` shot finds the button wherever the arm is.

## Before a full render: staging check

Run `node scripts/render.mjs shorts/<name> --check`. It samples the whole timeline and lists characters standing in each other or inside props. It must report 0 issues.
- Mark walkable surfaces (roads, sidewalks, porches, room floors) with `"floor": true`. Characters on them are lifted onto the top.
- Mark seats with `"noCollide": true`.
- **Body parts in props**: `node scripts/render.mjs shorts/<name> --contacts` tests every body part (and accessory) of every character against every prop as oriented boxes, 15 times a second (`--rate N`), and lists each overlap deeper than 0.05 studs with its time range, max and last depth. It must report 0. `--parts t1,t2` prints each body part's world box and its down direction at those times, for tuning a pose against the set.
- Z-fighting is handled in the engine: every box/wedge prop grows by a tiny unique amount (2–10 thousandths of a stud), and the camera near plane is 0.3. Still never make a see-through prop (water, glass) whose face sits flush with the ground or another face.
- A lying-down pose (`swim`, head lifted so the face looks forward) sits below the default shot heights. Lower the line's shots with `"shotOpts": {"tweak": {"ty": 1.4, "h": 2.4}}`.

## Before a full render: view check (every frame)

Run `node scripts/render.mjs shorts/<name> --check-view`. It poses every frame (no rendering, about 30 s) and writes `build/view-check.json`, with each frame's issues and each visible character's screen position. Per frame it checks the shot's subject:
- **Character focus**: what must be in frame depends on the shot: `wide`, `low`, `high`, `establish`, `top` need the whole body (head, hat top, chin, head sides, torso, arms, legs and feet); `medium`, `two`, `side`, `dutch` need the head and torso (the skit style crops at the waist); `close`/`face` need only the head. Nothing may block it except its own body. Exceptions: a prop may hide the legs, water may cover anything, and glow effects (fire, splash) never block. The character's own arm in front of its head does count. A whole body must be at least 20% of the frame height, measured as on-screen length so top-down views count. Establish shots, and shots that must also hold something big, need 12%. The face doesn't have to show.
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

## PBR lighting (`"pbr"` in script.json; see `shorts/super-noob-vs-guest/build_script.py`)

Opt-in: without `"pbr"` a short keeps the old look. With it, `src/pbr.js` turns every lit material into a `PBRMaterial`, and the picture is lit by an environment map plus one sun. On the software renderer it costs the same per frame as the old lighting (about 1.6 s at 1920x1080).

- Settings that worked for a sunny street: `{"env": "/assets/env/city_day.env", "envIntensity": 1.3, "toneMapping": "aces", "exposure": 1.1, "contrast": 1.12, "key": 3.6, "hemi": 0, "fill": 0, "rim": 0, "shadow": {"type": "pcf", "normalBias": 0.06, "bias": 0.002, "darkness": 0}, "mats": MATS}`. `toneMapping` is `aces`, `neutral` or `none`; the shadow type is `pcf` or `esm`. The env carries the bounce light, so leave `hemi` and `fill` at 0 and use `rim` only for a silhouette that gets lost.
- **Environment from your own set**: `node scripts/make-env.mjs shorts/<name> x,y,z assets/env/<set>.env` (a prefiltered `.env` seen from that point, no download).
- **Surface table**: `mats` maps a material name of the set to roughness, metallic, clear coat and so on (`sets/city/pbr.py`). `tools/make_orm.py` packs AO (red), roughness (green) and metallic (blue) into `<texture>_orm.jpg`, which is wired by name.
- **Shadows**: the depth range follows the camera's target every frame, and only casters near the picture are drawn into the map.
- **Darkness before a hit**: `"dim": [[video t, 0..1], ...]` lowers the sun, sky and environment and lifts the lamps. Keep it at 0.5 or less on a shot whose subject has no lamp on it. Lamp flares are decals with `"add"`, `"fade"` and `"grow"` keys; spotlights are `lights[]` with `dir`, `angle`, `parent`.
- **Per shot**: `light` turns the sun (`keyDir`) so a face is never on the shaded side.
- **Light panel**: `node scripts/view.mjs shorts/<name>`, then open the address it prints. Sliders for time, exposure, contrast, tone curve, environment, sun, fill, rim and shadow bias, and a button that copies the `"pbr"` settings.
- A shot can hide props by id with `"hideProps": [...]` (wreckage that crosses the lens).

## Rules that are already handled (don't re-implement)

- **Character**: `assets/RobloxRig.fbx` is the user's R6 rig, one unskinned mesh. Babylon has no FBX loader, so it was converted once to `assets/RobloxRig.glb` with `node tools/fbx-to-glb.mjs assets/RobloxRig.fbx assets/RobloxRig.glb`. Re-run that if the FBX changes. At load the mesh is split into head, torso, two arms and two legs.
  - The head keeps the rig's own mesh, with crease-angle smoothed normals.
  - The torso and limbs are rebuilt as rounded boxes at the rig's exact part sizes, so they get smooth, rounded edges instead of flat chamfers.
  - The R6 joints are Neck (0,4,0), Shoulders (±1.5,3.65,0) and Hips (±0.5,2,0).
  - Default colors are the noob BrickColors: Bright yellow, Bright blue, Br. yellowish green.
- **Face**: `assets/face.png` (transparent PNG, the user's smile face) is mapped onto the front of the head. Set `"face": "/shorts/<name>/face.png"` in script.json to use another face.
- **Lighting**: set `"lighting"` to `"skit"` (the default: the bright soft look of the reference skits), `"cinematic"`, `"gneef"` or `"day"` in script.json.
  - **Default look for indoor shorts = the classroom short's (`shorts/classroom`, `shorts/homework-intro`)**: warm low sun through the windows, a little dark. `skit` with overrides: ambient ~0.5 (sky `#B9A58C`, ground `#6E5A46`), key ~2.2 `#FFB066` low (y ≈ -0.33) and aimed **through the room's window** so it lays window shapes on the floor and walls, fill ~0.1–0.3 (raise it if a face is backlit), shadowDarkness ~0.12, exposure ~1.0, vignette ~1.9, bloom threshold 0.8 / weight 0.3, glow 0.55, warm grade (`globalSaturation -5, shadowsHue 25, shadowsDensity 12, highlightsHue 35, highlightsDensity 15`). Add warm point `lights` just inside each window (~0.6, range 15) and at every lamp (desk lamp ~0.9 range 7, pendant ~0.5, ceiling light ~0.2), so the light visibly comes from the windows and lamps.
  - **Per-shot lighting**: a shot's `"light": { ... }` (keyDir, key, keyColor, ambient, ambientSky, ambientGround, fill, fillColor, rimDir, rim, exposure) holds from that shot on. Use it at the cut to another room so its sun comes through its own window.
  - `skit`: soft near-neutral key, strong ambient, light short shadows, a little desaturated, bloom on glowing ceiling lights, a mild background blur. Give every room a ceiling and a `glow` ceiling-light prop: the low camera sees the ceiling in most shots. Tweak any value with `"lightingOverrides": { ... }` (keys are listed in `LIGHTING` in `src/engine.js`).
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

## Camera and animation playbook (learned on the bedroom short)

Everything below was tuned with the user shot by shot; start every new hand-staged short from these settings.

**Timeline**
- Put every beat in named constants at the top of `build_script.py` (`T_C`, `T_D`, ... for cuts; `T_NOD0`, `T_SHUT1`, ... for actions), each defined from the one before (`T_G = T_OOH + 1.05`). A timing note from the user then becomes a one-line change and everything after it moves with it.
- The user's taste in shot lengths (silent skit, 60 fps): door/knock shot ~2.2 s, a reaction shot 1.2–2.3 s, a held reaction (the smirk after dad leaves) ~1.75 s, an insert (slipper from above) ~1.2 s, a punchline ~1.9 s. They asked for every shot to be 0.3 s longer than the fast reference cut, so lean long: a beat needs ~0.3 s to read after the whip lands.
- "Make it longer" means the face or pose before an event, not the event: hold the build-up (the sick face before the shock 1.1 s), keep the reaction itself snappy (shock 0.7 s before the throw).
- `"fps": 60` for the final video.

**Shots**
- Hand-placed shots: `{"start": T, "pos", "target", "fov", "endPos", "endTarget", "endFov"}`. The camera drifts from pos to endPos over the whole shot (eased), or only within `"moveT": [t0, t1]` with `"moveEase"` (e.g. `outBack` for a zoom that overshoots as a door flies open). Drift 0.3–0.5 studs per shot; never a static frame.
- Defaults for every shot: `{"type": "medium", "focus": "<main>", "move": "static", "handheld": 0.05, **shot}` so a shot can override `focus`. Script: `"autoFrame": false`, `"transitions": false` (whips are set per shot), `"ease": "quad"`.
- Characters between the camera and its target are hidden unless they are the shot's `focus` or in `require`: a shot that frames someone near the camera (mom coming through the door) must name them as `focus`; an insert shot of a prop names the prop id.
- **Whip cut** (every cut in the bedroom short): `{"in": "whip", "whipLen": 0.25, "whipEase": "inOutBack", "whipDir": "left" | "right" | "up" | "down"}` on the incoming shot, script `"motionBlur": 1, "motionBlurOn": "in"`: the camera turns 0.25 s out of the old shot and 0.25 s into the new one, overshoots slightly and settles; the smear shows only on the landing half. Alternate left/right with where the next subject is; `up` for a look down from above.
- Framing a seated R6 character at 0.8 scale: camera ~4.5 studs away at about head height (y 4.7 for a head at 5.1), fov 36 for a face/torso shot from the front, fov 46 from higher and to the side (y 6.2) for a waist-up three-quarter. To look into the camera, aim the shot at the torso from straight in front and turn the head to it (`sitLookR` with the character's yaw facing the lens).
- Door shots: camera inside the room by the opposite wall (y 4.5, fov 54), push in with `moveT` over the opening (end fov 46–50).
- Top-down insert: camera ~3 studs above the object, offset 0.6 so it isn't exactly vertical, fov 44, whip `up`.
- Over a long shot whose camera drifts, check the end frame: tilt `endTarget` up if the drift crops something that appears late (the crack above the noob).

**Animation**
- Axes: a character faces +z; yaw = `atan2(dx, dz)` toward a point; its right is (-Fz, 0, Fx). To face another character: `round(math.atan2(B[0]-A[0], B[2]-A[2]), 4)`.
- Arm `P` is forward pitch, `R` outward roll, `T` twist; with the arm raised above the shoulder (P > PI/2) the roll sign flips: positive roll brings the hands in toward the head (hands on head: `P 2.75, R 0.5`).
- Actions blend: later actions lerp over earlier ones; a base pose (`sit`, `armFwdR`) runs `start: -1, end: 99, fade: 0.01` and gestures layer on top with `fadeIn` / `fadeOut` (0.1–0.25 s for snappy acting; a long `fadeIn` = a slow turn of the head).
- Reactions land with ease-out back (`outBack`): turns (0.2 s), door opening, a flinch (`dodgeBack` in 0.12 s). Doors shut with `inBack`.
- Faces swap per beat with face-only actions (`{"char", "face", "start", "end"}`), back to back with no gap: sick → smirk → sick → panic. Mom: `joy` default, `ooh` on the reveal, back to `joy` for the punchline.
- Character moves: `"faceDir": false` on hand-turned characters; `"ease": "step"` teleports someone off stage (`[20, 0, 20]`) or into position during another shot.
- A character holding a door: key moves densely (16 keys) along the door's curve about the hinge (`dad_swing`), adding the door angle to the yaw.
- A thrown object: a prop with `keys` from the hand to the impact point (linear, 0.18 s for a fast throw; spin with `rotZ`), then 5–6 small `rotY`/`rotX` keys 0.05 s apart that die away (quiver). Show the impact with a decal prop (`show: [T_HIT, 99]`) and a few `fall` chips (`show` 0.7 s). The near miss reads when the dodge starts on the throw frame and the object passes where the head was.
- A prop in a hand: an accessory on `rsh` with `show`; pair with the action that moves the arm (`slipperSmack`, `peekThumb`).
- Off-screen actors still collide: move them clear of props (`--contacts`) even when they are not in shot.

**Checks and render**
- After every change: `python3 <short>/build_script.py` (z-fight 0), `node scripts/render.mjs <short> --draft --contacts` (0 overlaps), then `--draft --still t1,t2,...` at each changed beat and look at every still before rendering.
- Full render: `scripts/render-parallel.sh shorts/<name>` (4 chunks at once, ~11 min for 18 s at 60 fps). Old frames can't be reused after a timing change: handheld sway and camera drift depend on absolute time, so every shot after the change differs.

### Engine reference (camera and animation)

- **Whip cuts with motion blur** (a separate system from the `left`/`right`/`up`/`down` motion transitions; use one or the other per short): a shot's `"in": "whip"` with `"whipDir": "right" | "left" | "up" | "down"` turns the camera out of the previous shot and in from the far side of the next, one ease-in-out quad over both (0.14 s each side, as fast as the reference skits; `whipEase` picks the ease over both sides, e.g. `inOutBack`; `whipLen`, `whipAngle` (rad, default 1.0); the smear is capped at 260 px). The frame is smeared along the turn (camera motion blur, one-frame shutter; `"motionBlur"`: strength, `false` = off; `"motionBlurOn": "in"` blurs only the landing half of each whip).
- **Eases**: moves and prop keys take `"ease"`: `quad`, `io`, `linear`, `in`, `out`, `outBack`, `inBack`, `inOutBack`, `bounce`, `step`. A shot's camera move (`endPos`/`endTarget`/`endFov`) can run only within `"moveT": [t0, t1]` with `"moveEase"` (e.g. a fast zoom in). Faces: `assets/faces/sick.png` (watery eyes, runny nose), `smirk.png`, `joy.png` (^_^), `ooh.png` (:o), `panic.png` (scared, shocked); a mom is `"outfit": "mom", "body": "female"` with `{"preset": "bunHair", "color": ...}`; an action with only `"face"` swaps the face for its span.
- **Model and decal props**: a prop with `"model": "/assets/props/<x>.glb"` is a textured GLB (origin and axes as in the file, times `"scale"`); a prop with `"decal": "<rgba.png>"` (optional `"normal": "<normal map>"`, `"bump"`) is a lit plane of `size[0] x size[1]` facing -z (`rotY: PI` to face +z), drawn over the surface behind it. Model and decal props may key `rotX` / `rotZ` as well as `pos` / `rotY` (Euler order: roll `rotZ`, then pitch `rotX`, then yaw `rotY`). `assets/props/slipper.glb` (a pink plush slide, toe tip at the origin, heel along -z, length 1; from `tools/make_slipper.py`, which also writes `assets/accessories/slipper_hand.glb`, the other slipper held by the heel like a hammer) and `assets/props/wall_crack.png` + `wall_crack_n.png` (impact crack in cream plaster; `tools/make_crack.py`). The contacts check includes model props, so a thrown object that grazes a character shows up there.
- **Shot focus**: characters standing between the camera and its target are hidden unless they are the shot's `"focus"` (or in `"require"`), so a shot that frames someone close to the camera must name them as its focus.
- **Sneeze covers**: `sneeze` takes `"cover": "hands"` (both hands over the mouth, `COVER` in the engine: pitch 2.67, roll +1.05) or `"arm"` (right forearm across the mouth, sneezing into the elbow; frame it three-quarter from the character's left, a straight-on camera sees only the sleeve). `sitPhone` (sitting, both fists together in front of the chest, a phone held upright between them) pairs with the `phoneHand` accessory (`assets/accessories/phone_hand.glb`, screen toward the holder's face; `phone.glb` is the plain phone; both from `tools/make_phone.py`). Check a held prop from the front, both sides, behind and the holder's eye line. Arms can be moved in at the shoulder with `lArmX/Y/Z` and `rArmX/Y/Z` (studs).
- **Dad's faces keep the beard**: `python3 tools/beard_faces.py scared laugh ...` writes `assets/faces/dad_<name>.png` (the expression drawn over the whole beard of `dad.png`, never erased); use `dad`, `dad_scared`, `dad_laugh` for dad. The :3 face is `cat`.
- **Outfit skin = head colour**: skin baked into a clothing atlas renders more orange than the head. Make it transparent with `python3 tools/clear_skin.py assets/clothing/<x>.png "#RRGGBB"` (the baked skin colour) so the character's own skin colour shows; `dad.png` is done this way. Check new outfits next to the head in neutral light.
- **More poses**: `sitOhNo` (sitting, both hands on the head, trembling), `dodgeBack` (from that, flung onto its back in 0.12 s; raise y ~0.25 so the scarf clears the blanket), `enterSide` (stepping in side-on, torso and head turned right), `gasp`, `slipperSmack` (pair with the `slipper_hand.glb` accessory on `rsh`: `"top": 2.45, "offset": [-0.76, 0, 0.67], "rotY": 1.0`). For arms raised above the shoulder, the roll sign flips: positive roll brings the hands in toward the head.

## Flashback and love-story kit (from `shorts/grandma-photo/build_script.py`, a 17 s music skit)

- **Keyframed acting**: `{"char", "anim": "keys", "start", "end", "keys": [{"t": <s into the action>, "ease", ...pose values}], "breathe": 1}`. Any pose value (`lArmP`, `headYaw`, `twist`, `rootY`, ...); one that a key leaves out carries over from the key before. Use it instead of writing a new `ANIMS` function for a one-off gesture. `"only": ["lArmP", ...]` on any action limits it to those values (hold the arms while the legs walk).
- **Hands together in front**: arms ~1 rad forward with `lArmR/rArmR -0.66`, `lArmX -0.26`, `rArmX 0.26`. Roll barely moves the hands once the arms point level.
- **Object in a hand, exactly placed**: `tools/grip.py`: `{"file", "joint": "rsh", **grip("rsh", <the pose>, [x, y, z], [rx, ry, rz])}` works out the joint-local `at` / `q` so the object sits at that place (character studs) in that pose, then it moves with the hand. Give one object two grips with two `show` windows (rose behind the back, then held out) and switch in the middle of the swing.
- **Hair in the wind**: `"wind": {"amp", "rate", "push": [x, z]}` on a hair accessory sways the lengths and leaves the top still.
- **Flashback**: shot `"in": "memory"` (`inLen`, `ripple`) melts the old shot into the new one with a ripple and a warm glow; `"memory": true` or `{"sepia", "glow", "haze", "grain", "dust"}` on every flashback shot gives the dreamy look. Match the cut: same head size, angle, closed-eye smile and one shared prop (the red bow) on both characters.
- **Emotes**: script `"emotes": [{"char", "text": "?" | "icon": "heart", "start", "end", "at": [toward screen right, up], "size", "rot", "rise"}]`, drawn over the picture. `at` is in studs from the neck; keep it under ~1.5 to the side or it leaves the frame.
- **Title line breaks**: `"title": "first line\nsecond line"`.
- **Physics**: `letters_sim.py` (pybullet, `uv pip install pybullet`) bakes rigid bodies to 60 fps props: `"bake": {"t0", "fps", "v": [x, y, z, qx, qy, qz, qw, ...]}`. `simulate()` = a burst out of a locker, `heap()` = a heap round a character over a hidden mound. Results are cached in `build/`. Mark such loose bits `"noContact": true`.
- **Ground flicker**: a set whose floor top is at y 0 fights the engine's ground plane. Set `"environment": {"groundY": -0.15}`.
- **Sets**: `sets/living_room.py` (`living_room(ox)`: armchair, sofa, TV, tree, bookcase), `sets/school_hallway.py` (`hallway(ox, open_keys, lz)`: lockers, one hollow with a hinged door `ldoor`), `sets/cherry_courtyard.py` (`courtyard(ox)`: cherry tree, path, school front). Each returns `(props, A)`; put `A["light"]` on the first shot in that place and all `A["lights"]` in the script.
- **Props and faces**: `tools/make_memory_props.py [portrait.png]` (envelopes, rose, heart, petal, blossom puffs, `bow.glb`, and `photo.glb`, a portrait render aged and put in a wooden frame; held in the hands it is the size of the head, `"scale": 0.34`), `tools/make_home_props.py` (Christmas tree in three parts: `xmas_tree`, `xmas_balls` with `"specular": 0.6`, `xmas_lights` with `"glow": true`; `gift_bow`, `yarn_ball`, knitting needles and scarf), `tools/make_love_faces.py` (`love` = heart eyes + the mouth of the user's `laugh`, `shy`, `granny`, `lashes_pink`, `lashes_joy_pink`, `lashes_wow`), `tools/make_granny_outfit.py`. Looks: `cast.granny()`, `cast.young_granny()`.
- **Young granny's faces are the user's**: `lashes` (half-lidded, long lashes, wavy smile) and `lashes_joy` (closed eyes, open mouth). She wears them as `lashes_pink` (default) and `lashes_joy_pink`: the user wants the soft pink blush (`blush()`), not the black cheek scratches drawn in the originals, which stay untouched. `lashes_wow` (pink too) mixes the open eyes with the open mouth for a surprise. New expressions: mix the user's own eyes and mouths, don't draw new ones.
- **A ribbon on hair** must touch it: `cast.bow_on(at, q)` holds a point on that hair model's surface and its slope (found by casting a ray from the head centre onto the hair mesh); `bow.glb` is bent to follow the head. Another hair needs its own numbers.
- **Kneeling on one knee (R6)**: `kneel(u)` in the build script: one leg folds back until its front lies on the ground (`LegP -PI/2`, `LegY -0.5`, `LegZ 0.78`, `rootY -1`), the other swings out in front (`LegP 0.36`, `LegZ 0.62`) with its top sticking out as the knee. The front leg must touch the torso all the way down to the torso's lower edge (further forward it looks detached). Put the front leg on the camera's side and shoot from the side, or the knee is hidden.
- **Knitting**: pose `KNIT` + `needle()` in the build script, `knit_scarf.glb` on `root`; the hands tick at ~1.9 Hz. Shoot it three-quarter (camera ~0.76 rad off her front), wide enough for the scarf first, then push in to the face.
- **Entrance walk**: have the character already walking when the shot starts (`step` to a place further back at a negative time, then `linear`), one steady speed of ~2.5-3 studs/s, then a 0.15-0.3 s `out` move for the stop.
- **Several people in one narrow frame**: put the lead on one side and stack the others on the other side at growing distance, each nearer to the centre, camera at head height, so every face shows.

## Files

- `src/engine.js`: Babylon scene, rig split, rounded parts, face, animations, camera, captions. `renderAt(t)` is deterministic.
- `src/index.html`: page loaded by the renderer (UMD `babylon.js` from node_modules).
- `tools/fbx-to-glb.mjs`: one-time FBX→GLB conversion, the only place three.js is used (dev dependency).
- `scripts/tts.py`: Chatterbox lines and Whisper word alignment. Writes `build/timeline.json` and `build/voice.wav`.
- `scripts/render.mjs`: headless Chromium (SwiftShader) to ffmpeg.
- `scripts/render-parallel.sh shorts/<name> [N]`: the full render in N parallel chunks (default one per core; `render.mjs --from A --to B` each) joined with the audio. A single render keeps only one core busy, so this is about N times faster. Use it for every full render.
- `scripts/make.mjs`: runs both steps.
- `sets/bedroom.py`: the bedroom set as a module (`from sets.bedroom import *`: `PROPS`, `P()`, `box()`, every measurement, `VIEWS`).
- `sets/tv_room.py`: a living room with sofa and TV as a module (`tv_room(ox, oz, lamp, tv)`; `tv` = image on the screen).
- **Grandpa** (`shorts/handsome-grandpa/build_script.py`): `cast.grandpa()` (the user's grandpa outfit, `grandpaHair`, and the user's own `grandpa_sleep` face: eyes shut, drooling) and `cast.young_grandpa(outfit)` (the user's black `youngHair`, `cool` face raised by `faceY` 0.08; `"jersey"` for basketball). The user draws his weird faces: `assets/faces/grandpa_weird1.png` ... `grandpa_weird6.png` are picked up when they exist, else the sleeping face shows.
- **Slow motion**: `"slowmo": [{ "start", "end", "rates": [[t, rate], ...] }]` slows the scene (characters, props) between two cuts while the camera, music and text keep real time; what happens inside is timed in scene time. See the dunk in `shorts/handsome-grandpa`: the jump is its own low front shot (face visible, warm key + cool rim light, `dof`), the slam lands on a beat.
- **Ground under indoor sets**: the world's ground sits at y 0 and z-fights with (or shows through the gaps of) any floor whose top is at y 0; the z-fight checker can't see it. Set `"environment": { "groundY": -1.5 }` and give outdoor sets their own grass box.
- **Held picture frame**: `holdFrame` pose + frame parts with `"carry": { "joint": "root" }` and `carryLocal`, as wide as the gap between the hands (`framed()` in `shorts/handsome-grandpa/build_script.py`). **Wink**: `python3 tools/face-mix.py wink <out> <open face> <closed face> [--right]` (half of each) with the `winkTilt` pose. Accessories take `"normal"` (a normal map). Handwriting fonts: `assets/fonts/Caveat-Bold.ttf`, `CoveredByYourGrace.ttf`.
- **Hearts, Zzz, "?" and sparkles are flat 2D pictures standing in the 3D scene** (the user's rule for this short: not solid 3D models, and not stuck to the screen): `symbol()` in `shorts/handsome-grandpa/build_script.py` makes a `decal` prop (`"unlit": true, "zOffset": 0`, no `billboard`) with its own place and direction, so it turns in perspective and passes behind heads; prop `"pop": 0.16` grows it in and out. Start them just above the hair, and leave a gap between Zs.
- **Flowing curtain**: a prop with `"shape": "curtain"` (`size` [w, h, 0], `pos` = top corner on the fixed side, `along` / `out` world directions, `folds`, `sway`, `wave`, `rate` ~0.4 for a slow graceful breeze, `push` to carry it out through an open window); see the window ledge in `shorts/handsome-grandpa/build_script.py`.
- **Dazzling window** (bright outside, dark room): a white `flat` backdrop outside (not `glow`, which bleeds over flat trees), a shot `light` with low key/ambient/fill and a high `exposure` (~1.4), and its own `"bloom": {"threshold", "weight"}` / `"glow"`, which hold only for shots with that light.
- **Sheets of paper**: a prop with `"shape": "paper"` (size `[w, _, d]`, `"image"`) is a thin, softly bent sheet, never a flat box; `"curl": [long edges up, far end up, one corner up]` in studs (held: 0.16 / 0.12 / 0.16; lying on a desk: 0.045 / 0 / 0.14).
- **Basketball**: a `sphere` with `"image": "/assets/props/basketball.jpg"` (made in `shorts/handsome-grandpa/make_images.py`); a sphere with an image may also key `rotX` / `rotZ`, so it rolls.
- **Girls in love**: `heart_laugh`, `heart_cat`, `heart_joy` (heart eyes over the mouths of the user's own faces). Never draw a new mouth: take it from the user's faces.
- **Marks on school papers** (ticks, grades, answers) look handwritten: uneven, tapering pen strokes, no two alike (`tick()` in the same file).
- **Hand-held picture frame size**: about as big as the holder's head (`FW`, `FH`), arms brought in with `holdFrame`'s `r` and `x`.
- **Sitting on a window ledge, reading** (`sillRead`, `book_open.glb` carried by the left hand): an R6 leg has no knee, so a raised knee is the whole leg standing on the ledge, its top end being the knee; the other leg lies along the ledge. He looks up at `at` s, over to `look`, and tips his head at `smile` s (with the `smile` face). The set is the classroom with one window opened, a deep ledge and cherry trees outside (tufts of `flat` spheres).
- **Never a symmetrical jump**: `dunk` leans, twists, rolls the head and gives each arm and leg its own angle (`tilt`, `twist`, `roll`); `cheerTilt` (`side` 1 | -1) is an off-balance cheer. Asleep = `sitAsleep` (head tipped to one side and still, no nodding); awake and smug = `sitSmug`. Faces: `flat_sweat` (`flat_frown` + the sweat mark of `nervous`), `cool_ooh` (cool eyes, "o" mouth), `flat_frown` (the user's: shut flat eyes, unimpressed mouth).
- **Flashback effects** in script.json (see `drawMemory` in `src/engine.js`): `"ripples"` (wavy dissolve), `"filters"` (CSS filter + haze over a time range), `"flashes"` (camera flash). More poses: `sitDoze`, `sitGoof`, `sitShowPaper`, `dunk`, `chinPose`, `hairFlick`. Decal props take `"unlit"` and `"billboard"` (hearts, Zzz, question mark).
- `characters/cast.py`: the recurring cast's looks (`cast.noob()`, `cast.dad()`, `cast.mom()`, `cast.dad_thumbs_up(show)`, `cast.slipper_in_hand(show)`); the scene adds position, scale and timing.
- `tools/make_slipper.py`, `tools/make_crack.py`: procedural slipper GLBs and the wall-crack decal + normal map.
- **Screen shake**: `"shakes": [{ "t", "amp", "len", "freq" }]` in script.json shakes the camera round `t` (sideways, up and roll; `amp` ~0.012–0.05, decaying over `len` s). Grow it on each repeat (inhales before a sneeze).
- **Impact frame**: `"impact": { "start", "end", "fps": 24, "grow": [t0, t1], "fade": [t0, t1], "len": [20, 900], "dir": "right", "edge": 40, "dark": 24, "line": 1.5 }` turns the image two-tone after it is drawn: outlines (Sobel edges over `edge`) and dark marks (faces, luminance under `dark`) black, everything else white. Every black mark streaks along `dir` (away from the hit), from `len[0]` to `len[1]` px over `grow`, then fades to pure white over `fade`. It is drawn on its own 24 fps clock with fresh jitter each drawing, while the video runs at 60 fps. Pair it with a hard cut to the one being hit; captions turn two-tone too.
- **o_o face** = `shocked`. **ElevenLabs sounds** (only when the user asks): `eleven_text_to_sound_v3`, 4 takes per prompt (~8 credits each); choose by loudness envelope and save the picks in `shorts/<name>/sounds/`.

## Action kit: street, crash, slow motion (from `shorts/super-noob-vs-guest`, 16:9, 1080p60)

Run order: `python -m sets.city.truck` / `cafe` / `street` / `cape` (only to rebuild models) → `crash_sim.py` (pybullet, ~1 min, writes `build/crash.json`) → `build_script.py` → `make_sound.py` → `scripts/render-parallel.sh`.

- **Two clocks**: script `"timeMap": [[video t, scene t, wind t], ...]`. Everything in the scene (moves, actions, faces, prop keys, bakes, dents, bits) is timed in scene time; camera, shakes, blurs and text in video time. Two rows at the same video time = a jump on the cut, so the same moment can be replayed from another angle. `SHOT(name, dur, scene=[(s into the shot, scene t)], keys=[(s, pos, target, fov, roll°)])` in the build script writes both; `S(shot, u)` / `V(scene t, shot)` convert.
- **Camera keys**: shot `"keys": [{t, pos, target, fov, roll (rad), ease}]` (video time). `"hide": [ids]` keeps a character out of one shot.
- **Real motion blur**: `"blurs": [{start, end, samples, shutter}]`; needs ~18 samples when something fills the frame, or the steps show.
- **16:9**: `"size": [1920, 1080]`.
- **Crash props**: prop `"bake": {t0, fps, v}` (pybullet poses), `"dent": [{c, r, dir, amp, crumple, t0, t1}]` (prop-local, crumples the mesh), `"parent": "<id>"` for parts that later tear off (one prop before the hit, parented; one after, baked).
- **Bits**: `"bits": [{kind: "shard" | "box" | "puff", colors, g, floor, list: [[t0, x, y, z, vx, vy, vz, size, spin, life, seed]]}]` for glass, paint flakes, bricks, sparks, dust, rings and glints. In slow motion drop every piece that hangs between the lens and a face (`clear()` in the build script).
- **Cape**: `assets/city/cape.glb` + `cape_clasp.glb` with the accessory's `"wind": {"cape": [[t, lift, flap, side], ...]}` (lift 0 = hanging, ~2.2 = straight out behind).
- **City set** `sets/city/`: `street.PROPS()` (two sides of shops, road, parked cars, fruit stall `stall`) and `street.CAFE_PROPS()` (the cafe, finished on every side and inside, built from 208 loose pieces that can be smashed). Near shops start at z 21, awnings hang at y 5.8 over z 18–21, so keep cameras under y 4.7 there.
- **Sunlit skin**: with a strong key the bare neck burns out; `"charFlat": 0.52` and `"glow": 0.22` keep it skin-coloured.
- **CC0 sounds**: bigsoundbank.com and opengameart.org (filter CC0); note each source in `sounds/README.md`.
- **Characters at 12 fps in a 60 fps video** (the user's wish for the super-noob short): script `"charFps": 12`. Every character (pose, place, cape, held things, faces) moves in steps counted from the start of each shot; the camera, vehicles, debris and lights stay smooth. Shot `"smoothMove": true` steps only the pose and lets the body glide (slow-motion drift, flying off). Prop `"charStep": [t0, t1]` makes a loose prop step with them while hands touch it. Put key poses a whole number of 1/12 s after the cut (`F12` in `shorts/super-noob-vs-guest/build_script.py`), or they fall between two drawings; a dribble of 7 steps shows the ball on the ground each time.
- **Shop signs: one font per shop, fitting the shop** (the user's rule for the city set): `shop(name, px, weight)` in `tools/make_city_textures.py` draws from `@fontsource/*` (npm, Open Font License): flowers Pacifico, books and toys Fredoka, laundry Righteous, arcade Press Start 2P, pizza Lobster, market Permanent Marker; the cafe's solid letters are Abril Fatface (`glyph(..., font=)` in `sets/city/parts.py`). The crash depends on every collider, so the cafe letters keep their old collider sizes (`at=`): change one and the whole crash comes out different.
- **ElevenLabs voice**: `creative_generate_speech` with `eleven_v4` and tags such as `[devastated] [trembling voice]`; fetch the take from its `fallback_download_url` (storage.googleapis.com). The word times come back with the status call.
