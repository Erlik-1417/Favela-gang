# A-STAGEB-ATMOS-01 — Stage B1: Rio Late-Afternoon Atmosphere, URP SSAO, Lighting & 360° Distant Backdrop

## Implementation Brief (Approved by Owner 2026-12-13)

- **Task ID:** `A-STAGEB-ATMOS-01`
- **Developer role:** Developer A (Claude Opus implements; Codex A reviews independently; Owner approves in Unity Play Mode)
- **Branch and workspace:**
  - Create a new worktree **`C:\Users\erlik\Desktop\archer\Favela-gang-a-stageb-atmos-01`** on a new branch **`env/a-stageb-atmos-01`** from `main` (confirm `git status --short --branch` and `git lfs pull` before starting).
  - Run all Unity batchmode imports, builds, captures, and tests **ONLY in a disposable Unity copy outside the repo** (e.g. `%LOCALAPPDATA%\Temp\favela-stageb-atmos-01`, optionally seeding `Library/` from `%LOCALAPPDATA%\Temp\favela-stagea-b3-01` if present).
- **Relevant skills:** `favela-environment-build`, `favela-unity-pipeline`

### Task scope

Transform the approved Stage A final scene (`FavelaCompositionV2IntegratedR7_StageAFinal.unity`) into a new versioned Unity scene **`FavelaCompositionV2IntegratedR8_AtmosB1.unity`** with authentic **16:00–16:30 Rio de Janeiro late-afternoon golden-hour atmosphere**, URP **Screen Space Ambient Occlusion (SSAO)**, soft shadows, stylized ACES post-processing, procedural skybox + warm coastal haze, and a **360° low-poly distant hillside & favela silhouette backdrop** surrounding the 60 × 60 m neighborhood — **without modifying any Stage A playable geometry, colliders, existing materials, or protected scenes**.

1. **Versioned URP Renderer with SSAO + Shadow Quality (non-breaking for R1–R7):**
   - Create a NEW versioned URP renderer asset `unity/FavelaURPTest/Assets/Favela/Settings/FavelaURP_Renderer_StageB1.asset` cloned from `FavelaURP_Renderer.asset` with **ScreenSpaceAmbientOcclusion (SSAO)** enabled and tuned for architectural contact grounding (corners, stairs, curbs, balcony undersides, alley bases, Mercadinho interior) with zero dark halo/blotch artifacts.
   - Register `FavelaURP_Renderer_StageB1.asset` at **index 1** in `m_RendererDataList` of `unity/FavelaURPTest/Assets/Favela/Settings/FavelaURP.asset` (keep index 0 = unchanged `FavelaURP_Renderer.asset` so all protected R1–R7 scenes continue using their original renderer by default). On `FavelaURP.asset`, enable soft shadows (`m_SoftShadowsSupported: 1`, `m_SoftShadowQuality: 2`), extend `m_ShadowDistance` to `110`, enable `m_RequireDepthTexture: 1` (for SSAO depth/normals), and verify clean shadow bias (no peter-panning or shadow acne).
   - In `FavelaCompositionV2IntegratedR8_AtmosB1.unity`, set `Main Camera`'s `UniversalAdditionalCameraData.m_RendererIndex = 1`.

2. **16:00–16:30 Rio Late-Afternoon Golden-Hour Lighting, Procedural Skybox & Haze:**
   - Create a NEW procedural skybox material `unity/FavelaURPTest/Assets/Favela/Materials/StageB1/M_Sky_RioLateAfternoon.mat` (`Skybox/Procedural`): warm golden-peach horizon, deep tropical coastal azure zenith, soft sun disk, aligned to `SUN_Warm`.
   - Tune `SUN_Warm` in `R8_AtmosB1` for **16:00–16:30 late afternoon**: low raking elevation (~22°–26° above horizon), azimuth casting rich diagonal golden sunlight across facades, stairs, balconies, and alleys with readable cool shadows (warm golden tint ~4300–4800 K, balanced intensity so off-white walls do not clip to pure white).
   - Tune `RenderSettings` in `R8_AtmosB1`: assign `M_Sky_RioLateAfternoon.mat` as `m_SkyboxMaterial`; set `AmbientMode = Trilight` (cool sky blue overhead, warm dusty ochre/peach equator, terracotta/earth ground bounce so shaded alleys remain readable); tune subtle warm coastal atmospheric fog so the 60 × 60 m playable block stays crisp while distant hills/silhouettes blend naturally into warm haze.
   - **Interior readability:** Verify both Player Home V10.1 rooms/stairwell and Mercadinho interior remain comfortably readable and playable (never crushed black). Add subtle, realistic, non-shadow-casting warm interior bounce fill lights *only* if needed and tuned to avoid specular hotspots or light leaks.

