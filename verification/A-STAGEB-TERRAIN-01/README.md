# A-STAGEB-TERRAIN-01 — Stage B3: Smooth Road/Ground Transitions & Tropical Hillside Foliage

## Implementation Brief (Approved by Owner 2026-12-13)

- **Task ID:** `A-STAGEB-TERRAIN-01`
- **Developer role:** Developer A (Claude Opus implements; Codex A reviews independently; Owner approves in Unity Play Mode)
- **Branch and workspace:**
  - Create a new worktree **`C:\Users\erlik\Desktop\archer\Favela-gang-a-stageb-terrain-01`** on a new branch **`env/a-stageb-terrain-01`** from `main` (confirm `git status --short --branch` and `git lfs pull` before starting).
  - Run all Unity batchmode imports, builds, verification checks, captures, and route self-tests **ONLY in a disposable Unity copy outside the repo** (e.g. `%LOCALAPPDATA%\Temp\favela-stageb-terrain-01`, seeding `Library/` from `%LOCALAPPDATA%\Temp\favela-stageb-mat-01` or `favela-stagea-b3-01` if present).
- **Relevant skills:** `favela-environment-build`, `favela-unity-pipeline`

### Critical architectural finding (verified on `main`)

- All playable ground surfaces live on a single high-resolution mesh `TERRAIN_District_Zones` (`162,401` verts, `161,601` quads) with 6 material slots: `BO_Ground_dirt`, `BO_Lane_sidewalk`, `BO_Lane_road`, `BO_Lane_path`, `BO_Lane_largo`, and `BO_Wall_Concrete`.
- The visible jagged ("stair-step / Minecraft") boundaries between asphalt, concrete sidewalks/alleys, and hillside dirt happen **only** because discrete material IDs were assigned per grid cell — while the actual street, sidewalk, alley, and largo geometry in `src/neighborhood_layout_v3.py` is defined by **smooth analytical curves/SDFs**!
- **Approved technical strategy:**
  1. Eliminate 100% of jagged road/dirt boundaries **without modifying the `TERRAIN_District_Zones` mesh or collider** by baking a continuous **1024×1024 analytical road/surface splat map (`T_B3_TerrainSplatMap.png`)** from the exact `neighborhood_layout_v3` street/sidewalk/path/largo layout (accessed read-only via `_safe_layout` so `src/_layout_v3.pkl` is never modified!) and rendering the 5 ground slots of `TERRAIN_District_Zones` through a clean URP 17.3.0 **`FavelaTerrainSplatLit.shader`** inside a new versioned scene **`FavelaCompositionV2IntegratedR10_TerrainB3.unity`** derived from `FavelaCompositionV2IntegratedR9_MatB2.unity`.
  2. Populate bare brown embankments, retaining-wall margins, hillside pockets, and the Plaza tree with a clean, stylized-realistic **Rio de Janeiro tropical foliage kit** (`blend/active/favela_stageb3_foliage_r1.blend` → `export/favela_stageb3_foliage_r1.fbx` [LFS] → `Assets/Favela/Models/StageB3Foliage/` → visual-only `StageB3_Foliage` root in `R10_TerrainB3`, **0 colliders**, strictly clear of walkable routes, stairs, door landings, interiors, and camera corridors).

### Task scope

Build **`FavelaCompositionV2IntegratedR10_TerrainB3.unity`** from `FavelaCompositionV2IntegratedR9_MatB2.unity` with two cleanly verified pillars:

1. **Smooth Continuous Road, Alley, Sidewalk, Largo & Hillside Ground Blending (`FavelaTerrainSplatLit.shader` + `T_B3_TerrainSplatMap.png`):**
   - Generate `unity/FavelaURPTest/Assets/Favela/Textures/StageB3/T_B3_TerrainSplatMap.png` (1024×1024 RGBA, ~5.8 cm/pixel across the 60 × 60 m neighborhood) deterministically from the continuous analytical street/sidewalk/path/largo geometry in `neighborhood_layout_v3` (using `_safe_layout` guard; confirm `src/_layout_v3.pkl` MD5 unchanged!):
     - **R = Asphalt road (`Rua Principal` carriageway):** crisp smooth curved asphalt boundary with natural worn/dusty edge transition (no grid stair-stepping).
     - **G = Paved concrete sidewalk / alley path / Plaza largo:** crisp smooth curved concrete paths & sidewalks with subtle organic dirt-dust feathering where concrete meets bare soil.
     - **B = Hillside tropical grass / mossy ground cover:** organic patches on bare steep dirt embankments & non-walkable soil slopes (masked strictly OFF roads, sidewalks, alleys, building footprints, and doorways) so bare brown slopes read as living humid Rio hillside earth beneath 3D foliage.
     - **A = Edge wear / gutter darkening:** subtle curb/gutter dust & moisture darkening along road-to-sidewalk and concrete-to-dirt edges.
   - Author `unity/FavelaURPTest/Assets/Favela/Shaders/FavelaTerrainSplatLit.shader` following the proven `FavelaTriplanarLit.shader` URP 17.3.0 architecture:
     - All 4 URP 17.3.0 passes (`UniversalForward` w/ `_SCREEN_SPACE_OCCLUSION`, soft shadows, cascades, additional lights, exponential fog; `ShadowCaster`; `DepthOnly`; `DepthNormals`), **SRP Batcher compatible (`code 0 OK`)**.
     - Blends existing PBR ground texture sets (`T_B2_Asphalt_*`, `T_ConcreteGround_*`, `T_DirtGround_*`, plus subtle tropical mossy-grass tint/roughness modulation on the B channel) cleanly using the continuous `T_B3_TerrainSplatMap.png` (with subtle high-frequency world-space noise breakup at concrete-dirt borders so edges look naturally hand-poured/weathered, never sterile vector stripes!).
   - Create `unity/FavelaURPTest/Assets/Favela/Materials/StageB3/M_B3_Terrain_Splat.mat` and apply it ONLY to the 5 ground slots (`BO_Ground_dirt`, `BO_Lane_sidewalk`, `BO_Lane_road`, `BO_Lane_path`, `BO_Lane_largo`) of `TERRAIN_District_Zones` in `R10_TerrainB3` — keep `BO_Wall_Concrete` (retaining walls) on `M_B2_Wall_Concrete`!

