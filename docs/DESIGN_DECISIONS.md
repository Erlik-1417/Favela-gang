# Favela — Design decisions and creative memory

Transfer from the user/ChatGPT design reviews through 2026-12-01. This is a decision record, not a new implementation brief. `PROJECT_STATUS.md` governs actual state, `ART_DIRECTION.md` governs visual standards. The latest explicit user instruction overrides prior decisions; record changes instead of silently undoing them.

## 1. Game and world identity
- Third-person narrative game following a boy growing up in a Brazilian favela. The broader concept includes childhood-to-adulthood storytelling (originally 0–18 cinematic, 18+ playable); narrative specifics remain to be finalized by the user. **Exception (Owner, 2026-12-21):** the father–son walk to the *campinho* is playable, and the player controls the son, about 3 years old. **Growth stages (Owner, 2026-12-22):** the protagonist grows through stages of about 0, 3, 6, 9, 12, 15, and 18 years; some stages may share one character model. Which stages share a model, and which other childhood scenes are playable, is still open. This packet primarily covers the environment, not a complete narrative or gameplay specification.
- Unity 6000.3.12f1 / URP on Windows PC; Blender 5.3, 1 unit = 1 meter. Stylized realism, readable at normal gameplay distance, not a low-poly toy scene or a photorealism contest.
- Final ambition: 150×150 m; active scope: 60×60 m neighborhood. Earlier 15×15 proof is historical; do not restart it or impose the old 30×30 gate as a prerequisite to current work. Later expansion remains subject to approval.
- Important spaces: player home and enterable modest Mercadinho now. Larger futsal court, school, church, bus stop, repair workshop and landmark are long-term scope; do not cram all into current 60×60. The small *campinho* of the redesign (§8) is a separate, informal play spot, not the futsal court. All in-world text Brazilian Portuguese, fictional branding.

## 2. The approved player home is sacred
- Authoritative `favela_stage1_v10_home.blend` V10.1, 7.40×7.40 m exterior. MD5 `e4e82b802c729d761a9648562bb64483`.
- Ground floor: one open living/dining/American kitchen; NO bedroom. Original right-side stair ascent direction. Pantry occupies the actual under-stair volume; separate bathroom next to it, never under the stair. Pantry and bathroom front service wall aligned (x 6.40–6.52, y 3.82–9.88 in the source home coordinate system).
- Upstairs: three independently accessed rooms, sensible shared corridor. Do not invent extra partitions, reverse stairs, alter exterior, or redesign the house in neighborhood tasks.
- H2–H4 and the Mercadinho are also protected. For the redesign (§8) the Owner allows a new Mercadinho location and interior with a footprint of at least 9.7 × 7.77 m, delivered as a new version. Use actual geometry, not placeholder substitutes. Older Unity scenes looked unchanged because the wrong scene was open; verify the exact active scene and imported FBX when evaluating.
- The home was accidentally reverted on disk once. V10.1 was restored byte-for-byte from a verified backup; v2–v6 historical neighborhood scenes contain the pre-alignment home. Do not use their home geometry. Composition V2 home identity must be rechecked before export despite earlier reports of matching protected meshes.

## 3. Why the old neighborhood versions failed
| Version / experiment | Decision and reason |
|---|---|
| Stage A v1 | Rejected as a grid-like arrangement of boxes. |
| Stage A v2 | Rejected: curved roads and rotated buildings did not remove planned suburban parcel logic. |
| Stage A v3 | **Street/terrain circulation foundation approved**, not residential masses. Dense organic routes, clusters, elevation and alleys were successful; too many tall thin apartment-like blocks. |
| Stage A v4 | Reduced height but retained procedural repetition, tiny plots and nested upper floors. Not approved as architecture. |
| Stage A v5 | Rejected: "pasta" (wedding-cake stacks), "kuş yuvası" and "cüce şehri" (birdhouse/toy dimensions). The issue was architecture, not color or floor statistics. |
| Stage A v6 | Not approved: overcorrection from 76 new masses to 26, with large empty dirt pockets and lingering awkward forms. Latest historical neighborhood file is not the next build source. |
| Archetypes V1 A | Rejected: pleasant detached/suburban house, tiled gable roof. |
| Archetypes V1 B | Conditional: coherent two-storey form, but grey blocks were only context placeholders; never include them as final houses. |
| Archetypes V1 C | Approved as strongest architectural reference: credible incremental construction, older plaster below raw brick addition, laje/terrace, functional stair. |
| Archetypes V1 D | Approved direction with refinement: attached homes, more modest, informal and weathered ("varoş"). |
| Composition test V1 | Approved overall integrated visual direction around the actual protected buildings. |
| Composition test V2 | **Approved architectural benchmark**: 8 new buildings, attached cluster logic, varied roof use and realistic scale; not final materials or game-ready exterior. |

