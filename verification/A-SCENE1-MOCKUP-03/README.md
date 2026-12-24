# A-SCENE1-MOCKUP-03 — Scene 1 grey mockup, revision 4 layout

## Implementation Brief (Approved by Owner 2026-12-24)

- **Task ID:** `A-SCENE1-MOCKUP-03`
- **Developer role:** Developer A. Terminal Claude Code implements, the Claude desktop session directs and reviews, and the Owner judges the result in Play Mode.
- **Branch and workspace:** new worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-mockup-03` on new branch `env/a-scene1-mockup-03`, from the `main` commit named in the kickoff prompt. Run `git status --short --branch` and `git lfs pull` first.
- **Unity copy:** `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-mockup-03\FavelaURPTest`. Make it from the new worktree's Unity project. You may seed `Library/` from `%LOCALAPPDATA%\Temp\favela-stageb-terrain-01\FavelaURPTest\Library`.
- **Relevant skills:** `favela-unity-pipeline`

### Goal

Build the grey, walkable mockup of the Scene 1 layout, revision 4. The lanes stay as they are. The area around the lot changes, and **real walls, gates and curbs stop the player everywhere, never an invisible wall on open ground.** The mockup is disposable and nothing in it becomes a final asset.

### Owner decisions this depends on

1. Scene 1 is the walk of a son about 3 years old and his father, from home to the market and the empty lot beside it. The player controls the son.
2. The Owner walked the second mockup (`A-SCENE1-MOCKUP-02`, revision 3). **The tight lanes and the real closures are accepted. Do not change the lanes.**
3. The houses around the lot looked like a one-storey estate. `S1_F1` becomes three storeys. `S1_F2` and `S1_F3` become one two-storey block, `S1_F23`.
4. The lot is smaller and is **bare earth**. The Owner marked this as an important detail. Nothing about it may look like grass.
5. The green terraces are removed. They looked like rich landscaping.
6. The invisible wall around the lot is removed. The player may walk on all the open ground between the lot and the houses. No wall is built along the old line.
7. The market keeps its place, size, and window facing the lot. The gated passage beside it is still a possible short way back, shut on the way out.
8. Discoverables come later. Only their three reserved spots are marked.

Plan image, with labels in Turkish: [S1_option_A_r4.png](../A-SCENE1-ROUTES-01/maps/S1_option_A_r4.png). Preview of the lot: [S1_lot_r4b_preview.png](../A-SCENE1-ROUTES-01/maps/S1_lot_r4b_preview.png).

### Layout data

[data/mockup_layout.json](data/mockup_layout.json) holds every coordinate, and this brief gives the intent. If they disagree, stop and report it. Changed buildings and closures carry `changed_in_revision_4: true`.

- **Frame:** Blender metres. +X is east, +Y is north and uphill, +Z is up. Unity position = `(-X, Z, -Y)`.
- **Azimuths** run counter-clockwise from +X in the Blender XY plane.

### Starting point: the second mockup

The scripts of `A-SCENE1-MOCKUP-02` already build the scene, the presets, and the tests. They are **uncommitted**, in:

`C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-mockup-02\verification\A-SCENE1-MOCKUP-02\`

Read its report first, then copy the scripts into this task's `scripts/` and adapt them there. Everything the second mockup built stays the same unless this brief changes it, including its hidden objects, cut rails, joints, stairs, projections, and scale figures. The worktrees and Unity copies of both earlier mockups are read-only: do not edit, clean, or delete them. The Owner may have one open, so do not close Unity or copy its `Library/`.

### Task scope

**1. Scene.** Create `Assets/Scene1Mockup/Scene1_Mockup_R3.unity` in the new Unity copy, as a copy of `FavelaCompositionV2IntegratedR10_TerrainB3.unity`. Keep its lighting, sky, fog, and Stage B1 backdrop. All new assets go under `Assets/Scene1Mockup/`.

**2. Houses around the lot**

- `S1_F1`: three storeys, 0.6 m wider to the west so that it touches `CL08_D04`.
- `S1_F23`: one block, two storeys, 2.5 m closer to the lot than the old pair.
- `S1_A4`: two storeys, moved west to x 41.8–46.0. Remove the old joint `S1_Joint_A4_E2`. Close any slit that can be seen from the playable area.
- Doors and windows are flat dark cards as before, on every storey of the walls that face the open ground. The doors stand on the new ground.

**3. Ground**

- Remove both green terraces and their edges.
- Build `open_ground` with its `height_rule`: level at z 3.20 up to y 38.0, then a straight slope to z 3.55 at y 43.6. The old ground must not show through; it does near x 46–48, y 42.7–45.8 today. East of the old lot the ground drops to about z 2.6 today; raise it. Blend into the market floor and the lane with no lip above 0.05 m.
- `lot`: the irregular polygon, flat brown earth, about 38 m². It lies flush with the ground around it, without a curb, line, or fence. No green anywhere on or around it.
- Climbing alley: 10 steps from (42.4, 43.9) up to the landing at z 5.3, seen behind gate `g`.

**4. Closures.** Twelve in total, in `closures`. `a`, `b`, `c`, `d`, and `f` are unchanged. `e` moves with `S1_A4`. New: `g`, `h`, `i`, `j`, `k`, `l`. Same construction as before: solid gates dark metal grey, brick dull brown, thin bars about 0.12 m apart with one plain collider. Each touches something solid at both ends, with at most 0.05 m of gap. The south end of `k` stands on the curb and gets a masonry post. Trim an end that runs into a wall.

**5. Terrace curb.** Extend the existing curb from x 22.0 west to `S1_A1`, from `terrace_curb`. Its top stays at z 2.71, so that the downhill view at the door stays open.

**6. No invisible walls.** The position limit of the earlier mockups may stay only as a safety net. Its edge lies at least 0.5 m outside every real wall, gate, and curb, so preset 1 never touches it. The one exception is the adult preset at the terrace curb: its 0.3 m step may climb the curb, and the safety net may stop it there.

**7. Player presets, keys, and label.** Unchanged: `1` child (default), `2` adult, `3` eye check, `G` passage gate, `R` restart, and the Turkish on-screen label. **The child values are assumptions for the mockups only. They are not agreed with Developer B and set no standard.** Do not edit the existing player or camera scripts.

**8. Camera record, a measurement and not a pass or fail.** As in the second mockup, every 0.5 m of the scripted child walk, both directions. Add one loop around the open ground, 0.5 m from the houses and gates.

**9. Captures.** JPG, 1280 × 720, under 6 MB in total:

- each of the five `view_moments`, with the child camera and from 1.0 m eye height;
- the seven changed closures `e` and `g` to `l`, from the walkable side at 1.0 m eye height;
- the open ground, from its northeast corner toward the market and the lot, with the child camera;
- one top-down image with the route line and the area the player can reach.

### Writable paths

- `verification/A-SCENE1-MOCKUP-03/scripts/**`, `data/**` (new files only), and `captures/**`
- This `README.md`: append the report below the brief. Do not change the brief.
- The new Unity copy named above, which stays outside Git

### Protected inputs

Everything else in the repository, including `unity/**`, `blend/**`, `export/**`, `src/**`, `docs/**`, `data/mockup_layout.json`, and the other `verification/` folders. Also the worktrees and Unity copies of both earlier mockups. Never open the repository's own Unity project for this task. Hash `unity/FavelaURPTest/Assets`, `ProjectSettings`, and `Packages` before and after.

### Non-goals

- No textures, props, plants, signs, cables, water tanks, laundry, interiors, or final architecture
- No discoverables, football, father behavior, shopkeeper, dialogue, or sound
- No new hillside, no Blender work, no new versioned FBX, and no scene inside the repository
- No camera changes, and no layout changes to improve the design. Report problems instead

### Acceptance criteria

| # | Criterion | Check |
| --- | --- | --- |
| 1 | The scene builds and opens in the Unity copy | Batch build exits 0, with 0 compile errors and 0 Console errors in a scripted Play Mode run. Count the known `UnityEditor.Search` startup exception separately |
| 2 | The route still works in both directions | Scripted walk with real controller movement, presets 1 and 2, gate closed: no jump, no reset, never stuck longer than 2 s. 74 m ± 3 m from door to lot |
| 3 | The passage works as a short way back | Same walk through the passage with the gate open. With the gate closed, the player cannot pass |
| 4 | The lanes did not change | Ray test 1.1 m above the ground at all nine `width_stations`, within ± 0.10 m of `wall_to_wall_m`, leaving out the leaf of gate `d` |
| 5 | The open ground is really open | Preset 1 walks to every point in `reach_points` from the route. Each arrives within 0.3 m |
| 6 | **No invisible wall** | Log which object stops the player. Preset 1 pushes outward every 1 m along the whole edge of the reachable area, in lanes, terrace, and open ground: the safety limit stops it **0 times**. Preset 2: 0 times except at the terrace curb |
| 7 | The player cannot get out | The pushes of criterion 6, plus 180 s of random running per preset with the gates shut: 0 escapes, 0 falls |
| 8 | Every closure is closed | Both ends within 0.05 m of a wall at 0.3 m and 1.0 m above the ground; for the south end of `k`, of the curb or its post |
| 9 | The ground is right | At 20 or more points of `open_ground`, within ± 0.03 m of the height rule. Lot, apron, and market floor at z 3.20 ± 0.02 m. No lip above 0.05 m. No old ground above the new |
| 10 | The lot is bare earth and has the right size | Area 38 ± 1 m². No green material is assigned to any `S1_*` object |
| 11 | The hillside still shows | At eye height 1.0 m, the rays in `hill_view_checks` hit no neighborhood object within 60 m. `BKD_*` hits are allowed |
| 12 | Downhill glimpse from the door | From moment 1 at eye height 1.0 m, rays at azimuths 271° to 281° and 5° downward hit no house before y = 0. The pole may be hit |
| 13 | The repository's Unity project is untouched | Hashes identical before and after. `git status` shows only the writable paths |
| 14 | The lot area feels like a favela: house heights, the earth lot and its size, the open ground, the new gates | **Owner only, in Play Mode** |

If a check fails because the plan itself is wrong, keep the plan's values, report the failure with numbers, and do not redesign.

### What the director already measured

On the geometry dump of the second mockup, not in Unity: [check_r4.py](../A-SCENE1-ROUTES-01/scripts/check_r4.py), results in [check_r4_output.txt](../A-SCENE1-ROUTES-01/check_r4_output.txt). A child-size flood fill with all gates shut and no invisible limit covers about 430 m² and finds no way out. All closure ends fit. The two hillside checks are clear. These results do not replace the checks above, because they ignore the new ground, the capsule shape, and real movement.

### Known unknowns

- Ground props now stand inside the area the player can reach, and the kerb `S5C_Edge_D04_Structure` lies in front of `S1_F1`. Report anything that traps or trips the player. Do not remove it on your own.
- Taller houses hide more of the hillside. Compared with the second mockup, its visible part shrinks by about 45% on reaching the lot and 21% from the lot's south side. This is accepted in the plan.
- The roof edge of `CL08_D04` runs about 0.1 m into `S1_F1`. Report visible flicker.
- A small open pocket lies west of stair 2, in front of gate `i`. Its ground is sloped. Report it if the child slides or gets stuck there.

### Open questions, not for the implementer to settle

- Child height, speed, and camera (Developers A and B together), including how the downhill view at the door is shown
- Whether the return is walked and whether it uses the passage
- What the three discoverables are

### Report and stop condition

Append below this brief: the checkpoint fields from `docs/DEVELOPMENT_WORKFLOW.md`, results for criteria 1–13 with commands and numbers, the camera record, every check that did not run, every object hidden or cut beyond the second mockup, and a short **Play Mode checklist in Turkish** for the Owner with the exact folder to add in Unity Hub, the scene to open, and the keys.

**Stop there.** Do not commit, push, open a PR, merge, or delete anything. The Unity copy must stay in place until the Owner has walked it.

---

## Implementation Report (Claude Code, 2026-12-24)

**Result:** the revision 4 mockup is built and walkable. Criteria 1–13 pass in automated checks; criterion 14 is the Owner's. Two results need the director's attention: a slot in the plan that I closed with a filler, and a camera that comes very close in the corners of the open ground (findings 1 and 2).

### Checkpoint

- **Task ID:** `A-SCENE1-MOCKUP-03`
- **Developer role:** Developer A, implementation (terminal Claude Code)
- **Branch and workspace:** `env/a-scene1-mockup-03` in `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-mockup-03`, from `b71edeb187b3c92333e26cb96a7d5107ee83a9df`. Nothing is committed.
- **Modified files:** this README (report appended) and new files in `scripts/`, `data/` and `captures/`
- **Output assets:** `Assets/Scene1Mockup/` in the Unity copy only; scene `Scene1_Mockup_R3.unity`
- **Visual evidence paths:** [captures/](captures/), 19 JPG, 1280 × 720, 1.2 MB
- **Validation results:** table below. Raw output: [geometry_checks.txt](data/geometry_checks.txt), [net_report.txt](data/net_report.txt), [build_report.txt](data/build_report.txt), and `data/play_*.txt`
- **Unperformed checks / known limitations:** sections below
- **Approval requirements:** Owner Play Mode, then Owner approval for any commit or cleanup

### Commands

In Git Bash, from `scripts/`: `sh run_unity.sh build`, `sh run_unity.sh dump`, then `sh all_checks.sh`. The last one computes the reachable floor (`net.py`), then runs Play Mode (`walk,reach,push,random,curb,capture`), `check_geometry.py` and `sight.py`. All results below come from the final scene. Its build, dump and Play Mode runs exited 0 with 0 compile errors.

### Criteria

| # | Result | Numbers |
| --- | --- | --- |
| 1 | **PASS** | Build exit 0, 0 compile errors, 0 Console errors in Play Mode. The known `UnityEditor.Search` startup exception appeared once and is counted separately. |
| 2 | **PASS** | Presets 1 and 2, gate closed, both directions: arrived, no jump, no reset. 73.8–74.1 m. Longest time without progress 0.22 s. Child 74.0 s walking. |
| 3 | **PASS** | Gate open: 45.1–45.9 m, both presets and directions; longest time without progress 0.53 s. Gate closed: both presets are stopped from both sides. |
| 4 | **PASS, 9 of 9** | Largest difference 0.02 m. Table below. |
| 5 | **PASS, 13 of 13** | Each arrival within 0.08 m, which is where the script stops walking. |
| 6 | **PASS** | Preset 1: 296 outward pushes, safety net **0**. Preset 2: 279 pushes, safety net **0**; it was held on top of the terrace curb in 11 pushes, the exception in the brief. Every push ended against a real object; the count per object is in [play_push.txt](data/play_push.txt). |
| 7 | **PASS** | The same pushes plus 180 s of random running per preset: 0 escapes, 0 falls. Also 0 passes in 9 runs (`j` with preset 2: 6) into every closure per preset, and 0 climbs in 756 child runs into the terrace curb. |
| 8 | **PASS, 12 of 12** | Largest gap 0.01 m, at gate `d`. The south end of `k` meets its post, which stands on the curb. |
| 9 | **PASS** | 739 points of the open ground: largest difference 0.002 m. 272 points on lot, apron and market floor: z 3.200. No lip above 0.05 m on 4,933 samples. The new ground is the top surface at all 739 points. |
| 10 | **PASS** | 38.15 m². None of the 13 materials on `S1_*` objects is green. |
| 11 | **PASS** | 0 of 21 rays (moment 4) and 0 of 42 rays (moment 5) hit a neighborhood object. |
| 12 | **PASS for houses** | 18 of 21 rays are clear. The pole blocks 273.5° to 274.5°, which the brief allows. |
| 13 | **PASS** | SHA-256 of all 685 files in `Assets`, `ProjectSettings` and `Packages` is identical before and after. `git status` shows only this task's folder. |
| 14 | **Owner** | Not judged here. |

**Widths, wall to wall, 1.1 m above the ground** (window cards and the leaf of gate `d` left out)

| Station | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Plan | 2.60 | 2.40 | 2.60 | 2.37 | 2.79 | 2.23 | 3.32 | 2.18 | 1.49 |
| Measured | 2.60 | 2.40 | 2.60 | 2.37 | 2.79 | 2.23 | 3.32 | 2.16 | 1.49 |

### Camera record

Preset 1, walking, one sample every 0.5 m. Data: `data/camera_record_*.csv`.

| | Door to lot | Lot to door | Open ground, counterclockwise | Open ground, clockwise |
| --- | --- | --- | --- | --- |
| Samples | 148 | 148 | 118 | 118 |
| Distance, min / mean / max (m) | 1.33 / 2.35 / 2.40 | 0.92 / 2.29 / 2.40 | **0.21** / 1.96 / 2.40 | **0.18** / 1.98 / 2.40 |
| Under 1.2 m | 0% | 2.0% | **16.1%** | **15.3%** |
| `Constrained` true | 0% | 0% | **10.2%** | **8.5%** |

The loop keeps 0.5 m from houses and gates, and is moved out around the yard wall in front of `S1_F1` and the wall of `BLD_Residential_004`. The close samples lie just after its corners: the scripted player turns at once and the wall is then right behind the camera. A real player may see other values.

### Findings for the director

1. **The plan leaves a slot between `S1_E3` and `S5B_C01`, and it is a possible way out.** It is about 0.40 m wide; the child capsule is 0.36 m. In Unity the child pressed several metres into it. A body 1.5 cm slimmer in radius gets outside; the exact radius does not. I closed it with a recessed filler, `S1_Joint_E3_C01`, 0.35 m behind the corner, in the same way as the earlier joints. The plan polygons are unchanged. `check_r4.py` could not see this slot on its 0.15 m grid.
2. **The child camera gets very close in the corners of the open ground** (table above). The lanes are not affected.
3. **The terrace curb is only just high enough.** The rounded capsule climbs about 0.25 m, more than its 0.20 m step. The curb is now 0.275 m above the floor beside it. Any raised floor or step against the curb would let the child over it.
4. **The yard wall `CL08_Quintal_D03_D04_Wall` (1.5 m high) stands in front of `S1_F1`** and partly hides its door; see [moment4_childcam](captures/moment4_childcam.jpg). The pocket behind it is about 0.57 m wide. Both presets can enter it; neither got stuck.
5. **Ground props:** the kerb `S5C_Edge_D04_Structure` (0.07 m lip) and the props at the front door tripped or trapped nobody.
6. **Pocket west of stair 2:** the child walks to it and to gate `i` without sliding or getting stuck.
7. **Roof edge of `CL08_D04` in `S1_F1`:** the flicker check found no overlapping faces there.
8. **The child camera still does not show the downhill glimpse at the door,** and at the south side of the lot it crops the hill ([moment5_childcam](captures/moment5_childcam.jpg)). Both were already so in the second mockup.
9. **Curb line:** the data gives y 14.93 for the centre of the existing curb. It was built at y 14.90. I continued it in line as built.
10. **Slits:** the player can still see some narrow gaps between existing houses, and between `S1_F1` and `CL08_D04`, `S1_A4` and `NEW_E1`, and others. None is a way out. List: last part of [geometry_checks.txt](data/geometry_checks.txt).

### Hidden, cut or added beyond the second mockup

- **Hidden:** nothing new.
- **Removed:** both terraces and their edges, `S1_F2`, `S1_F3`, `S1_Joint_A4_E2`.
- **Added beyond the brief:** `S1_Joint_E3_C01` (finding 1).
- **Terrace curb:** rebuilt as one piece from `S1_A1` to x 37, same line and top. With a seam at x 22 the child slid up over it.
- **Terrace floor strip:** 0.025 m lower, flush with the floor. For this, the old parapet is cut at z 2.425 instead of the 2.45 in the data. The higher strip helped the child over the curb.
- **Openings:** 18 doors and 83 windows. `S1_N1` has none, because no wall run suited the automatic placement. `S1_F6` has none, because it does not face the open ground.
- **Lot:** the brown surface lies 0.006 m above the ground so that it does not flicker.

### The safety net

`S1RouteLimit` now uses a 0.1 m grid made from the built scene: every place the child can stand, grown by 1.0 m. By this construction its edge lies more than 0.5 m outside every wall, gate and curb. It adds no collider. The adult is held at y 14.85, on top of the curb.

The reachable floor comes from a flood fill with all gates shut, and it does not reach the edge of the map for either preset. It covers 402 m² (child) and 369 m² (adult), measured for the body centre.

### Checks that did not run

- **No keyboard or mouse test.** The scripted runs drive the real `PlayableController`, but inject its input and call the preset, gate and reset functions directly. The keys, mouse look and on-screen label have not been seen working.
- Preset 3 was used for captures only. It shares the capsule and speeds of preset 1.
- Random running used one fixed seed per preset. The curb runs were done with preset 1 only.
- No frame rate measurement and no player build. The scene was opened in batch mode, not in a normal Editor window.
- The backs of the new houses, away from the playable area, were not inspected by eye.
- Not every capture was reviewed by eye in its final version. In the top-down image the blue checker of the reachable area covers the lot.

### Open questions

- Should the plan close the slot at `S1_E3` with the filler, or by moving the house?
- Should the yard wall in front of `S1_F1` stay?
- Is the close camera in the corners of the open ground acceptable? (With Developer B.)
- The brief's own open questions are unchanged.

### Play Mode kontrol listesi (Owner)

1. Unity Hub > **Projects > Add > Add project from disk** ile şu klasörü ekle:
   `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-mockup-03\FavelaURPTest`
   Üç maketin adı da `FavelaURPTest`. Doğru olanın yolunda `a-scene1-mockup-03` yazar.
2. Projeyi Unity `6000.3.12f1` ile aç.
3. Şu sahneyi aç: `Assets/Scene1Mockup/Scene1_Mockup_R3.unity`
4. **Play**'e bas ve Game penceresine bir kez tıkla.

| Tuş | İş |
| --- | --- |
| `W A S D`, fare, `Shift` | Yürü, bak, koş |
| `1` / `2` / `3` | Çocuk / yetişkin / 1,0 m göz hizası |
| `G` | Geçit kapısını aç veya kapat |
| `R` | Başa dön |
| `Esc` | Fareyi bırak |

Renkler: kahverengi zemin = toprak arsa, turuncu = market cephesi, camgöbeği = arsaya bakan pencere, sarı daire = keşif yeri, koyu gri = sac kapı, kızıl kahverengi = tuğla duvar, siyah çubuk = parmaklık.

- [ ] Sol üstteki yazı görünüyor; tuşlar ve fare çalışıyor.
- [ ] **Evler:** Arsanın çevresi artık tek katlı site gibi değil, favela gibi mi? 3 katlı ve 2 katlı evlerin boyu doğru mu?
- [ ] **Arsa:** Çıplak toprak gibi duruyor mu? Boyu (38 m²) iyi mi? Yeşil bir şey görüyor musun?
- [ ] **Açık zemin:** Arsayla evler arasında her yere yürü. Seni görünmez bir şey durduruyor mu?
- [ ] **Yeni kapılar:** Yukarı çıkan merdivenin önü, arsanın güneydoğusu, ikinci merdivenin üstü, ev önü terasının ucu ve evin yanındaki dar yol. Doğal duruyorlar mı, yanlarında boşluk var mı?
- [ ] **Teras bordürü:** Çocukla bordüre farklı açılardan koş. Üstünden aşabiliyor musun? (Aşamaman gerekir. Yetişkin üstüne çıkabilir ama öteye geçemez.)
- [ ] **3 katlı evin önündeki eski bahçe duvarı** kapıyı kısmen kapatıyor. Rahatsız ediyor mu?
- [ ] **Kamera:** Açık zeminin köşelerinde kamera çocuğa çok yaklaşıyor. Rahatsız ediyor mu?
- [ ] **Yamaç:** Arsaya varınca ve arsanın güneyinden yamaç hâlâ etkili mi?
- [ ] `G` ile geçidi aç ve eve kısa yoldan dön (yaklaşık 45 m).
- [ ] `2` ile yetişkin olarak da yürü.
- [ ] Console'da kırmızı hata var mı? Açılışta `UnityEditor.Search` hatası çıkabilir; bilinen bir Editor sorunudur.

**Stopped here.** Nothing was committed, pushed or merged. The Unity copy stays in place.
