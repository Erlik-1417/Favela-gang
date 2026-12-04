# A-R1-INTEGRATE-01: combined C1 + home facade candidate (one playable scene)

```
Task ID: A-R1-INTEGRATE-01
Developer role: Developer A, environment integration (favela-environment-build, favela-unity-pipeline)
Branch and workspace: env/a-r1-integrate-01, worktree C:\Users\erlik\Desktop\Favela-gang-a-r1-integrate-01, from 5ca7bab
Modified files: none tracked (tracked diff empty). New untracked outputs only (list below)
Output assets: blend/active/favela_neighborhood_composition_v2_integrated_r1.blend (+ .report.json)
  export/unity_comp_v2_integrated_r1/Favela_CompositionV2_IntegratedR1.fbx, favela_comp_v2_integrated_r1_data.json
  unity/FavelaURPTest/Assets/Favela/Models/CompositionV2IntegratedR1/ (+ folder .meta)
  unity/FavelaURPTest/Assets/Favela/Data/CompositionV2IntegratedR1/ (+ folder .meta)
  unity/FavelaURPTest/Assets/Favela/Scenes/FavelaCompositionV2IntegratedR1.unity (+ .meta)
Visual evidence paths: captures/market/, captures/home/
Validation results: automated, all PASS (see Results). Owner manual Play Mode check: PENDING
Unperformed checks: keyboard-and-mouse Play Mode session; opening the repository Unity project itself
Known limitations: see Limitations
Approval requirements: owner manual check, then explicit approval for commit, push and merge
```

Unity project folder (Unity Hub): `C:\Users\erlik\Desktop\Favela-gang-a-r1-integrate-01\unity\FavelaURPTest`
Scene: `FavelaCompositionV2IntegratedR1` (`Assets/Favela/Scenes/FavelaCompositionV2IntegratedR1.unity`)

## Files and md5

| File | md5 |
|---|---|
| Combined source `.blend` | `7fd203177b768b722ae0deb12b85c304` |
| `Favela_CompositionV2_IntegratedR1.fbx` | `2cba19cd46ef18d99392765870301596` |
| `favela_comp_v2_integrated_r1_data.json` | `7322900750cd7cfede51474c1ed257ca` |
| `FavelaCompositionV2IntegratedR1.unity` | `dabea60033b7fc773137f7d257d565c3` |
| Inputs: approved `dbbc540c…`, C1 source `3134f408…`, HF source `353451ed…` | `data/input_hashes.json` |

New GUIDs (Models folder `0661ae8a…`, FBX `196bbc3b…`, Data folder `e2c7c8cf…`, JSON `13253908…`, scene `c06e8f2c…`) are unique across the main checkout and the three worktrees. The worktree FBX and JSON are byte-identical to the export.

## Method

1. `make_integrated_source.py` asserts the three input md5s and reads `BLD_Residential_001_Concrete_Gray` from HF and approved (matrix, topology hash, loops, UV, slots, coordinates); the HF delta must be exactly 30 vertices.
2. It opens the C1 source, saves it as the integrated `.blend` and reopens it. The copy's `Concrete_Gray` is asserted equal to approved, with topology equal to HF. The HF coordinates are written onto the 30 vertices and asserted bit-identical to HF. Nothing else is touched. Log: `data/integrated_source_edit_log.json`; 0 unresolved images.
3. `export_integrated_r1.py` wraps the unchanged `src/export_unity_composition_v2_r1.py` with the new names and an asserted destination. The JSON gets version `composition_v2_integrated_r1` plus `c1_fix`, `hf_fix` and `integration` blocks.
4. In a disposable Unity copy (`%LOCALAPPDATA%\Temp\favela-integrate\FavelaURPTest`), `FavelaCompositionV2IntegratedR1Builder.cs` (derived from the C1 builder by name substitution only) builds the scene, reusing the 90 R1 materials and leaving EditorBuildSettings untouched. Imports and scene were then copied into the worktree.

## Automated results

