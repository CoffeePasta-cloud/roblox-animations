# Graph Report - roblox-animations  (2027-01-02)

## Corpus Check
- 124 files · ~379,233 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 381 file(s) not represented in the graph (top: .glb 326, .obj 26, .mtl 22)
- WARNING: 381 of 950 files seen (40%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1385 nodes · 2931 edges · 100 communities (56 shown, 44 thin omitted)
- Extraction: 87% EXTRACTED · 13% INFERRED · 0% AMBIGUOUS · INFERRED: 371 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `714da359`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- numpy
- engine.js
- os
- clothkit.py
- Roblox Shorts
- Mesh
- box
- meshkit.py
- Paint
- math
- lock
- grandma-photo/build_script.py
- the-button/build_script.py
- zfight_babylon.py
- classroom/build_script.py
- Rules
- story.py
- pil
- Scene
- super-noob-vs-guest/build_script.py
- heap
- json
- Flashback and love-story kit (from `shorts/grandma-photo/build_script.py`, a 17 s music skit)
- render.mjs
- STORY.md
- renderAt
- handsome-grandpa/build_script.py
- package.json
- setup
- parseT
- .constructor
- extrude
- tts.py
- s02.py
- Atlas
- Rules
- Rules
- random
- mats.py
- box
- frameIssues
- dad_swing
- sys
- bedroom.py
- fnormals
- under
- make_crack.py
- dependencies
- charPos
- Model
- handsome-grandpa/build_script.py
- skin
- faces/README.md
- CLAUDE.md
- .claude/CLAUDE.md
- megacave/README.md
- ultracave/README.md
- render-parallel.sh
- setup.sh
- story.md
- act
- join.sh
- street.py
- cape.py
- sheet
- box
- scripts
- street.py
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
- bounce_y
- body
- MAP_W
- head_to
- left_foot
- leg
- lying
- V

## God Nodes (most connected - your core abstractions)
1. `piece()` - 37 edges
2. `lathe()` - 35 edges
3. `sphere()` - 32 edges
4. `poseAt()` - 30 edges
5. `extrude()` - 29 edges
6. `cyl()` - 29 edges
7. `save()` - 27 edges
8. `noise()` - 26 edges
9. `Scene` - 23 edges
10. `box()` - 23 edges

## Surprising Connections (you probably didn't know these)
- `Action kit: street, crash, slow motion (from `shorts/super-noob-vs-guest`, 16:9, 1080p60)` --references--> `stall()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → sets/city/street.py
- `Action kit: street, crash, slow motion (from `shorts/super-noob-vs-guest`, 16:9, 1080p60)` --references--> `PROPS()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → sets/city/street.py
- `Action kit: street, crash, slow motion (from `shorts/super-noob-vs-guest`, 16:9, 1080p60)` --references--> `clear()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → shorts/super-noob-vs-guest/build_script.py
- `Files` --references--> `drawMemory()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → src/engine.js
- `Flashback and love-story kit (from `shorts/grandma-photo/build_script.py`, a 17 s music skit)` --references--> `blush()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → tools/make_love_faces.py

## Import Cycles
- None detected.

## Communities (100 total, 44 thin omitted)

### Community 0 - "numpy"
Cohesion: 0.08
Nodes (43): main(), load_obj(), main(), asphalt(), board(), brick(), checker(), corrugated() (+35 more)

### Community 1 - "engine.js"
Cohesion: 0.03
Nodes (53): ACC_CACHE, ACCESSORIES, ACTIONS, ALT_TYPES, animateDent(), ANIMS, AUTO_CYCLE, AUTO_TRANS (+45 more)

### Community 2 - "os"
Cohesion: 0.20
Nodes (4): main(), load(), s(), video()

### Community 3 - "clothkit.py"
Cohesion: 0.12
Nodes (8): band(), boot(), breastplate(), fem(), glove(), rlathe(), rrect(), rrect_off()

### Community 4 - "Roblox Shorts"
Cohesion: 0.12
Nodes (16): Action kit: street, crash, slow motion (from `shorts/super-noob-vs-guest`, 16:9, 1080p60), Before a full render: staging check, Before a full render: view check (every frame), Camera recipe (skit; the homework-intro short, `shorts/homework-intro/build_script.py`, uses all of it), Lighting and water (handled by the engine), Make a short, PBR lighting (`"pbr"` in script.json; see `shorts/super-noob-vs-guest/build_script.py`), Roblox Shorts (+8 more)

### Community 6 - "box"
Cohesion: 0.16
Nodes (20): build(), ball(), bench(), bin_(), car(), _font(), glyph(), hydrant() (+12 more)

### Community 7 - "meshkit.py"
Cohesion: 0.10
Nodes (13): braid(), arch(), circle(), _clip(), fix_out(), frame_arch(), frames(), inside_any() (+5 more)

### Community 8 - "Paint"
Cohesion: 0.13
Nodes (3): Paint, texmap(), Wardrobe

### Community 9 - "math"
Cohesion: 0.06
Nodes (55): PROPS(), living_room(), frame(), L(), cam(), kneel(), ball(), gift_bow() (+47 more)

### Community 10 - "lock"
Cohesion: 0.15
Nodes (14): beard(), brows(), flow(), gorget(), hairline(), yb(), headr(), knee() (+6 more)

### Community 11 - "grandma-photo/build_script.py"
Cohesion: 0.16
Nodes (6): hallway(), door_detail(), P(), door_angle(), out_back(), zcheck()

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

### Community 16 - "story.py"
Cohesion: 0.09
Nodes (36): adstand(), armchair(), bag2(), beam(), bench2(), binny(), blox(), blox_off() (+28 more)

### Community 20 - "heap"
Cohesion: 0.13
Nodes (5): compact(), heap(), mound(), simulate(), run()

### Community 21 - "json"
Cohesion: 0.15
Nodes (3): Mesh, write(), main()

### Community 22 - "Flashback and love-story kit (from `shorts/grandma-photo/build_script.py`, a 17 s music skit)"
Cohesion: 0.25
Nodes (5): bow_on(), granny(), young_granny(), Flashback and love-story kit (from `shorts/grandma-photo/build_script.py`, a 17 s music skit), needle()

### Community 23 - "render.mjs"
Cohesion: 0.05
Nodes (29): [dir, ...rest], b, [dir, pos, out, t], py, ROOT, script, voiced, MIME (+21 more)

### Community 24 - "STORY.md"
Cohesion: 0.07
Nodes (27): 10. The fight (1:40), 11. The signs (1:00), 12. Three weeks later (0:50), 13. The cage (1:20), 14. The right way (0:50), 15. One kick (1:10), 16. The last save (0:45), 1. The truck (1:05) (+19 more)

### Community 25 - "renderAt"
Cohesion: 0.13
Nodes (21): activeWord(), blend(), blurAt(), curShot(), draw3d(), drawDissolve(), drawMemory(), drawSkitText() (+13 more)

### Community 26 - "handsome-grandpa/build_script.py"
Cohesion: 0.09
Nodes (17): tv_room(), add_set(), framed(), P(), symbol(), dot(), faces(), frame() (+9 more)

### Community 27 - "package.json"
Cohesion: 0.18
Nodes (11): bugs, url, description, devDependencies, three@^0.187.0, homepage, name, private (+3 more)

### Community 28 - "setup"
Cohesion: 0.12
Nodes (20): autoTransitions(), buildMoves(), curtainMesh(), glbChunks(), loadAccessory(), loadOutfit(), makeBits(), paperMesh() (+12 more)

### Community 29 - "parseT"
Cohesion: 0.22
Nodes (13): carriedPose(), drawEmotes(), drawImpact(), drawOverlays(), drawStar(), easeOutBack(), handFrame(), impactOf() (+5 more)

### Community 30 - ".constructor"
Cohesion: 0.12
Nodes (11): Character, femaleTorso(), kitMaterial(), kitMesh(), kitTex(), loadRig(), meshFromSoup(), outfitOf() (+3 more)

### Community 31 - "extrude"
Cohesion: 0.11
Nodes (22): back(), build(), front(), inside(), outside(), piece(), polys(), roof() (+14 more)

### Community 32 - "tts.py"
Cohesion: 0.26
Nodes (6): align_words(), main(), norm(), resample(), trim_silence(), voiced_f0()

### Community 33 - "s02.py"
Cohesion: 0.18
Nodes (7): guest_at(), held(), rock_at(), rock_rot(), path(), top(), ease()

### Community 34 - "Atlas"
Cohesion: 0.12
Nodes (5): Atlas, barista(), kid(), red(), seller()

### Community 35 - "Rules"
Cohesion: 0.15
Nodes (12): 1. Classical register, 2. Particles carry structure, 3. Each fact once, 4. Payload in original script, 5. Tool runs, 6. Never perform, Floor, megacave (+4 more)

### Community 36 - "Rules"
Cohesion: 0.15
Nodes (12): 1. Fragments, 2. One word when one word is enough, 3. Each fact once, 4. Cut conjunctions only when order survives, 5. Tool runs, 6. Never perform, Floor, Persistence (+4 more)

### Community 37 - "random"
Cohesion: 0.08
Nodes (17): courtyard(), park(), P(), tree(), exam(), front(), tick(), write() (+9 more)

### Community 38 - "mats.py"
Cohesion: 0.19
Nodes (9): M(), O(), P(), dining_room(), chair(), P(), cloth(), T() (+1 more)

### Community 39 - "box"
Cohesion: 0.13
Nodes (14): box(), fine(), img(), postbox(), body(), sidepanel(), fender(), lamp() (+6 more)

### Community 40 - "frameIssues"
Cohesion: 0.22
Nodes (15): assignShows(), autoFrame(), checkContacts(), checkView(), debugFrame(), debugParts(), fogged(), frameIssues() (+7 more)

### Community 41 - "dad_swing"
Cohesion: 0.33
Nodes (5): Camera and animation playbook (learned on the bedroom short), Engine reference (camera and animation), script.json, dad_on_door(), dad_swing()

### Community 42 - "sys"
Cohesion: 0.24
Nodes (3): hue(), main(), words()

### Community 43 - "bedroom.py"
Cohesion: 0.28
Nodes (4): book_flat(), book_up(), dbox(), P()

### Community 44 - "fnormals"
Cohesion: 0.20
Nodes (4): skirt(), boxuv(), corner_normals(), fnormals()

### Community 45 - "under"
Cohesion: 0.25
Nodes (6): arm(), gap(), meet(), solve(), under(), d()

### Community 46 - "make_crack.py"
Cohesion: 0.32
Nodes (4): blob(), main(), walk(), noise()

### Community 47 - "dependencies"
Cohesion: 0.15
Nodes (13): dependencies, babylonjs@^9.38.1, @fontsource/pacifico@^6.0.2, @fontsource/permanent-marker@^6.0.0, @fontsource/playfair-display@^6.0.2, @fontsource/rye@^6.0.0, @fontsource/satisfy@^6.0.0, babylonjs (+5 more)

### Community 48 - "charPos"
Cohesion: 0.13
Nodes (27): animateBits(), animateCurtain(), animateWater(), armDragAt(), backIO(), charPos(), charState(), checkScene() (+19 more)

### Community 49 - "Model"
Cohesion: 0.17
Nodes (3): hexrgb(), Model, rotm()

### Community 50 - "handsome-grandpa/build_script.py"
Cohesion: 0.10
Nodes (4): dad_thumbs_up(), slipper_in_hand(), L(), P()

### Community 51 - "skin"
Cohesion: 0.17
Nodes (8): dad(), grandpa(), mom(), noob(), skin(), young_grandpa(), Files, person()

### Community 63 - "act"
Cohesion: 0.40
Nodes (3): act(), faces(), track()

### Community 65 - "street.py"
Cohesion: 0.22
Nodes (8): block(), backdrop(), bag(), build(), building(), bay(), ground(), stall()

### Community 67 - "sheet"
Cohesion: 0.18
Nodes (6): bigtree(), cloth(), hood(), room(), grid(), sheet()

### Community 68 - "box"
Cohesion: 0.29
Nodes (3): buckle(), box(), hull_box()

### Community 69 - "scripts"
Cohesion: 0.50
Nodes (4): scripts, make, render, setup

### Community 70 - "street.py"
Cohesion: 0.10
Nodes (7): jmesh(), sw(), toss(), cape(), guest(), noob(), grip()

### Community 71 - "repository"
Cohesion: 0.67
Nodes (3): repository, type, url

### Community 91 - "bounce_y"
Cohesion: 0.50
Nodes (3): ball_path(), bounce_y(), hand()

## Knowledge Gaps
- **44 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Files` connect `skin` to `Roblox Shorts`, `renderAt`, `handsome-grandpa/build_script.py`, `random`?**
  _High betweenness centrality (0.176) - this node is a cross-community bridge._
- **Should `numpy` be split into smaller, more focused modules?**
  _Cohesion score 0.0814151747655584 - nodes in this community are weakly interconnected._
- **Why does `drawMemory()` connect `renderAt` to `engine.js`, `parseT`, `skin`?**
  _High betweenness centrality (0.172) - this node is a cross-community bridge._
- **Should `engine.js` be split into smaller, more focused modules?**
  _Cohesion score 0.03173076923076923 - nodes in this community are weakly interconnected._
- **Why does `tick()` connect `random` to `math`, `skin`?**
  _High betweenness centrality (0.065) - this node is a cross-community bridge._
- **Should `clothkit.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11764705882352941 - nodes in this community are weakly interconnected._
- **Should `Roblox Shorts` be split into smaller, more focused modules?**
  _Cohesion score 0.11764705882352941 - nodes in this community are weakly interconnected._