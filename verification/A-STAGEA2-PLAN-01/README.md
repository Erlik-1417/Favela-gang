# A-STAGEA2-PLAN-01 — Stage A2 Layout Plan: Father–Son Walk, Campinho, Mercadinho Relocation & Densification

## Implementation Brief (Approved by Owner 2026-12-21)

- **Task ID:** `A-STAGEA2-PLAN-01`
- **Developer role:** Developer A (implementation agent plans and measures; Claude acts as World & Art Director and independent reviewer; Owner decides)
- **Task type:** **Read-only planning and measurement.** No production asset, layout, scene, or material changes.
- **Branch and workspace:**
  - New worktree **`C:\Users\erlik\Desktop\archer\Favela-gang-a-stagea2-plan-01`** on new branch **`env/a-stagea2-plan-01`** from the current `main` (at or after the docs commit that adds this brief on top of `f1711ac`, the `A-STAGEB-TERRAIN-01` merge; record the exact base commit; confirm `git status --short --branch` and `git lfs pull` first).
  - Reference scene: `FavelaCompositionV2IntegratedR10_TerrainB3.unity` (Stage B3 baseline). Reference geometry: R7 `.blend` (`blend/active/favela_neighborhood_composition_v2_integrated_r7_stagea_final.blend`, opened read-only, never saved) and `src/neighborhood_layout_v3.py` (read-only via the `_safe_layout` guard from `verification/A-STAGEB-TERRAIN-01/scripts/_safe_layout.py`; `src/_layout_v3.pkl` MD5 must stay `5d91a5b3f312043d14ba118eaffbad60`).
  - Optional Unity top-down captures or walk timing ONLY in a disposable Unity copy outside the repo (e.g. `%LOCALAPPDATA%\Temp\favela-stagea2-plan-01`, Library seeded from `%LOCALAPPDATA%\Temp\favela-stageb-terrain-01\FavelaURPTest\Library`).
- **Relevant skills:** `favela-environment-build` (layout/geometry reading), `favela-unity-pipeline` (only if Unity captures are used)

### Owner decisions driving this task (2026-12-21)

1. **Story:** The protagonist (child) and his father leave the Player Home (V10.1, `H1`, door access `B(25.45, 16.6)`) and walk together to a play spot where they play football. During the walk the player can look around without straying far from the father; small discoverable items will be placed along the way. The scene is **playable**.
2. **The short alley that connects the home directly to the Plaza must be closed**, so the father–son walk becomes a longer, winding route through the neighborhood.
3. **Plaza tree + bench (`PROP_Plaza_TreeBench`, `PLAZA` polygon ≈ 29 m², centered ≈ `B(30.5, 32.2)`) will be removed.** The Owner feels the Plaza breaks the cramped favela atmosphere.
4. **Owner "area 1"** (dirt ground just left of the Plaza tree in `owner_reference/owner_markup_area1_campinho_area2_mercadinho.webp`) becomes the **campinho** (father–son football spot).
5. **Owner "area 2"** (the Plaza tree/bench site) is the Owner's first candidate for the **relocated Mercadinho**; other locations are acceptable if they serve the walk and the atmosphere better.
6. **Mercadinho cannot shrink:** current shell `9.7 × 7.77 m` (≈ 75 m², `MARKET.rect = (39.5, 12.4, 49.0, 20.0)`) is the minimum. The interior design is open to change; the goal is the most efficient small-market interior.
7. **The old Mercadinho site gets a new residential building** (storeys/type to be decided from this plan).
8. **Only one wide vehicle road remains (`Rua Principal`); every other street/alley should feel narrower and more enclosed.** Stage A reopening approved by the Owner for this purpose.

### Director finding to verify

In `neighborhood_layout_v3.py` the paved widths are already favela-scale (Rua Principal ≈ 3.8 m carriageway, Rua da Volta ≈ 2.4 m, other streets ≈ 1.9 m, becos ≈ 1.4–1.7 m). The "open" feeling most likely comes from **building setbacks**: exposed soil/grass strips between the paving and the facades, plus detached buildings with all four facades exposed (see `owner_reference/owner_aerial_r10_open_layout.webp`). The plan must measure **wall-to-wall** widths, not paving widths, and prefer densification by **attached infill** (puxadinhos, extensions, quintal walls, stairs) that pulls facades to the street line, rather than demolishing approved buildings.

### Task scope — deliverables

All outputs go to `verification/A-STAGEA2-PLAN-01/`. Every number must be measured from actual geometry (R7 `.blend` / R10 scene / layout v3), not estimated by eye; label any estimate as such.

- **D1 — Site survey map (top-down, R10 state):** 1 px = 5 cm orthographic map of the 60 × 60 m core (plus a lean JPEG), showing building footprints, paving by type, exposed soil/grass, stairs, doors/entrances, `EVENTS` E1–E10, `H1`–`H4`, Mercadinho, Plaza, and the Owner's area 1 / area 2 overlaid and matched to the markup. Include: built-cover %, paved %, exposed soil %, and a **wall-to-wall width map** along every street/alley (min/median per street).
- **D2 — Father–son walk route (2 options):** From `H1` door to the campinho with the home→Plaza shortcut closed (identify that shortcut precisely and show it). For each option: path length, time at 1.0 m/s (father with a 3-year-old) and 1.6 m/s, min wall-to-wall width along the route (flag anything < 2.0 m as a third-person camera risk), level changes/stairs, and **6–10 discovery-pocket candidates** within ≤ 3 m of the route (corners, thresholds, windows, under-stair spaces, walls).
- **D3 — Campinho (Owner area 1):** Measured usable rectangle, grade/slope (target ≤ 3%; state the leveling needed if steeper), recommended playable size (Director starting point ≈ 8 × 10 m; justify any change), enclosure on ≥ 3 sides with walls ≥ 1.2 m to contain the ball, entrances, camera clearance (no overhead obstruction below 3.5 m over the playing area), and proposed father/child spawn and entry points for Developer B.
- **D4 — Mercadinho relocation (2–3 options):** Option A = Owner area 2 (Plaza site, expanded as needed); B/C = alternatives that serve the walk route. For each: footprint ≥ 9.7 × 7.77 m, storefront orientation and street it faces, what must be removed or moved, terrain grade/pad, roof laje access, effect on the 39-check route self-test and on `EVENTS` (E2, E3, E6, E7) and `MARKET_STAIR`, relationship to the walk route and campinho.
- **D5 — Efficient Mercadinho interior proposal:** Plan diagram for the chosen footprint: checkout/POS near entry, gondolas, coolers, produce, stock/back storage, the exterior produce stand, and player circulation (aisles ≥ 1.2 m clear for the 0.30 m-radius capsule plus third-person camera). Compare fixture capacity with the current V2 interior.
- **D6 — Replacements:** Massing options for (a) whatever replaces the Plaza if the Mercadinho does not go there, and (b) the new residential building on the old Mercadinho site: storeys (1–3 typical, 4th rare per `docs/ART_DIRECTION.md`), attached/shared walls, laje use, optional ground-floor commerce on Rua Principal.
- **D7 — Densification candidates:** Numbered list + map of attached infill candidates (puxadinho room, upper-floor extension over a beco, quintal wall, external stair, laje bridge). For each: location, type, footprint, storeys, which facade it closes, route/camera impact. Report before/after estimates of built-cover %, exposed soil %, and wall-to-wall widths. Constraints: Rua Principal keeps its width; main walking network keeps ≥ 2.0 m wall-to-wall; narrow 1.2–1.5 m becos allowed only as optional shortcuts or visual depth.
- **D8 — Impact, sequencing & interface:** Which protected inputs each option supersedes (Stage A v3 circulation, Mercadinho V2 placement, `layout_v3`, R7), proposed versioned outputs (`layout_v4`, new Blender/scene versions), implementation batches with acceptance gates, regeneration of the B3 splat and foliage (deterministic scripts exist), and that Stage B4 props follow the final layout. Developer B interface: campinho bounds, spawn/entry points, father NPC path along the walk route, ball containment; **ball physics, father NPC behavior, and scene gameplay belong to Developer B**.
- **Decision table:** One table the Owner can decide from (options per D2/D3/D4/D6, pros/cons, cost, risks, Director-facing recommendation).

### Writable paths

- `verification/A-STAGEA2-PLAN-01/**` only (this README report section, `scripts/`, `data/` JSON, `maps/` and lean captures; keep total < 6 MB). Keep `owner_reference/` unchanged.

### Protected inputs (DO NOT modify)

- Everything outside `verification/A-STAGEA2-PLAN-01/`: all `.blend` files (open read-only, never save), `export/**`, `src/**` including `src/_layout_v3.pkl`, all Unity scenes/assets/settings, `ProjectSettings/**`, `Packages/**`, docs.

### Explicit non-goals

- No geometry, layout, Blender, Unity scene, material, or prop changes; no new `layout_v4` yet (only its specification).
- No gameplay, NPC, ball, or dialogue implementation (Developer B scope).
- No Stage B4 props.

### Acceptance criteria

1. D1–D8 and the decision table exist, with measured numbers and the maps referenced by path.
2. Owner area 1 and area 2 are located on the D1 map and match the markup image; the home→Plaza shortcut is identified exactly.
3. Each Mercadinho option meets the ≥ 9.7 × 7.77 m footprint and shows its route-test/event impact.
4. `src/_layout_v3.pkl` and R7 `.blend` MD5 unchanged; `git status` shows changes only under `verification/A-STAGEA2-PLAN-01/`.
5. Report appended below this brief with the PR/checkpoint fields from `docs/DEVELOPMENT_WORKFLOW.md`, clearly marking measured vs estimated values and unperformed checks.

### Approval requirements

- **STOP** after the plan report and maps. Do **NOT** commit, push, open a PR, merge into `main`, or delete any worktree without explicit Owner approval.
- The Owner chooses options from the decision table; production briefs follow separately.

### Owner references

- `owner_reference/owner_markup_area1_campinho_area2_mercadinho.webp` — Owner Play Mode screenshot in R10: red **1** = campinho, red **2** = Mercadinho candidate (Plaza tree/bench site).
- `owner_reference/owner_aerial_r10_open_layout.webp` — Owner aerial view of R10 illustrating the open, detached layout.


---

# Stage A2 Layout Plan Report (`A-STAGEA2-PLAN-01`)

- **Date:** 2026-12-21
- **Base commit:** `16f4aa9` (`16f4aa9d777e5c2f5b1866a7ff5e19927815d241`, `main` after `A-STAGEB-TERRAIN-01` merge `f1711ac` + planning brief)
- **Worktree / branch:** `C:\Users\erlik\Desktop\archer\Favela-gang-a-stagea2-plan-01` on `env/a-stagea2-plan-01`
- **Read-only reference integrity verified:**
  - `blend/active/favela_neighborhood_composition_v2_integrated_r7_stagea_final.blend` MD5: `64b52aeb30456192d2152666658c2259` (unchanged; opened read-only, never saved)
  - `src/_layout_v3.pkl` MD5: `5d91a5b3f312043d14ba118eaffbad60` (unchanged; read exclusively via `verification/A-STAGEB-TERRAIN-01/scripts/_safe_layout.py`)
  - `owner_reference/` files: untouched

### Measurement vs Estimate Legend

