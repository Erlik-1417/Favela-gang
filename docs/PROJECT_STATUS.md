# Favela Project Status

## Current state

- **Repository baseline:** Favela-gang `main` @ `6dd1353` (PR #7 merging `env/a-r1-integrate-01`: `fa3d9c9` IntegratedR1 + `91fb5f5` IntegratedR2). Use [Blender sources](../blend/README.md) for canonical paths and [shared working rules](DEVELOPMENT_WORKFLOW.md#shared-working-rules) for roles, exceptions, and authorization.
- **Latest playable environment review scene:** [FavelaCompositionV2IntegratedR2.unity](../unity/FavelaURPTest/Assets/Favela/Scenes/FavelaCompositionV2IntegratedR2.unity), verified in [A-R1-INTEGRATE-02](../verification/A-R1-INTEGRATE-02/README.md) (C1 Mercadinho door/panel, HF front-facade SW/MID columns, and R2 rear-facade NW/NE upper columns and ground brick/concrete corners; Unity build 19/19, route self-test 39/39, owner manual Play Mode PASS).
- **Approval status:** Surface-correction scope (`A-R1-SURFACE-01`, `A-R1-INTEGRATE-01`, `A-R1-INTEGRATE-02`) is **APPROVED and CLOSED** on `main` @ `6dd1353`. Overall visual/art approval, Mercadinho interior layout, and full gameplay sign-off remain **PENDING**.
- **Protected foundation:** V10.1 and H2–H4, Stage A v3 circulation and Mercadinho, Composition V2 architecture (`blend/approved/`), Street Edge R2 reference, R1/V10 Unity baselines ([FavelaCompositionV2PlayableR1.unity](../unity/FavelaURPTest/Assets/Favela/Scenes/FavelaCompositionV2PlayableR1.unity), [FavelaHomeV10Playable.unity](../unity/FavelaURPTest/Assets/Favela/Scenes/FavelaHomeV10Playable.unity)), [Sandbox_Gameplay.unity](../unity/FavelaURPTest/Assets/Favela/Scenes/Sandbox_Gameplay.unity), [Sandbox_Environment.unity](../unity/FavelaURPTest/Assets/Favela/Scenes/Sandbox_Environment.unity), [FavelaCompositionV2IntegratedR1.unity](../unity/FavelaURPTest/Assets/Favela/Scenes/FavelaCompositionV2IntegratedR1.unity), and [FavelaCompositionV2IntegratedR2.unity](../unity/FavelaURPTest/Assets/Favela/Scenes/FavelaCompositionV2IntegratedR2.unity). Historical Stage A v1–v6 files and frozen generators are preserved. New versioned Blender assets go under `blend/active/`.
- **AI skills:** `favela-unity-pipeline` (live-tested in AI-SMOKE-R1 and A-R1-INTEGRATE-01/02), `favela-environment-build` (live-tested in A-R1-INTEGRATE-01/02), and `favela-gameplay-build` (live-tested in A-TEMP-CAMERA-01). `favela-character-animation` and automatic skill triggering remain unverified. Retired `favela-stage1` and `unity-import` skills are kept only in [archive/agent-skills/](archive/agent-skills/), outside skill discovery.
- **Planning scope:** Stage A remains 60 × 60 m with Plot Plan R2 provisional. Stage B, R2 construction, full-map export, and the landmark are outside the current scope. Start development from a recorded, approved task brief.

### Active and queued tasks

| Task ID | Status | Owner / branch | Summary and record |
| --- | --- | --- | --- |
| **A-TEMP-CAMERA-01** | Active (in progress) | Developer A (temporary cross-role exception while Developer B is unavailable), `gameplay/a-temp-camera-01` | Diagnose and fix W-dependent `HybridCameraV2` self-collision, introduce 1.80 m matte gray human scale mannequin preserving `CharacterController` dimensions, validate in `Sandbox_Gameplay_CameraR1`, then integrate into an `IntegratedR2` derivative review scene. Brief: [verification/A-TEMP-CAMERA-01/README.md](../verification/A-TEMP-CAMERA-01/README.md). |
| **Pre-export coplanar gate** | Queued | Developer A | Add a deterministic pre-export coplanar z-fighting check for future Blender-to-Unity environment builds. |
| **Worktree & local capture cleanup** | Queued | Owner / Developer A | Retire completed worktrees and review untracked local captures (`verification/A-R1-SURFACE-01/`) using the [safe worktree retirement procedure](DEVELOPMENT_WORKFLOW.md#safe-worktree-retirement) after explicit owner approval. |
| **Mercadinho interior layout** | Open design | Developer A | Design and review Mercadinho interior layout (deferred; not started). |

## Historical records

Earlier dated decisions, Stage A milestone logs, V10.1 restoration checksums, and Composition V1/V2 build notes are preserved in [archive/PROJECT_STATUS_HISTORY.md](archive/PROJECT_STATUS_HISTORY.md). Do not load the historical archive during normal task startup unless checking a specific past record.
