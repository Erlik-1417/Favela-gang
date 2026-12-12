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
