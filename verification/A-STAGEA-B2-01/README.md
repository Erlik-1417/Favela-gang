# A-STAGEA-B2-01 — Objective 5, Batch 5B: Upper & Mid Residential Homes (C01–C04, E01–E03, F01–F02)

This record holds the approved task specification for **Objective 5 — Batch 5B (`A-STAGEA-B2-01`)**, building the 9 remaining residential homes (`C01`, `C02`, `C03`, `C04`, `E01`, `E02`, `E03`, `F01`, `F02`) plus `C01`/`C02` annexes and the authorized `F01` cable reroute, per the Owner-approved `A-STAGEA-PLAN-01` blueprint (`2846088`, decisions D-1a, D-5a, D-6a, D-8).

## Task specification (brief)

```text
Task ID: A-STAGEA-B2-01 (Objective 5, Batch 5B: 9 Residential Homes C01–C04, E01–E03, F01–F02 + C01/C02 Annexes + F01 Cable Reroute)
Developer role: Developer A (Codex A plans and independently reviews read-only; Claude Opus implements in Blender and integrates into a versioned Unity review scene)
Branch and workspace: env/a-stagea-b2-01 from latest main in dedicated worktree C:\Users\erlik\Desktop\archer\Favela-gang-a-stagea-b2-01 (confirm git status --short --branch and git lfs pull first; run Unity batchmode ONLY in a disposable Unity copy outside the repo)
Task scope:
  Build and integrate Batch 5B (9 homes + C01/C02 annexes + authorized CABLE_Pole_P_1 facade reroute at F01) derived from blend/active/favela_neighborhood_composition_v2_integrated_r5_stagea_5a.blend into a new collection NEW_STAGEA_5B, strictly reusing the 39 existing R4/R5 materials (0 new Unity materials; avoid Concrete_Old, Paving, Fibrocement, Cable, Sign_Text):

  1. C-zone upper/west homes (4 homes + 2 annexes):
     - C01 (D_sheet 2F, 6.6 x 5.0 m, FFL 5.58, 2 risers): PlasterInc_Blue ground, raw Brick upper, corrugated mono-pitch roof, 0.31 m rear cut retaining plinth; side-left 1F corrugated annex (2.4 x 3.0 m, floor Z 6.13 m).
     - C02 (D_row 3F, 6.6 x 5.2 m, FFL 4.94, 2 risers): PlasterOld_Ochre ground + raw Brick upper, slab_rect covered varanda, deep 1.01 m plinth expressed as a stepped/porao base; side-left 1F annex (1.6 x 4.2 m, floor Z 4.79 m) trimmed 0.25 m clear of WALL_District_Retaining_Rails (per D-5a).
     - C03 (Old_plastered 2F wide-shallow, 6.6 x 4.8 m, FFL 5.70, 3 risers): PlasterOld_Coral, recessed entrance 0.40 m (keeping Rua S8 clear, per D-8), footprint trimmed 0.25 m clear of WALL_District_Retaining_Rails (per D-5a), 0.85 m stepped/porao plinth.
     - C04 (D_row 3F, 6.6 x 5.8 m, FFL 4.99, 3 risers): PlasterInc_Grey ground + raw Brick upper (C_expand-like rear frame upper), preserve >= 1.58 m clearance to connection C6.
  2. E-zone upper/east homes — Landmark key-view compliant (3 homes, per Owner-approved D-1a):
     - E01 (D_row 2F wide-shallow, FFL 3.20, 2 risers): PlasterInc_Turq, recessed entrance 0.20 m (keeping Rua S5 clear), 0.18 m rear cut retaining plinth; trimmed/shifted out of the Rua do Alto -> landmark corridor (~23 m² viable 2F house, per D-1a).
     - E02 (D_row 1F + laje terrace, 6.6 x 5.2 m, FFL 6.24, 2 risers): PlasterOld_Turq, recessed entrance 0.20 m (keeping Rua S10 clear), 0.30 m rear cut retaining plinth; capped at 1F + laje terrace per D-1a.
     - E03 (D_row 1F + laje terrace, 6.6 x 5.0 m, FFL 5.96, 2 risers): PlasterInc_Sage, recessed entrance 0.20 m (keeping Rua S10 clear), deep 0.97 m stepped/porao plinth, trimmed 0.25 m clear of WALL_District_Retaining_Rails (per D-5a); capped at 1F per D-1a.
  3. F-zone east/south-east homes (2 homes + F01 cable reroute per D-6a):
     - F01 (D_row 3F, 6.6 x 5.0 m, FFL 0.79, 2 risers per D-8 — NOT 3): PlasterInc_Coral ground + raw Brick upper. Reroute CABLE_Pole_P_1 (which previously passed through F01's 3rd storey) cleanly to a facade anchor on F01 (per D-6a; explicitly authorized single-cable edit in R6 blend).
     - F02 (Old_plastered 2F through-block, 4.6 x 8.0 m, FFL 2.48, 2 risers): PlasterOld_Blue, 0.45 m rear cut with retaining plinth, blank back wall facing S6.

  4. Reusable generator & Blender build:
     - Store Batch 5B specs in a new data module src/favela_res/data/stagea_5b.py (mirroring stagea_5a.py). Reuse unit.py, annex.py, and zfix.py (with cached context triangles for fast builds); keep all existing V2, CL08, and Batch 5A specs byte-identical (run compat check; use _safe_layout guard so src/_layout_v3.pkl is never modified).
     - Save compressed LFS-tracked blend/active/favela_neighborhood_composition_v2_integrated_r6_stagea_5b.blend (do NOT modify R5 blend or any non-5B R5 object except the authorized CABLE_Pole_P_1 curve reroute).
  5. Deterministic Blender pre-export gate:
     - 0 same-facing coplanar z-fighting pairs on new NEW_STAGEA_5B geometry (via zfix.resolve).
     - 0 unintended overlaps against existing R5 meshes/retaining walls/stairs/streets AND 0 internal Batch 5B overlaps; verify CABLE_Pole_P_1 no longer penetrates F01.
     - All corners grounded into R5 terrain or embedded in host walls (0 floating walls).
     - All non-5B R5 objects (except authorized CABLE_Pole_P_1) bit-identical via mesh signature check.
     - Both landmark key-view ray-casts PASS: Plaza upper half >= 0.85 (target ~0.88) and Rua do Alto upper half >= 0.78 (target ~0.83).
  6. Versioned FBX export & Unity integration (disposable Unity copy ONLY):
     - Export export/favela_composition_v2_integrated_r6_stagea_5b.fbx (+ .json) (LFS-tracked) via staging folder so R5 export is untouched.
     - Import into NEW folder unity/FavelaURPTest/Assets/Favela/Models/CompositionV2IntegratedR6StageA5B/.
     - Build versioned Unity review scene Assets/Favela/Scenes/FavelaCompositionV2IntegratedR6_StageA5B.unity derived from FavelaCompositionV2IntegratedR5_StageA5A.unity (0 new materials; preserving HybridCameraV2, PlayerMannequin_180cm, CharacterController 1.80/0.30, 3 DoorLeafs, lighting, Mercadinho V2, CL08, Batch 5A, and all R2–R5 fixes).
  7. Unity automated validation (disposable copy):
     - Build PASS (0 new materials, exact mesh count = R5 + new 5B objects).
     - Parity verify PASS against FavelaCompositionV2IntegratedR5_StageA5A.unity.
     - Existing 39/39 route self-test PASS on FavelaCompositionV2IntegratedR6_StageA5B.unity.
     - Targeted Batch 5B street/capsule/camera probe along S2/S8/S3 (C01–C04), S5/S10 (E01–E03), and A4/S6 (F01–F02): OverlapCapsule (r=0.30, h=1.80) free, 0 wall clips, 0 occluded frames.
  8. Compact visual evidence (< ~8 MB total under verification/A-STAGEA-B2-01/captures/):
     - 1 Blender top-down full 60 x 60 m plan showing all 19 residential homes built (R5 + Batch 5B).
     - 6–8 Unity 1280x720 captures with the 1.80 m mannequin: C01–C04 upper-west terrace/streets, E01–E03 + Rua do Alto landmark sightline, F01 (with rerouted cable) & F02, and a wide neighborhood skyline view.
Relevant skills: favela-world-review (Codex), favela-environment-build, favela-unity-pipeline (Claude)
Writable paths:
  - src/favela_res/data/stagea_5b.py (and minimal backwards-compatible helpers in src/favela_res/ only if needed)
  - blend/active/favela_neighborhood_composition_v2_integrated_r6_stagea_5b.blend
  - export/favela_composition_v2_integrated_r6_stagea_5b.fbx (+ .json)
  - unity/FavelaURPTest/Assets/Favela/Models/CompositionV2IntegratedR6StageA5B/**
  - unity/FavelaURPTest/Assets/Favela/Scenes/FavelaCompositionV2IntegratedR6_StageA5B.unity (+ .meta)
  - verification/A-STAGEA-B2-01/**
Protected inputs:
  - blend/approved/**, blend/prototypes/**, blend/active/favela_neighborhood_composition_v2_integrated_r1..r5*.blend
  - All existing Unity scenes, Assets/Favela/Models/CompositionV2IntegratedR2..R5*, all existing materials (0 new materials), scripts, prefabs, ProjectSettings/**, Packages/**, plans/**, src/_layout_v3.pkl.
Acceptance criteria:
  - All Blender precheck gates PASS (0 coplanar, 0 R5 & internal overlaps, 0 floating, F01 cable clear, non-5B R5 unchanged except CABLE_Pole_P_1, both landmark key-views PASS, compat check PASS).
  - Unity build, parity verify, 39/39 route self-test, and Batch 5B probe PASS with 0 new materials.
  - Lean visual evidence (< ~8 MB) showing C01–C04, E01–E03 + sightline, F01–F02, and full 19-home neighborhood skyline.
  - Append report, checkpoint fields, and Owner manual Play Mode checklist to verification/A-STAGEA-B2-01/README.md (preserving this brief at the top).
Approval requirements:
  - STOP after validation and captures. Codex A independent review + Owner manual Play Mode approval required before committing, pushing, merging into main, or starting Batch 5C.
```
