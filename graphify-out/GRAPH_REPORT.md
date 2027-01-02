# Graph Report - roblox-animations  (2027-01-02)

## Corpus Check
- 139 files · ~403,983 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 404 file(s) not represented in the graph (top: .glb 343, .obj 26, .mtl 22)
- WARNING: 404 of 1037 files seen (39%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1515 nodes · 3290 edges · 104 communities (58 shown, 46 thin omitted)
- Extraction: 87% EXTRACTED · 13% INFERRED · 0% AMBIGUOUS · INFERRED: 442 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `ce026739`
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
- pil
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
- cyl
- random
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
- sphere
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
- box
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
- parseT
- jmesh
- sheet
- dad_swing
- frame_arch
- dining_room
- mix
- pauldron

## God Nodes (most connected - your core abstractions)
1. `sphere()` - 41 edges
2. `cyl()` - 40 edges
3. `piece()` - 37 edges
4. `box()` - 37 edges
5. `block()` - 34 edges
6. `extrude()` - 32 edges
7. `save()` - 31 edges
8. `poseAt()` - 30 edges
9. `noise()` - 30 edges
10. `Scene` - 23 edges

## Surprising Connections (you probably didn't know these)
- `Files` --references--> `swing()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → shorts/dont-laugh/build_script.py
- `Files` --references--> `drawMemory()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → src/engine.js
- `Flashback and love-story kit (from `shorts/grandma-photo/build_script.py`, a 17 s music skit)` --references--> `granny()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → characters/cast.py
- `Flashback and love-story kit (from `shorts/grandma-photo/build_script.py`, a 17 s music skit)` --references--> `young_granny()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → characters/cast.py
- `Flashback and love-story kit (from `shorts/grandma-photo/build_script.py`, a 17 s music skit)` --references--> `gift_bow()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → tools/make_home_props.py

## Import Cycles
- None detected.

## Communities (104 total, 46 thin omitted)

### Community 0 - "numpy"
Cohesion: 0.06
Nodes (60): lowpass(), lvl(), main(), load_obj(), main(), asphalt(), board(), brick() (+52 more)

### Community 1 - "engine.js"
Cohesion: 0.03
Nodes (56): ACC_CACHE, ACCESSORIES, ACTIONS, ALT_TYPES, ANIMS, AUTO_CYCLE, AUTO_TRANS, AUTOFRAME_LOG (+48 more)

### Community 2 - "tts.py"
Cohesion: 0.10
Nodes (12): main(), align_words(), main(), norm(), resample(), trim_silence(), voiced_f0(), load() (+4 more)

### Community 3 - "clothkit.py"
Cohesion: 0.13
Nodes (7): band(), boot(), glove(), rlathe(), rrect(), rrect_off(), skirt()

### Community 4 - "Roblox Shorts"
Cohesion: 0.14
Nodes (13): Before a full render: staging check, Before a full render: view check (every frame), Camera recipe (skit; the homework-intro short, `shorts/homework-intro/build_script.py`, uses all of it), Lighting and water (handled by the engine), Make a short, PBR lighting (`"pbr"` in script.json; see `shorts/super-noob-vs-guest/build_script.py`), Roblox Shorts, Rules that are already handled (don't re-implement) (+5 more)

### Community 6 - "parts.py"
Cohesion: 0.12
Nodes (21): box(), ball(), bench(), bin_(), car(), _font(), glyph(), hydrant() (+13 more)

### Community 7 - "meshkit.py"
Cohesion: 0.19
Nodes (8): braid(), circle(), fix_out(), frames(), join(), sweep(), tri2d(), tube()

### Community 9 - "make_slipper.py"
Cohesion: 0.06
Nodes (54): ball(), gift_bow(), knitting(), stitches(), tree(), tube(), age(), blossom() (+46 more)

### Community 10 - "lock"
Cohesion: 0.17
Nodes (12): beard(), brows(), flow(), gorget(), hairline(), yb(), headr(), knee() (+4 more)

### Community 11 - "math"
Cohesion: 0.11
Nodes (5): field(), gaze(), laugh(), load(), sigh()

### Community 12 - "make_love_faces.py"
Cohesion: 0.07
Nodes (22): Main character, accessories, faces, sets, S(), F(), house(), P(), room(), SP(), street() (+14 more)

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
Nodes (40): adstand(), armchair(), bag2(), beam(), bench2(), bigtree(), binny(), blox() (+32 more)

### Community 17 - "pil"
Cohesion: 0.14
Nodes (4): blob(), main(), walk(), noise()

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
Cohesion: 0.15
Nodes (17): animateBits(), animateCurtain(), animateDent(), backIO(), checkContacts(), debugParts(), drawEmotes(), easeOutBack() (+9 more)

### Community 23 - "render.mjs"
Cohesion: 0.05
Nodes (29): [dir, ...rest], b, [dir, pos, out, t, skyArg], py, ROOT, script, voiced, MIME (+21 more)

### Community 24 - "STORY.md"
Cohesion: 0.07
Nodes (27): 10. The fight (1:40), 11. The signs (1:00), 12. Three weeks later (0:50), 13. The cage (1:20), 14. The right way (0:50), 15. One kick (1:10), 16. The last save (0:45), 1. The truck (1:05) (+19 more)

### Community 25 - "parseT"
Cohesion: 0.16
Nodes (17): activeWord(), blurAt(), curShot(), draw3d(), drawDissolve(), drawEchoScreen(), drawSkitText(), drawSparks() (+9 more)

### Community 26 - "handsome-grandpa/build_script.py"
Cohesion: 0.13
Nodes (5): tv_room(), add_set(), framed(), P(), symbol()

### Community 27 - "package.json"
Cohesion: 0.18
Nodes (11): bugs, url, description, devDependencies, three@^0.187.0, homepage, name, private (+3 more)

### Community 28 - "setup"
Cohesion: 0.12
Nodes (20): curtainMesh(), cutFace(), glbChunks(), kitMaterial(), kitTex(), loadAccessory(), loadOutfit(), loadPupils() (+12 more)

### Community 29 - "zfight.py"
Cohesion: 0.22
Nodes (12): dot(), faces(), frame(), hidden(), inside(), quad2d(), rot_x(), rot_y() (+4 more)

### Community 30 - ".constructor"
Cohesion: 0.14
Nodes (9): Character, drawStar(), faceLayers(), kitMesh(), meshFromSoup(), outfitOf(), quadIO(), quadSwing() (+1 more)

### Community 31 - "cyl"
Cohesion: 0.17
Nodes (14): build(), front(), inside(), outside(), piece(), polys(), roof(), shopfront() (+6 more)

### Community 32 - "random"
Cohesion: 0.10
Nodes (8): courtyard(), park(), P(), tree(), exam(), front(), tick(), write()

### Community 33 - "fnormals"
Cohesion: 0.28
Nodes (3): boxuv(), corner_normals(), fnormals()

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
Cohesion: 0.29
Nodes (9): cut(), fit(), flat(), card(), lower(), font(), paste(), rays() (+1 more)

### Community 38 - "mats.py"
Cohesion: 0.22
Nodes (7): M(), O(), P(), X(), cloth(), T(), mat()

### Community 39 - "box"
Cohesion: 0.14
Nodes (12): fine(), img(), body(), sidepanel(), fender(), lamp(), loose(), prism() (+4 more)

### Community 40 - "frameIssues"
Cohesion: 0.30
Nodes (12): assignShows(), autoFrame(), checkView(), debugFrame(), fogged(), frameIssues(), isWater(), ownerOf() (+4 more)

### Community 42 - "zfight"
Cohesion: 0.25
Nodes (4): one(), _clip(), inside_any(), zfight()

### Community 43 - "bedroom.py"
Cohesion: 0.28
Nodes (4): book_flat(), book_up(), dbox(), P()

### Community 44 - "cover"
Cohesion: 0.60
Nodes (5): cover(), f(), fold(), top(), y()

### Community 46 - "sphere"
Cohesion: 0.14
Nodes (14): back(), sides(), build(), awning(), wall(), window(), alley(), cat_() (+6 more)

### Community 47 - "dependencies"
Cohesion: 0.15
Nodes (13): dependencies, babylonjs@^9.38.1, @fontsource/pacifico@^6.0.2, @fontsource/permanent-marker@^6.0.0, @fontsource/playfair-display@^6.0.2, @fontsource/rye@^6.0.0, @fontsource/satisfy@^6.0.0, babylonjs (+5 more)

### Community 48 - "charPos"
Cohesion: 0.12
Nodes (25): animateWater(), armDragAt(), autoTransitions(), charPos(), charState(), checkScene(), drawOverlays(), drawSubtitle() (+17 more)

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
Cohesion: 0.09
Nodes (21): block(), bay(), bath(), boba(), cup(), door_leaf(), end(), tower() (+13 more)

### Community 68 - "box"
Cohesion: 0.29
Nodes (3): buckle(), box(), hull_box()

### Community 69 - "scripts"
Cohesion: 0.50
Nodes (4): scripts, make, render, setup

### Community 70 - "os"
Cohesion: 0.07
Nodes (9): path(), sw(), toss(), top(), cape(), ease(), guest(), noob() (+1 more)

### Community 71 - "repository"
Cohesion: 0.67
Nodes (3): repository, type, url

### Community 91 - "parseT"
Cohesion: 0.22
Nodes (14): blend(), buildMoves(), carriedPose(), drawImpact(), drawMemory(), easeQuad(), handFrame(), impactOf() (+6 more)

### Community 92 - "jmesh"
Cohesion: 0.29
Nodes (5): Action kit: street, crash, slow motion (from `shorts/super-noob-vs-guest`, 16:9, 1080p60), jmesh(), CAFE_PROPS(), PROPS(), clear()

### Community 93 - "sheet"
Cohesion: 0.25
Nodes (4): cloth(), room(), grid(), sheet()

### Community 94 - "dad_swing"
Cohesion: 0.33
Nodes (5): Camera and animation playbook (learned on the bedroom short), Engine reference (camera and animation), script.json, dad_on_door(), dad_swing()

### Community 95 - "frame_arch"
Cohesion: 0.40
Nodes (3): bay(), arch(), frame_arch()

### Community 96 - "dining_room"
Cohesion: 1.00
Nodes (3): dining_room(), chair(), P()

## Knowledge Gaps
- **46 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Files` connect `cast.py` to `Roblox Shorts`, `math`, `handsome-grandpa/build_script.py`, `random`, `date_girl`, `dont-laugh/build_script.py`, `parseT`?**
  _High betweenness centrality (0.212) - this node is a cross-community bridge._
- **Are the 37 inferred relationships involving `sphere()` (e.g. with `back()` and `inside()`) actually correct?**
  _`sphere()` has 37 INFERRED edges - model-reasoned connections that need verification._
- **Should `numpy` be split into smaller, more focused modules?**
  _Cohesion score 0.057782754759238525 - nodes in this community are weakly interconnected._
- **Why does `drawMemory()` connect `parseT` to `engine.js`, `parseT`, `cast.py`?**
  _High betweenness centrality (0.205) - this node is a cross-community bridge._
- **Should `engine.js` be split into smaller, more focused modules?**
  _Cohesion score 0.030728709394205442 - nodes in this community are weakly interconnected._
- **Why does `swing()` connect `dont-laugh/build_script.py` to `numpy`, `math`, `cast.py`?**
  _High betweenness centrality (0.075) - this node is a cross-community bridge._
- **Should `tts.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0967741935483871 - nodes in this community are weakly interconnected._