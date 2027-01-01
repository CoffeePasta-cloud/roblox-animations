# Graph Report - roblox-animations  (2027-01-01)

## Corpus Check
- 98 files · ~347,358 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 330 file(s) not represented in the graph (top: .glb 276, .obj 26, .mtl 22)
- WARNING: 330 of 791 files seen (42%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1104 nodes · 2367 edges · 63 communities (47 shown, 16 thin omitted)
- Extraction: 88% EXTRACTED · 12% INFERRED · 0% AMBIGUOUS · INFERRED: 280 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `4e6f1346`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- numpy
- engine.js
- cast.py
- clothkit.py
- Roblox Shorts
- Mesh
- .__init__
- meshkit.py
- Paint
- make_memory_props.py
- extrude
- grandma-photo/build_script.py
- make_love_faces.py
- zfight_babylon.py
- classroom/build_script.py
- Rules
- os
- poseAt
- make_home_props.py
- super-noob-vs-guest/build_script.py
- make_slipper.py
- json
- math
- render.mjs
- body
- renderAt
- zfight.py
- package.json
- setup
- parseT
- .constructor
- make_phone.py
- tts.py
- lathe
- Atlas
- Rules
- Rules
- make_images.py
- mat
- bedroom/build_script.py
- frameIssues
- make.mjs
- fbx-to-glb.mjs
- bedroom.py
- handsome-grandpa/build_script.py
- make_book.py
- make_crack.py
- build
- strideWalk
- scripts
- glyph
- repository
- faces/README.md
- CLAUDE.md
- .claude/CLAUDE.md
- megacave/README.md
- ultracave/README.md
- render-parallel.sh
- setup.sh
- story.md

## God Nodes (most connected - your core abstractions)
1. `poseAt()` - 28 edges
2. `extrude()` - 28 edges
3. `box()` - 27 edges
4. `save()` - 27 edges
5. `lathe()` - 27 edges
6. `noise()` - 26 edges
7. `sphere()` - 21 edges
8. `cyl()` - 20 edges
9. `parseT()` - 19 edges
10. `Part` - 19 edges

## Surprising Connections (you probably didn't know these)
- `Action kit: street, crash, slow motion (from `shorts/super-noob-vs-guest`, 16:9, 1080p60)` --references--> `stall()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → sets/city/street.py
- `Action kit: street, crash, slow motion (from `shorts/super-noob-vs-guest`, 16:9, 1080p60)` --references--> `PROPS()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → sets/city/street.py
- `Flashback and love-story kit (from `shorts/grandma-photo/build_script.py`, a 17 s music skit)` --references--> `needle()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → shorts/grandma-photo/build_script.py
- `Files` --references--> `tick()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → shorts/handsome-grandpa/make_images.py
- `Action kit: street, crash, slow motion (from `shorts/super-noob-vs-guest`, 16:9, 1080p60)` --references--> `clear()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → shorts/super-noob-vs-guest/build_script.py

## Import Cycles
- None detected.

## Communities (63 total, 16 thin omitted)

### Community 0 - "numpy"
Cohesion: 0.07
Nodes (54): bell(), bounce(), drone(), flt(), glide(), load(), noise(), pluck() (+46 more)

### Community 1 - "engine.js"
Cohesion: 0.03
Nodes (50): ACC_CACHE, ACCESSORIES, ACTIONS, ALT_TYPES, animateDent(), ANIMS, AUTO_CYCLE, AUTO_TRANS (+42 more)

### Community 2 - "cast.py"
Cohesion: 0.06
Nodes (21): bow_on(), dad(), dad_thumbs_up(), grandpa(), granny(), mom(), noob(), skin() (+13 more)

### Community 3 - "clothkit.py"
Cohesion: 0.07
Nodes (23): band(), beard(), boot(), breastplate(), brows(), fem(), flow(), glove() (+15 more)

### Community 4 - "Roblox Shorts"
Cohesion: 0.06
Nodes (29): Action kit: street, crash, slow motion (from `shorts/super-noob-vs-guest`, 16:9, 1080p60), Before a full render: staging check, Before a full render: view check (every frame), Camera and animation playbook (learned on the bedroom short), Camera recipe (skit; the homework-intro short, `shorts/homework-intro/build_script.py`, uses all of it), Engine reference (camera and animation), Lighting and water (handled by the engine), Main character, accessories, faces, sets (+21 more)

### Community 5 - "Mesh"
Cohesion: 0.06
Nodes (9): boxuv(), _clip(), corner_normals(), fnormals(), hexrgb(), inside_any(), Mesh, Model (+1 more)

### Community 6 - ".__init__"
Cohesion: 0.14
Nodes (24): box(), outside(), ball(), bench(), bin_(), block(), car(), chair() (+16 more)

### Community 7 - "meshkit.py"
Cohesion: 0.08
Nodes (17): braid(), buckle(), arch(), box(), circle(), fix_out(), frame_arch(), frames() (+9 more)

### Community 8 - "Paint"
Cohesion: 0.13
Nodes (3): Paint, texmap(), Wardrobe

### Community 9 - "make_memory_props.py"
Cohesion: 0.17
Nodes (14): PROPS(), age(), blossom(), envelope(), face4(), finish(), heart(), heart_xy() (+6 more)

### Community 10 - "extrude"
Cohesion: 0.13
Nodes (13): back(), build(), front(), piece(), polys(), shopfront(), sides(), slab() (+5 more)

### Community 11 - "grandma-photo/build_script.py"
Cohesion: 0.11
Nodes (8): courtyard(), hallway(), door_detail(), P(), door_angle(), needle(), out_back(), grip()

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

### Community 17 - "poseAt"
Cohesion: 0.16
Nodes (22): animateBits(), animateCurtain(), animateWater(), armDragAt(), backIO(), charPos(), charState(), checkContacts() (+14 more)

### Community 18 - "make_home_props.py"
Cohesion: 0.18
Nodes (11): ball(), gift_bow(), knitting(), stitches(), tree(), tube(), bow(), flat() (+3 more)

### Community 19 - "super-noob-vs-guest/build_script.py"
Cohesion: 0.11
Nodes (8): act(), ball_path(), body_root(), faces(), MAP_W(), SHOT(), track(), V()

### Community 20 - "make_slipper.py"
Cohesion: 0.22
Nodes (17): build_sole(), ring_y(), side(), arch(), half_widths(), img_bytes(), interp(), main() (+9 more)

### Community 21 - "json"
Cohesion: 0.17
Nodes (3): main(), main(), words()

### Community 22 - "math"
Cohesion: 0.13
Nodes (9): living_room(), frame(), L(), park(), P(), tree(), tv_room(), cam() (+1 more)

### Community 23 - "render.mjs"
Cohesion: 0.11
Nodes (11): args, build, dir, MIME, require, ROOT, script, seconds (+3 more)

### Community 24 - "body"
Cohesion: 0.18
Nodes (9): fine(), img(), body(), sidepanel(), fender(), lamp(), loose(), prism() (+1 more)

### Community 25 - "renderAt"
Cohesion: 0.15
Nodes (19): activeWord(), blend(), blurAt(), curShot(), draw3d(), drawDissolve(), drawMemory(), drawSkitText() (+11 more)

### Community 26 - "zfight.py"
Cohesion: 0.22
Nodes (12): dot(), faces(), frame(), hidden(), inside(), quad2d(), rot_x(), rot_y() (+4 more)

### Community 27 - "package.json"
Cohesion: 0.14
Nodes (16): bugs, url, dependencies, babylonjs@^9.38.1, @fontsource/montserrat@^5.3.0, description, devDependencies, three@^0.187.0 (+8 more)

### Community 28 - "setup"
Cohesion: 0.14
Nodes (16): autoTransitions(), buildMoves(), curtainMesh(), focusPos(), glbChunks(), loadAccessory(), loadOutfit(), makeBits() (+8 more)

### Community 29 - "parseT"
Cohesion: 0.20
Nodes (14): carriedPose(), drawEmotes(), drawImpact(), drawOverlays(), drawStar(), easeOutBack(), handFrame(), impactOf() (+6 more)

### Community 30 - ".constructor"
Cohesion: 0.13
Nodes (10): Character, femaleTorso(), kitMaterial(), kitMesh(), kitTex(), loadRig(), meshFromSoup(), readGLB() (+2 more)

### Community 31 - "make_phone.py"
Cohesion: 0.23
Nodes (8): box(), build(), flat(), main(), png(), screen_tex(), emit(), write_glb()

### Community 32 - "tts.py"
Cohesion: 0.22
Nodes (7): align_words(), main(), norm(), resample(), trim_silence(), voiced_f0(), zcheck()

### Community 33 - "lathe"
Cohesion: 0.27
Nodes (9): inside(), roof(), saucer_cup(), mug(), table(), wheel(), cyl(), lathe() (+1 more)

### Community 34 - "Atlas"
Cohesion: 0.15
Nodes (4): Atlas, kid(), red(), seller()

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
Cohesion: 0.19
Nodes (9): M(), O(), P(), dining_room(), chair(), P(), cloth(), T() (+1 more)

### Community 40 - "frameIssues"
Cohesion: 0.30
Nodes (12): assignShows(), autoFrame(), checkView(), debugFrame(), fogged(), frameIssues(), isWater(), ownerOf() (+4 more)

### Community 41 - "make.mjs"
Cohesion: 0.22
Nodes (5): [dir, ...rest], py, ROOT, script, voiced

### Community 42 - "fbx-to-glb.mjs"
Cohesion: 0.22
Nodes (5): buf, mesh, obj, out, [src, dst]

### Community 43 - "bedroom.py"
Cohesion: 0.28
Nodes (4): book_flat(), book_up(), dbox(), P()

### Community 46 - "make_crack.py"
Cohesion: 0.32
Nodes (4): blob(), main(), walk(), noise()

### Community 48 - "strideWalk"
Cohesion: 0.50
Nodes (5): KEYS_ANIM(), pose(), RUN(), strideWalk(), SWING()

### Community 49 - "scripts"
Cohesion: 0.50
Nodes (4): scripts, make, render, setup

### Community 50 - "glyph"
Cohesion: 0.50
Nodes (3): _font(), glyph(), letters()

### Community 51 - "repository"
Cohesion: 0.67
Nodes (3): repository, type, url

## Knowledge Gaps
- **16 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Files` connect `cast.py` to `Roblox Shorts`, `renderAt`, `make_images.py`?**
  _High betweenness centrality (0.268) - this node is a cross-community bridge._
- **Should `numpy` be split into smaller, more focused modules?**
  _Cohesion score 0.06641198942109904 - nodes in this community are weakly interconnected._
- **Why does `drawMemory()` connect `renderAt` to `engine.js`, `cast.py`, `parseT`?**
  _High betweenness centrality (0.264) - this node is a cross-community bridge._
- **Should `engine.js` be split into smaller, more focused modules?**
  _Cohesion score 0.03333333333333333 - nodes in this community are weakly interconnected._
- **Why does `tick()` connect `make_images.py` to `cast.py`, `math`?**
  _High betweenness centrality (0.105) - this node is a cross-community bridge._
- **Should `cast.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05551020408163265 - nodes in this community are weakly interconnected._
- **Should `clothkit.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07308970099667775 - nodes in this community are weakly interconnected._