# A-R1-SURFACE-01 — R1 surface flicker diagnosis

Diagnosis only. No protected input was edited or saved. All rendering comparisons ran in a disposable Unity copy outside the repository (`%LOCALAPPDATA%\Temp\favela-surface01\FavelaURPTest`), with in-memory mesh and light changes only.

## Session checkpoint

```
Task ID: A-R1-SURFACE-01
Developer role: Claude A, environment and Unity integration
Branch and workspace: env/a-r1-surface-01 in C:\Users\erlik\Desktop\Favela-gang, base 5ca7bab (main), clean before writing
Modified files: verification/A-R1-SURFACE-01/** only (report, scripts, data and ten selected captures)
Output assets: None (no production asset changed)
Visual evidence paths: verification/A-R1-SURFACE-01/captures/ (tracked selection listed below)
Validation results: see "Findings" and "Checks performed"
Unperformed checks: see "Not performed"
Known limitations: see "Limitations"
Approval requirements: owner accepted the diagnosis and approved a separate C1-only production task
```

**Revision and scene:** source `blend/approved/favela_neighborhood_composition_test_v2.blend` (md5 `dbbc540cbca4bdfcd4ea0281bcef0492`, unchanged after the scan). Export `export/unity_comp_v2_playable_r1/Favela_CompositionV2_R1.fbx` (md5 `a87bf834fa878aad5a3c6f65b15a6804`), byte-identical to the tracked Unity copy and to the disposable copy. Scene `unity/FavelaURPTest/Assets/Favela/Scenes/FavelaCompositionV2PlayableR1.unity` (md5 `4dbd3554360f466a47a6e9bd31d45a0a`, same in the disposable copy). Unity 6000.3.12f1, URP 17.3.0, Direct3D11, reversed-Z, D32_SFloat_S8 depth.

**Coordinates.** Blender world metres unless marked. Unity = (−Bx, Bz, −By), from the R1 build report `axisMapping`.

## Findings

| # | Location (owner ref) | Observed symptom | Cause status | Affected object | Earliest stage | Proposed action |
|---|---|---|---|---|---|---|
| C1 | Mercadinho east wall, locked side door beside the roof stair (`owner_door_panel_marketinho.png`) | Door panel flickers between door-brown and wall-ochre, with sawtooth fringes, when the camera moves | **Confirmed: exact-coplanar z-fighting** | `BLD_M1_Mercadinho_Shell`, BO_Door face vs BO_Wall_ochre face | Stage A generator `src/build_neighborhood_stageA.py:502` (`build_market`), carried unchanged into the V2 .blend, FBX and Unity | Move only the door's outer face 5 mm out (X 49.000 → 49.005) |
| C2 | Stage-1 retaining wall, south face, seen from the lower lane (`owner_kaplama_glitch1.png`, `owner_kaplama_glitch2.png`) | Textured dirt band at the wall base, a dashed wavy dark line on the ground, and stair-stepped ground colour edges | **Static seams, not flicker.** No temporal instability reproduced (0.3–1.6 % ROI change per step, the same with dirt hidden or shadows off) | (a) `TERRAIN_Stage1_Dirt_Ground` runs ≈0.8 m south of the wall face; (b) overhead cable shadow; (c) `TERRAIN_District_Zones` per-face material edges | (a)(c) Stage A / Stage-1 sources; (b) Unity hard shadows | (a) Trim the Stage-1 dirt slab's south edge to the wall face. (b)(c) No local action; see notes |
| C3 | V10.1 front door, Entrada (`door-size2.png`) | No flicker reproduced | **Not reproduced.** The facade has exact-coplanar groups, but the sweep changes the same amount with decals hidden (11–13 %, parallax of the brick texture) | `BLD_Residential_001_*` | — | None now; see "Unresolved candidates" |
| C4 | East alley, V10.1 east facade (`door-size-3.png`) | No flicker reproduced | **Not reproduced.** 3.7 % ROI change, identical with facade decals hidden | `BLD_Residential_001_*`, `_002_*` | — | None now |
| C5 | Mercadinho shopfront (`owner_unlabeled_015819.png`) | Sawtooth stripes along shadow edges on the front wall right of the opening | **Confirmed: shadow-map aliasing** (static jaggies); gone with shadows off | Shadow of the roof slab and parapet on `BLD_M1_Mercadinho_Shell` | Project shadow settings (hard shadows, 2048 map, 60 m, 4 cascades) | No local fix in scope: it is a project-wide render setting |
| — | Other alley images (`ingame1.png`, `owner_unlabeled_012544.png`, `ingame2-door-size.png`) | Not located | **Not investigated** | — | — | Owner to give an approximate position or a short clip |

