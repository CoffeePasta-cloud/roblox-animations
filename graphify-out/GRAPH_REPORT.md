# Graph Report - roblox-animations  (2027-01-01)

## Corpus Check
- 104 files · ~353,713 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 333 file(s) not represented in the graph (top: .glb 278, .obj 26, .mtl 22)
- WARNING: 333 of 824 files seen (40%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1173 nodes · 2466 edges · 71 communities (52 shown, 19 thin omitted)
- Extraction: 89% EXTRACTED · 11% INFERRED · 0% AMBIGUOUS · INFERRED: 282 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c4a5c7fb`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- numpy
- engine.js
- make_sound.py
- clothkit.py
- Roblox Shorts
- Mesh
- .__init__
- meshkit.py
- Paint
- make_memory_props.py
- lock
- grandma-photo/build_script.py
- the-button/build_script.py
- zfight_babylon.py
- classroom/build_script.py
- Rules
- math
- breastplate
- super-noob-vs-guest/build_script.py
- heap
- json
- park
- render.mjs
- cape.py
- renderAt
- zfight.py
- package.json
- setup
- parseT
- .constructor
- cafe.py
- tts.py
- make_slipper.py
- Atlas
- Rules
- Rules
- make_images.py
- mats.py
- box
- frameIssues
- extrude
- make_phone.py
- bedroom.py
- handsome-grandpa/build_script.py
- make_book.py
- make_crack.py
- cast.py
- charPos
- Model
- bedroom/build_script.py
- Files
- faces/README.md
- CLAUDE.md
- .claude/CLAUDE.md
- megacave/README.md
- ultracave/README.md
- render-parallel.sh
- setup.sh
- story.md
- color-check.py
- living_room
- street.py
- glyph
- medieval_mats.py
- Atlas
- dad_swing
- Action kit: street, crash, slow motion (from `shorts/super-noob-vs-guest`, 16:9, 1080p60)

## God Nodes (most connected - your core abstractions)
1. `poseAt()` - 30 edges
2. `extrude()` - 28 edges
3. `save()` - 27 edges
4. `box()` - 27 edges
5. `lathe()` - 27 edges
6. `noise()` - 26 edges
7. `sphere()` - 20 edges
8. `Part` - 19 edges
9. `parseT()` - 19 edges
10. `setup()` - 19 edges

## Surprising Connections (you probably didn't know these)
- `Action kit: street, crash, slow motion (from `shorts/super-noob-vs-guest`, 16:9, 1080p60)` --references--> `clear()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → shorts/super-noob-vs-guest/build_script.py
- `Flashback and love-story kit (from `shorts/grandma-photo/build_script.py`, a 17 s music skit)` --references--> `needle()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → shorts/grandma-photo/build_script.py
- `Files` --references--> `drawMemory()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → src/engine.js
- `Flashback and love-story kit (from `shorts/grandma-photo/build_script.py`, a 17 s music skit)` --references--> `blush()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → tools/make_love_faces.py
- `Flashback and love-story kit (from `shorts/grandma-photo/build_script.py`, a 17 s music skit)` --references--> `heap()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → shorts/grandma-photo/letters_sim.py

## Import Cycles
- None detected.

## Communities (71 total, 19 thin omitted)

### Community 0 - "numpy"
Cohesion: 0.08
Nodes (43): main(), load_obj(), main(), asphalt(), board(), brick(), checker(), corrugated() (+35 more)

### Community 1 - "engine.js"
Cohesion: 0.03
Nodes (53): ACC_CACHE, ACCESSORIES, ACTIONS, ALT_TYPES, animateDent(), ANIMS, AUTO_CYCLE, AUTO_TRANS (+45 more)

### Community 2 - "make_sound.py"
Cohesion: 0.20
Nodes (4): main(), load(), s(), video()

### Community 3 - "clothkit.py"
Cohesion: 0.13
Nodes (11): band(), boot(), glove(), gorget(), knee(), pauldron(), rlathe(), rrect() (+3 more)

### Community 4 - "Roblox Shorts"
Cohesion: 0.14
Nodes (13): Before a full render: staging check, Before a full render: view check (every frame), Camera recipe (skit; the homework-intro short, `shorts/homework-intro/build_script.py`, uses all of it), Lighting and water (handled by the engine), Make a short, PBR lighting (`"pbr"` in script.json; see `shorts/super-noob-vs-guest/build_script.py`), Roblox Shorts, Rules that are already handled (don't re-implement) (+5 more)

### Community 6 - ".__init__"
Cohesion: 0.19
Nodes (19): saucer_cup(), build(), ball(), bench(), bin_(), car(), hydrant(), lamp_post() (+11 more)

### Community 7 - "meshkit.py"
Cohesion: 0.08
Nodes (19): arch(), box(), boxuv(), circle(), _clip(), corner_normals(), fix_out(), fnormals() (+11 more)

### Community 8 - "Paint"
Cohesion: 0.13
Nodes (3): Paint, texmap(), Wardrobe

### Community 9 - "make_memory_props.py"
Cohesion: 0.15
Nodes (16): PROPS(), age(), blossom(), bow(), envelope(), face4(), finish(), flat() (+8 more)

### Community 10 - "lock"
Cohesion: 0.17
Nodes (10): beard(), brows(), flow(), hairline(), yb(), headr(), lock(), moustache() (+2 more)

### Community 11 - "grandma-photo/build_script.py"
Cohesion: 0.10
Nodes (9): courtyard(), hallway(), door_detail(), P(), door_angle(), needle(), out_back(), zcheck() (+1 more)

### Community 12 - "the-button/build_script.py"
Cohesion: 0.07
Nodes (22): Main character, accessories, faces, sets, S(), F(), house(), P(), room(), SP(), street() (+14 more)

### Community 13 - "zfight_babylon.py"
Cohesion: 0.21
Nodes (11): _Ctx, _dot(), _hidden(), _quad2d(), report(), _rot(), _rx(), _ry() (+3 more)

### Community 14 - "classroom/build_script.py"
Cohesion: 0.16
Nodes (15): chair(), desk(), dot(), faces(), frame(), hidden(), inside(), P() (+7 more)

### Community 15 - "Rules"
Cohesion: 0.09
Nodes (20): caveman, Example output, How to invoke, See also, What it does, 1. Answer first, 2. Kill ceremony, 3. Short word (+12 more)

### Community 17 - "math"
Cohesion: 0.17
Nodes (11): cam(), kneel(), ball(), gift_bow(), knitting(), stitches(), tree(), tube() (+3 more)

### Community 19 - "super-noob-vs-guest/build_script.py"
Cohesion: 0.05
Nodes (22): act(), arm(), ball_path(), body(), body_root(), bounce_y(), faces(), gap() (+14 more)

### Community 20 - "heap"
Cohesion: 0.13
Nodes (5): compact(), heap(), mound(), simulate(), run()

### Community 21 - "json"
Cohesion: 0.15
Nodes (3): main(), main(), words()

### Community 22 - "park"
Cohesion: 0.50
Nodes (3): park(), P(), tree()

### Community 23 - "render.mjs"
Cohesion: 0.07
Nodes (24): [dir, ...rest], b, [dir, pos, out, t], py, ROOT, script, voiced, MIME (+16 more)

### Community 25 - "renderAt"
Cohesion: 0.13
Nodes (21): activeWord(), blend(), blurAt(), curShot(), draw3d(), drawDissolve(), drawMemory(), drawSkitText() (+13 more)

### Community 26 - "zfight.py"
Cohesion: 0.22
Nodes (12): dot(), faces(), frame(), hidden(), inside(), quad2d(), rot_x(), rot_y() (+4 more)

### Community 27 - "package.json"
Cohesion: 0.05
Nodes (42): bugs, url, dependencies, babylonjs@^9.38.1, @fontsource/abril-fatface@^6.0.0, @fontsource/fredoka@^6.0.1, @fontsource/lobster@^6.0.3, @fontsource/montserrat@^5.3.0 (+34 more)

### Community 28 - "setup"
Cohesion: 0.12
Nodes (20): autoTransitions(), buildMoves(), curtainMesh(), glbChunks(), loadAccessory(), loadOutfit(), makeBits(), paperMesh() (+12 more)

### Community 29 - "parseT"
Cohesion: 0.22
Nodes (13): carriedPose(), drawEmotes(), drawImpact(), drawOverlays(), drawStar(), easeOutBack(), handFrame(), impactOf() (+5 more)

### Community 30 - ".constructor"
Cohesion: 0.12
Nodes (11): Character, femaleTorso(), kitMaterial(), kitMesh(), kitTex(), loadRig(), meshFromSoup(), outfitOf() (+3 more)

### Community 31 - "cafe.py"
Cohesion: 0.18
Nodes (12): build(), front(), inside(), outside(), piece(), polys(), roof(), shopfront() (+4 more)

### Community 32 - "tts.py"
Cohesion: 0.24
Nodes (6): align_words(), main(), norm(), resample(), trim_silence(), voiced_f0()

### Community 33 - "make_slipper.py"
Cohesion: 0.22
Nodes (17): build_sole(), ring_y(), side(), arch(), half_widths(), img_bytes(), interp(), main() (+9 more)

### Community 34 - "Atlas"
Cohesion: 0.19
Nodes (4): barista(), kid(), red(), seller()

### Community 35 - "Rules"
Cohesion: 0.15
Nodes (12): 1. Classical register, 2. Particles carry structure, 3. Each fact once, 4. Payload in original script, 5. Tool runs, 6. Never perform, Floor, megacave (+4 more)

### Community 36 - "Rules"
Cohesion: 0.15
Nodes (12): 1. Fragments, 2. One word when one word is enough, 3. Each fact once, 4. Cut conjunctions only when order survives, 5. Tool runs, 6. Never perform, Floor, Persistence (+4 more)

### Community 37 - "make_images.py"
Cohesion: 0.18
Nodes (4): exam(), front(), tick(), write()

### Community 38 - "mats.py"
Cohesion: 0.36
Nodes (4): M(), O(), P(), mat()

### Community 39 - "box"
Cohesion: 0.19
Nodes (10): box(), fine(), body(), sidepanel(), fender(), lamp(), loose(), prism() (+2 more)

### Community 40 - "frameIssues"
Cohesion: 0.22
Nodes (15): assignShows(), autoFrame(), checkContacts(), checkView(), debugFrame(), debugParts(), fogged(), frameIssues() (+7 more)

### Community 41 - "extrude"
Cohesion: 0.15
Nodes (10): back(), sides(), awning(), wall(), window(), building(), bay(), buckle() (+2 more)

### Community 42 - "make_phone.py"
Cohesion: 0.23
Nodes (8): box(), build(), flat(), main(), png(), screen_tex(), emit(), write_glb()

### Community 43 - "bedroom.py"
Cohesion: 0.28
Nodes (4): book_flat(), book_up(), dbox(), P()

### Community 44 - "handsome-grandpa/build_script.py"
Cohesion: 0.13
Nodes (5): tv_room(), add_set(), framed(), P(), symbol()

### Community 46 - "make_crack.py"
Cohesion: 0.32
Nodes (4): blob(), main(), walk(), noise()

### Community 47 - "cast.py"
Cohesion: 0.19
Nodes (6): bow_on(), dad_thumbs_up(), granny(), slipper_in_hand(), young_granny(), Flashback and love-story kit (from `shorts/grandma-photo/build_script.py`, a 17 s music skit)

### Community 48 - "charPos"
Cohesion: 0.13
Nodes (27): animateBits(), animateCurtain(), animateWater(), armDragAt(), backIO(), charPos(), charState(), checkScene() (+19 more)

### Community 49 - "Model"
Cohesion: 0.17
Nodes (3): hexrgb(), Model, rotm()

### Community 51 - "Files"
Cohesion: 0.18
Nodes (7): dad(), grandpa(), mom(), noob(), skin(), young_grandpa(), Files

### Community 64 - "living_room"
Cohesion: 0.50
Nodes (3): living_room(), frame(), L()

### Community 65 - "street.py"
Cohesion: 0.21
Nodes (6): backdrop(), bag(), build(), ground(), stall(), torus()

### Community 66 - "glyph"
Cohesion: 0.29
Nodes (5): _font(), glyph(), letters(), braid(), join()

### Community 67 - "medieval_mats.py"
Cohesion: 0.38
Nodes (5): dining_room(), chair(), P(), cloth(), T()

### Community 69 - "dad_swing"
Cohesion: 0.33
Nodes (5): Camera and animation playbook (learned on the bedroom short), Engine reference (camera and animation), script.json, dad_on_door(), dad_swing()

### Community 70 - "Action kit: street, crash, slow motion (from `shorts/super-noob-vs-guest`, 16:9, 1080p60)"
Cohesion: 0.50
Nodes (4): Action kit: street, crash, slow motion (from `shorts/super-noob-vs-guest`, 16:9, 1080p60), jmesh(), CAFE_PROPS(), clear()

## Knowledge Gaps
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Files` connect `Files` to `Roblox Shorts`, `renderAt`, `make_images.py`, `handsome-grandpa/build_script.py`?**
  _High betweenness centrality (0.246) - this node is a cross-community bridge._
- **Should `numpy` be split into smaller, more focused modules?**
  _Cohesion score 0.0814151747655584 - nodes in this community are weakly interconnected._
- **Why does `drawMemory()` connect `renderAt` to `engine.js`, `parseT`, `Files`?**
  _High betweenness centrality (0.244) - this node is a cross-community bridge._
- **Should `engine.js` be split into smaller, more focused modules?**
  _Cohesion score 0.03173076923076923 - nodes in this community are weakly interconnected._
- **Why does `tick()` connect `make_images.py` to `math`, `Files`?**
  _High betweenness centrality (0.100) - this node is a cross-community bridge._
- **Should `clothkit.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12554112554112554 - nodes in this community are weakly interconnected._
- **Should `Roblox Shorts` be split into smaller, more focused modules?**
  _Cohesion score 0.14285714285714285 - nodes in this community are weakly interconnected._