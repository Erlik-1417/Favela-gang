# A-SCENE1-MOCKUP-09 — Scene 1 grey mockup, revision 10 layout

## Implementation Brief (Plan approved by the Owner, 2026-12-25)

- **Task ID:** `A-SCENE1-MOCKUP-09`
- **Developer role:** Developer A. Terminal Claude Code implements, the Claude desktop session directs and reviews, and the Owner judges the result in Play Mode.
- **Branch and workspace:** new worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-mockup-09` on new branch `env/a-scene1-mockup-09`, from the `main` commit named in the kickoff prompt. Run `git status --short --branch` and `git lfs pull` first.
- **Unity copy:** `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-mockup-09\FavelaURPTest`. Make it from the new worktree's Unity project. You may seed `Library/` from `%LOCALAPPDATA%\Temp\favela-stageb-terrain-01\FavelaURPTest\Library`.
- **Relevant skills:** `favela-unity-pipeline`

**A small change to the eighth mockup: one house door moves, and one shading effect is switched off.** Everything else stays. Do not run the full test suite, and do not add tests beyond the criteria below. If something else looks wrong, write it in the report.

### Owner decisions this depends on

**1. The door.** The director had moved the wrong door in revision 9. The Owner meant the front door of the slanted, modelled house `S5B_C02`, beside the second yellow spot. It stands in the wedge between that house and `S1_E3`, about 0.4 m from the wall in front of it. It moves 2.35 m along its own wall, out of the wedge, and swaps places with the barred window.

- The porch roof and the stoop move with the door. The ground is lower there, so the stoop gets one more step.
- The window goes where the door was and becomes narrower, 0.91 m instead of 1.3 m.
- The meter box and its pipe stay.
- A filler closes a 6 cm slit between `S5B_C02` and `S1_E3`.
- The door of `S1_E3` stays where revision 9 put it.

**2. The flicker.** In the eighth mockup thin bars and lines still flickered with anti-aliasing on. The Owner switched the ambient occlusion (SSAO) off by hand in that copy and the flicker was gone (2026-12-25). It is off in this mockup, so the Owner can judge the whole walk without it.

Before and after: [S1_option_A_r10_approved.png](../A-SCENE1-ROUTES-01/maps/S1_option_A_r10_approved.png). The light and the orange door are only for the preview; keep the light and the grey of the scene.

### Layout data

- [data/mockup_layout.json](data/mockup_layout.json): new key `house_door_move`, and new `view_moments_added`. All other keys are the same as in `A-SCENE1-MOCKUP-08`.
- [data/c02_door.obj](data/c02_door.obj): the new meshes, one group per object.
- Street and gates do not change. Use [street_surface.obj](../A-SCENE1-MOCKUP-08/data/street_surface.obj) and [gates.obj](../A-SCENE1-MOCKUP-08/data/gates.obj) of the eighth mockup. The meshes that the layout file names as `data/street_surface.obj` and `data/gates.obj` are these two.

**Frame:** Blender metres. +X is east, +Y is north and uphill, +Z is up. Unity position = `(-X, Z, -Y)`. Faces are counter-clockwise seen from outside, as in `gates.obj`; the conversion mirrors them, so reverse the index order once. If the data disagrees with this brief, stop and report it.

### Starting point

The scripts of the eighth mockup are not committed. They are in:

`C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-mockup-08\verification\A-SCENE1-MOCKUP-08\`

Read its report, then copy the scripts into this task's `scripts/` and adapt them there. The worktrees and Unity copies of all earlier mockups are read-only: do not edit, clean, or delete them. The Owner may have one open, so do not close Unity or copy its `Library/`.

### Task scope

1. **Scene.** `Assets/Scene1Mockup/Scene1_Mockup_R9.unity` in the new Unity copy, built like the eighth mockup, with anti-aliasing on as there (MSAA 4x in the copy's `FavelaURP.asset`, SMAA High on the player camera).
2. **House.** Hide the six objects listed in `house_door_move.replaces`, renderer and collider. Add the six groups of the same names from `c02_door.obj`, in the same grey and with a mesh collider. The groups are complete replacements, not only the moved parts.
3. **Filler.** Add the group `S1_Joint_E3_C02` in the light grey of the new houses, with a collider.
4. **Ambient occlusion.** In the Unity copy only, switch the renderer feature `ScreenSpaceAmbientOcclusion` off in `Assets/Favela/Settings/FavelaURP_Renderer_StageB1.asset` (`m_Active: 0` in its block, today 1). Do not remove it, and do not change its values. Never change the repository's own project.
5. **Captures.** JPG, 1280 × 720: the two `view_moments_added` from 1.0 m eye height, with the anti-aliasing of the player camera. Look at both yourself.

Window runs of the eighth mockup overwrote Unity's saved window layout of this Windows user. Back up `%APPDATA%\Unity\Editor-5.x\Preferences\Layouts\current\default-6000.dwlt` before the capture run and restore it afterwards.

### Writable paths

- `verification/A-SCENE1-MOCKUP-09/scripts/**`, `data/**` (new files only), and `captures/**`
- This `README.md`: append the report below the brief. Do not change the brief.
- The new Unity copy named above, which stays outside Git

### Protected inputs

Everything else in the repository, including `unity/**`, `docs/**`, the two layout data files, and the other `verification/` folders, and the worktrees and Unity copies of the eight earlier mockups. Never open the repository's own Unity project for this task. `S5B_C02` is part of the approved architecture: its source files stay as they are, and only the mockup copy changes.

### Non-goals

No other house, gate, street, light, color, or camera change. No opening doors, textures, or Blender work. Do not make up for the missing corner shading with other settings.

### Acceptance criteria

| # | Criterion | Check |
| --- | --- | --- |
| 1 | The scene builds and opens | Batch build exits 0, 0 compile errors, 0 Console errors in the Play Mode run. Count the known `UnityEditor.Search` startup exception separately |
| 2 | The house matches the data | Bounds and triangle counts of the seven groups match `c02_door.obj` within 0.02 m. The six old objects neither render nor collide |
| 3 | Only the house changed | Compared with the geometry dump of the eighth mockup, no object differs other than the seven groups and the six hidden objects |
| 4 | The stoop works | Presets 1 and 2 walk from the second yellow spot onto the stoop up to the door and back: never stuck, never inside the wall |
| 5 | The route still works | Preset 1 walks from home to the lot and back once |
| 6 | No escape | One flood fill per state with preset 1: 0 cells leave the map |
| 7 | Anti-aliasing is on, ambient occlusion is off | Read back in Play Mode: MSAA 4 and SMAA on the active camera, and the feature `ScreenSpaceAmbientOcclusion` inactive on its renderer |
| 8 | The repository is untouched | Hashes of the repository's `unity/FavelaURPTest/Assets`, `ProjectSettings`, and `Packages` identical before and after. `git status` shows only the writable paths |
| 9 | The door looks right from the yellow spot and from the stair, no bars or lines flicker on the walk, and the picture is not too flat without the corner shading | **Owner only, in Play Mode** |

Run the criteria once on the final scene. If one fails, fix it, then rerun it and any other that the fix can affect. If it fails because the plan is wrong, keep the plan's values and report the numbers.

### What the director already measured

On the geometry dump of the eighth mockup, not in Unity: [check_r10.py](../A-SCENE1-ROUTES-01/scripts/check_r10.py), results in [check_r10_output.txt](../A-SCENE1-ROUTES-01/check_r10_output.txt). The door has 1.84 m free in front of its middle. In both states a flood fill finds no way out for child and adult, every reach point and yellow spot is reached, and the stoop can be stepped on. The slit between the houses is closed.

### Report and stop condition

Append below this brief: the checkpoint fields from `docs/DEVELOPMENT_WORKFLOW.md`, results for criteria 1–8 with commands and numbers, every check that did not run, anything added beyond this brief, and a short **Play Mode checklist in Turkish** with the exact folder to add in Unity Hub, the scene to open, and the keys.

**Stop there.** Do not commit, push, open a PR, merge, or delete anything. The Unity copy must stay in place until the Owner has walked it.

---

## Implementation Report (2026-12-25)

### Checkpoint

- **Task ID:** `A-SCENE1-MOCKUP-09`
- **Developer role:** Developer A, implementation session (terminal Claude Code)
- **Branch and workspace:** `env/a-scene1-mockup-09` in `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-mockup-09`, base commit `0099501`. Nothing is committed.
- **Modified files:** this `README.md` (report appended). New files only in `scripts/`, `data/`, and `captures/`.
- **Output assets:** `Assets/Scene1Mockup/Scene1_Mockup_R9.unity` in `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-mockup-09\FavelaURPTest`, outside Git
- **Visual evidence paths:** `captures/door_of_the_slanted_house_from_the_spot_eye1m.jpg`, `captures/door_of_the_slanted_house_from_the_stair_eye1m.jpg`
- **Validation results:** criteria 1–8 pass by script on the final scene. Criterion 9 is the Owner's; see finding 1 first.
- **Unperformed checks:** listed below
- **Known limitations:** listed under findings
- **Approval requirements:** the Owner's Play Mode (criterion 9). Commit, push, PR, merge, and any deletion need the Owner's approval.

### Commands

From `scripts/`, in Git Bash:

```sh
sh hashes.sh before
sh run_unity.sh build     # exit 0, 0 compile errors
sh all_checks.sh          # house, same, net, play, window: every part exit 0
sh hashes.sh after        # PASS hashes identical
```

### Results

| # | Result | Numbers |
| --- | --- | --- |
| 1 | PASS | Build exit 0, 0 compile errors, 0 Console errors in both Play Mode runs. The known `UnityEditor.Search` startup exception occurred once per run and is not counted |
| 2 | PASS | Seven groups: triangle counts equal to the file (1004, 2808, 168, 1676, 144, 72, 12), largest bounds difference 0.0000 m. The six old objects are inactive, so they neither render nor collide |
| 3 | PASS | 956 objects compared with the dump of the eighth mockup, every triangle, material, and collider: only the six hidden objects differ, largest vertex difference elsewhere 0.000000 m. Only the seven groups are new |
| 4 | PASS | Presets 1 and 2 arrive at the door (feet z 4.96 and 4.94, sill 4.94) and return to the spot. Longest time without progress 0.15 s. 0 frames inside a collider. Pushing against the door for 1 s, the body center stays 0.168 m (radius 0.18) and 0.288 m (radius 0.30) in front of the door line of the layout file |
| 5 | PASS | 74.0 m out, 73.8 m back, 0 father texts, 0 net corrections |
| 6 | PASS | Preset 1: 0 cells leave the map in both states |
| 7 | PASS | Read back in Play Mode: MSAA 4, SMAA High on the only active camera. It uses `FavelaURP_Renderer_StageB1`; `ScreenSpaceAmbientOcclusion` is inactive in the asset and in the live renderer |
| 8 | PASS | 685 files each in this worktree and in the main clone, hashes identical before and after. `git status` in the worktree shows only this task folder |
| 9 | Not run | Owner only |

### Checks that did not run

- Manual keyboard and mouse, and flicker in motion.
- The other checks of the eighth mockup, as the brief says: gates, father's call, random running, holes in the ground, street heights, the short cut walk.

### Findings

1. **The moved door can hardly be seen in the scene.** The wall of `S5B_C02` lies in shade, and door and wall have the same grey. Without the corner shading there is no edge left around the door. In both captures the stoop, the window bars, and the meter box can be made out, but the door leaf cannot. A copy of the first capture with strong contrast shows the door frame above the stoop, and the bounds match the data, so the mesh is there. The untouched annex beside it is just as dark, so this is not a fault of the new meshes. Nothing was changed, because the brief excludes colors, light, and other settings.
2. **Some thin lines still look dashed in the still pictures**, for example the top bars of the window. SSAO was therefore not the only cause of broken lines. Whether they flicker in motion was not tested.

### Open question

- Should the door get its own flat color in the mockup, as the dark door cards of the new houses have, so that the Owner can judge its place?

### Added beyond the brief, and side effects

- The flood fill also ran for preset 2, because the safety net in the scene is built from both presets. Also 0 cells leave the map.
- The house is swapped after all other geometry is built, so closures and cards that measure walls stay as in the eighth mockup.
- The capture run changed Unity's saved window layout again. It was backed up before and restored afterwards; the hash equals the backup. The Owner's open Unity (eighth mockup) was not touched. Unity may write this file again when it closes.

### Play Mode kontrol listesi (Owner)

1. Unity Hub'da **Add > Add project from disk** ile şu klasörü ekle: `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-mockup-09\FavelaURPTest`
2. Unity 6000.3.12f1 ile aç. Project penceresinden `Assets/Scene1Mockup/Scene1_Mockup_R9.unity` sahnesini aç ve Play'e bas.
3. Tuşlar: `WASD` yürü, fare ile bak, `Shift` koş, `1` çocuk, `2` yetişkin, `3` göz kontrolü, `G` geçidin kapısı, `K` yol çalışması / bitmiş sokak, `R` baştan başla, `Esc` fareyi bırak.

- [ ] İkinci sarı noktada dur, eğik eve bak: basamakların üstündeki kapıyı seçebiliyor musun? Kapı duvarla aynı gri ve gölgede, zor görünüyor.
- [ ] Kapının yeni yeri doğru mu? Merdivenden gelirken de bak.
- [ ] Basamaklardan kapıya çık ve geri in, hem `1` hem `2` ile. Takılma var mı?
- [ ] Köşedeki dar pencere doğru duruyor mu?
- [ ] Terasta ve yolda yürürken kamerayı yavaşça çevir: demirler ve ince çizgiler titriyor mu?
- [ ] Köşe gölgeleri olmadan görüntü fazla düz mü?
- [ ] Evden arsaya kadar bir kez yürü.

**Stopped here, as the brief says.** No commit, push, PR, or merge. No worktree, branch, or Unity copy was deleted. The Unity copy stays in place.
