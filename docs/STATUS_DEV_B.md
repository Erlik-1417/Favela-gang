# Favela — Developer B Status (Gameplay, Camera, Animation & Narrative)

Shared repo baseline and protected assets live in [PROJECT_STATUS.md](PROJECT_STATUS.md#current-state). Environment/gameplay contract and macOS onboarding live in [DEVELOPMENT_WORKFLOW.md](DEVELOPMENT_WORKFLOW.md#environment-and-gameplay-contract).

## Completed / Baseline Gameplay References

- **Temporary cross-role camera stabilization (`A-TEMP-CAMERA-01`, PR #9 merged `2834140`):** Executed by Developer A under a one-time cross-role exception while Developer B was unavailable.
  - Surgical `HybridCameraV2.cs` `CastNoSelf` fix preventing look-ahead self-collision with the player capsule.
  - 1.80 m matte gray [PlayerMannequin_180cm.prefab](../unity/FavelaURPTest/Assets/Favela/Prefabs/PlayerMannequin_180cm.prefab) + `M_Mannequin_MatteGray.mat`.
  - Playable reference sandboxes: [Sandbox_Gameplay_CameraR1.unity](../unity/FavelaURPTest/Assets/Favela/Scenes/Sandbox_Gameplay_CameraR1.unity) (camera fix + mannequin) and [Sandbox_Gameplay.unity](../unity/FavelaURPTest/Assets/Favela/Scenes/Sandbox_Gameplay.unity) (original baseline).
  - Full handback log and open items: [verification/A-TEMP-CAMERA-01/README.md](../verification/A-TEMP-CAMERA-01/README.md).
- **Latest environment scene for gameplay testing:** [FavelaCompositionV2IntegratedR7_StageAFinal.unity](../unity/FavelaURPTest/Assets/Favela/Scenes/FavelaCompositionV2IntegratedR7_StageAFinal.unity) (60 × 60 m Stage A neighborhood with stabilized `HybridCameraV2`, 1.80 m mannequin, 3 authored `DoorLeaf` doors, and enterable Player Home + Mercadinho V2).

## Open / Queued Work (Developer B)

| Item | Status | Notes |
| --- | --- | --- |
| **macOS clone & Play Mode verification** | **PENDING** | First clean import and manual Play Mode check on Developer B's Mac (`tools/check_setup_macos.sh`, `Sandbox_Gameplay_CameraR1`, `R7_StageAFinal`). |
| **Tight interior camera framing** | **OPEN (from `A-TEMP-CAMERA-01` handback)** | Stairwell and upper home corridor framing polish; logged in [verification/A-TEMP-CAMERA-01/README.md](../verification/A-TEMP-CAMERA-01/README.md). |
| **Character controller & animation** | **PENDING (not yet briefed)** | Final third-person locomotion, Animator/rig replacement for `PlayerMannequin_180cm.prefab`, stair/slope foot IK, and `favela-character-animation` skill live test. |
| **Interaction, NPC routines & dialogue** | **PENDING (not yet briefed)** | Interaction prompt/input modernization (Input System vs legacy Input Manager), Mercadinho/home interactions, NPC navigation (NavMesh/waypoints), and narrative hooks. |
