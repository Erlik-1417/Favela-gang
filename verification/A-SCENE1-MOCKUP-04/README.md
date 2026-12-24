# A-SCENE1-MOCKUP-04 — Scene 1 grey mockup, revision 5 layout

## Implementation Brief (Approved by the Owner, 2026-12-24)

- **Task ID:** `A-SCENE1-MOCKUP-04`
- **Developer role:** Developer A. Terminal Claude Code implements, the Claude desktop session directs and reviews, and the Owner judges the result in Play Mode.
- **Branch and workspace:** new worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-mockup-04` on new branch `env/a-scene1-mockup-04`, from the `main` commit named in the kickoff prompt. Run `git status --short --branch` and `git lfs pull` first.
- **Unity copy:** `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-mockup-04\FavelaURPTest`. Make it from the new worktree's Unity project. You may seed `Library/` from `%LOCALAPPDATA%\Temp\favela-stageb-terrain-01\FavelaURPTest\Library`.
- **Relevant skills:** `favela-unity-pipeline`

### Goal

Build the grey, walkable mockup of the Scene 1 layout, revision 5. Roadworks replace the large gate beside the home, and three places open up where the father calls the child back. The Owner wants to feel whether the neighborhood stops being a closed box. The mockup is disposable and nothing in it becomes a final asset.

### Owner decisions this depends on

1. Scene 1 is the walk of a son about 3 years old and his father, from home to the market and the empty lot beside it. The player controls the son.
2. The Owner walked the third mockup (`A-SCENE1-MOCKUP-03`, revision 4) and likes it overall. Lanes, houses around the lot, and the bare-earth lot stay as they are.
3. A huge gate is the wrong way to close the side street beside the home. **Roadworks close it instead.** At later ages the work is finished and the street is a short way to the market.
4. With everything closed, the player may feel kept in a box. **Some places stay open.** If the child goes there, the father calls something like "Oğlum, uzaklaşma", and the child comes back.
5. The three places are the street in front of the home, the upper street, and the ground east of the lot. The other gates stay.
6. For the short cut, the small house `S1_N1` is removed and the market moves 0.3 m west with the same size.
7. The gated passage beside the market stays for the return of Scene 1.
8. The father's voice, movement, and real dialogue belong to Developer B and are not part of this task. The mockup uses on-screen text.

Plan image, with labels in Turkish: [S1_option_A_r5_proposal.png](../A-SCENE1-ROUTES-01/maps/S1_option_A_r5_proposal.png). The backdrop houses are not in it. Its pictures of the roadworks are sketches.

### Layout data

[data/mockup_layout.json](data/mockup_layout.json) holds every coordinate, and this brief gives the intent. If they disagree, stop and report it. Changed or new buildings carry `changed_in_revision_5: true`.

- **Frame:** Blender metres. +X is east, +Y is north and uphill, +Z is up. Unity position = `(-X, Z, -Y)`.
- **Azimuths** run counter-clockwise from +X in the Blender XY plane.
- **Age 3 state** is the default. **Later state** shows the finished street.

### Starting point: the third mockup

The scripts of `A-SCENE1-MOCKUP-03` already build the scene, the presets, and the tests. They are in:

`C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-mockup-03\verification\A-SCENE1-MOCKUP-03\`

Read its report first, then copy the scripts into this task's `scripts/` and adapt them there. Everything the third mockup built stays the same unless this brief changes it, including the filler `S1_Joint_E3_C01`, which the director accepts. The worktrees and Unity copies of all earlier mockups are read-only: do not edit, clean, or delete them. The Owner may have one open, so do not close Unity or copy its `Library/`.

### Task scope

**1. Scene.** Create `Assets/Scene1Mockup/Scene1_Mockup_R4.unity` in the new Unity copy, as a copy of `FavelaCompositionV2IntegratedR10_TerrainB3.unity`. Keep its lighting, sky, fog, and Stage B1 backdrop. All new assets go under `Assets/Scene1Mockup/`.

**2. Removed.** Closures `c`, `f`, and `k` with its post, the house `S1_N1`, and the joints in `joints_to_remove`.

**3. Market.** Move it 0.3 m west with its shopfront, window, and floor. `S1_C4` is trimmed to match, so the two still touch without overlapping.

**4. Roadworks, age 3 state** (`roadworks`)

- A real trench cut into the ground copy, from the street across the terrace into the lane, with vertical earth walls and an earth floor at z 1.25. Where it crosses the terrace curb, the curb stops.
- Orange mesh fence, 1.1 m high, on thin wooden posts, along `fence_home` and `fence_lot`. The mesh is see-through. One plain collider of the same height per run. It must read as a building-site fence, not as a wall.
- Two earth heaps, a stack of three pipes, one pipe in the trench, a plank across it, and the lower three of five concrete steps at the lot end. Simple shapes in flat colors: earth brown, pipe orange-brown, wood, concrete grey. No textures, no machines, no signs.
- The three `lane_side_walls` in brick, 2.2 m high. They exist in both states.

**5. Later state.** The key `K` switches between the two states. In the later state the trench is filled level with the ground, the fences, heaps, pipes, and plank are gone, all five steps exist, and the curb runs on to x 37. The player can walk `short_cut` from the door to the lot. `R` restarts without changing the state. This is only a preview of an older age: the presets, houses, and light do not change.

**6. Terrace curb** (`terrace_curb`). Same height and line as in the third mockup, with a 2.4 m opening in front of the door. The ground runs through the opening with no step above 0.05 m. Fill the strip where the old parapet stood.

**7. The father's call** (`father_call`). One simple component for all three places:

- The child crosses `first_line` going out: a text appears for 2.5 s, large and centered in the lower third, and the walking speed drops to 60% while the child stays beyond that line.
- The child reaches `turn_line`: the next text appears, and the child turns round and walks back by itself at walking speed until it is 1.5 m inside the turn line, for 3 s at most. Then the player has control again.
- **No teleport, no fade, no collider, and no sudden stop.** The camera follows as usual; the script does not turn it.
- The texts of a place take turns. The first-line text of a place appears again only after the child has been back inside for 4 s.
- Same rule for presets 1 and 2, walking and running. The places work in both states; `later_state_extra` replaces the street lines in the later state.
- The Turkish texts are placeholders for the mockup, not final dialogue.

**8. Backdrop.** Six plain houses with `backdrop_only: true` and the street surface `upper_ground` hide the bare hillside ground behind the upper street and east of the lot. They get flat dark window and door cards on the sides that can be seen. They are not walkable.

**9. No invisible walls.** The safety net stays at least 0.5 m outside every real edge and at least 0.5 m beyond every `turn_line`. The exception for the adult preset at the terrace curb stays.

**10. Player presets, keys, and label.** Unchanged, plus `K` on the label: `1` child (default), `2` adult, `3` eye check, `G` passage gate, `K` roadworks open or finished, `R` restart. **The child values are assumptions for the mockups only. They are not agreed with Developer B and set no standard.** Do not edit the existing player or camera scripts. If the call-back cannot work without editing them, stop and report.

**11. Captures.** JPG, 1280 × 720, under 6 MB in total:

- the five `view_moments_added`, with the child camera and from 1.0 m eye height;
- `roadworks from the door` and `roadworks from the lot` again in the later state, from 1.0 m eye height;
- moments 4 and 5 from 1.0 m eye height;
- one image of each call text on screen;
- two top-down images, one per state, with the route, the trench or short cut, and the call lines.

Look at every final capture yourself before reporting.

### Writable paths

- `verification/A-SCENE1-MOCKUP-04/scripts/**`, `data/**` (new files only), and `captures/**`
- This `README.md`: append the report below the brief. Do not change the brief.
- The new Unity copy named above, which stays outside Git

### Protected inputs

Everything else in the repository, including `unity/**`, `blend/**`, `export/**`, `src/**`, `docs/**`, `data/mockup_layout.json`, and the other `verification/` folders. Also the worktrees and Unity copies of the three earlier mockups. Never open the repository's own Unity project for this task. Hash `unity/FavelaURPTest/Assets`, `ProjectSettings`, and `Packages` before and after.

### Non-goals

- No father character, voice, sound, dialogue system, shopkeeper, football, or discoverables
- No textures, plants, signs, cables, machines, interiors, or final architecture
- No Blender work, no new versioned FBX, and no scene inside the repository
- No camera changes, and no layout changes to improve the design. Report problems instead

### Acceptance criteria

| # | Criterion | Check |
| --- | --- | --- |
| 1 | The scene builds and opens in the Unity copy | Batch build exits 0, with 0 compile errors and 0 Console errors in a scripted Play Mode run. Count the known `UnityEditor.Search` startup exception separately |
| 2 | The route still works in both directions | Scripted walk with real controller movement, presets 1 and 2, age 3 state, gate closed: no jump, no reset, never stuck longer than 2 s, 74 m ± 3 m, and no father text |
| 3 | The gated passage still works | Same walk through it with the gate open. With the gate closed, the player cannot pass |
| 4 | The roadworks close the street | Preset 1 and 2, 9 runs into each fence run at −60° to 60°, walking and running: passed 0 times, nobody falls into the trench |
| 5 | The short cut works in the later state | Presets 1 and 2 walk `short_cut` both ways without a jump. Length 20 m ± 2 m. Steps 0.15–0.17 m. Clear width at least 1.0 m everywhere |
| 6 | The open places are open | Preset 1 reaches every point in `reach_points`, starting from the route |
| 7 | The call-back works | Per place, presets 1 and 2, walking and running, 5 runs each at different angles: first text shown, turn line overshot by at most 0.3 m, child back inside within 3 s, control returned, no frame move above the current speed, no teleport |
| 8 | The call-back cannot be beaten | Per place and preset, 60 s of holding a direction outward and random input: never more than 0.5 m past the turn line, never stuck without control for more than 3 s |
| 9 | No invisible wall, no escape | Outward pushes every 1 m around the reachable area in both states: every stop is a real object or the father's call. The safety net stops preset 1 0 times. 180 s of random running per preset and state: 0 escapes, 0 falls |
| 10 | Lanes and closures did not change | Nine `width_stations` within ± 0.10 m of `wall_to_wall_m`, leaving out the leaf of gate `d`. Every closure and lane side wall within 0.05 m of a wall at both ends |
| 11 | No bare hillside ground behind the open places | From 1.0 m eye height at four points of the upper street and three east of the lot, rays from 25° downward to the horizon hit no `BKD_*` object and never nothing. Azimuths 30° to 150° and −60° to 60° |
| 12 | The hillside still shows from the lot | The rays in `hill_view_checks` hit no neighborhood object within 60 m |
| 13 | The repository's Unity project is untouched | Hashes identical before and after. `git status` shows only the writable paths |
| 14 | The roadworks look believable, the neighborhood no longer feels like a box, and the call-back is not annoying | **Owner only, in Play Mode** |

If a check fails because the plan itself is wrong, keep the plan's values, report the failure with numbers, and do not redesign.

### What the director already measured

On the geometry dump of the third mockup, not in Unity: [check_r5.py](../A-SCENE1-ROUTES-01/scripts/check_r5.py), results in [check_r5_output.txt](../A-SCENE1-ROUTES-01/check_r5_output.txt). In both states a flood fill on a 0.1 m grid finds no way out. The short cut measures about 20 m for child and adult. The narrowest spot is 1.16 m, between the market and `BLD_Residential_004`. These results do not replace the checks above.

### Known unknowns

- The ground outside the curb opening falls from z 2.40 to about 2.2 at the turn line, and steeply after that. Report it if the child slides.
- The terrace floor beside the curb was lowered by 2.5 cm in the third mockup so that the child cannot climb the curb. The opening creates two new curb ends. Test climbing there.
- The child camera comes as close as 0.2 m in corners. Record the camera distance during the call-back; do not change the camera.
- The old yard wall in front of `S1_F1` stays. The Owner has not decided about it.
- `S1_G2` touches the roof edge of `S5B_F02`. Report visible flicker.

### Open questions, not for the implementer to settle

- What the father really says, how he moves, and what happens at each age (with Developer B)
- Child height, speed, and camera, including the downhill view at the door
- Whether the return is walked, whether it uses the passage, and what the discoverables are

### Report and stop condition

Append below this brief: the checkpoint fields from `docs/DEVELOPMENT_WORKFLOW.md`, results for criteria 1–13 with commands and numbers, every check that did not run, every object hidden, cut, or added beyond this brief, and a short **Play Mode checklist in Turkish** for the Owner with the exact folder to add in Unity Hub, the scene to open, and the keys.

**Stop there.** Do not commit, push, open a PR, merge, or delete anything. The Unity copy must stay in place until the Owner has walked it.
