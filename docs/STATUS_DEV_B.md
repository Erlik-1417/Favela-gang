# Favela — Developer B Status & Production Roadmap (Gameplay & Character Systems)

Shared repository baseline, active playable scenes, and protected foundation assets live in [PROJECT_STATUS.md](PROJECT_STATUS.md#current-state). Shared workflow rules, the environment/gameplay contract, and macOS onboarding live in [DEVELOPMENT_WORKFLOW.md](DEVELOPMENT_WORKFLOW.md#shared-working-rules). Visual standards live in [ART_DIRECTION.md](ART_DIRECTION.md) and durable creative decisions in [DESIGN_DECISIONS.md](DESIGN_DECISIONS.md).

## Responsibilities & operating setup

- **Developer B ownership:**
  - Character design and production (modeling, materials, rigging, and animation).
  - Player movement and camera systems.
  - NPCs and character interactions.
  - Dialogue and gameplay systems.
- **Agent roles:**
  - **Codex B:** Gameplay & Character Systems Director, planner, and independent technical/art reviewer (`favela-gameplay-review`).
  - **Claude Opus B:** Scoped implementation agent (`favela-gameplay-build`, `favela-character-animation`).
  - **Human developers** retain all creative decisions and final approvals.
- **Platform & onboarding:** Developer B works on **macOS** (Developer A works on Windows). Follow [README.md](../README.md) and [Developer B onboarding](DEVELOPMENT_WORKFLOW.md#developer-b-onboarding), verifying the local clone and LFS objects with `/bin/sh tools/check_setup_macos.sh` before opening `unity/FavelaURPTest/` in Unity `6000.3.12f1`. Create task worktrees in a dedicated sibling folder outside the main clone.

## Completed preparation vs. pending onboarding checks

### Verified on `main` (ready for Developer B)

- **Shared infrastructure:** Git, Git LFS (`blend/`, `export/`, Unity `.fbx`), isolated branch/worktree workflow, persistent task specifications (`verification/<TASK-ID>/README.md`), standard Claude session kickoff template, and PR/approval procedures ([DEVELOPMENT_WORKFLOW.md](DEVELOPMENT_WORKFLOW.md#issue-and-pr-fields)).
- **Agent entry points & skills:** Lightweight `AGENTS.md` / `CLAUDE.md` routing to this file plus role-specific skills ([favela-gameplay-review](../.agents/skills/favela-gameplay-review/SKILL.md), [favela-gameplay-build](../.claude/skills/favela-gameplay-build/SKILL.md), [favela-character-animation](../.claude/skills/favela-character-animation/SKILL.md)).
- **macOS setup validator:** [tools/check_setup_macos.sh](../tools/check_setup_macos.sh) present and tracked on `main`.
- **Gameplay sandboxes & existing systems:** [Sandbox_Gameplay.unity](../unity/FavelaURPTest/Assets/Favela/Scenes/Sandbox_Gameplay.unity), [Sandbox_Gameplay_CameraR1.unity](../unity/FavelaURPTest/Assets/Favela/Scenes/Sandbox_Gameplay_CameraR1.unity), and active scripts (`PlayableController.cs`, `HybridCameraV2.cs`, `DoorLeaf.cs`, `ControlsHud.cs`).
- **Completed temporary camera assignment & handback (`A-TEMP-CAMERA-01`, PR #9 merged `2834140`):** Executed by Developer A under a one-time cross-role exception while Developer B was unavailable; Owner manual Play Mode PASS and Codex A APPROVE recorded.
  - Surgical `HybridCameraV2.cs` `CastNoSelf` fix (eliminated look-ahead self-collision against the player capsule; public API, defaults, layers, and `PlayableController.cs` unchanged).
  - Visual-only 1.80 m matte gray human-scale stand-in [PlayerMannequin_180cm.prefab](../unity/FavelaURPTest/Assets/Favela/Prefabs/PlayerMannequin_180cm.prefab) (soles at `y = 0`, eye line `1.675 m`, 0 colliders, wired to `bodyRenderers`) + `M_Mannequin_MatteGray.mat`.
  - Validated in `Sandbox_Gameplay_CameraR1.unity` (45/45 regression PASS) and `FavelaCompositionV2IntegratedR2_CameraR1.unity` (89/89 camera checks + 39/39 route self-test PASS), and carried forward into the completed Stage A environment baseline [FavelaCompositionV2IntegratedR7_StageAFinal.unity](../unity/FavelaURPTest/Assets/Favela/Scenes/FavelaCompositionV2IntegratedR7_StageAFinal.unity).
  - Full handback log and open tuning items: [verification/A-TEMP-CAMERA-01/README.md](../verification/A-TEMP-CAMERA-01/README.md#developer-b-handoff-consolidated-change-log-phases-13).

### Pending / unresolved verification (do not treat as verified)

- **macOS onboarding & Play Mode check:** First clean clone, `git lfs pull`, `/bin/sh tools/check_setup_macos.sh` execution, Unity `6000.3.12f1` asset import, and manual keyboard-and-mouse Play Mode pass on Developer B's Mac (`Sandbox_Gameplay_CameraR1.unity`, `FavelaCompositionV2IntegratedR7_StageAFinal.unity`).
- **macOS player build support:** Not yet tested or established.
- **`favela-character-animation` live skill verification:** Skill is authored and tracked, but not yet live-tested in a production task.
- **Handback camera tuning items (from `A-TEMP-CAMERA-01`):** Tight interior framing in the Player Home stairwell and upper corridor (open item 1), door-wall strafe squeeze in sandbox (item 2), body-hide transition polish (`ShadowsOnly`/fade vs instant toggle, item 3), and final distance/shoulder/FOV/`lookAheadTime` tuning (item 4).

## Active production roadmap — First five objectives (Protagonist)

Developer B begins active production with the protagonist character. This roadmap sets production order and acceptance gates; creative decisions belong to Developer B and human approvals, and Developer B + Codex B may refine each objective before briefing implementation.

| Objective | Status | Focus & key evaluation areas | Acceptance gate |
| --- | --- | --- | --- |
| **B1. Protagonist Character Art Direction** | **ACTIVE / NEXT (Discussion & planning)** | Establish the protagonist's approved visual identity with Codex B: review existing narrative decisions (`DESIGN_DECISIONS.md` §1 — 0–18 cinematic / 18+ playable concept, narrative specifics still open), playable age, personality, proportions, facial features, hairstyle, clothing, silhouette, and Brazilian favela cultural authenticity. Stay compatible with stylized realism (`ART_DIRECTION.md`). Present alternative visual directions with strengths, weaknesses, and production implications. Do not invent or finalize unapproved narrative details. | Human approval of the character concept and visual direction. |
| **B2. Character Production Pipeline** | **QUEUED (after B1)** | Research and compare practical small-team character workflows: base mesh creation/reuse, modeling/sculpting, retopology & UV mapping, skin/hair/clothing materials, Blender-to-Unity export, future rigging & facial animation readiness, **macOS compatibility**, asset licensing, cost, and efficiency. Prioritize existing tools and avoid premature infrastructure. | Human approval of the proposed production method and technical requirements. |
| **B3. First Protagonist Model** | **QUEUED (after B2)** | Produce the first versioned protagonist model using intermediate visual approval gates before heavy final polish. Evaluate human proportions/anatomy, facial identity & silhouette, clothing & hairstyle, material quality, topology & deformation readiness, style match with the Favela environment, and real-time rendering suitability. | Human visual approval of the first production-ready character candidate. |
| **B4. Rigging and Animation** | **QUEUED (after B3)** | Create and validate a reusable humanoid skeleton (Unity Humanoid compatibility where appropriate), reliable joint deformation, idle/walk/run/turn clips, basic Animator transitions, and readiness for future facial animation and interactions. Research extra tools only to solve concrete production problems. | Human approval of deformation quality and essential animation behavior. |
| **B5. Unity Character Integration** | **QUEUED (after B4)** | Integrate the approved protagonist into an isolated gameplay sandbox (derived from `Sandbox_Gameplay_CameraR1.unity`, keeping `Sandbox_Gameplay.unity` untouched). Validate scale (`~1.80 m` / `0.30 m` capsule contract, pivot at soles), `CharacterController` compatibility, `HybridCameraV2` framing & stability, locomotion/transitions, door & stair accessibility, collision behavior, rendering performance, and preservation of approved gameplay systems. Coordinate with Developer A before changing shared contracts or promoting into shared production scenes. | Manual Unity Play Mode approval, independent technical review, and Git integration. |

## Future objectives (NOT currently authorized production tasks)

These subsequent goals will be refined and briefed only after Objectives B1–B5 validate the protagonist pipeline:

- Additional protagonist age variants.
- Family members and narrative characters.
- Reusable NPC character production.
- NPC behavior and interactions.
- Dialogue and narrative gameplay.
- Advanced animation and facial expressions.
- Additional gameplay mechanics.

## Workflow & creative autonomy (Codex B operating cycle)

For every objective, Codex B and Developer B work collaboratively through these 10 steps without auto-advancing past any approval gate:

1. Recover current project and task state (`PROJECT_STATUS.md`, this file, and relevant verification records).
2. Discuss design alternatives and trade-offs with Developer B.
3. Define a focused task scope and explicit acceptance criteria.
4. Obtain human approval before implementation.
5. Persist the approved task specification in `verification/<TASK-ID>/README.md`.
6. Generate a concise, standalone English implementation prompt for Claude Opus B using the [standard Claude session kickoff template](DEVELOPMENT_WORKFLOW.md#standard-claude-session-kickoff-prompt-developer-a-and-b).
7. Independently review the implementation, evidence, and unperformed checks (`favela-gameplay-review`).
8. Obtain human visual and/or manual Unity Play Mode approval.
9. Close the task through the established Git PR workflow.
10. Update this roadmap and recommend the next actionable task.

## Developer A ↔ Developer B dependencies

- **Shared contract:** [Environment and gameplay contract](DEVELOPMENT_WORKFLOW.md#environment-and-gameplay-contract) — Unity `6000.3.12f1`, URP `17.3.0`, 1 unit = 1 m, Blender `+X/+Y/+Z` → Unity `−X/−Z/+Y`, provisional `CharacterController` (`1.80 m` height, `0.30 m` radius, `0.30 m` step offset, `50°` slope limit), pivot at soles, and `DoorLeaf` interaction bounds. Coordinate with Developer A before changing shared dimensions, layers, tags, inputs, or shared environment scenes.
- **Visual & material compatibility:** Protagonist shaders/materials must stay compatible with URP `17.3.0` stylized realism (`ART_DIRECTION.md`) and Developer A's Stage B lighting/SSAO pipeline (`FavelaURP_Renderer_StageB1`, ACES post-processing) once integrated into shared scenes.
- **Sandbox isolation:** Developer B builds and tests character/gameplay changes in isolated gameplay sandboxes without modifying Developer A's environment scenes (`R1..R7_StageAFinal` / Stage B scenes), shared environment materials, or `ProjectSettings` without explicit coordination.
