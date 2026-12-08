# A-STAGEA-PLAN-01 — Objective 5 (Phase 5-Plan): Remaining 20-Plot Site Audit & Batch 5A–5C Blueprint

This record holds the approved task specification for **Objective 5 — Phase 5-Plan (`A-STAGEA-PLAN-01`)**: a 100% read-only deterministic site, elevation, riser, wedge, landmark sightline, and architectural variation audit across all 20 remaining Plot Plan R2 plots (`B01–B04`, `C01–C04`, `D05–D06`, `E01–E03`, `F01–F02`, and kiosks `A01–A05`), establishing a clean Batch 5A / 5B / 5C construction blueprint before any Objective 5 production geometry is built.

## Task specification (brief)

```text
Task ID: A-STAGEA-PLAN-01 (Objective 5, Phase 5-Plan: Full Remaining 20-Plot Site Audit & Batch 5A–5C Blueprint — read-only / planning only)
Developer role: Developer A (Codex A plans and independently reviews read-only; Claude Opus executes deterministic Blender/JSON site audit and lightweight massing/plan previews)
Branch and workspace: env/a-stagea-plan-01 from latest main in dedicated worktree C:\Users\erlik\Desktop\archer\Favela-gang-a-stagea-plan-01 (confirm git status --short --branch and git lfs pull before starting)
Task scope:
  Audit ALL 20 remaining Plot Plan R2 plots (15 residential homes: B01, B02, B03, B04, C01, C02, C03, C04, D05, D06, E01, E02, E03, F01, F02; plus 5 street kiosks: A01, A02, A03, A04, A05) against the actual R4 Blender terrain and built neighborhood (blend/active/favela_neighborhood_composition_v2_integrated_r4_cl08.blend, strictly READ-ONLY, never saved), applying the exact lessons learned in Objective 4 (CL08):

  1. Deterministic per-plot terrain & elevation audit (all 20 plots + annexes):
     - Measure actual R4 terrain Z at every building corner, annex corner, and door point; verify against Plot Plan R2 FFLs.
     - Compute exact plinth depth (min/max), terrain cuts (if any rear corner sits above FFL like D03), entrance rise, required riser count (<= 0.18 m max), and whether standard 0.30 m/riser outward steps intrude into any adjacent street/alley (flag every plot needing recessed entrances like D02/D04!).
     - Audit the 5 steep/special plots explicitly called out in Plot Plan R2 §8: B02 & F02 (4.6 m through-block), D06 (4.6 x 5.6 m), C03 & E01 (wide-shallow), A01 (3.0 m kiosk with ~1.03 m terrain drop), and 3-riser plots (C03, C04, D05, F01, A01).
  2. Party-wall seams, wedges, clearances, and route-test safety:
     - Measure true polygon contact vs point-contact/sliver wedges for the remaining attached clusters (CL01 [B01–B02], CL03 [B03–B04], CL10 [D05–D06]) and any V2 party-wall contacts (verify in R4 Blender whether V2 party walls are actually blank as Plot Plan R2 §6 noted as unchecked!).
     - Measure clearances to all existing R4 buildings (including CL08 and Mercadinho V2), stairs, retaining walls, electrical cables (CURVE objects), streets, connections, and the 39-check Unity route self-test waypoints (so no Batch 5A–5C plot or kiosk blocks the existing route self-test!).
  3. Landmark key-view ray-cast checks (BOTH Plot Plan R2 key views):
     - Plaza -> landmark (already tested for D03; verify none of the 20 remaining plots infringe it).
     - Rua do Alto -> landmark (specifically test E03 and nearby E02/C-plots with the same 18 m landmark proxy ray-cast method used in Phase 4A; recommend rear-set terrace or height adjustment if plain 2F infringes it!).
  4. Architectural variation & Street Edge R2 rollout plan across 3 controlled batches:
     - Batch 5A (Attached clusters): CL01 (B01–B02), CL03 (B03–B04), CL10 (D05–D06) — 6 homes + B02 annex.
     - Batch 5B (Upper/mid isolated homes): C01–C04, E01–E03, F01–F02 — 9 homes + C01/C02 annexes.
     - Batch 5C (Street kiosks & Street Edge rollout): A01–A05 (5 kiosks) + full Stage A Street Edge local corrections & final Unity baseline integration.
     - Specify per-building roof typology, facade palette (reusing existing R4/V2 materials with 0 new Unity materials), window/terrace/recessed-entry variation, and reuse of src/favela_res/ (unit.py, annex.py, zfix.py) so silhouettes stay organic and non-repetitive.
  5. Lightweight visual previews ONLY (unsaved throwaway Blender massing scene, kept lean < ~6 MB total under verification/A-STAGEA-PLAN-01/captures/):
     - 1 full 60 x 60 m top-down Stage A master plan (color-coded by Existing R4 / Batch 5A / Batch 5B / Batch 5C, flagging recessed entries, terrain cuts, wedges, key views, and route waypoints).
     - 3–4 eye-level (1.675 m) massing/skyline previews from key vantage points (e.g., Rua Principal looking at CL03 + kiosks, Rua S4/S10 looking at CL10 + E01–E03, Rua do Alto -> landmark key view past E03, and an elevated overview of the full 60 x 60 m neighborhood).
  6. Planning & audit ONLY: do NOT modify any Blender files, FBX exports, Unity scenes, src/ files, materials, or protected assets. Do NOT launch Unity.
Relevant skills: favela-world-review (Codex), favela-environment-build (Claude)
Writable paths:
  - verification/A-STAGEA-PLAN-01/** only
Protected inputs:
  - All blend/**, export/**, src/**, plans/**, unity/FavelaURPTest/**, ProjectSettings/**, Packages/**, and existing verification/** records.
Acceptance criteria:
  - Deterministic audit JSON + CSV + Markdown summary covering all 20 remaining plots (exact corner Z, plinth, cuts, risers, street-step intrusion flags, party-wall/wedge diagnosis, V2 party-wall blank check, route-waypoint clearance, and both landmark ray-cast sightlines).
  - Clear decision list for Owner approval before Batch 5A starts (recessed entrances, wedge closures, E03 sightline variant, A01 steep-kiosk base, any route-waypoint conflicts).
  - 4–5 lean preview renders (< ~6 MB total) under verification/A-STAGEA-PLAN-01/captures/.
  - Append the full report and checkpoint fields to verification/A-STAGEA-PLAN-01/README.md (preserving this brief at the top).
Approval requirements:
  - STOP after writing the audit report and previews in verification/A-STAGEA-PLAN-01/.
  - Codex A independent review + Owner approval of the site audit and decisions required before committing or starting Batch 5A production.
  - Do NOT commit, push, merge into main, edit any production files, or delete any worktrees without explicit Owner approval.
```

