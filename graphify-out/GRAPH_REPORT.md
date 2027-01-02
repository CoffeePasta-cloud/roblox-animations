# Graph Report - roblox-animations  (2027-01-02)

## Corpus Check
- 123 files · ~377,352 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 381 file(s) not represented in the graph (top: .glb 326, .obj 26, .mtl 22)
- WARNING: 381 of 946 files seen (40%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1374 nodes · 2919 edges · 91 communities (60 shown, 31 thin omitted)
- Extraction: 87% EXTRACTED · 13% INFERRED · 0% AMBIGUOUS · INFERRED: 374 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `28f87c9e`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- numpy
- engine.js
- os
- clothkit.py
- Roblox Shorts
- Mesh
- parts.py
- meshkit.py
- Paint
- make_memory_props.py
- lock
- grandma-photo/build_script.py
- the-button/build_script.py
- zfight_babylon.py
- classroom/build_script.py
- Rules
- story.py
- math
- Scene
- super-noob-vs-guest/build_script.py
- heap
- json
- math
- render.mjs
- STORY.md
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
- Files
- stage.py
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
- make_art.py
- fnormals
- .__init__
- lathe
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

## God Nodes (most connected - your core abstractions)
1. `box()` - 37 edges
2. `piece()` - 37 edges
3. `lathe()` - 36 edges
4. `sphere()` - 32 edges
5. `poseAt()` - 30 edges
6. `extrude()` - 30 edges
7. `cyl()` - 29 edges
8. `save()` - 27 edges
9. `noise()` - 26 edges
10. `Scene` - 23 edges

## Surprising Connections (you probably didn't know these)
- `Files` --references--> `dad()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → characters/cast.py
- `Files` --references--> `grandpa()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → characters/cast.py
- `Action kit: street, crash, slow motion (from `shorts/super-noob-vs-guest`, 16:9, 1080p60)` --references--> `stall()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → sets/city/street.py
- `Action kit: street, crash, slow motion (from `shorts/super-noob-vs-guest`, 16:9, 1080p60)` --references--> `PROPS()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → sets/city/street.py
- `Flashback and love-story kit (from `shorts/grandma-photo/build_script.py`, a 17 s music skit)` --references--> `needle()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → shorts/grandma-photo/build_script.py

## Import Cycles
- None detected.

## Communities (91 total, 31 thin omitted)

### Community 0 - "numpy"
Cohesion: 0.07
Nodes (46): ball_path(), bounce_y(), main(), load_obj(), main(), asphalt(), board(), brick() (+38 more)

### Community 1 - "engine.js"
Cohesion: 0.03
Nodes (53): ACC_CACHE, ACCESSORIES, ACTIONS, ALT_TYPES, animateDent(), ANIMS, AUTO_CYCLE, AUTO_TRANS (+45 more)

### Community 2 - "os"
Cohesion: 0.08
Nodes (4): main(), load(), s(), video()

### Community 3 - "clothkit.py"
Cohesion: 0.12
Nodes (8): band(), boot(), breastplate(), fem(), glove(), rlathe(), rrect(), rrect_off()

### Community 4 - "Roblox Shorts"
Cohesion: 0.11
Nodes (18): Before a full render: staging check, Before a full render: view check (every frame), Camera and animation playbook (learned on the bedroom short), Camera recipe (skit; the homework-intro short, `shorts/homework-intro/build_script.py`, uses all of it), Engine reference (camera and animation), Lighting and water (handled by the engine), Make a short, PBR lighting (`"pbr"` in script.json; see `shorts/super-noob-vs-guest/build_script.py`) (+10 more)

### Community 5 - "Mesh"
Cohesion: 0.13
Nodes (3): bigtree(), grid(), Mesh

### Community 6 - "parts.py"
Cohesion: 0.15
Nodes (12): bench(), car(), _font(), glyph(), hydrant(), letters(), postbox(), traffic_light() (+4 more)

### Community 7 - "meshkit.py"
Cohesion: 0.10
Nodes (13): braid(), arch(), circle(), _clip(), fix_out(), frame_arch(), frames(), inside_any() (+5 more)

### Community 8 - "Paint"
Cohesion: 0.13
Nodes (3): Paint, texmap(), Wardrobe

### Community 9 - "make_memory_props.py"
Cohesion: 0.17
Nodes (14): PROPS(), age(), blossom(), envelope(), face4(), finish(), heart(), heart_xy() (+6 more)

### Community 10 - "lock"
Cohesion: 0.15
Nodes (14): beard(), brows(), flow(), gorget(), hairline(), yb(), headr(), knee() (+6 more)

### Community 11 - "grandma-photo/build_script.py"
Cohesion: 0.15
Nodes (7): courtyard(), hallway(), door_detail(), P(), door_angle(), out_back(), zcheck()

### Community 12 - "the-button/build_script.py"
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

### Community 16 - "story.py"
Cohesion: 0.10
Nodes (25): box(), bin_(), adstand(), alley(), armchair(), beam(), binny(), blox() (+17 more)

### Community 17 - "math"
Cohesion: 0.18
Nodes (11): ball(), gift_bow(), knitting(), stitches(), tree(), tube(), bow(), flat() (+3 more)

### Community 19 - "super-noob-vs-guest/build_script.py"
Cohesion: 0.06
Nodes (19): act(), arm(), body(), body_root(), faces(), gap(), head_to(), left_foot() (+11 more)

### Community 20 - "heap"
Cohesion: 0.13
Nodes (5): compact(), heap(), mound(), simulate(), run()

### Community 21 - "json"
Cohesion: 0.10
Nodes (5): Mesh, write(), main(), main(), words()

### Community 22 - "math"
Cohesion: 0.13
Nodes (9): living_room(), frame(), L(), park(), P(), tree(), tv_room(), cam() (+1 more)

### Community 23 - "render.mjs"
Cohesion: 0.05
Nodes (29): [dir, ...rest], b, [dir, pos, out, t], py, ROOT, script, voiced, MIME (+21 more)

### Community 24 - "STORY.md"
Cohesion: 0.07
Nodes (27): 10. The fight (1:40), 11. The signs (1:00), 12. Three weeks later (0:50), 13. The cage (1:20), 14. The right way (0:50), 15. One kick (1:10), 16. The last save (0:45), 1. The truck (1:05) (+19 more)

### Community 25 - "renderAt"
Cohesion: 0.13
Nodes (21): activeWord(), blend(), blurAt(), curShot(), draw3d(), drawDissolve(), drawMemory(), drawSkitText() (+13 more)

### Community 26 - "zfight.py"
Cohesion: 0.22
Nodes (12): dot(), faces(), frame(), hidden(), inside(), quad2d(), rot_x(), rot_y() (+4 more)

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

### Community 31 - "cafe.py"
Cohesion: 0.14
Nodes (18): build(), front(), inside(), outside(), piece(), polys(), roof(), shopfront() (+10 more)

### Community 32 - "tts.py"
Cohesion: 0.24
Nodes (6): align_words(), main(), norm(), resample(), trim_silence(), voiced_f0()

### Community 33 - "make_slipper.py"
Cohesion: 0.22
Nodes (17): build_sole(), ring_y(), side(), arch(), half_widths(), img_bytes(), interp(), main() (+9 more)

### Community 34 - "Atlas"
Cohesion: 0.12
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

### Community 38 - "mats.py"
Cohesion: 0.14
Nodes (10): M(), O(), P(), dining_room(), chair(), P(), cape(), cloth() (+2 more)

### Community 39 - "box"
Cohesion: 0.14
Nodes (12): fine(), img(), body(), sidepanel(), fender(), lamp(), loose(), prism() (+4 more)

### Community 40 - "frameIssues"
Cohesion: 0.22
Nodes (15): assignShows(), autoFrame(), checkContacts(), checkView(), debugFrame(), debugParts(), fogged(), frameIssues() (+7 more)

### Community 41 - "extrude"
Cohesion: 0.24
Nodes (7): back(), sides(), awning(), wall(), window(), building(), bay()

### Community 42 - "make_phone.py"
Cohesion: 0.23
Nodes (8): box(), build(), flat(), main(), png(), screen_tex(), emit(), write_glb()

### Community 43 - "bedroom.py"
Cohesion: 0.28
Nodes (4): book_flat(), book_up(), dbox(), P()

### Community 44 - "Files"
Cohesion: 0.22
Nodes (6): mom(), noob(), Files, framed(), P(), symbol()

### Community 45 - "stage.py"
Cohesion: 0.13
Nodes (6): path(), top(), cape(), ease(), guest(), noob()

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
Cohesion: 0.09
Nodes (5): dad_thumbs_up(), slipper_in_hand(), L(), P(), add_set()

### Community 51 - "skin"
Cohesion: 0.15
Nodes (9): bow_on(), dad(), grandpa(), granny(), skin(), young_grandpa(), young_granny(), Flashback and love-story kit (from `shorts/grandma-photo/build_script.py`, a 17 s music skit) (+1 more)

### Community 63 - "make_art.py"
Cohesion: 0.29
Nodes (9): cut(), fit(), flat(), card(), lower(), font(), paste(), rays() (+1 more)

### Community 64 - "fnormals"
Cohesion: 0.24
Nodes (4): skirt(), boxuv(), corner_normals(), fnormals()

### Community 65 - ".__init__"
Cohesion: 0.15
Nodes (19): build(), ball(), lamp_post(), planter(), tree(), bag2(), cat_(), meteor() (+11 more)

### Community 66 - "lathe"
Cohesion: 0.25
Nodes (7): bowl(), can(), fountain(), glasscup(), plate(), lathe(), torus()

### Community 67 - "sheet"
Cohesion: 0.25
Nodes (4): umbrella(), cloth(), cloth_ball(), sheet()

### Community 68 - "box"
Cohesion: 0.29
Nodes (3): buckle(), box(), hull_box()

### Community 69 - "scripts"
Cohesion: 0.50
Nodes (4): scripts, make, render, setup

### Community 70 - "street.py"
Cohesion: 0.08
Nodes (8): Action kit: street, crash, slow motion (from `shorts/super-noob-vs-guest`, 16:9, 1080p60), jmesh(), CAFE_PROPS(), needle(), clear(), sw(), toss(), grip()

### Community 71 - "repository"
Cohesion: 0.67
Nodes (3): repository, type, url

## Knowledge Gaps
- **31 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Files` connect `Files` to `Roblox Shorts`, `renderAt`, `make_images.py`, `skin`?**
  _High betweenness centrality (0.196) - this node is a cross-community bridge._
- **Are the 33 inferred relationships involving `box()` (e.g. with `back()` and `inside()`) actually correct?**
  _`box()` has 33 INFERRED edges - model-reasoned connections that need verification._
- **Should `numpy` be split into smaller, more focused modules?**
  _Cohesion score 0.0745814307458143 - nodes in this community are weakly interconnected._
- **Why does `drawMemory()` connect `renderAt` to `engine.js`, `parseT`, `Files`?**
  _High betweenness centrality (0.192) - this node is a cross-community bridge._
- **Should `engine.js` be split into smaller, more focused modules?**
  _Cohesion score 0.03173076923076923 - nodes in this community are weakly interconnected._
- **Why does `tick()` connect `make_images.py` to `math`, `Files`?**
  _High betweenness centrality (0.072) - this node is a cross-community bridge._
- **Should `os` be split into smaller, more focused modules?**
  _Cohesion score 0.08199643493761141 - nodes in this community are weakly interconnected._