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
