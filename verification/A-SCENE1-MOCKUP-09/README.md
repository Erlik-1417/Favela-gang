# A-SCENE1-MOCKUP-09 — Scene 1 grey mockup, revision 10 layout

## Implementation Brief (Plan approved by the Owner, 2026-12-25)

- **Task ID:** `A-SCENE1-MOCKUP-09`
- **Developer role:** Developer A. Terminal Claude Code implements, the Claude desktop session directs and reviews, and the Owner judges the result in Play Mode.
- **Branch and workspace:** new worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-mockup-09` on new branch `env/a-scene1-mockup-09`, from the `main` commit named in the kickoff prompt. Run `git status --short --branch` and `git lfs pull` first.
- **Unity copy:** `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-mockup-09\FavelaURPTest`. Make it from the new worktree's Unity project. You may seed `Library/` from `%LOCALAPPDATA%\Temp\favela-stageb-terrain-01\FavelaURPTest\Library`.
- **Relevant skills:** `favela-unity-pipeline`

**A small change to the eighth mockup: one house door moves, and one shading effect is switched off.** Everything else stays. Do not run the full test suite, and do not add tests beyond the criteria below. If something else looks wrong, write it in the report.

### Owner decisions this depends on

**1. The door.** The director had moved the wrong door in revision 9. The Owner meant the front door of the slanted, modelled house `S5B_C02`, beside the second yellow spot. It stands in the wedge between that house and `S1_E3`, about 0.4 m from the wall in front of it. It moves 2.35 m along its own wall, out of the wedge, and swaps places with the barred window.

- The porch roof and the stoop move with the door. The ground is lower there, so the stoop gets one more step.
- The window goes where the door was and becomes narrower, 0.91 m instead of 1.3 m.
- The meter box and its pipe stay.
- A filler closes a 6 cm slit between `S5B_C02` and `S1_E3`.
- The door of `S1_E3` stays where revision 9 put it.

**2. The flicker.** In the eighth mockup thin bars and lines still flickered with anti-aliasing on. The Owner switched the ambient occlusion (SSAO) off by hand in that copy and the flicker was gone (2026-12-25). It is off in this mockup, so the Owner can judge the whole walk without it.

Before and after: [S1_option_A_r10_approved.png](../A-SCENE1-ROUTES-01/maps/S1_option_A_r10_approved.png). The light and the orange door are only for the preview; keep the light and the grey of the scene.

### Layout data

- [data/mockup_layout.json](data/mockup_layout.json): new key `house_door_move`, and new `view_moments_added`. All other keys are the same as in `A-SCENE1-MOCKUP-08`.
- [data/c02_door.obj](data/c02_door.obj): the new meshes, one group per object.
- Street and gates do not change. Use [street_surface.obj](../A-SCENE1-MOCKUP-08/data/street_surface.obj) and [gates.obj](../A-SCENE1-MOCKUP-08/data/gates.obj) of the eighth mockup. The meshes that the layout file names as `data/street_surface.obj` and `data/gates.obj` are these two.

**Frame:** Blender metres. +X is east, +Y is north and uphill, +Z is up. Unity position = `(-X, Z, -Y)`. Faces are counter-clockwise seen from outside, as in `gates.obj`; the conversion mirrors them, so reverse the index order once. If the data disagrees with this brief, stop and report it.

### Starting point

The scripts of the eighth mockup are not committed. They are in:

`C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-mockup-08\verification\A-SCENE1-MOCKUP-08\`

Read its report, then copy the scripts into this task's `scripts/` and adapt them there. The worktrees and Unity copies of all earlier mockups are read-only: do not edit, clean, or delete them. The Owner may have one open, so do not close Unity or copy its `Library/`.

### Task scope

1. **Scene.** `Assets/Scene1Mockup/Scene1_Mockup_R9.unity` in the new Unity copy, built like the eighth mockup, with anti-aliasing on as there (MSAA 4x in the copy's `FavelaURP.asset`, SMAA High on the player camera).
2. **House.** Hide the six objects listed in `house_door_move.replaces`, renderer and collider. Add the six groups of the same names from `c02_door.obj`, in the same grey and with a mesh collider. The groups are complete replacements, not only the moved parts.
3. **Filler.** Add the group `S1_Joint_E3_C02` in the light grey of the new houses, with a collider.
4. **Ambient occlusion.** In the Unity copy only, switch the renderer feature `ScreenSpaceAmbientOcclusion` off in `Assets/Favela/Settings/FavelaURP_Renderer_StageB1.asset` (`m_Active: 0` in its block, today 1). Do not remove it, and do not change its values. Never change the repository's own project.
5. **Captures.** JPG, 1280 × 720: the two `view_moments_added` from 1.0 m eye height, with the anti-aliasing of the player camera. Look at both yourself.

Window runs of the eighth mockup overwrote Unity's saved window layout of this Windows user. Back up `%APPDATA%\Unity\Editor-5.x\Preferences\Layouts\current\default-6000.dwlt` before the capture run and restore it afterwards.

### Writable paths

- `verification/A-SCENE1-MOCKUP-09/scripts/**`, `data/**` (new files only), and `captures/**`
- This `README.md`: append the report below the brief. Do not change the brief.
- The new Unity copy named above, which stays outside Git

### Protected inputs

Everything else in the repository, including `unity/**`, `docs/**`, the two layout data files, and the other `verification/` folders, and the worktrees and Unity copies of the eight earlier mockups. Never open the repository's own Unity project for this task. `S5B_C02` is part of the approved architecture: its source files stay as they are, and only the mockup copy changes.

### Non-goals

No other house, gate, street, light, color, or camera change. No opening doors, textures, or Blender work. Do not make up for the missing corner shading with other settings.

### Acceptance criteria

| # | Criterion | Check |
| --- | --- | --- |
| 1 | The scene builds and opens | Batch build exits 0, 0 compile errors, 0 Console errors in the Play Mode run. Count the known `UnityEditor.Search` startup exception separately |
| 2 | The house matches the data | Bounds and triangle counts of the seven groups match `c02_door.obj` within 0.02 m. The six old objects neither render nor collide |
| 3 | Only the house changed | Compared with the geometry dump of the eighth mockup, no object differs other than the seven groups and the six hidden objects |
| 4 | The stoop works | Presets 1 and 2 walk from the second yellow spot onto the stoop up to the door and back: never stuck, never inside the wall |
| 5 | The route still works | Preset 1 walks from home to the lot and back once |
| 6 | No escape | One flood fill per state with preset 1: 0 cells leave the map |
| 7 | Anti-aliasing is on, ambient occlusion is off | Read back in Play Mode: MSAA 4 and SMAA on the active camera, and the feature `ScreenSpaceAmbientOcclusion` inactive on its renderer |
| 8 | The repository is untouched | Hashes of the repository's `unity/FavelaURPTest/Assets`, `ProjectSettings`, and `Packages` identical before and after. `git status` shows only the writable paths |
| 9 | The door looks right from the yellow spot and from the stair, no bars or lines flicker on the walk, and the picture is not too flat without the corner shading | **Owner only, in Play Mode** |

Run the criteria once on the final scene. If one fails, fix it, then rerun it and any other that the fix can affect. If it fails because the plan is wrong, keep the plan's values and report the numbers.

### What the director already measured

On the geometry dump of the eighth mockup, not in Unity: [check_r10.py](../A-SCENE1-ROUTES-01/scripts/check_r10.py), results in [check_r10_output.txt](../A-SCENE1-ROUTES-01/check_r10_output.txt). The door has 1.84 m free in front of its middle. In both states a flood fill finds no way out for child and adult, every reach point and yellow spot is reached, and the stoop can be stepped on. The slit between the houses is closed.

### Report and stop condition

Append below this brief: the checkpoint fields from `docs/DEVELOPMENT_WORKFLOW.md`, results for criteria 1–8 with commands and numbers, every check that did not run, anything added beyond this brief, and a short **Play Mode checklist in Turkish** with the exact folder to add in Unity Hub, the scene to open, and the keys.

**Stop there.** Do not commit, push, open a PR, merge, or delete anything. The Unity copy must stay in place until the Owner has walked it.
