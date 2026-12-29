# A-SCENE1-LANE-01 — Scene 1 production, lower part of the narrow lane

## Implementation Brief (look approved by the Owner, 2026-12-27)

- **Task ID:** `A-SCENE1-LANE-01`
- **Developer role:** Developer A. Terminal Claude Code implements, the Claude desktop session directs and reviews, and the Owner judges in Play Mode.
- **Branch and workspace:** new worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-lane-01` on new branch `env/a-scene1-lane-01`, from the `main` commit named in the kickoff prompt.
- **Unity copy:** new, `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-lane-01\FavelaURPTest`
- **Relevant skills:** `favela-environment-build`, then `favela-unity-pipeline`

**Goal.** Finish the lane from the foot of the first stair to the approved test corner, in the same quality: five new houses, new plaster on two existing houses, and about 19 m of dry, patched lane. [Map](reference/package_map.jpg): orange is this task, light orange the two existing houses (`A`), green the finished corner. Blue comes later.

### Owner decisions

1. The test corner (`A-SCENE1-CORNER-04`) is approved and is the pattern: photo plaster, sharp broken edges with a thin grey cement ring, thin wall cracks, and **dry** ground. No puddles, nothing wet or shiny.
2. The new houses look like the pictures below.
3. `NEW_W1` and `NEW_W2` keep their shapes and main colors. Only their plaster is renewed.
4. Positions, heights, and walkable widths stay as in layout revision 10.

| View (`views` in the data file) | Approved picture |
| --- | --- |
| `start`, foot of the first stair | [approved_start.jpg](reference/approved_start.jpg) |
| `lane`, going up | [approved_lane.jpg](reference/approved_lane.jpg) |
| `back`, looking back | [approved_back.jpg](reference/approved_back.jpg) |
| `end`, arriving at the test corner | [approved_end.jpg](reference/approved_end.jpg) |

These are Blender drawings. Match materials, colors, wear, and composition, not the exact light or the exact outline of each broken place.

### Data

- [data/lane_low_layout.json](data/lane_low_layout.json), same format as `corner_layout.json`: walls, bands, all 19 openings, linear colors, lane area, lane paint (pours, patches, broken places, cracks), and five views. `over` has no approved picture: use it to check the roofs.
- [look_lane_low.py](../A-SCENE1-ROUTES-01/scripts/look_lane_low.py) drew the pictures. Function `houses()` holds the numbers for roofs, slabs, brackets, pipes, meters, tanks, and cables. **Where this brief is silent, the script is the reference.** Do not ship its meshes: its boxes overlap and touch.

**Frame:** Blender metres, +X east, +Y north and uphill, +Z up. Unity position = `(-X, Z, -Y)`. If data and brief disagree, stop and report it.

### Starting point

The approved corner is in `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-corner-04`. If the kickoff prompt does not say that it is on `main`, it is not committed: read its report, then copy its untracked files to the same paths **with their `.meta` files**, without captures, reports, and hash lists. Copy its `scripts/` to this task's `scripts/` and adapt them there.

All older worktrees and Unity copies are read-only. The Owner may have one open: do not close Unity, and do not copy its `Library/`.

### Task scope

**1. Five new houses,** built with `src/favela_res/polyhouse.py`, one object per part as in the corner. Real openings with depth. No interiors, and no door opens.

| House | Look |
| --- | --- |
| `S1_A1`, foot of the stair | Low old house. Faded blue plaster with a darker blue foot, green metal door with white surround, meter, sloping rusty sheet roof |
| `S1_D0`, beside iron gate `a` | Raw brick with a cement splash coat at the foot, sheet roof |
| `S1_D1` | Ground floor in faded coral with a dark red foot, white surrounds, plank door with sheet awning. The brick room above was added later and leans over the lane on concrete brackets |
| `S1_A2` | Cream plaster on both floors, green foot, blue metal door, green shutters on the projecting room. Roof: parapet (lower on the north side, under the roof edge of `S1_E1`), tank, washing line |
| `S1_C4`, beside passage gate `d` | Faded pink plaster over a grey cement foot, white window frames, tank, column stubs with bars |

**2. Existing houses `NEW_W1` and `NEW_W2`.** New `M_S1_*` plaster materials with the broken-edge shader, assigned in the test scene to the plaster slots listed in the data file. Add wall cracks on their lane side. Their meshes, FBX files, and `M_B2_*` materials stay as they are, and so do their brick, doors, and windows.

**3. Lane ground.** Area `lane.rect_xy` without `lane.without_rect_xy`, as far as the player can see it, up to gate `d`. Same method as the corner: color, relief, one visible ground, a smooth collider without a renderer, sparse grass at the walls, and the old ground removed inside. `S1_STAIR_1` keeps its steps and collider and gets the worn look of the second stair.

**4. No visible joint.** The finished corner fades to flat grey at its south and east edge (y = 32.4, x = 15.6). There both grounds must run into each other in color, relief, and height. For this you may change `S1_Lane`, `S1_Lane_Walk`, and the two `T_S1_Lane_*` images **within 1.2 m of these two edges**.

**5. Crack ends.** Cracks in the ground taper out, in the new lane and in the corner. In the corner, only the blunt ends at the former puddles 2 and 3 change.

**6. Small parts, material only:** gate `a` rusty iron; wall `b` brick with dark bars; gate `d` painted sheet metal like gate `i`; `S1_Joint_C4_W2` cement.

**7. Test scene,** only in the Unity copy: `Assets/Scene1Production/Scene1_LaneLow_R1.unity`, built like `Scene1_Corner_R4` with the same picture settings, keys, presets, and street states. Hide the renderers of the grey boxes `S1_A1`, `S1_A2`, `S1_D0`, `S1_D1`, `S1_C4`, of `S1_Projection_S1_D1` and `S1_Projection_S1_A2`, of their `_Openings`, and the yellow disc `S1_Spot_1`. **Their mesh colliders stay**; the new models have none. Decide with a number whether one baked reflection probe still serves the longer lane.

**8. Captures.** JPG, 1440 × 810: the five new views, a close view of the joint from adult and child height, and the six old corner views. One contact sheet, new views beside the approved pictures and old views beside the fourth delivery. **Open every picture.** List what differs.

### Outputs

| Output | Path |
| --- | --- |
| Generator | `src/build_scene1_lane_low_r1.py`; reusable lane tools in the new module `src/favela_res/worn_lane.py`. Change the corner generator only for items 4 and 5 |
| Blender source and report | `blend/active/favela_scene1_lane_low_r1.blend`, `.report.json` |
| Model pair | `Assets/Favela/Models/Scene1LaneLowR1/favela_scene1_lane_low_r1.fbx`, `.json` |
| Materials, textures | new `M_S1_*` and `T_S1_LaneLow_*` files in the existing `Scene1` folders. Existing `M_S1_*` materials may be used but not changed. Rising damp needs its own ground height map for this area |

Import in the Unity copy, then copy the new assets back **with their `.meta` files**.

### Do not change

- `FavelaTriplanarLitBroken.shader`, `T_S1_BreakNoise.png`, and `T_S1_BreakCells.png`. They hold the approved outlines of the corner. **Do not generate the two images again for the new houses**: use them as they are.
- Everything else tracked on `main` and everything else copied from the corner, all earlier worktrees and Unity copies. Never open the repository's own Unity project.

**Non-goals:** no loose things (pots, buckets, signs), no other house or ground, no light, anti-aliasing, ambient occlusion, camera, or gameplay change. The sides of `S1_A1` and `S1_D0` that face the main street have no openings in the layout. Build them plain; they are designed with the main street.

### Writable paths

The outputs above, the files copied from the corner within the limits above, `verification/A-SCENE1-LANE-01/scripts/**`, `captures/**`, new files in `data/`, and this `README.md` (append the report, do not change the brief). The Unity copy stays outside Git.

### Acceptance criteria

| # | Criterion | Check |
| --- | --- | --- |
| 1 | Repeatable | Two runs of each generator give the same mesh signature and the same images |
| 2 | Houses match the data | Outer walls and all 19 openings within 0.02 m. Below 2.2 m above the ground nothing stands out more than 0.15 m |
| 3 | Clean geometry | 0 overlapping coplanar pairs, 0 wrong-facing surfaces, 0 open gaps between neighbors from eye height. Measure the distance of crack strips **near the strip, not from the scene origin**: rounding there gave the false alarm on `S1_E1` |
| 4 | No joint | Along the shared edges: height step at most 0.5 cm. Average color of 0.5 m squares on both sides differs by at most 8 of 255 |
| 5 | The corner stays | Its houses, slanted house, wedge, wall materials, shader, and break images are byte-equal or have equal meshes. `T_S1_Lane_*` changed only within 1.2 m of the two edges and 0.6 m around the corrected crack ends. The six old views show no other change except what the new houses and materials cause: name each object |
| 6 | One ground only | 5 cm grid: no hole, no second ground. Visible ground and walking surface at most 2 cm apart on open ground. Smoothness of the new lane at most 128 of 255 |
| 7 | The scene builds and works | Build exit 0, 0 compile or shader errors, 0 missing materials, 0 Console errors in Play. Presets 1 and 2: home to lot and back, along both walls of the new lane, through gate `d`: never stuck. Flood fill in both street states: 0 cells leave the map |
| 8 | Limits | Houses 60,000 and visible lane 45,000 triangles. New images at most 10 MB, all images in `Textures/Scene1` at most 26 MB. Evidence under 15 MB |
| 9 | Cost | Frame time at `start`, `lane`, `back`, and the old view `lane`, against `Scene1_Corner_R4` on the same machine. Say so if one grows by more than 1 ms |
| 10 | Protected files | Hashes unchanged, `git status` shows only writable paths |
| 11 | The lane looks like the pictures, the joint is invisible, nothing flickers | **Owner only, in Play Mode** |

The limits in 3, 4, 5, 8, and 9 are the director's assumptions. If one cannot be met, report the number instead of changing the look. Make sure that every check finds the new parts by name: an empty check is not a pass. Run independent checks side by side, each once on the final scene. Run `tools/test_favela_res_families.py` once at the end and restore the report file it rewrites.

### What the director measured

On the geometry dump of the fourth corner delivery, not in Unity: polygons equal the approved layout; all 19 openings lie on their mockup cards within 0.5 cm; awning of `S1_D1` 2.22 m and projecting rooms at least 2.55 m above the ground; lane relief −3.4 to +3.5 cm; visible ground against its 0.4 m average −2.0 to +1.8 cm, so criterion 6 is tight.

### Report and stop condition

Append below this brief: the checkpoint fields from `docs/DEVELOPMENT_WORKFLOW.md`, results for criteria 1–10 with commands and numbers, every check that did not run, what differs from the pictures, and a short **Play Mode checklist in Turkish** with the exact folder for Unity Hub, the scene, and the keys. It also asks about flicker at broken plaster edges and wall cracks.

**Stop there.** Do not commit, push, open a PR, merge, or delete anything. Keep the Unity copy until the Owner has walked it.

---

## Delivery Report (implementation session, 2026-12-27)

**Task ID:** A-SCENE1-LANE-01
**Developer role:** Developer A, implementation
**Branch and workspace:** `env/a-scene1-lane-01` from `91858dd`, worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-lane-01`. Unity copy `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-lane-01\FavelaURPTest`. Nothing is committed.

**Result:** the lower lane is built and walkable from the first stair to the test corner. Criteria 1, 2, 6, 7, 8 and 10 are met. Three limits are not fully met: average color at the joint (4), three tiny back faces in the approved corner (3), and frame time (9). Criterion 5 is met with one note.

### Output assets

- `src/build_scene1_lane_low_r1.py`, `src/favela_res/worn_lane.py`, `blend/active/favela_scene1_lane_low_r1.blend` and `.report.json`
- `Assets/Favela/Models/Scene1LaneLowR1/` (FBX, JSON), three `T_S1_LaneLow_*` images, 17 new `M_S1_*` materials, all with `.meta` files
- Test scene, only in the Unity copy: `Assets/Scene1Production/Scene1_LaneLow_R1.unity`

### Modified files (copied from the corner)

`src/build_scene1_corner_r1.py` (items 4 and 5 only) and what it writes: `favela_scene1_corner_r1.blend`, `.report.json`, `.fbx`, `T_S1_Lane_BaseSmooth.png`, `T_S1_Lane_Normal.png`. Every other copied file is byte-equal.

### Visual evidence

`captures/contact_sheet.jpg`, and single pictures `low_start`, `low_lane`, `low_back`, `low_end`, `low_over`, four `joint_*`, `steps_1_child`, two `close_*`, and the six old views. I opened every picture.

### Validation results

Scripts are in `scripts/`, results in `data/`. Automated checks only; no keyboard-and-mouse Play Mode.

| # | Result | Numbers | Command, result file |
| --- | --- | --- | --- |
| 1 | Pass | Two runs of each generator: 37 and 32 mesh objects equal in points, faces, normals, map coordinates and materials; all five lane images byte-equal. The FBX files differ in their bytes between runs, so the meshes were compared in the `.blend` files | `check_repeat.py`, `check_repeat.txt` |
| 2 | Pass | Walls 0.0 mm off the polygons, 19 of 19 openings within 2 mm, farthest part below 2.2 m 0.125 m | `check_geometry.sh`, `check_match.txt` |
| 3 | **3 back faces left** | 0 coplanar pairs. 0 open gaps. Crack strips 4.00 mm in front of the wall, measured at the strip. 1,194,000 rays: 3 meet a back face first, all in unchanged corner meshes (`S1_E1_Openings` 2, `S1_Lane` 1), slits a few millimetres high. New parts: 0 | `check_facing.txt`, `check_overlap.txt` |
| 4 | **Height pass, color not** | Largest step 0.16 cm visible, 0.11 cm walking. Average color: 36 pairs of 0.5 m squares, largest difference **11.6 of 255** (limit 8); 5 pairs are over 8 and one is at 8.0. All but one lie near (15.6, 32.4), where painted stains and patches meet. Pixels directly across the edge differ by 2.2 on average, neighboring rows inside the new map by 4.7 | `check_joint.py maps`, `check_joint_maps.txt`, `build_report.txt` |
| 5 | Pass, see note | 56 material files, 6 shader files and all other images byte-equal. 35 of 37 corner meshes equal. `T_S1_Lane_*` changed at most 1.11 m from the edges and 0.46 m from the crack ends. Old views: visible change only from the roof and wall of `S1_A2` (`back`, `over2`) and `S1_Lane` | `check_joint_shapes.txt`, `check_pictures.txt` |
| 6 | Pass | 21,068 rays: 0 holes, 0 old ground. Visible minus walking −1.04 to +1.00 cm. Smoothness at most 128 | `build_report.txt` |
| 7 | Pass | Build exit 0, 0 compile and shader errors, 0 missing materials, 0 Console errors. Presets 1 and 2: home to lot and back, both walls of the new lane up and down, gate `d` both ways, never stuck. Flood fill, both street states: 0 cells leave the map | `run_unity.sh build`, `net`, `play walk,stoop,walls,wedge,low,aa`; `play_*.txt`, `safety_net.txt` |
| 8 | Pass | Five houses 13,952 triangles, visible lane 40,177. New images 9.76 MB, all of `Textures/Scene1` 25.35 MB. Evidence 9.1 MB | `check_joint_maps.txt` |
| 9 | **Three views over 1 ms** | Two runs per scene, taking turns, medians (new / `Scene1_Corner_R4`): `start` 5.9 / 4.3 ms, `lane` 5.8 / 4.5 ms, `back` 5.5 / 4.1 ms, old view `lane` 5.5 / 5.3 ms. The grey boxes had one plain material; textured houses, broken plaster and more draw calls cost 1.3 to 1.6 ms. The cause was not measured part by part | `run_unity.sh window views,cost`, `frame_time.txt` |
| 10 | Pass | Hashes of the main clone, the corner-04 worktree and the assets of its Unity copy unchanged; only the files listed above changed here. `git status` shows only writable paths | `hashes.sh after`, `file_hashes_after.txt` |
| 11 | Open | Owner only | |

`tools/test_favela_res_families.py`: exit 0, report file restored. `tools/check_setup.ps1 -Role A`: 0 failures.

**Notes**

- Criterion 5: `stair`, `back` and `over2` also contain tiny differences on unchanged houses (at most 0.07 % of the picture), from new reflections and shadows.
- Criterion 6: 85 rays also meet a second walking surface at the joint. It is the 6 cm border strip of the corner, tucked 3 cm under the new one. The upper one is always hit first.
- **Reflection probe:** one is not enough. With only the corner's probe, the window glass in the shaded lane mirrors blue sky (up to 118 of 255 difference in `back`, average 2.5). The scene has a second baked probe at (15.6, 24.5, 3.6). The old views differ by at most 0.4 on average between with and without it.
- **Roofs of `S1_A1` and `S1_D0`:** the thin sheets let stripes of sun through in the shadow map. A closed board under each sheet, not visible from outside, stops this. A short toothed shadow edge remains beside the first stair.

### What differs from the approved pictures

- The light in the game is warmer and darker, as in the test corner. White surrounds look cream, the ground darker, `NEW_W1` more yellow-green than mint. I tinted it a little greener.
- Broken places are in the same style, but not in the same positions, because the approved shared images make them. `NEW_W2` has fewer than its picture. I raised the amount a little on `S1_A1`, `S1_D1`, `S1_A2` and the lower part of `NEW_W2`.
- `S1_A2` looks whiter than the cream in the picture, `S1_A1` a stronger blue.
- The dark washing-water trail stops at y 32.3. In a first version it ended as a dark block beyond the joint.
- The base of `NEW_W1` and `NEW_W2`, their doorsteps and meter boxes keep the old brownish concrete. They are not in the list of changed slots.

### Unperformed checks

- Manual Play Mode, and flicker while moving: a still picture cannot show it.
- No standalone player build, no other graphics card. Frame times come from the Editor while the computer was in use.
- The repository's own Unity project was not opened.

### Known limitations

- The old plain ground still shows beside the first stair (east of x 19.7) and as a small dark strip in front of the door of `S1_E1` (west of x 13). Both lie outside the lane area of this brief.
- The street sides of `S1_A1` and `S1_D0` are plain, as ordered.
- The window runs of Unity often end with exit code 139 after the test has reported `S1TEST_OK`, as in the fourth corner delivery. One known Editor search exception at startup is not counted.

### Approval requirements

The Owner's Play Mode (criterion 11), and a decision on the three limits above. Commit, push, PR and merge need separate approval.

### Play Mode kontrol listesi (Türkçe)

1. Unity Hub → **Add → Add project from disk** → `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-lane-01\FavelaURPTest`
2. Şu sahneyi aç: `Assets/Scene1Production/Scene1_LaneLow_R1.unity`. Sonra **Play**'e bas.
3. Tuşlar: `1`, `2`, `3` oyuncu ayarı · `G` arsa kapısını aç/kapat · `K` evin yanındaki yolun iki hali · `R` başa dön.

Bakılacaklar:

- [ ] İlk merdivenden köşeye kadar yürü. Evler onayladığın resimlere benziyor mu?
- [ ] İkinci merdivenin dibinde eski ve yeni zemin birleşiyor. Bir çizgi, renk farkı veya basamak görüyor musun?
- [ ] Zemin kuru mu? Islak ya da parlak bir yer var mı?
- [ ] Yürürken kırık sıva kenarlarında titreme var mı?
- [ ] Yürürken ince duvar çatlaklarında titreme var mı?
- [ ] İki duvar boyunca da yürü. Takıldığın bir yer var mı?
- [ ] `G` ile kapıyı aç, arsaya geç ve geri dön.
- [ ] Pencere camları gölgede doğal duruyor mu?
- [ ] Yeşil evin rengi sana uygun mu, yoksa resimdeki gibi daha mı nane yeşili olsun?
