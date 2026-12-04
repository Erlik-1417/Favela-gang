# A-R1-INTEGRATE-02: IntegratedR1 checkpoint + IntegratedR2 rear-facade / NW-NE corner fix

```
Task ID: A-R1-INTEGRATE-02
Developer role: Developer A (Claude A), environment production and Unity integration (favela-environment-build, favela-unity-pipeline)
Branch and workspace: env/a-r1-integrate-01, worktree C:\Users\erlik\Desktop\Favela-gang-a-r1-integrate-01, base 5ca7bab
  Local checkpoint commit (IntegratedR1): fa3d9c9 (not pushed). IntegratedR2 committed locally after owner approval (not pushed).
Modified files: none tracked. ProjectSettings/ShaderGraphSettings.asset shows LF/CRLF-only noise (git diff --ignore-cr-at-eol empty); left unstaged
Output assets (untracked, IntegratedR2):
  blend/active/favela_neighborhood_composition_v2_integrated_r2.blend (+ .report.json)
  export/unity_comp_v2_integrated_r2/Favela_CompositionV2_IntegratedR2.fbx, favela_comp_v2_integrated_r2_data.json
  unity/FavelaURPTest/Assets/Favela/Models/CompositionV2IntegratedR2/ (+ folder .meta)
  unity/FavelaURPTest/Assets/Favela/Data/CompositionV2IntegratedR2/ (+ folder .meta)
  unity/FavelaURPTest/Assets/Favela/Scenes/FavelaCompositionV2IntegratedR2.unity (+ .meta)
  verification/A-R1-INTEGRATE-02/
Visual evidence paths: captures/compare_corner_obliques_r1_left_r2_right_f00.png, captures/compare_laterals_r1_left_r2_right_f12.png,
  captures/r1_baseline/, captures/r2_candidate/ (f00, mid frame, ROI strips per shot)
Validation results: automated, all PASS with one recorded deviation (Unity normal noise, see below). Owner manual Play Mode check: PASS
Unperformed checks: C1/HF image sweeps and C1 collision probe
  (not repeated by brief: locality shows no delta on the Mercadinho or SW/MID columns)
Known limitations: see Limitations
Approval requirements: owner approved a local-only commit of IntegratedR2; push and merge still need explicit owner approval
```

Unity project folder (Unity Hub): `C:\Users\erlik\Desktop\Favela-gang-a-r1-integrate-01\unity\FavelaURPTest`
Scene: `FavelaCompositionV2IntegratedR2` (`Assets/Favela/Scenes/FavelaCompositionV2IntegratedR2.unity`)

## 1. IntegratedR1 checkpoint

| Item | Result |
|---|---|
| Deliverables vs A-R1-INTEGRATE-01 README | md5 match: source `7fd20317…`, FBX `2cba19cd…` (export and Models copy), JSON `73229007…`, scene `dabea600…` |
| ShaderGraphSettings.asset | LF/CRLF-only (`git diff --ignore-cr-at-eol` empty), excluded |
| Git LFS | git-lfs 3.8.1; `.gitattributes` tracks `*.fbx` and `*.blend`; `git check-attr filter` = `lfs` for the .blend, export FBX and Models FBX; `git lfs status` lists them as `LFS` objects |
| Commit | `fa3d9c9` on `env/a-r1-integrate-01`, 66 files, local only |

Note: I also ran `git lfs install --local`, which reported "Updated Git hooks". The LFS clean filter was already configured. The hooks live in the shared `.git`, so all worktrees of this clone see them.

## 2. Files and md5

| File | md5 |
|---|---|
| `favela_neighborhood_composition_v2_integrated_r2.blend` | `ff6f234f62e29eb3bd38784a65a9919e` |
| `Favela_CompositionV2_IntegratedR2.fbx` (export = Models copy) | `30edd511c81a534ff010de0988c74fe0` |
| `favela_comp_v2_integrated_r2_data.json` (export = Data copy) | `34a2f578db876427ad09dc7cd543c9cd` |
| `FavelaCompositionV2IntegratedR2.unity` | `b0967bb9377737ec0071a8847d04c2fc` |

Protected inputs, unchanged before and after: approved `dbbc540cbca4bdfcd4ea0281bcef0492`, IntegratedR1 source `7fd203177b768b722ae0deb12b85c304`, IntegratedR1 FBX `2cba19cd46ef18d99392765870301596`, IntegratedR1 scene `dabea60033b7fc773137f7d257d565c3`, R1 scene `e4b38fd4…`, R1 FBX `a87bf834…`, R1 JSON `107cc4bc…`. EditorBuildSettings, shared scripts and ProjectSettings: no tracked diff. C1 and HF worktrees: 12 status lines each, unchanged.

