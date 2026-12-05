# A-MKT-INT-01 — Objective 2: Mercadinho Interior V2 (Alternative A)

This record holds the approved task specification for Stage A Roadmap **Objective 2: Mercadinho Interior V2**, implementing the Owner-approved **Alternative A (Classic Brazilian Neighborhood Grocery)** layout. Execution checkpoints, pre-export checks, captures, and independent review findings will be appended to this file.

## Task specification (brief)

```text
Task ID: A-MKT-INT-01 (Objective 2: Mercadinho Interior V2 — Alternative A)
Developer role: Developer A (Codex A plans and independently reviews read-only; Claude Opus implements in Blender and integrates into a versioned Unity review scene)
Branch and workspace: env/a-mkt-int-01 from latest main (post-PR #10) in dedicated worktree C:\Users\erlik\Desktop\Favela-gang-a-mkt-int-01 (use disposable Unity copy outside the repo for batchmode builds/tests)
Task scope:
  Redesign and implement the Mercadinho interior using Owner-approved Alternative A (Classic Brazilian Neighborhood Grocery) inside the existing 8.90 x 7.00 m interior shell (front sales room 8.90 x 4.80 m, partition at y = 17.50–17.70 with 0.90 m stockroom doorway at x = 44.20–45.10, stockroom 8.90 x 2.00 m, ceiling 2.50 m), while strictly preserving the approved exterior shell, footprint (9.70 x 7.70 m), 5.20 x 2.02 m shopfront opening, flush threshold (+0.024 m), exterior signage, C1 corrected east door panel, and exterior roof stair (Escada Leste).

  Approved Alternative A layout requirements:
  1. Resolve all A-SCALE-VAL-01 Mercadinho clashes (F2, F3, F4):
     - Stockroom doorway (x = 44.20–45.10, width 0.90 m, clear height >= 2.00 m) completely unobstructed so the 0.30 m radius / 1.80 m tall CharacterController capsule passes cleanly into the stockroom.
     - Zero overlap/interpenetration between fixtures, partition, coolers, counter, and walls (verified deterministically in Blender).
  2. West wall — L-shaped checkout counter (balcao / caixa):
     - ~1.00 m counter height, ~0.65–0.70 m depth, clearly separated from the partition wall (resolves F4), oriented so the shopkeeper faces both the 5.20 m street opening and the sales floor.
     - Include readable neighborhood counter blockout details (low glass display/bread case, cash register / scale blockout, compact behind-counter wall shelving).
  3. Center sales floor — Two low-to-mid island gondolas (gondolas):
     - Replace the monolithic 6.0 m x 1.80 m shelf wall with two shorter, lower island gondolas (~1.40–1.45 m tall, ~2.20 m long, ~0.55–0.65 m deep, multi-tier shelves with simple stocked-goods blockout silhouettes).
     - Height <= 1.45 m keeps the 1.675 m eye line and third-person HybridCameraV2 open across the room.
     - Maintain >= 1.40 m clear aisles around the gondolas and a direct >= 1.50 m circulation path toward the stockroom doorway.
  4. East wall — Upright beverage coolers (geladeiras) + wall shelving:
     - 2–3 glass-front upright beverage coolers (~1.90 m tall, ~0.65–0.70 m deep) along the east wall, visually readable from Rua Principal ("Agua gelada"), with clean separation from gondolas (resolves F3) and zero interference with the C1 exterior east door panel.
  5. SE entrance zone — Angled wooden produce stand (hortifruti / sacolao):
     - Low tiered wooden produce crates (~0.85–1.05 m tall) near the SE front corner, keeping the 5.20 m shopfront entrance wide and unobstructed.
  6. Stockroom (8.90 x 2.00 m):
     - Single rear-wall storage shelving run along the north wall + stacked supply crates/boxes clear of the doorway, keeping a >= 1.20 m walkable interior aisle.

  Versioned outputs & pipeline hygiene:
  - Derive new Blender file from blend/active/favela_neighborhood_composition_v2_integrated_r2.blend -> blend/active/favela_neighborhood_composition_v2_integrated_r3_mkt_v2.blend (LFS-tracked). Do NOT modify IntegratedR2 blend or any non-Mercadinho building/terrain/road geometry.
  - Run a deterministic pre-export coplanar z-fighting and fixture-overlap check on the Mercadinho meshes before exporting FBX.
  - Export versioned FBX + JSON -> export/favela_composition_v2_integrated_r3_mkt_v2.fbx (+ .json) and import into Unity under Assets/Favela/Models/CompositionV2IntegratedR3MktV2/.
  - Build versioned Unity review scene Assets/Favela/Scenes/FavelaCompositionV2IntegratedR3_MktV2.unity derived from FavelaCompositionV2IntegratedR2_CameraR1.unity (preserving HybridCameraV2, 1.80 m matte gray PlayerMannequin_180cm.prefab, CharacterController 1.80/0.30, all 3 DoorLeafs, lighting, and all IntegratedR2 non-Mercadinho meshes/fixes).
Relevant skills: favela-world-review (Codex), favela-environment-build, favela-unity-pipeline (Claude)
Writable paths:
  - blend/active/favela_neighborhood_composition_v2_integrated_r3_mkt_v2.blend
  - export/favela_composition_v2_integrated_r3_mkt_v2.fbx (+ .json)
  - unity/FavelaURPTest/Assets/Favela/Models/CompositionV2IntegratedR3MktV2/**
  - unity/FavelaURPTest/Assets/Favela/Scenes/FavelaCompositionV2IntegratedR3_MktV2.unity (+ .meta)
  - unity/FavelaURPTest/Assets/Favela/Materials/** (ONLY new Mercadinho-specific materials if needed; do NOT modify shared materials)
  - verification/A-MKT-INT-01/**
Protected inputs:
  - blend/approved/**, blend/prototypes/**, blend/active/favela_neighborhood_composition_v2_integrated_r1.blend, blend/active/favela_neighborhood_composition_v2_integrated_r2.blend
  - All existing Unity scenes (FavelaCompositionV2IntegratedR2.unity, FavelaCompositionV2IntegratedR2_CameraR1.unity, Sandbox_Gameplay*, PlayableR1, IntegratedR1, HomeV10)
  - All existing models/GUIDs under Assets/Favela/Models/CompositionV2IntegratedR2/**
  - All scripts, prefabs, ProjectSettings/**, Packages/**
Acceptance criteria:
  - Zero fixture/partition/wall overlaps (F2, F3, F4 resolved) and 0 pre-export coplanar z-fighting pairs on Mercadinho meshes; all IntegratedR2 exterior fixes (C1 Mercadinho door panel, Home front/rear facades) preserved.
  - Stockroom doorway clear >= 0.90 x 2.00 m; Unity OverlapCapsule (r=0.30, h=1.80) passes through shopfront, all aisles, counter zone, and into stockroom.
  - Existing 39/39 route self-test PASS on FavelaCompositionV2IntegratedR3_MktV2.unity; targeted Mercadinho interior traversal + camera check reports 0 wall clipping and 0 occluded frames.
  - Compact visual evidence (< ~15 MB total in verification/A-MKT-INT-01/): Blender top-down layout plan + Unity 1280x720 captures with the 1.80 m mannequin (street view looking in, entrance overview, checkout counter, gondola aisles, coolers/produce, stockroom entry).
  - Explicit separation of automated Blender/Unity validation vs pending Owner manual Play Mode walkthrough.
Approval requirements:
  - STOP after writing the implementation report and captures to verification/A-MKT-INT-01/README.md.
  - Codex A independent review + Owner manual Play Mode approval required before committing, pushing, merging into main, or advancing to Objective 3.
```

