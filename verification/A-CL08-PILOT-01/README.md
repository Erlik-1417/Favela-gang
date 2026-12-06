# A-CL08-PILOT-01 — Objective 4: CL08 Residential Architecture Pilot (D01–D04)

This record holds the approved task specification for Stage A Roadmap **Objective 4: CL08 Residential Architecture Pilot**, split into two gates to protect visual review quality and session efficiency:
- **Phase 4A (`A-CL08-PILOT-01A`):** Site, terrain elevation, access, party-wall, sightline, and architectural composition review (read-only on production assets; NO Blender/Unity production edits).
- **Phase 4B (`A-CL08-PILOT-01B`, pending 4A approval):** 4-building Blender pilot build (`favela_neighborhood_composition_v2_integrated_r4_cl08.blend`), pre-export quality gate, versioned FBX export, and Unity integration (`FavelaCompositionV2IntegratedR4_CL08.unity`).

## Phase 4A Task specification (brief)

```text
Task ID: A-CL08-PILOT-01A (Objective 4, Phase 4A: CL08 D01–D04 Site, Elevation, Access & Composition Review — planning/preview only)
Developer role: Developer A (Codex A plans and independently reviews read-only; Claude Opus executes deterministic Blender/JSON site audit and lightweight visual composition previews)
Branch and workspace: env/a-cl08-pilot-01 from latest main in dedicated worktree C:\Users\erlik\Desktop\archer\Favela-gang-a-cl08-pilot-01 (confirm git status --short --branch and git lfs pull before starting)
Task scope:
  Recover and verify exact site conditions and architectural composition for the 4-building attached residential cluster CL08 (plots D01, D02, D03, D04) around the Rua S3 / S1 bend before any production geometry is built:
  1. Recover exact Plot Plan R2 data for D01–D04 from plans/stageA_plot_plan_r2.json and docs/STAGE_A_PLOT_PLAN_R2.md (footprints, rotations, door points, party walls, annexes, FFLs, storeys, units, key view cap on D03), and inspect existing reusable generation modules under src/favela_res/ and blend/prototypes/favela_residential_archetypes_v1.blend (read-only).
  2. Measure exact ground terrain elevations in blend/active/favela_neighborhood_composition_v2_integrated_r3_mkt_v2.blend (read-only, never save) at every corner, doorway, annex corner, and party-wall seam of D01–D04:
     - Report min/max terrain Z, plinth/subasman depth needed so zero walls float, entrance riser count/height from street to FFL, and clearance to nearby existing R3 buildings, roads, stairs, and retaining walls.
     - Verify whether any street, connection, or Plaza->landmark key view sightline (D03 2-storey cap) is infringed.
  3. Propose a concrete, human-scale 4-building architectural composition for D01–D04 aligned with docs/ART_DIRECTION.md and the approved Composition V2 / V10.1 language:
     - Organic attached favela residential architecture with incremental construction logic.
     - Irregular 2- and 3-storey silhouettes (D01 3 storeys; D02 2 storeys; D03 2 storeys capped for landmark sightline + side & rear annexes; D04 2 storeys wide-shallow D_sheet).
     - Flat concrete roofs (lajes) and usable terraces/parapets, staggered front setbacks, entrances at different elevations, varied window/balcony/material rhythms.
     - Explicitly avoid suburban housing, miniature proportions, repetitive silhouettes, and wedding-cake-like massing.
     - Specify how src/favela_res/ will be reused or minimally adapted for Phase 4B.
  4. Lightweight visual preview renders ONLY (in Blender on a throwaway/unsaved scene, kept lean < ~5 MB total in verification/A-CL08-PILOT-01/phase4a/captures/):
     - 1 top-down CL08 site & elevation plan (D01–D04 footprints, annexes, door arrows, corner Z, FFL, party walls, street/connection clearances).
     - 2–3 street eye-level (1.675 m) massing/silhouette preview renders from Rua S3, Rua S1, and the Plaza->landmark sightline showing D01–D04 in context beside existing R3 buildings (using temporary unsaved massing blocks only — NEVER save over R3 .blend).
  5. Planning & preview ONLY: do NOT modify any Blender files, FBX exports, Unity scenes, materials, scripts under src/, or protected assets in Phase 4A.
Relevant skills: favela-world-review (Codex), favela-environment-build (Claude)
Writable paths:
  - verification/A-CL08-PILOT-01/** only
Protected inputs:
  - All blend/**, export/**, src/**, plans/**, unity/FavelaURPTest/**, ProjectSettings/**, Packages/**, and existing verification/** records.
Acceptance criteria:
  - Deterministic CL08 site & elevation audit JSON/Markdown table (exact corner Z, slope, plinth depth, FFL, door risers, party-wall seams, street/neighbor/key-view clearances) verified against R3 blend.
  - Concrete per-building architectural composition spec for D01, D02, D03, and D04 + clear reuse plan for src/favela_res/ in Phase 4B.
  - 3–4 lean preview renders (< ~5 MB total) showing top-down layout and street-level sightlines/silhouettes in context.
  - Append the Phase 4A report and checkpoint fields to verification/A-CL08-PILOT-01/README.md (preserving this brief at the top).
Approval requirements:
  - STOP after Phase 4A report and previews.
  - Codex A independent review + Owner approval of CL08 site data and architectural composition required before authorizing Phase 4B production build.
  - Do NOT commit, push, merge into main, or edit any production files without explicit Owner approval.
```

## Phase 4A report — A-CL08-PILOT-01A (Claude Opus, Developer A implementation agent, 2026-12-05)

