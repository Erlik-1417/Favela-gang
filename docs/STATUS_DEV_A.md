# Favela — Developer A Status (World, Environment & Art)

Shared repo baseline and protected assets live in [PROJECT_STATUS.md](PROJECT_STATUS.md#current-state).

## Now

- **Agent roles (Owner decision 2026-12-22):** Claude in the desktop app directs, designs with the Owner, writes briefs, and reviews. Claude Code in the terminal implements. Codex gives a second review when the Owner asks. See the [Developer A cycle](DEVELOPMENT_WORKFLOW.md#developer-a-review-and-implementation-cycle).
- **Active work:** [Stage A2 neighborhood redesign](#active-roadmap-stage-a2-neighborhood-redesign), scene by scene, starting with [Scene 1](SCENE_PLAN.md#scene-1--walk-with-father). The Owner walked seven grey mockups and approved layout revision 9 (2026-12-24). Next implementation task, **plan approved, brief ready to start**: [`A-SCENE1-MOCKUP-08`](../verification/A-SCENE1-MOCKUP-08/README.md), a small change with a short check list: two iron gates with locked doors, one house door moved away from its corner, a sidewalk without dark gaps, and anti-aliasing in the test copy.
- **Baseline and fallback scene:** `FavelaCompositionV2IntegratedR10_TerrainB3.unity`.
- **Next Owner decision:** after `A-SCENE1-MOCKUP-08` is delivered and reviewed, walk it in Play Mode, then decide whether the mockup stage of Scene 1 is closed. The Owner said nothing about the street width, the concrete, and the father's call in the seventh mockup; the director told the Owner that this counts as accepted. If anti-aliasing stops the flicker of the bars, decide whether to turn it on in the real project too. That setting is off there and is shared with Developer B. The close child camera on the stair and at the door is left for work with Developer B. The dialogue and the first player choice are deferred (Owner, 2026-12-23).

## Completed: Stage A (60 × 60 m Neighborhood Architecture)

All five Stage A objectives are **APPROVED & CLOSED** on `main` (`0e72eda`), producing [FavelaCompositionV2IntegratedR7_StageAFinal.unity](../unity/FavelaURPTest/Assets/Favela/Scenes/FavelaCompositionV2IntegratedR7_StageAFinal.unity) (GUID `39ecf31ad1e25ad4a878322270fdc951`):

| Stage A Objective | Status | Record |
| --- | --- | --- |
| Surface corrections (`C1`, Home front/rear facades) | **APPROVED & CLOSED** | `A-R1-SURFACE-01`, `A-R1-INTEGRATE-01/02` (`6dd1353`) |
| **1. Human Scale & Spatial Validation** | **APPROVED & CLOSED** | [verification/A-SCALE-VAL-01/README.md](../verification/A-SCALE-VAL-01/README.md) (`26fd223`; F1/F5 deferred, F2–F4 resolved in Obj. 2) |
| **2. Mercadinho Interior V2** | **APPROVED & CLOSED** | [verification/A-MKT-INT-01/README.md](../verification/A-MKT-INT-01/README.md) (`6139dac`; Alt A + Rev 1 exterior produce stand & POS) |
| **3. Integrated Environment Baseline (`R3_MktV2`)** | **APPROVED & CLOSED** | [verification/A-BASE-R3-01/README.md](../verification/A-BASE-R3-01/README.md) (`8aa509b`) |
| **4. CL08 Residential Architecture Pilot** | **APPROVED & CLOSED** | [verification/A-CL08-PILOT-01/README.md](../verification/A-CL08-PILOT-01/README.md) (`026b265`; D01–D04 + annexes + wedge closures + D04 yard door) |
| **5. Complete Stage A (60 × 60 m Neighborhood)** | **APPROVED & CLOSED** | `A-STAGEA-PLAN-01` (`2846088`), `A-STAGEA-B1-01` (`1161b57`), `A-STAGEA-B2-01` (`f914ea7`), [A-STAGEA-B3-01](../verification/A-STAGEA-B3-01/README.md) (`0e72eda`; 19 homes + kiosks `A04`/`A05`, 84 Street Edge R2 curbs, `F02` 2F balcony, `A01–A03` removed) |

## Roadmap: Stage B (Favela Atmosphere & Visual Transformation)

Authorized by Owner (2026-12-13). B1–B3 are closed. B1 lighting and B2 materials carry over to the redesign; the B3 splat map and foliage are regenerated for the new layout.

| Package | Task ID | Status | Scope & Acceptance Gate |
| --- | --- | --- | --- |
| **Stage B1 — Atmosphere, Lighting, SSAO & Distant Backdrop** | `A-STAGEB-ATMOS-01` | **APPROVED & CLOSED** (`2a8a697`) | Warm Rio 16:00–16:30 golden hour, procedural skybox + haze, `FavelaURP_Renderer_StageB1` (index 1, SSAO active), soft shadows, `FavelaPostFX_StageB1` (ACES), 360° hillside backdrop (19,586 tris, 0 colliders) → [FavelaCompositionV2IntegratedR8_AtmosB1.unity](../unity/FavelaURPTest/Assets/Favela/Scenes/FavelaCompositionV2IntegratedR8_AtmosB1.unity). Record: [verification/A-STAGEB-ATMOS-01/README.md](../verification/A-STAGEB-ATMOS-01/README.md). |
| **Stage B2 — Shared PBR Materials & Weathering** | `A-STAGEB-MAT-01` | **APPROVED & CLOSED** (`7f2e85e`) | `FavelaTriplanarLit.shader` (4 URP 17.3.0 passes, SRP Batcher OK, wall-aligned brick, matte 3-theme weathered plaster, `T_B2_GroundHeightMap.png` rising damp, localized mortar+brick peeling), 64 `M_B2_*` materials, softened backdrop windows → [FavelaCompositionV2IntegratedR9_MatB2.unity](../unity/FavelaURPTest/Assets/Favela/Scenes/FavelaCompositionV2IntegratedR9_MatB2.unity). Record: [verification/A-STAGEB-MAT-01/README.md](../verification/A-STAGEB-MAT-01/README.md). |
| **Stage B3 — Smooth Paved Roads & Tropical Foliage** | `A-STAGEB-TERRAIN-01` | **APPROVED & CLOSED** (`f1711ac`) | 1024×1024 signed-distance splat map (`T_B3_TerrainSplatMap.png`, linear uncompressed) + `FavelaTerrainSplatLit.shader` (4 URP 17.3.0 passes, SRP Batcher OK) on the 5 ground slots of `TERRAIN_District_Zones` (stair-step edges eliminated, terrain mesh/collider untouched), stylized Rio foliage kit (`23,170` tris, 218 meshes, 0 colliders; bananeiras, mato, samambaias, capim, 5 primaveras, Plaza mangueira) → [FavelaCompositionV2IntegratedR10_TerrainB3.unity](../unity/FavelaURPTest/Assets/Favela/Scenes/FavelaCompositionV2IntegratedR10_TerrainB3.unity) (GUID `f6473ee46f7bbce4faf6d3de5ef13d75`). Owner Play Mode: 0 Console errors, ground foliage accepted; Plaza tree/bench superseded by Stage A2. Record: [verification/A-STAGEB-TERRAIN-01/README.md](../verification/A-STAGEB-TERRAIN-01/README.md). |
| **Stage B4 — Favela Storytelling & Life Layer** | `A-STAGEB-PROPS-01` | **DEFERRED** (until the Stage A2 layout is final) | Dense overhead *gato* cables with real attachments, rooftop life (dishes, awnings, AC, chairs), hand-painted `pt-BR` signage/murals, street lamps, potted plants, street clutter, and larger Mercadinho exterior produce stand. |

## Active Roadmap: Stage A2 (Neighborhood Redesign)

Reopened by Owner (2026-12-21) after Stage B3 Play Mode, then widened to a layout redesign (2026-12-22) and narrowed to scene-by-scene production (2026-12-23).

**Why:** the streets are narrow but the houses stand far back from them. Along the planned walk the median wall-to-wall distance is about 13 m, and the full infill plan would still leave about 5.7 m. Infill alone does not reach the cramped favela feel the Owner wants.

**Owner decisions that still apply**

- Story and game design come first. Only the Scene 1 route is made playable now; the rest is unreachable backdrop. Scene facts and open questions live in [SCENE_PLAN.md](SCENE_PLAN.md).
- One shared neighborhood with a light master map; detail is produced only per scene, at [three build levels](SCENE_PLAN.md#how-scenes-share-the-neighborhood).
- The football lot sits directly beside the relocated market, and the ball must be able to hit the market.
- The walk winds through the neighborhood; the short Home→Plaza alley is closed. The Plaza tree and bench are removed.
- Only `Rua Principal` stays wide for vehicles. Everywhere else gets narrower.
- The Mercadinho moves and keeps a footprint of at least 9.7 × 7.77 m. Its interior may be redesigned.
- Reuse the existing building themes and modular parts.
- The view plan, the three-layer hillside, short stairs, and a market opening that faces the lot are approved (2026-12-23). Details are in [SCENE_PLAN.md](SCENE_PLAN.md#scene-1--walk-with-father).
- Ball physics, the father NPC, and scene gameplay belong to Developer B.

**Open (director proposals, not yet confirmed by the Owner)**

- Keep `Rua Principal` and the home block (H1–H4) fixed, and reuse existing houses as backdrop where the route sees them.
- Aim for about 2.5–3.5 m wall-to-wall on the walk.
- Player scale: the walk is played as the son, about 3 years old, while the shared contract covers only a 1.80 m adult. The same streets must also work for the later age stages up to 18. Agree on height, speed, and camera per playable stage with Developer B before fixing street widths.
- Place houses by hand at real human scale. See [why earlier versions failed](DESIGN_DECISIONS.md#3-why-the-old-neighborhood-versions-failed).

| Step | Task ID | Status | Scope & Acceptance Gate |
| --- | --- | --- | --- |
| **Infill plan and site survey** | `A-STAGEA2-PLAN-01` | **DELIVERED & REVIEWED; infill approach superseded** | Survey rasters, width measurements, Mercadinho interior plan, and campinho sizing stay useful as inputs. Delivery is committed and pushed on branch `env/a-stagea2-plan-01` (`8120a2c`), not merged. Keep the worktree: the Scene 1 plan scripts read it. [Brief](../verification/A-STAGEA2-PLAN-01/README.md). |
| **1. Scene 1 design** | — | **VIEW PLAN APPROVED** (2026-12-23) | Scope is the route, the market, and the lot. Dialogue and the first choice are deferred. |
| **2. Scene 1 route options** | [`A-SCENE1-ROUTES-01`](../verification/A-SCENE1-ROUTES-01/README.md) | **APPROVED** (2026-12-23; option A, now revision 9) | Light master map and flat route plans, seen from above. No eye-level renders. |
| **3a. Grey mockup, revision 2** | [`A-SCENE1-MOCKUP-01`](../verification/A-SCENE1-MOCKUP-01/README.md) | **DELIVERED, REVIEWED & WALKED** (2026-12-23); layout replaced by revision 3 | Owner: good general mood, weak favela feeling, empty ground across from the lot, gaps beside the closures. Report and scripts are committed and pushed on branch `env/a-scene1-mockup-01` (`51dcb9e`), not merged; keep the worktree, `A-SCENE1-MOCKUP-02` reuses the scripts. |
| **3b. Grey mockup, revision 3** | [`A-SCENE1-MOCKUP-02`](../verification/A-SCENE1-MOCKUP-02/README.md) | **DELIVERED, REVIEWED & WALKED** (2026-12-23) | Owner: the tight lanes and closures work; the lot surroundings look like a one-storey estate, the lot is too large, and it must be bare earth. Layout replaced by revision 4. Report and scripts are committed and pushed on branch `env/a-scene1-mockup-02` (`3d0b2a0`), not merged; keep the worktree, `A-SCENE1-MOCKUP-03` reuses the scripts. |
| **3c. Grey mockup, revision 4** | [`A-SCENE1-MOCKUP-03`](../verification/A-SCENE1-MOCKUP-03/README.md) | **DELIVERED, REVIEWED & WALKED** (2026-12-24); layout replaced by revision 5 | Taller houses and a smaller bare-earth lot, open ground the player can walk, and real closures instead of the invisible wall. The lanes stay the same. Owner: likes it overall, but the large gate beside the home is wrong and everything closed feels like a box. Report and scripts are committed and pushed on `env/a-scene1-mockup-03` (`3b4d54d`), not merged; keep the worktree, `A-SCENE1-MOCKUP-04` reuses the scripts. |
| **3d. Grey mockup, revision 5** | [`A-SCENE1-MOCKUP-04`](../verification/A-SCENE1-MOCKUP-04/README.md) | **DELIVERED, REVIEWED & WALKED** (2026-12-24); layout replaced by revision 6 | Roadworks instead of the gate, a finished-street state with the short cut, and three open places with an on-screen call from the father. Review: conditional approve; the Unity Play Mode tests were read, not rerun. Owner: happy with the upper street; the main street must not have a bulge, and the yard wall near the market must not leave a gap. The delivery is **not committed yet**: it is only in the worktree `Favela-gang-a-scene1-mockup-04`. Keep it, `A-SCENE1-MOCKUP-05` reuses the scripts. |
| **3e. Grey mockup, revision 6** | [`A-SCENE1-MOCKUP-05`](../verification/A-SCENE1-MOCKUP-05/README.md) | **DELIVERED, REVIEWED & WALKED** (2026-12-24); layout replaced by revision 7 | Flat main street, patchwork home terrace with a stair, tape and an orange sign at the lot side of the roadworks, and a joined wall beside the market. Review: approve; the Unity Play Mode tests were read, not rerun. Owner: likes it; wants worn sidewalks on a wider two-way main street, and the child turned back sooner on the main street and east of the lot. The delivery is **not committed yet**: it is only in the worktree `Favela-gang-a-scene1-mockup-05`. Keep it, `A-SCENE1-MOCKUP-06` reuses the scripts. |
| **3f. Grey mockup, revision 7** | [`A-SCENE1-MOCKUP-06`](../verification/A-SCENE1-MOCKUP-06/README.md) | **DELIVERED, REVIEWED & WALKED** (2026-12-24); main street replaced by revision 8 | Two-way road of 5.5 m with worn, uneven sidewalks, the houses across moved back by 1.1 to 2.8 m, and nearer turn lines. Review: approve; the Unity Play Mode tests were read, not rerun. Owner: the home sidewalk should be 40 % narrower and the road smaller in proportion, and the slabs look like broken marble; nothing else is wrong. The delivery is **not committed yet**: it is only in the worktree `Favela-gang-a-scene1-mockup-06`. Keep it, `A-SCENE1-MOCKUP-07` reuses the scripts. |
| **3g. Grey mockup, revision 8** | [`A-SCENE1-MOCKUP-07`](../verification/A-SCENE1-MOCKUP-07/README.md) | **DELIVERED, REVIEWED & WALKED** (2026-12-24); five details changed in revision 9 | One-car road of 3.3 m, home sidewalk of 0.72 m, rough poured concrete instead of slabs, and the houses across nearer to the street. Review: approve; the Unity Play Mode tests were read, not rerun. Owner: move one house door away from its corner, put iron gates with doors in two places, and railings flicker when the camera moves. The delivery is **not committed yet**: it is only in the worktree `Favela-gang-a-scene1-mockup-07`. Keep it, `A-SCENE1-MOCKUP-08` reuses the scripts. |
| **3h. Grey mockup, revision 9** | [`A-SCENE1-MOCKUP-08`](../verification/A-SCENE1-MOCKUP-08/README.md) | **PLAN APPROVED; BRIEF READY TO START** (2026-12-24) | Iron gates with locked doors at the start of the lane and at the climbing stair, the door of `S1_E3` 3 m from the corner, a sidewalk without dark gaps, a lighter road, and anti-aliasing in the test copy. |
| **4. Scene 1 production** | TBD | **PENDING mockup approval** | New versioned layout, sources, and scene for the route and its visible backdrop; regenerate splat and foliage there; then the Stage B4 layer for the route. |
| **5. Next scene** | TBD | **PENDING** | Repeat from step 1 with the next scene sheet. |

## Maintenance Notes (Developer A)

- **Deterministic coplanar z-fighting gate:** Live in `src/favela_res/zfix.py` + task prechecks (0 pairs verified through `R7_StageAFinal`).
- **Worktree cleanup:** Stage A retired worktrees cleaned (2026-12-12); `C:\Users\erlik\Desktop\archer\Favela-gang-a-stagea-b3-01` and `Temp\favela-stagea-b3-01` kept by Owner request. The Stage B worktrees (`a-stageb-atmos-01`, `a-stageb-mat-01`, `a-stageb-terrain-01`) are fully merged but still on disk with a few local changes; removing them needs Owner approval. Keep `a-stagea2-plan-01`: its delivery is on its own branch, not merged, and scripts read the worktree. Untracked local captures under `verification/A-R1-SURFACE-01/` remain preserved.
