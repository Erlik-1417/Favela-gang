# A-SCENE1-ROUTES-01 — Scene 1 master map and two route options

Planning only, by the Developer A director, 2026-12-23. No Blender or Unity scene was opened or changed. Map labels are in Turkish because the Owner picks from them. Requirements are in [SCENE_PLAN.md](../../docs/SCENE_PLAN.md#scene-1--walk-with-father).

**Status (2026-12-23): the Owner picked option A and asked for a longer route.** The Owner also said the wall in front of the home can go, and wants 2–3 discoverables, added after the route itself is finished. **The Owner approved revision 2 below** and asked for the mockup brief: [A-SCENE1-MOCKUP-01](../A-SCENE1-MOCKUP-01/README.md).

## Look of the test corner (approved by the Owner 2026-12-25)

The pictures are in [A-SCENE1-CORNER-01/reference](../A-SCENE1-CORNER-01/reference/). They show the houses around the second yellow spot with real materials. The Owner liked the houses at once and asked for a more broken, patched, and lived-in lane; the second lane is approved.

- [look_corner.py](scripts/look_corner.py) draws them and exports the raw data, with [look_corner_road.py](scripts/look_corner_road.py) for the lane and [look_corner_materials.json](scripts/look_corner_materials.json) for the materials of the existing houses. They read the geometry dump of the ninth mockup, outside the repository.
- [check_corner.py](scripts/check_corner.py) compares the brief's data with the ninth mockup: [check_corner_output.txt](check_corner_output.txt).

## Option A, revision 10 (approved by the Owner 2026-12-25)

[S1_option_A_r10_approved.png](maps/S1_option_A_r10_approved.png), before and after. Drawn after the Owner walked the eighth grey mockup. The route and the rest of the layout stay the same.

- **Why:** revision 9 moved the wrong door. The Owner meant the front door of the slanted house `S5B_C02`, which had about 0.4 m free in front of it in the wedge beside `S1_E3`.
- **Door of `S5B_C02`:** 2.35 m along its wall toward the street corner, with its porch roof and stoop and one more step. It now has 1.84 m free in front of its middle. The barred window takes its old place and becomes narrower.
- A filler closes a 6 cm slit between the two houses. The door of `S1_E3` stays where revision 9 put it.
- [plan_r10.py](scripts/plan_r10.py) writes the layout data and renders the views, [draw_r10.py](scripts/draw_r10.py) made the image, and [check_r10.py](scripts/check_r10.py) reads the data back and finds no way out in either state: [check_r10_output.txt](check_r10_output.txt). They use the geometry dump of the eighth mockup, outside the repository. Nothing has been built or walked. The mockup brief is [A-SCENE1-MOCKUP-09](../A-SCENE1-MOCKUP-09/README.md).

## Option A, revision 9 (approved by the Owner 2026-12-24)

[S1_option_A_r9_approved.png](maps/S1_option_A_r9_approved.png), before and after. Drawn after the Owner walked the seventh grey mockup. The route and all walkable ground stay the same.

- **Door of `S1_E3`:** 3 m from the corner instead of 0.7 m; it swaps places with a window.
- **Gates `a` and `g`:** iron bars with a locked iron door. Through gate `a` the main street is visible.
- **Sidewalk:** neighbouring pieces share their edge, so the dark gaps are gone. They were a fault in the director's mesh of revision 8, as were the small holes at the foot of the kerb.
- **Road:** a lighter grey in Unity.
- Layout data comes from [layout_r9.py](scripts/layout_r9.py), which uses [plan_r9.py](scripts/plan_r9.py). [check_r9.py](scripts/check_r9.py) reads the data back and finds no way out in either state: [check_r9_output.txt](check_r9_output.txt). [draw_r9.py](scripts/draw_r9.py) made the image. Nothing has been built or walked. The mockup brief is [A-SCENE1-MOCKUP-08](../A-SCENE1-MOCKUP-08/README.md).

## Option A, revision 8 (approved by the Owner 2026-12-24)

[S1_option_A_r8_approved.png](maps/S1_option_A_r8_approved.png). Drawn after the Owner walked the sixth grey mockup. Only the main street changes.

- **Size:** the home sidewalk is 40 % narrower, 0.72 m instead of 1.2 m. The road is 3.3 m instead of 5.5 m. The director recommended 4.5 m so that two cars can still pass; the Owner saw both and chose 3.3 m. From wall to wall that is about 5 m.
- **Material:** the slabs of revision 7 looked like broken marble. The sidewalks are now rough concrete, poured piece by piece, with crumbled edges and broken spots. A version with crack lines and patches was rejected because the lines looked like cables.
- **Houses across:** six groups stand 0.7 to 1.3 m nearer to the street than in the source scene; the other three are back in their old line.
- **Father's call:** the turn line follows the narrower sidewalk, and the child walks back 0.4 m instead of 0.7 m.
- Layout data comes from [layout_r8.py](scripts/layout_r8.py), which uses [plan_r8b.py](scripts/plan_r8b.py). [check_r8.py](scripts/check_r8.py) reads the data back and finds no way out in either state: [check_r8_output.txt](check_r8_output.txt). It uses the geometry dump of the fifth mockup, outside the repository. [draw_r8b.py](scripts/draw_r8b.py) made the image. Nothing has been built or walked. The mockup brief is [A-SCENE1-MOCKUP-07](../A-SCENE1-MOCKUP-07/README.md).

## Option A, revision 7 (approved by the Owner 2026-12-24)

[S1_option_A_r7_approved.png](maps/S1_option_A_r7_approved.png). Drawn after the Owner walked the fifth grey mockup. The route, the lanes, the terrace, the lot, and the upper street do not change.

- **Main street:** a two-way road of 5.5 m with worn sidewalks, about 1.2 m on the home side and 0.6 to 1.0 m across. From wall to wall that is about 7.5 m; in front of the home it was about 5 m.
- The Owner first asked for equal sidewalks. The director drew 1.5 m + 6 m + 1.5 m, then advised the narrower and uneven version because equal sidewalks look planned. The Owner agreed. No source gave a fixed ratio of road to sidewalk in favelas, so the widths are the director's estimate.
- **Houses across:** nine building groups move back by 1.1 to 2.8 m, not in one line. The poles on that side move to the edge of the sidewalk, and a motorcycle is parked there.
- **Father's call:** on the main street the turn line lies on the sidewalk, so the child never steps on the road. East of the lot it moves 2.5 m nearer, between the two houses.
- After the approval, the east side of the street's turn line moved 0.3 m inward, from x 27.5 to 27.2, because the child had no room to walk back in a wall corner there. The plan image shows the new position.
- Layout data comes from [layout_r7.py](scripts/layout_r7.py), which uses [plan_r7b.py](scripts/plan_r7b.py). [check_r7.py](scripts/check_r7.py) reads the data back and finds no way out in either state: [check_r7_output.txt](check_r7_output.txt). It uses the geometry dump of the fifth mockup, outside the repository. [draw_r7b.py](scripts/draw_r7b.py) made the plan image. Nothing has been built or walked. The mockup brief is [A-SCENE1-MOCKUP-06](../A-SCENE1-MOCKUP-06/README.md).

## Option A, revision 6 (approved by the Owner 2026-12-24)

[S1_option_A_r6_approved.png](maps/S1_option_A_r6_approved.png), and a larger view of the terrace in [S1_terrace_r6b_preview.png](maps/S1_terrace_r6b_preview.png). Drawn after the Owner walked the fourth grey mockup. The route, the lanes, the upper street, and the lot do not change.

- **Main street:** the bulge of about 1.2 m in front of the home is gone. It was already in the terrain of the earlier mockups, and the director had overlooked it. The street is now 4.7 to 5.9 m wide there.
- **Home terrace:** a retaining wall about 1.5 m high, a stair of nine uneven steps in front of the door, and a railing. The Owner found the first drawing too tidy for a favela, so the edge is now 13 pieces of different age, material, and height, with unfinished pillars, a washing line, stacked bricks, and a water tank.
- **Roadworks, lot side:** striped tape and an orange diamond-shaped roadworks sign without text. The Owner did not want pipes, earth, or a text sign there, and chose the orange diamond over a red triangle.
- **Beside the market:** a straight wall from `CL08_D04` to `S1_F1` replaces the old yard wall and its gap. The lane there is 2.44 m wide instead of 2.18 m.
- **Father's call:** on the street the first line crosses the stair, and the turn line is a box on the street. East of the lot the child walks back 0.7 m instead of 1.5 m, because a house stands behind the line.
- Layout data comes from [layout_r6.py](scripts/layout_r6.py). [check_r6.py](scripts/check_r6.py) rebuilds the plan from that data and finds no way out in either state: [check_r6_output.txt](check_r6_output.txt). It uses the geometry dump of the fourth mockup, outside the repository. [plan_r6d.py](scripts/plan_r6d.py) and [draw_r6d.py](scripts/draw_r6d.py) made the plan image. Nothing has been built or walked. The mockup brief is [A-SCENE1-MOCKUP-05](../A-SCENE1-MOCKUP-05/README.md).

## Option A, revision 5 (approved by the Owner 2026-12-24)

[S1_option_A_r5_proposal.png](maps/S1_option_A_r5_proposal.png). Drawn after the Owner walked the third grey mockup. The route, the lanes, and the lot do not change.

- **Roadworks** replace gate `k`: a trench from the street into the lane east of the home, with a mesh fence at both ends. When the street is finished, the way from the door to the lot is about 20 m instead of 74 m, for child and adult.
- `S1_N1` is removed and the market moves 0.3 m west, same size. Otherwise a grown player cannot pass between the market and `BLD_Residential_004`; that spot is now 1.16 m wide.
- Gates `c` and `f` are removed. With the opening in the terrace curb, the child can enter three places until the father calls.
- Added after the plan image: six plain backdrop houses behind the upper street and east of the lot. Without them, the bare ground of the distant hillside shows there. In [layout_r5.py](scripts/layout_r5.py) they are `S1_U1` to `S1_U4`, `S1_G1`, and `S1_G2`.
- Layout data comes from [layout_r5.py](scripts/layout_r5.py). [check_r5.py](scripts/check_r5.py) finds no way out in either state: [check_r5_output.txt](check_r5_output.txt). It uses the geometry dump of the third mockup, outside the repository. [plan_r5.py](scripts/plan_r5.py) and [draw_r5.py](scripts/draw_r5.py) made the plan image from the proposal values. Nothing has been built or walked.

## Option A, revision 4 (lot surroundings approved by the Owner 2026-12-24)

[S1_option_A_r4.png](maps/S1_option_A_r4.png), and a preview of the lot in [S1_lot_r4b_preview.png](maps/S1_lot_r4b_preview.png). Drawn after the Owner walked the second grey mockup. The route and the lanes do not change.

| | Revision 3 | Revision 4 |
| --- | --- | --- |
| `S1_F1` | 1 storey | 3 storeys, touches `CL08_D04` |
| `S1_F2`, `S1_F3` | two houses, 1 storey | one block `S1_F23`, 2 storeys, 2.5 m closer to the lot |
| `S1_A4` | x 45.2 to 49.4 | x 41.8 to 46.0, still 2 storeys |
| Lot | 60 m², rectangle, green | 38 m², irregular, bare earth |
| Ground north and east of the lot | green terraces, not walkable | plain ground, walkable |
| Edge of the playable area | partly an invisible limit | houses, walls, gates, curb |
| Visible hillside houses on reaching the lot | 548 deg² | 300 deg² |
| Same, at the south side of the lot | 542 deg² | 430 deg² |

- A flood fill along the whole route, without the invisible limit, found openings beyond the lot. New closures: `g` and `h` at the lot, `i` at the top of stair 2, `j` at the corner of the upper street, `k` and `l` at the home, and a longer terrace curb. The Owner approved all of them with the brief (2026-12-24).
- With them, the child can reach about 430 m² and finds no way out: [check_r4.py](scripts/check_r4.py), results in [check_r4_output.txt](check_r4_output.txt). It uses the geometry dump of the second mockup, outside the repository. **Correction (2026-12-24):** the 0.15 m grid missed a slot of about 0.40 m between `S1_E3` and `S5B_C01`. `A-SCENE1-MOCKUP-03` found it in Unity and closed it with a recessed filler, `S1_Joint_E3_C01`. The Owner walked the mockup on 2026-12-24.
- The first proposal ([S1_lot_r4_preview.png](maps/S1_lot_r4_preview.png)) had a half-built house on the old lot edge. The Owner did not want a wall there.
- Layout data comes from [layout_r4.py](scripts/layout_r4.py) and the plan image from [draw_r4.py](scripts/draw_r4.py).

## Option A, revision 3 (approved by the Owner 2026-12-23)

[S1_option_A_r3.png](maps/S1_option_A_r3.png). Drawn after the Owner walked the grey mockup of revision 2 (2026-12-23). The Owner liked the overall mood, but the favela feeling was weak, the ground across from the lot was empty, and the red closures left gaps.

| | Revision 2 | Revision 3 |
| --- | --- | --- |
| Length, door to lot edge | 76 m | 74 m |
| Lanes at most 3.5 m wide, without the home terrace | 20% | 66% |
| Lanes more than 5 m wide, without the home terrace | 56% | 16% |
| Bare ground north of the lot (x 32–47, y 37.5–48) | 153 m² | 108 m², of which about 50 m² become low planted terraces |
| Open view with at least 8° of hillside, on reaching the lot | 40° | 25° |
| Same, at the south side of the lot | 50° | 40° |
| New buildings, without the market | 9 | 23 |

- The route is the same. Its line moves by up to about 1.4 m in the lanes to stay between the new walls.
- One-storey houses, a climbing alley (seen, not walked), and low terraces fill the ground where `S5B_E01`, `S5B_E03`, and `CL08_D03` stood. Those three houses stay removed.
- Six closures replace the red markers, and each one touches a wall at both ends: sheet-metal gate, half brick wall with an iron gate, barred gates, brick wall. Their positions are in `CLOSE3` in [layout_r3.py](scripts/layout_r3.py).
- Upper floors project 0.5 m over the lane in four places. This is drawn, not included in the measurements.
- Plan widths in revision 2 were wrong at two stations. The survey raster is seen from above and counts roof and floor edges as walls. Revision 3 is measured on the real R7 mesh instead: [check_r3.py](scripts/check_r3.py), results in [check_r3_output.txt](check_r3_output.txt).
- `WALL_District_Retaining_Rails` still crosses the route just before the 10 steps and must be opened.
- The climbing alley has 8 steps and ends on a landing at z 5.3. The house behind it (`F6`) moved up to that level after the Owner's approval, which costs 10° of the view from the south side of the lot.
- Nothing has been built or walked. [A-SCENE1-MOCKUP-02](../A-SCENE1-MOCKUP-02/README.md) is the mockup brief for this revision; `A-SCENE1-MOCKUP-01` describes revision 2.

Rebuild with `sh scripts/render_r3.sh`. The older maps are not rewritten.

## Option A, revision 2

[S1_option_A_long_r2.png](maps/S1_option_A_long_r2.png)

| | First A | Revision 2 |
| --- | --- | --- |
| Length, door to lot edge | 45 m | 76 m |
| Stairs | 7 down, 7 up | 7 down, 11 up, 10 down |
| Lowest to highest point | 1.9 m | 4.4 m |
| Narrowest wall-to-wall | 2.0 m | 2.0 m |
| Downhill glimpse, open angle | 3.5° | 13°, from the front door |
| Open view with at least 8° of hillside, on reaching the lot | 15° | 40° |
| New buildings, without the market | 6 | 9 |

- The route goes over the northwest upper terrace, around `S5B_C03`, and comes down the lane beside the market.
- Without the wall, the downhill glimpse comes first and the narrow walls second. This swaps moments 1 and 2 of the approved view plan.
- The terrace edge still drops toward `Rua Principal`, so it needs a low curb with plants and an invisible barrier.
- `CL08_D03` is removed instead of lowered. That opens the view at the lot's northwest corner.
- A two-storey house closes the open ground west of the market. North of it stays a 1.5 m passage with a solid gate (Owner, 2026-12-23). The gate is shut on the way out. If it opens for the return, the walk back is about 46 m instead of 76 m. How the return works is still open.
- The plan check missed one obstacle: `WALL_District_Retaining_Rails` crosses the route at Blender (15.6, 49.45), just before the 10 steps. It must be opened there.
- Three spots are kept empty for discoverables: the lane bend, the top of the 11 steps, and the foot of the 10 steps. Their content is not decided.

## First round: A and B

| Plan | File |
| --- | --- |
| Master map | [S1_master_map.png](maps/S1_master_map.png) |
| Option A, west bend | [S1_option_A_west.png](maps/S1_option_A_west.png) |
| Option B, east stair | [S1_option_B_east.png](maps/S1_option_B_east.png) |

## Comparison

"Measured" means computed on the plan with the R7 survey rasters. Nothing has been walked in Play Mode.

| | A, west bend | B, east stair |
| --- | --- | --- |
| Length, door to lot edge | 45 m | 47 m |
| Stairs | 7 down, 7 up | 9 down, 6 + 6 up |
| Lowest point to lot | 1.9 m | 2.2 m |
| Narrowest wall-to-wall | 2.0 m | 2.2 m, on the home terrace, after moving the parapet 1 m south (1.2 m today). First reported as 1.8 m; the check had left part of the old parapet in place |
| Downhill glimpse, open angle | 3.5° | 13.5° |
| Open view with at least 8° of hillside, on reaching the lot | 15° | 60° |
| Same, at the south side of the lot | 50° | 50° |
| New buildings, without the market | 6 | 6 |

## Findings that apply to both options

- **One storey on the lot's north side is not enough for the reveal.** The B1 hillside tops out only about 18–24° above a child's eye. The view opens to the northeast. With `S5B_E01` removed, `S5B_E03` still splits it in two, so both are drawn as removed. `CL08_D03` also drops from two storeys to one.
- **A child cannot see over the home parapet.** It is solid and 1.5 m high, against a 1.0 m camera.
- Any solid wall on the lot's north or northeast edge must stay under about 0.9 m. Ball containment there needs a see-through net.
- The lot, its apron, and the market floor are drawn level at z 3.2, 0.8 m above the home door. The ground there is z 2.36–3.04 today, so the pad needs fill.

## Assumptions, not decisions

- Child camera height is 1.0 m. Height, speed, and camera are still open with Developer B.
- `Rua Principal` and the buildings H1–H4 stay fixed. Option B still moves the home terrace parapet and opens the terrace's east end.
- The lot is 10 × 6 m, rotated -5°, centred at Blender (38.35, 32.0). It sits 1.85 m east of the earlier candidate to leave room for three people in front of the market.
- Hillside angles use the B1 terrain formula plus 6 m houses, not the final three-layer hillside.
- Building tops use wall height. Roof tanks, laundry, cables, and plants are ignored.

## Rebuild

`sh scripts/render.sh` in Git Bash. It uses Blender's Python only as an interpreter and headless Chrome for the PNGs. Geometry is in [layout.py](scripts/layout.py), and results are in [check_output.txt](check_output.txt). It reads the survey (branch `env/a-stagea2-plan-01`) in the `Favela-gang-a-stagea2-plan-01` worktree, so that worktree must stay.