3. **Versioned Post-Processing Profile:**
   - Create a NEW volume profile `unity/FavelaURPTest/Assets/Favela/Settings/FavelaPostFX_StageB1.asset` (do NOT modify `FavelaPostFX.asset`) and assign it to `PostFX_Global` in `R8_AtmosB1`.
   - Configure **ACES Tonemapping**, restrained **ColorAdjustments** (stylized realism per `docs/ART_DIRECTION.md` — warm late-afternoon richness without orange oversaturation), subtle **SplitToning** (cool slate-blue shadows / warm golden highlights), restrained **Bloom** (high threshold `≥ 1.05`, low intensity `≤ 0.15`), and very light **Vignette** (`≤ 0.18`).

4. **360° Stylized Distant Hillside & Favela Silhouette Backdrop (Visual-Only, 0 Colliders):**
   - Author a clean, reproducible Blender backdrop generator script + versioned `.blend` (`blend/active/favela_stageb1_backdrop_r1.blend`, LFS) and export `export/favela_stageb1_backdrop_r1.fbx` (LFS) + `.json`, imported into `unity/FavelaURPTest/Assets/Favela/Models/StageB1Backdrop/`.
   - Instantiate as a visual-only root `StageB1_Backdrop` in `R8_AtmosB1` with **0 colliders** (disable/strip all MeshColliders and BoxColliders on the backdrop).
   - **Strict geometric boundary:** Every vertex of the backdrop must stay strictly **outside** the playable 60 × 60 m neighborhood footprint (while seamlessly tucking/overlapping slightly *below* the outer terrain rim so zero sky gaps appear at street/alley/retaining-wall edges, and zero backdrop triangles enter the playable 60 × 60 m interior or cause z-fighting with R7 terrain/curbs).
   - **Art direction (`docs/ART_DIRECTION.md`):**
     - **North / NE / NW (uphill):** Layered Rio hillside (`morros`) rising continuously behind the neighborhood, populated with stepped, stylized low-poly distant favela clusters (muted weathered terracotta, brick, faded plaster, concrete lajes, dark window bands, small rooftop water-tank silhouettes) so looking uphill from Plaza, Rua do Alto, and alleys reads as a vast lived-in hillside favela. Keep the immediate uphill NE cluster cleanly grouped/named so future 150 × 150 m expansion / hero landmark work can swap it out.
     - **East & West flanks:** Continuing hillside shoulders and terraced favela silhouettes closing off street-end voids naturally.
     - **South (downhill beyond Rua Principal):** Descending lower-slope roofs stepping downward toward a distant coastal bay / Rio *morro* horizon ridge in warm afternoon haze, creating an evocative elevated hillside vista from Rua Principal and upper balconies.
     - **Budget & palette:** Target ≤ 25,000 triangles total for the 360° backdrop; use dedicated muted, slightly desaturated materials under `unity/FavelaURPTest/Assets/Favela/Materials/StageB1/` so atmospheric perspective separates background from the playable foreground.

### Writable paths

- `blend/active/favela_stageb1_backdrop_r1.blend` (new, LFS)
- `export/favela_stageb1_backdrop_r1.fbx` (new, LFS) and `.json`
- `unity/FavelaURPTest/Assets/Favela/Models/StageB1Backdrop/**` (+ `.meta`)
- `unity/FavelaURPTest/Assets/Favela/Materials/StageB1/**` (+ `.meta`)
- `unity/FavelaURPTest/Assets/Favela/Settings/FavelaURP_Renderer_StageB1.asset` (+ `.meta`)
- `unity/FavelaURPTest/Assets/Favela/Settings/FavelaPostFX_StageB1.asset` (+ `.meta`)
- `unity/FavelaURPTest/Assets/Favela/Settings/FavelaURP.asset` (ONLY registering index-1 renderer + soft shadows / shadow distance / depth texture)
- `unity/FavelaURPTest/Assets/Favela/Scenes/FavelaCompositionV2IntegratedR8_AtmosB1.unity` (+ `.meta`)
- `verification/A-STAGEB-ATMOS-01/**` (append report to this `README.md`, keep brief at top; scripts, JSON reports, and lean `< 6 MB` before/after captures)

