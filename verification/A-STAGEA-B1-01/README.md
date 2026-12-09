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

## Report — A-STAGEA-B1-01 (Claude Opus, Developer A implementation agent, 2026-12-09)

Status: **implemented and validated; STOPPED at the approval boundary.** Nothing committed, pushed or merged; no worktree deleted.
Codex A independent review and Owner manual Play Mode approval are required before any commit.

### Workspace and inputs

- Worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-stagea-b1-01`, branch `env/a-stagea-b1-01` from `main` @ `a745d92`; `git lfs pull` done.
- Source: `blend/active/favela_neighborhood_composition_v2_integrated_r4_cl08.blend` (md5 `c916c48ba289f34cda3e5239be49b1bb`, unchanged).
- Plot data: `plans/stageA_plot_plan_r2.json` (read-only) + the A-STAGEA-PLAN-01 blueprint (D-1..D-8 Option a).
- Tools: Blender 5.3 (background, `--factory-startup`); Unity 6000.3.12f1 batchmode **only** in the disposable copy
  `%LOCALAPPDATA%\Temp\favela-stagea-b1-01\FavelaURPTest` (Library seeded from the `favela-cl08-pilot-01` copy).
- Protected-layout guard `scripts/_safe_layout.py` (CL08 copy): `src/_layout_v3.pkl` md5 `5d91a5b3f312043d14ba118eaffbad60` before and after.

### Code changes (`src/favela_res/**`, backwards compatible)

| File | Change |
| --- | --- |
| `data/stagea_5a.py` (new) | Batch 5A data set: 6 unit specs (family specs + data patches; `families.py` unchanged), B02 side-right annex, B03–S2 gate + rear wall, D05–CL08 infill, D05 quintal wall + gate, key views. |
| `unit.py` (+15 lines) | Opt-in `u["rear_drain"]`: retaining upstand + channel behind a rear cut. A spec without the key builds exactly as before. |
| `annex.py` (+2 lines) | `build_boundary_wall` skips wall spans shorter than 0.02 m (degenerate slivers next to a post); none occur in CL08. |

`scripts/check_compat_5a.py` → `data/compat_5a.json`: **PASS, 34/34 identical** to git HEAD. It covers every `composition_v2_units` and
`cl08_pilot` unit, plus the CL08 annexes, quintal wall and infill, on both a synthetic ground function and `L.ground_z`.
It compares vertices, faces, materials and returned info exactly.

### Batch 5A as built (collection `NEW_STAGEA_5A`, prefix `S5A_`, 41 meshes in 11 groups)

| Plot | Family / storeys | FFL (plan = R4 rule) | Entrance(s) | Notes |
| --- | --- | --- | --- | --- |
| B01 | Old_plastered 2F | 1.51 | door, 2 risers | PlasterOld_Coral ground, raw Brick upper, Brick parapet + stairhouse; rear drain 0.32 m (0.22 m rear cut) |
| B02 | D_row 3F | 1.34 | door, 2 risers | PlasterInc_Sage ground, Brick upper, laje + tank + laundry, blank back wall on S11; rear drain 0.40 m |
| B02 annex | side-right 1F, 6.6 × 1.6 m | floor 1.72 | door80 on the S11 end | Brick walls, corrugated sheet roof; 3 internal risers (+0.38 m) behind the internal doorway |
| B03 | D_low 1F | 0.72 | Shutter_Steel roll + door, 1 riser each | PlasterOld_Turq shop front, rough parapet + starter rebar |
| B04 | D_row 2F | 0.72 | door, 1 riser | PlasterInc_Ochre ground, front laje terrace, Tank_Blue, blank empena above B03; stepped base course (0.30 m rise to the back) |
| D05 | Old_plastered 2F | 4.43 | stair door80 in a **0.90 m alcove** (4 risers inside); flat door (3 risers); **yard door80** on the left wall (4 risers into the yard) | PlasterOld_White, PlasterInc_Blue trims, Door_Metal_Blue |
| D06 | D_row 2F | 4.84 | door, 2 risers | PlasterInc_Pink ground; the 1.49 m beco to CL08 D01 is kept open |

Closures:

- **CL03 / D-7:** the 0.73 m gap between B03 and the V2 S2 stair is closed by:
  - a front masonry wall with a 0.52 m steel gate leaf, 1.60 m high;
  - a rear wall (top 1.755 m).

  The gap is drainage only.
- **CL10 / D-3a:**
  - **(c) infill:** solid Brick infill of the 0.85–1.13 m corridor between D05's back and the CL08 D02 / D01 backs. It sits 0.03 m clear of
    every CL08 face. Its top is at 5.80 m, below the lowest CL08 rear-window frame (5.94 m).
  - **(b) quintal wall:** 2.6 m long, 1.20 m high, with a 1.0 m gate. It runs from D05's front-left corner and encloses the yard in front
    of the CL08 D03 rear annex.
  - **Yard door:** D05's ground-floor yard door80 (left wall, u 0.75) opens into the yard (CL08 D04 lesson). Its steps are 0.45 m from the
    wall's inner face and 0.43 m from the D03 rear annex.
  - **No lean-to.** Every lean-to footprint here would cover the CL08 D03 rear-annex back door / window or the CL08 D01 / D02 rear windows.
  - The pocket behind the yard pinch stays the as-built back yard of the D03 rear annex, reached by that annex's own back door.

Materials: 34 existing `NEW_*` materials, 0 new. None of Concrete_Old / Paving / Fibrocement / Cable / Sign_Text.

Deviations from the brief (all forced by the riser rule ≤ 0.18 m or by the gates below):

- B02 has 2 front risers (brief: 1).
- D05 risers are 4 / 3 / 4 (brief: 3).
- B01's rear drain is 0.32 m instead of 0.40 m: at 0.40 m its corner stood 0.02 m inside Rua S11.
- D05's stair door is recessed 0.90 m: outward steps would stand 0.12 m inside Rua S4.
- No lean-to, for the reason given above.

### R5 source blend

- File: `blend/active/favela_neighborhood_composition_v2_integrated_r5_stagea_5a.blend`, LFS, compressed.
- Size and md5: 6 468 273 bytes, md5 `a5142560f735e47193892827a22c9baf`.
- Built by `scripts/make_r5_source.py`; log in `data/r5_source_log.json`.

Coplanar resolver: `zfix.resolve` on the 41 new meshes, with the 25 nearby R4 meshes as read-only context. It needed 4 passes:
1274 → 105 → 11 → 2 → 0 same-facing pairs. R4 context triangles are cached once and clipped to the 5A bounds. That change is local to
this script; `zfix.py` is unchanged. It cut the build from more than 10 min to 22 s.

### Pre-export gate (`scripts/precheck_r5.py` → `data/precheck_r5.json`): **PASS**

| Gate | Result |
| --- | --- |
| G4 R4 parity | 268/268 R4 `bpy` objects unchanged (200 meshes; 205 R4 objects in the R4 FBX). The brief's "258" matches none of these counts, so all three are reported. Materials identical (96); only `NEW_STAGEA_5A` / `S5A_*` collections added. |
| G1 coplanar z-fighting | **0 same-facing pairs**, per cluster with R4 context: CL01 7036 + 15 600 triangles, CL03 5200 + 11 224, CL10 6480 + 23 064. The 1501 opposite-facing pairs are back-to-back contact faces, not z-fighting. |
| G2a overlaps with R4 | **0** against the 33 nearby non-terrain R4 meshes (CL08, stairs, retaining walls, roads, V2 buildings); 18 terrain contacts are footings. |
| G2b street corridors | 0 vertices below 2.30 m inside any street corridor. Closures stand ≥ 1.15 m from every street. |
| G2c internal 5A overlaps | **0 unexpected.** Real penetrations (both triangles cross each other's plane by more than 1 mm inside the other triangle) occur only at the allowed joints: the 3 party seams (≤ 0.030 m from the shared wall line; plinth outsets and parapet caps) and the B02 annex on its host wall (≤ 0.028 m). |
| G2d door steps | All 9 entrance step sets have 0 penetrations against any 5A or R4 mesh. D05 yard steps: 0.45 m to the quintal wall's inner face, 0.43 m to the CL08 D03 rear annex, 1.54 m to its side annex (gate ≥ 0.30 m). |
| G3 grounding | 152 base parts, 610 base corners: **0 floating**; embedding 0.018–0.854 m. |
| G5 key views | Plaza → landmark and Rua do Alto → landmark: 555 rays each. Ray results are identical with 5A shown and hidden; **0 rays blocked by 5A** (visible 0.629 / 0.895, as in R4). |
| G6 layout pickle | unchanged. |

### Export (`scripts/export_r5_stagea_5a.py` → `data/export_r5_log.json`)

- `export/favela_composition_v2_integrated_r5_stagea_5a.fbx`: 7 811 148 bytes, md5 `5ce7ab5e6ac6e8f68cb65f26fd7a5edd`, LFS.
- `.json`: md5 `d58ed04ac2c0819e8977484c86c8f62a`.
- 246 objects: R4 205 + **41 S5A**, all role `static`.
- The JSON carries over the c1_fix / hf_fix / integration / rear_facade_fix / mkt_interior_v2 / cl08_pilot blocks and adds a `stagea_5a` block.
- Written to an empty staging folder first. The R3 and R4 FBX md5s are unchanged (`3fac39df…`, `767dfe96…`).

### Unity (disposable copy only; runner `scripts/run_unity_s5a.ps1`)

Task helpers were generated by name substitution from the CL08 ones (`scripts/unity/`) and installed only in the copy, under `Assets/StageA5A01`.
Only these were copied back:

- `Assets/Favela/Models/CompositionV2IntegratedR5StageA5A/**` (FBX + JSON + `.meta`s) and the folder `.meta`;
- `Assets/Favela/Scenes/FavelaCompositionV2IntegratedR5_StageA5A.unity` (+ `.meta`; scene GUID `b3d6bbf6ad59f2d449c6acc2bb69517d`).

| Step | Result | Evidence |
| --- | --- | --- |
| Build (`FavelaR5StageA5ABuilder`) | **PASS**, 20/20 checks, 0 compile errors, 0 materials created | `data/unity_build_report.json` |
| Parity verify vs `FavelaCompositionV2IntegratedR4_CL08.unity` | **PASS**, 15/15. 0 differences outside the 41 S5A objects; root children = R4 children (same order) + 41; every R4 FBX mesh identical in the R5 FBX; added meshes are exactly the 41 S5A meshes (mesh count = R4 + 41). Also intact: 41 static non-convex MeshColliders, existing materials only, CharacterController 1.80/0.30, 3 DoorLeafs, HybridCameraV2, mannequin 27/27, Mercadinho V2, the 41 CL08 objects with colliders. | `data/unity_verify_report.json` |
| Route self-test (existing `PlayableSelfTestCompV2R1`) | **PASS 39/39** on the R5 scene | `data/route_selftest_r5_stagea_5a.json` |
| Batch 5A probe (`S5AProbe`) | **PASS** (see below) | `data/s5a_probe_result.json`, `data/s5a_probe_telemetry.csv` |

Probe sweeps (capsule r 0.30 and 0.32, from walking surface + 0.30 m up to 1.80 m, every 0.10 m, all colliders) cover 19 paths:

- Rua S12, Rua Principal and Rua S4: centre line and 0.40 m toward the batch;
- every 5A front entrance from far to foot to the steps (into the D05 alcove);
- S11 → B02 annex door;
- Rua Principal → B03 gap gate;
- S4 → D05 quintal gate (outside face);
- inside the yard, gate → yard-door steps;
- the beco behind D06 on the CL08 side.

Result: **1452/1452 samples free at r 0.30**, 0 street blocks. Also 14 scripted walks reached every waypoint, with 4 yaw sweeps.
Over 5385 frames: **0 wall clips** (near-plane corner 0.079 m), **0 occluded frames**, 0 line-of-sight losses.

Probe run 1 failed on one path only, which was my probe-path error. It walked S4 → through the quintal gate → yard door. The gate leaf is a
closed static mesh, like the CL08 quintal gate, so 6 samples hit `S5A_Quintal_D05_Wall_Details` and the walk stuck at the gate. The fix
split the path at the gate (outside face and inside yard) and moved the yard capture pose out of the wall thickness. Run 2 passed.
Run 3 only re-aimed the P03 capture: same PASS figures.

### Visual evidence (`verification/A-STAGEA-B1-01/captures/`, 0.85 MB in total)

| File | View |
| --- | --- |
| `B01_stagea_5a_plan_topdown.jpg` | Blender top-down plan, three 17 m panels: CL01 + B02 annex, CL03 + B03–S2 gated gap, CL10 + (c) infill, (b) quintal wall + gate, yard door, CL08 neighbours |
| `P01_CL01_S12_B01_B02.jpg` | CL01 from Rua S12 (B01 Coral, B02 Sage entrances and steps) |
| `P02_CL01_S12_B02_annex.jpg` | B02 brick upper floors and side annex from the S12 east end |
| `P03_CL03_RP_B03_S2_gate.jpg` | CL03 from Rua Principal: S2 stair, gated gap, B03 roll + door, B04 |
| `P04_CL03_RP_B04_B03.jpg` | CL03 from the west along Rua Principal |
| `P05_CL10_S4_D05_D06.jpg` | CL10 from Rua S4 (CL08 D03 annexes left, D05 / D06 behind) |
| `P06_D05_quintal_gate_closure.jpg` | D05 quintal wall + gate between the CL08 D03 annex and D05; D05 stair alcove and flat door |
| `P07_D05_yard_door_steps.jpg` | Inside the yard: gate, yard door80 steps (camera pulled in by the tight yard) |
| `P08_skyline_CL10_CL08.jpg` | Skyline from the north end of S4 over D06 / D05 toward CL08 and the district |

### Checks not performed

- Manual keyboard-and-mouse Play Mode; the Owner checklist is below.
- Codex A independent review.
- The capsule probe cannot walk through the closed static gates or doors. The yard was probed by teleporting inside the gate, so it is
  reachable in play only if gates and doors are made interactive later (same as CL08).
- G2a uses BVH triangle overlap, so R4 cable curves (no faces) are not overlap-tested. They are listed in the context, and the G5 rays and the
  probe found no conflicts.
- No Batch 5B / 5C work was started.

### Known limitations

- Static, non-interactive gates (B03 gap, D05 quintal) and doors: same contract as CL08.
- Interiors are not modelled (D05 alcove back wall, B02 annex internal risers are recorded as notes / openings only).
- Flat-colour lookdev of the existing NEW_* materials; no new textures.

### Owner manual Play Mode checklist (`FavelaCompositionV2IntegratedR5_StageA5A.unity`)

1. Open the scene (it is added beside, not replacing, `…R4_CL08.unity`), press Play and walk with the 1.80 m mannequin.
2. **CL01 / Rua S12:** B01 and B02 front steps, no gaps at the B01/B02 party seam or the stepped roof line. Check the B02 annex door80 from Rua S11 and the B01/B02 rear drains from S11.
3. **CL03 / Rua Principal:** B03 roll shutter + door, B04 door. Check that the B03–S2 gate reads as a closed drainage gap with no see-through crack against the S2 stair, and the B04 empena above B03.
4. **CL10 / Rua S4:** D05 stair door in its 0.90 m alcove (walk up the risers), D05 flat door, D06 door. The beco north of D06 stays open.
5. **D05–CL08 closures:** quintal wall + gate beside the CL08 D03 side annex; yard door steps seen over the gate. Behind D05: no visible slit between D05 and CL08 D01/D02, and the infill top stays below the CL08 rear windows.
6. **Camera:** orbit in the S12 / Rua Principal / S4 corners and at the quintal gate. Expect no wall clipping, flicker or z-fighting on the new facades or party seams.
7. **Key views:** Plaza → landmark and Rua do Alto → landmark unchanged vs R4.
8. Regression: CL08, Mercadinho V2, the 3 DoorLeafs and the route around the V10 home behave as in R4_CL08.

### Checkpoint fields

- **Task:** A-STAGEA-B1-01 (Objective 5, Batch 5A: CL01, CL03, CL10). Developer A; Claude Opus.
- **Branch / base:** `env/a-stagea-b1-01` from `main` @ `a745d92`; uncommitted.
- **Changed tracked files:** `src/favela_res/unit.py`, `src/favela_res/annex.py`.
- **New files:**
  - `src/favela_res/data/stagea_5a.py`;
  - `blend/active/favela_neighborhood_composition_v2_integrated_r5_stagea_5a.blend` (LFS);
  - `export/favela_composition_v2_integrated_r5_stagea_5a.fbx` (LFS) + `.json`;
  - `unity/FavelaURPTest/Assets/Favela/Models/CompositionV2IntegratedR5StageA5A/**` + `.meta`;
  - `unity/FavelaURPTest/Assets/Favela/Scenes/FavelaCompositionV2IntegratedR5_StageA5A.unity` + `.meta`;
  - `verification/A-STAGEA-B1-01/{scripts,data,captures}/**`.
- **Protected inputs unchanged:**
  - R4 blend `c916c48b…`;
  - R3 / R4 FBX `3fac39df…` / `767dfe96…`;
  - `src/_layout_v3.pkl` `5d91a5b3…`;
  - no existing Unity scene, model folder, material, script, prefab, `ProjectSettings` or `Packages` file modified (`git status` shows only the paths above);
  - `plans/**` untouched.
- **Results:**
  - compat 34/34;
  - Blender precheck PASS (G1–G6);
  - Unity build PASS 20/20;
  - parity verify PASS 15/15;
  - route 39/39;
  - 5A probe PASS (1452/1452 free, 0 clips, 0 occluded);
  - 0 new materials;
  - captures 0.85 MB.
- **Open:** Codex A review; Owner Play Mode approval; then commit / push / PR only on explicit Owner approval. Batch 5B is not started.

### Owner approval (2026-12-09)

Codex A independently verified Batch 5A: precheck PASS, compat 34/34, Unity build 20/20, verify 15/15, route 39/39, probe PASS and 9/9
captures. The Owner reviewed `FavelaCompositionV2IntegratedR5_StageA5A.unity` in Play Mode and **APPROVED Batch 5A** ("looks good").

**Next:** commit on `env/a-stagea-b1-01`, push, PR against `main`, then STOP. No merge, no worktree deletion and no Batch 5B start without
further Owner approval.
