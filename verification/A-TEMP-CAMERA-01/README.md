# A-TEMP-CAMERA-01 — W-dependent camera collapse stabilization and 1.80 m matte gray human mannequin

Persistent task specification adapted from `B-R1-CAMERA-01` under an explicit one-time Owner/Developer A cross-role exception while Developer B is temporarily unavailable. Execution checkpoints and validation evidence for Phases 1–3 are produced on `gameplay/a-temp-camera-01` and merged into this record upon integration.

## Task specification (brief)

```
Task ID: A-TEMP-CAMERA-01 (Phases 01A Diagnosis, 01B Sandbox Fix & Mannequin, 01C IntegratedR2 Derivative Integration; adapted from B-R1-CAMERA-01)
Developer role: Developer A (Codex A plans/reviews read-only; Claude Opus implements) under explicit one-time Owner exception to gameplay ownership rules while Developer B is temporarily unavailable. All gameplay changes must be documented for Developer B handback.
Branch and workspace: gameplay/a-temp-camera-01 from main @ 6dd1353 in dedicated worktree C:\Users\erlik\Desktop\Favela-gang-a-temp-camera-01 (disposable Unity copy outside the repo for batchmode probes/builds)
Task scope:
  - Phase 1 (A-TEMP-CAMERA-01A, diagnosis only): Reproduce the W-dependent third-person camera collapse in HybridCameraV2, empirically verify or refute suspected player self-collision (log exact hit collider, layer, distance, pivot, ahead, Distance, DesiredDistance, ExtraPitch, Shoulder, Openness), and run a disposable A/B control without modifying production scripts or protected scenes.
  - Phase 2 (A-TEMP-CAMERA-01B, after Phase 1 approval): Stabilize HybridCameraV2 without replacing its architecture, public API, layers, or serialized defaults; introduce a matte gray, anatomically readable 1.80 m human scale mannequin (visual only, zero colliders, wired to PlayableController.bodyRenderers); preserve physical CharacterController dimensions (1.80 m height, 0.30 m radius, (0, 0.90, 0) center, 0.02 m skinWidth, 0.30 m stepOffset, 50 deg slopeLimit); validate in a versioned sandbox scene (Sandbox_Gameplay_CameraR1.unity) across open ground, confined corner pocket, doorway, outside corner, and stairs.
  - Phase 3 (A-TEMP-CAMERA-01C, after Phase 2 approval): Integrate the validated camera and 1.80 m matte gray mannequin into a new versioned environment review scene derived from FavelaCompositionV2IntegratedR2.unity (FavelaCompositionV2IntegratedR2_CameraR1.unity), validate route parity (39/39) and real-environment camera behavior, and complete the Developer B handback change log.
Relevant skills: favela-gameplay-review (Codex), favela-gameplay-build, favela-unity-pipeline (Claude)
Writable paths:
  - Phase 1: verification/A-TEMP-CAMERA-01/** only
  - Phase 2: unity/FavelaURPTest/Assets/Favela/Scripts/HybridCameraV2.cs (minimal surgical edit), Assets/Favela/Materials/M_Mannequin_MatteGray.mat (+ .meta), Assets/Favela/Prefabs/PlayerMannequin_180cm.prefab (+ .meta, Prefabs.meta), Assets/Favela/Scenes/Sandbox_Gameplay_CameraR1.unity (+ .meta), verification/A-TEMP-CAMERA-01/**
  - Phase 3: unity/FavelaURPTest/Assets/Favela/Scenes/FavelaCompositionV2IntegratedR2_CameraR1.unity (+ .meta), verification/A-TEMP-CAMERA-01/**
Protected inputs:
  - HybridCamera.cs, PlayableController.cs, DoorLeaf.cs, ControlsHud.cs
  - Sandbox_Gameplay.unity, Sandbox_Environment.unity
  - FavelaCompositionV2PlayableR1.unity, FavelaCompositionV2IntegratedR1.unity, FavelaCompositionV2IntegratedR2.unity
  - All blend/approved/**, blend/active/**, export/**, ProjectSettings/**, Packages/**, and unrelated scripts/materials/scenes
  - No new Unity packages, no animation frameworks, no replacement camera architecture
Acceptance criteria:
  - Diagnosis separated from production edits; root cause proven with per-frame telemetry and visual captures before editing HybridCameraV2.cs.
  - Surgical HybridCameraV2 fix removes W-dependent collapse while preserving wall/door/corner/stair collision safety (>= 0.20 m clearance in sandbox W segments, 0% occlusion, non-W segments unchanged within 0.01 m).
  - 1.80 m matte gray mannequin has 0 colliders, readable anatomy and facing cue, soles at y = 0.00 m, crown at y = 1.80 m, all renderers wired to bodyRenderers, and unchanged CharacterController dimensions.
  - IntegratedR2 derivative scene preserves all 68 IntegratedR2 meshes/GUIDs and passes 39/39 route self-test plus environment camera checks.
  - Complete Developer B handback log documenting every modified/created file, GUID, rationale, automated vs unperformed manual Play Mode checks, and open items.
Approval requirements:
  - Stop gates after Phase 1 (diagnosis), Phase 2 (sandbox validation), and Phase 3 (IntegratedR2 derivative validation + Owner manual Play Mode).
  - No push or merge to main without explicit Owner approval.
```

---

*Execution record below: Phases 1-3 checkpoints, validation evidence, Owner manual Play Mode PASS and the Developer B handoff log, produced on `gameplay/a-temp-camera-01` and merged under the approved task brief above.*

# A-TEMP-CAMERA-01: Phase 1 diagnosis of the W-dependent camera collapse

**Result: confirmed. The camera hits the player's own collider.** In `HybridCameraV2`, the look-ahead fit `Fit(ahead, back, …)` sweeps backward from a point 0.72 m in front of the walking player. That sweep hits the player's own `CharacterController` ("Player", layer 0). The pitch search then drives the camera up and in. The same thing happens in the shoulder test, `Blocked(ahead, off)`. A disposable A/B run removes the W-dependent collapse in all six test scenarios when the player's own colliders are skipped. The collision-safety measures stay at the baseline level.

> **Evidence kept in Git.** Git keeps the reports, scripts, all `summary_*.csv`, `setup_*.txt`, `thresholds*.md`, the JSON reports, the 7 route self-test screenshots, and the 25 key captures cited below. It does not keep the raw per-frame `telemetry_*.csv` files (8 files, about 43 MB), the remaining bulk captures (185 PNGs) or the Unity batch `logs/` (git-ignored).
>
> They regenerate deterministically, with a fixed 1/60 s step and scripted input, in the disposable Unity copy:
> - Phase 1: `probe/run_diag.ps1`
> - Phase 2: `phase2/run_phase2.ps1 -Variants P2,A0 -Settle 4 -OutName telemetry_settle4`
> - Phase 3: `phase3/run_phase3.ps1`
>
> `check_thresholds.ps1` and `check_phase3.ps1` read those CSVs, so run the matching runner first. Paths below marked *(regenerated locally)* are not in Git.

## Checkpoint

```
Task ID:              A-TEMP-CAMERA-01A (Phase 1, diagnosis only; adapted from B-R1-CAMERA-01)
Developer role:       Developer A, one-time Owner exception to gameplay ownership (Developer B unavailable)
Branch and workspace: gameplay/a-temp-camera-01 from main @ 6dd1353,
                      worktree C:\Users\erlik\Desktop\Favela-gang-a-temp-camera-01
                      disposable Unity copy %LOCALAPPDATA%\Temp\favela-camera-diag\FavelaURPTest (outside the repository)
Modified files:       none outside verification/A-TEMP-CAMERA-01/ (no Unity asset, script, scene or ProjectSettings change)
Output assets:        none (diagnosis only)
Visual evidence paths: verification/A-TEMP-CAMERA-01/telemetry/captures/ (4 key PNGs in Git: A/B open_ground W walk 0.7 s and 1.5 s;
                      the full 63, 21 per variant A/B/C, are regenerated locally)
Validation results:   automated batch Play Mode, Sandbox_Gameplay, 3 variants x 9,285 frames at a fixed 1/60 s step, 0 compile errors
Unperformed checks:   manual keyboard-and-mouse play; IntegratedR2 / PlayableR1 runtime parity (static check only, see below);
                      true small-room scenario (the sandbox has no room); production fix and regression tests (Phase 2)
Known limitations:    see "Limits of this evidence"
Approval requirements: STOP. Owner + Codex A review this evidence before any Phase 2 brief.
                      No production edit, mannequin, new scene, commit, push or merge has been made.
```

## Method

