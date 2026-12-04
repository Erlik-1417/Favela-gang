# A-SCALE-VAL-01 — Objective 1: Human Scale and Spatial Validation

This record holds the approved task specification for Stage A Roadmap **Objective 1: Human Scale and Spatial Validation**. Execution checkpoints, measurements, captures, and independent review findings will be appended to this file.

## Task specification (brief)

```text
Task ID: A-SCALE-VAL-01 (Objective 1: Human Scale and Spatial Validation — evaluation only)
Developer role: Developer A (Codex A plans and independently reviews read-only; Claude Opus executes deterministic Blender/Unity measurements and targeted captures)
Branch and workspace: env/a-scale-val-01 from main @ 2834140 (or latest docs-synced main) in a dedicated worktree (use disposable Unity copy outside the repo for any Unity batchmode captures)
Task scope:
  Evaluate the existing IntegratedR2 environment at human scale using the stabilized HybridCameraV2 and 1.80 m matte gray mannequin (0.45 m shoulder span, 0.30 m CharacterController radius, 1.675 m eye height).
  Measure and audit six spatial categories from both the R2 Blender source (blend/active/favela_neighborhood_composition_v2_integrated_r2.blend) and Unity scene (FavelaCompositionV2IntegratedR2_CameraR1.unity):
    1. Door widths and lintel heights (Door_Front, Door_East, Gate_Balcony, Mercadinho entrance, interior doorways).
    2. Street and alley widths (Rua Principal, east alley, side passages, Mercadinho SE corner).
    3. Interior circulation (home ground room, upper corridor, room clearances, ceiling heights).
    4. Stair dimensions and accessibility (Mercadinho exterior roof stair vs home interior stairwell: riser, tread, width, headroom).
    5. Furniture and architectural proportions (window sill heights vs 1.675 m eye line, railings, steps, counters/thresholds).
    6. Mercadinho spatial comfort (footprint, entry clearance, ceiling height, existing interior proportions — feeding directly into Objective 2).
  Reuse existing A-TEMP-CAMERA-01 Phase 3 captures where already sufficient; capture only a compact, bounded set of missing 1.80 m mannequin reference views (e.g., Mercadinho interior, interior doorways, window sill/ceiling proportions, stair headroom).
  Classify every finding cleanly into:
    (a) True geometric/spatial problem (candidate for minimal local correction — NO global resizing of buildings or streets),
    (b) Camera/framing issue (Developer B scope, e.g., interior stairwell framing already logged in A-TEMP-CAMERA-01), or
    (c) Acceptable favela tightness / visual perception (keep as-is).
  Evaluation and diagnosis ONLY: do NOT modify any Blender assets, FBX exports, Unity scenes, materials, prefabs, or gameplay scripts in this task.
Relevant skills: favela-world-review (Codex), favela-environment-build, favela-unity-pipeline (Claude)
Writable paths:
  - verification/A-SCALE-VAL-01/** only
Protected inputs:
  - All blend/approved/**, blend/active/**, blend/prototypes/**
  - All unity/FavelaURPTest/Assets/**, ProjectSettings/**, Packages/**
  - All existing verification/** records
Acceptance criteria:
  - Deterministic measurement table (exact meters) covering all 6 spatial categories, cross-checked against the 1.80 m mannequin / 0.30 m capsule baseline.
  - Compact visual capture set (1280x720, kept lean under ~15 MB total) covering views not already shown in A-TEMP-CAMERA-01 Phase 3 captures, with explicit scene/position metadata.
  - Clear 3-way classification of every finding (geometric/spatial vs camera/framing vs acceptable favela tightness) and a minimal, justified list of proposed local corrections (or explicit "no local geometric correction required").
  - Explicit separation of automated Blender/Unity measurements vs pending Owner manual Play Mode walkthrough observations.
Approval requirements:
  - STOP after appending the evaluation report and captures to verification/A-SCALE-VAL-01/README.md.
  - Codex A independent review + Owner approval of the evaluation and any proposed local corrections before any geometry edits or advancing to Objective 2.
  - Do not commit, push, merge into main, or delete any worktrees without explicit Owner approval.
```

