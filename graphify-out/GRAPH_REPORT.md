# Graph Report - roblox-animations  (2027-01-02)

## Corpus Check
- 137 files · ~402,405 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 404 file(s) not represented in the graph (top: .glb 343, .obj 26, .mtl 22)
- WARNING: 404 of 1025 files seen (39%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1511 nodes · 3285 edges · 91 communities (52 shown, 39 thin omitted)
- Extraction: 86% EXTRACTED · 14% INFERRED · 0% AMBIGUOUS · INFERRED: 453 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `096c51dd`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- numpy
- engine.js
- tts.py
- clothkit.py
- Roblox Shorts
- Mesh
- parts.py
- meshkit.py
- Paint
- make_slipper.py
- lock
- math
- make_love_faces.py
- zfight_babylon.py
- classroom/build_script.py
- Rules
- .__init__
- Scene
- super-noob-vs-guest/build_script.py
- grandma-photo/build_script.py
- json
- poseAt
- render.mjs
- STORY.md
- parseT
- handsome-grandpa/build_script.py
- package.json
- setup
- zfight.py
- .constructor
- sphere
- make_images.py
- fnormals
- date_girl
- Rules
- Rules
- random
- mats.py
- box
- frameIssues
- Wardrobe
- zfight
- bedroom.py
- cover
- make_crack.py
- dependencies
- charPos
- rotm
- bedroom/build_script.py
- cast.py
- faces/README.md
- CLAUDE.md
- .claude/CLAUDE.md
- megacave/README.md
- ultracave/README.md
- render-parallel.sh
- setup.sh
- story.md
- dont-laugh/build_script.py
- breastplate
- join.sh
- cyl
- cape.py
- .__init__
- scripts
- os
- repository
- @fontsource/abril-fatface@^6.0.0
- @fontsource/alfa-slab-one@^6.0.3
- @fontsource/amatic-sc@^6.0.2
- @fontsource/bangers@^6.0.2
- @fontsource/bungee@^6.0.3
- @fontsource/chewy@^6.0.0
- @fontsource/cinzel-decorative@^6.0.0
- @fontsource/comfortaa@^6.0.3
- @fontsource/fredoka@^6.0.1
- @fontsource/lobster@^6.0.3
- @fontsource/luckiest-guy@^6.0.0
- @fontsource/monoton@^6.0.0
- @fontsource/montserrat@^5.3.0
- @fontsource/oswald@^6.0.2
- @fontsource/press-start-2p@^6.0.1
- @fontsource/righteous@^6.0.0
- @fontsource/shrikhand@^6.0.0
- @fontsource/special-elite@^6.0.0
- @fontsource/titan-one@^6.0.1

## God Nodes (most connected - your core abstractions)
1. `box()` - 43 edges
2. `sphere()` - 42 edges
3. `cyl()` - 40 edges
4. `piece()` - 37 edges
5. `block()` - 34 edges
6. `extrude()` - 32 edges
7. `save()` - 31 edges
8. `poseAt()` - 30 edges
9. `noise()` - 30 edges
10. `Scene` - 23 edges

## Surprising Connections (you probably didn't know these)
- `Flashback and love-story kit (from `shorts/grandma-photo/build_script.py`, a 17 s music skit)` --references--> `granny()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → characters/cast.py
- `Flashback and love-story kit (from `shorts/grandma-photo/build_script.py`, a 17 s music skit)` --references--> `young_granny()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → characters/cast.py
- `Action kit: street, crash, slow motion (from `shorts/super-noob-vs-guest`, 16:9, 1080p60)` --references--> `stall()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → sets/city/street.py
- `Files` --references--> `field()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → sets/grass_field.py
- `Files` --references--> `swing()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → shorts/dont-laugh/build_script.py

## Import Cycles
- None detected.

## Communities (91 total, 39 thin omitted)

### Community 0 - "numpy"
Cohesion: 0.06
Nodes (59): lowpass(), lvl(), main(), load_obj(), main(), asphalt(), board(), brick() (+51 more)

### Community 1 - "engine.js"
Cohesion: 0.03
Nodes (57): ACC_CACHE, ACCESSORIES, ACTIONS, ALT_TYPES, animateDent(), ANIMS, AUTO_CYCLE, AUTO_TRANS (+49 more)

### Community 2 - "tts.py"
Cohesion: 0.10
Nodes (12): main(), align_words(), main(), norm(), resample(), trim_silence(), voiced_f0(), load() (+4 more)

### Community 3 - "clothkit.py"
Cohesion: 0.12
Nodes (11): band(), boot(), buckle(), glove(), knee(), pauldron(), rlathe(), rrect() (+3 more)

### Community 4 - "Roblox Shorts"
Cohesion: 0.07
Nodes (26): Before a full render: staging check, Before a full render: view check (every frame), Camera and animation playbook (learned on the bedroom short), Camera recipe (skit; the homework-intro short, `shorts/homework-intro/build_script.py`, uses all of it), Engine reference (camera and animation), Lighting and water (handled by the engine), Main character, accessories, faces, sets, Make a short (+18 more)

### Community 6 - "parts.py"
Cohesion: 0.13
Nodes (13): ball(), car(), _font(), glyph(), lamp_post(), letters(), postbox(), tree() (+5 more)

### Community 7 - "meshkit.py"
Cohesion: 0.16
Nodes (9): braid(), arch(), circle(), fix_out(), frames(), join(), sweep(), tri2d() (+1 more)

### Community 9 - "make_slipper.py"
Cohesion: 0.06
Nodes (54): ball(), gift_bow(), knitting(), stitches(), tree(), tube(), age(), blossom() (+46 more)

### Community 10 - "lock"
Cohesion: 0.17
Nodes (10): beard(), brows(), flow(), hairline(), yb(), headr(), lock(), moustache() (+2 more)

### Community 11 - "math"
Cohesion: 0.11
Nodes (5): field(), gaze(), laugh(), load(), sigh()

### Community 12 - "make_love_faces.py"
Cohesion: 0.12
Nodes (14): S(), F(), clean(), gap(), load(), mix(), blush(), new() (+6 more)

### Community 13 - "zfight_babylon.py"
Cohesion: 0.14
Nodes (12): hue(), _Ctx, _dot(), _hidden(), _quad2d(), report(), _rot(), _rx() (+4 more)

### Community 14 - "classroom/build_script.py"
Cohesion: 0.16
Nodes (15): chair(), desk(), dot(), faces(), frame(), hidden(), inside(), P() (+7 more)

### Community 15 - "Rules"
Cohesion: 0.09
Nodes (20): caveman, Example output, How to invoke, See also, What it does, 1. Answer first, 2. Kill ceremony, 3. Short word (+12 more)

### Community 16 - ".__init__"
Cohesion: 0.08
Nodes (41): bench(), bin_(), adstand(), armchair(), bag2(), beam(), bench2(), binny() (+33 more)

### Community 18 - "Scene"
Cohesion: 0.05
Nodes (7): Action kit: street, crash, slow motion (from `shorts/super-noob-vs-guest`, 16:9, 1080p60), jmesh(), CAFE_PROPS(), PROPS(), clear(), mix(), Scene

### Community 19 - "super-noob-vs-guest/build_script.py"
Cohesion: 0.06
Nodes (21): act(), arm(), ball_path(), body(), body_root(), bounce_y(), faces(), gap() (+13 more)

### Community 20 - "grandma-photo/build_script.py"
Cohesion: 0.08
Nodes (17): Flashback and love-story kit (from `shorts/grandma-photo/build_script.py`, a 17 s music skit), living_room(), frame(), L(), hallway(), door_detail(), P(), cam() (+9 more)

### Community 21 - "json"
Cohesion: 0.10
Nodes (4): run(), Mesh, write(), main()

### Community 22 - "poseAt"
Cohesion: 0.13
Nodes (20): animateBits(), animateCurtain(), backIO(), blend(), checkContacts(), debugParts(), draw3d(), easeQuad() (+12 more)

### Community 23 - "render.mjs"
Cohesion: 0.05
Nodes (29): [dir, ...rest], b, [dir, pos, out, t, skyArg], py, ROOT, script, voiced, MIME (+21 more)

### Community 24 - "STORY.md"
Cohesion: 0.07
Nodes (27): 10. The fight (1:40), 11. The signs (1:00), 12. Three weeks later (0:50), 13. The cage (1:20), 14. The right way (0:50), 15. One kick (1:10), 16. The last save (0:45), 1. The truck (1:05) (+19 more)

### Community 25 - "parseT"
Cohesion: 0.16
Nodes (21): activeWord(), blurAt(), curShot(), drawDissolve(), drawEchoScreen(), drawEmotes(), drawImpact(), drawMemory() (+13 more)

### Community 26 - "handsome-grandpa/build_script.py"
Cohesion: 0.13
Nodes (5): tv_room(), add_set(), framed(), P(), symbol()

### Community 27 - "package.json"
Cohesion: 0.18
Nodes (11): bugs, url, description, devDependencies, three@^0.187.0, homepage, name, private (+3 more)

### Community 28 - "setup"
Cohesion: 0.11
Nodes (22): autoTransitions(), buildMoves(), curtainMesh(), cutFace(), glbChunks(), kitMaterial(), kitTex(), loadAccessory() (+14 more)

### Community 29 - "zfight.py"
Cohesion: 0.22
Nodes (12): dot(), faces(), frame(), hidden(), inside(), quad2d(), rot_x(), rot_y() (+4 more)

### Community 30 - ".constructor"
Cohesion: 0.15
Nodes (10): carriedPose(), Character, faceLayers(), handFrame(), kitMesh(), meshFromSoup(), outfitOf(), placeCarried() (+2 more)

### Community 31 - "sphere"
Cohesion: 0.09
Nodes (27): back(), build(), front(), inside(), outside(), piece(), polys(), roof() (+19 more)

### Community 32 - "make_images.py"
Cohesion: 0.18
Nodes (4): exam(), front(), tick(), write()

### Community 33 - "fnormals"
Cohesion: 0.20
Nodes (4): hood(), boxuv(), corner_normals(), fnormals()

### Community 34 - "date_girl"
Cohesion: 0.10
Nodes (13): Atlas, barista(), date_girl(), knit(), leg(), skirt(), sleeve(), toe() (+5 more)

### Community 35 - "Rules"
Cohesion: 0.15
Nodes (12): 1. Classical register, 2. Particles carry structure, 3. Each fact once, 4. Payload in original script, 5. Tool runs, 6. Never perform, Floor, megacave (+4 more)

### Community 36 - "Rules"
Cohesion: 0.15
Nodes (12): 1. Fragments, 2. One word when one word is enough, 3. Each fact once, 4. Cut conjunctions only when order survives, 5. Tool runs, 6. Never perform, Floor, Persistence (+4 more)

### Community 37 - "random"
Cohesion: 0.13
Nodes (13): courtyard(), park(), P(), tree(), cut(), fit(), flat(), card() (+5 more)

### Community 38 - "mats.py"
Cohesion: 0.17
Nodes (10): M(), O(), P(), X(), dining_room(), chair(), P(), cloth() (+2 more)

### Community 39 - "box"
Cohesion: 0.11
Nodes (16): box(), build(), fine(), pigeon(), body(), sidepanel(), fender(), lamp() (+8 more)

### Community 40 - "frameIssues"
Cohesion: 0.25
Nodes (14): assignShows(), autoFrame(), checkView(), debugFrame(), focusPos(), fogged(), frameIssues(), isWater() (+6 more)

### Community 42 - "zfight"
Cohesion: 0.25
Nodes (4): one(), _clip(), inside_any(), zfight()

### Community 43 - "bedroom.py"
Cohesion: 0.28
Nodes (4): book_flat(), book_up(), dbox(), P()

### Community 44 - "cover"
Cohesion: 0.60
Nodes (5): cover(), f(), fold(), top(), y()

### Community 46 - "make_crack.py"
Cohesion: 0.32
Nodes (4): blob(), main(), walk(), noise()

### Community 47 - "dependencies"
Cohesion: 0.15
Nodes (13): dependencies, babylonjs@^9.38.1, @fontsource/pacifico@^6.0.2, @fontsource/permanent-marker@^6.0.0, @fontsource/playfair-display@^6.0.2, @fontsource/rye@^6.0.0, @fontsource/satisfy@^6.0.0, babylonjs (+5 more)

### Community 48 - "charPos"
Cohesion: 0.13
Nodes (23): animateWater(), armDragAt(), charPos(), charState(), checkScene(), drawOverlays(), drawStar(), drawSubtitle() (+15 more)

### Community 49 - "rotm"
Cohesion: 0.17
Nodes (3): hexrgb(), Model, rotm()

### Community 51 - "cast.py"
Cohesion: 0.09
Nodes (17): bow_on(), dad(), dad_thumbs_up(), friend_max(), friend_mia(), friend_red(), grandpa(), granny() (+9 more)

### Community 61 - "dont-laugh/build_script.py"
Cohesion: 0.21
Nodes (5): frame(), hand(), head(), reach(), swing()

### Community 66 - "cyl"
Cohesion: 0.10
Nodes (27): img(), block(), hydrant(), traffic_light(), bay(), bath(), bed(), boba() (+19 more)

### Community 68 - ".__init__"
Cohesion: 0.15
Nodes (7): bigtree(), gorget(), box(), grid(), hull_box(), lathe(), sheet()

### Community 69 - "scripts"
Cohesion: 0.50
Nodes (4): scripts, make, render, setup

### Community 70 - "os"
Cohesion: 0.07
Nodes (9): path(), sw(), toss(), top(), cape(), ease(), guest(), noob() (+1 more)

### Community 71 - "repository"
Cohesion: 0.67
Nodes (3): repository, type, url

## Knowledge Gaps
- **39 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Files` connect `cast.py` to `Roblox Shorts`, `math`, `parseT`, `handsome-grandpa/build_script.py`, `make_images.py`, `date_girl`, `dont-laugh/build_script.py`?**
  _High betweenness centrality (0.202) - this node is a cross-community bridge._
- **Are the 39 inferred relationships involving `box()` (e.g. with `back()` and `inside()`) actually correct?**
  _`box()` has 39 INFERRED edges - model-reasoned connections that need verification._
- **Should `numpy` be split into smaller, more focused modules?**
  _Cohesion score 0.059841047218326324 - nodes in this community are weakly interconnected._
- **Why does `drawMemory()` connect `parseT` to `engine.js`, `cast.py`?**
  _High betweenness centrality (0.192) - this node is a cross-community bridge._
- **Should `engine.js` be split into smaller, more focused modules?**
  _Cohesion score 0.030690537084398978 - nodes in this community are weakly interconnected._
- **Why does `swing()` connect `dont-laugh/build_script.py` to `numpy`, `math`, `cast.py`?**
  _High betweenness centrality (0.070) - this node is a cross-community bridge._
- **Should `tts.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0967741935483871 - nodes in this community are weakly interconnected._