- **Variant A (baseline):** the production `HybridCameraV2`, unchanged.
- **Variant B (proposed fix):** `HybridCameraV2SelfFiltered`. It is generated by `probe/run_diag.ps1` as a verbatim text copy of the protected `HybridCameraV2.cs`. Only two things change:
  - the class name;
  - the four `Physics.SphereCast(` calls become `CastNoSelf(`. This helper keeps SphereCast's behaviour but skips colliders under `target` and initial overlaps.

  The generated source is saved as `probe/generated_HybridCameraV2SelfFiltered.cs.txt`. The script asserts that there are exactly four SphereCast calls.
- **Variant C (control):** production `HybridCameraV2` with `lookAheadTime = 0`, set in memory. This isolates the look-ahead pivot.
- **Probe (`probe/CamDiagProbe.cs`):** installed only in the disposable copy, with `DefaultExecutionOrder(32000)` so it runs after the camera's `LateUpdate` on the same physics state.
  - Each frame it re-runs every `HybridCameraV2` query with the production parameters (`~0` mask, `QueryTriggerInteraction.Ignore`).
  - It records hit collider name, type, layer and distance, and whether the collider belongs to the player.
  - It reads the camera's private `pivotY`, and gets `ahead` by calling `LookAheadPivot` through reflection.
  - Input comes from `PlayableController.inputOverride`.
- **Scenarios:** `open_ground`, `confined_corner_pocket` (between Corner Walls A/B), `doorway` (door open), `outside_corner_wallA`, `stairs_up`, `stairs_down`.
- **Input segments per scenario:** idle, W walk, W+Shift run, S, A, D, W with a 66°/s yaw sweep, and idle with the same yaw sweep. Each segment starts with a teleport and a 1.5 s settle.
- **Rerun:** `powershell -File verification/A-TEMP-CAMERA-01/probe/run_diag.ps1 -Variants A,B,C`. Unity must not have the copy open.

## Evidence

### 1. Reproduction: open ground, W walk, frames from `telemetry/telemetry_A.csv` *(regenerated locally)*

| segT (s) | speed | ahead offset (m) | `Fit(ahead)` hit, distance | fit (m) | Distance (m) | ExtraPitch (°) | Shoulder (m) |
|---|---|---|---|---|---|---|---|
| 0.00 | 0.0 | 0.00 | none | 3.40 | 3.40 | 0.0 | 0.45 |
| 0.05 | 0.7 | 0.32 | none (start sphere overlaps the capsule, so SphereCast ignores it) | 3.40 | 3.40 | 0.0 | 0.45 |
| 0.10 | 1.4 | 0.63 | **Player / CharacterController / layer 0**, 0.117 | **0.07** | 3.38 | 0.2 | 0.29 |
| 0.30 | 1.6 | 0.72 | Player / CharacterController, 0.263 | 0.21 | 2.40 | 11.5 | 0.01 |
| 0.70 | 1.6 | 0.72 | none (camera now pitched over the capsule) | 3.40 | **0.62** | 25.0 | 0.26 |
| 1.45 | 1.6 | 0.72 | none | 3.40 | 2.99 | 27.3 | 0.44 |

How the collapse unfolds:

1. When the ahead offset passes about 0.62 m (capsule radius 0.30 plus feeler sphere 0.20 + 0.12), the start sphere stops overlapping the capsule. From then on, `Fit(ahead, back)` sweeps back through the player.
2. `want` collapses to about 0.1–0.2 m. `Distance` closes at `closeMaxSpeed` (6 m/s).
3. Meanwhile the pitch search keeps choosing +28° to +36°. That is the first pitch whose sweep clears the capsule top: atan(0.62 / 0.72) ≈ 41° total, from 14° base + 28°.
4. Result: a deep close-up at 0.62 m around 0.7 s (`captures/A_open_ground_W_walk_t0.7.png`). Then, for as long as W is held, the camera hangs steeply overhead at +27° (`A_open_ground_W_walk_t1.5.png`).
5. Variant B at the same moments stays at 3.40 m, 0°, 0.45 m shoulder (`B_open_ground_W_walk_t0.7.png`, `t1.5.png`).
6. W+Shift run shows a smaller rise (+4°, minimum 2.57 m). Its ahead point is 1.53 m out, so a lower pitch already clears the capsule.

### 2. Attribution: which queries hit the player (variant A, all act frames)

| Query | Code | Self-hit frames | Collider |
|---|---|---|---|
| `Fit(ahead, dir)` inside the pitch search | `HybridCameraV2.cs:107` → `Fit` `:205-210` (SphereCast `:207`) | 1,926 (base-pitch candidate) | Player (`CharacterController`, layer 0) |
| `Fit(ahead, back)` for `want` | `:119` → `:207` | 514 | Player |
| `Blocked(ahead, off)` shoulder test | `:130` → `Blocked` `:176-180` (SphereCast `:179`) | 206 | Player |
| `Fit(pivot, …)`, `Blocked(pivot, …)` | `:107/:119/:126/:130/:137` | 0 | the pivot (y = 1.5 m) is inside the capsule, so the initial overlap is ignored |
| `LookAheadPivot` SphereCast | `:190` | 0 | starts inside the capsule |
| Safety SphereCast | `:148` | 0 | starts at the pivot |
| `Overlaps` | `:196-202` | n/a | already excludes `ownCollider` |
| `HybridCamera.MeasureOpenness` (8 rays + ceiling) | `HybridCamera.cs:76-87` | **0** | rays start inside the capsule. **Not implicated: `HybridCamera` needs no change.** |

- Self-hits appear only in W segments: walk, run and W yaw sweep, in all six scenarios.
- They are 0% in idle, S, A, D and idle yaw sweep.
- With S or strafing, the ahead point lies behind or beside the player, so the backward sweep never crosses the capsule.
- The only collider on the player hierarchy is the `CharacterController`. `PlayerBody` and `PlayerFacingMarker` have no colliders (`telemetry/setup_A.txt`).

### 3. A/B control: W segments (`telemetry/summary_{A,B,C}.csv`)

| Scenario / segment | Mean distance A → B (m) | Min distance A → B (m) | Mean ExtraPitch A → B (°) | Min clearance A → B (m) | Body hidden A → B |
|---|---|---|---|---|---|
| open_ground W walk | 2.69 → **3.40** | 0.61 → **3.40** | 23.8 → **0** | 1.0 → 1.0 | 0 → 0 |
| open_ground W run | 3.36 → 3.64 | 2.57 → 3.40 | 4.0 → 0 | 1.0 → 1.0 | 0 → 0 |
| open_ground W yaw sweep | 2.54 → 3.40 | 0.62 → 3.40 | 23.1 → 0 | 1.0 → 1.0 | 0 → 0 |
| confined_corner_pocket W walk | 2.18 → 3.39 | 0.50 → 3.34 | 9.1 → 0 | 0.26 → 0.97 | 0 → 0 |
| doorway W walk | 1.45 → 2.69 | 0.38 → 1.46 | 26.2 → −2.5 | 0.30 → 0.21 | **18.8% → 0%** |
| doorway W run | 2.00 → 2.52 | 0.57 → 1.67 | 12.5 → −2.2 | 0.22 → 0.28 | 0 → 0 |
| outside_corner_wallA W walk | 2.64 → 3.40 | 0.55 → 3.40 | 23.6 → 0 | 0.39 → 0.24 | 0 → 0 |
| outside_corner_wallA W yaw sweep | 2.10 → 2.82 | 0.51 → 1.30 | 23.1 → 7.9 | 0.50 → 0.48 | 0 → 0 |
| stairs_up W walk | 2.18 → 2.98 | 0.28 → 2.09 | 23.9 → −1.7 | 0.21 → 0.21 | **13.8% → 0%** |
| stairs_up W yaw sweep | 1.39 → 2.74 | 0.28 → 1.16 | 21.6 → 3.4 | 0.21 → 0.21 | **15.2% → 0%** |
| stairs_down W walk | 2.58 → 3.40 | 0.62 → 3.40 | 22.1 → 0 | 1.0 → 1.0 | 0 → 0 |

How the collision-safety measures were defined:

- **Clearance:** the nearest non-player collider within 1 m of the camera.
- **Occlusion:** a pivot→camera ray hitting non-player geometry.

What the run shows:

- **No contact with geometry:** in B, the minimum clearance across all W segments is 0.207 m. That is above the 0.20 m safety sphere (`collisionRadius`) and far above the 0.05 m near clip.
- **Clearance lower than A in 7 W segments**, by 0.003–0.15 m:
  - doorway W walk 0.30 → 0.21 and doorway W yaw sweep 1.0 → 0.36;
  - outside corner W walk 0.39 → 0.24, W run 0.32 → 0.26 and W yaw sweep 0.50 → 0.48;
  - stairs_up W walk and W run 0.21 → 0.207.
  - The cause: B's camera stays at its intended distance, back near the jambs and walls. A's camera had collapsed onto the player, which happened to put it farther from the walls.
  - Lower clearance with no penetration is the expected trade-off of not collapsing. Phase 2 should keep "≥ 0.20 m" as the regression bound, not "≥ A".