- **Measured:** Directly computed by deterministic Blender 5.3 BVH raycasts, mesh queries, and `neighborhood_layout_v3` geometry via `scripts/survey_r7_site.py` (`data/site_survey.json`, `data/site_rasters.npz`) and `scripts/analyze_stagea2.py` (`data/stagea2_analysis.json`).
- **Model-Based Estimate (`ESTIMATE`):** Computed by inserting proposed Stage A2 prism volumes (Option A Mercadinho, Campinho perimeter walls with 2.0 m gate openings, and 20 ground/wall infill volumes `INF-01..INF-17, INF-19, INF-21, INF-22`) into an in-memory BVH alongside the real R7 mesh, then re-running the exact wall-to-wall raycast and pixel cover counts. Real post-build numbers will be re-verified once `layout_v4` and R8 `.blend` are built.
- **Design Target / Proposal:** Architectural dimensions, massing recommendations, or phased implementation estimates subject to Owner choice from the Decision Table.

---

## D1 — Site Survey Map & Wall-to-Wall Audit (R10 Baseline)

### Visual & Data Deliverables
- **Exact 1 px = 5 cm (`1200 × 1200`) orthographic map:** `verification/A-STAGEA2-PLAN-01/maps/D1_site_survey_5cm.png` (zero border offset: pixel `(px, py)` maps 1:1 to Blender `(px * 0.05, (1199 - py) * 0.05)`)
- **Annotated overview JPEG (with legend, cover ratios, E1–E10, markup camera cone):** `verification/A-STAGEA2-PLAN-01/maps/D1_site_survey_overview.jpg`
- **Wall-to-wall street width heatmap:** `verification/A-STAGEA2-PLAN-01/maps/D1_wall_to_wall_width_map.jpg`
- **Raw data:** `verification/A-STAGEA2-PLAN-01/data/site_survey.json`, `verification/A-STAGEA2-PLAN-01/data/site_rasters.npz`

### 1.1 Measured Surface Cover (60 × 60 m Core = `3,600.0 m²`)

| Surface Category | Measured Area (`m²`) | Measured Share (`%`) | Notes |
| --- | ---: | ---: | --- |
| **Built cover (all buildings)** | `1,256.2` | **`34.90%`** | Detached 1–4F blocks across core |
| **Walls & minor structures** | `17.6` | **`0.49%`** | Retaining walls, low quintal walls, curbs |
| **Paved total** | `883.4` | **`24.54%`** | Breakdown below |
| &emsp;— Asphalt road (`Rua Principal`) | `164.5` | `4.57%` | Only wide vehicle street |
| &emsp;— Concrete sidewalks | `63.4` | `1.76%` | Flanking `Rua Principal` |
| &emsp;— Concrete streets / alleys / lanes | `607.0` | `16.86%` | `S1–S12`, `A1–A4`, Stage 1 alleys |
| &emsp;— Plaza largo (`PLAZA`) | `29.3` | `0.81%` | Centered `B(30.5, 32.2)`; to be removed |
| &emsp;— Exterior stairs | `19.4` | `0.54%` | `S2`, `S4`, `S8`, `MARKET_STAIR`, etc. |
| **Exposed soil / tropical grass** | `1,442.8` | **`40.08%`** | Dominant contributor to open/suburban feel |
| **Total** | **`3,600.0`** | **`100.00%`** | Measured at 5 cm/px (`1,440,000` samples) |

### 1.2 Measured Wall-to-Wall Widths vs Paved Widths (Confirming the Director's Setback Finding)

Horizontal perpendicular raycasts at `z = ground + 1.25 m` (max 12 m each side, excluding terrain, curbs, poles/cables, and `PROP_Plaza_TreeBench`) every 0.5 m along all 15 `layout_v3` streets plus `H1_Alley` and `H1_Plaza_Gap` (`773` total samples):

| ID | Street Name | Length (`m`) | Paved Med (`m`) | W2W Min (`m`) | W2W P10 (`m`) | **W2W Median (`m`)** | W2W P90 (`m`) | **Setback Excess (`m`)** | `% > 5 m` | `% < 2 m` | Min Pinch `B(x, y)` |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `P` | Rua Principal | 61.0 | 3.83 | 5.65 | 7.63 | **12.22** | 16.16 | **+8.51** | 100.0% | 0.0% | `(39.5, 10.0)` |
| `S1` | Rua da Volta | 80.9 | 2.42 | 3.54 | 5.97 | **14.75** | 23.92 | **+12.20** | 92.6% | 0.0% | `(15.1, 22.6)` |
| `A1` | Beco da Casa | 7.3 | 1.62 | 11.44 | 11.49 | **14.75** | 21.83 | **+12.94** | 100.0% | 0.0% | `(17.4, 17.4)` |
| `A2` | Beco do Mercado | 23.2 | 1.61 | 2.68 | 2.87 | **13.41** | 16.22 | **+11.83** | 63.8% | 0.0% | `(38.1, 17.8)` |
| `A3` | Escada Sul 1 | 8.6 | 1.44 | 3.70 | 3.72 | **3.78** | 14.43 | +2.37 | 35.3% | 0.0% | `(27.3, 4.5)` |
| `A4` | Escada Sul 2 | 8.2 | 1.56 | 4.48 | 4.68 | **6.05** | 19.02 | +4.49 | 75.0% | 0.0% | `(48.7, 3.1)` |
| `S2` | Ladeira Oeste | 19.7 | 1.91 | 3.26 | 6.33 | **13.86** | 24.00 | **+11.95** | 94.9% | 0.0% | `(4.8, 41.9)` |
| `S3` | Beco da Caixa | 25.6 | 1.89 | 3.12 | 3.85 | **10.18** | 24.00 | **+8.38** | 78.4% | 0.0% | `(24.0, 52.2)` |
| `S4` | Ladeira Leste | 27.1 | 1.95 | 4.64 | 5.18 | **10.15** | 14.98 | **+8.32** | 92.6% | 0.0% | `(42.9, 40.8)` |
| `S5` | Rua do Alto | 17.2 | 1.93 | 3.45 | 3.75 | **16.66** | 24.00 | **+14.64** | 79.4% | 0.0% | `(48.7, 35.4)` |
| `S6` | Beco do Leste | 7.3 | 1.52 | 13.50 | 13.51 | **23.72** | 24.00 | **+22.06** | 100.0% | 0.0% | `(56.1, 27.5)` |
| `S8` | Viela Norte | 23.1 | 1.58 | 2.89 | 4.68 | **13.50** | 22.31 | **+11.90** | 84.8% | 0.0% | `(10.2, 46.4)` |
| `S10` | Viela do Alto | 20.1 | 1.64 | 2.53 | 2.59 | **11.61** | 16.36 | **+10.05** | 74.4% | 0.0% | `(53.6, 51.7)` |
| `S11` | Beco do Muro | 15.1 | 1.43 | 8.78 | 13.66 | **14.27** | 24.00 | **+12.97** | 100.0% | 0.0% | `(13.9, 24.0)` |
| `S12` | Beco da Lavanderia | 14.4 | 1.39 | 9.60 | 10.01 | **11.63** | 13.02 | **+10.23** | 100.0% | 0.0% | `(9.6, 14.3)` |
| `H1_Alley` | Viela da Casa (Stage 1) | 16.0 | 1.80 | **1.94** | 2.02 | **12.50** | 20.96 | +10.70 | 81.8% | 9.1% | `(23.5, 16.1)` |
| `H1_Plaza_Gap` | Home→Plaza Shortcut | 14.0 | 1.30 | **1.40** | 1.40 | **2.40** | 22.25 | +1.10 | 44.8% | **34.5%** | `(31.5, 19.5)` |

- **Director Hypothesis Confirmed Quantitatively:** Paved street widths are already authentically narrow (`P = 3.83 m`, `S1 = 2.42 m`, secondary lanes `1.89–1.95 m`, becos `1.39–1.64 m`), yet **14 of 15 `layout_v3` streets have measured wall-to-wall medians between `10.15 m` and `23.72 m`** (setback excess `+8.3` to `+22.1 m`), and **40.08% (`1,442.8 m²`) of the core is exposed soil/grass**. Closing setbacks with attached infill (D7) rather than demolishing buildings is therefore the exact right structural lever.

### 1.3 Owner Markup Verification (`owner_reference/owner_markup_area1_campinho_area2_mercadinho.webp`)

A read-only Blender Workbench camera match from `B(41.2, 38.2, 4.95)` looking SW toward `B(28.0, 31.8, 4.6)` matched every visible building in the Owner's Play Mode screenshot 1:1 (extreme left foreground = `S5B_E01`; right foreground turquoise balcony = `CL08_D03`; building directly behind red **1** = `H4_CasaAzul`; shed directly behind red **2** = `H3_CasaRosa`; tall ochre house behind tree = `NEW_W2`):
- **Owner Area 1 (Red `1` — Campinho):** Open sloped dirt/grass pocket immediately **east/southeast of the Plaza**, bounded by `H4_CasaAzul` (`y ≤ 28.85`) on SW, `NEW_E1`/`NEW_E2` (`y ≤ 26.95`) on S, `S5B_E01` (`x ≥ 42.15, y ≥ 33.98`) on NE, `S5B_F02` (`x ≥ 49.23`) on E, and `Rua da Volta` (`S1`) / `CL08_D03` (`y ≥ 37.84`) on N — centered around `B(37..43, 29..34)`.
- **Owner Area 2 (Red `2` — Mercadinho Candidate):** The Plaza tree/bench site (`PLAZA`, `29.3 m²`, centered `B(30.5, 32.2)`) plus the adjoining open dirt strip west of the tree (`x = 21.45..31.15, y = 29.15..36.92`), bounded by `H3_CasaRosa` (`y = 29.12`) on S, `NEW_W2` (`x = 21.30`) on W, and `Rua da Volta` (`S1`) / `CL08_D04` (`y ≥ 38.89`) on N.

---

## D2 — Father–Son Walk Route Options (Shortcut Closed)

### 2.1 Exact Home → Plaza Shortcut Identification & Closure

- **Primary shortcut (`H1_Plaza_Gap`):** Flat `1.40–2.00 m` gap running straight north at **`x = 31.0..32.3, y = 17.5..29.0`** (`z = 2.40–2.42 m`) between `H1_PlayerHome`/`H3_CasaRosa` (west) and `H2_Armarinho`/`H4_CasaAzul` (east). Today it lets the player reach Area 1 in just **`23.0 m`** (`23.0 s` @ 1.0 m/s, `14.3 s` @ 1.6 m/s) while also pinching to **`1.34 m` wall-to-wall** (`< 2.0 m` third-person camera risk on `34.5%` of its length!).
- **Exact safe closure (`INF-01`):** Place an attached 1F masonry puxadinho (`1.50 × 2.80 m`, `h = 3.0 m`) at **`x = 30.37..31.87, y = 26.20..29.00`** linking `H3_CasaRosa` (`x = 30.35`) to `H4_CasaAzul` (`x = 31.90`).
  - **Door safety verified:** `H1`'s east door (`BLD_Residential_001_Door_East`) sits on the **2nd floor** (`z = 5.52..7.58 m`), not ground level. `H4_CasaAzul`'s ground door (`BLD_Residential_004_Steel_Door_Blue`) sits at `B(33.05, 24.69, 2.41)` facing south into the residential yard. Placing `INF-01` at `y = 26.20..29.00` leaves `H4`'s door 100% open (`≥ 1.5 m` north clearance) and converts the lower gap into a quiet dead-end courtyard while 100% blocking the Plaza shortcut.