---

## Audit report (Claude Opus, Developer A implementation agent) — 2026-12-09

**Status: audit and blueprint complete. STOPPED at the approval boundary.** Nothing is committed or pushed. No `.blend`, FBX, `src/`, `plans/` or Unity file was edited, and Unity was not launched.

### Evidence and reproduction

| Item | Path |
| --- | --- |
| Site audit script (read-only, headless) | `verification/A-STAGEA-PLAN-01/scripts/stagea_site_audit.py` |
| Massing / landmark ray-cast / render script (in-memory only, never saved) | `verification/A-STAGEA-PLAN-01/scripts/stagea_preview.py` |
| Full audit (per plot, annex, seam, V2 party wall) | `verification/A-STAGEA-PLAN-01/data/stagea_site_audit.json` |
| One-row-per-plot table | `verification/A-STAGEA-PLAN-01/data/stagea_site_audit.csv` |
| Generated Markdown tables (all 20 plots, seams, V2 party walls) | `verification/A-STAGEA-PLAN-01/data/stagea_site_audit.md` |
| Landmark ray casts (2 key views, per-plot attribution, variants, scenarios) | `verification/A-STAGEA-PLAN-01/data/stagea_landmark_raycast.json` |
| Previews (5 PNG, 4.63 MB total) | `verification/A-STAGEA-PLAN-01/captures/` |

```text
blender -b blend/active/favela_neighborhood_composition_v2_integrated_r4_cl08.blend --factory-startup --python-exit-code 1 --python verification/A-STAGEA-PLAN-01/scripts/stagea_site_audit.py
blender -b blend/active/favela_neighborhood_composition_v2_integrated_r4_cl08.blend --factory-startup --python-exit-code 1 --python verification/A-STAGEA-PLAN-01/scripts/stagea_preview.py
```

- **Inputs:**
  - R4 `.blend` md5 `c916c48ba289f34cda3e5239be49b1bb`. Both scripts assert this md5 again before exiting, and it was also checked with `md5sum` after the runs.
  - `plans/stageA_plot_plan_r2.json`.
  - `src/neighborhood_layout_v3.py`, loaded through the Phase 4B `_safe_layout` guard. `src/_layout_v3.pkl` md5 `5d91a5b3f312043d14ba118eaffbad60` was asserted before and after the runs.
- **Methods:**
  - **Terrain:** the top-most ray hit over every evaluated `TERRAIN_*` mesh of R4. The analytic `ground_z` is reported beside it.
  - **Reused from Phase 4A:** footprint grid 0.25 m, floor to floor 2.95 m, parapet 0.95 m, risers ≤ 0.18 m. Steps are 0.30 m treads, 1.0 m wide.
  - **Neighbours:** mesh vertices plus edge samples every 0.25 m, grouped into building, stair, retaining wall, cable (CURVE plus cable meshes) and prop.
  - **Route:** the 24 Blender-space waypoints of `PlayableSelfTestCompV2R1.cs`, covering all 39 checks. The Rua Principal speed and direction checks run on the 21.5 → 34.0 m segment.
  - **Landmark:** the Phase 4A method, extended. An 18 m × 6 × 6 m proxy stands at (58, 58), with its ground from the analytic layout (6.44 m). Eyes are 1.675 m above the scene ground at each key-view start, plus ±1 m along and ±1 m across the line (5 eyes). Each eye casts to 3 target columns × 37 heights, so 555 rays per view. R4 occlusion comes from `scene.ray_cast`; planned massing is a set of BVH prisms from the plinth up to the parapet top.
- **Not repeated:** the Plot Plan R2 automated checks for protected entrances (H1 5.42 m, H2 13.29 m, M1 5.22 m) and street-network reachability. Plot polygons are unchanged since R2, so those results still hold.

