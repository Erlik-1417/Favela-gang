# A-SCENE1-LANE-03 — Lower lane, second correction: stair concrete and one dent

## Implementation Brief (look approved by the Owner, 2026-12-27)

- **Task ID:** `A-SCENE1-LANE-03`
- **Developer role:** Developer A. Terminal Claude Code implements, the Claude desktop session directs and reviews, and the Owner judges in Play Mode.
- **Branch and workspace:** new worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-lane-03` on new branch `env/a-scene1-lane-03`, from the `main` commit named in the kickoff prompt.
- **Unity copy:** new, `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-lane-03\FavelaURPTest`
- **Relevant skills:** `favela-environment-build`, then `favela-unity-pipeline`

**Goal.** The Owner walked `A-SCENE1-LANE-02` and accepts it except for two things: both stairs look soft, "as if the texture had not loaded", and there is a dent in the ground beside the top step of the first stair. Correct only these two.

**Cause of the soft look (director's check).** The stairs use only `T_S1_ConcreteDetail_Grain`, which is almost plain grey. All stains and moss are vertex colours, blurred between mesh points 3 to 10 cm apart. Nothing is drawn between these two sizes. The last brief forbade new images for the stairs; **that limit is lifted.**

### Approved pictures

| Picture | View: position, look at (Blender metres), vertical angle |
| --- | --- |
| [approved_close.jpg](reference/approved_close.jpg) | `close`: (18.35, 17.55, 2.12), (19.75, 17.35, 1.72), 50° |
| [approved_stair1.jpg](reference/approved_stair1.jpg) | `stair1`, as in `A-SCENE1-LANE-02` |
| [approved_stair2_near.jpg](reference/approved_stair2_near.jpg) | `stair2_near`, as in `A-SCENE1-LANE-02`. Same concrete; the Owner saw it only on the first stair |
| [approved_corner.jpg](reference/approved_corner.jpg), today: [dent_now.jpg](reference/dent_now.jpg) | `corner`: (21.9, 14.35, 3.35), (21.0, 15.75, 2.32), 50° |

These are Blender drawings; the light in the game is warmer and darker. Match the concrete, not the light. **Do not copy these faults of the drawing:** the plain ground colour and the black area at the right (the roadworks trench, whose props are not drawn), and the thin dark slit that is left between the filled ground and the landing. [look_stair_concrete.py](../A-SCENE1-ROUTES-01/scripts/look_stair_concrete.py) drew them; `stairmat()` holds the sizes and strengths.

**Frame:** Blender metres, +X east, +Y north and uphill, +Z up. Unity position = `(-X, Z, -Y)`. If data and brief disagree, stop and report it.

### Starting point

`A-SCENE1-LANE-02` is in `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-lane-02`. If the kickoff prompt does not say that it is on `main`, it is not committed: read its report, then copy its untracked files to the same paths **with their `.meta` files**, without captures, reports, hash lists, and `.blend1` files. Copy its `scripts/` to this task's `scripts/` and adapt them there. The stair data stay [lane_stairs.json](../A-SCENE1-LANE-02/data/lane_stairs.json). All older worktrees and Unity copies are read-only.

### Task scope

**1. Concrete of both stairs.** Real detail at every size a child sees from 0.5 to 3 m away:

- *Steps:* irregular dark stains and pale worn areas of about 5 to 40 cm with clear edges, mottling from 1 mm to 10 cm, sand grain, and a few small pits of 3 to 10 mm in loose groups, never an even dot pattern. Moss and dirt stay where they are now, but broken up by the same detail.
- *Broken places:* coarse grey-brown concrete with single embedded stones of about 5 to 20 mm. No soft folds, no leather look, no mosaic. Greyer than now.
- Matte and dry, nothing shiny. No visible repeat within one stair.
- How you make it is your choice, for example images baked for each stair from its unrolled surface (the map coordinates already follow it), or shared images. Make it with the project's own generators; do not download anything.

**2. Shadow.** The stairs use a particle shader without a shadow pass, so the last delivery added two hidden copies (`S1_Stair1_Shadow`, `S1_Stair2_Shadow`, 43,576 triangles) that its report does not mention. Use a material that casts its own shadow, such as URP Lit, and remove both copies.

**3. Dent beside the first stair.** At x 20.95 to 21.45, y 15.30 to 15.65 the ground lies up to 22 cm below the landing (2.436). It was partly hidden under the old stair. Fill it, in the visible ground (`S1_Patch_1`) and in the walking ground (`TERRAIN_District_Zones` cut) alike:

- from x = 21.15 to 22.0 along y = 15.65: at most 2 cm below the landing, at most 1.5 cm above it;
- from x = 20.90 to 21.15: an even ramp between the ground there now (about 2.31) and that height;
- to the south it runs evenly into the present slope. Ground outside x 20.7 to 21.6, y 15.2 to 15.7 stays as it is;
- no slit wider than 1 cm between ground and stair along the south edge of the stair, x 20.7 to 21.6. If there is one farther west or east, report it.

**4. Test scene,** only in the Unity copy: `Assets/Scene1Production/Scene1_LaneLow_R3.unity`, built like `Scene1_LaneLow_R2`. Bake both reflection probes again.

**5. Captures.** JPG, 1440 × 810: `close`, `stair1`, `stair2_near`, `corner`, each beside its approved picture and beside the same view in `Scene1_LaneLow_R2`; `steps_1_child` and `stair` beside the last delivery. One contact sheet. **Open every picture.** List what differs.

### Outputs

Change the generators, `worn_lane.py`, the Unity build scripts, and their outputs in place (same file names). `M_S1_Stair` and `M_S1_StairBroken` may change or be replaced. New images: `T_S1_Stair*`. Copy new assets back from the Unity copy **with their `.meta` files**. Write the stair part so that the third stair of the lane can use it later; do not build that stair.

### Do not change

- The shape of the stairs, their broken places, crumbs, grass, and both walking surfaces. Only map coordinates and colours of the stair meshes may change.
- Every other mesh, `M_S1_*` material, and image; `FavelaTriplanarLitBroken.shader`; all houses.
- Everything tracked on `main`, all earlier worktrees and Unity copies. Never open the repository's own Unity project.

**Non-goals:** no third stair, litter, handrail, or graffiti; no light, camera, or gameplay change.

### Writable paths

The files copied from `A-SCENE1-LANE-02` within the limits above, the new images and materials, `verification/A-SCENE1-LANE-03/scripts/**`, `captures/**`, `data/**`, and this `README.md` (append the report, do not change the brief). The Unity copy stays outside Git.

### Acceptance criteria

| # | Criterion | Check |
| --- | --- | --- |
| 1 | Repeatable | Two runs of each changed generator give the same mesh signature and the same images |
| 2 | Shape stays | All points of both stairs and both `_Walk` surfaces equal to the last delivery; all other meshes, materials, and images equal |
| 3 | Detail is there | In `close`, contrast (standard deviation divided by mean of the linear brightness, slope removed, 5 × 5 pixel blocks) in the tread areas x, y, width, height = (250, 680, 300, 60), (760, 440, 280, 50), (60, 745, 400, 30), (380, 455, 220, 40), pixels from the top left. Average of the four ratios to `Scene1_LaneLow_R2` at least 1.6. The drawing reaches 1.4 to 2.2, on average 1.9 |
| 4 | Dent is filled | 2 cm grid over x 20.7 to 22.0, y 15.2 to 15.75, visible and walking ground: heights and slit as in scope 3, no rise above 18 cm in any direction, ground outside the area equal |
| 5 | Clean geometry | 0 overlapping coplanar pairs and 0 wrong-facing surfaces on the changed ground |
| 6 | The scene builds and works | Build exit 0, 0 compile or shader errors, 0 missing materials, 0 Console errors in Play. No `S1_Stair*_Shadow` object; both stairs cast and receive shadow |
| 7 | Walking | Presets 1 and 2: home to lot and back; both stairs up and down, left, middle, right; **new: over the filled place from four sides, and up and down the first stair along its south edge, y about 15.95 as soon as the body is past the corner of `S1_A1` at (20.2, 16.4)**. Never stuck. Flood fill in both street states: 0 cells leave the map |
| 8 | Limits | New images at most 2048 pixels a side; all of `Textures/Scene1` at most 34 MB. Evidence under 15 MB |
| 9 | Cost | Frame time at `low_start`, `low_lane`, `low_back`, `stair` against `Scene1_LaneLow_R2`, two rounds taking turns. Say so if one grows by more than 0.2 ms |
| 10 | Protected files | Hashes unchanged, `git status` shows only writable paths |
| 11 | The stairs look like old concrete up close, nothing flickers | **Owner only, in Play Mode** |

The limits in 3, 4, 8, and 9 are the director's assumptions. If one cannot be met, report the number instead of changing the look. Make sure that every check finds its parts by name: an empty check is not a pass. Run independent checks side by side, each once on the final scene. Run `tools/test_favela_res_families.py` once at the end and restore the report file it rewrites.

**Unity windows:** before each start wait until no `Unity.exe` with this project path is running, at most 60 seconds. Do not force-close Unity and do not delete its lock file. A run that hit an error window counts as not run.

### Report and stop condition

Append below this brief: the checkpoint fields from `docs/DEVELOPMENT_WORKFLOW.md`, results for criteria 1–10 with commands and numbers, **every hidden or helper object added to the scene**, every check that did not run, what differs from the pictures, and a short **Play Mode checklist in Turkish** with the exact folder for Unity Hub, the scene, and the keys.

**Stop there.** Do not commit, push, open a PR, merge, or delete anything. Keep the Unity copy until the Owner has walked it.