- **Secondary eastern cut-through (`INF-02`):** At the east end of `H1_Alley` (`x = 36.9..37.7, y = 15.6..16.7`), bare terrain drops smoothly from `z = 2.43 m` to `z = 1.09 m` (`~34°`, well below the `50°` controller limit) directly into `A2` (`Beco do Mercado`). Closing this 0.8 m edge with a `1.8 m` attached quintal/retaining wall (`INF-02`) ensures both walk options cleanly exit **westward** from `H1` along the existing Stage 1 alley (matching `PlayableSelfTestCompV2R1`).

### 2.2 Route Comparison (Measured 3D Geometry + Model-Estimated Post-Densification Widths)

See `verification/A-STAGEA2-PLAN-01/maps/D2_D3_D4_stagea2_options_map.jpg`.

| Route Option | Path Description | 2D / 3D Length (`m`) | Time @ `1.0 m/s` (Father+3yo) | Time @ `1.6 m/s` (Normal Walk) | Elevation Gain / Loss (`m`) | Max Grade (`%` / `°`) | Stairs (`0.5 m` samples) | W2W Before Min / Med (`m`, Measured) | W2W After Min / Med (`m`, ESTIMATE) | `< 2.0 m` Camera Risk Pts After |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| *Baseline Shortcut (TO CLOSE)* | `H1` → `H1_Plaza_Gap` → Area 1 | `23.0 / 23.0` | `23.0 s` | `14.3 s` | `+0.18 / -0.07` | `10.2%` (`5.8°`) | `0` | `1.34 / 10.80` | *(Blocked)* | `17` *(blocked)* |
| **Option 1 (Paved — Grand SE Loop)** | `H1` → `A1` Beco da Casa → `S1` S → **`Rua Principal` E** (past old `M1` house) → `S1` E climb → Campinho SE entry `B(43.6, 28.6)` | **`85.8 / 86.1`** | **`86.1 s`** (~1m 26s) | **`53.8 s`** | `+2.10 / -2.18` (`z: 0.62–2.43`) | `38.3%` (`21.0°`) | `0` | `2.09 / 14.95` | `2.09 / 10.80` | **`0`** |
| *Option 1b (West-Slope Variant)* | `H1` → SelfTest west slope `(21.45, 13.5)` → `Rua Principal` E → `S1` E → Campinho SE | `70.8 / 71.2` | `71.2 s` (~1m 11s) | `44.5 s` | `+1.84 / -1.92` (`z: 0.62–2.43`) | `61.8%` (`31.7°`, steep) | `0` | `2.09 / 15.05` | `2.09 / 12.48` | **`0`** |
| **Option 2 (RECOMMENDED — West-North Hillside Walk)** | `H1` → `A1` Beco da Casa → **`S1` West & North climb** (past `NEW_W1`/`W2`, `S2`, `S3`, and **relocated Mercadinho Opt A storefront**) → Campinho NW entry `B(35.4, 34.4)` | **`50.7 / 51.0`** | **`51.0 s`** (~51s) | **`31.8 s`** | `+1.96 / -1.42` (`z: 1.25–3.21`) | `38.3%` (`21.0°`) | `0` | `2.09 / 13.09` | **`2.09 / 5.69`** | **`0`** |

- **Narrative & Atmosphere Assessment:**
  - **Option 2 (`51.0 m`, ~51 s at toddler-pace 1.0 m/s, `~65–80 s` with 2–3 discovery stops)** keeps the entire walk inside winding, enclosed hillside alleys (`median w2w drops from 13.09 m to 5.69 m` after D7 densification!), stays **0 stairs / max 21.0° slope**, passes **directly in front of the relocated Mercadinho Option A storefront** (`DP2-8`) as a natural story beat, and enters the Campinho cleanly via its NW gate (`B(35.40, 34.37)`).
  - **Option 1 (`86.1 m` paved / `71.2 m` west-slope)** offers a longer grand-tour feel along `Rua Principal` (showcasing the new D6b residential building on the old Mercadinho site and vehicle-road contrast) before climbing the newly enclosed east leg of `Rua da Volta` (`INF-16`/`INF-17`) into the Campinho SE gate (`B(43.60, 28.63)`). If Option 1 is picked, use the **100% paved `A1 → S1` descent (`86.1 m`, max `21.0°`)** rather than the steep `31.7°` west embankment for child-walk believability.

### 2.3 Measured Discovery-Pocket Candidates (`8` per Route, All Verified `≤ 3.0 m` from Route)

#### Route 1 Discovery Pockets (`DP1-1` to `DP1-8`, Blue Pins `1.1–1.8` on Options Map)

| ID | Blender `(X, Y, Z)` | Dist to Route (`m`) | Pocket Type | Host / Landmark | Storytelling / Discoverable Hook (`pt-BR` signage cues) |
| --- | --- | ---: | --- | --- | --- |
| `DP1-1` | `(23.2, 16.7, 2.43)` | `0.33` | Threshold | `H1_PlayerHome` | Home front alley stoop, potted herbs & doorstep slippers beside front door |
| `DP1-2` | `(18.8, 17.8, 1.57)` | `0.65` | Under-bridge / corner | `H1` / `NEW_W1` (`INF-18`) | Shaded corner beneath new Beco da Casa concrete laje bridge |
| `DP1-3` | `(13.8, 14.8, 1.10)` | `0.35` | Alley mouth / window | `S5A_B02` / `S12` | Low ground window & laundry-line mouth of `Beco da Lavanderia` |
| `DP1-4` | `(20.0, 10.6, 0.86)` | `0.66` | Retaining-wall alcove | `E8 Mirante da rua` | Painted wall mural & painted tire planter at foot of west ramp |
| `DP1-5` | `(28.4, 11.4, 1.44)` | `0.79` | Retaining wall / bench | `E5 Rua Principal` | Recessed retaining-wall bench niche below Player Home terrace |
| `DP1-6` | `(42.5, 11.8, 1.01)` | `2.31` | Storefront threshold | Old `M1` → D6b house | New ground-floor barbershop/kiosk stoop (`BARBEARIA DO ZÉ`) on `Rua Principal` |
| `DP1-7` | `(52.8, 13.2, 1.00)` | `2.50` | Kiosk corner | `S5C_A05` | Corner snack kiosk & utility-pole flyer cluster at `S1` east mouth |
| `DP1-8` | `(52.5, 25.4, 1.84)` | `0.35` | Window / balcony | `NEW_E2` / `S5B_F02` | Shaded climb under balcony clotheslines & hanging birdcage |

#### Route 2 Discovery Pockets (`DP2-1` to `DP2-8`, Orange Pins `2.1–2.8` on Options Map)

| ID | Blender `(X, Y, Z)` | Dist to Route (`m`) | Pocket Type | Host / Landmark | Storytelling / Discoverable Hook (`pt-BR` signage cues) |
| --- | --- | ---: | --- | --- | --- |
| `DP2-1` | `(23.2, 16.7, 2.43)` | `0.33` | Threshold | `H1_PlayerHome` | Home front alley stoop & doorstep football pump / flip-flops |
| `DP2-2` | `(18.8, 17.8, 1.57)` | `0.65` | Under-bridge / corner | `H1` / `NEW_W1` (`INF-18`) | Shaded corner alcove beneath Beco da Casa laje bridge |
| `DP2-3` | `(14.9, 18.2, 1.34)` | `0.25` | Corner wall | `E4` / `NEW_W1` | Chalk hopscotch (`AMARELINHA`) & corner meter box at `A1`/`S1` turn |
| `DP2-4` | `(13.4, 24.1, 1.74)` | `1.01` | Alley mouth | `S11 Beco do Muro` | Glimpse down stepped retaining-wall alley with potted ferns |
| `DP2-5` | `(15.8, 29.5, 2.23)` | `1.35` | Window sill | `NEW_W2` west facade | Shuttered ground window with radio music & potted cans |
| `DP2-6` | `(16.2, 34.8, 2.73)` | `1.01` | Stair foot / under-stair | `S2 Ladeira Oeste` foot | Painted stair-riser mural at foot of Ladeira Oeste stepped climb |
| `DP2-7` | `(24.0, 38.6, 3.19)` | `0.60` | Beco mouth / corner | `S3 Beco da Caixa` | Corner community noticeboard & view up water-tank lane |
| `DP2-8` | `(27.5, 37.2, 3.13)` | `0.82` | Storefront produce stand | **Mercadinho Option A** | Relocated Mercadinho exterior produce crates (`HORTIFRUTI FRESCO`) & chalk price board |

---

## D3 — Campinho Proposal (Owner Area 1)

### 3.1 Geometric Fit & Justification for `10.0 × 7.0 m` (`69.9 m²`) vs `~8 × 10 m`

Meter-by-meter mesh clearance profiling across Owner Area 1 (`x = 32..46`, `data/site_rasters.npz`) revealed the exact bounding walls:
- South boundary: `H4_CasaAzul` (`y = 28.85` for `x = 31.9..36.9`), `NEW_E1`/`NEW_E2` (`y = 25.7–26.9` for `x = 40.0..51.5`).
- North boundary: `CL08_D03` (`y = 38.0–38.4` for `x = 33..36`), `S5B_E01` (`y = 36.2 → 34.0` descending SE across `x = 43..46`).
- West boundary (when paired with Mercadinho Option A): Option A east wall ends at `x = 31.15`.

Keeping **0.0% building overlap**, **0.0% stair overlap**, **≥ 1.5 m separation from Mercadinho Option A**, and a **continuous ≥ 2.0–2.2 m `Rua da Volta` (`S1`) third-person camera corridor** along the north/NE edge strictly bounds the usable zero-demolition rectangle inside Area 1:

| Campinho Candidate | Size (`m`) / Area (`m²`) | Center `B(x, y)` / Angle | Bld / Stair Overlap | Natural `Z` Range / `ΔZ` (`m`) | Mean Slope (`%`) | Level Pad `Z` (`m`) | Balanced Cut / Fill (`m³`) | Max Cut / Fill (`m`) | Overhead `< 4.5 m` | Compatibility & Trade-off |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| **C1: Recommended (`Camp_Rec_10x7_m35deg`)** | **`10.0 × 7.0`** (`69.9 m²`) | `(39.5, 31.5)`, `-35°` | **`0.0% / 0.0%`** | `2.17–3.13` / `0.96` | `9.7%` | **`2.63`** | `6.7 / 6.7` | `0.50 / 0.46` | **`0` hits** | **Best fit inside Area 1**: full 10 m shooting length, `≥ 2.12 m` `S1` clearance, 100% compatible with Mercadinho Option A |
| **C2: Axis-Aligned Alt (`Camp_Alt_9p5x7_0deg`)** | `9.5 × 7.0` (`66.5 m²`) | `(37.5, 32.5)`, `0°` | `0.0% / 0.0%` | `2.36–3.08` / `0.72` | `9.9%` | `2.72` | `6.8 / 6.8` | `0.36 / 0.36` | `0` hits | Lowest max retaining wall (`0.36 m`), orthogonal walls, slightly tighter (`66.5 m²`) |
| **C3: Full `8 × 10 m` (`Camp_Full_10x8_if_OptB`)** | `10.0 × 8.0` (`80.0 m²`) | `(35.8, 32.8)`, `0°` | `0.0% / 0.0%` | `2.36–3.13` / `0.77` | `9.8%` | `2.74` | `9.4 / 9.4` | `0.39 / 0.38` | `0` hits | Only achieves `≥ 2.2 m` `S1` if Mercadinho uses **Option B (NW Volta)** (overlaps Option A east side by `2.9%`) |
| **C4: Area 2 Swap (`Camp_Swap_Area2_9p5x7p2`)** | `9.5 × 7.2` (`68.4 m²`) | `(26.2, 32.8)`, `0°` | `0.0% / 0.0%` | `2.36–3.10` / `0.74` | `9.7%` | `2.70` | `7.5 / 7.5` | `0.40 / 0.34` | `0` hits | Paired only with **Mercadinho Option C (East Hub Swap)**; swaps Owner Area 1/2 |