### 1. Per-plot terrain, plinth, cuts, entrances (all 20 plots)

All corner Z values come from the R4 mesh (front-left / front-right / back-right / back-left). Re-running the `favela_res.site.unit_ffl` rule on R4 reproduces every plan FFL within 0.01 m, so **no FFL changes are needed**.

| Plot | Batch | Family / F | Corner Z FL/FR/BR/BL | Terrain min–max | FFL | Plinth max / min | Rear cut | Rise → risers (plan → req, h) | Step run / free depth to carriageway | Recessed entry |
|---|---|---|---|---|---|---|---|---|---|---|
| B01 | 5A | Old_plastered 2F | 1.42/1.26/1.55/1.73 | 1.26–1.73 | 1.51 | 0.25 / −0.22 | **0.22** | 0.23 → 2→2 (0.115) | 0.60 / 1.95 | no |
| B02 | 5A | D_row 3F | 1.24/1.15/1.62/1.70 | 1.15–1.70 | 1.34 | 0.19 / −0.36 | **0.36** | 0.17 → 1→1 (0.165) | 0.30 / 1.40 | no |
| B03 | 5A | D_low 1F | 0.55/0.57/0.14/0.10 | 0.10–0.57 | 0.72 | 0.62 / 0.15 | 0 | 0.13 → 1→1 (0.131) | 0.30 / 0.75 | no |
| B04 | 5A | D_row 2F | 0.57/0.50/0.04/0.14 | 0.04–0.57 | 0.72 | 0.68 / 0.15 | 0 | 0.15 → 1→1 (0.149) | 0.30 / 0.80 | no |
| D05 | 5A | Old_plastered 2F | 3.80/4.31/4.33/3.86 | 3.80–4.33 | 4.43 | 0.63 / 0.10 | 0 | 0.49 → 3→3 (0.163) | 0.90 / 1.55 | no |
| D06 | 5A | D_row 2F | 4.31/4.71/4.72/4.32 | 4.30–4.72 | 4.84 | 0.54 / 0.12 | 0 | 0.19 → 2→2 (0.093) | 0.60 / 1.85 | no |
| C01 | 5B | D_sheet 2F | 5.49/5.02/5.42/5.89 | 5.02–5.89 | 5.58 | 0.56 / −0.31 | **0.31** | 0.33 → 2→2 (0.167) | 0.60 / 1.00 | no |
| C02 | 5B | D_row 3F | 4.38/4.78/4.36/3.93 | 3.93–4.78 | 4.94 | **1.01** / 0.16 | 0 | 0.33 → 2→2 (0.167) | 0.60 / 0.90 | no |
| C03 | 5B | Old_plastered 2F | 5.58/4.87/4.85/5.49 | 4.85–5.58 | 5.70 | 0.85 / 0.12 | 0 | 0.47 → 3→3 (0.157) | 0.90 / 0.60 | **YES 0.40 m** (steps 0.33 m into S8) |
| C04 | 5B | D_row 3F | 4.29/4.88/4.96/4.37 | 4.29–4.96 | 4.99 | 0.70 / 0.03 | 0 | 0.41 → 3→3 (0.138) | 0.90 / 1.15 | no |
| E01 | 5B | D_row 2F | 2.74/3.10/3.38/3.04 | 2.74–3.38 | 3.20 | 0.46 / −0.18 | **0.18** | 0.31 → 2→2 (0.157) | 0.60 / 0.50 | **YES 0.20 m** (0.16 m into S5) |
| E02 | 5B | D_row 2F | 6.15/5.83/6.21/6.54 | 5.83–6.54 | 6.24 | 0.41 / −0.30 | **0.30** | 0.26 → 2→2 (0.129) | 0.60 / 0.50 | **YES 0.20 m** (0.11 m into S10) |
| E03 | 5B | D_row 2F | 5.41/5.80/5.39/4.99 | 4.99–5.80 | 5.96 | 0.97 / 0.15 | 0 | 0.31 → 2→2 (0.154) | 0.60 / 0.50 | **YES 0.20 m** (0.16 m into S10) |
| F01 | 5B | D_row 3F | 0.67/0.15/0.14/0.62 | 0.14–0.67 | 0.79 | 0.65 / 0.12 | 0 | 0.19 → **3→2** (0.097) | 0.60 / 2.25 | no |
| F02 | 5B | Old_plastered 2F | 2.04/2.28/2.93/2.69 | 2.04–2.93 | 2.48 | 0.44 / −0.45 | **0.45** | 0.35 → 2→2 (0.175) | 0.60 / 0.95 | no |
| A01 | 5C | D_low 1F kiosk | 0.96/1.64/1.99/1.21 | 0.96–1.99 | 1.61 | 0.65 / −0.38 | **0.38** | 0.62 → **3→4** (0.155) | 1.20 / 0.65 | **YES 0.65 m** (0.61 m into Rua Principal) |
| A02 | 5C | D_low 1F kiosk | 2.85/2.84/2.41/2.37 | 2.37–2.85 | 3.01 | 0.64 / 0.16 | 0 | 0.14 → 1→1 (0.139) | 0.30 / 0.65 | no |
| A03 | 5C | D_low 1F kiosk | 2.88/2.95/2.37/2.47 | 2.37–2.95 | 3.09 | 0.72 / 0.14 | 0 | 0.15 → 1→1 (0.150) | 0.30 / 1.05 | no |
| A04 | 5C | D_low 1F kiosk | 0.43/0.38/0.07/0.14 | 0.07–0.43 | 0.59 | 0.52 / 0.16 | 0 | 0.16 → 1→1 (0.157) | 0.30 / 0.55 | no |
| A05 | 5C | D_low 1F kiosk | 0.97/1.16/1.01/1.01 | 0.97–1.16 | 1.28 | 0.31 / 0.12 | 0 | 0.21 → 2→2 (0.107) | 0.60 / 0.55 | **YES 0.15 m** (0.09 m into S1) |