Evidence sources: **Owner** = the copied screenshots. **Frame review** = visual inspection of the scripted camera sweeps. **Automated** = the scan JSON and the probe metric CSVs.

## C1 — confirmed panel: source-to-import trace

| Stage | Identifier | Geometry |
|---|---|---|
| Generator (provenance only, not run) | `src/build_neighborhood_stageA.py:502` `acc.box(x1 - 0.06, 14.2, fz, x1, 15.1, fz + 2.1, "BO_Door")`. The east wall (`:488`) is `acc.box(x1 - t, …, x1, …)`, so both boxes end at the same plane `x1` | — |
| Approved .blend | Object `BLD_M1_Mercadinho_Shell` (identity transform, no parent, 126 polygons, 7 slots). Door face: **poly 123**, slot 6 `BO_Door`, normal +X. Wall face: **poly 51**, slot 2 `BO_Wall_ochre`, normal +X | Door: X 49.000, Y 14.20–15.10, Z 1.05–3.15 (1.89 m²). Wall: X 49.000, Y 12.70–19.70, Z 1.05–3.55. Gap **0.0 mm**, overlap 1.89 m² (`data/scan_blend_source.json`, `mercadinho_side_door_trace`) |
| FBX | `Favela_CompositionV2_R1.fbx` (md5 above), object written with a baked world transform (`src/export_unity_composition_v2_r1.py`) | Same geometry (confirmed at import below) |
| Unity import | Mesh `BLD_M1_Mercadinho_Shell` from the FBX asset, at `CompositionV2_R1/BLD_M1_Mercadinho_Shell`, identity transform, 466 vertices, 7 submeshes, shadows TwoSided, MeshCollider present. Door: **submesh 6 `BO_Door`, triangles 18/19**. Wall: **submesh 2 `BO_Wall_ochre`, triangles 44/45** | Unity X −49.0000, Y 1.05–3.15, Z −15.10…−14.20. Both faces have normal (−1, 0, 0) in Unity, the same plane (`data/probe_log_pass3.txt`) |

The door's inner face (poly 125, X 48.94) lies inside the 0.30 m wall and is never visible.

### C1 — reproduction and isolation (automated sweep, manual frame reading)

The camera copies the scene camera: FOV 62, near 0.05, far 200, post-FX on. The player capsule is hidden. The eye is snapped to 2.1 m above the collider ground.

- **Lateral sweep `C1_door_lateral`:** eye (54.60, 14.000 → 14.575, 3.15), 2.5 cm sideways per frame, 24 frames, looking at (49.0, 14.65, 2.0), about 5.6 m from the wall.
- **Approach sweep `C1_door_approach`:** eye (56.50 → 53.74, 14.65, 3.19), 12 cm per frame toward the wall.

ROI = the door face projected to the screen. *Changed* = fraction of ROI pixels whose luminance changes by more than 0.08 between frames. *Dark* = fraction of ROI pixels darker than 0.38, which separates door-brown from wall-ochre.

| Variant (one change each) | Changed per frame, mean / max | Dark fraction min…max | Reading |
|---|---|---|---|
| A baseline | **46.2 % / 96.5 %** | **0.009 … 0.974** | Door and wall alternate frame to frame with sawtooth fringes, matching the owner image |
| B door face removed | 0.02 % / 0.05 % | 0.009 … 0.010 | Stable plain wall: the door face is the competing surface |
| C door face offset +5 mm | 0.06 % / 0.09 % | 0.967 … 0.976 | **Stable door in every frame (correction preview)** |
| D sun shadows off | 46.2 % / 96.5 % | 0.000 … 0.965 | Symptom unchanged: not a shadow artefact |
| E near clip 0.05 → 0.3 | 45.2 % / 96.5 % | 0.009 … 0.974 | Unchanged: exact coplanarity defeats any depth precision |
| Approach A baseline / C +5 mm | 55.1 % vs 0.11 % | 0.00–1.00 vs 0.988–1.00 | The same result while moving toward the wall |

**Smallest triggering movement:** ≤ 2.5 cm sideways, the smallest step tested. Between frames 5 and 6 the dark fraction drops from 0.97 to 0.01.

Evidence: see the tracked C1 strips and context frame listed below and data/probe_metrics_pass3.csv. Individual mid-sweep frames and additional control strips are local-only.

