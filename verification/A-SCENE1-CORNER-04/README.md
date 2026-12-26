# A-SCENE1-CORNER-04 — Test corner, third correction: no puddles

## Implementation Brief (approved by the Owner, 2026-12-27)

- **Task ID:** `A-SCENE1-CORNER-04`
- **Developer role:** Developer A. Terminal Claude Code implements, the Claude desktop session directs and reviews, and the Owner judges in Play Mode.
- **Branch and workspace:** new worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-corner-04` on new branch `env/a-scene1-corner-04`, from the `main` commit named in the kickoff prompt.
- **Unity copy:** new, `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-corner-04\FavelaURPTest`
- **Relevant skill:** `favela-unity-pipeline`

**Goal.** One change: **the Owner cancelled the water puddles.** The lane becomes dry, rough, patched concrete, also where the four puddles are now. Everything else in the third delivery stays: walls, colors, cracks, and the faster plaster shader.

### Starting point

The third delivery is **not committed**. It is in `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-corner-03`. Read the report at the end of its `verification/A-SCENE1-CORNER-03/README.md`. Copy its untracked files into the new worktree at the same paths, with their `.meta` files, and leave out captures, reports, and hash lists. Copy its `scripts/` to this task's `scripts/` and adapt them there. You may edit the copied files in place.

All older worktrees and Unity copies are read-only. The Owner may have one open: do not close Unity, and do not copy its `Library/`.

### Task scope

[Now and approved, side by side](reference/lane_now_vs_without_puddles.jpg): left the Unity scene of the third delivery, right the approved drawing. Top: from the road. Bottom: going down, at the third puddle. The right side was painted over the Unity picture. Its ground comes from the generator without puddles, but its light is estimated, so small differences are fine.

1. **Generator** (`src/build_scene1_corner_r1.py`): no puddles. This removes the water, the dark wet ring around it, and the flattened ground under it. The director got the approved ground by setting `PUDDLES` to an empty tuple and changing nothing else in `paint()`. Remove code and constants that only served the water.
2. **Keep** the matte dark stains of the washing-water trail, the repairs, the broken places, and the cracks. The parts of the cracks that were under water become visible.
3. **Lane material:** no mirror. `T_S1_Lane_DetailMask` only marked the water, so the lane needs neither the mask nor the specular map and can work like the wedge material. Do not copy the mask into the new delivery if nothing uses it.
4. **Probe:** remove `S1_Puddle_ReflectionProbe` and its anchor. The lane uses `S1_Lane_ReflectionProbe` like everything else, and that probe stays as it is.
5. **Do not touch** `FavelaTriplanarLitBroken.shader`, `T_S1_BreakNoise.png`, `T_S1_BreakCells.png`, or the wall materials.
6. **Scene and captures:** build `Assets/Scene1Production/Scene1_Corner_R4.unity` like `Scene1_Corner_R3`, with the same picture settings. Capture the same views, including the 16 former puddle views. One contact sheet: third delivery, now. **Open every picture.** List what differs.

### Writable paths

- The files copied from the third delivery
- `verification/A-SCENE1-CORNER-04/scripts/**`, `captures/**`, `data/**`
- This `README.md`: append the report below the brief. Do not change the brief.
- The new Unity copy, outside Git

### Protected inputs and non-goals

Every file tracked on `main`, and all earlier worktrees and Unity copies. Never open the repository's own Unity project. No change to houses, walls, stair, light, anti-aliasing, ambient occlusion, or gameplay. No new wet or shiny ground.

### Acceptance criteria

| # | Criterion | Check |
| --- | --- | --- |
| 1 | No water left | Smoothness (alpha) of `T_S1_Lane_BaseSmooth`: highest value at most 128 of 255 (now 246). No puddle probe, no anchor, and no specular map on the lane in the scene |
| 2 | Only the puddle places changed on the ground | `T_S1_Lane_BaseSmooth` against the third delivery: pixels that changed lie in and around the four puddles, at most 6 % of the map (director's calculation: 4.6 %) |
| 3 | The place looks like the drawing | `road.jpg`, x 470–770, y 610–670: average 55 to 80 of 255 (now 47, drawing 67), R/G 1.0 to 1.2 (drawing 1.08) |
| 4 | Shapes | Only `S1_Lane`, `S1_Lane_Walk`, `S1_Lane_Weeds`, and `S1_Wedge` may differ from the third delivery, and only near the puddles, by at most 3 cm in height. Visible ground and walking surface at most 2 cm apart on open ground, not counting stair and wall borders |
| 5 | Nothing else changed | Shader, wall materials, and the two break images are byte-equal to the third delivery. The local comparison in `check_pictures.py` lists no changed place outside the ground |
| 6 | The scene builds and still works | Build exit 0, 0 compile or shader errors, 0 missing materials, 0 Console errors in Play. Home to lot and back, stoop, both lane walls, and wedge, presets 1 and 2: never stuck. Flood fill in both street states: 0 cells leave the map |
| 7 | Limits and protected files | Image files together at most 16 MB. Hashes of protected files unchanged. `git status` shows only the writable paths. Evidence under 15 MB |
| 8 | The lane looks good without water, nothing flickers | **Owner only, in Play Mode** |

The limits in 1 to 4 are the director's assumptions. If one cannot be met, report the number instead of changing the look. The shader does not change, so no new frame-time measurement is needed. Run independent checks side by side.

### Report and stop condition

Append below this brief: the checkpoint fields from `docs/DEVELOPMENT_WORKFLOW.md`, results for criteria 1–7 with commands and numbers, every check that did not run, what differs, and a short **Play Mode checklist in Turkish** with the exact folder for Unity Hub, the scene, and the keys. The checklist also asks whether broken plaster edges and cracks flicker while walking: nobody has judged that in the third delivery yet.

**Stop there.** Do not commit, push, open a PR, merge, or delete anything. Keep the Unity copy until the Owner has walked it.
