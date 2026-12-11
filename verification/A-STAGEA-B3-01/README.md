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

## Report — A-STAGEA-B3-01 (Claude Opus, Developer A implementation agent, 2026-12-10)

Status: **implemented and validated; STOPPED for Codex A review and Owner Play Mode approval.** Nothing is committed, pushed or merged; no
worktree was deleted. Objective 5 is **not** declared complete.

### Workspace and inputs

- Worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-stagea-b3-01`, branch `env/a-stagea-b3-01` from `main` @ `cff5e86` (git lfs pulled).
- Source: R6 blend `favela_neighborhood_composition_v2_integrated_r6_stagea_5b.blend` (md5 `eb10bcca…`, asserted by every script, unchanged).
- Pipeline reused from A-STAGEA-B2-01: `src/favela_res/{unit,annex,zfix}.py` (unmodified), cached zfix context triangles, `_safe_layout`
  guard (pickle `5d91a5b3…` checked after every run), staged FBX export, disposable Unity copy `%LOCALAPPDATA%\Temp\favela-stagea-b3-01`
  (Library seeded from `favela-stagea-b2-01`).

### Code changes

- **No tracked code file changed** (only this README). `src/favela_res/data/stagea_5c.py` (new): 5 kiosk specs, two kiosk-only counter openings (`counter14`,
  `counter16`, kind `counter`, so they never receive steps), the A04 cable re-route geometry and the street-edge rule (`EDGE`).
- Kiosk-only parts (counter hatch fill, awnings, A01 rear-door step, terrain-cut drains, porão course, fascia, A04 cable brackets, street-edge
  curbs) are built by `scripts/make_r7_source.py` with the existing MB builder and existing `NEW_*` materials.
- `scripts/check_compat_5c.py` → `data/compat_5c.json`: **76/76 existing specs (V2, CL08, 5A, 5B units and annexes) byte-identical**.

### Batch 5C as built (collection `NEW_STAGEA_5C`, prefix `S5C_`, 44 meshes = 5 × 5 kiosk components + 19 street-edge groups)

| Kiosk | Built W × D (m) | FFL plan / built | Openings / entrance | Character |
| --- | --- | --- | --- | --- |
| A01 Rua Principal W (D-4a) | 3.0 × 3.2 (x −0.15) | 1.61 / 1.61 | street side: 1.40 m service counter (Metal_Dark frame, Wood shelf, Shutter_Steel housing), **0 doors, 0 steps toward Rua Principal**; staff door80 on the high rear side, 1 riser 0.093 m (near grade); small side window | PlasterOld_Ochre + Brick, corrugated sheet roof, awning + Sign_Board, stepped porão course (front + left, ≤ 0.75 m panels), terrain-cut drains back/right, meter |
| A02 Plaza W (D-7) | 3.6 × 3.4 (x +0.30) | 3.01 / 3.01 | roll shutter + door80, 1 riser each | PlasterInc_Pink, rough Brick parapet + rebar, tank, awning |
| A03 Plaza E | 4.2 × 4.0 | 3.09 / 3.10 | roll shutter + door, 1 riser each | PlasterOld_Blue, capped parapet, tank, Sign_Board fascia |
| A04 Rua Principal SE (D-6a/D-7) | 3.4 × 3.2 (0.30 m east) | 0.59 / 0.60 | roll shutter + door80, 1 riser each | PlasterInc_Sage, rough parapet + rebar; 2 cable brackets on the front parapet |
| A05 Rua S1 / Mercadinho E (D-2a/D-8) | 3.0 × 2.8 | 1.28 / 1.35 | 1.60 m counter toward Rua S1 (no steps toward S1); **staff door80 on the south side wall**, 2 risers 0.174 m | PlasterOld_Coral, capped parapet, tank, awning; north wall (toward the stair flank) has only a small window |

**CABLE_S4_Service (D-6a, the only edited R6 object):** end points unchanged (pole P_1 top, V2 S4 service bracket). The cable now drops from
the pole to bracket A on A04's front parapet (z 3.66), runs along the parapet to bracket B, then spans to S4 and reaches the S4 bracket
from the street side (last 0.90 m). Same spline settings and material; 11 → 15 points.

**Street Edge R2 rollout:** the approved `blend/approved/favela_street_edge_prototype_r2.blend` (read only) has no curb objects; its "edge"
is a grounded street/plinth transition. The rollout adds a low concrete curb (0.16 m wide, 0.006 m off the plinth face, top 0.05 m above the
local ground, ≥ 0.05 m below FFL, ≤ 0.90 m stepped panels) along CL08 / 5A / 5B / 5C frontages, skipping door ranges. 105 candidate panels:
**84 kept in 19 host groups** (`S5C_Edge_<host>_Structure`); dropped: 7 too short, 5 too high (would rise above the plinth), 16 overlapping
existing geometry (steps, stairs, walls). A01–A04 get none (their fronts are taken by steps / the A01 porão course, which is A01's street-edge
treatment); E01's chamfer stub is too short. No R6 terrain or building was modified.

### Deviations from the brief (for Codex A / Owner decision)

1. **A05 is 3.0 × 2.8 m** (brief ~3.0 × 3.0) — the extra 0.2 m would cut the 0.60 m Mercadinho or 0.80 m route clearances.
2. **A05 awning** projects to 0.544 m (plan view) from the route polyline; the walls / counter / steps stay 0.934 m away. The awning is
   overhead (≥ 2.3 m above the walking surface) and the Unity capsule sweeps never touch it.
3. **A01 counter height:** the counter sill is 1.45 m above the street surface in front of it (FFL 1.61 + 0.90 sill, street 1.06). A05's is
   1.17 m. A01 keeps the plan FFL and the brief's zero-steps rule, so its counter reads as a high hatch over the stepped porão. Lowering it means
   a lower sill (staff counter at knee height inside) or a lower FFL (more porão inside) — Owner call.
4. **A03 depth 4.0 m** (plan 4.2), **A01 depth 3.2 m**, **A04 3.4 × 3.2 m** — fitted to the clearance gates.
5. **A05 staff door moved to the south side wall** after Unity probe run 2 (see below). The brief asked for a recessed entrance only if steps
   approached S1; none do.
6. **A02 drainage clearance to V2 W2** was kept by the fit but not measured by a dedicated gate.
7. The cable reaches S4's existing bracket from the street side, not along S4's facade.

### R7 source blend

`blend/active/favela_neighborhood_composition_v2_integrated_r7_stagea_final.blend` — md5 `8f8a76b67979aef40857b9703e458ecb`, 6,672,019 bytes;
R6 + 44 new meshes (68 objects, 25 collections), zfix converged 172 → 3 → 0 pairs, 29 existing `NEW_*` materials used, 96 materials total
(unchanged). No avoided material (Concrete_Old, Paving, Fibrocement, Cable, Sign_Text) is used by a 5C object.

### Pre-export gate (`scripts/precheck_r7.py` → `data/precheck_r7.json`): **PASS** (12/12)

| Gate | Result |
| --- | --- |
| G4 R6 parity | 388/389 R6 objects unchanged; only `CABLE_S4_Service` changed (authorized); 96 materials equal |
| G1 coplanar / z-fight | 0 same-facing coplanar pairs |
| G2a overlap vs R6 | 0 (26 terrain contacts = grounding) |
| G2b street corridors | 0 violations |
| G2c internal 5C | 0 |
| G2d door steps | 8/8 clean (front, A01 back, A05 side) |
| G3 grounding | 0 floating (149 parts, 596 base corners) |
| G5 key views (upper half) | Plaza 0.884 (≥ 0.85), Rua do Alto 0.856 (≥ 0.78) — unchanged vs R6 |
| G7 cable | min 0.061 m to A04 (excl. brackets), pole 0.143, S4 Structure 0.179 / Walls 0.203 / Roof 0.20; 0 samples inside A04 |
| G8 retaining wall | no 5C group near the wall |
| G9 sites | A05 → route 0.934 (≥ 0.80); A01 → route 1.211 (≥ 1.20); A02 → tree bench 0.402 (≥ 0.30); A03 → R1 004 1.166 (≥ 1.0); A04 → S4 0.724 (≥ 0.60); A05 → Mercadinho 0.649 (≥ 0.60); A01 0 front doors / steps; curbs ≥ 0.852 from the route; **door-front landing ≥ 1.0 m beyond the steps for all 8 doors** (min A01 rear 2.88 m) |
| G6 layout pickle | unchanged `5d91a5b3…` |

The door-front landing gate was added after Unity probe run 2. Re-run on the previous R7 it fails A05's north door (0.167 m landing to
`STAIR_District_Platforms`), so it now catches that class of defect in Blender.

### Export (`scripts/export_r7_stagea_final.py` → `data/export_r7_log.json`)

- `export/favela_composition_v2_integrated_r7_stagea_final.fbx` md5 `eea4c42354400708b226079c231a70cb` (8,362,892 bytes) + `.json`
  md5 `0b25d6059b5d1f6e87edeb7765d6d4e6`: 347 objects (44 `S5C_*`, role static), 90 materials.
- The JSON carries the R6 blocks over unchanged and adds a `stagea_5c` block. Staged export; R3 / R4 / R5 / R6 FBX + JSON md5s unchanged.

### Unity (disposable copy only; runner `scripts/run_unity_s5c.ps1`)

Helpers in `scripts/unity/` were generated from the B2 ones by name substitution (installed only in the copy under `Assets/StageA5C01`):
`Editor/FavelaR7StageAFinalBuilder.cs`, `Editor/FavelaR7StageAFinalVerify.cs` (adds the Batch 5B presence check; authorized mesh exception
moves to `CABLE_S4_Service`), `S5CProbe.cs` (new paths). Copied back: `Assets/Favela/Models/CompositionV2IntegratedR7StageAFinal/**`
(+ folder `.meta`) and `Assets/Favela/Scenes/FavelaCompositionV2IntegratedR7_StageAFinal.unity` (+ `.meta`, GUID `39ecf31ad1e25ad4a878322270fdc951`).

| Step (final run) | Result | Evidence |
| --- | --- | --- |
| Build (`FavelaR7StageAFinalBuilder`) | **PASS** 20/20, 0 compile errors, 0 materials created | `data/unity_build_report.json` |
| Parity verify vs `FavelaCompositionV2IntegratedR6_StageA5B.unity` | **PASS** 18/18 | `data/unity_verify_report.json` |
| Route self-test | **PASS 39/39** on the R7 scene (0 camera-inside-geometry, 0 view-blocked, 0 sink frames) | `data/route_selftest_r7_stagea_final.json` |
| Batch 5C probe (`S5CProbe`) | **PASS** | `data/s5c_probe_result.json`, `data/s5c_probe_telemetry.csv` |

Parity verify: 0 unexpected differences (28,137 reference properties; 3,810 expected additions = 44 S5C objects); root children = R6
children in order + 44; 302/303 R6 meshes identical, the 1 difference is `CABLE_S4_Service` (authorized, 77 → 105 vertices, visual only, no
collider); added meshes = exactly the 44 S5C meshes; 44 static non-convex MeshColliders; 29 existing project materials, none created;
CharacterController 1.80/0.30, 3 DoorLeafs, HybridCameraV2, mannequin 27/27, Mercadinho V2, CL08 41, S5A 41, S5B 57 intact.

**Probe paths** (`scripts/probe_paths_5c.py` → `data/probe_paths_5c.json`): Rua Principal stretches at A01 and A04, Rua da Volta (S1) at
A02 / A03 / A05 (centre + 0.40 m toward the kiosk); 8 door spurs; A01 / A05 counter stands; the route stretches past A01 (x 21.45) and A05
((53.6, 12.6)–(53.9, 16.0) and on to the Mercadinho); 33 curb runs (0.476 m in front of the plinth face, all 19 groups) + 33 step-on walks.

**Probe result (final run):**
- Capsule r 0.30 / h 1.80: **0 samples blocked by S5C geometry** on 22 street / route / door / counter paths (2142/2153 free; the other 11
  are on the unchanged R6 route stretch into the Mercadinho door at (49.0, 18.2): `BLD_M1_Mercadinho_Shell` + `STAIR_District_Platforms` —
  identical R6 objects, the same in R6). Same at r 0.32.
- Curbs: **0 of 655 curb-path samples touch `S5C_Edge_*`**; all 33 step-on walks reach the curb line. Blocks by other geometry are listed in
  `info`: the A05 counter shelf (by design, over the A05 curb), 2 + 2 samples at run ends beside S5A B02 / D06 walls.
- All scripted walks (streets, route, door spurs, counters) reached every waypoint; 5 yaw sweeps (route beside A01, route at A05, A01 rear
  door, A05 south door, A04 door under the cable).
- Over 9,647 frames: **0 wall clips** (near-plane corner 0.079 m), **0 occluded frames**, 0 line-of-sight losses.
- **A01 camera buffer:** on the route stretch past A01, camera min clearance 0.204 m, min distance 1.56 m, mean 3.27 m, 0 clips / 0 occluded;
  yaw sweep beside A01 min clearance 0.210 m.

**Earlier runs (honest record):**
- Run 1 failed on a probe-path error: the A05 side-door spur started on the stair platform.
- Run 2 (spur shortened) exposed a **real defect**: A05's north side door opened 0.14 m from the flank of `STAIR_District_Platforms`
  (0.78 m wall-to-stair); the walker reached the door but could not walk back out. Fix: staff door moved to the south side wall (window on
  the north), door-front landing gate added to the precheck, full chain rebuilt (source blend → precheck → compat → export → plan → Unity).
  The probe gate was also narrowed to count only S5C-caused blocks, listing R6-baseline blockers in `info`.
- Run 3 is the final run above.

### Visual evidence (`verification/A-STAGEA-B3-01/captures/`, 1.13 MB total)

| File | View |
| --- | --- |
| `B01_stagea_final_master_plan_topdown.jpg` | Blender 60 × 60 m top-down master plan: all 24 Stage A buildings (CL08, 5A, 5B, 5C kiosks), street-edge panels in cyan, both cables in red |
| `P01_A01_counter_kiosk_route.jpg` | A01 from Rua Principal on the route: counter + awning + sign, porão base, no street steps |
| `P02_A02_plaza_kiosk_S1.jpg` | A02 beside the plaza tree bench: roll shutter, door, 1 riser |
| `P03_A03_plaza_kiosk_S1.jpg` | A03 with Sign_Board fascia from S1 |
| `P04_A04_rerouted_cable_P.jpg` | A04 from Rua Principal: cable from the pole onto the A04 parapet brackets, then on to S4 |
| `P05_A05_route_Mercadinho_stair_foot.jpg` | A05 from the route: counter toward S1, south staff door steps, Mercadinho left, stair foot right |
| `P06_street_edge_curb_closeup.jpg` | Street-edge curb along F01's frontage (mannequin standing on it) |
| `P07_wide_plaza_landmark.jpg` | Wide eye-level view from the Plaza toward the landmark |
| `P08_wide_rua_principal_A01.jpg` | Wide view down Rua Principal toward A01 |

### Checks not performed

- Manual keyboard-and-mouse Play Mode (Owner checklist below); Codex A independent review.
- No elevated / aerial Unity capture: the two wide views are eye-level; the full neighborhood is shown by the Blender master plan.
- The landmark has no scene geometry; key views are verified by the Blender ray-cast (G5) only.
- A02 → V2 W2 drainage clearance not separately gated (deviation 6).
- Curves without faces (other cables) are sampled, not overlap-tested; the re-routed cable is tested as a mesh.

### Known limitations

- Static, non-interactive kiosk doors, shutters and counters; interiors not modelled.
- Flat-colour lookdev of existing `NEW_*` materials; no new textures.
- The probe teleports to each path start; continuous walkability between streets is proven only on the walked stretches + route self-test.

### Owner manual Play Mode checklist (`FavelaCompositionV2IntegratedR7_StageAFinal.unity`)

1. Open the scene (added beside `…R6_StageA5B.unity`, not replacing it), press Play, and walk with the 1.80 m mannequin.
2. **A01 (Rua Principal W):** no steps or door on the street side; counter, awning and sign read as a banca; check the counter height
   (deviation 3); walk around to the rear staff door (1 low riser); porão base and drains look grounded on the slope.
3. **A01 route camera:** walk the slope from the plaza down past A01 to Rua Principal; orbit the camera beside A01 — no clipping, no snapping into the kiosk.
4. **A02 / A03 (Plaza):** A02 clear of the tree bench; A03 fascia faces S1/Plaza and is clear of R1 004; 1-riser entrances.
5. **A04 + cable:** cable from the pole onto A04's parapet brackets and on to S4, no sag through windows or roofs; A04 clear of S4's window side.
6. **A05:** walk the route from Rua Principal to the roof-stair foot and into the Mercadinho; A05 does not crowd it; counter faces S1; staff
   door on the south side (2 risers); the narrow gap on the stair side is expected (window only).
7. **Street edge:** walk along and step onto curbs at several 5A / 5B / CL08 homes (e.g. F01, C01–C04, D01–D04) — no tripping, no flicker.
8. **Skyline / key views:** Plaza and Rua do Alto views toward the landmark remain open.
9. **Regression:** Batch 5A, 5B, CL08, Mercadinho V2, the 3 DoorLeafs and the V10-home route behave as in R6_StageA5B.

### Checkpoint fields

- **Task:** A-STAGEA-B3-01 (Objective 5, Batch 5C — Final Stage A: kiosks A01–A05 + CABLE_S4_Service re-route + Street Edge R2 rollout).
  Developer A; Claude Opus.
- **Branch / base:** `env/a-stagea-b3-01` from `main` @ `cff5e86`; uncommitted.
- **Changed tracked files:** `verification/A-STAGEA-B3-01/README.md` (this report appended; brief kept on top). No source code file changed.
- **New files:**
  - `src/favela_res/data/stagea_5c.py`;
  - `blend/active/favela_neighborhood_composition_v2_integrated_r7_stagea_final.blend` (LFS);
  - `export/favela_composition_v2_integrated_r7_stagea_final.fbx` (LFS) + `.json`;
  - `unity/FavelaURPTest/Assets/Favela/Models/CompositionV2IntegratedR7StageAFinal/**` + `.meta`;
  - `unity/FavelaURPTest/Assets/Favela/Scenes/FavelaCompositionV2IntegratedR7_StageAFinal.unity` + `.meta`;
  - `verification/A-STAGEA-B3-01/{scripts,data,captures}/**` (+ this report).
- **Protected inputs unchanged:** R6 blend `eb10bcca…`; R3 / R4 / R5 / R6 FBX + JSON md5s (export log); `src/_layout_v3.pkl` `5d91a5b3…`;
  `blend/approved/**`, `plans/**` untouched; `git status` shows only the paths above — no existing scene, model folder, material, script,
  prefab, `ProjectSettings` or `Packages` file modified.
- **Results:** compat 76/76; Blender precheck PASS 12/12; Unity build 20/20; parity verify 18/18; route 39/39; 5C probe PASS (0 S5C blocks,
  0 curb blocks, 0 clips, 0 occluded); 0 new materials; captures 1.13 MB.
- **Open:** Codex A review (deviations 1–7, especially the A01 counter height and the A05 door move); Owner Play Mode approval; then
  commit / push / PR only on explicit Owner approval. Objective 5 completion is the Owner's declaration.

## Revision 1 (Owner Play Mode: remove A01–A03, fix F02 2F door) — Claude Opus, 2026-12-12

Status: **implemented and validated; STOPPED before commit / push / PR.** This revision follows Codex A's independent verification and
the Owner's manual Play Mode, which approved Batch 5C with two changes. The report above is the pre-revision record. Where it differs
from this section (counts, md5s, captures), this section is current.

### Changes

1. **Kiosks A01, A02, A03 removed.** In `src/favela_res/data/stagea_5c.py`, `IDS` is now `("A04", "A05")`. The A01–A03 builders and
   constants are gone, along with the `counter14` opening (used only by A01) and the A01 route gate. A04 (with the rerouted
   `CABLE_S4_Service`), A05 and all Street Edge R2 curbs are unchanged. A01–A04 had no curbs, so the rollout still keeps **84 panels in 19
   groups**. This opens the Plaza square and the west Rua Principal slope.
2. **F02 floor-1 door: balcony option used.** The family's floor-1 `door80` (u 0.8) opened onto nothing: at W 4.6 m, below the family's
   5.0 m threshold, F02 got no balcony. `stagea_5b.py` `_f02()` now sets `balcony = dict(floor=1, x0=0.45, x1=2.07, depth=0.6)`, which
   uses C03's 0.60 m depth, the existing `unit.py` cantilevered slab and the steel railing on 3 sides. The balcony clears Rua S6: F02's
   front face is 0.74 m from the S6 corridor, so the slab edge stays **0.139 m outside S6**, with a **3.15 m minimum headroom** over the
   street ground (soffit z 5.29). The window option was not needed.
3. **S5B_F02 rebuilt in place in R7** (authorized R6 unit edit). `make_r7_source.py` removes the 5 `S5B_F02_*` meshes and rebuilds them
   from the updated spec under the unchanged R6 `S5B_F02_Root`, using existing `NEW_*` materials only. They are z-fixed together with the
   5C meshes. Walls, Openings and Roof come out byte-identical to R6. Only **`S5B_F02_Structure`** (balcony slab) and
   **`S5B_F02_Details`** (railing) change.

Scripts adapted: `make_r7_source.py`, `precheck_r7.py` (G4 authorizes the changed F02 meshes; the G2d entrance count now comes from the
build log; the A01–A03 G9 gates are dropped; new **G10 F02 balcony** gate), `check_compat_5c.py` (new `--head-5b` spec-data diff against
git HEAD), `export_r7_stagea_final.py` (`plots` taken from the build log, plus a `revision_1` block), `probe_paths_5c.py`,
`render_plan_r7.py`, `unity/S5CProbe.cs` and `unity/Editor/FavelaR7StageAFinalVerify.cs` (29 new objects; rebuilt F02 meshes are
authorized mesh differences). Shared helpers (`unit.py`, `annex.py`, `zfix.py`, `families.py`) are unchanged.

### Results

| Step | Result |
| --- | --- |
| R7 source blend | md5 `64b52aeb30456192d2152666658c2259`, 6,689,680 bytes. R6 + **29** S5C meshes (A04, A05 = 2 × 5; 19 street-edge groups). zfix 244 → 16 → 5 → 1 → 0 pairs (F02 included). 0 materials created |
| Compat (`data/compat_5c.json`) | **PASS**: 76/76 builds byte-identical (HEAD vs working `unit.py` / `annex.py`). Spec data vs HEAD `stagea_5b.py`: **10/10 non-F02 Batch 5B specs identical**; F02 differs only in `balcony` |
| Precheck (`data/precheck_r7.json`) | **PASS 13/13**. G4: 386/389 R6 objects unchanged; changed = `CABLE_S4_Service`, `S5B_F02_Structure`, `S5B_F02_Details` (all authorized); 96 materials equal. G1 0 same-facing coplanar; G2a 0 overlaps (21 terrain contacts); G2b 0; G2c 0; G2d 3/3 entrances clean; G3 0 floating (109 parts); G5 Plaza **0.884** (≥ 0.85), Rua do Alto **0.856** (≥ 0.78); G7 cable min 0.061 m to A04, 0 inside; G9 A05 → route 0.934, A04 → S4 0.724, A05 → Mercadinho 0.649, curbs ≥ 0.852 from the route, door landings ≥ 1.0 m; **G10** door covered, headroom 3.152 m, 0.139 m outside S6, 0 overlaps of the F02 Structure / Details meshes with any other mesh or curve, zfix 0 pairs; G6 pickle unchanged |
| Export | `export/…r7_stagea_final.fbx` md5 `e1c0f03c8c32255c3347ca48e47b4c32` (8,302,636 bytes) + `.json` md5 `b381cbbfb915ea2ba6f7a8b524271acb`: 332 objects (29 `S5C_*`). Staged export; R3–R6 export md5s unchanged |
| Unity build | **PASS 20/20**, 0 compile errors, 0 materials created (scene GUID unchanged, `39ecf31a…`) |
| Parity verify vs R6_StageA5B | **PASS 18/18**: 0 unexpected differences (28,137 reference properties; 29 new objects); root children = R6 order + 29. Authorized mesh differences: exactly `CABLE_S4_Service`, `S5B_F02_Structure` (452 → 476 vertices), `S5B_F02_Details` (480 → 1,224 vertices, railing) |
| Route self-test | **PASS 39/39** (0 camera-inside-geometry, 0 view-blocked, 0 sink frames) |
| S5CProbe | **PASS**: 0 samples blocked by S5C geometry (985/996 free on 10 paths; the 11 blocked samples are the unchanged R6 Mercadinho door stretch, as before); 0 of 655 curb samples touch `S5C_Edge_*`; 33/33 curb step-on walks completed; every scripted walk reached its waypoints; 6,244 frames with 0 clips, 0 occluded, 0 line-of-sight losses. West-slope route camera (former A01 site): min clearance 0.204 m, yaw sweep 0.395 m |

### Captures (`captures/`, 0.98 MB)

- Removed: `P01_A01_counter_kiosk_route.jpg`, `P02_A02_plaza_kiosk_S1.jpg`, `P03_A03_plaza_kiosk_S1.jpg`.
- Refreshed: `B01_stagea_final_master_plan_topdown.jpg` (19 homes + 2 kiosks), P04–P07 re-shot on the new scene.
- `P08_wide_rua_principal_A01.jpg` is renamed `P08_wide_rua_principal_west_slope.jpg` (same pose, now showing the open slope).
- New: `P09_F02_balcony_S6.jpg`, F02 from Rua S6 with the mannequin: floor-1 door, balcony slab and railing above the recessed entrance.

### Checks not performed / notes

- No manual Play Mode run of the revised scene (Owner); no Codex A re-review of Revision 1.
- G1 (per-group coplanar ray method) still covers 5C groups only. For the rebuilt F02, the coplanar evidence is the zfix resolver
  converging to 0 pairs with F02 in the resolved set, and G10's overlap test.
- The probe's first check text still says "route stretches past A01 / A05". That stretch is now the open west slope (kept as a
  regression). The deviations 1–7 above about A01–A03 no longer apply.

### Owner Play Mode re-check (short)

1. Plaza square and west Rua Principal slope open, with no kiosk remnants. A04 + cable and A05 behave as before.
2. F02 on Rua S6: the floor-1 door opens onto the balcony (railing on 3 sides). Walk under it along S6 with no head clash or camera snag.
3. Regression: route V10, Mercadinho, the 3 DoorLeafs, and Batch 5A / 5B / CL08 as in R6_StageA5B.

### Checkpoint fields (Revision 1)

- **Changed tracked files:** `src/favela_res/data/stagea_5b.py` (F02 balcony, authorized), `verification/A-STAGEA-B3-01/README.md`.
- **New / updated untracked:** `src/favela_res/data/stagea_5c.py`, the R7 blend, the R7 FBX + JSON, the R7 Unity model folder + scene,
  `verification/A-STAGEA-B3-01/{scripts,data,captures}/**`.
- **Protected inputs unchanged:** R6 blend `eb10bcca…`, R3–R6 exports, `src/_layout_v3.pkl` `5d91a5b3…`, `ProjectSettings/**` (a
  line-ending-only auto-touch of `ShaderGraphSettings.asset` was reverted).
- **Open:** Codex A review of Revision 1, then Owner approval. Commit / push / PR only on explicit approval.


## Approval Record (Revision 1 — Batch 5C & Objective 5 Final) — 2026-12-12

- **Owner manual Play Mode review (`FavelaCompositionV2IntegratedR7_StageAFinal.unity`):** **PASS / APPROVED** — Owner verified the revised R7 scene in Unity Play Mode (A01–A03 removed, Plaza and west Rua Principal slope open, F02 2F balcony added, A04/A05 and Street Edge R2 curbs intact) and approved closing Objective 5 / Stage A.
- **Codex A independent technical & visual review:** **APPROVE** — verified `git status` hygiene, all 6 JSON validation reports (`compat_5c` 76/76 + 10/10 non-F02 Batch 5B spec parity, `precheck_r7` 13/13 incl. G10 F02 balcony gate, Unity build 20/20 with 0 new materials, parity verify 18/18, route self-test 39/39, `S5CProbe` PASS with 0/6244 clips/occlusions), and visual captures (`B01`, `P07`, `P08`, `P09`).
- **Authorized closure action:** Commit on `env/a-stagea-b3-01`, push with Git LFS, open and merge PR #16 into `main`, and mark Objective 5 / Stage A (60 × 60 m Neighborhood) CLOSED in `docs/PROJECT_STATUS.md`.
