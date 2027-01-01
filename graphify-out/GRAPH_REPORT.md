# Graph Report - roblox-animations  (2027-01-01)

## Corpus Check
- 104 files · ~353,548 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 333 file(s) not represented in the graph (top: .glb 278, .obj 26, .mtl 22)
- WARNING: 333 of 824 files seen (40%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1169 nodes · 2462 edges · 63 communities (44 shown, 19 thin omitted)
- Extraction: 89% EXTRACTED · 11% INFERRED · 0% AMBIGUOUS · INFERRED: 282 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `aec48410`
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
- math
- lock
- grandma-photo/build_script.py
- cast.py
- zfight_babylon.py
- classroom/build_script.py
- Rules
- os
- poseAt
- breastplate
- super-noob-vs-guest/build_script.py
- heap
- sys
- random
- render.mjs
- cape.py
- renderAt
- zfight.py
- package.json
- setup
- placeCarried
- .constructor
- arch
- tts.py
- Atlas
- Rules
- Rules
- make_images.py
- mat
- frameIssues
- zfight
- bedroom.py
- handsome-grandpa/build_script.py
- make_book.py
- make_crack.py
- fnormals
- charPos
- Model
- bedroom/build_script.py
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
1. `poseAt()` - 30 edges
2. `extrude()` - 28 edges
3. `box()` - 27 edges
4. `save()` - 27 edges
5. `lathe()` - 27 edges
6. `noise()` - 26 edges
7. `sphere()` - 20 edges
8. `parseT()` - 19 edges
9. `setup()` - 19 edges
10. `Part` - 19 edges

## Surprising Connections (you probably didn't know these)
- `Action kit: street, crash, slow motion (from `shorts/super-noob-vs-guest`, 16:9, 1080p60)` --references--> `stall()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → sets/city/street.py
- `Action kit: street, crash, slow motion (from `shorts/super-noob-vs-guest`, 16:9, 1080p60)` --references--> `PROPS()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → sets/city/street.py
- `Flashback and love-story kit (from `shorts/grandma-photo/build_script.py`, a 17 s music skit)` --references--> `needle()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → shorts/grandma-photo/build_script.py
- `Flashback and love-story kit (from `shorts/grandma-photo/build_script.py`, a 17 s music skit)` --references--> `simulate()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → shorts/grandma-photo/letters_sim.py
- `Flashback and love-story kit (from `shorts/grandma-photo/build_script.py`, a 17 s music skit)` --references--> `heap()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → shorts/grandma-photo/letters_sim.py

## Import Cycles
- None detected.

## Communities (63 total, 19 thin omitted)

### Community 0 - "numpy"
Cohesion: 0.09
Nodes (41): load_obj(), main(), asphalt(), board(), brick(), checker(), corrugated(), mont() (+33 more)

### Community 1 - "engine.js"
Cohesion: 0.03
Nodes (53): ACC_CACHE, ACCESSORIES, ACTIONS, ALT_TYPES, ANIMS, AUTO_CYCLE, AUTO_TRANS, AUTOFRAME_LOG (+45 more)

### Community 2 - "make_sound.py"
Cohesion: 0.20
Nodes (4): main(), load(), s(), video()

### Community 3 - "clothkit.py"
Cohesion: 0.13
Nodes (8): band(), boot(), glove(), pauldron(), rlathe(), rrect(), rrect_off(), sleeve()

### Community 4 - "Roblox Shorts"
Cohesion: 0.07
Nodes (26): Before a full render: staging check, Before a full render: view check (every frame), Camera and animation playbook (learned on the bedroom short), Camera recipe (skit; the homework-intro short, `shorts/homework-intro/build_script.py`, uses all of it), Engine reference (camera and animation), Lighting and water (handled by the engine), Main character, accessories, faces, sets, Make a short (+18 more)

### Community 6 - ".__init__"
Cohesion: 0.06
Nodes (60): box(), back(), build(), front(), inside(), outside(), piece(), polys() (+52 more)

### Community 7 - "meshkit.py"
Cohesion: 0.12
Nodes (12): braid(), box(), circle(), fix_out(), frames(), grid(), hull_box(), join() (+4 more)

### Community 8 - "Paint"
Cohesion: 0.13
Nodes (3): Paint, texmap(), Wardrobe

### Community 9 - "math"
Cohesion: 0.07
Nodes (50): PROPS(), ball(), gift_bow(), knitting(), stitches(), tree(), tube(), age() (+42 more)

### Community 10 - "lock"
Cohesion: 0.15
Nodes (13): beard(), brows(), buckle(), flow(), gorget(), hairline(), yb(), headr() (+5 more)

### Community 11 - "grandma-photo/build_script.py"
Cohesion: 0.15
Nodes (6): cam(), door_angle(), kneel(), needle(), out_back(), grip()

### Community 12 - "cast.py"
Cohesion: 0.06
Nodes (28): bow_on(), dad(), dad_thumbs_up(), grandpa(), granny(), mom(), noob(), skin() (+20 more)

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
Nodes (20): animateBits(), animateCurtain(), animateDent(), backIO(), checkContacts(), debugParts(), draw3d(), easeOutK() (+12 more)

### Community 19 - "super-noob-vs-guest/build_script.py"
Cohesion: 0.06
Nodes (20): act(), arm(), ball_path(), body(), body_root(), bounce_y(), faces(), gap() (+12 more)

### Community 20 - "heap"
Cohesion: 0.13
Nodes (5): compact(), heap(), mound(), simulate(), run()

### Community 21 - "sys"
Cohesion: 0.21
Nodes (3): main(), main(), words()

### Community 22 - "random"
Cohesion: 0.24
Nodes (4): courtyard(), park(), P(), tree()

### Community 23 - "render.mjs"
Cohesion: 0.07
Nodes (24): [dir, ...rest], b, [dir, pos, out, t], py, ROOT, script, voiced, MIME (+16 more)

### Community 25 - "renderAt"
Cohesion: 0.13
Nodes (24): activeWord(), blend(), blurAt(), curShot(), drawDissolve(), drawEmotes(), drawImpact(), drawOverlays() (+16 more)

### Community 26 - "zfight.py"
Cohesion: 0.22
Nodes (12): dot(), faces(), frame(), hidden(), inside(), quad2d(), rot_x(), rot_y() (+4 more)

### Community 27 - "package.json"
Cohesion: 0.05
Nodes (42): bugs, url, dependencies, babylonjs@^9.38.1, @fontsource/abril-fatface@^6.0.0, @fontsource/fredoka@^6.0.1, @fontsource/lobster@^6.0.3, @fontsource/montserrat@^5.3.0 (+34 more)

### Community 28 - "setup"
Cohesion: 0.12
Nodes (20): autoTransitions(), buildMoves(), curtainMesh(), glbChunks(), loadAccessory(), loadOutfit(), makeBits(), paperMesh() (+12 more)

### Community 29 - "placeCarried"
Cohesion: 0.83
Nodes (4): carriedPose(), handFrame(), placeCarried(), rotV()

### Community 30 - ".constructor"
Cohesion: 0.17
Nodes (7): Character, kitMaterial(), kitMesh(), kitTex(), meshFromSoup(), outfitOf(), roundedBox()

### Community 32 - "tts.py"
Cohesion: 0.23
Nodes (6): align_words(), main(), norm(), resample(), trim_silence(), voiced_f0()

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

### Community 40 - "frameIssues"
Cohesion: 0.30
Nodes (12): assignShows(), autoFrame(), checkView(), debugFrame(), fogged(), frameIssues(), isWater(), ownerOf() (+4 more)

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
Cohesion: 0.15
Nodes (3): Mesh, write(), main()

### Community 46 - "make_crack.py"
Cohesion: 0.32
Nodes (4): blob(), main(), walk(), noise()

### Community 47 - "fnormals"
Cohesion: 0.20
Nodes (4): skirt(), boxuv(), corner_normals(), fnormals()

### Community 48 - "charPos"
Cohesion: 0.16
Nodes (19): animateWater(), armDragAt(), charPos(), charState(), checkScene(), drawSubtitle(), floorLift(), focusPos() (+11 more)

### Community 49 - "Model"
Cohesion: 0.17
Nodes (3): hexrgb(), Model, rotm()

### Community 64 - "living_room"
Cohesion: 0.50
Nodes (3): living_room(), frame(), L()

### Community 65 - "school_hallway.py"
Cohesion: 0.50
Nodes (3): hallway(), door_detail(), P()

## Knowledge Gaps
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Files` connect `cast.py` to `Roblox Shorts`, `make_images.py`, `handsome-grandpa/build_script.py`?**
  _High betweenness centrality (0.272) - this node is a cross-community bridge._
- **Should `numpy` be split into smaller, more focused modules?**
  _Cohesion score 0.09370199692780339 - nodes in this community are weakly interconnected._
- **Why does `drawMemory()` connect `cast.py` to `engine.js`, `renderAt`?**
  _High betweenness centrality (0.266) - this node is a cross-community bridge._
- **Should `engine.js` be split into smaller, more focused modules?**
  _Cohesion score 0.03221153846153846 - nodes in this community are weakly interconnected._
- **Why does `tick()` connect `make_images.py` to `math`, `cast.py`?**
  _High betweenness centrality (0.108) - this node is a cross-community bridge._
- **Should `clothkit.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._
- **Should `Roblox Shorts` be split into smaller, more focused modules?**
  _Cohesion score 0.06906906906906907 - nodes in this community are weakly interconnected._