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

## Implementation Report (2026-12-24)

### Checkpoint

- **Task ID:** `A-SCENE1-MOCKUP-08`
- **Developer role:** Developer A, implementation session (terminal Claude Code)
- **Branch and workspace:** `env/a-scene1-mockup-08` in `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-mockup-08`, base commit `b0963f2`. Nothing is committed.
- **Modified files:** this `README.md` (report appended). New files only in `scripts/`, `data/`, and `captures/`.
- **Output assets:** `Assets/Scene1Mockup/Scene1_Mockup_R8.unity` in `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-mockup-08\FavelaURPTest`, outside Git
- **Visual evidence paths:** `captures/`, 7 JPG, 1280 × 720, 0.4 MB
- **Validation results:** criteria 1–9 pass by script on the final scene. Criterion 10 is the Owner's.
- **Unperformed checks:** listed below
- **Known limitations:** listed under findings
- **Approval requirements:** the Owner's Play Mode (criterion 10). Commit, push, PR, merge, and any deletion need the Owner's approval.

### Commands

From `scripts/`, in Git Bash:

```sh
sh hashes.sh before
sh run_unity.sh build     # exit 0, 0 compile errors
sh all_checks.sh          # offline checks, flood fills, Play Mode in batch mode, then the captures in an Editor window: every part exit 0
sh hashes.sh after        # PASS hashes identical
```

### Results

| # | Result | Numbers |
| --- | --- | --- |
| 1 | PASS | Build exit 0, 0 compile errors, 0 Console errors in both Play Mode runs. The known `UnityEditor.Search` startup exception occurred once per run and is not counted |
| 2 | PASS | Four gate groups, the threshold, and both moved cards: largest difference 0.000 m. Gap between gate and walls 0.000 m on both sides, over the full height. Old sheet of `a` and old bars of `g` are gone, no card is left at the old places |
| 3 | PASS | 24 runs (2 gates, 2 presets, walk and run, −25/0/25 deg, 3 s each, call and safety net off). Every run touched the gate. The body center never came closer than 0.19 m to the gate line; feet at most 0.08 m above the listed ground height |
| 4 | PASS | 1,545 height samples per state, largest difference from the OBJ 0.000 m. Holes: 0 pixels in 1,134 views from 81 places, including the capture positions of the seventh mockup and of this one |
| 5 | PASS | Child 74.0 m out, 73.8 m back, `short_cut` 20.6 m. 0 father texts on the route, 0 net corrections |
| 6 | PASS | 6 runs: back inside after 0.13 s at most, control back after 0.57 s at most, 0 further calls |
| 7 | PASS | Flood fill, both states: 0 cells leave the map. 60 s of random running per state: 0 escapes, 0 falls, 0 net stops |
| 8 | PASS | Read back in Play Mode: MSAA 4, SMAA, quality High, on the only active camera. The pair differs clearly in 7,174 pixels: `aa_on` shows an unbroken cable and more complete thin lines on the houses across; the wide black bars change little in a still picture |
| 9 | PASS | 685 files each in this worktree and in the main clone, hashes identical before and after. `git status` shows only this task folder |
| 10 | Not run | Owner only |

**Road color:** 0.40 grey. At 0.32 it still looked almost black in `main street beside the stair`. At 0.40, the upper limit of the brief, it reads as dark grey with a blue tint from the shade.

**Frame time:** 3.00 ms with both off, 3.01 ms with both on. This is a whole Editor frame at 1280 × 720, average of 300 frames, on this computer. Two earlier runs also showed no clear difference. It says little about a larger screen.

### Checks that did not run

- Manual keyboard and mouse, and flicker in motion. The still pair does not prove that the flicker is gone.
- The checks of the seventh mockup outside the criteria: among others road width stations, gaps under the houses, hill and downhill views, sidewalk walks, and the call-back of the adult.
- Frame time at full screen size

### Findings

1. **The brief's reason for the hidden flicker is not right.** In URP 17.3 a camera with a render texture takes the sample count from that texture only when MSAA is on in the pipeline asset (`UniversalRenderPipeline.cs`, lines 1408–1409). It was off, so the 4x texture of the earlier captures had no effect, and they were not smoothed. Still pictures simply do not show flicker.
2. **Broken thin lines remain with anti-aliasing on.** Some very thin dark lines still look dashed: at the foot of the gate doors, along the wall behind the motorcycle, and between floors of the houses across. The cause was not examined; shadows or ambient occlusion are possible. They may still shimmer when the camera moves.
3. **Dark spots on the sidewalk:** the joints between the pieces are closed. What is still dark are the broken spots at the kerb, with earth in them. They are part of the plan's mesh.

### Added beyond the brief, and side effects

- **Captures need an Editor window.** The Game view draws nothing in batch mode, and first attempts gave black or stretched pictures. `run_unity.sh window capture` opens Unity for a few seconds and reads the Game view itself. A black frame or a wrong size now counts as a failure.
- **Unity window layout of this Windows user.** Those window runs also overwrote Unity's own saved layout, `%APPDATA%\Unity\Editor-5.x\Preferences\Layouts\current\default-6000.dwlt`, with a floating Game view. It was not backed up and was left as it is. A project without its own layout may open that way; `Window > Layouts > Default` resets it. This Unity copy got the layout file of the seventh mockup's copy, so it should open normally; that was not tested.

### Play Mode kontrol listesi (Owner)

1. Unity Hub'da **Add > Add project from disk** ile şu klasörü ekle: `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-mockup-08\FavelaURPTest`
2. Unity 6000.3.12f1 ile aç. Project penceresinden `Assets/Scene1Mockup/Scene1_Mockup_R8.unity` sahnesini aç ve Play'e bas.
3. Tuşlar: `WASD` yürü, fare ile bak, `Shift` koş, `1` çocuk, `2` yetişkin, `3` göz kontrolü, `G` geçidin kapısı, `K` yol çalışması / bitmiş sokak, `R` baştan başla, `Esc` fareyi bırak.

- [ ] Terasta dur, kamerayı yavaşça çevir: korkuluklar ve karşı evlerin pencere demirleri hâlâ kırılıp titriyor mu?
- [ ] Karşı evlerin kat çizgilerine ve demir kapıların altındaki ince çizgiye bak: hareket ederken titriyor mu?
- [ ] Yolun başındaki demir kapı: parmaklık ve kilitli kapı doğru görünüyor mu? Üstüne yürü ve koş, geçilmemeli.
- [ ] Arsanın yukarısındaki merdivenin kapısı: aynı kontrol.
- [ ] İkinci sarı noktadaki ev: kapının yeni yeri ve eşiği doğru mu?
- [ ] Kaldırıma yakından bak: parçaların arasındaki koyu çizgiler gitti mi? Kenardaki kırık yerler rahatsız ediyor mu?
- [ ] Yolun koyu grisi doğru mu, daha açık mı olmalı?
- [ ] Evden arsaya yürü. Sonra `K` ile bitmiş sokağa geç ve kestirmeden yürü.

**Stopped here, as the brief says.** No commit, push, PR, or merge. No worktree, branch, or Unity copy was deleted. The Unity copy stays in place.
