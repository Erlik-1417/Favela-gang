# Favela Game — Art Direction v2
Status: user-selected style direction 2026-11-15; residential language and exterior target APPROVED 2026-11-19 (sections below).

## Approved residential language (Composition V2, 2026-11-19)
Foundation file: `favela_neighborhood_composition_test_v2.blend`. Its generator rules are in `docs/STAGE_A_EXPANSION_PLAN.md` §1.
- **Do:**
  - Modest, dense, self-built houses of 1–3 storeys at human scale; a 4th storey is rare.
  - Attached clusters with shared walls and varied widths, heights and finishes.
  - Flat concrete lajes with parapets, roof terraces, partly unfinished upper floors, starter bars, and exposed frames with brick infill.
  - Visible construction phases: older plaster over masonry, newer raw brick, faded paint.
  - Functional roof structures only: stair rooms, hatches, laundry, water tanks, corrugated sheet on small additions.
- **Never:**
  - Miniature or birdhouse houses, or skinny towers.
  - Wedding-cake stacks of shrinking floors.
  - Repetitive apartment blocks or uniform rows.
  - Detached suburban houses, or pitched tile roofs as the dominant roof.
  - Random protrusions without a purpose.
  - Clean, wealthy-looking facades.
  - Variety that breaks construction logic.

## Exterior visual target (approved 2026-11-19)
The user's screenshots of the *South American Slums – Favela* environment (Leartes Studios, Unity Asset Store 370572) set the **target atmosphere, density and surface richness**. They are reference only: all geometry, textures, layouts and compositions stay original, and nothing from that pack is reproduced. The presentation stays polished stylized realism (readability in the spirit of *Life is Strange: True Colors*), not photorealism, judged from third-person gameplay distances.
Qualities to reach in Stage B:
- **Silhouettes:** layered vertical silhouettes from incremental additions.
- **Surfaces:** rough plaster over old masonry, exposed brick, faded paint, cracks, stains, repairs.
- **Overlapping elements:** balconies, external stairs and terraces.
- **Overhead infrastructure:** dense wiring with real attachment points, satellite dishes, antennas, AC units, water tanks and plumbing.
- **Improvised cover:** awnings, tarps and corrugated extensions.
- **Street level:** modest shopfronts, steel grilles, shutters and simple doors.
- **Signs of life:** laundry, household storage, utility pipes, plants growing from walls and roofs, accumulated street clutter.
- **Ground and elevation:** concrete stairs, retaining walls, drains and changing elevations.
- **Overall feel:** aged, inhabited, economically modest, organic.

## Future landmark — hero building (150 × 150 m milestone)
This is an original tall, irregular residential and commercial building inspired by the scale and construction history of the first reference screenshot. It is not built in Stage A. Its reserved zone is in `STAGE_A_EXPANSION_PLAN.md` §10.
- **Size:** 4–6 levels in believable proportions for the map scale.
- **Silhouette:** irregular, from several real construction phases, with different finishes per level. Each part is designed as built, reinforced and extended over time, never a stack of shrinking boxes.
- **Connections:** balconies, terraces and roof utility structures linked together.
- **Details:** railings, awnings, satellite dishes, tanks and cables.
- **Street level:** small commercial use.
- **Visibility:** memorable and visible from several streets, with clear structural coherence.

## Creative north star
**Stylized realism:** a grounded, lived-in Brazilian favela seen through the accessible, art-directed visual language of a narrative game. Broad aesthetic reference: *Life is Strange: True Colors*. Architectural reference: the supplied Leartes favela screenshot. Do not copy assets, layouts, signage or proprietary textures.

## Look and feel
- Authentic proportions: concrete, exposed brick, plaster, rooftop tanks, wiring, balconies, stairs, irregular additions and tight alleys.
- Simplified, intentionally modeled shapes. Use bevels and silhouette-breaking geometry where visible; avoid excessive microgeometry.
- Limited, cohesive palette: sun-faded turquoise, dusty warm ochre, muted coral, aged off-white, brick terracotta and neutral concrete. Avoid candy saturation.
- Materials: stylized URP-compatible PBR with controlled roughness and normal detail; tileable brick/plaster/concrete plus selective decals. Wear is localized around corners, runoff paths, doors and ground contact, not uniform random noise.
- Lighting: warm late-afternoon daylight, soft but readable shadows, moderate ambient fill, restrained bloom and atmospheric haze. The scene must also read in neutral daylight.
- Windows: proper frame and depth, dark interiors or low-cost interior cards when non-enterable. Real geometry for enterable interiors.
- Props: storytelling first. Clotheslines, water tanks, crates, plants and signage placed deliberately, never to fill empty space.
- All visible signage: Brazilian Portuguese, fictional brands.

## Detail allocation
A — Hero: player home, key NPC spaces, market or workshop needed for current story. Highest detail.
B — Traversable: main alley, stairs, adjacent facades. Moderate detail.
C — Background: inaccessible buildings and skyline. Modular facade shells and low-cost props.
Do not give every building A-level treatment.

## Milestones and gates (reconciled 2026-12-22)
1. **Stage A — 60 × 60 m Neighborhood Architecture (COMPLETE & APPROVED):** Player home V10.1, Mercadinho V2, H2–H4, 8 Composition V2 units, 19 new residential homes, kiosks A04/A05, and Street Edge R2 curbs integrated and playable in `FavelaCompositionV2IntegratedR7_StageAFinal.unity`. The layout was reopened as Stage A2 (item 3). (Earlier 15×15 m proof is historical; the old 30×30 m gate was superseded per `DESIGN_DECISIONS.md` §1.)
2. **Stage B — Visual & Atmospheric Transformation (B1–B3 CLOSED, B4 DEFERRED until the new layout is final):** B1 warm Rio late-afternoon lighting, URP SSAO, skybox/haze and 360° distant hillside/favela backdrop; B2 shared PBR materials & weathering; B3 smooth road edges & tropical foliage; B4 overhead cables, rooftop life, `pt-BR` signage and street props.
3. **Stage A2 — Neighborhood Redesign (ACTIVE, design phase):** a denser, more enclosed neighborhood that reuses the approved building language and Stage B look, built scene by scene from the first playable route. See `DESIGN_DECISIONS.md` §8 and `STATUS_DEV_A.md`.
4. **150 × 150 m World Expansion (NOT YET AUTHORIZED):** Long-term optional world scale (football court, school, church, workshop, bus stop, uphill hero landmark) only after Stage B and performance feasibility are approved.

## Visual acceptance checklist
- At street-level distance, the building reads immediately as believable Brazilian favela architecture.
- Scene reads as a designed game environment, not a photoreal render or untextured blockout.
- Brick scale and UVs are correct; materials have variation without visual noise.
- Silhouettes, doors, windows, stairs and roofline are readable.
- Lighting supports gameplay and clear character silhouettes.
- Two actual renders exist, with source .blend and generation scripts saved.
- A minimal Unity URP import test validates scale, axes, material appearance and navigation before large expansion.

## Production anti-goals
No photorealism chase. No individually modeled brick walls at scale. No premature 80-house generation. No interior for every home. No giant single-mesh export. No claiming Blender procedural shaders will survive FBX unchanged. No claiming visual quality is validated solely because scripts exit successfully.

## Decision rule
When quality and production cost conflict, favor gameplay readability, coherent art direction and finishability. Ask the user for approval before major scope expansion.
