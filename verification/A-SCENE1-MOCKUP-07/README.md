# A-SCENE1-MOCKUP-07 — Scene 1 grey mockup, revision 8 layout

## Implementation Brief (Plan approved by the Owner, 2026-12-24)

- **Task ID:** `A-SCENE1-MOCKUP-07`
- **Developer role:** Developer A. Terminal Claude Code implements, the Claude desktop session directs and reviews, and the Owner judges the result in Play Mode.
- **Branch and workspace:** new worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-mockup-07` on new branch `env/a-scene1-mockup-07`, from the `main` commit named in the kickoff prompt. Run `git status --short --branch` and `git lfs pull` first.
- **Unity copy:** `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-mockup-07\FavelaURPTest`. Make it from the new worktree's Unity project. You may seed `Library/` from `%LOCALAPPDATA%\Temp\favela-stageb-terrain-01\FavelaURPTest\Library`.
- **Relevant skills:** `favela-unity-pipeline`

**This is a small change to the sixth mockup, and the check list is short on purpose.** Do not run the full test suite of the sixth mockup, and do not add tests beyond the criteria below. If something outside the criteria looks wrong, write it in the report.

### Goal

Rebuild the main street of the grey mockup: narrower, with sidewalks of rough poured concrete. After walking the sixth mockup the Owner had no other complaint. The mockup is disposable and nothing in it becomes a final asset.

### Owner decisions this depends on

1. The home sidewalk becomes 40 % narrower: 0.72 m.
2. The road shrinks in proportion: **3.3 m**. The Owner chose this over 4.5 m, knowing that only one car fits. It replaces the earlier two-way road.
3. The slabs looked like broken marble. The sidewalks are now **rough concrete, poured piece by piece, with crumbled edges and broken spots**, as in the reference picture below. **No drawn crack lines and no patches**: the Owner said the lines look like cables.
4. Everything else in the sixth mockup is accepted and stays.

Reference and plan image: [S1_option_A_r8_approved.png](../A-SCENE1-ROUTES-01/maps/S1_option_A_r8_approved.png). The light and sky in it are only a preview; keep those of the scene.

### Layout data

[data/mockup_layout.json](data/mockup_layout.json) holds every coordinate, and [data/street_surface.obj](data/street_surface.obj) holds the street. If they disagree with this brief, stop and report it.

- **Frame:** Blender metres. +X is east, +Y is north and uphill, +Z is up. Unity position = `(-X, Z, -Y)`, for the OBJ too.
- **Changed against `A-SCENE1-MOCKUP-06`:** `street_surface`, `houses_across`, `poles_south`, `motorcycle`, `father_call.cadde`, `reach_points`, `view_moments_added`, and the azimuths of `downhill_view_check`. All other keys are the same.
- **`move_y_m` in `houses_across` and `poles_south` counts from the source scene, not from the sixth mockup.** Six house groups now stand 0.7 to 1.33 m nearer to the street than in the source scene, and three keep their line. All nine are lifted.
- **The OBJ is cleaner than the last one.** Every face is counter-clockwise seen from its visible side in Blender. The Unity conversion mirrors the mesh, so reverse the index order once for all faces. Steep faces are written twice, once per side. Concrete lies on a closed layer of `dirt`, so seen from above there is no hole inside the plan area.

### Starting point: the sixth mockup

Its scripts are not committed. They are in:

`C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-mockup-06\verification\A-SCENE1-MOCKUP-06\`

Read its report first, then copy the scripts into this task's `scripts/` and adapt them there. Keep its fixes, above all leaving `TERRAIN_District_Zones` out of static batching. The worktrees and Unity copies of all earlier mockups are read-only: do not edit, clean, or delete them. The Owner may have one open, so do not close Unity or copy its `Library/`.

### Task scope

1. **Scene.** `Assets/Scene1Mockup/Scene1_Mockup_R7.unity` in the new Unity copy, built the same way as the sixth mockup.
2. **Main street.** Build the mesh from the OBJ, and use it as the collider too; the motorcycle gets one plain box. One flat, matte color per group: four close, dull cement greys for `cement0` to `cement3`, a slightly lighter grey for `ramp`, brown `dirt`, dark grey `road`, dull ground color for `yard`. **No beige or cream, no shine, no lines or decals.** Leave out the hidden kerb pieces of the sixth mockup (`S1_Street_KerbJoints` and the bed under the kerb stones) unless a hole appears without them.
3. **Houses across, their bases, poles, and cables,** with the new moves.
4. **The father's call on the main street:** new turn line and `walk_back_m` 0.4. Nothing else in the call changes.
5. **Captures.** JPG, 1280 × 720: the six `view_moments_added` from 1.0 m eye height; `home sidewalk close` and `sidewalk where the father calls` also with the child camera; one image of the call text on the sidewalk; one top-down image. Look at every capture yourself, and compare `main street beside the stair` with the reference.

Player presets, keys, and the finished-street state stay as they are. The child values are assumptions for the mockups only, not agreed with Developer B.

### Writable paths

- `verification/A-SCENE1-MOCKUP-07/scripts/**`, `data/**` (new files only), and `captures/**`
- This `README.md`: append the report below the brief. Do not change the brief.
- The new Unity copy named above, which stays outside Git

### Protected inputs

Everything else in the repository, including `unity/**`, `docs/**`, the two layout data files, and the other `verification/` folders, and the worktrees and Unity copies of the six earlier mockups. Never open the repository's own Unity project for this task.

### Non-goals

No textures, plants, traffic, road markings, father character, sound, camera changes, Blender work, or layout changes to improve the design.

### Acceptance criteria

| # | Criterion | Check |
| --- | --- | --- |
| 1 | The scene builds and opens | Batch build exits 0, 0 compile errors, 0 Console errors in the Play Mode run. Count the known `UnityEditor.Search` startup exception separately |
| 2 | The street has the planned size | Every 4 m from x 2 to 58: road 3.3 m between the kerb lines, ± 0.1 m for the crumbled edges. Surface heights within ± 0.03 m of the OBJ. No `TERRAIN_*` object on top |
| 3 | Nothing is missing or floating | The drawn-ground check and the hole check of the sixth mockup: 0 points. No gap under the moved houses, no pole on the road |
| 4 | The route still works | Preset 1 walks from home to the lot and back once, and `short_cut` once in the later state |
| 5 | The new sidewalk works | Presets 1 and 2 walk from the door to (25.4, 12.05) and back, and along the home sidewalk between x 18 and x 34 with the call and the safety net off, 2 runs each: never stuck, no jump |
| 6 | The call-back works on the main street | Presets 1 and 2, walking and running, 3 angles each through the south, west, and east side: back inside within 3 s, control returned, no loop. The center of preset 1 stays north of y 11.68 |
| 7 | No escape | One flood fill or push test around the reachable area per state with preset 1, and 60 s of random running per state: 0 escapes, 0 falls, 0 net stops |
| 8 | The views hold | `hill_view_checks` and `downhill_view_check` as in the sixth mockup |
| 9 | The repository is untouched | Hashes of the repository's `unity/FavelaURPTest/Assets`, `ProjectSettings`, and `Packages` identical before and after. `git status` shows only the writable paths |
| 10 | The street feels like a favela street and the concrete looks right | **Owner only, in Play Mode** |

Run all criteria once on the final scene. If one fails, fix it, then rerun that criterion and any other that the fix can affect, not everything. If it fails because the plan is wrong, keep the plan's values and report the numbers.

### What the director already measured

On the geometry dump of the fifth mockup, not in Unity, with the street, moves, and call lines read back from this task's data: [check_r8.py](../A-SCENE1-ROUTES-01/scripts/check_r8.py), results in [check_r8_output.txt](../A-SCENE1-ROUTES-01/check_r8_output.txt). In both states a flood fill finds no way out for child and adult, every reach point is reached, and the child has the full 0.4 m to walk back everywhere. The adult has only 0.25 m beside the stair.

### Known unknowns

- Whether 0.4 m of walking back is enough to read as "coming back". The Owner judges it.
- The pole at x 26 stands nearer to the home and is more visible from the door.
- The child camera still comes very close on the stair, and the view at the door shows mostly the ground. Both are left for work with Developer B.

### Report and stop condition

Append below this brief: the checkpoint fields from `docs/DEVELOPMENT_WORKFLOW.md`, results for criteria 1–9 with commands and numbers, every check that did not run, anything added beyond this brief, and a short **Play Mode checklist in Turkish** with the exact folder to add in Unity Hub, the scene to open, and the keys.

**Stop there.** Do not commit, push, open a PR, merge, or delete anything. The Unity copy must stay in place until the Owner has walked it.