- **Non-W segments:** clearance in B is never below A.
- **No occlusion:** 0% of frames are occluded in any variant or scenario.
- **Constrained:** `Constrained` goes from 30.9% to 0% in doorway W walk and from 14.1% to 0% in doorway W run.
- **Non-W segments:** B is identical to A within 0.01 m. The fix does not touch any path that was not self-hit.
- **Variant C:** also removes the collapse, but only by switching off the look-ahead. That loses the intended early close-in at door jambs: doorway W walk steady distance is 2.22 m in B against 2.56 m in C. So C is a diagnostic control, not a fix.

### 4. Other contributors (not self-collision; identical in A, B and C)

| Case | Value | Cause |
|---|---|---|
| outside_corner_wallA D strafe | distance 0.93 m mean, 0.22 m min; 26.6% body hidden; clearance 0.12 m | The player strafes along the door wall. The camera is squeezed between the player and Door Frame Left/Lintel behind. This is legitimate wall avoidance. |
| stairs_up A/D strafe | distance 2.0–2.3 m, extra pitch +20–23°; 11% body hidden (A strafe) | The door wall at z = 3 is behind the camera. Legitimate rise. |
| idle yaw sweeps near walls | minimum distance 0.53–2.1 m | Sweeping the camera across walls. Legitimate. |
| Shoulder collapse at W onset (A only) | 0.45 → 0.006 m | `Blocked(ahead, off)` self-hit; resolved by the same fix. |

The squeeze between the player and the door wall during strafing is a separate camera-quality topic for Developer B: the body hides at 0.45 m and clearance is 0.12 m. It is not part of the W bug, and the Phase 1 fix should not address it.

## Proposed minimal fix (Phase 2, needs approval)

All changes are in `HybridCameraV2.cs` only. This keeps the architecture, public API, serialized fields and layers unchanged:

1. **Add a private helper, `CastNoSelf(origin, radius, direction, out hit, maxDistance, mask, query)`.** It wraps `Physics.SphereCastNonAlloc` on a reused buffer and skips three kinds of hit:
   - colliders whose transform `IsChildOf(target)`;
   - initial overlaps (`distance <= 0 && point == Vector3.zero`), matching `Physics.SphereCast`;
   - otherwise it returns the nearest remaining hit.

   This follows the self-exclusion that `Overlaps()` (`:196-202`) already does.
2. **Replace the SphereCast in `Fit` (`:207`) and in `Blocked` (`:179`).** These two calls are the proven causes.
3. **Also replace the SphereCasts in `LookAheadPivot` (`:190`) and the safety cast (`:148`).** They showed no self-hits here, but this keeps every query consistent if a future mannequin adds child colliders. It is exactly variant B.
4. **Leave `HybridCamera.cs` unchanged.** `MeasureOpenness` had 0 self-hits.
5. **Regression check:** reuse this probe as an automated check. Pass conditions in `Sandbox_Gameplay`:
   - zero `Fit`/`Blocked` self-hits in the camera's effective query;
   - open-ground W walk keeps min distance ≥ 0.95 × DesiredDistance and |ExtraPitch| < 1°;
   - clearance stays at or above 0.20 m in every segment;
   - 0% occlusion.
   Then manual keyboard-and-mouse play.

An alternative is to put the player on its own layer and leave it out of the camera mask. That would change layers, which the environment and gameplay contract says A and B must agree on first. It is not recommended for this fix.

## Phase 2 mannequin plan (not started)

- **Model:** a 1.80 m, anatomically readable human mannequin in matte gray, built from primitives or a simple mesh. Readable head, neck, torso, pelvis, upper and lower arms, hands, thighs, shins and feet. Shoulder width about 0.45 m, eye height about 1.68 m, so the pivot at 1.5 m frames the upper chest. Facing direction readable from the nose or feet.
- **Physics unchanged:** keep the existing `CharacterController` exactly: height 1.80 m, radius 0.30 m, center 0.90 m, skinWidth 0.02 m. The mannequin is visual only, with **no colliders on the body parts**. That keeps the self-filter simple and leaves player/door overlap logic (`GuardDoors`) unchanged.
- **Body hiding:** the mannequin's renderers replace `PlayerBody` and `PlayerFacingMarker` in `PlayableController.bodyRenderers`, so the camera's near-hide behaviour still works. Consider `ShadowCastingMode.ShadowsOnly` instead of disabling the renderers, so the shadow stays when hidden. That is a separate decision.
- **Scene and material:** a new scene, `Sandbox_Gameplay_CameraR1.unity`, derived from `Sandbox_Gameplay` (only once briefed), and a new material. No shared materials or packages; animation is out of scope.
- **Order:** apply the camera fix first, re-run this probe as the regression baseline, then add the mannequin and re-run. Footprint and pivot must still match the 0.30 m capsule.

## Runtime parity with IntegratedR2 and PlayableR1 (static check only)

`FavelaCompositionV2IntegratedR2.unity` and `FavelaCompositionV2PlayableR1.unity` were read but not opened in Unity. Each has:

- one `HybridCameraV2` with the same values: `pivotHeight` 1.5, `collisionRadius` 0.2, `feelerExtraRadius` 0.12, `lookAheadTime` 0.45;
- one `CharacterController`, 1.8 m × 0.3 m.

The mechanism depends only on these values, not on environment geometry, so the same self-hit is expected there. **It was not run in those scenes.**

## Limits of this evidence

- **Automated batch Play Mode only:**
  - fixed 1/60 s step and scripted input;
  - mouse look is a constant `look.x` of 0.5 per frame;
  - **no manual keyboard-and-mouse play was performed.**
- **Probe timing:** the probe re-runs each query after the camera's `LateUpdate`, using that frame's smoothed pitch and shoulder. Its pitch-search replay (`repBestExtra`) reproduces the camera's own search, which is not logged directly. The values are consistent: repBestExtra is 28°, and ExtraPitch converges to 27.3°.
- **Query columns in variant B:** the probe always logs the **unfiltered** query. Variant B's `fitASelfPct` (~96%) therefore shows hits that B's camera ignores. The camera outputs (Distance, ExtraPitch and so on) are B's own.
- **`SnapLog`:** production caps it at 12 entries, so `setup_*.txt` holds only the first 12 snaps of each run.
- **No small room:** the sandbox has no enclosed room. The corner pocket is the most confined case available.

## Files

```
verification/A-TEMP-CAMERA-01/
  README.md                                   this report
  probe/CamDiagProbe.cs                       runtime probe (disposable copy only)
  probe/Editor/CamDiagRunner.cs               batch entry: opens Sandbox_Gameplay (unsaved), enters Play Mode
  probe/run_diag.ps1                          installs the probe, generates variant B, runs A/B/C, collects output
  probe/generated_HybridCameraV2SelfFiltered.cs.txt   exact variant-B source used
  telemetry/telemetry_{A,B,C}.csv             per-frame telemetry (9,285 frames each, 96 columns)   (regenerated locally)
  telemetry/summary_{A,B,C}.csv               per scenario/segment aggregates (act phase)
  telemetry/setup_{A,B,C}.txt                 player collider inventory, variant setup, SnapLog, capture list
  telemetry/captures/                         4 key 1280x720 frames: {A,B}_open_ground_W_walk_t{0.7,1.5}.png
                                              (full 63-frame set regenerated locally)
  logs/unity_variant_{A,B,C}.log              Unity batch logs                                       (git-ignored, local)
```

## Developer B handoff

- The W-collapse is a camera self-collision bug, not a controller or input bug. `PlayableController` is unchanged and correct here.
- The fix is local to `HybridCameraV2`'s cast helpers. It does not change tuning, public API or layers.
- Still open for Developer B:
  - the door-wall squeeze during strafing (section 4);
  - whether to replace body-hiding with shadows-only;
  - final camera tuning against the provisional contract values;
  - a real small-room test once a room exists.
- Rerun `probe/run_diag.ps1` in a disposable copy after any camera change. Compare `summary_*.csv` against this baseline.

---

# A-TEMP-CAMERA-01B: Phase 2 camera fix and 1.80 m mannequin

**Result: every automated check passes.**
- **Camera fix:** `HybridCameraV2` now ignores the player's own colliders.
- **Mannequin:** a visual-only, 1.80 m, matte gray mannequin replaces the capsule in a new versioned scene, `Sandbox_Gameplay_CameraR1`.
- **Regression probe:** all 45 thresholds pass. The 15 structural checks pass.
- **Not done:** manual keyboard-and-mouse play. That is the Owner's checklist below.

## Phase 2 checkpoint