---

## Implementation report (Claude Opus, Developer A) — 2026-12-05

Status: **automated validation complete; awaiting Codex A review and Owner manual Play Mode.** Nothing committed or pushed.

### Workspace

- Worktree `C:\Users\erlik\Desktop\Favela-gang-a-mkt-int-01`, branch `env/a-mkt-int-01` from `main @ 5918263` (`git lfs pull` done before work).
- Unity batchmode only in the disposable copy `%LOCALAPPDATA%\Temp\favela-mkt-int-01\FavelaURPTest` (Library seeded from the A-TEMP-CAMERA-01 copy). The repository Unity project was never opened.

### Blender source edit (`scripts/make_r3_source.py`)

- Source: `favela_neighborhood_composition_v2_integrated_r2.blend` (md5 `ff6f234f62e29eb3bd38784a65a9919e`, unchanged) → `blend/active/favela_neighborhood_composition_v2_integrated_r3_mkt_v2.blend` (6,312,402 B, zstd, md5 `fb0ef246c77fab437ba7dbaa247c299f`). The script refuses to overwrite.
- Interior shell `BLD_M1_Mercadinho_Int_Shell`: R2 faces 0–77 (exterior/floor/walls/ceiling) and 120–125 (C1 east door panel) kept bit-identical. Faces 78–119 (old partition + monolithic 6.0 × 1.80 m shelf wall) removed. New partition, 13 faces at y 17.50–17.70, doorway x 44.20–45.10, 0.90 × 2.10 m clear (soffit at z 3.15), welded with no T-junctions. Shell went from 126 to 97 polygons; the unused `BO_Furniture` slot was dropped. `BO_Shutter` is still in use.
- New collection `MKT_Interior_V2`: 9 static objects `BLD_M1_Mercadinho_Int_*`, built from per-box closed or omitted-contact-face boxes, all at least 0.02 m from walls, partition and ceiling. Floor z 1.05. Coordinates are in Blender metres.

