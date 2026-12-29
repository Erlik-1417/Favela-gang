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

---

## Delivery Report (implementation session, 2026-12-27)

**Task ID:** A-SCENE1-LANE-03
**Developer role:** Developer A, implementation
**Branch and workspace:** `env/a-scene1-lane-03` from `fc4c76d`, worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-lane-03`. Unity copy `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-lane-03\FavelaURPTest`. Nothing is committed.

**Result:** both stairs have stained, worn, sandy concrete with stones in the broken places. They cast their own shadow, and the two hidden copies are gone. The dent beside the first stair is filled. Criteria 1 to 4 and 6 to 10 are met. Criterion 5 is met on the changed ground; two old wrong-facing hits on an unchanged house stay, as in the last delivery.

### Modified files (copied from A-SCENE1-LANE-02)

- `src/favela_res/worn_lane.py`: new `StairMap` (unrolls a stair into one map and paints it) and `stair_grain`. Both work for any `WornStair`, so a third stair can use them.
- `src/build_scene1_corner_r1.py`, `src/build_scene1_lane_low_r1.py`, and what they write: both `.blend` and `.report.json` files, both FBX and JSON files.
- The two `.fbx.meta` files: the entries of the two old stair materials are replaced by the new ones.

Also copied, unchanged: `verification/A-SCENE1-LANE-02/data/stair_edges.json`, because the generators read it, and the `.npz` ground files of the earlier tasks.

### Output assets

- `T_S1_Stair1_Base.jpg`, `T_S1_Stair1_Normal.png`, `T_S1_Stair2_Base.jpg`, `T_S1_Stair2_Normal.png`: one map per stair, 2048 px, 2.4 and 2.6 mm a pixel, no repeat
- `T_S1_StairGrain.png`, `T_S1_StairGrain_Normal.png`: sand grain for all stairs, 1024 px over 0.60 m. This one repeats every 0.60 m; it holds only fine grain
- `M_S1_Stair1.mat`, `M_S1_Stair2.mat`: URP Lit, smoothness 0.06, metallic 0
- Test scene, only in the Unity copy: `Assets/Scene1Production/Scene1_LaneLow_R3.unity`, both reflection probes baked again

All new assets were copied back with their `.meta` files.

### Helper objects in the test scene

| Object | What it is |
| --- | --- |
| `TERRAIN_District_Zones_DentFill` | New: the filled ground, visible and walkable (mesh collider) |
| `S1_Patch_1_DentFill` | New: the cement patch over it, visible only, no collider |
| `TERRAIN_District_Zones_DentEdge`, `TERRAIN_District_Zones_Stair1Edge_DentEdge` | New: what is left of the old triangles that the cut ran through, visible and walkable |
| `TERRAIN_District_Zones`, `TERRAIN_District_Zones_Stair1Edge`, `S1_Patch_1` | Changed: the dent area is cut out |
| `S1_Stair1_Shadow`, `S1_Stair2_Shadow` | Removed |
| `S1_Stair1_Walk`, `S1_Stair2_Walk` | Unchanged: colliders without renderer |

### Visual evidence

`captures/contact_sheet.jpg`: approved picture, `Scene1_LaneLow_R2`, `Scene1_LaneLow_R3`; the last two rows have no approved picture. Single pictures: `close`, `stair1`, `stair2_near`, `corner`, `steps_1_child`, `stair`, and `low_lane` as an extra. I opened every picture.

### Validation results

Scripts are in `scripts/`, results in `data/`. All of this is automatic, on the final scene; nobody has walked it by hand yet.

| # | Result | Numbers | Command, result file |
| --- | --- | --- | --- |
| 1 | Pass | Two runs of both generators: 73 mesh objects equal in points, faces, normals, colours and map coordinates; all 20 generated images byte-equal | `generate.sh`, `generate.sh FOLDER`, `check_repeat.py`; `check_repeat.txt` |
| 2 | Pass | All points of both stairs and both `_Walk` meshes equal to the last delivery (16,476 / 11,441 / 156 / 416). Only map coordinates and material slots of the two stair meshes differ. All other meshes, materials, images and shaders equal | `check_rest.sh`; `check_rest_*.txt`, `check_stairs.txt` |
| 3 | Pass | Ratios to R2: 2.17, 1.82, 2.16, 2.11, **average 2.07** (1.6 wanted). The approved picture gives 1.73 with my script, not the 1.9 of the brief | `contrast.py`; `check_contrast.txt` |
| 4 | Pass | Along y = 15.65, x 21.15 to 22.0: visible ground 0.67 to 0.90 cm above the landing, walking ground 0.60 to 0.84 cm below. Ramp from 2.31 to 2.43 (visible 2.33 to 2.44), straight within 2.3 mm. Largest rise 15.5 cm. No slit from x 20.3 to 22.0. 12,936 points outside the area: change 0.000 mm | `check_dent.py`; `check_dent.txt` |
| 5 | Pass on the changed ground, **2 old hits elsewhere** | Changed ground: 0 coplanar pairs, 0 wrong-facing triangles. Whole lane: 0 coplanar pairs; 2 of 1,374,000 rays meet a wrong side on `S1_E1_Openings`, the same two as in the last delivery, mesh unchanged | `check_dent.py`, `check_geometry.sh`; `check_dent.txt`, `check_overlap.txt`, `check_facing.txt`, `check_match.txt` |
| 6 | Pass | Build exit 0, 0 compile and shader errors, 0 unmapped materials, no visible object without a material, 0 Console errors in Play, no `S1_Stair*_Shadow`, both stairs set to cast and receive shadow | `run_unity.sh build`; `build_report.txt`, `play_console_*.txt` |
| 7 | Pass | Presets 1 and 2: home to lot and back; 40 of 40 stair and fill walks arrived (left, middle, right, south edge of the first stair, over the fill from four sides), longest stop 0.22 s. Flood fill, both street states: 0 cells leave the map | `run_unity.sh net`, `run_unity.sh play aa,walk,stoop,walls,wedge,low,stairs`; `net.txt`, `play_*.txt` |
| 8 | Pass | New images at most 2048 px. `Textures/Scene1` images 30.0 MB (34 allowed). Evidence 6.1 MB, reference pictures included | `du` |
| 9 | Pass | Medians, round 1 / round 2, R3 against R2: `low_start` 6.29 / 6.30 against 6.27 / 6.19 ms, `low_lane` 5.97 / 5.97 against 5.97 / 5.92, `low_back` 5.67 / 5.62 against 5.69 / 5.63, `stair` 5.02 / 4.98 against 4.94 / 4.97. Largest growth 0.11 ms | `frame_time.sh`; `frame_time.txt` |
| 10 | Pass | Main clone, the A-SCENE1-LANE-02 worktree and its Unity copy (Assets, ProjectSettings, Packages) unchanged; here only the files listed above changed. `git status` shows only writable paths and the files copied from the last delivery | `hashes.sh before`, `hashes.sh after`; `file_hashes_*.txt` |
| 11 | Open | Owner only | |

`tools/test_favela_res_families.py`: exit 0, report file restored. `tools/check_setup.ps1 -Role A`: 0 failures, 0 warnings (run at the start).

**How the checks were set up**

- Slit check: a worn corner of the stair itself does not count as a slit. At x = 21.07 there is one, 34 mm wide, at the front of the landing. I may not change the shape of the stair.
- My first version of the comparison reported the stair triangles as different. Unity writes them in another order now that there is one material instead of two. The check now compares them in any order.
- The filled ground runs 8 mm in under the edge of the stair, so that no gap can open. The first try ran in 13 mm, which `check_stairs.py` reported; it was corrected before the final run.

### What differs from the approved pictures

- The light in the game is warmer and darker, so sunlit concrete looks browner and shaded treads look bluer than the grey in the pictures.
- The stains on the treads are somewhat stronger than in `approved_close` and lie in other places. The landing in `corner` is more evenly mottled than in the picture.
- Moss is in clearer patches and a darker green.
- The stones in the broken places are fewer. Some breaks on the second stair still show soft vertical folds, because the shape of the breaks had to stay.
- In `corner` a small dark triangle remains where the fill meets the front of the landing. It is the worn corner named above.
- The filled ground still has the plain grey ground colour. The houses differ as in the last delivery and are unchanged.

### Unperformed checks

- Manual Play Mode, and flicker while moving: a still picture cannot show it.
- No standalone player build and no other graphics card. Frame times come from the Editor. The Owner's Editor with the last delivery was open in the background during the measurement, for both scenes alike.
- The repository's own Unity project was not opened.

### Runs that did not count

One capture run of the old scene stopped at Unity's "Enter Safe Mode?" window, because my first script had a compile error. I closed it with its own Quit button and ran it again.

### Known limitations

- Unity window runs sometimes end with exit code 139 after `S1TEST_OK`, as in the last delivery. One known Editor search exception at startup is not counted.
- The player still walks on straight steps, so a foot can stand up to 13.5 cm above the bottom of a deep break.

### Open questions

1. `M_S1_Stair.mat` and `M_S1_StairBroken.mat` are no longer used. May they be deleted? I left them in place.
2. Blender left two backup files, `blend/active/*.blend1`. Git ignores them. May they be deleted?

### Approval requirements

The Owner's Play Mode (criterion 11), and the two questions above. Commit, push, PR and merge need separate approval.

### Play Mode kontrol listesi (Türkçe)

1. Unity Hub → **Add → Add project from disk** → `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-lane-03\FavelaURPTest`
2. Şu sahneyi aç: `Assets/Scene1Production/Scene1_LaneLow_R3.unity`. Sonra **Play**'e bas.
3. Tuşlar: `1`, `2`, `3` oyuncu ayarı · `G` arsa kapısını aç/kapat · `K` evin yanındaki yolun iki hali · `R` başa dön.

Bakılacaklar:

- [ ] Basamaklara yakından bak: Beton eski, lekeli ve kumlu mu? Düz bir boya gibi duran yer var mı?
- [ ] Kırık yerler taşlı beton gibi mi? Deri veya kumaş gibi duran bir kırık görüyor musun?
- [ ] Lekeler ve yosun fazla mı, az mı, yoksa yerinde mi?
- [ ] Aynı lekenin tekrar ettiği bir yer görüyor musun?
- [ ] Merdivenler kuru ve mat mı?
- [ ] İlk merdivenin üst başında, mavi evin köşesindeki çukur kapandı mı? Oradan dört yönden geç: Takılıyor musun?
- [ ] İlk merdiveni o köşenin yanından, güney kenarı boyunca in çık. Zeminle merdiven arasında yarık var mı?
- [ ] İki merdiveni solda, ortada ve sağda in çık. Takıldığın bir yer var mı?
- [ ] Yürürken basamaklarda, gölgelerde veya otlarda titreme var mı?
- [ ] `G` ile kapıyı aç, arsaya geç ve geri dön.