**Findings**
- **Recessed entrances (6):** C03 0.40 m, E01 0.20 m, E02 0.20 m, E03 0.20 m, A01 0.65 m and A05 0.15 m. All use the CL08 `u["entrance_recess"]` opt-in with `steps_clear_plinth=True`.
  - No outward step hits a building, stair, retaining wall or prop.
- **Riser count corrections against the plan:**
  - **A01** needs **4** risers, not 3: 0.62 m / 3 = 0.207 m, which is above the 0.18 m limit.
  - **F01** needs only **2**, not 3: the rise is 0.19 m.
- **Terrain cuts:** these are rear corners above the FFL, all within the unit rule's 0.45 m. Each needs a D03-style rear retaining plinth: **F02 0.45** (at the limit), A01 0.38, B02 0.36, C01 0.31, E02 0.30, B01 0.22, E01 0.18.
- **Deep exposed plinths (> 0.8 m):** C02 1.01 m (3F), E03 0.97 m, C03 0.85 m. Build these as a visible stepped base or porão, not a flat 1 m concrete band.
- **Special plots (Plot Plan R2 §8):**
  - **B02:** 4.6 × 7.6 m, 3F, through-block. Its lane-side back wall faces S11 at 1.15 m. Run the straight stair along the party wall with B01. The 2.6 m of its party wall that extends past B01's 5.0 m depth stays exposed and blank.
  - **F02:** 4.6 × 8.0 m through-block. It also has the largest cut (0.45 m), so it needs a rear retaining plinth and a blank back wall on S6 (0.72 m).
  - **D06:** 4.6 × 5.6 m, attached to D05 with a **0.41 m FFL step** (see §2). The compact stair goes at the rear.
  - **C03 / E01 (wide-shallow):** both need recessed entrances. C03 also clips the retaining wall (see §3).
  - **A01:** the **1.03 m fall is confirmed** (0.96 → 1.99). See decision D-4.
  - **3-riser plots:** C03, C04 and D05 confirmed at 3. A01 needs 4, and F01 only 2.
- **Annexes:**

  | Annex | Terrain | Suggested floor Z | Note |
  | --- | --- | --- | --- |
  | B02 side-right | 1.18–1.62 | 1.72 | 1.06 m from `CABLE_W2_Service` (horizontal) |
  | C01 side-left | 5.65–6.03 | 6.13 | — |
  | C02 side-left | 3.84–4.29 | 4.79 | The retaining wall enters its footprint by 0.20 m (§3) |

### 2. Party-wall seams, wedges and the V2 blank-wall check

| Pair | Cluster | Kind | Gap | Shared length | ΔFFL | Diagnosis |
|---|---|---|---|---|---|---|
| B01 / B02 | CL01 | shared wall, collinear (both −19.3°) | 0 | 5.0 m | 0.17 m | One-riser step in the party wall and plinth. B02's 2.6 m deeper rear wall stays exposed and blank. |
| B03 / B04 | CL03 | shared wall, collinear | 0 | 5.8 m (full depth) | 0.00 | Clean. B03 is 1F against B04's 2F, so B04's upper party wall shows above B03's roof as a blank empena. |
| D05 / D06 | CL10 | shared wall, collinear (both 76.3°) | 0 | 5.3 m | **0.41 m** | Two-riser step. Needs a stepped party wall/plinth detail plus a `zfix` pass (as in CL08). |
| D05 / CL08 D01 | — | **sliver 0.84 m**, 86° | 0.84 | 0 | 0.43 | **Wedge ≈ 9.7 m²**, below the 0.9 m passage rule |
| D05 / CL08 D02 | — | **sliver 0.875 m**, 4° (near-parallel) | 0.875 | 0 | 0.05 | **Wedge ≈ 10 m²** |
| D05 / CL08 D03 rear annex | — | **sliver 0.645 m**, 60°. The as-built `CL08_D03_Annex_rear_Structure` is **0.09 m** away. | 0.645 | 0 | — | **Wedge ≈ 10 m²** |
| D06 / CL08 D01 side annex | — | gap 1.49 m, 4° | 1.49 | 0 | — | Usable beco/quintal (≥ 0.9 m) |
| A02 / V2 W2 | — | gap 0.98 m, 12°. W2's roof edge is at 0.88 m. | 0.98 | 0 | — | Marginal passage; acceptable as a drainage gap |