New GUIDs, each appearing once across the main checkout and the three worktrees: Models folder `a86e1aeb…`, FBX `68471f65…`, Data folder `7e4557fa…`, JSON `1c73a856…`, scene `e579b28e…`.

## 3. Geometry edits (`scripts/make_r2_source.py`, log `data/r2_source_edit_log.json`)

The inspection (`scripts/inspect_rear.py`, `data/rear_inspection_r1.json`) confirmed the brief's island and poly IDs and found 66 cross-material coplanar pairs in the rear and corner planes of IntegratedR1.

| Edit | Islands | Planes | Vertices |
|---|---|---|---|
| Upper NW column, `Concrete_Gray` | 67 (polys 1783/1786) | −X 22.600 → 22.595, +Y 25.000 → 25.005 | 18 |
| Upper NE column, `Concrete_Gray` | 66 (polys 1781/1780) | +X 30.000 → 30.005, +Y 25.000 → 25.005 | 18 |
| Ground west, `Brick_Red` | 26, 29, 30 | +Y cap 25.000 → 24.780 | 36 |
| Ground east, `Brick_Red` | 35, 37, 38 | +Y cap 25.000 → 24.780 | 36 |

Totals are 36 + 72, matching the targets. Normal max deviation is 8.4e-8; UV hash, topology and material indices are unchanged. Five slab-band corner vertices (islands 56/58/60, excluded) coincide with column cap vertices and were left unchanged.

## 4. Automated results

| Check | Result | Evidence |
|---|---|---|
| Source locality vs IntegratedR1 | PASS. Only `Concrete_Gray` and `Brick_Red` change (vertex positions only, exactly the logged 36 + 72). Mercadinho bit-identical; all ≥ 48 vertices in the HF SW/MID column boxes bit-identical; materials and image files identical; 0 unresolved; 208 objects | `data/r2_source_verification.json` |
| Closure | 8 edited islands: 24 vertices / 26 faces each, 0 open edges | same |
| Coplanar, Z 2.4–8.3 (Y = 25.0 +Y, X = 22.6 −X, X = 30.0 +X, new planes, Y = 24.78) | 0 pairs involving the edited meshes. 10 Turquoise↔Plaster pairs remain inside the NE corner volume (not edited, out of scope); each is 100% occluded by the NE column 5 mm in front (exposed fraction 0) | same, `coplanar_pairs_r2` |
| Brick cap seating | All 6 trimmed caps at Y 24.780 fully backed by solid rear-wall blocks (islands 38–48), so no through-gap. The outer corner keeps the kit's standard 8 mm chamfer V-joint | same |
| Clearances | NE column → `PROP_Electrical_Cable_Black`: 23.64 mm → **16.57 mm** (diagonal √2 × 5 mm), 0 overlap. Openings unchanged vs R1: windows sash 70 mm, glass 60 mm, rear grates 45.6 mm, `Door_East` 220 mm. `PROP_Passage_Concrete_Gray` > 0.5 m from every edited island. No new volumetric interpenetration with any target | same |
| FBX + JSON | PASS. Only the two meshes change: 36 / 72 vertices, all valid moves; topology, UV, normals and slots identical. JSON objects and materials equal R1; `c1_fix`/`hf_fix`/`integration` preserved; `rear_facade_fix` added; version `composition_v2_integrated_r2` | `data/fbx_json_compare_r2_vs_r1.json` |
| Unity build | 19/19, 0 materials created, 90 R1 materials reused | `data/unity_build_report_r2.json` |
| Unity mesh locality | PASS. Only `Concrete_Gray` (144 split vertices) and `Brick_Red` (288) move; 0 invalid moves; 0 stale vertices on old planes. Planes found: NW X 22.595 / Y 25.005, NE X 30.005 / Y 25.005, brick W/E Y 24.780 | `data/unity_mesh_and_scene_check_r2.json` |
| Unity normals (deviation from the ≤ 1e-4 target) | 48 imported normals differ by up to **1.098e-4** (0.006°). All are on the 8 mm chamfer-corner triangles ((±1,±1,±1)/√3) of moved caps. Both R1 and R2 values sit within 1.5e-4 of the exact direction; Blender source normals are unchanged (8.4e-8). Cause: float32 rounding on 8 mm triangles at new coordinates, not a shading change. The check fails on any change outside this pattern | `data/unity_normal_diag_r2.txt`, `scripts/R2NormalDiag.cs` |
| Saved scene | PASS. 0 missing scripts; all 68 building meshes from the R2 FBX; the R2 FBX GUID referenced 606×, the IntegratedR1 FBX 0×; every other GUID identical to the IntegratedR1 scene; both changed objects' MeshColliders use their R2 render meshes (6624 and 3792 vertices); 6 script GUIDs match R1 | same |
| Rear probe, `SurfaceProbe.cs` unchanged, R1 vs R2 | ROI changed-fraction mean per frame (R1 → R2): NW oblique ground 25.6% → 0.7%, NW upper 16.5% → 1.2%, NE ground 15.9% → 0.7%, NE upper 15.3% → 0.6%, W face lateral 13.8% → 3.4%, E face lateral 8.9% → 2.3%, rear lateral eastward 8.0% → 2.2%, westward 4.6% → 2.3%. Images: R1 shows brick/concrete shards and plaster/turquoise wedges at both corners; R2 shows clean concrete corner bands | `data/probe_metrics_rear_r1.csv`, `data/probe_metrics_rear_r2.csv`, `captures/` |
| Route self-test | 39/39 passed, identical to IntegratedR1 apart from scene name and screenshot paths | `data/route_selftest_r2.json` |

