# A-SCENE1-HOUSES-01 — Scene 1, thirteen houses with a shape of their own

## Implementation Brief (look approved by the Owner, 2026-12-29)

- **Task ID:** `A-SCENE1-HOUSES-01`
- **Developer role:** Developer A. Terminal Claude Code implements, the Claude desktop session directs and reviews, and the Owner judges in Play Mode.
- **Branch and workspace:** new worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-houses-01` on new branch `env/a-scene1-houses-01`, from the `main` commit named in the kickoff prompt.
- **Unity copy:** new, `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-houses-01\FavelaURPTest`
- **Relevant skills:** `favela-environment-build`, then `favela-unity-pipeline`

**Goal.** The houses of `A-SCENE1-LOT-01` look copied from one another: 28 windows of one type, 9 of 10 doors the same size, 6 of 10 roofs a bare slab. Rebuild the ten houses around the lot and the three most repetitive lane houses so that each has its own shape and story.

### Owner decisions

1. All 13 houses are approved as drawn. They must not look like copies of one another or of any asset pack.
2. Footprints, walking route, market, goal, and closures stay.
3. There is exactly one market. The roller shutter of `S1_F23` is closed for good and carries no sign or goods.
4. No people, motorbikes, or graffiti yet.

| Approved picture | Shows |
| --- | --- |
| [north](reference/approved_north.jpg), [east](reference/approved_east.jpg), [south](reference/approved_south.jpg), [arrive](reference/approved_arrive.jpg) | The lot from child height |
| [back](reference/approved_back.jpg), [far](reference/approved_far.jpg), [a4](reference/approved_a4.jpg) | `S1_F4` to `S1_F7`, `S1_G1`, `S1_A4` up close |
| [over_n](reference/approved_over_n.jpg), [over](reference/approved_over.jpg) | Roofs |
| [c1](reference/approved_c1.jpg), [turn](reference/approved_turn.jpg), [turn2](reference/approved_turn2.jpg), [c4](reference/approved_c4.jpg) | `S1_C1`, `S1_C2` (twice), `S1_C4` |

These are Blender drawings; the light in the game is darker and warmer. Match shapes, colors, wear, and composition. **Two things in them are wrong:**

- The street doors of `S1_C1`, `S1_C2`, and `S1_C4` are drawn 4 to 9 cm too low. The data file has the heights of `A-SCENE1-LANE-05`; `S1_C2` keeps its concrete step.
- "NÃO ESTACIONE" is drawn with a Windows font. Use your own outlines with `sign_letters.py`.

### Data

- [data/houses_layout.json](data/houses_layout.json): walls, bands, 68 openings (47 windows, 20 doors, 1 open veranda), parts that stand out, 20 views. `fields` explains the keys.
- [look_houses/](../A-SCENE1-ROUTES-01/scripts/look_houses/) drew the pictures. `house_parts.py` holds one function per house with roofs, stairs, and add-ons; `house_kit.py` the window, door, and grille types; `house_mats.py` and `HCOL` in `look_houses.py` the new colors. **Where this brief is silent, the scripts are the reference.** Do not ship their meshes: the boxes overlap and touch.

**Frame:** Blender metres, +X east, +Y north and uphill, +Z up. Unity position = `(-X, Z, -Y)`. If data and brief disagree, stop and report it.

### Starting point

`A-SCENE1-LOT-01` is in `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-lot-01`. If the kickoff prompt does not say that it is on `main`, it is not committed: read its report, then copy its untracked files to the same paths **with their `.meta` files**, without captures, reports, hash lists, and `.blend1` files. Copy its `scripts/` to this task's `scripts/` and adapt them there. All older worktrees and Unity copies are read-only. The Owner may have the `a-scene1-lot-01` copy open in Unity: do not close it, and do not copy its `Library/`.

### Task scope

**1. Window, door, and roof types** as optional additions to `polyhouse.py` and `scene1_parts.py`. The unchanged houses must come out exactly as before. Real openings with depth, no interiors, no door opens.

**2. Ten houses around the lot.** They replace the old parts of the same name.

| House | Story and shape |
| --- | --- |
| `S1_F1` | Always building: two lived-in floors, a half-built third one open to the sky, basket grille, ochre shutters |
| `S1_F23` west | Flowers: balcony of breeze blocks with pots, wide glass door, roof terrace under a fibre-cement sheet |
| `S1_F23` east | The closed workshop: grey roller shutter, narrow door, one wide louvred window, air conditioner, stairhead with tank |
| `S1_F4` | The first shelter: low, brick, boards under the roof, long sheet awning, half door, tyres on the sheets |
| `S1_F5` | Grandmother's house: clay tiles, green shutters, flower box, red double door, bench |
| `S1_F6` | Above everybody: tall window with a small iron balcony, fibre-cement roof |
| `S1_F7` | Washing day: roof terrace with breeze-block parapet and washing, iron gate door, sun grille |
| `S1_A4` | The garage: two iron leaves with "NÃO ESTACIONE" above, brick floor on top, outside stair on the north wall |
| `S1_N2` | One room: a bricked-up window, a wooden flap on a stick, dish, tyre |
| `S1_G1` | The veranda: gable to the lot, clay tiles, open upper veranda |
| `S1_G2` | The next floor has begun: slab, first rows of brick, steel rods |

**3. Three lane houses,** `S1_C1`, `S1_C2`, `S1_C4`: the same facades and colors, other openings and add-ons (awning, two small balconies, louvred corner window, air conditioners, washing). The other lane houses stay.

**4. Outside stair of `S1_A4`.** It takes x 41.8 to 46.0, y 31.6 to 32.45 of the dead-end corner. The green gate at its foot is locked and never opens.

**5. Surfaces.** Use the project's own images; download nothing. Walls keep their present plaster, brick, and render materials. Clay tiles, fibre cement, breeze blocks, washing, plants, dishes, and air conditioners get real shapes, not plain blocks. No separate crack objects on the 13 houses: the approved pictures have none.

**6. Colliders.** The grey box colliders of the ten houses and the wall colliders of the lane houses stay. Give simple colliders to all steps, the bench of `S1_F5`, the basket grille of `S1_F1`, the flap of `S1_N2`, and the stair of `S1_A4` with railing and gate as one closed block. Nobody gets onto a stair, balcony, or roof.

**7. Four leftovers from `A-SCENE1-LOT-01`,** the first from the Owner's walk.

- *Flickering ground in front of the home stair* ([fault_home_ground.jpg](reference/fault_home_ground.jpg), brightened video frames): brown patches that change shape while the camera moves. `TERRAIN_District_Zones` and `TERRAIN_Stage1_Pavement_Worn_TrenchEdge` lie at the same height, z = 2.43, over about 7 m² at x 22.0 to 26.6, y 15.6 to 17.6. Remove the covered faces of the lower ground there, in mesh copies in the test scene only. The visible height and the walking surface stay; do it for both street states. This area gets its final look with the main-street package.
- "MUDANÇAS" on `BLD_Residential_004`: the broken plaster hides the cedilla. Move the break so that the Ç can be read.
- Behind the roadworks tape, `S1_LotSteps`, `S1_LotSteps_3`, and `S1_LotSteps_Cheeks` are still plain grey. Give them the worn stair concrete; shape and colliders stay.
- Old dark ground at x 12.7, y 23.5 to 25.2 and x 30.1, y 25.0 to 25.9: finish it like the ground beside it.

**8. Test scene,** only in the Unity copy: `Assets/Scene1Production/Scene1_Lot_R2.unity`, built like `Scene1_Lot_R1` with the same settings, keys, presets, and street states. Bake all reflection probes again.

**9. Captures.** JPG, 1440 × 810: the 20 views; the tag above the garage; the stair foot of `S1_A4`; the Ç; the steps behind the tape; both ground strips; the ground in front of the home stair from two slightly different camera positions. One contact sheet: approved picture, `Scene1_Lot_R1`, new. **Open every picture.** List what differs.

### Outputs

| Output | Path |
| --- | --- |
| Houses, leftovers | `src/build_scene1_lot_r1.py`, `build_scene1_lane_low_r1.py`, `build_scene1_lane_up_r1.py`, shared tools in `src/favela_res/`, and their blend, report, FBX, and JSON files, changed in place in this worktree (same file names) |
| Materials, textures | new `M_S1_*` and `T_S1_*` files in the existing `Scene1` folders |

Copy new and changed assets back from the Unity copy **with their `.meta` files**.

### Do not change

- Market, goal, ball, lot ground, closures, tape, sign, and trench; all other houses; lane and stairs outside item 7.
- Existing shaders, break images, and materials; every FBX file of the old houses. The lettering image of `BLD_Residential_004` may change for item 7.
- Everything tracked on `main`, all earlier worktrees and Unity copies. Never open the repository's own Unity project.

**Non-goals:** no light, camera, or gameplay change; no far hillside; no main street; no new wall photos.

### Writable paths

The outputs above, the files copied from `A-SCENE1-LOT-01` within the limits above, `verification/A-SCENE1-HOUSES-01/scripts/**`, `captures/**`, new files in `data/`, and this `README.md` (append the report, do not change the brief). The Unity copy stays outside Git.

### Acceptance criteria

| # | Criterion | Check |
| --- | --- | --- |
| 1 | Repeatable | Two runs of each changed generator give the same mesh signature and the same images |
| 2 | Houses match the data | Outer walls and all 68 openings within 0.02 m, each with the type named in `ty` |
| 3 | No copies | Counted on the built meshes: around the lot no window size and no door size twice; on the three lane houses no window size more than three times |
| 4 | Doors stand above the ground | All 13 street doors, over the whole width, 5 to 12 cm in front: sill 3 to 18 cm above the ground or its step, step at most 18 cm |
| 5 | Clean geometry | On new and changed parts 0 wrong-facing surfaces, 0 open gaps from eye height, 0 pairs of different materials less than 1 mm apart. Every cable, pole, bracket, and washing line touches what holds it |
| 6 | Leftovers | In front of the home stair (x 21.9 to 31.5, y 14.8 to 17.5): 0 pairs of ground surfaces that overlap less than 5 mm apart, **same material included**, in both street states, and no hole. Ç complete in its capture; 0 visible faces with the old grey material on the three step objects; no flat grey ground in the two strips |
| 7 | The ball still reaches the market | The shot check of `A-SCENE1-LOT-01`, from the bare earth: each share within 2 points of its result |
| 8 | The scene builds and works | Build exit 0, 0 compile or shader errors, 0 missing materials, 0 Console errors in Play. Presets 1 and 2: home to lot and back; around the lot along all walls; past stair, bench, grille, and flap; over every doorstep that can be reached: never stuck. Flood fill in both street states: 0 cells leave the map, 0 cells on stair, balconies, or roofs |
| 9 | The rest stays | All other meshes, materials, images, and shaders equal to `A-SCENE1-LOT-01` |
| 10 | Limits | The 13 houses 95,000 triangles together (now 50,212). New images at most 2048 pixels a side and 8 MB; all of `Textures/Scene1` at most 80 MB (now 69.6). Evidence under 15 MB |
| 11 | Cost | Frame time at `arrive`, `market`, `north`, `east`, and `turn2` against `Scene1_Lot_R1`, two rounds taking turns. Say so if one grows by more than 1.0 ms or passes 8 ms |
| 12 | Protected files | Hashes unchanged, `git status` shows only writable paths |
| 13 | Every house is its own, the place looks like the pictures, nothing flickers | **Owner only, in Play Mode** |

All sizes in the data and the limits in 3, 4, 7, 10, and 11 are the director's assumptions. If one cannot be met, report the number instead of changing the look. Make sure that every check finds its parts by name: an empty check is not a pass. Run independent checks side by side, each once on the final scene. Run `tools/test_favela_res_families.py` once at the end and restore the report file it rewrites.

**Unity windows:** before each start wait until no `Unity.exe` with **this task's** project path is running, at most 60 seconds. Do not force-close Unity and do not delete its lock file. A run that hit an error window counts as not run.

### What the director measured

On the geometry dump of `A-SCENE1-LOT-01` and the drawing, not in Unity:

- Sills 5 to 18 cm above the ground in front, except `S1_G2`: 13 to 22 cm, so it needs its step. No two openings closer than 10 cm, no shutter over another opening.
- Below 2 m above the ground only these stand out, besides steps, bench, and stair: basket grille of `S1_F1` 0.17 m, underside 1.08 m; flap of `S1_N2` 0.52 m, underside 1.36 m.
- Straight shots from the bare earth: 70.2 % reach the market side, before and after. This is the drawing's own count, not the check of criterion 7.
- The drawing has about 17,000 triangles more than the present scene.

### Report and stop condition

Append below this brief: the checkpoint fields from `docs/DEVELOPMENT_WORKFLOW.md`, results for criteria 1–12 with commands and numbers, every hidden or helper object added to the scene, every check that did not run, what differs from the pictures, and a short **Play Mode checklist in Turkish** with the exact folder for Unity Hub, the scene, and the keys.

**Stop there.** Do not commit, push, open a PR, merge, or delete anything. Keep the Unity copy until the Owner has walked it.
