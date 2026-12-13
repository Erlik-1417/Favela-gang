# Favela — Developer A Status (World, Environment & Art)

Shared repo baseline and protected assets live in [PROJECT_STATUS.md](PROJECT_STATUS.md#current-state).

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

## Active Roadmap: Stage B (Favela Atmosphere & Visual Transformation)

Authorized by Owner (2026-12-13). All 21 Stage A buildings currently reuse existing untextured `NEW_*` / `BO_*` materials (`0` new materials added during Stage A) and `R7_StageAFinal` has no skybox, no URP SSAO, and hard shadows — making Stage B high-leverage.

| Package | Task ID | Status | Scope & Acceptance Gate |
| --- | --- | --- | --- |
| **Stage B1 — Atmosphere, Lighting, SSAO & Distant Backdrop** | `A-STAGEB-ATMOS-01` | **APPROVED & CLOSED** (`2a8a697`) | Warm Rio 16:00–16:30 golden hour, procedural skybox + haze, `FavelaURP_Renderer_StageB1` (index 1, SSAO active), soft shadows, `FavelaPostFX_StageB1` (ACES), 360° hillside backdrop (19,586 tris, 0 colliders) → [FavelaCompositionV2IntegratedR8_AtmosB1.unity](../unity/FavelaURPTest/Assets/Favela/Scenes/FavelaCompositionV2IntegratedR8_AtmosB1.unity). Record: [verification/A-STAGEB-ATMOS-01/README.md](../verification/A-STAGEB-ATMOS-01/README.md). |
| **Stage B2 — Shared PBR Materials & Weathering** | `A-STAGEB-MAT-01` | **APPROVED & CLOSED** (`7f2e85e`) | `FavelaTriplanarLit.shader` (4 URP 17.3.0 passes, SRP Batcher OK, wall-aligned brick, matte 3-theme weathered plaster, `T_B2_GroundHeightMap.png` rising damp, localized mortar+brick peeling), 64 `M_B2_*` materials, softened backdrop windows → [FavelaCompositionV2IntegratedR9_MatB2.unity](../unity/FavelaURPTest/Assets/Favela/Scenes/FavelaCompositionV2IntegratedR9_MatB2.unity). Record: [verification/A-STAGEB-MAT-01/README.md](../verification/A-STAGEB-MAT-01/README.md). |
| **Stage B3 — Smooth Paved Roads & Tropical Foliage** | `A-STAGEB-TERRAIN-01` | **ACTIVE (Brief approved)** | 1024×1024 analytical road/sidewalk/alley/largo/grass splat map + `FavelaTerrainSplatLit.shader` eliminating jagged terrain edges without modifying terrain colliders, plus stylized Rio tropical hillside foliage (banana palms, ferns/shrubs, weeds, bougainvillea, upgraded Plaza tree canopy; 0 colliders) → `FavelaCompositionV2IntegratedR10_TerrainB3.unity`. Brief: [verification/A-STAGEB-TERRAIN-01/README.md](../verification/A-STAGEB-TERRAIN-01/README.md). |
| **Stage B4 — Favela Storytelling & Life Layer** | `A-STAGEB-PROPS-01` | **QUEUED** | Dense overhead *gato* cables with real attachments, rooftop life (dishes, awnings, AC, chairs), hand-painted `pt-BR` signage/murals, street lamps, potted plants, street clutter, and larger Mercadinho exterior produce stand. |

## Maintenance Notes (Developer A)

- **Deterministic coplanar z-fighting gate:** Live in `src/favela_res/zfix.py` + task prechecks (0 pairs verified through `R7_StageAFinal`).
- **Worktree cleanup:** Stage A retired worktrees cleaned (2026-12-12); `C:\Users\erlik\Desktop\archer\Favela-gang-a-stagea-b3-01` and `Temp\favela-stagea-b3-01` kept by Owner request. Untracked local captures under `verification/A-R1-SURFACE-01/` remain preserved.
