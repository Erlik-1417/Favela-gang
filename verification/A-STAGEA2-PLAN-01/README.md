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
