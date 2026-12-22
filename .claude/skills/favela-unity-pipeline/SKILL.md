---
name: favela-unity-pipeline
description: Inspect, export, import, or validate a Favela environment slice. Use for Developer A's Blender-to-Unity FBX and JSON workflow, URP import, environment collision, or R1 and V10 scene verification.
---

# Favela Unity environment pipeline

Use the exact scene and inputs in the issue. The project is `unity/FavelaURPTest/`. Consult `blend/README.md` and only the relevant pipeline.

**Current scenes (R3 onward)** use per-task scripts under `verification/<TASK-ID>/scripts/`. Start from the closest one:

| Work | Latest example |
| --- | --- |
| Geometry export, scene build, verification | `verification/A-STAGEA-B3-01/scripts/` (`export_r7_stagea_final.py`, `run_unity_s5c.ps1`, `unity/Editor/`) |
| Materials | `verification/A-STAGEB-MAT-01/scripts/` (`run_unity_b2.ps1`) |
| Terrain splat and foliage | `verification/A-STAGEB-TERRAIN-01/scripts/` (`run_unity_b3.ps1`) |

Task Editor helpers run only in the disposable Unity copy, never in the tracked project.

**Reference baselines:**

| Reference | Exporter | Runner |
| --- | --- | --- |
| Composition V2 R1 | `src/export_unity_composition_v2_r1.py` | `tools/run_unity_comp_v2_r1.sh` |
| V10 player home | `src/export_unity_test.py` with `--scope home` | `tools/run_unity_home_v10_test.sh` |

The R1 builder is `unity/FavelaURPTest/Assets/Editor/FavelaCompositionV2R1Builder.cs`, the only copy. `Assets/Favela/Models/CompositionV2R1/` holds only the imported FBX and its `.meta`.

- Verify the scene, paired FBX and JSON, importer, and material mappings. Check scale, axes, pivots, and collider roles against the existing contract. Preserve asset and folder `.meta` files and GUIDs.
- Preserve the reference baselines. Use versioned outputs and a disposable Unity copy for authorized validation that writes assets. For read-only inspection, use the sources and existing reports.
- Report scene build, scripted traversal, and actual keyboard-and-mouse findings separately. Include exact scene and evidence paths, failures, and unperformed checks.

Existing validation evidence lives in `verification/project-organization/README.md`.
