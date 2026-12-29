# A-SCENE1-CORNER-01 — Scene 1 production, test corner with real models and textures

## Implementation Brief (Look approved by the Owner, 2026-12-25)

- **Task ID:** `A-SCENE1-CORNER-01`
- **Developer role:** Developer A. Terminal Claude Code implements, the Claude desktop session directs and reviews, and the Owner judges the result in Play Mode.
- **Branch and workspace:** new worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-corner-01` on new branch `env/a-scene1-corner-01`, from the `main` commit named in the kickoff prompt. Run `git status --short --branch` and `git lfs pull` first.
- **Unity copy:** `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-corner-01\FavelaURPTest`. Make it from the new worktree's Unity project. You may seed `Library/` from `%LOCALAPPDATA%\Temp\favela-stageb-terrain-01\FavelaURPTest\Library`.
- **Relevant skills:** `favela-environment-build`, then `favela-unity-pipeline`

**Goal.** Turn one corner of the grey mockup into real, textured houses and a worn lane. The Owner walks it inside the ninth mockup. If the corner is approved, it becomes the pattern for the other 24 new buildings and all narrow lanes, so build the wall, opening, and lane tools to be reused.

### Owner decisions this depends on

1. The grey mockup stage is closed on layout revision 10. Positions, heights, and walkable widths do not change.
2. The houses look like the approved pictures. The Owner asked for no change to them.
3. The first lane was too tidy. It must feel **broken, patched, and lived in**, after a photo of a real lane. The second version is approved.
4. Shading and flicker are tuned later, when more houses are textured. Until then the Owner's test values apply (see task 6).
5. The sidewalk of the main street stays without crack lines. The cracks in this brief are only for the narrow lanes. The director told the Owner so and the Owner approved.

### Approved look

| View | Picture |
| --- | --- |
| Coming up the stair | [approved_stair.jpg](reference/approved_stair.jpg) |
| Door of the slanted house | [approved_top.jpg](reference/approved_top.jpg) |
| Lane, close | [approved_road.jpg](reference/approved_road.jpg) |
| Lane, ahead | [approved_lane.jpg](reference/approved_lane.jpg) |
| Looking back | [approved_back.jpg](reference/approved_back.jpg) |
| Roofs, from above | [approved_from_above_old_ground.jpg](reference/approved_from_above_old_ground.jpg), **for the roofs only**: it still shows the rejected clean ground |

These are Blender Cycles drawings, not production assets. Match materials, colors, wear, and composition, not the exact light: the scene keeps the Stage B1 light. The light grey buildings are not designed yet and stay grey. The mannequin only shows scale.

### Data

- [data/corner_layout.json](data/corner_layout.json): the four new houses (polygons, wall bands, every opening with its size, frame, leaf, grille, shutters, surround, awning), starting colors in linear RGB, the lane area, and the six camera views.
- [data/c02_door_materials.obj](data/c02_door_materials.obj): the slanted house with the approved door move, one group per object, `usemtl` = material of the approved house. The geometry is the same as `c02_door.obj` of the ninth mockup.
- [look_corner.py](../A-SCENE1-ROUTES-01/scripts/look_corner.py) and [look_corner_road.py](../A-SCENE1-ROUTES-01/scripts/look_corner_road.py) drew the pictures. Function `houses()` holds the exact numbers of roofs, slabs, pipes, meters, tanks, and cables. **Where this brief is silent, these scripts are the reference.** Do not ship their meshes as they are: they contain overlapping and touching boxes.

**Frame:** Blender metres. +X is east, +Y is north and uphill, +Z is up. Unity position = `(-X, Z, -Y)`. If the data disagrees with this brief, stop and report it.

### Starting point

The ninth mockup is not committed. Its report and scripts are in:

`C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-mockup-09\verification\A-SCENE1-MOCKUP-09\`

Read the report, then copy what you need into this task's `scripts/` and adapt it there. The street and the gates come from `street_surface.obj` and `gates.obj` in `verification/A-SCENE1-MOCKUP-08/data/`. All earlier worktrees and Unity copies are read-only: do not edit, clean, or delete them. The Owner may have one open, so do not close Unity or copy its `Library/`.

### Task scope

**1. Four new houses, in Blender.** Real openings with depth, frames, glass, sills, and leaves. No interiors, and no door opens. Use one object per part, as for the existing houses (`_Structure`, `_Walls`, `_Openings`, `_Roof`, `_Details`).

| House | Look | Must have |
| --- | --- | --- |
| `S1_E3`, long house | The oldest. Faded turquoise plaster on both floors, a darker band at the foot, fallen plaster that shows brick | White window surrounds, maroon metal door with a sheet awning, grilles on the ground floor, some white shutters above, a small high window in the blank south wall. Roof: 0.75 m parapet, blue tank, washing line |
| `S1_C3`, small house | Ground floor in dirty off-white with a blue band; the later upper floor is bare cement render | Plank door, grille, green shutters on the projecting upper room, concrete brackets under it. Roof: tank, column stubs with bars |
| `S1_E2`, unfinished house | The newest. Raw brick between concrete columns and beams | Concrete lintels, a rough cement coat at the foot that climbs with the stair, column stubs with bars, a piece of unfinished brick parapet |
| `S1_E1`, stair house | Faded sage plaster | Grey metal door, grille, wooden frames, sloping sheet roof, downpipe |

The passage side of `S1_E2` and the street side of `S1_E1` are not in the pictures. Build them from the data in the same materials.

**2. Slanted house `S5B_C02`.** Bring in the groups of `c02_door_materials.obj` with the materials the house has in R10. Add the filler `S1_Joint_E3_C02` in cement render. This is a new versioned variant: the approved source, its FBX, and its materials stay as they are.

**3. Lane, stair, and wall foot.** The area is `lane.rect_xy` in the data file, as far as the player can see it between the houses.

- Keep the approved composition: concrete poured in pieces with different tones, hand-trowelled patches, broken places with stones showing, one long crack and a few short ones, wet trail and small puddles, dirt and sparse grass along the walls. `look_corner_road.py` is deterministic and paints color, roughness, and height. You may export its maps as the starting point.
- The stair `S1_STAIR_2` keeps its steps and collider. Its surface gets dirt and old repairs. The jagged ground on both sides of the steps becomes smooth concrete ramps, as in the script.
- Remove the old ground inside the area, renderer and collider, so that nothing lies double. Blend the border into the grey ground outside.
- **Walking surface:** a separate smooth collider without a renderer, which is the visible height smoothed over 0.4 m. The child must not stumble over patches or cracks, and feet must not sink or float.
- Keep unique lane maps and tiling detail textures apart, so that the next lane needs only new unique maps. No text and no repeated pattern.

**4. Materials in Unity.** New materials `M_S1_*` in `Assets/Favela/Materials/Scene1/`.

- Walls use the existing `FavelaTriplanarLit.shader`. Start from the matching `M_B2_*` material and change the tint and wear toward the pictures. `looks_linear_rgb` gives the drawing's colors.
- Rising damp reads a ground height map that was baked for the old layout. Bake a new one for this corner, and use it only in `M_S1_*` materials. That includes copies for the plaster of `S5B_C02`.
- The lane uses standard `URP/Lit` with detail maps if that is enough. If not, write one new lane shader with the same passes as the two existing ones, including `DepthNormals`, and say why.
- Puddles would otherwise mirror only the sky and glow. Use one baked reflection probe for the lane. Do not change the URP asset for it.
- Existing materials, textures, and shaders are not edited.

**5. Test scene, only in the Unity copy.** `Assets/Scene1Production/Scene1_Corner_R1.unity`, built like the ninth mockup, with these differences:

- Existing houses keep their R10 materials instead of the flat grey. The ground outside the corner, the street, and the new houses that are not designed yet stay grey.
- In the corner, hide the renderers of `S1_E1`, `S1_E2`, `S1_E3`, `S1_C3`, `S1_Projection_S1_C3`, their `_Openings` cards, the mockup's `S5B_C02` parts with `S5C_Edge_C02_Structure` and `S1_Joint_E3_C02`, and the yellow disc `S1_Spot_2`. **Their mesh colliders stay** and do the collision for the new models. The new models have no colliders of their own.
- `S1_Joint_C3_C03`, `S1_Joint_E3_C01`, and `S1_IronGate_e3_threshold` get cement. The gate `S1_Closure_i` gets dark painted sheet metal.
- Child and adult presets, keys, the father's call, and both street states work as before.

**6. Picture settings, only in the Unity copy.** MSAA 4x and SMAA High as in the ninth mockup. `ScreenSpaceAmbientOcclusion` in `FavelaURP_Renderer_StageB1.asset` active, with `Method` = Interleaved Gradient and `Falloff Distance` = 10. All other values stay. Do not tune further, and never change the repository's settings. The file in the ninth copy may still hold older values, so set them here yourself.

**7. Captures.** JPG, 1440 × 810, from the six `views` of the data file with the player camera's anti-aliasing. Put each beside its approved picture in one contact sheet. **Open every one and compare it yourself.** List what still differs.

### Outputs

| Output | Path |
| --- | --- |
| Generator | `src/build_scene1_corner_r1.py`, and the reusable wall and opening tools in the new module `src/favela_res/polyhouse.py` |
| Blender source and report | `blend/active/favela_scene1_corner_r1.blend`, `.report.json` |
| Model pair | `unity/FavelaURPTest/Assets/Favela/Models/Scene1CornerR1/favela_scene1_corner_r1.fbx`, `.json` |
| Materials, textures | `Assets/Favela/Materials/Scene1/`, `Assets/Favela/Textures/Scene1/` in the same project, and a new shader only if task 4 needs it |

Import in the Unity copy, then copy the new assets back into the worktree **with their `.meta` files**, so the GUIDs stay. There is no tracked scene in this task. It follows when the whole route is ready.

Limits (director's assumptions; report the real numbers and say so if one hurts the look): 60,000 triangles for the four houses together, 40,000 for the visible lane, 10 MB for all new PNG files, because PNGs are not in Git LFS here.

### Writable paths

- The new files and folders in the table above, with their `.meta` files
- `verification/A-SCENE1-CORNER-01/scripts/**`, `captures/**`, and new files in `data/`
- This `README.md`: append the report below the brief. Do not change the brief.
- The new Unity copy, which stays outside Git

### Protected inputs

Everything else in the repository, including all existing files in `src/`, `blend/`, `unity/**`, and `docs/`, the two data files, `reference/`, and the other `verification/` folders. Also all earlier worktrees and Unity copies. Never open the repository's own Unity project for this task.

### Non-goals

No other house, lane, or street. No buckets, baskets, planks, plant pots, signs, or other loose things: they come with the last package. No light change, no father or gameplay work, no change to the child's size, speed, or camera. No tuning of anti-aliasing or ambient occlusion.

### Acceptance criteria

| # | Criterion | Check |
| --- | --- | --- |
| 1 | The generator is repeatable | Two runs give the same mesh signature (`tools/blend_signature.py`) |
| 2 | Houses match the data | Outer walls within 0.02 m of the polygons, all 23 openings within 0.02 m, `S5B_C02` groups equal to the OBJ within 0.001 m. Only sills, surrounds, grilles, shutters, slabs, awnings, roofs, pipes, and meters stand out, at most 0.15 m below 2.2 m above the ground |
| 3 | Clean geometry | 0 coplanar overlapping face pairs (`src/favela_res/zfix.py`), 0 faces turned the wrong way, 0 open gaps between a house and its neighbor from eye height |
| 4 | Limits | Triangles, texture sizes, and PNG total reported against the limits |
| 5 | The scene builds and opens | Batch build exits 0, 0 compile errors, 0 missing materials or pink surfaces, 0 Console errors in the Play Mode run. Count the known `UnityEditor.Search` startup exception separately |
| 6 | One ground only | On a 5 cm grid over the walkable lane, a ray that starts 1.0 m above the visible ground and goes down hits the smooth collider, the stair, or the stoop of `S5B_C02` first. There is no hole and no second ground. Visible height minus collider within ±0.02 m on the lane |
| 7 | The walk still works | Presets 1 and 2: home to the lot and back, onto the stoop of `S5B_C02`, and along both walls of the lane, never stuck. Flood fill in both street states: 0 cells leave the map |
| 8 | Picture settings | Read back in Play Mode: MSAA 4, SMAA High, ambient occlusion active with the two values of task 6 |
| 9 | Cost | Frame time and draw calls at the six views, compared with the ninth mockup on the same machine. No limit, only numbers |
| 10 | Protected files | Every file that existed under `src/`, `blend/`, and `unity/` before has the same hash after. `git status` shows only the writable paths |
| 11 | The corner looks like the approved pictures, feels lived in, and the flicker is acceptable | **Owner only, in Play Mode** |

Run each check once on the final scene. If one fails, fix it, then rerun it and any other that the fix can affect. Run independent checks side by side. Run `tools/test_favela_res_families.py` once at the end, because a module is added to the package, and restore the report file it rewrites. If a criterion fails because the plan is wrong, keep the plan's values and report the numbers.

### What the director already measured

On the geometry dump of the ninth mockup, not in Unity: [check_corner.py](../A-SCENE1-ROUTES-01/scripts/check_corner.py), results in [check_corner_output.txt](../A-SCENE1-ROUTES-01/check_corner_output.txt).

- House polygons are the same as in the mockup. All doors are where the Owner walked past them.
- Four windows have another height than their mockup cards, and one window is new. The approved pictures show them so. The data file is right.
- The awning of `S1_E3` leaves 2.28 m above the ground.
- The painted lane relief goes from −3.4 to +4.0 cm. Smoothed over 0.4 m, the walking surface stays within 2 cm of it.
- Parapets, tanks, and column stubs rise above the mockup's houses. The two hillside views from the lot look the other way, so the corner cannot block them.

### Report and stop condition

Append below this brief: the checkpoint fields from `docs/DEVELOPMENT_WORKFLOW.md`, results for criteria 1–10 with commands and numbers, every check that did not run, what still differs from the approved pictures, anything added beyond this brief, and a short **Play Mode checklist in Turkish** with the exact folder to add in Unity Hub, the scene to open, and the keys.

**Stop there.** Do not commit, push, open a PR, merge, or delete anything. The Unity copy must stay in place until the Owner has walked it.

---

## Implementation report (2026-12-25)

**Task ID:** A-SCENE1-CORNER-01
**Developer role:** Developer A, implementation agent (terminal Claude Code)
**Branch and workspace:** `env/a-scene1-corner-01` from `59b7af4`, worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-corner-01`. Nothing is committed.
**Modified files:** no existing file except this README (report appended).
**Output assets:** the paths in the Outputs table, all present. The new assets have their `.meta` files from the Unity copy. No new shader: `URP/Lit` with detail maps was enough for the lane.
**Visual evidence:** [contact_sheet.jpg](captures/contact_sheet.jpg) (left: Unity, right: approved), six views and four close-ups in [captures/](captures/)
**Approval requirements:** the Owner's Play Mode decision (criterion 11), then explicit approval to commit.

### Validation results (automated)

Commands run in Git Bash from the worktree. `S` = `verification/A-SCENE1-CORNER-01/scripts`.

| # | Result | Numbers | Command, evidence |
| --- | --- | --- | --- |
| 1 | Pass | Two runs: same signature (SHA-256 `5e5f138d…`), all seven PNGs byte-identical | generator twice, `tools/blend_signature.py`, `cmp` |
| 2 | Pass | Plan corners within 7.1 mm. Brick skin of `S1_E2` is inset 20 mm, as the data says; other walls 0 mm. 23 of 23 openings within 2 mm. `S5B_C02` groups equal to the OBJ (0.0000 mm). Farthest part below 2.2 m: 0.125 m (meter glass) | `S/check_geometry.sh`, [check_match.txt](data/check_match.txt) |
| 3 | Pass for the new parts, see note | 0 coplanar pairs with a new part. 0 wrong-facing first hits on new parts and 0 rays into a house, from 828,000 rays at 276 eye points | [check_overlap.txt](data/check_overlap.txt), [check_facing.txt](data/check_facing.txt) |
| 4 | Within limits | Four houses 13,254 of 60,000 triangles. Visible lane with stair and grass 37,273 of 40,000. PNG 9.39 of 10 MB. Lane maps 1520 x 3120 | [report.json](../../blend/active/favela_scene1_corner_r1.report.json) |
| 5 | Pass | Build exit 0, 0 compile errors, 0 unmapped or missing materials, 0 shader errors, 0 Console errors in Play. The known `UnityEditor.Search` exception: 1 per run, not counted | `S/run_unity.sh build`, [build_report.txt](data/build_report.txt) |
| 6 | Pass, see note | 19,876 rays, 0 holes, 0 old ground under the lane. Visible minus walking height -1.00 to +1.00 cm | line `CRITERION 6` in the build report |
| 7 | Pass | Presets 1 and 2: home to lot and back (74 m), stoop of `S5B_C02`, both lane walls up and down, never stuck. Flood fill, both street states: 0 cells leave the map | `S/run_unity.sh play walk,stoop,walls`, `S/run_unity.sh net`, `data/play_*.txt`, [net_report.txt](data/net_report.txt) |
| 8 | Pass | Read back in Play Mode: MSAA 4, SMAA High, ambient occlusion active, Interleaved Gradient, Falloff 10 | `S/run_unity.sh window aa,views,cost`, [play_aa.txt](data/play_aa.txt) |
| 9 | Numbers only | Table below | [play_cost.txt](data/play_cost.txt), [play_cost_baseline.txt](data/play_cost_baseline.txt) |
| 10 | Pass | 0 changed or missing files under `src/`, `blend/`, `unity/`, in this worktree and in the main clone. `git status` shows only writable paths | `S/hashes.sh before`, `after` |

`tools/test_favela_res_families.py` ran once: exit 0. The tracked report file was restored; a copy of the new result is in `data/families_test_result.json`.

**Notes**

- **Criterion 3.** 13 rays hit back faces inside the supplied `S5B_C02_Walls`. 62 coplanar pairs lie within or between the existing houses' own parts. Both come from approved geometry and were not touched.
- **Criterion 6.** 456 rays first hit a doorstep of the existing houses C01 and C03. The criterion does not name these steps. They are existing R10 geometry and stay walkable.
- **Criterion 7.** The first wall walk stopped six times. The same lines stopped at the same places in the rebuilt ninth mockup: they cut across house corners and side steps. The final lines run 0.1 m inside the outermost reachable cells and leave out the side steps. All eight walks then passed.

**Cost**, median frame time in the Editor's Game view, 1440 x 810. The ninth mockup was rebuilt in the same copy (geometry identical to the original dump) and measured **with the same picture settings, ambient occlusion on**. The Owner's Unity was open during both runs.

| View | Ninth mockup | Corner | Draw calls before | Draw calls now |
| --- | --- | --- | --- | --- |
| road | 2.83 ms | 4.57 ms | 584 | 1003 |
| stair | 2.81 ms | 5.00 ms | 576 | 1022 |
| top | 2.75 ms | 4.78 ms | 287 | 490 |
| lane | 2.82 ms | 5.04 ms | 792 | 1227 |
| back | 2.99 ms | 5.28 ms | 2337 | 3008 |
| over2 | 2.81 ms | 4.53 ms | 614 | 960 |

The increase includes the R10 materials that all existing houses now show again, not only the corner.

### Close-ups, 0.5 m from the surface

| Capture | Honest finding |
| --- | --- |
| [Turquoise wall of S1_E3](captures/close_turquoise_S1_E3.jpg) | **Soft.** The plaster grain is blurry and flat at this distance. No visible repeat. The thin side of the door surround shows a rope-like pattern |
| [Brick of S1_E2](captures/close_brick_S1_E2.jpg) | **Good.** Joints and brick faces stay sharp. The brick surface itself is slightly soft |
| [Plaster of S5B_C02](captures/close_plaster_S5B_C02.jpg) | **Blurry and flat**, the weakest of the four. The black chips on door and frame look blocky |
| [Patched lane, looking down](captures/close_lane_down.jpg) | **Slightly soft**, but not flat: crack, patch edge and stones read well. No visible repeat |

No texture was replaced. The two plaster findings come from the existing plaster textures, which all plaster houses share.

### What still differs from the approved pictures

1. **Light.** The scene light is warmer and darker. White walls look cream and sunlit brick looks orange. New tints lean to the cool side to compensate partly.
2. **The slanted house is orange-brown, not yellow.** These are its R10 materials, as the brief asks.
3. **Fallen plaster** has softer, rounder edges, and the patches are not in exactly the same places. The existing shader draws them from noise; only scale and amount can be set.
4. **Puddles** are darker and reflect less bright sky.
5. **A dark wedge beside the stoop of `S5B_C02`.** West of x = 8.0 the ground lies outside `lane.rect_xy`, so it stays grey and looks almost black in the shade. It shows in the views `top` and `road`. The next brief could extend the area.
6. Rust on the sheet roof is stronger and in rounder spots. The crack on the left in `road` is fainter.
7. The plaster relief is weaker than in the drawings.

### Added or decided beyond the brief

- Two tiling concrete detail maps for all lanes, one rust map for sheet roofs, and small grass tufts (from the drawing script).
- All parts of `S5B_C02` have their own material slots (`S1_C02_*`), so its R10 materials stay separate from the new houses.
- The bases that the mockup adds under the moved street houses use `M_B2_Foundation` instead of mid grey.
- The lane is brightened in its colour map, because of the darker scene light.
- The old ground beside the ramps runs into them over 0.45 m, so no step remains.
- `scripts/look.sh` runs generator, build, captures and contact sheet in one go.

### Unperformed checks

- No manual keyboard-and-mouse Play Mode. That is the Owner's part, and so are flicker in motion and criterion 11.
- The father's call and the keys were not tested again. Their code is the ninth mockup's; the route walks only confirmed 0 unwanted texts.
- The scripted walks ran in the roadworks state. The finished street was checked by flood fill only.
- No standalone player build, so the frame times are Editor numbers.

### Known limitations

- During work, some capture runs ended with a Unity crash on exit, after the results were written. The final runs ended with exit 0.
- The test scene and the reflection probe exist only in the Unity copy.

### Play Mode kontrol listesi (Owner)

1. Unity Hub'da **Add > Add project from disk** ile şu klasörü ekle: `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-corner-01\FavelaURPTest`
2. Unity 6000.3.12f1 ile aç. `Assets/Scene1Production/Scene1_Corner_R1.unity` sahnesini aç ve Play'e bas.
3. Tuşlar: `WASD` yürü, fare ile bak, `Shift` koş, `1` çocuk, `2` yetişkin, `3` göz kontrolü, `G` geçidin kapısı, `K` yol çalışması / bitmiş sokak, `R` baştan başla, `Esc` fareyi bırak.
4. Evden arsaya yürü, merdiveni çık. Köşe onaylı resimlere benziyor mu, yaşanmış duruyor mu?
5. Dar yolda iki duvarın dibinden yürü. Çocuk takılıyor mu, ayakları yere batıyor ya da havada kalıyor mu?
6. Eğik evin kapı basamağına çık. Yanındaki koyu zemin seni rahatsız ediyor mu?
7. Duvarlara çok yaklaş. Turkuaz ve turuncu sıva yakından bulanık geliyor mu?
8. Yürürken pencere demirlerine, tellere ve sac çatıya bak. Titreşim kabul edilebilir mi?
9. `K` ile sokağı değiştir, babanın seslenişini dene. Eskisi gibi çalışıyor mu?
