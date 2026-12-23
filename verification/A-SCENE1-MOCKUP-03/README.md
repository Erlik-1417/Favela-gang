# A-SCENE1-MOCKUP-03 — Scene 1 grey mockup, revision 4 layout

## Implementation Brief (Approved by Owner 2026-12-24)

- **Task ID:** `A-SCENE1-MOCKUP-03`
- **Developer role:** Developer A. Terminal Claude Code implements, the Claude desktop session directs and reviews, and the Owner judges the result in Play Mode.
- **Branch and workspace:** new worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-mockup-03` on new branch `env/a-scene1-mockup-03`, from the `main` commit named in the kickoff prompt. Run `git status --short --branch` and `git lfs pull` first.
- **Unity copy:** `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-mockup-03\FavelaURPTest`. Make it from the new worktree's Unity project. You may seed `Library/` from `%LOCALAPPDATA%\Temp\favela-stageb-terrain-01\FavelaURPTest\Library`.
- **Relevant skills:** `favela-unity-pipeline`

### Goal

Build the grey, walkable mockup of the Scene 1 layout, revision 4. The lanes stay as they are. The area around the lot changes, and **real walls, gates and curbs stop the player everywhere, never an invisible wall on open ground.** The mockup is disposable and nothing in it becomes a final asset.

### Owner decisions this depends on

1. Scene 1 is the walk of a son about 3 years old and his father, from home to the market and the empty lot beside it. The player controls the son.
2. The Owner walked the second mockup (`A-SCENE1-MOCKUP-02`, revision 3). **The tight lanes and the real closures are accepted. Do not change the lanes.**
3. The houses around the lot looked like a one-storey estate. `S1_F1` becomes three storeys. `S1_F2` and `S1_F3` become one two-storey block, `S1_F23`.
4. The lot is smaller and is **bare earth**. The Owner marked this as an important detail. Nothing about it may look like grass.
5. The green terraces are removed. They looked like rich landscaping.
6. The invisible wall around the lot is removed. The player may walk on all the open ground between the lot and the houses. No wall is built along the old line.
7. The market keeps its place, size, and window facing the lot. The gated passage beside it is still a possible short way back, shut on the way out.
8. Discoverables come later. Only their three reserved spots are marked.

Plan image, with labels in Turkish: [S1_option_A_r4.png](../A-SCENE1-ROUTES-01/maps/S1_option_A_r4.png). Preview of the lot: [S1_lot_r4b_preview.png](../A-SCENE1-ROUTES-01/maps/S1_lot_r4b_preview.png).

### Layout data

[data/mockup_layout.json](data/mockup_layout.json) holds every coordinate, and this brief gives the intent. If they disagree, stop and report it. Changed buildings and closures carry `changed_in_revision_4: true`.

- **Frame:** Blender metres. +X is east, +Y is north and uphill, +Z is up. Unity position = `(-X, Z, -Y)`.
- **Azimuths** run counter-clockwise from +X in the Blender XY plane.

### Starting point: the second mockup

The scripts of `A-SCENE1-MOCKUP-02` already build the scene, the presets, and the tests. They are **uncommitted**, in:

`C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-mockup-02\verification\A-SCENE1-MOCKUP-02\`

Read its report first, then copy the scripts into this task's `scripts/` and adapt them there. Everything the second mockup built stays the same unless this brief changes it, including its hidden objects, cut rails, joints, stairs, projections, and scale figures. The worktrees and Unity copies of both earlier mockups are read-only: do not edit, clean, or delete them. The Owner may have one open, so do not close Unity or copy its `Library/`.

### Task scope

**1. Scene.** Create `Assets/Scene1Mockup/Scene1_Mockup_R3.unity` in the new Unity copy, as a copy of `FavelaCompositionV2IntegratedR10_TerrainB3.unity`. Keep its lighting, sky, fog, and Stage B1 backdrop. All new assets go under `Assets/Scene1Mockup/`.

**2. Houses around the lot**

- `S1_F1`: three storeys, 0.6 m wider to the west so that it touches `CL08_D04`.
- `S1_F23`: one block, two storeys, 2.5 m closer to the lot than the old pair.
- `S1_A4`: two storeys, moved west to x 41.8–46.0. Remove the old joint `S1_Joint_A4_E2`. Close any slit that can be seen from the playable area.
- Doors and windows are flat dark cards as before, on every storey of the walls that face the open ground. The doors stand on the new ground.

**3. Ground**

- Remove both green terraces and their edges.
- Build `open_ground` with its `height_rule`: level at z 3.20 up to y 38.0, then a straight slope to z 3.55 at y 43.6. The old ground must not show through; it does near x 46–48, y 42.7–45.8 today. East of the old lot the ground drops to about z 2.6 today; raise it. Blend into the market floor and the lane with no lip above 0.05 m.
- `lot`: the irregular polygon, flat brown earth, about 38 m². It lies flush with the ground around it, without a curb, line, or fence. No green anywhere on or around it.
- Climbing alley: 10 steps from (42.4, 43.9) up to the landing at z 5.3, seen behind gate `g`.

**4. Closures.** Twelve in total, in `closures`. `a`, `b`, `c`, `d`, and `f` are unchanged. `e` moves with `S1_A4`. New: `g`, `h`, `i`, `j`, `k`, `l`. Same construction as before: solid gates dark metal grey, brick dull brown, thin bars about 0.12 m apart with one plain collider. Each touches something solid at both ends, with at most 0.05 m of gap. The south end of `k` stands on the curb and gets a masonry post. Trim an end that runs into a wall.

**5. Terrace curb.** Extend the existing curb from x 22.0 west to `S1_A1`, from `terrace_curb`. Its top stays at z 2.71, so that the downhill view at the door stays open.

**6. No invisible walls.** The position limit of the earlier mockups may stay only as a safety net. Its edge lies at least 0.5 m outside every real wall, gate, and curb, so preset 1 never touches it. The one exception is the adult preset at the terrace curb: its 0.3 m step may climb the curb, and the safety net may stop it there.

**7. Player presets, keys, and label.** Unchanged: `1` child (default), `2` adult, `3` eye check, `G` passage gate, `R` restart, and the Turkish on-screen label. **The child values are assumptions for the mockups only. They are not agreed with Developer B and set no standard.** Do not edit the existing player or camera scripts.

**8. Camera record, a measurement and not a pass or fail.** As in the second mockup, every 0.5 m of the scripted child walk, both directions. Add one loop around the open ground, 0.5 m from the houses and gates.

**9. Captures.** JPG, 1280 × 720, under 6 MB in total:

- each of the five `view_moments`, with the child camera and from 1.0 m eye height;
- the seven changed closures `e` and `g` to `l`, from the walkable side at 1.0 m eye height;
- the open ground, from its northeast corner toward the market and the lot, with the child camera;
- one top-down image with the route line and the area the player can reach.

### Writable paths

- `verification/A-SCENE1-MOCKUP-03/scripts/**`, `data/**` (new files only), and `captures/**`
- This `README.md`: append the report below the brief. Do not change the brief.
- The new Unity copy named above, which stays outside Git

### Protected inputs

Everything else in the repository, including `unity/**`, `blend/**`, `export/**`, `src/**`, `docs/**`, `data/mockup_layout.json`, and the other `verification/` folders. Also the worktrees and Unity copies of both earlier mockups. Never open the repository's own Unity project for this task. Hash `unity/FavelaURPTest/Assets`, `ProjectSettings`, and `Packages` before and after.

### Non-goals

- No textures, props, plants, signs, cables, water tanks, laundry, interiors, or final architecture
- No discoverables, football, father behavior, shopkeeper, dialogue, or sound
- No new hillside, no Blender work, no new versioned FBX, and no scene inside the repository
- No camera changes, and no layout changes to improve the design. Report problems instead

### Acceptance criteria

| # | Criterion | Check |
| --- | --- | --- |
| 1 | The scene builds and opens in the Unity copy | Batch build exits 0, with 0 compile errors and 0 Console errors in a scripted Play Mode run. Count the known `UnityEditor.Search` startup exception separately |
| 2 | The route still works in both directions | Scripted walk with real controller movement, presets 1 and 2, gate closed: no jump, no reset, never stuck longer than 2 s. 74 m ± 3 m from door to lot |
| 3 | The passage works as a short way back | Same walk through the passage with the gate open. With the gate closed, the player cannot pass |
| 4 | The lanes did not change | Ray test 1.1 m above the ground at all nine `width_stations`, within ± 0.10 m of `wall_to_wall_m`, leaving out the leaf of gate `d` |
| 5 | The open ground is really open | Preset 1 walks to every point in `reach_points` from the route. Each arrives within 0.3 m |
| 6 | **No invisible wall** | Log which object stops the player. Preset 1 pushes outward every 1 m along the whole edge of the reachable area, in lanes, terrace, and open ground: the safety limit stops it **0 times**. Preset 2: 0 times except at the terrace curb |
| 7 | The player cannot get out | The pushes of criterion 6, plus 180 s of random running per preset with the gates shut: 0 escapes, 0 falls |
| 8 | Every closure is closed | Both ends within 0.05 m of a wall at 0.3 m and 1.0 m above the ground; for the south end of `k`, of the curb or its post |
| 9 | The ground is right | At 20 or more points of `open_ground`, within ± 0.03 m of the height rule. Lot, apron, and market floor at z 3.20 ± 0.02 m. No lip above 0.05 m. No old ground above the new |
| 10 | The lot is bare earth and has the right size | Area 38 ± 1 m². No green material is assigned to any `S1_*` object |
| 11 | The hillside still shows | At eye height 1.0 m, the rays in `hill_view_checks` hit no neighborhood object within 60 m. `BKD_*` hits are allowed |
| 12 | Downhill glimpse from the door | From moment 1 at eye height 1.0 m, rays at azimuths 271° to 281° and 5° downward hit no house before y = 0. The pole may be hit |
| 13 | The repository's Unity project is untouched | Hashes identical before and after. `git status` shows only the writable paths |
| 14 | The lot area feels like a favela: house heights, the earth lot and its size, the open ground, the new gates | **Owner only, in Play Mode** |

If a check fails because the plan itself is wrong, keep the plan's values, report the failure with numbers, and do not redesign.

### What the director already measured

On the geometry dump of the second mockup, not in Unity: [check_r4.py](../A-SCENE1-ROUTES-01/scripts/check_r4.py), results in [check_r4_output.txt](../A-SCENE1-ROUTES-01/check_r4_output.txt). A child-size flood fill with all gates shut and no invisible limit covers about 430 m² and finds no way out. All closure ends fit. The two hillside checks are clear. These results do not replace the checks above, because they ignore the new ground, the capsule shape, and real movement.

### Known unknowns

- Ground props now stand inside the area the player can reach, and the kerb `S5C_Edge_D04_Structure` lies in front of `S1_F1`. Report anything that traps or trips the player. Do not remove it on your own.
- Taller houses hide more of the hillside. Compared with the second mockup, its visible part shrinks by about 45% on reaching the lot and 21% from the lot's south side. This is accepted in the plan.
- The roof edge of `CL08_D04` runs about 0.1 m into `S1_F1`. Report visible flicker.
- A small open pocket lies west of stair 2, in front of gate `i`. Its ground is sloped. Report it if the child slides or gets stuck there.

### Open questions, not for the implementer to settle

- Child height, speed, and camera (Developers A and B together), including how the downhill view at the door is shown
- Whether the return is walked and whether it uses the passage
- What the three discoverables are

### Report and stop condition

Append below this brief: the checkpoint fields from `docs/DEVELOPMENT_WORKFLOW.md`, results for criteria 1–13 with commands and numbers, the camera record, every check that did not run, every object hidden or cut beyond the second mockup, and a short **Play Mode checklist in Turkish** for the Owner with the exact folder to add in Unity Hub, the scene to open, and the keys.

**Stop there.** Do not commit, push, open a PR, merge, or delete anything. The Unity copy must stay in place until the Owner has walked it.
