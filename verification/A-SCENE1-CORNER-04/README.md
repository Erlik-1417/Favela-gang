# A-SCENE1-CORNER-04 — Test corner, third correction: no puddles

## Implementation Brief (approved by the Owner, 2026-12-27)

- **Task ID:** `A-SCENE1-CORNER-04`
- **Developer role:** Developer A. Terminal Claude Code implements, the Claude desktop session directs and reviews, and the Owner judges in Play Mode.
- **Branch and workspace:** new worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-corner-04` on new branch `env/a-scene1-corner-04`, from the `main` commit named in the kickoff prompt.
- **Unity copy:** new, `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-corner-04\FavelaURPTest`
- **Relevant skill:** `favela-unity-pipeline`

**Goal.** One change: **the Owner cancelled the water puddles.** The lane becomes dry, rough, patched concrete, also where the four puddles are now. Everything else in the third delivery stays: walls, colors, cracks, and the faster plaster shader.

### Starting point

The third delivery is **not committed**. It is in `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-corner-03`. Read the report at the end of its `verification/A-SCENE1-CORNER-03/README.md`. Copy its untracked files into the new worktree at the same paths, with their `.meta` files, and leave out captures, reports, and hash lists. Copy its `scripts/` to this task's `scripts/` and adapt them there. You may edit the copied files in place.

All older worktrees and Unity copies are read-only. The Owner may have one open: do not close Unity, and do not copy its `Library/`.

### Task scope

[Now and approved, side by side](reference/lane_now_vs_without_puddles.jpg): left the Unity scene of the third delivery, right the approved drawing. Top: from the road. Bottom: going down, at the third puddle. The right side was painted over the Unity picture. Its ground comes from the generator without puddles, but its light is estimated, so small differences are fine.

1. **Generator** (`src/build_scene1_corner_r1.py`): no puddles. This removes the water, the dark wet ring around it, and the flattened ground under it. The director got the approved ground by setting `PUDDLES` to an empty tuple and changing nothing else in `paint()`. Remove code and constants that only served the water.
2. **Keep** the matte dark stains of the washing-water trail, the repairs, the broken places, and the cracks. The parts of the cracks that were under water become visible.
3. **Lane material:** no mirror. `T_S1_Lane_DetailMask` only marked the water, so the lane needs neither the mask nor the specular map and can work like the wedge material. Do not copy the mask into the new delivery if nothing uses it.
4. **Probe:** remove `S1_Puddle_ReflectionProbe` and its anchor. The lane uses `S1_Lane_ReflectionProbe` like everything else, and that probe stays as it is.
5. **Do not touch** `FavelaTriplanarLitBroken.shader`, `T_S1_BreakNoise.png`, `T_S1_BreakCells.png`, or the wall materials.
6. **Scene and captures:** build `Assets/Scene1Production/Scene1_Corner_R4.unity` like `Scene1_Corner_R3`, with the same picture settings. Capture the same views, including the 16 former puddle views. One contact sheet: third delivery, now. **Open every picture.** List what differs.

### Writable paths

- The files copied from the third delivery
- `verification/A-SCENE1-CORNER-04/scripts/**`, `captures/**`, `data/**`
- This `README.md`: append the report below the brief. Do not change the brief.
- The new Unity copy, outside Git

### Protected inputs and non-goals

Every file tracked on `main`, and all earlier worktrees and Unity copies. Never open the repository's own Unity project. No change to houses, walls, stair, light, anti-aliasing, ambient occlusion, or gameplay. No new wet or shiny ground.

### Acceptance criteria

| # | Criterion | Check |
| --- | --- | --- |
| 1 | No water left | Smoothness (alpha) of `T_S1_Lane_BaseSmooth`: highest value at most 128 of 255 (now 246). No puddle probe, no anchor, and no specular map on the lane in the scene |
| 2 | Only the puddle places changed on the ground | `T_S1_Lane_BaseSmooth` against the third delivery: pixels that changed lie in and around the four puddles, at most 6 % of the map (director's calculation: 4.6 %) |
| 3 | The place looks like the drawing | `road.jpg`, x 470–770, y 610–670: average 55 to 80 of 255 (now 47, drawing 67), R/G 1.0 to 1.2 (drawing 1.08) |
| 4 | Shapes | Only `S1_Lane`, `S1_Lane_Walk`, `S1_Lane_Weeds`, and `S1_Wedge` may differ from the third delivery, and only near the puddles, by at most 3 cm in height. Visible ground and walking surface at most 2 cm apart on open ground, not counting stair and wall borders |
| 5 | Nothing else changed | Shader, wall materials, and the two break images are byte-equal to the third delivery. The local comparison in `check_pictures.py` lists no changed place outside the ground |
| 6 | The scene builds and still works | Build exit 0, 0 compile or shader errors, 0 missing materials, 0 Console errors in Play. Home to lot and back, stoop, both lane walls, and wedge, presets 1 and 2: never stuck. Flood fill in both street states: 0 cells leave the map |
| 7 | Limits and protected files | Image files together at most 16 MB. Hashes of protected files unchanged. `git status` shows only the writable paths. Evidence under 15 MB |
| 8 | The lane looks good without water, nothing flickers | **Owner only, in Play Mode** |

The limits in 1 to 4 are the director's assumptions. If one cannot be met, report the number instead of changing the look. The shader does not change, so no new frame-time measurement is needed. Run independent checks side by side.

### Report and stop condition

Append below this brief: the checkpoint fields from `docs/DEVELOPMENT_WORKFLOW.md`, results for criteria 1–7 with commands and numbers, every check that did not run, what differs, and a short **Play Mode checklist in Turkish** with the exact folder for Unity Hub, the scene, and the keys. The checklist also asks whether broken plaster edges and cracks flicker while walking: nobody has judged that in the third delivery yet.

**Stop there.** Do not commit, push, open a PR, merge, or delete anything. Keep the Unity copy until the Owner has walked it.

## Implementation report (2026-12-27)

**Task ID:** A-SCENE1-CORNER-04
**Developer role:** Developer A, implementation agent (terminal Claude Code)
**Branch and workspace:** `env/a-scene1-corner-04` from `main` @ `134fa48`, worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-corner-04`. Nothing is committed.
**Modified files (all untracked; copied from the third delivery, then changed):** `src/build_scene1_corner_r1.py`; `blend/active/favela_scene1_corner_r1.blend` and `.report.json`; FBX and JSON in `Models/Scene1CornerR1/`; `T_S1_Lane_BaseSmooth.png`, `T_S1_Lane_Normal.png`; `M_S1_Lane_Corner.mat`. The other copied files are unchanged. `T_S1_Lane_DetailMask.png` was not copied, because nothing uses it.
**New files:** `scripts/`, `data/`, `captures/` of this task.
**Output assets:** the files above, and in the Unity copy only: `Assets/Scene1Production/Scene1_Corner_R4.unity` with one baked reflection probe.
**Visual evidence paths:** [contact sheet](captures/contact_sheet.jpg) (scene rows: third delivery, now, difference x 8; the 16 former puddle views: third delivery and now going up, then the same going down), 31 single pictures in `captures/`.
**Validation results:** criteria 1 to 7 pass. One extra check outside the criteria fails on an old crack strip, see "Found during the work".
**Unperformed checks and known limitations:** see below.
**Approval requirements:** the Owner's Play Mode decision (criterion 8), then explicit approval to commit.

### Results, criteria 1 to 7 (automated)

Scripts are in `scripts/`, results in `data/`.

| # | Result | Numbers | Command and evidence |
| --- | --- | --- | --- |
| 1 | PASS | Highest smoothness **128** (was 246). In the scene: 1 probe (was 2), 0 probe anchors (was 1), no object with "puddle" in its name. Lane material: no detail mask, no specular map, metallic 0 | `check_ground.py maps`, `check_ground_maps.txt`; text search in the scene and material files |
| 2 | PASS | **4.71 %** of the pixels changed (limit 6). All within 0.62 m of a puddle outline, 99 % within 0.40 m. The wedge image did not change | same |
| 3 | PASS | Average **74.2** (third delivery 47.2, drawing 67, limits 55 to 80), R/G **1.11** (drawing 1.08) | `check_pictures.py`, `check_pictures.txt` |
| 4 | PASS | Of 37 mesh objects only `S1_Lane` (-1.91 to +2.82 cm) and `S1_Lane_Walk` (-0.32 to +2.16 cm) differ, up to 0.62 m from a puddle outline. Visible ground and walking surface at most **1.00 cm** apart over 16,492 points | `check_ground.py shapes`, `check_ground_shapes.txt`; "CRITERION 6" in `build_report.txt` |
| 5 | PASS | Shader, both break images and 55 of 56 files in `Materials/Scene1` byte-equal; only `M_S1_Lane_Corner.mat` differs. In all 31 views every changed place lies on the ground | `check_same_files.txt`, `check_pictures.txt` |
| 6 | PASS | Build exit 0; 0 compile errors, 0 shader errors, 0 missing materials, 0 Console errors in Play. All walks arrive with presets 1 and 2, longest time without progress 0.22 s. Flood fill, both street states and both presets: 0 cells leave the map | `run_unity.sh build`, `play walk,stoop,walls,wedge`, `net`; `build_report.txt`, `play_*.txt`, `safety_net.txt` |
| 7 | PASS | Image files 15,500,134 bytes. Main clone, third worktree and third Unity copy: every hash unchanged. No file in the other older worktrees and copies was written since the start (by file time, without `Library`, `Temp`, `Logs`, `UserSettings`). `git status` shows only writable paths. Evidence 12.9 MB | `hashes.sh before`, `hashes.sh after`; `*_hashes_*.txt` |

Also run: the cleaned generator gives the same images and meshes as the old generator with only `PUDDLES = ()`, the director's method; 20,502 ground rays, 0 holes; 870,000 rays, 0 wrong-facing or open surfaces on the new houses and the lane; `tools/check_setup.ps1 -Role A` 0 failures.

### What differs

- **From the third delivery:** the four puddles, their dark rings and the flattened ground are gone. The cracks that were under water are visible. The lane uses `S1_Lane_ReflectionProbe` like everything else.
- The window glass of `S1_E1` changed very slightly in `over2`, probably because its reflection now shows the dry lane. No 30 px square there passes the limit.
- **From the drawing:** the place of the near puddle is a little brighter (74 against 67).
- Some cracks end abruptly in the open concrete, for example at puddles 2 and 3. They are the approved cracks; water used to hide these ends.

### Found during the work

- **The third delivery's report was wrong on two checks.** Its `check_geometry.py` still looked for the scene name `S1_Corner_R2`, so it treated no part as new. "0 wrong-facing surfaces" and "0 overlapping pairs with a new part" therefore proved nothing. The name is corrected here and both checks ran for real.
- **Wrong-facing surfaces: 0. Overlapping pairs: 1**, a crack strip of 1.7 cm² on `S1_E1` near (11.45, 34.42, 7.03). Both meshes are identical in the third delivery, so it is not new. It could flicker. I left it, because walls and cracks are not part of this task.
- The same script could print FAIL lines and still end with `CHK_OK`. That is corrected too.

### Checks that did not run, and limits

- **Manual Play Mode (criterion 8): not done.** Flicker in motion was not judged; only still pictures were opened.
- Frame times were not measured, as the brief allows. No standalone player build and no other graphics card.
- `tools/test_favela_res_families.py` was not run, because no file of `src/favela_res/` changed in this task.
- The first capture run crashed on exit (code 139) after it had written `S1TEST_OK`, as in earlier deliveries. The final runs ended with exit 0. The cause was not examined.
- One Unity Editor exception (`UnityEditor.Search`, at startup) appears in the logs and is not counted as a Console error.

### Open questions

1. Should the overlapping crack strip on `S1_E1` be corrected in the next production package?
2. The images leave 0.50 MB of the 16 MB limit. Does the limit grow when more houses are added?

### Play Mode kontrol listesi (Türkçe)

1. Unity Hub'da **Add > Add project from disk** ile şu klasörü ekle: `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-corner-04\FavelaURPTest`
2. Unity 6000.3.12f1 ile aç. `Assets/Scene1Production/Scene1_Corner_R4.unity` sahnesini aç ve Play'e bas.
3. Tuşlar: `WASD` yürü, fare ile bak, `Shift` koş, `1` çocuk, `2` yetişkin, `3` göz kontrolü, `G` geçidin kapısı, `K` yol çalışması / bitmiş sokak, `R` baştan başla, `Esc` fareyi bırak.
4. Merdiveni çık, sokağı yukarı ve aşağı yürü. Su, ıslaklık veya parlak bir yer kaldı mı?
5. Kuru zemin sence güzel mi? Koyu mat lekeler leke gibi mi, yoksa ıslak gibi mi görünüyor?
6. Eski birikintilerin yerinde görünen çatlaklara bak. Bazıları betonun ortasında bitiyor. Bu seni rahatsız ediyor mu?
7. `1` ve `2` ile çocuk ve yetişkin boyunda tekrar bak.
8. **Yürürken kırık sıva kenarlarına ve duvar çatlaklarına bak. Titreyen bir şey var mı?** Bunu üçüncü teslimde henüz kimse değerlendirmedi.
9. Merdivenin başındaki açık yeşil evin (`S1_E1`) üst duvarındaki çatlaklara da bak. Orada küçük bir parça titreyebilir.
10. Duvarlar, renkler, camlar ve saçaklar önceki teslimdeki gibi mi?
11. Evden arsaya ve geri yürü, `K` ile sokağı değiştir, eğik evin yanındaki dar köşeye gir ve çık. Takılıyor musun?
