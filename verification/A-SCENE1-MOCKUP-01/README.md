# A-SCENE1-MOCKUP-01 — Scene 1 grey walkable mockup

## Implementation Brief (route approved by the Owner 2026-12-23; brief awaiting Owner approval)

- **Task ID:** `A-SCENE1-MOCKUP-01`
- **Developer role:** Developer A. Terminal Claude Code implements, the Claude desktop session directs and reviews, and the Owner judges the result in Play Mode.
- **Branch and workspace:** new worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-mockup-01` on new branch `env/a-scene1-mockup-01`, from the `main` commit named in the kickoff prompt. Run `git status --short --branch` and `git lfs pull` first.
- **Unity copy:** `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-mockup-01\FavelaURPTest`. The mockup scene is built here and the Owner opens it here. You may seed `Library/` from `%LOCALAPPDATA%\Temp\favela-stageb-terrain-01\FavelaURPTest\Library`.
- **Relevant skills:** `favela-unity-pipeline`

### Goal

Build a grey, walkable version of the approved Scene 1 route so the Owner can walk it as a small child and judge four things: the length, the tightness, the order of the views, and the hillside reveal at the lot. The mockup is disposable. It is not production geometry, and nothing in it becomes a final asset.

### Owner decisions this depends on

1. Scene 1 is the walk of a son about 3 years old and his father, from home to the market and the empty lot beside it. The player controls the son.
2. The Owner chose the west route in its longer form, about 76 m: [plan image](../A-SCENE1-ROUTES-01/maps/S1_option_A_long_r2.png). Its labels are in Turkish.
3. The solid wall in front of the home is removed.
4. The open ground west of the market is closed with a house. A narrow gated passage stays on its north side.
5. The route is finished first. Two or three discoverables come later. The mockup only marks their three reserved spots.
6. `Rua Principal` is the only wide street. The market keeps at least 9.7 × 7.77 m and has a window or open corner facing the lot.
7. Only the route is playable. Everything else is unreachable.

### Layout data

[data/mockup_layout.json](data/mockup_layout.json) holds every coordinate, and this brief gives the intent. If they disagree, stop and report it.

- **Frame:** Blender metres. +X is east, +Y is north and uphill, +Z is up. Unity position = `(-X, Z, -Y)`.
- **Azimuths** run counter-clockwise from +X in the Blender XY plane.

The route starts at the front door (25.45, 16.35, z 2.43) and runs:

| Part | Where (Blender x, y) | Height |
| --- | --- | --- |
| Stair 1, 7 risers down | (21.6, 16.45) to (19.7, 17.5) | 2.43 → 1.35 |
| Narrow lane west, then north | to (15.2, 30.5) | 1.35 → 2.15 |
| Stair 2, 11 risers up | (14.8, 33.3) to (12.3, 36.0) | 2.50 → 4.30 |
| Upper terrace, around `S5B_C03` | to (16.2, 49.5) | 4.30 → 5.70 → 5.55 |
| Stair 3, 10 risers down | (16.2, 49.5) to (20.0, 49.0) | 5.55 → 4.00 |
| Lane south, then along the market front | to (31.3, 37.6) | 4.00 → 3.20 |
| Lot, northwest corner | (33.2, 35.8) | 3.20 |

### Task scope

**1. Scene.** In the Unity copy, create `Assets/Scene1Mockup/Scene1_Mockup_R1.unity` as a copy of `FavelaCompositionV2IntegratedR10_TerrainB3.unity`. Keep its lighting, sky, fog, and Stage B1 backdrop. All new assets go under `Assets/Scene1Mockup/`.

**2. Grey look.** Use flat URP Lit colors with no textures:

- existing buildings mid grey, new buildings light grey, stairs near white, ground darker grey;
- market pale blue, with its shopfront marked orange and its window toward the lot marked cyan;
- lot pale green, discoverable spots as flat yellow discs without colliders, closures dark red.

**3. Remove or open** (change copies in the mockup only):

- Hide the objects listed under `hidden_objects`: houses `S5B_E01`, `S5B_E03`, `CL08_D03`, and the Plaza tree and bench. Hide the `StageB3_Foliage` root.
- Remove the home wall between x 22 and 37. It belongs to the mesh `TERRAIN_Stage1_Concrete_Gray`, which also carries the terrace floor, so cut only the wall and keep the floor. Add a curb at most 0.30 m high.
- Open a 1.9 m gap in `WALL_District_Retaining_Rails` near (15.6, 49.45). The rail crosses the route just before stair 3.
- If another prop, pole, cable, or rail blocks the route or stands inside a new building, hide it and list it in the report.

**4. Add:**

- The 10 volumes in `new_buildings`, as plain extruded blocks with flat roofs. The one named `S1_mkt` is the market. No interiors.
- The three stairs with real steps, using the riser counts in the data. Stair 2 replaces the existing flight at the same place.
- Terrain: work on a mesh copy. The ground near stair 1 is up to 0.6 m above the planned step line, so lower it there. The passage needs up to about 0.2 m of cutting. Raise the lot, the apron, and the market floor to one level, z 3.20. No visible gap or lip above 0.05 m on the walking surface.
- The two walls in `new_walls`, the passage gate (solid, not see-through), and the seven `closures`, 2.0 m high.
- No fence around the lot. Any solid edge on its north or northeast side stays at or below 0.5 m.
- Three static 1.80 m grey figures without colliders for scale: one outside the front door, one at the top of stair 2, one in the apron.

**5. Player presets.** Put the mockup scripts under `Assets/Scene1Mockup/`. Do not edit the existing player or camera scripts. **The child values are assumptions for this mockup only. They are not agreed with Developer B and set no standard.**

| Key | Preset | Values |
| --- | --- | --- |
| 1 (default) | Child | Capsule height 0.95 m, radius 0.18 m, step offset 0.20 m; walk 1.0 m/s, run 1.6 m/s; `HybridCameraV2` pivot height 0.90 m, outdoor distance 2.4 m |
| 2 | Adult, for comparison | The values saved in R10, unchanged |
| 3 | Eye check | Child capsule and speeds, with a first-person camera 1.0 m above the ground and a 60° field of view |

Other keys: `G` opens or closes the passage gate, and `R` returns to the start. The gate starts closed. The player starts outside the front door, facing south. A small on-screen label in Turkish shows the active preset, the distance walked, the elapsed time, and the keys. Hide the old `ControlsHud`.

**6. Keep the player on the route.** The player must not be able to leave the route, the passage, the apron, and the lot, or fall off an edge. `HybridCameraV2` tests against every non-trigger collider on all layers, so an invisible wall collider would also push the camera. Limit the player's position in another way, or show that the camera is unaffected.

**7. Captures.** For each of the five `view_moments`, one image with the child camera and one from 1.0 m eye height. Add one top-down image with the route line, one look down each stair, and one of the closed gate from the lane side. JPG, 1280 × 720, under 6 MB in total.

### Writable paths

- `verification/A-SCENE1-MOCKUP-01/scripts/**`, `data/**` (new files only), and `captures/**`
- This `README.md`: append the report below the brief. Do not change the brief.
- The Unity copy named above, which stays outside Git

### Protected inputs

Everything else in the repository, including `unity/**`, `blend/**`, `export/**`, `src/**`, `docs/**`, `data/mockup_layout.json`, and `verification/A-SCENE1-ROUTES-01/**`. Never open the repository's own Unity project for this task. Hash `unity/FavelaURPTest/Assets`, `ProjectSettings`, and `Packages` before and after.

### Non-goals

- No textures, props, plants, signs, interiors, or final architecture
- No discoverables, football, father behavior, shopkeeper, dialogue, or sound
- No new hillside. The B1 backdrop stays as it is, so the distant view will still look sparse
- No Blender work, no new versioned FBX, and no scene inside the repository
- No route or width changes to improve the design. Report problems instead

### Acceptance criteria

| # | Criterion | Check |
| --- | --- | --- |
| 1 | The scene builds and opens in the Unity copy | Batch build exits 0, with 0 compile errors and 0 Console errors in a scripted Play Mode run |
| 2 | The route is walkable in both directions | Scripted walk with real controller movement, presets 1 and 2, gate closed: start to lot and back, no jump, no reset, never stuck longer than 2 s |
| 3 | The passage works as a short way back | Same walk through the passage with the gate open. With the gate closed, the player cannot pass |
| 4 | Length is right | Walked distance from door to lot corner is 76 m ± 3 m. Record the time for preset 1 |
| 5 | Widths match the plan | Ray test 1.1 m above the ground at all seven `width_stations`, within ± 0.20 m of `wall_to_wall_m` |
| 6 | Stairs match the plan | Riser counts 7, 11, 10. Each riser is 0.15–0.17 m |
| 7 | The lot, apron, and market floor are level | z 3.20 ± 0.02 m at 12 or more points |
| 8 | Downhill glimpse from the door | From moment 1 at eye height 1.0 m, rays at azimuths 271° to 281° and 5° downward hit nothing before y = 0 |
| 9 | Hillside reveal at the lot | From moment 4 at eye height 1.0 m, rays at azimuths 25° to 60° and 14° upward hit nothing within 60 m |
| 10 | The player cannot escape | Push outward every 1 m on both sides of the route and passage and around the apron and lot. 0 escapes, 0 falls |
| 11 | The repository's Unity project is untouched | Hashes identical before and after. `git status` shows only the writable paths |
| 12 | Length, tightness, view order, and reveal feel right | **Owner only, in Play Mode** |

If a check fails because the plan itself is wrong, keep the plan's values, report the failure with numbers, and do not redesign.

### Known unknowns

- The plan's widths and views were computed from a raster of the R7 model. The rail at stair 3 was missed there and found later by a ray test, so other small obstacles may exist.
- Hiding `CL08_D03` may expose unfinished faces on its neighbors. List them. Do not fix them.
- Stair 2 passes close to the new wall of the passage. Report the clear width there.

### Open questions, not for the implementer to settle

- Child height, speed, and camera (Developers A and B together)
- Whether the return is walked and whether it uses the passage
- What the three discoverables are

### Report and stop condition

Append below this brief: the checkpoint fields from `docs/DEVELOPMENT_WORKFLOW.md`, results for criteria 1–11 with commands and numbers, every check that did not run, every object hidden beyond the list, and a short **Play Mode checklist in Turkish** for the Owner with the exact folder to add in Unity Hub, the scene to open, and the keys.

**Stop there.** Do not commit, push, open a PR, merge, or delete anything. The Unity copy must stay in place until the Owner has walked it.