Probe notes: the rear passage is only about 0.6 m deep (Residential_003 starts at Y ≈ 25.6), so the rear laterals are near edge-on and their ROI is only 2 px wide. The obliques and face laterals are the decisive views. Lateral residuals of 2–3% come from camera motion through the ROI. In `E_face_lateral` the eye rises to 4.8–5.4 m because the ground raycast lands on the east-side stair to `Door_East`.

## 5. Owner manual check: PASS

The owner reported that the manual Play Mode review of `FavelaCompositionV2IntegratedR2` passed. This is the owner's result, recorded separately from the automated evidence above. Suggested route:

1. Go to the rear passage behind the player home and strafe slowly east to west along the rear wall, looking up at the upper floor.
2. At the NW corner (west alley side), stand diagonally to the corner. Check the ground-floor brick/concrete corner, then look up at the upper concrete column. Both should be solid, with no brick or plaster wedges.
3. Repeat at the NE corner (east side, near the stair to `Door_East`). Check the turquoise/plaster/concrete column and the brick/concrete corner below.
4. Walk along the west and east side faces toward the rear corners and watch the vertical edge where brick meets the concrete rear wall.

## Scripts

| Script | Purpose |
|---|---|
| `inspect_rear.py` | read-only island and coplanar inspection of IntegratedR1 |
| `make_r2_source.py` | versioned R2 source (adapted from `make_hf_source.py`) |
| `verify_r2_source.py` | locality, closure, coplanar/exposure, seating and BVH clearance checks (signature functions from `verify_integrated_source.py`) |
| `export_integrated_r2.py` | wraps the unchanged `src/export_unity_composition_v2_r1.py` |
| `compare_fbx_r2.py` | FBX and JSON comparison |
| `FavelaCompositionV2IntegratedR2Builder.cs` | IntegratedR1 builder with name substitution only |
| `R2UnityCompare.cs`, `R2NormalDiag.cs` | Unity mesh and scene checks, normal diagnosis |
| `SurfaceProbe.cs`, `IntDisposableReimport.cs`, `crop.py` | unchanged copies |
| `shots_rear_IntR1.json`, `shots_rear_IntR2.json` | identical shots; variant names only |

Unity ran only in the disposable copy `%LOCALAPPDATA%\Temp\favela-integrate-r2\FavelaURPTest` (cloned from the A-R1-INTEGRATE-01 disposable copy, IntegratedR1 assets md5-verified). It can be deleted after review.

## Limitations

- Automated evidence comes from batchmode probes and the scripted route; the owner's keyboard-and-mouse review (section 5) passed.
- The 10 occluded Turquoise↔Plaster coplanar pairs inside the NE corner remain in the mesh. They are hidden at every angle by the 5 mm column, but they are still coplanar.
- Out of scope and untouched: 3rd-floor `Brick_Red` ↔ `Brick_Red` (Z 8.5–11.0), slab bands, interior liner and walls, other buildings, the south facade beyond HF, market interior, camera, CL08.