- **Justification for `10.0 × 7.0 m` (`-35°`) vs `~8 × 10 m`:** Preserves the full `10.0 m` lengthwise pass-and-kick axis while reducing width by just `1.0 m` (`7.0 m` vs `8.0 m`) so zero existing buildings are clipped, Mercadinho Option A fits cleanly right beside it on Area 2, and `Rua da Volta` (`S1`) retains `≥ 2.12 m` clear wall-to-wall on its NE flank.
- **Leveling Required (`≤ 3%` Target):** Natural terrain across Area 1 slopes at **`9.7%` mean** (`z = 2.17..3.13 m`, `Δz = 0.96 m`), exceeding the `≤ 3%` football target. Stage A2 terrain authoring will grade a flat concrete/compacted-earth court pad at **`z = 2.63 m` (`0.0%` grade; `~6.7 m³` balanced cut/fill)** with a `0.50 m` cut curb along the uphill NW corner (`z_orig = 3.14 m`) and a `0.46 m` retaining curb along the downhill S corner (`z_orig = 2.16 m`).
- **Camera Overhead Clearance:** Verified **`0` overhead mesh hits below `4.5 m`** across the entire court (`≥ 3.5 m` brief requirement exceeded with `> 1.0 m` safety margin; no overhead cables or overhangs cross the pitch).

### 3.2 Enclosure, Entrances & Developer B Coordinate Interface (Primary Recommended `C1: 10.0 × 7.0 m`)

- **Ball-Containment Enclosure (4 sides enclosed, exceeding `≥ 3` required):**
  1. **SW side (`10.0 m`):** Solid `1.6–2.2 m` concrete/brick retaining & backstop wall tied into `H4_CasaAzul` (`z_top = 10.9 m`), `INF-21` quintal wall (`1.8 m`), and `NEW_E1` — stops hard kicks downhill toward `A2`.
  2. **NE side (`10.0 m`, along `S1` Rua da Volta):** `1.4 m` painted masonry *mureta* + transparent `1.8 m` upper wire-mesh/chain-link net (total `3.2 m` ball stop) so balls cannot escape onto `S1` while preserving street sightlines and avoiding a claustrophobic solid canyon wall.
  3. **NW side (`7.0 m`, facing Mercadinho Opt A / Route 2):** `1.5 m` masonry wall + optional upper wire-mesh, with a **`2.0 m` clear opening** at `B(35.40, 34.37)` (recommended `2.2 m` clear in production for effortless camera entry).
  4. **SE side (`7.0 m`, facing `S1` East / `A2` / Route 1):** `1.6 m` masonry wall with a **`2.0–2.2 m` clear opening** at `B(43.60, 28.63)` (two painted goalposts / *travinhas* can sit at the NW and SE closed wall bays or along the SW/NE midline).

| Interface Point (`Camp_Rec_10x7_m35deg`, flat pad `z = 2.63 m`) | Blender `(X, Y, Z)` | Unity `(-X, Z, -Y)` | Role for Developer B |
| --- | --- | --- | --- |
| Court Corner 0 (West) | `(33.40, 31.50, 2.63)` | `(-33.40, 2.63, -31.50)` | Playable pitch corner |
| Court Corner 1 (South) | `(41.59, 25.77, 2.63)` | `(-41.59, 2.63, -25.77)` | Playable pitch corner |
| Court Corner 2 (East) | `(45.60, 31.50, 2.63)` | `(-45.60, 2.63, -31.50)` | Playable pitch corner |
| Court Corner 3 (North) | `(37.41, 37.23, 2.63)` | `(-37.41, 2.63, -37.23)` | Playable pitch corner |
| **Court Center / Ball Spawn** (`+0.11 m` ball radius) | `(39.50, 31.50, 2.74)` | `(-39.50, 2.74, -31.50)` | Football center spot |
| **NW Gate Entry (Route 2 arrival)** | `(35.40, 34.37, 2.63)` | `(-35.40, 2.63, -34.37)` | Father–son arrival trigger (Option 2) |
| **SE Gate Entry (Route 1 arrival)** | `(43.60, 28.63, 2.63)` | `(-43.60, 2.63, -28.63)` | Father–son arrival trigger (Option 1) |
| **Child Play Spawn / Start Mark** | `(37.50, 32.90, 2.63)` | `(-37.50, 2.63, -32.90)` | NW-half kicking position (faces SE toward father) |
| **Father Play Spawn / Start Mark** | `(41.50, 30.10, 2.63)` | `(-41.50, 2.63, -30.10)` | SE-half passing/keeper position (faces NW toward child) |

---

## D4 — Mercadinho Relocation Options (`≥ 9.70 × 7.77 m`)

### 4.1 Evaluated Relocation Options (All Zero Building / Stair / Road Overlap)

See `verification/A-STAGEA2-PLAN-01/maps/D2_D3_D4_stagea2_options_map.jpg`. Every option preserves the exact minimum shell **`9.70 × 7.77 m` (`75.37 m²`)** with zero shrinkage:

| Criterion | **Option A (RECOMMENDED) — Owner Area 2 (Former Plaza)** | **Option B — NW `Rua da Volta` (`S2`/`S3` Hub)** | **Option C — East `S1`/`A2` Hub (Area 1/2 Swap)** |
| --- | --- | --- | --- |
| **Footprint & Pose** | `9.70 × 7.77 m`, center `B(26.30, 33.04)`, `0°` (`x: 21.45–31.15, y: 29.16–36.92`) | `9.70 × 7.77 m`, center `B(23.00, 34.80)`, `-5°` (`x: 17.83–28.17, y: 30.51–39.09`) | `9.70 × 7.77 m`, center `B(35.50, 33.00)`, `+5°` (`x: 30.33–40.67, y: 28.71–37.29`) |
| **Overlaps (Bld / Stair / Road)** | **`0.0% / 0.0% / 0.0%`** | `0.0% / 0.0% / 0.0%` | `0.0% / 0.0% / 0.0%` |
| **Storefront & Street Faced** | **North (`9.70 m`) onto `S1` Rua da Volta** (`≥ 2.12 m` w2w clear) + optional E corner window toward Campinho | **South-East (`9.70 m`) onto `S1` Rua da Volta** & open eastern Plaza | **East/North (`9.70 m`) onto `S1` / `A2` junction** |
| **Attached Walls** | Rear south wall attaches flush to `H3_CasaRosa` (`y = 29.12`); west flank pairs with `INF-04` | West edge nears `NEW_W2` / `S1`; north nears `CL08_D04` | South wall attaches flush to `H4_CasaAzul` (`y = 28.85`) |
| **Removals / Moves Required** | Remove `PROP_Plaza_TreeBench` & `PLAZA` paving (already approved); pull low `1.77 m` yard wall `CL08_Quintal_D03` 0.7 m north to `y = 39.2`; shift `S1` centerline ~2.2 m north (`y = 38.0`) | Remove `PROP_Plaza_TreeBench` & `PLAZA`; shift **`S3` (`Beco da Caixa`) mouth ~2.5 m east**; realign `S1` south around storefront | Remove `PROP_Plaza_TreeBench` & `PLAZA`; **swaps Owner Area 1 & Area 2** (Campinho moves west to Area 2); shift `S1` ~1.5 m north |
| **Terrain Grade & Pad** | Natural `z = 2.36–3.13 m` (`Δz = 0.77 m`); flat pad `z = 2.72 m` (`8.5 m³` balanced cut/fill; max `0.41 m` cut / `0.36 m` fill) | Natural `z = 2.40–3.20 m` (`Δz = 0.80 m`); flat pad `z = 2.85 m` (`7.0 m³` cut/fill; max `0.35 / 0.45 m`) | Natural `z = 2.36–3.13 m` (`Δz = 0.77 m`); flat pad `z = 2.76 m` (`8.8 m³` cut/fill; max `0.37 / 0.40 m`) |
| **Roof Laje Access (`z = 5.42–5.55 m`)** | Attached `1.4 m` exterior concrete stair **`INF-22`** on west flank (`x = 19.9–21.3, y = 31.4–35.4`) climbing from `S1` (`z = 2.65 m`) to laje (`z = 5.42 m`) | Exterior stair on south/west flank (`x ≈ 16.5..17.8`) from `S1` west bend (`z ≈ 2.7 m`) to laje (`z = 5.55 m`) | Exterior stair on south-east flank (`A2` top, `x ≈ 40.5`) climbing from `z ≈ 2.5 m` to laje (`z = 5.46 m`) |
| **Walk Route & Campinho Relation** | **Directly on Route 2** (`DP2-8`) and **1.5–2.5 m beside Area 1 Campinho** (`10.0 × 7.0 m`) — matches Owner's markup 1:1 | Directly on Route 2; frees eastern Plaza so Area 1 Campinho can expand to **full `10.0 × 8.0 m` (`80 m²`)** OR host a D6a residential house | Serves **BOTH Route 1 and Route 2** as arrival hub before Campinho, but reverses Owner's Area 1 / Area 2 choices |

### 4.2 Quantitative Infeasibility Audit of `Rua Principal` Alternatives (Why Rejected)

An exhaustive 60 × 60 m grid scan (`1 m` × `10°` increments) proved that **no zero-demolition `9.70 × 7.77 m` pad exists anywhere else along `Rua Principal`** without narrowing the road or demolishing existing structures:

| Tested `Rua Principal` Site | Pose `B(cx, cy), deg` | Measured Building Overlap | Measured Stair Overlap | Measured Road / Sidewalk Overlap | Rejection Reason |
| --- | --- | ---: | ---: | ---: | --- |
| West `Rua Principal` (N side) | `(12.5, 12.8), +18°` | `0.8%` | `0.0%` | **`31.8%`** | Violates Owner rule: narrows/blocks `Rua Principal` carriageway |
| West `Rua Principal` (shifted N clear of road) | `(10.0, 15.2), 0°` | **`27.9%`** | `0.0%` | `1.3%` | Requires demolishing approved 3F house `S5A_B02` |
| South `Rua Principal` (at `S5C_A04`) | `(46.8, 4.7), 0°` | **`17.9%`** | `0.0%` | **`15.7%`** | Demolishes `S5C_A04` AND encroaches on `Rua Principal` south lane |
| East `Rua Principal` (at `S5C_A05`) | `(50.8, 15.8), 0°` | **`44.5%`** | **`8.2%`** | `1.3%` | Demolishes `S5C_A05`, clips `NEW_E2`, and destroys `MARKET_STAIR` |

### 4.3 Exact Impact on 39-Check `PlayableSelfTestCompV2R1`, `EVENTS`, and `MARKET_STAIR`

