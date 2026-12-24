# A-SCENE1-MOCKUP-02 — Scene 1 grey mockup, revision 3 layout

## Implementation Brief (Approved by Owner 2026-12-23)

- **Task ID:** `A-SCENE1-MOCKUP-02`
- **Developer role:** Developer A. Terminal Claude Code implements, the Claude desktop session directs and reviews, and the Owner judges the result in Play Mode.
- **Branch and workspace:** new worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-mockup-02` on new branch `env/a-scene1-mockup-02`, from the `main` commit named in the kickoff prompt. Run `git status --short --branch` and `git lfs pull` first.
- **Unity copy:** `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-mockup-02\FavelaURPTest`. Make it from the new worktree's Unity project. You may seed `Library/` from `%LOCALAPPDATA%\Temp\favela-stageb-terrain-01\FavelaURPTest\Library`.
- **Relevant skills:** `favela-unity-pipeline`

### Goal

Build a grey, walkable version of the Scene 1 layout, revision 3, so the Owner can judge whether the neighborhood now feels like a favela: tight lanes, attached houses, and a filled hillside across from the lot. The mockup is disposable and nothing in it becomes a final asset.

### Owner decisions this depends on

1. Scene 1 is the walk of a son about 3 years old and his father, from home to the market and the empty lot beside it. The player controls the son.
2. The Owner walked the first mockup (`A-SCENE1-MOCKUP-01`, revision 2). The general mood is good. The favela feeling is weak, the ground across from the lot is empty, and the red closures had gaps.
3. The Owner approved revision 3: [plan image](../A-SCENE1-ROUTES-01/maps/S1_option_A_r3.png), with labels in Turkish. The route is the same, the lanes are tighter, 14 houses are added, and real gates and walls replace the red markers.
4. The solid wall in front of the home is removed. The market keeps at least 9.7 × 7.77 m and has a window facing the lot.
5. A narrow gated passage beside the market is a possible short way back. It is shut on the way out.
6. Two or three discoverables come later. Only their three reserved spots are marked.
7. Only the route, the passage, and the lot are playable. Everything else is unreachable.

### Layout data

[data/mockup_layout.json](data/mockup_layout.json) holds every coordinate, and this brief gives the intent. If they disagree, stop and report it.

- **Frame:** Blender metres. +X is east, +Y is north and uphill, +Z is up. Unity position = `(-X, Z, -Y)`.
- **Azimuths** run counter-clockwise from +X in the Blender XY plane.

### Starting point: the first mockup

The scripts of `A-SCENE1-MOCKUP-01` already solve the build, the presets, the route limit, and the tests. They are **uncommitted**, in:

`C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-mockup-01\verification\A-SCENE1-MOCKUP-01\`

Read its report first. Copy the scripts you need into this task's `scripts/` and adapt them there. That worktree and its Unity copy are read-only: do not edit, clean, or delete them. The Owner may have that Unity copy open, so do not close Unity or copy its `Library/`.

### Task scope

**1. Scene.** In the new Unity copy, create `Assets/Scene1Mockup/Scene1_Mockup_R2.unity` as a copy of `FavelaCompositionV2IntegratedR10_TerrainB3.unity`. Keep its lighting, sky, fog, and Stage B1 backdrop. All new assets go under `Assets/Scene1Mockup/`.

**2. Grey look.** Use flat URP Lit colors with no textures: existing buildings mid grey, new buildings light grey, stairs near white, ground darker grey, market pale blue with an orange shopfront and a cyan window, lot pale green, low terraces dull green, discoverable spots as flat yellow discs without colliders. **No red blocks.** Solid gates are dark metal grey, brick walls dull brown, and bars near black.

**3. Remove or open** (change copies in the mockup only):

- Hide everything in `hidden_objects` and the `StageB3_Foliage` root. Hide the flat decal cards too, as in the first mockup.
- Remove the home wall and add a curb at most 0.30 m high, as in the first mockup.
- Open a 1.9 m gap in `WALL_District_Retaining_Rails` near (15.6, 49.45).
- Remove rail, stair, or prop pieces that stand inside a new building or on the route. List them in the report.
- Keep the old Mercadinho standing. Its site is left for later.
- Keep the electricity pole near (26.0, 7.9). It suits the downhill view.

**4. Add:**

- **The 24 volumes in `new_buildings`**, as plain extruded blocks with flat roofs. `S1_mkt` is the market. The other 23 are houses. Extend them down into the ground so that no gap shows. Attached houses must touch, with no slit between them and no z-fighting.
- **Flat dark rectangles for doors and windows** on the lane-facing walls of the new houses, for scale only. Door 0.8 × 2.0 m, window 0.9 × 0.9 m with its sill 1.0 m above the lane, repeated on upper floors. No colliders and no recesses. Place them simply; they are not a design.
- **Upper floor projections**, from `upper_floor_projections`: 0.5 m over the lane, from 2.6 m above the lane surface up to the roof of that house.
- **The six closures**, from `closures`. Each must touch a wall at both ends, with at most 0.05 m of gap. Trim an end that runs into a wall. See-through bars are thin vertical bars about 0.12 m apart, with one plain collider for the whole gate. The low brick part of closure `b` is 0.70 m high so that a child can see over it.
- **Three stairs** with real steps, using the riser counts in the data.
- **The climbing alley**: 8 solid steps and a landing at z 5.3 between the houses north of the lot. It is only seen. The house `S1_F6` stands on the landing level.
- **Low terraces** north of the lot, with retaining edges. Nothing between them and the lot may rise above z 4.1.
- **Terrain** on a mesh copy. Fit the walking surface to the route and passage heights. Raise the lot, the apron, and the market floor to one level, z 3.20. No visible gap or lip above 0.05 m on the walking surface.
- Three static 1.80 m grey figures without colliders for scale: one outside the front door, one at the top of stair 2, one in the apron.

**5. Player presets, keys, and label.** Same as the first mockup: `1` child (default), `2` adult, `3` eye check, `G` passage gate, `R` restart, and the Turkish on-screen label. Keep every value unchanged so the Owner can compare the two mockups. **The child values are assumptions for the mockups only. They are not agreed with Developer B and set no standard.** Do not edit the existing player or camera scripts.

**6. Keep the player on the route.** Use the position limit of the first mockup, fitted to the new route. In the lanes the player should be stopped by the walls and not by the invisible limit, except at openings.

**7. Camera record, a measurement and not a pass or fail.** During the scripted child walk, record the camera distance and `HybridCameraV2.Constrained` every 0.5 m. Report the share of the walk with a camera distance under 1.2 m, the share with `Constrained` true, and where they happen. Narrow lanes may squeeze the camera, and the director needs to know.

**8. Captures.** JPG, 1280 × 720, under 6 MB in total:

- each of the five `view_moments`, once with the child camera and once from 1.0 m eye height;
- each of the three `lane_views` with the child camera;
- each of the six closures, from the route at 1.0 m eye height;
- one top-down image with the route line.

### Writable paths

- `verification/A-SCENE1-MOCKUP-02/scripts/**`, `data/**` (new files only), and `captures/**`
- This `README.md`: append the report below the brief. Do not change the brief.
- The new Unity copy named above, which stays outside Git

### Protected inputs

Everything else in the repository, including `unity/**`, `blend/**`, `export/**`, `src/**`, `docs/**`, `data/mockup_layout.json`, `verification/A-SCENE1-ROUTES-01/**`, and `verification/A-SCENE1-MOCKUP-01/**`. Also the first mockup's worktree and Unity copy. Never open the repository's own Unity project for this task. Hash `unity/FavelaURPTest/Assets`, `ProjectSettings`, and `Packages` before and after.

### Non-goals

- No textures, props, plants, signs, cables, water tanks, laundry, interiors, or final architecture
- No discoverables, football, father behavior, shopkeeper, dialogue, or sound
- No new hillside. The B1 backdrop stays as it is
- No Blender work, no new versioned FBX, and no scene inside the repository
- No camera changes, and no layout changes to improve the design. Report problems instead

### Acceptance criteria

| # | Criterion | Check |
| --- | --- | --- |
| 1 | The scene builds and opens in the Unity copy | Batch build exits 0, with 0 compile errors and 0 Console errors in a scripted Play Mode run. Count the known `UnityEditor.Search` startup exception separately |
| 2 | The route is walkable in both directions | Scripted walk with real controller movement, presets 1 and 2, gate closed: door to lot and back, no jump, no reset, never stuck longer than 2 s |
| 3 | The passage works as a short way back | Same walk through the passage with the gate open. With the gate closed, the player cannot pass |
| 4 | Length is right | Walked distance from door to lot corner is 74 m ± 3 m. Record the time for preset 1 |
| 5 | Widths match the plan | Ray test 1.1 m above the ground at all nine `width_stations`, within ± 0.10 m of `wall_to_wall_m` |
| 6 | Stairs match the plan | Riser counts 7, 11, 10. Each riser is 0.15–0.17 m |
| 7 | The lot, apron, and market floor are level | z 3.20 ± 0.02 m at 12 or more points |
| 8 | Downhill glimpse from the door | From moment 1 at eye height 1.0 m, rays at azimuths 271° to 281° and 5° downward hit no house before y = 0. The pole may be hit |
| 9 | Hillside above the near houses | At eye height 1.0 m, rays 14.5° upward hit no neighborhood object within 60 m: from moment 4 at azimuths 25° to 48°, and from moment 5 at azimuths 30° to 80°. `BKD_*` backdrop hits are allowed; list them |
| 10 | Every closure is closed | Both ends within 0.05 m of a wall at 0.3 m and 1.0 m above the ground |
| 11 | The player cannot escape | Push outward every 1 m on both sides of the route and passage and around the apron and lot. 0 escapes, 0 falls |
| 12 | The repository's Unity project is untouched | Hashes identical before and after. `git status` shows only the writable paths |
| 13 | It feels like a favela: tightness, stacked houses, the filled ground across from the lot, the gates and walls | **Owner only, in Play Mode** |

If a check fails because the plan itself is wrong, keep the plan's values, report the failure with numbers, and do not redesign.

### Known unknowns

- The plan was measured on the R7 mesh, not in Unity. Upper floor projections were not part of that measurement and may push the camera.
- `S1_A1` stood close to stair 1 in the first mockup, 0.69 m from the walking line. Report the clear width again.
- `S1_C3`, `S1_D1`, and `S1_E3` overlap the edges of existing houses by about 1 m² each, so that the houses attach. Report any visible flicker.
- The kerb `S5C_Edge_D04_Structure` runs close to the route near (24.7, 39.5). Report it if it trips the player.

### Open questions, not for the implementer to settle

- Child height, speed, and camera (Developers A and B together)
- Whether the return is walked and whether it uses the passage
- What the three discoverables are

### Report and stop condition

Append below this brief: the checkpoint fields from `docs/DEVELOPMENT_WORKFLOW.md`, results for criteria 1–12 with commands and numbers, the camera record, every check that did not run, every object hidden or cut beyond the list, and a short **Play Mode checklist in Turkish** for the Owner with the exact folder to add in Unity Hub, the scene to open, and the keys.

**Stop there.** Do not commit, push, open a PR, merge, or delete anything. The Unity copy must stay in place until the Owner has walked it.

---

## Implementation Report (Claude Code, 2026-12-23)

**Result:** the revision 3 mockup is built and walkable. Criteria 1–7 and 9–12 pass. **Criterion 8 passes for the houses; the electricity pole blocks 3 of 21 rays, which the brief allows.** Criterion 13 is the Owner's.

### Checkpoint

- **Task ID:** `A-SCENE1-MOCKUP-02`
- **Developer role:** Developer A, implementation (terminal Claude Code)
- **Branch and workspace:** `env/a-scene1-mockup-02` in `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-mockup-02`, from `37802b4b027162a8135b43708205a4382d7fbcf9`. Nothing is committed.
- **Modified files:** this README (report appended) and new files in `scripts/`, `data/` and `captures/`
- **Output assets:** `Assets/Scene1Mockup/` in the Unity copy only; scene `Scene1_Mockup_R2.unity`
- **Visual evidence paths:** [captures/](captures/), 20 JPG, 1280 × 720, 1.2 MB
- **Validation results:** table below; raw output in [geometry_checks.txt](data/geometry_checks.txt), [play_walk.txt](data/play_walk.txt), [play_push.txt](data/play_push.txt), [play_capture.txt](data/play_capture.txt) and [build_report.txt](data/build_report.txt)
- **Unperformed checks / known limitations:** sections below
- **Approval requirements:** Owner Play Mode, then Owner approval for any commit or cleanup

### Commands

In Git Bash, from `scripts/`: `sh run_unity.sh build`, `sh run_unity.sh dump`, then `sh run_unity.sh play walk`, `play capture` and `play push`. Then Blender's Python: `check_geometry.py -- <copy>/../work/mockup <part>`, with the parts `plan views closures lips clear flicker slits`. All results below come from the final scene. Every final Unity run exited 0 with 0 compile errors.

### Criteria

| # | Result | Numbers |
| --- | --- | --- |
| 1 | **PASS** | Build exit 0, 0 compile errors, 0 Console errors from the scene in three Play Mode runs. The known `UnityEditor.Search` startup exception appeared once per run and is counted separately. |
| 2 | **PASS** | Presets 1 and 2, gate closed, both directions: arrived, no jump, no reset. Longest time without progress 0.22 s. |
| 3 | **PASS** | Gate open: 45.1–45.2 m (child) and 45.3–45.9 m (adult), both directions; longest time without progress 0.53 s. Gate closed: both presets are stopped from both sides. |
| 4 | **PASS** | 74.0 m walked. Preset 1 takes **74.0 s** walking and 46.4 s running. Preset 2 takes 46.4 s walking. |
| 5 | **PASS, 9 of 9** | Largest difference 0.02 m. Table below. |
| 6 | **PASS** | 7, 11 and 10 risers. Measured 0.154–0.163, 0.163–0.168 and 0.155–0.159 m. |
| 7 | **PASS** | 27 points on the lot, apron and market floor, all z 3.200. |
| 8 | **PASS for houses** | 18 of 21 rays are clear. `UTIL_District_Poles` near (26.0, 7.9) blocks 273.5° to 274.5°. No house is hit. |
| 9 | **PASS** | 0 of 24 rays (moment 4) and 0 of 51 rays (moment 5) hit a neighborhood object. Allowed hits on `BKD_Favela_NE_Near`: 17 rays at 47–57 m, and 27 rays at 39–58 m. |
| 10 | **PASS, 6 of 6** | Largest gap 0.01 m, at the passage gate. |
| 11 | **PASS** | 242 outward pushes per preset at run speed, plus 120 s of random running each: 0 escapes, 0 falls. 9 runs per preset into each of gates `a`, `b` and `c`: none passed. `e` and `f` end 3.5 m and 7.5 m outside the playable area, so the player cannot reach them. |
| 12 | **PASS** | SHA-256 of all 685 files in `Assets`, `ProjectSettings` and `Packages` is identical before and after. `git status` shows only this task's folder. |
| 13 | **Owner** | Not judged here. |

**Widths, wall to wall, 1.1 m above the ground**

| Station | Plan | Measured |
| --- | --- | --- |
| 1 (18.10, 17.63) | 2.60 | 2.60 |
| 2 (15.68, 20.70) | 2.40 | 2.40 |
| 3 (15.40, 28.40) | 2.60 | 2.60 |
| 4 (10.40, 42.80) | 2.37 | 2.37 |
| 5 (14.50, 49.44) | 2.79 | 2.79 |
| 6 (23.90, 45.20) | 2.23 | 2.23 |
| 7 (24.50, 40.80) | 3.32 | 3.32 |
| 8 (29.30, 37.68) | 2.18 | 2.16 |
| 9 (17.60, 35.65) | 1.49 | 1.49 |

The window cards and the leaf of gate `d` are left out, because they are not walls. The ray at station 9 crosses the closed leaf; with it, the reading is 1.26 m.

### Camera record

Preset 1, walking, one sample every 0.5 m, 148 samples per direction. Full data: [door to lot](data/camera_record_child_door_to_lot.csv), [lot to door](data/camera_record_child_lot_to_door.csv).

| | Door to lot | Lot to door |
| --- | --- | --- |
| Camera distance, min / mean / max | 1.33 / 2.35 / 2.40 m | 0.92 / 2.29 / 2.40 m |
| Distance under 1.2 m | **0%** | **2.0%** (3 samples) |
| `Constrained` true | **0%** | **0%** |

The three close samples are single points at sharp turns on the way back: (25.0, 38.2) 1.18 m, (10.8, 49.1) 0.92 m, and (21.6, 16.5) 1.12 m. The scripted player turns instantly at each corner, so a real player may see different values there. The walk stays on the middle line with the default pitch; standing against a wall or looking around was not recorded.

### Findings for the director

1. **The child camera still does not show the downhill glimpse at the front door.** It rises to about 2.3 m above the ground and looks down at the terrace, as in the first mockup. Compare [childcam](captures/moment1_childcam.jpg) with [eye1m](captures/moment1_eye1m.jpg). At the south side of the lot it also crops the hill ([childcam](captures/moment5_childcam.jpg)).
2. **The projection on `S1_C1` barely projects at its south end.** The house wall there already reaches x 23.3, past the projection's edge at x 23.2. It shows only north of about y 41.8 and reaches the full 0.5 m from y 43.5.
3. **The plan leaves slits of 2–30 cm between some attached houses.** Nine recessed fillers (`S1_Joint_*`) close the ones that could be seen from the playable area. The plan polygons are unchanged. Slits behind the houses remain, for example `S1_mkt` to the roof edge of `BLD_Residential_003` (5 cm) and `S1_D1` to `S5A_B02` (up to 17 cm).
4. **Open side at the top of stair 2.** West of the stair, between `S1_E1` and `S5B_C02`, the plan has no wall or closure. The invisible limit stops the player there.
5. **`S1_A1` and stair 1:** clear width from the walking line to the house is now 0.81 m at the tightest point, against 0.69 m in the first mockup. The stair half width is 0.95 m, so the house still covers a corner of the lower steps. Both presets pass.
6. **Stair 2 is narrower than its lane.** Sloped ground fills 0.3 m on one side and up to 0.9 m on the other. The player can walk on it.
7. **`S1_C3`, `S1_D1`, `S1_E3`:** the flicker check found no visible overlapping faces between them and the existing houses.
8. **`S5C_Edge_D04_Structure`:** a 0.07 m lip, 0.9 m off the walking line. It did not trip either preset.
9. The street props beside the front door still stand 0.6 m from the walking line. They do not block it and were left in place.

### Hidden, cut or added beyond the lists

- **Hidden:** `ALLEY_Decals_001`, `ALLEY_Decals_002`, `BLD_Residential_001_Decals` to `_004_Decals`, and the old `ControlsHud`.
- **Rails:** pieces inside `S1_C2`, `S1_C3`, `S1_E1`, `S1_E2`, `S1_E4`, `S1_F4` and `S1_F5`, plus the 1.9 m gap at stair 3.
- **Stairs:** the old flight under stair 2, and the pieces of `STAIR_District_Platforms` inside `S1_C2`.
- **Pole and cables:** the part of one `UTIL_District_Poles` pole inside `S1_D0`, and the parts of `CABLE_W1_Service` and `CABLE_W2_Service` inside `S1_D1`. The upper end of the pole now stands on the roof of `S1_D0`.
- **Doors:** the player's door list is empty, so `E` does nothing and the house stays shut.
- **Closure `c`** was trimmed by 0.10 m and 0.27 m where the plan line ran into the walls.
- **Projections:** the underside is 2.60 m above the highest lane point below it, so it is up to 2.91 m where the lane is lower. Their roofs sit 5 mm under the house roof to prevent flicker.
- **Openings:** 18 doors and 69 windows. `S1_N1`, `S1_F5` and `S1_F6` have none, because no wall run suited the automatic placement. `S1_E4` and `S1_E5` have windows only.
- **Climbing alley:** the 0.10 m strips between its steps and the houses are filled.
- **Ground:** 0.008 m largest difference from the plan heights off the stairs. No ground lip above 0.05 m within 0.6 m of the line.

### How the player is kept on the route

`S1RouteLimit` works as in the first mockup and adds no collider. In the lanes it reaches past the walls, so the walls stop the player. Of the 242 pushes with preset 1, walls stopped 189 and the limit stopped 53. The limit acts at the home terrace and stair 1, at the open side of stair 2, and around the lot. With preset 2 it also acts once near (10.2, 47), at the gap between `S5B_C01` and `S1_C2`. The player can walk up to gates `a`, `b` and `c`.

### Checks that did not run

- **No keyboard or mouse test.** The scripted runs drive the real `PlayableController`, but inject its input and call the preset, gate and reset functions directly. The keys, mouse look and on-screen label have not been seen working.
- Preset 3 was used for captures only; it was not walked. It shares the capsule and speeds of preset 1.
- No frame rate measurement and no player build.
- The scene was opened in batch mode, not in a normal Editor window.
- The backs of the new houses, away from the playable area, were not inspected by eye.

### Open questions

- Should something real close the open side at the top of stair 2?
- Should the projection on `S1_C1` move or become deeper?
- How should the downhill view at the door be shown to a third-person player? (With Developer B; still open from the first mockup.)
- The brief's open questions on child values, the return and the discoverables are unchanged.

### Play Mode kontrol listesi (Owner)

1. Unity Hub > **Projects > Add > Add project from disk** ile şu klasörü ekle:
   `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-mockup-02\FavelaURPTest`
   İlk maketin adı da `FavelaURPTest`. Doğru olanın yolunda `a-scene1-mockup-02` yazar.
2. Projeyi Unity `6000.3.12f1` ile aç.
3. Şu sahneyi aç: `Assets/Scene1Mockup/Scene1_Mockup_R2.unity`
4. **Play**'e bas ve Game penceresine bir kez tıkla.

| Tuş | İş |
| --- | --- |
| `W A S D`, fare, `Shift` | Yürü, bak, koş |
| `1` / `2` / `3` | Çocuk / yetişkin / 1,0 m göz hizası |
| `G` | Geçit kapısını aç veya kapat |
| `R` | Başa dön |
| `Esc` | Fareyi bırak |

Renkler: turuncu = market cephesi, camgöbeği = arsaya bakan pencere, yeşil = arsa, sarı daire = keşif yeri, koyu gri = sac kapı, kahverengi = tuğla duvar, siyah çubuk = parmaklık.

- [ ] Sol üstteki yazı görünüyor; tuşlar ve fare çalışıyor.
- [ ] **Favela hissi:** Kapıdan arsaya çocukla yürü (yaklaşık 74 saniye). Sokaklar yeterince dar mı, evler üst üste ve bitişik duruyor mu?
- [ ] **Çıkmalar:** Sokağa taşan üst katlar sıkışıklık hissini artırıyor mu?
- [ ] **Kapılar ve duvarlar:** Sac kapı, parmaklıklar ve tuğla duvar doğal duruyor mu? Yanlarında boşluk görüyor musun?
- [ ] **Arsanın karşısı:** Yeni evler, alçak setler ve yukarı çıkan merdivenle dolu görünüyor mu? Yamaç arkada hâlâ etkili mi?
- [ ] **Kamera:** Dar sokaklarda kamera rahatsız edici biçimde yaklaşıyor mu? Köşelerde ve duvar dibinde de dene.
- [ ] **Merdiven 2'nin üstü:** Solda, iki evin arasında açık bir yer var; seni görünmez sınır durdurur. Rahatsız ediyor mu?
- [ ] `G` ile geçidi aç ve eve kısa yoldan dön (yaklaşık 45 m).
- [ ] `2` ile yetişkin olarak da yürü. Sokaklar fazla mı dar?
- [ ] Console'da kırmızı hata var mı? Açılışta `UnityEditor.Search` hatası çıkabilir; bilinen bir Editor sorunudur.

**Stopped here.** Nothing was committed, pushed or merged. The Unity copy stays in place.