- **D05 is boxed in on three sides by sub-0.9 m slivers against the as-built CL08 cluster.** The R2 "no slivers" check could not see this: it ran on plan polygons before CL08's annexes, lean-to and infill were built.
- **V2 party walls (Plot Plan R2 §6, "not checked") are now verified empirically.**
  - **Method:** a horizontal ray grid at 0.2 m pitch over every side face of `NEW_<unit>_Walls`, in local coordinates. Rays closed by `Structure` (slab edges) count as wall, and a hole means an open ray between closed rays above and below.
  - **Result:** **all 10 plan-party faces are blank**, with 0 Openings hits and 0 interior holes: W1 left, W2 right, S1 right, S2 left, S4 right, E1 right, E1 back, E2 left and E2 back.
  - **Control:** the non-party faces register their openings (25–97 Openings hits each), so the method does detect windows and doors.
  - **E2 left** carries 21 `Details` hits, such as a downpipe or meter, but no openings.
  - **No remaining plot attaches to a V2 party wall.** W1|W2, S1|S2 and E1-back|E2-back face each other. The nearest plan solid to any other party face is A05, 5.3 m from E2's left face. `attached_v2` is empty for every plot.

### 3. Clearances to the R4 scene, the route self-test and the connections

| Plot | Nearest building (object, m) | Stair | Retaining wall | Cable | Route self-test | Nearest connection |
|---|---|---|---|---|---|---|
| B01 | — (> 6 m) | — | — | 7.9 | 15.7 | C12 3.16 |
| B02 | V2 W1 roof 4.05 | — | — | W2 service 2.65 | 11.1 | C13 5.62 |
| B03 | **V2 S2 structure 0.77** (walls 1.67, S2 window side) | — | — | 3.48 | 10.2 | C1 8.10 |
| B04 | 5.77 | — | — | — | 14.9 | C1 3.61 |
| C01 | — | 3.19 | 3.11 | — | 30.9 | C5 2.45 |
| C02 | — | 3.83 | 1.10; **annex: wall 0.20 m inside** | — | 23.0 | C5 5.21 |
| C03 | — | 4.83 | **wall 0.18 m inside the footprint** (z 4.54–6.53) | — | 23.9 | C5 11.7 |
| C04 | CL08 D02 2.86 | — | 2.21 | — | 33.8 | **C6 1.58** |
| D05 | **CL08 D03 rear annex 0.09** | 5.11 | 7.7 | — | 30.6 | C7 6.94 |
| D06 | CL08 D01 annex 1.37 | 4.80 | — | — | 36.3 | C7 2.59 |
| E01 | CL08 D03 annex 3.96 | — | 1.71 | — | 15.9 | C8 10.8 |
| E02 | — | 2.25 | 2.07 | — | 33.2 | C11 2.62 |
| E03 | — | 2.61 | **wall 0.12 m inside the footprint** (z 5.02–6.46) | — | 25.4 | C11 5.68 |
| F01 | Mercadinho 5.56 | — | — | **`CABLE_Pole_P_1` crosses the footprint at z 6.72–6.77, through the 3rd storey** | 4.1 | C4 3.46 |
| F02 | V2 E2 4.19 | — | 5.93 | E2 service 1.52 | 10.1 | C9 3.67 |
| A01 | V2 W1 2.88 | — | — | 2.56 | **1.38 (camera buffer)** | C3 14.2 |
| A02 | V2 W2 roof 0.88. R1 003: 1.10 | — | 8.87 | 5.45 | 11.0 | C12 22.6 |
| A03 | R1 004: 1.00 | — | — | 6.57 | 14.3 | C9 20.5 |
| A04 | **V2 S4 details 0.41** (S4's east face is a window side) | — | — | **`CABLE_S4_Service` 0.28 m away, only 0.42 m above the parapet. Pole 0.60.** | 3.8 | C4 3.30 |
| A05 | Mercadinho shell 0.69 | 1.71 | — | 4.69 | **0.03 (CONFLICT)** | C2 6.97 |

- **Streets:** every footprint stays outside every carriageway. The closest are C01 and A01 at 0.26 m.
- **Connections:** all ≥ 1.5 m. The minimum is C6 at 1.58 m from C04, as in R2.
- **Route self-test:** all 15 homes are ≥ 4.0 m from every route segment (closest F01 4.09 m). The conflicts are kiosks only:
  - **A05:** its footprint sits on the `to_roof_stair_foot` waypoint (53.6, 12.6), which has a 0.3 m tolerance.
  - **A01:** 1.38 m from the `alley_to_west_end` and `slope_down_to_rua_principal` segments. Watch the camera-inside-geometry metric there.
- **Other findings:**
  - A02 is **0.12 m from `PROP_Plaza_TreeBench`**.
  - The retaining-wall intrusions (C03 0.18 m, E03 0.12 m, C02 annex 0.20 m) are plan polygons crossing the as-built `WALL_District_Retaining_Rails`.
  - The F01 cable crossing is the only CURVE conflict. No other cable passes within 0.6 m of any footprint below its parapet.

### 4. Landmark key views (ray casts, 18 m proxy)

| View | R4 only | R4 + all 20 plain plan | Main occluders (rays) |
|---|---|---|---|
| Plaza → landmark | 62.9 % visible (upper half 88.4 %) | **41.4 % (79.6 %)** | E03 87, CL08 D03 (approved, all parts) 191, E02 32 |
| Rua do Alto → landmark | 89.5 % (100 %) | **4.1 % (8.1 %)** | E01 333, E03 177 |

- **Geometry versus the plan's assignment:**
  - **E02 and E03 lie inside both corridors**: 0.0 m and 0.3 m from the Plaza line, and 0.0 m from the Rua do Alto line.
  - **E01 lies inside the Rua do Alto corridor.** The key-view origin (47, 33) is right at E01's front corner.
  - The plan JSON tags E01 as Rua do Alto and E02/E03 as Plaza. The R2 rule ("crossed buildings ≤ 2 storeys") is met, but **it does not keep the view open.**
- **No other remaining plot costs any visible rays.** D05, A02, A03 and F02 lie within 6 m of a line, and each loses 0.0.

**Per-plot variants** (each plot alone added to R4; values are Plaza / Rua do Alto, visible fraction with the upper half in brackets):

| Plot | Plain 2F | 1F | Rear-set top floor 2–3 m | Top floor out of corridor | Whole house out of corridor (area left) |
|---|---|---|---|---|---|
| E01 | 0.629 (0.884) / **0.360 (0.400)** | — / 0.486 (0.646) | same as 1F | same as 1F | — / **0.836 (0.933)**: 23.1 of 26.4 m² left |
| E02 | **0.468** (0.884) / 0.537 (0.958) | 0.566 / 0.721 (1.0) | 0.49 / 0.60 | 0.564 / 0.683 | 0.627 / 0.795: **only 11.3 of 34.3 m² left** |
| E03 | **0.472 (0.796)** / **0.121 (0.235)** | **0.550 (0.884) / 0.459 (0.895)** | no gain at all | 0.472 / 0.368 | — / 0.665: **only 11.3 of 33.0 m² left** |

- **E03 conclusion (brief item 3):** a rear-set terrace does **not** work for E03, because the corridor crosses the back of the house as well. Plain 1F restores the Plaza upper half to the R4 baseline (0.884). Clearing the corridor completely would leave only 11.3 m², which is not a viable house.

**Combined scenarios** (all 20 plots present):

| Scenario | Plaza | Rua do Alto |
| --- | --- | --- |
| Plain plan | 0.414 (0.796) | 0.041 (0.081) |
| E01/E02/E03 all 1F | 0.537 (0.884) | 0.305 (0.593) |
| **Recommended: E01 cut out of the corridor (2F, 23.1 m²), E02 1F, E03 1F** | **0.537 (0.884)** | **0.427 (0.832)** |
| Alternative: same, but E03 as an open laje/mirante (parapet only) | 0.566 (0.884) | 0.667 (0.933) |

### 5. Batch blueprint (0 new Unity materials)

**Palette rule:** use only the 39 materials already used by V2/CL08 objects in R4 (`NEW_*`):
- **Plaster:** PlasterOld Ochre/Coral/Turq/Blue/White; PlasterInc Sage/Ochre/Coral/Blue/Turq/Pink/Grey.
- **Structure:** Brick, Concrete, Concrete_Sill, Plinth, Corrugated, Rebar.
- **Frames and doors:** frames, doors, Shutter_Steel, Grille, Glass, Metal_Dark.
- **Details:** Meter, PVC, Tank_Blue, Wood, cloths, Sign_Board.
- **Not in R4 (avoid, or they become new Unity materials):** `Concrete_Old`, `Paving`, `Fibrocement`, `Cable` and `Sign_Text`.

**Reuse:**
- `favela_res.families`: `d_row`, `old_plastered`, `d_low`, `d_sheet`, `c_expand`.
- `unit.build_unit` with the CL08 opt-ins `entrance_recess`, `steps_clear_plinth` and `slab_rect` (covered varanda).
- `annex.build_annex`, `build_lean_to`, `build_infill` and `build_boundary_wall`.
- `zfix.resolve` before every export, the coplanar gate and `site.unit_ffl`.
- New spec data goes in a new `src/favela_res/data/stagea_5x.py`, mirroring `cl08_pilot.py`.

**Batch 5A: attached clusters (6 homes + B02 annex)**

| Plot | Typology / roof | Facade (party sides forced to Brick by `build_unit`) | Variation / special |
|---|---|---|---|
| B01 | Old_plastered 2F, parapet + stairhouse | PlasterOld_Coral ground, Brick above | 0.22 m rear cut plinth. Seam riser 0.17 to B02. |
| B02 | D_row 3F narrow (4.6 m), laje + tank + laundry | PlasterInc_Sage ground only, raw Brick upper | Straight stair along the B01 party wall. Blank lane back wall (S11). 0.36 m cut. Side-right annex 1F Corrugated roof at floor 1.72. |
| B03 | D_low 1F shop/kiosk-front, rough parapet + rebar | PlasterOld_Turq + Shutter_Steel | Faces Rua Principal. Keeps 0.77 m from S2 (see D-7). |
| B04 | D_row 2F, laje terrace + Tank_Blue | PlasterInc_Ochre ground | Party wall rises above B03 as a blank empena. Plinth 0.68 shown as a stepped base. |
| D05 | Old_plastered 2F | PlasterOld_White / Blue trims | 3 risers. Sliver closure per D-3. Party step 0.41 to D06. |
| D06 | D_row 2F narrow (4.6 m), compact rear stair | PlasterInc_Pink ground | Two-riser seam detail. 1.49 m quintal to the CL08 D01 annex kept as a beco. |

**Batch 5B: upper / mid isolated homes (9 homes + C01/C02 annexes)**

| Plot | Typology / roof | Facade | Variation / special |
|---|---|---|---|
| C01 | D_sheet 2F, Corrugated mono-pitch | PlasterInc_Blue | 0.31 m cut. Side-left annex at floor 6.13. |
| C02 | D_row 3F, `slab_rect` covered varanda | PlasterOld_Ochre + Brick | 1.01 m plinth as a porão base. Annex trimmed 0.25 m off the retaining wall. |
| C03 | Old_plastered 2F wide-shallow, rear stair | PlasterOld_Coral | **Recessed entry 0.40 m.** Footprint trimmed 0.25 m off the retaining wall (D-5). |
| C04 | D_row 3F (C_expand-like rear frame upper) | PlasterInc_Grey + Brick | 3 risers. 1.58 m to C6 unchanged. |
| E01 | D_row 2F wide-shallow | PlasterInc_Turq | **Recessed 0.20 m.** Out of the Rua do Alto corridor per D-1 (≈ 23 m²). |
| E02 | D_row **1F** + laje terrace (per D-1) | PlasterOld_Turq | Recessed 0.20 m. 0.30 m cut. |
| E03 | D_row **1F** or open laje/mirante (per D-1) | PlasterInc_Sage | Recessed 0.20 m. 0.97 m plinth. Trimmed 0.15 m off the retaining wall. |
| F01 | D_row 3F | PlasterInc_Coral | **2 risers.** **Cable reroute to a facade anchor (D-6).** |
| F02 | Old_plastered 2F through-block | PlasterOld_Blue | 0.45 m cut with a rear retaining plinth. Blank back wall on S6. |

**Batch 5C: kiosks + Street Edge rollout**

| Kiosk | Typology | Special |
|---|---|---|
| A01 | D_low 1F, Corrugated roof | Steep-base solution per D-4 (4 risers / 1.03 m fall). Camera clearance to the route at 1.38 m. |
| A02 | D_low 1F | Tree bench at 0.12 m: move the bench or shift the kiosk 0.3 m (D-7). |
| A03 | D_low 1F, Sign_Board | 1.0 m to R1 004. |
| A04 | D_low 1F | Shift ≥ 0.2 m east or shrink to keep 0.6 m from S4's window side. `CABLE_S4_Service` clearance (D-6). |
| A05 | D_low 1F | **Relocate or shrink off the route waypoint (D-2).** Recessed 0.15 m. |

- **Street Edge R2:** roll out locally along every new front (curb, drain, step landings) after the kiosks.
- **Final steps:** final Unity baseline integration with precheck, coplanar gate, build, parity, the 39/39 route self-test and a probe, following the A-CL08-PILOT-01B pipeline.

### Owner decision list (required before Batch 5A starts)

| # | Decision | Options (recommended first) |
|---|---|---|
| D-1 | **Landmark key views: E01/E02/E03** | (a) **E01 cut out of the Rua do Alto corridor (2F, ≈ 23 m², or shifted about 1.2 m off the line), E02 1F + laje, E03 1F** → Plaza 0.537 (upper half 0.884 = R4 baseline), Rua do Alto 0.427 (0.832). (b) As (a) with E03 as an open laje/mirante → 0.566 / 0.667 (0.933). (c) Keep the plain plan → Rua do Alto only 4 % visible. Rear-set terraces are ruled out: no gain for E03. |
| D-2 | **A05 on a route self-test waypoint (0.03 m)** | (a) **Relocate or shrink A05** to keep ≥ 1.0 m from (53.6, 12.6)–(53.9, 16.0); about 0.8 m is possible with a 3.0 × 3.0 kiosk at 0.6 m from the Mercadinho. (b) Drop A05. Changing the route test is not proposed, because it is a protected verification asset. |
| D-3 | **D05 sliver wedges against as-built CL08** (0.64–0.88 m, three wedges of about 10 m² each; 0.09 m to the D03 rear-annex structure) | (a) **Close them with a CL08-style infill + lean-to and a quintal wall + gate** (`annex.build_infill` / `build_lean_to` / `build_boundary_wall`). (b) Rotate D05 by 4.3° and snap it to D02's wall (shared wall), closing the rest. (c) Shrink or shift D05 to give ≥ 0.9 m passages. |
| D-4 | **A01 steep-kiosk base** (1.03 m fall, rise 0.62 m) | (a) **Counter-service kiosk**: customers served over a street counter, with a staff door on the high rear side near grade. (b) 4-riser recessed entry, 0.65 m alcove inside a 3.4 m deep kiosk. (c) Stepped plinth with outward steps; rejected, because they intrude 0.61 m into Rua Principal. |
| D-5 | **Retaining-wall intrusions** (C03 0.18 m, E03 0.12 m, C02 annex 0.20 m) | (a) **Trim the footprints 0.25 m off `WALL_District_Retaining_Rails`.** (b) Build against the wall, using it as the back plinth. |
| D-6 | **Electrical cables** (`CABLE_Pole_P_1` through F01 storey 3; `CABLE_S4_Service` 0.28 m beside A04, 0.42 m above its parapet) | (a) **Reroute both spans to facade anchors in the batch that builds the plot**; this edits R4 cable curves inside that batch's scope. (b) F01 1F; not recommended, because 2F still collides. |
| D-7 | **Minor clearances** | A04 0.41 m to S4's window side (shift ≥ 0.2 m); A02 0.12 m to the Plaza tree bench; B03 0.77 m sliver to S2 (keep as a gated drainage gap); A01 1.38 m route camera buffer (verify in Unity). |
| D-8 | **Plan data corrections** | A01 risers 3→4 and F01 3→2; 6 recessed entrances (C03, E01, E02, E03, A01, A05); E02/E03 key-view tags (both corridors). These go into the Batch 5 spec data, not into `plans/` (a protected input). |

### Checkpoint

```text
Task ID: A-STAGEA-PLAN-01 (Objective 5, Phase 5-Plan: Remaining 20-Plot Site Audit & Batch 5A–5C Blueprint)
Developer role: Developer A (Claude Opus implementation agent; Codex A independent review pending)
Branch and workspace: env/a-stagea-plan-01 from main @ 9c427dd, worktree C:\Users\erlik\Desktop\archer\Favela-gang-a-stagea-plan-01 (git lfs pull done, git status clean before work)
Modified files: verification/A-STAGEA-PLAN-01/README.md (report appended below the unchanged brief)
Output assets (new, uncommitted):
  verification/A-STAGEA-PLAN-01/scripts/stagea_site_audit.py
  verification/A-STAGEA-PLAN-01/scripts/stagea_preview.py
  verification/A-STAGEA-PLAN-01/data/stagea_site_audit.json, .csv, .md
  verification/A-STAGEA-PLAN-01/data/stagea_landmark_raycast.json
Visual evidence paths (5 PNG, 4,632,561 bytes total):
  captures/stagea_01_master_plan_60x60.png (top-down, colour-coded 5A/5B/5C, flags, seams, slivers, key-view corridors, route + waypoints, C1–C13)
  captures/stagea_02_eye_RuaPrincipal_east_CL03_kiosks.png
  captures/stagea_03_eye_RuaS4_north_CL10_E02_E03.png
  captures/stagea_04_eye_RuaDoAlto_to_landmark_keyview.png (plain plan: E01/E03 hide the landmark proxy)
  captures/stagea_05_overview_southwest_elevated.png
Validation results:
  20/20 plots + 3 annexes audited on R4 terrain
  FFL unit rule reproduces every plan FFL (±0.01 m)
  6 recessed entrances, 2 riser corrections, 7 terrain cuts
  3 cluster seams (shared 5.0/5.8/5.3 m; ΔFFL 0.17/0.00/0.41); 3 D05 sliver wedges
  10/10 V2 party faces blank (0 openings, 0 holes; control faces detect openings)
  homes ≥ 4.0 m from the route; A05 route conflict; connections ≥ 1.58 m
  landmark: R4 baseline vs plain plan vs variants vs scenarios, both views
  R4 .blend md5 and src/_layout_v3.pkl md5 unchanged
Unperformed checks:
  Unity (not launched, by brief); interior stair layouts of the 4.6 m and wide-shallow homes; drainage
  landmark visibility from moving viewpoints beyond the 5-eye cluster per key view
  real roof/parapet heights per family (uniform 0.95 m parapet used; D_sheet/C_expand roofs differ)
  exact free-space check for the E01 shift / A05 relocation alternatives
Known limitations:
  Massing is plain prisms (plinth → parapet top); no openings, roofs or tanks
  The landmark ground uses the analytic layout at (58, 58) (outside the 60 × 60 terrain) and the 6 × 6 × 18 m proxy is a placeholder
  "Recess depth" assumes 0.30 m treads, 1.0 m wide steps
  Eye-level renders are Workbench massing previews only
Approval requirements: Codex A independent review + Owner decisions D-1 … D-8. No commit, push, merge or Batch 5A start without explicit Owner approval.
```

### Owner approval (2026-12-09)

Codex A independently reviewed and **APPROVED** this audit (20/20 plots, 10/10 V2 party walls, both landmark ray casts, 5 captures, 4.62 MB). The Owner approved **all eight decisions, Option (a) in each case**:

- **D-1:** E01 cut out of the Rua do Alto corridor (2F, about 23 m²); E02 1F + laje; E03 1F.
- **D-2:** A05 relocated or shrunk off the route self-test waypoint (at least 0.8–1.0 m clear). The route self-test stays untouched.
- **D-3:** The D05–CL08 sub-0.9 m sliver wedges are closed with CL08-style infill / lean-to plus a quintal wall and gate.
- **D-4:** A01 becomes a counter-service kiosk with a high-side staff door (zero steps into Rua Principal).
- **D-5:** C03, E03 and the C02 annex are trimmed 0.25 m off the retaining walls.
- **D-6:** The F01 and A04 cable spans are rerouted to facade anchors in their respective build batches.
- **D-7:** Minor clearances are applied: A04 shifted at least 0.2 m, A02 0.3 m off the bench, a gated B03–S2 drainage gap, and an A01 Unity camera check.
- **D-8:** The riser, recess and key-view corrections are recorded in `src/favela_res/data/stagea_5x.py` (`plans/` stays untouched).

**Next:** PR against `main`, then STOP. No merge, no worktree deletion and no Batch 5A start without further Owner approval.