Because **all three relocation options** move `M1_Mercadinho` off `MARKET.rect = (39.5, 12.4, 49.0, 20.0)` and replace `MARKET_STAIR` (`(52.9, 18.2) -> (49.05, 18.2)`):
- **39-check `PlayableSelfTestCompV2R1.cs` impact (identical across Options A, B, C):**
  - **28 of 39 checks remain geometry-valid** (`scene_wiring`, all 10 home/door checks, `retaining_wall_blocks`, `alley_to_west_end`, `slope_down_to_rua_principal`, `walk_speed`, `shift_runs`, 4 WASD direction checks, 6 camera/ground/hover invariants, `hud_text_defined`). Note: `alley_to_west_end` & `slope_down_to_rua_principal` remain valid because `INF-03` leaves a `≥ 2.4 m` west ramp at `x = 21.45`.
  - **11 of 39 checks break and require a versioned `PlayableSelfTestCompV2R2.cs`** (new waypoints for relocated Mercadinho + new laje stair + new father–son walk route + Campinho entry):
    - `route_rua_principal_to_mercadinho`, `route_mercadinho_threshold`, `route_inside_mercadinho`, `route_leave_mercadinho`, `camera_closes_in_indoors_and_recovers_outdoors`, `building_wall_blocks` (old south wall `y = 12.4`), `route_to_roof_stair_foot`, `route_stair_up_to_market_roof`, `route_stair_down_running`, `route_stair_up_running`, `route_stair_down_walking`.
- **`EVENTS` impact (`layout_v3` → `layout_v4`):**
  - `E2` (*Balcão do mercadinho*, was `(41.0, 14.2)`): moves into relocated Mercadinho checkout (`Opt A: ~(23.0, 35.4)`, `Opt B: ~(19.5, 34.5)`, `Opt C: ~(33.0, 34.8)`).
  - `E3` (*Pracinha*, was `(30.5, 32.2)`): retired as Plaza and repurposed as **Campinho** (`B(39.5, 31.5)` under Opt A/B, or `B(26.2, 32.8)` under Opt C).
  - `E6` (*Laje do Mercadinho*, was `(44.0, 17.0)`): moves onto relocated Mercadinho roof laje (`Opt A: ~(26.3, 33.0, z=5.42)`).
  - `E7` (*Beco do Mercado alto*, was `(40.86, 27.39)`): shifts ~2.5 m SE to the Campinho SE approach (`~(43.6, 28.6)`) under Opt A/B (since `(40.86, 27.39)` lies inside `Camp_Rec_10x7_m35deg`).