---

## Execution report (Claude, 2026-12-05)

**Result:** IntegratedR2 is human-scale correct for the 1.80 m mannequin. No building or street needs resizing. Every walkable doorway, room, corridor and passage fits the 0.60 m CharacterController capsule. All ceilings and door heads clear the 1.80 m head. Stair risers are 0.174–0.182 m.

There are **five local geometric findings (class a)**:

- **One gameplay-relevant:** Rua Principal has no downhill barrier.
- **Three Mercadinho fixture clashes:** these feed Objective 2.
- **One optional proportion issue:** the low handrail on the home exterior stair.

The camera items (class b) are the ones already logged in A-TEMP-CAMERA-01. Everything else is acceptable favela tightness (class c).

### Method (automated, deterministic)

**Two independent sources, same 64 probes** (`scripts/probes.json`, Blender world coordinates; Unity = (−x, z, −y)):

| Source | Tool | Geometry measured |
|---|---|---|
| Blender | `scripts/blend_measure.py`: Blender 5.3 headless, read-only, never saves | Evaluated render geometry, via `scene.ray_cast`. `FX_*` haze and `FIG_*` figures are skipped. Door leaves are **closed** unless the probe excludes them. |
| Unity | `scripts/unity/ScaleValProbe.cs`: 6000.3.12f1 batch Play Mode, `FavelaCompositionV2IntegratedR2_CameraR1.unity` | **Physics colliders**, via `Physics.RaycastAll` with `queriesHitBackfaces`. Every `DoorLeaf` is opened and skipped, and the player is skipped. A `CharacterController` capsule fit test (`OverlapCapsule` r 0.30, h 1.80, feet on the measured floor) runs at every probe. |

The Unity probe ran **only** in the disposable copy `%LOCALAPPDATA%\Temp\favela-camera-diag\FavelaURPTest`, using `scripts/run_unity_scaleval.ps1` (robocopy mirror of the worktree, then `Assets/ScaleVal` installed in the copy only).

**Baseline:**