| Object | Footprint (x / y) | Height | Notes |
|---|---|---|---|
| Counter (L, west) | long leg 40.87–41.55 / 14.35–16.35; short leg 39.82–40.87 / 14.35–15.03 | 1.00 m top | 0.68 m deep; wood body, white top, 12 mm front panels; glass bread case, register, scale. Faces the shopfront and the sales floor. 1.13 m from the partition (F4) |
| CounterShelf | 39.82–40.12 / 15.10–17.20 | 2.00 m | Behind-counter wall shelving; behind-counter aisle 0.75 m |
| Gondola_A / Gondola_B | 42.97–43.57 and 45.12–45.72 / 14.10–16.10 | 1.40 m | 0.60 × 2.00 m, 4 tiers per side, seeded goods blockouts |
| Coolers (3, east) | 47.96–48.66 / 14.40–16.58 (3 × 0.70 m wide) | 1.90 m | 0.70 deep; glass front, alu frame, bottles, "Água gelada" plaque. Clear of the C1 panel (x 48.94+) (F3) |
| EastShelf | 48.30–48.66 / 16.66–17.40 | — | Short wall shelf beside the coolers |
| Produce (SE) | 46.70–48.62 / 12.74–13.62 | 0.954 m | Two tiers of sloped wooden crates |
| StockShelf (north wall) | 40.00–48.50 / 19.23–19.66 | 2.00 m | 6 uprights |
| StockCrates | 39.84–40.70 and 47.80–48.64 | — | Clear of the doorway; stockroom aisle 1.53 m |

**Deviation from the brief:** the gondolas are **2.00 m** long, not ~2.20 m, to keep ≥ 1.40 m aisles to the front wall and to the partition (1.40 / 1.40).

- `data/signature_r2_vs_r3_non_mercadinho.txt`: 207/207 non-Mercadinho objects have the same mesh signature. Material differences are user counts only.

### Pre-export gate (`scripts/precheck_mkt.py` → `data/precheck_r3.json`): 21/21 PASS

