# A-SCENE1-CORNER-03 — Test corner, second correction: puddles and a faster plaster shader

## Implementation Brief (approved by the Owner, 2026-12-26)

- **Task ID:** `A-SCENE1-CORNER-03`
- **Developer role:** Developer A. Terminal Claude Code implements, the Claude desktop session directs and reviews, and the Owner judges in Play Mode.
- **Branch and workspace:** new worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-corner-03` on new branch `env/a-scene1-corner-03`, from the `main` commit named in the kickoff prompt.
- **Unity copy:** new, `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-corner-03\FavelaURPTest`
- **Relevant skill:** `favela-unity-pipeline`

**Goal.** Two fixes, nothing else. The Owner walked `A-SCENE1-CORNER-02`: everything except the puddles is "very beautiful and satisfying", and the flicker at the windows seems to have stopped. So **the look of the walls, ground, colors, and cracks is approved and must not change.**

### Starting point

The second delivery is **not committed**. It is in `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-corner-02`. Read the report at the end of its `verification/A-SCENE1-CORNER-02/README.md`. Copy its untracked files into the new worktree at the same paths, with their `.meta` files, and leave out captures, reports, and hash lists. Copy its `scripts/` to this task's `scripts/` and adapt them there. You may edit the copied files in place.

All older worktrees and Unity copies are read-only. The Owner may have one open: do not close Unity, and do not copy its `Library/`.

### Task scope

**1. Puddles.** [Now and approved, side by side](reference/puddle_now_vs_approved.jpg): left the Unity scene, right the approved drawing. Top: from the road. Bottom: coming up the stair.

- From the road the near puddle is almost black. **From the stair half of it is red and looks like blood.** Neither may stay.
- Cause: the water is a full mirror (`_MetallicGlossMap` 1 in the water), so nothing of the ground shows, and the one probe puts reflections in the wrong place. The red is probably the maroon door of `S1_E3`; this is not proven.
- Target: a thin film of clear water over **wet, darker concrete that stays visible**, with a weak, calm reflection of sky and walls. Place, size, and flat normals stay.
- Starting values (estimates): metallic 0 to 0.3 in the water, ground color in the water about half as bright as the dry concrete beside it, smoothness as now.
- `Box Projection` stays off. The lane keeps `URP/Lit` if that is enough.
- Check all four puddles from both walking directions, at child and adult eye height. No puddle may show a strong red or black area.

**2. Faster plaster shader.** `FavelaTriplanarLitBroken.shader` costs about 0.9 to 2.4 ms in `road`, `stair`, `top`, `lane`, `back`, and `house`. Before 24 more houses use it, make it cheaper **without a visible change**.

- What the director read in the code: near an edge, `FavelaLayers` runs nine times per pixel in the picture pass and six times in the `DepthNormals` pass. Each run evaluates several 4-octave noises and two 3 × 3 cell searches. By the director's calculation on three walls, 14 to 30 % of the wall area takes this path, although only 3 to 6 % has fallen plaster.
- Ideas, your choice: read the chip pattern and the fine noise from one small tiling texture, use fewer samples when an edge is far away, and skip the edge work in `DepthNormals` where it cannot be seen. A smaller search distance alone helps little: the present one is close to what the chips need.
- Every crack starts at a broken edge that the generator computes with the same formula. If the outline moves, move the cracks with it.
- Measure which part costs how much before and after. Do not guess.

**3. Scene and captures.** Build `Assets/Scene1Production/Scene1_Corner_R3.unity` like `Scene1_Corner_R2`, with the same picture settings. Capture the same views and close-ups, plus the four puddles from both directions. One contact sheet: second delivery, now, approved. **Open every picture.** List what differs.

### Writable paths

- The files copied from the second delivery, and new files in `Assets/Favela/Shaders/`, `Materials/Scene1/`, and `Textures/Scene1/`, with `.meta` files
- `verification/A-SCENE1-CORNER-03/scripts/**`, `captures/**`, `data/**`
- This `README.md`: append the report below the brief. Do not change the brief.
- The new Unity copy, outside Git

### Protected inputs and non-goals

Every file tracked on `main`, and all earlier worktrees and Unity copies. Never open the repository's own Unity project. No change to houses, lane shape, collider, light, glass, brick, anti-aliasing, ambient occlusion, or gameplay.

### Acceptance criteria

| # | Criterion | Check |
| --- | --- | --- |
| 1 | Shapes unchanged | All mesh objects equal to the second delivery. Only `*_Cracks` may differ, and only if the outline moved |
| 2 | Near puddle from the road | `road.jpg`, x 470–770, y 610–670: average 35 to 60 of 255 (now 20, approved 55) |
| 3 | Near puddle from the stair | `house.jpg`, x 610–670, y 754–765: R/G at most 1.25 (now 2.68, approved 0.80) and average at least 28 |
| 4 | Walls look the same | `lane.jpg`, `top.jpg`, `house.jpg` against the second delivery, outside the puddles: average difference at most 2 of 255. Broken edges at 0.5 m as sharp as before, compared side by side |
| 5 | Faster | In one session, alternating at least twice: old plaster shader, second delivery's shader, new shader. The extra time of the new shader over the old one is at most half of today's in `lane` and `back` (today about 2.4 and 2.3 ms), and at most 1.2 ms in every view |
| 6 | The scene builds and still works | Build exit 0, 0 compile or shader errors, 0 missing materials, 0 Console errors in Play. Home to lot and back, stoop, both lane walls, and wedge, presets 1 and 2: never stuck. Flood fill in both street states: 0 cells leave the map |
| 7 | Limits and protected files | New image files together at most 16 MB. Hashes of protected files unchanged. `git status` shows only the writable paths |
| 8 | Puddles look like water, nothing else changed, nothing new flickers | **Owner only, in Play Mode** |

The color limits and the time limits are the director's assumptions. If criterion 5 cannot be reached without a visible change, keep the look, stop there, and report the numbers. Run independent checks side by side. The frame-time runs need the machine to themselves.

### Report and stop condition

Append below this brief: the checkpoint fields from `docs/DEVELOPMENT_WORKFLOW.md`, results for criteria 1–7 with commands and numbers, the cost of each shader part, every check that did not run, what differs, and a short **Play Mode checklist in Turkish** with the exact folder for Unity Hub, the scene, and the keys.

**Stop there.** Do not commit, push, open a PR, merge, or delete anything. Keep the Unity copy until the Owner has walked it.

## Implementation report (2026-12-26)

**Task ID:** A-SCENE1-CORNER-03
**Developer role:** Developer A, implementation agent (terminal Claude Code)
**Branch and workspace:** `env/a-scene1-corner-03` from `main` @ `f7c9179`, worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-corner-03`. Nothing is committed.
**Modified files (all untracked; copied from the second delivery, then changed):** `src/build_scene1_corner_r1.py`; `blend/active/favela_scene1_corner_r1.blend` and `.report.json`; FBX and JSON in `Models/Scene1CornerR1/`; `Shaders/FavelaTriplanarLitBroken.shader` (same name and GUID); 8 materials in `Materials/Scene1/`; the three `T_S1_Lane_*` images.
**New files:** `T_S1_BreakNoise.png`, `T_S1_BreakCells.png` with `.meta`; `scripts/`, `data/`, `captures/` of this task.
**Output assets:** the files above, and in the Unity copy only: `Assets/Scene1Production/Scene1_Corner_R3.unity` with two baked reflection probes.
**Visual evidence:** [contact sheet](captures/contact_sheet.jpg) (scene rows: second delivery, now, approved, difference x 8; puddle rows: second delivery and now going up, then the same going down), [broken edge at 0.5 m, before and now](captures/compare_broken_edge.jpg), 31 single pictures in `captures/`.
**Validation results:** criteria 1 to 7 pass, see below.
**Approval requirements:** the Owner's Play Mode decision (criterion 8), then explicit approval to commit.

### Results, criteria 1 to 7 (automated)

`run_unity.sh`, `check_*.py`, `check_geometry.sh` and `hashes.sh` are in `scripts/`. All results are from the final scene unless noted.

| # | Result | Numbers | Command and evidence |
| --- | --- | --- | --- |
| 1 | PASS | 37 mesh objects before and now. Only the four `*_Cracks` differ (3542 triangles before, 3600 now), because the outline moved | `check_same_meshes.py`, `data/check_same_meshes.txt` |
| 2 | PASS | Average **47.2** (second delivery 19.7, limits 35 to 60) | `check_pictures.py`, `data/check_pictures.txt` |
| 3 | PASS | R/G **0.94** (was 2.46, limit 1.25), average **47.5** (limit 28) | same |
| 4 | PASS | Average difference with the puddles included: `lane` **1.02**, `top` **0.51**, `house` **0.65** (limit 2). Broken edge opened side by side: as sharp as before, slightly different outline | same, `captures/compare_broken_edge.jpg` |
| 5 | PASS | Extra time over the old shader: `lane` **+0.01 ms** (second delivery +2.42), `back` **+0.04 ms** (+2.46), largest of 11 views **+0.05 ms** | `VARIANTS=... ROUNDS=3 run_unity.sh window shaders`, `data/shader_cost.txt` |
| 6 | PASS | Build exit 0; 0 compile errors, 0 shader errors, 0 missing materials, 0 Console errors in Play. All walks arrive with presets 1 and 2, longest time without progress 0.22 s. Flood fill, both street states and both presets: 0 cells leave the map, file identical to the second delivery | `run_unity.sh build`, `play walk,stoop,walls,wedge`, `net`; `data/build_report.txt`, `data/play_*.txt`, `data/safety_net.txt` |
| 7 | PASS | Image files 15,426,944 bytes. Main clone, second worktree and second Unity copy: every hash unchanged. `git status` shows only writable paths. Evidence 12.9 MB | `hashes.sh before`, `hashes.sh after`; `data/*_hashes_*.txt` |

Also run: 20,502 ground rays, 0 holes; 870,000 rays for wrong-facing or open surfaces, 0 found; 0 overlapping coplanar pairs with a new part; two generator runs give equal images and meshes; `tools/check_setup.ps1 -Role A` 0 failures.

### Puddles

- The lane keeps `URP/Lit`, now in its specular workflow, so the strength of the mirror is set without darkening the ground. Ground under water is 0.42 of the dry brightness, mirror strength 0.30. `Box Projection` stays off. Place, size and flat normals are kept; the waterline is sharper.
- **Cause of the red puddle:** without box projection the mirrored ray starts at the reflection probe, not at the puddle. From the old place, 54 % of the rays for the near puddle hit the maroon door. From a point 0.2 m above the puddle none do.
- The lane therefore has its own probe there, with half of its color removed. Everything else keeps the probe of the second delivery.
- All 16 puddle views (four puddles, both directions, eyes at 0.90 m and 1.65 m): darkest 10 px square 28 of 255, strongest R/G 1.23. The limits used for these two (20 and 1.35) are mine, not the brief's.

### Cost of each shader part

Milliseconds over the old shader, 2 alternating rounds per session. The two columns are from two sessions. The present shader's parts were measured before the last probe correction; the shader itself did not change after that.

| Variant | Second delivery: `lane` / `back` / edge close-up | Now: `lane` / `back` / edge close-up |
| --- | --- | --- |
| Complete | 2.39 / 2.42 / 4.41 | 0.04 / 0.07 / 0.10 |
| Without edges in the DepthNormals pass | 1.51 / 1.53 / 2.74 | -0.04 / 0.01 / 0.01 |
| Without neighbor samples (relief, contact shade) | 0.84 / 0.78 / 1.80 | -0.10 / -0.03 / -0.03 |
| One center sample instead of four | 2.78 / 3.00 / 3.86 | -0.02 / 0.05 / 0.05 |
| Without chips | 1.42 / 1.52 / 1.99 | -0.17 / -0.07 / -0.09 |
| Without fine noise | 0.54 / 0.55 / 1.38 | -0.03 / 0.01 / 0.05 |
| Without any edge work | -0.21 / -0.11 / -0.21 | -0.23 / -0.10 / -0.22 |

Most of the cost was noise computed per sample. It now comes from two small tiling images, the chip points are read once per pixel, and samples that cannot matter are skipped. Differences below about 0.05 ms are measuring noise. All values: `data/shader_parts_second_delivery.txt`, `data/shader_parts_now.txt`.

### What differs

- **From the second delivery:** the four puddles, and the outline of the fallen plaster in small places: 4 to 12 % of the fallen area per wall. All 85 cracks still start at a broken edge: 20 did not move, 50 moved up to 2 cm, 12 up to 5 cm, 3 farther. `data/check_pictures.txt` lists every place that changed; it names only puddles, broken edges and their cracks.
- **From the approved drawing:** the puddles are darker and bluer, and the reflections are harder and partly in the wrong place, because one probe serves the whole lane.
- Going down the lane, puddles 1, 3 and 4 show a pale mint patch with straight borders. It is the calmest result I found, but it is the most noticeable reflection.
- Puddle 2 looks more like damp concrete than water when going down.
- At 0.5 m a few bright dots remain on the shoreline of puddle 1.

### Found and corrected during the work

My first final scene passed criterion 4, but the difference column of the contact sheet showed two metal awnings that had become much lighter, and changed window glass. The moved probe also lit those. The lane now has its own probe, the awnings and glass are back, and all checks were run again. `check_pictures.py` now also lists local changes, because an average over the whole picture hides a small object.

### Checks that did not run, and limits

- **Manual Play Mode (criterion 8): not done.** Flicker in motion was not judged; only still pictures were opened.
- No standalone player build and no other graphics card. The Owner's Unity was open during all time measurements.
- `tools/test_favela_res_families.py` was not run, because no file of `src/favela_res/` changed in this task.
- Most Unity runs with a window crash on exit (code 139) after the test has written `S1TEST_OK`, as in both earlier deliveries. The cause was not examined. The last timing run stopped at a "Fatal Error!" window after its results were written; I ended that process, removed the `Temp` folder it left in this Unity copy, and confirmed that the copy opens and runs again.
- One Unity Editor exception (`UnityEditor.Search`, at startup) appears in the logs and is not counted as a Console error.
- The two new images hold the approved outlines of this corner. Generating them again for more houses would move these edges and cracks.

### Open questions

1. Is the pale mint reflection acceptable, or should the mirror be weaker? Weaker is calmer but looks less like water.
2. The images leave 0.57 MB of the 16 MB limit. Does the limit grow when more houses are added?
3. Proposal for later briefs: besides the average, limit the difference of any single object outside the task.

### Play Mode kontrol listesi (Türkçe)

1. Unity Hub'da **Add > Add project from disk** ile şu klasörü ekle: `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-corner-03\FavelaURPTest`
2. Unity 6000.3.12f1 ile aç. `Assets/Scene1Production/Scene1_Corner_R3.unity` sahnesini aç ve Play'e bas.
3. Tuşlar: `WASD` yürü, fare ile bak, `Shift` koş, `1` çocuk, `2` yetişkin, `3` göz kontrolü, `G` geçidin kapısı, `K` yol çalışması / bitmiş sokak, `R` baştan başla, `Esc` fareyi bırak.
4. Merdiveni çık ve öndeki su birikintisine bak. Kırmızılık gitti mi?
5. Sokağı yukarı yürü, dört birikintiye de bak. Su gibi mi, altındaki beton görünüyor mu? Siyah kalan yer var mı?
6. Aynı yolu aşağı yürü. Birikintilerdeki açık yeşil yansıma rahatsız ediyor mu?
7. `1` ve `2` ile çocuk ve yetişkin boyunda tekrar bak.
8. Turkuaz ve beyaz duvara çok yaklaş. Kırık sıva kenarları ve çatlaklar eskisi kadar net mi?
9. Saçaklar, camlar, duvar renkleri ve zemin ikinci teslimdeki gibi mi?
10. Yürürken suya, kırık kenarlara ve çatlaklara bak. Titreyen bir şey var mı?
11. Evden arsaya ve geri yürü, `K` ile sokağı değiştir, eğik evin yanındaki dar köşeye gir ve çık. Takılıyor musun?
