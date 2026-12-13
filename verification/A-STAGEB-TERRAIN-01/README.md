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