- **Shell and C1 preserved:** R2 shell faces 0–77 and 120–125 are identical; the C1 panel is equal to R2 within 1e-5 m; the slot list is expected.
- **Doorway:** 0.900 × 2.100 m clear, and the 0.30 m / 1.80 m capsule prism through it is free.
- **Overlap / interpenetration:** 0 between fixtures, partition and walls. The minimum gap between fixture objects is 0.07 m. 606 loose parts, all inside the envelope with outward normals.

**Clearances:**

| Gap | Width |
|---|---|
| Counter → Gondola A | 1.40 m |
| Gondola A → Gondola B (central path to doorway) | 1.55 m |
| Gondola B → coolers | 2.24 m |
| Gondolas → front wall | 1.40 m |
| Gondolas → partition | 1.40 m |
| Produce → coolers | 0.78 m |
| Stockroom aisle | 1.53 m |

- **Capsule free-space flood fill:** reaches all 14 target zones (shopfront, aisles, behind counter, coolers, produce, stockroom).
- **Coplanar / z-fighting** (triangle-level, with overlap clipping):
  - **New Mercadinho geometry:** 0 coincident pairs.
  - **Preserved shell:** 1 raw same-facing pair, the east wall face against the C1 panel bottom at z 1.05. It is pre-existing, in protected geometry and was not modified. An exposure test with 540 rays found 0 exposed samples. 19 back-to-back (opposite-facing, invisible) pairs remain in the preserved shell; R2 had 29.

### Export

- Via `scripts/export_r3_mkt_v2.py`, which wraps the unchanged `src/export_unity_composition_v2_r1.py`.
- `export/favela_composition_v2_integrated_r3_mkt_v2.fbx`: 7,355,100 B, md5 `543231625d2c1d06c4908b370a94ca8d`.
- `.json`: 84,767 B, md5 `1af5cf5bc8df0e598c49458f1d023ff0`.
- 164 objects (static 116 / door 2 / visual 46), 90 materials (the same set as R2), 448,092 tris.
- JSON vs R2: only the 9 new objects, the shell change and a new `mkt_interior_v2` block. The `c1_fix`, `hf_fix`, `integration` and `rear_facade_fix` blocks are preserved.

### Unity validation (disposable copy, `scripts/run_unity_mkt.ps1`)

- **Build** (`FavelaR3MktV2Builder`, derived from the R2 builder plus the CameraR1 mannequin swap) → `data/unity_build_report.json`: 20/20 checks.
  - 164 renderers; 90 materials reused, 0 created.
  - Worst size/position error 0.00002 m.
  - 118 MeshColliders (116 static, 2 doors); mannequin wired.
- **Verify** (`FavelaR3MktV2Verify.Verify`) → `data/unity_verify_report.json`: PASS.
  - Scene parity against `FavelaCompositionV2IntegratedR2_CameraR1.unity` (normalised root name and FBX GUID). The only differences are the expected ones: shell materials, the 9 added Mercadinho objects and the root children list.
  - 154/154 non-Mercadinho meshes identical.
  - HybridCameraV2, `PlayerMannequin_180cm`, CharacterController 1.80 / 0.30 and all 3 DoorLeafs present.
- **Route self-test** (existing `PlayableSelfTestCompV2R1`) → `data/route_selftest_r3_mktv2.json`: **39/39 PASS**.
- **Mercadinho probe** (`MktProbe`) → `data/mkt_probe_result.json` (final run 3) and `data/mkt_probe_telemetry.csv`:
  - OverlapCapsule r 0.30 / h 1.80: **438/438** samples free on 12 paths (shopfront, all aisles, behind counter, coolers, produce, through the doorway, stockroom). r 0.32 is also clear.
  - Scripted interior walk (6 segments plus 3 yaw sweeps): all waypoints reached. **0 wall-clip frames, 0 occluded frames, 0 line-of-sight blocks, 0 body-hidden frames out of 3052.**

    | Phase | Min camera clearance |
    |---|---|
    | street → counter | 0.327 m |
    | behind counter | 0.213 m |
    | gondola aisles | 0.215 m |
    | into stockroom | 0.201 m |
    | coolers / produce | 0.220 m |
    | out to street | 0.346 m |
    | yaw sweeps | 0.218–0.337 m |

  - Run history:
    - Run 1 (`data/mkt_probe_result_run1.json`): 438/439 sweep samples. The one blocked sample was a probe-path error: the `produce_front` path started 0.25 m from the Gondola B corner. It was moved to x 46.05; the geometry was not changed.
    - Run 2: 438/438, and the U05 capture pose was corrected. Its JSON was superseded by run 3 and not kept.
    - Run 3: identical metrics plus the `U01b` oblique shot.