| Parameter | Value |
|---|---|
| Mannequin height | 1.80 m |
| Eye line | 1.675 m |
| Shoulder span | 0.45 m |
| Capsule | r 0.30 (0.60 m clear width needed), h 1.80 |
| stepOffset | 0.30 (logged from the scene's `CharacterController`, slope limit 50°) |

**Probe types:**

- **Opening / width:** clear width at 0.3, 1.0 and 1.675 m above the local floor, plus clear height.
- **Walk:** a 0.05 m walkable scan in both directions along the axis. It stops at a wall (hit at +0.35 or +1.0 m), a step or drop over 0.30 m, or no floor. It reports the edge type and the capsule-centre corridor (walk width − 0.60).
- **Stair:** a downward profile every 0.01 m. It reports the risers, treads, headroom per tread and width at +0.3/+1.0 m.
- **Rail:** rail height above the walking surface.
- **Levels:** threshold steps.
- **Derived from loose mesh parts:**
  - window sills and heads (`Glass_Dark`);
  - Mercadinho fixtures and their AABB clashes;
  - room partitions (`data/parts_breakdown.json`).

**Cross-check:** `scripts/build_tables.ps1` merges both sources into `data/measurements.csv` (420 rows: Blender, Unity, delta, baseline check).

- All walk, stair, rail and level metrics agree within ≤ 0.005 m, apart from a 0.05 m walk-scan step on the open-ended S06 scan.
- The deltas above 0.015 m all have known causes:
  - **Door state, closed in Blender and open in Unity:** S08, I02 and I15. The Unity ray passes through the open Door_Front or Door_East.
  - **Window glass with no collider:** at the 1.0 and 1.675 m heights of I04 and I09–I11, Unity reaches the window grille 0.16 m further out.
  - **Rays above low walls or through windows:** at 1.675 m only (S11, S12 and S15).
- The Unity collider stair gives a uniform riser per flight (T01: 13 × 0.1824 m). The Blender render mesh spreads 0.174–0.190 because of tread-nosing detail. Both total 2.371 m.

### Measurement summary (metres; source = Blender, Unity agrees unless noted)

#### 1. Doors and lintels

| ID | Opening | Clear W | Clear H | vs baseline |
|---|---|---|---|---|
| D01 | Door_Front (home ground entrance) | 0.900 | 2.250 | Meets the 0.90 target; head +0.45 |
| D02 | Door_East (upper exterior door) | 0.800 | 2.100 | Capsule +0.20; head +0.30 |
| D03 | Gate_Balcony | 1.100 | 2.100 | OK |
| D04 | Mercadinho shopfront | 5.200 | 2.020 | Head +0.22 |
| D05 | Mercadinho stockroom door | 0.900 | **1.800** | **Capsule does NOT fit (Unity)**: shelf run 2 fills the doorway at 1.80 |
| D06 | Ground bathroom | 0.800 | 2.080 | Capsule +0.20 |
| D07 | Pantry under the stair | 0.640 | 2.080 | Capsule +0.04 (a cupboard by design, PLAYER_HOME_PLAN_V7) |
| D08–D10 | Upper-room doors | 0.800 | 2.100 | Capsule +0.20 |

Door leaves measured: Door_Front 0.86 × 2.21, Door_East 0.76 × 2.06, Gate_Balcony 1.06 × 2.06.

#### 2. Streets and alleys

Walk width is the walkable scan width; the capsule corridor is that width minus 0.60.

| ID | Place | Walk width | Capsule corridor | Edges (− / +) |
|---|---|---|---|---|
| S01 | Rua Principal x=20 | 12.00 | 11.40 | NEW_S1 wall / NEW_W1 wall |
| S02 | Rua Principal x=27 | 14.75 | 14.15 | **no floor at 8.45 m south (map edge, y ≈ 0.05), no barrier** / terrace wall |
| S03 | Rua Principal x=34 | 7.14 | 6.54 | NEW_S3 / terrace wall (matches the 7.5 m plan) |
| S04 | Rua Principal x=43 (Mercadinho front) | 15.55 | 14.95 | **no floor at 9.45 m south (map edge), no barrier** / Mercadinho |
| S05 | Mercadinho SE corner, N-S | 5.31 | 4.71 | Pole / Mercadinho |
| S06 | Mercadinho SE corner, E-W | ≥ 40 | – | Open, east map edge |
| S07–S09 | Beco da Casa x = 23.4 / 25.4 / 28.4 | 1.934 / 2.081 / 1.992 | 1.33–1.48 | Parapet / home facade (plan: 2.0) |
| S10 | Beco da Casa x=31.5 (plaza mouth) | 17.40 | – | Opens to the plaza (bench step 0.52) |
| S11 | Beco da Casa x=35.0 | ≈2.01 (0.3 m ray) | – | Probe landed on a tyre prop (z 3.00), so the walk scan is invalid here |
| S12 | Side passage y=20.5 | **1.30** | 0.70 | Home stair wall / **1.14 m plinth step on house 2** (1.396 wall to wall) |
| S13 | Side passage y=22.5 | 1.396 | 0.80 | Home / house 2 (plan: 1.4–2.0) |
| S14, S15 | Gap between houses 3 and 4 | 1.975 / 1.896 | ~1.30 | Walls / 1.20 plinth step |
| S16 | Back gap home / house 3 (not a route) | 1.102 | 0.50 | Walls |
| S17 | Beco do Mercado y=18.6 | 2.696 (1.452 at 0.3 m) | 2.10 | House 2 / Mercadinho |
| S18 | Beco do Mercado y=23.4 | 4.139 | 3.54 | Passage boards / 0.35 step |

#### 3. Interior circulation and ceilings

| Space | Clear (m) | Ceiling (m) |
|---|---|---|
| Home ground floor, open plan (I01–I03) | 6.95 × 7.04 | **2.880** (head +1.08) |
| Ground bathroom, E-W × N-S (I04, I05) | 1.256 × 2.936 | 2.880 |
| Pantry under the stair (I06) | 1.256 (0.896 at 1.675) | **1.471**: capsule does not fit (cupboard) |
| Upper corridor (I07, I08) | **1.140** | 2.800 |
| Upper south bedroom (I09, I10) | 4.416 × 2.296 | 2.800 |
| Upper NW room (I11, I12) | 2.416 × 3.276 | 2.800 |
| Upper NE room (I13, I14) | 3.400 × 3.276 | 2.800 |
| Upper landing hall (I15, I16) | 2.505 × 3.556 | 2.800 |

Every interior probe passes the Unity capsule fit, except the pantry (I06).

#### 4. Stairs

| ID | Stair | Risers | Treads | Width | Min headroom | Total rise |
|---|---|---|---|---|---|---|
| T01 | Home interior, main flight (landing → upper) | 13 × 0.182 | 0.25 | 0.896 (Unity 0.900) | 2.982 | 2.371 |
| T02 | Home interior winder (ground → landing) | 4 × 0.162–0.182 | 0.25 | 0.896 | 2.361 (Unity 2.353) | 0.709 |
| T03 | Home exterior stair (→ Door_East) | 17 × 0.182 | 0.27–0.29 | 0.940 | Open sky | 3.092 |
| T04 | Mercadinho exterior roof stair (Escada Leste) | 14 × 0.174 | 0.27–0.28 | 1.60 (parts) | Open sky | 2.436 |

- **Targets:** risers ≤ 0.18 and treads 0.28.
- **The home stairs** are 2 mm over the riser target, with 0.25 m treads. They are private stairs, and the 1.4 m public width target does not apply.
- **The interior stairwell** (C08) is open to the upper floor above most of the flight, which is why headroom there reaches 3.89. It is tight in width only.
- **T04** meets the public targets except width: 1.60 is inside the 1.4–3.0 range. It has **no side walls or rails** on either side (no hit within 40 m).

#### 5. Proportions (eye line 1.675)

| Item | Value | Note |
|---|---|---|
| Ground main windows (×4) | sill 1.04, head 2.02 | The eye line is inside the glass |
| Ground kitchen/back windows | sill 1.24–1.54, head 1.92–2.02 | Eye inside the glass |
| Upper main windows (×6) | sill 0.86, head **1.74** | Eye only 0.065 below the head |
| Upper small windows (×2) | sill 0.96, head 1.54 | Head below the eye line (look-down windows) |
| High bathroom window | sill 1.64; ventilation slot sill 2.24 | Privacy |
| R01 Balcony rail | **1.025** above the slab | Full balustrade (C12) |
| R02/R03 Exterior stair handrail | **0.640 / 0.806** above the treads | Below the mannequin's hip (~0.95); the passage side drops up to ~2.6 m |
| R04 Alley parapet (Beco → Rua Principal) | 1.466 | The eye line sees 0.21 m over it |
| R05 Rua Principal south edge, x=27 | **No barrier collider within 30 m** | Planned street wall + railing (LAYOUT_60x60) is not built; x 25–28 is the planned C3 stair opening |
| R06 Rua Principal south edge, x=40 | 3.95 | NEW_S4 building wall |
| L01–L04 Thresholds | +0.01/−0.02, +0.024/+0.020, 0, 0 | All flush; well under stepOffset 0.30 |
| Mercadinho counter | 1.00 high, 0.70 deep | Waist height for a 1.80 m figure |

#### 6. Mercadinho spatial comfort (input to Objective 2)

- **Outer footprint:** 9.70 × 7.70; interior 8.90 × 7.00.
- **Partition** at y 17.50–17.70:
  - front room 8.90 × 4.80 (≈ 42.7 m²; plan ~8 × 5);
  - stockroom 8.90 × 2.00 (M07).
- **Ceiling 2.50:** +0.70 over the head. The shopfront opening is 5.20 × 2.02, and the threshold is flush (+0.024).
- **Aisles:**
  - shelf run 1 to partition: **1.40** (plan 1.3–1.5) (M04, C02);
  - counter to the west end of shelf run 1: 1.85 (M05, C03);
  - front wall to shelf run 1: ≈ 2.90;
  - front room E-W at the cooler line: 8.20 (M01).
- **Fixtures:**

  | Fixture | Size | Position |
  |---|---|---|
  | Counter | 0.70 × 2.80 × 1.00 | x 39.85–40.55, y 15.0–17.8 |
  | Shelf runs 1 and 2 | 6.0 × 0.5 × 1.80 | x 42.40–48.40 |
  | Coolers | 0.65 × 1.4 × 1.90 | x 48.00–48.65 |
  | Painted exterior door panel on the east wall | – | x 48.94–49.01, y 14.20–15.10 (no opening) |

- **Clashes:**
  - shelf run 2 crosses the partition by 0.10 and sits in the stockroom doorway (x 44.20–45.10);
  - shelf run 1 overlaps cooler 2 by 0.40 × 0.50;
  - the counter runs 0.20 into the partition.

### Three-way classification

| # | Finding | Evidence | Class |
|---|---|---|---|
| F1 | Rua Principal downhill (south) edge: the planned street wall plus railing (LAYOUT_60x60 §2 and §9) is not built. In the gaps between the south buildings (S1 ends at x 25.1, S3 starts at x 28.8, S4 ends at x 41.6), nothing stops the player: no wall, railing or collider. The walk scan reaches the map edge (no floor, y ≈ 0.05) 8.45 m (x 27) and 9.45 m (x 43) south of the street centre, so the player can walk off the playable area. The x 25–28 gap is the planned **C3** opening for future public stairs; x 43 lies between S4 and the planned **C4** opening (x 47–50). | S02, S04, R05 (Blender and Unity); building bounds in `data/blend_inventory.json` | **(a)** |
| F2 | Mercadinho shelf run 2 passes through the partition and blocks the stockroom doorway (clear H 1.80; the capsule does not fit). | D05, clash list, C02 | **(a)**, Objective 2 |
| F3 | Mercadinho shelf run 1 overlaps cooler 2 (0.40 × 0.50). | Clash list | **(a)**, Objective 2 |
| F4 | Mercadinho counter runs 0.20 into the partition. | Clash list | **(a)**, Objective 2 |
| F5 | Home exterior stair handrail 0.64–0.81 above the treads, below hip height, beside an up-to-2.6 m drop. | R02, R03; route_selftest `compv2r1_06_exterior_stair_foot.png` | **(a)** optional (approved hero block) |
| F6 | Interior stairwell width 0.90: third-person framing is cramped. | T01, C08; A-TEMP-CAMERA-01 `P3_interior_stair_up/down` | **(b)** Developer B (already logged) |
| F7 | Upper corridor 1.14: tight camera framing. | I07, I08, C05; `P3_interior_upper_corridor_W_walk_t0.9.png` | **(b)** Developer B (already logged) |
| F8 | Side passage 1.30–1.40 and Beco da Casa ≈ 2.0: these need the close camera mode the layout specifies for shortcuts. | S07–S13, C10; `P3_alley_east_W_walk_t1.5.png` | **(b)** Developer B |
| F9 | Interior doors 0.80 (D02, D06, D08–D10), below the 0.90 layout target; capsule margin +0.20. | D-series, C04, C05 | **(c)** |
| F10 | Pantry opening 0.64 with 1.47 headroom; the capsule does not fit inside. | D07, I06 | **(c)** cupboard by design |
| F11 | Home stair risers 0.182 (2 mm over 0.18), treads 0.25, widths 0.90/0.94. | T01–T03 | **(c)** |
| F12 | Escada Leste open-sided, no rails, rise 2.44. | T04; `P3_roof_stair_up_W_walk_t1.5.png` | **(c)**; Owner to confirm in Play Mode |
| F13 | Upper main window heads 1.74 (eye 0.065 below); small upper windows below the eye line. | Windows, C07 | **(c)** |
| F14 | Side passage plinth steps 1.14–1.20 m on houses 2 and 4 narrow the walkable width to 1.30. | S12, S15 | **(c)** |
| F15 | Back gap home/house 3 is 1.10 (not a route). | S16 | **(c)** |
| F16 | Ceilings 2.88 / 2.80 / 2.50, shopfront 5.20 × 2.02, Mercadinho aisles 1.40–1.85, flush thresholds, balcony rail 1.025, alley parapet 1.466. | Sections 1, 3, 5 and 6 | **(c)**: correct scale |
| F17 | Probe artefact: S11 sampled the top of a tyre prop. | S11 | Not a finding; no impact on the alley width |

### Proposed minimal local corrections (pending Codex A review and Owner approval; nothing has been edited)

1. **F1, priority high (containment):** add the planned "low wall + railing" from LAYOUT_60x60 along the downhill edge of Rua Principal, only where no south building closes the edge. Give it a collider.
   - **Sections to close:** x 25.1–28.8 and x 41.6 to the east map edge, plus west of S2 (x < 13, not probed). Exclude the C3 (x 25–28) and C4 (x 47–50) stair openings.
   - **The C3/C4 openings themselves:** close them with a temporary railing or gate segment, or a boundary collider, until the future stairs down the hill exist.
   - **Suggested size:** about a 0.45 m wall plus railing to about 1.0 m, so the 1.675 eye line still sees over it to the Mirante view.
   - **Exact line:** take it from the layout street edge, not from these probes.
   - **If visuals must wait:** use a temporary invisible boundary collider in Unity, which is Developer B or pipeline scope.
2. **F2–F4, fold into Objective 2 rather than edit now:**
   - end shelf run 2 inside the stockroom, clear of the partition and of the doorway x 44.20–45.10;
   - stop shelf run 1 at x ≤ 48.00, or move cooler 2;
   - trim the counter to y ≤ 17.50.
   - No change to the shell, footprint or aisle widths.
3. **F5, optional, Owner call** (it touches the approved home block): raise the exterior stair handrail to about 0.90 m above the tread nosing. Leave it if the low rail is accepted as favela character.

No global resizing of buildings, streets or stairs is proposed.

### Captures

**New 1280×720 reference captures** (`captures/`):

- Each frame shows the 1.80 mannequin (cyan), the 1.675 eye line (red), Unity collider measurements (yellow) and fixed Blender-measured reference segments (orange). Exact Blender and Unity coordinates, FOV and projected marks are in `data/shots_unity.json`.
- The 11 JPEGs total ≈ 1.0 MB; the whole `verification/A-SCALE-VAL-01/` folder is ≈ 1.33 MB.

| Capture | Shows | Mannequin feet (Blender) | Camera → look-at (Blender) |
|---|---|---|---|
| C01_mercadinho_entrance | Shopfront 5.200 × 2.020 | 42.90, 12.90, 1.05 | (42.9, 8.3, 2.30) → (42.9, 13.0, 2.0) |
| C02_mercadinho_aisle | Aisle 1.400, ceiling 2.500, stockroom door 1.800 | 44.20, 16.80, 1.05 | (41.0, 16.75, 2.70) → (46.5, 16.8, 1.6) |
| C03_mercadinho_counter | Counter to shelf 1.850, ceiling 2.500 | 41.00, 15.20, 1.05 | (47.2, 13.3, 2.60) → (41.0, 15.6, 1.8) |
| C04_home_bathroom_doorway | Door 0.800 × 2.080 | 28.05, 19.60, 2.42 | (25.6, 19.9, 4.0) → (28.46, 19.6, 3.5) |
| C05_home_upper_room_doorway | Door 0.800 × 2.100, corridor 1.140 | 24.20, 20.85, 5.50 | (27.8, 20.8, 7.1) → (24.2, 21.2, 6.6) |
| C06_home_ground_window | Sill 1.04 / head 2.02 vs eye, ceiling 2.880 | 23.10, 20.60, 2.42 | (25.7, 19.6, 3.95) → (22.7, 20.0, 3.6) |
| C07_home_upper_window | Sill 0.86 / head 1.74 vs eye, ceiling 2.800 | 23.10, 19.95, 5.50 | (25.5, 18.6, 6.95) → (22.7, 19.4, 6.6) |
| C08_home_interior_stair_headroom | Stair width 0.900, stairwell headroom 3.894 | 29.33, 22.70, 4.04 | (29.33, 24.55, 4.75) → (29.33, 21.8, 5.6) |
| C09_home_ground_ceiling | Ceiling 2.880 | 25.50, 21.50, 2.42 | (23.3, 18.3, 3.9) → (26.0, 22.0, 3.6) |
| C10_side_passage_tightest | Passage 1.400 | 31.65, 21.50, 2.42 | (31.65, 18.3, 4.0) → (31.65, 22.5, 3.3) |
| C12_home_balcony_railing | Rail 1.025 vs mannequin | 28.40, 17.15, 5.50 | (26.3, 15.4, 6.6) → (28.4, 17.0, 6.3) |

The capture camera was fixed: HybridCameraV2 and PlayableController were disabled for posing, and the vertical FOV was 62–75 as listed. These are scale references, not gameplay framing.

**Reused (not re-captured):**

- `verification/A-TEMP-CAMERA-01/phase3/captures/`:
  - `P3_doorway_front_outbound_W_walk_t1.5.png` (Door_Front);
  - `P3_alley_east_W_walk_t1.5.png` (Beco da Casa);
  - `P3_interior_ground_room_W_walk_t0.7.png`;
  - `P3_interior_stair_up_*` and `P3_interior_stair_down_W_walk_t1.2.png` (stairwell framing);
  - `P3_interior_upper_corridor_W_walk_t0.9.png`;
  - `P3_open_street_rua_principal_*`;
  - `P3_mercadinho_se_corner_W_walk_t1.5.png`;
  - `P3_roof_stair_up_W_walk_t1.5.png` (Escada Leste).
- `verification/A-TEMP-CAMERA-01/phase3/route_selftest/`:
  - `compv2r1_04_mercadinho_approach.png`;
  - `compv2r1_05_mercadinho_interior.png`;
  - `compv2r1_06_exterior_stair_foot.png`.

### Automated measurements vs pending Owner manual Play Mode observations

**Automated (done):** everything in the tables above.

- Blender ray and part measurements.
- Unity collider measurements and capsule fit tests.
- Static mannequin captures.
- No keyboard-and-mouse play was performed.

**Pending Owner manual Play Mode walkthrough** (`FavelaCompositionV2IntegratedR2_CameraR1.unity`, real keyboard and mouse):

1. **Rua Principal south edge at x≈27 and x≈43:** confirm that walking south off the street reaches the map edge with nothing stopping the player (F1).
2. **Doors:** walk through Door_Front, Door_East, Gate_Balcony, the 0.80 interior doors and the bathroom door. Judge the tightness and the camera when passing the door frames (F9, F6).
3. **Interior stair and upper corridor:** check the framing up and down the 0.90 stair and along the 1.14 corridor (F6, F7).
4. **Side passage and Beco da Casa:** check the camera in the 1.30–1.40 side passage (F8).
5. **Mercadinho:**
   - entry and aisle comfort;
   - counter zone;
   - the shelf visible inside the stockroom doorway (F2–F4).
6. **Stairs and rails:**
   - the exterior stair rail reading at hip height (F5);
   - the open sides of Escada Leste (F12).
7. **Upper-floor windows:** check the view out at the 1.74 head height (F13).

### Checkpoint fields

| Field | Value |
|---|---|
| **Task ID** | A-SCALE-VAL-01 (Objective 1: Human Scale and Spatial Validation, evaluation only) |
| **Developer role** | Developer A (Claude executes; Codex A reviews) |
| **Branch and workspace** | `env/a-scale-val-01` from `main` @ 7360eb4. Worktree `C:\Users\erlik\Desktop\Favela-gang-a-scale-val-01`. Unity ran only in the disposable copy `%LOCALAPPDATA%\Temp\favela-camera-diag\FavelaURPTest`, with output staged in `%LOCALAPPDATA%\Temp\favela-camera-diag\scaleval_out`. |
| **Modified files** | `verification/A-SCALE-VAL-01/README.md` (this report appended; the brief above is unchanged). No tracked file outside `verification/A-SCALE-VAL-01/` changed: `git status` shows only `verification/A-SCALE-VAL-01/` entries. The R2 blend is unchanged (git index blob `1c019c8e`, no diff). |
| **Output assets** | `scripts/` (probes.json, blend_inventory.py, blend_parts.py, blend_measure.py, unity/ScaleValProbe.cs, unity/Editor/ScaleValRunner.cs, run_unity_scaleval.ps1, annotate_captures.ps1, build_tables.ps1); `data/` (blend_inventory.json, parts_breakdown.json, measurements_blender.json, measurements_unity.json, measurements.csv, shots_unity.json, setup_unity.txt). Logs go to `logs/`, which is git-ignored. |
| **Visual evidence paths** | `verification/A-SCALE-VAL-01/captures/C01–C10, C12 *.jpg`, plus the reused A-TEMP-CAMERA-01 paths listed above |
| **Validation results** | Blender: `MEASURE_DONE 64`, exit 0. Unity: exit 0, 0 compile errors, `SCALEVAL_DONE probes=64 shots=11`; 110 enabled non-trigger colliders; 3 DoorLeafs opened. Cross-check: walk, stair, rail and level values agree within ≤ 0.005 m (S06 walk +0.05); all larger deltas are explained above. Capsule fit: passes everywhere except D05 (shelf in the stockroom doorway) and I06 (pantry, 1.47 headroom). |
| **Unperformed checks** | Owner manual Play Mode walkthrough (list above). No HybridCameraV2 gameplay-framing measurements in the new spaces (Mercadinho interior, bathroom door); the A-TEMP-CAMERA-01 telemetry covers the others. No FBX or export re-validation (not in scope). Codex A independent review. |
| **Known limitations** | Blender rays hit closed door leaves, while Unity opens and skips them; see the deltas above. The S11 walk probe sat on a tyre prop. Window values come from `Glass_Dark` bounds. Unity window glass has no collider. The T04 width (1.60) comes from loose-part bounds, because the open sides return no ray hit. Captures use fixed poses and are not gameplay camera frames. |
| **Approval requirements** | Codex A review and Owner approval of the findings and of corrections 1–3 before any geometry edit or the start of Objective 2. No commit, push, merge or worktree deletion without explicit Owner approval. |

---

## Owner approval and scope decisions (2026-12-05)

Codex A independently reviewed this evaluation (1.35 MB, 64 dual-source Blender/Unity probes, 11 captures verified), and the Owner approved the Objective 1 evaluation with these scope decisions:

| Finding | Decision |
|---|---|
| F1: Rua Principal downhill barrier | **Deferred** by Owner decision; no geometry edits now |
| F5: Home exterior stair handrail | **Deferred** by Owner decision; no geometry edits now |
| F2–F4: Mercadinho fixture clashes | **Folded into Objective 2** (Mercadinho Interior V2) |
| F6–F8: Camera/framing (class b) | Remain Developer B scope, as logged |
| F9–F16: Acceptable favela tightness (class c) | Kept as-is |

No Blender, FBX, Unity scene, material, prefab or gameplay-script changes were made in A-SCALE-VAL-01. This record is committed on `env/a-scale-val-01` for a PR against `main`. Merging and worktree removal remain subject to explicit Owner approval.
