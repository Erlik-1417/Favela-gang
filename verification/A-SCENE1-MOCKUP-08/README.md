# A-SCENE1-MOCKUP-08 — Scene 1 grey mockup, revision 9 layout

## Implementation Brief (Plan approved by the Owner, 2026-12-24)

- **Task ID:** `A-SCENE1-MOCKUP-08`
- **Developer role:** Developer A. Terminal Claude Code implements, the Claude desktop session directs and reviews, and the Owner judges the result in Play Mode.
- **Branch and workspace:** new worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-mockup-08` on new branch `env/a-scene1-mockup-08`, from the `main` commit named in the kickoff prompt. Run `git status --short --branch` and `git lfs pull` first.
- **Unity copy:** `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-mockup-08\FavelaURPTest`. Make it from the new worktree's Unity project. You may seed `Library/` from `%LOCALAPPDATA%\Temp\favela-stageb-terrain-01\FavelaURPTest\Library`.
- **Relevant skills:** `favela-unity-pipeline`

**This is a small change to the seventh mockup, and the check list is short on purpose.** Do not run the full test suite of earlier mockups, and do not add tests beyond the criteria below. If something outside the criteria looks wrong, write it in the report.

### Goal

Rebuild the seventh mockup with the five changes below. Everything else in it stays. The mockup is disposable and nothing in it becomes a final asset.

### Owner decisions this depends on

1. **Door at the second yellow spot:** the door of `S1_E3` sat too close to the corner. It moves about 3 m into the wall and swaps places with a window.
2. **Gate `a`, at the start of the lane:** the solid dark sheet is replaced by iron bars with an iron door that never opens.
3. **Gate `g`, in front of the climbing stair above the lot:** the plain row of bars is replaced by the same kind of gate with a locked iron door.
4. **Sidewalk:** the dark gaps between the concrete pieces are closed. The Owner does not want lines on the sidewalk. The road becomes dark grey instead of almost black.
5. **Flickering bars:** the Owner sees every railing and window bar break up when the camera moves. Turn on anti-aliasing in this Unity copy only.

Before and after: [S1_option_A_r9_approved.png](../A-SCENE1-ROUTES-01/maps/S1_option_A_r9_approved.png). Its light is only a preview; keep the light of the scene.

### Layout data

[data/mockup_layout.json](data/mockup_layout.json), [data/street_surface.obj](data/street_surface.obj), and [data/gates.obj](data/gates.obj). If they disagree with this brief, stop and report it.

- **Frame:** Blender metres. +X is east, +Y is north and uphill, +Z is up. Unity position = `(-X, Z, -Y)`, for both OBJ files too. The conversion mirrors the mesh, so reverse the index order once for all faces.
- **Changed against `A-SCENE1-MOCKUP-07`:** closures `a` and `g`, the new key `opening_moves`, `street_surface` (triangle counts and note only), and `view_moments_added`. All other keys are the same.

### Starting point: the seventh mockup

Its scripts are not committed. They are in:

`C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-mockup-07\verification\A-SCENE1-MOCKUP-07\`

Read its report first, then copy the scripts into this task's `scripts/` and adapt them there. The worktrees and Unity copies of all earlier mockups are read-only: do not edit, clean, or delete them. The Owner may have one open, so do not close Unity or copy its `Library/`.

### Task scope

1. **Scene.** `Assets/Scene1Mockup/Scene1_Mockup_R8.unity` in the new Unity copy, built the same way as the seventh mockup.
2. **Gates.** Draw the groups of `gates.obj`: `*_frame` near black, `*_door` rust brown like the iron railing of the terrace, `e3_threshold` cement grey. No collider on them. Keep one plain, full-width collider per gate as today, from below the ground to 2.2 m above it. Remove the old sheet of `a` and the old bars of `g`.
3. **Door of `S1_E3`.** Place its door and window cards on the east wall as in `opening_moves`. The upper windows and all other houses keep their cards.
4. **Street.** Use the new mesh and collider. It has its own closed bed under the sidewalks, so leave out the hidden sheet of `S1_StreetBed`. Keep its upright strip at y 12.35.
5. **Road color.** Raise the flat color from 0.20 to about 0.32 grey (assumption). If the road still looks almost black in `main street beside the stair`, raise it up to 0.40. Report the value. Concrete colors stay.
6. **Anti-aliasing.** In the Unity copy, set MSAA to 4x in `Assets/Favela/Settings/FavelaURP.asset` (`m_MSAA: 4`, today 1, which means off) and SMAA, quality High, on the player camera. Change nothing else in the render settings. Never change the repository's own project.
7. **Captures.** JPG, 1280 × 720: the five `view_moments_added` from 1.0 m eye height. **Render them with the anti-aliasing of the player camera, not with a separate 4x render texture.** The earlier captures were smoothed that way and hid this fault. Add one pair of the terrace railing and the barred windows across, with anti-aliasing off and on. Look at every capture yourself.

### Writable paths

- `verification/A-SCENE1-MOCKUP-08/scripts/**`, `data/**` (new files only), and `captures/**`
- This `README.md`: append the report below the brief. Do not change the brief.
- The new Unity copy named above, which stays outside Git

### Protected inputs

Everything else in the repository, including `unity/**`, `docs/**`, the three layout data files, and the other `verification/` folders, and the worktrees and Unity copies of the seven earlier mockups. Never open the repository's own Unity project for this task.

### Non-goals

No changes to gates `b`, `h`, `i`, and `l`, the passage gate, the father's call, player presets, camera distance, or light. No opening doors, textures, sound, Blender work, or layout changes to improve the design.

### Acceptance criteria

| # | Criterion | Check |
| --- | --- | --- |
| 1 | The scene builds and opens | Batch build exits 0, 0 compile errors, 0 Console errors in the Play Mode run. Count the known `UnityEditor.Search` startup exception separately |
| 2 | Gates and door match the data | Bounds of the gate groups, the threshold, and the two moved cards within 0.02 m. The old sheet of `a` and the old bars of `g` are gone. No gap of more than 0.05 m between a gate and the walls beside it |
| 3 | The gates stay shut | Presets 1 and 2 walk and run into `a` and `g`, 3 angles each: never through, never on top |
| 4 | The street is closed | Heights within ± 0.03 m of the OBJ, and the hole check of the seventh mockup with its added capture positions: 0 pixels |
| 5 | The route still works | Preset 1 walks from home to the lot and back once, and `short_cut` once in the later state |
| 6 | The call-back still works on the main street | Preset 1, walking and running, once each to the south, west, and east: back inside within 3 s, control returned |
| 7 | No escape | One flood fill per state with preset 1, and 60 s of random running per state: 0 escapes, 0 falls, 0 net stops |
| 8 | Anti-aliasing is really on | Read back in Play Mode: MSAA 4 and SMAA on the active camera. The off and on pair shows a visible difference on the bars |
| 9 | The repository is untouched | Hashes of the repository's `unity/FavelaURPTest/Assets`, `ProjectSettings`, and `Packages` identical before and after. `git status` shows only the writable paths |
| 10 | The bars are calm in motion, and gates, door, sidewalk, and road look right | **Owner only, in Play Mode** |

Run all criteria once on the final scene. If one fails, fix it, then rerun that criterion and any other that the fix can affect, not everything. If it fails because the plan is wrong, keep the plan's values and report the numbers.

### What the director already measured

On the geometry dump of the fifth mockup, not in Unity: [check_r9.py](../A-SCENE1-ROUTES-01/scripts/check_r9.py), results in [check_r9_output.txt](../A-SCENE1-ROUTES-01/check_r9_output.txt). In both states a flood fill finds no way out for child and adult, and every reach point is reached. Rays from the road to the foot of both kerbs find 0 holes in the new mesh and 383 in the old one. The few narrow gaps that are left belong to the edges of broken spots.

### Known unknowns

- That missing anti-aliasing causes the flicker is the likely explanation, not a proven one. It was found switched off in the settings. Nobody has compared it in motion.
- The cost of 4x MSAA and SMAA in frame rate. If you can read the frame time without extra work, report it with both off and on.

### Report and stop condition

Append below this brief: the checkpoint fields from `docs/DEVELOPMENT_WORKFLOW.md`, results for criteria 1–9 with commands and numbers, every check that did not run, anything added beyond this brief, and a short **Play Mode checklist in Turkish** with the exact folder to add in Unity Hub, the scene to open, and the keys.

**Stop there.** Do not commit, push, open a PR, merge, or delete anything. The Unity copy must stay in place until the Owner has walked it.
