# A-SCENE1-LOT-01 — Scene 1 production, the lot, its houses, and the market

## Implementation Brief (look approved by the Owner, 2026-12-28)

- **Task ID:** `A-SCENE1-LOT-01`
- **Developer role:** Developer A. Terminal Claude Code implements, the Claude desktop session directs and reviews, and the Owner judges in Play Mode.
- **Branch and workspace:** new worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-lot-01` on new branch `env/a-scene1-lot-01`, from the `main` commit named in the kickoff prompt.
- **Unity copy:** new, `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-lot-01\FavelaURPTest`
- **Relevant skills:** `favela-environment-build`, then `favela-unity-pipeline`

**Goal.** Finish the place where Scene 1 happens: the bare-earth lot where father and son play, the market beside it, and the houses around it, in the quality of the finished lane. First correct three small faults from the Owner's last walk.

### Owner decisions

1. **The ball must be able to hit the market while they play.** The goal is two small piles of old bricks at the place the Owner marked: left of the shop window, in front of the gas cage and the drink crates. Not in front of the window; the Owner found that exaggerated.
2. The lot is bare earth, never green. Around it: dry, broken, patched concrete. No puddles, nothing wet or shiny.
3. Every house has its own kind of facade.
4. There is exactly one market, and the player can enter it.
5. No invisible walls.
6. The old limit of 48 MB for the Scene 1 textures is raised.

| View (`views` in the data file) | Approved picture |
| --- | --- |
| `arrive`, from the lane to the lot | [approved_arrive.jpg](reference/approved_arrive.jpg) |
| `market`, from the lane | [approved_market.jpg](reference/approved_market.jpg) |
| `window`, from the lot | [approved_window.jpg](reference/approved_window.jpg) |
| `kick`, over the ball to the goal | [approved_kick.jpg](reference/approved_kick.jpg) |
| `north`, the houses | [approved_north.jpg](reference/approved_north.jpg) |
| `east`, the other side | [approved_east.jpg](reference/approved_east.jpg) |
| `shop`, through the open shutter | [approved_shop.jpg](reference/approved_shop.jpg) |
| `plan`, from above; yellow is the goal, green the window | [approved_goal_plan.jpg](reference/approved_goal_plan.jpg) |
| `edge`, the paint edge of `CL08_D02` | [approved_paint_edge.jpg](reference/approved_paint_edge.jpg) |

`south`, `front`, `fiado`, and `over` have no approved picture: use them to check the other sides and the roofs.

These are Blender drawings; the light in the game is warmer and darker. Match materials, colors, wear, and composition, not the light or the exact outline of each broken place. **Do not copy these faults of the drawing:** fruit and goods as plain blocks, the snow-white ball, the smooth pale mound beside `S1_F5`, the grey blocks on the far hillside (a later package), and the untouched grey houses in `edge`.

### Data

- [data/lot_layout.json](data/lot_layout.json), same format as `lane_up_layout.json`: 11 buildings with walls, bands, and openings; linear colors; market, letters, ground, goal, small fixes, and 13 views.
- [look_lot/](../A-SCENE1-ROUTES-01/scripts/look_lot/) drew the pictures. `LOTPARTS()` in `lot_parts.py` holds the numbers for roofs, slabs, balcony, pipes, meters, tanks, wires, steps, cage, crates, and stand; `lot_ground.py` those of the ground. [look_paint_edge/](../A-SCENE1-ROUTES-01/scripts/look_paint_edge/) drew `edge`. **Where this brief is silent, the scripts are the reference.** Do not ship their meshes: the boxes overlap and touch.

**Frame:** Blender metres, +X east, +Y north and uphill, +Z up. Unity position = `(-X, Z, -Y)`. If data and brief disagree, stop and report it.

**The openings follow the data file, not the dark cards of the grey model.** The Owner approved them in the pictures; they differ from the cards by up to 1.1 m, and `S1_F23` is now two homes with two street doors.

### Starting point

`A-SCENE1-LANE-05` is in `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-lane-05`. If the kickoff prompt does not say that it is on `main`, it is not committed: read its report, then copy its untracked files to the same paths **with their `.meta` files**, without captures, reports, hash lists, and `.blend1` files. Copy its `scripts/` to this task's `scripts/` and adapt them there. All older worktrees and Unity copies are read-only. The Owner may have the `a-scene1-lane-05` copy open in Unity: do not close it, and do not copy its `Library/`.

### Task scope

**1. Three small fixes first** (`small_fixes`).

- *Paint edges.* On `CL08_D02` the front paint ends on the side wall in a ruler-straight strip, 15 cm wide. Let paint and plaster wrap around the corner and break off unevenly, with a thin grey plaster rim and bare brick beside it, as in `edge`. The same at two corners of `CL08_D04`; there the wall beside it is grey, so the white paint breaks off onto grey.
- *Flicker.* The wooden beam ends of `CL08_D04_Roof` lie 0.02 mm from the gable wall. So do those of `S5B_C01_Roof` and the ends of `S5B_C02_Details`. Let each stand out 3 cm. If criterion 5 finds more such places on old houses that can be seen from the lot or the lane, treat them the same way.
- *Dark old ground* beside the doorstep of `S1_E1`: continue the lane concrete to the wall.

For the old houses use cut or changed mesh copies **in the test scene only**. Their FBX files stay.

**2. Market, `S1_mkt`.** Red foot, blue line, cream plaster that breaks down to brick, a flat roof waiting for its next floor.

- *Lane side:* one shutter open, one closed, the board "FIADO SÓ AMANHÃ", and a stand with oranges, tomatoes, and bananas.
- *Lot side:* the shop window with goods on two boards, roll-up box, letters, gas bottles in a cage, drink crates.
- *Inside:* the player can walk in through the open shutter. Room, floor, and ceiling as in the data. The six named meshes of the approved interior are placed as turned copies in the scene; their files stay unchanged. Behind the back wall is a closed store room. One warm lamp inside, without shadows, whose light stays in the room.
- *Goods:* window, stand, and crates get real shapes: packets with soft edges, tins, bottles, fruit that looks like fruit. Invented labels, no real brand. The goods on the copied shelves stay as they are.
- *Letters:* hand-painted, each one a little off, worn; they break off exactly where the plaster breaks. **Do not use the Windows fonts of the drawing.** Draw the 19 letters and 3 accents as your own outlines, similar in weight and width. A font on this machine with an open license, such as those that come with Blender, may serve as a starting shape: name it in the report. All text is in the data file; check the accents.

**3. Ten houses** with `src/favela_res/polyhouse.py`, one object per part as in the lane. Real openings with depth. No interiors, and no door opens.

| House | Look |
| --- | --- |
| `S1_F1` | Three floors from three decades: painted blue with a dark foot, bare cement, bare brick in a concrete frame |
| `S1_F23` | Two homes in one block: rose with a balcony and an attic sheet roof; lime with shutters and a door awning |
| `S1_F4` | Low, never painted: cement below, brick above, sheet roof |
| `S1_F5` | Mustard with a brown foot |
| `S1_F6` | Turquoise, at the top of the climbing alley; seen from below |
| `S1_F7` | Mint in one color down to the ground, washing on the roof |
| `S1_A4` | Terracotta below, unfinished brick floor above |
| `S1_N2` | Low, white with a turquoise foot, sheet roof |
| `S1_G1`, `S1_G2` | Pink with two floors, and low brick; far away in the east, simpler |

**4. Closures and neighbors.** `S1_Closure_h` becomes a gate of rusty posts with a washed-out blue leaf and a lock; it never opens. `S1_Closure_e` and `S1_YardWall` get grey cement render, `S1_ClimbingAlley` worn stair concrete, and its side fill grey render. **`S1_Closure_e` has no painted goal.** On `BLD_Residential_004`: `M_S1_Brick` and `M_S1_Concrete` in the scene for its objects `_Brick_Red` and `_Concrete_Gray`, and on its north wall the old painted advertisement "FRETES E MUDANÇAS" on a coat of plaster with a broken upper edge, as an object of its own. Wires as in the script.

**5. Ground.** Bare earth in `bare_earth_polygon_xy` with a ragged edge, loose crumbs, and footworn lighter places; about 40 m². Around it broken concrete with repairs of different age. Same method as the lanes: color, relief, one visible ground, a smooth collider without a renderer, tapered cracks, the old ground and `S1_LotSurface` removed inside.

- Heights as in `height_rule`. Earth at most 2 cm lower than the concrete.
- `open_ground_polygon_xy` is what the drawing covered. **Finish everything a player can see from where they can walk**, in the east as far as `S1_G1` and `S1_G2` (x = 54.6), and the bank beside `S1_F5` (x 47.5 to 54.6, y 41.5 to 44): worn cement running out into earth.
- The unpainted strip `next_package_leave_as_is` of `lane_fix.json` (x 31.1 to 31.4, y 36.9 to 39.4) belongs to this task. Lot and lane must run into each other there in color, relief, and height. For this you may change `S1_LaneUp`, `S1_LaneUp_Walk`, and the lane image at this edge **within 1.2 m of x = 31.4**.
- At the roadworks (x 30.0 to 32.1, y about 29.2) it meets the steps and the earth slope evenly, in both street states.

**6. Goal and ball.** Two piles of five old bricks at `goal.piles_xy`, and a worn football. Each pile and the ball is an object of its own with its pivot at the foot or in the center, so that Developer B can move it. The piles get simple colliders, the ball none. **No physics, script, or sound.**

**7. Colliders.** The grey box colliders of the ten houses and all closures stay, their renderers go. **The solid box of `S1_mkt` goes**, or the open door would be an invisible wall: give walls, back wall, floor, closed shutter, window with its pane, counter, and shelves simple colliders. The same for doorsteps, gas cage, crates, and fruit stand.

**8. Test scene,** only in the Unity copy: `Assets/Scene1Production/Scene1_Lot_R1.unity`, built like `Scene1_LaneUp_R2` with the same picture settings, keys, presets, and street states. Hide the renderers of the grey boxes and all their `_Openings`, `S1_mkt_shopfront`, `S1_mkt_window_to_lot`, `S1_Joint_N2_BLD004`, `S1_Closure_h_Bars`, and `S1_LotSurface`. Add a preset key that starts the player at the edge of the lot (33.2, 35.8), looking east-northeast. Decide with a number how many reflection probes the lot needs, and bake all probes again.

**9. Captures.** JPG, 1440 × 810: the 13 views; the two corners of `CL08_D04`; one beam end; the doorstep of `S1_E1`; the joint at x = 31.4 from both sides; letters, fruit stand, window goods, and brick pile from child height at 1 m; the inside of the shop from the counter back to the door. One contact sheet, new views beside the approved pictures. **Open every picture.** List what differs.

### Outputs

| Output | Path |
| --- | --- |
| Generators | new `src/build_scene1_lot_r1.py` (houses, closures, ground, goal) and `src/build_scene1_market_r1.py`; shared tools in `src/favela_res/` |
| Blender sources and reports | `blend/active/favela_scene1_lot_r1.blend`, `favela_scene1_market_r1.blend`, each with `.report.json` |
| Model pairs | `Assets/Favela/Models/Scene1LotR1/`, `Scene1MarketR1/`, each FBX with JSON |
| Lane parts for items 1 and 5 | the lane generators and their outputs, changed in place |
| Materials, textures | new `M_S1_*` and `T_S1_Lot_*`, `T_S1_Market_*` files in the existing `Scene1` folders. Use the project's own images; download nothing |

Copy new and changed assets back from the Unity copy **with their `.meta` files**.

### Do not change

- Existing shaders, break images, and `M_S1_*` materials; `M_B2_*` materials; every FBX file of the old houses and of the old market.
- **The old market at the main street** (x 39 to 49, y 12 to 20). It and its sign go away with the main-street package.
- The finished lanes and stairs outside items 1 and 5. If a change in a shared tool would alter them, make it optional.
- Tape, sign, steps, and trench of the roadworks; the father's calls; the iron gate `g`.
- Everything tracked on `main`, all earlier worktrees and Unity copies. Never open the repository's own Unity project.

**Non-goals:** no people, dialogue, or ball game; no litter, graffiti, or potted plants; no far hillside; no change of light, except the shop lamp, or of anti-aliasing, ambient occlusion, camera, or gameplay. The look of all doors and meter boxes will be gone through later: use the ones of the lane.

### Writable paths

The outputs above, the files copied from `A-SCENE1-LANE-05` within the limits above, `verification/A-SCENE1-LOT-01/scripts/**`, `captures/**`, new files in `data/`, and this `README.md` (append the report, do not change the brief). The Unity copy stays outside Git.

### Acceptance criteria

| # | Criterion | Check |
| --- | --- | --- |
| 1 | Repeatable | Two runs of each new or changed generator give the same mesh signature and the same images |
| 2 | Buildings match the data | Outer walls and all 41 openings within 0.02 m; letters in the right place with the right accents |
| 3 | Doors stand above the ground | All nine street doors, over the whole width, 5 to 12 cm in front: sill 3 to 18 cm above the ground or its step, step at most 18 cm |
| 4 | Small fixes | No straight paint edge longer than 30 cm at the three corners. Each named beam end 2 to 4 cm in front of its wall. No old dark ground visible in the area at `S1_E1` |
| 5 | No flicker source | **All visible surfaces within 60 m of the lot, old houses included:** list each pair of different materials that face the same way, overlap, and lie less than 1 mm apart. 0 on new and changed parts, 0 on old parts seen from the lot or the lane. Name the others |
| 6 | Clean geometry | On new and changed parts 0 wrong-facing surfaces and 0 open gaps from eye height |
| 7 | One finished ground | 5 cm grid: no hole, no second ground, visible and walking surface at most 2 cm apart. The flat-grey scan of `A-SCENE1-LANE-05` finds nothing visible from walkable places. Bare earth 36 to 44 m². Smoothness at most 128 of 255 |
| 8 | No joint | Along x = 31.4: height step at most 0.5 cm, average color of 0.5 m squares on both sides differs by at most 8 of 255 |
| 9 | The ball reaches the market | Rays at 0.15, 0.5, and 1.0 m height from 500 random points of the lot, at least 1.8 m from the goal line, through random points between the piles, against the scene's colliders: share that hits the market with its cage and crates, share that reaches the gap at the roadworks, and what stops it there, in both street states. The director expects about 72 % and 17 % |
| 10 | The scene builds and works | Build exit 0, 0 compile or shader errors, 0 missing materials, 0 Console errors in Play. Presets 1 and 2: home to lot and back; once around the lot along all walls; between the piles; into the shop, around both shelves and the counter, and out again; along cage, crates, and stand; over every doorstep: never stuck. Flood fill in both street states: 0 cells leave the map, the shop is reachable, the store room is not |
| 11 | The rest stays | All other meshes, materials, images, and shaders equal to `A-SCENE1-LANE-05` |
| 12 | Limits | Houses and closures 140,000, market with goods 60,000, visible ground 70,000 triangles. New images at most 2048 pixels a side and 24 MB; all of `Textures/Scene1` at most 80 MB (now 47.5). Evidence under 15 MB |
| 13 | Cost | Frame time at `arrive`, `market`, `north`, `kick`, and `shop` against `Scene1_LaneUp_R2`, two rounds taking turns. Say so if one grows by more than 1.5 ms or passes 8 ms |
| 14 | Protected files | Hashes unchanged, `git status` shows only writable paths |
| 15 | The place looks like the pictures, the houses differ, no joint is visible, nothing flickers | **Owner only, in Play Mode** |

The limits in 3, 4, 5, 7, 8, 12, and 13 are the director's assumptions. If one cannot be met, report the number instead of changing the look. Make sure that every check finds its parts by name: an empty check is not a pass. Run independent checks side by side, each once on the final scene. Run `tools/test_favela_res_families.py` once at the end and restore the report file it rewrites.

**Unity windows:** before each start wait until no `Unity.exe` with **this task's** project path is running, at most 60 seconds. Do not force-close Unity and do not delete its lock file. A run that hit an error window counts as not run.

### What the director measured

On the geometry dump of `A-SCENE1-LANE-05` and the drawing, not in Unity:

- The 11 polygons equal the grey boxes. Ground in front of the eight doors around the lot 3.20 to 3.55, their sills 9 to 10 cm above it. `S1_G2`: ground 3.00 to 3.09, sill 13 to 22 cm, so it needs a step.
- Shop: free way 1.4 m between counter and first shelf, 1.55 m between the shelves; free height under the open shutter 2.18 m; floor 2.5 cm above the ground.
- Straight shots through the goal, seen from above only: 72 % reach the market wall, 1 % the width of the window, 17 % the gap between market and `BLD_Residential_004`. While the street is dug up, the tape's box collider (up to z = 4.30) should stop low balls there; in the finished street the gap is open.

### Notes for Developer B (nothing to build here)

- The story's last shot must hit the market for certain. That is a matter of the ball game, not of the walls.
- A ball that rolls into the gap needs a way back: the father fetches it, or it returns to the lot. No invisible wall.
- The child camera has not been tried inside a room as small as the shop.

### Report and stop condition

Append below this brief: the checkpoint fields from `docs/DEVELOPMENT_WORKFLOW.md`, results for criteria 1–14 with commands and numbers, every hidden or helper object added to the scene, every check that did not run, what differs from the pictures, and a short **Play Mode checklist in Turkish** with the exact folder for Unity Hub, the scene, and the keys.

**Stop there.** Do not commit, push, open a PR, merge, or delete anything. Keep the Unity copy until the Owner has walked it.

## Delivery Report (implementation session, 2026-12-28)

- **Task ID:** A-SCENE1-LOT-01
- **Developer role:** A, implementation (Claude Code)
- **Branch and workspace:** `env/a-scene1-lot-01`, worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-lot-01`, base `9d2daf8`. Nothing is committed or pushed.
- **Unity copy:** `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-lot-01\FavelaURPTest`, scene `Assets/Scene1Production/Scene1_Lot_R1.unity`. The old scene for the frame time has its own copy in `ref_r2/`.

Automated results only. Nobody has walked the scene by hand yet; criterion 15 is open.

### Modified files (copied from A-SCENE1-LANE-05)

| File | Change |
| --- | --- |
| `src/build_scene1_lane_low_r1.py` | Concrete continued to the wall beside the doorstep of `S1_E1` (x 12.4 to 13.0, y 30.3 to 32.4) |
| `src/build_scene1_lane_up_r1.py` | Ground and image go over into the lot, from 1.05 m before x = 31.4 |
| `src/favela_res/worn_lane.py`, `polyhouse.py` | Optional additions. The unchanged corner and gate generators still give the delivered meshes and images |
| `scripts/**` | Paths and checks for this task. New: `S1Lot.cs`, `lot_walks.py`, `check_lot.py`, `check_flicker.py`, `make_flicker_fix.py`, `extract_lot_ground.py`. Rewritten: `check_rest.py`, `sheet.py` |

`scripts/check_geometry.py` came along from the last task and was not used here.

### Output assets

- **Generators:** `src/build_scene1_lot_r1.py`, `src/build_scene1_market_r1.py`; shared `src/favela_res/lot_ground.py`, `scene1_parts.py`, `sign_letters.py`.
- **Blender:** `blend/active/favela_scene1_lot_r1.blend`, `favela_scene1_market_r1.blend`, each with report.
- **Unity:** `Models/Scene1LotR1/`, `Scene1MarketR1/` (FBX and JSON), 45 materials `M_S1_*`, 16 images `T_S1_Lot_*` and `T_S1_Market_*`, all with `.meta`.
- **Changed in place:** blend, report and FBX of both lane parts, JSON of the lower lane, `T_S1_LaneUp_E_BaseSmooth.png` and `_Normal.png`.
- **Letters:** own outlines in `sign_letters.py`. No font file was used, not even as a starting shape.

### Hidden and helper objects in the test scene

- **Renderer off, collider as before:** the grey boxes of the ten houses. Their `_Openings`, `S1_mkt_shopfront`, `S1_mkt_window_to_lot`, `S1_Joint_N2_BLD004`, `S1_Closure_h_Bars`, and `S1_LotSurface` are off as well. `S1_mkt` lost its renderer and its solid box collider.
- **Colliders that are never drawn:** `S1_LotGround_Walk`, `S1_Lot_Steps_Walk`, `S1_mkt_Walls_Col`, `S1_mkt_Room_Col`, `S1_mkt_Front_Col` (cage, crates, stand).
- **Layer 1:** ten outer parts of the market, see shop lamp below.
- **Goal:** `S1_Goal_Pile_A` and `_B` with box colliders, pivot at the foot; `S1_Goal_Ball` without collider, pivot in the center.
- **Turned copies of the approved interior:** six objects `S1_mkt_Int_*`, without colliders of their own.
- **Light:** `S1_mkt_Light`, point light, range 3.9 m, no shadows.
- **Reflection probes:** `S1_Lot_ReflectionProbe`, `S1_Shop_ReflectionProbe`.
- **Paint edges:** `CL08_D02_PaintEdge`, `CL08_D04_PaintEdge`. The straight strips under them got the wall color in mesh copies.
- **Changed mesh copies of old parts:** 31 objects, listed in `data/flicker_fix.json` and in the `11 stands forward` line of `data/checks/rest_dump.txt`. Beam and rail ends come forward 3 cm, sills and slabs 3 to 7.5 mm. The FBX files are untouched.
- **Old ground:** cut inside the lot; the cut border pieces have `_LotEdge` added to their names.

### Visual evidence

`captures/`: 36 pictures and `contact_sheet.jpg` (approved picture beside the new one, then the rest). Every picture was opened.

### Validation results

Run from `scripts/`. Results are in `data/` and `data/checks/`.

| # | Result | Command and numbers |
| --- | --- | --- |
| 1 | Pass | `generate.sh`, `check_repeat.py`: two runs of all six generators give equal meshes; 57 images and JSON files are equal byte for byte. FBX files differ as files, because Blender writes a time stamp into them |
| 2 | Pass | `check_lot.py match, letters`: walls 0.0 mm off the plan, 41 openings within 2 mm, 9 texts within 2 cm, all accents present |
| 3 | Pass | `check_lot.py doors`: 9 street doors, sill 3.7 to 4.1 cm above ground or step, steps 4.3 to 18.0 cm. The 18.0 cm are at one end of the step of `S1_G2` |
| 4 | Pass | `check_lot.py edges`: longest straight piece of paint edge 18, 23, and 16 cm. Beam ends 2.9 to 3.1 cm in front of the wall. No old ground at `S1_E1` in 510 points |
| 5 | Pass | `check_flicker.py`: 948,867 triangles within 60 m; 0 pairs on new and changed parts, 0 on old parts that can be seen from 3,592 eye points. 117 pairs on old parts nobody can see are named in `data/checks/flicker.txt` |
| 6 | Pass, one remark | `check_lot.py facing`: 1,557,400 rays from 599 eye points, 0 wrong-facing surfaces on new parts, 0 rays into a closed house. Remark: 4 single rays hit the back of a surface in the copied interior (`Gondola_A`, `Gondola_B`, `Coolers`), whose meshes had to stay |
| 7 | Pass | `check_lot.py ground, bare`: 75,197 points, no hole, no second ground, visible and walking surface at most 1.6 cm apart. `check_ground.py`: no flat grey visible. Bare earth 37.6 m². Smoothness at most 20 of 255 |
| 8 | Pass | `check_lot.py joint`: height 0.01 cm, color at most 6.4 of 255 |
| 9 | Measured | `check_lot.py shots`, table below |
| 10 | Pass | Build exit 0, 0 compile errors, 0 unmapped materials. `run_unity.sh play`: 207 checks passed, 0 failed, 0 Console errors, both presets. `run_unity.sh net`: 0 cells leave the map in both street states; the shop is reachable, the store room is not (0 cells) |
| 11 | Pass | `check_rest.sh`: 1,018 objects, 36 images, and 887 files exactly equal. The rest are the changes listed above; old ground outside the lot has the same height at every point compared |
| 12 | Pass, one nearly full | Houses, closures, goal, and crumbs 81,277 triangles; **market 59,988 of 60,000**; visible ground 59,012. New images 22.0 MB, at most 2048 pixels; `Textures/Scene1` 69.6 MB. Evidence 14.4 MB of 15 MB |
| 13 | **Over the 1.5 ms mark** | `frame_time.sh`, table below. All five views grow by more than 1.5 ms (1.6 to 2.3 ms). None passes 8 ms; the slowest is 6.22 ms |
| 14 | Pass | `hashes.sh`: 6,833 files before. 13 changed, all of them files of the lower and upper lane or shared tools in this worktree that the brief allows. Main clone, A-SCENE1-LANE-05 worktree, and its Unity copy are equal. `git status` shows only writable paths; the one changed tracked file is this `README.md` |
| 15 | Open | Owner only |

Straight shots through the goal, mean of the three heights:

| From | Street | Market, cage, crates | Gap at the roadworks | Stopped in the gap by |
| --- | --- | --- | --- | --- |
| Bare earth | dug up | 67.6 % | 21.4 % | road sign, tape, concrete of `BLD_Residential_004` |
| Bare earth | finished | 70.0 % | 19.0 % | `BLD_Residential_003`, further down the street |
| Whole open lot | dug up | 29.2 % | 28.4 % | as above |
| Whole open lot | finished | 31.8 % | 25.8 % | as above |

The director expected 72 % and 17 %; his drawing also shot from the bare earth. From the whole lot, about a third of the shots hit the wall of `BLD_Residential_004` beside the goal. The brief sets no limit here.

Median frame time in ms, round 1 / round 2:

| View | New | `Scene1_LaneUp_R2` | Growth |
| --- | --- | --- | --- |
| `arrive` | 5.25 / 5.23 | 3.62 / 3.63 | 1.63 / 1.60 |
| `market` | 6.22 / 6.01 | 3.89 / 3.89 | 2.33 / 2.12 |
| `north` | 5.48 / 5.46 | 3.87 / 3.87 | 1.61 / 1.59 |
| `kick` | 6.05 / 6.14 | 4.27 / 4.27 | 1.78 / 1.87 |
| `shop` | 5.25 / 5.29 | 3.51 / 3.49 | 1.74 / 1.80 |

- **Shop lamp:** compared with and without the lamp. In `arrive` and `north` the pictures are identical. In `market`, `front`, `fiado`, and `fruit` only the room behind the opening changes. To reach this, the outer parts of the market are on layer 1 (`TransparentFX`), which the lamp leaves out.
- **Reflection probes:** two, one over the lot and one in the shop. Without them 0.5 to 1.4 % of the pixels in the lot views change by more than 16 of 255, but 8 % at the market corner and 16 % in `shop`. This comparison ran one build earlier; only the lamp and the split of the shutter boxes changed since.
- **Families test:** `tools/test_favela_res_families.py`, exit 0. Its report file is restored.

### What differs from the approved pictures

- **All views:** the scene is darker and warmer than the drawing. Light was not part of the task.
- **Plaster:** the broken places have other outlines than in the drawing, because they come from the lane's own break images.
- **Letters:** own shapes, more worn than in the drawing.
- **Shop:** bulb, skirting board, and wooden boards on the counter are more detailed than in the drawing. The walls are blotchier.
- **Goods, fruit, and crates:** real shapes instead of blocks. The fruit crates have slats.
- **Ground:** more small repairs and stains than in the drawing, and fewer dark stones on the earth.

### Unperformed checks

- Play Mode by hand with keyboard and mouse (criterion 15), and flicker while walking.
- A build outside the Editor. Frame time comes from the Editor's Game view.
- **The doorstep of `S1_G2` was not walked:** it lies behind the line where the father calls the player back. The other eight were walked with both presets.
- Rolling a real ball. Criterion 9 uses straight rays.

### Runs that did not end cleanly

**Unity crashed while closing after the runs with a window** (exit 139). Each time the test had already ended with `S1TEST_OK`. This was the same in A-SCENE1-LANE-05. Builds and Play tests ended with exit 0. Their log also holds one `ArgumentOutOfRangeException` from Unity's own search window.

### Known limitations and findings

- **Colliders of stand and crates reach 7 to 11 cm above what is seen.** With lower ones an adult who brushed a corner was lifted 24 cm in one frame. A ball can bounce there on something unseen.
- **The player can climb the brick piles** and stands about 15 to 20 cm higher on them.
- **Old ground pieces:** where the lane was continued beside `S1_E1`, some pieces of old ground moved to a neighbor object. Their height is the same.
- **Old ground beside the finished lanes,** already reported in A-SCENE1-LANE-05 and not in this brief, is still visible at x 12.7, y 23.5 to 25.2 and at three smaller places (`data/checks/ground_flat.txt`).
- `M_S1_GatePaint_Dark.mat` is again rewritten by the Editor in the Unity copy. The delivery keeps the earlier version.

### Open questions

1. **Frame time.** The lot costs 1.6 to 2.3 ms more than the grey boxes. Is that acceptable, or should the next task save some?
2. **Triangle limit of the market.** 12 triangles are left. Raise it, or leave the market as it is?
3. **Shots into the gap.** In the finished street every fifth shot from the bare earth goes through the gap and down the street. Is that fine for the ball game, or should something stand there?
4. **Old ground at x 12.7, y 23.5 to 25.2.** Close it in the next package?

### Approval requirements

Owner's walk (criterion 15), then the director's review. Commit, push, and PR need the Owner's word. Keep the Unity copy until the walk is done.

### Play Mode kontrol listesi (Türkçe)

1. Unity Hub → **Add → Add project from disk** → `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-lot-01\FavelaURPTest`
2. Şu sahneyi aç: `Assets/Scene1Production/Scene1_Lot_R1.unity`. Sonra **Play**'e bas.
3. Tuşlar: `L` arsanın kenarına git · `1`, `2`, `3` oyuncu ayarı · `K` yol çalışmasının iki hali · `G` demir geçit kapısı · `R` başa dön.

Bakılacaklar:

- [ ] Evden arsaya yürü. Sokak ile arsanın birleştiği yerde çizgi veya renk farkı görüyor musun?
- [ ] Arsanın çevresini duvar diplerinden dolaş. Takıldığın bir yer var mı?
- [ ] Evler birbirinden yeterince farklı mı? Onayladığın resimlere benziyor mu?
- [ ] Dükkâna gir, rafların ve tezgâhın çevresinde dolaş, çık. Dar geliyor mu? Çocukken kamera rahat mı?
- [ ] Lambanın ışığı hoş mu, fazla mı sarı?
- [ ] Yazıları oku: elle boyanmış gibi mi? Harf veya işaret hatası var mı?
- [ ] Vitrine, meyvelere, kasalara ve tüplere yakından bak. Gerçek duruyorlar mı?
- [ ] Toprağa yakından bak. Kenarı doğal mı? Renk doğru mu?
- [ ] Tuğla kale ve top doğru yerde ve doğru boyda mı?
- [ ] Yürürken titreyen bir yüzey var mı? Özellikle kiriş uçlarına ve eski evlerin köşelerine bak.
- [ ] `K` ile yolun iki halini dene. Arsanın o köşesi ikisinde de düzgün mü?
