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

## Implementation Report (2026-12-24)

### Checkpoint

- **Task ID:** `A-SCENE1-MOCKUP-07`
- **Developer role:** Developer A, implementation session (terminal Claude Code)
- **Branch and workspace:** `env/a-scene1-mockup-07` in `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-mockup-07`, base commit `f40ab58`. Nothing is committed.
- **Modified files:** this `README.md` (report appended). New files only in `scripts/`, `data/`, and `captures/`.
- **Output assets:** `Assets/Scene1Mockup/Scene1_Mockup_R7.unity` in `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-mockup-07\FavelaURPTest`, outside Git
- **Visual evidence paths:** `captures/`, 10 JPG, 1280 × 720, 0.75 MB. The implementer looked at all of them; the final set was viewed at half size.
- **Validation results:** criteria 1–9 pass by script on the final scene. Criterion 10 is the Owner's.
- **Unperformed checks:** listed below
- **Known limitations:** listed under findings
- **Approval requirements:** the Owner's Play Mode (criterion 10). Commit, push, PR, merge, and any deletion need the Owner's approval.

### Commands

From `scripts/`, in Git Bash:

```sh
sh hashes.sh before
sh run_unity.sh build            # exit 0, 0 compile errors
sh all_checks.sh                 # flood fills, offline checks, Play Mode
NONET=1 sh all_checks.sh         # last run, after the last build: every part exit 0
sh hashes.sh after               # PASS hashes identical
```

The last build only added a surface without a collider. The list of colliders and their triangle counts was compared and is unchanged, so the flood fills of the run before it were kept. Everything else below is from the last run.

### Results

| # | Result | Numbers |
| --- | --- | --- |
| 1 | PASS | Build exit 0, 0 compile errors, 0 Console errors in Play Mode. The known `UnityEditor.Search` startup exception occurred once and is not counted |
| 2 | PASS | Road 3.30 m at all 15 stations. 1,545 height samples, largest difference from the OBJ 0.000 m. 7,712 rays from above: 0 meet a `TERRAIN_*` object, 0 miss the street. Same in both states |
| 3 | PASS, see notes 1–3 | Drawn ground: 0 of 49,492 points missing, in both states. Holes: 0 pixels in 1,092 views from 78 places. 9,109 rays under the moved houses: 0 open. Poles at y 8.08–8.29, all south of the kerb (8.38), foot in the ground |
| 4 | PASS | Child 74.0 m out, 73.8 m back, short cut 20.6 m. 0 father texts on the route, 0 net corrections, longest time without progress 0.13 s |
| 5 | PASS | 16 runs, both presets: all arrive. Longest time without progress 0.03 s, no jump. The sidewalk runs follow its middle (y 12.00–12.05) and never step on the road |
| 6 | PASS | 36 runs, 0 bad. At most 0.17 m past the turn line, back inside after 0.33 s at most, control back after 0.93 s at most, 0 further calls in the 3 s after the keys are released. Southernmost center of the child y 11.81, of the adult y 11.70 |
| 7 | PASS | Flood fill from the door, both states: 0 cells leave the map. 60 s of random running per state: 0 escapes, 0 falls, 0 net stops |
| 8 | PASS | 21 and 42 hill rays: 0 neighborhood hits. Downhill: 7 sky, 6 `BKD_Favela_South_Lower`, 1 `UTIL_District_Poles` |
| 9 | PASS | 685 files each in this worktree and in the main clone, hashes identical before and after. `git status` shows only this task folder |
| 10 | Not run | Owner only |

**Faults found and fixed, and tests changed**