### Visual evidence (`captures/`, total folder ≈ 2.0 MB)

- `B01_blender_topdown_plan.png`: Blender top-down layout plan with dimensions.
- `U01_street_view_looking_in.jpg`, `U01b_street_oblique_coolers.jpg`, `U02_entrance_overview.jpg`, `U03_checkout_counter.jpg`, `U04_gondola_aisles.jpg`, `U05_coolers_produce.jpg`, `U06_stockroom_entry.jpg`, `U07_stockroom_aisle.jpg`: Unity 1280 × 720 with the 1.80 m mannequin.

### PR / checkpoint fields

```text
Task ID: A-MKT-INT-01 (Objective 2: Mercadinho Interior V2 — Alternative A)
Developer role: Developer A (Claude Opus implementation; Codex A review pending)
Branch and workspace: env/a-mkt-int-01 @ base 5918263, worktree C:\Users\erlik\Desktop\Favela-gang-a-mkt-int-01 (uncommitted)
Modified files: verification/A-MKT-INT-01/README.md (report appended, brief untouched); all other files new, inside writable paths only:
  blend/active/favela_neighborhood_composition_v2_integrated_r3_mkt_v2.blend
  export/favela_composition_v2_integrated_r3_mkt_v2.fbx, .json
  unity/FavelaURPTest/Assets/Favela/Models/CompositionV2IntegratedR3MktV2.meta (folder, guid 5c088a93f0edb064da2a1566a5cb0ce9)
  unity/FavelaURPTest/Assets/Favela/Models/CompositionV2IntegratedR3MktV2/{.fbx (guid 1a707b876b065be48bfbebf70b79d831), .json (guid 576350ecd79a04f4a959d79413adad39)} + .meta
  unity/FavelaURPTest/Assets/Favela/Scenes/FavelaCompositionV2IntegratedR3_MktV2.unity + .meta (guid a1a7b59b15c17214c9d0e0d44a36f57d)
  verification/A-MKT-INT-01/** (README, scripts, data, captures)
Output assets: R3 blend, R3 FBX/JSON, Unity model folder, review scene FavelaCompositionV2IntegratedR3_MktV2.unity
Visual evidence paths: verification/A-MKT-INT-01/captures/B01_*.png, U01*–U07*.jpg
Validation results: Blender precheck 21/21; Unity build 20/20; verify PASS (parity); route 39/39; probe 438/438 capsule samples, 0 clip / 0 occluded of 3052 frames
Unperformed checks: Owner manual keyboard+mouse Play Mode; Codex A independent review; Unity lighting/art review; performance profiling; NavMesh (none in project)
Known limitations: see below
Approval requirements: Codex A review + Owner manual Play Mode approval before commit/push/merge or Objective 3
```

### Known limitations

