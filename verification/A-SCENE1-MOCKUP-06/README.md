# A-SCENE1-MOCKUP-06 — Scene 1 grey mockup, revision 7 layout

## Implementation Brief (Plan approved by the Owner, 2026-12-24)

- **Task ID:** `A-SCENE1-MOCKUP-06`
- **Developer role:** Developer A. Terminal Claude Code implements, the Claude desktop session directs and reviews, and the Owner judges the result in Play Mode.
- **Branch and workspace:** new worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-mockup-06` on new branch `env/a-scene1-mockup-06`, from the `main` commit named in the kickoff prompt. Run `git status --short --branch` and `git lfs pull` first.
- **Unity copy:** `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-mockup-06\FavelaURPTest`. Make it from the new worktree's Unity project. You may seed `Library/` from `%LOCALAPPDATA%\Temp\favela-stageb-terrain-01\FavelaURPTest\Library`.
- **Relevant skills:** `favela-unity-pipeline`

### Goal

Build the grey, walkable mockup of the Scene 1 layout, revision 7. After walking the fifth mockup the Owner liked it and asked for two changes: worn sidewalks along a wider main street, and a father's call that turns the child back sooner in two places. The mockup is disposable and nothing in it becomes a final asset.

### Owner decisions this depends on

1. Scene 1 is the walk of a son about 3 years old and his father, from home to the market and the empty lot beside it. The player controls the son.
2. **The main street carries two-way traffic and has old, worn sidewalks on both sides.** The Owner first asked for equal sidewalks, then chose this narrower and uneven version because it is closer to a real favela: road 5.5 m, home sidewalk about 1.2 m, sidewalk across 0.6 to 1.0 m, broken up by house steps, poles, and a parked motorcycle.
3. The houses across move back to make room. The home, its terrace, and the market stay where they are.
4. **The child is turned back sooner** on the main street and at the opening east of the lot. On the main street he stops on the sidewalk and never steps on the road.
5. The upper street and its call stay as they are.
6. Everything else in the fifth mockup is accepted: the flat street, the patchwork terrace and stair, the tape and sign, the wall beside the market, the lanes, the lot, and the finished-street state.
7. Nothing on the street may look tidy or newly built.
8. Textures, dirt, plants, and detailed models belong to the production stage, not to this mockup.

The exact widths are the director's assumptions inside the approved plan, not measurements of a real street.

Plan image, with labels in Turkish: [S1_option_A_r7_approved.png](../A-SCENE1-ROUTES-01/maps/S1_option_A_r7_approved.png).

### Layout data

[data/mockup_layout.json](data/mockup_layout.json) holds every coordinate, [data/street_surface.obj](data/street_surface.obj) holds the street itself, and this brief gives the intent. If they disagree, stop and report it.

- **Frame:** Blender metres. +X is east, +Y is north and uphill, +Z is up. Unity position = `(-X, Z, -Y)`. This also applies to the OBJ, so do not import it with Unity's own axis conversion.
- **Azimuths** run counter-clockwise from +X in the Blender XY plane.
- **New keys:** `houses_across`, `poles_south`, `motorcycle`, and `downhill_view_check`.
- **Changed keys:** `street_surface` (replaces the old rule completely), `father_call.cadde`, `father_call.dogu`, `reach_points`, and `view_moments_added`.
- All other keys are the same as in `A-SCENE1-MOCKUP-05`.

### Starting point: the fifth mockup

The scripts of `A-SCENE1-MOCKUP-05` already build the scene, both states, the presets, the father's call, and the tests. They are in:

`C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-mockup-05\verification\A-SCENE1-MOCKUP-05\`

Read its report first, then copy the scripts into this task's `scripts/` and adapt them there. Everything the fifth mockup built stays the same unless this brief changes it. The worktrees and Unity copies of all earlier mockups are read-only: do not edit, clean, or delete them. The Owner may have one open, so do not close Unity or copy its `Library/`.

### Task scope

**1. Scene.** Create `Assets/Scene1Mockup/Scene1_Mockup_R6.unity` in the new Unity copy, as a copy of `FavelaCompositionV2IntegratedR10_TerrainB3.unity`. Keep its lighting, sky, fog, and Stage B1 backdrop. All new assets go under `Assets/Scene1Mockup/`.

**2. Main street** (`street_surface`)

- Build the mesh from `street_surface.obj`, one flat color per group: dark grey `road`, lighter `kerb`, four close grey tones for `slab0` to `slab3`, dark `joint`, brown `dirt`, dull ground color for `yard`.
- Use the same mesh as the collider for all groups except the motorcycle, which gets one plain box.
- The cracked, tilted, sunken, and missing slabs and kerb stones are the design. **Do not straighten or even them out.**
- Cut the old ground as `old_ground` says. No old ground or curb may show through the road or the sidewalks.

**3. Houses across** (`houses_across`). Move every listed object by `move_y_m` and `lift_z_m`, with its collider. The ground falls away behind the houses, so close every open space under them with a plain base in the color of the house, down to 0.3 m below the ground.

**4. Poles and cables** (`poles_south`). `UTIL_District_Poles` is one mesh for the whole neighborhood: work on a copy and move only the part named in `applies_to`. All other poles stay. The poles across stand at the edge of the sidewalk, never on the road. A cable that ended at a house ends at that house again.

**5. The father's call** (`father_call`)

- Main street: new first line, turn line, and `walk_back_m` 0.7. The first line crosses the lower part of the stair.
- East of the lot: new first line and turn line between the two houses, `walk_back_m` 0.8.
- Upper street: unchanged. The component, the texts, the slowdown, and the 3 s limit stay.
- If something blocks the way back, the walk ends there at once and control returns. It must not repeat the call in a loop.

**6. Scale figure.** Remove `S1_Figure180_3`. It stands in front of the roadworks sign.

**7. No invisible walls.** The safety net stays at least 0.5 m outside every real edge and at least 0.5 m beyond every `turn_line`.

**8. Player presets, keys, and label.** Unchanged: `1` child (default), `2` adult, `3` eye check, `G` passage gate, `K` roadworks open or finished, `R` restart. **The child values are assumptions for the mockups only. They are not agreed with Developer B and set no standard.** Do not edit the existing player or camera scripts.

**9. Captures.** JPG, 1280 × 720, under 6 MB in total:

- the six `view_moments_added`, with the child camera and from 1.0 m eye height;
- `tape and sign from the lot`, position (32.75, 31.75, 3.2), from 1.0 m eye height, aimed at the sign;
- `view_moments` 1, 4, and 5 from 1.0 m eye height;
- one image of the call text at the new turn line on the sidewalk, and one at the east opening;
- two top-down images, one per state, that include the whole main street and the houses across.

Look at every final capture yourself before reporting.

### Writable paths

- `verification/A-SCENE1-MOCKUP-06/scripts/**`, `data/**` (new files only), and `captures/**`
- This `README.md`: append the report below the brief. Do not change the brief.
- The new Unity copy named above, which stays outside Git

### Protected inputs

Everything else in the repository, including `unity/**`, `blend/**`, `export/**`, `src/**`, `docs/**`, `data/mockup_layout.json`, `data/street_surface.obj`, and the other `verification/` folders. Also the worktrees and Unity copies of the five earlier mockups. Never open the repository's own Unity project for this task. Hash `unity/FavelaURPTest/Assets`, `ProjectSettings`, and `Packages` before and after.

### Non-goals

- No father character, voice, sound, dialogue system, shopkeeper, football, moving traffic, or discoverables
- No road markings, textures, plants, new cables, text signs, interiors, or final architecture
- No Blender work, no new versioned FBX, and no scene inside the repository
- No camera changes, and no layout changes to improve the design. Report problems instead

### Acceptance criteria

| # | Criterion | Check |
| --- | --- | --- |
| 1 | The scene builds and opens in the Unity copy | Batch build exits 0, with 0 compile errors and 0 Console errors in a scripted Play Mode run. Count the known `UnityEditor.Search` startup exception separately |
| 2 | The route still works in both directions | Scripted walk with real controller movement, presets 1 and 2, age 3 state, gate closed: no jump, no reset, never stuck longer than 2 s, 74 m ± 3 m, and no father text |
| 3 | The gated passage still works | Same walk through it with the gate open. With the gate closed, the player cannot pass |
| 4 | The street has the planned size | Every 2 m from x 2 to 58: road 5.5 m ± 0.05 m between the kerbs, and road, kerb, and sidewalk heights within ± 0.03 m of the OBJ, measured by rays on the built scene. List the real width of both sidewalks at each station |
| 5 | Nothing shows through and nothing floats | Rays from above on a 0.25 m grid over y 4.7 to 12.35, x 0 to 60, meet no `TERRAIN_*` object. Under each moved house no gap to the ground is left on any side. No pole stands on the road |
| 6 | The houses across moved as planned | Position change of every listed object within 0.005 m of the data, and no moved house cuts more than 0.15 m into another building or touches a backdrop house |
| 7 | The stair and the sidewalk work | Presets 1 and 2 walk from the door to (25.4, 11.6) and back without a jump, walking and running, 5 runs each. The way back up is a separate run with the call switched off |
| 8 | The slabs do not trip the player | With the call and the safety net switched off for this test only, presets 1 and 2 walk and run along both sidewalks where they are at least 0.8 m clear, and cross the street and both kerbs at 10 places: never stuck, no jump. If a house step, a pole, or the motorcycle blocks a sidewalk, go around it on the road |
| 9 | The terrace edge and the roadworks still hold | The edge, fence, tape, and sign tests of the fifth mockup, both states: passed 0 times |
| 10 | The short cut works in the later state | Presets 1 and 2 walk `short_cut` both ways without a jump. Length 20 m ± 2 m. Clear width at least 1.0 m everywhere |
| 11 | The open places are open | Preset 1 reaches every point in `reach_points`, starting from the route. In the later state also `reach_points_later` |
| 12 | The call-back works | Per place, presets 1 and 2, walking and running, 5 runs each at different angles: first text shown, turn line overshot by at most 0.3 m, child back inside within 3 s, control returned, no frame move above the current speed, no teleport. For the main street, runs through all three sides of the turn line, including the corner at (27.2, 12.4) |
| 13 | The child never stands on the road | In all runs of criteria 12 and 14 with preset 1, the center of the player stays north of y 11.25 |
| 14 | The call-back cannot be beaten | Per place and preset, 60 s of holding a direction outward and random input: never more than 0.5 m past the turn line, never stuck without control for more than 3 s, no endless loop of calls after the player lets go of the keys |
| 15 | No invisible wall, no escape | Outward pushes every 1 m around the reachable area in both states: every stop is a real object or the father's call. The safety net stops presets 1 and 2 0 times. 180 s of random running per preset and state: 0 escapes, 0 falls |
| 16 | The views hold | The rays in `hill_view_checks` hit no neighborhood object within 60 m. The rays in `downhill_view_check` hit only what `may_hit` allows, or the sky |
| 17 | Lanes and closures are unchanged | Nine `width_stations` within ± 0.10 m of `wall_to_wall_m`, leaving out the leaf of gate `d`. Every closure, lane side wall, and the yard wall as in the fifth mockup |
| 18 | The repository's Unity project is untouched | Hashes identical before and after. `git status` shows only the writable paths |
| 19 | The street feels like a real favela main street, the sidewalks look old, and the father's call comes at the right moment | **Owner only, in Play Mode** |

If a check fails because the plan itself is wrong, keep the plan's values, report the failure with numbers, and do not redesign.

### What the director already measured

On the geometry dump of the fifth mockup, not in Unity, with the street, moves, and call lines read back from this task's data: [check_r7.py](../A-SCENE1-ROUTES-01/scripts/check_r7.py), results in [check_r7_output.txt](../A-SCENE1-ROUTES-01/check_r7_output.txt). In both states, a flood fill on a 0.05 m grid finds no way out for child and adult, every reach point is reached, and the child has the full walk-back distance everywhere at the two changed places. The adult has only 0.45 m at (27.2, 12.4). These results do not replace the checks above.

### Known unknowns

- The kerb is about 0.15 m high and sunken in places. The child preset climbs 0.20 m, which is an assumption.
- The child camera comes closer than 0.5 m in many call-backs of the fifth mockup, because walls stand behind him. Record the camera distance again at the new lines; do not change the camera.
- In the later state the player can fall about 3 m from the home's outer stair near (30.5, 19.4) and lands on reachable ground. This was so before. A railing is left for production.
- Beyond x 0 and x 60 the street ends in the old ground and the backdrop. Report it if a hard edge shows from a place the player can reach.
- The new `yard` ground lies close above the backdrop ground south of y 0. Report visible flicker.

### Open questions, not for the implementer to settle

- What the father really says, how he moves, and what happens at each age (with Developer B)
- Child height, speed, and camera, including the downhill view at the door
- The size and color of the lot
- Whether the return is walked, whether it uses the passage, and what the discoverables are

### Report and stop condition

Append below this brief: the checkpoint fields from `docs/DEVELOPMENT_WORKFLOW.md`, results for criteria 1–18 with commands and numbers, every check that did not run, every object hidden, cut, or added beyond this brief, and a short **Play Mode checklist in Turkish** for the Owner with the exact folder to add in Unity Hub, the scene to open, and the keys.

**Stop there.** Do not commit, push, open a PR, merge, or delete anything. The Unity copy must stay in place until the Owner has walked it.

## Implementation Report (2026-12-24)

### Checkpoint

- **Task ID:** `A-SCENE1-MOCKUP-06`
- **Developer role:** Developer A, implementation session (terminal Claude Code)
- **Branch and workspace:** `env/a-scene1-mockup-06` in `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-mockup-06`, base commit `ead0999`. Nothing is committed.
- **Modified files:** this `README.md` (report appended). New files only in `scripts/`, `data/`, and `captures/`; the folder is 3.6 MB.
- **Output assets:** `Assets/Scene1Mockup/Scene1_Mockup_R6.unity` in `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-mockup-06\FavelaURPTest`, outside Git
- **Visual evidence paths:** `captures/`, 20 JPG, 1280 × 720, 1.4 MB. The implementer looked at every final capture.
- **Validation results:** criteria 1–18 pass by script on the final scene, with the notes below. Criterion 19 is the Owner's.
- **Unperformed checks:** listed below
- **Known limitations:** listed under findings
- **Approval requirements:** the Owner's Play Mode (criterion 19). Commit, push, PR, merge, and any deletion need the Owner's approval.

### Commands

From `scripts/`, in Git Bash:

```sh
sh run_unity.sh build      # builds the scene and dumps it: exit 0, 0 compile errors
sh all_checks.sh all       # flood fills, all offline checks, all Play Mode tests: every part exit 0
```

Results: `data/build_report.txt`, `data/geometry_checks.txt`, `data/net_report.txt`, `data/play_*.txt`, `data/call_runs.csv`. All numbers below are from the last run, on the final scene.

### Results

| # | Result | Numbers |
| --- | --- | --- |
| 1 | PASS | Build exit 0, 0 compile errors, 0 Console errors in Play Mode. The known `UnityEditor.Search` startup exception occurred once and is not counted |
| 2 | PASS | Child 74.0 m out and 73.8 m back, adult 74.1 m and 74.0 m. No jump, 0 net corrections, 0 father texts. Longest time without progress on any scripted walk 0.53 s |
| 3 | PASS | Through the open passage 45.1–45.9 m, both presets, both ways. The closed gate stops both from both sides |
| 4 | PASS | Road 5.500 m at all 29 stations. 1,073 height samples, largest difference from the OBJ 0.000 m. Sidewalk widths are listed below |
| 5 | PASS, see notes 1–3 | 7,712 rays from above: 0 meet a `TERRAIN_*` object. 9,149 rays under the moved houses: 0 open. Poles at y 5.45–5.66, foot in the ground, none on the road. No hole in 1,008 views from eye height |
| 6 | PASS | 47 objects, largest error 0.00000 m. Deepest cut into another building 0.04 m. Nearest backdrop house 6.58 m or more away |
| 7 | PASS | All walks between the door and (25.4, 11.6) arrive, up and down, walking and running, 5 each. Risers 0.149–0.177 m |
| 8 | PASS, see finding 4 | Both sidewalks and 10 crossings, both presets, both ways, walking and running: all arrive. Longest time without progress 0.45 s |
| 9 | PASS, see note 4 | 1,996 runs into the terrace edge, both states: nobody over, through, or onto it. Fence, tape, sign, and tape alone: passed 0, fell into the trench 0 |
| 10 | PASS | 20.6–21.5 m, both presets, both ways. Narrowest place 1.03 m at (31.41, 24.26) |
| 11 | PASS | The child reaches all 21 points in both states and both later points |
| 12 | PASS | 240 runs, 0 bad. Furthest past the turn line 0.17 m, back inside after 0.33 s at most, control back after 1.65 s at most. The street runs cross the south, west, and east sides and the corner (27.2, 12.4) |
| 13 | PASS | Southernmost position of the child y 11.36 |
| 14 | PASS | 24 runs of 60 s: at most 0.16 m past the turn line, at most 1.63 s without control, 0 calls in the 8 s after the keys are released |
| 15 | PASS | 332 and 399 pushes with the child, 320 and 378 with the adult (roadworks, finished), and four random runs of 180 s: 0 escapes, 0 falls below the reachable floor, 0 net stops, no stop without a real object or a call |
| 16 | PASS | 21 and 42 hill rays: 0 neighborhood hits. Downhill: 7 sky, 4 `BKD_Favela_South_Lower`, 1 `UTIL_District_Poles` |
| 17 | PASS | All nine widths equal the plan to 0.01 m in both states. Closures and lane walls closed. Yard wall: no gap at either end |
| 18 | PASS | 685 files, hashes identical (`data/unity_hashes_before.txt`, `data/unity_hashes_after.txt`). `git status` shows only this task folder |
| 19 | Not run | Owner only |

**Real sidewalk widths (criterion 4), from the kerb to the first obstacle, in metres**

| x | Home | Across | x | Home | Across | x | Home | Across |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2 | 4.77* | 0.83 | 22 | 1.60 | 0.65 | 42 | 6.24 | open |
| 4 | 4.86* | 0.86 | 24 | 1.23 | 0.69 | 44 | 6.24 | 0.65 |
| 6 | 5.11* | 0.80 | 26 | 1.48 | 0.11 (pole) | 46 | 0.44 (market produce) | 0.84 |
| 8 | 4.72 | 0.64 | 28 | 1.43 | open | 48 | 1.14 | open |
| 10 | 4.77* | 0.77 | 30 | 1.11 | 0.80 | 50 | 2.33 | open |
| 12 | 2.14 | 0.71 | 32 | 1.09 | 0.85 | 52 | 2.39 | 2.84 |
| 14 | 2.14 | 0.95 | 34 | 1.65 | 0.89 | 54 | 4.78* | 0.66 |
| 16 | 1.35 | 0.95 | 36 | 1.39 | open | 56 | 5.05* | 1.10 |
| 18 | 1.35 | 0.98 | 38 | 1.24 | 0.60 | 58 | 4.84* | open |
| 20 | 1.35 | 0.55 | 40 | 1.14 | 0.59 | | | |

\* No building there: the ray ends in the rising old ground. "Open" means a gap between houses.

**Faults found in the scene and fixed**

1. **Part of the ground was not drawn in Play Mode.** Unity's static batching wraps the vertex numbers of `TERRAIN_District_Zones` (173,855 vertices) at 65,536. Around the market, the lot, and the east opening the sky showed instead of the ground, and near the terrace torn triangles appeared. The colliders were intact, so every walking test had passed; only the captures showed it. The object is now left out of static batching. New check: a view from above against the colliders. Before the fix 9,814 of about 49,500 points were not drawn (`data/negative_control_drawn_ground.txt`), now 0.
2. **Sky showed beside sunken kerb stones.** The stones in the OBJ have no back face. A hidden dark bed 15 cm lower closes this. The stones themselves are unchanged.
3. **A slit in the terrace ground at x 22.** Two strips meet there at slightly different heights. The code comes unchanged from the fifth mockup, so that scene probably has the slit too; this was not checked. A hidden sheet 10 cm lower closes it. New check for 2 and 3: 72 reachable places, two eye heights, all around. It failed before the fixes (`data/negative_control_holes.txt`).

**Tests changed after a failure**

4. **Terrace edge (criterion 9).** The test demanded more than 200 runs. With the nearer turn lines the adult can only start 187, of which 177 touch the edge. The minimum is now 150.
5. **Gaps under the houses (criterion 5).** 10 rays were open. Five began inside a wall or slab and two passed above the top of a low step; both kinds are now left out. Three passed over a step of `S5B_F01` whose underside lies 0.21 m below the street, and are counted apart.
6. **Cable ends.** The first limit was tighter than the fifth mockup itself. The distances are now compared with that mockup and agree within 2 mm.

### Checks that did not run

- Manual keyboard and mouse. Scripts call the same functions.
- Terrace edge pieces the player cannot reach. With roadworks: pieces 09–13 and the joints from 08-09 on. For the adult, in both states, also piece 02, and in the finished street joints 11-12 and 12-13.
- Flicker in motion. Only surfaces close to each other were searched offline.
- Frame rate, including the effect of taking the ground out of static batching
- `survey_walk.py` is only used as a library here.

### Findings

1. **Camera distance at the new lines** (smallest, and mean of the call-back):

   | Place | Child | Adult |
   | --- | --- | --- |
   | Street, straight down the stair | 0.05 m, 1.19 m | 0.29 m, 2.26 m |
   | Street, west side | 0.15 m, 1.52 m | 0.19 m, 2.64 m |
   | Street, east side | 1.24 m, 2.05 m | 1.39 m, 2.74 m |
   | Street, corner | 1.26 m, 2.00 m | 3.31 m, 3.44 m |
   | East of the lot | 2.40 m, 2.44 m | 3.40 m, 3.44 m |

   At the stair and the west side the camera still comes almost into the child. East of the lot it no longer does.
2. **At the door the child camera still shows almost only the ground** (0.60 m from the child), as in the fifth mockup.
3. **Sidewalk across:** the motorcycle blocks it, so both presets go around on the road at x 29.7–32. The adult also leaves it at x 14.4–15.3, at the pole.
4. **The adult is lifted by up to 0.21 m in a single frame** somewhere on the home sidewalk. The test allows 0.35 m. The child has at most 0.01 m there. The place was not located.
5. **Ends of the street at x 0 and 60:** no empty space is visible from the 72 places tested.
6. **`yard` over the backdrop south of y 0:** the smallest distance is 4 mm, and 30 of 180 points lie closer than 2 cm, near y −3.8. The houses stand in front of it. No flicker was seen in the still captures; motion was not tested.
7. **Other close surfaces that may flicker:** `S1_Street_dirt` with `S1_Street_joint` (0.8 m² in total, for example near (12.6, 6.2)) and `S1_Joint_N2_BLD004` with the old dirt ground (0.5 m², known before).
8. **In the finished street the player can still drop about 3 m** from the home's outer stair near (30.5, 19.4), onto reachable ground.

### Hidden, cut, or added beyond the brief

- **Hidden:** `ALLEY_Decals_001`–`002` and `BLD_Residential_001`–`004_Decals`, and, with roadworks only, `PROP_Street_Brick_Red`, as before.
- **Cut:** every `TERRAIN_*` object inside x −5 to 65, y −4 to 12.35. The cuts of the fifth mockup under the terrace and the old parapet stay. `TERRAIN_S1_Street` is gone.
- **Added:** 77 bases `S1_Base_*` under the moved houses, their steps, and railings. `S1_Street_KerbJoints`, without a collider: a dark strip 3 cm under the kerb stones, because one could look through their 12 mm joints, and the hidden bed of note 2. `S1_TerraceBed`, without a collider (note 3).
- **Poles and cables:** a cable between a pole and a moved house is moved by the pole's move at one end and the house's move at the other.
- **Call:** the way back ends after 0.15 s without movement. After such a stop beyond the line, only a player who keeps walking is called again.

### Open questions

1. Should the camera at the stair and at the door be solved together with Developer B before production?
2. Is it acceptable that the sidewalk across is blocked by the motorcycle and narrowed to 0.11 m at one pole?

### Play Mode kontrol listesi (Owner)

1. Unity Hub'da **Add > Add project from disk** ile şu klasörü ekle: `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-mockup-06\FavelaURPTest`
2. Unity 6000.3.12f1 ile aç. Project penceresinden `Assets/Scene1Mockup/Scene1_Mockup_R6.unity` sahnesini aç ve Play'e bas.
3. Tuşlar: `WASD` yürü, fare ile bak, `Shift` koş, `1` çocuk, `2` yetişkin, `3` göz kontrolü, `G` pazarın yanındaki geçidin kapısı, `K` yol çalışması / bitmiş sokak, `R` baştan başla, `Esc` fareyi bırak.

- [ ] Kapıdan ve terastan caddeye bak: iki yönlü, gerçek bir favela ana caddesi gibi mi?
- [ ] Kaldırımlar eski ve yıpranmış mı, yoksa fazla düzenli mi?
- [ ] Merdivenden kaldırıma in: baba doğru anda mı çağırıyor? Çocuk yola hiç basmamalı.
- [ ] Çağrıyı kaldırımın iki yanında ve arsanın doğusundaki açıklıkta dene: erken mi, geç mi, sinir bozucu mu?
- [ ] Geri dönerken kamera rahatsız edecek kadar yaklaşıyor mu, özellikle merdivende?
- [ ] Karşıdaki evler, direkler, kablolar ve motosiklet yerinde duruyor mu? Evlerin altında boşluk var mı?
- [ ] Evden pazara ve boş arsaya yürü: yol eskisi gibi mi?
- [ ] `K` ile bitmiş sokağa geç, kestirmeden arsaya yürü. `G` ile geçidi aç ve oradan dön.
- [ ] Zeminde delik, gökyüzü görünen yer ya da titreyen yüzey görürsen yerini not et.

**Stopped here, as the brief says.** No commit, push, PR, merge, or deletion. The Unity copy stays in place.