- **`MARKET_STAIR` impact:** Retired at `(52.9, 18.2) -> (49.05, 18.2)` (the old site becomes D6b residential with its own internal/rear access) and replaced by the relocated exterior laje stair (`INF-22` on Option A's west flank, `14–16` risers, `~0.175 m` rise, `0.275 m` tread, `1.4–1.5 m` wide — keeping the exact `R1` stair ergonomics contract).

---

## D5 — Efficient Mercadinho Interior Proposal

See scaled blueprint: `verification/A-STAGEA2-PLAN-01/maps/D5_mercadinho_interior_plan.png`.

### 5.1 Design Diagnosis of Current V2 Interior (Measured from R7)
Inside the identical `9.70 × 7.77 m` (`75.37 m²`) shell, V2's clear interior measures **`8.84 × 7.06 m` (`62.41 m²`)**. Measuring every V2 fixture revealed three major inefficiencies:
1. A full-width rear stock corridor (`StockCrates` `8.80 × 0.78 m` + `StockShelf` `8.50 × 0.43 m`) consumes **`17.0 m²` (`27.3%` of the entire store)** and creates an unusable **`0.71 m` rear pinch**.
2. Gondola B to East Coolers has an oversized **`2.24 m` empty gap**, while each gondola is only `2.00 m` long (`8.00 lin. m` total shelf faces).
3. The exterior produce stand is tiny (`0.96 × 0.63 m = 0.60 m²`) and there is **no indoor produce/bakery focal zone** near entry.

### 5.2 Proposed Efficient D5 Layout (Same `8.84 × 7.06 m` Clear Interior)
- **Storefront entry:** `4.40 m` clear rolling-shutter opening (`x_local = 1.80..6.20 m`) feeding a `1.60 m` entry decompression zone.
- **Checkout / POS L-counter (`x = 0.00..1.55, y = 0.45..2.55`):** Positioned immediately inside on the left (entry sightline & security control), backed by a `2.10 m` high-value shelf (`cigarettes/beverages`).
- **Two extended double-sided gondolas (`Gondola A` & `Gondola B`, `0.60 × 2.80 m`, `h = 1.45 m`):** Keeps top height below eye level (`1.45 m < 1.65 m` camera pivot) for open interior readability while delivering **`11.20 lin. m` of shelf faces (`+40.0%`)**.
- **East wall 4-door glass beverage/dairy coolers (`3.40 lin. m`, `+56.0%`)** and **front-east indoor produce & bread bin (`2.20 × 0.80 m = 1.76 m²`, `h = 0.90 m`)** right across from checkout.
- **Compact partitioned back stock room (`2.80 × 1.40 m = 3.92 m²` in rear-east corner):** Consolidates all crate pallets + `2.60 m` stock racks behind a curtain/half-door, freeing the rest of the rear wall for **`5.40 m` of customer bulk/household shelving** and **`3.56 m` along the west wall**.
- **Expanded exterior produce stand (`2.40 × 0.70 m = 1.68 m²`, `2.8×` V2):** Sits outside the right storefront pier (`x_local = 6.30..8.70 m`), doubling as Route 2 discovery pocket `DP2-8` with authentic `pt-BR` signage (`MERCADINHO DO MORRO`, `HORTIFRUTI FRESCO`, `PÃO QUENTINHO`, `CAIXA`).
- **Third-Person Camera & Capsule Circulation Verified:** Every public aisle is mathematically **`≥ 1.25 m` clear** (`1.40 m` checkout–Gondola A, `1.50 m` Gondola A–B, `2.49 m` Gondola B–coolers, `1.60 m` entry, `2.21 m` rear cross-aisle, `1.26 m` stock clearance, `1.25 m` produce–coolers), forming a continuous U-loop with zero dead-ends for a `0.30 m`-radius capsule and `HybridCameraV2`.

| Interior Metric (Identical `9.70 × 7.77 m` Shell) | Current V2 (Measured R7) | **Proposed D5 (Measured Plan)** | Delta / Improvement |
| --- | ---: | ---: | --- |
| Clear interior floor area | `62.41 m²` | `62.41 m²` | Identical shell (zero shrinkage) |
| Active customer retail area | `45.4 m²` (`72.7%`) | **`58.5 m²` (`93.7%`)** | **`+13.1 m²` (`+28.8%`)** |
| Back storage area | `17.0 m²` (full rear) | **`3.92 m²`** (corner room) | Reclaims `13.1 m²` for retail |
| Double-sided gondola shelf faces | `8.00 lin. m` | **`11.20 lin. m`** | **`+3.20 lin. m` (`+40.0%`)** |
| Wall + stock shelving run | `11.34 lin. m` | **`13.66 lin. m`** | **`+2.32 lin. m` (`+20.5%`)** |
| Refrigerated beverage/dairy coolers | `2.18 lin. m` | **`3.40 lin. m`** | **`+1.22 lin. m` (`+56.0%`)** |
| Indoor produce / bakery display | `0.00 m²` | **`1.76 m²`** | New low-profile focal zone |
| Exterior produce stand (street) | `0.60 m²` | **`1.68 m²`** | **`2.8×`** larger street presence |
| Minimum clear aisle | `1.40 m` public / **`0.71 m` rear** | **`1.25 m` min (`1.40–2.49 m` loop)** | Eliminates `< 1.2 m` pinch completely |

---

## D6 — Replacement Massing Proposals

All replacement proposals comply with `docs/ART_DIRECTION.md` (`1–3` storeys typical, `4th` storey rare, exposed structural concrete frame + hollow clay brick/painted plaster infill, attached party walls, active rooftop *lajes*).

### 6.1 D6a — Plaza (Area 2) Replacement *(Only if Mercadinho Does NOT Go on Area 2 — i.e., Option B or C)*

- **D6a-1 (Paired with Mercadinho Option B — Attached 2F+Laje Residential Pair):** Two attached narrow townhouses (`~58 m²` total, `x = 28.5..35.0, y = 29.2..36.5`, 2F stucco/brick + shared party wall with `H3_CasaRosa` & `H4_CasaAzul`, rooftop laje with blue water tank & clothesline) pulling the street wall flush to `S1` (`≥ 2.3 m` clear). Completely eliminates the open-square atmosphere.
- **D6a-2 (Paired with Mercadinho Option B — Expanded `8 × 10 m` Campinho):** Shifts the Campinho west (`Camp_Full_10x8_if_OptB`, `x = 30.8..40.8, y = 28.8..36.8`, `80.0 m²`, `0°`) across the eastern half of the Plaza, framed by a `2.0 m` masonry perimeter wall + wire mesh and `INF-04` closing the west gap.
- *(Under Recommended Mercadinho Option A, Area 2 IS occupied by the Mercadinho itself — so no D6a building is needed.)*

### 6.2 D6b — New Residential Building on the Old Mercadinho Site (`x = 39.40..49.10, y = 12.28..20.05`, `75.37 m²`)

Faces south onto **`Rua Principal`** (`z ≈ 1.05 m`) and west onto **`A2` (`Beco do Mercado`)**, backing onto `NEW_E1`/`NEW_E2` (`y = 20.55–20.68`, `0.5 m` rear seam closed into a shared party wall!). Three options for the Owner:

| Option | Massing & Storeys | Shared Walls & Street Line | Rooftop Laje Use | Ground-Floor Commerce on `Rua Principal` | Pros / Cons |
| --- | --- | --- | --- | --- | --- |
| **D6b-1 (RECOMMENDED): Split 2F + 3F Attached Row** | Two distinct facades (`~4.9 m` west 3F + `~4.8 m` east 2F, total `75.4 m²`, `h = 8.4 m / 5.8 m`) | Shared party wall with `NEW_E1`/`NEW_E2` (N) and narrow `0.65 m` seam bridged to `S5C_A05` (E); pulls flush to `Rua Principal` north sidewalk (`y = 12.28`) | 2F east laje = active drying yard / potted plants / parapet; 3F west laje = exposed rebar + water tank | **Yes (optional compact 1F bay, ~18 m²):** rolling-shutter `BARBEARIA` or `OFICINA / CHAVEIRO` on west corner + residential entry door on east | Breaks `9.7 m` width into authentic favela plot rhythm; anchors Route 1 pocket `DP1-6`; respects `1–3F` art-direction rule |
| **D6b-2: Calm Pure Residential 2F + Laje** | Continuous 2F brick/plaster housing row (`75.4 m²`, `h = 5.8 m`, two exterior doors) | Same attached north/east seams; residential stoop & barred windows on `Rua Principal` | Full open usable laje (`z ≈ 6.8 m`) with low brick parapet & blue water tank | **No** (100% residential) | Lowest silhouette (preserves downhill view from `NEW_E1`/`E2` upper windows); less street-level storytelling along `Rua Principal` |
| **D6b-3: High-Density 3F Corner Block + 4F Stair Penthouse** | 3F main volume (`h = 8.5 m`) with small 4F rooftop room/penthouse on NE corner (`~20 m²`, `h = 11.2 m`) | Same attached seams; strong vertical bookend framing `Rua Principal` / `A2` entrance | Split upper terrace + covered tin-roof laje | **Yes:** ground-floor `LANCHONETE / AÇAÍ` corner shutter | Strongest vertical silhouette; uses rare 4th level (`docs/ART_DIRECTION.md` allows rare 4F) — slightly shadows `NEW_E1` south facade |

---

## D7 — Attached Densification Infill Candidates (`INF-01` to `INF-22`)

See `verification/A-STAGEA2-PLAN-01/maps/D7_densification_infill_map.jpg`. All **22 candidates** were verified deterministically in Blender against R7 geometry: **every ground-level infill has `0.0%` existing-building overlap (except `INF-21`'s `3.4%` intentional wall tie-in to `H4`/`NEW_E1`), `0.0%` stair overlap, and `0.0%` `Rua Principal` road/sidewalk overlap**, covering all five brief typologies (*puxadinho room, upper-floor extension over a beco, quintal wall, external stair, laje bridge*).

### 7.1 Numbered Candidate Catalog (`INF-01`–`INF-22`)

| ID | Type | Host Building(s) | Location `B(cx, cy)`, Size (`m`), Angle | Storeys / Height | Footprint (`m²`) | Street / Facade Closed | Route & Camera Impact |
| --- | --- | --- | --- | --- | ---: | --- | --- |
| `INF-01` | **Puxadinho / shortcut closure** | `H3_CasaRosa` + `H4_CasaAzul` | `(31.12, 27.60)`, `1.5×2.8`, `0°` | 1F (`3.0 m`) | `4.2` | Closes `H1_Plaza_Gap` | Required for D2; preserves `H4` S door (`y=24.69`) |
| `INF-02` | **Quintal wall / retaining curb** | `H2_Armarinho` (SE) | `(37.30, 16.00)`, `0.8×1.8`, `0°` | Wall (`1.8 m`) | `1.4` | Closes Stage 1 E drop-off | Prevents bypassing westward exit into `A2` |
| `INF-03` | **Attached corner room** | `NEW_W1` (S embankment) | `(18.00, 14.00)`, `4.2×3.0`, `0°` | 2F (`5.8 m`) | `12.6` | `Rua Principal` N / W slope | Keeps `P` full width & `≥ 2.4 m` SelfTest slope |
| `INF-04` | **Attached gap puxadinho** | `NEW_W2` + `H3_CasaRosa` | `(22.45, 27.30)`, `2.1×3.4`, `0°` | 2F (`5.6 m`) | `7.1` | Detached `2.3 m` side gap | Creates solid favela block behind Mercadinho Opt A |
| `INF-05` | **Quintal wall + yard enclosure** | `H1` + `NEW_W1` | `(21.88, 22.00)`, `1.1×5.6`, `0°` | Wall (`2.0 m`) | `6.2` | `1.25 m` unusable side gap | Removes detached gap between `H1` & `NEW_W1` |
| `INF-06` | **Attached storefront room** | `S5A_B02` (south) | `(9.60, 12.90)`, `5.8×1.9`, `-6°` | 2F (`5.8 m`) | `11.0` | `Rua Principal` N / `S12` | `P` stays `≥ 4.81 m` w2w; `S12` becomes `~1.73–3.0 m` beco |
| `INF-07` | **Attached corner room** | `S5A_B01` (south) | `(3.50, 13.00)`, `5.2×2.4`, `+4°` | 1F (`3.2 m`) | `12.5` | `Rua Principal` N / `S12` | Closes far-west bare embankment; `0%` road touch |
| `INF-08` | **Attached hillside annex** | `S5A_B01` (north) | `(5.00, 28.90)`, `6.2×2.8`, `-10°` | 2F (`6.0 m`) | `17.4` | `S11` Beco do Muro N | Cuts `S11` med w2w `14.3 → 5.4 m`; keeps `≥ 2.68 m` |
| `INF-09` | **Attached hillside room** | `S5A_B02` / `S11` (E) | `(10.60, 29.80)`, `3.2×4.4`, `-14°` | 2F (`6.0 m`) | `14.1` | `S1` West leg / `S11` | Frames Route 2 hillside climb (`S1 ≥ 2.5 m` clear) |
| `INF-10` | **Attached yard/room infill** | `S5B_C03` (south) | `(16.00, 38.60)`, `4.6×3.6`, `-20°` | 2F (`6.0 m`) | `16.6` | `S1`/`S2` NW bare triangle | Frames `DP2-6` stair foot (`S1`/`S2 ≥ 2.5 m`) |
| `INF-11` | **Attached terrace annex** | `S5B_C03` (SE terrace) | `(21.60, 41.80)`, `2.2×5.0`, `+5°` | 2F (`6.0 m`) | `11.0` | `S3` Beco da Caixa W | Pulls W flank forward; `S3` stays `≥ 2.83 m` w2w |
| `INF-12` | **Attached side infill** | `S5B_C03` (east) | `(18.60, 45.20)`, `3.6×5.2`, `-8°` | 2F (`6.0 m`) | `18.7` | `S3` Beco da Caixa W | Cuts `S3` med w2w `10.2 → 4.9 m` (`0%` path touch) |
| `INF-13` | **Attached corner room** | `S5B_C04` (south) | `(15.80, 50.00)`, `4.8×3.0`, `+6°` | 2F (`5.8 m`) | `14.4` | `S3` / `S8` hillside | Closes exposed NW bare slope (`0%` overlap) |
| `INF-14` | **Attached uphill annex** | `S5B_E01` (north) | `(45.90, 42.90)`, `4.4×3.0`, `+8°` | 2F (`6.0 m`) | `13.2` | `S4` Ladeira Leste / `S5` | Closes bare gap below `PLT_B`; `S4 ≥ 3.04 m` |
| `INF-15` | **Attached terrace house** | `S5B_E03` (west) | `(47.00, 47.20)`, `3.2×5.2`, `-6°` | 2F (`5.8 m`) | `16.6` | `S4` Ladeira Leste E | Tightens `S4` med w2w `10.2 → 7.0 m` |
| `INF-16` | **Attached corner extension** | `NEW_E2` (east) | `(52.50, 21.80)`, `2.0×4.6`, `+8°` | 2F (`5.6 m`) | `9.2` | `S1` East leg W | Pulls `NEW_E2` to Route 1 edge (`≥ 2.8 m` w2w) |
| `INF-17` | **Attached east-edge row** | `S1` East border (`x=56.6–59.0`) | `(57.80, 19.00)`, `2.4×9.6`, `0°` | 2F (`6.0 m`) | `23.0` | `S1` East leg E | Converts open cliff edge into enclosed Route 1 lane |
| `INF-18` | **Laje bridge (overhead)** | `H1_PlayerHome` ↔ `NEW_W1` | `(20.80, 17.50)`, `2.4×2.2`, `0°` | Bridge (`z ≥ 3.6 m`) | `5.3` *(overhead)* | Spans `A1` Beco da Casa | `≥ 3.6 m` vertical clearance; frames `DP1-2`/`DP2-2` |
| `INF-19` | **Attached hillside house** | `S5B_C01` (north) | `(2.80, 55.60)`, `4.0×4.4`, `0°` | 2F (`5.8 m`) | `17.6` | `S8` Viela Norte W | Closes NW corner dirt slope; `S8 ≥ 2.72 m` |
| `INF-20` | **Upper-floor 2F overhang** | `H2_Armarinho` / `H4_CasaAzul` | `(37.50, 22.00)`, `1.2×5.8`, `0°` | 2F (`z ≥ 3.5 m`) | `7.0` *(overhead)* | Cantilevers over `A2` | `≥ 3.5 m` vertical clearance; authentic shadowed beco |
| `INF-21` | **Quintal / backstop wall** | `H4_CasaAzul` (E) → `NEW_E1` (NW) | `(38.40, 27.10)`, `4.2×0.55`, `-35°` | Wall (`1.8 m`) | `2.3` | Campinho SW backstop | Flush outside Campinho SW edge; stops footballs |
| `INF-22` | **External concrete stair** | Mercadinho Option A (W flank) | `(20.60, 33.40)`, `1.4×4.0`, `0°` | Stair (`2.8 m` rise) | `5.6` | `S1` W → Opt A roof laje | Replaces `MARKET_STAIR` cleanly; `0%` overlap |

### 7.2 Before (Measured) vs After (`ESTIMATE` — In-Memory BVH Model) Summary

#### Surface Cover Shift (60 × 60 m Core = `3,600 m²`)

| Category | Before (Measured R7) | After (`ESTIMATE` — Opt A + Campinho + 22 INF) | Delta |
| --- | ---: | ---: | ---: |
| **Built cover** | `34.9%` (`1,256.2 m²`) | **`43.2%`** (`1,556.3 m²`) | **`+8.3%`** (`+300.1 m²`) |
| **Paved + Campinho court** | `24.5%` (`883.4 m²`) | **`25.6%`** (`919.8 m²`) | `+1.1%` (`+36.4 m²` net) |
| **Walls / minor structures** | `0.5%` (`17.6 m²`) | **`0.8%`** (`29.6 m²`) | `+0.3%` |
| **Exposed soil / grass** | `40.1%` (`1,442.8 m²`) | **`30.4%`** (`1,094.3 m²`) | **`-9.7%`** (`-348.5 m²`) |

#### Street Wall-to-Wall Narrowing (`ESTIMATE` — In-Memory BVH Raycasts at `z + 1.25 m`)

| Street | Name | Before Min / Med (`m`, Measured) | After Min / Med (`m`, ESTIMATE) | Median Narrowing | `< 2.0 m` Pts After | Compliance Check |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `P` | **Rua Principal** | `5.57 / 12.06` | **`4.81 / 9.20`** | `-2.86 m` | **`0.0%`** | PASS — full road & sidewalk untouched |
| `S1` | **Rua da Volta** (main walk) | `3.54 / 14.72` | **`2.12 / 7.56`** | **`-7.16 m`** | **`0.0%`** | PASS — `≥ 2.0 m` everywhere |
| `A1` | **Beco da Casa** (main walk) | `11.44 / 11.64` | **`3.50 / 3.58`** | **`-8.06 m`** | **`0.0%`** | PASS — cozy enclosed alley |
| `S2` | Ladeira Oeste | `3.28 / 13.82` | **`3.28 / 8.58`** | `-5.24 m` | **`0.0%`** | PASS |
| `S3` | Beco da Caixa | `2.95 / 10.24` | **`2.83 / 4.91`** | **`-5.33 m`** | **`0.0%`** | PASS |
| `S4` | Ladeira Leste | `4.61 / 10.18` | **`3.04 / 7.00`** | `-3.18 m` | **`0.0%`** | PASS |
| `S5` | Rua do Alto | `3.16 / 16.36` | **`3.16 / 14.93`** | `-1.43 m` | **`0.0%`** | PASS |
| `S8` | Viela Norte | `2.72 / 13.39` | **`2.72 / 11.86`** | `-1.53 m` | **`0.0%`** | PASS |
| `S10` | Viela do Alto | `2.52 / 13.30` | **`2.52 / 8.15`** | `-5.15 m` | **`0.0%`** | PASS |
| `S11` | Beco do Muro | `8.78 / 14.28` | **`2.68 / 5.37`** | **`-8.91 m`** | **`0.0%`** | PASS |
| `A2` | Beco do Mercado *(optional beco)* | `2.70 / 13.16` | `1.80 / 4.36` | **`-8.80 m`** | `9.8%` | Optional shortcut beco (`1.80 m`, above `1.2–1.5 m` floor) |
| `S12` | Beco da Lavanderia *(optional beco)* | `9.56 / 11.59` | `1.73 / 2.98` | **`-8.61 m`** | `6.4%` | Optional side beco (`1.73 m`, above `1.2–1.5 m` floor) |

*(Further density gain toward `~48–50%` built cover in a later wave can add peripheral infill along `S5`, `S6`, and `S8` without touching the core walk routes.)*

---

## D8 — Protected-Input Impact, Phased Sequencing & Developer B Interface

### 8.1 Superseded Protected Inputs & Versioned Successors (Frozen Inputs Never Overwritten)

| Protected Input (Preserved Frozen) | Superseded By (Versioned Stage A2 Outputs) | Impact Scope |
| --- | --- | --- |
| `src/neighborhood_layout_v3.py` & `src/_layout_v3.pkl` | `src/neighborhood_layout_v4.py` & `src/_layout_v4.pkl` | Removes `PLAZA`, updates `MARKET`, `MARKET_STAIR`, `S1` curve, `A2` terminus, `EVENTS` (`E2/E3/E6/E7`), adds Campinho pad & `INF` footprints |
| `blend/active/favela_neighborhood_composition_v2_integrated_r7_stagea_final.blend` | `blend/active/favela_neighborhood_composition_v2_integrated_r8_stagea2.blend` | Updated terrain mesh (Campinho pad + Mercadinho pad), removed `PROP_Plaza_TreeBench`, relocated `M1` D5 interior, new D6b residential, attached `INF-01..22` |
| `export/favela_neighborhood_composition_v2_integrated_r7_stagea_final.fbx` | `export/..._r8_stagea2.fbx/.json` | New static environment FBX/JSON pair (Player Home V10.1 `H1` + 3 `DoorLeaf`s preserved unchanged) |
| Stage B3 outputs (`T_B3_TerrainSplatMap.png`, `favela_stageb3_foliage_r1.fbx`) | `T_B3_TerrainSplatMap_r2.png`, `favela_stageb3_foliage_r2.fbx` | **Deterministically regenerated** via existing Stage B3 scripts (`gen_splat.py`, `gen_stageb3_foliage.py`, `precheck_foliage.py`) pointed at `layout_v4` + R8 `.blend` |
| `Assets/Favela/Scenes/FavelaCompositionV2IntegratedR10_TerrainB3.unity` | `Assets/Favela/Scenes/FavelaCompositionV2IntegratedR11_StageA2.unity` | New active playable baseline; R9/R10 remain frozen reference scenes |
| `Assets/Favela/Scripts/PlayableSelfTestCompV2R1.cs` | `Assets/Favela/Scripts/PlayableSelfTestCompV2R2.cs` | Updates 11 Mercadinho/stair checks + adds Father–Son walk route & Campinho traversal checks |

### 8.2 Phased Implementation Sequence & Acceptance Gates

1. **Batch A2-1 — Layout v4, Terrain Pads, Shortcut Closure & Campinho Shell (`A-STAGEA2-LAYOUT-01`):**
   - Author `src/neighborhood_layout_v4.py`, remove `PLAZA` / `PROP_Plaza_TreeBench`, realign `S1`/`A2`, grade flat Campinho pad (`z = 2.63 m`, `≤ 3%` verified) + Mercadinho pad (`z = 2.72 m`), add Campinho 4-sided enclosure walls (`1.4–2.2 m`) with `2.2 m` NW/SE openings, and add `INF-01` & `INF-02`.
   - *Acceptance Gate:* Blender precheck confirms `0%` overlap, Campinho grade `≤ 3%`, `H1_Plaza_Gap` impassable, `H4` door clear `≥ 1.5 m`, Campinho overhead clear `≥ 4.5 m`, `S1` wall-to-wall `≥ 2.0 m`.
2. **Batch A2-2 — Relocated Mercadinho D5 Interior & Old-Site D6b Residential (`A-STAGEA2-MKT-01`):**
   - Build relocated `9.70 × 7.77 m` Mercadinho shell with full D5 efficient interior + `INF-22` west laje stair (`pt-BR` signage); build D6b residential building on old `M1` site (`x = 39.4..49.1, y = 12.28..20.05`).
   - *Acceptance Gate:* All interior public aisles verified `≥ 1.25 m`, `0` capsule/camera traps, new laje stair passes rise/tread contract (`~0.175 / 0.275 m`, width `1.4–1.5 m`).
3. **Batch A2-3 — Attached Densification Infill Wave (`A-STAGEA2-INFILL-01`):**
   - Author approved subset (or full 22-item set) of `INF-03..INF-21` attached rooms, quintal walls, `INF-18` laje bridge (`z ≥ 3.6 m`), and `INF-20` 2F overhang (`z ≥ 3.5 m`) using existing Stage B2 material palette (`M_B2_*`).
   - *Acceptance Gate:* Automated wall-to-wall raycast confirms `Rua Principal` untouched (`min ≥ 4.8 m`), all main walking routes `≥ 2.0 m`, `0` door intrusions (`≥ 0.85 m`), `0` stair overlaps.
4. **Batch A2-4 — Deterministic Stage B3 Splat/Foliage Regen & Unity R11 Assembly (`A-STAGEA2-UNITY-01`):**
   - Re-run deterministic `gen_splat.py`, `gen_stageb3_foliage.py`, and `precheck_foliage.py` against `layout_v4` + R8 `.blend` (automatically excluding the new Campinho pad, relocated Mercadinho, and all `INF-*` footprints from foliage!).
   - Assemble `FavelaCompositionV2IntegratedR11_StageA2.unity` in disposable Unity copy; run `PlayableSelfTestCompV2R2` (incl. full father–son walk route, Mercadinho D5 interior orbit, new laje stair, Campinho orbit probe) + Owner manual Play Mode.
5. **Batch B4 — Stage B4 Street Props & Environmental Storytelling (`A-STAGEB-PROPS-01`, Deferred Until A2 Lock):**
   - Runs **strictly after** R11 Stage A2 layout approval so discovery-pocket props (`DP1/DP2`), Campinho goalposts/paint, electrical clutter, and Mercadinho produce/shelf dressing never have to be placed twice.

### 8.3 Developer B Interface Contract (Ownership Boundary)

- **Developer A supplies (Environment / Geometry / Colliders):**
  - Versioned `r8_stagea2` FBX/JSON + `R11_StageA2` Unity scene with exact walkable surfaces (`≤ 3%` Campinho pad at `z = 2.63 m`, `≤ 21.0°` walk route), solid ball-containment enclosure colliders (`1.4–2.2 m` walls + upper mesh collider), `≥ 3.5 m` overhead camera clearance (`> 4.5 m` measured), and static world anchors (JSON/empty transforms) for:
    1. Campinho corners, center/ball spot, NW/SE gate triggers, and child/father play spawn marks (table in Section 3.2, both Blender and Unity coords).
    2. Walk-route spline waypoints (`H1` door → Campinho) and the 8 active discovery-pocket anchor transforms (`DP2-1..8` or `DP1-1..8`).
    3. Mercadinho D5 interior floor/aisle colliders (`≥ 1.25 m` clear) and exterior produce stand anchor.
- **Developer B owns exclusively (NOT implemented by Developer A):**
  - **Football / ball physics**, kicking/passing mechanics, bounce tuning, and out-of-bounds recovery.
  - **Father NPC** character, animation, pathfinding/spline following along the walk route, pacing/wait-for-child tether radius, and football play AI.
  - **Discovery-item interactions, prompts, dialogue/subtitles, audio cues, and playable scene state machine / gameplay.**

---

## Owner Decision Table

*Owner chooses one option per row; Director-facing recommendations are marked **(Recommended)**.*

| Decision Area | Options | Key Pros | Key Cons | Impl. Cost (Est.) | Key Risks | Director-Facing Recommendation |
| --- | --- | --- | --- | --- | --- | --- |
| **D2: Father–Son Walk Route** *(Shortcut `INF-01` + `INF-02` closed)* | **Opt 2: West-North Hillside Walk (`51.0 m`)** | 100% enclosed hillside favela alleys (`med w2w 5.69 m`), passes relocated Mercadinho Opt A (`DP2-8`), `51 s` @ `1.0 m/s` (`~65–80 s` with stops), `0` stairs, `0` `< 2 m` pinches | Shorter than SE loop; does not visit `Rua Principal` | Low (uses existing `A1` + `S1`) | Tight `S1` north of Opt A (`2.12 m` min) requires trimming `CL08_Quintal_D03` 0.7 m | **Recommend Option 2** (best favela intimacy, pacing & Mercadinho synergy; Option 1 remains open as free exploration!) |
| | **Opt 1: Grand SE Loop (`86.1 m` paved / `71.2 m` slope)** | Longer tour (`86 s` @ `1.0 m/s`); shows `Rua Principal` & new D6b house; `0` `< 2 m` pinches | Longer wide-road segment (`P`); doesn't pass Opt A Mercadinho before Campinho | Low–Med (needs `INF-17` east wall for enclosure) | West-slope variant (`1b`) hits `31.7°` grade (avoid; use `86.1 m` paved route) | Secondary choice (or free-roam return walk!) |
| **D3: Campinho Size & Alignment** *(Owner Area 1)* | **C1: `10.0 × 7.0 m` (`69.9 m²`, `-35°`)** | Full `10 m` length, `0%` overlap, `> 4.5 m` clear, `≥ 2.12 m` `S1`, 100% compatible with Mercadinho Opt A | `1.0 m` narrower than `8 × 10 m`; angled `-35°` (`0.50 m` max cut/fill) | Low–Med (`6.7 m³` cut/fill pad + 4 walls) | SE gate should be `2.2 m` wide so oblique camera entry never clips jamb | **Recommend C1 (`10.0 × 7.0 m, -35°`)** if paired with Mercadinho Opt A |
| | **C2: `9.5 × 7.0 m` (`66.5 m²`, `0°`)** | Axis-aligned orthogonal court; lowest earthwork (`0.36 m` max cut/fill) | `3.4 m²` smaller; `0.5 m` shorter | Low (`6.8 m³` cut/fill) | Slightly tighter diagonal kicking lane | Viable conservative alternative |
| | **C3: `10.0 × 8.0 m` (`80.0 m²`, `0°`)** | Matches full `8 × 10 m` Director target | **Incompatible with Mercadinho Opt A** (requires Opt B on NW Volta) | Med (`9.4 m³` cut/fill + Opt B `S3` move) | Forces Mercadinho off Owner's Area 2 | Recommend only if Owner picks Mercadinho Opt B |
| **D4: Mercadinho Relocation** *(`≥ 9.70 × 7.77 m`)* | **Opt A: Owner Area 2 (Former Plaza)** | Matches Owner markup 1:1; `0%` overlap; attaches cleanly to `H3_CasaRosa`; directly on Route 2 & beside Campinho; replaces Plaza cleanly | Shifts `S1` 2.2 m N & trims `CL08_Quintal_D03` 0.7 m; leaves `7.0 m` width for Area 1 Campinho | Med (reuses shell size + `INF-22` W stair) | `11/39` `SelfTest` checks need `R2` update (same for all options) | **Recommend Option A** (cleanest geometry, zero `S3` disruption, strongest walk-to-campinho flow) |
| | **Opt B: NW `Rua da Volta` (`S2`/`S3` Hub)** | `0%` bld overlap; frees E Plaza for full `8 × 10 m` Campinho (`C3`) OR D6a residential | Must realign `S3` (`Beco da Caixa`) entrance ~2.5 m; leaves E Plaza needing fill | Med–High (`S3` reroute + D6a or C3) | Tighter slope transitions around `S2`/`S3` junction | Best alternative if Owner prioritizes full `8 × 10 m` Campinho over Area 2 placement |
| | **Opt C: East `S1`/`A2` Hub (Area 1/2 Swap)** | Serves BOTH Route 1 and Route 2 right at arrival; `0%` bld overlap | Reverses Owner's Area 1 & Area 2 designations (Campinho moves to Plaza) | Med | Changes Owner's preferred Area 1 spot | Alternative only if Owner prefers swapping Area 1 & Area 2 |
| **D5: Mercadinho Interior** | **Proposed D5 Efficient Layout** | Same `62.4 m²` clear floor: **`+40%` gondolas, `+56%` coolers, `+20.5%` wall shelves, `2.8×` ext. produce**, new indoor produce, `≥ 1.25 m` aisles everywhere | Requires rebuilding interior fixture arrangement (V2 meshes reusable/scalable) | Low–Med | Confirm `HybridCameraV2` indoor orbit in R11 batch test | **Recommend Proposed D5** (strictly superior to V2 on every metric) |
| **D6a: Plaza Replacement** *(Only if Opt B/C)* | **D6a-1: 2F+Laje Residential Pair** / **D6a-2: Expanded `8×10` Campinho** | Eliminates open square if Mercadinho moves elsewhere | N/A if Option A is chosen | Low–Med | Extra building batch if D6a-1 | **N/A under Opt A**; pick **D6a-2** if Opt B chosen |
| **D6b: Old Mercadinho Site** *(`Rua Principal`)* | **D6b-1: Split 2F + 3F Attached Row (opt. 1F shop)** | Authentic narrow-plot rhythm; closes `NEW_E1`/`E2` rear seam; adds `Rua Principal` street life (`DP1-6`); obeys `1–3F` rule | Slightly more facade detailing than a single box | Med | Keep `Rua Principal` sidewalk clear (`y ≥ 12.28`) | **Recommend D6b-1** (most authentic favela street wall on `Rua Principal`) |
| | **D6b-2: Calm 2F Residential** / **D6b-3: 3F + 4F Penthouse** | D6b-2 keeps upper views open; D6b-3 maximizes vertical density | D6b-2 feels uniform; D6b-3 adds rare 4F shadowing `NEW_E1` | Low–Med / Med | 4F density balance | Owner taste preference |
| **D7: Densification Scope** | **Full 22-Item Attached Infill (`INF-01..22`)** | Cuts exposed soil `40.1% → 30.4%`, lifts built cover `34.9% → 43.2%`, narrows `S1/A1/S3/S11` medians by `5–9 m` while keeping all main routes `≥ 2.09 m` & `P` untouched | Largest single modeling batch (can be split into Core Walk `INF-01..10,16..18,20..22` first, Hillside `INF-11..15,19` second) | Med–High (phased) | Verify zero door/camera regression after R8 export | **Recommend Full 22-Item Set** (phased: Core Walk priority first, Hillside second) |

---

## Validation Results, Unperformed Checks & Known Limitations

### Automated Validation Performed (Read-Only)
1. **R7 `.blend` & `layout_v3` Site Survey (`scripts/survey_r7_site.py`):** Exit `0` (`8.0 s`). Sampled `1,440,000` surface cells (`5 cm/px`), `360,000` elevation/slope/building/stair cells (`10 cm/px`), and `773` wall-to-wall raycasts across 17 corridors.
2. **Owner Markup Camera Verification:** Read-only Blender Workbench render confirmed exact 1:1 visual match of `owner_reference/owner_markup_area1_campinho_area2_mercadinho.webp` from `B(41.2, 38.2, 4.95)`.
3. **Refined Stage A2 Geometric Analysis & In-Memory Before/After BVH Model (`scripts/analyze_stagea2.py`):** Exit `0`. Verified:
   - `0.0%` building overlap and `0.0%` stair overlap on all 4 Campinho candidates, all 3 Mercadinho options, and 21/22 densification candidates (`INF-21` has `3.4%` intentional wall tie-in to `H4`/`NEW_E1` corners); `0.0%` `Rua Principal` road/sidewalk overlap across all 22 `INF` items;
   - `0` overhead hits `< 4.5 m` over all 4 Campinho candidates;
   - `0` post-densification `< 2.0 m` wall-to-wall camera pinches along Route 1 (`min 2.09 m`), Route 2 (`min 2.09 m`), `P` (`4.81 m`), `S1` (`2.12 m`), `A1` (`3.50 m`), `S2` (`3.28 m`), `S3` (`2.83 m`), `S4` (`3.04 m`), `S5` (`3.16 m`), `S8` (`2.72 m`), `S10` (`2.52 m`), `S11` (`2.68 m`);
   - All 16 discovery pockets verified `≤ 3.0 m` (`0.25–2.50 m`) from their route polylines;
   - All proposed D5 Mercadinho interior public aisles verified `≥ 1.25 m`.
4. **Visual Map Inspection:** All 6 rendered maps/diagrams (`maps/D1_site_survey_5cm.png`, `D1_site_survey_overview.jpg`, `D1_wall_to_wall_width_map.jpg`, `D2_D3_D4_stagea2_options_map.jpg`, `D5_mercadinho_interior_plan.png`, `D7_densification_infill_map.jpg`) were visually inspected directly for legibility, zero clipping, culture-invariant English formatting, and exact numerical parity with `data/stagea2_analysis.json`.
5. **Protected Input Integrity:** Verified `R7 .blend` MD5 (`64b52aeb30456192d2152666658c2259`) and `src/_layout_v3.pkl` MD5 (`5d91a5b3f312043d14ba118eaffbad60`) unchanged after every run; `owner_reference/` untouched; no production files modified.

### Unperformed Checks
- **Unity batchmode / disposable Unity scene captures:** Not run (all required measurements, orthographic 5 cm/px maps, and markup matching were completed deterministically directly from the authoritative R7 `.blend` + `layout_v3` geometry without needing a Unity copy; Owner R10 aerial/Play Mode screenshots already exist in `owner_reference/`).
- **Live Play Mode traversal timing & camera orbit (`HybridCameraV2`):** Not run (this is a read-only planning task; new Stage A2 geometry does not exist yet — real Play Mode timing, indoor D5 camera orbit, and Campinho ball/camera checks will execute in Batch A2-4 on `FavelaCompositionV2IntegratedR11_StageA2.unity`).
- **Owner manual keyboard-and-mouse Play Mode:** Not performed (planning task only).

### Known Limitations
1. Post-densification built-cover (`43.2%`), exposed-soil (`30.4%`), and street wall-to-wall widths (`S1: 7.56 m`, `A1: 3.58 m`, etc.) are **model-based estimates** derived from prism volumes inserted into an in-memory BVH; actual final figures depend on Owner option selections and final `layout_v4` / R8 `.blend` detailing (e.g., eaves, balconies, stairs, and yard gates).
2. `INF-01..INF-22` check ground footprint overlaps against R7 meshes, stairs, and roads, but individual upper-floor window sightlines of adjacent host houses will need per-facade checking during Batch A2-3 modeling.
3. Under Option A + `Camp_Rec_10x7_m35deg`, `S1` north of the Mercadinho relies on pulling the low `1.77 m` yard wall `CL08_Quintal_D03` 0.7 m north to `y = 39.2` to preserve `≥ 2.12 m` clear wall-to-wall; if `CL08_Quintal_D03` stays unmoved at `y = 38.47`, one ~2 m pinch (`1.98 m`) occurs at `x ≈ 30`.
4. Walk times (`51.0 s` / `86.1 s` at `1.0 m/s`) measure pure continuous travel; actual narrative gameplay duration with child exploration at 2–4 discovery pockets will naturally run longer (`~65–115 s` estimate) and depends on Developer B's father pacing & interaction design.

---

## PR or Session Checkpoint

```text
Task ID: A-STAGEA2-PLAN-01
Developer role: Developer A (implementation agent planning & measuring; Claude as World & Art Director / independent reviewer; Owner decides)
Branch and workspace: env/a-stagea2-plan-01 in C:\Users\erlik\Desktop\archer\Favela-gang-a-stagea2-plan-01 (branched from main @ 16f4aa9d777e5c2f5b1866a7ff5e19927815d241)
Modified files:
  - verification/A-STAGEA2-PLAN-01/README.md (appended D1-D8 report, decision table & checkpoint; brief preserved verbatim at top)
  - verification/A-STAGEA2-PLAN-01/scripts/survey_r7_site.py
  - verification/A-STAGEA2-PLAN-01/scripts/analyze_stagea2.py
  - verification/A-STAGEA2-PLAN-01/scripts/export_base_rasters.py
  - verification/A-STAGEA2-PLAN-01/scripts/render_plan_maps.ps1
  - verification/A-STAGEA2-PLAN-01/data/site_survey.json
  - verification/A-STAGEA2-PLAN-01/data/site_rasters.npz
  - verification/A-STAGEA2-PLAN-01/data/stagea2_analysis.json
Output assets: None (read-only planning and measurement task; zero production assets modified)
Visual evidence paths:
  - verification/A-STAGEA2-PLAN-01/maps/D1_site_survey_5cm.png (exact 1200x1200, 1 px = 5 cm)
  - verification/A-STAGEA2-PLAN-01/maps/D1_site_survey_overview.jpg
  - verification/A-STAGEA2-PLAN-01/maps/D1_wall_to_wall_width_map.jpg
  - verification/A-STAGEA2-PLAN-01/maps/D2_D3_D4_stagea2_options_map.jpg
  - verification/A-STAGEA2-PLAN-01/maps/D5_mercadinho_interior_plan.png
  - verification/A-STAGEA2-PLAN-01/maps/D7_densification_infill_map.jpg
Validation results:
  - Automated Blender 5.3 read-only survey & geometric analysis: PASS (exit 0; 1,440,000 5cm surface cells; 773 w2w raycasts; 0% bld/stair/road overlap on all Campinho/Mercadinho options & ground infills; 0 overhead hits <4.5m on Campinho; 0 post-densification <2.0m camera pinches on Route 1, Route 2, and all main streets; all 16 discovery pockets <=3.0m; all D5 public aisles >=1.25m).
  - Protected input MD5 audit: PASS (R7 .blend = 64b52aeb30456192d2152666658c2259; src/_layout_v3.pkl = 5d91a5b3f312043d14ba118eaffbad60; owner_reference/ untouched).
  - Visual map inspection: PASS (all 6 maps inspected directly).
Unperformed checks:
  - Unity batchmode / disposable scene captures (not needed for read-only geometry survey; R10 Owner references already present).
  - Live Play Mode traversal, camera orbit, and Owner manual keyboard-and-mouse playtest (deferred to Stage A2 production R11 build).
Known limitations:
  - Post-densification cover ratios (43.2% built / 30.4% soil) and street w2w widths are model-based estimates from an in-memory BVH, not final authored meshes.
  - Option A Mercadinho requires trimming/shifting low yard wall CL08_Quintal_D03 0.7 m north to keep S1 >=2.12 m clear.
  - Upper-floor window sightlines of host houses abutting INF-03..INF-20 require facade-level verification during Batch A2-3 modeling.
Approval requirements:
  - STOPPED before commit, push, PR, merge, or worktree deletion.
  - Pending Director independent review and Owner selections from the Decision Table (D2, D3, D4, D5, D6a/b, D7) before opening Stage A2 production briefs.
```