```
Task ID:              A-TEMP-CAMERA-01B (Phase 2: production camera fix + 1.80 m matte gray mannequin in versioned sandbox)
Developer role:       Developer A, one-time Owner exception to gameplay ownership (Developer B unavailable)
Branch and workspace: gameplay/a-temp-camera-01 (base 6dd1353), worktree C:\Users\erlik\Desktop\Favela-gang-a-temp-camera-01
                      Unity project: C:\Users\erlik\Desktop\Favela-gang-a-temp-camera-01\unity\FavelaURPTest
                      Scene: Assets/Favela/Scenes/Sandbox_Gameplay_CameraR1.unity
                      Validation ran in the disposable copy %LOCALAPPDATA%\Temp\favela-camera-diag\FavelaURPTest (never in the repo project)
Modified files:       unity/FavelaURPTest/Assets/Favela/Scripts/HybridCameraV2.cs (+24 / -5; .meta untouched; CRLF kept, no BOM)
Output assets:        Materials/M_Mannequin_MatteGray.mat (+.meta), Prefabs.meta, Prefabs/PlayerMannequin_180cm.prefab (+.meta),
                      Scenes/Sandbox_Gameplay_CameraR1.unity (+.meta)
Visual evidence paths: verification/A-TEMP-CAMERA-01/phase2/telemetry_settle4/captures/ (8 key PNGs in Git, listed under "Captures";
                      the full 42, P2_* fixed and A0_* pre-fix at 1280x720, are regenerated locally)
Validation results:   structure 15/15 PASS (phase2/structure_report.json); regression 45/45 PASS (phase2/thresholds_settle4.md);
                      0 compile errors in the build, verify and probe runs; 0 missing scripts; 205 .meta GUIDs, 205 unique
Unperformed checks:   manual keyboard-and-mouse Play Mode (Owner checklist below); opening the scene in the interactive Editor;
                      IntegratedR2 / PlayableR1 (out of scope until Phase 3); true small-room test (no room in the sandbox)
Known limitations:    see "Phase 2 limitations"
Approval requirements: STOP. Owner manual Play Mode PASS on Sandbox_Gameplay_CameraR1 before Phase 3 (IntegratedR2 derivative).
                      Nothing committed, pushed or merged.
```

## Change log (Developer B handoff)

| File | GUID | Change | Rationale |
|---|---|---|---|
| `Assets/Favela/Scripts/HybridCameraV2.cs` | `34a84d735fd1bb7449d7e83082d96088` (unchanged) | Adds private `castBuffer` and `CastNoSelf(...)`. The 4 `Physics.SphereCast(` calls in `Fit`, `Blocked`, `LookAheadPivot` and the safety cast become `CastNoSelf(`. `Overlaps()` also skips colliders under `target`. | Phase 1 proved that `Fit(ahead, …)` and `Blocked(ahead, …)` hit the player's own `CharacterController`. Public API, serialized fields and defaults, layers, tuning and the body-hide rule (`r.enabled = Distance > hardBodyHideDistance`) are unchanged. |
| `Assets/Favela/Materials/M_Mannequin_MatteGray.mat` | `86bddfc25746e034e9d72b5d6acfcf1e` | New. URP Lit, base color (0.5, 0.5, 0.5), smoothness 0.15, metallic 0. | A dedicated matte neutral gray. No shared or environment material was touched. |
| `Assets/Favela/Prefabs.meta` (folder) | `7911c7f8c3ec96d44a675f7c3946864a` | New folder. | Holds the prefab. |
| `Assets/Favela/Prefabs/PlayerMannequin_180cm.prefab` | `8cd68b38cf8373d4da49075d49d4033a` | New. 27 MeshRenderers built from Unity built-in primitives, **no colliders**. Soles at local y = 0, crown at 1.80 m, facing +Z. | A readable 1.80 m human-scale stand-in for camera and framing review. Visual only. |
| `Assets/Favela/Scenes/Sandbox_Gameplay_CameraR1.unity` | `e1614604bc4d35f49902b1c70efcd238` | New. `AssetDatabase.CopyAsset` of `Sandbox_Gameplay.unity` (original untouched). Removes `Player/PlayerBody` and `Player/PlayerFacingMarker`, adds the prefab instance under `Player` at local 0, and sets `PlayableController.bodyRenderers` to the 27 mannequin renderers. | Versioned review scene. Every other object, reference and value is as in `Sandbox_Gameplay`. |

The camera diff is exactly the helper, the 4 call sites and the `Overlaps` condition: `git diff -- unity/FavelaURPTest/Assets/Favela/Scripts/HybridCameraV2.cs`.

**Not modified:** `HybridCamera.cs`, `PlayableController.cs`, `DoorLeaf.cs`, `ControlsHud.cs`, `Sandbox_Gameplay.unity`, `Sandbox_Environment.unity`, the R1/IntegratedR1/IntegratedR2 scenes, `ProjectSettings/**`, `Packages/**` and `blend/**`. The Unity project in the repository was never opened, so it produced no Editor-generated noise.

**Mannequin anatomy** (metres; soles at y = 0, facing +Z):

| Part | Measure |
|---|---|
| Feet | box 0.095 × 0.07 × 0.26, toes forward |
| Shins | to 0.53 |
| Knees | 0.51 |
| Thighs | to 0.95 |
| Pelvis | 0.93 |
| Abdomen | 1.09 |
| Chest | 1.31, 0.36 wide |
| Neck | 1.48–1.58 |
| Head | 0.165 × 0.23 × 0.20, crown 1.80 |
| Eye line (just below the brow) | 1.675 |
| Facing cues | brow block and nose on the +Z face, plus the feet |
| Shoulder (deltoid) span | 0.45 |
| Arms | 8° A-pose, so the hands (about 0.70 m) clear the hips |

## Validation

### Structure (`phase2/structure_report.json`, `FavelaCameraR1Builder.Verify`)

| Check | Measured |
|---|---|
| Missing scripts in `Sandbox_Gameplay_CameraR1` | 0 |
| `CharacterController` | height 1.8, radius 0.3, center (0, 0.90, 0), skinWidth 0.02, stepOffset 0.3, slopeLimit 50 |
| Camera rig | production `Favela.HybridCameraV2`, enabled |
| Mannequin height / soles / crown (relative to the Player transform) | 1.8000 / 0.0000 / 1.8000 m |
| Colliders on the mannequin / on the Player hierarchy | 0 / 1 (`CharacterController` only) |
| Shoulder span / eye line | 0.450 / 1.675 m |
| `bodyRenderers` | 27 entries = all 27 mannequin renderers |
| Material | URP Lit, base (0.5, 0.5, 0.5), smoothness 0.15, metallic 0; on all renderers |
| GUIDs | the 4 new GUIDs are unique among all 205 `.meta` files under `unity/FavelaURPTest` |

### Regression probe (`phase2/thresholds_settle4.md`)

This is the Phase 1 probe, adapted (`phase2/probe/`). It runs on `Sandbox_Gameplay_CameraR1` with the real production `HybridCameraV2`, across the 6 scenarios and all input segments, at a fixed 1/60 s step.

Two runs with identical scripted input and a 4 s settle per segment:
- **P2:** the fixed production camera, as serialized in the scene.
- **A0 (pre-fix baseline):** the `HybridCameraV2.cs` text at `6dd1353`, generated by `git show` into the disposable copy only, with just the class renamed, and swapped in with identical serialized values.

A0 reproduces the Phase 1 collapse. Its W metrics match Phase 1 variant A to within 0.025 m and 0.01°, and open_ground W walk is identical: 2.693 m mean, 0.614 m min, +23.8° extra pitch. The small differences, at most stairs_up W run 2.652 → 2.674 m, come from the converged start state after the longer settle.

| Threshold | Result |
|---|---|
| Open-ground W walk: min Distance ≥ 0.95 × DesiredDistance | PASS, min ratio 1.0000 (Distance 3.40 m every frame) |
| Open-ground W walk: abs(ExtraPitch) < 1° | PASS, max 0.0000° |
| All 16 W segments: min non-player clearance ≥ 0.20 m | PASS, lowest 0.207 m (stairs_up W walk/run); doorway W walk 0.212 m |
| All 16 W segments: 0% occlusion | PASS, 0 frames |
| All 16 W segments: 0% body hidden (incl. doorway and stairs) | PASS, 0 frames. A0 hid the body in doorway W walk 18.8% and stairs_up W walk 13.8% / W yaw sweep 15.2%. |
| All 27 non-W segments, per frame against A0: Distance, pivot-to-camera, Shoulder within 0.01 m | PASS, max delta 0.0001 m |

W segments, fixed camera against pre-fix (mean / min distance, mean extra pitch):