### Protected inputs (DO NOT modify)

- `blend/active/favela_neighborhood_composition_v2_integrated_r7_stagea_final.blend` and all `blend/approved/**`
- All existing exports (`export/*r1..r7*`) and existing Unity model folders (`CompositionV2IntegratedR1..R7StageAFinal`)
- All existing Unity scenes (`R1..R7_StageAFinal`, `Sandbox_*`, `FavelaHomeV10Playable`, `FavelaCompositionV2PlayableR1`)
- `unity/FavelaURPTest/Assets/Favela/Settings/FavelaURP_Renderer.asset` and `FavelaPostFX.asset`
- All existing materials under `Assets/Favela/Materials/` and `Assets/Favela/Materials/CompositionV2R1/` (reserved for Stage B2)
- All gameplay/camera/door scripts (`HybridCameraV2.cs`, `DoorLeaf`, route self-test scripts) and `PlayerMannequin_180cm.prefab`
- `ProjectSettings/**` and `Packages/**` (revert any Editor line-ending auto-touch such as `ShaderGraphSettings.asset`)

### Explicit non-goals

- Do NOT retexture `NEW_*`, `BO_*`, or `M_*` materials (Stage B2).
- Do NOT rebuild playable roads/terrain meshes or add foreground foliage (Stage B3) or foreground street/roof props/cables (Stage B4).
- Do NOT bake heavy lightmaps that bloat Git or break dynamic shadows; keep clean realtime URP golden-hour lighting + SSAO.

### Acceptance criteria

1. **Blender backdrop precheck (deterministic):**
   - Backdrop triangle count ≤ 25,000; 0 vertices intruding into the playable 60 × 60 m interior volume; 0 z-fighting / coplanar overlap against R7 outer terrain rim; seamless perimeter skirt coverage (no sky cracks at street/alley ends).
   - Protected R7 `.blend` hash unchanged.
2. **Unity automated validation (in disposable copy ONLY):**
   - Clean build of `FavelaCompositionV2IntegratedR8_AtmosB1.unity` with 0 compile errors and 0 runtime Console errors.
   - Parity check (`StageB1Verify`) against `FavelaCompositionV2IntegratedR7_StageAFinal.unity`: all R7 playable objects, transforms, meshes, materials, colliders, 3 `DoorLeaf`s, spawn, `CharacterController`, `HybridCameraV2`, and `PlayerMannequin_180cm` preserved identically; `StageB1_Backdrop` has **0 colliders**; `Main Camera` uses `m_RendererIndex == 1` (`FavelaURP_Renderer_StageB1` with active `ScreenSpaceAmbientOcclusion`); `M_Sky_RioLateAfternoon` and `FavelaPostFX_StageB1` assigned.
   - Existing **39/39 route self-test** PASS on `FavelaCompositionV2IntegratedR8_AtmosB1.unity`.
   - Record basic performance metrics (backdrop triangles, renderer pass count / batchmode frame timing note).
3. **Matched Before/After Visual Evidence (`R7_StageAFinal` vs `R8_AtmosB1` at identical camera poses, `< 6 MB` total):**
   - `C01_rua_principal_wide` (Rua Principal golden light, SSAO curbs, sky & flank/downhill horizon)
   - `C02_plaza_uphill_vista` (Plaza looking uphill — hillside/favela silhouette backdrop replacing empty sky)
   - `C03_alley_ssao_detail` (tight alley/stair — SSAO grounding + readable cool bounce shadow)
   - `C04_f02_rua_s6_balcony` (matched to `P09` — shadows, balcony SSAO, late-afternoon warmth)
   - `C05_mercadinho_interior` (Mercadinho interior readability)
   - `C06_home_v10_interior` (Player Home V10.1 interior readability)
   - `C07_south_downhill_vista` (downhill view south from Rua Principal / elevated terrace toward distant bay & *morros*)
   - `C08_aerial_360_context` (elevated overview showing the 60 × 60 m block seated naturally in the 360° backdrop)
   - Save matched `R7` vs `R8` side-by-side contact sheets or clearly paired JPEGs so Codex A and the Owner can judge the exact visual jump.