1. **Slits at the foot of the kerb.** The first build passed the old hole check, but the capture `main street beside the stair` showed a spot of sky at the kerb. The old check looks only from places the player reaches; these slits, a few millimetres wide, show only from the road. The six capture positions were added to the check. It then failed with 1,916 pixels (`data/negative_control_holes.txt`). A hidden sheet under both sidewalks, 2 cm below the road edge, closes them.
2. **Open step at y 12.35.** The remaining 1,305 pixels were a different gap: the old ground is cut there and stands up to about 4 cm above the new concrete, for example near (14, 12.35). A thin upright strip closes it. Now 0 pixels.
3. **Gap check under the houses.** One ray was open, at (12.36, 2.60). It ran into a 2 mm joint between the wall and the foundation of `S5A_B03`, inside the building model itself and 0.57 m above the ground. A ray now counts as open only if it is also open 5 mm above or below.
4. **Sidewalk path.** In the first run it followed the kerb edge (y 11.70) and also passed. It now follows the middle.

### Checks that did not run

- Manual keyboard and mouse. Scripts call the same functions.
- The checks of the sixth mockup outside the criteria: among others the sidewalk across, crossings, terrace edge, fence and tape, the calls at the upper street and east of the lot, the gate and passage, lane widths, cable ends, and flickering surfaces.
- The call-back ran only with roadworks, not in the finished street.
- Frame rate and flicker in motion

### Findings

1. **Compared with the reference,** `main street beside the stair` has the same layout and forms. In the scene's own light the road is almost black and the street darker overall. The road color is that of the sixth mockup.
2. **Dark lines in the concrete:** where two poured pieces meet, the mesh has narrow open joints with dirt under them. Close up, one shows as a short dark line, at the bottom left of `main street beside the stair`. Along the kerb face a thin brown line runs between the upper and lower part. Both come from the plan's mesh; nothing was drawn or added.
3. **Walking back:** 8 of 36 runs ended a little early at a wall or step, still 0.33–0.34 m inside the line. Six are the adult on the west side, two the child on the stair.
4. **Camera during the call-back:** smallest distance for the child 1.14 m to the south, 0.53 m to the east, 0.18 m to the west. Left for Developer B, as the brief says.

### Added beyond the brief

- `S1_StreetBed`, without a collider: the hidden sheet and the upright strip of notes 1 and 2. The brief allows this when a hole appears.
- `yard` has its own flat ground color; in the sixth mockup it used the terrain material.

### Play Mode kontrol listesi (Owner)

1. Unity Hub'da **Add > Add project from disk** ile şu klasörü ekle: `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-mockup-07\FavelaURPTest`
2. Unity 6000.3.12f1 ile aç. Project penceresinden `Assets/Scene1Mockup/Scene1_Mockup_R7.unity` sahnesini aç ve Play'e bas.
3. Tuşlar: `WASD` yürü, fare ile bak, `Shift` koş, `1` çocuk, `2` yetişkin, `3` göz kontrolü, `G` geçidin kapısı, `K` yol çalışması / bitmiş sokak, `R` baştan başla, `Esc` fareyi bırak.

- [ ] Kapıdan ve terastan caddeye bak: 3,3 m'lik yol gerçek bir favela sokağı gibi mi?
- [ ] Kaldırıma in ve betona yakından bak: kaba dökülmüş beton gibi mi? Parçaların arasındaki ince koyu aralıklar rahatsız ediyor mu?
- [ ] Kaldırımın genişliği (0,72 m) doğru mu?
- [ ] Yola doğru yürü: baba doğru anda çağırıyor mu? 0,4 m'lik geri dönüş "geri geliyor" gibi okunuyor mu? Merdivenin önünde, batıda ve doğuda dene.
- [ ] Kapıdan bakınca karşıdaki direk (x 26) rahatsız ediyor mu?
- [ ] Karşıdaki evler, direkler ve motosiklet yerinde mi? Altlarında boşluk var mı?
- [ ] Evden arsaya yürü. Sonra `K` ile bitmiş sokağa geç ve kestirmeden yürü.
- [ ] Delik, gökyüzü görünen yer ya da titreyen yüzey görürsen yerini not et.

**Stopped here, as the brief says.** No commit, push, PR, merge, or deletion. The Unity copy stays in place.