| Segment | A0 (pre-fix) | P2 (fixed) |
|---|---|---|
| open_ground W walk | 2.69 / 0.61 m, +23.8° | 3.40 / 3.40 m, 0° |
| open_ground W run | 3.36 / 2.57 m, +4.0° | 3.64 / 3.40 m, 0° |
| confined_corner_pocket W walk | 2.18 / 0.50 m, +9.1° | 3.39 / 3.34 m, 0° |
| doorway W walk | 1.45 / 0.38 m, +26.2° | 2.69 / 1.46 m, −2.5° |
| outside_corner_wallA W walk | 2.64 / 0.55 m, +23.6° | 3.40 / 3.40 m, 0° |
| stairs_up W walk | 2.18 / 0.28 m, +23.9° | 2.98 / 2.09 m, −1.7° |
| stairs_down W walk | 2.58 / 0.62 m, +22.1° | 3.40 / 3.40 m, 0° |

**Why a 4 s settle.** The Phase 1 harness settles 1.5 s after each teleport. Run against the Phase 1 telemetry with that harness, the same per-frame check finds 2 of 45 that fail (`phase2/thresholds_vs_phase1.md`; summaries in `phase2/telemetry/`, per-frame CSV regenerated locally):
- stairs_up idle yaw sweep: 0.136 m;
- stairs_up S back: 0.011 m.

Both deltas occur only at segT = 0 and decay to zero. Both segments directly follow a W segment, where the pre-fix camera had collapsed and had not fully eased back out within 1.5 s. Neither segment has any self-hit in the pre-fix run. This is state carried over by the test harness, not a behaviour change. With the 4 s settle both runs start each segment converged, and the per-frame delta is at most 0.0001 m. Every W threshold also passes under the 1.5 s harness.

**Captures** (`phase2/telemetry_settle4/captures/`, P2 = fixed, A0 = pre-fix):

| View | Files |
|---|---|
| Idle | `P2_open_ground_idle_t1.9.png` |
| W walk | `P2_open_ground_W_walk_t0.7.png` and `_t1.5.png` (against `A0_open_ground_W_walk_t0.7.png`: close-up collapse) |
| Doorway | `P2_doorway_W_walk_t1.5.png` (mannequin framed through the door) |
| Confined corner | `P2_confined_corner_pocket_W_walk_t0.9.png` |
| Stairs | `P2_stairs_up_W_walk_t1.5.png`, `P2_stairs_down_W_walk_t1.2.png` |

All P2 frames show a readable matte gray 1.80 m mannequin in a stable over-the-shoulder view.

## Owner manual Play Mode checklist (`Sandbox_Gameplay_CameraR1`)

Open `C:\Users\erlik\Desktop\Favela-gang-a-temp-camera-01\unity\FavelaURPTest` in Unity 6000.3.12f1. Open `Assets/Favela/Scenes/Sandbox_Gameplay_CameraR1.unity` and press Play. Click to capture the mouse; Esc releases it.

1. **Idle:** a gray mannequin, readable head, arms, hands and legs, seen from behind about 3.4 m away. The brow and nose are visible when you orbit to the front.
2. **Open ground, hold W 3 s, then W+Shift:** the camera keeps its distance and height. It does not dip in close or rise overhead at walk start, and nothing pumps.
3. **S, A, D and mouse orbit while standing:** framing is the same as before the fix.
4. **Walk through the door frame (press E near the door to open it) and back:** no close-up, mannequin never disappears, no clipping into the jambs or lintel.
5. **Corner pocket (Corner Walls A/B) and the outside corner of Wall A:** walk into the corner and orbit. The camera stays out of the walls and does not jitter.
6. **Stairs up and down, and the ramp:** the camera stays smooth without bobbing, and the mannequin stays visible.
7. **Strafe D along the door wall from the outside corner:** a known squeeze (see open items). Note whether it bothers you; it is not a regression.
8. **Console:** no errors or warnings in Play Mode.

PASS means steps 1–6 and 8 look right. Record the result for Phase 3.

## Phase 2 limitations

- All automated validation is batch Play Mode with scripted input and a fixed 1/60 s step. **No manual keyboard-and-mouse play has been done.**
- The probe's replayed query columns (`FitA_self` and similar) still use plain `Physics.SphereCast`. They therefore show capsule hits that the fixed camera now ignores. The camera outputs are the production camera's own.
- The mannequin is built from primitives, in a static A-pose, with no animation. Arms and legs do not move while walking; animation is out of scope.
- The sandbox has no enclosed room. The corner pocket is the most confined case.

## Remaining open items for Developer B

1. **Door-wall squeeze while strafing, identical before and after the fix:**
   - outside_corner_wallA D strafe: body hidden 26.6%, clearance 0.12 m, min distance 0.22 m;
   - stairs_up A strafe: body hidden 11.0%.
   This is legitimate wall avoidance with the camera trapped between the player and the wall. It needs a design decision, for example orbiting sideways or a softer hide.
2. **Body-hide style:** still `r.enabled = Distance > hardBodyHideDistance`. Whether to use `ShadowCastingMode.ShadowsOnly` instead is left open, as briefed.
3. **Final camera tuning** against the provisional contract values: distances, shoulder, FOV, `lookAheadTime`.
4. **Mannequin:** replace it with the real character and animation when the animation work is briefed. Footprint and pivot must keep matching the 0.30 m capsule.
5. **Phase 3:** the IntegratedR2 derivative scene, after the Owner's manual PASS here.
6. **Regression baseline:** rerun with `phase2/run_phase2.ps1 -Variants P2,A0 -Settle 4 -OutName telemetry_settle4`, then `phase2/check_thresholds.ps1`. Unity must not have the disposable copy open.

## Phase 2 files

```
verification/A-TEMP-CAMERA-01/phase2/
  run_phase2.ps1                  sync worktree -> disposable copy, build or verify, copy back, run probe (P2 / A0)
  check_thresholds.ps1            Phase 2 acceptance thresholds -> thresholds_*.md
  builder/FavelaCameraR1Builder.cs  Editor builder and verifier for material, prefab and scene (disposable copy only)
  probe/CamDiagProbe.cs, probe/Editor/CamDiagRunner.cs   adapted Phase 1 probe
  structure_report.json           15 structural checks + new GUIDs
  thresholds_settle4.md           primary regression result (45/45 PASS)
  thresholds_vs_phase1.md         same checks against Phase 1 telemetry with the 1.5 s harness (43/45; carry-over explained above)
  telemetry_settle4/              summary_*.csv, setup_*.txt, captures/ (8 key PNGs listed above);
                                  telemetry_{P2,A0}.csv (15,735 frames each) and the full 42 captures regenerated locally
  telemetry/                      first P2 run with the Phase 1 harness (1.5 s settle): summary_P2.csv, setup_P2.txt;
                                  telemetry_P2.csv and its 21 captures regenerated locally
  logs/                           Unity batch logs (build, verify, probes); git-ignored, local only
```

---

# A-TEMP-CAMERA-01C: Phase 3 IntegratedR2 camera and mannequin scene

**Result: every automated check passes. Manual play is still to do.**

- **New scene:** `FavelaCompositionV2IntegratedR2_CameraR1.unity` is a copy of the Owner-approved `FavelaCompositionV2IntegratedR2`. The only change is the player's visual: the capsule body and facing marker are replaced by the 1.80 m mannequin from Phase 2.
- **Unchanged:** every environment object, collider, door, light and setting matches IntegratedR2. This is proven by comparing every serialized property in both scenes.
- **Route self-test:** the existing 39-check test passes 39/39 on the new scene, with the same check names as IntegratedR2.
- **Camera probe:** 11 scenarios in the real favela pass all 89 checks:
  - the open street, both directions through the front doorway, and the ground-floor room;
  - the upper corridor, the interior stairs up and down, and the east alley;
  - the Mercadinho corner, and the exterior stair up and down.
- **Fix effect:** the W-dependent collapse is gone everywhere it occurred before the fix. The pre-fix camera ran the same input in the same scene for comparison.
- **Tight-room limit:** the enclosed interior stairwell and upper corridor still force a near first-person view with the body hidden. This is identical before and after the fix and is caused by real walls, not the player. Details are under "Tight geometry".

## Phase 3 checkpoint