4. **Owner Play Mode Checklist:** Append a short manual keyboard-and-mouse checklist for `FavelaCompositionV2IntegratedR8_AtmosB1.unity` (golden-hour mood, SSAO artifact check, horizon seam check, interior readability, FPS/smoothness).

### Approval requirements

- **STOP** after Blender/Unity validation, matched before/after captures, and appending the delivery report + PR checkpoint fields to this file.
- Do **NOT** commit, push, open a PR, merge into `main`, or delete any worktrees without explicit Owner approval.

---

## Delivery Report — Claude A implementation (2026-12-13)

Status: **implemented and validated in a disposable Unity copy; awaiting Codex A review and Owner Play Mode approval.** Nothing committed, pushed or merged.

### What was built

| Area | Result |
| --- | --- |
| **Scene** | `FavelaCompositionV2IntegratedR8_AtmosB1.unity` (GUID `f4b9446753ec0ed47980c6343477929b`) = byte copy of R7 (opened read-only, never saved) + only these changes: `Main Camera` renderer index `1` and far clip `200 → 1200` m; `SUN_Warm` rotation / colour / intensity / shadow strength; RenderSettings sky / ambient / fog; `PostFX_Global` profile; new root `StageB1_Backdrop`. |
| **Renderer + SSAO** | `Settings/FavelaURP_Renderer_StageB1.asset` (clone of `FavelaURP_Renderer`) + `ScreenSpaceAmbientOcclusion`: Blue Noise, Depth Normals, normals Medium, intensity 0.8, direct lighting 0.12, radius 0.22 m, samples Medium, blur High, falloff 70 m (no AO on the distant backdrop), full resolution. |
| **Pipeline** (`FavelaURP.asset`) | Exactly 4 YAML lines changed: renderer `[1]` = StageB1 (index 0 + `m_DefaultRendererIndex: 0` unchanged), `m_RequireDepthTexture 1`, `m_ShadowDistance 110`, `m_SoftShadowsSupported 1` (`m_SoftShadowQuality` already 2). |
| **Sun (16:00–16:30)** | Elevation **24°**, azimuth **243°** (WSW, clockwise from Blender +Y = uphill), **4500 K** × filter (1.0, 0.955, 0.90), intensity 1.75, soft shadows, strength 0.82 (cool, readable shade). Bias unchanged. |
| **Sky / ambient / haze** | `Materials/StageB1/M_Sky_RioLateAfternoon.mat` (`Skybox/Procedural`, HQ sun disk 0.045, atmosphere 1.6, sky tint (0.40, 0.55, 0.72), ground (0.52, 0.44, 0.37), exposure 1.12). Trilight ambient: sky (0.50, 0.59, 0.72), equator (0.70, 0.60, 0.50), ground (0.46, 0.37, 0.30). Exponential fog 0.0017, colour (0.78, 0.74, 0.68): the 60 × 60 m block stays crisp (~95 % at 30 m), backdrop fades into haze at 300–900 m. Default reflections = skybox (no bake). |
| **PostFX** | `Settings/FavelaPostFX_StageB1.asset`: ACES; ColorAdjustments (exposure +0.22, contrast 8, saturation 4, filter (1, 0.975, 0.94)); SplitToning (shadows slate-blue, highlights golden, balance −12); WhiteBalance +4; Bloom (threshold 1.1, intensity 0.12, scatter 0.6); Vignette 0.16. `FavelaPostFX.asset` untouched. |
| **Interior fill lights** | **None added.** After the ambient lift, the Mercadinho (C05) and Home V10.1 (C06) read clearly with no crushed blacks (≤ 0.9 % of pixels ≤ 6/255), so no extra lights were needed. Owner to confirm in Play Mode. |
| **360° backdrop** | Generator `scripts/gen_stageb1_backdrop.py` (seed 1608, factory-startup, never opens R7; reads R7 rim heights from `data/probe_r7_site.json`) → `blend/active/favela_stageb1_backdrop_r1.blend` + `export/favela_stageb1_backdrop_r1.{fbx,json}` → `Models/StageB1Backdrop/`. **19,586 triangles**, 8 objects: `BKD_Hills_Ring` 6,720 (morros N, shoulders E/W, descent S; inward skirt curtain), `BKD_Favela_NE_Near` 1,018 (swappable near-uphill cluster: azimuth 20–75°, d < 95 m), `BKD_Favela_North` 3,854, `BKD_Favela_East` 2,922, `BKD_Favela_West` 3,098, `BKD_Favela_South_Lower` 1,302, `BKD_Bay_Water` 96, `BKD_FarRidge` 576. 573 houses (window-band facade texture tinted by 6 muted wall materials, laje roofs, untextured plinths on slopes), 188 blue water tanks. 14 dedicated `M_BKD_*` URP/Lit materials + `T_BKD_FacadeWindows.png` in `Materials/StageB1/`. Visual only: **0 colliders**, cast shadows Off, light/reflection probes Off, batching-static. |

