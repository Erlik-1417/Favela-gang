# A-SCENE1-MOCKUP-05 — Scene 1 grey mockup, revision 6 layout

## Implementation Brief (Plan approved by the Owner, 2026-12-24)

- **Task ID:** `A-SCENE1-MOCKUP-05`
- **Developer role:** Developer A. Terminal Claude Code implements, the Claude desktop session directs and reviews, and the Owner judges the result in Play Mode.
- **Branch and workspace:** new worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-mockup-05` on new branch `env/a-scene1-mockup-05`, from the `main` commit named in the kickoff prompt. Run `git status --short --branch` and `git lfs pull` first.
- **Unity copy:** `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-mockup-05\FavelaURPTest`. Make it from the new worktree's Unity project. You may seed `Library/` from `%LOCALAPPDATA%\Temp\favela-stageb-terrain-01\FavelaURPTest\Library`.
- **Relevant skills:** `favela-unity-pipeline`

### Goal

Build the grey, walkable mockup of the Scene 1 layout, revision 6. It corrects what the Owner found while walking the fourth mockup: a bulge in the main street, a gap beside the wall near the market, and the closing of the roadworks on the lot side. The mockup is disposable and nothing in it becomes a final asset.

### Owner decisions this depends on

1. Scene 1 is the walk of a son about 3 years old and his father, from home to the market and the empty lot beside it. The player controls the son.
2. **The main street must be flat, without the bulge in front of the home.** The home stands on a terrace with a retaining wall, a stair down to the street, and a railing that keeps the view downhill.
3. **The terrace must not look tidy.** The first drawing had one even wall and one even railing, and the Owner said that it could damage the favela mood. The edge is made of pieces built at different times by different hands.
4. The yard wall near the market must not leave a gap to the building.
5. On the lot side the roadworks are closed by **striped tape with an orange, diamond-shaped roadworks sign on legs in front of it**. No text on the sign, and no pipes, earth, or mesh fence there. The Owner chose the orange diamond over a red triangle because the game is set in Brazil.
6. The Owner is happy with the upper street. Do not change it.
7. The lanes, the houses around the lot, the bare-earth lot, the three open places with the father's call, and the finished-street state stay from revision 5.
8. Textures, dirt, cables, plants, and detailed models belong to the production stage, not to this mockup.

Plan image, with labels in Turkish: [S1_option_A_r6_approved.png](../A-SCENE1-ROUTES-01/maps/S1_option_A_r6_approved.png). A larger view of the terrace: [S1_terrace_r6b_preview.png](../A-SCENE1-ROUTES-01/maps/S1_terrace_r6b_preview.png). Both are sketches that show the intended character.

### Layout data

[data/mockup_layout.json](data/mockup_layout.json) holds every coordinate, and this brief gives the intent. If they disagree, stop and report it.

- **Frame:** Blender metres. +X is east, +Y is north and uphill, +Z is up. Unity position = `(-X, Z, -Y)`.
- **Azimuths** run counter-clockwise from +X in the Blender XY plane.
- **New keys:** `street_surface`, `terrace`, `yard_wall`, `roadworks.tape_lot`, `roadworks.sign_lot`, `reach_points_later`, and `walk_back_m` for each place in `father_call`.
- **Changed keys:** `roadworks` (first trench part, `fence_home`, second heap, trench pipe), `father_call.cadde`, `hidden_objects`, `width_stations` (the eighth), `reach_points`, and `view_moments_added`.
- **Removed keys:** `terrace_curb`, `roadworks.fence_lot`, and `father_call.later_state_extra`.

### Starting point: the fourth mockup

The scripts of `A-SCENE1-MOCKUP-04` already build the scene, both states, the presets, the father's call, and the tests. They are in:

`C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-mockup-04\verification\A-SCENE1-MOCKUP-04\`

Read its report first, then copy the scripts into this task's `scripts/` and adapt them there. Everything the fourth mockup built stays the same unless this brief changes it. The worktrees and Unity copies of all earlier mockups are read-only: do not edit, clean, or delete them. The Owner may have one open, so do not close Unity or copy its `Library/`.

### Task scope

**1. Scene.** Create `Assets/Scene1Mockup/Scene1_Mockup_R5.unity` in the new Unity copy, as a copy of `FavelaCompositionV2IntegratedR10_TerrainB3.unity`. Keep its lighting, sky, fog, and Stage B1 backdrop. All new assets go under `Assets/Scene1Mockup/`.

**2. Removed.** The terrace curb, the terrace strip, and the mesh fence on the lot side of the fourth mockup, and the old yard wall (`hidden_objects.old_yard_wall`).

**3. Main street** (`street_surface`). Lower the ground copy in front of the terrace to the given rule. The surface is continuous, with no step above 0.03 m at the blends or at y 10. South of y 10 nothing changes. No old ground, curb, or prop may stay above the new surface.

**4. Terrace** (`terrace`), in both states

- Ground behind the edge by `ground_rule`. The Stage 1 ground pieces that stick out south of the new edge are cut.
- The 13 `edge_pieces`, each with its own wall color and its own thing on top: brick parapet, iron bars, pipe railing, pierced blocks, or metal sheets. The pieces keep their offsets and different heights. **Do not align, even out, or mirror them.** Bars, pipes, and pierced blocks are see-through. Each piece gets one plain collider that includes what stands on top.
- `east_bank_wall`, unfinished `pillars` with rebar, `surface_patches`, blue `water_tank` on a brick base, `stacked_bricks`, and `washing_line`. Cloths and rebar have no collider.
- The stair in front of the door, with the uneven steps exactly as in `stair.steps`.
- Simple shapes in flat colors that follow the names in the data. No textures.

**5. Yard wall** (`yard_wall`). It touches `CL08_D04` and `S1_F1` without a gap that can be seen or walked through.

**6. Roadworks, age 3 state** (`roadworks`)

- The trench ends 0.5 m before the retaining wall. Its earth walls close it on that side too.
- The home side keeps its orange mesh fence, both heaps, the pipe stack, the trench pipe, the plank, and the three cast steps, with the new positions in the data.
- The lot side gets `tape_lot`: two posts and three striped strips, with one plain collider. In front of it stands `sign_lot`, readable from the lot. The symbol is a worker with a shovel beside a heap, built from flat shapes or a small self-made image. Do not download anything.

**7. Later state.** The key `K` works as before. The trench is filled, and the fence, heaps, pipes, plank, tape, and sign are gone. The terrace, its stair, and its edge stay. The player can walk `short_cut` from the door to the lot.

**8. The father's call** (`father_call`). Same component, with two changes:

- Street in front of the home: the first line crosses the stair, and the turn line is a three-sided box on the street. Both states use the same lines.
- The child walks back until it is `walk_back_m` inside the turn line, instead of always 1.5 m. It is 0.7 m east of the lot, because a house stands 1.1 m behind the line there. The limit of 3 s stays.

**9. No invisible walls.** The safety net stays at least 0.5 m outside every real edge and at least 0.5 m beyond every `turn_line`. The adult's exception at the terrace curb is no longer needed: remove it.

**10. Player presets, keys, and label.** Unchanged: `1` child (default), `2` adult, `3` eye check, `G` passage gate, `K` roadworks open or finished, `R` restart. **The child values are assumptions for the mockups only. They are not agreed with Developer B and set no standard.** Do not edit the existing player or camera scripts.

**11. Captures.** JPG, 1280 × 720, under 6 MB in total:

- the five `view_moments_added`, with the child camera and from 1.0 m eye height;
- `terrace from the door` and `tape and sign from the lot` again in the later state, from 1.0 m eye height;
- `view_moments` 1, 4, and 5 from 1.0 m eye height;
- one image of the first call text on the stair;
- two top-down images, one per state, with the route, the trench or short cut, and the call lines.

Look at every final capture yourself before reporting.

### Writable paths

- `verification/A-SCENE1-MOCKUP-05/scripts/**`, `data/**` (new files only), and `captures/**`
- This `README.md`: append the report below the brief. Do not change the brief.
- The new Unity copy named above, which stays outside Git

### Protected inputs

Everything else in the repository, including `unity/**`, `blend/**`, `export/**`, `src/**`, `docs/**`, `data/mockup_layout.json`, and the other `verification/` folders. Also the worktrees and Unity copies of the four earlier mockups. Never open the repository's own Unity project for this task. Hash `unity/FavelaURPTest/Assets`, `ProjectSettings`, and `Packages` before and after.

### Non-goals

- No father character, voice, sound, dialogue system, shopkeeper, football, or discoverables
- No textures, plants, cables, text signs, machines, interiors, or final architecture
- No Blender work, no new versioned FBX, and no scene inside the repository
- No camera changes, and no layout changes to improve the design. Report problems instead

### Acceptance criteria

| # | Criterion | Check |
| --- | --- | --- |
| 1 | The scene builds and opens in the Unity copy | Batch build exits 0, with 0 compile errors and 0 Console errors in a scripted Play Mode run. Count the known `UnityEditor.Search` startup exception separately |
| 2 | The route still works in both directions | Scripted walk with real controller movement, presets 1 and 2, age 3 state, gate closed: no jump, no reset, never stuck longer than 2 s, 74 m ± 3 m, and no father text |
| 3 | The gated passage still works | Same walk through it with the gate open. With the gate closed, the player cannot pass |
| 4 | The main street has no bulge | Heights on a 0.25 m grid (x 16 to 40, y 8 to the terrace edge) within ± 0.03 m of `street_surface` or, outside the rule, of the old ground. No neighboring samples differ by more than 0.08 m, except at walls and the stair |
| 5 | The stair works | Presets 1 and 2 walk from the door to (25.4, 11.2) and back without a jump, walking and running, 5 runs each. The walk back up is a separate run with the call switched off |
| 6 | The terrace edge holds | Presets 1 and 2 run into every edge piece and every joint between pieces, −60° to 60°, walking and running, both states: nobody gets over, through, or onto it |
| 7 | The roadworks close the street | Same for the home fence and the tape with the sign, 9 runs each: passed 0 times, nobody falls into the trench |
| 8 | The short cut works in the later state | Presets 1 and 2 walk `short_cut` both ways without a jump. Length 20 m ± 2 m. Clear width at least 1.0 m everywhere |
| 9 | The open places are open | Preset 1 reaches every point in `reach_points`, starting from the route. In the later state also `reach_points_later` |
| 10 | The call-back works | Per place, presets 1 and 2, walking and running, 5 runs each at different angles: first text shown, turn line overshot by at most 0.3 m, child back inside within 3 s, control returned, no frame move above the current speed, no teleport. For the street, runs through all three sides of the turn line |
| 11 | The call-back cannot be beaten | Per place and preset, 60 s of holding a direction outward and random input: never more than 0.5 m past the turn line, never stuck without control for more than 3 s |
| 12 | No invisible wall, no escape | Outward pushes every 1 m around the reachable area in both states: every stop is a real object or the father's call. The safety net stops presets 1 and 2 0 times. 180 s of random running per preset and state: 0 escapes, 0 falls |
| 13 | Lanes, closures, and the new yard wall | Nine `width_stations` within ± 0.10 m of `wall_to_wall_m`, leaving out the leaf of gate `d`. Every closure and lane side wall within 0.05 m of a wall at both ends. The yard wall leaves at most 0.05 m at each end, from the ground to its top |
| 14 | The views hold | The rays in `hill_view_checks` hit no neighborhood object within 60 m. From the door (25.45, 16.2, 3.43), azimuths 271° to 281° at −1° meet no neighborhood object except `UTIL_District_Poles`; the backdrop or the sky is fine |
| 15 | No bare hillside ground behind the open places | Same rays as criterion 11 of the fourth mockup, upper street and east of the lot |
| 16 | The repository's Unity project is untouched | Hashes identical before and after. `git status` shows only the writable paths |
| 17 | The street feels flat, the terrace feels like a favela, the sign reads at once, and the call on the stair is not annoying | **Owner only, in Play Mode** |

If a check fails because the plan itself is wrong, keep the plan's values, report the failure with numbers, and do not redesign.

### What the director already measured

On the geometry dump of the fourth mockup, not in Unity, with the plan rebuilt from this task's layout data: [check_r6.py](../A-SCENE1-ROUTES-01/scripts/check_r6.py), results in [check_r6_output.txt](../A-SCENE1-ROUTES-01/check_r6_output.txt). In both states, a flood fill on a 0.05 m grid finds no way out for child and adult, and every reach point is reached. These results do not replace the checks above.

### Known unknowns

- The steps are up to 0.177 m high. The child preset climbs 0.20 m, which is an assumption. Report it if the child hesitates on the stair.
- The street rises about 7° from y 10 toward the terrace wall. Report it if the child slides.
- At the edges of the upper street the child walks back along a house wall and may use the full 3 s. The Owner accepts that place as it is.
- The child camera comes as close as 0.15 m in corners. Record the camera distance on the stair and during the call-back; do not change the camera.
- The street is 4.7 to 5.9 m wide in front of the terrace. Whether that suits vehicles in later scenes is not decided.
- `S1_G2` touches the roof edge of `S5B_F02`. Report visible flicker, also between the new terrace pieces.

### Open questions, not for the implementer to settle

- What the father really says, how he moves, and what happens at each age (with Developer B)
- Child height, speed, and camera, including the downhill view at the door
- The size and color of the lot
- Whether the return is walked, whether it uses the passage, and what the discoverables are

### Report and stop condition

Append below this brief: the checkpoint fields from `docs/DEVELOPMENT_WORKFLOW.md`, results for criteria 1–16 with commands and numbers, every check that did not run, every object hidden, cut, or added beyond this brief, and a short **Play Mode checklist in Turkish** for the Owner with the exact folder to add in Unity Hub, the scene to open, and the keys.

**Stop there.** Do not commit, push, open a PR, merge, or delete anything. The Unity copy must stay in place until the Owner has walked it.

## Implementation Report (2026-12-24)

### Checkpoint

- **Task ID:** `A-SCENE1-MOCKUP-05`
- **Developer role:** Developer A, implementation session (terminal Claude Code)
- **Branch and workspace:** `env/a-scene1-mockup-05` in `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-mockup-05`, base commit `2ebf033`. Nothing is committed.
- **Modified files:** this `README.md` (report appended). New files only in `scripts/`, `data/`, and `captures/`; the folder is about 3 MB.
- **Output assets:** `Assets/Scene1Mockup/Scene1_Mockup_R5.unity` in `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-mockup-05\FavelaURPTest`, outside Git
- **Visual evidence paths:** `captures/`, 18 JPG, 1280 × 720, 1.3 MB. The implementer looked at every final capture.
- **Validation results:** criteria 1–3 and 5–16 pass by script, with the notes below. **Criterion 4 misses one limit by 3 mm** (0.083 m against 0.08 m), on old ground that the brief leaves unchanged.
- **Unperformed checks:** listed below
- **Known limitations:** listed under findings
- **Approval requirements:** the Owner's Play Mode (criterion 17). Commit, push, PR, merge, and any deletion need the Owner's approval.

### Commands

From `scripts/`, in Git Bash:

```sh
sh run_unity.sh build               # exit 0, 0 compile errors
sh run_unity.sh dump                # exit 0
sh all_checks.sh all                # flood fills, offline geometry checks, all Play Mode parts, captures
sh run_unity.sh play edgectl,edge   # final edge test, after its criterion was corrected (note 1)
```

All parts except `edge` come from the one full run on the final scene. Only the edge test code changed after that. Results: `data/play_*.txt`, `data/geometry_checks.txt`, `data/net_report.txt`, `data/call_runs.csv`. `play_console_all_parts.txt` belongs to the full run, `play_console.txt` to the last edge run.

### Results

| # | Result | Numbers |
| --- | --- | --- |
| 1 | PASS | Build exit 0, 0 compile errors, 0 Console errors in Play Mode. The known `UnityEditor.Search` startup exception occurred once per session and is not counted |
| 2 | PASS | Child 74.0 m out and 73.8 m back, adult 74.1 m and 74.0 m. Longest time without progress 0.22 s, no jump, 0 net corrections, 0 father texts |
| 3 | PASS | Through the open passage 45.1–45.9 m, both presets, both ways. The closed gate stops both presets from both sides |
| 4 | **FAIL by 3 mm** | Heights: 1,792 samples, at most 0.017 m off the rule or the old ground. Neighbors: at most 0.083 m, at (38.00, 9.75) to (38.00, 10.00). The fourth mockup's ground has 0.084 m at the same place, so it is the old slope, not the new street. Largest step between samples 1 cm apart: 0.02 m. See finding 1 for the row y 10.0 |
| 5 | PASS | 80 walks (both states, both presets, walking and running, 5 each, down and up): all arrive, longest time without progress 0.03 s, no jump. Risers 0.149–0.177 m |
| 6 | PASS, see note 1 | 2,332 runs into the edge, both states: nobody over, through, or onto it, 0 net corrections. Pieces that could not be tested are listed below |
| 7 | PASS | Home fence: 27 runs per piece, preset, and speed. Tape with sign: 38 (child) and 33 (adult) per speed, and the same again with the sign's collider off so that the tape itself is hit. Passed 0, fell into the trench 0 |
| 8 | PASS | 20.6–21.5 m, both presets, both ways, walking and running, no jump. Risers 0.156–0.163 m. Narrowest place 1.03 m at (31.41, 24.26) |
| 9 | PASS | The child reaches all 22 points with roadworks and all 24 in the finished street |
| 10 | PASS, see note 2 | 240 runs, 0 bad, all three street sides crossed. Furthest past the turn line 0.17 m, back inside after 0.33 s at most, control back after 2.15 s at most, no frame move above the current speed |
| 11 | PASS | 24 runs of 60 s: at most 0.17 m past the turn line, at most 2.00 s without control, 0 net corrections |
| 12 | PASS, see note 3 | 355 and 421 pushes with the child, 341 and 399 with the adult (roadworks, finished): 0 escapes, 0 falls below the reachable floor, 0 net corrections, no stop without a real object or a call. Four random runs of 180 s: the same |
| 13 | PASS | All nine widths equal the plan to 0.01 m, in both states. Closures and lane walls within 0.05 m, except that closure `l` reaches 0.09 m into the home's wall at 1.0 m height, as before, and leaves no gap. Yard wall: no gap at either end from the ground to the top; it overlaps `CL08_D04` by 0.17–0.23 m and `S1_F1` by 0.02 m |
| 14 | PASS | 21 rays at moment 4 and 42 at moment 5: 0 neighborhood hits within 60 m. From the door only `UTIL_District_Poles`, at 273.5–274.5° |
| 15 | PASS | 12,584 rays from the upper street and 9,438 from the east: every one hits a neighborhood object |
| 16 | PASS | 685 files, hashes identical (`data/unity_hashes_before.txt`, `data/unity_hashes_after.txt`). `git status` shows only this task folder |
| 17 | Not run | Owner only |

**Notes on tests changed after a failure**

1. **Terrace edge (criterion 6).** The first test called every player above z 2.47 "on top", and failed runs that had only crossed a 1.5 cm surface patch. A second version compared heights and failed on stair risers. The final version looks at which collider the player stands on. A control places the player on top of every piece: the child is recognized on 13 of 13. The adult is recognized on 11; on pieces 02 and 07 a pillar fills the short piece and pushes the adult off, so nobody can stand there.
2. **Call angles, east side of the street (criterion 10).** At 20° the player ran into the terrace wall at (28.9, 12.5) and never reached the turn line. The angles are now −15, −8, 0, 5, and 10 degrees.
3. **One adult push in the finished street (criterion 12).** The push from (30.5, 19.4) first drops about 3 m from the home's outer stair, and the test ended before the player reached anything. Such a push may now last longer.
4. **Tape (criterion 7).** The first test demanded contact with the tape, but the sign in front always stops the player first. That is why the tape is now also tested alone.
5. **Offline checks.** Samples inside wall ends and the trench pipe's top gave false failures. Wall ends are left out (3 samples), the pipe tolerance is 0.33 m, and the row y 10.0 is reported by itself (finding 1).
6. **Yard wall.** This was a real fault in the scene: the wall stood 1 cm proud of `S1_F1`, and its shaded end looked like a black gap. The east end is now 12 mm north of the plan. The numbers above are from after the fix.

### Checks that did not run

- Manual keyboard and mouse, including the keys pressed by hand. Scripts call the same functions.
- Edge pieces the player cannot reach. With roadworks: pieces 09–13 and the joints from 08-09 on, for both presets. For the adult, in both states, also piece 02, and in the finished street joints 11-12 and 12-13.
- Lane wall 2 with the adult: only 3 runs were possible, and none touched the wall itself.
- Flicker in motion. Only surfaces closer than 4 mm were searched offline.
- Frame rate
- `survey_walk.py` was copied and not run.

### Findings

1. **The brief contradicts itself at y 10.** The old ground at y 10.0 lies up to 0.105 m above `street_surface` (41 of 97 samples by more than 0.03 m), and south of y 10 nothing may change. The old height is kept at y 10.0 and ramped out by y 10.3, so there is no step.
2. **At the door the child camera shows almost only the ground.** At "terrace from the door" the house wall behind pushes the camera to 0.60 m from the child, looking steeply down (`terrace_from_the_door_childcam.jpg`). The terrace is not visible in that view.
3. **The camera comes very close during the call-back.** Smallest distance for the child: 0.18 m in the street, 0.21 m on the upper street, 0.19 m east of the lot. For the adult in the street: 0.15 m. On the stair: 1.93 m for the child, 0.51 m for the running adult.
4. **The child does not hesitate on the stair and does not slide.** Standing still for 5 s at three places on the street and one on the stair, both presets moved 0.000 m.
5. **The upper street no longer needs the full 3 s:** control returns after 1.65 s at most.
6. **From the child camera the father-sized figure hides half of the sign** (`tape_and_sign_from_the_lot_childcam.jpg`). From 1.0 m eye height the sign reads clearly, but the trench behind it is hardly visible.
7. **In the finished street the player can still drop about 3 m** from the home's outer stair near (30.5, 19.4) into the lane, onto reachable ground.
8. **Street width in front of the terrace:** 5.96 m at x 20.5, 5.02 m at x 29, 4.66 m at x 31, 5.25 m at x 34.
9. **Close surfaces that may flicker:** `S1_Joint_N2_BLD004` with the old dirt ground (0.5 m², known from the fourth mockup). The new terrace pairs lie on undersides or inside other pieces. No pair between `S1_G2` and `S5B_F02` was found.

### Hidden, cut, or added beyond the brief

- **Hidden:** `ALLEY_Decals_001`–`002`, `BLD_Residential_001`–`004_Decals`, and, with roadworks only, `PROP_Street_Brick_Red`, all as in the fourth mockup.
- **Cut:** the old parapet completely, down to its base. Ground objects inside x 16–39.4, y 10–12.6 and x 20.2–37.2, y 12.6–14.8 are cut and replaced by `TERRAIN_S1_Street` and `TERRAIN_S1_Terrace`.
- **Blends:** besides the ramp at y 10.0–10.3, one at x 38.6–39.4 for y 12.3–12.6.
- **Terrace pieces:** wall tops lie 5–15 mm above plan, against flicker. Pieces overlap at the corners, and piece 01 reaches 5 cm into `S1_A1`. The plain colliders are up to about 0.1 m thicker than thin railings. Patches are 1.5 cm high without a collider. A slab closes y 14.80–14.86 under the last riser.
- **Tape and sign:** the tape is fitted to the walls and slightly longer than plan. The sign has a backing plate and one box collider.
- **Kept:** all scale figures, including `S1_Figure180_1` at (27, 16.7).
- **Call:** the early call for a running adult is removed. Every way to a turn line now passes a first line, and the largest overshoot is 0.17 m.

### Open questions

1. Is 0.083 m between neighbors on the old ground at (38, 9.75) acceptable, or may a later revision touch the ground south of y 10?
2. Should the first view at the door be solved with the child camera (together with Developer B) or with the player's start position?
3. Should the father-sized figure near the sign move, so that it does not cover it?
4. Is the 3 m drop from the home's outer stair acceptable in later scenes?

### Play Mode kontrol listesi (Owner)

1. Unity Hub'da **Add > Add project from disk** ile şu klasörü ekle: `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-mockup-05\FavelaURPTest`
2. Unity 6000.3.12f1 ile aç. Project penceresinden `Assets/Scene1Mockup/Scene1_Mockup_R5.unity` sahnesini aç ve Play'e bas.
3. Tuşlar: `WASD` yürü, fare ile bak, `Shift` koş, `1` çocuk, `2` yetişkin, `3` göz kontrolü, `G` pazarın yanındaki geçidin kapısı, `K` yol çalışması / bitmiş sokak, `R` baştan başla, `Esc` fareyi bırak.

- [ ] Kapıda dur ve bak: çocuk kamerası yere fazla mı bakıyor? `3` ile karşılaştır.
- [ ] Teras derme çatma bir favela terası gibi mi, yoksa fazla düzenli mi?
- [ ] Merdivenden in ve çık, yürüyerek ve koşarak: takılma ya da sarsılma var mı?
- [ ] Ana caddede yürü: düz hissettiriyor mu, hâlâ bir tümsek var mı?
- [ ] Merdivende ve caddede babanın çağrısı: yazı okunuyor mu, geri dönüş doğal mı, sinir bozucu mu?
- [ ] Çağrıyı caddenin üç yönünde, üst sokakta ve arsanın doğusunda dene. Kamera rahatsız edecek kadar yaklaşıyor mu?
- [ ] Terasın kenarlarına yürü ve koş: üstüne çıkabiliyor ya da aşabiliyor musun?
- [ ] Evden pazara ve boş arsaya yürü. Pazarın yanındaki yeni duvar doğal duruyor mu?
- [ ] Arsadan şeride ve tabelaya bak: yol çalışması olduğu hemen anlaşılıyor mu?
- [ ] `K` ile bitmiş sokağa geç ve kapıdan arsaya kestirmeden yürü.
- [ ] `G` ile kapıyı aç ve pazarın yanındaki geçitten dön.
- [ ] Yürürken titreyen yüzey görürsen yerini not et.

**Stopped here, as the brief says.** No commit, push, PR, merge, or deletion. The Unity copy stays in place.
