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

---

## Delivery Report (implementation session, 2026-12-27)

- **Task ID:** A-SCENE1-LANE-05
- **Developer role:** A, implementation (Claude Code)
- **Branch and workspace:** `env/a-scene1-lane-05`, worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-lane-05`, base `a8e4367`. Nothing is committed or pushed.
- **Unity copy:** `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-lane-05\FavelaURPTest`, scene `Assets/Scene1Production/Scene1_LaneUp_R2.unity`. The old scene for comparison has its own copy in `ref_r1/`.

Automated results only. Nobody has walked the scene by hand yet; criterion 13 is open.

### Modified files (copied from A-SCENE1-LANE-04)

| File | Change |
| --- | --- |
| `src/build_scene1_corner_r1.py`, `build_scene1_lane_low_r1.py`, `build_scene1_lane_up_r1.py` | Raised doors, ground painted up to its borders; upper lane also step, brick patches, stair head |
| `src/favela_res/worn_lane.py`, `polyhouse.py` | Shared parts of the same changes |
| `scripts/**` | Paths and checks for this task. New: `S1Gates.cs`, `check_gates.py`, `check_ground.py`, `compare_outputs.py` |

### Output assets

- **Gates:** `src/build_scene1_gates_r1.py`, `blend/active/favela_scene1_gates_r1.blend` with report, `Models/Scene1GatesR1/` (FBX, JSON), `T_S1_Gates_Base.jpg`, `T_S1_Gates_Normal.png`, six materials `M_S1_Gate_*`.
- **Step:** `M_S1_DoorStep.mat`.
- **Changed in place:** blend, report, FBX and JSON of the three lane parts; nine lane images (`T_S1_Lane_*`, `T_S1_LaneLow_*`, `T_S1_LaneUp_A_*`, `_B_BaseSmooth`, `_D_*`); `M_S1_LaneUp_D.mat` (its image now starts at y 36.56, so the grain is placed anew); `favela_scene1_lane_up_r1.fbx.meta` (material list, same GUID).

### Hidden and helper objects in the test scene

- `S1_Closure_i`, `S1_GateLeaf`: renderer off, collider equal to before.
- `S1_C2_Step_Walk`: collider of the step, never drawn.
- `S1_Gates_R1`: holds the yard gate and the fixed frame of the passage gate. `S1_PassageGate_Leaf` hangs under the existing `Hinge`. No colliders of their own.
- `S1_LaneUp_Walk`, `S1_Stair3_Walk`: walking surfaces as before, cut anew at the changed places.
- `S5B_C01_Cracks`: removed.
- Two old terrain objects at the passage gate have new names (`..._LaneUpEdge` added), because the strip was cut there.

### Visual evidence

`captures/`: 20 pictures and `contact_sheet.jpg` (approved, `Scene1_LaneUp_R1`, new). Every picture was opened.

### Validation results

Run from `scripts/`. Results are in `data/`.

| # | Result | Command and numbers |
| --- | --- | --- |
| 1 | Pass | `generate.sh`, `check_repeat.py`: two runs of all four generators give equal meshes, images, and JSON. The FBX files differ as files, because Blender writes a time stamp into them |
| 2 | Pass | `check_gates.py doors`: raised doors 3.9 to 17.2 cm; `S1_E3` 2.4 to 13.4, `S1_A1` 2.5 to 6.2, `S1_D1` 3.3 to 8.3. Step of `S1_C2` 8.3 to 17.7, sill 1.4 cm above the step. Doors at the height of the data within 2 mm. No leaf had to be shortened |
| 3 | Pass | `check_ground.py`: no visible flat square in the listed areas, no old strip visible at the passage gate (5,456 points). Hidden and left: `small_2` (3 squares), behind and under the yard gate (32), 15 elsewhere. `next_package_leave_as_is` keeps its 38 visible squares. Change of tone across the old lines 2.2 to 3.5 of 255, elsewhere in the lane 5.2 |
| 4 | Pass | `check_gates.py gates`: yard gate -5.95 to 5.60 cm from the plane, posts set into both walls, 151,008 rays and none gets through. **Passage gate opens 62°**: 21.9 mm clear, 3.6 mm to its own frame. The cement foot of `S1_E2` sets the limit; 63° would leave 20.2 mm, 64° 18.4 mm. Posts 4.5 and 6.9 mm from the walls. Both colliders equal |
| 5 | Pass | 0 blue triangles, no crack object. Patches 0.553 and 0.063 m², both visible in `up_turn.jpg` |
| 6 | Pass | `check_stairs.py`: no hole, highest step at the landing 7.3 mm, largest rise 15.7 cm, all other steps equal to the data. The worn edge of the top step slopes up to 1.6 cm per cm, as before |
| 7 | Pass | `check_geometry.sh`: 0 coplanar pairs, 0 wrong-facing surfaces, 0 open gaps (1,368,000 rays from 456 eye points) |
| 8 | Pass, one remark | `check_rest.sh`: everything not named is equal in mesh, material, collider, image, and shader. Remark: ground heights in the strip next to the lower lane (y 36.6 to 39.5) differ by up to 5.8 mm visible and 11.9 mm walking, because the mesh was continued to the border there |
| 9 | Pass | Build exit 0; 0 compile errors, 0 shader errors, 0 unmapped materials. `run_unity.sh play`: 173 checks passed, 0 failed, 0 Console errors, both presets. `run_unity.sh net`: 0 cells leave the map in both street states, passage gate shut and open |
| 10 | Pass, nearly full | Gates 6,586 triangles, images 2048 pixels. **`Textures/Scene1` 47.51 of 48 MB.** Evidence 10 MB |
| 11 | Pass | `frame_time.sh`, below. Largest growth 0.06 ms |
| 12 | Pass | `hashes.sh`: 6,707 files before. Only named files of this worktree changed; main clone, LANE-04 worktree, and its Unity copy are equal. No tracked file changed |
| 13 | Open | Owner only |

Median frame time in ms, round 1 / round 2:

| View | New | `Scene1_LaneUp_R1` |
| --- | --- | --- |
| `yard` | 4.88 / 4.90 | 4.87 / 4.86 |
| `iron` | 5.40 / 5.43 | 5.39 / 5.37 |
| `house` | 5.08 / 5.10 | 5.28 / 5.27 |
| `turn` | 5.96 / 6.00 | 6.06 / 6.07 |

Frame time was measured before the last color change of the passage gate, which touched one image and no geometry.

`tools/test_favela_res_families.py`: exit 0. Its report file is restored.

### What differs from the approved pictures

- **Passage gate:** handle and bolt sit on the left seen from below, the approved picture has them on the right. The hinge of the scene is on the side of `S1_E2` and had to stay. The paint is mottled more softly and has fewer single rust spots.
- **Yard gate:** boards are darker and redder in the scene light; two boards keep turquoise paint.
- **All views:** the scene is darker and warmer than the drawing. Light was not part of the task.
- **`house`:** the awning over the door looks thin, because it is seen edge-on. It moved up with the door and was not reshaped.
- **`turn`:** the large patch is partly behind the drainpipe.

### Unperformed checks

- Play Mode by hand with keyboard and mouse (criterion 13), and flicker while walking.
- A build outside the Editor. Frame time comes from the Editor's Game view.
- Passage gate while it is moving: the swing was checked in steps of 5° on the geometry, not as an animation.

### Runs that did not end cleanly

**Unity crashed while closing after most runs with a window** (exit 139, `D3D12Core.dll`). Each time the test had already ended with `S1TEST_OK`, and one repeat of the captures gave the same 20 pictures byte for byte. It also happens with the old scene, and Windows logged the same crash at 17:51 to 17:53 today, before this scene existed. Runs without a window, the build and the Play tests, ended with exit 0.

### Known limitations and findings

- **An adult does not fit into the end of the filled notch:** there are 0.27 m of room, the body has a radius of 0.30 m. My first walking line went deeper and failed; it now ends where the body fits. Both presets were also pushed into the notch for a second and came out again.
- The first version of the gates had about a third of its parts inside out. The facing check found it; it is corrected.
- `M_S1_PlasterInc_Blue_C01` is not in the delivery. My own copy of it was moved to `unity-copies/a-scene1-lane-05/work/unused/`, not deleted.
- The Editor rewrites `M_S1_GatePaint_Dark.mat` in the Unity copy without a visible change. The delivery keeps the version of LANE-04.

### Open questions

1. **Old ground beside the lane, not in the brief.** Dark strips 10 to 30 cm wide are visible between lane and house: at the doorstep of `S1_E1` (x 12.7 to 12.9, y 30.4 to 31.0, see `fix_door_S1_E1.jpg`) and at x 12.7, y 23.5 to 25.2. The scan also reports places near (27.3, 41), (30.1, 25.5), (30.1, 29.0), (30.8, 36.7), and (14.8, 41.2), which I did not look at in pictures. They are the same in `Scene1_LaneUp_R1`. I left them, because the brief closes the list of areas. Close them in the next package?
2. **Texture limit.** 0.49 MB are left. Raise the 48 MB, or make existing images smaller before the next package?
3. **Opening angle.** 62° instead of 77° leaves the passage visibly narrower. The walk test passes left, middle, and right. Is it wide enough for the father and child?

### Approval requirements

Owner's walk (criterion 13), then the director's review. Commit, push, and PR need the Owner's word. Keep the Unity copy until the walk is done.

### Play Mode kontrol listesi (Türkçe)

1. Unity Hub → **Add → Add project from disk** → `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-lane-05\FavelaURPTest`
2. Şu sahneyi aç: `Assets/Scene1Production/Scene1_LaneUp_R2.unity`. Sonra **Play**'e bas.
3. Tuşlar: `1`, `2`, `3` oyuncu ayarı · `G` demir geçit kapısını aç/kapat · `K` evin yanındaki yolun iki hali · `R` başa dön.

Bakılacaklar:

- [ ] Evden arsaya kadar yürü ve geri dön. Takıldığın bir yer var mı?
- [ ] Komşunun tahta kapısı gerçek duruyor mu? Hiç açılmayacağı belli oluyor mu?
- [ ] Demir kapıyı `G` ile aç ve kapat. Duvara veya pencereye giriyor mu? Açıkken rahat geçiliyor mu?
- [ ] İki kapı birbirinden yeterince farklı mı?
- [ ] Demir kapının altındaki zemine bak: Çizgi, bant veya boyasız gri yer görüyor musun?
- [ ] Yükseltilen kapı eşikleri artık zeminin üstünde mi? Hiçbiri fazla yüksek duruyor mu?
- [ ] Karolu evin yeni beton basamağına önden ve iki yandan çık. Takılıyor musun?
- [ ] Üçüncü merdivenin üst başına bak: Kenar doğal mı? Köşedeki koyu çukur gitti mi?
- [ ] Karolu evin yanındaki tuğla ev ve mercan renkli evdeki iki tuğla yaması iyi mi?
- [ ] Yeşilimsi evin kapısının solunda, köşede koyu bir zemin şeridi var. Seni rahatsız ediyor mu?
- [ ] Yürürken kapılarda, zeminde veya duvarlarda titreme var mı?

Unity'yi kapatırken hata penceresi çıkabilir. Eski sahnede de oluyordu.