```
Task ID:              A-TEMP-CAMERA-01C (Phase 3: IntegratedR2 derivative with the fixed camera and the 1.80 m mannequin)
Developer role:       Developer A, one-time Owner exception to gameplay ownership (Developer B unavailable)
Branch and workspace: gameplay/a-temp-camera-01 (base 6dd1353), worktree C:\Users\erlik\Desktop\Favela-gang-a-temp-camera-01
                      Unity project: C:\Users\erlik\Desktop\Favela-gang-a-temp-camera-01\unity\FavelaURPTest
                      Scene: Assets/Favela/Scenes/FavelaCompositionV2IntegratedR2_CameraR1.unity
                      All Unity runs: disposable copy %LOCALAPPDATA%\Temp\favela-camera-diag\FavelaURPTest (batch mode)
Modified files:       none in Phase 3 (HybridCameraV2.cs as in Phase 2; no script, prefab or material touched)
Output assets:        Scenes/FavelaCompositionV2IntegratedR2_CameraR1.unity (+.meta), GUID c3469d7327c158749ab26470c4b47b66
Visual evidence paths: verification/A-TEMP-CAMERA-01/phase3/captures/ (13 key PNGs in Git, listed under "Captures";
                      the full 84, P3_* fixed and A0_* pre-fix at 1280x720, are regenerated locally)
                      verification/A-TEMP-CAMERA-01/phase3/route_selftest/ (7 route self-test screenshots)
Validation results:   structure and parity PASS, 0 unexpected property differences (phase3/structure_parity_report.json)
                      route self-test 39/39 PASS (phase3/route_selftest/route_selftest_r2_camerar1.json)
                      real-environment camera checks 89/89 PASS (phase3/thresholds_phase3.md)
                      0 compile errors in build, route and probe runs; 206 .meta GUIDs under Assets, 206 unique
Unperformed checks:   manual keyboard-and-mouse Play Mode on this scene (Owner checklist below); interactive Editor open of
                      this scene; player build; PlayableR1 (not in Phase 3 scope)
Known limitations:    see "Phase 3 limitations"
Approval requirements: STOP. Owner manual Play Mode review of FavelaCompositionV2IntegratedR2_CameraR1, then explicit Owner
                      approval before any commit, push or merge. Nothing committed, pushed or merged.
```

## How the scene was made

`phase3/builder/FavelaR2CameraR1Builder.Build` ran in the disposable copy. It does the following:

1. `AssetDatabase.CopyAsset` copies IntegratedR2 to the new path. IntegratedR2 is not modified.
2. Deletes `Player/PlayerBody` and `Player/PlayerFacingMarker`.
3. Instantiates `PlayerMannequin_180cm.prefab` under `Player` at local zero, as a prefab instance with no overrides.
4. Points `PlayableController.bodyRenderers` at the 27 mannequin renderers.
5. Saves the scene. Only the new `.unity` file and its `.meta` were copied back into the worktree.

The new scene is 185,812 bytes; the source is 186,913 bytes.

## Phase 3 validation

### Structure and parity (`phase3/structure_parity_report.json`, `FavelaR2CameraR1Builder.Verify`)

The verifier walks every component in both scenes and fingerprints every serialized property. Object references are resolved to scene paths, or to asset GUID:fileID for assets.

| Check | Measured |
|---|---|
| Serialized properties | 13,340 in IntegratedR2, 15,154 in the new scene |
| Differences | 2,097 expected: the removed `PlayerBody` and `PlayerFacingMarker`, the added mannequin hierarchy, `bodyRenderers` size 2 → 27, `Player` children. **0 unexpected.** |
| Building meshes | 68 BLD_*/MKT* meshes from the R2 FBX (GUID `68471f65be430974a836a1ce0d9c1912`), same mapping as A-R1-INTEGRATE-02. The FBX GUID appears 606 times, as in IntegratedR2. |
| `CharacterController` | identical to IntegratedR2 (height 1.8, radius 0.3) |
| Spawn | (−25.45, 2.46, −19.2) |
| Doors | 3 `DoorLeaf`: Door_East, Door_Front, Gate_Balcony |
| Rig and HUD | `HybridCameraV2` and `ControlsHud` present and wired, camera target is the player |
| Mannequin | prefab instance with no overrides, 0 colliders, 27/27 renderers in `bodyRenderers`, height 1.8000 m |
| Missing scripts | 0 |

### Route self-test (`phase3/route_selftest/`)

The existing `PlayableSelfTestCompV2R1` ran unchanged on the new scene: `passed=True`, 39/39, with the same 39 check names as `verification/A-R1-INTEGRATE-02/data/route_selftest_r2.json`. Only 2 checks report different numbers, and both still pass:

| Check | IntegratedR2 | R2_CameraR1 |
|---|---|---|
| `camera_closes_in_indoors_and_recovers_outdoors` | Mercadinho 1.16 m, 3.40 m 2.5 s after stepping out | 1.17 m, 3.40 m |
| `camera_eases_outward` | max outward step 0.259 m per 20 ms frame; min distance 0.20 m; outdoor average 2.79 m; constrained frames 615; snaps > 0.12 m: 2 | 0.091 m; 0.21 m; 3.30 m; 229; 3 |

The higher outdoor average (2.79 → 3.30 m) and the drop in constrained frames (615 → 229) are the fix: walking outdoors no longer pulls the camera in. One more snap above 0.12 m is counted (3 against 2), still inside the test's limit. The largest outward step fell from 0.259 m to 0.091 m.

### Real-environment camera probe (`phase3/thresholds_phase3.md`, `check_phase3.ps1`)

**Setup.** This is the Phase 2 probe, extended for the favela. It spawns at 11 points and snaps the player to the ground there, opening the doors each scenario needs. The input segments are:
- idle, W walk and W run, S back, A left and D right;
- W with a yaw sweep, and idle with a yaw sweep;
- stair-down scenarios: idle, W walk, S back and idle yaw sweep.

**Variants.** Two runs, identical except for the camera script:
- **P3:** the production camera as serialized in the new scene.
- **A0:** the pre-fix `HybridCameraV2.cs` from `6dd1353`, generated into the disposable copy only.

Both use a 1/60 s fixed step and a 4 s settle per segment: 29,421 frames and 42 captures each.

**Clearance.** Clearance is now exact for every collider type, including the non-convex building MeshColliders. It is the largest free sphere at the camera, ignoring the player, found by a binary search on `OverlapSphere`.

| Group | Checks | Result |
|---|---|---|
| Open-air W walk / W run (open street, east alley, Mercadinho corner, exterior stair up and down): no pull-in, abs(ExtraPitch) < 1° | 9 | PASS. P3 pull-in ratio 1.000 and pitch 0.00° in all 9. A0: ratio 0.10–0.76, pitch up to 34.4°. |
| Every W segment (29): clearance ≥ 0.20 m, 0 occluded frames, body-hidden frames and mean Distance no worse than A0 | 29 | PASS. Lowest P3 clearance 0.207 m (doorway outbound W walk). 0 occluded frames anywhere. |
| Every non-W segment (51): per frame within 0.01 m of A0 (Distance, pivot-to-camera, Shoulder) | 51 | PASS. 49 match to ≤ 0.0001 m. The other 2 differ only through a removed Player self hit (below). |

**Pull-in criterion.** Running raises DesiredDistance from 3.40 to 3.75 m, and the camera eases outward over about 2 s by design. So the open-air check compares against min(start distance, Desired). The plain Distance/Desired ratio is still reported in the file: 0.912 during that outward ease, ending at 3.70–3.75 m.

**Revision history.** The first version of the checker used the plain ratio and an exact-match rule for non-W segments. It failed 6 checks:
- **4 failures** were the W-run outward ease just described.
- **2 failures** were `interior_stair_up` A left and `interior_upper_corridor` A left, with Shoulder deltas of 0.198 m and 0.067 m.
  - The look-ahead pivot follows velocity, so strafing in these rooms pushed it 0.46–0.72 m sideways.
  - From that offset, A0's shoulder cast hit the Player capsule (`ShA_self=1` at segT 0.067). This narrowed the shoulder offset.
  - P3 ignores the capsule. It is never closer or narrower than A0 in any frame.

  So this is the same self-collision defect, triggered by strafing instead of W. The current checker passes such a difference only if two conditions both hold:
  - A0 recorded a Player self hit at or before the first diverging frame.
  - P3 is never worse than A0.

W segments, fixed camera against pre-fix (mean / min Distance, max ExtraPitch, body hidden):

| Segment | A0 (pre-fix) | P3 (fixed) |
|---|---|---|
| open street W walk | 2.69 / 0.62 m, 27.3°, 0% | 3.40 / 3.40 m, 0°, 0% |
| open street W run | 3.36 / 2.57 m, 4.0°, 0% | 3.64 / 3.40 m, 0°, 0% |
| east alley W walk | 2.60 / 0.56 m, 27.3°, 0% | 3.36 / 3.34 m, 0°, 0% |
| Mercadinho SE corner W walk | 2.69 / 0.61 m, 27.3°, 0% | 3.40 / 3.40 m, 0°, 0% |
| exterior stair up W walk | 1.90 / 0.34 m, 34.4°, 10% | 3.40 / 3.40 m, 0°, 0% |
| exterior stair down W walk | 2.52 / 0.55 m, 26.1°, 0% | 3.40 / 3.40 m, 0°, 0% |
| front doorway outbound W walk | 1.06 / 0.46 m, 45.0°, 0% | 2.64 / 1.48 m, 0°, 0% |
| front doorway inbound W walk | 1.21 / 0.54 m, 41.7°, 0% | 2.56 / 1.66 m, 8.0°, 0% |
| ground-floor room W walk | 1.37 / 0.91 m, 36°, 0% | 2.08 / 1.22 m, 36°, 0% |
| interior stair down W walk | 1.46 / 0.20 m, 27.1°, 14% | 1.90 / 0.28 m, 20.8°, 11% |
| interior stair up W walk | 0.33 / 0.08 m, 52°, 73% | 0.74 / 0.08 m, 52°, 55% |
| upper corridor W walk | 0.56 / 0.14 m, 52°, 45% | 0.56 / 0.11 m, 52°, 45% |

