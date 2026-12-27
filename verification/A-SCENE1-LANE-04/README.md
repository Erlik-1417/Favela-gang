# A-SCENE1-LANE-04 — Scene 1 production, upper part of the narrow lane

## Implementation Brief (look approved by the Owner, 2026-12-27)

- **Task ID:** `A-SCENE1-LANE-04`
- **Developer role:** Developer A. Terminal Claude Code implements, the Claude desktop session directs and reviews, and the Owner judges in Play Mode.
- **Branch and workspace:** new worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-lane-04` on new branch `env/a-scene1-lane-04`, from the `main` commit named in the kickoff prompt.
- **Unity copy:** new, `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-lane-04\FavelaURPTest`
- **Relevant skills:** `favela-environment-build`, then `favela-unity-pipeline`

**Goal.** Finish the lane from the approved test corner to the market, in the same quality as the lower part: four new houses, new plaster on the lane sides of the old houses, the third stair, and the patched ground.

### Owner decisions

1. **Every new house has its own kind of facade.** The Owner disliked that all houses had a painted foot in one color and another color above. No new house gets a painted foot.
2. The third stair is worn and runs from wall to wall, with the concrete of `A-SCENE1-LANE-03`, which the Owner approved.
3. The old piece of retaining wall at the head of the stair goes away ([marked in red](reference/old_wall_marked.jpg)).
4. Dry, broken, patched ground. No puddles, nothing wet or shiny.
5. Positions, heights, and walkable widths stay as in layout revision 10.

| View (`views` in the data file) | Approved picture |
| --- | --- |
| `north`, from the test corner | [approved_north.jpg](reference/approved_north.jpg) |
| `turn`, along `S1_C2` to the stair | [approved_turn.jpg](reference/approved_turn.jpg) |
| `down`, from the head of the stair | [approved_down.jpg](reference/approved_down.jpg) |
| `upst`, from the foot of the stair | [approved_upst.jpg](reference/approved_upst.jpg) |
| `south`, down to the market | [approved_south.jpg](reference/approved_south.jpg) |
| `market`, at the market | [approved_market.jpg](reference/approved_market.jpg) |
| `stub`, where the old wall piece stood | [approved_stub.jpg](reference/approved_stub.jpg) |

These are Blender drawings; the light in the game is warmer and darker. Match materials, colors, wear, and composition, not the light or the exact outline of each broken place. **Do not copy these faults of the drawing:** the plain light wall at the end of `south` and `market` (the grey market, a later package), the loose flat slabs at the right of `stub`, and the tiles, which look a little too new: dirt at their foot and in the joints is welcome.

### Data

- [data/lane_up_layout.json](data/lane_up_layout.json), same format as `lane_low_layout.json`: walls, bands, 26 openings, linear colors, the slots of the old houses, the stair, lane area and paint, and nine views. `backn` and `over` have no approved picture: use them to check the way back and the roofs.
- [look_lane_up/](../A-SCENE1-ROUTES-01/scripts/look_lane_up/) drew the pictures. In `up_parts.py`, `houses_up()` holds the numbers for roofs, slabs, brackets, pipes, meters, tanks, and cables, `UPMAT()` those of the three new surfaces. **Where this brief is silent, the script is the reference.** Do not ship its meshes: its boxes overlap and touch.

**Frame:** Blender metres, +X east, +Y north and uphill, +Z up. Unity position = `(-X, Z, -Y)`. If data and brief disagree, stop and report it.

### Starting point

`A-SCENE1-LANE-03` is in `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-lane-03` and holds everything since the test corner. If the kickoff prompt does not say that it is on `main`, it is not committed: read its report, then copy its untracked files to the same paths **with their `.meta` files**, without captures, reports, hash lists, `.blend1` files, `M_S1_Stair.mat`, and `M_S1_StairBroken.mat`. Copy its `scripts/` to this task's `scripts/` and adapt them there.

**One allowed deletion (Owner, 2026-12-27).** In the `A-SCENE1-LANE-03` worktree, delete exactly these unused files: `Materials/Scene1/M_S1_Stair.mat` and `M_S1_StairBroken.mat` with their `.meta` files, and `blend/active/favela_scene1_corner_r1.blend1` and `favela_scene1_lane_low_r1.blend1`. Otherwise all older worktrees and Unity copies are read-only. The Owner may have one open: do not close Unity, and do not copy its `Library/`.

### Task scope

**1. Four new houses,** built with `src/favela_res/polyhouse.py`, one object per part as in the lower lane. Real openings with depth. No interiors, and no door opens.

| House | Look |
| --- | --- |
| `S1_C2`, west part (up to x = 12.65) | Ground floor fully covered with old beige 20 cm wall tiles with a thin diamond line, a few replaced by plain blue-green ones, a few fallen off down to the cement. Upper floor whitewashed, green shutters, green metal door with sheet awning, parapet, tank |
| `S1_C2`, east part | A second home in the same block, 0.10 m lower floor line and lower roof. One faded blue from the ground to the roof. An older pink coat shows where the blue came off. White surrounds, tank, washing line, column stubs with bars |
| `S1_E4`, south side of the stair head | Low annexe with sheet roof. Pink paint only as high as an arm reaches, with an uneven roller edge at about z = 7.3; bare cement above. No surround at the window |
| `S1_E5`, north side of the stair | Narrow lean-to with sheet roof. Never painted: grey cement render, turquoise window surrounds, a few patches of bare brick |
| `S1_C1`, corner to the market | Ground floor in one yellow down to the ground. The upper floor, added later, is bare cement in a concrete frame and leans over the lane on brackets. White surrounds below, sheet roof on posts, tank |

Two windows of `S1_C1` are up to 15 cm shorter at the top than in the grey model, and its projecting room has a window that the grey model lacks. Both are intended. The other 23 openings equal the grey model.

**2. Three new surfaces:** tiles, blue over pink, and pink paint that ends at arm's reach. You choose the method, for example new shaders or images baked per wall. The existing shader and break images stay untouched. No visible repeat of the replaced and missing tiles within one wall.

**3. Old houses.** New or existing `M_S1_*` plaster materials with the broken-edge shader, assigned in the test scene to the slots in `existing_houses` on every renderer of that house, with a few wall cracks on the lane side. On `CL08_D04` the brick becomes grey cement render; on `CL08_D02` the brick of the upper floor stays. Meshes, FBX files, and `M_B2_*` materials stay as they are, and so do doors and windows.

**4. Third stair,** `stair` in the data file. Ten risers of 15.5 cm from z = 4.0 to 5.55, treads 42.6 cm, wall to wall, with the tools of `worn_lane.py` (`WornStair`, `StairMap`): own map, moss, crumbs, grass at the walls, and a separate `_Walk` collider with straight steps. In front of the first riser the ground now rises to 4.16 at the north end: lower it to 4.0 there. The south end of step 10 stands free past the corner of `S1_E4`: close it with a clean side face. It replaces `S1_STAIR_3` and the old ground under it.

**5. Old wall piece.** Only in the test scene, use a cut copy of the mesh of `WALL_District_Retaining_Rails`, for the renderer and the collider, without the 61 triangles in x 15.9 to 16.7, y 47.3 to 48.7 (z 5.08 to 6.53). Behind it a notch opens between `S5B_C03`, `S1_E4`, and the stair, about x 15.93 to 16.45, y 47.4 to 47.9: fill it with concrete, level with the landing. Nothing may be open below or behind it.

**6. Lane ground.** Area `lane.rect_xy` without `lane.without_rect_xy`, as far as the player can see it. Same method as the lower lane: color, relief, one visible ground, a smooth collider without a renderer, sparse grass at the walls, tapered cracks, and the old ground removed inside. At its south edge (y = 36.9) and east edge (x = 31.4) it runs evenly into today's ground, which belongs to the next package.

**7. No visible joint.** The finished corner fades to flat grey at its north edge (y = 48, x 8 to 15.6). There both grounds must run into each other in color, relief, and height. For this you may change `S1_Lane`, `S1_Lane_Walk`, and the two `T_S1_Lane_*` images **within 1.2 m of this edge**.

**8. Small parts, material only:** `S1_Closure_j`, `S1_Joint_E4_C03`, and `S1_Joint_E5_C04` get cement render.

**9. Test scene,** only in the Unity copy: `Assets/Scene1Production/Scene1_LaneUp_R1.unity`, built like `Scene1_LaneLow_R3` with the same picture settings, keys, presets, and street states. Hide the renderers of `S1_C1`, `S1_C2`, `S1_E4`, `S1_E5`, their `_Openings`, `S1_Projection_S1_C1`, and the yellow disc `S1_Spot_3`. **Their mesh colliders stay**; the new houses have none. Decide with a number whether the upper lane needs its own reflection probe, and bake all probes again.

**10. Captures.** JPG, 1440 × 810: the nine new views, a close view of the joint at y = 48 and of each of the three new surfaces from child height, and the views `low_lane`, `stair`, `stair1` beside `Scene1_LaneLow_R3`. One contact sheet, new views beside the approved pictures. **Open every picture.** List what differs.

### Outputs

| Output | Path |
| --- | --- |
| Generator | `src/build_scene1_lane_up_r1.py`; shared tools in `src/favela_res/worn_lane.py`. Change the corner generator only for item 7 |
| Blender source and report | `blend/active/favela_scene1_lane_up_r1.blend`, `.report.json` |
| Model pair | `Assets/Favela/Models/Scene1LaneUpR1/favela_scene1_lane_up_r1.fbx`, `.json` |
| Materials, textures, shaders | new `M_S1_*`, `T_S1_LaneUp_*`, `T_S1_Stair3_*`, and `T_S1_Facade_*` files in the existing `Scene1` folders; new shaders beside the existing one. Rising damp needs its own ground height map for this area |

Import in the Unity copy, then copy the new assets back **with their `.meta` files**.

### Do not change

- `FavelaTriplanarLitBroken.shader`, `T_S1_BreakNoise.png`, `T_S1_BreakCells.png`, and every existing `M_S1_*` material.
- The lower lane, both finished stairs, and the corner outside the limits of item 7. If a change in `worn_lane.py` would alter them, make it optional.
- Everything tracked on `main`, all earlier worktrees and Unity copies except the deletion above. Never open the repository's own Unity project.

**Non-goals:** no market, lot, or other house; no litter, handrail, graffiti, pots, or signs; no light, anti-aliasing, ambient occlusion, camera, or gameplay change.

### Writable paths

The outputs above, the files copied from `A-SCENE1-LANE-03` within the limits above, `verification/A-SCENE1-LANE-04/scripts/**`, `captures/**`, new files in `data/`, and this `README.md` (append the report, do not change the brief). The Unity copy stays outside Git.

### Acceptance criteria

| # | Criterion | Check |
| --- | --- | --- |
| 1 | Repeatable | Two runs of each new or changed generator give the same mesh signature and the same images |
| 2 | Houses match the data | Outer walls and all 26 openings within 0.02 m. Below 2.2 m above the ground nothing stands out more than 0.15 m |
| 3 | Stair matches the data | Risers and step tops within 1 cm, broken places excepted. Every riser of the walking surface 14 to 18 cm, the first included. 5 cm grid: no hole, no old ground, no gap to the walls wider than 1 cm. Outside the broken places visible and walking surface at most 2 cm apart; in them never more than 1 cm higher |
| 4 | Old wall piece gone | 0 triangles of it left, visible or as collider; all other triangles of that mesh equal; the notch closed, seen from the stair and the landing |
| 5 | Clean geometry | 0 overlapping coplanar pairs, 0 wrong-facing surfaces, 0 open gaps between neighbors from eye height on new parts. Name the two old hits on `S1_E1_Openings` separately |
| 6 | No joint | Along y = 48: height step at most 0.5 cm. Average color of 0.5 m squares on both sides differs by at most 8 of 255 |
| 7 | The rest stays | All other meshes, materials, images, and shaders equal to `A-SCENE1-LANE-03` |
| 8 | One ground only | 5 cm grid: no hole, no second ground. Visible ground and walking surface at most 2 cm apart on open ground. Smoothness of the new lane at most 128 of 255 |
| 9 | The scene builds and works | Build exit 0, 0 compile or shader errors, 0 missing materials, 0 Console errors in Play. Presets 1 and 2: home to lot and back; along both walls of the new lane; the third stair up and down, left, middle, right; over the place of the old wall piece: never stuck. Flood fill in both street states: 0 cells leave the map |
| 10 | Limits | Houses 60,000, visible lane 55,000, stair with crumbs and grass 30,000 triangles. New images at most 2048 pixels a side and 18 MB, all of `Textures/Scene1` at most 48 MB. Evidence under 15 MB |
| 11 | Cost | Frame time at `turn`, `down`, `south`, and `low_lane` against `Scene1_LaneLow_R3`, two rounds taking turns. Say so if one grows by more than 1 ms |
| 12 | Protected files | Hashes unchanged except the six deleted files, `git status` shows only writable paths |
| 13 | The lane looks like the pictures, the houses differ from each other, the joint is invisible, nothing flickers | **Owner only, in Play Mode** |

The limits in 2, 3, 5, 6, 8, 10, and 11 are the director's assumptions. If one cannot be met, report the number instead of changing the look. Make sure that every check finds the new parts by name: an empty check is not a pass. Run independent checks side by side, each once on the final scene. Run `tools/test_favela_res_families.py` once at the end and restore the report file it rewrites.

**Unity windows:** before each start wait until no `Unity.exe` with this project path is running, at most 60 seconds. Do not force-close Unity and do not delete its lock file. A run that hit an error window counts as not run.

### What the director measured

On the geometry dump of `A-SCENE1-LANE-03`, not in Unity: the four polygons equal the grey boxes; the 23 unchanged openings lie on their grey cards within 0.5 cm; lane width between `S1_C1` and the houses opposite 2.7 to 3.8 m, wider at the gaps; ground in front of the green door of `S1_C2` 5.74 (door from 5.79), of the door of `S1_C1` 3.19 (door from 3.22); landing 5.55 to 5.56; corner ground at y = 47.85 is 5.53 to 5.64, the old ground just north of it 5.56 to 5.66. Visible raw brick in the seven pictures is at most 3.2 % of a view, brick inside broken plaster not counted.

### Report and stop condition

Append below this brief: the checkpoint fields from `docs/DEVELOPMENT_WORKFLOW.md`, results for criteria 1–12 with commands and numbers, every hidden or helper object added to the scene, every check that did not run, what differs from the pictures, and a short **Play Mode checklist in Turkish** with the exact folder for Unity Hub, the scene, and the keys.

**Stop there.** Do not commit, push, open a PR, merge, or delete anything else. Keep the Unity copy until the Owner has walked it.