| Check | Result | Evidence |
|---|---|---|
| Source union (13 checks) | PASS 13/13. Combined vs C1: only `Concrete_Gray`; vs HF: only `BLD_M1_Mercadinho_Shell`; vs R1: exactly those two. Mercadinho bit-identical to C1, `Concrete_Gray` to HF (12 and 30 vertex deltas). Panel front X 49.005, wall 49.0, rear 48.94, perimeter continuous. Columns MID −Y 17.595, SW −X 22.595 / −Y 17.595, closed, no coplanar exposure. Downpipe clearance 0.007387 m. 208 objects in every file | `data/integrated_source_verification.json` |
| FBX union | PASS. vs C1: only `Concrete_Gray` (30 vertices, all valid moves); vs HF: only Mercadinho (12); vs R1: those two; changed meshes equal their sources | `data/fbx_union_compare.json` |
| JSON union | PASS. 155 object records equal R1, C1 and HF; `c1_fix`/`hf_fix` blocks equal the candidates'; materials equal R1 | `data/json_union_compare.json` |
| Unity build | 19/19; 0 materials created, 90 reused | `data/unity_build_report_integrated.json` |
| Unity mesh union | PASS. Only Mercadinho (12) and `Concrete_Gray` (120 split vertices) change vs R1; 0 invalid moves, 0 normal changes, 0 stale vertices; planes at MID Y 17.595, SW X 22.595 / Y 17.595, panel X 49.005 / 48.94 | `data/unity_union_and_scene_check.json` |
| Saved scene | PASS. 0 missing scripts; all 68 building meshes from the combined FBX; both changed MeshColliders use combined meshes (466 and 6624 vertices); 6 script GUIDs match R1; combined FBX GUID referenced 606×, R1 FBX 0×; unresolved refs only the 2 URP package scripts + 2 built-ins, as in R1 | same file |
| Market sweeps (lateral, approach, oblique N/S/top) | Every metric identical to C1's `probe_metrics_c1.csv`, including the accepted 1.38% approach pair 0→1. 9/9 PNGs byte-identical to the C1 captures. Lateral ROI strip: panel solid brown in all 24 frames | `data/probe_metrics_market_integrated.csv`, `data/probe_log_market_integrated.txt`, `captures/market/` |
| Home sweep + SW oblique | Metrics identical to the HF candidate CSVs; 24/24 PNGs byte-identical to HF captures. Stable concrete bands | `data/probe_metrics_home_integrated.csv`, `data/probe_metrics_home_grazing_integrated.csv`, `captures/home/compare_*.png` |
| Collision | Identical to `collision_c1.json` apart from the scene name. Panel blocks at Bx 49.3250, 0 stall frames | `data/collision_integrated.json` |
| Route self-test | 39/39 passed, identical to C1 apart from screenshot paths (Mercadinho wall blocking, `route_stair_up/down` walk and run, camera) | `data/route_selftest_integrated.json` |

No new instability: the 1.38% exception reproduces exactly with identical per-frame values. No topology or source identity mismatch was found.

## Owner manual check (pending)

Open the project folder above, load `FavelaCompositionV2IntegratedR1`, enter Play Mode:

1. Strafe past the home's gray corner downpipe and watch both upper-floor bands (green facade between the windows, cream facade left of the pipe). They should stay solid concrete.
2. Continue to the Mercadinho and inspect the right-side brown panel from both directions. No tearing.
3. Walk into the panel, then slide along it. You should be blocked without sticking.
4. Climb and descend the roof stair.

## Protected inputs (unchanged after the run)

Approved source, R1 export, R1 scene `e4b38fd4…`, C1 source and scene, HF source and scene. The C1 and HF worktrees each still show their 12 status lines.

## Scripts

`make_integrated_source.py`, `verify_integrated_source.py`, `export_integrated_r1.py`, `compare_fbx_integrated.py` (Blender 5.3, background); `FavelaCompositionV2IntegratedR1Builder.cs`, `IntDisposableReimport.cs`, `IntUnityCompare.cs`, `SurfaceProbe.cs` (accepted probe, unchanged), `C1CollisionProbe.cs`, `C1CollisionLauncher.cs` (Unity 6000.3.12f1 batchmode, disposable copy only); `shots_c1_acceptance.json`, `shots_hf_candidate.json`, `shots_hf_grazing_candidate.json` (unchanged copies); `crop.py`.

## Limitations

- No keyboard-and-mouse check yet; all evidence comes from batchmode probes.
- The repository Unity project was not opened by me; first open will import the new assets there.
- Other coplanar facade overlaps (NW/NE home corners, slab bands), market interior redesign, camera changes and CL08 are out of scope.
- The disposable project at `%LOCALAPPDATA%\Temp\favela-integrate\` can be deleted after review.