Do not restart the failed v3–v6 residential patch chain. For Stage A, the frozen v3 street layout + approved V10.1 + Composition V2 language + R2 working plan were the combined foundation. **Superseded for new layout work (Owner, 2026-12-22):** the 60 × 60 m layout is being redesigned, see [§8](#8-neighborhood-redesign-2026-12-22). The rejections in this table still apply.

## 4. What the user wants to see
- **Dam, not conventional çatı:** concrete lajes, flat roof terraces, parapets, water tanks, occasional incomplete floors, hatch or stair access. Corrugated sheet is suitable for modest utility additions. Avoid suburban tiled gables as the new residential language; do not alter protected existing assets just to enforce this preference.
- Believable primary volume, aligned structural walls, real human-scale door/window sizes, logical balconies, construction phases and stair access. Partial upper floors allowed only when they are usable and plausible; no concentric shrinking tiers, arbitrary rooftop boxes, skinny towers, giant decorative overhangs or castle-like parapets.
- Dense connected fabric, shared walls, compact alleys, layered elevation, varied widths/depths and irregular rooflines. Avoid both overcrowded miniature housing and sparse village/suburban rows. A lower count is allowed; neither 76 nor 26 nor the current R2 count is a quota. Household footprint guidelines (4.3 m shortest side, 24 m²) are practical checks, not a universal legal or architectural minimum. Smaller shops, annexes and utility spaces are allowed with purpose; narrow attached homes can be acceptable with sufficient depth and useful area.
- Most homes 1–3 storeys; ordinary 4-storey houses rare. Tall landmark is a deliberate exception for later. Do not flatten all homes or make every upper floor smaller than its lower floor.
- "Varoş" means credible modest housing, imperfect material finishes, visible repair and practical self-built additions, not caricature or random trash. Distinct family lives and grounded construction matter more than procedural noise.
- Target exterior: user's seven Leartes Studios screenshots (saved in `docs/references/exterior_target/`). The first is the specific future landmark inspiration. Closely approach their density, layered street atmosphere, material richness and silhouette while maintaining stylized-realistic readability inspired by Life is Strange: True Colors. Create original geometry, textures and layouts, never duplicate proprietary assets.
- Stage B: old plaster, localized exposed brick, faded paint, stains and runoff, masonry repairs, readable window recesses/grilles, doors, shutters, awnings, water tank plumbing, utility conduits, satellite dishes, AC, laundry, plants and sensible household/street props. Vary finishes across the neighborhood; not every wall should be raw red brick. Place details purposefully. Richness is not indiscriminate grime. Use tileable URP PBR textures, trims/decals, selective modeled detail; no per-brick modeling at city scale.
- Reference screenshots are the exterior quality target, not a reason to redo the approved building massing. Composition V2 has preliminary materials and details, not the final look.

## 5. Future hero landmark
The first supplied Leartes reference is especially important to the user. Later design an original tall, irregular multi-level residential/commercial structure, roughly 4–6 levels subject to scale, as a separate hero asset. Show plausible growth phases, connected terraces/balconies, structural support, multiple finishes, rooftop utilities and memorable silhouette. Reserve the uphill northeast beyond current bounds (C7/C11 / relevant v3 connections); keep selected views from plaza and Rua do Alto (both may change in the redesign, §8; choose the viewpoints again with the new layout). Partial visibility is acceptable. Do not force every other home to two storeys or alter current streets to expose it. Do not build this landmark in the current Stage A task unless explicitly requested.

## 6. Stage A completion & Stage B transition (reconciled 2026-12-13)
- Composition V2 reproducible modular package (`src/favela_res/`, extended with `annex.py`, `zfix.py`, and opt-in `unit.py` helpers) was executed across all of Stage A (`R3` Mercadinho V2 → `R4` CL08 → `R5` Batch 5A → `R6` Batch 5B → `R7_StageAFinal` Batch 5C Rev 1) and **APPROVED & CLOSED** (`0e72eda`).
- Street Edge R2 curbs (84 panels across 19 groups) are delivered in `R7_StageAFinal`; smooth paved road/terrain transitions were delivered in Stage B3 (`f1711ac`).
- Plot Plan R2 served as the Stage A layout baseline: all 19 residential homes, approved annexes/wedge closures, `F02` 2F balcony, and kiosks `A04`/`A05` are built; kiosks `A01–A03` were removed per Owner Play Mode review to open the Plaza and west Rua Principal slope.
- **Stage B:** B1 atmosphere/lighting/SSAO/backdrop, B2 shared PBR materials, and B3 smooth roads & foliage are closed; B4 favela storytelling props is deferred. See [docs/STATUS_DEV_A.md](STATUS_DEV_A.md) for current task gates. The Owner reopened the Stage A layout on 2026-12-21 (§8); Stage B4 waits for the new layout.

## 7. Visual review discipline
Ask: Does it look like a home a real family could use? Does this street feel Brazilian and lived-in, not just a generator demonstration? Is a human-scale character believable beside it? Is the composition good from the player's camera, not only overhead? Does it preserve approved assets? Compare actual screenshots at identical angles when useful. Show bad areas, not only flattering cameras. User alone grants final artistic approval. Make focused correction prompts rather than approving every new version or redesigning everything.

## 8. Neighborhood redesign (2026-12-22)
- After Stage B3 Play Mode the Owner found the neighborhood too open for a favela and changed the story to include a father–son walk to a *campinho*. The Owner then chose to redesign the 60×60 m layout rather than only fill gaps, reusing existing building themes and modular parts.
- Desired feel: cramped and enclosed, with `Rua Principal` as the only wide vehicle street.
- Lesson from Stage A: narrow paving did not create enclosure, because facades stood well back from it. Judge a street by wall-to-wall distance against wall height at eye level.
- **Scene-first growth (Owner, 2026-12-23):** story and game design are settled before the neighborhood is modeled. The neighborhood is no longer redesigned all at once. The first production target is only the route the son walks with his father from home to the market area; the rest is unreachable and serves as a convincing backdrop. Later areas follow the story.
- Lesson from the first neighborhood: modeling started before the scenario and gameplay were clear, so the finished layout did not fit the story.
- **One shared neighborhood, produced scene by scene (Owner, 2026-12-23):** a light master map keeps streets, heights, landmarks, and reserved spots consistent, while detail is built only where a scene needs it. Reason: the protagonist grows up in the same place, so returning to a known street at a later age must be the same street. Distant places can be separate sets.
- Scene content lives in [SCENE_PLAN.md](SCENE_PLAN.md); task state in [STATUS_DEV_A.md](STATUS_DEV_A.md).
