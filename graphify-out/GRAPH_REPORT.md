# Graph Report - roblox-animations  (2027-01-01)

## Corpus Check
- 104 files · ~354,993 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 333 file(s) not represented in the graph (top: .glb 278, .obj 26, .mtl 22)
- WARNING: 333 of 823 files seen (40%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1160 nodes · 2456 edges · 67 communities (49 shown, 18 thin omitted)
- Extraction: 89% EXTRACTED · 11% INFERRED · 0% AMBIGUOUS · INFERRED: 271 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1136bb11`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- numpy
- engine.js
- cast.py
- clothkit.py
- the-button/build_script.py
- Mesh
- .__init__
- meshkit.py
- Paint
- math
- lock
- grandma-photo/build_script.py
- make_love_faces.py
- zfight_babylon.py
- classroom/build_script.py
- Rules
- os
- poseAt
- Roblox Shorts
- super-noob-vs-guest/build_script.py
- heap
- sys
- random
- render.mjs
- Files
- renderAt
- zfight.py
- package.json
- setup
- parseT
- .constructor
- crash_sim.py
- tts.py
- pbr.js
- Atlas
- Rules
- Rules
- make_images.py
- mat
- family-sneeze/build_script.py
- frameIssues
- box
- zfight
- bedroom.py
- handsome-grandpa/build_script.py
- make_book.py
- make_crack.py
- sheet
- strideWalk
- Model
- dad_swing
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
- school_hallway.py

## God Nodes (most connected - your core abstractions)
1. `poseAt()` - 29 edges
2. `extrude()` - 28 edges
3. `save()` - 27 edges
4. `lathe()` - 27 edges
5. `noise()` - 26 edges
6. `sphere()` - 20 edges
7. `parseT()` - 19 edges
8. `setup()` - 19 edges
9. `Part` - 19 edges
10. `cyl()` - 19 edges

## Surprising Connections (you probably didn't know these)
- `Action kit: street, crash, slow motion (from `shorts/super-noob-vs-guest`, 16:9, 1080p60)` --references--> `stall()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → sets/city/street.py
- `Action kit: street, crash, slow motion (from `shorts/super-noob-vs-guest`, 16:9, 1080p60)` --references--> `PROPS()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → sets/city/street.py
- `Action kit: street, crash, slow motion (from `shorts/super-noob-vs-guest`, 16:9, 1080p60)` --references--> `clear()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → shorts/super-noob-vs-guest/build_script.py
- `Flashback and love-story kit (from `shorts/grandma-photo/build_script.py`, a 17 s music skit)` --references--> `needle()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → shorts/grandma-photo/build_script.py
- `Flashback and love-story kit (from `shorts/grandma-photo/build_script.py`, a 17 s music skit)` --references--> `blush()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → tools/make_love_faces.py

## Import Cycles
- None detected.

## Communities (67 total, 18 thin omitted)

### Community 0 - "numpy"
Cohesion: 0.07
Nodes (53): bell(), bounce(), clap(), drone(), flt(), glide(), growl(), load() (+45 more)

### Community 1 - "engine.js"
Cohesion: 0.03
Nodes (51): ACC_CACHE, ACCESSORIES, ACTIONS, ALT_TYPES, animateDent(), ANIMS, AUTO_CYCLE, AUTO_TRANS (+43 more)

### Community 2 - "cast.py"
Cohesion: 0.15
Nodes (9): bow_on(), dad_thumbs_up(), grandpa(), granny(), skin(), slipper_in_hand(), young_grandpa(), young_granny() (+1 more)

### Community 3 - "clothkit.py"
Cohesion: 0.10
Nodes (13): band(), boot(), breastplate(), fem(), glove(), gorget(), knee(), pauldron() (+5 more)

### Community 4 - "the-button/build_script.py"
Cohesion: 0.18
Nodes (8): Main character, accessories, faces, sets, house(), P(), room(), SP(), street(), tree(), window()

### Community 6 - ".__init__"
Cohesion: 0.06
Nodes (60): box(), back(), build(), front(), inside(), outside(), piece(), polys() (+52 more)

### Community 7 - "meshkit.py"
Cohesion: 0.15
Nodes (10): braid(), arch(), circle(), fix_out(), frame_arch(), frames(), join(), sweep() (+2 more)

### Community 8 - "Paint"
Cohesion: 0.13
Nodes (3): Paint, texmap(), Wardrobe

### Community 9 - "math"
Cohesion: 0.07
Nodes (50): PROPS(), ball(), gift_bow(), knitting(), stitches(), tree(), tube(), age() (+42 more)

### Community 10 - "lock"
Cohesion: 0.17
Nodes (10): beard(), brows(), flow(), hairline(), yb(), headr(), lock(), moustache() (+2 more)

### Community 11 - "grandma-photo/build_script.py"
Cohesion: 0.15
Nodes (6): cam(), door_angle(), kneel(), needle(), out_back(), grip()

### Community 12 - "make_love_faces.py"
Cohesion: 0.12
Nodes (14): S(), F(), clean(), gap(), load(), mix(), blush(), new() (+6 more)

### Community 13 - "zfight_babylon.py"
Cohesion: 0.21
Nodes (11): _Ctx, _dot(), _hidden(), _quad2d(), report(), _rot(), _rx(), _ry() (+3 more)

### Community 14 - "classroom/build_script.py"
Cohesion: 0.16
Nodes (15): chair(), desk(), dot(), faces(), frame(), hidden(), inside(), P() (+7 more)

### Community 15 - "Rules"
Cohesion: 0.09
Nodes (20): caveman, Example output, How to invoke, See also, What it does, 1. Answer first, 2. Kill ceremony, 3. Short word (+12 more)

### Community 17 - "poseAt"
Cohesion: 0.13
Nodes (26): animateBits(), animateCurtain(), animateWater(), armDragAt(), backIO(), charPos(), charState(), checkScene() (+18 more)

### Community 18 - "Roblox Shorts"
Cohesion: 0.15
Nodes (12): Before a full render: staging check, Before a full render: view check (every frame), Camera recipe (skit; the homework-intro short, `shorts/homework-intro/build_script.py`, uses all of it), Lighting and water (handled by the engine), Make a short, Roblox Shorts, Rules that are already handled (don't re-implement), Setup (once per machine) (+4 more)

### Community 19 - "super-noob-vs-guest/build_script.py"
Cohesion: 0.06
Nodes (20): act(), arm(), ball_path(), body(), body_root(), bounce_y(), faces(), gap() (+12 more)

### Community 20 - "heap"
Cohesion: 0.19
Nodes (4): compact(), heap(), mound(), simulate()

### Community 21 - "sys"
Cohesion: 0.25
Nodes (3): main(), main(), words()

### Community 22 - "random"
Cohesion: 0.24
Nodes (4): courtyard(), park(), P(), tree()

### Community 23 - "render.mjs"
Cohesion: 0.07
Nodes (24): [dir, ...rest], b, [dir, pos, out, t], py, ROOT, script, voiced, MIME (+16 more)

### Community 24 - "Files"
Cohesion: 0.25
Nodes (5): dad(), mom(), noob(), Files, drawMemory()

### Community 25 - "renderAt"
Cohesion: 0.15
Nodes (17): activeWord(), blend(), blurAt(), curShot(), drawDissolve(), drawEmotes(), drawSkitText(), drawSparks() (+9 more)

### Community 26 - "zfight.py"
Cohesion: 0.20
Nodes (13): zcheck(), dot(), faces(), frame(), hidden(), inside(), quad2d(), rot_x() (+5 more)

### Community 27 - "package.json"
Cohesion: 0.07
Nodes (28): bugs, url, dependencies, babylonjs@^9.38.1, @fontsource/montserrat@^5.3.0, description, devDependencies, three@^0.187.0 (+20 more)

### Community 28 - "setup"
Cohesion: 0.16
Nodes (14): autoTransitions(), buildMoves(), curtainMesh(), glbChunks(), loadAccessory(), loadOutfit(), makeBits(), paperMesh() (+6 more)

### Community 29 - "parseT"
Cohesion: 0.27
Nodes (11): carriedPose(), drawImpact(), drawOverlays(), drawStar(), handFrame(), impactOf(), impactT(), parseT() (+3 more)

### Community 30 - ".constructor"
Cohesion: 0.12
Nodes (11): Character, femaleTorso(), kitMaterial(), kitMesh(), kitTex(), loadRig(), meshFromSoup(), outfitOf() (+3 more)

### Community 32 - "tts.py"
Cohesion: 0.24
Nodes (6): align_words(), main(), norm(), resample(), trim_silence(), voiced_f0()

### Community 33 - "pbr.js"
Cohesion: 0.36
Nodes (7): ORM, ormUrl(), pbrLights(), setShadow(), tightShadow(), toPBR(), twin()

### Community 34 - "Atlas"
Cohesion: 0.13
Nodes (5): Atlas, barista(), kid(), red(), seller()

### Community 35 - "Rules"
Cohesion: 0.15
Nodes (12): 1. Classical register, 2. Particles carry structure, 3. Each fact once, 4. Payload in original script, 5. Tool runs, 6. Never perform, Floor, megacave (+4 more)

### Community 36 - "Rules"
Cohesion: 0.15
Nodes (12): 1. Fragments, 2. One word when one word is enough, 3. Each fact once, 4. Cut conjunctions only when order survives, 5. Tool runs, 6. Never perform, Floor, Persistence (+4 more)

### Community 37 - "make_images.py"
Cohesion: 0.18
Nodes (4): exam(), front(), tick(), write()

### Community 38 - "mat"
Cohesion: 0.14
Nodes (13): Action kit: street, crash, slow motion (from `shorts/super-noob-vs-guest`, 16:9, 1080p60), jmesh(), M(), O(), P(), CAFE_PROPS(), dining_room(), chair() (+5 more)

### Community 39 - "family-sneeze/build_script.py"
Cohesion: 0.20
Nodes (3): L(), P(), height()

### Community 40 - "frameIssues"
Cohesion: 0.22
Nodes (15): assignShows(), autoFrame(), checkContacts(), checkView(), debugFrame(), debugParts(), fogged(), frameIssues() (+7 more)

### Community 41 - "box"
Cohesion: 0.29
Nodes (3): buckle(), box(), hull_box()

### Community 42 - "zfight"
Cohesion: 0.29
Nodes (3): _clip(), inside_any(), zfight()

### Community 43 - "bedroom.py"
Cohesion: 0.28
Nodes (4): book_flat(), book_up(), dbox(), P()

### Community 44 - "handsome-grandpa/build_script.py"
Cohesion: 0.13
Nodes (5): tv_room(), add_set(), framed(), P(), symbol()

### Community 45 - "make_book.py"
Cohesion: 0.18
Nodes (3): Mesh, write(), main()

### Community 46 - "make_crack.py"
Cohesion: 0.32
Nodes (4): blob(), main(), walk(), noise()

### Community 47 - "sheet"
Cohesion: 0.18
Nodes (6): cape(), boxuv(), corner_normals(), fnormals(), grid(), sheet()

### Community 48 - "strideWalk"
Cohesion: 0.40
Nodes (6): gait(), KEYS_ANIM(), pose(), RUN(), strideWalk(), SWING()

### Community 51 - "dad_swing"
Cohesion: 0.33
Nodes (5): Camera and animation playbook (learned on the bedroom short), Engine reference (camera and animation), script.json, dad_on_door(), dad_swing()

### Community 64 - "living_room"
Cohesion: 0.50
Nodes (3): living_room(), frame(), L()

### Community 65 - "school_hallway.py"
Cohesion: 0.50
Nodes (3): hallway(), door_detail(), P()

## Knowledge Gaps
- **18 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Files` connect `Files` to `cast.py`, `Roblox Shorts`, `make_images.py`, `handsome-grandpa/build_script.py`?**
  _High betweenness centrality (0.258) - this node is a cross-community bridge._
- **Should `numpy` be split into smaller, more focused modules?**
  _Cohesion score 0.07492507492507493 - nodes in this community are weakly interconnected._
- **Why does `drawMemory()` connect `Files` to `engine.js`, `renderAt`, `parseT`?**
  _High betweenness centrality (0.254) - this node is a cross-community bridge._
- **Should `engine.js` be split into smaller, more focused modules?**
  _Cohesion score 0.03225806451612903 - nodes in this community are weakly interconnected._
- **Why does `tick()` connect `make_images.py` to `math`, `Files`?**
  _High betweenness centrality (0.102) - this node is a cross-community bridge._
- **Should `cast.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14619883040935672 - nodes in this community are weakly interconnected._
- **Should `clothkit.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10256410256410256 - nodes in this community are weakly interconnected._