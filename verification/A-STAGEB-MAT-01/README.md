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