Two pitch values come from the room, not from walking:
- The 8.0° (doorway inbound) is already present at idle.
- The 36° (ground room) is already present at idle and is identical in A0.

Both are lift from the room's ceiling and walls, not from W.

The upper corridor W walk minimum is 0.11 m in P3 against 0.14 m in A0:
- The difference is in the last 0.2 s, while the camera is pressed against a real wall (`BLD_Residential_001_Wood_Weathered` / `Int_Walls`, no self hit in either variant).
- It comes from the look-ahead pivot, which in P3 is no longer pulled back by the capsule, so the fit sweep starts from a slightly different origin.
- Mean Distance (0.56 m) and body hidden (45%) are identical.

### Tight geometry (honest report)

These segments have camera clearance below 0.20 m or a hidden body. Every one has the same or a worse value in A0. In every case the camera is blocked by building geometry, not by the player.

| Where | min Distance P3 / A0 | min clearance | body hidden P3 / A0 | blocker |
|---|---|---|---|---|
| Interior stairwell, standing / strafing / S back | 0.10–0.12 m, same | 0.12–0.34 m, same | 100% / 100% | `BLD_Residential_001_Concrete_Gray`, `BLD_Residential_003_Corrugated_Metal` (S back) |
| Interior stairwell, W walk / W run / yaw sweeps | 0.08–0.12 m | 0.21–0.28 m | 55–74% / 66–74% | `BLD_Residential_001_Concrete_Gray` |
| Upper corridor, standing / strafing / S back | 0.00–0.37 m, same | 0.23–0.33 m, same | 100% / 100% | `Paint_Turquoise`, `Int_Walls` |
| Upper corridor, W walk / W run / yaw sweeps | 0.11–0.37 m | 0.21–0.23 m | 24–68%, same | `BLD_Residential_001_Concrete_Gray` |
| Interior stair down, idle yaw sweep / S back / W walk | 0.00–0.29 m | 0.29 m | 52%, 25%, 11% / 52%, 25%, 14% | `Int_Walls`, `Paint_Turquoise` |
| Ground-floor room, S back | 0.18 m, same | 0.31 m | 86% / 86% | `BLD_Residential_001_Rust_Metal` |
| Front doorway inbound, S back (backing out through the door) | 0.02 m, same | 0.16 m | 75% / 75% | `TERRAIN_Stage1_Concrete_Gray` |
| Front doorway outbound, W yaw sweep | 0.38 / 0.35 m | 0.35 m | 24% / 26% | `BLD_Residential_001_Brick_Red` |

**Classification.** This is legitimate tight geometry handled by the camera's existing wall avoidance and body-hide rule (`Distance > hardBodyHideDistance`). It is not a camera regression and not an environment bug:
- The camera never enters a wall. The lowest clearance in any frame of any segment is 0.12 m (stairwell, S back).
- No frame in any of the 80 segments is occluded.

The captures show the result: `P3_interior_stair_up_idle_t1.9.png` looks down the stairwell with no body, and `P3_interior_stair_up_W_walk_t1.2.png` is a near first-person view up the stairs. That framing is a design question for Developer B (open item 1 below). Nothing in the environment scene was changed.

### Captures (`phase3/captures/`, P3 = fixed, A0 = pre-fix)

Each scenario has `idle_t1.9`, `W_walk_t0.7`, a second W walk shot, and a W run shot (except the stair-down scenarios), in both variants. That full set is regenerated locally. Git keeps the key frames below, plus `A0_open_street_rua_principal_W_walk_t1.5.png`:

| View | Files |
|---|---|
| Open street, W walk | `P3_open_street_rua_principal_W_walk_t0.7.png`: full-height mannequin about 3.4 m ahead, street readable. `A0_open_street_rua_principal_W_walk_t0.7.png`: the camera has collapsed onto the head. |
| Front doorway | `P3_doorway_front_outbound_W_walk_t1.5.png`: mannequin framed between the brick and blue jambs |
| Ground-floor room | `P3_interior_ground_room_W_walk_t0.7.png` |
| Upper corridor | `P3_interior_upper_corridor_W_walk_t0.9.png`: high, steep view down the corridor, body visible |
| Interior stairs | `P3_interior_stair_up_W_walk_t1.2.png` and `_idle_t1.9.png` (tight, body hidden), `P3_interior_stair_down_W_walk_t1.2.png` |
| Alley, Mercadinho, exterior stair | `P3_alley_east_W_walk_t1.5.png`, `P3_mercadinho_se_corner_W_walk_t1.5.png`, `P3_roof_stair_up_W_walk_t1.5.png` |

In every open-air, doorway and room capture, the mannequin is readable against the favela: head, arms and legs separate clearly from the walls and ground. The matte gray reads as neutral against both the warm facades and the gray concrete.

**Observation, not acted on.** The street's ground shows stepped, saw-tooth boundaries between the dirt and concrete surfaces and in their shadows. They are present in IntegratedR2 as well. They are an existing environment look, outside this brief, and were not edited.

## Owner manual Play Mode checklist (`FavelaCompositionV2IntegratedR2_CameraR1`)

Open `C:\Users\erlik\Desktop\Favela-gang-a-temp-camera-01\unity\FavelaURPTest` in Unity 6000.3.12f1, then open `Assets/Favela/Scenes/FavelaCompositionV2IntegratedR2_CameraR1.unity` and press Play. Click to capture the mouse; Esc releases it. Approximate Unity positions are given as (X, Y, Z) for the Scene view.

1. **Spawn, inside the front door (−25.45, 2.46, −19.2):** a gray 1.80 m mannequin seen from behind. Head, arms and legs are readable. The HUD shows.
2. **Front door:** press E to open `Door_Front`. Walk out to the street with W, then turn around and walk back in. You should see no close-up dive and no camera inside the jambs or lintel. The mannequin stays visible while you walk.
3. **Street, Rua Principal (around −24, 1, −10.5):** hold W for 3 s, then W+Shift. The camera holds about 3.4 m and its height. It eases out slightly when running, never dips in or rises overhead at walk start, and does not pump.
4. **S, A, D and mouse orbit while standing outside:** framing is the same as in IntegratedR2.
5. **East alley (around −23.4, 2.4, −16.3) and Mercadinho SE corner (around −47.5, 0.9, −11):** walk along the walls and orbit. The camera stays out of the walls. Inside the Mercadinho it closes in to about 1.2 m. Within about 2.5 s of stepping out it is back at 3.4 m.
6. **Exterior stair (bottom around −53.9, 1.2, −18.2; top around −48, 3.8, −18.2):** walk up and down. The view stays smooth, at full distance, with the mannequin visible.
7. **Ground-floor room (around −24, 2.4, −20):** walk around and orbit. The camera works between the walls without jitter.
8. **Interior stairs up (around −28.96, 2.4, −24.4) to the upper corridor (around −29.3, 5.3, −20.6), and back down:** **expect a very close, near first-person view, with the mannequin hidden for much of the stairwell and corridor.** This is identical before the fix (see "Tight geometry"). Check that the camera does not shake, does not enter walls, and the body reappears as soon as there is room. Also note whether the framing is acceptable for now; that answer feeds open item 1.
9. **`Door_East` and `Gate_Balcony`:** open them with E and pass through. You should see no camera snap through the door leaf.
10. **Environment:** buildings, terrain, lighting and doors look exactly like IntegratedR2. Only the player's look has changed.
11. **Console:** no errors or warnings in Play Mode.

PASS means steps 1–7 and 9–11 look right, and step 8 shows no shake, no wall clipping, and the body returning when there is room.

### Owner manual Play Mode result: PASS

The Owner completed the manual keyboard-and-mouse Play Mode review of `FavelaCompositionV2IntegratedR2_CameraR1.unity` and confirmed **PASS** ("works well"). Codex A's independent review approved Phases 1–3. The manual check in the Phase 3 checkpoint is therefore done. Open item 1 (tight interior framing in the stairwell and upper corridor) stays open for Developer B.

## Phase 3 limitations

