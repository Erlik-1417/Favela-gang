# A-SCENE1-CORNER-02 — Test corner, correction: photo plaster, wedge ground, puddles, slanted house

## Implementation Brief (Look approved by the Owner, 2026-12-26)

- **Task ID:** `A-SCENE1-CORNER-02`
- **Developer role:** Developer A. Terminal Claude Code implements, the Claude desktop session directs and reviews, and the Owner judges in Play Mode.
- **Branch and workspace:** new worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-corner-02` on new branch `env/a-scene1-corner-02`, from the `main` commit named in the kickoff prompt.
- **Unity copy:** new, `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-corner-02\FavelaURPTest`
- **Relevant skills:** `favela-environment-build`, then `favela-unity-pipeline`

**Goal.** Fix four things in the delivered test corner. Everything else in it stays as it is. The wall material made here becomes the pattern for the other 24 new buildings.

### Owner decisions this depends on

1. The plaster becomes photo plaster with sharp broken edges, as in the pictures below (approved 2026-12-26).
2. This package also fixes the dark ground beside the stoop, the puddles, and the color of the slanted house.
3. No design change: positions, openings, colors of the other houses, wear, and the lane's composition stay.

### Approved look

| | Before | Approved |
| --- | --- | --- |
| House from the stair | [before_house.jpg](reference/before_house.jpg) | [approved_house.jpg](reference/approved_house.jpg) |
| Lane | [before_lane.jpg](reference/before_lane.jpg) | [approved_lane.jpg](reference/approved_lane.jpg) |

Close pictures, left the current plaster and right the photo plaster: [wall](reference/compare_1_wall.jpg), [fallen plaster](reference/compare_2_fallen_plaster.jpg), [close-up](reference/compare_3_close_up.jpg). In these three the grey cement ring is a little too brown; the two approved pictures show the right grey.

These are Blender drawings. Match the plaster, its edges, layers, and cracks, not the light: the scene keeps the Stage B1 light. Only the walls of `S1_E3` and `S1_C3` have the new plaster in the pictures; the others show the old one. For wedge, puddles, and slanted house the reference is still `approved_top.jpg` and `approved_lane.jpg` in [A-SCENE1-CORNER-01/reference](../A-SCENE1-CORNER-01/reference/).

### Starting point

The first delivery is **not committed**. It is in `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-corner-01`. Read the report at the end of its `verification/A-SCENE1-CORNER-01/README.md`. Then copy its new files into the new worktree at the same paths, **with their `.meta` files**, and leave out its `captures/`, reports, and hash lists. Copy its `scripts/` to this task's `scripts/` and adapt them there. You may edit the copied files in place and keep their names; the old worktree keeps the first version.

The old worktree and its Unity copy are read-only. The Owner may have that copy open: do not close Unity, and do not copy its `Library/`.

**Frame:** Blender metres. +X east, +Y north and uphill, +Z up. Unity position = `(-X, Z, -Y)`.

### Task scope

**1. Photo plaster.** The source is Poly Haven, *Painted Plaster Wall*, CC0, reduced to 2048 px. The three files are in [data/](data/). Put copies in `Assets/Favela/Textures/Scene1/` and do not download anything.

Write **one new shader**, for example `FavelaTriplanarLitBroken.shader`, as a copy of `FavelaTriplanarLit.shader` with the same passes. The existing shader is not edited.

| Part | Rule |
| --- | --- |
| Plaster | 0.5 tiles per metre, normal strength about 1.2, roughness from the photo. Divide the photo by its own average, linear RGB (0.409, 0.368, 0.352), so that each wall keeps its present average color |
| Where plaster has fallen | Same places and about the same area as now: same noise field, scale, and thresholds |
| Edge | Sharp and angular, like broken plaster. No blur at 0.5 m |
| Layers | Paint, then a rough **grey cement** ring of uneven width, then brick. Paint to cement about 4 mm deep, cement to brick about 9 mm more, as normal and contact shade, not as geometry |
| Color band | A patch must not be cut off at the line between wall and band. It runs out about 0.2 m below it |
| Cracks | Thin and wandering, 0.2 to 0.6 m long, starting at a broken edge. About 12 on the south wall of `S1_E3`, 22 on its lane wall, 5 on each of the two visible walls of `S1_C3`. No straight or net-like pattern |

`reference/scripts/masks.py` with `noise.py` holds the exact formulas for edges, layers, and cracks; `house.py` holds the material. **Where this table is silent, they are the reference.** They work on one flat wall, so moving them to a shader is your task. How you make the cracks is your choice (for example thin strips with a small crack texture), as long as it works for 24 more houses without a unique large texture per house. Say what you chose and why.

Use it for **all painted plaster of the corner**: `M_S1_PlasterOld_*`, `M_S1_PlasterInc_Sage`, `M_S1_Dado_*`, and `M_S1_C02_PlasterOld_Ochre`. Bare cement render, brick, and concrete stay. Including `S1_E1` and the slanted house is the director's decision, so that the corner has one kind of plaster; the Owner has not seen a picture of it.

**2. Wedge between the slanted house and `S1_E3`.** West of x = 8.0 the ground is still flat mockup grey and looks almost black. Continue the lane surface to the end of the wedge.

- Area: x 5.2 to 8.0, between the wall of `S5B_C02` and the wall of `S1_E3` at y = 39.2. The ground is at about z 4.57. The free width goes from about 1.7 m at x 7.9 to zero near x 5.5.
- Quiet, old concrete with dirt and a little grass along the walls, as in `approved_top.jpg`. No puddle, no large crack.
- Use a small separate mesh and map, not a larger lane map. No visible seam at x = 8.0.
- Remove the old ground below it, and continue the smooth walking collider, as in the first delivery.

**3. Puddles.** They look like oil stains or brown mud, not water. The cause is **not proven**. Test these one at a time in the Unity copy, with one capture each, then use the smallest fix that works:

- a. `Box Projection` is off in `FavelaURP.asset`, so the probe's reflection sits in the wrong place.
- b. The lane map's color inside the puddles is too light for water: average sRGB (0.36, 0.37, 0.34).
- c. The normal map is not quite flat there: average tilt 0.023, 5 % above 0.08. Smoothness is right (about 0.96).

Target: a still, thin film of water that shows a calm reflection of walls and sky, with a soft wet border. Place and size stay. Prefer a fix without `Box Projection`, because the real project shares that file with Developer B. If only that switch helps, leave it on in the copy and report it as a request.

**4. Slanted house `S5B_C02`.** Its plaster looks orange-brown and must look yellow, as in `approved_top.jpg`. Change only its plaster color. Start with an average surface color of linear RGB (0.63, 0.55, 0.27); today it is about (0.46, 0.31, 0.15). The start value is an estimate from how the other tints were adapted to the warm light. Its door, plinth, and frames stay.

**5. Small repair.** At the stair foot beside `S1_E1`, near (13.14 to 13.30, 32.42), three grid points of the visible ground lie 2.2 to 2.8 cm away from the walking surface. Bring them within 2 cm.

**6. Scene and captures.** Build `Assets/Scene1Production/Scene1_Corner_R2.unity` in the new copy like `Scene1_Corner_R1`, with the same picture settings. Capture, 1440 × 810 JPG: the six old views; the approved house view from (12.65, 35.45, 5.0) to (9.75, 39.4, 7.15), vertical field of view 68°; and close-ups from 0.5 m of the turquoise wall, a broken edge, the slanted house, and a puddle. Make one contact sheet: first delivery, now, approved. **Open every picture and compare it yourself.** List what still differs.

### Writable paths

- The files copied from the first delivery, the new shader, and new files in `Assets/Favela/Shaders/`, `Materials/Scene1/`, and `Textures/Scene1/`, with `.meta` files
- `verification/A-SCENE1-CORNER-02/scripts/**`, `captures/**`, and new files in `data/`
- This `README.md`: append the report below the brief. Do not change the brief.
- The new Unity copy, outside Git

### Protected inputs

Every file that is tracked on `main`, including the existing shaders and all `M_B2_*` materials, `reference/`, and the three photo files in `data/`. All earlier worktrees and Unity copies. Never open the repository's own Unity project for this task.

### Non-goals

No change to house shapes, openings, brick, glass, roofs, or the lane's pattern. No loose things. No light change. No tuning of anti-aliasing or ambient occlusion. No gameplay or camera work.

### Acceptance criteria

| # | Criterion | Check |
| --- | --- | --- |
| 1 | The generator is repeatable | Two runs give the same mesh signature |
| 2 | The houses did not change | Vertices of the house and `S5B_C02` objects equal to the first delivery. Crack strips, if any, are separate objects |
| 3 | Clean geometry | 0 coplanar overlapping pairs with a new part, 0 faces turned the wrong way |
| 4 | The scene builds | Build exit 0, 0 compile or shader errors, 0 missing materials, 0 Console errors in Play |
| 5 | One ground only | The ray test of the first delivery, now with the wedge: 0 holes, 0 second ground, visible minus walking height within ±0.02 m at **every** point |
| 6 | The walk still works | Presets 1 and 2: home to lot and back, the stoop, both lane walls, and into the wedge and out again. Never stuck. Flood fill in both street states: 0 cells leave the map |
| 7 | Wall colors stay | Average color of the turquoise and the white wall in the same region of `lane.jpg`: within 8 of 255 per channel of the first delivery |
| 8 | Slanted house is yellow | In `top.jpg`, pixels x 280–400, y 330–560: G/R 0.75 to 0.86 and B/R 0.45 to 0.60 (first delivery 0.67 and 0.46). Limits are the director's assumption |
| 9 | Wedge is not black | In `top.jpg`, pixels x 735–790, y 560–590: average at least 45 of 255 (first delivery 27, approved 67). Assumption |
| 10 | Limits | Triangles against 60,000 for houses and 40,000 for the whole lane. New image files together at most 16 MB. Report the numbers |
| 11 | Cost | Frame time and draw calls at the six views beside the first delivery's scene, same machine. If a view gets more than 1 ms slower (assumption), say what causes it |
| 12 | Protected files | Same hashes before and after. `git status` shows only the writable paths |
| 13 | Plaster, water, ground, and slanted house look right, near and far, and nothing new flickers | **Owner only, in Play Mode** |

Run independent checks side by side, once on the final scene. If one fails, fix it and rerun what the fix can affect. If a criterion fails because the plan is wrong, keep the plan and report the numbers.

### Open points

- The Owner has not yet reported on the Play Mode walk through the first delivery. Notes that arrive before kickoff are added here.
- The approved pictures used the photo at 4096 px. The files here have 2048 px, which is still twice the detail of the present plaster. The director's close drawing at 2048 px held up; Unity is not tested.

### Report and stop condition

Append below this brief: the checkpoint fields from `docs/DEVELOPMENT_WORKFLOW.md`, results for criteria 1–12 with commands and numbers, the puddle tests, every check that did not run, what still differs, anything added beyond the brief, and a short **Play Mode checklist in Turkish** with the exact folder for Unity Hub, the scene, and the keys.

**Stop there.** Do not commit, push, open a PR, merge, or delete anything. Keep the Unity copy until the Owner has walked it.
