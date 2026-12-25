# A-SCENE1-CORNER-03 — Test corner, second correction: puddles and a faster plaster shader

## Implementation Brief (approved by the Owner, 2026-12-26)

- **Task ID:** `A-SCENE1-CORNER-03`
- **Developer role:** Developer A. Terminal Claude Code implements, the Claude desktop session directs and reviews, and the Owner judges in Play Mode.
- **Branch and workspace:** new worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-corner-03` on new branch `env/a-scene1-corner-03`, from the `main` commit named in the kickoff prompt.
- **Unity copy:** new, `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-corner-03\FavelaURPTest`
- **Relevant skill:** `favela-unity-pipeline`

**Goal.** Two fixes, nothing else. The Owner walked `A-SCENE1-CORNER-02`: everything except the puddles is "very beautiful and satisfying", and the flicker at the windows seems to have stopped. So **the look of the walls, ground, colors, and cracks is approved and must not change.**

### Starting point

The second delivery is **not committed**. It is in `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-corner-02`. Read the report at the end of its `verification/A-SCENE1-CORNER-02/README.md`. Copy its untracked files into the new worktree at the same paths, with their `.meta` files, and leave out captures, reports, and hash lists. Copy its `scripts/` to this task's `scripts/` and adapt them there. You may edit the copied files in place.

All older worktrees and Unity copies are read-only. The Owner may have one open: do not close Unity, and do not copy its `Library/`.

### Task scope

**1. Puddles.** [Now and approved, side by side](reference/puddle_now_vs_approved.jpg): left the Unity scene, right the approved drawing. Top: from the road. Bottom: coming up the stair.

- From the road the near puddle is almost black. **From the stair half of it is red and looks like blood.** Neither may stay.
- Cause: the water is a full mirror (`_MetallicGlossMap` 1 in the water), so nothing of the ground shows, and the one probe puts reflections in the wrong place. The red is probably the maroon door of `S1_E3`; this is not proven.
- Target: a thin film of clear water over **wet, darker concrete that stays visible**, with a weak, calm reflection of sky and walls. Place, size, and flat normals stay.
- Starting values (estimates): metallic 0 to 0.3 in the water, ground color in the water about half as bright as the dry concrete beside it, smoothness as now.
- `Box Projection` stays off. The lane keeps `URP/Lit` if that is enough.
- Check all four puddles from both walking directions, at child and adult eye height. No puddle may show a strong red or black area.

**2. Faster plaster shader.** `FavelaTriplanarLitBroken.shader` costs about 0.9 to 2.4 ms in `road`, `stair`, `top`, `lane`, `back`, and `house`. Before 24 more houses use it, make it cheaper **without a visible change**.

- What the director read in the code: near an edge, `FavelaLayers` runs nine times per pixel in the picture pass and six times in the `DepthNormals` pass. Each run evaluates several 4-octave noises and two 3 × 3 cell searches. By the director's calculation on three walls, 14 to 30 % of the wall area takes this path, although only 3 to 6 % has fallen plaster.
- Ideas, your choice: read the chip pattern and the fine noise from one small tiling texture, use fewer samples when an edge is far away, and skip the edge work in `DepthNormals` where it cannot be seen. A smaller search distance alone helps little: the present one is close to what the chips need.
- Every crack starts at a broken edge that the generator computes with the same formula. If the outline moves, move the cracks with it.
- Measure which part costs how much before and after. Do not guess.

**3. Scene and captures.** Build `Assets/Scene1Production/Scene1_Corner_R3.unity` like `Scene1_Corner_R2`, with the same picture settings. Capture the same views and close-ups, plus the four puddles from both directions. One contact sheet: second delivery, now, approved. **Open every picture.** List what differs.

### Writable paths

- The files copied from the second delivery, and new files in `Assets/Favela/Shaders/`, `Materials/Scene1/`, and `Textures/Scene1/`, with `.meta` files
- `verification/A-SCENE1-CORNER-03/scripts/**`, `captures/**`, `data/**`
- This `README.md`: append the report below the brief. Do not change the brief.
- The new Unity copy, outside Git

### Protected inputs and non-goals

Every file tracked on `main`, and all earlier worktrees and Unity copies. Never open the repository's own Unity project. No change to houses, lane shape, collider, light, glass, brick, anti-aliasing, ambient occlusion, or gameplay.

### Acceptance criteria

| # | Criterion | Check |
| --- | --- | --- |
| 1 | Shapes unchanged | All mesh objects equal to the second delivery. Only `*_Cracks` may differ, and only if the outline moved |
| 2 | Near puddle from the road | `road.jpg`, x 470–770, y 610–670: average 35 to 60 of 255 (now 20, approved 55) |
| 3 | Near puddle from the stair | `house.jpg`, x 610–670, y 754–765: R/G at most 1.25 (now 2.68, approved 0.80) and average at least 28 |
| 4 | Walls look the same | `lane.jpg`, `top.jpg`, `house.jpg` against the second delivery, outside the puddles: average difference at most 2 of 255. Broken edges at 0.5 m as sharp as before, compared side by side |
| 5 | Faster | In one session, alternating at least twice: old plaster shader, second delivery's shader, new shader. The extra time of the new shader over the old one is at most half of today's in `lane` and `back` (today about 2.4 and 2.3 ms), and at most 1.2 ms in every view |
| 6 | The scene builds and still works | Build exit 0, 0 compile or shader errors, 0 missing materials, 0 Console errors in Play. Home to lot and back, stoop, both lane walls, and wedge, presets 1 and 2: never stuck. Flood fill in both street states: 0 cells leave the map |
| 7 | Limits and protected files | New image files together at most 16 MB. Hashes of protected files unchanged. `git status` shows only the writable paths |
| 8 | Puddles look like water, nothing else changed, nothing new flickers | **Owner only, in Play Mode** |

The color limits and the time limits are the director's assumptions. If criterion 5 cannot be reached without a visible change, keep the look, stop there, and report the numbers. Run independent checks side by side. The frame-time runs need the machine to themselves.

### Report and stop condition

Append below this brief: the checkpoint fields from `docs/DEVELOPMENT_WORKFLOW.md`, results for criteria 1–7 with commands and numbers, the cost of each shader part, every check that did not run, what differs, and a short **Play Mode checklist in Turkish** with the exact folder for Unity Hub, the scene, and the keys.

**Stop there.** Do not commit, push, open a PR, merge, or delete anything. Keep the Unity copy until the Owner has walked it.
