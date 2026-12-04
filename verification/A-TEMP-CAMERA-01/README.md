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