### C1 — approved correction scope (separate task)

- **Change:** move the outer face (poly 123) by +5 mm in +X and extend the corresponding side-face endpoints to meet it. The front face has disconnected vertices. That gives a 5 mm proud door leaf; the box becomes 6.5 cm deep.
- **Do not move:** the wall, signage, roof stair or unrelated geometry. Keep the generator frozen and apply the edit to a new versioned copy of the composition source under `blend/active/`, followed by a versioned R1 re-export.
- **Alternative:** a code-level equivalent in a non-frozen derivative would be `acc.box(x1 - 0.06, …, x1 + 0.005, …)`.
- **Verification:** rerun `scripts/scan_coplanar.py` on the new source. It must report no `BO_Door`/`BO_Wall_ochre` exact pair at X 49.0. Then rerun `C1_door_lateral` and `C1_door_approach`; acceptance is changed-per-frame < 1 % and dark fraction > 0.95 in every frame.
- **Expected side effect:** a 5 mm lip at the door edges, below what is visible at player distance. This is my judgement from variant C frames, not a measurement.

## C2 — retaining wall south face and ground transition

**Viewpoints:**
- `C2b_retaining_wall_owner_view`: eye (30.20 → 30.89, 11.00, 3.58), 3 cm lateral steps, target (29.6, 14.8, 2.9). This matches the framing of `owner_kaplama_glitch1.png`.
- `C2c`: forward 6 cm per step.
- `C2_retaining_wall_south`: wider view.

**Temporal result (automated):** ROI change per step 1.6 % baseline, 1.4 % with the dirt slab hidden and 1.0 % with shadows off. Forward motion gives 5.5 %, consistent with parallax. No flicker was reproduced.

**Static seams (manual reading):**
- **(a) Textured dirt band along the wall base.** It disappears when `TERRAIN_Stage1_Dirt_Ground` is hidden (`captures/C2b_…__B_hide_stage1_dirt__f00.png`). That object spans Y 14.0–29.0; the wall's south face is at Y ≈ 14.78, so about 0.8 m of the Stage-1 slab (Z ≈ 2.2–2.4) sits on and intersects the lower-lane terrain.
  - Proposal: trim that slab's south edge to Y ≥ 14.78 in a versioned source.
  - Verification: repeat `C2b` and check that the band is gone with no hole at the wall foot.
  - Ambiguity: I did not confirm whether the band is a deliberate path or kerb. Owner decision.
- **(b) Dashed wavy dark line across the ground.** It disappears with shadows off: it is the shadow of an overhead cable, undersampled by the 2048 hard shadow map. It could crawl under real camera motion; my 3 cm steps showed no crawl. No local fix: changing cable shadow casting is a scene or render decision.
- **(c) Stair-stepped grey/brown/dark ground boundaries.** Material assignments per triangle in `TERRAIN_District_Zones`, the known "v3 material edges are stair-stepped" defect listed in `PROJECT_STATUS`. It is static, and a fix would be terrain rework, which is out of scope.

The owner's two frames differ only slightly in camera position. The visible difference between them is at the capsule base, a dark cut where the capsule meets the sloped ground. That is the player placeholder, not an environment surface.

## Remaining doorway and facade cases

- **C3, V10.1 front door** (`C5_v10_front_door`): eye (25.00 → 25.69, 15.95, 4.13), lateral 3 cm steps. ROI change was 11.5 % baseline, 11.8 % with `BLD_Residential_001_Decals` hidden and 12.9 % with shadows off. The equal values point to parallax, not z-fighting.
- **C4, east alley** (`C6_east_alley_south`): eye (31.2, 24.0 → 23.08, 4.62), walking south. ROI change was 3.7 %, identical with facade decals hidden. `C3_east_alley_north` gave 3.2 %.
- **C5, shopfront** (`C4_shopfront`): eye (44.5 → 45.19, 6.80, 2.42). The baseline frame shows the same sawtooth shadow fringes as `owner_unlabeled_015819.png`; the shadows-off frame has none (`captures/C4_shopfront__*__f00.png`). ROI change was 0.07 %, so the fringes are static aliasing that moves with the shadow cascades, not flicker. URP settings: soft shadows unsupported, 2048 map, 60 m, 4 cascades, depth bias 1 and normal bias 1; the sun uses Soft, which falls back to hard.

### Unresolved candidates (automated scan, not visually confirmed)