- From straight in front of the shop (U01) the coolers are hidden behind the solid east part of the front wall, which is preserved shell geometry. They read through the opening from the west half of Rua Principal (U01b).
- The mannequin renders semi-transparent indoors and outdoors. This is existing mannequin/camera behaviour and was not changed.
- The goods blockouts read somewhat like books or boxes. This is a Stage A blockout limit; Stage B props are out of scope.
- The gondolas are 2.00 m long instead of ~2.20 m, to meet the 1.40 m aisle rule.
- One pre-existing, hidden same-facing coplanar pair remains in the protected C1/shell geometry (0 exposed).
- The JSON sits in the Models folder because `Assets/Favela/Data/` is not a writable path. The folder `.meta` is included so the GUID is stable.
- The probe's minimum camera clearance indoors is about 0.20 m. There is no clipping, but the camera passes close to fixtures in the stockroom and behind the counter.

### Owner manual Play Mode checklist

Open `Assets/Favela/Scenes/FavelaCompositionV2IntegratedR3_MktV2.unity`, enter Play Mode and use keyboard and mouse.

1. [ ] From Rua Principal, look into the shop. The sign, counter and gondolas are readable; the coolers are visible from the west/oblique side.
2. [ ] Walk in through the 5.20 m shopfront. The threshold is flush and nothing catches.
3. [ ] Walk the counter aisle and go behind the counter (0.75 m). The camera does not clip into the counter or the wall shelf.
4. [ ] Walk both gondola aisles and the central aisle. The camera is not blocked when you turn 360°, and you can see over the 1.40 m gondolas.
5. [ ] Check the coolers and produce stand: no z-fighting on the glass, frames or crates; the C1 east door is still correct from outside.
6. [ ] Go through the stockroom doorway (0.90 m) without snagging, walk the stockroom aisle, and turn around.
7. [ ] Leave to the street. Check that the camera recovers its distance.
8. [ ] Watch for flicker or z-fighting anywhere in the interior, and for any stuck spots.

---

## Revision 1 (Owner Play Mode tweaks) — 2026-12-05

Base: checkpoint commit `880b774`. Codex A approved the automated and visual review; the Owner approved the layout after Play Mode and asked for two tweaks. Everything else is unchanged. Not committed.

### Changes in `scripts/make_r3_source.py`

**1. Produce stand moved to the shop front (outside)**

- **Position:** on the frontage against the solid east part of the front wall, right beside the 5.20 m opening, at x 45.72–46.68, y 11.70–12.33.
- **Clearances to the shop:**
  - 0.22 m east of the opening;
  - 0.02 m from the foundation lip (y 12.35);
  - 0.07 m from the ochre wall face (y 12.40).
- **Build:** 2 tiers × 2 sloped crates, angled down toward Rua Principal; top 0.851 m above the paving.
- **Grounding:** the bases are sunk 0.009–0.010 m into the paving (z 1.01), with no bottom faces and no floating edge.
- **Rejected first position:** x 47.58–48.94, at the east end of the front.
  - The Blender gate passed there, but the route self-test went **38/39**: `grounded_contact_tight` read a 0.300 m hover. The route's diagonal from the wall-collision stop (47.2, 12.1) to the stair approach (48.5, 11.0) crosses that spot.
  - I moved the stand west of the wall-test capsule. That test arrives at x 47.2 ± 0.15 with r 0.30, so the stand must stay west of x 46.75; it now has 0.07 m margin.
  - The precheck now measures the distance to every exterior route segment.

**2. POS / cash register moved within reach of the shopkeeper**

- **New position:** on the long counter leg, x 40.95–41.35, y 15.12–15.44. That is directly in front of the shopkeeper standing in the behind-counter aisle (x 40.12–40.87, y ≥ 15.03), about 0.45–0.85 m from the body centre.
- **Orientation:** keys low on the shopkeeper side, display rising toward the customer and sales floor.
- **Glass bread case:** shortened to y 15.64–16.29, leaving 0.20 m between it and the register.
- **Scale:** stays on the short leg toward the street. It is in a separate part of the counter, about 0.6 m from the shopkeeper's position.
- **Before:** the register sat on the outer corner at y 14.45–14.77, south of the shopkeeper's aisle.

### Re-run validation

