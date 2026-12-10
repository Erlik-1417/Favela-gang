# A-STAGEA-B3-01 — Objective 5, Batch 5C (Final Stage A): 5 Street Kiosks (A01–A05) + Street Edge R2 Rollout

This record holds the approved task specification for **Objective 5 — Batch 5C (`A-STAGEA-B3-01`)**, the final construction batch completing the **Stage A 60 × 60 m neighborhood**: 5 street kiosks (`A01–A05`), the authorized `CABLE_S4_Service` reroute at `A04`, local Street Edge R2 rollout along the newly built Stage A frontages, and final Unity integration (`FavelaCompositionV2IntegratedR7_StageAFinal.unity`), per the Owner-approved `A-STAGEA-PLAN-01` decisions (`D-2a`, `D-4a`, `D-6a`, `D-7`, `D-8`).

## Task specification (brief)

```text
Task ID: A-STAGEA-B3-01 (Objective 5, Batch 5C — Final Stage A: 5 Kiosks A01–A05 + A04 Cable Reroute + Street Edge R2 Rollout)
Developer role: Developer A (Codex A plans and independently reviews read-only; Claude Opus implements in Blender and integrates into the final Stage A Unity review scene)
Branch and workspace: env/a-stagea-b3-01 from latest main in dedicated worktree C:\Users\erlik\Desktop\archer\Favela-gang-a-stagea-b3-01 (confirm git status --short --branch and git lfs pull first; run Unity batchmode ONLY in a disposable Unity copy outside the repo)
Task scope:
  Build and integrate Batch 5C (5 street kiosks A01–A05 + authorized CABLE_S4_Service facade reroute at A04 + local Street Edge R2 transition rollout along the new Stage A building frontages) derived from blend/active/favela_neighborhood_composition_v2_integrated_r6_stagea_5b.blend into a new collection NEW_STAGEA_5C, strictly reusing ONLY the 39 existing R4–R6 materials (0 new Unity materials; avoid Concrete_Old, Paving, Fibrocement, Cable, Sign_Text):

  1. Five Street Kiosks (1F D_low / neighborhood kiosk typology, distinct sun-faded colors & shutter/awning/sign-board variety):
     - A01 (Rua Principal west, steep 1.03 m fall — per Owner-approved D-4a & D-7):
       * Build as a counter-service neighborhood kiosk (banca / quiosque): street-facing service counter + shutter/awning toward Rua Principal (ZERO outward steps intruding into Rua Principal!), with a staff door near grade on the high rear side, corrugated roof, and a stepped/porao concrete base grounded cleanly into the 1.03 m slope.
       * Verify Unity camera clearance along the nearby alley_to_west_end / slope_down_to_rua_principal route segment (~1.38 m away; 0 camera-inside-geometry frames).
     - A02 (Plaza west — per D-7):
       * Shift ~0.30 m clear of PROP_Plaza_TreeBench (was 0.12 m) without moving protected props or encroaching on the street; keep clean drainage clearance to V2 W2.
     - A03 (Plaza east):
       * 1F D_low kiosk with Sign_Board fascia facing S1/Plaza, >= 1.0 m clearance to R1 004, clean 1-riser entrance.
     - A04 (Rua Principal SE — per D-6a & D-7):
       * Shift >= 0.20 m east (or trim slightly) to maintain >= 0.60 m clearance from V2 S4's window side (was 0.41 m).
       * Reroute CABLE_S4_Service cleanly to a facade anchor on A04 (or clear above its parapet >= 0.60 m; explicitly authorized single-cable edit in R7 blend per D-6a).
     - A05 (Rua S1 / east of Mercadinho — per Owner-approved D-2a & D-8):
       * Relocate/shrink to ~3.0 x 3.0 m (at >= 0.60 m from Mercadinho shell) so it stays >= 0.80–1.00 m clear of the to_roof_stair_foot route self-test waypoint (53.6, 12.6)–(53.9, 16.0). Do NOT touch the route self-test! Use a recessed entrance if steps approach S1.

  2. Stage A Street Edge R2 Local Rollout (grounded transitions along new Stage A frontages):
     - Inspect the approved Street Edge R2 reference in blend/approved/ (read-only) to match its local curb / concrete transition / step-landing language.
     - Add clean, lightweight, z-fight-free local street-edge strips / plinth-to-street landing curbs along the new Stage A building frontages (CL08, Batch 5A, Batch 5B, Batch 5C) where building plinths meet sloped streets/lanes, strictly reusing existing R6 materials (0 new Unity materials), with 0 overlaps against existing terrain/curbs/stairs/buildings/route waypoints and 0 coplanar z-fighting. Do NOT modify existing R6 terrain mesh or any existing R6 building.

  3. Reusable generator & Blender build:
     - Store Batch 5C specs in a new data module src/favela_res/data/stagea_5c.py (mirroring stagea_5a.py / stagea_5b.py). Reuse unit.py, annex.py, and zfix.py (cached context triangles); keep all existing V2, CL08, Batch 5A, and Batch 5B specs byte-identical (run compat check; use _safe_layout guard so src/_layout_v3.pkl is never modified).
     - Save compressed LFS-tracked blend/active/favela_neighborhood_composition_v2_integrated_r7_stagea_final.blend (do NOT modify R6 blend or any non-5C R6 object except the authorized CABLE_S4_Service curve reroute).
  4. Deterministic Blender pre-export gate:
     - 0 same-facing coplanar z-fighting pairs on new NEW_STAGEA_5C geometry (via zfix.resolve).
     - 0 unintended overlaps against existing R6 meshes/retaining walls/stairs/streets/props AND 0 internal Batch 5C overlaps; verify CABLE_S4_Service is clear of A04.
     - All corners grounded into R6 terrain (0 floating walls/curbs).
     - All non-5C R6 objects (except authorized CABLE_S4_Service) bit-identical via mesh signature check.
     - Both landmark key-view ray-casts PASS: Plaza upper half >= 0.85 and Rua do Alto upper half >= 0.78.
  5. Versioned FBX export & Final Stage A Unity integration (disposable Unity copy ONLY):
     - Export export/favela_composition_v2_integrated_r7_stagea_final.fbx (+ .json) (LFS-tracked) via staging folder so R6 export is untouched.
     - Import into NEW folder unity/FavelaURPTest/Assets/Favela/Models/CompositionV2IntegratedR7StageAFinal/.
     - Build versioned Unity review scene Assets/Favela/Scenes/FavelaCompositionV2IntegratedR7_StageAFinal.unity derived from FavelaCompositionV2IntegratedR6_StageA5B.unity (0 new materials; preserving HybridCameraV2, PlayerMannequin_180cm, CharacterController 1.80/0.30, 3 DoorLeafs, lighting, Mercadinho V2, CL08, Batch 5A, Batch 5B, and all R2–R6 fixes).
  6. Unity automated validation (disposable copy):
     - Build PASS (0 new materials, exact mesh count = R6 + new 5C objects).
     - Parity verify PASS against FavelaCompositionV2IntegratedR6_StageA5B.unity.
     - Existing 39/39 route self-test PASS on FavelaCompositionV2IntegratedR7_StageAFinal.unity (confirming A05 relocation & A01 camera clearance cause 0 regressions).
     - Targeted Batch 5C street/capsule/camera probe covering A01–A05, Plaza, Rua Principal, Mercadinho east/stair foot, and sampled Street Edge frontages: OverlapCapsule (r=0.30, h=1.80) free, 0 wall clips, 0 occluded frames.
  7. Compact visual evidence (< ~8 MB total under verification/A-STAGEA-B3-01/captures/):
     - 1 Blender top-down full 60 x 60 m Final Stage A Master Plan (all 19 homes + 5 kiosks + Street Edge).
     - 7–8 Unity 1280x720 captures with the 1.80 m mannequin: A01 counter-service kiosk on Rua Principal, A02 & A03 Plaza kiosks, A04 + rerouted cable, A05 clear of Mercadinho & stair foot, Street Edge transition closeup, and 2 wide Stage A 60 x 60 m neighborhood skyline / elevated street views.
Relevant skills: favela-world-review (Codex), favela-environment-build, favela-unity-pipeline (Claude)
Writable paths:
  - src/favela_res/data/stagea_5c.py (and minimal backwards-compatible helpers in src/favela_res/ only if needed)
  - blend/active/favela_neighborhood_composition_v2_integrated_r7_stagea_final.blend
  - export/favela_composition_v2_integrated_r7_stagea_final.fbx (+ .json)
  - unity/FavelaURPTest/Assets/Favela/Models/CompositionV2IntegratedR7StageAFinal/**
  - unity/FavelaURPTest/Assets/Favela/Scenes/FavelaCompositionV2IntegratedR7_StageAFinal.unity (+ .meta)
  - verification/A-STAGEA-B3-01/**
Protected inputs:
  - blend/approved/**, blend/prototypes/**, blend/active/favela_neighborhood_composition_v2_integrated_r1..r6*.blend
  - All existing Unity scenes, Assets/Favela/Models/CompositionV2IntegratedR2..R6*, all existing materials (0 new materials), scripts, prefabs, ProjectSettings/**, Packages/**, plans/**, src/_layout_v3.pkl.
Acceptance criteria:
  - All Blender precheck gates PASS (0 coplanar, 0 R6 & internal overlaps, 0 floating, A04 cable clear, non-5C R6 unchanged except CABLE_S4_Service, both landmark key-views PASS, compat check PASS).
  - Unity build, parity verify, 39/39 route self-test (proving A05 & A01 safe), and Batch 5C probe PASS with 0 new materials.
  - Lean visual evidence (< ~8 MB) showing all 5 kiosks, Street Edge rollout, and the complete Stage A 60 x 60 m neighborhood.
  - Append report, checkpoint fields, and Owner manual Play Mode checklist to verification/A-STAGEA-B3-01/README.md (preserving this brief at the top).
Approval requirements:
  - STOP after validation and captures. Codex A independent review + Owner manual Play Mode approval required before committing, pushing, merging into main, or declaring Objective 5 (Stage A 60 x 60 m) complete.
```