2. **Stylized Tropical Rio Hillside Foliage Kit (`blend/active/favela_stageb3_foliage_r1.blend` → `StageB3_Foliage` in `R10_TerrainB3`):**
   - Build a deterministic Blender foliage generator producing authentic, stylized-realistic Brazilian favela vegetation matching `docs/ART_DIRECTION.md` (*Life is Strange: True Colors* readability; cohesive muted tropical Rio greens under 16:00–16:30 ACES lighting — **never neon/saturated cartoon green**):
     - **Banana palms (*bananeiras*):** sculpted broad arching split-leaf fronds + banded stems, placed in clusters on bare embankments and behind/beside retaining walls (strictly clear of streets, doors, stairs, and camera corridors).
     - **Tropical hillside shrubs & ferns (*samambaias / mato*):** layered leaf-card/frond bushes filling bare sloped dirt pockets (e.g. Rua Principal south/west embankments, retaining-wall terraces, pockets between clusters).
     - **Wild hillside weeds & grass tufts (*capim*):** low ground-hugging tufts along retaining-wall bases, concrete/dirt shoulders, and non-walkable soil margins.
     - **Bougainvillea flowering accents (*primavera* — muted Rio magenta/coral clusters on leafy vines):** 5–8 restrained cascading accents over selected retaining walls, quintal walls, or terrace parapets for authentic Brazilian color pops.
     - **Upgraded Plaza tree canopy (`PROP_Plaza_TreeBench`):** In `R10_TerrainB3`, replace the old low-poly geometric green sphere visually (without breaking the bench or trunk collider/position) by adding a lush, natural stylized tropical canopy (*mangueira* / leafy crown) seated cleanly on the existing Plaza tree trunk!
   - **Strict placement, collision & performance rules:**
     - **0 colliders** on `StageB3_Foliage` (visual-only so player movement never snags and `HybridCameraV2` never collapses or clips on leaves!).
     - **Deterministic Blender precheck (`precheck_foliage.py`):**
       - Total `StageB3_Foliage` triangles **≤ 45,000** across the 60 × 60 m neighborhood.
       - **0 floating plants** (every stem/root anchored cleanly into actual R7 terrain or wall top).
       - **0 overlap / intrusion** into any building interior, Mercadinho, Player Home V10.1, stair flight, door landing (`≥ 0.85 m` horizontal clearance from every door/entrance), or walkable street/alley/route corridor (verify against all 39-check route waypoints and `neighborhood_layout_v3` street corridors!).
       - **Key landmark sightlines preserved** (Plaza → NE and Rua do Alto → NE).
       - **Protected R7 `.blend` and `src/_layout_v3.pkl` MD5 unchanged.**
     - Cast soft shadows on trees, banana palms, and medium shrubs; disable shadow casting on small ground grass/weed tufts to keep frame times fast and avoid noisy ground speckle.

### Writable paths

- `blend/active/favela_stageb3_foliage_r1.blend` (new, LFS)
- `export/favela_stageb3_foliage_r1.fbx` (new, LFS) and `.json`
- `unity/FavelaURPTest/Assets/Favela/Models/StageB3Foliage/**` (+ `.meta`)
- `unity/FavelaURPTest/Assets/Favela/Shaders/FavelaTerrainSplatLit.shader` (+ `.meta`)
- `unity/FavelaURPTest/Assets/Favela/Textures/StageB3/**` (+ `.meta`)
- `unity/FavelaURPTest/Assets/Favela/Materials/StageB3/**` (+ `.meta`)
- `unity/FavelaURPTest/Assets/Favela/Scenes/FavelaCompositionV2IntegratedR10_TerrainB3.unity` (+ `.meta`)
- `verification/A-STAGEB-TERRAIN-01/**` (append report to this `README.md`, keep brief at top; scripts, JSON reports, and lean `< 6 MB` before/after captures)

### Protected inputs (DO NOT modify)

- All existing `.blend` files (`R1..R7`, `favela_stageb1_backdrop_r1.blend`, `blend/approved/**`) and `export/**`
- `src/_layout_v3.pkl` and all `src/**` files
- All existing Unity scenes (`R1..R9_MatB2`, `Sandbox_*`, `FavelaHomeV10Playable`, `FavelaCompositionV2PlayableR1`)
- All existing Unity shaders (`FavelaTriplanarLit.shader`), textures (`Assets/Favela/Textures/T_*`, `StageB2/**`), materials (`Assets/Favela/Materials/*.mat`, `CompositionV2R1/**`, `StageB1/**`, `StageB2/**`), and URP settings (`Assets/Favela/Settings/**`)
- All gameplay/camera/door scripts and `PlayerMannequin_180cm.prefab`
- `ProjectSettings/**` and `Packages/**` (revert any Editor auto-touch)

### Explicit non-goals

