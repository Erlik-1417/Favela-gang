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

## Report — A-STAGEA-B2-01 (Claude Opus, Developer A implementation agent, 2026-12-09)

Status: **implemented and validated; STOPPED for Codex A review and Owner Play Mode approval.** Nothing is committed, pushed or merged; no
worktree was deleted.

### Workspace and inputs

- Worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-stagea-b2-01`, branch `env/a-stagea-b2-01` from `main` @ `5e73272` (git lfs pulled).
- Source: R5 blend `favela_neighborhood_composition_v2_integrated_r5_stagea_5a.blend` (md5 `a5142560…`, asserted by every script).
- Pipeline reused from A-STAGEA-B1-01: `src/favela_res/{unit,annex,zfix}.py`, `_safe_layout` guard (pickle `5d91a5b3…` checked after
  every run), staged FBX export, disposable Unity copy `%LOCALAPPDATA%\Temp\favela-stagea-b2-01` (Library seeded from `favela-stagea-b1-01`).

### Code changes

- `src/favela_res/unit.py` (+17 lines, opt-in): `entrance_recess` entries may carry `steps="outward"`. The door sits `depth` m inside the
  facade, the first riser(s) fill the recess and the rest step out onto the street side; nothing changes for specs without the flag.
  `scripts/check_compat_5b.py` → `data/compat_5b.json`: **54/54 existing specs (V2, CL08, Batch 5A units, annexes, closures) byte-identical**.
- `src/favela_res/data/stagea_5b.py` (new): 9 unit specs, E01 chamfer frame (D-1a), C01/C02 annex specs, cable re-route geometry.

### Batch 5B as built (collection `NEW_STAGEA_5B`, prefix `S5B_`, 57 meshes)

| Home | Family / storeys | Built W × D (m) | FFL plan / built | Entrance | Notes |
| --- | --- | --- | --- | --- | --- |
| C01 | D_sheet 2F | 6.6 × 5.0 | 5.58 / 5.579 | 2 risers | PlasterInc_Blue + Brick; corrugated mono-pitch; side-left annex 3.0 × 2.4, floor 6.13 (4 internal risers) |
| C02 | D_row 3F | 6.6 × 5.2 | 4.94 / 4.939 | 2 risers | PlasterOld_Ochre + Brick; covered varanda (f2 slab_rect 0–1.5 m); stepped porão base (back, 0.56 m exposed, 2 vents); side-left annex 2.92 × 1.6, floor 4.79 |
| C03 | Old_plastered 2F | 6.25 × 4.34 (shift 0.35) | 5.70 / 5.665 | **recess 0.40**, 3 risers | PlasterOld_Coral; porão base right side; 0.294 m clear of the retaining wall (D-5a) |
| C04 | D_row 3F | 6.6 × 5.8 | 4.99 / 4.992 | 3 risers | PlasterInc_Grey + Brick, rear frame upper (f2 2.3–5.8 m), tank stand, hatch; downpipe moved left; walls 1.580 m from C6 |
| E01 | D_row 2F, chamfered | 6.0 × 4.4 → pentagon 22.75 m² | 3.20 / 3.197 | **recess 0.20** on the chamfer, 2 risers | PlasterInc_Turq; front-right corner cut along the Rua do Alto corridor (chamfer 5.57 m at 14.05°, all parts above FFL ≥ 1.21 m from the sight line); meter on the left wall |
| E02 | D_row 1F + laje | 6.6 × 5.2 | 6.24 / 6.235 | **recess 0.20**, 2 risers | PlasterOld_Turq; laje terrace with laundry, tank stand, hatch |
| E03 | D_row 1F + laje | 6.28 × 4.60 | 5.96 / 5.943 | **recess 0.20**, 2 risers | PlasterInc_Sage; porão base left (0.49 m) + 3 vents; 0.273 m clear of the retaining wall (D-5a) |
| F01 | D_row 3F | 6.6 × 5.0 | 0.79 / 0.786 | **2 risers** (0.097 m) | PlasterInc_Coral + Brick; 2 Metal_Dark cable brackets on the slab band |
| F02 | Old_plastered 2F | 4.6 × 8.0 | 2.48 / 2.479 | recess 0.20, **3 risers** | PlasterOld_Blue; blank back walls toward S6 |

Rear drain / retaining strips built (width): C01 0.08, E01 0.15, E02 0.30, F02 0.20 m.

**CABLE_Pole_P_1 (D-6a):** the only edited R5 object. The spline keeps its end points (pole tops), order, resolution and material. It now sags
from the west pole to bracket A on F01's front slab band (z 6.615), turns at the front-left corner 0.07 m off the slab face, and runs along
the left slab band to bracket B, then up to the east pole (11 → 15 points). R5 cable samples inside F01: 34 → R6: 0.

### Deviations from the brief (for Codex A / Owner decision)

1. **E01 is a chamfered pentagon** (22.75 m², brief ~23 m²) instead of a shifted rectangle. Its door is on the chamfer (recess 0.20). There
   are no front-wall openings; the remaining right wall carries one window per floor.
2. **F02 has 3 risers + a 0.20 m recess** (brief: 2 risers). The FFL is 0.37 m above the street. Precheck run 1 found 3 outward risers reaching
   0.10 m into Rua S6, so the first riser moved into a recess.
3. **Trimmed sizes** (to clear the retaining wall and the 0.25 m D-5a margin):
   - C03 is 6.25 × 4.34 m (brief 6.6 × 4.8);
   - E03 is 6.28 × 4.60 m (brief 6.6 × 5.0);
   - the C02 annex is 2.92 × 1.6 m (brief 1.6 × 4.2).
4. **C04 to C6:** walls and footprint keep the 1.58 m plan clearance; the plinth outset reaches 1.557 m from C6.
5. **Rear-cut figures:** the brief gives C01 0.31, E01 0.18 and F02 0.45 m; the strip widths above differ. I treated the brief values as cut
   depths and sized the strip widths to street clearance (C01's rear strip is limited by S8). Codex A should confirm this reading.
6. **No tank on C01** (no free roof area under the mono-pitch). The annexes have no street door (windows only, internal risers noted).
7. **Eaves overhang S10 above headroom:** E02/E03 roofs and awnings reach up to 0.40 m over S10, all above 2.30 m. G2b allows this; it is the
   same rule as Batch 5A.

### R6 source blend

- `scripts/make_r6_source.py` → `blend/active/favela_neighborhood_composition_v2_integrated_r6_stagea_5b.blend`: md5 `eb10bcca762b719454243fcf5356f40c`, 6,664,413 bytes, compressed, LFS.
- 57 new meshes, 319/320 R5 objects unchanged, 1 changed (`CABLE_Pole_P_1`).
- zfix pairs 1920 → 103 → 10 → 2 → 0.
- 32 materials used, all existing `NEW_*`; none of Concrete_Old / Paving / Fibrocement / Cable / Sign_Text; 0 created.
- Log: `data/r6_source_log.json`.

### Pre-export gate (`scripts/precheck_r6.py` → `data/precheck_r6.json`): **PASS** (12/12)

| Gate | Result |
| --- | --- |
| G4 R5 parity | PASS: 319 unchanged, only `CABLE_Pole_P_1` changed (authorized), 0 missing, materials equal (96) |
| G1 coplanar z-fight | PASS: 0 same-facing coplanar pairs on all 9 homes (context 11,955 triangles) |
| G2a overlap vs R5 | PASS: 0 overlaps (terrain contacts only) |
| G2b street corridors | PASS: 0 vertices below 2.30 m inside a corridor |
| G2c internal 5B overlaps | PASS: only the two annex–host joints |
| G2d door steps | PASS: 9/9 entrances |
| G3 grounding | PASS: 0 floating of 255 parts / 1021 base corners |
| G5 key views (upper half, h ≥ 9 m) | PASS: Plaza 0.884 (gate 0.85, R5 0.884); Rua do Alto 0.856 (gate 0.78, R5 1.0). The whole-proxy fraction falls on Rua do Alto from 0.895 to 0.443, mostly E03's walls on the lower half |
| G7 cable | PASS: end points unchanged; 0 overlaps except 26 tri-pairs inside the pole-top fittings within 0.5 m of the ends (as in R5); clearance to F01 0.05 m (brackets excluded); pole clearance beyond 0.5 m 0.065 m (R5 0.062 m) |
| G8 retaining wall (D-5a) | PASS: C03 0.294, E03 0.273, C02 annex 0.284 m (≥ 0.25) |
| G9 sites | PASS: C04 walls to C6 1.580 m; E01 above-FFL parts ≥ 1.21 m from the Rua do Alto line (buffer 1.20) |
| G6 layout pickle | PASS: `5d91a5b3…` |

Run 1 failed G2b (F02 steps, see deviation 2). Run 2 failed G7/G9:
- the cable's pole-top attachment needed a gate matching R5;
- E01's sills and meter projected into the buffer, fixed by moving the chamfer wall 0.06 m inward and the meter to the left wall;
- C04's downpipe moved to the left.

Run 3 passed.

### Export (`scripts/export_r6_stagea_5b.py` → `data/export_r6_log.json`)

- `export/favela_composition_v2_integrated_r6_stagea_5b.fbx`: md5 `9263adcdbddd747e7647091595543582`, 8,203,932 bytes, LFS.
- `.json`: md5 `da434bbad0af5e0490dff960657a06b6`, 303 objects, 57 S5B (role static).
- The JSON carries the R5 blocks over unchanged (including `stagea_5a`) and adds `stagea_5b` with the cable re-route note.
- Exported through a staging folder. R3 / R4 / R5 FBX md5s unchanged (`3fac39df…`, `767dfe96…`, `5ce7ab5e…`); the R5 JSON is unchanged too.

### Unity (disposable copy only; runner `scripts/run_unity_s5b.ps1`)

The helpers in `scripts/unity/` were generated from the B1 ones by name substitution and installed only in the copy, under `Assets/StageA5B01`. The R6 verify adds two things:
- the authorized cable mesh exception;
- Batch 5A and cable checks.

Copied back: `Assets/Favela/Models/CompositionV2IntegratedR6StageA5B/**` (+ folder `.meta`) and `Assets/Favela/Scenes/FavelaCompositionV2IntegratedR6_StageA5B.unity` (+ `.meta`, GUID `f9c16e1951e1f554ab909a8fa040c1f5`).

| Step | Result | Evidence |
| --- | --- | --- |
| Build (`FavelaR6StageA5BBuilder`) | **PASS** 20/20, 0 compile errors, 0 materials created | `data/unity_build_report.json` |
| Parity verify vs `FavelaCompositionV2IntegratedR5_StageA5A.unity` | **PASS** 17/17. See the list below. | `data/unity_verify_report.json` |
| Route self-test | **PASS 39/39** on the R6 scene | `data/route_selftest_r6_stagea_5b.json` |
| Batch 5B probe (`S5BProbe`) | **PASS** | `data/s5b_probe_result.json`, `data/s5b_probe_telemetry.csv` |

Parity verify details:
- 0 unexpected differences: 23,142 reference properties, 5,009 expected additions (57 S5B objects).
- Root children = R5 children in the same order, plus 57.
- 245/246 R5 meshes identical; the 1 difference is `CABLE_Pole_P_1`, authorized: 77 → 105 vertices, still visual only, no collider.
- The added meshes are exactly the 57 S5B meshes.
- 57 static non-convex MeshColliders.
- 32 existing materials.
- Intact: CharacterController 1.80/0.30, 3 DoorLeafs, HybridCameraV2, mannequin 27/27, Mercadinho V2, 41 CL08 objects, 41 S5A objects.

**Probe paths** (`scripts/probe_paths_5b.py` → `data/probe_paths_5b.json`, derived from the layout STREETS read-only and the 5B data):
- S2 / S8 / S3 / S5 / S10 / A4 / S6, each with its centre line and 0.40 m toward the 5B side(s);
- all 9 entrances, from the street up the steps and into the recesses.

**Probe result (run 2):**
- **2235/2235 capsule samples free at r 0.30** on 25 paths (also free at r 0.32).
- 16 scripted walks reached every waypoint; 4 yaw sweeps (C03 recess, E01 chamfer door, F01, F02).
- Over 6351 frames: **0 wall clips** (near-plane corner 0.079 m), **0 occluded frames**, 0 line-of-sight losses.

**Probe run 1** failed on my probe paths, not on the geometry:
- three 0.40 m offset sweeps ran past the terrain edge at the 60 m map border (`TERRAIN_District_Zones`);
- the E02/E03 entrance "far" points, 2.6 m out across the narrow S10 bend, landed on the opposite home's corner.

The fix:
- sweep samples are kept inside the map;
- the far point now stops 0.5 m beyond the street centre line (max 2.6 m).

**Run 3** only re-aimed P04/P08 (level pitch; P08 moved off E03's corner) with the same PASS figures.

### Visual evidence (`verification/A-STAGEA-B2-01/captures/`, 0.94 MB total)

| File | View |
| --- | --- |
| `B01_stagea_19_homes_plan_topdown.jpg` | Blender 60 × 60 m top-down plan (2400 px). All 19 homes coloured (CL08 D01–D04, 5A B01–B04 / D05–D06, 5B C01–C04 / E01–E03 / F01–F02 + annexes). Shows both key-view lines and the re-routed cable in red at F01 |
| `P01_S2_C01_C02.jpg` | C01 entrance and steps from Rua S2 |
| `P02_S8_C03.jpg` | C03 recessed entrance (3 risers) along Rua S8 |
| `P03_S3_C04.jpg` | C04 from Rua S3 |
| `P04_RuaDoAlto_E01_landmark_sightline.jpg` | Rua do Alto eye toward the landmark. The E01 chamfer is on the left and the corridor stays open. The landmark is a virtual 18 m ray-cast target with no scene object, so it does not appear |
| `P05_S10_E02_E03.jpg` | Rua S10 between E02 and E03, both with recessed doors |
| `P06_A4_F01_rerouted_cable.jpg` | F01 from Rua A4: 2-riser door; cable along the slab band to the pole |
| `P07_S6_F02.jpg` | F02 recessed door from Rua S6 |
| `P08_skyline_S10_E02_E03_landmark.jpg` | Up S10 toward E02's 1F + laje (laundry line) and the landmark direction |

### Checks not performed

- Manual keyboard-and-mouse Play Mode; the Owner checklist is below.
- Codex A independent review.
- G2a / G7 overlap tests use BVH triangles. Curves without faces are sampled, not overlap-tested, except the re-routed cable, which is
  tested as a mesh.
- The landmark has no scene geometry, so the key views are verified only by the Blender ray-cast (G5), not visually in Unity.
- No wide aerial skyline in Unity: P08 is an eye-level skyline; the full-neighborhood view is the Blender plan.
- No Batch 5C work was started.

### Known limitations

- Static, non-interactive doors (same contract as 5A / CL08); interiors not modelled. Annex internal risers are notes only.
- Flat-colour lookdev of the existing `NEW_*` materials; no new textures.
- The capsule probe teleports to each path start; it does not prove continuous walkability between streets beyond the walked stretches.

### Owner manual Play Mode checklist (`FavelaCompositionV2IntegratedR6_StageA5B.unity`)

1. Open the scene (added beside `…R5_StageA5A.unity`, not replacing it), press Play, and walk with the 1.80 m mannequin.
2. **C-zone:**
   - C01 and C02 steps from Rua S2, with the C01/C02 side annexes;
   - C03's 0.40 m recessed door from S8;
   - the C02 porão base and the C03 porão;
   - C04 from S3, and the C6 connection beside it, which should stay open.
3. **Retaining wall (D-5a):** behind C03, E03 and the C02 annex, a visible gap to `WALL_District_Retaining_Rails` with no clipping.
4. **E-zone:**
   - the E01 chamfer and its recessed door from Rua S5;
   - E02 and E03 recessed doors on S10;
   - the laje terraces read as 1F;
   - eaves over S10 stay above head height.
5. **Rua do Alto and Plaza key views:** the upper landmark sky gap stays open (the lower half is partly blocked by E03; ray-cast 0.856 upper half).
6. **F-zone:**
   - F01's 2-riser door from A4;
   - the cable leaves the west pole, runs along F01's slab band on two brackets with no sag through windows, and reaches the east pole;
   - F02's 3 risers into its recess from S6.
7. **Camera:** orbit in the S10 bend, at the C03 recess and in the F01 corner. Expect no clipping, flicker or z-fighting.
8. **Regression:** Batch 5A, CL08, Mercadinho V2, the 3 DoorLeafs and the V10-home route behave as in R5_StageA5A.

### Checkpoint fields

- **Task:** A-STAGEA-B2-01 (Objective 5, Batch 5B: C01–C04, E01–E03, F01–F02 + C01/C02 annexes + CABLE_Pole_P_1 re-route). Developer A; Claude Opus.
- **Branch / base:** `env/a-stagea-b2-01` from `main` @ `5e73272`; uncommitted.
- **Changed tracked files:** `src/favela_res/unit.py`.
- **New files:**
  - `src/favela_res/data/stagea_5b.py`;
  - `blend/active/favela_neighborhood_composition_v2_integrated_r6_stagea_5b.blend` (LFS);
  - `export/favela_composition_v2_integrated_r6_stagea_5b.fbx` (LFS) + `.json`;
  - `unity/FavelaURPTest/Assets/Favela/Models/CompositionV2IntegratedR6StageA5B/**` + `.meta`;
  - `unity/FavelaURPTest/Assets/Favela/Scenes/FavelaCompositionV2IntegratedR6_StageA5B.unity` + `.meta`;
  - `verification/A-STAGEA-B2-01/{scripts,data,captures}/**`.
- **Protected inputs unchanged:**
  - R5 blend `a5142560…`;
  - R3 / R4 / R5 FBX `3fac39df…` / `767dfe96…` / `5ce7ab5e…`;
  - `src/_layout_v3.pkl` `5d91a5b3…`;
  - `plans/**` untouched;
  - `git status` shows only the paths above: no existing scene, model folder, material, script, prefab, `ProjectSettings` or `Packages` file was modified.
- **Results:**
  - compat 54/54;
  - Blender precheck PASS 12/12;
  - Unity build 20/20;
  - parity verify 17/17;
  - route 39/39;
  - 5B probe PASS (2235/2235 free, 0 clips, 0 occluded);
  - 0 new materials;
  - captures 0.94 MB.
- **Open:**
  - Codex A review, including deviations 1–7;
  - Owner Play Mode approval;
  - then commit / push / PR only on explicit Owner approval. Batch 5C is not started.

## Owner approval — Batch 5B APPROVED (2026-12-10)

- **Codex A independent verification:** precheck 12/12 PASS, compat 54/54, Unity build 20/20, parity verify 17/17, route 39/39, S5BProbe 2235/2235 capsule samples free + 0/6351 clip/occlusion frames; all 7 deviations approved; 9/9 captures verified.
- **Owner:** reviewed `unity/FavelaURPTest/Assets/Favela/Scenes/FavelaCompositionV2IntegratedR6_StageA5B.unity` in Unity and **APPROVED Batch 5B**.
- **Authorized next step:** commit on `env/a-stagea-b2-01`, push, open a PR against `main`. Merge into `main` and worktree deletion remain subject to separate Owner approval.