- **Blend:** `favela_neighborhood_composition_v2_integrated_r3_mkt_v2.blend`, md5 `b452ed20fb2cf9a81355ce87c17cd3a2`.
- **Precheck (`data/precheck_r3.json`): 23/23 PASS.** The 21 original checks were adapted for the exterior stand, plus 2 new ones:
  - `produce_stand_grounded_on_paving`;
  - `produce_stand_no_intersection_except_paving_contact` (BVH test against every scene object; only the sunk base side faces touch the terrain).
  - 0 fixture interpenetration (min gap 0.070 m).
  - Coplanar: 0 pairs on new geometry; 0 exposed same-facing pairs (1 raw, pre-existing, in the shell).
  - The capsule flood fill reaches all 14 zones.
- **Non-Mercadinho objects (`data/signature_r2_vs_r3_non_mercadinho.txt`):** 207/207 identical to R2. The new `scripts/signature_non_mercadinho.py` compares transforms, mesh data, materials and collections.
- **Export:** FBX md5 `3fac39dfda161d761dc0806adbea7b7c`, JSON md5 `b46b04ffb80802407913d89523fd65f7`; 164 objects (116 static / 2 door / 46 visual), 90 materials, 447,992 tris. Copied into `Assets/Favela/Models/CompositionV2IntegratedR3MktV2/`.
- **Unity rebuild (`run_unity_mkt.ps1 -Rebuild`, disposable copy):**
  - Build 20/20; 0 materials created.
  - The scene, FBX and JSON GUIDs are unchanged. The runner keeps the worktree `.meta` files and refuses any GUID change.
- **Verify:** PASS (parity with R2_CameraR1).
- **Route self-test: 39/39 PASS.**
  - `worstGroundedHover` 0.052 m.
  - The wall-collision check stopped at (47.14, 12.08).
  - Camera inside the market 1.16 m, 3.40 m after leaving.
- **MktProbe:**
  - 13 sweep paths, each at r 0.30 and r 0.32; 0 samples blocked. New path: `street_frontage_past_produce_stand`.
  - 0 clip and 0 occluded frames out of 3396.
  - New walk `walk_street_past_produce_stand`: minimum camera clearance 0.215 m.
  - The interior phase minimums are the same as before (0.201–0.346 m).
  - The pre-revision result is kept as `data/mkt_probe_result_pre_rev1.json`.

### Captures

All probe shots were regenerated. Revision-relevant:

- `B01_blender_topdown_plan.png`: plan reframed to include the frontage stand and a POS label.
- `U01_street_view_looking_in.jpg`
- `U03_checkout_counter.jpg`: the register in front of the bread case.
- `U05_coolers_produce.jpg`: the SE corner is now open.
- New `U08_frontage_produce_stand.jpg`: the stand beside the opening, with the counter and register visible through it.

### Known limitations

- **Produce stand position:** the Owner asked for the solid east section; the stand sits on its west part because of the route self-test path. Moving it further east would need a route self-test change, and the route scripts are protected.
- **Unchanged:** all previous limitations (mannequin transparency, book-like goods blockouts, the coolers not visible from straight in front, JSON in the Models folder).

### Owner Play Mode re-check

- [ ] The produce stand reads from Rua Principal and does not block the shopfront entry.
- [ ] Walking past it along the frontage and around the east corner does not snag.
- [ ] From behind the counter, the register sits directly in front of the shopkeeper.

---

## Owner manual Play Mode — PASS (Objective 2 APPROVED) — 2026-12-05

- Codex A independently verified Revision 1: Blender precheck 23/23, Unity verify 14/14, route self-test 39/39, MktProbe PASS, visuals checked.
- The Owner played `Assets/Favela/Scenes/FavelaCompositionV2IntegratedR3_MktV2.unity` live with keyboard and mouse and **approved Objective 2 (Mercadinho Interior V2, Alternative A)**.
- Stage B note: the produce stand is a bit small for final art. It is acceptable as a Stage A blockout and is logged for Stage B prop polish.