Axis contract unchanged from R7 (Blender +X → Unity −X, +Y → −Z, +Z → +Y; same FBX export settings).

### Validation results

**Blender precheck** — `data/precheck_backdrop.json`: **PASS 6/6.**
- G1 budget: 19,586 ≤ 25,000.
- G2 keep-out: **0** vertices inside the R7 XY bounds [−0.496, 60.245] × [0, 60.234]; 0 inside the 0–60 m terrain square; minimum gap 0.750 m.
- G3: **0** BVH triangle overlaps and 0 coplanar pairs against 329 R7 meshes (no z-fighting possible with the terrain rim or curbs).
- G4 camera-safe band: every vertex within 6 m of the block stays ≥ 0.25 m below the nearest rim (639 vertices, 0 violations). This matters because the gameplay camera can swing about 4 m past the edge and the backdrop has no colliders.
- G5 sky cracks: **0 / 2,280** downward rays from the 4 edges (pitch −2° to −60°, yaw ±60°) reach sky, against 1,489 / 2,280 for R7 alone.
- G6: R7 `.blend` md5 `64b52aeb30456192d2152666658c2259` unchanged before and after; backdrop `.blend` `ae243c414ff28d4b43f1dfd44964ca2f` and `.fbx` `cb366d87e59eb7c3b272e1207fbb5bc0` match the export JSON.

**Unity build** — `data/unity_build_report.json`: **8/8 PASS**, 0 compile errors (Unity 6000.3.12f1, batchmode, disposable copy `%LOCALAPPDATA%\Temp\favela-stageb-atmos-01\FavelaURPTest`).

**StageB1Verify** — `data/unity_verify_report.json`: **22/22 PASS, 0 unexpected differences.**
- Full serialized-property fingerprint of R8 vs R7 (30,623 R7 properties). Every R7 object, transform, mesh, material and collider is identical. That includes all 329 transforms under `CompositionV2_IntegratedR7StageAFinal`, the 3 `DoorLeaf`s, `Player` spawn (−25.450, 2.460, −19.200), `CharacterController` 1.80 / 0.30, `HybridCameraV2` targeting the player, and `PlayerMannequin_180cm` (27 renderers, no overrides).
- Only the allow-listed differences appear: 609 added `StageB1_Backdrop` properties and the camera / sun / PostFX changes listed above.
- `StageB1_Backdrop`: 0 colliders, 0 shadow casters, StageB1 materials only, 0 vertices inside the footprint (checked again in Unity space).
- `Main Camera` `m_RendererIndex == 1` → `FavelaURP_Renderer_StageB1` with **active SSAO**; pipeline index 0 is still `FavelaURP_Renderer`.
- Sky = `M_Sky_RioLateAfternoon` (`Skybox/Procedural`), Trilight ambient, fog on, sun elevation 24.0°.
- PostFX profile assigned with ACES, bloom 1.1 / 0.12 and vignette 0.16.