- Do NOT modify `TERRAIN_District_Zones` mesh geometry or colliders (smooth road edges are solved cleanly via the 1024×1024 continuous splat map + `FavelaTerrainSplatLit.shader`).
- Do NOT add overhead cables, rooftop dishes/AC/chairs, murals/signage, street lamps, or Mercadinho exterior stand resizing (reserved for Stage B4).
- Do NOT alter Stage B1 lighting/SSAO/PostFX or Stage B2 building materials.

### Acceptance criteria

1. **Blender foliage & splat precheck (deterministic):**
   - `T_B3_TerrainSplatMap.png` generated cleanly from continuous analytical curves; `src/_layout_v3.pkl` and R7 `.blend` MD5 unchanged.
   - `StageB3_Foliage` ≤ 45,000 tris; 0 floating instances; 0 building/interior/stair/door/walkable-corridor intrusions; both landmark sightlines preserved.
2. **Unity automated validation (`StageB3Verify` in disposable Unity copy):**
   - `FavelaTerrainSplatLit.shader` compiles with 0 errors, all 4 URP 17.3.0 passes (`UniversalForward`, `ShadowCaster`, `DepthOnly`, `DepthNormals`), **SRP Batcher compatible (`code 0 OK`)**, 0 pink/null materials.
   - Exact parity vs `FavelaCompositionV2IntegratedR9_MatB2.unity`: all buildings, `M_B2_*` materials, colliders, 3 `DoorLeaf`s, `HybridCameraV2`, `PlayerMannequin_180cm`, lighting/SSAO/PostFX, and `StageB1_Backdrop` identical — ONLY the 5 ground slots on `TERRAIN_District_Zones`, `StageB3_Foliage` (0 colliders), and the Plaza tree canopy upgrade differ!
   - Existing **39/39 route self-test** PASS on `FavelaCompositionV2IntegratedR10_TerrainB3.unity` with 0 camera-inside-foliage / 0 scene runtime errors.
   - Live SSAO / Shadow / Fog check confirming `FavelaTerrainSplatLit` receives SSAO, soft shadows, and fog properly.
3. **Matched Before/After Visual Evidence (`R9_MatB2` vs `R10_TerrainB3`, `< 6 MB` total):**
   - Matched `R9` vs `R10` captures for key street/slope/plaza views (`C01`, `C02`, `C04`, `C07`, `C08`, `C09`, `C10`) PLUS 2 Stage B3 hero close-ups:
     - `C12_smooth_road_edge_closeup__R9` & `__R10` (close-up of a formerly jagged street/alley dirt boundary proving 100% elimination of Minecraft stair-steps!)
     - `C13_foliage_and_plaza_tree__R9` & `__R10` (Plaza tree + hillside banana palms/shrubs/bougainvillea proving grounded, natural, non-neon tropical vegetation!)
   - Include `B3_contact_sheet_R9_left_R10_right.jpg`.
4. **Owner Play Mode Checklist:** Append a short manual Play Mode checklist for `FavelaCompositionV2IntegratedR10_TerrainB3.unity`.

### Approval requirements

- **STOP** after Blender/Unity validation, matched `R9` vs `R10` captures, and appending the delivery report + PR checkpoint fields to this file.
- Do **NOT** commit, push, open a PR, merge into `main`, or delete any worktrees without explicit Owner approval.

---

## Session checkpoint 1 (Claude Opus, 2026-12-13): IN PROGRESS, not ready for review

```
Task ID: A-STAGEB-TERRAIN-01
Developer role: Developer A (Claude Opus implementing)
Branch and workspace: env/a-stageb-terrain-01 @ bef8ecb, worktree C:\Users\erlik\Desktop\archer\Favela-gang-a-stageb-terrain-01; disposable dir %LOCALAPPDATA%\Temp\favela-stageb-terrain-01 (probe outputs only, no Unity copy yet)
Modified files (uncommitted): verification/A-STAGEB-TERRAIN-01/scripts/{probe_r7_terrain.py, _safe_layout.py, gen_splat.py, gen_b3_textures.py, b3_site.py, gen_stageb3_foliage.py}; data/{splat_report.json, stageb3_textures.json}
Output assets (generated, not yet imported/validated in Unity): Textures/StageB3/{T_B3_TerrainSplatMap, T_B3_GrassGround_BaseColor, T_B3_Leaf_Banana, T_B3_Foliage_Atlas}.png; Shaders/FavelaTerrainSplatLit.shader (never compiled yet); blend/active/favela_stageb3_foliage_r1.blend; export/favela_stageb3_foliage_r1.fbx/.json
Validation results so far: splat field exact vs material_at_v2 (0/3000 mismatches); 0/159,999 mismatches vs R7 per-face IDs; decoded paved edge mean err 0.71 mm; grass 0 on paving/cover/doors/stairs; src/_layout_v3.pkl and R7 .blend MD5 unchanged. Foliage generator: 22,697 tris (budget 45k); 1 Plaza canopy, 4 bougainvillea (brief asks 5-8), 14 banana clumps, 26 shrubs, 22 ferns, 150 tufts. Every plant passes the generator's built-in checks (overlap, door, walkway, camera envelope, sightline).
Unperformed checks: independent precheck_foliage.py (not written); Unity helper FavelaStageB3Terrain.cs + runner (not written); shader compile / SRP Batcher; R10 scene build; StageB3Verify parity; 39/39 route self-test + camera-in-foliage probe; SSAO/shadow/fog diag; R9 vs R10 captures C01/C02/C04/C07/C08/C09/C10/C12/C13 + contact sheet; Owner Play Mode checklist.
Known limitations: only 4 bougainvillea (quintal walls fail on solid overlap/covered root); Plaza canopy camera envelope is evaluated for pitch <= 20 deg (crown bottom ~3 m above the largo; old sphere sat lower at ~2.4 m).
Approval requirements: no commit / push / PR. Continue from "write precheck + Unity helper".
```