`data/scan_blend_source.json` lists every same-facing triangle pair within 20 mm whose projections overlap (1,110 groups):
- 676 exact (< 0.1 mm), 117.7 m²
- 55 under 1 mm, 1.2 m²
- 178 under 5 mm, 192.6 m²
- 201 under 20 mm, 98.3 m²

Most are hidden, such as faces inside walls, or same-material overlaps with identical UVs, which render the same colour on both sides. The ones that could still show:
- **Decal-on-decal exact overlaps:** for example `BLD_Residential_001_Decals` on the front facade (Y 17.596, X 25.9–30.0, 1.34 m²) and `ALLEY_Decals_001` on the alley face of the retaining wall (Y 15.604, 1.70 m²).
- **Glass/sash pairs only 0.5 mm apart:** `BLD_Residential_00x_Glass_Dark` vs `_Window_Sash`.
- **Exact overlaps on the top faces of NEW_* sills and details:** for example `NEW_S1_Openings` concrete vs `NEW_S1_Walls` brick at Z 5.58.

**What would resolve them:** a 24-frame sweep aimed at each specific overlap, with a hide-one-object control, as for C1. Distance matters for the 0.5 mm pairs, so they also need a far sweep at 15–30 m. None of these was shown in an owner image.

## Checks performed

- **Owner references:** owner screenshots read and copied to `owner_reference/` (md5s in `data/owner_reference_md5.txt`). The originals stay on the Desktop and in Pictures\Screenshots.
- **Source scan (automated):** `scripts/scan_coplanar.py` ran in background Blender 5.3 (`--factory-startup`) on the approved .blend, read-only: 151 objects, 430,386 triangles, md5 before and after equal.
- **Render probe (automated):** `scripts/SurfaceProbe.cs` ran in the disposable copy with `scripts/shots_pass1.json` (pass 3) and `scripts/shots_pass4.json` (pass 4), Unity batchmode, exit 0. The scene was opened and never saved.
- **Frame review (manual):** I read the rendered frames and contact sheets (manual reproduction = visual reading of renders, not live play).

## Not performed

- Manual keyboard-and-mouse Play Mode, and video capture at runtime frame rate. All "temporal" evidence is paired frames from scripted camera sweeps.
- The coplanar scan on the FBX itself (the script supports `--fbx`). The Unity mesh trace, read from the FBX asset with a matching md5, stands in for it.
- Sweeps for the unlocated alley images (`ingame1.png`, `owner_unlabeled_012544.png`, `ingame2-door-size.png`) and for the unresolved scan candidates.
- Any production fix, re-export or rebuild.

## Limitations

- Probe viewpoints are reconstructed from the owner screenshots, not from recorded camera transforms. The player capsule was hidden in renders.
- The ROI metrics count parallax as change, so they are meaningful only in comparison against a control variant from the same viewpoint.
- 1280×720, no MSAA, as configured in the URP asset. The owner's Game view resolution is unknown.
- `captures/` holds about 33 MB of PNGs, which are not LFS-tracked by the current `.gitattributes`.

## Files

- **Scripts:**
  - `scripts/scan_coplanar.py`: Blender, read-only.
  - `scripts/SurfaceProbe.cs`: Unity editor probe, for disposable copies only. It was not added to the tracked project.
  - `scripts/shots_pass1.json`, `scripts/shots_pass4.json`: shot lists.
- **Data:** `data/scan_blend_source.json`, `data/probe_metrics_pass3.csv`, `data/probe_metrics_pass4.csv`, `data/probe_log_pass3.txt`, `data/probe_log_pass4.txt`.
- **Tracked visual evidence:** ten PNGs under the captures directory, listed below. The scripts, shot definitions, measurement data, validation logs and owner-reference checksum manifest are also tracked.
- **Local-only evidence:** the other 38 generated PNGs and all nine screenshot copies in owner_reference/. Local filenames elsewhere in this report identify the original diagnostic inputs.

- C1_door_approach__A_baseline__roi_strip.png
- C1_door_approach__C_doorface_offset_5mm__roi_strip.png
- C1_door_lateral__A_baseline__f00.png
- C1_door_lateral__A_baseline__roi_strip.png
- C1_door_lateral__C_doorface_offset_5mm__roi_strip.png
- C2b_retaining_wall_owner_view__A_baseline__f00.png
- C2b_retaining_wall_owner_view__B_hide_stage1_dirt__f00.png
- C2b_retaining_wall_owner_view__D_shadows_off__f00.png
- C4_shopfront__A_baseline__f00.png
- C4_shopfront__D_shadows_off__f00.png
