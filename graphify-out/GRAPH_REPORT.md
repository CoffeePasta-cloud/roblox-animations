# Graph Report - roblox-animations  (2027-01-01)

## Corpus Check
- 88 files · ~343,574 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 103 file(s) not represented in the graph (top: .glb 42, .obj 27, .mtl 23)
- WARNING: 103 of 478 files seen (22%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 829 nodes · 1593 edges · 54 communities (40 shown, 14 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 82 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `3e620017`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- numpy
- engine.js
- math
- grandma-photo/build_script.py
- pbr.js
- parseT
- package.json
- make_love_faces.py
- classroom/build_script.py
- poseAt
- Rules
- bedroom/build_script.py
- cast.py
- the-button/build_script.py
- zfight.py
- zfight_babylon.py
- make_friend_outfits.py
- render.mjs
- setup
- Character
- json
- handsome-grandpa/build_script.py
- Rules
- Roblox Shorts
- Rules
- make_images.py
- tts.py
- frameIssues
- dark-hall/build_script.py
- os
- make.mjs
- fbx-to-glb.mjs
- make_hall_env.mjs
- preview.mjs
- make_crack.py
- family-sneeze/build_script.py
- Flashback and love-story kit (from `shorts/grandma-photo/build_script.py`, a 17 s music skit)
- friend_max
- dark_hall
- color-check.py
- sys
- dining-room/build_script.py
- strideWalk
- placeCarried
- faces/README.md
- CLAUDE.md
- .claude/CLAUDE.md
- megacave/README.md
- ultracave/README.md
- render-parallel.sh
- setup.sh
- story.md

## God Nodes (most connected - your core abstractions)
1. `poseAt()` - 27 edges
2. `parseT()` - 21 edges
3. `Part` - 19 edges
4. `renderAt()` - 19 edges
5. `setup()` - 16 edges
6. `tree()` - 15 edges
7. `knitting()` - 14 edges
8. `finish()` - 13 edges
9. `hand()` - 12 edges
10. `write_glb()` - 12 edges

## Surprising Connections (you probably didn't know these)
- `Files` --references--> `at()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → tools/make_crack.py
- `Flashback and love-story kit (from `shorts/grandma-photo/build_script.py`, a 17 s music skit)` --references--> `needle()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → shorts/grandma-photo/build_script.py
- `Flashback and love-story kit (from `shorts/grandma-photo/build_script.py`, a 17 s music skit)` --references--> `heap()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → shorts/grandma-photo/letters_sim.py
- `Flashback and love-story kit (from `shorts/grandma-photo/build_script.py`, a 17 s music skit)` --references--> `simulate()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → shorts/grandma-photo/letters_sim.py
- `Flashback and love-story kit (from `shorts/grandma-photo/build_script.py`, a 17 s music skit)` --references--> `gift_bow()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → tools/make_home_props.py

## Import Cycles
- None detected.

## Communities (54 total, 14 thin omitted)

### Community 0 - "numpy"
Cohesion: 0.06
Nodes (44): main(), load_obj(), main(), tint(), floor(), noise(), plaster(), save() (+36 more)

### Community 1 - "engine.js"
Cohesion: 0.03
Nodes (50): ACC_CACHE, ACCESSORIES, ACTIONS, ALT_TYPES, ANIMS, AUTO_CYCLE, AUTO_TRANS, AUTOFRAME_LOG (+42 more)

### Community 2 - "math"
Cohesion: 0.11
Nodes (24): tv_room(), ball(), gift_bow(), knitting(), stitches(), tree(), tube(), age() (+16 more)

### Community 3 - "grandma-photo/build_script.py"
Cohesion: 0.06
Nodes (18): courtyard(), living_room(), frame(), L(), hallway(), door_detail(), P(), cam() (+10 more)

### Community 4 - "pbr.js"
Cohesion: 0.08
Nodes (13): clamp(), Creature, Ghosts, lin(), Picture, rnd(), stepKeys(), TEX (+5 more)

### Community 5 - "parseT"
Cohesion: 0.13
Nodes (27): activeWord(), blurAt(), curShot(), draw3d(), drawDissolve(), drawEmotes(), drawGhosts(), drawImpact() (+19 more)

### Community 6 - "package.json"
Cohesion: 0.09
Nodes (23): bugs, url, dependencies, babylonjs@^9.38.1, @fontsource/montserrat@^5.3.0, description, devDependencies, three@^0.187.0 (+15 more)

### Community 7 - "make_love_faces.py"
Cohesion: 0.12
Nodes (12): S(), clean(), gap(), load(), mix(), blush(), new(), no_scratches() (+4 more)

### Community 8 - "classroom/build_script.py"
Cohesion: 0.16
Nodes (15): chair(), desk(), dot(), faces(), frame(), hidden(), inside(), P() (+7 more)

### Community 9 - "poseAt"
Cohesion: 0.16
Nodes (23): animateCurtain(), animateWater(), armDragAt(), backIO(), charPos(), charState(), checkContacts(), checkScene() (+15 more)

### Community 10 - "Rules"
Cohesion: 0.09
Nodes (20): caveman, Example output, How to invoke, See also, What it does, 1. Answer first, 2. Kill ceremony, 3. Short word (+12 more)

### Community 11 - "bedroom/build_script.py"
Cohesion: 0.11
Nodes (10): Camera and animation playbook (learned on the bedroom short), Engine reference (camera and animation), script.json, book_flat(), book_up(), box(), dbox(), P() (+2 more)

### Community 12 - "cast.py"
Cohesion: 0.15
Nodes (9): dad(), dad_thumbs_up(), grandpa(), mom(), noob(), skin(), slipper_in_hand(), young_grandpa() (+1 more)

### Community 13 - "the-button/build_script.py"
Cohesion: 0.18
Nodes (8): Main character, accessories, faces, sets, house(), P(), room(), SP(), street(), tree(), window()

### Community 14 - "zfight.py"
Cohesion: 0.22
Nodes (12): dot(), faces(), frame(), hidden(), inside(), quad2d(), rot_x(), rot_y() (+4 more)

### Community 15 - "zfight_babylon.py"
Cohesion: 0.21
Nodes (11): _Ctx, _dot(), _hidden(), _quad2d(), report(), _rot(), _rx(), _ry() (+3 more)

### Community 16 - "make_friend_outfits.py"
Cohesion: 0.16
Nodes (4): Atlas, mia(), mx(), red()

### Community 17 - "render.mjs"
Cohesion: 0.13
Nodes (11): args, build, dir, MIME, require, ROOT, script, seconds (+3 more)

### Community 18 - "setup"
Cohesion: 0.14
Nodes (15): autoTransitions(), buildMoves(), curtainMesh(), focusPos(), glbChunks(), loadAccessory(), loadOutfit(), paperMesh() (+7 more)

### Community 19 - "Character"
Cohesion: 0.14
Nodes (8): Character, femaleTorso(), loadRig(), meshFromSoup(), outfitOf(), readGLB(), roundedBox(), smoothNormals()

### Community 20 - "json"
Cohesion: 0.18
Nodes (3): Mesh, write(), main()

### Community 21 - "handsome-grandpa/build_script.py"
Cohesion: 0.16
Nodes (4): add_set(), framed(), P(), symbol()

### Community 22 - "Rules"
Cohesion: 0.15
Nodes (12): 1. Classical register, 2. Particles carry structure, 3. Each fact once, 4. Payload in original script, 5. Tool runs, 6. Never perform, Floor, megacave (+4 more)

### Community 23 - "Roblox Shorts"
Cohesion: 0.15
Nodes (12): Before a full render: staging check, Before a full render: view check (every frame), Camera recipe (skit; the homework-intro short, `shorts/homework-intro/build_script.py`, uses all of it), Lighting and water (handled by the engine), Make a short, Roblox Shorts, Rules that are already handled (don't re-implement), Setup (once per machine) (+4 more)

### Community 24 - "Rules"
Cohesion: 0.15
Nodes (12): 1. Fragments, 2. One word when one word is enough, 3. Each fact once, 4. Cut conjunctions only when order survives, 5. Tool runs, 6. Never perform, Floor, Persistence (+4 more)

### Community 25 - "make_images.py"
Cohesion: 0.18
Nodes (4): exam(), front(), tick(), write()

### Community 26 - "tts.py"
Cohesion: 0.26
Nodes (6): align_words(), main(), norm(), resample(), trim_silence(), voiced_f0()

### Community 27 - "frameIssues"
Cohesion: 0.30
Nodes (12): assignShows(), autoFrame(), checkView(), debugFrame(), fogged(), frameIssues(), isWater(), ownerOf() (+4 more)

### Community 28 - "dark-hall/build_script.py"
Cohesion: 0.25
Nodes (6): A(), chat(), F(), K(), talk_noob(), talkfaces()

### Community 31 - "make.mjs"
Cohesion: 0.22
Nodes (5): [dir, ...rest], py, ROOT, script, voiced

### Community 32 - "fbx-to-glb.mjs"
Cohesion: 0.22
Nodes (5): buf, mesh, obj, out, [src, dst]

### Community 33 - "make_hall_env.mjs"
Cohesion: 0.22
Nodes (5): hdr, px, require, ROOT, srv

### Community 34 - "preview.mjs"
Cohesion: 0.25
Nodes (5): args, MIME, ROOT, server, used

### Community 35 - "make_crack.py"
Cohesion: 0.32
Nodes (5): blob(), main(), at(), walk(), noise()

### Community 37 - "Flashback and love-story kit (from `shorts/grandma-photo/build_script.py`, a 17 s music skit)"
Cohesion: 0.33
Nodes (4): bow_on(), granny(), young_granny(), Flashback and love-story kit (from `shorts/grandma-photo/build_script.py`, a 17 s music skit)

### Community 38 - "friend_max"
Cohesion: 0.29
Nodes (4): friend_max(), friend_mia(), friend_red(), Dark corridor, PBR lighting and creatures (`shorts/dark-hall/build_script.py`, a 21 s silent horror skit)

### Community 39 - "dark_hall"
Cohesion: 0.43
Nodes (5): dark_hall(), P(), wall(), _door(), _panel()

### Community 42 - "dining-room/build_script.py"
Cohesion: 0.50
Nodes (3): dining_room(), chair(), P()

### Community 43 - "strideWalk"
Cohesion: 0.50
Nodes (5): KEYS_ANIM(), pose(), RUN(), strideWalk(), SWING()

### Community 44 - "placeCarried"
Cohesion: 0.83
Nodes (4): carriedPose(), handFrame(), placeCarried(), rotV()

## Knowledge Gaps
- **14 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Files` connect `cast.py` to `numpy`, `parseT`, `handsome-grandpa/build_script.py`, `Roblox Shorts`, `make_images.py`, `make_crack.py`?**
  _High betweenness centrality (0.343) - this node is a cross-community bridge._
- **Should `numpy` be split into smaller, more focused modules?**
  _Cohesion score 0.061052631578947365 - nodes in this community are weakly interconnected._
- **Why does `drawMemory()` connect `parseT` to `engine.js`, `cast.py`?**
  _High betweenness centrality (0.335) - this node is a cross-community bridge._
- **Should `engine.js` be split into smaller, more focused modules?**
  _Cohesion score 0.031746031746031744 - nodes in this community are weakly interconnected._
- **Why does `tick()` connect `make_images.py` to `math`, `cast.py`?**
  _High betweenness centrality (0.111) - this node is a cross-community bridge._
- **Should `math` be split into smaller, more focused modules?**
  _Cohesion score 0.10784313725490197 - nodes in this community are weakly interconnected._
- **Should `grandma-photo/build_script.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05851063829787234 - nodes in this community are weakly interconnected._