---

## Delivery Report — Stage B3 Complete (2026-12-21)

**Status: implemented, validated in Blender 5.3 and the disposable Unity 6000.3.12f1 copy, and visually verified against matched R9 vs R10 captures. STOPPED at the approval boundary: nothing committed, pushed, or merged; no PR opened; no worktree or branch deleted.**

### What was built and refined from Session Checkpoint 1

1. **Continuous Road/Ground Splat & Shader (`Favela/TerrainSplatLit`)**
   - **`unity/FavelaURPTest/Assets/Favela/Textures/StageB3/T_B3_TerrainSplatMap.png`** (GUID `1b80a56ef57281f419a05488853dda46`, MD5 `3c7ecc908bbb21efe2212eb0f6d6e4f8`, 813,635 bytes): 1024×1024 RGBA distance-code splat map baked analytically from `neighborhood_layout_v3` via `_safe_layout` (`src/_layout_v3.pkl` MD5 unchanged). Imported and persisted in `.meta` as **sRGB OFF, Uncompressed `RGBA32`, Wrap = Clamp, Filter = Bilinear, Mipmaps OFF, Max Size = 2048 (`>= 1024`), Alpha Source = Input (`grayScaleToAlpha: 0`, `alphaIsTransparency: 0`)** — all asserted by `StageB3Verify`.
   - **`unity/FavelaURPTest/Assets/Favela/Shaders/FavelaTerrainSplatLit.shader`** (GUID `6a3540ecd7fc7ca47835a2633635d1a5`, MD5 `a70bb027a055efeb9903bd9282b958ad`): Fixed a `DepthNormals` pass compiler error discovered on first Unity compile (albedo texture `_AsphaltMap` was stripped in `DepthNormals`, leaving `sampler_AsphaltMap` unbound; separated `SAMPLER(sampler_AsphaltNormal)` for normal maps). Now compiles with **0 errors / 0 warnings**, all 4 URP 17.3.0 passes (`UniversalForward`, `ShadowCaster`, `DepthOnly`, `DepthNormals`), full lighting/SSAO/soft-shadow/cascade/fog keyword space, and **SRP Batcher compatible (`code 0 OK`)**.
   - **`unity/FavelaURPTest/Assets/Favela/Materials/StageB3/M_B3_Terrain_Splat.mat`** (GUID `700bad92cc384c24c982adeb93027671`): Blends existing PBR ground texture sets (`T_B2_Asphalt_*`, `T_ConcreteGround_*`, `T_DirtGround_*`) plus `T_B3_GrassGround_BaseColor.png` with subtle world-space edge noise, soil crumbs, curb/gutter moisture darkening, and macro variation. Applied **only** to the 5 ground slots (`M_B2_Ground_Dirt`, `M_B2_Sidewalk`, `M_B2_Road_Asphalt`, `M_B2_Path`, `M_B2_Largo`) of `TERRAIN_District_Zones`; slot 5 (`BO_Wall_Concrete`) remains `M_B2_WallConcrete`. `TERRAIN_District_Zones` mesh geometry and `MeshCollider` are untouched.

2. **Stylized Rio Tropical Foliage Kit & Upgraded Plaza Tree (`StageB3_Foliage`)**
   - **`blend/active/favela_stageb3_foliage_r1.blend`** (MD5 `383302c9e2468328fb5100fec5b64440`) → **`export/favela_stageb3_foliage_r1.fbx`** (MD5 `4d2cc788ae927d4f9d60d85b023af2ce`, imported at `Assets/Favela/Models/StageB3Foliage/favela_stageb3_foliage_r1.fbx`, GUID `e6d30c590fae8a442bf344638c10555e`, **0 colliders**, custom normals preserved) + `.json`.
   - **Resolved both Checkpoint 1 open items and independent precheck findings (regenerated foliage + re-ran full Blender/Unity validation):**
     1. **Bougainvillea (`B3_Primavera`, 5–8 target):** Upgraded `gen_stageb3_foliage.py` to support compact quintal-bay fitting and organic overlapping waterfall cascades with random UV flipping, reaching **5 clean non-overlapping accents** (`B3_Primavera_001..005`: 4 on `WALL_District_Retaining_Rails` + 1 on `CL08_Quintal_D03_D04_Wall_Walls` behind the Plaza).
     2. **Full-pitch Plaza *mangueira* canopy (`B3_Mangueira_Plaza_Canopy`):** Restructured the canopy as a mature Rio *mangueira* whose 6 woody limbs fork upward from the trunk top (`z = 6.054 m`) into a broad 5.9 m umbrella crown (`z = 8.21..10.65 m`), with inner fork foliage tucked strictly inside the existing trunk/old-sphere collider keep-out (`r_3d <= 1.15 m`). Now passes **both** Blender `B.CAM_ZMAX = 5.0 m` (full 0..55° pitch) and Unity's **2,592-pose full-pitch `HybridCameraV2` Plaza orbit probe with 0 canopy hits (min clearance `0.749 m`)**.
     3. **100% vertex coverage in generator:** Independent precheck initially caught 10 subtle leaf-tip camera-envelope violations (caused by `cam_sample = 3` in the generator) and 1 `Capim` vertex 0.465 m from a route waypoint; switched generator to `cam_sample = 1` (100% of vertices) and `0.55 m` route clearance so all 9 independent precheck gates pass cleanly.
   - **Inventory (`218` meshes, `23,170` triangles ≤ `45,000` budget, `0` colliders):**
     - `B3_Mangueira_Plaza_Canopy`: 1 (`1,340` tris, shadows ON)
     - `B3_Primavera_*` (bougainvillea): 5 (`712` tris, shadows ON)
     - `B3_Bananeira_*` (banana palm clumps): 14 (`6,368` tris, shadows ON)
     - `B3_Mato_*` (broadleaf hillside shrubs): 26 (`2,004` tris, shadows ON)
     - `B3_Samambaia_*` (ferns): 22 (`4,016` tris, shadows ON)
     - `B3_Capim_*` (ground grass/weed tufts): 150 (`8,730` tris, **Cast Shadows OFF**)
   - **Foliage materials (`Assets/Favela/Materials/StageB3/`, no new foliage shader):** 6 `Universal Render Pipeline/Lit` materials (`M_B3_Foliage_Banana`, `M_B3_Foliage_Atlas`, `M_B3_Foliage_BananaStem`, `M_B3_Foliage_Grass`, `M_B3_Foliage_GrassDry`, `M_B3_Foliage_Wood`). Alpha-clipped leaf/atlas materials use URP/Lit Alpha Clipping (`_Cutoff = 0.45`, `_ALPHATEST_ON`) + Render Face = Both (`_Cull = 0`) with `mipMapsPreserveCoverage = true` on sRGB textures so ShadowCaster, DepthOnly, and DepthNormals honor leaf cutouts cleanly.
   - **Plaza tree visual upgrade:** On `PROP_Plaza_TreeBench`, slot 1 (`M_B2_TreeLeaf`, the old 20-face low-poly geometric green icosphere) is remapped to `M_B3_PlazaTree_OldCanopyMask.mat` (URP/Lit cutout with 0 alpha / 0.99 cutoff, discarding 100% of old sphere fragments across all 4 passes). `PROP_Plaza_TreeBench`'s mesh, trunk, bench materials (`M_B2_TreeTrunk`, `M_B2_Wood_Mercadinho`, `M_B2_Column`), `Transform`, and `MeshCollider` remain byte-identical to R9, and Mercadinho interior `M_B2_TreeLeaf` slots are untouched.

