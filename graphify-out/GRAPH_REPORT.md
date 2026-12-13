# Graph Report - roblox-animations  (2026-12-13)

## Corpus Check
- 37 files · ~99,035 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 52 file(s) not represented in the graph (top: .obj 18, .glb 17, .mtl 14)
- WARNING: 52 of 134 files seen (39%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 405 nodes · 660 edges · 25 communities (18 shown, 7 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 19 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `4296b3d3`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- engine.js
- make_slipper.py
- tts.py
- render.mjs
- bedroom/build_script.py
- package.json
- classroom/build_script.py
- Rules
- math
- the-button/build_script.py
- poseAt
- Rules
- Rules
- .constructor
- frameIssues
- setup
- make_crack.py
- renderAt
- CLAUDE.md
- .claude/CLAUDE.md
- megacave/README.md
- ultracave/README.md
- render-parallel.sh
- setup.sh
- story.md

## God Nodes (most connected - your core abstractions)
1. `Roblox Shorts` - 14 edges
2. `poseAt()` - 13 edges
3. `setup()` - 12 edges
4. `main()` - 11 edges
5. `frameIssues()` - 11 edges
6. `main()` - 11 edges
7. `charPos()` - 10 edges
8. `build_sole()` - 10 edges
9. `Rules` - 10 edges
10. `viewProblems()` - 9 edges

## Surprising Connections (you probably didn't know these)
- `script.json` --references--> `dad_swing()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → shorts/bedroom/build_script.py
- `Main character, accessories, faces, sets` --references--> `window()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → shorts/the-button/build_script.py
- `Main character, accessories, faces, sets` --references--> `house()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → shorts/the-button/build_script.py
- `Main character, accessories, faces, sets` --references--> `tree()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → shorts/the-button/build_script.py
- `Main character, accessories, faces, sets` --references--> `street()`  [INFERRED]
  .claude/skills/roblox-shorts/SKILL.md → shorts/the-button/build_script.py

## Import Cycles
- None detected.

## Communities (25 total, 7 thin omitted)

### Community 0 - "engine.js"
Cohesion: 0.04
Nodes (36): ACC_CACHE, ACCESSORIES, ACTIONS, ALT_TYPES, ANIMS, AUTO_CYCLE, AUTOFRAME_LOG, CAPTION_STYLES (+28 more)

### Community 1 - "make_slipper.py"
Cohesion: 0.12
Nodes (24): load_obj(), main(), build_sole(), ring_y(), side(), build_strap(), arch(), half_widths() (+16 more)

### Community 2 - "tts.py"
Cohesion: 0.10
Nodes (11): main(), align_words(), main(), norm(), resample(), trim_silence(), voiced_f0(), hue() (+3 more)

### Community 3 - "render.mjs"
Cohesion: 0.06
Nodes (21): [dir, ...rest], py, ROOT, script, voiced, args, build, dir (+13 more)

### Community 4 - "bedroom/build_script.py"
Cohesion: 0.08
Nodes (20): Before a full render: staging check, Before a full render: view check (every frame), Files, Lighting and water (handled by the engine), Make a short, Roblox Shorts, Rules that are already handled (don't re-implement), script.json (+12 more)

### Community 5 - "package.json"
Cohesion: 0.09
Nodes (23): bugs, url, dependencies, babylonjs@^9.38.1, @fontsource/montserrat@^5.3.0, description, devDependencies, three@^0.187.0 (+15 more)

### Community 6 - "classroom/build_script.py"
Cohesion: 0.16
Nodes (15): chair(), desk(), dot(), faces(), frame(), hidden(), inside(), P() (+7 more)

### Community 7 - "Rules"
Cohesion: 0.09
Nodes (20): caveman, Example output, How to invoke, See also, What it does, 1. Answer first, 2. Kill ceremony, 3. Short word (+12 more)

### Community 8 - "math"
Cohesion: 0.21
Nodes (11): _Ctx, _dot(), _hidden(), _quad2d(), report(), _rot(), _rx(), _ry() (+3 more)

### Community 9 - "the-button/build_script.py"
Cohesion: 0.18
Nodes (8): Main character, accessories, faces, sets, house(), P(), room(), SP(), street(), tree(), window()

### Community 10 - "poseAt"
Cohesion: 0.27
Nodes (14): animateWater(), charPos(), charState(), checkContacts(), checkScene(), debugParts(), floorLift(), focusPos() (+6 more)

### Community 11 - "Rules"
Cohesion: 0.15
Nodes (12): 1. Classical register, 2. Particles carry structure, 3. Each fact once, 4. Payload in original script, 5. Tool runs, 6. Never perform, Floor, megacave (+4 more)

### Community 12 - "Rules"
Cohesion: 0.15
Nodes (12): 1. Fragments, 2. One word when one word is enough, 3. Each fact once, 4. Cut conjunctions only when order survives, 5. Tool runs, 6. Never perform, Floor, Persistence (+4 more)

### Community 13 - ".constructor"
Cohesion: 0.17
Nodes (8): Character, femaleTorso(), loadRig(), meshFromSoup(), outfitOf(), readGLB(), roundedBox(), smoothNormals()

### Community 14 - "frameIssues"
Cohesion: 0.30
Nodes (12): assignShows(), autoFrame(), checkView(), debugFrame(), fogged(), frameIssues(), isWater(), ownerOf() (+4 more)

### Community 15 - "setup"
Cohesion: 0.21
Nodes (12): autoTransitions(), buildMoves(), glbChunks(), loadAccessory(), loadOutfit(), parseT(), planShots(), rand() (+4 more)

### Community 16 - "make_crack.py"
Cohesion: 0.28
Nodes (4): blob(), main(), walk(), noise()

### Community 17 - "renderAt"
Cohesion: 0.29
Nodes (7): activeWord(), blend(), drawSkitText(), drawSubtitle(), easeQuad(), renderAt(), smooth()

## Knowledge Gaps
- **7 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Roblox Shorts` connect `bedroom/build_script.py` to `the-button/build_script.py`?**
  _High betweenness centrality (0.025) - this node is a cross-community bridge._
- **Should `engine.js` be split into smaller, more focused modules?**
  _Cohesion score 0.041666666666666664 - nodes in this community are weakly interconnected._
- **Why does `Main character, accessories, faces, sets` connect `the-button/build_script.py` to `bedroom/build_script.py`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Should `make_slipper.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1214574898785425 - nodes in this community are weakly interconnected._
- **Why does `three` connect `package.json` to `render.mjs`?**
  _High betweenness centrality (0.011) - this node is a cross-community bridge._
- **Should `tts.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1036036036036036 - nodes in this community are weakly interconnected._
- **Should `render.mjs` be split into smaller, more focused modules?**
  _Cohesion score 0.057057057057057055 - nodes in this community are weakly interconnected._