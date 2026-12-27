# A-SCENE1-LANE-02 — Lower lane, correction: two worn stairs and less brick

## Implementation Brief (look approved by the Owner, 2026-12-27)

- **Task ID:** `A-SCENE1-LANE-02`
- **Developer role:** Developer A. Terminal Claude Code implements, the Claude desktop session directs and reviews, and the Owner judges in Play Mode.
- **Branch and workspace:** new worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-lane-02` on new branch `env/a-scene1-lane-02`, from the `main` commit named in the kickoff prompt.
- **Unity copy:** new, `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-lane-02\FavelaURPTest`
- **Relevant skills:** `favela-environment-build`, then `favela-unity-pipeline`

**Goal.** The Owner walked `A-SCENE1-LANE-01`. Plaster, ground, and houses are good. Correct three things only: too much raw brick in the first view, the first stair, and the second stair.

### Owner decisions

1. `S1_D1` is painted on **both** floors. The tall brick house behind it, `S5A_B02`, gets grey cement render.
2. Both stairs run **from wall to wall**. No sloping ground beside the steps.
3. Both stairs look old and damaged: broken edges, cracks, moss, dirt, and grass at the walls.
4. The green of `NEW_W1`, the blue of `S1_A1`, and all plaster stay as they are.

| View (`views` in the data file) | Approved picture |
| --- | --- |
| `houses` | [approved_houses.jpg](reference/approved_houses.jpg) |
| `stair1` | [approved_stair1.jpg](reference/approved_stair1.jpg) |
| `stair2`, `stair2_near` | [approved_stair2.jpg](reference/approved_stair2.jpg), [approved_stair2_near.jpg](reference/approved_stair2_near.jpg) |

These are Blender drawings with brighter light than the game. Match shapes, amount of damage, and materials. **Do not copy two drawing faults:** the straight parallel grooves inside the broken places (make them rough, grainy concrete) and the small curled flap of ground in front of the second stair.

### Data

- [data/lane_stairs.json](data/lane_stairs.json): for each stair the line and top height of every step, the landing, and the broken places (step, center, size). Sizes and damage are the director's numbers from the drawing; the wall-to-wall layout is the Owner's decision.
- [look_lane_stairs.py](../A-SCENE1-ROUTES-01/scripts/look_lane_stairs.py) drew the pictures. `worn()` shows how the damage was shaped. Do not ship its meshes: they are too heavy.

**Frame:** Blender metres, +X east, +Y north and uphill, +Z up. Unity position = `(-X, Z, -Y)`. If data and brief disagree, stop and report it.

### Starting point

`A-SCENE1-LANE-01` is in `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-lane-01`. If the kickoff prompt does not say that it is on `main`, it is not committed: read its report, then copy its untracked files to the same paths **with their `.meta` files**, without captures, reports, and hash lists. Copy its `scripts/` to this task's `scripts/` and adapt them there. All older worktrees and Unity copies are read-only.

### Task scope

**1. `S1_D1`.** The brick of the upper floor becomes the coral plaster of the ground floor (`M_S1_PlasterOld_Coral`), with the same broken places and a few wall cracks. Concrete slabs, corner post, brackets, and shutters stay. The upper window gets a 9 cm white surround like the windows below.

**2. `S5A_B02`.** Only in the test scene: the brick slots of `S5A_B02_Walls` and `S5A_B02_Roof` get a new `M_S1_*` material, bare grey cement render with rain streaks, no rising damp. Its meshes, FBX, and `M_B2_*` materials stay as they are. `S1_D0` stays brick.

**3. First stair.** Seven risers of 15.5 cm, now square to the walls, from `S1_A1` to `NEW_W1`. The flat landing reaches the barred passage `S1_Closure_l` and joins the paving at x = 22.0 without an edge higher than 2 cm. In front of the first riser the ground now rises up to 14 cm beside the walls: lower it to 1.35 there. This removes the bare dark mound and the plain ground that the last report names east of x = 19.7.

**4. Second stair.** The same 11 risers in the same places, now from the wall of `S1_E1` to the wall of `S1_E2`. The ground in front of the first riser lies 1 to 10 cm too low: raise it to 2.50 within 0.8 m, so that this riser is not higher than the others. The door of `S1_E1` stays free, and the ground at its sill stays at or below 2.40. The left ends of steps 1, 2, and 11 stand free past the corners of `S1_E1`: close them with a clean side face down into the ground.

**5. Damage, both stairs.** Visible in the shape, not only painted: broken edges, worn middles, a few cracked steps, small crumbs. Moss and dirt where step and riser meet. Grass tufts along both walls. Matte, dry, nothing shiny. Use the existing concrete images; no new images for the stairs.

**6. Walking surface.** One new collider without a renderer for each stair, with **straight, undamaged** steps. It replaces the colliders of `S1_STAIR_1` and `S1_STAIR_2` in the test scene. The child preset can climb 20 cm at most, so no riser may be higher than 18 cm. Remove or cut `S1_LaneLow_Stair`, `S1_Lane_Stair`, the lane meshes, both `_Walk` surfaces, and the old ground under the new stairs.

**7. Test scene,** only in the Unity copy: `Assets/Scene1Production/Scene1_LaneLow_R2.unity`, built like `Scene1_LaneLow_R1`. Bake both reflection probes again.

**8. Captures.** JPG, 1440 × 810: the four views above from the data file, each beside its approved picture; the views `low_start`, `low_lane`, `low_back`, `low_end`, `stair`, and `steps_1_child` beside the last delivery. One contact sheet. **Open every picture.** List what differs.

### Outputs

Change the two generators, `worn_lane.py`, and their outputs in place (same file names); the last delivery stays complete in its own worktree. New: `M_S1_*` materials for the stairs and for `S5A_B02`. Copy new assets back from the Unity copy **with their `.meta` files**.

### Do not change

- `FavelaTriplanarLitBroken.shader`, `T_S1_BreakNoise.png`, `T_S1_BreakCells.png`, and every existing `M_S1_*` material.
- All houses except the two slots above, and the lane more than 0.8 m away from the new stairs.
- Everything tracked on `main`, all earlier worktrees and Unity copies. Never open the repository's own Unity project.

**Non-goals:** no litter, handrail, or graffiti (they come with the package "traces of life"), no other house, no light, camera, or gameplay change.

### Writable paths

The files copied from `A-SCENE1-LANE-01` within the limits above, the new materials, `verification/A-SCENE1-LANE-02/scripts/**`, `captures/**`, new files in `data/`, and this `README.md` (append the report, do not change the brief). The Unity copy stays outside Git.

### Acceptance criteria

| # | Criterion | Check |
| --- | --- | --- |
| 1 | Repeatable | Two runs of each generator give the same mesh signature and the same images |
| 2 | Stairs match the data | Risers and step tops within 1 cm of the data, broken places excepted. Every riser of the walking surface 14 to 18 cm, the first ones included |
| 3 | Wall to wall | 5 cm grid over both stairs: no hole, no old ground, no gap to the walls wider than 1 cm where a wall stands beside the step, one walking surface only |
| 4 | Damage does not disturb walking | Outside the broken places visible and walking surface at most 2 cm apart. In them the visible surface is lower, never more than 1 cm higher |
| 5 | Clean geometry | 0 overlapping coplanar pairs and 0 wrong-facing surfaces on new parts |
| 6 | The rest stays | All other meshes, materials, and images equal to the last delivery; ground changes only within 0.8 m of the stairs |
| 7 | The scene builds and works | Build exit 0, 0 compile or shader errors, 0 missing materials, 0 Console errors in Play. Presets 1 and 2: home to lot and back, **up and down both stairs along the left wall, the middle, and the right wall**, never stuck. Flood fill in both street states: 0 cells leave the map |
| 8 | Limits | Both stairs with crumbs and grass at most 50,000 triangles. All images in `Textures/Scene1` at most 26 MB. Evidence under 15 MB |
| 9 | Cost | Frame time at `low_start`, `low_lane`, `low_back`, `stair` against `Scene1_LaneLow_R1`, two rounds taking turns. Say so if one grows by more than 0.5 ms |
| 10 | Protected files | Hashes unchanged, `git status` shows only writable paths |
| 11 | Stairs and houses look like the pictures, nothing flickers | **Owner only, in Play Mode** |

The limits in 2 to 6, 8, and 9 are the director's assumptions. If one cannot be met, report the number instead of changing the look. Make sure that every check finds the new parts by name: an empty check is not a pass. Run independent checks side by side, each once on the final scene. Run `tools/test_favela_res_families.py` once at the end and restore the report file it rewrites.

**Unity windows:** in the last task a run started before the previous Unity had closed, and an error window stopped the measurement. Before each start wait until no `Unity.exe` with this project path is running, at most 60 seconds. Do not force-close Unity and do not delete its lock file. A run that hit the error window counts as not run.

### Report and stop condition

Append below this brief: the checkpoint fields from `docs/DEVELOPMENT_WORKFLOW.md`, results for criteria 1–10 with commands and numbers, every check that did not run, what differs from the pictures, and a short **Play Mode checklist in Turkish** with the exact folder for Unity Hub, the scene, and the keys.

**Stop there.** Do not commit, push, open a PR, merge, or delete anything. Keep the Unity copy until the Owner has walked it.