**Route self-test on R8** — `data/route_selftest_r8_atmosb1.json`: **39/39 PASS** (`PlayableSelfTestCompV2R1`, Play Mode, batchmode).
- The log contains one exception: `ArgumentOutOfRangeException` in `UnityEditor.Search.SearchDatabase.GetDefaultSearchDatabase` (the Editor's search indexing at startup).
- It is not scene or runtime code; the approved B3 R7 route log has the same line.
- Runtime Console errors from the scene: **0**.

**Protected inputs**:
- The runner hashed the R7 scene, `FavelaURP_Renderer.asset` and `FavelaPostFX.asset` before and after every run: unchanged.
- `git diff` shows no change under `ProjectSettings/`, `Packages/`, `blend/approved/`, the R1–R7 exports, any existing scene, or any existing material.
- The only tracked file modified is `FavelaURP.asset` (authorized).

**Performance (batchmode editor renders, 1280×720, MSAA 4×, CPU wall time including readback, not a GPU profile):**
- R7 2.7–5.0 ms/frame; R8 4.1–7.2 ms/frame (+1–2 ms).
- Extra passes from SSAO: depth-normals prepass + AO + blur.
- Backdrop: 19,586 triangles in 8 static-batched renderers, no shadow casting.
- Mean luminance R7 → R8: C01 130 → 106, C05 105 → 74, C06 106 → 83; 0 % clipped highlights in every R8 shot. Source: `data/capture_log_R*.txt`.

### Matched capture index (`captures/`, 1.6 MB total)

The same camera pose, FOV and mannequin pose are used for R7 (`__R7.jpg`, the scene's own far clip of 200 m) and R8 (`__R8.jpg`). These are edit-mode renders; poses and luminance statistics are in `data/capture_log_R*.txt`. The overview is `captures/B1_contact_sheet_R7_left_R8_right.jpg`.

| Shot | What to judge |
| --- | --- |
| `C01_rua_principal_wide` | Raking golden light down Rua Principal, SSAO at curbs and steps, uphill favela and east flank closing the street end. |
| `C02_plaza_uphill_vista` | Plaza looking uphill: layered hillside favela + morros replace the empty sky. |
| `C03_alley_ssao_detail` | Tight alley: SSAO contact at wall/ground joins and the window sill; cool shade remains readable. |
| `C04_f02_rua_s6_balcony` | P09 player pose at F02 (camera ~3 m behind, looking up): balcony underside AO, late-afternoon warmth, hillside behind. |
| `C05_mercadinho_interior` | Mercadinho aisle: interior readability, sun patch at the entrance, shelf contact shadows. |
| `C06_home_v10_interior` | Player Home V10.1 ground floor: window sun shafts, readable walls and stair. |
| `C07_south_downhill_vista` | Gap between S1 and S3 looking south: lower-slope roofs, bay, hazy far ridge. |
| `C08_aerial_360_context` | Elevated overview: the 60 × 60 m block seated in the 360° hillside. |

### Owner manual Play Mode checklist (`FavelaCompositionV2IntegratedR8_AtmosB1.unity`)

1. **Golden hour:** walk Rua Principal → Plaza → Rua do Alto. Light should be warm, low and raking, with cool readable shade. Off-white walls should not clip; there should be no orange oversaturation.
2. **SSAO artifacts:** swing the camera close to walls, shelves, stairs, curbs and balcony undersides. Look for dark halos, blotches, or AO that shifts as the camera moves. Check the Mercadinho shelves especially, where SSAO leaves a mild fringe on the white uprights.
3. **Horizon seams:** walk all 4 block edges and the street ends, pitching the camera down and up. There should be no sky cracks at retaining walls or alley ends, no backdrop poking through the terrain, and no camera clipping into the backdrop near the edges.
4. **Backdrop read:** from the Plaza and upper balconies, judge whether the hills, the favela clusters and the hazy far ridge look believable. The houses must not read as floating boxes or skinny towers at gameplay distances.
5. **Interiors:** walk Home V10.1 (both floors and the stairwell) and the Mercadinho. Both should stay comfortably readable, never crushed black. Judge whether fill lights are still wanted.
6. **Doors and route:** open the 3 doors and walk the usual route; nothing should behave differently from R7.
7. **FPS / smoothness:** check the Stats overlay against R7 at the same spots: Plaza, C01 pose, and a 360° yaw sweep.

### PR or session checkpoint

```
Task ID: A-STAGEB-ATMOS-01
Developer role: Developer A (Claude A implements; Codex A reviews; Owner approves in Play Mode)
Branch and workspace: env/a-stageb-atmos-01 from main @ d743bac; worktree C:\Users\erlik\Desktop\archer\Favela-gang-a-stageb-atmos-01; disposable Unity copy %LOCALAPPDATA%\Temp\favela-stageb-atmos-01\FavelaURPTest (Library seeded from favela-stagea-b3-01)
Modified files: unity/FavelaURPTest/Assets/Favela/Settings/FavelaURP.asset (4 authorized lines); verification/A-STAGEB-ATMOS-01/README.md (this report appended)
Output assets: blend/active/favela_stageb1_backdrop_r1.blend (LFS); export/favela_stageb1_backdrop_r1.fbx (LFS) + .json; unity/FavelaURPTest/Assets/Favela/Models/StageB1Backdrop/** (+ .meta); unity/FavelaURPTest/Assets/Favela/Materials/StageB1/** (14 M_BKD_*, M_Sky_RioLateAfternoon, T_BKD_FacadeWindows.png, + .meta); unity/FavelaURPTest/Assets/Favela/Settings/FavelaURP_Renderer_StageB1.asset (+ .meta); unity/FavelaURPTest/Assets/Favela/Settings/FavelaPostFX_StageB1.asset (+ .meta); unity/FavelaURPTest/Assets/Favela/Scenes/FavelaCompositionV2IntegratedR8_AtmosB1.unity (+ .meta); verification/A-STAGEB-ATMOS-01/{scripts,data,captures}/**
Visual evidence paths: verification/A-STAGEB-ATMOS-01/captures/C01..C08__{R7,R8}.jpg; verification/A-STAGEB-ATMOS-01/captures/B1_contact_sheet_R7_left_R8_right.jpg
Validation results: precheck_backdrop 6/6 PASS; Unity build 8/8 PASS (0 compile errors); StageB1Verify 22/22 PASS (0 unexpected differences, 0 backdrop colliders, renderer index 1 + active SSAO); route self-test 39/39 PASS on R8 (0 scene runtime errors; 1 known Editor search-indexer exception, also in the B3 baseline); protected inputs unchanged
Unperformed checks: Owner manual keyboard-and-mouse Play Mode (checklist above); Player build / standalone FPS profiling (only batchmode editor render timings); GPU profiler / frame debugger pass count; Codex A independent review
Known limitations: Main Camera far clip raised 200 -> 1200 m in R8 (needed to see the bay / far ridge; flagged for review); backdrop houses are textured boxes, which read as plinth-on-slope boxes in the aerial C08 view (fine at street level); no environment reflection bake (skybox default reflections, no lightmaps, as required); the global FavelaURP.asset changes (soft shadows, 110 m shadow distance, depth texture) also apply to R1-R7, which keep renderer 0; Editor search-indexer exception at batchmode startup (pre-existing)
Approval requirements: STOP. Codex A review + Owner Play Mode approval required before any commit, push, PR, merge into main, or worktree deletion.


## Approval Record (Stage B1 — `A-STAGEB-ATMOS-01`) — 2026-12-13

- **Owner manual Play Mode review (`FavelaCompositionV2IntegratedR8_AtmosB1.unity`):** **PASS / APPROVED** — Owner approved the 16:00–16:30 Rio golden-hour lighting, URP SSAO, soft shadows, ACES PostFX, procedural skybox/haze, and 360° hillside backdrop, and agreed to fold the minor distant-backdrop window contrast softening into Stage B2 (`A-STAGEB-MAT-01`).
- **Codex A independent technical & visual review:** **APPROVE** — verified clean `git status`, exact 4-line authorized diff on `FavelaURP.asset`, Blender precheck 6/6 PASS (19,586 tris, 0 keep-out violations, 0 overlaps, 0/2,280 sky-crack misses, R7 `.blend` unchanged), Unity build 8/8, `StageB1Verify` 22/22 (0 backdrop colliders, index-1 SSAO active, index-0 untouched), route self-test 39/39 PASS, and all 8 matched before/after captures (`C01–C08` + contact sheet, 1.6 MB).
- **Follow-up note for Stage B2 (`A-STAGEB-MAT-01`):** Soften the distant backdrop (`M_BKD_*`) window texture contrast/size alongside the main `NEW_*` / `BO_*` shared PBR material upgrade.
