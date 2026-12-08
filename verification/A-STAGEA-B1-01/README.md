# A-STAGEA-B1-01 — Objective 5, Batch 5A: Attached Residential Clusters (CL01, CL03, CL10)

This record holds the approved task specification for **Objective 5 — Batch 5A (`A-STAGEA-B1-01`)**, building the 3 remaining attached residential clusters (6 homes + B02 annex + D05–CL08 wedge closures + B03–S2 gated drainage gap) per the Owner-approved `A-STAGEA-PLAN-01` blueprint (`main` @ `2846088`, decisions D-1..D-8 all Option a).

## Task specification (brief)

```text
Task ID: A-STAGEA-B1-01 (Objective 5, Batch 5A: Attached Clusters CL01 [B01–B02], CL03 [B03–B04], CL10 [D05–D06])
Developer role: Developer A (Codex A plans and independently reviews read-only; Claude Opus implements in Blender and integrates into a versioned Unity review scene)
Branch and workspace: env/a-stagea-b1-01 from latest main in dedicated worktree C:\Users\erlik\Desktop\archer\Favela-gang-a-stagea-b1-01 (confirm git status --short --branch and git lfs pull first; run Unity batchmode ONLY in a disposable Unity copy outside the repo)
Task scope:
  Build and integrate Batch 5A (6 attached homes + B02 side-right annex + D05–CL08 wedge closures per D-3a + B03–S2 gated drainage gap per D-7) derived from blend/active/favela_neighborhood_composition_v2_integrated_r4_cl08.blend into a new collection NEW_STAGEA_5A, strictly reusing existing R4 materials (0 new Unity materials; avoid Concrete_Old, Paving, Fibrocement, Cable, Sign_Text):

  1. CL01 (Rua S12 — 2 attached homes + B02 annex, 5.0 m shared wall, ΔFFL 0.17 m):
     - B01 (Old_plastered 2F, 5.4 x 5.0 m, FFL 1.51, 2 risers): PlasterOld_Coral ground, raw Brick upper, parapet + stairhouse, 0.22 m rear cut retaining plinth, stepped party-wall seam to B02.
     - B02 (D_row 3F narrow 4.6 x 7.6 m through-block, FFL 1.34, 1 riser): PlasterInc_Sage ground, raw Brick upper, laje + tank + laundry, blank rear wall on S11, exposed 2.6 m blank party wall past B01, 0.36 m rear cut plinth; side-right 1F corrugated annex (1.6 x 6.6 m, floor Z 1.72 m).
  2. CL03 (Rua Principal — 2 attached homes, 5.8 m shared wall, ΔFFL 0.00):
     - B03 (D_low 1F shop/kiosk-front, 5.0 x 5.8 m, FFL 0.72, 1 riser): PlasterOld_Turq + Shutter_Steel facing Rua Principal, rough parapet + starter rebar; keep 0.77 m sliver to V2 S2 closed as a gated drainage gap (per D-7).
     - B04 (D_row 2F, 6.6 x 5.8 m, FFL 0.72, 1 riser): PlasterInc_Ochre ground, raw Brick upper, laje terrace + Tank_Blue, blank upper empena rising above B03, stepped 0.68 m plinth.
  3. CL10 (Rua S4 — 2 attached homes, 5.3 m shared wall, ΔFFL 0.41 m):
     - D05 (Old_plastered 2F, 6.6 x 6.2 m, FFL 4.43, 3 risers): PlasterOld_White + Blue trims, two-riser stepped party-wall seam to D06. Close the 3 sub-0.9 m sliver wedges against as-built CL08 (D01/D02/D03 rear annex) using CL08-style infill / service lean-to + quintal boundary wall & gate (per D-3a). If a gated quintal yard is formed, ensure at least one ground-floor yard door opens into it (lesson from CL08 D04).
     - D06 (D_row 2F narrow 4.6 x 5.6 m, FFL 4.84, 2 risers): PlasterInc_Pink ground, raw Brick upper; preserve the 1.49 m beco/quintal gap to CL08 D01 annex.

  4. Reusable generator & Blender build:
     - Store Batch 5A specs in a new data module src/favela_res/data/stagea_5a.py (mirroring cl08_pilot.py). Reuse unit.py, annex.py, and zfix.py; keep all existing V2 and CL08 specs byte-identical (use the _safe_layout guard so src/_layout_v3.pkl is never modified).
     - Save compressed LFS-tracked blend/active/favela_neighborhood_composition_v2_integrated_r5_stagea_5a.blend (do NOT modify R4 blend or any non-5A R4 object).
  5. Deterministic Blender pre-export gate:
     - 0 same-facing coplanar z-fighting pairs on new NEW_STAGEA_5A geometry (via zfix.resolve).
     - 0 unintended overlaps against existing R4 meshes/cables/roads/stairs/retaining walls AND 0 internal Batch 5A overlaps (steps vs walls/gates/annexes checked, lesson from CL08).
     - All corners grounded into R4 terrain or embedded in host walls (0 floating walls).
     - All 258 existing R4 objects bit-identical via mesh signature check.
     - Both landmark key views (Plaza & Rua do Alto) unchanged vs R4.
  6. Versioned FBX export & Unity integration (disposable Unity copy ONLY):
     - Export export/favela_composition_v2_integrated_r5_stagea_5a.fbx (+ .json) (LFS-tracked) to staging first so R4 export is untouched.
     - Import into NEW folder unity/FavelaURPTest/Assets/Favela/Models/CompositionV2IntegratedR5StageA5A/.
     - Build versioned Unity review scene Assets/Favela/Scenes/FavelaCompositionV2IntegratedR5_StageA5A.unity derived from FavelaCompositionV2IntegratedR4_CL08.unity (0 new materials; preserving HybridCameraV2, PlayerMannequin_180cm, CharacterController 1.80/0.30, 3 DoorLeafs, lighting, Mercadinho V2, CL08, and all R2/R3/R4 fixes).
  7. Unity automated validation (disposable copy):
     - Build PASS (0 new materials, exact mesh count = R4 + new 5A objects).
     - Parity verify PASS against FavelaCompositionV2IntegratedR4_CL08.unity.
     - Existing 39/39 route self-test PASS on FavelaCompositionV2IntegratedR5_StageA5A.unity.
     - Targeted Batch 5A street/capsule/camera probe along S12 (CL01), Rua Principal (CL03), S4 (CL10), and D05–CL08 boundaries: OverlapCapsule (r=0.30, h=1.80) free, 0 wall clips, 0 occluded frames.
  8. Compact visual evidence (< ~8 MB total under verification/A-STAGEA-B1-01/captures/):
     - 1 Blender top-down Batch 5A plan (showing CL01, CL03, CL10, B02 annex, D05–CL08 closures).
     - 6–8 Unity 1280x720 captures with the 1.80 m mannequin: CL01 on S12, CL03 on Rua Principal (including B03–S2 gated gap), CL10 on S4, D05–CL08 wedge closure/yard door, and a neighborhood skyline view.
Relevant skills: favela-world-review (Codex), favela-environment-build, favela-unity-pipeline (Claude)
Writable paths:
  - src/favela_res/data/stagea_5a.py (and minimal backwards-compatible helpers in src/favela_res/ only if needed)
  - blend/active/favela_neighborhood_composition_v2_integrated_r5_stagea_5a.blend
  - export/favela_composition_v2_integrated_r5_stagea_5a.fbx (+ .json)
  - unity/FavelaURPTest/Assets/Favela/Models/CompositionV2IntegratedR5StageA5A/**
  - unity/FavelaURPTest/Assets/Favela/Scenes/FavelaCompositionV2IntegratedR5_StageA5A.unity (+ .meta)
  - verification/A-STAGEA-B1-01/**
Protected inputs:
  - blend/approved/**, blend/prototypes/**, blend/active/favela_neighborhood_composition_v2_integrated_r1..r4*.blend
  - All existing Unity scenes, Assets/Favela/Models/CompositionV2IntegratedR2..R4*, all existing materials (0 new materials), scripts, prefabs, ProjectSettings/**, Packages/**, plans/**, src/_layout_v3.pkl.
Acceptance criteria:
  - All Blender precheck gates PASS (0 coplanar, 0 R4 & internal overlaps, 0 floating, 258/258 R4 unchanged, landmark views preserved).
  - Unity build, parity verify, 39/39 route self-test, and Batch 5A probe PASS with 0 new materials.
  - Lean visual evidence (< ~8 MB) showing all 3 clusters + D05–CL08 closures + skyline.
  - Append report, checkpoint fields, and Owner manual Play Mode checklist to verification/A-STAGEA-B1-01/README.md (preserving this brief at the top).
Approval requirements:
  - STOP after validation and captures. Codex A independent review + Owner manual Play Mode approval required before committing, pushing, merging into main, or starting Batch 5B.
```