- **No manual play.** All validation is batch Play Mode with scripted input at a fixed 1/60 s step.
- **Partial coverage.** The probe covers 11 chosen spots, not the whole map. The route self-test covers the scripted route.
- **Probe columns.** The replayed query columns in the probe (`FitA_self` and similar) still use plain `Physics.SphereCast`. In P3 they record 2,546 act frames with capsule hits that the production camera ignores. Distance, ExtraPitch, Shoulder, clearance and visibility are the production camera's own outputs.
- **Batch log exception.** Each batch log contains one `ArgumentOutOfRangeException` from `UnityEditor.Search.SearchDatabase` during "Start Indexing on Editor startup". It is the Editor's search indexer in batch mode, not project code, and it occurs before the scene loads.
- **Owner's earlier session.** Before the Phase 3 runs, a human-controlled, Hub-launched Unity session opened the worktree project (23:14–23:20, `Sandbox_Gameplay_CameraR1`). This matches the Owner's Phase 2 review. It created only git-ignored `Library/`, `Logs/` and `UserSettings/` and re-saved no tracked or new asset: Phase 2 asset timestamps are 22:46–22:49. `git status` shows no ProjectSettings or Packages change.

---

# Developer B handoff: consolidated change log, Phases 1–3

## Files in the Unity project

| File (under `unity/FavelaURPTest/`) | GUID | Phase | Change | Rationale |
|---|---|---|---|---|
| `Assets/Favela/Scripts/HybridCameraV2.cs` | `34a84d735fd1bb7449d7e83082d96088` (unchanged `.meta`) | 2 | Modified, +24 / −5:<br>• adds `castBuffer` and `CastNoSelf(...)`, which uses `SphereCastNonAlloc` and skips colliders under `target` and initial overlaps;<br>• the 4 `Physics.SphereCast(` calls (safety cast, `Blocked`, `LookAheadPivot`, `Fit`) now call `CastNoSelf(`;<br>• `Overlaps()` also skips colliders under `target`. | The look-ahead pivot moves 0.72 m (walk) or 1.53 m (run) along velocity. From there, casts swept back through the player's own `CharacterController` (Phase 1). Strafing in tight rooms triggers the same path (Phase 3). No change to public API, serialized fields, defaults, layers, tuning or the body-hide rule. |
| `Assets/Favela/Materials/M_Mannequin_MatteGray.mat` (+ `.meta`) | `86bddfc25746e034e9d72b5d6acfcf1e` | 2 | New. URP Lit, base 0.5 gray, smoothness 0.15, metallic 0. | Dedicated neutral material. No shared material touched. |
| `Assets/Favela/Prefabs.meta` (folder) | `7911c7f8c3ec96d44a675f7c3946864a` | 2 | New folder. | Holds the prefab. |
| `Assets/Favela/Prefabs/PlayerMannequin_180cm.prefab` (+ `.meta`) | `8cd68b38cf8373d4da49075d49d4033a` | 2 | New. 27 primitive MeshRenderers, no colliders. Soles at y = 0, crown at 1.80 m, eye line 1.675 m, shoulder span 0.45 m, 8° A-pose, faces +Z. | Human-scale, visual-only stand-in for camera review. |
| `Assets/Favela/Scenes/Sandbox_Gameplay_CameraR1.unity` (+ `.meta`) | `e1614604bc4d35f49902b1c70efcd238` | 2 | New. Copy of `Sandbox_Gameplay`, with the capsule body and marker replaced by the mannequin and `bodyRenderers` = 27. | Sandbox review scene. |
| `Assets/Favela/Scenes/FavelaCompositionV2IntegratedR2_CameraR1.unity` (+ `.meta`) | `c3469d7327c158749ab26470c4b47b66` | 3 | New. Copy of `FavelaCompositionV2IntegratedR2` (GUID `e579b28ee6d85384da7f8d191ee593d3`, untouched), with the same player swap. | Real-environment review scene. |

**Not modified in any phase:**
- Scripts: `HybridCamera.cs`, `PlayableController.cs`, `DoorLeaf.cs`, `ControlsHud.cs`, and every other script.
- Scenes: `Sandbox_Gameplay`, `Sandbox_Environment`, PlayableR1, IntegratedR1, IntegratedR2.
- Everything under `ProjectSettings/**`, `Packages/**`, `Models/**`, `Data/**`, `blend/**` and `export/**`.

## Verification tooling (outside the Unity project, `verification/A-TEMP-CAMERA-01/`)

These tools run only in the disposable copy, never in the repository project:

| Path | Purpose |
|---|---|
| `probe/`, `probe/run_diag.ps1` | Phase 1 diagnostic probe and A/B/C self-collision test |
| `phase2/run_phase2.ps1`, `phase2/check_thresholds.ps1`, `phase2/builder/`, `phase2/probe/` | Phase 2 build and verify, regression probe, thresholds |
| `phase3/run_phase3.ps1`, `phase3/check_phase3.ps1`, `phase3/builder/FavelaR2CameraR1Builder.cs`, `phase3/probe/` | Phase 3 build, parity check, route self-test, real-environment probe, checks |

To rerun Phase 3, keep Unity closed on the disposable copy and run:

```
powershell -ExecutionPolicy Bypass -File verification/A-TEMP-CAMERA-01/phase3/run_phase3.ps1
powershell -ExecutionPolicy Bypass -File verification/A-TEMP-CAMERA-01/phase3/check_phase3.ps1
```

The runner verifies the scene if it already exists, and rebuilds it only if it is absent.

## Automated vs manual evidence

| Claim | Automated (batch, scripted input) | Manual (keyboard and mouse) |
|---|---|---|
| Root cause is self-collision | Phase 1: per-frame query attribution and a 3-way A/B | not needed |
| Fix removes the collapse; nothing else changes | Phase 2: 45/45; Phase 3: 89/89 against the pre-fix camera in the same scene | Owner checklist steps |
| Mannequin dimensions and wiring | Phase 2: 15/15; Phase 3: parity report | visual check |
| IntegratedR2 environment unchanged | Phase 3: property-level parity, 0 unexpected differences; route 39/39 | step 10 of the Phase 3 checklist |
| Sandbox feel | — | Owner's Phase 2 review (Owner approved Phase 2) |
| Real-environment feel | — | **pending:** Phase 3 checklist above |

## Open items for Developer B

1. **Framing in the tight interior.** The stairwell and upper corridor force the camera to 0.0–0.37 m with the body hidden 45–100% of the time. This is identical before the fix and caused by real walls. It needs a design decision, for example:
   - a close-follow or first-person mode in rooms narrower than the camera needs;
   - a lower shoulder offset or wider FOV inside;
   - camera volumes for the stairwell;
   - a softer body hide (`ShadowCastingMode.ShadowsOnly` or fading).
2. **Door-wall squeeze while strafing in the sandbox** (Phase 2 item 1). It is unchanged and the same kind of wall avoidance.
3. **Body-hide style.** Still `r.enabled = Distance > hardBodyHideDistance`.
4. **Final tuning** against the provisional contract: distances, shoulder, FOV, `lookAheadTime`. Note that the look-ahead follows velocity in every direction, including strafing.
5. **Character.** Replace the primitive mannequin with the real character and animation when that work is briefed. Keep the 0.30 m capsule footprint and the pivot at the soles.
6. **Probe hygiene (optional).** Switch the probe's replayed query columns to the same self-filter as the production camera, so the informational self-hit counts read zero in fixed runs.
7. **Scene promotion.** If the Owner approves, decide whether `FavelaCompositionV2IntegratedR2_CameraR1` becomes the gameplay baseline or stays a review scene next to IntegratedR2. The decision on PlayableR1 is also open.

## Phase 3 files

```
verification/A-TEMP-CAMERA-01/phase3/
  run_phase3.ps1                  sync -> disposable copy; build or verify; route self-test; probe P3 / A0
  check_phase3.ps1                real-environment checks -> thresholds_phase3.md
  builder/FavelaR2CameraR1Builder.cs   Build / Verify (property-level parity) / RouteTest entry points (disposable copy only)
  probe/CamDiagProbe.cs, probe/Editor/CamDiagRunner.cs   probe adapted to IntegratedR2 (11 scenarios, exact clearance)
  structure_parity_report.json    parity and structure checks (all PASS, 0 unexpected differences)
  route_selftest/                 route_selftest_r2_camerar1.json (39/39) + 7 screenshots
  thresholds_phase3.md            89/89 PASS + tight-geometry table
  summary_{P3,A0}.csv; setup_{P3,A0}.txt
  telemetry_{P3,A0}.csv           29,421 frames each (regenerated locally)
  captures/                       13 key PNGs, 1280x720: the 11 P3 views in the Captures table, plus
                                  A0_open_street_rua_principal_W_walk_t{0.7,1.5}.png (full 84 regenerated locally)
  logs/                           Unity batch logs (build, route self-test, probes); git-ignored, local only
```
