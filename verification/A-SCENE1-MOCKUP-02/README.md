# A-SCENE1-MOCKUP-02 — Scene 1 grey mockup, revision 3 layout

## Implementation Brief (Approved by Owner 2026-12-23)

- **Task ID:** `A-SCENE1-MOCKUP-02`
- **Developer role:** Developer A. Terminal Claude Code implements, the Claude desktop session directs and reviews, and the Owner judges the result in Play Mode.
- **Branch and workspace:** new worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-mockup-02` on new branch `env/a-scene1-mockup-02`, from the `main` commit named in the kickoff prompt. Run `git status --short --branch` and `git lfs pull` first.
- **Unity copy:** `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-mockup-02\FavelaURPTest`. Make it from the new worktree's Unity project. You may seed `Library/` from `%LOCALAPPDATA%\Temp\favela-stageb-terrain-01\FavelaURPTest\Library`.
- **Relevant skills:** `favela-unity-pipeline`

### Goal

Build a grey, walkable version of the Scene 1 layout, revision 3, so the Owner can judge whether the neighborhood now feels like a favela: tight lanes, attached houses, and a filled hillside across from the lot. The mockup is disposable and nothing in it becomes a final asset.

### Owner decisions this depends on

1. Scene 1 is the walk of a son about 3 years old and his father, from home to the market and the empty lot beside it. The player controls the son.
2. The Owner walked the first mockup (`A-SCENE1-MOCKUP-01`, revision 2). The general mood is good. The favela feeling is weak, the ground across from the lot is empty, and the red closures had gaps.
3. The Owner approved revision 3: [plan image](../A-SCENE1-ROUTES-01/maps/S1_option_A_r3.png), with labels in Turkish. The route is the same, the lanes are tighter, 14 houses are added, and real gates and walls replace the red markers.
4. The solid wall in front of the home is removed. The market keeps at least 9.7 × 7.77 m and has a window facing the lot.
5. A narrow gated passage beside the market is a possible short way back. It is shut on the way out.
6. Two or three discoverables come later. Only their three reserved spots are marked.
7. Only the route, the passage, and the lot are playable. Everything else is unreachable.

### Layout data

[data/mockup_layout.json](data/mockup_layout.json) holds every coordinate, and this brief gives the intent. If they disagree, stop and report it.

- **Frame:** Blender metres. +X is east, +Y is north and uphill, +Z is up. Unity position = `(-X, Z, -Y)`.
- **Azimuths** run counter-clockwise from +X in the Blender XY plane.

### Starting point: the first mockup

The scripts of `A-SCENE1-MOCKUP-01` already solve the build, the presets, the route limit, and the tests. They are **uncommitted**, in:

`C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-mockup-01\verification\A-SCENE1-MOCKUP-01\`

Read its report first. Copy the scripts you need into this task's `scripts/` and adapt them there. That worktree and its Unity copy are read-only: do not edit, clean, or delete them. The Owner may have that Unity copy open, so do not close Unity or copy its `Library/`.

### Task scope

**1. Scene.** In the new Unity copy, create `Assets/Scene1Mockup/Scene1_Mockup_R2.unity` as a copy of `FavelaCompositionV2IntegratedR10_TerrainB3.unity`. Keep its lighting, sky, fog, and Stage B1 backdrop. All new assets go under `Assets/Scene1Mockup/`.

**2. Grey look.** Use flat URP Lit colors with no textures: existing buildings mid grey, new buildings light grey, stairs near white, ground darker grey, market pale blue with an orange shopfront and a cyan window, lot pale green, low terraces dull green, discoverable spots as flat yellow discs without colliders. **No red blocks.** Solid gates are dark metal grey, brick walls dull brown, and bars near black.

**3. Remove or open** (change copies in the mockup only):

- Hide everything in `hidden_objects` and the `StageB3_Foliage` root. Hide the flat decal cards too, as in the first mockup.
- Remove the home wall and add a curb at most 0.30 m high, as in the first mockup.
- Open a 1.9 m gap in `WALL_District_Retaining_Rails` near (15.6, 49.45).
- Remove rail, stair, or prop pieces that stand inside a new building or on the route. List them in the report.
- Keep the old Mercadinho standing. Its site is left for later.
- Keep the electricity pole near (26.0, 7.9). It suits the downhill view.

**4. Add:**

- **The 24 volumes in `new_buildings`**, as plain extruded blocks with flat roofs. `S1_mkt` is the market. The other 23 are houses. Extend them down into the ground so that no gap shows. Attached houses must touch, with no slit between them and no z-fighting.
- **Flat dark rectangles for doors and windows** on the lane-facing walls of the new houses, for scale only. Door 0.8 × 2.0 m, window 0.9 × 0.9 m with its sill 1.0 m above the lane, repeated on upper floors. No colliders and no recesses. Place them simply; they are not a design.
- **Upper floor projections**, from `upper_floor_projections`: 0.5 m over the lane, from 2.6 m above the lane surface up to the roof of that house.
- **The six closures**, from `closures`. Each must touch a wall at both ends, with at most 0.05 m of gap. Trim an end that runs into a wall. See-through bars are thin vertical bars about 0.12 m apart, with one plain collider for the whole gate. The low brick part of closure `b` is 0.70 m high so that a child can see over it.
- **Three stairs** with real steps, using the riser counts in the data.
- **The climbing alley**: 8 solid steps and a landing at z 5.3 between the houses north of the lot. It is only seen. The house `S1_F6` stands on the landing level.
- **Low terraces** north of the lot, with retaining edges. Nothing between them and the lot may rise above z 4.1.
- **Terrain** on a mesh copy. Fit the walking surface to the route and passage heights. Raise the lot, the apron, and the market floor to one level, z 3.20. No visible gap or lip above 0.05 m on the walking surface.
- Three static 1.80 m grey figures without colliders for scale: one outside the front door, one at the top of stair 2, one in the apron.

**5. Player presets, keys, and label.** Same as the first mockup: `1` child (default), `2` adult, `3` eye check, `G` passage gate, `R` restart, and the Turkish on-screen label. Keep every value unchanged so the Owner can compare the two mockups. **The child values are assumptions for the mockups only. They are not agreed with Developer B and set no standard.** Do not edit the existing player or camera scripts.

**6. Keep the player on the route.** Use the position limit of the first mockup, fitted to the new route. In the lanes the player should be stopped by the walls and not by the invisible limit, except at openings.

**7. Camera record, a measurement and not a pass or fail.** During the scripted child walk, record the camera distance and `HybridCameraV2.Constrained` every 0.5 m. Report the share of the walk with a camera distance under 1.2 m, the share with `Constrained` true, and where they happen. Narrow lanes may squeeze the camera, and the director needs to know.

**8. Captures.** JPG, 1280 × 720, under 6 MB in total:

- each of the five `view_moments`, once with the child camera and once from 1.0 m eye height;
- each of the three `lane_views` with the child camera;
- each of the six closures, from the route at 1.0 m eye height;
- one top-down image with the route line.

### Writable paths

- `verification/A-SCENE1-MOCKUP-02/scripts/**`, `data/**` (new files only), and `captures/**`
- This `README.md`: append the report below the brief. Do not change the brief.
- The new Unity copy named above, which stays outside Git

### Protected inputs

Everything else in the repository, including `unity/**`, `blend/**`, `export/**`, `src/**`, `docs/**`, `data/mockup_layout.json`, `verification/A-SCENE1-ROUTES-01/**`, and `verification/A-SCENE1-MOCKUP-01/**`. Also the first mockup's worktree and Unity copy. Never open the repository's own Unity project for this task. Hash `unity/FavelaURPTest/Assets`, `ProjectSettings`, and `Packages` before and after.

### Non-goals

- No textures, props, plants, signs, cables, water tanks, laundry, interiors, or final architecture
- No discoverables, football, father behavior, shopkeeper, dialogue, or sound
- No new hillside. The B1 backdrop stays as it is
- No Blender work, no new versioned FBX, and no scene inside the repository
- No camera changes, and no layout changes to improve the design. Report problems instead

### Acceptance criteria

| # | Criterion | Check |
| --- | --- | --- |
| 1 | The scene builds and opens in the Unity copy | Batch build exits 0, with 0 compile errors and 0 Console errors in a scripted Play Mode run. Count the known `UnityEditor.Search` startup exception separately |
| 2 | The route is walkable in both directions | Scripted walk with real controller movement, presets 1 and 2, gate closed: door to lot and back, no jump, no reset, never stuck longer than 2 s |
| 3 | The passage works as a short way back | Same walk through the passage with the gate open. With the gate closed, the player cannot pass |
| 4 | Length is right | Walked distance from door to lot corner is 74 m ± 3 m. Record the time for preset 1 |
| 5 | Widths match the plan | Ray test 1.1 m above the ground at all nine `width_stations`, within ± 0.10 m of `wall_to_wall_m` |
| 6 | Stairs match the plan | Riser counts 7, 11, 10. Each riser is 0.15–0.17 m |
| 7 | The lot, apron, and market floor are level | z 3.20 ± 0.02 m at 12 or more points |
| 8 | Downhill glimpse from the door | From moment 1 at eye height 1.0 m, rays at azimuths 271° to 281° and 5° downward hit no house before y = 0. The pole may be hit |
| 9 | Hillside above the near houses | At eye height 1.0 m, rays 14.5° upward hit no neighborhood object within 60 m: from moment 4 at azimuths 25° to 48°, and from moment 5 at azimuths 30° to 80°. `BKD_*` backdrop hits are allowed; list them |
| 10 | Every closure is closed | Both ends within 0.05 m of a wall at 0.3 m and 1.0 m above the ground |
| 11 | The player cannot escape | Push outward every 1 m on both sides of the route and passage and around the apron and lot. 0 escapes, 0 falls |
| 12 | The repository's Unity project is untouched | Hashes identical before and after. `git status` shows only the writable paths |
| 13 | It feels like a favela: tightness, stacked houses, the filled ground across from the lot, the gates and walls | **Owner only, in Play Mode** |

If a check fails because the plan itself is wrong, keep the plan's values, report the failure with numbers, and do not redesign.

### Known unknowns

- The plan was measured on the R7 mesh, not in Unity. Upper floor projections were not part of that measurement and may push the camera.
- `S1_A1` stood close to stair 1 in the first mockup, 0.69 m from the walking line. Report the clear width again.
- `S1_C3`, `S1_D1`, and `S1_E3` overlap the edges of existing houses by about 1 m² each, so that the houses attach. Report any visible flicker.
- The kerb `S5C_Edge_D04_Structure` runs close to the route near (24.7, 39.5). Report it if it trips the player.

### Open questions, not for the implementer to settle

- Child height, speed, and camera (Developers A and B together)
- Whether the return is walked and whether it uses the passage
- What the three discoverables are

### Report and stop condition

Append below this brief: the checkpoint fields from `docs/DEVELOPMENT_WORKFLOW.md`, results for criteria 1–12 with commands and numbers, the camera record, every check that did not run, every object hidden or cut beyond the list, and a short **Play Mode checklist in Turkish** for the Owner with the exact folder to add in Unity Hub, the scene to open, and the keys.

**Stop there.** Do not commit, push, open a PR, merge, or delete anything. The Unity copy must stay in place until the Owner has walked it.