**Status: COMPLETE, awaiting Codex A independent review and Owner approval. STOPPED at the Phase 4A gate. Nothing has been committed, pushed or merged, and Phase 4B has not started.**

### Workspace and inputs
- Worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-cl08-pilot-01`, branch `env/a-cl08-pilot-01` @ `929d5c5` (= `main`). It already existed from the brief commit. `git status --short --branch` was clean before work, and LFS objects were present (`git lfs pull` was a no-op).
- Read-only inputs: `plans/stageA_plot_plan_r2.json` (CL08 entries D01–D04, rules, key views, open spaces, checks), `docs/STAGE_A_PLOT_PLAN_R2.md` §2–§8, `docs/ART_DIRECTION.md` (approved V2 language, never-list), `src/favela_res/` (`families`, `unit`, `site`, `compose`, `core`), `src/neighborhood_layout_v3.py` (pure street/terrain head only), `blend/prototypes/favela_residential_archetypes_v1.blend` (collections ARCH_A–D, 43 materials; md5 `f7abfa68…`, unchanged), and `blend/active/favela_neighborhood_composition_v2_integrated_r3_mkt_v2.blend`.
- **R3 blend integrity:** md5 `b452ed20fb2cf9a81355ce87c17cd3a2` was the same before and after every run. Both scripts open it with `blender -b` and contain no save call. Temporary massing lives only in an unsaved in-memory collection, `TMP_CL08_MASSING_UNSAVED`.
- **Analytic layout import:** only the pure street and terrain head of `neighborhood_layout_v3.py` (everything before `PLAZA =`) is `exec`'d. The module itself is not imported, so no `_layout_v3.pkl` cache is written into `src/`.

### Evidence files (all under `verification/A-CL08-PILOT-01/phase4a/`)
| File | Content |
|---|---|
| `cl08_site_audit.py` → `cl08_site_audit.json` | Deterministic site audit: corner, door, annex and seam Z from ray casts on the evaluated R3 `TERRAIN_District_Zones`; footprint grid 0.25 m; FFL re-check with the `favela_res.site.unit_ffl` rule; plinth; risers; street and R3-neighbour clearances; party-wall seams and contacts; 2D key-view crossing |
| `cl08_preview.py` → `cl08_preview_metrics.json` | Temporary composition massing; landmark visibility by scene ray cast for 4 D03 variants; free-space and pocket analysis of the cluster junctions (0.1 m raster); renders |
| `captures/cl08_01_topdown_site_elevation_plan.png` | Top-down ortho plan, 1500². Shows footprints, annexes, storeys and units, FFL, max plinth, corner terrain Z (white), door arrows with required risers (green), the shared wall (red), point contacts and gaps (orange), the key view ±1.2 m (yellow), streets, a 5 m scale bar and north |
| `captures/cl08_02_eye_RuaS3_bend_looking_southeast.png` | Eye level 1.675 m at the Rua S3 bend, toward D02 and D04 with the R3 Stage 1 block in context |
| `captures/cl08_03_eye_RuaS1_looking_west.png` | Eye level on Rua S1 east of the S4 junction: D03 with its annexes, D04 and the D01 3F silhouette behind |
| `captures/cl08_04_eye_Plaza_to_landmark_keyview.png` | Eye level at the Plaza key-view point toward an 18 m landmark proxy (blue) past the recommended D03 |

Render total is **3.3 MB** (Workbench, flat or studio light). The red 1.75 m cylinders are human-scale references at each door.

### A. Site and elevation audit (R3 mesh, metres, world Z)
Ray-cast terrain equals the analytic `ground_z` at all 16 building corners (Δ = 0.000). The R3 terrain under CL08 is therefore the unmodified v3 field, and `favela_res.compose.place_units` (which uses `L.ground_z`) is valid here. Plan FFLs equal the `unit_ffl` rule recomputed on the R3 mesh (D04: 3.771 vs 3.77, rounding only).

| Plot | Street | Family | Storeys | Bld W×D | Rot ° | Corner Z FL / FR / BR / BL | Terrain min–max (slope) | FFL | Plinth depth max / min | Door ground | Rise | Risers plan → **required** (h) | Door→street | Front clear to street | Parapet top |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D01 | S3 | D_row | 3 | 5.0×6.8 | −107.9 | 4.722 / 4.342 / 4.106 / 4.492 | 4.106–4.722 (0.62) | 4.86 | 0.75 / 0.14 | 4.463 | 0.40 | 2 → **3** (0.132) | 1.2 | S3 0.76 | 14.66 |
| D02 | S3 | D_row | 2 | 6.6×7.0 | −107.9 | 4.342 / 3.901 / 3.692 / 4.101 | 3.692–4.342 (0.65) | 4.48 | 0.79 / 0.14 | 4.131 | 0.35 | 2 → 2 (0.175) | 0.2 | S3 0.38 | 11.33 |
| D03 | S1 | D_row | 2 (cap; 3 uncapped) | 6.6×5.0 | 16.8 | 3.201 / 3.296 / 3.600 / 3.481 | 3.201–3.600 (0.40) | 3.39 | 0.19 / **−0.21** | 3.235 | 0.155 | 1 → 1 (0.155) | 0.8 | S1 0.35, S4 2.22 | 10.24 (full 2F) |
| D04 | S3 | D_sheet | 2 | 6.6×4.4 | −66.6 | 3.659 / 3.255 / 3.376 / 3.743 | 3.255–3.743 (0.49) | 3.77 | 0.52 / 0.03 | 3.439 | 0.33 | 2 → 2 (0.165) | 0.3 | S3 0.38 | 10.62 |

FL, FR, BR and BL are corners in the plot's local frame (x along the street front from the plan origin). Required risers use a 0.18 m maximum (the same limit as `unit.build_unit`). Parapet tops assume a 2.95 m floor-to-floor and a 0.95 m parapet.

| Annex | W×D, storeys | Terrain Z min–max | Suggested floor | Street clear | Note |
|---|---|---|---|---|---|
| D01 side-left | 1.6×2.2, 1F | 4.492–4.687 | 4.79 (FFL −0.07) | S3 7.16 | Flush service / laundry room |
| D03 side-right | 2.4×4.0, 1F | 3.360–3.657 | 3.76 (FFL **+0.37**) | **S4 0.69** (≥ 0.5 rule ok) | 3 internal risers (0.12) up from D03 |
| D03 rear | 6.6×3.0, 1F | 3.481–3.775 | 3.88 (FFL **+0.49**) | S4 3.08 | 3 internal risers (0.16) up from D03 |

**Clearances to R3 (nearest mesh per footprint):**
- No R3 building, stair or wall conflicts with CL08.
- Nearest objects to the footprints: `PROP_Plaza_TreeBench` 4.45 m (D03); `WALL_District_Retaining_Rails` 5.9 m (D03 side annex) and 7.2 m (D02); `STAIR_District_Platforms` ≥ 9.3 m; existing buildings `BLD_Residential_003/004` ≥ 9.0 m (D03); `NEW_W2_Roof` 10.1 m (D04).
- All fronts are ≥ 0.35 m from streets (R2 rule ≥ 0.2) and all annexes ≥ 0.69 m (rule ≥ 0.5).
- No R2 connection lies near CL08 (R2's nearest is C6 at 1.58 m elsewhere; unchanged).

**Party-wall seams and contacts (computed from the plan polygons, not assumed from `party`):**

| Pair | Kind | Min gap | Shared length | Edge angle | ΔFFL | Seam ends (x, y, ground Z) |
|---|---|---|---|---|---|---|
| D01 \| D02 | **true shared wall** | 0.00 | 6.8 m | 0° | 0.38 | (26.39, 54.70, 4.342) → (32.86, 52.61, 4.106) |
| D02 \| D04 | **point contact only** | 0.024 | 0 | 48.7° | 0.71 | Open wedge ≈ 9.4 m² within 2.5 m |
| D03 \| D04 | **point contact only** | 0.064 | 0 | 83.4° | 0.38 | Open wedge ≈ 7.1 m² |
| D02 \| D03 rear annex | gap | 0.44 | 0 | 34.7° | – | Wedge ≈ 8.1 m² |
| D04 \| D03 rear annex | gap | 0.28 | 0 | 83.4° | – | Wedge ≈ 8.5 m² |
| D01 \| own side annex, D03 \| own annexes | shared | 0.00 | 2.2 / 4.0 / 6.6 m | 90° | – | – |

Junction free space is 78.9 m² (free cells within 2.5 m of two or more solids). **There are no fully trapped voids:** every wedge opens to a street. With a 0.9 m passage disc, 53.5 m² is reachable and standable. The remainder are wedge throats narrower than 0.9 m (0.02–0.44 m at the tips). These are dirt and drainage traps, the kind of unusable sliver R2 rule 6 forbids for parallel walls. The R2 checker does not apply that rule to angled walls.

### B. Key view (Plaza → landmark), measured by scene ray cast
Setup:
- Eye at the R2 key-view origin (30.5, 32.3), terrain + 1.675 m = z 4.381.
- Landmark proxy: a vertical column at (58, 58), ground 6.437, 0–18 m tall (6 levels × 3 m, the upper bound of ART_DIRECTION's 4–6 levels), 37 samples.
- Rays hit R3 terrain, walls, stairs and props plus the temporary CL08 massing.

| D03 variant | Landmark column visible from the key eye | Lowest visible height | Plaza grid (31 pts) with ≥ 50 % visible | Plaza mean |
|---|---|---|---|---|
| No CL08 (R3 baseline) | 91.9 % | 1.5 m | 29 | 86.0 % |
| D03 full 2F block (R2 as planned) | **0 %** | – | 15 | 44.7 % |
| **D03 2F, upper floor set back 1.8 m, open steel rail (recommended)** | **70.3 %** | 5.0 m | 26 | 71.1 % |
| D03 1F only, 0.95 m brick parapet | 54.1 % | 8.5 m | 21 | 65.8 % |

**Finding:** R2's 2D rule ("buildings within ±1.2 m of the line ≤ 2 storeys") does not protect this view. D03 is only ~9 m from the eye, so a plain 2-storey block hides the whole landmark from the key point. The recommended rear-set D03 keeps most of the landmark visible and performs better than a 1-storey house with a solid parapet. D01, D02 and D04 are 13.2 m, 9.9 m and 5.6 m off the line (outside the buffer) and do not affect it.

### C. Proposed 4-building composition (as previewed in massing)
Shared language (ART_DIRECTION V2, D-type):
- Plastered ground floors in sun-faded colours (ochre, sage, turquoise, aged white), raw brick upper phases, flat lajes with parapets, functional roof items only.
- Every top is different in kind (terrace, balcony, sheet roof, set-back room), not in size, so there are no shrinking stacks.
- Entrances sit at 4 different levels (4.86 / 4.48 / 3.39 / 3.77) with 3 / 2 / 1 / 2 risers.

| Plot | Composition | Top of silhouette |
|---|---|---|
| **D01** (3F, 2 flats; the tall anchor at the top of the S3 beco) | GF ochre plaster on a stepped concrete-block plinth (0.14–0.75 m). Street door at x = 3.5 m (door_q 0.7), 3 risers, to the stair hall serving both flats. F1 raw brick in the full footprint with mismatched windows (win_sq / win / win_xs). F2 is the newest phase: an enclosed brick room over the rear 4.2 m, with a 2.6 m front laje terrace behind a brick parapet (front and left) and 2 starter-bar columns at the front corners. Roof: hatch and a 1000 L tank (rear-left). Side-left annex: 1F laundry and service room, floor 4.79, corrugated sheet roof. The right wall above D02's roof (3.3 m exposed) stays blank raw brick, a true party wall. | Parapet 14.66; L-shaped top stepping toward the street |
| **D02** (2F, 2 flats; widest front, 0.38 m below D01) | GF sage plaster with 2 street doors (ground flat + stair door; `d_row` front ops adapted). F1 raw brick set back 1.0 m behind a covered front varanda: a slab at F1 floor level with an open steel rail, roofed by the F1 laje (inside the plot, nothing over the lane). Roof: laje with a 0.95 m parapet on 3 sides, 2 waiting columns with rebar (future 3rd floor) and a tank stand at rear-right. | Parapet 11.33 |
| **D03** (2F capped, 1 family; plaza corner house on Rua S1) | GF turquoise plaster with a wide window toward S1 and the plaza, 1 riser. F1 is a brick room over the rear 3.2 m. The front 1.8 m is an open laje terrace with an open steel rail (plants, laundry); this is the key-view solution. Low 0.5 m parapet on F1. Rear annex 6.6×3.0 (kitchen and laundry, floor 3.88, 3 internal risers) and side-right annex 2.4×4.0 (storage and WC, floor 3.76, 3 internal risers), both 1F under corrugated sheet. Rear: a 0.21 m terrain cut against the back wall, with a concrete drainage upstand and channel. | F1 parapet ≈ 9.79; terrace rail 7.34 |
| **D04** (2F D_sheet, 1 family; wide-shallow 6.6×4.4) | GF aged white plaster, door with 2 risers in a 0.3 m recessed entrance; stair along the back wall (R2 §8). F1 raw brick under a corrugated mono-pitch sheet (newest room before a laje), 0.25 m eave to the front. Water tank on a 3.6 m steel tower standing in the D02/D04 wedge (left side), which gives that leftover space a purpose. | Sheet ≈ 9.4 + tank tower |

**Why it is not suburban, miniature or a wedding cake:**
- Heights step 14.66 → 11.33 → ~9.4 / ~9.8 m down the slope and around the bend.
- Each building has a different top typology (terrace + room / varanda / sheet + tower / set-back room + terrace).
- Fronts are effectively staggered by the upper-floor setbacks (0 / 1.0 / 1.8 m) and by the 41°–108° turns of the plots.
- The wide 6.6 m fronts with 2 doors and the 3F anchor keep proportions at human scale (V2 floor-to-floor 2.95 m; scale figures in the renders).
- Repetition risk: D03 and D04 reach similar heights (~9.4–9.8 m), so they must differ in roof kind (flat laje + terrace vs sheet + tower), as proposed.

### D. Findings that need a decision before Phase 4B
1. **D01 needs 3 entrance risers, not 2** (0.40 m rise; 2 × 0.20 exceeds the 0.18 limit). It fits: 3 × 0.30 m = 0.9 m of steps against 1.2 m of door clearance.
2. **D02 and D04 steps would intrude into Rua S3.** `unit.build_unit` projects steps 0.30 m per riser outward. D02 has 2 risers (0.60 m) with the door 0.2 m from the street, so 0.40 m intrudes into the 1.9 m lane. D04 has 2 risers (0.60 m) with the door 0.3 m away, so 0.30 m intrudes. Proposal: recessed entrances (an alcove 0.6 m deep at D02, 0.3 m at D04) so the steps stay inside the plot.
3. **D03 is cut into the slope at the rear.** Terrain is 0.21 m above FFL at the back corner. The annex floors sit +0.37 and +0.49 m above it, and the proposal keeps them as internal steps (incremental build at different levels). Rear drainage is needed.
4. **CL08 is not a 4-home party-wall row.** Only D01|D02 share a wall. D02|D04 and D03|D04 touch at a single corner, and two further gaps (0.28 m and 0.44 m) leave narrow wedges. Proposed resolution for 4B, which needs approval because it adds built area beyond the R2 polygons:
   - (a) A 1F service lean-to in the D02/D04 wedge (closing the 0.02 m throat, carrying D04's tank tower), sharing D02's right wall.
   - (b) A low masonry boundary wall with a gate closing the D03/D04 throat, making that wedge D04's quintal.
   - (c) Masonry infill closing the 0.28 m and 0.44 m slivers at the D03 rear annex.

   Alternative: leave the R2 polygons exactly as planned and accept the slivers.
5. **The key view is infringed by R2's own 2F cap.** Adopt the rear-set D03 (70 % landmark visibility from the key point; recommended), or a 1F D03, or redefine the key-view eye point. Also recommended: add a ray-cast key-view check to the Phase 4B pre-export gate.
6. Clearances to R3 objects are comfortable (≥ 4.45 m). No conflict with existing streets, stairs, retaining walls or buildings was found.

### E. `src/favela_res/` reuse plan for Phase 4B (proposal; no code changed in 4A)
- **Unchanged reuse:**
  - `families.d_row` (D01, D02, D03) and `families.d_sheet(tower_side="left")` (D04).
  - `unit.build_unit`, `parts.*` (edge guards, laundry, tank stand) and `site.to_world` / `unit_ffl`.
  - Origin = plan `origin`, theta = plan `angle_deg`, W/D = plan `bld_W`/`bld_D`. The audit validated the plan FFLs on R3.
  - The existing plinth logic (`gmin − 0.30`) covers the measured 0.14–0.79 m plinth depths, so no floating walls.
- **Data-only spec patches** (specs are plain data, per `families.py`):
  - D01: `floors[2].rect = (0, 2.6, 5.0, 6.8)`.
  - D02: `floors[1].rect = (0, 1.0, 6.6, 7.0)` plus the varanda rail.
  - D03: `floors[1].rect = (0, 1.8, 6.6, 5.0)` plus an open rail.
  - D02: front ops with a second door.
  - D01: starter bars.
  - `party`: D01 `("right",)`, D02 `("left",)` (plus `"right"` only if wedge infill (a) is approved), D03 `()`, D04 `()` (or `("left",)` with (a)).
- **Small new code** (new files only, after approval):
  - `src/favela_res/annex.py`: a 1F puxadinho from the R2 annex polygons, with a corrugated roof, door/window and an internal floor offset. Annexes are not supported today.
  - A recessed-entrance option for `build_unit` door steps (finding 2).
  - Data set `src/favela_res/data/cl08_pilot.py`.
  - A Phase 4B build script that opens a copy of the R3 blend, calls `compose.place_units` into a new `NEW_CL08` collection and saves `blend/active/favela_neighborhood_composition_v2_integrated_r4_cl08.blend`. `compose.build` is not used: it rebuilds from the protected core and would drop the R3 / MKT V2 content.

### Checks not performed
- Interior stair layouts (the 6.6×4.4 D04 back-wall stair and the D01 2-flat stair hall).
- Window and opening placement.
- Materials and lookdev.
- Unity or FBX work.
- Coplanar / z-fighting gate.
- Drainage design.
- Owner visual review.

The renders are Workbench massing only, not architectural quality evidence. Landmark visibility uses a simplified 6 × 6 × 18 m proxy at the R2 target point, sampled along its centre column.

### Checkpoint fields
- **Task / role:** A-CL08-PILOT-01A, Developer A (Claude Opus implementation; Codex A reviews).
- **Branch / workspace:** `env/a-cl08-pilot-01` @ `929d5c5`, `C:\Users\erlik\Desktop\archer\Favela-gang-a-cl08-pilot-01`.
- **Changed files (uncommitted):** this README (Phase 4A section appended; brief preserved above) and the new `verification/A-CL08-PILOT-01/phase4a/**` (2 scripts, 2 JSON files, 4 PNGs). No other paths were touched.
- **Evidence:** R3 md5 `b452ed20…` unchanged; archetypes md5 `f7abfa68…` unchanged; terrain mesh vs analytic Δ 0.000 at 16 corners; plan FFL = `unit_ffl` on R3; landmark visibility table (§B); seam table (§A); 4 renders, 3.3 MB.
- **Blockers / pending approvals:** Codex A review and Owner decisions on D-1 to D-5 (risers, recessed entrances, D03 rear cut, wedge infills, D03 key-view variant) before Phase 4B is authorized.
- **Next action:** after approval, Phase 4B (A-CL08-PILOT-01B) per section E. No commit, push, merge or Phase 4B work without explicit Owner approval.


## Phase 4B report — A-CL08-PILOT-01B (Claude Opus, Developer A implementation agent, 2026-12-05)

Built per the approved Phase 4A decisions:
- D01: 3 risers.
- D02 and D04: recessed alcoves (0.60 m and 0.30 m).
- D03 rear: terrain cut, raised annex floors with internal steps, and a drain upstand.
- D03 upper floor: set back 1.8 m behind an open-rail terrace.
- Wedges: (a) a lean-to carrying D04's tank tower, (b) a quintal wall with a gate, (c) a masonry infill.

Work stopped after validation and captures. Nothing is committed, pushed or merged, and no worktree was deleted.

### Workspace and inputs
- **Worktree:** `C:\Users\erlik\Desktop\archer\Favela-gang-a-cl08-pilot-01`, branch `env/a-cl08-pilot-01` @ `929d5c5`.
- **Unity runs:** only in the disposable copy `%LOCALAPPDATA%\Temp\favela-cl08-pilot-01\FavelaURPTest`, outside the repository. Its Library was seeded from the favela-mkt-int-01 copy.
- **Source blend:** `blend/active/favela_neighborhood_composition_v2_integrated_r3_mkt_v2.blend`, opened read-only and never saved.
- **R3 FBX:** `export/favela_composition_v2_integrated_r3_mkt_v2.fbx` md5 `3fac39df…`, unchanged (asserted after export).
- **Base scene:** `FavelaCompositionV2IntegratedR3_MktV2.unity`, unchanged.
- **Archetypes pickle:** md5 unchanged (gate G6).

### Code changes (`src/favela_res/**`, backwards compatible)
- **`unit.py`** (modified; all new behaviour is opt-in and off by default):
  - spec keys `recess` (a door alcove of a given depth, with its own plinth piece set 3 mm lower), per-floor `slab_rect`, and `steps_clear_plinth`.
  - **Compatibility:** all 8 existing composition_v2 units build vertex-identical to HEAD (`phase4b/data/unit_compat.json`, PASS 8/8).
- **`annex.py`** (new):
  - `build_annex`: a 1F puxadinho on an R2 annex polygon, with a corrugated roof, door/window, an internal floor offset and an optional drain upstand.
  - `build_lean_to`: wedge (a); each wall end is extended to 0.045–0.14 m behind the host face (actual: 0.09 / 0.09 m).
  - `build_boundary_wall`: wedge (b).
  - `build_infill`: wedge (c).
- **`zfix.py`** (new):
  - A deterministic coplanar resolver. It moves the smaller face of each same-facing coplanar pair 2 mm inward and edits only the new CL08 meshes; R3 objects are read-only context.
  - It uses the same tolerances as the MKT precheck.
  - Convergence: 724 pairs (664 faces moved) → 12 (12 moved) → 0.
- **`data/cl08_pilot.py`** (new): plot data, unit specs, annexes, wedges, the internal-risers note, and the probe/camera definitions.

### R4 source blend
- `blend/active/favela_neighborhood_composition_v2_integrated_r4_cl08.blend`: md5 `ec9d5cc8a653fc0f7da01a77af3ee08d`, 6,416,712 B.
- Contents: 41 new mesh objects (51 CL08 objects in total, including empties) in collection `NEW_CL08`, prefix `CL08_`.
- **Built by:** `phase4b/scripts/make_r4_source.py`, log `phase4b/data/r4_source_log.json`.

**Units:**

| Plot | Storeys | FFL (m) | Front door access |
| --- | --- | --- | --- |
| D01 | 3 | 4.86 | 3 risers × 0.127 m, outward, outside the S3 corridor (min 0.34 m from it) |
| D02 | 2 | 4.48 | 0.60 m alcoves. Door: 2 × 0.144 m; door80: 3 × 0.126 m, both inside the alcoves |
| D03 | 2 | 3.39 | 1 × 0.173 m outward. Upper floor set back 1.8 m behind an open-rail terrace |
| D04 | 2 | 3.77 | 0.30 m alcove, 2 × 0.169 m inside it |

The D01 risers measure 0.127 m, not the 0.132 m quoted in Phase 4A. Phase 4A sampled the ground 0.6 m out from the door.

**Annexes:**

| Annex | Floor (m) | Relative to host FFL | Notes |
| --- | --- | --- | --- |
| D01 side-left | 4.79 | −0.07 | Flush threshold |
| D03 side-right | 3.76 | +0.37 | 3 internal risers |
| D03 rear | 3.88 | +0.49 | 3 internal risers, 0.45 m drain upstand, terrain cut |

The D03 internal risers (0.12 / 0.16 m) sit behind internal doorways. They are recorded as data only, not modeled, because V2 does not model house interiors.

**Wedges:**
- **(a) Lean-to:** floor 3.983 m on ground 3.67–3.86 m. It carries D04's tank tower.
- **(b) Quintal wall:** 4.37 m long, 1.20 m high, with a 1.00 m gate at u = 1.68. Minimum clearance to the street corridor is 0.948 m.
- **(c) Masonry infill:** on ground 3.38–3.74 m, top at 5.90 m.

All CL08 meshes reuse 29 existing `NEW_*` materials; no new material was created.

### Pre-export gate (`phase4b/scripts/precheck_r4.py` → `phase4b/data/precheck_r4.json`): PASS

| Gate | Result |
| --- | --- |
| G1: same-facing coplanar pairs | **0**. Scope: 17,316 CL08 triangles vs themselves and 39,312 context triangles (terrain, stairs, retaining walls). The 1,341 opposite-facing contacts are hidden joints. |
| G2a: overlaps with R3 | **0**. BVH test against nearby R3 meshes and curves (stair platforms, retaining walls/rails); 12 terrain contacts are the plinths. |
| G2b: street corridors (2.30 m headroom) | **0 violations**. D04's roof and its details overhang the S3 corridor by up to 0.43 m and 0.37 m, at ≥ 2.86 m and ≥ 2.81 m above ground. That is allowed above the 2.30 m headroom. |
| G3: grounding | 128 parts and 515 base corners, **0 floating**. 4 corners are embedded in another solid (the lean-to wall ends inside their hosts, 0.068–0.951 m deep). |
| G4: non-CL08 parity | 217 R3 objects: 0 missing or changed, materials identical. |
| G5: key view (Plaza → landmark) | **0.676** with CL08 (≥ 0.65 required; 0.919 without CL08). The remaining blockers are D03 walls, structure and details. |
| G6: protected inputs | Archetypes pickle md5 unchanged. |

### Export (`phase4b/scripts/export_r4_cl08.py` → `phase4b/data/export_r4_log.json`)
- **FBX:** `export/favela_composition_v2_integrated_r4_cl08.fbx`, md5 `866a8dd8d5c65aa236741e7e1fd2010a`, 7,576,060 B.
- **JSON:** `export/favela_composition_v2_integrated_r4_cl08.json`, md5 `ce859e2bb46227433d4f3edb86768e57`.
- **Contents:** 205 objects (164 R3 + 41 CL08), 465,308 triangles, 90 materials. All CL08 objects have the role `static` (non-convex MeshCollider).
- **JSON blocks:** the R3 blocks `c1_fix`, `hf_fix`, `integration`, `rear_facade_fix` and `mkt_interior_v2` are carried over unchanged, and a `cl08_pilot` block is added.
- **R3 protection:** the reused exporter deletes every other `*.fbx` in its output folder, so it writes into a temporary staging folder. Only the two R4 files were copied into `export/`.
- **LFS:** the git LFS filter applies to the blend and the FBX.

### Unity (disposable copy; runner `phase4b/scripts/run_unity_cl08.ps1`)
**Build** (`FavelaR4CL08Builder`, derived from the R3_MktV2 builder): **20/20 checks PASS** (`phase4b/data/unity_build_report.json`).
- **Outputs:** `Assets/Favela/Models/CompositionV2IntegratedR4CL08/` (FBX, JSON and their `.meta` files, plus the folder `.meta`) and `Assets/Favela/Scenes/FavelaCompositionV2IntegratedR4_CL08.unity` (+ `.meta`). The scene md5 is `9a3f67f3…`.
- **Counts:** 90 existing materials mapped and 0 created; 205 renderers; 157 static + 2 door + 42 visual objects; 159 MeshColliders.
- **Preserved:** HybridCameraV2, the mannequin, the CharacterController (1.80 / 0.30), the 3 DoorLeafs, the lighting, Mercadinho Interior V2 and all R2/R3 fixes.

**Verify** (`FavelaR4CL08Verify`, parity against R3_MktV2): **13/13 PASS** (`phase4b/data/unity_verify_report.json`).
- 15,983 reference properties compared: 3,647 expected differences (exactly the 41 CL08 objects) and 0 unexpected.
- 164/164 R3 meshes identical; root children go from 160 to 201 with the order preserved.
- CC, doors, camera, mannequin and the Mercadinho fixtures are intact.

**Route self-test** (existing `PlayableSelfTestCompV2R1`): **39/39 passed**, cameraInsideGeometry 0, sinkFrames 0 (`phase4b/data/route_selftest_r4_cl08.json`).
- Not verified by the test itself: physical input, HUD pixels and frame rate.

**CL08 probe** (`CL08Probe`): capsule r 0.30 / h 1.80, sweeping from the walking surface + 0.30 m to + 1.80 m against all colliders. 14 paths:
- S3, S1 and S4, each along the centre line and 0.40 m off-centre toward CL08;
- the door approaches into the alcoves;
- S1 → quintal gate;
- the lean-to mouth;
- the Plaza eye.

| Run | Result |
| --- | --- |
| **Run 1** (`phase4b/data/cl08_probe_result_run1.json`) | **FAIL** |
| **Run 2** (`phase4b/data/cl08_probe_result.json`, `cl08_probe_telemetry.csv`) | **PASS** |

- **Why run 1 failed:** 6 samples on the lean-to-mouth path touched `CL08_D02_Walls`. My path was wrong: it started inside the 0.9 m notch at D02's corner. It was not a geometry fault.
- **Fix:** I corrected the path to (24.015, 48.365) → (24.535, 45.125). The geometry is unchanged between the two runs.
- **Run 2 results:**
  - Capsule samples: 1,522/1,522 free; 0 blocked on the streets.
  - Scripted walks: all 8 reached every waypoint.
  - Frames (walks plus 5 yaw sweeps): 5,247, with 0 clip, 0 occluded and 0 line-of-sight-blocked.

### Visual evidence (`verification/A-CL08-PILOT-01/phase4b/captures/`, 3.3 MB in total for phase4b)
- `B01_cl08_plan_topdown.png`: Blender orthographic Workbench plan. CL08 is in its materials and R3 is grey. Labels: D01–D04, the annexes, (a), (b), (c), and Rua S3/S1/S4.
- Unity 1280×720 captures, mannequin in view:
  - `P01_S3_bend_toward_D04_D02_D01.jpg`
  - `P02_D02_D04_entries_leanto_tank.jpg`
  - `P03_S1_D03_annexes_D01.jpg`
  - `P04_quintal_wall_gate.jpg`
  - `P05_plaza_landmark_sightline.jpg`
  - `P06_skyline_CL08_with_R3.jpg`
  - `P07_D01_entrance_risers.jpg`
  - `P08_S4_D03_side_and_rear_annexes.jpg`

### Checks not performed
- Manual keyboard-and-mouse Play Mode: the route test and probe are scripted.
- House interiors and interior stairs: not modeled, and the D03 internal risers are data only.
- Owner artistic and architectural review of the captures.
- Performance and frame-rate profiling.
- HUD pixel checks.
- Texture/UV lookdev beyond reusing existing materials.

### Known limitations
- The zfix resolver insets the smaller face of each coplanar pair by 2 mm. The change is invisible at play scale, but the CL08 solids are 2 mm smaller than nominal at those joints.
- G2a overlap testing covers R3 objects within the CL08 bounds + 1 m. Farther objects cannot be touched by construction but were not tested.
- Probe sweeps count every collider, including CL08's own plinths and steps, so a pass is conservative. Door leaves were not opened along the sweeps.
- D04's eave overhangs Rua S3 by 0.43 m at ≥ 2.81 m. It meets the headroom rule, but it is a visible design choice for the Owner to accept.
- Key-view visibility is 0.676, close to the 0.65 limit. Any later D03 growth must re-run G5.

### Owner manual Play Mode checklist (`FavelaCompositionV2IntegratedR4_CL08.unity`)
1. Open the scene in the main project and enter Play Mode. Confirm there are no console errors and the mannequin spawns at the R3 spawn point.
2. Walk Rua S3 from the Plaza bend past D04, D02 and D01, keyboard only and then with the mouse camera. Expect no snagging on the D04 alcove step, the D02 alcove steps or the D01 risers, and no camera clipping under the D04 eave.
3. Step into the D02 and D04 alcoves up to the doors. Confirm the steps climb smoothly (0.126–0.169 m) and the camera does not enter the walls.
4. Climb the 3 D01 risers to the door and back down.
5. On Rua S1, walk through the quintal gate and back. Check the gate width (1.00 m) feels passable and the wall reads as 1.20 m.
6. Walk Rua S4 past the D03 side and rear annexes. Look for z-fighting or flicker on the annex roofs, the drain upstand and the terrace rail.
7. Look into the lean-to mouth between D02 and D04, and check the tank tower reads as supported.
8. From the Plaza eye point, confirm the landmark is still clearly readable over D03.
9. Orbit the camera close to the CL08 facades: no flicker at frame jambs, sills, railings or roof ribs.
10. Revisit the Mercadinho interior and the 3 doors, and confirm the R3 behaviour is unchanged.

### Checkpoint fields
- **Task ID / role:** A-CL08-PILOT-01B, Developer A (Claude Opus implementation; Codex A reviews).
- **Branch / workspace:** `env/a-cl08-pilot-01` @ `929d5c5` (uncommitted), `C:\Users\erlik\Desktop\archer\Favela-gang-a-cl08-pilot-01`.
- **Modified files:**
  - `src/favela_res/unit.py` (opt-in keys);
  - this README (Phase 4B section appended; the brief and the Phase 4A report are preserved above).
- **New files:**
  - `src/favela_res/annex.py`, `src/favela_res/zfix.py`, `src/favela_res/data/cl08_pilot.py`;
  - `verification/A-CL08-PILOT-01/phase4b/**` (scripts, data, captures).
- **Output assets:**
  - `blend/active/favela_neighborhood_composition_v2_integrated_r4_cl08.blend`;
  - `export/favela_composition_v2_integrated_r4_cl08.fbx` and `.json`;
  - `unity/FavelaURPTest/Assets/Favela/Models/CompositionV2IntegratedR4CL08/**`;
  - `unity/FavelaURPTest/Assets/Favela/Scenes/FavelaCompositionV2IntegratedR4_CL08.unity` (+ `.meta`).
  - No change to `Materials/**`, shared scripts, prefabs, `ProjectSettings` or `Packages`.
- **Visual evidence paths:** `verification/A-CL08-PILOT-01/phase4b/captures/` (B01 plus P01–P08).
- **Validation results:**
  - gate G1–G6 PASS;
  - unit compatibility 8/8;
  - Unity build 20/20 and verify 13/13;
  - route 39/39;
  - CL08 probe run 2 PASS (run 1 FAIL from a probe-path error, reported above).
- **Unperformed checks:** see "Checks not performed".
- **Known limitations:** see above.
- **Approval requirements:** Codex A review and Owner manual Play Mode against the checklist. No commit, push, merge into main or worktree deletion without explicit Owner approval.

## Owner Play Mode PASS and quintal yard door revision (2026-12-05)

**Owner decision:** Codex A approved Phase 4B. The Owner ran manual Play Mode on `FavelaCompositionV2IntegratedR4_CL08.unity` and **approved Objective 4** with one architectural fix: neither D03 nor D04 had a door into the walled D03/D04 quintal.

**Fix (D04 right ground-floor wall, the side facing the quintal):**
- In D04 local metres, the yard is the triangle (6.6, 0.6) – (6.6, 4.4) – (9.1, 4.2), bounded by D04's right wall, D03's left wall and the diagonal quintal wall. It is widest at the back.
- The `door80` is at u = 3.2 (y 3.2–4.0). The original `win_s` stays at u = 0.9.
- Outward concrete steps go down to the yard: 3 risers × 0.149 m, 0.90 m deep, starting at the plinth face.
- **First attempt, discarded and never exported to the repository:** door at u = 0.95. Its steps crossed the diagonal quintal wall because I measured the yard width against the wrong line. The new `check_quintal_door.py` catches this case.

**Code:**
- `unit.py`: new opt-in key `side_door_steps` (outward steps for floor-0 doors on the left/right walls). Unit compatibility is still **8/8** vertex-identical (`phase4b/data/unit_compat.json`).
- `data/cl08_pilot.py`: D04 `ops["right"]` and the key.

**Re-run evidence:**

| Check | Result |
| --- | --- |
| R4 blend | md5 `c916c48ba289f34cda3e5239be49b1bb`, 6,420,119 B; 41 CL08 meshes; zfix 728 → 12 → 0 pairs |
| Precheck G1–G6 | **PASS**: 0 same-facing coplanar (17,472 CL08 triangles), 0 overlaps with R3, 0 street-corridor violations, 0 floating (132 parts, 531 corners), 217/217 R3 objects unchanged, key view 0.676 |
| Yard door check (`phase4b/scripts/check_quintal_door.py` → `phase4b/data/quintal_door_check.json`) | **PASS**: 18 step faces with 0 BVH overlaps against every other CL08 mesh; steps 0.532 m clear of the quintal wall's inner face and 0.255 m clear of D03's left wall |
| Export | FBX md5 `767dfe96de9e5d196783f72f00da1098` (7,576,988 B), JSON md5 `095e618108062e291ee3a4cfd70cb7de`; 205 objects, 465,464 triangles; R3 FBX md5 `3fac39df…` unchanged |
| Unity build (disposable copy) | **20/20**; scene md5 `0a6f1123cd8736618d394eca6c8874da` |
| Unity verify | **14/14** |
| Route self-test | **39/39** |
| CL08 probe | **PASS**: 5,247 frames, 0 clip, 0 occluded, 0 sweeps blocked, all walks reached their waypoints |

`phase4b/captures/P01–P08` were refreshed. `P04_quintal_wall_gate.jpg` shows the new door and its steps through the gate.

**Not re-run or not refreshed:**
- `B01_cl08_plan_topdown.png`: Blender plan from the original 4B build, without the yard door.
- `cl08_probe_result_run1.json`: kept as the historical run 1.
- The probe has no dedicated path onto the yard steps; the yard door check covers that geometry.
- Owner manual Play Mode was not repeated after this revision.

`ProjectSettings/ShaderGraphSettings.asset` had a line-ending-only auto-touch and was reverted.
