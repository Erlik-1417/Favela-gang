# A-STAGEB-MAT-01 — Stage B2: Shared PBR Materials, Triplanar Weathering & Backdrop Window Softening

## Implementation Brief (Approved by Owner 2026-12-13)

- **Task ID:** `A-STAGEB-MAT-01`
- **Developer role:** Developer A (Claude Opus implements; Codex A reviews independently; Owner approves in Unity Play Mode)
- **Branch and workspace:**
  - Create a new worktree **`C:\Users\erlik\Desktop\archer\Favela-gang-a-stageb-mat-01`** on a new branch **`env/a-stageb-mat-01`** from `main` (confirm `git status --short --branch` and `git lfs pull` before starting).
  - Run all Unity batchmode builds, verification checks, captures, and route self-tests **ONLY in a disposable Unity copy outside the repo** (e.g. `%LOCALAPPDATA%\Temp\favela-stageb-mat-01`, seeding `Library/` from `%LOCALAPPDATA%\Temp\favela-stagea-b3-01` if present).
- **Relevant skills:** `favela-unity-pipeline` (and `favela-environment-build` only if inspecting Blender references read-only; no Blender `.blend`/FBX edits are needed in this task)

### Critical architectural finding (verified on `main`)

- **222 of 233** `NEW_*` and `BO_*` meshes in `R7_StageAFinal` / `R8_AtmosB1` have **no UV maps** (`has_uv=11, no_uv=222`), while the approved Home V10.1 (`M_*` materials) already uses a high-quality stylized-realistic PBR texture suite in `Assets/Favela/Textures/` (`T_BrickCeramic_*`, `T_PlasterPaint_*`, `T_ConcreteCast_*`, `T_ConcreteGround_*`, `T_DirtGround_*`, `T_MetalGalvanized_*`, `T_MetalPainted_*`, `T_MetalRust_*`, `T_WoodWeathered_*` — each with `BaseColor`, `Normal`, and `Mask`).
- Therefore, applying standard UV-mapped `URP/Lit` textures directly onto `NEW_*` / `BO_*` would stretch/smear across UV-less geometry.
- **Approved technical strategy:** Author a clean, reusable **URP 17.3.0 World-Space Triplanar Lit PBR Shader** (`unity/FavelaURPTest/Assets/Favela/Shaders/FavelaTriplanarLit.shader`) plus a **versioned Stage B2 material library** (`unity/FavelaURPTest/Assets/Favela/Materials/StageB2/`) and remap material slots exclusively inside a new versioned scene **`FavelaCompositionV2IntegratedR9_MatB2.unity`** derived from `FavelaCompositionV2IntegratedR8_AtmosB1.unity`. This leaves all Blender sources, FBX files, colliders, `R1–R8` scenes, `CompositionV2R1/*.mat`, and `StageB1/*` **100% untouched**, eliminates UV seams/stretching on rotated/irregular buildings, and builds a reusable PBR library that automatically scales to Stage B3/B4 and the future 150 × 150 m ascending hillside favela.

### Task scope

Transform the flat untextured `NEW_*` and `BO_*` surfaces in `FavelaCompositionV2IntegratedR8_AtmosB1.unity` into a cohesive, weathered, stylized-realistic Brazilian favela neighborhood matching **Home V10.1** and `docs/ART_DIRECTION.md`, and soften the distant Stage B1 backdrop window texture, inside **`FavelaCompositionV2IntegratedR9_MatB2.unity`**:

1. **URP 17.3.0 Triplanar Lit PBR Shader (`Assets/Favela/Shaders/FavelaTriplanarLit.shader`):**
   - Full URP 17.3.0 compatibility:
     - `UniversalForward` pass supporting Main Light + soft shadows (`_MAIN_LIGHT_SHADOWS`, `_MAIN_LIGHT_SHADOWS_CASCADE`, `_SHADOWS_SOFT`), Additional Lights, **URP SSAO** (`#pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION`, applied via `GetScreenSpaceAmbientOcclusion(normalizedScreenSpaceUV)` / `UniversalFragmentPBR`), Spherical Harmonics / Trilight ambient, URP exponential fog, and SRP Batcher (`CBUFFER_START(UnityPerMaterial)`).
     - `ShadowCaster` pass, `DepthOnly` pass, and **`DepthNormals` pass** (required because `FavelaURP_Renderer_StageB1.asset` runs SSAO with `Source: 1` = `DepthNormals`!).
   - Triplanar mapping in **meters** (`_TileScale` in tiles/meter so `T_BrickCeramic` matches Home V10.1's exact `~0.82` brick scale across every building, with `Y` strictly vertical so brick courses stay horizontal even on rotated buildings; UDN/RNM world-space normal blending; controllable blend sharpness `_TriplanarSharpness`).
   - Built-in **macro variation & subtle weathering** (purely procedural, lightweight, zero extra texture fetches):
     - Subtle low-frequency world-space macro tonal/roughness variation (`_MacroVariationStrength`, `_MacroScale`) so adjacent facades sharing the same plaster/brick material never read as flat identical plastic.
     - Subtle moisture/grime weathering tint (`_WeatheringStrength`, `_WeatheringColor`, `_TopWearStrength`) — gentle darkening/warm-earth grime in crevices/lower splashes and sun-bleach/dust on upward-facing slabs (`normalWS.y > 0.7`), controlled per material so walls stay clean and readable, never muddy.
   - Standard PBR inputs matching existing `Assets/Favela/Textures/` channel layout (verify the exact `Mask` channel packing of `T_*_Mask.png` on disk — Metallic/AO/Smoothness — before wiring the shader!).

2. **Compact New Tileable PBR Textures (`Assets/Favela/Textures/StageB2/`, total ≤ 4 MB):**
   - Reuse the existing 9 PBR texture sets in `Assets/Favela/Textures/` wherever they fit (`T_BrickCeramic`, `T_PlasterPaint`, `T_ConcreteCast`, `T_ConcreteGround`, `T_DirtGround`, `T_MetalGalvanized`, `T_MetalPainted`, `T_MetalRust`, `T_WoodWeathered`).
   - Generate ONLY the missing dedicated tileable PBR sets (512×512 or 1024×1024 PNGs, deterministic script, seamless tiling):
     - **Worn Brazilian asphalt (`T_B2_Asphalt_{BaseColor,Normal,Mask}.png`)** for `BO_Lane_road` (weathered dark tarmac with aggregate grain and subtle patching/cracks, not flat charcoal).
     - **Corrugated metal sheet (`T_B2_Corrugated_{BaseColor,Normal,Mask}.png`)** for `NEW_Corrugated` (readable parallel ridges, weathered galvanized zinc + mild edge rust).
     - **Softened distant backdrop facade windows (`T_B2_BKD_FacadeWindows.png`)** to fix Stage B1's high-contrast black checkerboard look on `StageB1_Backdrop`: smaller, varied, lower-contrast muted warm-dark-grey window openings with subtle plaster bands so the hillside backdrop blends naturally into the 16:00 Rio haze.

3. **Versioned Stage B2 Material Library (`Assets/Favela/Materials/StageB2/`):**
   - Do **NOT** modify any material in `Assets/Favela/Materials/`, `Assets/Favela/Materials/CompositionV2R1/`, or `Assets/Favela/Materials/StageB1/`.
   - Create versioned `M_B2_*` replacements covering **every** `NEW_*` and `BO_*` surface material used in `R8_AtmosB1` (including `NEW_Brick`, all 7 `NEW_PlasterInc_*` and 5 `NEW_PlasterOld_*`, `NEW_Concrete`, `NEW_Concrete_Sill`, `NEW_Plinth`, `NEW_Corrugated`, `NEW_Door_*`, `NEW_Frame_*`, `NEW_Grille`, `NEW_Metal_Dark`, `NEW_Shutter_Steel`, `NEW_Rebar`, `NEW_Wood`, `NEW_PVC`, `NEW_Tank_Blue`, `NEW_Glass`, `NEW_Cloth_*`, `BO_Wall_ochre`, `BO_Wall_Concrete`, `BO_Foundation`, `BO_Column`, `BO_Roof_Slab`, `BO_Floor`, `BO_Stair`, `BO_Door`, `BO_Shutter`, `BO_Wood`, `BO_Pole`, `BO_Lane_road`, `BO_Lane_path`, `BO_Lane_sidewalk`, `BO_Lane_largo`, `BO_Ground_dirt`, `BO_TreeLeaf`, `BO_TreeTrunk`, etc. — keep `BO_SignText`, `NEW_Sign_Board`, `NEW_Sign_Text`, `M_*` Home V10.1 materials, and `M_Mannequin_MatteGray` readable and intact).
   - **Art-direction palette discipline (`docs/ART_DIRECTION.md`):**
     - Calibrate tints to match **Home V10.1's** grounded, sun-faded Rio palette under the 16:00–16:30 ACES lighting: sun-faded turquoise, dusty warm ochre, muted coral/terracotta, aged off-white, weathered sage, faded sky-blue, raw red ceramic brick (`tijolo baiano`), and dusty neutral cast concrete. **Eliminate candy/plastic orange & flat pastel saturation** on the V2/Stage A buildings so they harmonize seamlessly right next to Home V10.1!
     - Give `NEW_Glass` realistic dark tinted reflective glass (`URP/Lit` low roughness / dark blue-grey tint) so windows catch warm afternoon sky reflections instead of looking like flat dark stickers.
     - Keep Mercadinho exterior ochre (`BO_Wall_ochre`) warm, weathered, and legible behind `"MERCADINHO"` / `"Água gelada"` signage, and keep Mercadinho interior floor/walls clean and well-lit.
   - Create versioned `M_B2_BKD_Wall_*` materials using `T_B2_BKD_FacadeWindows.png` (and optional slight hill-tone harmony for `M_B2_BKD_FarRidge` / `M_B2_BKD_Hill_Green` if it improves `C02` and `C07` horizon integration without altering backdrop geometry) and apply them to `StageB1_Backdrop` inside `R9_MatB2` only.

4. **Versioned Unity Scene (`Assets/Favela/Scenes/FavelaCompositionV2IntegratedR9_MatB2.unity`):**
   - Derive directly from `FavelaCompositionV2IntegratedR8_AtmosB1.unity` (preserving all transforms, meshes, colliders, 3 `DoorLeaf`s, `HybridCameraV2`, `PlayerMannequin_180cm`, `SUN_Warm`, `M_Sky_RioLateAfternoon`, `FavelaURP_Renderer_StageB1` [index 1, SSAO], `FavelaPostFX_StageB1`, and `StageB1_Backdrop`).
   - Remap only the `Renderer.sharedMaterials` slots from `CompositionV2R1` (`NEW_*`/`BO_*`) → `StageB2/M_B2_*` and `StageB1/M_BKD_Wall_*` → `StageB2/M_B2_BKD_Wall_*` deterministically via an Editor builder script in the disposable Unity copy.

### Writable paths

- `unity/FavelaURPTest/Assets/Favela/Shaders/FavelaTriplanarLit.shader` (+ `.meta` and `Shaders.meta` if new)
- `unity/FavelaURPTest/Assets/Favela/Textures/StageB2/**` (+ `.meta`)
- `unity/FavelaURPTest/Assets/Favela/Materials/StageB2/**` (+ `.meta`)
- `unity/FavelaURPTest/Assets/Favela/Scenes/FavelaCompositionV2IntegratedR9_MatB2.unity` (+ `.meta`)
- `verification/A-STAGEB-MAT-01/**` (append report to this `README.md`, keep brief at top; scripts, JSON reports, and lean `< 6 MB` before/after captures)

### Protected inputs (DO NOT modify)

- All `.blend` files and `export/**` files
- All existing Unity scenes (`R1..R8_AtmosB1`, `Sandbox_*`, `FavelaHomeV10Playable`, `FavelaCompositionV2PlayableR1`)
- All existing Unity materials (`Assets/Favela/Materials/*.mat`, `Assets/Favela/Materials/CompositionV2R1/**`, `Assets/Favela/Materials/StageB1/**`) and existing `Assets/Favela/Textures/T_*`
- All URP settings (`FavelaURP.asset`, `FavelaURP_Renderer*.asset`, `FavelaPostFX*.asset`)
- All gameplay/camera/door scripts and `PlayerMannequin_180cm.prefab`
- `ProjectSettings/**` and `Packages/**` (revert any Editor auto-touch)

### Explicit non-goals

- Do NOT modify any `.blend` geometry, FBX exports, or colliders (Stage B3 handles serrated road geometry and foreground foliage; Stage B4 handles cables/props/murals).
- Do NOT alter Stage B1 lighting, skybox, SSAO settings, or PostFX unless an explicit shader bug prevents SSAO/shadows from rendering correctly on `FavelaTriplanarLit`.

### Acceptance criteria

1. **Shader & material integrity (`StageB2Verify` in disposable Unity copy):**
   - `FavelaTriplanarLit.shader` compiles with **0 errors and 0 pink/fallback materials** across every renderer in `FavelaCompositionV2IntegratedR9_MatB2.unity`.
   - Zero `NEW_*` or `BO_*` materials remain unmapped on target building/road/ground renderers (log exact remap count & any intentionally preserved exceptions like sign text).
   - SSAO (`DepthNormals` + `_SCREEN_SPACE_OCCLUSION`), soft shadows (`ShadowCaster`), and exponential fog visibly work on `FavelaTriplanarLit` surfaces (verify via close-up alley/corner/balcony captures).
   - Exact parity vs `FavelaCompositionV2IntegratedR8_AtmosB1.unity`: every GameObject, transform, mesh, collider, `DoorLeaf`, spawn, `CharacterController`, `HybridCameraV2`, `PlayerMannequin_180cm`, lighting, sky, PostFX, and `StageB1_Backdrop` (0 colliders) identical — ONLY `sharedMaterials` slots differ!
   - All protected `R8_AtmosB1`, `CompositionV2R1/*.mat`, and `StageB1/*` hashes unchanged.
2. **Existing 39/39 route self-test:** PASS on `FavelaCompositionV2IntegratedR9_MatB2.unity` with 0 scene runtime errors.
3. **Matched Before/After Visual Evidence (`R8_AtmosB1` vs `R9_MatB2` at identical poses, `< 6 MB` total):**
   - Reuse the 8 matched Stage B1 poses (`C01–C08`) PLUS 2 material-hero close-ups:
     - `C09_home_v10_vs_neighbors` (exact angle framing **Home V10.1 beside its V2/Stage A neighbors** — proves the new `M_B2_*` brick/plaster/concrete materials match Home V10.1's realism and palette seamlessly!)
     - `C10_rotated_house_brick_closeup` (close-up of a rotated Stage A house — e.g. `CL08` or `F02` — proving triplanar brick courses stay crisp, horizontal, properly scaled, with zero stretching and crisp SSAO/shadows!)
   - Include a side-by-side `B2_contact_sheet_R8_left_R9_right.jpg` overview so Codex A and the Owner can immediately judge the full visual leap.
4. **Owner Play Mode Checklist:** Append a concise manual Play Mode checklist for `FavelaCompositionV2IntegratedR9_MatB2.unity`.

### Approval requirements

- **STOP** after validation, matched `R8` vs `R9` captures, and appending the delivery report + PR checkpoint fields to this file.
- Do **NOT** commit, push, open a PR, merge into `main`, or delete any worktrees without explicit Owner approval.

---

## Delivery Report — Claude Opus (Developer A implementation agent), 2026-12-13

**Status: implemented and validated in a disposable Unity copy. STOPPED at the approval boundary — nothing committed, pushed or merged; no worktrees deleted.**

### What was built

1. **`Assets/Favela/Shaders/FavelaTriplanarLit.shader` (`Favela/TriplanarLit`, URP 17.3.0 / Unity 6000.3.12f1)**
   - Passes: `UniversalForward` (main + additional lights, `_MAIN_LIGHT_SHADOWS[_CASCADE|_SCREEN]`, `_SHADOWS_SOFT[_LOW|_MEDIUM|_HIGH]`, `_SCREEN_SPACE_OCCLUSION` via `UniversalFragmentPBR` with `normalizedScreenSpaceUV`, SH ambient (Trilight), URP fog via `Fog.hlsl`, light layers / cookies / Forward+ `_CLUSTER_LIGHT_LOOP`, reflection-probe keywords, rendering layers), `ShadowCaster` (URP shadow bias + punctual light variant), `DepthOnly`, `DepthNormals` (writes the same normal-mapped world normal as ForwardLit; oct-encoding variant supported). All properties in one `UnityPerMaterial` CBUFFER → **SRP Batcher compatible (code 0)**.
   - **Projection in meters, V = world +Y** (`_TileScale` tiles/m). Two modes per material:
     - `_WALL_ALIGNED` (43 materials: all flat architecture): side faces use `u = dot(posWS.xz, wall tangent)`, `v = y`, so the projection is an exact, unstretched planar map **on walls at any yaw** with an exact tangent frame. Up/down faces use (x, z), blended by `_TriplanarSharpness`. **Why not plain world-axis triplanar:** the R7 FBX probe showed Stage A houses rotated 17°–57° in their transforms (`S5B_C01` 44.6°, `S5B_F02` 40.4°, `CL08_*` 17–23°), where classic triplanar ghosts and doubles brick head-joints.
     - Classic 3-axis triplanar (14 materials: tanks, poles, pipes, grilles, rebar, cloth, trees, cables) with whiteout world-normal blending and axis-sign correction, for curved parts where a wall-aligned map would smear.
     - All sampling uses `SAMPLE_TEXTURE2D_GRAD` with analytic per-pixel gradients, so there are no mip seam lines at face edges.
   - **Mask packing verified on disk** (`data/stageb2_textures.json`) for all 9 `T_*_Mask.png`: R metallic (non-zero only on galvanized), G occlusion, B 0, A smoothness. Shader: metallic = R×`_Metallic`, smoothness = A×`_Smoothness`, AO = lerp(1, G, `_OcclusionStrength`). Textured materials use `_Smoothness = 1`, exactly as Home V10.1's `M_*`.
   - Procedural weathering with no extra texture fetches:
     - two-octave world-space macro tone / roughness / warm-drift variation;
     - vertical runoff streaks on side faces;
     - mild underside grime;
     - up-face (`normalWS.y > 0.7`) dust / sun-bleach.
     All strengths are set per material.
2. **New textures `Assets/Favela/Textures/StageB2/` (7 PNGs, 2.17 MB ≤ 4 MB)**, deterministic (`scripts/gen_stageb2_textures.py`, seed 20261213). The script reuses the frozen Pass A helpers by import, so the channel layout is identical:
   - `T_B2_Asphalt_*`: 512 px, 3 m tile; aggregate grain, repair patches, fine cracks, stains.
   - `T_B2_Corrugated_*`: 512 px, 1 m tile, 13 ridges/m; galvanized zinc with vertical valley rust runoff.
   - `T_B2_BKD_FacadeWindows.png`: 256 px. A 4×4 grid of varied bays (materials tile 0.25 → one cell per 3.0×2.85 m backdrop bay). Openings are muted warm dark grey (luma ≥ 0.28 instead of B1's 0.07 black); some are shuttered or curtained, some bays are blank; plaster slab bands.
3. **Material library `Assets/Favela/Materials/StageB2/` (64 materials)**:
   - 57 on `Favela/TriplanarLit`.
   - `M_B2_Glass`: URP/Lit opaque, dark blue-grey `(0.155, 0.185, 0.215)`, smoothness 0.93, environment reflections and specular on.
   - 6 `M_B2_BKD_Wall_*`: URP/Lit with the B1 tints and the new window texture.

   Every value is in the `Specs` table of `scripts/unity/Editor/FavelaStageB2Mat.cs`, the single source of truth. Reused texture sets and tile scales are identical to Home V10.1's UV scales: brick **0.81967 × 0.81301 tiles/m** (same `T_BrickCeramic_BaseColor`, machine-checked), plaster/cast concrete 0.5, ground 0.333, metal and wood 1, rust 2. Plaster tints are calibrated to the V10.1 `M_Paint_*` palette:
   - ochre `#CDAE7C`, coral `#C99B8D`, turquoise `#82B2A9`, blue `#A7B5BF`;
   - sage `#A9B39A`, muted rose `#C4A29B`, aged off-white `#DCD5C6`;
   - Mercadinho ochre `#CBAC76` = `M_Paint_Ochre`.

   `PlasterOld_*` variants are more faded with stronger runoff. Raw brick uses Home V10.1's own map with a white tint. Brightness gains of 1.06–1.28 (cast concrete, dirt, paths, stairs, slabs) keep R9 close to R8's exposure.
4. **Scene `Assets/Favela/Scenes/FavelaCompositionV2IntegratedR9_MatB2.unity`** (GUID `27b1fbe22114e7c4f9fd2537d60b3e9e`): a byte copy of R8 whose only edits are `Renderer.sharedMaterials` slots. **813 slots on 237 renderers** were remapped from **64 source materials**:
   - 58 `NEW_*`/`BO_*` → `M_B2_*`;
   - `NEW_Glass` → `M_B2_Glass`;
   - 6 `M_BKD_Wall_*` → `M_B2_BKD_Wall_*`.

   Kept by design: `NEW_Sign_Board ×2`, `NEW_Sign_Text ×1`, `BO_SignText ×2`. `M_*` Home V10.1 materials, the mannequin and the backdrop's hill/ridge/water/laje/tank materials are unchanged. Per-material remap counts are in `data/unity_build_report.json`.

### Validation results (disposable copy `%LOCALAPPDATA%\Temp\favela-stageb-mat-01\FavelaURPTest`, Library seeded from `favela-stageb-atmos-01`)

| Check | Result | Evidence |
| --- | --- | --- |
| Build (textures, shader import, 64 materials, R9, R8 untouched) | **PASS 6/6** | `data/unity_build_report.json` |
| Verify (`StageB2Verify`) | **PASS 19/19, 0 unexpected differences** | `data/unity_verify_report.json` |
| — shader | 0 errors / 0 warnings, supported; passes UniversalForward, ShadowCaster, DepthOnly, DepthNormals; keyword space has `_SCREEN_SPACE_OCCLUSION`, `_SHADOWS_SOFT`, cascades, additional lights, `FOG_*`; **SRP Batcher code 0** (control URP/Lit 0); 0 shader errors after rendering 20 frames | same + `data/capture_log_R*.txt` |
| — 0 pink / fallback / null | 363 renderers; only `Favela/TriplanarLit` and URP/Lit in use | same |
| — parity R8 → R9 | 31,237 serialized properties each; **only 813 `Renderer.m_Materials` slot differences, 0 unexpected**; every changed slot matches the remap table. RenderSettings identical. CharacterController 1.80/0.30, 3 `DoorLeaf`, `HybridCameraV2`, `PlayerMannequin_180cm` (no overrides, 27 renderers), spawn, renderer index 1 + SSAO (DepthNormals), `FavelaPostFX_StageB1`, sky and `StageB1_Backdrop` (0 colliders) all checked | same |
| — residual `NEW_*`/`BO_*`/`M_BKD_Wall_*` | **0** besides the 5 signage slots | same |
| Route self-test on R9 (`-favelaCompV2R1SelfTest`) | **PASS 39/39**; 4,029 camera frames, 0 inside geometry, 0 blocked, 0 sink frames. One log exception: Unity's own `UnityEditor.Search.SearchDatabase` indexing at editor startup, not a scene runtime error. The identical exception appears in the Stage B1 route log. | `data/route_selftest_r9_matb2.json` |
| SSAO / shadows / fog act on `Favela/TriplanarLit` (features toggled in memory only, measured on an object-ID mask of triplanar pixels) | **PASS**. SSAO changes 20.4% (C04) and 19.7% (C10) of triplanar pixels, mean −2.2 / −2.5 luma. Sun shadows change 21–41%, mean −10 to −21 luma. Fog changes 12–90%. C03's triplanar share is small (13k px, mostly Home V10 `M_*` there), so SSAO shows only 2.6% at that pose. | `data/ssao_shadow_fog_diag.json` |
| Protected inputs | **Unchanged**: MD5 of 441 files under Scenes/Materials/Textures/Settings/Scripts/Prefabs/Models/ProjectSettings/Packages identical before and after every run (task outputs excluded). R8 MD5 `549fcd81628c5310aff21a87d2c4592b`. `git status` shows only untracked files in the writable paths. | runner output |

**Mean capture luma, R8 → R9:**

| | C01 | C02 | C03 | C04 | C05 | C06 | C07 | C08 | C09 | C10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R8 | 106.4 | 99.2 | 76.4 | 84.2 | 74.1 | 82.8 | 74.1 | 98.7 | 95.2 | 69.3 |
| R9 | 95.5 | 95.6 | 76.0 | 70.4 | 64.9 | 82.8 | 58.0 | 99.1 | 93.5 | 51.8 |

C06 (Home V10.1 interior, unchanged materials) is identical: a sanity check that lighting and post are untouched. 0% clipped highlights in all R9 shots.

### Visual evidence (`verification/A-STAGEB-MAT-01/`, 2.7 MB total ≤ 6 MB)

- `captures/B2_contact_sheet_R8_left_R9_right.jpg`: all 10 matched pairs, R8 on the left.
- `captures/C01…C10__R8.jpg` / `__R9.jpg` (1280×720). C01–C08 use the Stage B1 poses unchanged. Two new poses:
  - `C09_home_v10_vs_neighbors`: Home V10.1 (turquoise, balcony) between V2 / Stage A brick neighbours.
  - `C10_rotated_house_brick_closeup`: `S5B_C01` brick facade at **44.6° yaw**, the worst case for world-axis triplanar. Courses stay horizontal, scaled like V10.1, unstretched, with contact shadows and SSAO.

### Unperformed checks

- **Manual keyboard-and-mouse Play Mode in R9: Not run** (Owner checklist below). Only the scripted 39-check traversal ran.
- Standalone player build, GPU frame-time profiling, and the Frame Debugger SRP-batch view: **Not run**. The capture logs' ms/frame figures are batchmode editor CPU wall time, not performance evidence.
- Not every variant was compiled ahead of time. Variants used by the 20 capture frames + 9 diag renders compiled with 0 errors. Lightmap, APV, DBuffer-decal and DOTS-instancing variants are intentionally omitted: the scene is realtime-only.

### Known limitations / review points for Codex A and the Owner

1. **R9 reads darker in some views** (C04 −14, C05 −9, C07 −16, C10 −18 luma). Raw cast concrete (`#A29D93` Pass A map) and textured dirt and brick are darker than R8's flat pastels. This is closer to V10.1's own materials, but the Owner may prefer brighter concrete; the `Gn(...)` gains in `Specs` are the one-line knob.
2. **Mercadinho interior ceiling (`BO_Roof_Slab` underside) is darker brown than R8.** Underside grime was already reduced to 0.3×; floor and walls stay clean. A dedicated interior-ceiling material would need the slab split by renderer, which this slot-only remap does not do.
3. **Ground-contact splash / rising damp is not procedural.** The shader has no per-building ground reference without new mesh data. Runoff streaks, underside grime and top dust are implemented; localized base grime is better handled by Stage B4 decals.
4. **Wall-aligned projection is not used on curved meshes** (tanks, poles, pipes, cloth, trees use triplanar mode). On walls meeting at 45°, brick head-joints do not wrap continuously around the corner (same as any planar or triplanar mapping).
5. Optional backdrop hill-tone tuning (`M_B2_BKD_FarRidge` / `Hill_Green`) was **not done**. Window softening alone visibly calmed C02, C07 and C08, and the hill materials remain B1's.

### Owner manual Play Mode checklist — `FavelaCompositionV2IntegratedR9_MatB2.unity`

1. Open the scene in a **disposable copy or the task worktree project** and press Play. Confirm the Console shows no `Favela/TriplanarLit` shader errors and nothing renders pink.
2. Walk the Rua Principal (C01) uphill: brick courses read horizontal, scaled like Home V10.1's brick, with no swimming as the camera moves. Asphalt road shows grain and patches; paths and dirt are not muddy.
3. Stand at the rotated houses `S5B_C01` / `S5B_F02` / `CL08_D03`: zero brick stretching or doubled joints. Contact shadows and SSAO are visible in corners and under balconies.
4. Stop beside Home V10.1 (C09): V2 / Stage A plaster and brick neighbours harmonize with V10.1's palette, with no candy orange or flat plastic pastel.
5. Enter the Mercadinho: "MERCADINHO" / "Água gelada" signs readable, ochre exterior warm, interior floor and walls clean. **Judge the ceiling darkness** (limitation 2).
6. Check windows: `M_B2_Glass` shows warm afternoon sky reflections at grazing angles.
7. Look at the 360° backdrop (C02, C07, from rooftops): windows read as soft, varied openings blending into the haze, not a black checkerboard.
8. Toggle the HybridCameraV2 close to walls and through the alley (C03): no flicker, seams or shimmering at face edges.
9. Use all 3 doors (front, east, balcony gate) and confirm player movement and camera behave exactly as in R8.

### PR / session checkpoint

```
Task ID: A-STAGEB-MAT-01
Developer role: Developer A (Claude Opus implements; Codex A reviews; Owner approves)
Branch and workspace: env/a-stageb-mat-01 @ base main 8d45b33 (uncommitted); worktree C:\Users\erlik\Desktop\archer\Favela-gang-a-stageb-mat-01; disposable Unity copy %LOCALAPPDATA%\Temp\favela-stageb-mat-01\FavelaURPTest (Unity 6000.3.12f1, URP 17.3.0)
Modified files: verification/A-STAGEB-MAT-01/README.md (report appended; brief preserved above)
Output assets: unity/FavelaURPTest/Assets/Favela/Shaders.meta, Shaders/FavelaTriplanarLit.shader(.meta); Textures/StageB2.meta + Textures/StageB2/** (7 PNG + .meta); Materials/StageB2.meta + Materials/StageB2/** (64 .mat + .meta); Scenes/FavelaCompositionV2IntegratedR9_MatB2.unity(.meta); verification/A-STAGEB-MAT-01/{scripts,data,captures}/**
Visual evidence paths: verification/A-STAGEB-MAT-01/captures/B2_contact_sheet_R8_left_R9_right.jpg; captures/C01..C10__R8.jpg / __R9.jpg
Validation results: Build 6/6; Verify 19/19 (0 unexpected parity differences, 813 slot remaps, SRP Batcher code 0, 0 pink); route self-test 39/39; SSAO/shadow/fog diag PASS; 441 protected files unchanged
Unperformed checks: manual keyboard-and-mouse Play Mode; player build; GPU profiling / Frame Debugger; exhaustive variant precompile
Known limitations: darker concrete/ground in some views (tunable gains); Mercadinho ceiling darker; no ground-contact splash (B4 decals); backdrop hill tones unchanged
Approval requirements: Owner Play Mode review + Codex A review; explicit Owner approval required before commit / push / PR / merge / worktree cleanup
```

Reproduce: `powershell -File verification/A-STAGEB-MAT-01/scripts/run_unity_b2.ps1` (textures: `blender -b --factory-startup --python verification/A-STAGEB-MAT-01/scripts/gen_stageb2_textures.py -- --force`; sheet: `blender -b --factory-startup --python verification/A-STAGEB-MAT-01/scripts/contact_sheet_b2.py -- <captures> <out.jpg>`).

---

## Revision 1 — Matte Weathered Plaster & 3-Theme Aging (Claude Opus, 2026-12-13)

**Status: implemented and validated in the disposable Unity copy. STOPPED at the approval boundary: nothing committed, pushed or merged, no PR opened, no worktree deleted.**

**Owner feedback addressed.** The painted plaster (`NEW_PlasterInc_*`, `NEW_PlasterOld_*`, `BO_Wall_ochre`) read too smooth, slightly glossy and uniformly clean next to Home V10.1 / H2. Brick and every non-plaster material are untouched. The only exception is `BO_Wall_Concrete`, which gets Theme 2 as the Owner asked, with no peeling (see below).

### What changed (writable paths only; no `.blend`/FBX/protected edits; still 64 materials, no decals)

1. **`Textures/StageB2/T_B2_GroundHeightMap.png` (new, 128×128, 16-bit grey, imported R16, clamp, bilinear, no mips)**
   - Baked deterministically by the builder from the read-only R8 scene by raycasting the 5 R7 ground colliders only: `TERRAIN_*` + `STAIR_District_Platforms`. Buildings, roofs, walls and props are excluded.
   - Bounds: XZ [−60, 0] × [−60, 0] m (the 60 × 60 m district); Y [−0.50, 6.70] m, written into each material as `_GroundBounds` / `_GroundHeightRange`. Quantum 0.11 mm; the imported-asset GPU round trip agrees within 0.055 mm.
   - **Ground envelope.** Each cell takes the max of 3×3 sub-rays, then a 3×3-cell max dilation (±0.7 m). The first bake used a per-cell minimum, and an in-memory debug render showed the problem: on slopes and plinths, walls measured their height from terrain about 0.3 m below where the plaster meets the ground, so the damp band never reached the visible wall. The envelope therefore sits above the raw terrain: mean +9.9 cm, p95 +38.7 cm against direct raycasts at 400 points.
2. **`Shaders/FavelaTriplanarLit.shader`**
   - All 4 passes (incl. DepthNormals for SSAO), soft shadows, fog and the wall-aligned projection are kept. New properties live in the same `UnityPerMaterial` CBUFFER (SRP Batcher code 0). Every effect defaults to off, so the 43 non-themed materials render as before.
   - **Matte plaster:** `_SmoothnessMax` cap plus lower `_Smoothness` and 1.30–1.40× micro-plaster normal strength. Effective smoothness ≈ 0.135 / 0.11 / 0.09 (Themes 1/2/3), capped at 0.16 / 0.14 / 0.12. `_SunFade` gives dusty, sun-faded paint.
   - **Rising damp / mud splash / mold:**
     - Uses `h = posWS.y − groundY(xz)`, on vertical faces only (`side` mask), so slabs, elevated floors and ceilings never get it.
     - The band top is `_DampHeight` × world-XZ FBM (varies along the slope and per wall) × along-wall noise, with a ragged FBM capillary fringe, mottled body, a faint tide line and a speckled splash in the lowest 0.25 m.
     - Colour is a darkening toward damp-earth `#6B5E4C` blended with mold green-grey `#545C45`. Smoothness drops by up to 55% in the band.
   - **Peeling plaster (`_PeelStrength > 0`, plaster only):**
     - Mask: domain-warped 4-octave world-space FBM plus a 1/14 m "zone" term. Thresholds `_PeelThreshold` 0.752 / 0.697 / 0.657 give **1.4% / 4.9% / 9.8%** wall coverage (`scripts/peel_coverage_calibration.js`, a CPU twin of the shader noise: 400k samples → `data/peel_coverage_calibration.json`). Patches are about 1 m across (`_PeelScale` 0.8/m).
     - Look: a dirty broken plaster lip, a pale-grey cement mortar halo of irregular width, and an inner patch of **Home V10.1 `T_BrickCeramic_BaseColor` / `_Normal` at the exact 0.81967 × 0.81301 tiles/m on the same wall-aligned UV**. The brick normal also feeds DepthNormals, so SSAO sees the relief.
   - **Rain runoff trails:** `_StreakStrength` uses high-frequency noise along the wall (3.5/m) and low-frequency noise vertically (0.35/m), weighted toward upper walls (`smoothstep(0.6, 2.6, h)`).
3. **Themes, applied as values on the existing materials** (builder `Themes` table; audited from disk by the new build check `weathering_themes`):

| Theme | Materials | Damp strength @ height | Peel coverage | Streaks | Sun-fade |
| --- | --- | --- | --- | --- | --- |
| 1 Lightly Worn | `PlasterInc_Sage`, `_Turq`, `_Pink`, `Mercadinho_Ochre` (BO_Wall_ochre) | 0.40 @ 0.35 m | 1.5% | 0.18 | 0.08 |
| 2 Lived-In | `PlasterInc_Ochre`, `_Coral`, `_Blue`, `_Grey`, `WallConcrete` (BO_Wall_Concrete) | 0.62 @ 0.55 m | 5% (**none on WallConcrete**: cast concrete, not plaster) | 0.38 | 0.14 |
| 3 Aged / Neglected | all 5 `PlasterOld_*` | 0.85 @ 0.75 m | 10% | 0.62 | 0.24 |

### Validation (disposable copy; R9 rebuilt from R8)

| Check | Result |
| --- | --- |
| Build | **PASS 8/8**: previous 6 + `ground_height_map` + `weathering_themes`. A final build/verify rerun reproduced the R9 scene, `M_B2_PlasterOld_Blue.mat` and the height map byte-for-byte (MD5). |
| `StageB2Verify` | **PASS 19/19**: 0 shader errors or warnings; 4 passes; SSAO / soft shadows / cascades / additional lights / fog keywords; **SRP Batcher code 0**; 363 renderers, 0 pink or null; parity vs R8 has 31,237 properties, **813 slot differences, 0 unexpected**; RenderSettings identical; CharacterController, 3 DoorLeaf, HybridCameraV2, mannequin, renderer index 1 + SSAO (DepthNormals), PostFX, backdrop (0 colliders) all unchanged. |
| Protected inputs | **441/441 unchanged** (MD5 before and after every run). R8 MD5 `549fcd81628c5310aff21a87d2c4592b`. |
| Route self-test on R9 | **PASS 39/39** (`data/route_selftest_r9_matb2.json`). The only log exception is Unity's own `SearchDatabase` indexing at editor startup, the same as before. |
| SSAO / shadow / fog diag | **PASS**: SSAO changes 19.6% / 19.5% of triplanar pixels (C04 / C10); sun shadows 21–41%; fog 12–90% (`data/ssao_shadow_fog_diag.json`). |
| Captures | 0 shader errors after rendering. C01–C10 `__R9.jpg` refreshed; R8 captures unchanged (R8 is not affected). Contact sheet regenerated. Evidence total **2.97 MB** (< 6 MB). |

**Mean luma R9 (R1 → Rev 1):** C01 95.5 → 94.8, C04 70.4 → 68.7, C05 64.9 → 63.8, C07 58.0 → 56.2, C09 93.5 → 93.5, C10 51.8 → 51.1. C06 (Home V10.1 interior) is identical.

**New close-up:** `captures/C11_plaster_weathering_themes__R9.jpg`. Panels left to right are Theme 1 | Theme 2 | Theme 3, at 640×720 each. The poses are found automatically: the builder looks for a large exterior plaster triangle that reaches the real ground, with a camera position 3.2 m out that has open sky above and a clear line of sight. It prefers sunlit walls and walls where that theme's peel field triggers in view, so the panels deliberately frame peel and are **not** a random sample of coverage. Picks: T1 `NEW_W1` Sage, T2 `NEW_S2` Grey (in shade), T3 `CL08_D04` PlasterOld_White. Poses are in `data/capture_log_R9.txt`.

### Known limitations / review points

1. **Damp is still subtle where the plaster starts on a plinth.** `M_B2_Plinth` / foundations are not themed. In C11 it reads clearly only on the T3 wall's lower-left. Owner knob: the `damp` / `dampH` values in `Themes` (one line each).
2. The ground envelope deliberately overestimates ground near drops (p95 +0.39 m). On a downhill wall reaching lower terrain, or the lower part of a retaining wall, the band starts a little lower than the envelope implies: it is darkest near the ground and fades out only ~1.2–2.2 m below the envelope.
3. **Interior walls on ground-floor plaster** share the material, so they can show faint base damp. In the Mercadinho (Theme 1), C05 shows no visible damp, because its floor is above the envelope.
4. Runoff trails are faint by design and do not know where slabs are ("below slabs" is approximated by an upper-wall weighting).
5. The ground map is fixed to the 60 × 60 m district. The hillside expansion needs a re-bake: same builder, larger bounds/resolution.

### Unperformed checks

- **Manual Play Mode** (Owner). Standalone player build, GPU profiling / Frame Debugger, exhaustive variant precompile: **not run**.
- Peel coverage was **not measured on the rendered walls**; the percentages are the CPU Monte-Carlo calibration of the identical noise.

### Owner Play Mode checklist (Revision 1 additions)

1. Plaster walls read matte and dusty, with no plastic sheen at grazing angles; brick (`M_B2_Brick`) looks exactly as in the first delivery.
2. Walk past Theme 3 `PlasterOld_*` houses (e.g. `CL08_D04`, `S5B_F02`, `NEW_S1`–`S4`): damp/mold rises irregularly from the ground and follows the slope; peeling patches show a mortar rim and V10.1-scale brick; faint vertical trails on upper walls.
3. Theme 2 walls (`PlasterInc_Ochre/Coral/Blue/Grey`) show sparse patches; Theme 1 (`Sage/Turq/Pink`, Mercadinho) stays clean-ish with a light base. Mercadinho signage is readable and the interior clean.
4. Balconies, slabs, ceilings and upper floors show no ground damp.

### PR / session checkpoint (Revision 1)

```
Task ID: A-STAGEB-MAT-01 (Revision 1)
Branch and workspace: env/a-stageb-mat-01 @ base main 8d45b33 (uncommitted); worktree C:\Users\erlik\Desktop\archer\Favela-gang-a-stageb-mat-01; disposable copy %LOCALAPPDATA%\Temp\favela-stageb-mat-01\FavelaURPTest
Modified files: verification/A-STAGEB-MAT-01/README.md (Revision 1 appended)
Output assets: Shaders/FavelaTriplanarLit.shader; Textures/StageB2/T_B2_GroundHeightMap.png(.meta) (new); Materials/StageB2/*.mat (values only, 64 total); Scenes/FavelaCompositionV2IntegratedR9_MatB2.unity (rebuilt); verification/A-STAGEB-MAT-01/{scripts/unity/Editor/FavelaStageB2Mat.cs, scripts/peel_coverage_calibration.js (new), data/*, captures/*}
Visual evidence: captures/C11_plaster_weathering_themes__R9.jpg; captures/C01..C10__R9.jpg; captures/B2_contact_sheet_R8_left_R9_right.jpg
Validation: Build 8/8; Verify 19/19 (SRP Batcher 0, 0 pink, 813 slots / 0 unexpected); route 39/39; SSAO/shadow/fog diag PASS; 441 protected files unchanged
Unperformed checks: manual Play Mode; player build; GPU profiling; rendered peel-coverage measurement
Approval requirements: Owner Play Mode + Codex A review; explicit Owner approval before commit / push / PR / merge / worktree cleanup
```


## Approval Record (Stage B2 Revision 1 — `A-STAGEB-MAT-01`) — 2026-12-13

- **Owner manual Play Mode review (`FavelaCompositionV2IntegratedR9_MatB2.unity`):** **PASS / APPROVED** — Owner verified the matte weathered plaster, 3-theme aging (Lightly Worn / Lived-In / Aged & Neglected), ground-height rising damp, localized peeling plaster revealing mortar + brick, wall-aligned brick courses matching Home V10.1, and softened distant backdrop windows in Unity Play Mode.
- **Codex A independent technical & visual review:** **APPROVE** — verified clean `git status`, Build 8/8, `StageB2Verify` 19/19 (SRP Batcher code 0 OK, 0 pink/errors, 813 material slots remapped, exact parity vs R8, 441/441 protected files unchanged), route self-test 39/39 PASS, SSAO/shadow/fog diagnostic PASS, and refreshed captures `C01–C11` + contact sheet (2.97 MB).
