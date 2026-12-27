# A-SCENE1-LANE-05 — Narrow lane, correction after the Owner's walk

## Implementation Brief (look approved by the Owner, 2026-12-27)

- **Task ID:** `A-SCENE1-LANE-05`
- **Developer role:** Developer A. Terminal Claude Code implements, the Claude desktop session directs and reviews, and the Owner judges in Play Mode.
- **Branch and workspace:** new worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-lane-05` on new branch `env/a-scene1-lane-05`, from the `main` commit named in the kickoff prompt.
- **Unity copy:** new, `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-lane-05\FavelaURPTest`
- **Relevant skills:** `favela-environment-build`, then `favela-unity-pipeline`

**Goal.** The Owner walked `A-SCENE1-LANE-04` and named four faults: two gates that are still plain boxes, a house half blue and half brick, a doorstep sunk into the ground, and unpainted ground at both gates. Correct these, the same faults elsewhere in the lane, and three small ones from the review.

### Approved pictures

| Picture | Shows |
| --- | --- |
| [approved_yard.jpg](reference/approved_yard.jpg), [approved_yard_near.jpg](reference/approved_yard_near.jpg) | Neighbor's yard gate at `S1_Closure_i` |
| [approved_iron.jpg](reference/approved_iron.jpg), [approved_iron_near.jpg](reference/approved_iron_near.jpg) | Passage gate `S1_GateLeaf`, key `G` |
| [approved_house.jpg](reference/approved_house.jpg) | `S5B_C01`, brick |
| [approved_step.jpg](reference/approved_step.jpg) | Doorstep of `S1_C2` |

These are Blender drawings; the light in the game differs. Match materials, colors, wear, and composition. **Three things in them are wrong:**

- `iron`, `iron_near`: hinges and bolt are on the wrong sides. The gate turns on the `S1_E2` side (brick), so hinges go there and the bolt goes to the `S1_C4` side (pink). The mechanism stays.
- `step`: door and step are drawn 1 cm too high. The data file is right.
- `house`: the grey strip at the foot of the coral house, bottom right, must go too (scope 5).

### Data

[data/lane_fix.json](data/lane_fix.json) holds door heights, step, gates, brick patches, ground areas, and seven views (`iron_back` has no approved picture). [look_lane_fix/](../A-SCENE1-ROUTES-01/scripts/look_lane_fix/) drew the pictures: `yard_gate()`, `iron_gate()`, and `step()` hold the remaining sizes, `fix_mats.py` the colors. **Where this brief is silent, the script is the reference.** Do not ship its meshes: its boxes overlap and touch.

**Frame:** Blender metres, +X east, +Y north and uphill, +Z up. Unity position = `(-X, Z, -Y)`. If data and brief disagree, stop and report it.

### Starting point

`A-SCENE1-LANE-04` is in `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-lane-04`. If the kickoff prompt does not say that it is on `main`, it is not committed: read its report, then copy its untracked files to the same paths **with their `.meta` files**, without captures, reports, hash lists, and `.blend1` files. Copy its `scripts/` to this task's `scripts/` and adapt them there. All older worktrees and Unity copies are read-only. The Owner has the `a-scene1-lane-04` copy open in Unity: do not close it, and do not copy its `Library/`.

### Task scope

**1. Yard gate, `S1_Closure_i`.** Old wooden boards of uneven width, height, and tone, one or two with leftover pale turquoise paint; a rusty corrugated sheet nailed over the rotten foot; two strap hinges; a chain with a padlock. Nothing can be seen through the gaps. It never opens. The old box keeps its collider and loses its renderer.

**2. Passage gate, `S1_GateLeaf`.** Folded sheet steel in a frame, washed-out blue paint, rust mainly at the foot and in single spots, one red-brown primer patch at the foot, three hinges, a sliding bolt and a handle on **both** faces. Rusty posts and head beam stand still; only the leaf turns, with its parts, on the existing `Hinge`. Key `G`, hinge place, and collider stay. **Today the open leaf (77°) cuts into the window of `S1_E2`:** its middle plane passes 1.5 cm from it, 0.82 m from the hinge. Open it only as far as every part, handle and bolt included, stays 2 cm clear, and at least 60°. The two gates must not look alike: only this one opens.

**3. `S5B_C01` all brick,** in the test scene only: every slot with `M_S1_PlasterInc_Blue_C01` gets the brick the house already has. Remove `S5B_C01_Cracks`. The unused material does not go into this delivery.

**4. Sunken doors.** Ground slopes along the doors, so sills vanish at one end. Raise seven doors as in `doors`; opening, leaf, frame, sill, surround, and awning move together. If something above is in the way, keep the top where it is, shorten the leaf, and report it. `S1_C2` also gets one worn concrete step (`step_S1_C2`), level, wider than the door, its foot in the ground, with chipped edges, a plain collider, and the grass around it kept.

**5. Unpainted ground.** Flat grey without any drawing in the lane images. Finish every area in `unpainted_ground_xy` like the ground next to it, with some dirt at the wall feet:

- *Passage gate:* three grounds meet here: the end of `S1_LaneLow`, the old strips `TERRAIN_District_Zones_LaneLowEdge` and `_LaneUpEdge` (y 36.6 to 36.9), and the start of `S1_LaneUp`, with a hard edge at x = 21.0. No band, line, or change of tone may remain.
- *Yard gate* and *beside `S5B_C03`*, the second visible in `house`.
- *Small:* six places the director found by scanning the images. Finish those a player can see; name the others in the report.

**6. Three small faults from the review of `A-SCENE1-LANE-04`.**

- *Beside the top step of the third stair* the 15 cm side of the filled notch looks like a dark pit. Let the concrete slope down to step 9 instead. No gap, and the player must not get stuck.
- *Head of the third stair:* the line between landing and lane is ruler-straight. Break it up: an irregular worn edge, patches running across it, visible step at most 1 cm.
- *Coral house `S5B_C03`:* add the two missing brick patches (`brick_patches_S5B_C03`) as in [approved_turn.jpg](../A-SCENE1-LANE-04/reference/approved_turn.jpg).

**7. Test scene,** only in the Unity copy: `Assets/Scene1Production/Scene1_LaneUp_R2.unity`, built like `Scene1_LaneUp_R1` with the same settings, keys, presets, and street states. Bake all reflection probes again.

**8. Captures.** JPG, 1440 × 810: the seven views; `iron` and `iron_back` also with the gate open; each of the other six raised doors from child height; the notch, the landing line, and `turn`. One contact sheet: approved picture, `Scene1_LaneUp_R1`, new. **Open every picture.** List what differs.

### Outputs

| Output | Path |
| --- | --- |
| Gates | new `src/build_scene1_gates_r1.py`, `blend/active/favela_scene1_gates_r1.blend` with `.report.json`, `Assets/Favela/Models/Scene1GatesR1/favela_scene1_gates_r1.fbx` with `.json` |
| Doors, step, ground, stair head | the three lane generators, `worn_lane.py`, `polyhouse.py`, and their outputs, changed in place (same file names) |
| Materials, textures | new `M_S1_*` and `T_S1_*` files in the existing `Scene1` folders. Use the project's own wood, metal, and concrete images; download nothing |

Copy new and changed assets back from the Unity copy **with their `.meta` files**.

### Do not change

- **All other doors, and the look of every door:** leaves, handles, and colors stay, and so do the meter boxes. The Owner will go through them when this quarter is finished.
- Every mesh, image, and material not named above; the older layout files; existing shaders; `M_B2_*` materials and FBX files of the old houses.
- Ground heights, except at the notch and the landing line. All other stair steps.
- Everything tracked on `main`, all earlier worktrees and Unity copies. Never open the repository's own Unity project.

**Non-goals:** no other house, market, or lot; no litter, handrail, graffiti, or signs; no light, camera, or gameplay change.

### Writable paths

The outputs above, the files copied from `A-SCENE1-LANE-04` within the limits above, `verification/A-SCENE1-LANE-05/scripts/**`, `captures/**`, new files in `data/`, and this `README.md` (append the report, do not change the brief). The Unity copy stays outside Git.

### Acceptance criteria

| # | Criterion | Check |
| --- | --- | --- |
| 1 | Repeatable | Two runs of each new or changed generator give the same mesh signature and the same images |
| 2 | Doors stand above the ground | All ten doors, visible ground from the sill front to 10 cm before it, every 5 cm **over the whole width**: sill top at least 3 cm above it at the seven raised doors, at least 1.5 cm at the other three, never more than 18 cm. `S1_C2`: the same for the step. Door positions within 1 cm of the data |
| 3 | No unpainted ground | Scan of all three lane images, 1 cm grid, points visible from above: flat means red, green, and blue within 0.012 of each other and at most 0.008 from the average of the 7 × 7 points around. 10 cm squares that are more than 80 % flat: none in the listed areas, except the hidden ones you name; beside `S5B_C03`, which is only 8 cm wide, use 2 cm squares. No old terrain strip visible in x 16.4 to 22.6, y 36.0 to 38.2 |
| 4 | Gates | Yard gate within 6 cm of the plane of the old box, no gap wider than 2 cm between the gates' posts and the walls. Passage gate: leaf turns with `G`, posts do not; over the whole swing, in steps of 5°, the leaf with its parts stays clear of walls, window, sills, and ground, and fully open by at least 2 cm. Give the open angle. Both colliders equal to `Scene1_LaneUp_R1` |
| 5 | House and patches | 0 triangles with blue material and no crack object on `S5B_C01`; both brick patches visible in `turn` |
| 6 | Stair head | 2 cm grid over x 15.8 to 16.8, y 47.2 to 48.8: no hole, visible step at the landing at most 1 cm, no rise above 18 cm. All other steps equal |
| 7 | Clean geometry | 0 overlapping coplanar pairs, 0 wrong-facing surfaces, 0 open gaps on new and changed parts |
| 8 | The rest stays | All other meshes, materials, images, and shaders equal to `A-SCENE1-LANE-04` |
| 9 | The scene builds and works | Build exit 0, 0 compile or shader errors, 0 missing materials, 0 Console errors in Play. Presets 1 and 2: home to lot and back; through the open passage gate both ways, left, middle, right; along both gates; over the step of `S1_C2` from three sides; the third stair up and down on both sides and over the notch: never stuck. Flood fill in both street states: 0 cells leave the map, with the passage gate closed and open |
| 10 | Limits | Both gates together 12,000 triangles. New images at most 2048 pixels a side; all of `Textures/Scene1` at most 48 MB (now 45). Evidence under 15 MB |
| 11 | Cost | Frame time at `yard`, `iron`, `house`, and `turn` against `Scene1_LaneUp_R1`, two rounds taking turns. Say so if one grows by more than 0.3 ms |
| 12 | Protected files | Hashes unchanged, `git status` shows only writable paths |
| 13 | The gates look real and differ, no band or bare ground, nothing flickers | **Owner only, in Play Mode** |

The limits in 2, 3, 4, 6, 10, and 11 are the director's assumptions. If one cannot be met, report the number instead of changing the look. Make sure that every check finds its parts by name: an empty check is not a pass. Run independent checks side by side, each once on the final scene. Run `tools/test_favela_res_families.py` once at the end and restore the report file it rewrites.

**Unity windows:** before each start wait until no `Unity.exe` with **this task's** project path is running, at most 60 seconds. Do not force-close Unity and do not delete its lock file. A run that hit an error window counts as not run.

### What the director measured

On the geometry dump and the images of `A-SCENE1-LANE-04`, not in Unity. Sill top above the ground, over the door width and up to 10 cm in front, in cm:

| Door | Now | After raising |
| --- | --- | --- |
| `S1_C2` | -2.7 to 8.9 | step front about 8 to 17.5 |
| `S1_E2` | -1.7 to 12.8 | 3.3 to 17.8 |
| `S1_C4` | -0.7 to 10.9 | 3.3 to 14.9 |
| `S1_E1` | -0.9 to 9.4 | 3.1 to 13.4 |
| `S1_A2` | 0.3 to 5.2 | 4.3 to 9.2 |
| `S1_C1` | -0.2 to 2.1 | 3.8 to 6.1 |
| `S1_C3` | 0.6 to 8.7 | 3.6 to 11.7 |
| `S1_E3`, `S1_A1`, `S1_D1` | 1.8 to 13.7, 2.2 to 5.7, 3.1 to 8.6 | unchanged |

### Report and stop condition

Append below this brief: the checkpoint fields from `docs/DEVELOPMENT_WORKFLOW.md`, results for criteria 1–12 with commands and numbers, every hidden or helper object added to the scene, every check that did not run, what differs from the pictures, and a short **Play Mode checklist in Turkish** with the exact folder for Unity Hub, the scene, and the keys.

**Stop there.** Do not commit, push, open a PR, merge, or delete anything. Keep the Unity copy until the Owner has walked it.
