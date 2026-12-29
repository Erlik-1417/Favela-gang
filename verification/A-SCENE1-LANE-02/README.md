# A-SCENE1-LANE-02 — Lower lane, correction: two worn stairs and less brick

## Implementation Brief (look approved by the Owner, 2026-12-27)

- **Task ID:** `A-SCENE1-LANE-02`
- **Developer role:** Developer A. Terminal Claude Code implements, the Claude desktop session directs and reviews, and the Owner judges in Play Mode.
- **Branch and workspace:** new worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-lane-02` on new branch `env/a-scene1-lane-02`, from the `main` commit named in the kickoff prompt.
- **Unity copy:** new, `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-lane-02\FavelaURPTest`
- **Relevant skills:** `favela-environment-build`, then `favela-unity-pipeline`

**Goal.** The Owner walked `A-SCENE1-LANE-01`. Plaster, ground, and houses are good. Correct three things only: too much raw brick in the first view, the first stair, and the second stair.

### Owner decisions

1. `S1_D1` is painted on **both** floors. The tall brick house behind it, `S5A_B02`, gets grey cement render.
2. Both stairs run **from wall to wall**. No sloping ground beside the steps.
3. Both stairs look old and damaged: broken edges, cracks, moss, dirt, and grass at the walls.
4. The green of `NEW_W1`, the blue of `S1_A1`, and all plaster stay as they are.

| View (`views` in the data file) | Approved picture |
| --- | --- |
| `houses` | [approved_houses.jpg](reference/approved_houses.jpg) |
| `stair1` | [approved_stair1.jpg](reference/approved_stair1.jpg) |
| `stair2`, `stair2_near` | [approved_stair2.jpg](reference/approved_stair2.jpg), [approved_stair2_near.jpg](reference/approved_stair2_near.jpg) |

These are Blender drawings with brighter light than the game. Match shapes, amount of damage, and materials. **Do not copy two drawing faults:** the straight parallel grooves inside the broken places (make them rough, grainy concrete) and the small curled flap of ground in front of the second stair.

### Data

- [data/lane_stairs.json](data/lane_stairs.json): for each stair the line and top height of every step, the landing, and the broken places (step, center, size). Sizes and damage are the director's numbers from the drawing; the wall-to-wall layout is the Owner's decision.
- [look_lane_stairs.py](../A-SCENE1-ROUTES-01/scripts/look_lane_stairs.py) drew the pictures. `worn()` shows how the damage was shaped. Do not ship its meshes: they are too heavy.

**Frame:** Blender metres, +X east, +Y north and uphill, +Z up. Unity position = `(-X, Z, -Y)`. If data and brief disagree, stop and report it.

### Starting point

`A-SCENE1-LANE-01` is in `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-lane-01`. If the kickoff prompt does not say that it is on `main`, it is not committed: read its report, then copy its untracked files to the same paths **with their `.meta` files**, without captures, reports, and hash lists. Copy its `scripts/` to this task's `scripts/` and adapt them there. All older worktrees and Unity copies are read-only.

### Task scope

**1. `S1_D1`.** The brick of the upper floor becomes the coral plaster of the ground floor (`M_S1_PlasterOld_Coral`), with the same broken places and a few wall cracks. Concrete slabs, corner post, brackets, and shutters stay. The upper window gets a 9 cm white surround like the windows below.

**2. `S5A_B02`.** Only in the test scene: the brick slots of `S5A_B02_Walls` and `S5A_B02_Roof` get a new `M_S1_*` material, bare grey cement render with rain streaks, no rising damp. Its meshes, FBX, and `M_B2_*` materials stay as they are. `S1_D0` stays brick.

**3. First stair.** Seven risers of 15.5 cm, now square to the walls, from `S1_A1` to `NEW_W1`. The flat landing reaches the barred passage `S1_Closure_l` and joins the paving at x = 22.0 without an edge higher than 2 cm. In front of the first riser the ground now rises up to 14 cm beside the walls: lower it to 1.35 there. This removes the bare dark mound and the plain ground that the last report names east of x = 19.7.

**4. Second stair.** The same 11 risers in the same places, now from the wall of `S1_E1` to the wall of `S1_E2`. The ground in front of the first riser lies 1 to 10 cm too low: raise it to 2.50 within 0.8 m, so that this riser is not higher than the others. The door of `S1_E1` stays free, and the ground at its sill stays at or below 2.40. The left ends of steps 1, 2, and 11 stand free past the corners of `S1_E1`: close them with a clean side face down into the ground.

**5. Damage, both stairs.** Visible in the shape, not only painted: broken edges, worn middles, a few cracked steps, small crumbs. Moss and dirt where step and riser meet. Grass tufts along both walls. Matte, dry, nothing shiny. Use the existing concrete images; no new images for the stairs.

**6. Walking surface.** One new collider without a renderer for each stair, with **straight, undamaged** steps. It replaces the colliders of `S1_STAIR_1` and `S1_STAIR_2` in the test scene. The child preset can climb 20 cm at most, so no riser may be higher than 18 cm. Remove or cut `S1_LaneLow_Stair`, `S1_Lane_Stair`, the lane meshes, both `_Walk` surfaces, and the old ground under the new stairs.

**7. Test scene,** only in the Unity copy: `Assets/Scene1Production/Scene1_LaneLow_R2.unity`, built like `Scene1_LaneLow_R1`. Bake both reflection probes again.

**8. Captures.** JPG, 1440 × 810: the four views above from the data file, each beside its approved picture; the views `low_start`, `low_lane`, `low_back`, `low_end`, `stair`, and `steps_1_child` beside the last delivery. One contact sheet. **Open every picture.** List what differs.

### Outputs

Change the two generators, `worn_lane.py`, and their outputs in place (same file names); the last delivery stays complete in its own worktree. New: `M_S1_*` materials for the stairs and for `S5A_B02`. Copy new assets back from the Unity copy **with their `.meta` files**.

### Do not change

- `FavelaTriplanarLitBroken.shader`, `T_S1_BreakNoise.png`, `T_S1_BreakCells.png`, and every existing `M_S1_*` material.
- All houses except the two slots above, and the lane more than 0.8 m away from the new stairs.
- Everything tracked on `main`, all earlier worktrees and Unity copies. Never open the repository's own Unity project.

**Non-goals:** no litter, handrail, or graffiti (they come with the package "traces of life"), no other house, no light, camera, or gameplay change.

### Writable paths

The files copied from `A-SCENE1-LANE-01` within the limits above, the new materials, `verification/A-SCENE1-LANE-02/scripts/**`, `captures/**`, new files in `data/`, and this `README.md` (append the report, do not change the brief). The Unity copy stays outside Git.

### Acceptance criteria

| # | Criterion | Check |
| --- | --- | --- |
| 1 | Repeatable | Two runs of each generator give the same mesh signature and the same images |
| 2 | Stairs match the data | Risers and step tops within 1 cm of the data, broken places excepted. Every riser of the walking surface 14 to 18 cm, the first ones included |
| 3 | Wall to wall | 5 cm grid over both stairs: no hole, no old ground, no gap to the walls wider than 1 cm where a wall stands beside the step, one walking surface only |
| 4 | Damage does not disturb walking | Outside the broken places visible and walking surface at most 2 cm apart. In them the visible surface is lower, never more than 1 cm higher |
| 5 | Clean geometry | 0 overlapping coplanar pairs and 0 wrong-facing surfaces on new parts |
| 6 | The rest stays | All other meshes, materials, and images equal to the last delivery; ground changes only within 0.8 m of the stairs |
| 7 | The scene builds and works | Build exit 0, 0 compile or shader errors, 0 missing materials, 0 Console errors in Play. Presets 1 and 2: home to lot and back, **up and down both stairs along the left wall, the middle, and the right wall**, never stuck. Flood fill in both street states: 0 cells leave the map |
| 8 | Limits | Both stairs with crumbs and grass at most 50,000 triangles. All images in `Textures/Scene1` at most 26 MB. Evidence under 15 MB |
| 9 | Cost | Frame time at `low_start`, `low_lane`, `low_back`, `stair` against `Scene1_LaneLow_R1`, two rounds taking turns. Say so if one grows by more than 0.5 ms |
| 10 | Protected files | Hashes unchanged, `git status` shows only writable paths |
| 11 | Stairs and houses look like the pictures, nothing flickers | **Owner only, in Play Mode** |

The limits in 2 to 6, 8, and 9 are the director's assumptions. If one cannot be met, report the number instead of changing the look. Make sure that every check finds the new parts by name: an empty check is not a pass. Run independent checks side by side, each once on the final scene. Run `tools/test_favela_res_families.py` once at the end and restore the report file it rewrites.

**Unity windows:** in the last task a run started before the previous Unity had closed, and an error window stopped the measurement. Before each start wait until no `Unity.exe` with this project path is running, at most 60 seconds. Do not force-close Unity and do not delete its lock file. A run that hit the error window counts as not run.

### Report and stop condition

Append below this brief: the checkpoint fields from `docs/DEVELOPMENT_WORKFLOW.md`, results for criteria 1–10 with commands and numbers, every check that did not run, what differs from the pictures, and a short **Play Mode checklist in Turkish** with the exact folder for Unity Hub, the scene, and the keys.

**Stop there.** Do not commit, push, open a PR, merge, or delete anything. Keep the Unity copy until the Owner has walked it.


---

## Delivery Report (implementation session, 2026-12-27)

**Task ID:** A-SCENE1-LANE-02
**Developer role:** Developer A, implementation
**Branch and workspace:** `env/a-scene1-lane-02` from `546ff9b`, worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-lane-02`. Unity copy `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-lane-02\FavelaURPTest`. Nothing is committed.

**Result:** both stairs go from wall to wall and are worn and broken in their shape. `S1_D1` is coral upstairs, and the back building `S5A_B02` is grey render. Criteria 1 to 4 and 7 to 10 are met. Two are not fully met by the letter: two small wrong-facing hits in an old, unchanged part (5), and changed picture points in a slit between two houses (6).

### Output assets

- New meshes `S1_Stair1`, `S1_Stair2`, each with `_Grass` and `_Walk` (collider only)
- New materials `M_S1_Stair`, `M_S1_StairBroken`, `M_S1_Render_Rain`, copied back with their `.meta` files
- Test scene, only in the Unity copy: `Assets/Scene1Production/Scene1_LaneLow_R2.unity`, both reflection probes baked again

### Modified files (copied from A-SCENE1-LANE-01)

`src/favela_res/worn_lane.py`, `src/build_scene1_corner_r1.py`, `src/build_scene1_lane_low_r1.py`, and what they write: both `.blend` and `.report.json` files, both FBX and JSON files, `T_S1_Lane_*`, `T_S1_LaneLow_*`, the two ground height maps, and `T_S1_Wedge_BaseSmooth` (3 pixels, 1 of 255). The two `.fbx.meta` files gained the entries for the stair materials.

### Visual evidence

`captures/contact_sheet.jpg` (left: approved picture or last delivery, right: new) and `houses`, `stair1`, `stair2`, `stair2_near`, `low_start`, `low_lane`, `low_back`, `low_end`, `stair`, `steps_1_child`. I opened every picture.

### Validation results

Scripts are in `scripts/`, results in `data/`. Automated checks only; no keyboard-and-mouse Play Mode.

| # | Result | Numbers | Command, result file |
| --- | --- | --- | --- |
| 1 | Pass | Second run of both generators: 39 and 34 mesh objects equal in points, faces, normals, colours, map coordinates and materials; 14 images byte-equal. Meshes were compared in the `.blend` files | `check_repeat.py`, `check_repeat.txt` |
| 2 | Pass | Walking risers 14.8–15.6 cm (first stair) and 16.2–17.4 cm (second), first ones included. Walking tops at most 0.5 mm off the data, visible surface at most 5.5 mm | `check_stairs.py`, `check_stairs.txt` |
| 3 | Pass | 5 cm grid: no hole, no other ground, one walking surface. Largest gap to a wall 2 mm and 8 mm. Edge at x = 22.0: 0.60 cm walking, 1.04 cm visible. Ground in front of the second stair 2.489–2.500, at the door sill of `S1_E1` at most 2.395 | same |
| 4 | Pass | Visible minus walking outside broken places −1.50 to +0.77 cm, inside at most +0.45 cm | same |
| 5 | **2 old hits left** | 0 coplanar pairs. 458 eye points, 1,374,000 rays: 0 wrong-facing hits on the stairs, 2 on `S1_E1_Openings`. Those two were already in the A-SCENE1-LANE-01 report and the mesh is unchanged | `check_geometry.sh`, `check_facing.txt`, `check_overlap.txt`, `check_match.txt` |
| 6 | **Pass except one place** | 90 material and 6 shader files byte-equal; all other meshes equal; visible ground farther than 0.8 m from the stairs differs by at most 0.03 mm. `T_S1_LaneLow_BaseSmooth` and `_Normal` have 2,822 and 2,535 changed pixels farther away, up to 5.07 m. All lie in the 10 cm slit between `NEW_W2` and `S1_C4` (y 31.0–31.1), more than 2 m in from the lane, where the old painted risers ran under the houses | `check_rest.sh`, `check_rest_*.txt` |
| 7 | Pass | Build exit 0, 0 compile and shader errors, no renderer without a material, 0 Console errors. Presets 1 and 2: home to lot and back; 24 of 24 stair walks (both stairs, up and down, left, middle, right) arrived, longest stop 0.22 s. Flood fill, both street states: 0 cells leave the map | `run_unity.sh build`, `net`, `play aa,walk,stoop,walls,wedge,low,stairs`; `build_report.txt`, `play_*.txt`, `safety_net.txt` |
| 8 | Pass | Both stairs with crumbs and grass 47,122 triangles. `Textures/Scene1` images 21.9 MB. Evidence 6.8 MB | generator reports, `du` |
| 9 | Pass | Medians, round 1 / round 2, new against `Scene1_LaneLow_R1`: `low_start` 6.09 / 6.12 against 5.85 / 5.82 ms, `low_lane` 5.84 / 5.87 against 5.76 / 5.74, `low_back` 5.53 / 5.54 against 5.48 / 5.49, `stair` 4.91 / 4.90 against 6.03 / 4.81. Largest growth 0.30 ms. The 6.03 is an outlier of the old scene | `frame_time.sh`, `frame_time.txt` |
| 10 | Pass | Main clone, the A-SCENE1-LANE-01 worktree and the assets of its Unity copy unchanged; here only the files listed above changed. `git status` shows only writable paths and the files copied from the last delivery | `hashes.sh after`, `file_hashes_after.txt` |
| 11 | Open | Owner only | |

`tools/test_favela_res_families.py`: exit 0, report file restored. `tools/check_setup.ps1 -Role A`: 0 failures, 0 warnings (run at the start).

**How the checks were set up**

- Criterion 6 counts ground more than 2 mm inside a house plan as hidden and lists it apart. Largest height difference there: 24 mm. Heights are compared with a tolerance of 0.5 mm.
- Points within 1.2 cm of a step's front edge are left out of criterion 4, because visible and walking edge are never on exactly the same line (171 and 306 points).
- The lower-lane check of the build does not count the stair colliders as a second walking surface at the 1 cm strip where the ground tucks under the stair. `check_stairs.py` tests the stairs themselves.

### What differs from the approved pictures

- The light in the game is warmer and darker, so the stairs look browner than the grey ones in the pictures.
- The broken places are in the same style but not the same positions, and fewer small crumbs are visible. A few larger breaks still show soft folds.
- Broken plaster on `S1_D1` is at other positions, because the approved shared images make it. `NEW_W1` has much more fallen plaster and is more yellow-green than in the picture, and `S1_A1` is a stronger blue; both are unchanged houses.
- `S1_D0` stays raw brick, as ordered.

### Unperformed checks

- Manual Play Mode, and flicker while moving: a still picture cannot show it.
- No standalone player build and no other graphics card. Frame times come from the Editor.
- The repository's own Unity project was not opened.

### Known limitations

- The window runs of Unity sometimes end with exit code 139 after the test has reported `S1TEST_OK`, as in the last delivery. One known Editor search exception at startup is not counted.
- The player walks on straight steps, so a foot can stand up to 13.5 cm above the bottom of a deep break.

### Approval requirements

The Owner's Play Mode (criterion 11), and acceptance of the two notes at criteria 5 and 6. Commit, push, PR and merge need separate approval.

### Play Mode kontrol listesi (Türkçe)

1. Unity Hub → **Add → Add project from disk** → `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-lane-02\FavelaURPTest`
2. Şu sahneyi aç: `Assets/Scene1Production/Scene1_LaneLow_R2.unity`. Sonra **Play**'e bas.
3. Tuşlar: `1`, `2`, `3` oyuncu ayarı · `G` arsa kapısını aç/kapat · `K` evin yanındaki yolun iki hali · `R` başa dön.

Bakılacaklar:

- [ ] İki merdiven de duvardan duvara uzanıyor mu? Kenarda boşluk görüyor musun?
- [ ] Basamaklar yeterince eski ve kırık mı? Yakından bak: kırıklar taş gibi mi duruyor?
- [ ] İki merdiveni solda, ortada ve sağda in çık. Takıldığın bir yer var mı?
- [ ] Merdivenlerin başında ve dibinde zemin düzgün birleşiyor mu?
- [ ] Yürürken basamak kenarlarında, çatlaklarda veya otlarda titreme var mı?
- [ ] Merdivenler kuru ve mat mı?
- [ ] `S1_D1` evinin mercan üst katı ve arkadaki gri bina sana uygun mu? Tuğla şimdi yeterince az mı?
- [ ] `G` ile kapıyı aç, arsaya geç ve geri dön.