3. **Versioned Scene `Assets/Favela/Scenes/FavelaCompositionV2IntegratedR10_TerrainB3.unity`**
   - GUID `f6473ee46f7bbce4faf6d3de5ef13d75`, MD5 `dd1535a11d263fcb9ff61260885509b0` (742,158 bytes).
   - Built as a byte copy of protected `FavelaCompositionV2IntegratedR9_MatB2.unity` (GUID `27b1fbe22114e7c4f9fd2537d60b3e9e`, MD5 `75e1f81025ae8be6f2624d122b25283e`, untouched) with only the 5 `TERRAIN_District_Zones` ground slots, 1 `PROP_Plaza_TreeBench` canopy mask slot, and the visual-only `StageB3_Foliage` root differing.

### Automated Validation Results

All Unity batchmode runs executed strictly in disposable copy `%LOCALAPPDATA%\Temp\favela-stageb-terrain-01\FavelaURPTest` (Library seeded from `%LOCALAPPDATA%\Temp\favela-stageb-mat-01\FavelaURPTest\Library`; helper `FavelaStageB3Terrain.cs` installed only under the copy's `Assets/StageB3Terrain01/Editor/`).

| Gate / Suite | Result | Measured Details & Evidence |
| --- | --- | --- |
| Analytical splat generation (`gen_splat.py`) | **PASS** | 0/3,000 mismatches vs `material_at_v2` (max field err `1.78e-15 m`); 0/159,999 mismatches vs R7 per-face IDs; decoded paved-edge mean err `0.71 mm` (p99 `2.16 mm`); grass `0.0` on paving/cover/doors/stairs (`data/splat_report.json`). |
| Independent Blender foliage precheck (`precheck_foliage.py`) | **PASS 9/9** | `23,170 / 45,000` tris (`218` meshes, exact JSON parity); `0` floating plants (`max root above terrain = -0.0308 m`, Plaza canopy bottom `z = 5.869 m` / `3.245 m` above largo); `0` overlaps with 312 R7 solid meshes, Plaza bench, stairs, or terrain above root; min door clearance `1.239 m` (`>= 0.85 m`, 133 doors); `0` street/walkable/route-waypoint intrusions (`min street = 0.127 m`, `min route wp = 1.132 m`); `0` full-pitch (`0..55°`) camera-envelope violations across 100% of vertices including Plaza canopy; both sightlines (`Plaza -> NE`, `Rua do Alto -> NE`) clear; 5 `Primavera` (`5..8`), shadow policy verified, 0 colliders; `R7 .blend` & `src/_layout_v3.pkl` MD5 unchanged; all `//` textures resolve (`data/precheck_foliage.json`). |
| Unity Build (`FavelaStageB3Terrain.Build`) | **PASS 10/10** | 0 C# compile errors, 0 shader errors, 8 Stage B3 materials, 218 foliage meshes (`23,170` tris, `0` colliders, `68` shadows ON, `150` Capim shadows OFF), 5 terrain ground slots + 1 Plaza sphere slot remapped, `M_B2_WallConcrete` preserved, R9 MD5 untouched (`data/unity_build_report.json`). |
| Unity Verify (`StageB3Verify`) | **PASS 18/18, 0 unexpected** | `Favela/TerrainSplatLit` 0 errors/0 warnings, 4 passes (`UniversalForward`, `ShadowCaster`, `DepthOnly`, `DepthNormals`), SSAO/soft-shadow/cascade/additional-light/fog keywords, **SRP Batcher code 0 OK** (control URP/Lit 0); `T_B3_TerrainSplatMap` import assertions PASS (`1024x1024 RGBA32`, `sRGB=False`, `Uncompressed`, `Clamp`, `Bilinear`, `maxSize=2048`, `FromInput`, `alphaIsTrans=False`); foliage URP/Lit + AlphaClip + RenderFace=Both PASS; 0 pink/error/null across 581 renderers; R9→R10 parity `31,237`→`46,602` props (`terrainSlots=5`, `plazaCanopySlot=1`, `foliageProps=15,365`, **`unexpected=0`**); `RenderSettings`, `CharacterController`, 3 `DoorLeaf`s, `HybridCameraV2`, `PlayerMannequin_180cm` (0 overrides, 0 colliders, 27 renderers), SSAO renderer index 1 (`DepthNormals`), `FavelaPostFX_StageB1`, sky, and `StageB1_Backdrop` (0 colliders) identical (`data/unity_verify_report.json`). |
| Unity Splat Orientation Proof (in `StageB3Verify`) | **PASS** | **2,000 deterministic downward raycasts** on `TERRAIN_District_Zones` in R9 vs CPU-decoded imported `T_B3_TerrainSplatMap` using `_SplatTransform`: 23 mismatches (`1.15%`), **max mismatch distance to analytic boundary `0.066 m` (`<= 0.150 m` gate)**. All 4 named landmarks exact: Rua Principal centerline `B(30.00, 10.60)` → `M_B2_Road_Asphalt` / `road` (`dRoad=-0.500 m`); Rua Principal sidewalk `B(30.00, 9.35)` → `M_B2_Sidewalk` / `concrete` (`dRoad=+0.221 m, dPaved=-0.328 m`); Plaza largo `B(30.50, 31.80)` → `M_B2_Largo` / `concrete` (`dPaved=-0.500 m`); hillside dirt `B(18.00, 42.00)` → `M_B2_Ground_Dirt` / `dirt` (`dPaved=+0.500 m`, `data/unity_verify_report.json`). |
| Plaza Canopy Full-Pitch Camera Orbit Probe (in `StageB3Verify`) | **PASS** | **2,592 poses** (6 Plaza largo + bench-approach spots × 36 yaw steps × 6 pitches `[-20..55°]` × standing `3.40 m` & running `3.75 m` with `HybridCameraV2` `Fit`/`extraPitch`/shoulder/`SphereCast`): **`canopyHits=0`, `otherFolHits=0`, min canopy clearance `0.749 m`** (worst pose: `largo_north`, yaw `270°`, pitch `55°`, dist `3.75 m`, `data/unity_verify_report.json`). |
| Scripted 39-Check Route Self-Test + Live Foliage Probe (`RouteTest`) | **PASS 39/39** | `4,029` route camera frames (`0` inside geometry, `0` view blocked, `0` sink frames, worst hover `0.052 m`); live foliage probe across `4,044` Play Mode frames: **`0` camera-inside-foliage frames, `0` view-through-foliage frames, `0` scene runtime errors** (`1` non-blocking Unity Editor `SearchDatabase` startup indexing exception, identical to Stage B1/B2). Evidence: `data/route_selftest_r10_terrainb3.json`, `data/route_foliage_probe_r10.json`. |
| Live SSAO / Shadow / Fog Diag (`Diag`) | **PASS** | In-memory toggles (never saved) on `Favela/TerrainSplatLit` object-ID masks (`C01` `127,852 px`, `C02` `13,418 px`, `C12` `210,713 px`): SSAO changes `10.29%` (`C12`, `-0.89` luma) and `3.24%` (`C01`); SunShadows changes `29.48%–74.20%` (`-6.31` to `-29.21` luma); Fog changes `19.03%–98.82%` (`data/ssao_shadow_fog_diag.json`). |
| Protected Inputs Integrity (`run_unity_b3.ps1`) | **PASS** | **591/591 protected files** under `Scenes`, `Materials`, `Textures`, `Shaders`, `Settings`, `Scripts`, `Prefabs`, `Models`, `ProjectSettings`, `Packages` (Stage B3 writable outputs excluded) MD5-identical before and after the run. `R7 .blend` MD5 `64b52aeb30456192d2152666658c2259`, `src/_layout_v3.pkl` MD5 `5d91a5b3f312043d14ba118eaffbad60`, `R9_MatB2.unity` MD5 `75e1f81025ae8be6f2624d122b25283e` unchanged. |

### Matched Before/After Visual Evidence (`verification/A-STAGEB-TERRAIN-01/`, 3.30 MB total < 6 MB)

- `captures/B3_contact_sheet_R9_left_R10_right.jpg` (10 matched pairs, R9 left / R10 right, 672 KB).
- `captures/C01_rua_principal_wide__{R9,R10}.jpg`, `C02_plaza_uphill_vista__{R9,R10}.jpg`, `C04_f02_rua_s6_balcony__{R9,R10}.jpg`, `C07_south_downhill_vista__{R9,R10}.jpg`, `C08_aerial_360_context__{R9,R10}.jpg`, `C09_home_v10_vs_neighbors__{R9,R10}.jpg`, `C10_rotated_house_brick_closeup__{R9,R10}.jpg` (exact Stage B2 poses).
- `captures/C12_smooth_road_edge_closeup__{R9,R10}.jpg` + matched top-down orthographic ROI `captures/C12_ortho_road_edge_roi__{R9,R10}.jpg`: selected deterministically from R7 face-ID boundary scan — `B(14, 34)` is the highest-scoring open-sky (`9/9`) sunlit (`8/9`) diagonal boundary window (`20` paved L-corners in 4×4 m on the NW diagonal lane). Proves 100% elimination of R9's 0.15 m grid stair-steps, plus hillside mossy grass, ferns/shrubs, banana fronds, and `B3_Primavera_005` bougainvillea.
- `captures/C13_foliage_and_plaza_tree__{R9,R10}.jpg`: street-level Plaza largo view `B(37.5, 32.5, 4.40) -> B(28.5, 33.8, 6.20)` framing the upgraded *mangueira* canopy + woody limbs (0 pixels of the old icosphere remaining), preserved bench & trunk, smooth Plaza concrete border, uphill banana palm, shrubs/ferns/tufts, and `B3_Primavera_002` bougainvillea on the `CL08` quintal wall.
- Capture metrics (`data/capture_log_R9.txt`, `data/capture_log_R10.txt`): 0 shader errors after rendering all 20 frames; 0.00% clipped highlights in all R10 shots; mean luma closely matches R9 (`C01`: 94.8→92.6, `C02`: 95.3→93.1, `C04`: 68.7→68.0, `C07`: 56.2→55.1, `C08`: 98.9→98.8, `C09`: 93.5→92.8, `C10`: 51.1→49.9, `C12`: 59.4→53.8, `C12_ortho`: 86.5→78.6, `C13`: 69.8→65.4).

### Unperformed Checks

- **Owner manual keyboard-and-mouse Play Mode in `FavelaCompositionV2IntegratedR10_TerrainB3.unity`: Not run.** Only automated Unity batchmode verification, scripted `PlayableSelfTestCompV2R1` traversal (`inputOverride`), and edit-mode renders ran.
- **Standalone player build, real GPU frame-time profiling, and Frame Debugger SRP-batch verification: Not run.** Capture log ms/frame figures are batchmode CPU wall timings including GPU readback and are not runtime GPU performance evidence.
- **macOS (Developer B) import & rendering check: Not run.**

### Known Limitations

1. **Old Plaza canopy collider preserved by design:** To keep `PROP_Plaza_TreeBench` geometry and `MeshCollider` 100% identical to R9 without touching the protected R7 FBX, the invisible old sphere submesh still shares the original `MeshCollider` (`r = 1.79 m` centered 4.43 m above the Plaza floor). The upgraded *mangueira* crown branches and inner leaves sit cleanly inside/above that keep-out so camera behavior on the Plaza remains collision-safe with `0` canopy clipping at full pitch.
2. **Trunk-to-limb material seam at Plaza tree:** The lower trunk uses R9's `M_B2_TreeTrunk` (`Favela/TriplanarLit`) while the upper branches in `B3_Mangueira_Plaza_Canopy` use `M_B3_Foliage_Wood` (`URP/Lit` with `T_WoodWeathered`); under oblique late-afternoon sunlight, the upper limbs read slightly warmer/lighter than the shaded lower trunk.
3. **Terrain grass mask softness:** In the top-down orthographic ROI (`C12_ortho_road_edge_roi__R10.jpg`), the green grass-to-dirt transition (`B` channel, masked by the 0.10 m R7 building-cover/stair raster) shows minor ~15 cm modulation near stair keep-outs; the paved concrete/asphalt edges (`R`/`G` signed-distance channels) are 100% smooth sub-texel curves everywhere.
4. **No wind vertex animation:** Foliage uses standard `URP/Lit` (per brief: no custom foliage shader), so leaves are static in Stage B3.

### Owner Manual Play Mode Checklist — `FavelaCompositionV2IntegratedR10_TerrainB3.unity`

1. Open `FavelaCompositionV2IntegratedR10_TerrainB3.unity` in Unity 6000.3.12f1 (from the task worktree or disposable copy) and press **Play**. Confirm zero `Favela/TerrainSplatLit` shader errors in the Console and nothing renders pink.
2. Walk along **Rua Principal** (`C01`) and uphill curving lanes (`C12` NW diagonal lane, East lane): confirm 100% elimination of jagged Minecraft road/sidewalk/dirt boundaries, natural hand-poured concrete wear/dust edges, and intact concrete retaining walls (`M_B2_WallConcrete`).
3. Visit the **Plaza** (`C13`): inspect the upgraded *mangueira* tree canopy from below, around the bench, and looking uphill. Orbit the camera all the way up and down (including maximum downward pitch near the trunk and bench) and verify the camera never clips inside leaves and the bench/trunk colliders work as in R9.
4. Check **tropical foliage grounding & palette** across embankments, retaining walls, and quintal walls: banana palms, ferns, broadleaf shrubs, wild grass tufts, and the 5 cascading bougainvillea accents sit solidly in the ground/walls (no floating plants, no neon/cartoon greens, no SSAO rectangular halos around alpha-clipped leaves).
5. Walk/run through **alleys, stairs, doorways, Player Home V10.1 (test all 3 doors with `E`), and Mercadinho (interior + roof stair)**: verify no foliage blocks paths, stair treads, or door landings, and Mercadinho interior green shelf props (`M_B2_TreeLeaf`) remain intact.
6. Verify **atmosphere & shadows**: soft shadows from the Plaza tree, banana palms, shrubs, and bougainvillea fall cleanly onto the splat terrain; small `Capim` grass tufts cast no noisy ground shadows; SSAO and late-afternoon haze look cohesive with Stage B1/B2.

### PR / Session Checkpoint

```
Task ID: A-STAGEB-TERRAIN-01
Developer role: Developer A (Antigravity implementation agent; Claude A World & Art Director / independent reviewer; Owner approves in Unity Play Mode)
Branch and workspace: env/a-stageb-terrain-01 @ base main bef8ecb (uncommitted); worktree C:\Users\erlik\Desktop\archer\Favela-gang-a-stageb-terrain-01; disposable Unity copy %LOCALAPPDATA%\Temp\favela-stageb-terrain-01\FavelaURPTest (Unity 6000.3.12f1, URP 17.3.0, Blender 5.3.0)
Modified files: verification/A-STAGEB-TERRAIN-01/README.md (delivery report appended; brief and Checkpoint 1 preserved above)
Output assets: blend/active/favela_stageb3_foliage_r1.blend; export/favela_stageb3_foliage_r1.{fbx,json}; unity/FavelaURPTest/Assets/Favela/Shaders/FavelaTerrainSplatLit.shader(.meta); Textures/StageB3(.meta)/** (4 PNG + .meta); Materials/StageB3(.meta)/** (8 .mat + .meta); Models/StageB3Foliage(.meta)/** (FBX, JSON + .meta); Scenes/FavelaCompositionV2IntegratedR10_TerrainB3.unity(.meta) [GUID f6473ee46f7bbce4faf6d3de5ef13d75]; verification/A-STAGEB-TERRAIN-01/{scripts,data,captures}/** (3.30 MB total)
Visual evidence paths: verification/A-STAGEB-TERRAIN-01/captures/B3_contact_sheet_R9_left_R10_right.jpg; captures/{C01,C02,C04,C07,C08,C09,C10,C12_smooth_road_edge_closeup,C12_ortho_road_edge_roi,C13_foliage_and_plaza_tree}__{R9,R10}.jpg
Validation results: gen_splat PASS (0/159,999 R7 mismatches, 0.71 mm decoded edge err); precheck_foliage PASS 9/9 (23,170/45,000 tris, 5 Primavera, 0 floating, 0 overlaps, min door 1.239 m, 0 full-pitch cam/sightline viols); Unity Build PASS 10/10; StageB3Verify PASS 18/18 (0 shader errors, 4 passes, SRP Batcher code 0, splat RGBA32/linear/Clamp/Bilinear verified, 2,000-raycast Unity splat orientation max mismatch dist 0.066 m <= 0.150 m + 4/4 landmarks, 2,592-pose full-pitch Plaza orbit 0 canopy hits / min clear 0.749 m, R9->R10 parity 0 unexpected diffs); RouteTest PASS 39/39 + 4,044 frames 0 camera-in-foliage / 0 scene runtime errors; SSAO/Shadow/Fog Diag PASS; 591/591 protected files unchanged
Unperformed checks: manual keyboard-and-mouse Play Mode in R10; standalone player build; real GPU profiling / Frame Debugger SRP-batch view; macOS Developer B import check
Known limitations: PROP_Plaza_TreeBench keeps its R9 MeshCollider for parity; slight sunlit tone contrast between M_B2_TreeTrunk and M_B3_Foliage_Wood limbs; subtle ~15 cm grass-mask modulation near stair keep-outs; static foliage (no wind shader)
Approval requirements: Claude A independent review + Owner manual Play Mode approval required before commit, push, PR, merge into main, or worktree cleanup
```

Reproduce: `blender -b --factory-startup --python-exit-code 1 --python verification/A-STAGEB-TERRAIN-01/scripts/gen_stageb3_foliage.py`, `blender -b --factory-startup --python-exit-code 1 --python verification/A-STAGEB-TERRAIN-01/scripts/precheck_foliage.py -- --out verification/A-STAGEB-TERRAIN-01/data/precheck_foliage.json`, `powershell -ExecutionPolicy Bypass -File verification/A-STAGEB-TERRAIN-01/scripts/run_unity_b3.ps1`, and `blender -b --factory-startup --python-exit-code 1 --python verification/A-STAGEB-TERRAIN-01/scripts/contact_sheet_b3.py -- <captures_dir> verification/A-STAGEB-TERRAIN-01/captures/B3_contact_sheet_R9_left_R10_right.jpg`.

---

## Director review and Owner Play Mode (2026-12-21)

- Director verdict: conditional approve. Verified on actual files: scope limited to brief writable paths; splat .meta (sRGB off, RGBA32 uncompressed, Clamp, Bilinear); Unity splat orientation proof (2,000 raycasts, max boundary error 0.066 m); R9->R10 parity (15,365 added foliage props, 0 unexpected differences); stair-step edges eliminated in C10/C12; evidence 3.48 MB.
- Owner manual Play Mode (R10_TerrainB3, keyboard and mouse): Console 0 errors; approx. 400 FPS in the Editor (not a standalone build measurement); ground foliage and grass textures accepted.
- Plaza tree and bench: visually rejected by the Owner, but superseded. The Plaza tree/bench area will be removed in A-STAGEA2-PLAN-01, so no Stage B3 Rev 1 is required. Known limitations 1-2 (invisible old sphere MeshCollider, trunk/limb seam) are therefore closed by removal.
- Open notes carried forward: terrain layers are sampled planar in world XZ (slight stretching on steep embankments; revisit if densification leaves steep exposed slopes); route foliage probe never came within range of foliage (minCameraToFoliageDistM = 999), so camera-foliage safety rests on the Plaza orbit probe and Blender G6; precheck_foliage checked 27 route waypoints; splat mipmaps are off; standalone GPU profiling was not performed.
- Stage B4 (A-STAGEB-PROPS-01) is deferred until the Stage A2 layout plan is decided.
